#!/usr/bin/env python3
"""
Valmont & Co. — ¿DÓNDE MÁS PODEMOS VENDER? (una vez por semana, solo Python estándar).

Mantiene la lista data/plataformas.json: sitios gratis para vender o dar a conocer los libros,
guías y cursos de Valmont (en español y en inglés), con su coste, si tienen afiliados y en qué
punto estamos con cada uno (pendiente / cuenta creada / publicado / sugerido / descartado).

Cada semana:
  1. Añade a la lista los sitios nuevos de la lista base (si los hay).
  2. Si hay clave de Gemini, le pide hasta 5 ideas NUEVAS y las añade como «sugerido».
  3. Te manda por Telegram las 5 próximas tareas (primero las que tienen afiliados).
NUNCA crea cuentas ni toca pagos: solo ordena la lista y te avisa.
Para cambiar el estado de un sitio: cambia "status" en data/plataformas.json
(o pídeselo a Claude).
Uso: python scripts/plataformas.py               (solo hace el trabajo una vez por semana)
     python scripts/plataformas.py --forzar      (lo hace ahora aunque ya se hiciera esta semana)
     python scripts/plataformas.py --solo-lista  (solo crea/actualiza la lista, sin Gemini ni Telegram)
"""

import json
import os
import re
import sys
import urllib.request
from urllib.parse import urlparse

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import NOW, TODAY, env, load_json, notify, save_json, gemini_models  # noqa: E402

FILE = "plataformas.json"
TYPES = ("marketplace de cursos", "ebooks", "afiliados", "directorio", "red social", "buscador de compras", "tienda digital")
MODELS = ("gemini-3.5-flash-lite", "gemini-3.6-flash", "gemini-3.1-flash-lite", "gemini-flash-latest")  # solo referencia: se usa gemini_models()


def log(m):
    print(f"[plataformas] {m}", flush=True)


def P(name, url, typ, cost, free, aff, lang, markets, prio, notes):
    return {"name": name, "url": url, "type": typ, "cost": cost, "free_to_join": free, "supports_affiliates": aff,
            "language": lang, "markets": markets, "priority": prio, "status": "pendiente", "notes": notes}


