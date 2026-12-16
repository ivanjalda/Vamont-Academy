#!/usr/bin/env python3
"""
Valmont & Co. — ACTUALIZACIÓN DIARIA DE LA WEB (una vez al día, solo Python estándar).

Cada día hace:
  1. ARTÍCULO DEL DÍA: escribe con Gemini un artículo educativo nuevo sobre inversión y bolsa,
     en español y en inglés (sin predicciones de precios ni consejos personales). El tema sale de
     una lista de más de 60 temas que rota sin repetirse.
     Se guarda en data/articulos.json y como página propia para Google: articulos/<nombre>/ (ES)
     y articulos/<nombre>/en/ (EN). También se añade al mapa del sitio (sitemap.xml).
  2. PRODUCTO DESTACADO DEL DÍA: elige un libro, guía o curso de pago que no haya salido en los
     últimos 7 días y lo guarda en data/destacado.json (la portada de la web lo enseña).
  3. AVISO: te manda un resumen corto por Telegram.

Si falta la clave de Gemini o Gemini falla, el artículo se salta (te avisa) y la web sigue igual.
Se puede ejecutar varias veces al día: solo hace el trabajo una vez (lo apunta en data/web_diaria.json).
Para repetirlo a mano: python scripts/web_diaria.py --forzar
"""

import html
import json
import os
import random
import re
import sys
import urllib.error
import urllib.request
from datetime import datetime, timedelta, timezone

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import ROOT, TODAY, env, load_json, notify, save_json, slug, gemini_models  # noqa: E402
import legal_pages  # noqa: E402

CFG = load_json("config.json", {})
SITE = CFG.get("site_url", "https://valmontco.com").rstrip("/")
STATE_FILE = "web_diaria.json"
ART_FILE = "articulos.json"
DEST_FILE = "destacado.json"
MODELS = ("gemini-3.5-flash-lite", "gemini-3.6-flash", "gemini-3.1-flash-lite", "gemini-flash-latest")  # solo referencia: se usa gemini_models()

