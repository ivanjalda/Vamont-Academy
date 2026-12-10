# -*- coding: utf-8 -*-
"""Oleada 150 · motores que SÍ cambian la web viva (solo páginas y datos seguros; precios, pagos y correos nunca)."""
import email.utils
import html
import json
import os
import re
import sys
import threading
from datetime import datetime, timezone

from base import HOY, esc, motor, texto_plano, titulo_de
from ayudas import corto, resultado
from m_seo import CSS, añadir_a_sitemap, pagina_base
from m_ventas import de_pago, gratis, tit, url_p
from perfil import EMAIL, R_ED, R_ING, R_SEO, R_VENTAS, R_RED, SITE

_CERROJO = threading.Lock()


def _articulos(ctx):
    return (ctx.json("data/articulos.json", {}) or {}).get("articulos", [])


def _temas(ctx):
    return (ctx.json("data/temas.json", {"temas": []}) or {"temas": []})["temas"]


def _palabras(t):
    return set(re.findall(r"[a-záéíóúñ]{5,}", (t or "").lower()))


def _blob(a, lang):
    v = a.get(lang) or {}
    return " ".join([v.get("title", ""), v.get("summary", ""), v.get("takeaway", "")])


def _tema_de(ctx, a, lang):
    b = _blob(a, lang).lower()
    mejor, pts = None, 0
    for t in _temas(ctx):
        n = sum(1 for w in t["es"].get("claves", []) + t["en"].get("claves", []) if w in b)
        if n > pts:
            mejor, pts = t, n
    return mejor


def _url_art(a, lang):
    return "%s/articulos/%s/%s" % (SITE, a["slug"], "en/" if lang == "en" else "")


def _aplicar_articulos(ctx):
    """Aplica en todos los artículos las migas, los relacionados y la llamada a la acción (con los datos que haya en data/live_*.json)."""
    sys.path.insert(0, ctx.ruta("scripts"))
    import importlib
    import extras_live
    importlib.reload(extras_live)
    n = 0
    with _CERROJO:
        for a in _articulos(ctx):
            for lang in ("es", "en"):
                rel = "articulos/%s/%sindex.html" % (a["slug"], "en/" if lang == "en" else "")
                h = ctx.leer(rel, None)
                if not h:
                    continue
                nuevo = extras_live.inyectar(h, a["slug"], lang)
                if nuevo != h and ctx.aplicar(rel, nuevo):
                    n += 1
    return n


@motor("relacionados_articulo", R_SEO, "Añade en cada artículo el bloque «Sigue leyendo» con 3-4 enlaces internos útiles (otros artículos, el tema y la biblioteca gratis) calculados por temática", "artículos + temas", "diaria", ventas=True, aplica=True)
def relacionados_articulo(ctx):
    arts = _articulos(ctx)
    salida = {}
    for a in arts:
        salida[a["slug"]] = {}
        for lang in ("es", "en"):
            mi = _palabras(_blob(a, lang))
            cand = sorted(((len(mi & _palabras(_blob(b, lang))), b["date"], b) for b in arts if b["slug"] != a["slug"]), key=lambda x: (x[0], x[1]), reverse=True)
            items = [{"url": _url_art(b, lang), "t": b[lang]["title"]} for _, _, b in cand[:2]]
            tema = _tema_de(ctx, a, lang)
            if tema:
                items.append({"url": "%s/%s/%s/" % (SITE, "temas" if lang == "es" else "topics", tema["id"]), "t": tema[lang]["h1"]})
            items.append({"url": SITE + "/#/s/free", "t": "Biblioteca gratuita de Valmont & Co." if lang == "es" else "Valmont & Co. free library"})
            salida[a["slug"]][lang] = items
    ctx.aplicar("data/live_relacionados.json", json.dumps(salida, ensure_ascii=False, indent=1, sort_keys=True) + "\n")
    n = _aplicar_articulos(ctx)
    return {"resumen": "«Sigue leyendo» calculado para %d artículos ×2 idiomas · %d páginas actualizadas" % (len(arts), n), "metricas": {"paginas_actualizadas": n}}


