#!/usr/bin/env python3
"""
Valmont & Co. — Motor de la academia (todo automático, solo Python estándar).

Cada ejecución hace, en este orden:
  1. COPIA DE SHOPIFY: mientras Shopify siga abierto, lee todos los libros, guías y cursos de
     valmontco.com (títulos, textos, precios y fotos) y los guarda en la web nueva. Las fotos se
     copian a la web, así que al cerrar Shopify no se pierde nada.
  2. COBROS: crea en Stripe un enlace de pago para cada producto que ya tenga su archivo de descarga.
     Al pagar, Stripe le enseña al cliente su botón de descarga y le manda el recibo.
     (Los enlaces de descarga van en el secreto VALMONT_DOWNLOADS, nunca en el repositorio público.)
  3. VENTAS: mira las ventas nuevas en Stripe y te avisa por Telegram.
  4. WEB: genera el catálogo, una página por producto (para Google) y el mapa del sitio.
  5. VIGILANTE: revisa que no falten fotos, precios ni enlaces y corrige lo que puede.
"""

import html
import json
import os
import re
import sys
import urllib.request

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import DATA, ROOT, TODAY, env, load_json, notify, request, save_json, slug, stripe  # noqa: E402
import legal_pages  # noqa: E402

CFG = load_json("config.json", {})
SITE = CFG.get("site_url", "https://valmontco.com").rstrip("/")
SHOP = CFG.get("shopify_url", "https://www.valmontco.com").rstrip("/")
IMG_DIR = os.path.join(ROOT, "assets", "img")


def log(m):
    print(f"[academia] {m}", flush=True)


# ------------------------------------------------------------------ 1. Copia desde Shopify
def detect_lang(title, handle, body):
    t = f"{title} {handle}".lower()
    en_marks = ("versión en inglés", "version en ingles", "english version", "english edition", "edición en inglés",
                "edicion en ingles", "english-version", "english-edition", "-en-", "(en)")
    es_marks = ("versión en español", "version en espanol", "spanish version", "spanish edition", "edición en español",
                "edicion en espanol", "spanish-version", "spanish-edition", "version-espanol", "(es)")
    if any(m in t for m in en_marks):
        return "en"
    if any(m in t for m in es_marks):
        return "es"
    if re.search(r"\b(spanish|español|espanol)\b", t):
        return "es"
    if re.search(r"\b(english|inglés|ingles)\b", t):
        return "en"
    text = re.sub(r"<[^>]+>", " ", body or "").lower()
    es = len(re.findall(r"\b(el|la|los|las|de|que|para|con|una|inversión|mercado)\b", text))
    en = len(re.findall(r"\b(the|and|of|to|for|with|your|investment|market)\b", text))
    return "es" if es >= en else "en"


def detect_kind(ptype, title, price):
    t = f"{ptype} {title}".lower()
    if price <= 0:
        return "free"
    if any(w in t for w in ("curso", "course", "masterclass", "clase")):
        return "course"
    if any(w in t for w in ("guía", "guia", "guide")):
        return "guide"
    if any(w in t for w in ("suscrip", "subscription", "membres")):
        return "subscription"
    return "book"


ALLOWED = {"p", "br", "strong", "b", "em", "i", "ul", "ol", "li", "h2", "h3", "h4", "blockquote"}


def clean_html(raw):
    raw = re.sub(r"(?is)<(script|style|iframe|object)[^>]*>.*?</\1>", "", raw or "")
    raw = re.sub(r"(?i)<h1", "<h2", raw).replace("</h1>", "</h2>")

    def keep(m):
        tag = m.group(2).lower()
        return f"<{m.group(1)}{tag}>" if tag in ALLOWED else " "
    raw = re.sub(r"<(/?)([a-zA-Z0-9]+)[^>]*>", keep, raw)
    raw = re.sub(r"\s+", " ", raw)
    return raw.strip()


def webp_of(rel):
    """Versión WebP ligera de una portada para mostrar en la web. La PNG/JPG original se queda
    para Google Merchant y las redes. Si la WebP falta y hay Pillow, la crea (máx. 1400 px)."""
    if not rel or not rel.lower().endswith((".png", ".jpg", ".jpeg")):
        return rel
    w = rel.rsplit(".", 1)[0] + ".webp"
    src, dst = os.path.join(ROOT, rel), os.path.join(ROOT, w)
    if not os.path.exists(dst) and os.path.exists(src):
        try:
            from PIL import Image
            im = Image.open(src)
            im = im.convert("RGBA" if (im.mode in ("RGBA", "LA") or "transparency" in im.info) else "RGB")
            im.thumbnail((1400, 1400))
            im.save(dst, "WEBP", quality=82, method=6)
        except Exception as ex:
            print("webp: no se pudo crear", w, ex)
            try:
                os.remove(dst)
            except OSError:
                pass
            return rel
    return w if os.path.exists(dst) else rel