# Lista base. Costes según lo conocido a finales de 2026: si pone «verificar», compruébalo antes de dar de alta.
SEED = [
    P("Hotmart", "https://hotmart.com", "marketplace de cursos", "gratis; comisión aprox. 9,9 % + 0,50 $ por venta (verificar)",
      True, True, "es, en, pt", "España, Latinoamérica, Brasil, EE. UU.", 0,
      "El más fuerte en español para cursos y ebooks. Tiene red de afiliados que venden por ti. Las fichas ya están en PLATAFORMAS.md."),
    P("Udemy", "https://www.udemy.com/teaching/", "marketplace de cursos",
      "gratis; tú cobras 37 % de las ventas que trae Udemy y 97 % de las que traes tú con tu cupón (verificar)",
      True, False, "es, en", "Mundial", 1,
      "Solo cursos en vídeo (mínimo 30 min para cursos de pago). Muchísimo tráfico. Fichas listas en PLATAFORMAS.md."),
    P("Gumroad", "https://gumroad.com", "tienda digital", "gratis; 10 % + 0,50 $ por venta directa, 30 % si viene de Discover (verificar)",
      True, True, "en, es", "Mundial (sobre todo EE. UU.)", 1, "Libros, guías y cursos. Gestiona el IVA/impuestos de cada país."),
    P("Payhip", "https://payhip.com", "tienda digital", "gratis; 5 % por venta en el plan gratis + comisión del pago",
      True, True, "en, es", "Mundial", 1, "Muy sencillo para ebooks y cursos; programa de afiliados incluido."),
    P("Lemon Squeezy", "https://www.lemonsqueezy.com", "tienda digital", "gratis; 5 % + 0,50 $ por venta (verificar)",
      True, True, "en", "Mundial", 2, "Se encarga de impuestos de cada país (comerciante registrado). Tiene afiliados."),
    P("Amazon KDP", "https://kdp.amazon.com", "ebooks", "gratis; regalías 35 % o 70 % en ebook según precio",
      True, False, "es, en", "Mundial (Amazon.es, .com, .com.mx…)", 1,
      "La mayor librería del mundo. Ebook y tapa blanda (impresión bajo demanda, sin stock)."),
    P("Google Play Books (Partner Center)", "https://play.google.com/books/publish/", "ebooks",
      "gratis; el editor recibe aprox. 70 % del precio (verificar)", True, False, "es, en", "Mundial", 2,
      "Los libros aparecen también en Google Libros (buscador)."),
    P("Apple Books for Authors", "https://authors.apple.com", "ebooks", "gratis; 70 % para el autor (verificar)",
      True, False, "es, en", "Mundial", 2, "Se puede subir directo o a través de Draft2Digital."),
    P("Kobo Writing Life", "https://www.kobo.com/writinglife", "ebooks", "gratis; 70 % para precios desde 2,99 $ (verificar)",
      True, False, "es, en", "Mundial (fuerte en Canadá y Europa)", 2, "Incluye promociones propias de Kobo."),
    P("Draft2Digital", "https://www.draft2digital.com", "ebooks", "gratis; se queda aprox. 10 % del precio de venta (verificar)",
      True, False, "es, en", "Mundial", 1,
      "Un solo alta y reparte el ebook a Apple Books, Kobo, Barnes & Noble, Scribd, Tolino, bibliotecas… Incluye Smashwords."),
    P("Smashwords Store (de Draft2Digital)", "https://www.smashwords.com", "ebooks", "gratis; comisión por venta (verificar)",
      True, True, "en", "Mundial", 3, "Ahora es parte de Draft2Digital: con el alta en D2D se puede activar."),
    P("Barnes & Noble Press", "https://press.barnesandnoble.com", "ebooks", "gratis; 70 % en ebooks entre 2,99 y 9,99 $ (verificar)",
      True, False, "en", "EE. UU.", 3, "También llega vía Draft2Digital."),
    P("Leanpub", "https://leanpub.com", "ebooks", "gratis; 80 % menos 0,50 $ por venta (verificar)",
      True, False, "en", "Mundial (público técnico)", 3, "Bueno para guías en inglés que se actualizan."),
    P("Lektu", "https://lektu.com", "ebooks", "gratis; comisión por venta (verificar)", True, True, "es", "España y Latinoamérica", 2,
      "Librería digital en español, sin DRM; tiene sistema de afiliados."),
    P("Bubok", "https://www.bubok.es", "ebooks", "gratis publicar; regalías según formato (verificar)", True, False, "es",
      "España y Latinoamérica", 3, "Autoedición en español, ebook y papel."),
    P("Systeme.io", "https://systeme.io", "marketplace de cursos", "plan gratis (hasta 2.000 contactos), 0 % de comisión (verificar)",
      True, True, "es, en", "Mundial", 2, "Cursos, embudos y correos gratis; programa de afiliados propio."),
    P("Thinkific", "https://www.thinkific.com", "marketplace de cursos", "plan gratis limitado (1 curso), sin comisión de transacción (verificar)",
      True, False, "en", "Mundial", 3, "Tu propia escuela de cursos. Afiliados solo en planes de pago."),
    P("Teachable", "https://teachable.com", "marketplace de cursos", "plan gratis con comisión por venta (verificar)",
      True, False, "en", "Mundial", 3, "Escuela propia; revisar condiciones actuales del plan gratis."),
    P("Podia", "https://www.podia.com", "marketplace de cursos", "plan gratis con comisión por venta (verificar)",
      True, False, "en", "Mundial", 3, "Cursos, descargas y comunidad; revisar si sigue el plan gratis."),
    P("Ko-fi Shop", "https://ko-fi.com", "tienda digital", "gratis; 5 % en ventas de tienda en el plan gratis (verificar)",
      True, False, "en, es", "Mundial", 3, "Tienda sencilla de descargas y donaciones."),
    P("Buy Me a Coffee (Extras)", "https://www.buymeacoffee.com", "tienda digital", "gratis; 5 % por venta (verificar)",
      True, False, "en, es", "Mundial", 3, "Vender guías como «extras» y recibir apoyos."),
    P("Patreon", "https://www.patreon.com", "tienda digital", "gratis empezar; comisión aprox. 8–12 % (verificar)",
      True, False, "en, es", "Mundial", 3, "Para suscripción mensual de contenido (encaja con lecciones semanales)."),
    P("Substack", "https://substack.com", "red social", "gratis; 10 % solo si cobras suscripción", True, False, "es, en", "Mundial", 2,
      "Boletín con los artículos del día; enlaza a la academia."),
    P("Digistore24", "https://www.digistore24.com", "afiliados", "gratis darse de alta; aprox. 7,9 % + 1 € por venta (verificar)",
      True, True, "en, es, de", "Europa y EE. UU.", 1, "Red de afiliados muy grande para productos digitales."),
    P("ClickBank", "https://www.clickbank.com", "afiliados", "alta de vendedor con pago único aprox. 49,95 $ + 7,5 % + 1 $ por venta (verificar)",
      False, True, "en", "EE. UU. y mundial", 3, "NO es gratis: solo si tú lo apruebas."),
    P("Eduzz", "https://www.eduzz.com", "afiliados", "gratis; comisión por venta (verificar)", True, True, "es, pt", "Latinoamérica y Brasil", 3,
      "Alternativa a Hotmart con afiliados."),
    P("Domestika (profesores)", "https://www.domestika.org/es/teach", "marketplace de cursos", "gratis; por solicitud, reparto de ingresos (verificar)",
      True, False, "es, en", "España, Latinoamérica, mundial", 3, "Hay que presentar propuesta; se centran en creatividad (revisar si aceptan finanzas)."),
    P("Crehana (instructores)", "https://www.crehana.com", "marketplace de cursos", "gratis; por solicitud (verificar)",
      True, False, "es", "Latinoamérica", 3, "Plataforma latinoamericana; hay que solicitar ser instructor."),
    P("Skillshare (profesores)", "https://www.skillshare.com/teach", "marketplace de cursos", "gratis; cobras por minutos vistos (verificar)",
      True, False, "en", "Mundial", 3, "Clases en vídeo en inglés (subtítulos de los cursos)."),
    P("SendOwl", "https://www.sendowl.com", "tienda digital", "de pago (planes mensuales, verificar)", False, True, "en", "Mundial", 3,
      "NO es gratis: solo si tú lo apruebas."),
    P("Etsy (descargas digitales)", "https://www.etsy.com/sell", "tienda digital", "0,20 $ por anuncio + 6,5 % por venta + cobro del pago",
      False, False, "en, es", "EE. UU. y Europa", 3, "Coste pequeño por anuncio: solo si tú lo apruebas. Bien para guías y plantillas."),
    P("Google Merchant Center (fichas gratis)", "https://merchants.google.com", "buscador de compras", "gratis", True, False, "es, en", "Mundial", 1,
      "Usa el catálogo de la web: https://valmontco.com/feeds/catalogo.xml"),
    P("Microsoft Merchant Center (Bing, fichas gratis)", "https://ads.microsoft.com", "buscador de compras", "gratis", True, False, "es, en",
      "Mundial", 2, "Mismo catálogo que Google: feeds/catalogo.xml"),
    P("Pinterest (catálogo de productos)", "https://business.pinterest.com", "buscador de compras", "gratis", True, False, "es, en", "Mundial", 1,
      "Pines de producto automáticos desde feeds/catalogo.xml."),
    P("Meta Commerce Manager (catálogo Instagram/Facebook)", "https://business.facebook.com/commerce", "red social", "gratis",
      True, False, "es, en", "Mundial", 2, "Etiquetar productos en publicaciones con el catálogo feeds/catalogo.xml."),
    P("Product Hunt", "https://www.producthunt.com", "directorio", "gratis", True, False, "en", "Mundial", 3,
      "Lanzamiento de la academia o de la Escuela de Mercados un día concreto."),
    P("Reddit (comunidades de inversión)", "https://www.reddit.com", "red social", "gratis", True, False, "en, es", "Mundial", 3,
      "Cuidado: casi todas prohíben autopromoción. Aportar valor con los artículos y enlazar solo donde se permita."),
    P("Medium", "https://medium.com", "red social", "gratis", True, False, "en, es", "Mundial", 2,
      "Republicar los artículos del día (con enlace canónico a valmontco.com)."),
    P("LinkedIn (artículos y boletín)", "https://www.linkedin.com", "red social", "gratis", True, False, "es, en", "Mundial", 2,
      "Artículos educativos con enlace a la biblioteca gratis."),
    P("Quora (respuestas y Espacios)", "https://www.quora.com", "red social", "gratis", True, False, "en, es", "Mundial", 3,
      "Responder preguntas de inversión enlazando artículos."),
    P("Google Search Console", "https://search.google.com/search-console", "buscador de compras", "gratis", True, False, "es, en", "Mundial", 1,
      "Enviar sitemap.xml para que Google lea las páginas de productos y artículos."),
    P("Bing Webmaster Tools", "https://www.bing.com/webmasters", "buscador de compras", "gratis", True, False, "es, en", "Mundial", 2,
      "Enviar sitemap.xml (Bing también alimenta a otros buscadores)."),
]