@motor("cta_articulo_producto", R_VENTAS, "Pone al final de cada artículo una llamada a la acción honesta hacia el recurso gratis o el libro de la propia academia que mejor encaja con su tema (convierte tráfico que ya existe)", "artículos + catálogo + temas", "diaria", ventas=True, aplica=True)
def cta_articulo_producto(ctx):
    cat = {p["id"]: p for p in ctx.catalogo()}
    salida = {}
    for a in _articulos(ctx):
        salida[a["slug"]] = {}
        for lang in ("es", "en"):
            tema = _tema_de(ctx, a, lang)
            ids = (tema or {}).get("productos", [])
            prods = [cat[i] for i in ids if i in cat and cat[i]["lang"] == lang]
            libre = [p for p in prods if p["kind"] == "free"] or gratis(ctx, lang)[:1]
            pago = [p for p in prods if p["kind"] in ("book", "guide")]
            p = (libre or pago or de_pago(ctx, lang))[0] if (libre or pago or de_pago(ctx, lang)) else None
            if not p:
                continue
            esgratis = p["kind"] == "free"
            u = "%s?utm_source=articulo&utm_medium=cta&utm_campaign=%s" % (url_p(p), a["slug"][:30])
            if lang == "es":
                txt = "Si este tema te interesa, el siguiente paso es «%s». %s" % (corto(tit(p), 80), "Es gratis." if esgratis else "Contenido educativo; no es asesoramiento financiero.")
                salida[a["slug"]][lang] = {"t": "Siguiente paso", "txt": txt, "url": u, "btn": "Descargar gratis" if esgratis else "Ver la ficha"}
            else:
                txt = "If this topic interests you, the next step is “%s”. %s" % (corto(tit(p), 80), "It is free." if esgratis else "Educational content; not financial advice.")
                salida[a["slug"]][lang] = {"t": "Next step", "txt": txt, "url": u, "btn": "Download free" if esgratis else "See the details"}
    ctx.aplicar("data/live_cta.json", json.dumps(salida, ensure_ascii=False, indent=1, sort_keys=True) + "\n")
    n = _aplicar_articulos(ctx)
    return {"resumen": "Llamada a la acción propia en %d artículos ×2 idiomas · %d páginas actualizadas" % (len(salida), n), "metricas": {"paginas_actualizadas": n},
            "acciones": ["Medir clics con utm_medium=cta en la analítica propia"]}


@motor("breadcrumbs_articulos", R_SEO, "Pone migas de pan (BreadcrumbList de schema.org) en todos los artículos y comprueba que cada uno las tenga", "artículos", "diaria", aplica=True)
def breadcrumbs_articulos(ctx):
    n = _aplicar_articulos(ctx)
    sin = []
    for a in _articulos(ctx):
        for lang in ("es", "en"):
            h = ctx.leer("articulos/%s/%sindex.html" % (a["slug"], "en/" if lang == "en" else ""))
            if h and "BreadcrumbList" not in h:
                sin.append("%s/%s" % (a["slug"][:40], lang))
    return resultado(sin, "Todos los artículos tienen migas de pan (%d páginas actualizadas hoy)" % n, "%d artículos sin migas de pan", "Revisar: %s", sin)


_404 = ('<h1>Esta página no existe · This page does not exist</h1><p class="lead">Puede que el enlace haya cambiado. Estos son los mejores sitios para seguir.</p>'
        '<p class="lead">The link may have changed. Here are the best places to continue.</p>'
        '<div class="cards"><div class="card"><h3>Biblioteca gratuita</h3><p>Introducciones y capítulos completos, gratis y sin registro.</p><a class="btn" href="/#/s/free">Entrar gratis</a></div>'
        '<div class="card"><h3>Free library</h3><p>Free introductions and full chapters, no sign-up.</p><a class="btn" href="/?lang=en#/s/free">Open the library</a></div>'
        '<div class="card"><h3>Guías gratis</h3><p>Cómo empezar a invertir, ETF, REIT, inflación…</p><a class="btn gh" href="/aprende/">Ver guías</a></div>'
        '<div class="card"><h3>Free guides</h3><p>How to start investing, ETFs, REITs, inflation…</p><a class="btn gh" href="/learn/">See guides</a></div>'
        '<div class="card"><h3>Temas</h3><p>Todo ordenado por tema.</p><a class="btn gh" href="/temas/">Ver temas</a></div>'
        '<div class="card"><h3>Topics</h3><p>Everything by topic.</p><a class="btn gh" href="/topics/">See topics</a></div></div>'
        '<div class="aviso">Contenido educativo. No es asesoramiento financiero personalizado. Invertir conlleva riesgo de pérdida.</div>')