# Temas que rotan (español, inglés). Siempre educativos y atemporales.
TOPICS = [
    ("Qué es una acción y por qué existe la bolsa", "What a share is and why stock markets exist"),
    ("El interés compuesto explicado con ejemplos sencillos", "Compound interest explained with simple examples"),
    ("Diversificación: no poner todos los huevos en la misma cesta", "Diversification: not putting all your eggs in one basket"),
    ("Qué es un ETF y cómo funciona por dentro", "What an ETF is and how it works inside"),
    ("Fondos indexados frente a fondos de gestión activa", "Index funds versus actively managed funds"),
    ("Cómo leer una cuenta de resultados paso a paso", "How to read an income statement step by step"),
    ("El balance de una empresa: activos, pasivos y patrimonio", "The balance sheet: assets, liabilities and equity"),
    ("El flujo de caja libre y por qué importa tanto", "Free cash flow and why it matters so much"),
    ("Qué es el PER y cómo no malinterpretarlo", "The P/E ratio and how not to misread it"),
    ("Valor intrínseco: qué significa que una acción esté barata", "Intrinsic value: what it means for a stock to be cheap"),
    ("El margen de seguridad de Benjamin Graham", "Benjamin Graham's margin of safety"),
    ("Las ventajas competitivas duraderas (moats)", "Durable competitive advantages (moats)"),
    ("Dividendos: cómo funcionan y qué es la rentabilidad por dividendo", "Dividends: how they work and what dividend yield means"),
    ("Recompras de acciones: qué son y cuándo crean valor", "Share buybacks: what they are and when they create value"),
    ("Bonos para principiantes: cupón, plazo y rentabilidad", "Bonds for beginners: coupon, maturity and yield"),
    ("La relación entre tipos de interés y precios de los bonos", "How interest rates and bond prices relate"),
    ("La inflación y cómo afecta a tus ahorros", "Inflation and how it affects your savings"),
    ("Qué es la capitalización bursátil", "What market capitalisation means"),
    ("Acciones de crecimiento frente a acciones de valor", "Growth stocks versus value stocks"),
    ("Los principales índices bursátiles del mundo", "The world's main stock market indices"),
    ("Cómo funciona una orden de compra y de venta", "How buy and sell orders work"),
    ("Órdenes limitadas, de mercado y stop: diferencias", "Limit, market and stop orders: the differences"),
    ("El horario de las bolsas y la liquidez", "Stock exchange hours and liquidity"),
    ("Volatilidad: qué es y cómo convivir con ella", "Volatility: what it is and how to live with it"),
    ("La psicología del inversor y los sesgos más comunes", "Investor psychology and the most common biases"),
    ("El miedo y la codicia en los mercados", "Fear and greed in the markets"),
    ("Invertir con aportaciones periódicas (DCA)", "Investing with regular contributions (dollar-cost averaging)"),
    ("Cómo definir tu perfil de riesgo", "How to define your risk profile"),
    ("El fondo de emergencia antes de invertir", "The emergency fund before you invest"),
    ("Horizonte temporal: por qué el plazo lo cambia todo", "Time horizon: why the timeframe changes everything"),
    ("Qué es el rebalanceo de una cartera", "What portfolio rebalancing is"),
    ("Asignación de activos: acciones, bonos y liquidez", "Asset allocation: stocks, bonds and cash"),
    ("Comisiones: el enemigo silencioso de la rentabilidad", "Fees: the silent enemy of returns"),
    ("Qué es un REIT y cómo invertir en inmuebles desde la bolsa", "What a REIT is and how to invest in property through the market"),
    ("Las materias primas y su papel en una cartera", "Commodities and their role in a portfolio"),
    ("El oro como activo refugio: mitos y realidades", "Gold as a safe haven: myths and realities"),
    ("Qué son los derivados: futuros y opciones explicados", "What derivatives are: futures and options explained"),
    ("Los ciclos económicos y los sectores de la bolsa", "Economic cycles and stock market sectors"),
    ("Sectores defensivos y sectores cíclicos", "Defensive sectors and cyclical sectors"),
    ("Cómo funcionan los bancos centrales", "How central banks work"),
    ("Qué es una salida a bolsa (OPV o IPO)", "What an initial public offering (IPO) is"),
    ("El análisis técnico: qué es y qué no es", "Technical analysis: what it is and what it is not"),
    ("Soportes, resistencias y tendencias para principiantes", "Support, resistance and trends for beginners"),
    ("Medias móviles explicadas con sencillez", "Moving averages simply explained"),
    ("Gestión del riesgo y tamaño de posición", "Risk management and position sizing"),
    ("El apalancamiento y sus peligros", "Leverage and its dangers"),
    ("El trading frente a la inversión a largo plazo", "Trading versus long-term investing"),
    ("Cómo elegir un bróker con seguridad", "How to choose a broker safely"),
    ("Cómo detectar estafas financieras", "How to spot financial scams"),
    ("Las lecciones de Warren Buffett para el inversor particular", "Warren Buffett's lessons for individual investors"),
    ("Las ideas de Peter Lynch: invierte en lo que conoces", "Peter Lynch's ideas: invest in what you know"),
    ("John Bogle y la revolución de la inversión indexada", "John Bogle and the index investing revolution"),
    ("Charlie Munger y los modelos mentales", "Charlie Munger and mental models"),
    ("Philip Fisher y la inversión en empresas de calidad", "Philip Fisher and investing in quality companies"),
    ("El ROE y el ROIC: medir la calidad de un negocio", "ROE and ROIC: measuring business quality"),
    ("La deuda de una empresa y cómo valorarla", "Corporate debt and how to assess it"),
    ("Los márgenes de una empresa: bruto, operativo y neto", "Company margins: gross, operating and net"),
    ("Cómo leer el informe anual de una empresa", "How to read a company's annual report"),
    ("El descuento de flujos de caja explicado sin fórmulas", "Discounted cash flow explained without formulas"),
    ("Invertir en otras monedas: el riesgo de divisa", "Investing in other currencies: currency risk"),
    ("Los mercados emergentes: oportunidades y riesgos", "Emerging markets: opportunities and risks"),
    ("Las criptomonedas explicadas con prudencia", "Cryptocurrencies explained with caution"),
    ("Impuestos e inversión: conceptos básicos que conviene conocer", "Taxes and investing: basic concepts worth knowing"),
    ("Planificar la jubilación invirtiendo con método", "Planning retirement by investing with a method"),
    ("Cómo crear un plan de inversión por escrito", "How to write down an investment plan"),
    ("Los errores más comunes del inversor novato", "The most common beginner investor mistakes"),
    ("Las caídas de la bolsa en la historia y qué enseñan", "Market crashes in history and what they teach"),
    ("Qué es una burbuja financiera", "What a financial bubble is"),
    ("La paciencia como ventaja del inversor particular", "Patience as the individual investor's edge"),
    ("Cómo seguir el mercado sin obsesionarse", "How to follow the market without obsessing"),
]


