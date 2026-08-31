import requests

def verify_discord_application(token: str):
    if not token:
        return {"ok": False, "msg": "Falta el Bot Token."}
    headers = {"Authorization": f"Bot {token}"}
    try:
        res = requests.get("https://discord.com/api/v10/applications/@me", headers=headers)
        if res.status_code == 200:
            return {"ok": True, "name": res.json().get("name", "Desconocido")}
        elif res.status_code == 401:
            return {"ok": False, "msg": "Token incorrecto o no autorizado."}
        else:
            return {"ok": False, "msg": f"Error de Discord: {res.status_code}"}
    except Exception:
        return {"ok": False, "msg": "Error de conexión."}

def update_discord_application_name(token: str, name: str):
    if not token or not name:
        return {"ok": False, "msg": "Falta Token o Nombre."}
    headers = {"Authorization": f"Bot {token}", "Content-Type": "application/json"}
    try:
        res = requests.patch("https://discord.com/api/v10/applications/@me", headers=headers, json={"name": name})
        if res.status_code in [200, 204]:
            return {"ok": True, "msg": "Nombre actualizado en Discord."}
        elif res.status_code == 429:
            return {"ok": False, "msg": "Límite excedido (máximo 2 cambios por hora)."}
        elif res.status_code == 401:
            return {"ok": False, "msg": "Token incorrecto o no autorizado."}
        else:
            return {"ok": False, "msg": f"Error de Discord {res.status_code}"}
    except Exception:
        return {"ok": False, "msg": "Error de red."}