@motor("pagina_404_recupera", R_ING, "Crea la página 404 de la marca (hoy GitHub muestra una genérica): recupera al visitante perdido con la biblioteca gratis, guías y temas", "repo", "diaria", ventas=True, aplica=True)
def pagina_404_recupera(ctx):
    actual = ctx.leer("404.html", None)
    if actual and "<!--bv:404-->" not in actual:
        return {"estado": "ok", "resumen": "Ya existe una página 404 propia; no se toca"}
    h = pagina_base("es", "Página no encontrada · Page not found", "Esta página no existe. Biblioteca gratuita, guías y temas de Valmont & Co.", SITE + "/404.html", None, _404)
    h = re.sub(r'<link rel="canonical"[^>]*>', '<meta name="robots" content="noindex,follow">', h, 1)
    h = re.sub(r'<script type="application/ld\+json">.*?</script>', "", h, flags=re.S)
    h = h.replace("<!doctype html>", "<!doctype html><!--bv:404-->", 1)
    cambio = ctx.aplicar("404.html", h)
    return {"resumen": "Página 404 de la marca %s" % ("publicada" if cambio else "al día"), "metricas": {"cambio": cambio}}


@motor("llms_txt", R_SEO, "Publica /llms.txt: mapa corto y veraz de la web para asistentes de IA y buscadores con IA (qué es la marca, guías gratis, temas y glosario)", "páginas del repo", "semanal", ventas=True, aplica=True)
def llms_txt(ctx):
    def lista(prefijos, titulo):
        out = []
        for r, h in sorted(ctx.paginas().items()):
            if r.startswith(prefijos) and r.endswith("index.html") and r.count("/") == 2:
                t = re.sub(r"\s*·\s*Valmont.*$", "", titulo_de(h)).strip()
                if t:
                    out.append("- [%s](%s)" % (t, ctx.url_de(r)))
        return ["## " + titulo] + out[:25] + [""] if out else []
    L = ["# Valmont & Co.", "", "> Academia digital de libros, guías y cursos de inversión en bolsa en español e inglés, de Community16 LLC (EE. UU.). Contenido educativo: no es asesoramiento financiero y invertir implica riesgo de pérdida.", "",
         "Idiomas: español e inglés. Contacto: %s. Aviso legal: %s/legal/" % (EMAIL, SITE), ""]
    L += lista(("aprende/",), "Guías gratis (español)") + lista(("learn/",), "Free guides (English)") + lista(("temas/",), "Temas") + lista(("topics/",), "Topics")
    L += ["## Más", "- [Glosario de bolsa](%s/glosario/)" % SITE, "- [Glossary](%s/glossary/)" % SITE, "- [Artículos](%s/articulos/)" % SITE, "- [Feed de artículos](%s/feeds/articulos.xml)" % SITE, "- [Mapa del sitio](%s/sitemap.xml)" % SITE, ""]
    cambio = ctx.aplicar("llms.txt", "\n".join(L))
    return {"resumen": "llms.txt %s (%d líneas)" % ("actualizado" if cambio else "al día", len(L))}


