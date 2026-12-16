"""Páginas legales estáticas y visibles: /legal/ (español) y /legal/en/ (inglés).

Mismo contenido que las ventanas legales de la web (#/l/legal, #/l/privacy, #/l/terms,
#/l/refunds), pero como páginas reales que Google y el cliente pueden abrir directamente.
La llama scripts/academy.py al generar la web; devuelve las direcciones para el sitemap.
"""
import os

from common import ROOT

SITE = "https://valmontco.com"
EMP = ("Community16 LLC · 500 4th St NW, Suite 102 #1327, Albuquerque, NM 87102, USA · "
       '<a href="mailto:info@valmontco.com">info@valmontco.com</a> · +1 505 437 5675')

TX = {
    "es": {
        "path": "legal", "other": "legal/en", "other_t": "Read in English",
        "title": "Aviso legal, privacidad, condiciones y devoluciones",
        "desc": "Quién está detrás de Valmont & Co., qué datos tratamos, condiciones de uso y política de devoluciones.",
        "home": "Volver a la Academia",
        "secs": [
            ("legal", "Aviso legal",
             "<p>Valmont &amp; Co. es una marca de Community16 LLC, sociedad de Nuevo México (EE. UU.).</p><p>" + EMP + "</p>"),
            ("privacy", "Privacidad",
             "<p>Solo tratamos los datos necesarios para cobrar y entregar tu compra y para contestarte. Los pagos los procesa Stripe: "
             "nunca vemos ni guardamos los datos de tu tarjeta. Si nos escribes o te apuntas por correo al artículo gratis del día, "
             "usamos tu correo solo para eso y puedes darte de baja cuando quieras respondiendo «baja».</p>"
             "<p>No usamos cookies de publicidad ni vendemos tus datos. Tu navegador guarda en tu propio dispositivo solo el idioma "
             "que eliges. Puedes pedir acceso, corrección o eliminación de tus datos escribiendo a "
             '<a href="mailto:info@valmontco.com">info@valmontco.com</a>.</p>'),
            ("terms", "Condiciones de uso",
             "<p>Los productos son contenido digital para uso personal. Queda prohibida su redistribución.</p>"
             "<p><strong>El contenido es educativo y no constituye asesoramiento financiero personalizado.</strong> "
             "Invertir conlleva riesgo de pérdida, incluso de todo el capital; los resultados pasados no garantizan resultados futuros.</p>"),
            ("refunds", "Devoluciones",
             "<p>Al ser contenido digital de descarga inmediata, al comprar aceptas que la entrega empiece en el acto. "
             "Si el archivo no funciona o no lo recibes, escríbenos en 14 días y lo solucionamos o te devolvemos el dinero.</p>"),
        ],
    },
    "en": {
        "path": "legal/en", "other": "legal", "other_t": "Leer en español",
        "title": "Legal notice, privacy, terms and refunds",
        "desc": "Who is behind Valmont & Co., what data we process, terms of use and refund policy.",
        "home": "Back to the Academy",
        "secs": [
            ("legal", "Legal notice",
             "<p>Valmont &amp; Co. is a brand of Community16 LLC, a New Mexico (USA) company.</p><p>" + EMP + "</p>"),
            ("privacy", "Privacy",
             "<p>We only process the data needed to charge and deliver your purchase and to reply to you. Payments are processed by Stripe: "
             "we never see or store your card details. If you write to us or sign up by email for the free article of the day, "
             "we use your email only for that, and you can unsubscribe anytime by replying “unsubscribe”.</p>"
             "<p>We do not use advertising cookies and we do not sell your data. Your browser stores on your own device only the "
             "language you choose. You can request access, correction or deletion of your data by writing to "
             '<a href="mailto:info@valmontco.com">info@valmontco.com</a>.</p>'),
            ("terms", "Terms of use",
             "<p>Products are digital content for personal use. Redistribution is prohibited.</p>"
             "<p><strong>Content is educational and is not personalized financial advice.</strong> "
             "Investing involves risk of loss, including all of your capital; past performance does not guarantee future results.</p>"),
            ("refunds", "Refunds",
             "<p>As instantly downloadable digital content, by buying you agree that delivery starts immediately. "
             "If the file doesn't work or you don't receive it, contact us within 14 days and we'll fix it or refund you.</p>"),
        ],
    },
}

