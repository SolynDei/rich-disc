import sys
import os

def set_windows_startup(enable: bool, app_name: str = "RichDisc"):
    if sys.platform != 'win32':
        return
    try:
        import winreg
        key_path = r"Software\Microsoft\Windows\CurrentVersion\Run"
        key = winreg.OpenKey(winreg.HKEY_CURRENT_USER, key_path, 0, winreg.KEY_ALL_ACCESS)
        if enable:
            executable = sys.executable.replace("python.exe", "pythonw.exe")
            main_script = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "main.py"))
            exe_path = f'"{executable}"' if getattr(sys, 'frozen', False) else f'"{executable}" "{main_script}" --startup'
            winreg.SetValueEx(key, app_name, 0, winreg.REG_SZ, exe_path)
        else:
            try:
                winreg.DeleteValue(key, app_name)
            except Exception:
                pass
        winreg.CloseKey(key)
    except Exception:
        pass