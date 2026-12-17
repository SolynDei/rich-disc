"""Permanent image & animated GIF uploaders for RICH DISC.
Supports: Catbox.moe (zero-config permanent), Supabase Storage, Discord Webhook CDN, ImgBB, and Imgur.
"""
import base64
import hashlib
import io
import time
import requests
from src.config import (
    DISCORD_WEBHOOK_URL,
    IMGBB_API_KEY,
    IMGUR_CLIENT_ID,
    SUPABASE_BUCKET,
    SUPABASE_KEY,
    SUPABASE_URL,
)
from src.services.cache import cache_single_url

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0.0.0 Safari/537.36"
}

MAX_UPLOAD_MB = 20


def detect_mime_and_ext(data_bytes: bytes):
    if data_bytes.startswith(b"GIF87a") or data_bytes.startswith(b"GIF89a"):
        return "image/gif", "gif"
    if data_bytes.startswith(b"\xff\xd8\xff"):
        return "image/jpeg", "jpg"
    if data_bytes.startswith(b"\x89PNG\r\n\x1a\n"):
        return "image/png", "png"
    if len(data_bytes) > 12 and data_bytes[:4] == b"RIFF" and data_bytes[8:12] == b"WEBP":
        return "image/webp", "webp"
    return "image/png", "png"


def _upload_catbox_permanent(raw_bytes: bytes, mime_type: str, ext: str):
    try:
        files = {
            "reqtype": (None, "fileupload"),
            "fileToUpload": (f"richy_{int(time.time())}.{ext}", io.BytesIO(raw_bytes), mime_type),
        }
        res = requests.post("https://catbox.moe/user/api.php", headers=HEADERS, files=files, timeout=30)
        txt = (res.text or "").strip()
        if res.status_code == 200 and txt.startswith("https://"):
            return True, txt, "Catbox (Permanente)"
        return False, "", f"Catbox HTTP {res.status_code}: {txt[:80]}"
    except Exception as exc:
        return False, "", f"Catbox: {exc.__class__.__name__}"


def _upload_supabase(raw_bytes: bytes, mime_type: str, ext: str, cfg: dict):
    sb_url = (cfg.get("supabase_url") or SUPABASE_URL or "").strip().rstrip("/")
    sb_key = (cfg.get("supabase_key") or SUPABASE_KEY or "").strip()
    bucket = (cfg.get("supabase_bucket") or SUPABASE_BUCKET or "richy-media").strip().strip("/")
    if not sb_url or not sb_key:
        return False, "", "Supabase no configurado"

    digest = hashlib.sha1(raw_bytes).hexdigest()[:10]
    obj_name = f"rpc_{int(time.time())}_{digest}.{ext}"
    endpoint = f"{sb_url}/storage/v1/object/{bucket}/{obj_name}"
    headers = {
        "apikey": sb_key,
        "Authorization": f"Bearer {sb_key}",
        "Content-Type": mime_type,
        "x-upsert": "true",
        "User-Agent": "RichDisc/3.0",
    }
    try:
        res = requests.post(endpoint, headers=headers, data=raw_bytes, timeout=25)
        if res.status_code in (200, 201):
            pub_url = f"{sb_url}/storage/v1/object/public/{bucket}/{obj_name}"
            return True, pub_url, "Supabase Storage"
        return False, "", f"Supabase HTTP {res.status_code}: {res.text[:90]}"
    except Exception as exc:
        return False, "", f"Supabase: {exc.__class__.__name__}"


def _upload_discord_webhook(raw_bytes: bytes, mime_type: str, ext: str, cfg: dict):
    hook = (cfg.get("discord_webhook_url") or DISCORD_WEBHOOK_URL or "").strip()
    if not hook or not hook.startswith("https://"):
        return False, "", "Webhook no configurado"
    try:
        sep = "&" if "?" in hook else "?"
        url = f"{hook}{sep}wait=true"
        files = {"file": (f"richy_{int(time.time())}.{ext}", io.BytesIO(raw_bytes), mime_type)}
        res = requests.post(url, data={"content": ""}, files=files, timeout=25)
        if res.status_code in (200, 201):
            atts = res.json().get("attachments") or []
            if atts and atts[0].get("url"):
                return True, atts[0]["url"], "Discord CDN"
        return False, "", f"Webhook HTTP {res.status_code}"
    except Exception as exc:
        return False, "", f"Webhook: {exc.__class__.__name__}"


