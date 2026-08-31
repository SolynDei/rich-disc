import requests
from src.config import IMGUR_CLIENT_ID
from src.services.cache import cache_single_url

def upload_image_b64(b64_data: str, custom_client_id: str = ""):
    client_id = custom_client_id.strip() or IMGUR_CLIENT_ID
    
    # Intento 1: Imgur con Client-ID si existe configurado
    if client_id:
        try:
            headers = {"Authorization": f"Client-ID {client_id}"}
            payload = {"image": b64_data}
            res = requests.post("https://api.imgur.com/3/image", headers=headers, data=payload, timeout=10)
            data = res.json()
            if data.get("success"):
                url = data["data"]["link"]
                cache_single_url(url)
                return {"ok": True, "url": url}
        except Exception:
            pass

    # Intento 2: Fallback público gratuito sin API Key (Litterbox/Catbox 72h temporal o FreeImage)
    try:
        import base64
        import io
        img_bytes = base64.b64decode(b64_data)
        files = {
            'reqtype': (None, 'fileupload'),
            'time': (None, '72h'),
            'fileToUpload': ('image.png', io.BytesIO(img_bytes), 'image/png')
        }
        res = requests.post('https://litterbox.catbox.moe/resources/internals/api.php', files=files, timeout=12)
        if res.status_code == 200 and res.text.startswith('http'):
            url = res.text.strip()
            cache_single_url(url)
            return {"ok": True, "url": url}
    except Exception:
        pass

    return {"ok": False, "msg": "Error al subir imagen (Imgur/Fallback fallaron o sin conexión)."}