def fetch_image(url, handle, i):
    os.makedirs(IMG_DIR, exist_ok=True)
    ext = url.split("?")[0].rsplit(".", 1)[-1].lower()
    ext = ext if ext in ("jpg", "jpeg", "png", "webp", "gif") else "jpg"
    name = f"{handle}-{i}.{ext}"
    path = os.path.join(IMG_DIR, name)
    if not os.path.exists(path):
        req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
        with urllib.request.urlopen(req, timeout=60) as r, open(path, "wb") as f:
            f.write(r.read())
    return f"assets/img/{name}"


def sync_shopify(db):
    if not CFG.get("sync_from_shopify", True):
        return
    page, seen = 1, 0
    while page < 20:
        try:
            data = request(f"{SHOP}/products.json?limit=250&page={page}", timeout=60)
        except Exception as e:
            log(f"Shopify no responde ({str(e)[:80]}); sigo con lo que ya tengo.")
            return
        items = data.get("products", [])
        if not items:
            break
        for sp in items:
            seen += 1
            h = sp["handle"]
            v = (sp.get("variants") or [{}])[0]
            price = float(v.get("price") or 0)
            old = db.get(h, {})
            p = {
                **old,
                "id": h,
                "title": sp["title"].strip(),
                "type_shop": sp.get("product_type", ""),
                "kind": old.get("kind_fixed") or detect_kind(sp.get("product_type", ""), sp["title"], price),
                "lang": old.get("lang_fixed") or detect_lang(sp["title"], h, sp.get("body_html")),
                "price_usd": price,
                "compare_usd": float(v.get("compare_at_price") or 0) or None,
                "body": clean_html(sp.get("body_html")),
                "tags": sp.get("tags", []) if isinstance(sp.get("tags"), list) else
                [t.strip() for t in str(sp.get("tags", "")).split(",") if t.strip()],
                "updated": TODAY,
            }
            imgs = []
            for i, im in enumerate((sp.get("images") or [])[:6]):
                try:
                    imgs.append(fetch_image(im["src"], h, i))
                except Exception as e:
                    log(f"No pude copiar una foto de {h}: {str(e)[:60]}")
            if imgs:
                p["images"] = imgs
            db[h] = p
        page += 1
    log(f"Leídos de Shopify: {seen} productos.")


# ------------------------------------------------------------------ 2. Enlaces de pago de Stripe
def downloads():
    """Enlaces de descarga por producto: el secreto VALMONT_DOWNLOADS y/o el archivo data/downloads.json
    (id del producto → enlace de Google Drive «cualquiera con el enlace»). Si un producto aparece en los dos, manda el secreto."""
    out = {}
    try:
        f = load_json("downloads.json", {})
        out.update({k: v for k, v in f.items() if not k.startswith("_") and isinstance(v, str) and v.startswith("http")})
    except Exception:
        log("data/downloads.json no es un JSON válido.")
    try:
        out.update(json.loads(env("VALMONT_DOWNLOADS") or "{}"))
    except Exception:
        log("El secreto VALMONT_DOWNLOADS no es un JSON válido.")
    return out


def make_links(db):
    if not env("STRIPE_SECRET_KEY"):
        log("Falta STRIPE_SECRET_KEY: los productos se ven pero aún no se pueden comprar.")
        return
    dl = downloads()
    for p in db.values():
        if p.get("hidden") or p["kind"] in ("free", "subscription") or p["price_usd"] <= 0:
            continue
        url = dl.get(p["id"])
        if not url:
            p.pop("pay_url", None)  # sin archivo no se vende: así nadie paga sin recibirlo
            continue
        cents = int(round(p["price_usd"] * 100))
        sig = f"{cents}|{url}"
        if p.get("pay_url") and p.get("pay_sig") == sig:
            continue
        try:
            if p.get("pay_id"):
                stripe(f"/payment_links/{p['pay_id']}", {"active": "false"})
            if not p.get("stripe_product"):
                prod = stripe("/products", {"name": p["title"][:250], "metadata[valmont_id]": p["id"]})
                p["stripe_product"] = prod["id"]
            price = stripe("/prices", {"product": p["stripe_product"], "unit_amount": cents, "currency": "usd"})
            es = p["lang"] == "es"
            msg = (f"¡Gracias por tu compra! Descarga aquí «{p['title'][:80]}»: {url}  — "
                   f"Guarda este enlace. Recibirás también el recibo por correo.") if es else \
                  (f"Thank you for your purchase! Download «{p['title'][:80]}» here: {url}  — "
                   f"Keep this link. Your receipt is on its way by email.")
            link = stripe("/payment_links", {
                "line_items[0][price]": price["id"], "line_items[0][quantity]": 1,
                "metadata[valmont_id]": p["id"], "allow_promotion_codes": "true",
                "after_completion[type]": "hosted_confirmation",
                "after_completion[hosted_confirmation][custom_message]": msg[:500],
                "customer_creation": "always",
            })
            p.update(pay_url=link["url"], pay_id=link["id"], pay_sig=sig)
            log(f"Enlace de pago listo: {p['id']}")
        except Exception as e:
            log(f"Stripe falló con {p['id']}: {str(e)[:150]}")


