import requests
from src.config import GIPHY_API_KEY, PIXABAY_API_KEY

HEADERS = {
    "User-Agent": "RichDisc/2.8 (CustomRPC-App)"
}

def search_media_service(query: str, engine: str = "nekos", offset: int = 0, custom_giphy_key: str = "", custom_pixabay_key: str = ""):
    query = query.strip()

    # 1. Motor Nekos.best (Default - API Pública con User-Agent personalizado)
    if engine == "nekos":
        try:
            valid_categories = {
                "nekos", "neko", "kitsune", "waifu", "husbando", "baka", "bite", "blush", 
                "bored", "cry", "cuddle", "dance", "facepalm", "feed", "handhold", "happy", 
                "highfive", "hug", "kick", "kiss", "laugh", "nod", "nom", "nope", "pat", 
                "poke", "pout", "punch", "shoot", "shrug", "slap", "sleep", "smile", 
                "smug", "stare", "think", "thumbsup", "tickle", "wave", "wink", "yeet"
            }
            clean_q = query.lower() if query else "neko"
            if clean_q == "nekos":
                clean_q = "neko"
            category = clean_q if clean_q in valid_categories else "neko"
            
            amount = 20
            url = f"https://nekos.best/api/v2/{category}?amount={amount}"
            r = requests.get(url, headers=HEADERS, timeout=7)
            if r.status_code == 200:
                data = r.json()
                results = data.get("results", [])
                items = []
                for res in results:
                    anim_url = res.get("url")
                    still_url = res.get("url")
                    if anim_url:
                        items.append({
                            "url": anim_url,
                            "still": still_url
                        })
                return {"ok": True, "data": items, "has_more": True}
            else:
                return {"ok": False, "msg": f"Error Nekos.best: {r.status_code}", "has_more": False}
        except Exception:
            return {"ok": False, "msg": "Error de conexión con Nekos.best.", "has_more": False}

    # 2. Motor Giphy (Paginación mediante offset)
    elif engine == "giphy":
        if not query:
            return {"ok": True, "data": [], "has_more": False}
        key = custom_giphy_key.strip() or GIPHY_API_KEY
        if not key:
            return {"ok": False, "msg": "Falta la API Key de Giphy en Ajustes.", "has_more": False}
        try:
            url = "https://api.giphy.com/v1/gifs/search"
            limit = 24
            params = {
                "api_key": key,
                "q": query,
                "limit": limit,
                "offset": offset,
                "rating": "g"
            }
            r = requests.get(url, headers=HEADERS, params=params, timeout=7)
            if r.status_code == 200:
                data = r.json()
                items = []
                for item in data.get("data", []):
                    images = item.get("images", {})
                    anim_url = (
                        images.get("original", {}).get("url") or 
                        images.get("fixed_height", {}).get("url") or 
                        images.get("downsized_medium", {}).get("url")
                    )
                    still_url = (
                        images.get("480w_still", {}).get("url") or 
                        images.get("fixed_height_still", {}).get("url") or 
                        anim_url
                    )
                    if anim_url:
                        items.append({
                            "url": anim_url,
                            "still": still_url
                        })
                total_count = data.get("pagination", {}).get("total_count", 0)
                has_more = (offset + limit) < total_count
                return {"ok": True, "data": items, "has_more": has_more}
            elif r.status_code in (401, 403):
                return {"ok": False, "msg": "API Key de Giphy inválida.", "has_more": False}
            else:
                return {"ok": False, "msg": f"Error Giphy: {r.status_code}", "has_more": False}
        except Exception:
            return {"ok": False, "msg": "Error de conexión con Giphy.", "has_more": False}

    # 3. Motor Pixabay (Paginación mediante page)
    elif engine == "pixabay":
        if not query:
            return {"ok": True, "data": [], "has_more": False}
        key = custom_pixabay_key.strip() or PIXABAY_API_KEY
        if not key:
            return {"ok": False, "msg": "Falta la API Key de Pixabay en Ajustes.", "has_more": False}
        try:
            per_page = 24
            page = (offset // per_page) + 1
            url = "https://pixabay.com/api/"
            params = {
                "key": key,
                "q": query,
                "image_type": "all",
                "per_page": per_page,
                "page": page,
                "safesearch": "true"
            }
            r = requests.get(url, headers=HEADERS, params=params, timeout=7)
            if r.status_code == 200:
                data = r.json()
                items = []
                for hit in data.get("hits", []):
                    anim_url = hit.get("largeImageURL") or hit.get("webformatURL")
                    still_url = hit.get("previewURL") or anim_url
                    if anim_url:
                        items.append({
                            "url": anim_url,
                            "still": still_url
                        })
                total_hits = data.get("totalHits", 0)
                has_more = (page * per_page) < total_hits
                return {"ok": True, "data": items, "has_more": has_more}
            else:
                return {"ok": False, "msg": f"Error Pixabay: {r.status_code}", "has_more": False}
        except Exception:
            return {"ok": False, "msg": "Error de conexión con Pixabay.", "has_more": False}

    return {"ok": False, "msg": "Motor no soportado.", "has_more": False}