def log(m):
    print(f"[web-diaria] {m}", flush=True)


# ------------------------------------------------------------------ Gemini
def gemini_json(prompt):
    """Pide a Gemini una respuesta en JSON. Devuelve (objeto, motivo_del_fallo)."""
    keys = [env(k) for k in ("GEMINI_API_KEY", "GEMINI_API_KEY_2") if env(k)]
    if not keys:
        return None, "falta la clave GEMINI_API_KEY"
    body = json.dumps({"contents": [{"role": "user", "parts": [{"text": prompt}]}],
                       "generationConfig": {"temperature": 0.7, "responseMimeType": "application/json"}}).encode()
    errs = []
    for key in keys:
        for model in gemini_models(key):
            try:
                req = urllib.request.Request(
                    f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent?key={key}",
                    data=body, headers={"Content-Type": "application/json"})
                with urllib.request.urlopen(req, timeout=120) as r:
                    txt = json.loads(r.read())["candidates"][0]["content"]["parts"][0]["text"]
                txt = re.sub(r"^```(?:json)?\s*|\s*```$", "", txt.strip())
                return json.loads(txt), ""
            except urllib.error.HTTPError as e:
                try:
                    detail = json.loads(e.read().decode())["error"]["message"][:140]
                except Exception:
                    detail = ""
                errs.append(f"{model}: HTTP {e.code} {detail}")
            except Exception as e:
                errs.append(f"{model}: {str(e)[:140]}")
    return None, " | ".join(errs) or "Gemini no respondió"


def plain(s):
    """Texto limpio: sin etiquetas HTML ni espacios raros."""
    s = re.sub(r"<[^>]+>", " ", str(s or ""))
    s = s.replace("**", "").replace("__", "")
    return re.sub(r"\s+", " ", html.unescape(s)).strip()


def words(text):
    return len(re.findall(r"\w+", text))


def _usd(t):
    """En inglés (público de EE. UU.) los ejemplos inventados van en dólares, no en euros."""
    t = re.sub(r"€\s?(\d)", r"$\1", t)
    t = re.sub(r"(\d[\d,.]*)\s?€", r"$\1", t)
    t = re.sub(r"\bEuros\b", "Dollars", t)
    # solo el plural de importes («ten euros»); «euro» suelto (zona euro, BCE) se deja tal cual
    return re.sub(r"\beuros\b", "dollars", t)


def en_dolares(v):
    for k in ("title", "summary", "takeaway"):
        v[k] = _usd(v.get(k) or "")
    for s in v.get("sections") or []:
        s["heading"] = _usd(s.get("heading") or "")
        s["paragraphs"] = [_usd(x) for x in s.get("paragraphs") or []]
        s["bullets"] = [_usd(x) for x in s.get("bullets") or []]
    return v


def check_lang(d):
    """Comprueba y limpia una versión (es o en). Devuelve dict limpio o lanza ValueError."""
    if not isinstance(d, dict):
        raise ValueError("falta una de las dos versiones")
    out = {"title": plain(d.get("title"))[:120], "summary": plain(d.get("summary"))[:300],
           "takeaway": plain(d.get("takeaway"))[:400], "sections": []}
    for s in d.get("sections") or []:
        if not isinstance(s, dict):
            continue
        paras = [plain(p) for p in (s.get("paragraphs") or []) if plain(p)]
        bullets = [plain(b) for b in (s.get("bullets") or []) if plain(b)][:8]
        if paras or bullets:
            out["sections"].append({"heading": plain(s.get("heading"))[:120], "paragraphs": paras, "bullets": bullets})
    if not out["title"] or not out["summary"] or len(out["sections"]) < 2:
        raise ValueError("el artículo llegó incompleto")
    n = words(" ".join([out["takeaway"]] + [" ".join(s["paragraphs"] + s["bullets"]) for s in out["sections"]]))
    if n < 250 or n > 1100:
        raise ValueError(f"longitud rara ({n} palabras)")
    out["words"] = n
    return out