def _upload_imgbb(b64_data: str, cfg: dict):
    key = (cfg.get("imgbb_api_key") or IMGBB_API_KEY or "").strip()
    if not key:
        return False, "", "ImgBB key vacía"
    try:
        res = requests.post("https://api.imgbb.com/1/upload", data={"key": key, "image": b64_data}, timeout=25)
        if res.status_code == 200:
            data = res.json()
            u = (data.get("data") or {}).get("url")
            if u:
                return True, u, "ImgBB"
        return False, "", f"ImgBB HTTP {res.status_code}"
    except Exception as exc:
        return False, "", f"ImgBB: {exc.__class__.__name__}"


def _upload_imgur(b64_data: str, cfg: dict):
    cid = (cfg.get("imgur_client_id") or IMGUR_CLIENT_ID or "").strip()
    if not cid:
        return False, "", "Imgur Client ID vacío"
    try:
        res = requests.post(
            "https://api.imgur.com/3/image",
            headers={**HEADERS, "Authorization": f"Client-ID {cid}"},
            data={"image": b64_data, "type": "base64"},
            timeout=25,
        )
        if res.status_code == 200 and res.json().get("success"):
            url = res.json()["data"]["link"]
            if url.startswith("http://"):
                url = "https://" + url[7:]
            return True, url, "Imgur"
        return False, "", f"Imgur HTTP {res.status_code}"
    except Exception as exc:
        return False, "", f"Imgur: {exc.__class__.__name__}"


def upload_image_bytes(raw_bytes: bytes, cfg: dict | None = None):
    cfg = cfg or {}
    if not raw_bytes:
        return {"ok": False, "msg": "El archivo está vacío."}
    size_mb = len(raw_bytes) / (1024 * 1024)
    if size_mb > MAX_UPLOAD_MB:
        return {"ok": False, "msg": f"El archivo pesa {size_mb:.1f} MB (máximo {MAX_UPLOAD_MB} MB para Discord)."}

    mime_type, ext = detect_mime_and_ext(raw_bytes)
    b64_data = base64.b64encode(raw_bytes).decode("utf-8")
    provider = (cfg.get("upload_provider") or "auto").strip().lower()

    attempts = {
        "supabase": lambda: _upload_supabase(raw_bytes, mime_type, ext, cfg),
        "webhook": lambda: _upload_discord_webhook(raw_bytes, mime_type, ext, cfg),
        "catbox": lambda: _upload_catbox_permanent(raw_bytes, mime_type, ext),
        "imgbb": lambda: _upload_imgbb(b64_data, cfg),
        "imgur": lambda: _upload_imgur(b64_data, cfg),
    }

    if provider == "auto":
        order = ["supabase", "webhook", "catbox", "imgbb", "imgur"]
    elif provider in attempts:
        order = [provider] + [k for k in ("catbox", "supabase", "webhook", "imgbb", "imgur") if k != provider]
    else:
        order = ["catbox", "supabase", "webhook", "imgbb", "imgur"]

    errors = []
    for name in order:
        ok, url, info = attempts[name]()
        if ok and url:
            cache_single_url(url)
            return {"ok": True, "url": url, "provider": info, "size_mb": round(size_mb, 2)}
        if "no configurado" not in info and "vacía" not in info and "vacío" not in info:
            errors.append(info)

    err_detail = " | ".join(errors) if errors else "No hubo respuesta de los servidores."
    return {"ok": False, "msg": f"No se pudo subir la imagen ({err_detail})."}


def upload_image_b64(b64_data: str, cfg_or_key=""):
    try:
        if isinstance(b64_data, str) and "," in b64_data and b64_data.startswith("data:"):
            b64_data = b64_data.split(",", 1)[1]
        raw_bytes = base64.b64decode(b64_data)
    except Exception:
        return {"ok": False, "msg": "Error al decodificar la imagen."}
    cfg = cfg_or_key if isinstance(cfg_or_key, dict) else {"imgur_client_id": str(cfg_or_key or "")}
    return upload_image_bytes(raw_bytes, cfg)
