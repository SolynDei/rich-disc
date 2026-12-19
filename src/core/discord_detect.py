"""Fast, dependency-free Windows Discord & Rust-client detection (process + IPC pipes)."""
import ctypes
from ctypes import wintypes
import os
import re
import sys

DISCORD_PROCESS_NAMES = {
    # Official Discord clients (Electron & Rust Project Phoenix)
    "discord.exe": "Discord",
    "discordptb.exe": "Discord PTB",
    "discordcanary.exe": "Discord Canary",
    "discorddevelopment.exe": "Discord Dev",
    "phoenix.exe": "Phoenix",
    "discordphoenix.exe": "Discord Phoenix",
    # Native Rust & alternative clients
    "gravecord.exe": "Gravecord",
    "dorion.exe": "Dorion",
    "ripcord.exe": "Ripcord",
    "dissent.exe": "Dissent",
    # Electron / modded clients
    "vesktop.exe": "Vesktop",
    "vencorddesktop.exe": "Vencord",
    "equibop.exe": "Equibop",
    "legcord.exe": "Legcord",
    "armcord.exe": "ArmCord",
    "goofcord.exe": "GoofCord",
    "webcord.exe": "WebCord",
}

_IPC_PIPE_RE = re.compile(r"^discord-ipc-(\d+)$", re.IGNORECASE)


def find_discord_ipc_pipes() -> list[str]:
    """List active Discord IPC named pipes (works for Electron, Rust, Gravecord, Phoenix, etc.)."""
    pipes: list[tuple[int, str]] = []
    if sys.platform == "win32":
        try:
            for name in os.listdir(r"\\.\pipe"):
                m = _IPC_PIPE_RE.match(name)
                if m:
                    pipes.append((int(m.group(1)), rf"\\.\pipe\{name}"))
        except OSError:
            pass
    else:
        import tempfile

        base_dirs = [
            os.environ.get("XDG_RUNTIME_DIR") or "",
            f"/run/user/{os.getuid()}" if hasattr(os, "getuid") else "",
            tempfile.gettempdir(),
        ]
        subpaths = [
            ".",
            "snap.discord",
            "app/com.discordapp.Discord",
            "app/com.discordapp.DiscordCanary",
        ]
        seen = set()
        for base in base_dirs:
            if not base:
                continue
            for sub in subpaths:
                folder = os.path.join(base, sub)
                if not os.path.isdir(folder):
                    continue
                try:
                    for name in os.listdir(folder):
                        m = _IPC_PIPE_RE.match(name)
                        if m:
                            fp = os.path.join(folder, name)
                            if fp not in seen:
                                seen.add(fp)
                                pipes.append((int(m.group(1)), fp))
                except OSError:
                    pass

    pipes.sort(key=lambda item: item[0])
    return [path for _, path in pipes]


def _scan_windows_processes() -> list[str]:
    if sys.platform != "win32":
        return []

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
        return []

    found: list[str] = []
    seen: set[str] = set()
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
    return found


def detect_discord_processes() -> dict:
    """Detect Discord clients via both known process names AND active discord-ipc-N pipes.
    This automatically supports future Rust/custom clients like Phoenix or Gravecord.
    """
    pipes = find_discord_ipc_pipes()
    found = _scan_windows_processes()

    if not found and pipes:
        # Unknown/future client that exposes a standard Discord IPC socket!
        found.append("Discord IPC")

    running = len(found) > 0 or len(pipes) > 0
    return {
        "running": running,
        "clients": found,
        "primary": found[0] if found else "",
        "ipc_pipes": pipes,
        "ipc_ready": len(pipes) > 0,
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