def body_html(v, lang):
    """HTML del artículo (todo escapado): se usa en la web y en la página para Google."""
    e = html.escape
    parts = []
    for s in v["sections"]:
        if s["heading"]:
            parts.append(f"<h3>{e(s['heading'])}</h3>")
        parts += [f"<p>{e(p)}</p>" for p in s["paragraphs"]]
        if s["bullets"]:
            parts.append("<ul>" + "".join(f"<li>{e(b)}</li>" for b in s["bullets"]) + "</ul>")
    if v["takeaway"]:
        parts.append(f"<p><strong>{'Idea clave' if lang == 'es' else 'Key takeaway'}:</strong> {e(v['takeaway'])}</p>")
    return "".join(parts)


def pick_topic(state):
    used = set(state.get("used_topics", []))
    free = [i for i in range(len(TOPICS)) if i not in used]
    if not free:  # se han usado todos: empieza otra vuelta (con otro enfoque, ver prompt)
        state["used_topics"], state["round"] = [], state.get("round", 1) + 1
        free = list(range(len(TOPICS)))
    return random.Random(TODAY).choice(free)


def make_article(state, arts):
    idx = pick_topic(state)
    es_t, en_t = TOPICS[idx]
    rnd = state.get("round", 1)
    angle = "" if rnd == 1 else f" Ya escribimos antes sobre este tema: esta vez usa un enfoque distinto (vuelta {rnd})."
    prev = "; ".join(a["es"]["title"] for a in arts[:15])
    prompt = f"""Eres el editor de Valmont & Co., una academia de educación financiera (libros, guías y cursos sobre bolsa).
Escribe el «Artículo del día» sobre este tema: «{es_t}» / "{en_t}".{angle}
Reglas obligatorias:
- Educativo y atemporal: explica conceptos con ejemplos sencillos y números redondos inventados.
- PROHIBIDO: predecir precios o mercados, recomendar comprar o vender valores concretos, prometer rentabilidades,
  dar asesoramiento financiero personal, citar noticias o datos de actualidad.
- Español de España claro y cercano; inglés natural (no traducción literal palabra por palabra).
- En la versión inglesa (público de EE. UU.) los ejemplos de dinero van en dólares (dollars, $), nunca en euros.
- Cada versión entre 380 y 520 palabras, con 3 o 4 secciones con subtítulo.
- Títulos atractivos de menos de 80 caracteres, distintos de estos ya publicados: {prev or "ninguno"}.
- Sin markdown, sin HTML, sin emojis.
Responde SOLO con este JSON exacto:
{{"es": {{"title": "...", "summary": "resumen de 1-2 frases (máx. 160 caracteres)",
         "sections": [{{"heading": "...", "paragraphs": ["...", "..."], "bullets": ["opcional", "..."]}}],
         "takeaway": "idea clave en una frase"}},
 "en": {{"title": "...", "summary": "...", "sections": [{{"heading": "...", "paragraphs": ["..."], "bullets": []}}],
         "takeaway": "..."}}}}"""
    data, why = gemini_json(prompt)
    if data is None:
        raise RuntimeError(why)
    es, en = check_lang(data.get("es")), en_dolares(check_lang(data.get("en")))
    base = slug(es["title"])[:70].strip("-") or f"articulo-{TODAY}"
    taken = {a["slug"] for a in arts}
    s, n = base, 2
    while s in taken or os.path.exists(os.path.join(ROOT, "articulos", s)):
        s, n = f"{base}-{n}", n + 1
    for v, lang in ((es, "es"), (en, "en")):
        v["html"] = body_html(v, lang)
    art = {"slug": s, "date": TODAY, "topic": idx, "es": es, "en": en}
    state.setdefault("used_topics", []).append(idx)
    return art


