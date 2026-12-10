# -*- coding: utf-8 -*-
"""Bloques seguros que los motores de Bóveda añaden a los artículos (migas de pan, «sigue leyendo» y llamada a la acción).

Lo usan dos sitios, con el mismo resultado: scripts/web_diaria.py (al regenerar los artículos) y los motores (al aplicarlo en seguida).
Es idempotente: si el bloque ya existe lo reemplaza. Solo lee data/live_*.json de ESTE repositorio. No toca precios ni pagos.
"""
import html
import json
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE = "https://valmontco.com"
BOX = ('style="border:1px solid rgba(201,164,92,.35);background:#111a2e;padding:18px 22px;margin:28px 0;border-radius:10px;max-width:110ch"')
ROT = {"es": {"inicio": "Inicio", "arts": "Artículos", "rel": "Sigue leyendo", "cta": "Siguiente paso"},
       "en": {"inicio": "Home", "arts": "Articles", "rel": "Keep reading", "cta": "Next step"}}


def _cargar(nombre):
    try:
        with open(os.path.join(ROOT, "data", nombre), encoding="utf-8") as f:
            return json.load(f)
    except (OSError, ValueError):
        return {}


def migas_ld(slug, lang, titulo):
    r = ROT[lang]
    base = SITE + "/articulos/" + slug + "/" + ("en/" if lang == "en" else "")
    return {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": 1, "name": r["inicio"], "item": SITE + "/"},
        {"@type": "ListItem", "position": 2, "name": r["arts"], "item": SITE + "/articulos/"},
        {"@type": "ListItem", "position": 3, "name": titulo, "item": base}]}


def _reemplaza(h, marca, bloque, antes_de):
    ini, fin = "<!--bv:%s-->" % marca, "<!--/bv:%s-->" % marca
    h = re.sub(re.escape(ini) + r".*?" + re.escape(fin), "", h, flags=re.S)
    if not bloque:
        return h
    pos = h.find(antes_de)
    if pos < 0:
        return h
    return h[:pos] + ini + bloque + fin + h[pos:]


def inyectar(h, slug, lang, quitar=()):
    """Devuelve la página con migas de pan, enlaces relacionados y llamada a la acción (según existan los datos)."""
    if "</article>" not in h or "</head>" not in h:
        return h
    tit = re.search(r"(?is)<h1[^>]*>(.*?)</h1>", h)
    titulo = html.unescape(re.sub(r"<[^>]+>", "", tit.group(1))).strip() if tit else slug
    r = ROT[lang]
    # migas de pan (JSON-LD)
    bc = ""
    if "migas" not in quitar:
        bc = '<script type="application/ld+json">%s</script>' % json.dumps(migas_ld(slug, lang, titulo), ensure_ascii=False).replace("</", "<\\/")
    h = _reemplaza(h, "migas", bc, "</head>")
    # «sigue leyendo»
    rel = ""
    items = (_cargar("live_relacionados.json").get(slug) or {}).get(lang) or []
    if items and "rel" not in quitar:
        li = "".join('<li><a href="%s">%s</a></li>' % (html.escape(i["url"], quote=True), html.escape(i["t"])) for i in items[:4])
        rel = '<aside %s><h2 style="margin-top:0">%s</h2><ul>%s</ul></aside>' % (BOX, r["rel"], li)
    h = _reemplaza(h, "rel", rel, "</article>")
    # llamada a la acción hacia un producto de la propia marca
    cta = ""
    c = (_cargar("live_cta.json").get(slug) or {}).get(lang)
    if c and "cta" not in quitar:
        cta = ('<aside %s><h2 style="margin-top:0">%s</h2><p>%s</p><p><a class="btn" href="%s">%s →</a></p></aside>' % (
            BOX, html.escape(c.get("t", r["cta"])), html.escape(c.get("txt", "")), html.escape(c["url"], quote=True), html.escape(c.get("btn", "Ver"))))
    h = _reemplaza(h, "cta", cta, "</article>")
    return h
