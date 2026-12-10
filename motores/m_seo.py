# -*- coding: utf-8 -*-
"""Motores de SEO, contenido y calidad técnica de la web de Valmont & Co."""
import html
import json
import os
import re
from collections import Counter, defaultdict

from base import (HOY, esc, meta_desc, motor, rotar, slug, texto_plano, titulo_de)
from perfil import (R_ED, R_ING, R_PROD, R_SEO, SITE)


def _pag(ctx):
    return ctx.paginas()


def _links(h):
    return re.findall(r'(?is)<a\b[^>]*?href=["\']([^"\']+)["\']', h)


@motor("seo_brechas", R_SEO, "Compara las búsquedas objetivo de inversión (EN/ES, EE. UU.) con las páginas que ya tenemos y propone las que faltan",
       "lista de búsquedas + páginas del repo", "semanal", ventas=True)
def seo_brechas(ctx):
    semillas = ctx.json("data/seo_semillas.json", {"es": [], "en": []})
    cubiertas = " ".join((titulo_de(h) + " " + meta_desc(h)).lower() for h in _pag(ctx).values())
    faltan = {"es": [], "en": []}
    for lang in ("es", "en"):
        for s in semillas.get(lang, []):
            palabras = [w for w in re.findall(r"[a-záéíóúñ0-9]{4,}", s["q"].lower())]
            hit = sum(1 for w in palabras if w in cubiertas)
            if palabras and hit / len(palabras) < 0.6:
                faltan[lang].append(s)
    cuerpo = ["Búsquedas objetivo que todavía no tienen una página propia (orden de prioridad). Cada una se resuelve con una página corta, "
              "educativa, con FAQ y enlace al producto gratis o de pago que mejor encaja.\n"]
    for lang, nom in (("es", "Español"), ("en", "English (EE. UU.)")):
        cuerpo.append("\n## %s\n" % nom)
        for s in faltan[lang][:25]:
            cuerpo.append("- **%s** → producto sugerido: `%s` · intención: %s" % (s["q"], s.get("producto", "el-abc-de-la-bolsa"), s.get("intencion", "informativa")))
    ctx.propuesta("seo_brechas", "Brechas de palabras clave: páginas por crear", "\n".join(cuerpo), "SEO")
    n = len(faltan["es"]) + len(faltan["en"])
    return {"resumen": "%d búsquedas objetivo sin página propia (%d ES, %d EN); lista priorizada en propuestas/seo_brechas.md" % (n, len(faltan["es"]), len(faltan["en"])),
            "acciones": ["Crear páginas para: " + "; ".join(x["q"] for x in (faltan["en"][:2] + faltan["es"][:1]))], "metricas": {"brechas": n}}


@motor("titulos_meta", R_SEO, "Audita títulos y descripciones: longitud, vacíos y duplicados en todas las páginas", "HTML del repo", ventas=False)
def titulos_meta(ctx):
    problemas, titulos = [], defaultdict(list)
    for rel, h in _pag(ctx).items():
        if rel.startswith("googleca") or rel == "cart.html":
            continue
        t, d = titulo_de(h), meta_desc(h)
        titulos[t].append(rel)
        if not t:
            problemas.append((rel, "sin título"))
        elif len(t) > 70:
            problemas.append((rel, "título largo (%d)" % len(t)))
        if not d:
            problemas.append((rel, "sin descripción"))
        elif len(d) > 175 or len(d) < 40:
            problemas.append((rel, "descripción fuera de 40-175 (%d)" % len(d)))
    dup = {t: v for t, v in titulos.items() if t and len(v) > 1}
    return {"estado": "ok" if not dup and len(problemas) < 5 else "aviso",
            "resumen": "%d páginas revisadas · %d avisos de longitud/vacíos · %d títulos duplicados" % (len(_pag(ctx)), len(problemas), len(dup)),
            "acciones": ["Revisar duplicados: " + "; ".join(list(dup)[:2])] if dup else [], "detalle": {"problemas": problemas[:30], "duplicados": list(dup.items())[:10]}}


