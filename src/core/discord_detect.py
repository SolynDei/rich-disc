"""Fast, dependency-free Windows Discord client detection & single-instance guard."""
import ctypes
from ctypes import wintypes
import sys

DISCORD_PROCESS_NAMES = {
    "discord.exe": "Discord",
    "discordptb.exe": "Discord PTB",
    "discordcanary.exe": "Discord Canary",
    "vesktop.exe": "Vesktop",
    "vencorddesktop.exe": "Vencord",
    "legcord.exe": "Legcord",
}


def detect_discord_processes() -> dict:
    """Inspect active processes via Win32 Toolhelp32Snapshot without spawning console windows."""
    if sys.platform != "win32":
        return {"running": True, "clients": ["Discord"], "primary": "Discord"}

    TH32CS_SNAPPROCESS = 0x00000002
    INVALID_HANDLE_VALUE = ctypes.c_void_p(-1).value

    class PROCESSENTRY32W(ctypes.Structure):
        _fields_ = [
            ("dwSize", wintypes.DWORD),
            ("cntUsage", wintypes.DWORD),
            ("th32ProcessID", wintypes.DWORD),
            ("th32DefaultHeapID", ctypes.POINTER(ctypes.c_ulong)),
            ("th32ModuleID", wintypes.DWORD),
            ("cntThreads", wintypes.DWORD),
            ("th32ParentProcessID", wintypes.DWORD),
            ("pcPriClassBase", wintypes.LONG),
            ("dwFlags", wintypes.DWORD),
            ("szExeFile", wintypes.WCHAR * 260),
        ]

    kernel32 = ctypes.windll.kernel32
    snap = kernel32.CreateToolhelp32Snapshot(TH32CS_SNAPPROCESS, 0)
    if snap == INVALID_HANDLE_VALUE:
        return {"running": False, "clients": [], "primary": ""}

    found = []
    seen = set()
    try:
        entry = PROCESSENTRY32W()
        entry.dwSize = ctypes.sizeof(PROCESSENTRY32W)
        ok = kernel32.Process32FirstW(snap, ctypes.byref(entry))
        while ok:
            exe = (entry.szExeFile or "").lower()
            if exe in DISCORD_PROCESS_NAMES and exe not in seen:
                seen.add(exe)
                found.append(DISCORD_PROCESS_NAMES[exe])
            ok = kernel32.Process32NextW(snap, ctypes.byref(entry))
    except Exception:
        pass
    finally:
        kernel32.CloseHandle(snap)

    return {
        "running": len(found) > 0,
        "clients": found,
        "primary": found[0] if found else "",
    }


def is_discord_running() -> bool:
    return detect_discord_processes()["running"]


class SingleInstanceGuard:
    """Prevents multiple RICH DISC instances from fighting over the same Discord IPC pipe."""

    def __init__(self, name: str = "Local\\RichDisc_App_Mutex_v3"):
        self.name = name
        self._handle = None
        self.already_running = False
        if sys.platform == "win32":
            try:
                kernel32 = ctypes.windll.kernel32
                ERROR_ALREADY_EXISTS = 183
                self._handle = kernel32.CreateMutexW(None, False, self.name)
                if kernel32.GetLastError() == ERROR_ALREADY_EXISTS:
                    self.already_running = True
            except Exception:
                pass

    def focus_existing_window(self, title: str = "RICH DISC"):
        if sys.platform != "win32":
            return False
        try:
            user32 = ctypes.windll.user32
            hwnd = user32.FindWindowW(None, title)
            if hwnd:
                SW_RESTORE = 9
                user32.ShowWindow(hwnd, SW_RESTORE)
                user32.SetForegroundWindow(hwnd)
                return True
        except Exception:
            pass
        return False

    def release(self):
        if sys.platform == "win32" and self._handle:
            try:
                ctypes.windll.kernel32.CloseHandle(self._handle)
            except Exception:
                pass
            self._handle = None