# ------------------------------------------------------------------ 3. Ventas nuevas
def check_sales(db):
    if not env("STRIPE_SECRET_KEY"):
        return
    st = load_json("sales_state.json", {"seen": [], "total_usd": 0, "count": 0})
    by_link = {p.get("pay_id"): p for p in db.values() if p.get("pay_id")}
    try:
        sess = stripe("/checkout/sessions?limit=50&status=complete").get("data", [])
    except Exception as e:
        log(f"No pude leer las ventas: {str(e)[:100]}")
        return
    new = []
    for s in sess:
        if s["id"] in st["seen"] or s.get("payment_status") != "paid":
            continue
        p = by_link.get(s.get("payment_link"))
        if not p:
            continue
        st["seen"].append(s["id"])
        amt = (s.get("amount_total") or 0) / 100
        st["total_usd"] = round(st["total_usd"] + amt, 2)
        st["count"] += 1
        p["sales"] = p.get("sales", 0) + 1
        new.append(f"• {p['title'][:70]} — ${amt:.2f}")
    st["seen"] = st["seen"][-500:]
    save_json("sales_state.json", st)
    if new:
        notify("💰 Valmont & Co. — venta nueva:\n" + "\n".join(new) +
               f"\n\nTotal acumulado: {st['count']} ventas · ${st['total_usd']:.2f}")


# ------------------------------------------------------------------ 4. Web
KIND_ES = {"book": "Libro digital", "guide": "Guía", "course": "Curso en vídeo", "free": "Gratis", "subscription": "Suscripción"}
KIND_EN = {"book": "Digital book", "guide": "Guide", "course": "Video course", "free": "Free", "subscription": "Subscription"}


PAGE_CSS = """:root{--bg:#0b1220;--card:#111a2e;--line:#1f2b45;--gold:#c9a45c;--gold2:#e6c98a;--txt:#e9edf5;--mut:#93a0b8}
*{box-sizing:border-box}html,body{margin:0;background:var(--bg);color:var(--txt);font:16px/1.6 -apple-system,"Segoe UI",Roboto,Helvetica,Arial,sans-serif}
a{color:var(--gold2);text-decoration:none}img{max-width:100%;display:block}
.top{display:flex;align-items:center;gap:16px;padding:12px clamp(16px,3vw,56px);border-bottom:1px solid var(--line);background:rgba(11,18,32,.96);flex-wrap:wrap}
.brand{display:flex;align-items:center;gap:10px;color:var(--txt);font:600 21px Georgia,serif}.brand em{color:var(--gold);font-style:normal}.brand img{width:40px;height:40px;border-radius:50%}
.top nav{display:flex;gap:18px;flex:1;justify-content:flex-end;flex-wrap:wrap}.top nav a{color:var(--mut);font-size:14px;text-transform:uppercase;letter-spacing:1px}
main{width:100%;padding:clamp(20px,3vw,56px) clamp(16px,4vw,72px);display:grid;grid-template-columns:minmax(260px,.9fr) 1.1fr;gap:clamp(24px,4vw,72px);align-items:start}
.gal{display:grid;gap:12px}.gal img{width:100%;border:1px solid var(--line);background:#0e1628}
.tag{display:inline-block;font-size:12px;letter-spacing:2px;text-transform:uppercase;color:var(--gold);border:1px solid var(--gold);padding:2px 8px}
h1{font:600 clamp(28px,3.4vw,52px)/1.15 Georgia,serif;margin:12px 0 14px}
.price{font:600 clamp(26px,2.4vw,36px) Georgia,serif;color:var(--gold2);margin:0 0 18px}.price s{color:var(--mut);font-size:.6em;font-weight:400;margin-right:8px}
.btn{display:inline-block;background:var(--gold);color:#111;padding:14px 26px;font-weight:700;letter-spacing:.5px;border:1px solid var(--gold);margin:4px 8px 4px 0}.btn:hover{background:var(--gold2)}
.btn.ghost{background:none;color:var(--gold2)}.btn.off{background:#26324d;border-color:#26324d;color:var(--mut)}
.muted{color:var(--mut);font-size:14px}
.body{margin-top:28px;padding-top:22px;border-top:1px solid var(--line);color:#cfd6e4;font-size:17px}.body h2,.body h3{font-family:Georgia,serif;color:var(--gold2)}
footer{border-top:1px solid var(--line);color:var(--mut);text-align:center;padding:28px 20px;font-size:13px}
@media(max-width:860px){main{grid-template-columns:1fr}.gal{min-width:0;grid-auto-flow:column;grid-auto-columns:58%;overflow-x:auto;scroll-snap-type:x mandatory;padding-bottom:6px}.gal img{scroll-snap-align:start}}"""