@motor("rss_articulos", R_ED, "Publica el feed RSS de artículos (feeds/articulos.xml, ES y EN) para lectores de noticias, agregadores y la IA de búsqueda", "data/articulos.json", "diaria", ventas=True, aplica=True)
def rss_articulos(ctx):
    items = []
    for a in sorted(_articulos(ctx), key=lambda x: x["date"], reverse=True)[:30]:
        for lang in ("es", "en"):
            v = a.get(lang) or {}
            if not v.get("title"):
                continue
            try:
                f = email.utils.format_datetime(datetime.strptime(a["date"], "%Y-%m-%d").replace(tzinfo=timezone.utc))
            except ValueError:
                f = ""
            items.append("<item><title>%s</title><link>%s</link><guid>%s</guid><pubDate>%s</pubDate><description>%s</description></item>" % (
                esc(v["title"]), _url_art(a, lang), _url_art(a, lang), f, esc(v.get("summary", ""))))
    xml = ('<?xml version="1.0" encoding="UTF-8"?>\n<rss version="2.0"><channel><title>Valmont &amp; Co. · Artículos / Articles</title><link>%s/articulos/</link>'
           '<description>Educación sobre inversión en bolsa. Educational content, not financial advice.</description><language>es</language>%s</channel></rss>\n' % (SITE, "".join(items)))
    cambio = ctx.aplicar("feeds/articulos.xml", xml)
    return {"resumen": "Feed RSS con %d entradas %s" % (len(items), "actualizado" if cambio else "al día")}


def _tarjetas(prods, canal):
    out = []
    for p in prods:
        u = "%s?utm_source=%s&utm_medium=social&utm_campaign=bio" % (url_p(p), canal)
        out.append('<div class="card"><h3>%s</h3><a class="btn" href="%s">%s</a></div>' % (esc(corto(tit(p), 80)), esc(u), "Gratis" if p["kind"] == "free" else "Ver"))
    return "".join(out)


@motor("pagina_links_bio", R_RED, "Publica /links/ (ES) y /links/en/: la página «enlace en la bio» de Instagram, TikTok y Pinterest con la biblioteca gratis, los libros y los temas, con UTM por canal", "catálogo + temas", "semanal", ventas=True, aplica=True)
def pagina_links_bio(ctx):
    hechos = 0
    for lang, base in (("es", "links"), ("en", "links/en")):
        g = gratis(ctx, lang)[:3]
        pg = sorted(de_pago(ctx, lang), key=lambda p: p["price_usd"])[:3]
        t1, t2 = ("Empieza gratis", "Libros y cursos") if lang == "es" else ("Start free", "Books and courses")
        h1 = "Valmont & Co. · Enlaces" if lang == "es" else "Valmont & Co. · Links"
        cuerpo = ('<h1>%s</h1><p class="lead">%s</p><h2>%s</h2><div class="cards">%s</div><h2>%s</h2><div class="cards">%s</div>'
                  '<p><a class="btn gh" href="%s">%s</a> <a class="btn gh" href="%s">%s</a></p><div class="aviso">%s</div>') % (
            h1, "Aprende a invertir con calma: biblioteca gratuita, libros y cursos." if lang == "es" else "Learn to invest calmly: free library, books and courses.", t1, _tarjetas(g, "bio"), t2, _tarjetas(pg, "bio"),
            "/temas/" if lang == "es" else "/topics/", "Todos los temas" if lang == "es" else "All topics", "/aprende/" if lang == "es" else "/learn/", "Guías gratis" if lang == "es" else "Free guides",
            "Contenido educativo. No es asesoramiento financiero personalizado. Invertir conlleva riesgo de pérdida." if lang == "es" else "Educational content. Not personalized financial advice. Investing involves risk of loss.")
        h = pagina_base(lang, h1, "Enlaces de Valmont & Co." if lang == "es" else "Valmont & Co. links", "%s/%s/" % (SITE, base), "%s/%s/" % (SITE, "links/en" if lang == "es" else "links"), cuerpo)
        h = h.replace('<meta name="description"', '<meta name="robots" content="noindex,follow"><meta name="description"', 1)
        hechos += 1 if ctx.aplicar(base + "/index.html", h) else 0
    return {"resumen": "Páginas /links/ ES y EN %s (enlaces con UTM por canal)" % ("publicadas" if hechos else "al día")}