# ------------------------------------------------------------------ Páginas para Google
PAGE_CSS = """:root{--bg:#0b1220;--card:#111a2e;--line:#1f2b45;--gold:#c9a45c;--gold2:#e6c98a;--txt:#e9edf5;--mut:#93a0b8}
*{box-sizing:border-box}html,body{margin:0;background:var(--bg);color:var(--txt);font:17px/1.6 -apple-system,"Segoe UI",Roboto,Helvetica,Arial,sans-serif}
a{color:var(--gold2);text-decoration:none}img{max-width:100%;display:block}
.top{display:flex;align-items:center;gap:16px;padding:12px clamp(16px,3vw,56px);border-bottom:1px solid var(--line);background:rgba(11,18,32,.96);flex-wrap:wrap}
.brand{display:flex;align-items:center;gap:10px;color:var(--txt);font:600 21px Georgia,serif}.brand em{color:var(--gold);font-style:normal}.brand img{width:40px;height:40px;border-radius:50%}
.top nav{display:flex;gap:18px;flex:1;justify-content:flex-end;flex-wrap:wrap}.top nav a{color:var(--mut);font-size:14px;text-transform:uppercase;letter-spacing:1px}
main{width:100%;padding:clamp(20px,3vw,56px) clamp(16px,4vw,72px);display:grid;grid-template-columns:minmax(0,1fr) minmax(240px,340px);gap:clamp(20px,3vw,56px);align-items:start}
.hero{grid-column:1/-1;padding:clamp(30px,5vw,80px) clamp(18px,4vw,60px);border:1px solid rgba(201,164,92,.3);background:radial-gradient(circle at 15% 0,#1a2a4c,transparent 60%),var(--card)}
.tag{font-size:12px;letter-spacing:2px;text-transform:uppercase;color:var(--gold)}
h1{font:600 clamp(30px,4vw,60px)/1.12 Georgia,serif;margin:8px 0 14px}.lead{color:#cfd6e4;font-size:clamp(17px,1.3vw,21px);max-width:1000px;margin:0}
article{background:#0e1628;border:1px solid var(--line);padding:clamp(20px,3.4vw,60px);font:19px/1.8 Georgia,serif;color:#dfe5ef;min-width:0}
article h3{font:600 clamp(22px,1.8vw,30px)/1.25 Georgia,serif;color:var(--gold2);margin:34px 0 12px;padding-top:18px;border-top:1px solid #1a2540}article h3:first-child{border:0;margin-top:0;padding-top:0}
article strong{color:var(--gold2)}article li{margin:6px 0}
aside{position:sticky;top:20px;display:grid;gap:16px}
.box{border:1px solid rgba(201,164,92,.35);background:radial-gradient(circle at 50% 0,#1d2c4e,transparent 70%),var(--card);padding:24px;text-align:center}
.box img{width:64px;height:64px;border-radius:50%;margin:0 auto 10px}.box h2{font:600 22px Georgia,serif;margin:0 0 8px}.box p{color:var(--mut);margin:0 0 14px;font-size:15px}
.btn{display:inline-block;background:var(--gold);color:#111;padding:12px 22px;font-weight:600;border:1px solid var(--gold)}.btn.ghost{background:none;color:var(--gold2)}
.list{grid-column:1/-1;display:grid;grid-template-columns:repeat(auto-fill,minmax(min(100%,380px),1fr));gap:18px}
.item{display:block;background:var(--card);border:1px solid var(--line);padding:22px;color:var(--txt)}.item:hover{border-color:var(--gold)}
.item h2{font:600 21px/1.3 Georgia,serif;margin:6px 0 8px;color:var(--gold2)}.item p{color:var(--mut);margin:0;font-size:15px}
.muted{color:var(--mut);font-size:14px}
footer{border-top:1px solid var(--line);color:var(--mut);text-align:center;padding:28px 20px;font-size:13px}
@media(max-width:860px){main{grid-template-columns:1fr}aside{position:static}}"""

