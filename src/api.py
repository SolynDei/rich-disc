import json
import os
import threading
import webview

from src.config import (
    APP_NAME,
    APP_VERSION,
    AUTHOR_BIO_URL,
    AUTHOR_CREDITS,
    CONFIG_FILE,
    DEFAULT_BOT_TOKEN,
    DEFAULT_CLIENT_ID,
    DISCORD_WEBHOOK_URL,
    GIPHY_API_KEY,
    IMGBB_API_KEY,
    IMGUR_CLIENT_ID,
    PIXABAY_API_KEY,
    REPO_URL,
    SUPABASE_BUCKET,
    SUPABASE_KEY,
    SUPABASE_URL,
)
from src.core.discord_rpc import RPCController
from src.core.startup import set_windows_startup
from src.core.tray import TrayManager
from src.services.cache import cache_single_url, clear_cache_dir, get_cache_stats, make_thumbnail
from src.services.discord_api import update_discord_application_name, verify_discord_application
from src.services.media_search import search_media_service
from src.services.uploader import upload_image_b64, upload_image_bytes

DEFAULT_PRESETS = [
    {
        "id": "preset-coding",
        "name": "Programando",
        "activity_type": 0,
        "status_display_type": 1,
        "details": "Construyendo proyectos en silencio",
        "state_tags": ["En VS Code", "Modo enfoque", "Sin distracciones"],
        "time_mode": "elapsed_session",
    },
    {
        "id": "preset-watching",
        "name": "Viendo Anime / Stream",
        "activity_type": 3,
        "status_display_type": 2,
        "details": "Maratón nocturno",
        "state_tags": ["Capítulo actual", "Palomitas listas", "No molestar"],
        "time_mode": "progress_bar",
        "custom_timestamp": "24",
    },
    {
        "id": "preset-listening",
        "name": "Música Chill",
        "activity_type": 2,
        "status_display_type": 2,
        "details": "Lo-Fi & OSTs de madrugada",
        "state_tags": ["Auriculares puestos", "Modo nocturno"],
        "time_mode": "progress_bar",
        "custom_timestamp": "4",
    },
]


