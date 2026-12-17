import os
import signal
import sys
import threading
import webview

from src.api import BackendAPI
from src.config import APP_NAME, ICON_ICO_PATH, get_resource_path
from src.core.discord_detect import SingleInstanceGuard

_instance_guard = None


def clean_exit():
    """Libera recursos, detiene RPC/Tray y cierra procesos limpiamente."""
    try:
        if "api" in globals():
            api.rpc.stop()
            api.tray.stop_tray()
    except Exception:
        pass
    try:
        if _instance_guard:
            _instance_guard.release()
    except Exception:
        pass
    os._exit(0)


def _install_signal_handlers():
    if sys.platform == "win32":
        try:
            import win32api

            def win_handler(_event):
                clean_exit()
                return True

            win32api.SetConsoleCtrlHandler(win_handler, True)
        except Exception:
            try:
                import ctypes
                from ctypes import wintypes

                HandlerRoutine = ctypes.WINFUNCTYPE(wintypes.BOOL, wintypes.DWORD)

                def win_ctrl_handler(_ctrl_type):
                    clean_exit()
                    return True

                _install_signal_handlers._handler = HandlerRoutine(win_ctrl_handler)
                ctypes.windll.kernel32.SetConsoleCtrlHandler(_install_signal_handlers._handler, True)
            except Exception:
                pass

    signal.signal(signal.SIGINT, lambda s, f: clean_exit())
    if hasattr(signal, "SIGBREAK"):
        signal.signal(signal.SIGBREAK, lambda s, f: clean_exit())


if __name__ == "__main__":
    _instance_guard = SingleInstanceGuard()
    if _instance_guard.already_running:
        _instance_guard.focus_existing_window(APP_NAME)
        sys.exit(0)

    _install_signal_handlers()
    is_startup_launch = "--startup" in sys.argv
    api = BackendAPI()

    html_path = get_resource_path("src", "ui", "index.html")
    window = webview.create_window(
        APP_NAME,
        url=html_path,
        js_api=api,
        width=1280,
        height=820,
        min_size=(980, 660),
        resizable=True,
        background_color="#08090d",
        hidden=is_startup_launch,
    )

    api.bind_window(window)
    api.set_window_handlers(
        hide_fn=window.hide,
        show_fn=window.show,
        destroy_fn=window.destroy,
    )

    def on_closing():
        api.hide_to_tray()
        return False

    window.events.closing += on_closing

    if is_startup_launch:
        threading.Timer(0.4, api.hide_to_tray).start()

    # Auto-connect Rich Presence if enabled in settings
    threading.Timer(0.8, api.maybe_auto_connect).start()

    try:
        icon_arg = ICON_ICO_PATH if os.path.exists(ICON_ICO_PATH) else None
        webview.start(icon=icon_arg)
    finally:
        clean_exit()
