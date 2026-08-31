import sys
import os
import signal
import threading
import webview
from src.api import BackendAPI

def clean_exit():
    """Libera recursos y fuerza la terminacion para devolver el prompt inmediatamente."""
    try:
        if 'api' in globals():
            api.rpc.stop()
            api.tray.stop_tray()
    except Exception:
        pass
    # Matar el proceso a nivel de sistema operativo para liberar la terminal
    os._exit(0)

# Interceptor nativo de Windows para Ctrl+C y eventos de consola
if sys.platform == 'win32':
    try:
        import win32api
        def win_handler(event):
            clean_exit()
            return True
        win32api.SetConsoleCtrlHandler(win_handler, True)
    except ImportError:
        # Fallback usando ctypes nativo de Windows (sin librerias externas)
        import ctypes
        from ctypes import wintypes
        
        HandlerRoutine = ctypes.WINFUNCTYPE(wintypes.BOOL, wintypes.DWORD)
        
        def win_ctrl_handler(dwCtrlType):
            clean_exit()
            return True
            
        _handler = HandlerRoutine(win_ctrl_handler)
        ctypes.windll.kernel32.SetConsoleCtrlHandler(_handler, True)

# Interceptor estandar para terminales POSIX / Git Bash
signal.signal(signal.SIGINT, lambda s, f: clean_exit())
if hasattr(signal, "SIGBREAK"):
    signal.signal(signal.SIGBREAK, lambda s, f: clean_exit())

if __name__ == '__main__':
    is_startup_launch = "--startup" in sys.argv
    api = BackendAPI()
    
    html_path = os.path.abspath(os.path.join(os.path.dirname(__file__), "src", "ui", "index.html"))
    
    window = webview.create_window(
        'RICH DISC', 
        url=html_path,
        js_api=api,
        width=1240, 
        height=780,
        resizable=True,
        background_color='#0c0d12',
        hidden=is_startup_launch 
    )
    
    api.set_window_handlers(
        hide_fn=window.hide,
        show_fn=window.show,
        destroy_fn=window.destroy
    )
    
    def on_closing():
        api.hide_to_tray()
        return False

    window.events.closing += on_closing

    if is_startup_launch:
        threading.Timer(0.5, api.hide_to_tray).start()

    try:
        webview.start()
    finally:
        clean_exit()