CSS = """*{box-sizing:border-box}body{margin:0;background:#0b1220;color:#f3efe6;font:17px/1.65 system-ui,-apple-system,Segoe UI,Roboto,sans-serif}
a{color:#e2c27d}header{display:flex;align-items:center;gap:14px;padding:14px clamp(16px,4vw,60px);border-bottom:1px solid rgba(201,164,92,.3);flex-wrap:wrap}
header .brand{display:flex;align-items:center;gap:10px;color:#f3efe6;text-decoration:none;font:700 20px Georgia,serif}header .brand img{width:38px;height:38px;border-radius:50%}
header nav{margin-left:auto;display:flex;gap:18px;font-size:14px;flex-wrap:wrap}header nav a{color:#c8c1b3;text-decoration:none}
main{box-sizing:border-box;width:100%;max-width:none;margin:0 auto;padding:clamp(28px,5vw,70px) clamp(16px,6vw,60px)}p,li{max-width:110ch}
h1{font:700 clamp(28px,4vw,46px)/1.15 Georgia,serif;margin:0 0 10px;color:#fff}.lead{color:#ddd5c4;margin:0 0 20px}
.toc{display:flex;flex-wrap:wrap;gap:10px;margin:0 0 10px}.toc a{border:1px solid #c9a45c;border-radius:999px;padding:6px 14px;text-decoration:none;font-size:15px}
section{border-top:1px solid rgba(201,164,92,.25);padding:22px 0}h2{font:700 clamp(22px,2vw,28px) Georgia,serif;color:#c9a45c;margin:0 0 8px}
footer{padding:28px clamp(16px,6vw,120px);border-top:1px solid rgba(201,164,92,.25);color:#a9a294;font-size:13px;text-align:center}"""


def _page(lang):
    t = TX[lang]
    url = f"{SITE}/{t['path']}/"
    other = "es" if lang == "en" else "en"
    toc = "".join(f'<a href="#{k}">{h}</a>' for k, h, _ in t["secs"])
    secs = "".join(f'<section id="{k}"><h2>{h}</h2>{body}</section>' for k, h, body in t["secs"])
    return f"""<!doctype html><html lang="{lang}"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{t['title']} · Valmont &amp; Co.</title><meta name="description" content="{t['desc']}">
<link rel="canonical" href="{url}">
<link rel="alternate" hreflang="{lang}" href="{url}"><link rel="alternate" hreflang="{other}" href="{SITE}/{t['other']}/">
<link rel="icon" type="image/png" href="/assets/brand/vc-seal-96.png">
<meta property="og:type" content="website"><meta property="og:site_name" content="Valmont &amp; Co."><meta property="og:title" content="{t['title']} · Valmont &amp; Co."><meta property="og:description" content="{t['desc']}"><meta property="og:image" content="{SITE}/assets/og.jpg"><meta property="og:url" content="{url}"><meta property="og:locale" content="{'en_US' if lang == 'en' else 'es_ES'}"><meta name="twitter:card" content="summary_large_image">
<style>{CSS}</style></head><body>
<header><a class="brand" href="/{'?lang=en' if lang == 'en' else ''}"><img src="/assets/brand/vc-seal-96.png" alt="Valmont &amp; Co."><span>Valmont &amp; Co.</span></a>
<nav><a href="/{'?lang=en' if lang == 'en' else ''}">{t['home']}</a><a href="/{t['other']}/" hreflang="{other}">{t['other_t']}</a></nav></header>
<main><h1>{t['title']}</h1><p class="lead">{t['desc']}</p><nav class="toc">{toc}</nav>{secs}</main>
<footer><p>Valmont &amp; Co. · {EMP}</p></footer>
<script src="/assets/chat.js" defer></script></body></html>
"""


def build():
    urls = []
    for lang in ("es", "en"):
        d = os.path.join(ROOT, TX[lang]["path"])
        os.makedirs(d, exist_ok=True)
        with open(os.path.join(d, "index.html"), "w", encoding="utf-8") as f:
            f.write(_page(lang))
        urls.append(f"{SITE}/{TX[lang]['path']}/")
    return urls


def footer_links(lang):
    """Enlace corto a las páginas legales para el pie de las páginas generadas."""
    if lang == "en":
        return '<p><a href="/legal/en/">Legal notice · Privacy · Terms · Refunds</a></p>'
    return '<p><a href="/legal/">Aviso legal · Privacidad · Condiciones · Devoluciones</a></p>'


if __name__ == "__main__":
    print("\n".join(build()))