PAGE_TXT = {
    "es": {"buy": "Comprar", "free": "Descargar gratis", "soon": "Muy pronto", "see": "Ver en la academia",
           "instant": "Descarga inmediata · Pago seguro con Stripe", "home": "Academia",
           "refund": "¿El archivo no funciona o no te llega? Escríbenos en 14 días y lo solucionamos o te devolvemos el dinero.",
           "refund_l": "Política de devoluciones", "refund_u": "/legal/#refunds", "lib": "Biblioteca gratis", "arts": "Artículos",
           "disc": "Contenido educativo. No es asesoramiento financiero personalizado. Invertir conlleva riesgo de pérdida."},
    "en": {"buy": "Buy", "free": "Free download", "soon": "Coming soon", "see": "View in the academy",
           "instant": "Instant download · Secure payment with Stripe", "home": "Academy",
           "refund": "File not working or didn't arrive? Contact us within 14 days and we'll fix it or refund you.",
           "refund_l": "Refund policy", "refund_u": "/legal/en/#refunds", "lib": "Free library", "arts": "Articles",
           "disc": "Educational content. Not personalised financial advice. Investing involves risk of loss."},
}


_EXTRAS = {}


def extras_motores(p, lang):
    """FAQ verdadera (FAQPage) y enlaces internos «Sigue aprendiendo» que preparan los motores del equipo Bóveda.
    Lee data/faq_productos.json y data/enlaces_internos.json; si no existen, la ficha queda igual que antes."""
    if not _EXTRAS:
        _EXTRAS["faq"] = load_json("faq_productos.json", {}) or {}
        _EXTRAS["rel"] = load_json("enlaces_internos.json", {}) or {}
        _EXTRAS["x"] = load_json("cross_sell.json", {}) or {}
        # Títulos reales de las fichas publicadas (catalog.json se guarda antes de escribir las fichas):
        # el enlace «Sigue aprendiendo» enseña el nombre del libro y nunca apunta a una ficha oculta.
        _EXTRAS["t"] = {x.get("id"): x.get("title") for x in (load_json("catalog.json", {}) or {}).get("products", []) if x.get("id")}
    e = lambda x: html.escape(str(x or ""), quote=True)
    out_html, out_ld = "", ""
    f = _EXTRAS["faq"].get(p["id"])
    if f and f.get("qa"):
        out_html += '<h2 style="font-family:Georgia,serif;color:#e6c98a">%s</h2>' % ("Preguntas frecuentes" if lang == "es" else "Frequently asked questions")
        out_html += "".join('<details><summary><b>%s</b></summary><p>%s</p></details>' % (e(q), e(a)) for q, a in f["qa"])
        out_ld = '<script type="application/ld+json">%s</script>' % json.dumps({"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
            {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in f["qa"]]}, ensure_ascii=False).replace("</", "<\\/")
    r = _EXTRAS["rel"].get(p["id"]) or {}
    links = [(x[lang][0], x[lang][1]) for x in r.get("temas", [])]
    tit = _EXTRAS.get("t") or {}
    links += [("/p/%s/" % i, tit.get(i) or i.replace("-", " ").capitalize()[:60])
              for i in (_EXTRAS["x"].get(p["id"]) or []) if not tit or i in tit][:2]
    if links:
        out_html += '<h2 style="font-family:Georgia,serif;color:#e6c98a">%s</h2><ul>%s</ul>' % (
            "Sigue aprendiendo" if lang == "es" else "Keep learning", "".join('<li><a href="%s">%s</a></li>' % (e(u), e(t)) for u, t in links))
    return out_html, out_ld


