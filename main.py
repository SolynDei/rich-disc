import os
import signal
import sys
import threading
import time
import webview

from src.api import BackendAPI
from src.config import APP_NAME, ICON_ICO_PATH, get_resource_path
from src.core.discord_detect import SingleInstanceGuard

_instance_guard = None
_ui_event = threading.Event()
_ui_action = "window"  # "window" | "tray" | "exit"


def clean_exit():
    """Libera recursos, detiene RPC/Tray y cierra procesos limpiamente."""
    global _ui_action
    _ui_action = "exit"
    _ui_event.set()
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


def _launch_window(api: BackendAPI):
    """Creates a WebView2 window and destroys it completely when sent to tray to free ~130 MB RAM."""
    global _ui_action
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
    )
    api.bind_window(window)

    def _to_tray():
        global _ui_action
        _ui_action = "tray"
        try:
            window.destroy()
        except Exception:
            pass
        st = api.rpc.get_status()
        title = "RICH DISC — Conectado" if st.get("connected") else "RICH DISC — En espera"
        api.tray.show_tray(title)

    def _to_show():
        global _ui_action
        _ui_action = "window"
        _ui_event.set()

    def _to_exit():
        global _ui_action
        _ui_action = "exit"
        _ui_event.set()
        try:
            window.destroy()
        except Exception:
            pass

    api.set_window_handlers(hide_fn=_to_tray, show_fn=_to_show, destroy_fn=_to_exit)

    def on_closing():
        global _ui_action
        if _ui_action == "exit":
            return True
        _ui_action = "tray"
        st = api.rpc.get_status()
        title = "RICH DISC — Conectado" if st.get("connected") else "RICH DISC — En espera"
        api.tray.show_tray(title)
        return True  # Destroy window & release WebView2 RAM!

    window.events.closing += on_closing
    icon_arg = ICON_ICO_PATH if os.path.exists(ICON_ICO_PATH) else None
    webview.start(icon=icon_arg)
    api.bind_window(None)
    import gc
    gc.collect()


if __name__ == "__main__":
    _instance_guard = SingleInstanceGuard()
    if _instance_guard.already_running:
        _instance_guard.focus_existing_window(APP_NAME)
        sys.exit(0)

    _install_signal_handlers()
    is_startup_launch = "--startup" in sys.argv
    api = BackendAPI()

    # Auto-connect Rich Presence in background if enabled in settings
    threading.Timer(0.6, api.maybe_auto_connect).start()

    def _startup_show():
        global _ui_action
        _ui_action = "window"
        _ui_event.set()

    try:
        if is_startup_launch:
            _ui_action = "tray"
            api.set_window_handlers(
                hide_fn=lambda: None,
                show_fn=_startup_show,
                destroy_fn=clean_exit,
            )
            api.tray.show_tray("RICH DISC — En espera")
        else:
            _ui_action = "window"

        while _ui_action != "exit":
            if _ui_action == "window":
                _ui_event.clear()
                _launch_window(api)
                if _ui_action == "exit":
                    break
            else:
                _ui_event.wait(timeout=0.5)
    finally:
        clean_exit()