TXT = {
    "es": {"home": "Academia", "arts": "Artículos", "free": "Biblioteca gratis", "day": "Artículo del día",
           "libT": "Biblioteca gratuita Valmont", "libD": "Introducciones y capítulos completos de nuestros libros, gratis y sin registro.",
           "libC": "Entrar gratis", "allT": "Más artículos", "allD": "Todos los artículos de la academia Valmont.", "allC": "Ver todos",
           "listT": "Artículos de inversión y bolsa", "listD": "Un artículo nuevo cada día para aprender a invertir con método.",
           "other": "Read in English", "disc": "Contenido educativo. No es asesoramiento financiero personalizado. Invertir conlleva riesgo de pérdida.",
           "pub": "Publicado el"},
    "en": {"home": "Academy", "arts": "Articles", "free": "Free library", "day": "Article of the day",
           "libT": "The Valmont free library", "libD": "Introductions and full chapters of our books, free and with no sign-up.",
           "libC": "Enter for free", "allT": "More articles", "allD": "Every article from the Valmont academy.", "allC": "See all",
           "listT": "Investing and stock market articles", "listD": "A new article every day to learn to invest with a method.",
           "other": "Leer en español", "disc": "Educational content. Not personalised financial advice. Investing involves risk of loss.",
           "pub": "Published on"},
}


def art_url(a, lang):
    return f"{SITE}/articulos/{a['slug']}/" + ("en/" if lang == "en" else "")


def shell(lang, title, desc, canonical, alternates, ld, inner):
    t = TXT[lang]
    e = html.escape
    alt = "".join(f'<link rel="alternate" hreflang="{k}" href="{e(v)}">' for k, v in alternates.items())
    ld_txt = json.dumps(ld, ensure_ascii=False).replace("</", "<\\/")
    return f"""<!doctype html><html lang="{lang}"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{e(title)} · Valmont &amp; Co.</title><meta name="description" content="{e(desc)}">
<link rel="canonical" href="{e(canonical)}">{alt}
<meta property="og:title" content="{e(title)}"><meta property="og:description" content="{e(desc)}">
<meta property="og:image" content="{SITE}/assets/og.jpg"><meta property="og:type" content="article"><meta property="og:url" content="{e(canonical)}">
<link rel="icon" type="image/png" href="/assets/brand/vc-seal-96.png">
<script type="application/ld+json">{ld_txt}</script>
<style>{PAGE_CSS}</style></head><body>
<header class="top"><a class="brand" href="{SITE}/"><img src="/assets/brand/vc-seal-96.png" alt="Valmont &amp; Co."><span>Valmont <em>&amp;</em> Co.</span></a>
<nav><a href="{SITE}/">{t['home']}</a><a href="{SITE}/#/articulos">{t['arts']}</a><a href="{SITE}/#/s/free">{t['free']}</a></nav></header>
{inner}
<footer><p>{t['disc']}</p><p>Valmont &amp; Co. · Community16 LLC · 500 4th St NW, Suite 102 #1327, Albuquerque, NM 87102, USA · <a href="mailto:info@valmontco.com">info@valmontco.com</a></p>{legal_pages.footer_links(lang)}</footer>
</body></html>
"""


def article_page(a, lang):
    v, t, e = a[lang], TXT[lang], html.escape
    other = "en" if lang == "es" else "es"
    url = art_url(a, lang)
    ld = {"@context": "https://schema.org", "@type": "Article", "headline": v["title"][:110], "description": v["summary"],
          "inLanguage": lang, "datePublished": a["date"], "dateModified": a["date"], "mainEntityOfPage": url,
          "image": f"{SITE}/assets/og.jpg",
          "author": {"@type": "Organization", "name": "Valmont & Co.", "url": f"{SITE}/"},
          "publisher": {"@type": "Organization", "name": "Valmont & Co.",
                        "logo": {"@type": "ImageObject", "url": f"{SITE}/assets/brand/vc-seal-96.png"}}}
    inner = f"""<main>
<section class="hero"><span class="tag">{t['day']} · Valmont &amp; Co.</span><h1>{e(v['title'])}</h1><p class="lead">{e(v['summary'])}</p>
<p class="muted">{t['pub']} {e(a['date'])} · <a href="{art_url(a, other)}" hreflang="{other}">{t['other']}</a></p></section>
<article>{v['html']}<p class="muted">{t['disc']}</p></article>
<aside><div class="box"><img src="/assets/brand/vc-seal-96.png" alt="V&amp;C"><h2>{t['libT']}</h2><p>{t['libD']}</p><a class="btn" href="{SITE}/#/s/free">{t['libC']} →</a></div>
<div class="box"><h2>{t['allT']}</h2><p>{t['allD']}</p><a class="btn ghost" href="{SITE}/#/articulos">{t['allC']} →</a></div></aside>
</main>"""
    return shell(lang, v["title"], v["summary"], url, {"es": art_url(a, "es"), "en": art_url(a, "en"), "x-default": art_url(a, "es")}, ld, inner)


