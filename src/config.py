import os
from dotenv import load_dotenv

load_dotenv()

DEFAULT_CLIENT_ID = os.getenv("DISCORD_CLIENT_ID", "")
DEFAULT_BOT_TOKEN = os.getenv("DISCORD_BOT_TOKEN", "")
GIPHY_API_KEY = os.getenv("GIPHY_API_KEY", "")
PIXABAY_API_KEY = os.getenv("PIXABAY_API_KEY", "")
IMGUR_CLIENT_ID = os.getenv("IMGUR_CLIENT_ID", "")

CACHE_DIR = "local_cache"
CONFIG_FILE = "custom_rpc_config.json"

os.makedirs(CACHE_DIR, exist_ok=True)
