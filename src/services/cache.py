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


THUMB_DIR = os.path.join(CACHE_DIR, "thumbs")
os.makedirs(THUMB_DIR, exist_ok=True)
_MAX_THUMB_SRC = 15 * 1024 * 1024


def make_thumbnail(url: str, size: int = 260) -> dict:
    """Returns a tiny static JPEG (first frame) as data URL, cached on disk.
    Avoids WebView2 decoding dozens of multi-MB animated GIFs at once."""
    import base64
    import io
    if not url or not str(url).startswith(("http://", "https://")):
        return {"ok": False}
    fp = os.path.join(THUMB_DIR, hashlib.md5(url.encode("utf-8")).hexdigest() + ".jpg")
    try:
        if not os.path.exists(fp):
            from PIL import Image
            r = requests.get(url, headers={"User-Agent": "RichDisc/3.0"}, timeout=12, stream=True)
            if r.status_code != 200:
                return {"ok": False}
            buf = bytearray()
            for chunk in r.iter_content(65536):
                buf.extend(chunk)
                if len(buf) > _MAX_THUMB_SRC:
                    return {"ok": False}
            with Image.open(io.BytesIO(bytes(buf))) as im:
                im.seek(0)
                frame = im.convert("RGBA")
                frame.thumbnail((size, size))
                bg = Image.new("RGB", frame.size, (11, 13, 20))
                bg.paste(frame, mask=frame.split()[3])
                bg.save(fp, "JPEG", quality=72, optimize=True)
        with open(fp, "rb") as f:
            return {"ok": True, "data": "data:image/jpeg;base64," + base64.b64encode(f.read()).decode("ascii")}
    except Exception:
        return {"ok": False}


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
        for root_dir in (CACHE_DIR, THUMB_DIR):
            if not os.path.isdir(root_dir):
                continue
            for f in os.listdir(root_dir):
                path = os.path.join(root_dir, f)
                if os.path.isfile(path):
                    os.remove(path)
                    count += 1
        return {"ok": True, "msg": f"Caché liberada ({count} archivos eliminados)."}
    except Exception as exc:
        return {"ok": False, "msg": f"Error al vaciar caché local: {exc}"}
