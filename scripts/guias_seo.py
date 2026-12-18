"""Páginas de búsqueda para EE. UU.: /learn/<slug>/ (inglés) y /aprende/<slug>/ (español).

Lee data/guias_seo.json y data/textos.json y crea páginas rápidas, sin JavaScript, con
datos estructurados (Article + FAQ), enlace al otro idioma (hreflang) y los productos
reales de Valmont con su precio y su botón de pago de Stripe ya existente.
La llama scripts/academy.py al generar la web; devuelve las direcciones para el sitemap.
"""
import html
import json
import os

from common import ROOT, TODAY, load_json
import legal_pages

DIRS = {"en": "learn", "es": "aprende"}
TX = {
    "en": {"home": "Academy", "hub": "Free investing guides", "hubd": "Plain-English guides to start investing in the U.S. Educational content, written by Valmont & Co.",
           "buy": "Buy", "see": "See details", "free": "Download the free intro", "freeh": "Start free",
           "freed": "Not ready to buy? Download a free introduction and try the Valmont method.",
           "recs": "Go deeper with our guides", "faq": "Frequently asked questions", "other": "Leer en español",
           "subs": "Get our free newsletter", "disc": "Educational content. Not personalized financial advice. Investing involves risk of loss.",
           "secure": "Secure payment with Stripe · Instant download", "upd": "Updated", "rel": "Keep reading"},
    "es": {"home": "Academia", "hub": "Guías gratis de inversión", "hubd": "Guías en español para empezar a invertir en Estados Unidos. Contenido educativo de Valmont & Co.",
           "buy": "Comprar", "see": "Ver detalles", "free": "Descarga la introducción gratis", "freeh": "Empieza gratis",
           "freed": "¿Aún no quieres comprar? Descarga una introducción gratis y prueba el método Valmont.",
           "recs": "Profundiza con nuestras guías", "faq": "Preguntas frecuentes", "other": "Read in English",
           "subs": "Recibe el boletín gratis", "disc": "Contenido educativo. No es asesoramiento financiero personalizado. Invertir conlleva riesgo de pérdida.",
           "secure": "Pago seguro con Stripe · Descarga inmediata", "upd": "Actualizado", "rel": "Sigue leyendo"},
}
CSS = """*{box-sizing:border-box}body{margin:0;background:#0b1220;color:#f3efe6;font:17px/1.65 system-ui,-apple-system,Segoe UI,Roboto,sans-serif}
a{color:#e2c27d}header{display:flex;align-items:center;gap:14px;padding:14px clamp(16px,4vw,60px);border-bottom:1px solid rgba(201,164,92,.3);flex-wrap:wrap}
header .brand{display:flex;align-items:center;gap:10px;color:#f3efe6;text-decoration:none;font:700 20px Georgia,serif}header .brand img{width:38px;height:38px;border-radius:50%}
header nav{margin-left:auto;display:flex;gap:18px;font-size:14px;text-transform:uppercase;letter-spacing:1px}header nav a{color:#c8c1b3;text-decoration:none}
.hero{padding:clamp(36px,6vw,90px) clamp(16px,6vw,120px) clamp(24px,4vw,50px);background:linear-gradient(180deg,#0e1830,#0b1220);border-bottom:1px solid rgba(201,164,92,.2)}
.hero h1{font:700 clamp(30px,4vw,56px)/1.15 Georgia,serif;margin:0 0 14px;color:#fff}.hero p{font-size:clamp(17px,1.3vw,21px);max-width:1100px;color:#ddd5c4;margin:0}
.wrap{display:grid;grid-template-columns:minmax(0,1fr) 380px;gap:clamp(24px,4vw,60px);padding:clamp(24px,4vw,60px) clamp(16px,6vw,120px)}
@media(max-width:980px){.wrap{grid-template-columns:1fr}}
h2{font:700 clamp(22px,2vw,30px) Georgia,serif;color:#c9a45c;margin:34px 0 8px}h2:first-child{margin-top:0}
aside{position:sticky;top:20px;align-self:start;display:grid;gap:16px}
.card{background:#111b30;border:1px solid rgba(201,164,92,.35);border-radius:14px;padding:16px;display:grid;grid-template-columns:90px 1fr;gap:14px;align-items:center}
.card img{width:90px;height:120px;object-fit:cover;border-radius:6px}.card h3{font-size:16px;margin:0 0 6px;line-height:1.3;color:#fff}
.card .pr{color:#c9a45c;font-weight:700;margin-bottom:8px}.btn{display:inline-block;background:#c9a45c;color:#0b1220;font-weight:700;padding:10px 16px;border-radius:999px;text-decoration:none;margin:2px 6px 2px 0}
.btn.gh{background:none;color:#e2c27d;border:1px solid #c9a45c}.free{background:linear-gradient(135deg,#1a2744,#111b30);border:1px solid #c9a45c;border-radius:14px;padding:20px}
.free h3{margin:0 0 6px;font:700 20px Georgia,serif;color:#c9a45c}.muted{color:#a9a294;font-size:14px}details{border-bottom:1px solid rgba(201,164,92,.2);padding:12px 0}
summary{cursor:pointer;font-weight:700;color:#fff}.grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(300px,1fr));gap:18px;padding:clamp(24px,4vw,60px) clamp(16px,6vw,120px)}
.tile{background:#111b30;border:1px solid rgba(201,164,92,.3);border-radius:14px;padding:22px;text-decoration:none;color:#f3efe6}.tile h3{font:700 21px Georgia,serif;color:#c9a45c;margin:0 0 8px}
.rel{padding-left:20px}.rel li{margin:0 0 12px}
footer{padding:28px clamp(16px,6vw,120px);border-top:1px solid rgba(201,164,92,.25);color:#a9a294;font-size:13px;text-align:center}"""


