from concurrent.futures import ThreadPoolExecutor
import hashlib
import os
import requests
from src.config import CACHE_DIR

_CACHE_POOL = ThreadPoolExecutor(max_workers=2, thread_name_prefix="richy-cache")


def cache_single_url(url: str):
    if not url or not str(url).startswith(("http://", "https://")):
        return
    _CACHE_POOL.submit(_cache_url_worker, str(url).strip())


def _cache_url_worker(url: str):
    try:
        url_hash = hashlib.md5(url.encode("utf-8")).hexdigest()
        clean_path = url.split("?")[0].split("#")[0]
        ext = clean_path.rsplit(".", 1)[-1].lower() if "." in clean_path else "png"
        if len(ext) > 4 or ext not in {"png", "jpg", "jpeg", "gif", "webp"}:
            ext = "png"
        filepath = os.path.join(CACHE_DIR, f"{url_hash}.{ext}")

        if not os.path.exists(filepath) or os.path.getsize(filepath) < 64:
            r = requests.get(
                url,
                headers={"User-Agent": "RichDisc/3.0"},
                timeout=10,
                stream=True,
            )
            if r.status_code == 200:
                content = r.content
                if len(content) > 64:
                    with open(filepath, "wb") as f:
                        f.write(content)
    except Exception:
        pass


def get_cache_stats() -> dict:
    total_bytes = 0
    count = 0
    try:
        for name in os.listdir(CACHE_DIR):
            fp = os.path.join(CACHE_DIR, name)
            if os.path.isfile(fp):
                sz = os.path.getsize(fp)
                if sz == 0:
                    try:
                        os.remove(fp)
                    except Exception:
                        pass
                else:
                    total_bytes += sz
                    count += 1
    except Exception:
        pass
    return {"count": count, "size_mb": round(total_bytes / (1024 * 1024), 2)}


def clear_cache_dir():
    try:
        count = 0
        for f in os.listdir(CACHE_DIR):
            path = os.path.join(CACHE_DIR, f)
            if os.path.isfile(path):
                os.remove(path)
                count += 1
        return {"ok": True, "msg": f"Caché liberada ({count} archivos eliminados)."}
    except Exception as exc:
        return {"ok": False, "msg": f"Error al vaciar caché local: {exc}"}