class BackendAPI:
    def __init__(self):
        self._config_lock = threading.RLock()
        self.rpc = RPCController(checkpoint_callback=self._on_time_checkpoint)
        self._config_data = self.load_config()
        self._hide_callback = None
        self._show_callback = None
        self._destroy_callback = None
        self._window = None
        self.tray = TrayManager(
            self._on_tray_show,
            self._on_tray_exit,
            on_reconnect_callback=self._on_tray_reconnect,
        )

    def bind_window(self, window):
        self._window = window

    def _on_time_checkpoint(self, checkpoint):
        with self._config_lock:
            self._config_data["time_checkpoint"] = checkpoint
            self.save_config(self._config_data)

    def set_window_handlers(self, hide_fn, show_fn, destroy_fn):
        self._hide_callback = hide_fn
        self._show_callback = show_fn
        self._destroy_callback = destroy_fn

    def get_app_info(self):
        return {
            "name": APP_NAME,
            "version": APP_VERSION,
            "credits": AUTHOR_CREDITS,
            "repo_url": REPO_URL,
            "bio_url": AUTHOR_BIO_URL,
        }

    def get_status(self):
        st = self.rpc.get_status()
        st["cache"] = get_cache_stats()
        return st

    def cache_single_url(self, url):
        cache_single_url(url)
        return {"ok": True}

    def clear_cache(self):
        return clear_cache_dir()

    def get_thumb(self, url):
        return make_thumbnail(url)

    def search_media(self, query, offset=0, engine=None):
        with self._config_lock:
            eng = engine or self._config_data.get("search_engine", "giphy")
            g_key = self._config_data.get("giphy_api_key", "")
            p_key = self._config_data.get("pixabay_api_key", "")
        return search_media_service(
            query,
            engine=eng,
            offset=offset,
            custom_giphy_key=g_key,
            custom_pixabay_key=p_key,
        )

    def pick_and_upload_local_files(self):
        """Native pywebview multi-file selector (no Tkinter freeze!)."""
        if not self._window:
            return {"ok": False, "msg": "Ventana no inicializada.", "uploaded": []}
        try:
            file_types = ("Imágenes y GIFs (*.png;*.jpg;*.jpeg;*.gif;*.webp)", "Todos (*.*)")
            paths = self._window.create_file_dialog(
                webview.FileDialog.OPEN,
                allow_multiple=True,
                file_types=file_types,
            )
        except Exception as exc:
            return {"ok": False, "msg": f"No se pudo abrir el selector: {exc}", "uploaded": []}

        if not paths:
            return {"ok": False, "cancelled": True, "msg": "Cancelado.", "uploaded": []}

        with self._config_lock:
            cfg = dict(self._config_data)

        uploaded = []
        errors = []
        for fp in paths:
            try:
                with open(fp, "rb") as f:
                    raw = f.read()
                res = upload_image_bytes(raw, cfg)
                if res.get("ok"):
                    res["filename"] = os.path.basename(fp)
                    uploaded.append(res)
                else:
                    errors.append(f"{os.path.basename(fp)}: {res.get('msg', 'Error')}")
            except Exception as exc:
                errors.append(f"{os.path.basename(fp)}: {exc}")

        if uploaded:
            return {
                "ok": True,
                "uploaded": uploaded,
                "errors": errors,
                "provider": uploaded[0].get("provider", ""),
            }
        return {"ok": False, "uploaded": [], "msg": " | ".join(errors) or "Falló la subida."}

    def upload_local_b64(self, b64_data, filename="imagen"):
        with self._config_lock:
            cfg = dict(self._config_data)
        res = upload_image_b64(b64_data, cfg)
        res["filename"] = filename
        return res

    def upload_to_imgur(self, b64_data):
        return self.upload_local_b64(b64_data)

    def verify_app_name(self, token):
        return verify_discord_application(token)

    def change_app_name(self, token, name):
        return update_discord_application_name(token, name)

    def set_startup(self, enable):
        return set_windows_startup(bool(enable))

    def start_rpc(self, data):
        self.save_config(data)
        return self.rpc.start(data)

    def update_rpc_live(self, data):
        self.save_config(data)
        return self.rpc.update_live(data)

    def stop_rpc(self):
        return self.rpc.stop()

    def maybe_auto_connect(self):
        with self._config_lock:
            cfg = dict(self._config_data)
        if cfg.get("auto_connect") and (cfg.get("client_id") or "").strip():
            self.rpc.start(cfg)

    def reset_time_checkpoint(self):
        self.rpc.reset_checkpoint()
        with self._config_lock:
            self._config_data.pop("time_checkpoint", None)
            self.save_config(self._config_data)
        return {"ok": True, "msg": "Reloj reiniciado."}

    def hide_to_tray(self):
        if self._hide_callback:
            self._hide_callback()
        st = self.rpc.get_status()
        title = "RICH DISC — Conectado" if st.get("connected") else "RICH DISC — En espera"
        self.tray.show_tray(title)

    def _on_tray_show(self):
        if self._show_callback:
            self._show_callback()

    def _on_tray_reconnect(self):
        with self._config_lock:
            cfg = dict(self._config_data)
        if (cfg.get("client_id") or "").strip():
            self.rpc.start(cfg)

    def _on_tray_exit(self):
        self.rpc.stop()
        self.tray.stop_tray()
        if self._destroy_callback:
            self._destroy_callback()
        os._exit(0)

    def load_config(self):
        default = {
            "client_id": DEFAULT_CLIENT_ID,
            "bot_token": DEFAULT_BOT_TOKEN,
            "search_engine": "giphy" if GIPHY_API_KEY else "nekos",
            "theme": "dark",
            "giphy_api_key": GIPHY_API_KEY,
            "pixabay_api_key": PIXABAY_API_KEY,
            "imgur_client_id": IMGUR_CLIENT_ID,
            "imgbb_api_key": IMGBB_API_KEY,
            "discord_webhook_url": DISCORD_WEBHOOK_URL,
            "supabase_url": SUPABASE_URL,
            "supabase_key": SUPABASE_KEY,
            "supabase_bucket": SUPABASE_BUCKET,
            "upload_provider": "auto",
            "language": "es",
            "custom_translation": {},
            "enable_spotlight": True,
            "enable_animations": True,
            "auto_connect": False,
            "auto_reconnect": True,
            "startup": False,
            "app_name": "RICH DISC",
            "activity_type": 0,
            "status_display_type": 0,
            "activity_name": "",
            "details": "Construyendo algo genial",
            "details_url": "",
            "state_tags": ["Modo enfoque", "En el escritorio"],
            "state_url": "",
            "large_text": "RICH DISC v3.0",
            "large_url": "",
            "small_text": "Online",
            "small_url": "",
            "party_current": 0,
            "party_max": 0,
            "image_library": [],
            "favorites": [],
            "large_img": "",
            "small_img": "",
            "rotate_interval": 10,
            "img_rot_switch": True,
            "time_mode": "elapsed_session",
            "custom_timestamp": "",
            "time_checkpoint": {},
            "b1_label": "",
            "b1_url": "",
            "b2_label": "",
            "b2_url": "",
            "presets": list(DEFAULT_PRESETS),
        }
        if os.path.exists(CONFIG_FILE):
            try:
                with open(CONFIG_FILE, "r", encoding="utf-8") as f:
                    saved = json.load(f)
                # Guard against corrupted legacy pixabay snapshot string
                if isinstance(saved.get("pixabay_api_key"), str) and len(saved["pixabay_api_key"]) > 120:
                    saved["pixabay_api_key"] = ""
                default.update(saved)
            except Exception:
                pass
        if not default.get("presets"):
            default["presets"] = list(DEFAULT_PRESETS)

        with self._config_lock:
            self._config_data = default
        return default

    def save_config(self, data):
        with self._config_lock:
            if isinstance(data, dict):
                self._config_data.update(data)
            try:
                with open(CONFIG_FILE, "w", encoding="utf-8") as f:
                    json.dump(self._config_data, f, indent=4, ensure_ascii=False)
            except Exception:
                pass
        return {"ok": True}
