import os
import sys


def set_windows_startup(enable: bool, app_name: str = "RichDisc") -> dict:
    if sys.platform != "win32":
        return {"ok": False, "msg": "Solo disponible en Windows."}
    try:
        import winreg

        key_path = r"Software\Microsoft\Windows\CurrentVersion\Run"
        key = winreg.OpenKey(winreg.HKEY_CURRENT_USER, key_path, 0, winreg.KEY_ALL_ACCESS)
        if enable:
            if getattr(sys, "frozen", False):
                exe_path = f'"{os.path.abspath(sys.executable)}" --startup'
            else:
                executable = sys.executable.replace("python.exe", "pythonw.exe")
                if not os.path.exists(executable):
                    executable = sys.executable
                main_script = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "main.py"))
                exe_path = f'"{executable}" "{main_script}" --startup'
            winreg.SetValueEx(key, app_name, 0, winreg.REG_SZ, exe_path)
        else:
            try:
                winreg.DeleteValue(key, app_name)
            except FileNotFoundError:
                pass
        winreg.CloseKey(key)
        return {"ok": True, "enabled": enable}
    except Exception as exc:
        return {"ok": False, "msg": str(exc)}