def meta_desc(body, limit=155):
    """Descripción para Google de una ficha /p/: el texto real del producto, sin cortar palabras.
    Los títulos y puntos de lista que no acaban en punto llevan uno, para que no se peguen a la frase
    siguiente; se corta en la última frase completa que quepa en `limit` si deja al menos 100 caracteres (si no, en una palabra, con «…»)."""
    t = re.sub(r"</(?:h[1-6]|p|li|div|ul|ol|blockquote)>|<br\s*/?>", " \x00 ", body or "", flags=re.I)
    t = html.unescape(re.sub(r"<[^>]+>", " ", t))
    parts = [re.sub(r"\s+", " ", x).strip() for x in t.split("\x00")]
    parts = [x if x[-1] in ".!?:;…" else x + "." for x in parts if x]
    text = re.sub(r"\s+([,.;:!?])", r"\1", " ".join(parts)).strip()
    if len(text) <= limit:
        return text
    head = text[:limit + 1]
    ends = [m.end() for m in re.finditer(r"[.!?…](?=\s)", head)]
    if ends and ends[-1] >= 100:
        return head[:ends[-1]].strip()
    cut = text[:limit - 1].rsplit(" ", 1)[0].rstrip(" ,;:—–-(«\"")
    return cut + "…"


def page_html(p):
    """Página real de producto (para Google y Merchant Center): foto, precio, descripción y botón de compra."""
    e = lambda x: html.escape(str(x or ""), quote=True)
    lang = p["lang"] if p.get("lang") in ("es", "en") else "es"
    tx = PAGE_TXT[lang]
    title = e(p["title"])
    # Título corto solo para Google (data/titulos_fichas.json): el nombre del producto, el h1, og:title,
    # los datos de producto y el feed de Merchant siguen igual. Con la marca detrás si cabe en 65 caracteres.
    corto = ((load_json("titulos_fichas.json", {}) or {}).get("titulos") or {}).get(p["id"])
    title_tag = (e(corto) + (" · Valmont &amp; Co." if len(corto) + 16 <= 65 else "")) if corto else f"{title} · Valmont &amp; Co."
    plain_body = re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", p.get("body", "")))).strip()
    desc = e(meta_desc(p.get("body", "")))
    img = f"{SITE}/{p['images'][0]}" if p.get("images") else f"{SITE}/assets/og.jpg"
    url = f"{SITE}/p/{p['id']}/"
    acad = f"{SITE}/#/p/{p['id']}"
    kind = (KIND_ES if lang == "es" else KIND_EN).get(p["kind"], "")
    ld = {"@context": "https://schema.org", "@type": "Product", "name": p["title"], "image": [f"{SITE}/{i}" for i in p.get("images") or []] or [img],
          "description": plain_body[:5000] or p["title"], "sku": p["id"], "category": kind, "inLanguage": lang, "url": url,
          "brand": {"@type": "Brand", "name": "Valmont & Co."}}
    paid = p.get("price_usd", 0) > 0 and p["kind"] != "subscription"
    if paid:
        ld["offers"] = {"@type": "Offer", "price": f"{p['price_usd']:.2f}", "priceCurrency": "USD",
                        "availability": "https://schema.org/InStock", "url": url,
                        "seller": {"@type": "Organization", "name": "Valmont & Co."}}
    if p["kind"] == "free":
        act = (f'<a class="btn" target="_blank" rel="noopener" href="{e(p["free_url"])}">{tx["free"]}</a>' if p.get("free_url")
               else f'<a class="btn" href="{acad}">{tx["free"]}</a>')
    elif paid and p.get("pay_url"):
        act = f'<a class="btn" href="{e(p["pay_url"])}">{tx["buy"]} · ${p["price_usd"]:.2f}</a>'
    elif paid:
        act = f'<span class="btn off">{tx["soon"]}</span>'
    else:
        act = ""
    act += f'<a class="btn ghost" href="{acad}">{tx["see"]} →</a>'
    if paid:
        act += f'<p class="muted">{tx["instant"]}</p>'
        if p.get("pay_url"):  # política real de /legal/ junto al botón de compra (motor checkout_friccion)
            act += f'<p class="muted refund">{tx["refund"]} <a href="{tx["refund_u"]}">{tx["refund_l"]} →</a></p>'
    price = ""
    if p.get("price_usd", 0) > 0:
        old = f"<s>${p['compare_usd']:.2f}</s>" if p.get("compare_usd") else ""
        price = f'<div class="price">{old}${p["price_usd"]:.2f} USD</div>'
    lazy = ' loading="lazy"'
    gal = "".join(f'<img src="/{e(i)}" alt="{title}"{lazy if n else ""}>' for n, i in enumerate([webp_of(x) for x in (p.get("images") or [])[:6]]))
    ld_txt = json.dumps(ld, ensure_ascii=False).replace("</", "<\\/")
    extra_html, extra_ld = extras_motores(p, lang)
    other = PAIRS.get(p["id"])  # la misma obra en el otro idioma
    alt = ""
    if other:
        o_lang = "es" if lang == "en" else "en"
        alt = (f'<link rel="alternate" hreflang="{lang}" href="{url}">'
               f'<link rel="alternate" hreflang="{o_lang}" href="{SITE}/p/{other}/">')
        act += f'<p><a href="{SITE}/p/{other}/" hreflang="{o_lang}">{"Read it in Spanish →" if lang == "en" else "Léelo en inglés →"}</a></p>'
    return f"""<!doctype html><html lang="{lang}"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{title_tag}</title><meta name="description" content="{desc}">
<link rel="canonical" href="{url}">{alt}
<meta property="og:title" content="{title}"><meta property="og:description" content="{desc}"><meta property="og:image" content="{e(img)}">
<meta property="og:type" content="product"><meta property="og:url" content="{url}">
<link rel="icon" type="image/png" href="/assets/brand/vc-seal-96.png">
<script type="application/ld+json">{ld_txt}</script>{extra_ld}
<style>{PAGE_CSS}</style></head><body>
<header class="top"><a class="brand" href="{SITE}/"><img src="/assets/brand/vc-seal-96.png" alt="Valmont &amp; Co."><span>Valmont <em>&amp;</em> Co.</span></a>
<nav><a href="{SITE}/">{tx["home"]}</a><a href="{SITE}/#/s/free">{tx["lib"]}</a><a href="{SITE}/#/articulos">{tx["arts"]}</a></nav></header>
<main><div class="gal">{gal or '<img src="/assets/og.jpg" alt="Valmont &amp; Co.">'}</div>
<div class="info"><span class="tag">{e(kind)} · {"ES" if p["kind"] == "course" else lang.upper()}</span><h1>{title}</h1>{price}{act}
<div class="body">{p.get("body", "")}{extra_html}</div><p class="muted">{tx["disc"]}</p></div></main>
<footer><p>Valmont &amp; Co. · Community16 LLC · 500 4th St NW, Suite 102 #1327, Albuquerque, NM 87102, USA · <a href="mailto:info@valmontco.com">info@valmontco.com</a> · +1 505 437 5675</p>{legal_pages.footer_links(lang)}</footer>
</body></html>
"""