def index_page(arts):
    t, e = TXT["es"], html.escape
    items = "".join(
        f'<a class="item" href="{art_url(a, "es")}"><span class="tag">{e(a["date"])} · ES</span><h2>{e(a["es"]["title"])}</h2><p>{e(a["es"]["summary"])}</p></a>'
        f'<a class="item" href="{art_url(a, "en")}" hreflang="en"><span class="tag">{e(a["date"])} · EN</span><h2>{e(a["en"]["title"])}</h2><p>{e(a["en"]["summary"])}</p></a>'
        for a in arts)
    url = f"{SITE}/articulos/"
    ld = {"@context": "https://schema.org", "@type": "CollectionPage", "name": t["listT"], "url": url, "inLanguage": ["es", "en"]}
    inner = f'<main><section class="hero"><span class="tag">Valmont &amp; Co.</span><h1>{t["listT"]}</h1><p class="lead">{t["listD"]}</p></section><div class="list">{items}</div></main>'
    return shell("es", t["listT"], t["listD"], url, {}, ld, inner)


def _extras_live(h, slug, lang):
    """Migas de pan, «sigue leyendo» y llamada a la acción que dejan los motores (scripts/extras_live.py). Si algo falla, la página sale igual."""
    try:
        sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
        import extras_live
        return extras_live.inyectar(h, slug, lang)
    except Exception:  # noqa: BLE001
        return h


def write_pages(arts):
    base = os.path.join(ROOT, "articulos")
    for a in arts:
        for lang in ("es", "en"):
            d = os.path.join(base, a["slug"], "en") if lang == "en" else os.path.join(base, a["slug"])
            os.makedirs(d, exist_ok=True)
            with open(os.path.join(d, "index.html"), "w", encoding="utf-8") as f:
                f.write(_extras_live(article_page(a, lang), a["slug"], lang))
    os.makedirs(base, exist_ok=True)
    with open(os.path.join(base, "index.html"), "w", encoding="utf-8") as f:
        f.write(index_page(arts))


def article_urls(arts):
    out = [(f"{SITE}/articulos/", TODAY)] if arts else []
    for a in arts:
        out += [(art_url(a, "es"), a["date"]), (art_url(a, "en"), a["date"])]
    return out


def merge_sitemap(arts):
    """Reescribe sitemap.xml con lo que ya tenía (productos de academy.py) + los artículos."""
    path = os.path.join(ROOT, "sitemap.xml")
    entries = {}
    if os.path.exists(path):
        with open(path, encoding="utf-8") as f:
            raw = f.read()
        for m in re.finditer(r"<url>(.*?)</url>", raw, re.S):
            loc = re.search(r"<loc>(.*?)</loc>", m.group(1))
            mod = re.search(r"<lastmod>(.*?)</lastmod>", m.group(1))
            if loc:
                entries[html.unescape(loc.group(1).strip())] = mod.group(1).strip() if mod else TODAY
    for u, d in article_urls(arts):
        entries[u] = d
    if f"{SITE}/" not in entries:
        entries[f"{SITE}/"] = TODAY
    with open(path, "w", encoding="utf-8") as f:
        f.write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n')
        for u, d in entries.items():
            f.write(f"  <url><loc>{html.escape(u)}</loc><lastmod>{d}</lastmod></url>\n")
        f.write("</urlset>\n")
    return len(entries)


