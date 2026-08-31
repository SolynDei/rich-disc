import os
import hashlib
import requests
import threading
from src.config import CACHE_DIR

def cache_single_url(url: str):
    threading.Thread(target=_cache_url_worker, args=(url,), daemon=True).start()

def _cache_url_worker(url: str):
    if not url:
        return
    try:
        url_hash = hashlib.md5(url.encode()).hexdigest()
        ext = url.split('.')[-1].lower()
        if len(ext) > 4 or ext not in ['png', 'jpg', 'jpeg', 'gif', 'webp']:
            ext = 'png'
        filepath = os.path.join(CACHE_DIR, f"{url_hash}.{ext}")
        
        if not os.path.exists(filepath):
            r = requests.get(url, timeout=10)
            if r.status_code == 200:
                with open(filepath, 'wb') as f:
                    f.write(r.content)
    except Exception:
        pass

def clear_cache_dir():
    try:
        count = 0
        for f in os.listdir(CACHE_DIR):
            path = os.path.join(CACHE_DIR, f)
            if os.path.isfile(path):
                os.remove(path)
                count += 1
        return {"ok": True, "msg": f"Caché liberada ({count} archivos eliminados)."}
    except Exception:
        return {"ok": False, "msg": "Error al vaciar caché local."}