def write_feed(visible):
    """feeds/catalogo.xml: catálogo para Pinterest, Bing y Meta (libros, guías y cursos de pago)."""
    esc = lambda x: html.escape(str(x or ""), quote=True)

    def unent(x):  # quita entidades HTML (&amp; → &) antes de escapar una sola vez: evita «&amp;amp;»
        x = str(x or "")
        for _ in range(3):
            y = html.unescape(x)
            if y == x:
                break
            x = y
        return x
    items = []
    for p in visible:
        if p["kind"] not in ("book", "guide", "course") or p.get("price_usd", 0) <= 0 or not p.get("images"):
            continue
        desc = re.sub(r"\s+", " ", unent(re.sub(r"<[^>]+>", " ", p.get("body", "")))).strip()[:4900] or unent(p["title"])
        kind = (KIND_ES if p["lang"] == "es" else KIND_EN)[p["kind"]]
        items.append("<item>" + "".join([
            f"<g:id>{esc(p['id'])}</g:id>", f"<title>{esc(unent(p['title'])[:150])}</title>",
            f"<description>{esc(desc)}</description>", f"<link>{SITE}/p/{esc(p['id'])}/</link>",
            f"<g:image_link>{SITE}/{esc(p['images'][0])}</g:image_link>",
            "".join(f"<g:additional_image_link>{SITE}/{esc(i)}</g:additional_image_link>" for i in p["images"][1:5]),
            "<g:availability>in stock</g:availability><g:condition>new</g:condition>",
            f"<g:price>{p['price_usd']:.2f} USD</g:price>",
            f"<g:brand>Valmont &amp; Co.</g:brand><g:identifier_exists>no</g:identifier_exists>",
            f"<g:product_type>{esc(kind)}</g:product_type>",
            "<g:google_product_category>784</g:google_product_category>",
            f"<g:content_language>{esc(p['lang'])}</g:content_language>"]) + "</item>")
    os.makedirs(os.path.join(ROOT, "feeds"), exist_ok=True)
    with open(os.path.join(ROOT, "feeds", "catalogo.xml"), "w", encoding="utf-8") as f:
        f.write('<?xml version="1.0" encoding="UTF-8"?>\n<rss version="2.0" xmlns:g="http://base.google.com/ns/1.0">'
                f"<channel><title>Valmont &amp; Co.</title><link>{SITE}</link>"
                "<description>Libros, guías y cursos de inversión · Valmont &amp; Co.</description>"
                + "".join(items) + "</channel></rss>\n")
    print(f"[academia] Catálogo para Pinterest/Bing: {len(items)} productos ({SITE}/feeds/catalogo.xml)")