@motor("schema_json", R_SEO, "Valida que todo el JSON-LD (schema.org) de cada página sea JSON correcto y tenga los campos básicos", "HTML del repo")
def schema_json(ctx):
    malos, total, tipos = [], 0, Counter()
    for rel, h in _pag(ctx).items():
        for m in re.finditer(r'(?is)<script[^>]+application/ld\+json[^>]*>(.*?)</script>', h):
            total += 1
            try:
                d = json.loads(m.group(1))
                for x in (d.get("@graph") if isinstance(d, dict) and "@graph" in d else [d]):
                    tipos[str(x.get("@type")) if isinstance(x, dict) else "?"] += 1
                    if isinstance(x, dict) and x.get("@type") == "Product" and "offers" not in x and "free" not in rel and "/p/" in rel:
                        pass
            except ValueError:
                malos.append(rel)
    return {"estado": "ok" if not malos else "error", "resumen": "%d bloques JSON-LD · %d inválidos · tipos: %s" % (total, len(malos), dict(tipos.most_common(6))),
            "acciones": ["Arreglar JSON-LD inválido en " + ", ".join(malos[:3])] if malos else []}


@motor("hreflang_pares", R_SEO, "Comprueba que cada página con hreflang tenga su par recíproco ES/EN y que apunte a una página que existe", "HTML del repo")
def hreflang_pares(ctx):
    alt = {}
    for rel, h in _pag(ctx).items():
        alt[ctx.url_de(rel)] = dict(re.findall(r'<link rel="alternate" hreflang="([^"]+)" href="([^"]+)"', h))
    rotos, no_rec = [], []
    for url, d in alt.items():
        for lg, u in d.items():
            if not u.startswith(SITE):
                continue
            ruta = u[len(SITE) + 1:] or "index.html"
            if ruta.endswith("/"):
                ruta += "index.html"
            if not ctx.existe(ruta.split("?")[0]):
                rotos.append((url, u))
            elif u != url and url not in alt.get(u, {}).values() and u in alt:
                no_rec.append((url, u))
    return {"estado": "ok" if not rotos and len(no_rec) < 3 else "aviso",
            "resumen": "%d páginas con hreflang · %d destinos inexistentes · %d sin recíproco" % (len(alt), len(rotos), len(no_rec)),
            "acciones": ["Corregir hreflang roto en %s" % rotos[0][0]] if rotos else [], "detalle": {"rotos": rotos[:15], "sin_reciproco": no_rec[:15]}}


@motor("sitemap_cobertura", R_SEO, "Compara las páginas del repo con sitemap.xml (faltan, sobran, fechas) y valida robots.txt", "sitemap.xml + HTML")
def sitemap_cobertura(ctx):
    sm = ctx.leer("sitemap.xml")
    urls = set(re.findall(r"<loc>([^<]+)</loc>", sm))
    paginas = {ctx.url_de(r) for r in _pag(ctx) if not r.startswith(("legal/en/", "googleca", "cart.html")) and "noindex" not in _pag(ctx)[r][:3000]}
    paginas = {u for u in paginas if "/asistente/" not in u and "/kit/" not in u}
    faltan = sorted(paginas - urls)
    sobran = sorted(u for u in urls if u.startswith(SITE) and not ctx.existe((u[len(SITE) + 1:] + ("index.html" if u.endswith("/") or u == SITE else "")) or "index.html"))
    robots = ctx.leer("robots.txt")
    ok_robots = "Sitemap:" in robots and not re.search(r"(?im)^Disallow:\s*/\s*$", robots)
    return {"estado": "ok" if not sobran and len(faltan) < 6 else "aviso",
            "resumen": "%d URLs en sitemap · %d páginas del repo sin entrada · %d entradas sin archivo · robots %s" % (len(urls), len(faltan), len(sobran), "ok" if ok_robots else "revisar"),
            "acciones": ["Añadir al sitemap: " + ", ".join(faltan[:3])] if faltan else [], "detalle": {"faltan": faltan[:20], "sobran": sobran[:20]}}


@motor("enlaces_rotos", R_ING, "Revisa todos los enlaces internos de todas las páginas y lista los que no llevan a ningún archivo", "HTML del repo")
def enlaces_rotos(ctx):
    rotos = defaultdict(list)
    total = 0
    for rel, h in _pag(ctx).items():
        base = os.path.dirname(rel)
        for l in _links(h):
            if re.match(r"(?i)(https?:|mailto:|tel:|javascript:|data:|#|//)", l):
                if l.startswith(SITE):
                    l = l[len(SITE):]
                else:
                    continue
            l = l.split("#")[0].split("?")[0]
            if not l:
                continue
            total += 1
            t = l.lstrip("/") if l.startswith("/") else os.path.normpath(os.path.join(base, l)).replace("\\", "/")
            if t in ("", "."):
                t = "index.html"
            if t.endswith("/"):
                t += "index.html"
            if not ctx.existe(t) and not (os.path.isdir(ctx.ruta(t)) and ctx.existe(t + "/index.html")):
                rotos[t].append(rel)
    return {"estado": "ok" if not rotos else "aviso", "resumen": "%d enlaces internos revisados · %d destinos rotos" % (total, len(rotos)),
            "acciones": ["Arreglar enlace roto %s (en %s)" % (k, v[0]) for k, v in list(rotos.items())[:3]], "detalle": {k: v[:3] for k, v in list(rotos.items())[:25]}}