@motor("kit_prensa_pagina", R_ED, "Publica /prensa/ y /press/: ficha de marca para periodistas y socios con datos verificables (qué es, qué ofrece, logos, contacto) para ganar enlaces", "config + catálogo", "semanal", ventas=True, aplica=True)
def kit_prensa_pagina(ctx):
    cat = ctx.catalogo()
    n = {k: sum(1 for p in cat if p["kind"] == k) for k in ("book", "course", "free", "subscription")}
    cfg = ctx.json("data/config.json", {}) or {}
    urls = []
    hechos = 0
    for lang, base in (("es", "prensa"), ("en", "press")):
        es = lang == "es"
        cuerpo = ('<h1>%s</h1><p class="lead">%s</p><h2>%s</h2><ul><li>%s</li><li>%s</li><li>%s</li><li>%s</li></ul>'
                  '<h2>%s</h2><p><a class="btn" href="/assets/brand/valmont-logo.png">%s</a> <a class="btn gh" href="/assets/brand/vc-seal.png">%s</a></p><p class="muted">%s</p>'
                  '<h2>%s</h2><p>%s · %s</p><h2>%s</h2><p>%s</p><h2>%s</h2><p>%s</p><div class="aviso">%s</div>') % (
            "Kit de prensa" if es else "Press kit", "Valmont & Co. es una academia digital de libros, guías y cursos de inversión en bolsa, en español e inglés." if es else
            "Valmont & Co. is a digital academy of investing books, guides and courses in English and Spanish.",
            "Datos verificables" if es else "Verifiable facts",
            ("Propietaria: %s" % cfg.get("company", "Community16 LLC")) if es else ("Owner: %s" % cfg.get("company", "Community16 LLC")),
            ("Catálogo actual: %d libros, %d cursos, %d recursos gratuitos y %d suscripciones" % (n["book"], n["course"], n["free"], n["subscription"])) if es else
            ("Current catalog: %d books, %d courses, %d free resources and %d subscriptions" % (n["book"], n["course"], n["free"], n["subscription"])),
            "Idiomas: español e inglés" if es else "Languages: English and Spanish", "Pago seguro con Stripe; entrega digital" if es else "Secure payment with Stripe; digital delivery",
            "Logotipos" if es else "Logos", "Logotipo (PNG)" if es else "Logo (PNG)", "Sello (PNG)" if es else "Seal (PNG)",
            "Colores de marca: azul noche #0b1220 y dorado #c9a45c." if es else "Brand colors: midnight blue #0b1220 and gold #c9a45c.",
            "Contacto" if es else "Contact", EMAIL, SITE,
            "Temas que cubrimos" if es else "Topics we cover", ("; ".join(t["es" if es else "en"]["h1"] for t in _temas(ctx)) + ". Todo en formato digital y con recursos gratuitos para empezar.") if es else
            ("; ".join(t["en"]["h1"] for t in _temas(ctx)) + ". Everything is digital, with free resources to get started."),
            "Cómo trabajamos" if es else "How we work", "Publicamos educación, no recomendaciones personales: cada página lleva el aviso de que invertir implica riesgo de pérdida, no prometemos resultados y solo mostramos opiniones reales con permiso de quien las escribe. Las fichas de producto indican precio, formato, idioma y política de devolución antes del pago." if es else
            "We publish education, not personal recommendations: every page carries the notice that investing involves risk of loss, we do not promise results and we only show real reviews with their author's permission. Product pages state price, format, language and refund policy before payment.",
            "Contenido educativo. No es asesoramiento financiero. Invertir conlleva riesgo de pérdida." if es else "Educational content. Not financial advice. Investing involves risk of loss.")
        h = pagina_base(lang, "Kit de prensa" if es else "Press kit", "Datos de marca, logotipos y contacto de Valmont & Co." if es else "Brand facts, logos and contact for Valmont & Co.",
                        "%s/%s/" % (SITE, base), "%s/%s/" % (SITE, "press" if es else "prensa"), cuerpo)
        hechos += 1 if ctx.aplicar(base + "/index.html", h) else 0
        urls.append("%s/%s/" % (SITE, base))
    añadir_a_sitemap(ctx, urls)
    return {"resumen": "Kit de prensa ES/EN %s" % ("publicado" if hechos else "al día"), "metricas": {"paginas": 2}}
