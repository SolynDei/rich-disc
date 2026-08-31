import os
import json
import threading
from src.config import DEFAULT_CLIENT_ID, DEFAULT_BOT_TOKEN, GIPHY_API_KEY, PIXABAY_API_KEY, IMGUR_CLIENT_ID, CONFIG_FILE
from src.services.cache import cache_single_url, clear_cache_dir
from src.services.giphy import search_media_service
from src.services.imgur import upload_image_b64
from src.services.discord_api import verify_discord_application, update_discord_application_name
from src.core.discord_rpc import RPCController
from src.core.startup import set_windows_startup
from src.core.tray import TrayManager

class BackendAPI:
    def __init__(self):
        self.rpc = RPCController(checkpoint_callback=self._on_time_checkpoint)
        self._config_data = self.load_config()
        self._hide_callback = None
        self._show_callback = None
        self._destroy_callback = None
        self.tray = TrayManager(self._on_tray_show, self._on_tray_exit)

    def _on_time_checkpoint(self, checkpoint):
        self._config_data['time_checkpoint'] = checkpoint
        self.save_config(self._config_data)

    def set_window_handlers(self, hide_fn, show_fn, destroy_fn):
        self._hide_callback = hide_fn
        self._show_callback = show_fn
        self._destroy_callback = destroy_fn

    def cache_single_url(self, url):
        cache_single_url(url)

    def clear_cache(self):
        return clear_cache_dir()

    def search_media(self, query, offset=0):
        engine = self._config_data.get("search_engine", "nekos")
        g_key = self._config_data.get("giphy_api_key", "")
        p_key = self._config_data.get("pixabay_api_key", "")
        return search_media_service(query, engine=engine, offset=offset, custom_giphy_key=g_key, custom_pixabay_key=p_key)

    def upload_to_imgur(self, b64_data):
        custom_key = self._config_data.get("imgur_client_id", "")
        return upload_image_b64(b64_data, custom_key)

    def verify_app_name(self, token):
        return verify_discord_application(token)

    def change_app_name(self, token, name):
        return update_discord_application_name(token, name)

    def set_startup(self, enable):
        set_windows_startup(enable)

    def start_rpc(self, data):
        self.save_config(data)
        return self.rpc.start(data)

    def stop_rpc(self):
        return self.rpc.stop()

    def reset_time_checkpoint(self):
        self.rpc.reset_checkpoint()
        if 'time_checkpoint' in self._config_data:
            del self._config_data['time_checkpoint']
            self.save_config(self._config_data)
        return {"ok": True, "msg": "Checkpoint reset."}

    def hide_to_tray(self):
        if self._hide_callback:
            self._hide_callback()
        self.tray.show_tray()

    def _on_tray_show(self):
        if self._show_callback:
            self._show_callback()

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
            "search_engine": "nekos",
            "theme": "dark",
            "giphy_api_key": GIPHY_API_KEY,
            "pixabay_api_key": PIXABAY_API_KEY,
            "imgur_client_id": IMGUR_CLIENT_ID,
            "language": "en",
            "custom_translation": {},
            "enable_spotlight": True,
            "enable_animations": True,
            "app_name": "Sanctuary",
            "details": "Developing",
            "state_tags": ["Focus Mode", "Do Not Disturb"],
            "large_text": "Online",
            "small_text": "Active",
            "image_library": [],
            "favorites": [],
            "rotate_interval": 10,
            "img_rot_switch": True,
            "time_mode": "elapsed_session",
            "time_checkpoint": {}
        }
        if os.path.exists(CONFIG_FILE):
            try:
                with open(CONFIG_FILE, 'r', encoding='utf-8') as f:
                    saved = json.load(f)
                    default.update(saved)
            except Exception:
                pass
        
        self._config_data = default
        lib = list(set(default.get("image_library", []) + default.get("favorites", [])))
        if lib:
            threading.Thread(target=lambda: [cache_single_url(u) for u in lib], daemon=True).start()
            
        return default

    def save_config(self, data):
        self._config_data.update(data)
        try:
            with open(CONFIG_FILE, 'w', encoding='utf-8') as f:
                json.dump(self._config_data, f, indent=4)
        except Exception:
            pass