def key(name_or_url):
    s = (name_or_url or "").lower()
    if s.startswith("http"):
        s = urlparse(s).netloc.replace("www.", "")
    return re.sub(r"[^a-z0-9]+", "", s.split("(")[0])


def known(lst, item):
    keys = {key(x["name"]) for x in lst} | {key(x.get("url", "")) for x in lst}
    return key(item.get("name")) in keys or (item.get("url") and key(item["url"]) in keys)


def merge_seed(data):
    added = 0
    for s in SEED:
        if not known(data["plataformas"], s):
            data["plataformas"].append(dict(s, added=TODAY))
            added += 1
    return added


def gemini_ideas(lst):
    keys = [env(k) for k in ("GEMINI_API_KEY", "GEMINI_API_KEY_2") if env(k)]
    if not keys:
        return [], "falta la clave GEMINI_API_KEY"
    names = ", ".join(x["name"] for x in lst)
    prompt = f"""Valmont & Co. vende libros digitales, guías y cursos en vídeo sobre bolsa e inversión, en español y en inglés.
Ya tenemos esta lista de sitios: {names}.
Propón hasta 5 sitios NUEVOS (que no estén en la lista) donde se pueda vender o promocionar gratis este tipo de producto
(marketplaces de cursos o ebooks, redes de afiliados, directorios, redes sociales, buscadores de compras).
Solo sitios reales que existan hoy y en los que darse de alta sea gratis. Si no estás seguro del coste, pon «verificar».
Responde SOLO con JSON: una lista de objetos con estas claves exactas:
[{{"name": "...", "url": "https://...", "type": "uno de: {' / '.join(TYPES)}", "cost": "gratis / comisión X % / verificar",
  "supports_affiliates": true, "language": "es, en", "markets": "...", "notes": "por qué encaja, en español sencillo"}}]"""
    body = json.dumps({"contents": [{"role": "user", "parts": [{"text": prompt}]}],
                       "generationConfig": {"temperature": 0.5, "responseMimeType": "application/json"}}).encode()
    last = "Gemini no respondió"
    for k in keys:
        for model in gemini_models(k):
            try:
                req = urllib.request.Request(
                    f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent?key={k}",
                    data=body, headers={"Content-Type": "application/json"})
                with urllib.request.urlopen(req, timeout=90) as r:
                    txt = json.loads(r.read())["candidates"][0]["content"]["parts"][0]["text"]
                txt = re.sub(r"^```(?:json)?\s*|\s*```$", "", txt.strip())
                data = json.loads(txt)
                if isinstance(data, dict):
                    data = data.get("plataformas") or data.get("items") or []
                return [x for x in data if isinstance(x, dict)], ""
            except Exception as e:
                last = f"{model}: {str(e)[:120]}"
    return [], last