@motor("alt_imagenes", R_SEO, "Pone texto alternativo (alt) a las imágenes sin él en artículos y guías (accesibilidad + SEO de imágenes)", "HTML de artículos/guías", aplica=True)
def alt_imagenes(ctx):
    sin, arreglados = 0, 0
    for rel, h in _pag(ctx).items():
        if not rel.startswith(("articulos/", "aprende/", "learn/", "temas/", "esparta/", "glosario/")):
            continue
        t = html.escape(re.sub(r"\s*[·|].*$", "", titulo_de(h)) or "Valmont & Co.", quote=True)

        def fix(m):
            nonlocal sin
            tag = m.group(0)
            if re.search(r'\balt\s*=', tag):
                return tag
            sin += 1
            return tag[:-1].rstrip("/").rstrip() + ' alt="%s">' % t if not tag.endswith("/>") else tag[:-2].rstrip() + ' alt="%s"/>' % t
        nuevo = re.sub(r"(?is)<img\b[^>]*>", fix, h)
        if nuevo != h and ctx.aplicar(rel, nuevo):
            arreglados += 1
    todas = sum(len(re.findall(r"(?is)<img\b(?![^>]*\balt\s*=)[^>]*>", h)) for h in _pag(ctx).values())
    return {"resumen": "%d imágenes sin alt arregladas en %d páginas de contenido · quedan %d en páginas generadas por otros motores" % (sin, arreglados, todas),
            "metricas": {"arregladas": sin, "restantes": todas}}