BRAND_FIX = [("Colección Privada <b>Dynamite DAZ</b>", "colección <b>Valmont &amp; Co.</b>"), ("<b>Dynamite DAZ</b>", "<b>Valmont &amp; Co.</b>"),
             ("Comunidad Dynamite", "comunidad Valmont &amp; Co."), ("Dynamite DAZ", "Valmont & Co."),
             ("para que nunca pierdas una oportunidad de mercado", "para que estés al tanto de lo que ocurre en el mercado")]  # cumplimiento: sin promesas de oportunidad


def localized(p, tx):
    """Copia del producto con su texto en el idioma de su edición (inglés para las ediciones en inglés) y sin marcas ajenas."""
    q = dict(p)
    body = q.get("body", "")
    for a, b in BRAND_FIX:
        body = body.replace(a, b)
    q["body"] = body
    t = tx.get(p["id"], {})
    if p.get("lang") == "en" and t.get("title_en"):
        q["title"], q["body"] = t["title_en"], t.get("body_en") or body
    elif t.get("title_es"):
        q["title"] = t["title_es"]
    return q


PAIRS = {}


def build_site(db):
    tx = load_json("textos.json", {})
    PAIRS.clear()
    PAIRS.update({k: v["pair"] for k, v in tx.items() if isinstance(v, dict) and v.get("pair") in db})
    visible = [localized(p, tx) for p in db.values() if not p.get("hidden")]
    order = {"free": 0, "book": 1, "guide": 2, "course": 3, "subscription": 4}
    visible.sort(key=lambda p: (order.get(p["kind"], 9), -p.get("sales", 0), p["title"]))
    pub = []
    for p in visible:
        pub.append({k: p.get(k) for k in ("id", "title", "kind", "lang", "price_usd", "compare_usd", "body", "images",
                                          "pay_url", "amazon_url", "free_url", "sales")})
        t = tx.get(p["id"], {})
        for k in ("title_en", "body_en", "title_es", "pair"):
            if t.get(k):
                pub[-1][k] = t[k]
        web = [webp_of(i) for i in (p.get("images") or [])]
        if web and web != (p.get("images") or []):
            pub[-1]["images_web"] = web
    save_json("catalog.json", {"updated": TODAY, "products": pub,
                               "links": CFG.get("links", {}), "amazon": CFG.get("amazon_author_url", "")})
    urls = [f"{SITE}/"]
    for p in visible:
        d = os.path.join(ROOT, "p", p["id"])
        os.makedirs(d, exist_ok=True)
        with open(os.path.join(d, "index.html"), "w", encoding="utf-8") as f:
            f.write(page_html(p))
        urls.append(f"{SITE}/p/{p['id']}/")
    write_feed(visible)
    try:  # páginas de búsqueda EN/ES para EE. UU. (si fallan, la web sigue igual)
        import guias_seo
        urls += guias_seo.build({p["id"]: p for p in visible}, SITE)
    except Exception as ex:  # noqa: BLE001
        log(f"Páginas de búsqueda: no se generaron ({ex})")
    try:  # páginas legales visibles /legal/ y /legal/en/
        urls += legal_pages.build()
    except Exception as ex:  # noqa: BLE001
        log(f"Páginas legales: no se generaron ({ex})")
    extra_urls = (load_json("sitemap_extra.json", {}) or {}).get("urls", [])  # hubs, glosario y Zona Esparta (motores Bóveda)
    urls += [u for u in extra_urls if u not in urls]
    arts = load_json("articulos.json", {"articulos": []}).get("articulos", [])  # artículos del día (web_diaria.py)
    art_urls = [(f"{SITE}/articulos/", TODAY)] if arts else []
    for a in arts:
        art_urls += [(f"{SITE}/articulos/{a['slug']}/", a["date"]), (f"{SITE}/articulos/{a['slug']}/en/", a["date"])]
    with open(os.path.join(ROOT, "sitemap.xml"), "w", encoding="utf-8") as f:
        f.write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n')
        for u, d in [(u, TODAY) for u in urls] + art_urls:
            f.write(f"  <url><loc>{html.escape(u)}</loc><lastmod>{d}</lastmod></url>\n")
        f.write("</urlset>\n")
    with open(os.path.join(ROOT, "robots.txt"), "w") as f:
        f.write(f"User-agent: *\nAllow: /\nSitemap: {SITE}/sitemap.xml\n")
    static_catalog(visible)
    log(f"Web generada: {len(visible)} productos.")


