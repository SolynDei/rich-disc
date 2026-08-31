import threading
from PIL import Image, ImageDraw
import pystray

class TrayManager:
    def __init__(self, on_show_callback, on_exit_callback):
        self.on_show_callback = on_show_callback
        self.on_exit_callback = on_exit_callback
        self.icon = None
        self._lock = threading.Lock()

    def show_tray(self):
        with self._lock:
            if self.icon:
                return
            image = Image.new('RGB', (64, 64), color=(88, 101, 242))
            d = ImageDraw.Draw(image)
            d.text((15, 25), "DISC", fill=(255, 255, 255))
            
            menu = pystray.Menu(
                pystray.MenuItem("Abrir RICH DISC", self._handle_show, default=True),
                pystray.MenuItem("Salir", self._handle_exit)
            )
            self.icon = pystray.Icon("RichDisc", image, "RICH DISC", menu)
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

    def _handle_exit(self, icon, item):
        self.stop_tray()
        self.on_exit_callback()