def clean_idea(x):
    name = re.sub(r"\s+", " ", str(x.get("name") or "")).strip()[:80]
    url = str(x.get("url") or "").strip()[:200]
    if not name or not url.startswith("https://"):
        return None
    typ = str(x.get("type") or "").strip().lower()
    cost = str(x.get("cost") or "verificar").strip()[:140]
    return {"name": name, "url": url, "type": typ if typ in TYPES else "directorio",
            "cost": cost if "verificar" in cost.lower() else cost + " (verificar)",
            "free_to_join": "gratis" in cost.lower(), "supports_affiliates": bool(x.get("supports_affiliates")),
            "language": str(x.get("language") or "")[:40], "markets": str(x.get("markets") or "")[:80], "priority": 3,
            "status": "sugerido", "notes": ("Idea de la IA, comprobar antes de nada. " + str(x.get("notes") or ""))[:300],
            "added": TODAY}


def next_actions(lst, n=5):
    todo = [x for x in lst if x.get("status") == "pendiente" and x.get("free_to_join")]
    todo.sort(key=lambda x: (not x.get("supports_affiliates"), x.get("priority", 3), x["name"]))
    return todo[:n]


def main():
    force = "--forzar" in sys.argv
    only_list = "--solo-lista" in sys.argv
    data = load_json(FILE, {})
    data.setdefault("plataformas", [])
    data.setdefault("_nota", "Estados: pendiente · cuenta creada · publicado · sugerido (idea nueva, por revisar) · descartado. "
                             "Nunca se crean cuentas solas: las das de alta tú cuando quieras.")
    added = merge_seed(data)
    week = NOW.strftime("%G-W%V")
    if only_list:
        save_json(FILE, data)
        log(f"Lista guardada: {len(data['plataformas'])} sitios ({added} nuevos).")
        return 0
    if data.get("last_week") == week and not force:
        log(f"Esta semana ({week}) ya está hecha.")
        save_json(FILE, data)
        return 0

    ideas, why = gemini_ideas(data["plataformas"])
    new = []
    for x in ideas[:5]:
        c = clean_idea(x)
        if c and not known(data["plataformas"], c):
            data["plataformas"].append(c)
            new.append(c)
    if why:
        log(f"Sin ideas nuevas de Gemini: {why}")
    data["last_week"] = week
    data["updated"] = TODAY
    save_json(FILE, data)

    acts = next_actions(data["plataformas"])
    lines = ["🌍 Valmont · ¿Dónde más vender? (resumen semanal)", ""]
    if acts:
        lines.append("Próximas 5 tareas (primero las que tienen afiliados que venden por ti):")
        for i, x in enumerate(acts, 1):
            aff = " · con afiliados" if x.get("supports_affiliates") else ""
            lines.append(f"{i}. {x['name']}{aff} — {x['cost']}\n   {x['url']}\n   {x['notes'][:140]}")
    else:
        lines.append("No quedan sitios gratis pendientes: ¡todo dado de alta!")
    if new:
        lines += ["", "Ideas nuevas de esta semana (por revisar):"] + [f"• {x['name']} — {x['url']}" for x in new]
    st = {}
    for x in data["plataformas"]:
        st[x.get("status", "pendiente")] = st.get(x.get("status", "pendiente"), 0) + 1
    lines += ["", "Estado de la lista: " + " · ".join(f"{k}: {v}" for k, v in sorted(st.items())),
              "Cuando abras cuenta en uno, pídele a Claude que lo marque como «cuenta creada» y saldrá el siguiente."]
    notify("\n".join(lines))
    log(f"Lista: {len(data['plataformas'])} sitios · {len(new)} ideas nuevas · aviso enviado.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