def _e(x):
    return html.escape(str(x or ""), quote=True)


def _head(lang, title, desc, url, alt_url, ld):
    alt_lang = "es" if lang == "en" else "en"
    lds = "".join('<script type="application/ld+json">' + json.dumps(x, ensure_ascii=False).replace("</", "<\\/") + "</script>" for x in ld)
    alts = (f'<link rel="alternate" hreflang="{lang}-us" href="{url}"><link rel="alternate" hreflang="{alt_lang}-us" href="{alt_url}">'
            f'<link rel="alternate" hreflang="x-default" href="{url if lang == "en" else alt_url}">') if alt_url else ""
    return (f'<!doctype html><html lang="{lang}"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">'
            f'<title>{_e(title)} · Valmont &amp; Co.</title><meta name="description" content="{_e(desc)}"><link rel="canonical" href="{url}">{alts}'
            f'<meta property="og:title" content="{_e(title)}"><meta property="og:description" content="{_e(desc)}"><meta property="og:url" content="{url}">'
            f'<meta property="og:type" content="article"><meta property="og:image" content="https://valmontco.com/assets/og.jpg">'
            f'<link rel="icon" type="image/png" href="/assets/brand/vc-seal-96.png">{lds}<style>{CSS}</style></head><body>')


def _header(lang, site, other_url):
    t = TX[lang]
    o = f'<a href="{other_url}" hreflang="{"es" if lang == "en" else "en"}">{t["other"]}</a>' if other_url else ""
    return (f'<header><a class="brand" href="{site}/"><img src="/assets/brand/vc-seal-96.png" alt="Valmont &amp; Co.">Valmont &amp; Co.</a>'
            f'<nav><a href="{site}/{DIRS[lang]}/">{t["hub"]}</a><a href="{site}/?lang={lang}">{t["home"]}</a>{o}</nav></header>')


def _footer(lang):
    return (f'<footer><p>{TX[lang]["disc"]}</p><p>Valmont &amp; Co. · Community16 LLC · 500 4th St NW, Suite 102 #1327, Albuquerque, NM 87102, USA · '
            f'info@valmontco.com · +1 505 437 5675</p>' + legal_pages.footer_links(lang) + '</footer><script src="/assets/chat.js" defer></script></body></html>\n')


def _title(p, tx, lang):
    t = tx.get(p["id"], {})
    return t.get("title_" + lang) or p["title"]


def _ligera(rel):
    """En la tarjeta se enseña la WebP ligera (unos 80 KB) si existe junto a la portada PNG/JPG
    (1-1,7 MB). La original se queda para Google Merchant y las redes. academy.webp_of la crea."""
    if rel and rel.lower().endswith((".png", ".jpg", ".jpeg")):
        w = rel.rsplit(".", 1)[0] + ".webp"
        if os.path.exists(os.path.join(ROOT, w)):
            return w
    return rel


def _card(p, tx, lang, site):
    t = TX[lang]
    img = f'<img src="/{_e(_ligera(p["images"][0]))}" alt="{_e(_title(p, tx, lang))}" loading="lazy" decoding="async">' if p.get("images") else '<span></span>'
    page = f'{site}/p/{p["id"]}/'
    price = f'<div class="pr">${p["price_usd"]:.2f} USD</div>' if p.get("price_usd", 0) > 0 else ""
    if p.get("pay_url") and p.get("price_usd", 0) > 0:
        act = f'<a class="btn" href="{_e(p["pay_url"])}" rel="nofollow">{t["buy"]} · ${p["price_usd"]:.2f}</a><a class="btn gh" href="{page}">{t["see"]}</a>'
    else:
        act = f'<a class="btn" href="{page}">{t["see"]}</a>'
    return f'<div class="card">{img}<div><h3>{_e(_title(p, tx, lang))}</h3>{price}{act}</div></div>'


