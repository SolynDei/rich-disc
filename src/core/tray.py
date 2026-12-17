import os
import threading
from PIL import Image, ImageDraw
import pystray
from src.config import ICON_PNG_PATH


def _load_tray_image():
    if os.path.exists(ICON_PNG_PATH):
        try:
            return Image.open(ICON_PNG_PATH).convert("RGBA").resize((64, 64), Image.Resampling.LANCZOS)
        except Exception:
            pass
    image = Image.new("RGB", (64, 64), color=(88, 101, 242))
    d = ImageDraw.Draw(image)
    d.text((22, 24), "R", fill=(255, 255, 255))
    return image


class TrayManager:
    def __init__(self, on_show_callback, on_exit_callback, on_reconnect_callback=None):
        self.on_show_callback = on_show_callback
        self.on_exit_callback = on_exit_callback
        self.on_reconnect_callback = on_reconnect_callback
        self.icon = None
        self._lock = threading.Lock()

    def show_tray(self, status_title: str = "RICH DISC"):
        with self._lock:
            if self.icon:
                try:
                    self.icon.title = status_title[:127]
                except Exception:
                    pass
                return
            image = _load_tray_image()
            items = [pystray.MenuItem("Abrir RICH DISC", self._handle_show, default=True)]
            if self.on_reconnect_callback:
                items.append(pystray.MenuItem("Reconectar Discord RPC", self._handle_reconnect))
            items.append(pystray.MenuItem("Salir", self._handle_exit))
            self.icon = pystray.Icon("RichDisc", image, status_title[:127], pystray.Menu(*items))
            threading.Thread(target=self.icon.run, daemon=True).start()

    def stop_tray(self):
        with self._lock:
            if self.icon:
                try:
                    self.icon.stop()
                except Exception:
                    pass
                self.icon = None

    def _handle_show(self, icon, item):
        self.stop_tray()
        self.on_show_callback()

    def _handle_reconnect(self, icon, item):
        if self.on_reconnect_callback:
            self.on_reconnect_callback()

    def _handle_exit(self, icon, item):
        self.stop_tray()
        self.on_exit_callback()