def static_catalog(visible):
    """Lista fija de productos con su botón de compra dentro de index.html (para buscadores y
    navegadores sin JavaScript). Se rellena entre <!--CATALOGO--> y <!--/CATALOGO-->."""
    ruta = os.path.join(ROOT, "index.html")
    try:
        page = open(ruta, encoding="utf-8").read()
    except OSError:
        return
    if "<!--CATALOGO-->" not in page or "<!--/CATALOGO-->" not in page:
        return
    e = lambda x: html.escape(str(x or ""), quote=True)
    nombres = {"free": "Gratis · Free", "book": "Libros · Books", "course": "Cursos · Courses", "subscription": "Suscripciones · Subscriptions"}
    filas = []
    for kind in ("book", "course", "subscription", "free"):
        grupo = [p for p in visible if p.get("kind") == kind]
        if not grupo:
            continue
        filas.append(f"<h2>{nombres[kind]}</h2><ul>")
        for p in grupo:
            titulo = e(str(p.get("title", "")).strip('"'))
            precio = f" — ${e(p.get('price_usd'))}" if p.get("price_usd") else ""
            if p.get("pay_url"):
                boton = f' · <a href="{e(p["pay_url"])}">Comprar / Buy</a>'
            elif p.get("free_url"):
                boton = f' · <a href="{e(p["free_url"])}">Descargar gratis / Free download</a>'
            else:
                boton = ""
            filas.append(f'<li><a href="{SITE}/p/{e(p["id"])}/">{titulo}</a>{precio}{boton}</li>')
        filas.append("</ul>")
    bloque = "<h1>Valmont &amp; Co. — Libros, guías y cursos de bolsa · Stock market books and courses</h1>" + "".join(filas)
    nuevo = re.sub(r"<!--CATALOGO-->.*?<!--/CATALOGO-->", lambda m: "<!--CATALOGO-->" + bloque + "<!--/CATALOGO-->", page, flags=re.S)
    if nuevo != page:
        with open(ruta, "w", encoding="utf-8") as f:
            f.write(nuevo)


# ------------------------------------------------------------------ 5. Vigilante
def watchdog(db):
    fixes, alerts = [], []
    overrides = CFG.get("products", {})
    for p in db.values():
        o = overrides.get(p["id"], {})
        for k in ("hidden", "amazon_url", "free_url"):
            if k in o:
                p[k] = o[k]
        if "lang" in o:
            p["lang"] = p["lang_fixed"] = o["lang"]
        if "kind" in o:
            p["kind"] = p["kind_fixed"] = o["kind"]
        if p.get("images"):
            ok = [i for i in p["images"] if os.path.exists(os.path.join(ROOT, i))]
            if len(ok) != len(p["images"]):
                p["images"] = ok
                fixes.append(f"fotos rotas quitadas en {p['id']}")
        if not p.get("images") and not p.get("hidden"):
            alerts.append(f"sin foto: {p['title'][:50]}")
        if p["kind"] not in ("free", "subscription") and p["price_usd"] <= 0:
            p["kind"] = "free"
            fixes.append(f"{p['id']} pasa a gratis (precio 0)")
    dl = downloads()
    for p in db.values():  # los gratis se descargan directamente (no hace falta pagar)
        if p["kind"] == "free" and dl.get(p["id"]) and not p.get("free_url"):
            p["free_url"] = dl[p["id"]]
    missing = [p["title"][:60] for p in db.values()
               if p["kind"] in ("book", "guide", "course", "free") and not p.get("hidden") and not dl.get(p["id"]) and not p.get("free_url")]
    st = load_json("watch_state.json", {"last_missing": []})
    if missing and missing != st.get("last_missing"):
        alerts.append(f"{len(missing)} productos aún sin archivo de descarga (no se pueden comprar todavía)")
    st["last_missing"] = missing
    save_json("watch_state.json", st)
    for f in fixes:
        log("Corregido: " + f)
    if alerts:
        notify("🛡️ Vigilante Valmont:\n• " + "\n• ".join(alerts[:15]))


def main():
    db = {p["id"]: p for p in load_json("products.json", {"products": []}).get("products", [])}
    sync_shopify(db)
    watchdog(db)
    make_links(db)
    check_sales(db)
    build_site(db)
    save_json("products.json", {"updated": TODAY, "products": list(db.values())})
    return 0


if __name__ == "__main__":
    sys.exit(main())