def build(db, site):
    cfg = load_json("guias_seo.json", {"guias": []})
    tx = load_json("textos.json", {})
    urls = []
    hubs = {"en": [], "es": []}
    por_id = {g.get("id"): g for g in cfg.get("guias", []) if g.get("id")}
    for g in cfg.get("guias", []):
        for lang in ("en", "es"):
            d = g.get(lang)
            if not d:
                continue
            other = g.get("es" if lang == "en" else "en")
            url = f'{site}/{DIRS[lang]}/{d["slug"]}/'
            alt_url = f'{site}/{DIRS["es" if lang == "en" else "en"]}/{other["slug"]}/' if other else ""
            t = TX[lang]
            ld = [{"@context": "https://schema.org", "@type": "Article", "headline": d["title"], "description": d["desc"], "inLanguage": lang,
                   "dateModified": TODAY, "mainEntityOfPage": url, "image": f"{site}/assets/og.jpg",
                   "author": {"@type": "Organization", "name": "Valmont & Co."},
                   "publisher": {"@type": "Organization", "name": "Valmont & Co.", "logo": {"@type": "ImageObject", "url": f"{site}/assets/logo-512.jpg"}}},
                  {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
                      {"@type": "Question", "name": f["q"], "acceptedAnswer": {"@type": "Answer", "text": f["a"]}} for f in d.get("faq", [])]}]
            body = "".join(f'<h2>{_e(s["h"])}</h2><p>{_e(s["p"])}</p>' for s in d.get("sections", []))
            rel = ""
            for rid in g.get("related", []):
                rd = por_id.get(rid, {}).get(lang)
                if rd:
                    rel += f'<li><a href="{site}/{DIRS[lang]}/{rd["slug"]}/">{_e(rd["h1"])}</a><br><span class="muted">{_e(rd["desc"])}</span></li>'
            if rel:
                body += f'<h2>{t["rel"]}</h2><ul class="rel">{rel}</ul>'
            faq = "".join(f'<details><summary>{_e(f["q"])}</summary><p>{_e(f["a"])}</p></details>' for f in d.get("faq", []))
            cards = "".join(_card(db[i], tx, lang, site) for i in d.get("products", []) if i in db and not db[i].get("hidden"))
            fp = db.get(d.get("free", ""))
            free = ""
            if fp:
                furl = fp.get("free_url") or f'{site}/#/p/{fp["id"]}'
                free = (f'<div class="free"><h3>{t["freeh"]}</h3><p class="muted">{t["freed"]}</p>'
                        f'<a class="btn" href="{_e(furl)}" target="_blank" rel="noopener">{t["free"]}</a>'
                        f'<p class="muted"><a href="{site}/?lang={lang}#/s/subs">{t["subs"]} →</a></p></div>')
            page = (_head(lang, d["title"], d["desc"], url, alt_url, ld) + _header(lang, site, alt_url) +
                    f'<section class="hero"><h1>{_e(d["h1"])}</h1><p>{_e(d["intro"])}</p><p class="muted">{t["upd"]}: {TODAY}</p></section>'
                    f'<div class="wrap"><article>{body}<h2>{t["faq"]}</h2>{faq}<p class="muted">{t["disc"]}</p></article>'
                    f'<aside>{free}<h2>{t["recs"]}</h2>{cards}<p class="muted">{t["secure"]}</p></aside></div>' + _footer(lang))
            out = os.path.join(ROOT, DIRS[lang], d["slug"])
            os.makedirs(out, exist_ok=True)
            with open(os.path.join(out, "index.html"), "w", encoding="utf-8") as f:
                f.write(page)
            urls.append(url)
            hubs[lang].append((url, d))
    for lang, items in hubs.items():
        if not items:
            continue
        t = TX[lang]
        url = f"{site}/{DIRS[lang]}/"
        other = f'{site}/{DIRS["es" if lang == "en" else "en"]}/'
        tiles = "".join(f'<a class="tile" href="{u}"><h3>{_e(d["h1"])}</h3><p>{_e(d["desc"])}</p></a>' for u, d in items)
        page = (_head(lang, t["hub"], t["hubd"], url, other, [{"@context": "https://schema.org", "@type": "CollectionPage", "name": t["hub"], "description": t["hubd"], "url": url, "inLanguage": lang, "publisher": {"@type": "Organization", "name": "Valmont & Co.", "url": site}, "mainEntity": {"@type": "ItemList", "itemListElement": [{"@type": "ListItem", "position": k + 1, "url": u, "name": g["h1"]} for k, (u, g) in enumerate(items)]}}]) + _header(lang, site, other) +
                f'<section class="hero"><h1>{t["hub"]}</h1><p>{_e(t["hubd"])}</p></section><div class="grid">{tiles}</div>' + _footer(lang))
        os.makedirs(os.path.join(ROOT, DIRS[lang]), exist_ok=True)
        with open(os.path.join(ROOT, DIRS[lang], "index.html"), "w", encoding="utf-8") as f:
            f.write(page)
        urls.append(url)
    return urls