# ------------------------------------------------------------------ Producto destacado
def pick_featured():
    prods = [p for p in load_json("catalog.json", {"products": []}).get("products", [])
             if p.get("kind") in ("book", "guide", "course") and (p.get("price_usd") or 0) > 0
             and str(p.get("pay_url") or "").startswith("https://") and p.get("images")]
    if not prods:
        return None
    dest = load_json(DEST_FILE, {})
    hist = [h for h in dest.get("history", []) if isinstance(h, dict)]
    week_ago = (datetime.strptime(TODAY, "%Y-%m-%d") - timedelta(days=7)).strftime("%Y-%m-%d")
    recent = {h["id"] for h in hist if h.get("date", "") >= week_ago}
    pool = [p for p in prods if p["id"] not in recent] or prods
    p = random.Random("dest" + TODAY).choice(sorted(pool, key=lambda x: x["id"]))
    hist = ([h for h in hist if h.get("date") != TODAY] + [{"date": TODAY, "id": p["id"]}])[-60:]
    save_json(DEST_FILE, {"date": TODAY, "id": p["id"], "title": p["title"], "history": hist})
    return p


# ------------------------------------------------------------------ Principal
def main():
    force = "--forzar" in sys.argv
    state = load_json(STATE_FILE, {})
    arts = load_json(ART_FILE, {"articulos": []}).get("articulos", [])
    news = []

    # 2) producto destacado (primero: no depende de Gemini)
    dest = load_json(DEST_FILE, {})
    feat_title = None
    if dest.get("date") != TODAY or force:
        try:
            p = pick_featured()
            if p:
                feat_title = p["title"].strip("\"“” ")
                news.append("destacado")
                log(f"Producto destacado de hoy: {p['id']}")
            else:
                log("No hay productos de pago con botón de compra para destacar.")
        except Exception as e:
            log(f"No pude elegir el destacado: {str(e)[:120]}")
    else:
        feat_title = dest.get("title")

    # 1) artículo del día
    new_art, fail = None, ""
    if state.get("article_date") != TODAY or force:
        try:
            new_art = make_article(state, arts)
            arts.insert(0, new_art)
            save_json(ART_FILE, {"updated": TODAY, "articulos": arts})
            state["article_date"] = TODAY
            news.append("articulo")
            log(f"Artículo nuevo: {new_art['slug']} ({new_art['es']['words']} / {new_art['en']['words']} palabras)")
        except Exception as e:
            fail = str(e)[:200]
            log(f"Hoy no hay artículo nuevo: {fail}")
    else:
        log("El artículo de hoy ya estaba hecho.")

    # páginas y mapa del sitio (siempre: así se arreglan solos si alguien los borra)
    try:
        write_pages(arts)
        n = merge_sitemap(arts)
        log(f"Páginas de artículos: {len(arts)} · mapa del sitio: {n} direcciones")
    except Exception as e:
        log(f"No pude escribir las páginas de artículos: {str(e)[:160]}")

    # 3) aviso por Telegram (solo si hay algo nuevo o un fallo que aún no te he contado hoy)
    first_today = state.get("notified") != TODAY
    fail_new = bool(fail) and state.get("fail_notified") != TODAY
    if news or fail_new:
        parts = []
        if new_art:
            parts.append(f"nuevo artículo «{new_art['es']['title']}» (ES/EN) → {art_url(new_art, 'es')}")
        if feat_title and ("destacado" in news or (first_today and new_art)):
            parts.append(f"producto destacado «{feat_title}»")
        msg = "✦ Web de Valmont actualizada hoy: " + ", ".join(parts) + "." if parts else "✦ Web de Valmont:"
        if fail_new:
            msg += (f"\nEl artículo del día no se pudo crear ({fail}). "
                    "La web sigue funcionando igual; lo vuelvo a intentar en la siguiente vuelta.")
            state["fail_notified"] = TODAY
        notify(msg)
        state["notified"] = TODAY
    state["date"] = TODAY
    state["log"] = (state.get("log", []) + [{"date": TODAY, "nuevo": news, "fallo": fail}])[-60:]
    save_json(STATE_FILE, state)
    return 0


if __name__ == "__main__":
    sys.exit(main())
