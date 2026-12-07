#!/usr/bin/env python3
"""Motor de suscriptores (gratis + Premium). EN SECO hasta que exista el almacén de altas.
No toca precios, Stripe ni pagos: solo CUENTA lo que ya haya y avisa de novedades reales.

Lee data/suscriptores_altas.json (lista de altas anónimas que escribirá el formulario/almacén cuando esté autorizado):
  [{"id": "abc", "plan": "gratis" | "premium", "idioma": "es" | "en", "fecha": "2026-12-07"}]
Guarda data/suscriptores.json con totales por plan e idioma y las novedades desde la última vez.
Telegram: un aviso solo si hay altas nuevas (sin repetir). Sin archivo de altas: no hace nada ni inventa cifras.
Solo libreria estandar."""
import json, os, urllib.parse, urllib.request

ALTAS, SALIDA = "data/suscriptores_altas.json", "data/suscriptores.json"
TG_TOKEN = (os.environ.get("TELEGRAM_BOT_TOKEN") or os.environ.get("TELEGRAM_TOKEN") or "").strip()
TG_CHAT = os.environ.get("TELEGRAM_CHAT_ID", "").strip()
NEGOCIO = os.environ.get("NEGOCIO", "El negocio")


def leer(ruta, defecto):
    try:
        return json.load(open(ruta, encoding="utf-8"))
    except Exception:
        return defecto


def main():
    altas = leer(ALTAS, None)
    if not isinstance(altas, list):
        print("suscriptores: seco (todavía no hay almacén de altas; no se inventa nada)")
        return
    antes = leer(SALIDA, {"vistos": []})
    vistos = set(antes.get("vistos", []))
    nuevas = [a for a in altas if a.get("id") and a["id"] not in vistos]
    tot = {"gratis": 0, "premium": 0}
    por_idioma = {}
    for a in altas:
        if a.get("plan") in tot:
            tot[a["plan"]] += 1
        por_idioma[a.get("idioma", "?")] = por_idioma.get(a.get("idioma", "?"), 0) + 1
    salida = {"total": len(altas), "por_plan": tot, "por_idioma": por_idioma, "nuevas_ultima_vez": len(nuevas), "vistos": sorted(vistos | {a["id"] for a in nuevas})[-5000:]}
    os.makedirs("data", exist_ok=True)
    json.dump(salida, open(SALIDA, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("suscriptores:", len(altas), "total,", len(nuevas), "nuevas")
    if nuevas and TG_TOKEN and TG_CHAT and os.environ.get("MODO_SECO", "0") != "1":
        n_p = sum(1 for a in nuevas if a.get("plan") == "premium")
        txt = f"🔔 {NEGOCIO}: {len(nuevas)} suscripción(es) nueva(s) ({n_p} Premium, {len(nuevas) - n_p} gratis). Total: {len(altas)}."
        try:
            urllib.request.urlopen(urllib.request.Request(f"https://api.telegram.org/bot{TG_TOKEN}/sendMessage", data=urllib.parse.urlencode({"chat_id": TG_CHAT, "text": txt}).encode()), timeout=30)
        except Exception as e:
            print("telegram: no enviado", type(e).__name__)


if __name__ == "__main__":
    main()