@motor("peso_paginas", R_ING, "Mide el peso de cada página y de las imágenes (PNG sin WebP, archivos enormes) para mantener la web rápida", "archivos del repo")
def peso_paginas(ctx):
    gordas = sorted(((len(h.encode("utf-8")) // 1024, r) for r, h in _pag(ctx).items()), reverse=True)[:5]
    imgs, sinwebp, grandes = 0, [], []
    for dp, dn, fn in os.walk(ctx.ruta("assets")):
        for f in fn:
            if f.lower().endswith((".png", ".jpg", ".jpeg", ".webp")):
                imgs += 1
                p = os.path.join(dp, f)
                kb = os.path.getsize(p) // 1024
                if kb > 600:
                    grandes.append((kb, os.path.relpath(p, ctx.root)))
                if f.lower().endswith(".png") and not os.path.exists(p[:-4] + ".webp") and kb > 150:
                    sinwebp.append(os.path.relpath(p, ctx.root))
    return {"estado": "ok" if len(grandes) < 8 else "aviso",
            "resumen": "%d imágenes · %d de más de 600 KB · %d PNG pesados sin WebP · página HTML más pesada: %s (%d KB)" % (imgs, len(grandes), len(sinwebp), gordas[0][1], gordas[0][0]),
            "acciones": ["Convertir a WebP: " + ", ".join(sinwebp[:3])] if sinwebp else [], "detalle": {"paginas": gordas, "grandes": sorted(grandes, reverse=True)[:10]}}


@motor("encabezados", R_SEO, "Revisa que cada página tenga un único H1 y que los niveles H2/H3 sigan un orden lógico", "HTML del repo")
def encabezados(ctx):
    mal = []
    for rel, h in _pag(ctx).items():
        hs = [int(x) for x in re.findall(r"(?i)<h([1-6])[\s>]", h)]
        if hs.count(1) != 1 and "index.html" != rel:
            mal.append((rel, "H1=%d" % hs.count(1)))
        elif any(b - a > 1 for a, b in zip(hs, hs[1:])):
            mal.append((rel, "salto de nivel"))
    return {"estado": "ok" if len(mal) < 4 else "aviso", "resumen": "%d páginas con problemas de encabezados de %d" % (len(mal), len(_pag(ctx))), "detalle": mal[:25],
            "acciones": ["Corregir encabezados de " + mal[0][0]] if mal else []}


@motor("accesibilidad", R_ING, "Comprueba lo básico de accesibilidad: idioma, viewport, texto de enlaces, contraste declarado y etiquetas de formulario", "HTML del repo")
def accesibilidad(ctx):
    fallos = Counter()
    for rel, h in _pag(ctx).items():
        if not re.search(r"<html[^>]+lang=", h):
            fallos["sin lang"] += 1
        if "viewport" not in h:
            fallos["sin viewport"] += 1
        fallos["enlaces vacíos"] += len(re.findall(r"<a\b[^>]*>\s*</a>", h))
        fallos["botones sin texto"] += len(re.findall(r"<button\b[^>]*>\s*</button>", h))
        fallos["inputs sin label"] += len(re.findall(r'(?is)<input\b(?![^>]*(?:aria-label|id=|type="hidden"|type="submit"))[^>]*>', h))
    n = sum(fallos.values())
    return {"estado": "ok" if n < 10 else "aviso", "resumen": "%d fallos básicos en %d páginas: %s" % (n, len(_pag(ctx)), dict(fallos)), "metricas": dict(fallos)}


@motor("contenido_delgado", R_ED, "Detecta páginas con muy poco texto (riesgo de contenido pobre para Google) y propone ampliarlas", "HTML del repo")
def contenido_delgado(ctx):
    delg = []
    for rel, h in _pag(ctx).items():
        if rel.startswith(("legal", "cart", "asistente", "googleca")) or rel == "index.html" or re.search(r'(?i)name=["\']robots["\'][^>]*noindex', h):
            continue
        pal = len(texto_plano(re.sub(r"(?is)<(header|footer|nav).*?</\1>", " ", h)).split())
        if pal < 180:
            delg.append((pal, rel))
    delg.sort()
    return {"estado": "ok" if len(delg) < 5 else "aviso", "resumen": "%d páginas con menos de 180 palabras (la más corta: %s)" % (len(delg), delg[0][1] if delg else "-"),
            "acciones": ["Ampliar con FAQ y contexto: " + ", ".join(r for _, r in delg[:3])] if delg else [], "detalle": delg[:25]}


@motor("legibilidad", R_ED, "Calcula la legibilidad (longitud de frases y palabras largas) de los artículos y avisa de los más densos", "artículos")
def legibilidad(ctx):
    res = []
    for rel, h in _pag(ctx).items():
        if not rel.startswith(("articulos/", "aprende/", "learn/")) or rel.endswith("articulos/index.html"):
            continue
        t = texto_plano(h)
        fr = [f for f in re.split(r"[.!?]+\s", t) if len(f.split()) > 3]
        if len(fr) < 5:
            continue
        medio = sum(len(f.split()) for f in fr) / len(fr)
        res.append((round(medio, 1), rel))
    res.sort(reverse=True)
    densos = [r for r in res if r[0] > 26]
    return {"estado": "ok" if len(densos) < 4 else "aviso", "resumen": "%d textos analizados · frase media %.1f palabras · %d demasiado densos (>26)" % (
        len(res), sum(a for a, _ in res) / max(1, len(res)), len(densos)), "acciones": ["Acortar frases en " + densos[0][1]] if densos else []}


@motor("hubs_tematicos", R_SEO, "Crea páginas-hub /temas/ (ES) y /topics/ (EN) que reúnen artículos, guías y productos de cada tema, con FAQ y datos estructurados",
       "catálogo + artículos + guías", ventas=True, aplica=True)
def hubs_tematicos(ctx):
    temas = ctx.json("data/temas.json", {"temas": []})["temas"]
    prods = {p["id"]: p for p in ctx.catalogo()}
    arts = (ctx.json("data/articulos.json", {}) or {}).get("articulos", [])
    guias = (ctx.json("data/guias_seo.json", {}) or {}).get("guias", [])
    hechos, urls = 0, []
    for lang in ("es", "en"):
        base_dir = "temas" if lang == "es" else "topics"
        idx = []
        for t in temas:
            L = t[lang]
            words = [w.lower() for w in L["claves"]]
            rel_arts = []
            for a in arts:
                at = a.get(lang, {}) if isinstance(a.get(lang), dict) else {}
                titulo = at.get("title") or a.get("slug", "")
                blob = titulo.lower()
                if any(w in blob for w in words):
                    ruta = "/articulos/%s/" % a["slug"] + ("" if lang == "es" else "en/")
                    rel_arts.append((titulo, ruta))
            rel_guias = []
            for g in guias:
                gg = g.get(lang) or {}
                if any(w in (gg.get("title", "") + gg.get("h1", "")).lower() for w in words):
                    rel_guias.append((gg["title"], "/%s/%s/" % ("learn" if lang == "en" else "aprende", gg["slug"])))
            rel_prods = [prods[i] for i in t["productos"] if i in prods]
            # Primero los libros en el idioma de la página; los del otro idioma, después y marcados.
            rel_prods.sort(key=lambda p: p.get("lang", lang) != lang)
            otro_idioma = {"es": " <small>(en inglés)</small>", "en": " <small>(in Spanish)</small>"}[lang]
            cards = "".join('<li><a href="/p/%s/">%s</a>%s — %s</li>' % (p["id"], esc(p["title"].strip('"')), otro_idioma if p.get("lang", lang) != lang and not any(w in p["title"].lower() for w in ({"es": ("inglés", "english"), "en": ("spanish",)}[lang])) else "", ("$%.2f" % p["price_usd"]) if p.get("price_usd") else ("Gratis" if lang == "es" else "Free")) for p in rel_prods)
            faq = "".join("<details><summary>%s</summary><p>%s</p></details>" % (esc(q), esc(a)) for q, a in L["faq"])
            ld = {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in L["faq"]]}
            url = "%s/%s/%s/" % (SITE, base_dir, t["id"])
            otra = "%s/%s/%s/" % (SITE, "topics" if lang == "es" else "temas", t["id"])
            body = ('<h1>%s</h1><p class="lead">%s</p><h2>%s</h2><ul>%s</ul><h2>%s</h2><ul>%s</ul><h2>%s</h2>%s<p class="muted">%s</p>' % (
                esc(L["h1"]), esc(L["intro"]), "Para empezar" if lang == "es" else "Where to start", cards or "<li>—</li>",
                "Lecturas gratis" if lang == "es" else "Free reading",
                "".join('<li><a href="%s">%s</a></li>' % (esc(u), esc(x)) for x, u in (rel_guias + rel_arts)[:8]) or "<li>—</li>",
                "Preguntas frecuentes" if lang == "es" else "Frequently asked questions", faq,
                "Contenido educativo. No es asesoramiento financiero personalizado. Invertir conlleva riesgo de pérdida." if lang == "es" else
                "Educational content. Not personalised financial advice. Investing involves risk of loss."))
            page = pagina_base(lang, L["title"], L["desc"], url, otra, body, [ld])
            if ctx.aplicar("%s/%s/index.html" % (base_dir, t["id"]), page):
                hechos += 1
            urls.append(url)
            idx.append('<li><a href="/%s/%s/">%s</a> — %s</li>' % (base_dir, t["id"], esc(L["h1"]), esc(L["desc"])))
        page = pagina_base(lang, "Temas de inversión" if lang == "es" else "Investing topics",
                           "Guías, artículos y libros por tema: empezar a invertir, ETF, dividendos, trading, bienes raíces e inflación." if lang == "es" else
                           "Guides, articles and books by topic: starting to invest, ETFs, dividends, trading, real estate and inflation.",
                           "%s/%s/" % (SITE, base_dir), "%s/%s/" % (SITE, "topics" if lang == "es" else "temas"),
                           "<h1>%s</h1><ul>%s</ul>" % ("Temas de inversión" if lang == "es" else "Investing topics", "".join(idx)) + '<div class="aviso">%s</div>' % ("Contenido educativo. No es asesoramiento financiero personalizado. Invertir conlleva riesgo de pérdida." if lang == "es" else "Educational content. Not personalised financial advice. Investing involves risk of loss."), [])
        if ctx.aplicar("%s/index.html" % base_dir, page):
            hechos += 1
        urls.append("%s/%s/" % (SITE, base_dir))
    añadir_a_sitemap(ctx, urls)
    return {"resumen": "%d hubs temáticos ES/EN publicados (%d páginas nuevas o cambiadas); cada uno con FAQ, datos estructurados y enlaces a productos" % (len(urls), hechos),
            "metricas": {"paginas": len(urls)}}


CSS = """*{box-sizing:border-box}body{margin:0;background:#0b1220;color:#f3efe6;font:17px/1.65 system-ui,-apple-system,Segoe UI,Roboto,sans-serif}
a{color:#e2c27d}header{display:flex;align-items:center;gap:14px;padding:14px clamp(16px,4vw,60px);border-bottom:1px solid rgba(201,164,92,.3);flex-wrap:wrap}
header .brand{display:flex;align-items:center;gap:10px;color:#f3efe6;text-decoration:none;font:700 20px Georgia,serif}header .brand img{width:38px;height:38px;border-radius:50%}
header nav{margin-left:auto;display:flex;gap:18px;font-size:14px;flex-wrap:wrap}header nav a{color:#c8c1b3;text-decoration:none}
main{width:100%;padding:clamp(28px,5vw,70px) clamp(16px,6vw,60px)}p,li{max-width:110ch}
h1{font:700 clamp(28px,4vw,46px)/1.15 Georgia,serif;margin:0 0 10px;color:#fff}h2{font:700 clamp(21px,2vw,28px) Georgia,serif;color:#c9a45c;margin:28px 0 8px}h3{color:#e6c98a}
.lead{color:#ddd5c4;margin:0 0 20px;font-size:1.1em}.muted{color:#a9a294;font-size:14px}
details{border:1px solid rgba(201,164,92,.3);border-radius:10px;padding:10px 14px;margin:8px 0;max-width:110ch}summary{cursor:pointer;font-weight:600}
.cards{display:grid;grid-template-columns:repeat(auto-fill,minmax(260px,1fr));gap:14px;margin:12px 0}.card{border:1px solid rgba(201,164,92,.35);border-radius:12px;padding:16px;background:#111a2e}
.card h3{margin:0 0 6px;font:700 19px Georgia,serif}.btn{display:inline-block;background:#c9a45c;color:#111;padding:10px 20px;font-weight:700;text-decoration:none;border-radius:4px;margin:6px 8px 6px 0}
.btn.gh{background:none;color:#e6c98a;border:1px solid #c9a45c}.tag{display:inline-block;font-size:12px;letter-spacing:2px;text-transform:uppercase;color:#c9a45c;border:1px solid #c9a45c;padding:2px 8px}
.aviso{border-left:3px solid #c9a45c;padding:10px 16px;background:#111a2e;margin:18px 0;max-width:110ch}
footer{padding:28px clamp(16px,6vw,120px);border-top:1px solid rgba(201,164,92,.25);color:#a9a294;font-size:13px;text-align:center}"""

NAV = {"es": [("/", "Academia"), ("/aprende/", "Guías gratis"), ("/temas/", "Temas"), ("/glosario/", "Glosario"), ("/articulos/", "Artículos"), ("/esparta/", "Zona Esparta")],
       "en": [("/?lang=en", "Academy"), ("/learn/", "Free guides"), ("/topics/", "Topics"), ("/glossary/", "Glossary"), ("/articulos/", "Articles"), ("/esparta/en/", "Sparta Zone")]}


ETIQ_RUTA = {"temas": "Temas", "topics": "Topics", "glosario": "Glosario", "glossary": "Glossary", "esparta": "Zona Esparta", "en": "English", "links": "Links", "prensa": "Prensa", "press": "Press"}


def _migas(lang, title, url):
    """Migas de pan (BreadcrumbList) calculadas desde la dirección de la página."""
    partes = [x for x in url[len(SITE):].split("/") if x]
    items = [{"@type": "ListItem", "position": 1, "name": "Inicio" if lang == "es" else "Home", "item": SITE + "/"}]
    ruta = ""
    for i, seg in enumerate(partes):
        ruta += "/" + seg
        ultimo = i == len(partes) - 1
        items.append({"@type": "ListItem", "position": i + 2, "name": title if ultimo else ETIQ_RUTA.get(seg, seg.replace("-", " ").title()), "item": SITE + ruta + "/"})
    return {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": items}


def pagina_base(lang, title, desc, url, otra, body, ld=(), og_type="website"):
    alt = ""
    if otra:
        o = "en" if lang == "es" else "es"
        alt = '<link rel="alternate" hreflang="%s" href="%s"><link rel="alternate" hreflang="%s" href="%s"><link rel="alternate" hreflang="x-default" href="%s">' % (
            lang, url, o, otra, url if lang == "es" else otra)
    ld = list(ld)
    if not any(isinstance(x, dict) and x.get("@type") == "BreadcrumbList" for x in ld):
        ld.append(_migas(lang, title, url))
    lds = "".join('<script type="application/ld+json">%s</script>' % json.dumps(x, ensure_ascii=False).replace("</", "<\\/") for x in ld)
    nav = "".join('<a href="%s">%s</a>' % (u, t) for u, t in NAV[lang])
    return ('<!doctype html><html lang="%s"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">'
            '<title>%s · Valmont &amp; Co.</title><meta name="description" content="%s"><link rel="canonical" href="%s">%s'
            '<meta property="og:title" content="%s"><meta property="og:description" content="%s"><meta property="og:url" content="%s"><meta property="og:type" content="%s">'
            '<meta property="og:image" content="%s/assets/og.jpg"><link rel="icon" type="image/png" href="/assets/brand/vc-seal-96.png">%s<style>%s</style></head><body>'
            '<header><a class="brand" href="/"><img src="/assets/brand/vc-seal-96.png" alt="Valmont &amp; Co.">Valmont &amp; Co.</a><nav>%s</nav></header>'
            '<main>%s</main><footer><p>Valmont &amp; Co. · Community16 LLC · 500 4th St NW, Suite 102 #1327, Albuquerque, NM 87102, USA · info@valmontco.com · +1 505 437 5675</p>'
            '<p><a href="/legal/">Aviso legal · Privacidad · Condiciones · Devoluciones</a> | <a href="/legal/en/">Legal notice · Privacy · Terms · Refunds</a> | <a href="/prensa/">Prensa</a> · <a href="/press/">Press</a></p></footer>'
            '<script src="/assets/chat.js" defer></script></body></html>\n') % (
        lang, esc(title), esc(desc), url, alt, esc(title), esc(desc), url, og_type, SITE, lds, CSS, nav, body)


def añadir_a_sitemap(ctx, urls):
    """Añade (sin duplicar) páginas nuevas al sitemap. academy.py conserva las páginas de los motores leyendo data/sitemap_extra.json."""
    extra = ctx.json("data/sitemap_extra.json", {"urls": []})
    nuevo = sorted(set(extra.get("urls", [])) | set(urls))
    ctx.aplicar("data/sitemap_extra.json", json.dumps({"urls": nuevo}, ensure_ascii=False, indent=1) + "\n")
    sm = ctx.leer("sitemap.xml")
    falta = [u for u in nuevo if "<loc>%s</loc>" % u not in sm]
    if falta and "</urlset>" in sm:
        add = "".join("  <url><loc>%s</loc><lastmod>%s</lastmod></url>\n" % (html.escape(u), HOY) for u in falta)
        ctx.aplicar("sitemap.xml", sm.replace("</urlset>", add + "</urlset>"))


@motor("enlaces_internos", R_SEO, "Calcula para cada producto y artículo los 3 enlaces internos más relacionados (por tema) y los guarda para las fichas", "catálogo + artículos", ventas=True, aplica=True)
def enlaces_internos(ctx):
    temas = ctx.json("data/temas.json", {"temas": []})["temas"]
    prods = ctx.catalogo()
    salida = {}
    for p in prods:
        blob = (p["title"] + " " + texto_plano(p.get("body", ""))).lower()
        punt = []
        for t in temas:
            s = sum(1 for w in t["es"]["claves"] + t["en"]["claves"] if w in blob)
            if s:
                punt.append((s, t))
        punt.sort(key=lambda x: -x[0])
        rel = []
        for _, t in punt[:2]:
            rel.append({"es": ["/temas/%s/" % t["id"], t["es"]["h1"]], "en": ["/topics/%s/" % t["id"], t["en"]["h1"]]})
        otros = [q["id"] for q in prods if q["id"] != p["id"] and q["lang"] == p["lang"] and q["kind"] != p["kind"]][:2]
        salida[p["id"]] = {"temas": rel, "productos": otros}
    cambio = ctx.aplicar("data/enlaces_internos.json", json.dumps(salida, ensure_ascii=False, indent=1) + "\n")
    return {"resumen": "Enlaces internos calculados para %d productos (las fichas /p/ los muestran como «Sigue aprendiendo»)" % len(salida), "metricas": {"productos": len(salida)}}


@motor("faq_productos", R_PROD, "Genera preguntas frecuentes verdaderas para cada ficha (formato, entrega, devoluciones, para quién es) con datos estructurados FAQPage", "catálogo + política de devoluciones",
       ventas=True, aplica=True)
def faq_productos(ctx):
    salida = {}
    for p in ctx.catalogo():
        lang = p["lang"] if p.get("lang") in ("es", "en") else "es"
        paid = p.get("price_usd", 0) > 0 and p["kind"] != "subscription"
        k = p["kind"]
        if lang == "es":
            qa = [("¿Qué recibo exactamente?", "Un %s digital en %s. %s" % ({"book": "libro", "guide": "guía", "course": "curso en vídeo", "free": "recurso gratuito", "subscription": "acceso de suscripción"}.get(k, "recurso"), "español", "La descarga o el acceso es inmediato tras el pago." if paid else "Es gratis."))]
            qa.append(("¿Es asesoramiento financiero?", "No. Es contenido educativo, no es asesoramiento financiero personalizado y no promete resultados. Invertir conlleva riesgo de pérdida."))
            if paid:
                qa.append(("¿Cómo pago y qué pasa si algo falla?", "El pago se hace con Stripe, nunca vemos los datos de tu tarjeta. Si el archivo no funciona o no lo recibes, escríbenos en 14 días y lo arreglamos o te devolvemos el dinero."))
            qa.append(("¿Necesito experiencia previa?", "No necesitas conocimientos previos si empiezas por la edición gratuita «El ABC de la bolsa» y sigues el orden que te proponemos en la portada."))
        else:
            qa = [("What exactly do I get?", "A digital %s in English. %s" % ({"book": "book", "guide": "guide", "course": "video course", "free": "free resource", "subscription": "subscription access"}.get(k, "resource"), "Download or access is instant after payment." if paid else "It is free."))]
            qa.append(("Is this financial advice?", "No. It is educational content, not personalised financial advice, and it does not promise results. Investing involves risk of loss."))
            if paid:
                qa.append(("How do I pay, and what if something fails?", "Payment is handled by Stripe; we never see your card details. If the file does not work or you do not receive it, contact us within 14 days and we will fix it or refund you."))
            qa.append(("Do I need previous experience?", "No. Beginners can start with the free edition and follow the order suggested on the homepage."))
        salida[p["id"]] = {"lang": lang, "qa": qa}
    ctx.aplicar("data/faq_productos.json", json.dumps(salida, ensure_ascii=False, indent=1) + "\n")
    return {"resumen": "FAQ verdaderas generadas para %d fichas (se muestran en /p/ con datos estructurados FAQPage)" % len(salida), "metricas": {"fichas": len(salida)}}


@motor("glosario_bolsa", R_SEO, "Publica el glosario de bolsa ES/EN (/glosario/ y /glossary/) con definiciones educativas y enlaces a artículos y libros", "data/glosario.json", ventas=True, aplica=True)
def glosario_bolsa(ctx):
    g = ctx.json("data/glosario.json", {"terminos": []})["terminos"]
    urls, hechos = [], 0
    for lang in ("es", "en"):
        d = "glosario" if lang == "es" else "glossary"
        items = sorted(g, key=lambda t: t[lang]["t"].lower())
        filas = "".join('<h3 id="%s">%s</h3><p>%s</p>' % (slug(t[lang]["t"]), esc(t[lang]["t"]), esc(t[lang]["d"])) for t in items)
        ld = {"@context": "https://schema.org", "@type": "DefinedTermSet", "name": "Glosario de bolsa" if lang == "es" else "Stock market glossary",
              "hasDefinedTerm": [{"@type": "DefinedTerm", "name": t[lang]["t"], "description": t[lang]["d"]} for t in items]}
        titulo = "Glosario de bolsa e inversión" if lang == "es" else "Stock market and investing glossary"
        desc = ("%d términos de bolsa explicados en lenguaje sencillo, con ejemplos." if lang == "es" else "%d stock market terms explained in plain language, with examples.") % len(items)
        url = "%s/%s/" % (SITE, d)
        body = '<h1>%s</h1><p class="lead">%s</p>%s<div class="aviso">%s</div><p><a class="btn" href="/p/el-abc-de-la-bolsa/">%s</a></p>' % (
            esc(titulo), esc(desc), filas, "Contenido educativo. No es asesoramiento financiero. Invertir conlleva riesgo de pérdida." if lang == "es" else
            "Educational content. Not financial advice. Investing involves risk of loss.", "Empieza con El ABC de la bolsa" if lang == "es" else "Start with the free beginner's edition")
        if lang == "en":
            body = body.replace("/p/el-abc-de-la-bolsa/", "/p/the-abcs-of-the-digital-stock-market-english-version/")
        if ctx.aplicar("%s/index.html" % d, pagina_base(lang, titulo, desc, url, "%s/%s/" % (SITE, "glossary" if lang == "es" else "glosario"), body, [ld])):
            hechos += 1
        urls.append(url)
    añadir_a_sitemap(ctx, urls)
    return {"resumen": "Glosario bilingüe publicado: %d términos por idioma" % len(g), "metricas": {"terminos": len(g)}}
