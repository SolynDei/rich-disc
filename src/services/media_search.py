"""Multi-provider media search service optimized for lightweight preview + full-quality GIFs."""
import requests
from src.config import GIPHY_API_KEY, PIXABAY_API_KEY

HEADERS = {"User-Agent": "RichDisc/3.0 (CustomRPC)"}

NEKOS_CATEGORIES = [
    "neko", "dance", "hug", "wave", "wink", "smile", "happy",
    "blush", "pat", "sleep", "smug", "cry", "kitsune", "waifu",
    "husbando", "cuddle", "poke", "nom", "shrug", "thumbsup",
]

OTAKU_REACTIONS = [
    "wave", "hug", "pat", "wink", "smile", "dance", "blush",
    "happy", "sleep", "cry", "smug", "kiss", "cuddle", "thumbsup",
]


def _pick_giphy_item(item: dict) -> dict | None:
    images = item.get("images", {})
    # Full GIF used in Discord Rich Presence
    full_url = (
        images.get("downsized_medium", {}).get("url")
        or images.get("fixed_height", {}).get("url")
        or images.get("original", {}).get("url")
    )
    # Lightweight animated preview for smooth UI grid (prevents WebView lag!)
    preview_url = (
        images.get("fixed_width_small", {}).get("url")
        or images.get("fixed_width", {}).get("url")
        or images.get("preview_gif", {}).get("url")
        or full_url
    )
    still_url = (
        images.get("fixed_width_small_still", {}).get("url")
        or images.get("fixed_width_still", {}).get("url")
        or images.get("480w_still", {}).get("url")
        or preview_url
    )
    if not full_url:
        return None
    return {
        "url": full_url,
        "preview": preview_url,
        "still": still_url,
        "title": (item.get("title") or "").strip(),
    }


def search_media_service(
    query: str,
    engine: str = "giphy",
    offset: int = 0,
    custom_giphy_key: str = "",
    custom_pixabay_key: str = "",
):
    query = (query or "").strip()

    # 1. Giphy (Search + Trending when query is empty!)
    if engine == "giphy":
        key = (custom_giphy_key or "").strip() or GIPHY_API_KEY
        if not key:
            return {"ok": False, "msg": "Configura una API Key de Giphy en Ajustes o cambia a Nekos.best / OtakuGIFs.", "has_more": False}
        try:
            limit = 20
            endpoint = "search" if query else "trending"
            url = f"https://api.giphy.com/v1/gifs/{endpoint}"
            params = {"api_key": key, "limit": limit, "offset": offset, "rating": "pg-13"}
            if query:
                params["q"] = query
            r = requests.get(url, headers=HEADERS, params=params, timeout=8)
            if r.status_code == 200:
                data = r.json()
                items = [x for x in (_pick_giphy_item(i) for i in data.get("data", [])) if x]
                total_count = data.get("pagination", {}).get("total_count", 0)
                has_more = (offset + limit) < total_count
                return {"ok": True, "data": items, "has_more": has_more, "categories": []}
            if r.status_code in (401, 403):
                return {"ok": False, "msg": "API Key de Giphy inválida.", "has_more": False}
            return {"ok": False, "msg": f"Error Giphy ({r.status_code}).", "has_more": False}
        except Exception as exc:
            return {"ok": False, "msg": f"Error de conexión con Giphy: {exc.__class__.__name__}", "has_more": False}

    # 2. Nekos.best (Anime GIFs & images by curated category)
    if engine == "nekos":
        try:
            clean_q = query.lower() if query else "neko"
            if clean_q == "nekos":
                clean_q = "neko"
            category = clean_q if clean_q in NEKOS_CATEGORIES else "neko"
            url = f"https://nekos.best/api/v2/{category}?amount=16"
            r = requests.get(url, headers=HEADERS, timeout=8)
            if r.status_code == 200:
                results = r.json().get("results", [])
                items = []
                for res in results:
                    anim_url = res.get("url")
                    if anim_url:
                        items.append({
                            "url": anim_url,
                            "preview": anim_url,
                            "still": anim_url,
                            "title": res.get("anime_name") or category,
                        })
                return {"ok": True, "data": items, "has_more": True, "categories": NEKOS_CATEGORIES}
            return {"ok": False, "msg": f"Error Nekos.best ({r.status_code}).", "has_more": False}
        except Exception as exc:
            return {"ok": False, "msg": f"Error de conexión con Nekos.best: {exc.__class__.__name__}", "has_more": False}

    # 3. OtakuGIFs (Zero-key fast anime reaction GIFs)
    if engine == "otakugifs":
        try:
            clean_q = query.lower() if query else "wave"
            reaction = clean_q if clean_q in OTAKU_REACTIONS else "wave"
            items = []
            seen = set()
            # Fetch a crisp batch of 10 unique reaction GIFs concurrently or fast loop
            for _ in range(10):
                r = requests.get(f"https://api.otakugifs.xyz/gif?reaction={reaction}", headers=HEADERS, timeout=5)
                if r.status_code == 200:
                    u = r.json().get("url")
                    if u and u not in seen:
                        seen.add(u)
                        items.append({"url": u, "preview": u, "still": u, "title": reaction})
            if items:
                return {"ok": True, "data": items, "has_more": True, "categories": OTAKU_REACTIONS}
            return {"ok": False, "msg": "OtakuGIFs no devolvió resultados.", "has_more": False}
        except Exception as exc:
            return {"ok": False, "msg": f"Error de conexión con OtakuGIFs: {exc.__class__.__name__}", "has_more": False}

    # 4. Pixabay (Static high-res art/wallpapers)
    if engine == "pixabay":
        key = (custom_pixabay_key or "").strip() or PIXABAY_API_KEY
        if not key:
            return {"ok": False, "msg": "Falta la API Key de Pixabay en Ajustes.", "has_more": False}
        try:
            per_page = 20
            page = (offset // per_page) + 1
            params = {
                "key": key,
                "q": query or "aesthetic night neon",
                "image_type": "all",
                "per_page": per_page,
                "page": page,
                "safesearch": "true",
            }
            r = requests.get("https://pixabay.com/api/", headers=HEADERS, params=params, timeout=8)
            if r.status_code == 200:
                data = r.json()
                items = []
                for hit in data.get("hits", []):
                    full = hit.get("webformatURL") or hit.get("largeImageURL")
                    prev = hit.get("previewURL") or full
                    if full:
                        items.append({
                            "url": full,
                            "preview": prev,
                            "still": prev,
                            "title": hit.get("tags", ""),
                        })
                total_hits = data.get("totalHits", 0)
                return {"ok": True, "data": items, "has_more": (page * per_page) < total_hits, "categories": []}
            return {"ok": False, "msg": f"Error Pixabay ({r.status_code}).", "has_more": False}
        except Exception as exc:
            return {"ok": False, "msg": f"Error de conexión con Pixabay: {exc.__class__.__name__}", "has_more": False}

    return {"ok": False, "msg": "Motor no soportado.", "has_more": False}
