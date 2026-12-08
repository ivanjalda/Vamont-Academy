"""Motor 5 · Estudio diario de la competencia (Valmont & Co.).

Cada día lee las páginas públicas de los competidores de data/competidores.json, busca en ellas
señales que ayudan a vender (garantía, prueba gratis, plan anual, opiniones, preguntas frecuentes,
«cancela cuando quieras», comunidad, directos, boletín gratis) y las compara con la web de Valmont.

Resultado:
  - data/competencia.json: lo visto hoy, lo que Valmont ya tiene, los huecos y la mejora del día.
  - Aviso por Telegram solo cuando la mejora del día cambia (para no repetir mensajes).

No cambia la web ni toca precios ni Stripe: las mejoras que necesitan permiso se proponen.
Uso: python scripts/competencia.py [--forzar] [--local carpeta_con_html_de_prueba]
"""
import html
import os
import re
import sys
import urllib.request

from common import ROOT, TODAY, load_json, notify, save_json

UA = "Mozilla/5.0 (compatible; ValmontResearch/1.0; +https://valmontco.com)"
SIGNALS = {
    "garantia": r"money[- ]back|refund|garant[ií]a|devoluci[oó]n|reembolso",
    "prueba_gratis": r"free trial|\d+[- ]day trial|prueba gratis|d[ií]as gratis|gratis durante",
    "plan_anual": r"/\s?(?:yr|year)\b|per year|annual(?:ly)?|/\s?a[nñ]o\b|anual",
    "opiniones": r"testimonial|reviews?\b|ratings?\b|opiniones|valoraci[oó]n|rese[nñ]as|★",
    "faq": r"\bFAQ|frequently asked|preguntas frecuentes",
    "cancela": r"cancel anytime|cancel at any time|cancela cuando quieras|sin permanencia",
    "comunidad": r"\bcommunity\b|comunidad|discord|\bforo\b|forum",
    "directos": r"\blive (?:session|class|q&a|event)s?|en directo|webinar|masterclass",
    "boletin_gratis": r"free newsletter|newsletter|bolet[ií]n",
}
MEJORAS = {
    "garantia": ("Mostrar la garantía en cada ficha y en las suscripciones", "web"),
    "prueba_gratis": ("Ofrecer una prueba gratis (por ejemplo 7 días) en las suscripciones", "permiso"),
    "plan_anual": ("Añadir plan anual con descuento a las suscripciones", "permiso"),
    "opiniones": ("Pedir opinión real por correo a cada comprador y mostrarla (nunca inventarla)", "web"),
    "faq": ("Añadir preguntas frecuentes en la portada y en cada ficha", "web"),
    "cancela": ("Decir «cancela cuando quieras» junto a cada suscripción", "web"),
    "comunidad": ("Abrir un canal de Telegram para alumnos", "permiso"),
    "directos": ("Hacer un directo mensual de preguntas y respuestas", "permiso"),
    "boletin_gratis": ("Destacar el boletín gratis con un formulario en la portada", "web"),
}
OWN_FILES = ["index.html", "assets/app.js", "assets/chat.js"]


def text_of(raw):
    raw = re.sub(r"(?is)<(script|style)[^>]*>.*?</\1>", " ", raw) if "<html" in raw[:2000].lower() else raw
    return html.unescape(re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", raw)))


def signals(text):
    return {k: bool(re.search(rx, text, re.I)) for k, rx in SIGNALS.items()}


def fetch(url, local_dir=None, name=""):
    if local_dir:
        path = os.path.join(local_dir, name + ".html")
        with open(path, encoding="utf-8", errors="ignore") as f:
            return f.read()
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept-Language": "en-US,en;q=0.8,es;q=0.6"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return r.read(2_000_000).decode("utf-8", "ignore")


def own_signals():
    txt = ""
    for rel in OWN_FILES:
        p = os.path.join(ROOT, rel)
        if os.path.exists(p):
            with open(p, encoding="utf-8", errors="ignore") as f:
                txt += " " + f.read()
    s = signals(text_of(txt))
    # En nuestro propio código hay palabras sueltas («review», «live») que no son opiniones ni directos reales.
    s["opiniones"] = bool(re.search(r"testimonial|★|opiniones de (?:alumnos|clientes|compradores)", txt, re.I))
    s["directos"] = bool(re.search(r"en directo|live session|webinar", txt, re.I))
    return s


def main():
    args = sys.argv[1:]
    local = args[args.index("--local") + 1] if "--local" in args else None
    state = load_json("competencia.json", {"historial": []})
    if state.get("fecha") == TODAY and "--forzar" not in args:
        print("Hoy ya se estudió la competencia.")
        return
    comp = load_json("competidores.json", {"competidores": []}).get("competidores", [])
    vistos = []
    for c in comp:
        try:
            s = signals(text_of(fetch(c["url"], local, c["id"])))
            vistos.append({"id": c["id"], "nombre": c["nombre"], "url": c["url"], "ok": True, "senales": s})
        except Exception as ex:  # noqa: BLE001 - una web caída no para el estudio
            vistos.append({"id": c["id"], "nombre": c["nombre"], "url": c["url"], "ok": False, "error": str(ex)[:120]})
        if sum(1 for v in vistos if v["ok"]) >= 3:
            break
    ok = [v for v in vistos if v["ok"]]
    mine = own_signals()
    huecos = []
    for k in SIGNALS:
        n = sum(1 for v in ok if v["senales"].get(k))
        if not mine.get(k) and n >= 2:
            huecos.append({"senal": k, "competidores": n, "mejora": MEJORAS[k][0], "tipo": MEJORAS[k][1]})
    huecos.sort(key=lambda h: (h["tipo"] != "web", -h["competidores"]))
    mejora = huecos[0] if huecos else None
    previa = (state.get("mejora_del_dia") or {}).get("senal")
    hist = [h for h in state.get("historial", []) if h.get("fecha") != TODAY][-29:]
    hist.append({"fecha": TODAY, "comparados": [v["id"] for v in ok], "huecos": [h["senal"] for h in huecos]})
    save_json("competencia.json", {"fecha": TODAY, "competidores": vistos, "valmont": mine, "huecos": huecos,
                                   "mejora_del_dia": mejora, "historial": hist})
    print(f"Comparados {len(ok)} competidores · huecos: {[h['senal'] for h in huecos] or 'ninguno'}")
    if len(ok) < 3:
        print("Aviso: hoy se pudieron leer menos de 3 competidores.")
    if mejora and mejora["senal"] != previa:
        extra = " (necesita tu permiso)" if mejora["tipo"] == "permiso" else ""
        notify(f"Valmont · competencia de hoy: {mejora['competidores']} de {len(ok)} competidores lo tienen y nosotros no.\n"
               f"Mejora propuesta: {mejora['mejora']}{extra}.")


if __name__ == "__main__":
    main()
