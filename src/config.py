import os
import sys
from dotenv import load_dotenv


def get_app_dir() -> str:
    """Writable directory where config, .env, and local_cache live (next to .exe or main.py)."""
    if getattr(sys, "frozen", False):
        return os.path.dirname(os.path.abspath(sys.executable))
    return os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))


def get_resource_path(*parts: str) -> str:
    """Read-only bundled resources (assets, src/ui) inside PyInstaller _MEIPASS or repo root."""
    if getattr(sys, "frozen", False) and hasattr(sys, "_MEIPASS"):
        base = sys._MEIPASS
    else:
        base = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
    return os.path.join(base, *parts)


APP_DIR = get_app_dir()
load_dotenv(os.path.join(APP_DIR, ".env"))

APP_NAME = "RICH DISC"
APP_VERSION = "3.0.0"
AUTHOR_CREDITS = "SolynDei (Saphyniel) · Lampyris Games"
REPO_URL = "https://github.com/SolynDei/rich-disc"
AUTHOR_BIO_URL = "https://solyndei.github.io/"

DEFAULT_CLIENT_ID = os.getenv("DISCORD_CLIENT_ID", "")
DEFAULT_BOT_TOKEN = os.getenv("DISCORD_BOT_TOKEN", "")
GIPHY_API_KEY = os.getenv("GIPHY_API_KEY", "")
PIXABAY_API_KEY = os.getenv("PIXABAY_API_KEY", "")
IMGUR_CLIENT_ID = os.getenv("IMGUR_CLIENT_ID", "")
IMGBB_API_KEY = os.getenv("IMGBB_API_KEY", "")
DISCORD_WEBHOOK_URL = os.getenv("DISCORD_WEBHOOK_URL", "")
SUPABASE_URL = os.getenv("SUPABASE_URL", "")
SUPABASE_KEY = os.getenv("SUPABASE_KEY", "")
SUPABASE_BUCKET = os.getenv("SUPABASE_BUCKET", "richy-media")

CACHE_DIR = os.path.join(APP_DIR, "local_cache")
CONFIG_FILE = os.path.join(APP_DIR, "custom_rpc_config.json")
ICON_PNG_PATH = get_resource_path("assets", "icon.png")
ICON_ICO_PATH = get_resource_path("assets", "icon.ico")

os.makedirs(CACHE_DIR, exist_ok=True)
