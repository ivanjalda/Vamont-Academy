# -*- coding: utf-8 -*-
"""Oleada 150 · calidad técnica, confianza y cumplimiento de Valmont & Co. (SEO técnico, rendimiento, datos, medición, correo)."""
import glob
import json
import os
import re
from collections import Counter, defaultdict
from datetime import datetime, timezone
from urllib.parse import urlparse

from base import HOY, claims_ok, env, motor, rotar, texto_plano, titulo_de
from ayudas import (a_rel, cert_dias, dias_desde, destino_existe, doh, enlaces, json_url, md_tabla, normaliza, paginas_de_contenido, resultado)
from perfil import EMAIL, R_CONV, R_CUMP, R_ED, R_EMAIL, R_ING, R_SEO, R_VENTAS, SITE

HOST = urlparse(SITE).hostname


def _lang(h):
    m = re.search(r'(?is)<html[^>]*\blang=["\']?([a-z]{2})', h)
    return m.group(1).lower() if m else ""


def _indexables(ctx):
    return {r: h for r, h in paginas_de_contenido(ctx).items() if not re.search(r'(?i)name=["\']robots["\'][^>]*noindex', h)}


@motor("canonicales", R_SEO, "Comprueba que cada página indexable tenga UNA etiqueta canonical y que apunte a su propia dirección (evita duplicados en Google)", "HTML del repo", "diaria")
def canonicales(ctx):
    mal = []
    for r, h in _indexables(ctx).items():
        if r.startswith("googleca"):
            continue
        c = re.findall(r'(?is)<link[^>]+rel=["\']canonical["\'][^>]*>', h)
        if len(c) != 1:
            mal.append("%s: %d canonical" % (r, len(c)))
            continue
        m = re.search(r'href=["\']([^"\']+)', c[0])
        esperado = ctx.url_de(r)
        if m and m.group(1).rstrip("/") != esperado.rstrip("/"):
            mal.append("%s: apunta a %s" % (r, m.group(1)[:60]))
    return resultado(mal, "%d páginas con canonical correcto" % len(_indexables(ctx)), "%d páginas con canonical ausente, repetido o ajeno", "Corregir canonical: %s", mal)


@motor("opengraph_twitter", R_SEO, "Revisa las etiquetas para compartir (og:title, og:description, og:image, og:url y twitter:card) en cada página: así se ven los enlaces en redes", "HTML del repo", "diaria", ventas=True)
def opengraph_twitter(ctx):
    falta, sin_tw = [], 0
    for r, h in _indexables(ctx).items():
        if r.startswith("googleca"):
            continue
        f = [k for k in ("og:title", "og:description", "og:image", "og:url") if 'property="%s"' % k not in h and "property='%s'" % k not in h]
        if f:
            falta.append("%s: faltan %s" % (r, ", ".join(f)))
        if 'name="twitter:card"' not in h:
            sin_tw += 1
    return resultado(falta, "Todas las páginas se comparten bien en redes (sin twitter:card: %d)" % sin_tw, "%d páginas con etiquetas de compartir incompletas", "Completar etiquetas: %s", falta, {"metricas": {"sin_twitter_card": sin_tw}})


@motor("jsonld_cobertura", R_SEO, "Comprueba qué tipo de datos estructurados tiene cada clase de página (Producto/Libro, Artículo, FAQ, Breadcrumb, Organización) y lista las que faltan", "HTML del repo", "diaria", ventas=True)
def jsonld_cobertura(ctx):
    esperado = {"p/": ({"Product", "Book", "Course", "Offer", "WebPage", "CreativeWork"}, "ficha"), "articulos/": ({"Article"}, "artículo"), "temas/": ({"FAQPage", "CollectionPage", "ItemList"}, "tema"),
                "topics/": ({"FAQPage", "CollectionPage", "ItemList"}, "tema EN"), "aprende/": ({"FAQPage", "Article"}, "guía"), "learn/": ({"FAQPage", "Article"}, "guía EN")}
    faltan = []
    for r, h in ctx.paginas().items():
        for pref, (tipos, nom) in esperado.items():
            if r.startswith(pref) and r.endswith("index.html") and r.count("/") >= 2:
                presentes = set(re.findall(r'"@type"\s*:\s*"([A-Za-z]+)"', " ".join(re.findall(r'(?is)<script[^>]+ld\+json[^>]*>(.*?)</script>', h))))
                if not presentes & tipos:
                    faltan.append("%s (%s): sin %s" % (r, nom, "/".join(sorted(tipos))))
    return resultado(faltan, "Cada clase de página tiene su tipo de dato estructurado", "%d páginas sin el dato estructurado de su tipo", "Añadir datos estructurados: %s", faltan)


def _grafo(ctx):
    pags = paginas_de_contenido(ctx)
    ids = {normaliza(r): r for r in pags}
    entrantes, salientes = defaultdict(set), defaultdict(set)
    for r, h in pags.items():
        for href, _, _ in enlaces(h):
            rel = a_rel(ctx, href, r)
            if rel is None:
                continue
            d = normaliza(rel)
            if d in ids and ids[d] != r:
                entrantes[ids[d]].add(r)
                salientes[r].add(ids[d])
    return pags, entrantes, salientes


@motor("paginas_huerfanas", R_SEO, "Detecta páginas a las que no enlaza ninguna otra (Google las descubre peor y los visitantes nunca llegan) y propone desde dónde enlazarlas", "HTML del repo", "diaria", ventas=True)
def paginas_huerfanas(ctx):
    pags, ent, _ = _grafo(ctx)
    huerf = [r for r in pags if r != "index.html" and not ent.get(r) and not r.startswith(("googleca", "cart"))]
    return resultado(huerf, "Todas las páginas reciben algún enlace interno", "%d páginas huérfanas (nadie enlaza a ellas)", "Enlazar desde un hub o la portada: %s", huerf)


@motor("profundidad_clics", R_SEO, "Mide cuántos clics hay desde la portada hasta cada página y marca las que están a más de 3 clics o no se alcanzan", "HTML del repo", "diaria")
def profundidad_clics(ctx):
    pags, _, sal = _grafo(ctx)
    prof, cola = {"index.html": 0}, ["index.html"]
    while cola:
        a = cola.pop(0)
        for b in sal.get(a, ()):
            if b not in prof:
                prof[b] = prof[a] + 1
                cola.append(b)
    profundas = [r for r, d in prof.items() if d > 3]
    inalcanz = [r for r in pags if r not in prof and not r.startswith(("googleca", "cart"))]
    dist = Counter(prof.values())
    return resultado(profundas + inalcanz, "Todas las páginas están a 3 clics o menos de la portada", "%d páginas a más de 3 clics o fuera del alcance de la portada", "Acercar a la portada: %s",
                     ["profunda " + p for p in profundas] + ["inalcanzable " + p for p in inalcanz], {"metricas": {"distribucion": dict(dist), "inalcanzables": len(inalcanz)}})


@motor("enlaces_rel_externos", R_ING, "Revisa que los enlaces externos que abren pestaña nueva lleven rel=noopener (seguridad y rendimiento)", "HTML del repo", "diaria")
def enlaces_rel_externos(ctx):
    mal = []
    for r, h in paginas_de_contenido(ctx).items():
        for href, _, at in enlaces(h):
            if href.startswith("http") and not href.startswith(SITE) and "_blank" in at and "noopener" not in at:
                mal.append("%s → %s" % (r, href[:50]))
    return resultado(mal, "Todos los enlaces externos con pestaña nueva llevan noopener", "%d enlaces externos sin noopener", "Añadir rel=noopener: %s", mal)


@motor("contenido_mixto", R_ING, "Busca recursos cargados con http:// dentro de páginas https (el navegador los bloquea y avisa de «no seguro»)", "HTML del repo", "diaria")
def contenido_mixto(ctx):
    mal = []
    for r, h in paginas_de_contenido(ctx).items():
        for m in re.finditer(r'(?i)\b(?:src|href|action)=["\'](http://[^"\']+)', h):
            if "w3.org" in m.group(1) or "schema.org" in m.group(1):
                continue
            mal.append("%s → %s" % (r, m.group(1)[:60]))
        for m in re.finditer(r'(?i)url\((?:"|\')?(http://[^)"\']+)', h):
            mal.append("%s → css %s" % (r, m.group(1)[:50]))
    return resultado(mal, "Ningún recurso http:// en páginas https", "%d recursos inseguros (http://)", "Cambiar a https: %s", mal)


@motor("imagenes_lazy_dims", R_ING, "Mide cuántas imágenes no declaran ancho y alto (saltos de diseño) ni carga diferida (loading=lazy) y qué páginas pierden más velocidad", "HTML del repo", "diaria")
def imagenes_lazy_dims(ctx):
    cuenta = Counter()
    total = 0
    for r, h in paginas_de_contenido(ctx).items():
        imgs = re.findall(r"(?is)<img\b[^>]*>", h)
        for i, t in enumerate(imgs):
            total += 1
            if not (re.search(r'\bwidth=', t) and re.search(r'\bheight=', t)):
                cuenta[r] += 1
            if i > 0 and "loading=" not in t:
                cuenta[r] += 1
    top = cuenta.most_common(8)
    return resultado([t for t in top], "%d imágenes revisadas, todas con tamaño y carga diferida" % total, "%d páginas con imágenes sin tamaño o sin lazy (ver detalle)",
                     "Declarar ancho/alto y loading=lazy en " + (top[0][0] if top else ""), ["%s: %d imágenes por mejorar" % t for t in top], {"metricas": {"imagenes": total, "paginas_afectadas": len(cuenta)}})


@motor("cookies_aviso", R_CUMP, "Comprueba que, si la web mide visitas o carga píxeles, existe un aviso de consentimiento y una política de cookies enlazada", "assets + páginas", "semanal")
def cookies_aviso(ctx):
    js = " ".join(ctx.leer(f) for f in ("assets/c16-analitica.js", "assets/app.js", "assets/inicio.js"))
    mide = bool(re.search(r"c16-analitica|gtag|fbq\(|pintrk|ttq\.|clarity", js + " ".join(ctx.paginas().values())[:400000]))
    consent = bool(re.search(r"consent|consentimiento|cookie", ctx.leer("assets/c16-analitica.js"), re.I))
    politica = bool(re.search(r"cookies?", texto_plano(ctx.leer("legal/index.html")), re.I))
    prob = []
    if mide and not consent:
        prob.append("hay medición sin mecanismo de consentimiento")
    if mide and not politica:
        prob.append("la política legal no menciona cookies")
    return resultado(prob, "Medición con consentimiento (%s) y política de cookies %s" % ("sí" if consent else "n/a", "presente" if politica else "ausente"), "%d puntos de cookies por corregir", "Corregir: %s", prob)


@motor("pixels_medicion", R_CONV, "Inventario de lo que mide la web (analítica propia, Meta, Pinterest, TikTok, Google) y qué falta para saber de dónde vienen las ventas", "HTML + assets", "semanal", ventas=True)
def pixels_medicion(ctx):
    texto = " ".join(ctx.paginas().values())[:600000] + ctx.leer("assets/c16-analitica.js") + ctx.leer("assets/app.js")
    pats = {"Analítica propia (c16-analitica)": r"c16-analitica", "Google tag / GA4": r"googletagmanager|gtag\(", "Meta Pixel": r"fbq\(|connect\.facebook\.net", "Pinterest Tag": r"pintrk|ct\.pinterest\.com",
            "TikTok Pixel": r"ttq\.|analytics\.tiktok\.com", "Microsoft Clarity": r"clarity\.ms", "Cloudflare Web Analytics": r"cloudflareinsights"}
    pres = {k: bool(re.search(p, texto)) for k, p in pats.items()}
    faltan = [k for k, v in pres.items() if not v]
    return {"estado": "ok" if pres["Analítica propia (c16-analitica)"] else "aviso", "resumen": "Medición activa: %s · sin instalar: %d" % (", ".join(k for k, v in pres.items() if v) or "ninguna", len(faltan)),
            "acciones": ["Instalar medición gratuita de conversión (Pinterest Tag / Meta Pixel / Clarity) solo con consentimiento"] if faltan else [], "detalle": ["falta: " + f for f in faltan],
            "dueno": ["Crear las cuentas gratuitas de Pinterest Tag, Meta Pixel y Clarity para medir ventas por canal"] if len(faltan) >= 4 else []}


@motor("verificaciones_buscadores", R_SEO, "Comprueba las verificaciones de propiedad del dominio (Google, Bing, Pinterest, Meta) que desbloquean Search Console, rich pins y catálogos", "raíz del repo + HTML", "semanal", ventas=True)
def verificaciones_buscadores(ctx):
    home = ctx.leer("index.html")
    raiz = glob.glob(ctx.ruta("google*.html")) + glob.glob(ctx.ruta("*.txt"))
    ok = {"Google (archivo google….html)": bool(glob.glob(ctx.ruta("google*.html"))), "Bing / IndexNow (archivo clave .txt)": bool([f for f in glob.glob(ctx.ruta("*.txt")) if re.fullmatch(r"[0-9a-f]{32}\.txt", os.path.basename(f))]),
          "Pinterest (p:domain_verify)": "p:domain_verify" in home, "Meta (facebook-domain-verification)": "facebook-domain-verification" in home, "Bing (msvalidate.01)": "msvalidate.01" in home}
    faltan = [k for k, v in ok.items() if not v]
    return {"estado": "ok" if not faltan else "aviso", "resumen": "%d de %d verificaciones presentes; faltan: %s" % (sum(ok.values()), len(ok), ", ".join(faltan) or "ninguna"),
            "acciones": ["Verificar el dominio en " + faltan[0].split(" (")[0]] if faltan else [], "detalle": faltan, "dueno": ["Verificar valmontco.com en Pinterest y Meta Business (rich pins y catálogo)"] if any("Pinterest" in f or "Meta" in f for f in faltan) else []}


def _pares(ctx):
    pares = []
    g = (ctx.json("data/guias_seo.json", {}) or {}).get("guias", [])
    for x in g:
        try:
            pares.append(("aprende/%s/index.html" % x["es"]["slug"], "learn/%s/index.html" % x["en"]["slug"]))
        except KeyError:
            pass
    for t in (ctx.json("data/temas.json", {"temas": []}) or {"temas": []})["temas"]:
        pares.append(("temas/%s/index.html" % t["id"], "topics/%s/index.html" % t["id"]))
    return pares


@motor("paridad_idiomas", R_ED, "Compara la cantidad de contenido útil (palabras, secciones, FAQ) entre cada página ES y su par EN y marca las que están desequilibradas", "HTML del repo", "diaria")
def paridad_idiomas(ctx):
    mal, n = [], 0
    pag = ctx.paginas()
    for es, en in _pares(ctx):
        if es in pag and en in pag:
            n += 1
            a, b = len(texto_plano(pag[es]).split()), len(texto_plano(pag[en]).split())
            h2a, h2b = len(re.findall(r"(?i)<h2", pag[es])), len(re.findall(r"(?i)<h2", pag[en]))
            if min(a, b) < 0.6 * max(a, b) or abs(h2a - h2b) > 2:
                mal.append("%s (%d palabras, %d H2) vs %s (%d, %d)" % (es, a, h2a, en, b, h2b))
    return resultado(mal, "%d pares ES/EN con contenido equilibrado" % n, "%d pares ES/EN con contenido desequilibrado", "Igualar contenido: %s", mal)


@motor("localizacion_ejemplos", R_ED, "Revisa monedas y formatos de fecha de los ejemplos: dólares y fecha de EE. UU. en inglés, y marca los euros en páginas pensadas para el público hispano de EE. UU.", "HTML del repo", "diaria", ventas=True)
def localizacion_ejemplos(ctx):
    mal, eur_es = [], 0
    for r, h in paginas_de_contenido(ctx).items():
        t = texto_plano(h)
        if _lang(h) == "en":
            if re.search(r"€|\beuros?\b", t, re.I):
                mal.append("%s (EN) usa euros" % r)
            if re.search(r"\b\d{1,2}/\d{1,2}/\d{4}\b", t):
                mal.append("%s (EN) fecha dd/mm/aaaa" % r)
        elif _lang(h) == "es" and re.search(r"€|\beuros?\b", t, re.I) and r.startswith(("articulos/", "aprende/", "temas/", "esparta/")):
            eur_es += 1
    return resultado(mal, "Sin euros ni fechas europeas en páginas EN; %d páginas ES con euros (decidir si usar dólares para EE. UU.)" % eur_es, "%d ejemplos mal localizados en páginas EN",
                     "Cambiar a dólares/fecha de EE. UU.: %s", mal, {"metricas": {"paginas_es_con_euros": eur_es}})


@motor("revision_claims_ia", R_CUMP, "Segunda revisión de TODO texto generado por IA (propuestas y borradores): promesas, garantías, superlativos sin fuente, cifras de clientes inventadas y testimonios", "propuestas/ + data/", "diaria")
def revision_claims_ia(ctx):
    extra = re.compile(r"(?i)\b(?:m[aá]s de|over|more than)\s+\d[\d.,]*\s+(?:alumnos|clientes|lectores|students|customers|readers|usuarios|users)\b|\b(?:somos|we are|es|is)\s+(?:el|la|the)\s+(?:mejor|best|n[úu]mero 1|#1|l[ií]der|leading)\b|\b(?:el|la)\s+(?:mejor|n[úu]mero 1)\s+(?:libro|curso|academia|plataforma)\b|\bbest[- ]sell(?:er|ing)\b|\bsin esfuerzo\b|\beffortless(?:ly)?\b|\bresultados? (?:r[aá]pidos?|inmediatos?)\b|\bquick results\b|«[^»\n]{30,}»[ \t]*[—–][ \t]*[A-ZÁÉÍÓÚ][a-záéíóú]+")
    mal = []
    for f in sorted(glob.glob(ctx.ruta("propuestas", "*.md"))):
        t = open(f, encoding="utf-8", errors="ignore").read()
        ok, lista = claims_ok(t)
        ex = [m.group(0)[:50] for m in extra.finditer(t)]
        if not ok or ex:
            mal.append("%s: %s" % (os.path.basename(f), "; ".join(lista[:2] + ex[:2])))
    return resultado(mal, "Ninguna propuesta contiene promesas ni cifras de clientes sin fuente", "%d propuestas con frases a revisar antes de usarlas", "No usar sin revisar: %s", mal)


@motor("auditoria_enlaces_afiliados", R_CUMP, "Comprueba que todo enlace a Amazon/afiliados lleve su aviso visible y rel=sponsored (exigido por la FTC) en cada página que lo contenga", "HTML del repo", "diaria")
def auditoria_enlaces_afiliados(ctx):
    mal, n = [], 0
    for r, h in paginas_de_contenido(ctx).items():
        af = [(href, at) for href, _, at in enlaces(h) if re.search(r"amazon\.|amzn\.to|hotmart\.com|[?&](?:tag|aff|ref|affiliate)=", href)]
        if not af:
            continue
        n += len(af)
        if not re.search(r"afiliad|affiliate|comisi[oó]n|commission", texto_plano(h), re.I):
            mal.append("%s: %d enlaces de afiliación sin aviso visible" % (r, len(af)))
        if any("sponsored" not in at for _, at in af):
            mal.append("%s: enlaces sin rel=sponsored" % r)
    return resultado(mal, "%d enlaces de afiliación revisados, todos con aviso" % n, "%d páginas con enlaces de afiliación sin aviso o sin rel=sponsored", "Añadir aviso y rel=sponsored: %s", mal)


@motor("cuadro_mando_datos", R_ING, "Panel único con la edad de cada archivo de datos y de estado (data/ y estado/): qué está al día, qué se quedó viejo y qué no tiene fecha", "data/ + estado/", "diaria")
def cuadro_mando_datos(ctx):
    filas, viejos, sin_fecha = [], [], []
    for carpeta in ("data", "estado"):
        for f in sorted(glob.glob(ctx.ruta(carpeta, "*.json"))):
            nom = "%s/%s" % (carpeta, os.path.basename(f))
            try:
                d = json.load(open(f, encoding="utf-8"))
            except ValueError:
                filas.append((nom, "JSON ROTO", ""))
                viejos.append(nom + " (roto)")
                continue
            fecha = None
            if isinstance(d, dict):
                for k in ("fecha", "updated", "actualizado", "date", "last_week"):
                    if isinstance(d.get(k), str) and re.match(r"\d{4}-\d{2}-\d{2}", d[k]):
                        fecha = d[k][:10]
                        break
            if not fecha:
                sin_fecha.append(nom)
                continue
            dd = dias_desde(fecha)
            filas.append((nom, fecha, "%s días" % dd))
            if dd is not None and dd > 10 and carpeta == "estado":
                viejos.append("%s (%d días)" % (nom, dd))
    ctx.estado("cuadro_mando_datos_tabla", {"con_fecha": len(filas), "sin_fecha": len(sin_fecha), "viejos": viejos[:30]})
    return resultado(viejos, "%d archivos con fecha, ninguno viejo (%d sin campo de fecha)" % (len(filas), len(sin_fecha)), "%d archivos de estado sin actualizar en más de 10 días", "Revisar el motor que escribe: %s", viejos,
                     {"metricas": {"con_fecha": len(filas), "sin_fecha": len(sin_fecha)}})


@motor("benchmark_semanal", R_CONV, "Compara cada semana las señales de venta propias frente a las de los competidores observados (garantía, FAQ, opiniones, plan anual, comunidad…) y guarda la evolución", "data/competencia.json", "semanal", ventas=True)
def benchmark_semanal(ctx):
    c = ctx.json("data/competencia.json", {}) or {}
    yo = c.get("valmont", {})
    comp = [x for x in c.get("competidores", []) if x.get("ok") and x.get("senales")]
    senales = list(yo)
    mi = sum(1 for s in senales if yo.get(s))
    media = (sum(sum(1 for s in senales if x["senales"].get(s)) for x in comp) / len(comp)) if comp else 0
    previo = (ctx.json("estado/benchmark_semanal.json", {}) or {}).get("historial", [])
    hist = [h for h in previo if h.get("fecha") != HOY][-25:] + [{"fecha": HOY, "propias": mi, "media_competidores": round(media, 1)}]
    huecos = [s for s in senales if not yo.get(s) and sum(1 for x in comp if x["senales"].get(s)) >= 1]
    ctx.propuesta("benchmark_semanal", "Benchmark semanal frente a la competencia", "Competidores leídos hoy: %d. Señales propias: %d/%d (media de ellos: %.1f).\n\n" % (len(comp), mi, len(senales), media) + md_tabla(["Señal", "Nosotros"] + [x["id"] for x in comp],
                  [(s, "sí" if yo.get(s) else "NO") + tuple("sí" if x["senales"].get(s) else "no" for x in comp) for s in senales]), "analítica")
    return {"resumen": "Señales propias %d/%d frente a %.1f de media en %d competidores; huecos: %s" % (mi, len(senales), media, len(comp), ", ".join(huecos[:4]) or "ninguno"),
            "acciones": ["Cerrar hueco frente a la competencia: " + huecos[0]] if huecos else [], "historial": hist}


@motor("runtime_workflows", R_ING, "Mide cuánto tarda cada workflow de este repo en las últimas 24 h y avisa si el total diario se acerca al presupuesto de 20 minutos por repositorio", "GitHub API", "diaria")
def runtime_workflows(ctx):
    repo = env("GITHUB_REPOSITORY")
    tok = env("GITHUB_TOKEN")
    if not (repo and tok):
        return {"estado": "ok", "resumen": "Sin GITHUB_TOKEN en esta ejecución (se mide en la pasada automática)"}
    try:
        d = ctx.github("repos/%s/actions/runs?per_page=100" % repo) or {}
    except Exception as e:  # noqa: BLE001
        return {"estado": "aviso", "resumen": "No se pudo leer la API de GitHub: %s" % str(e)[:60]}
    por, total = defaultdict(float), 0.0
    for r in d.get("workflow_runs", []):
        if (dias_desde(r.get("created_at", "")[:10]) or 0) > 1:
            continue
        try:
            a = datetime.fromisoformat(r["run_started_at"].replace("Z", "+00:00"))
            b = datetime.fromisoformat(r["updated_at"].replace("Z", "+00:00"))
        except (KeyError, ValueError):
            continue
        m = max(0.0, (b - a).total_seconds() / 60)
        por[r.get("name", "?")[:40]] += m
        total += m
    top = sorted(por.items(), key=lambda x: -x[1])[:6]
    return {"estado": "ok" if total < 20 else "aviso", "resumen": "%.1f min de Actions en las últimas 24 h (presupuesto 20 min); mayor consumo: %s" % (total, ", ".join("%s %.1f" % t for t in top[:3]) or "ninguno"),
            "acciones": ["Espaciar o agrupar: " + top[0][0]] if total >= 20 and top else [], "metricas": {"minutos_24h": round(total, 1)}, "detalle": ["%s: %.1f min" % t for t in top]}


@motor("ancho_pantalla_completa", R_ING, "Vigila la regla de la casa: todas las páginas deben ocupar todo el ancho de la pantalla (sin columna estrecha centrada con los lados vacíos)", "CSS de las páginas", "diaria")
def ancho_pantalla_completa(ctx):
    mal = []
    for r, h in paginas_de_contenido(ctx).items():
        css = " ".join(re.findall(r"(?is)<style[^>]*>(.*?)</style>", h)) + (ctx.leer("assets/style.css") if r == "index.html" else "")
        for m in re.finditer(r"(?is)(?:^|})\s*(body|main|\.wrap|\.container|\.page|#app|#root)\s*\{[^}]*?max-width:\s*(\d{3,4})px", css):
            if int(m.group(2)) < 1400:
                mal.append("%s: %s con max-width %spx" % (r, m.group(1), m.group(2)))
    return resultado(mal, "Todas las páginas usan el ancho completo de la pantalla", "%d páginas con el contenido principal en columna estrecha", "Quitar el max-width del contenedor principal: %s", mal)


@motor("pruebas_de_humo", R_ING, "Prueba de humo semanal para móvil de las páginas clave: viewport, ancho fijo en píxeles, botones táctiles y texto legible", "HTML del repo", "semanal")
def pruebas_de_humo(ctx):
    mal, n = [], 0
    for r in ("index.html", "cart.html", "aprende/index.html", "learn/index.html", "temas/index.html", "topics/index.html", "glosario/index.html", "articulos/index.html", "legal/index.html"):
        h = ctx.leer(r, None)
        if h is None:
            mal.append("%s: no existe" % r)
            continue
        n += 1
        if 'name="viewport"' not in h:
            mal.append("%s: sin viewport" % r)
        if re.search(r"(?i)(?<![-\w])width:\s*\d{4,}px", h):
            mal.append("%s: ancho fijo de 4 cifras" % r)
        if re.search(r"(?i)font-size:\s*(?:[0-9]|1[01])px", h):
            mal.append("%s: texto menor de 12 px" % r)
    return resultado(mal, "%d páginas clave pasan la prueba de humo móvil" % n, "%d fallos de la prueba de humo móvil", "Corregir: %s", mal)


@motor("indexnow_cobertura", R_SEO, "Compara las páginas del sitemap con las que se avisaron a Bing/Yandex por IndexNow y comprueba que el archivo de clave existe", "sitemap.xml + data/indexnow.json", "diaria", ventas=True)
def indexnow_cobertura(ctx):
    sm = set(re.findall(r"<loc>([^<]+)</loc>", ctx.leer("sitemap.xml")))
    env_ = set((ctx.json("data/indexnow.json", {}) or {}).get("enviadas", []))
    clave = [os.path.basename(f) for f in glob.glob(ctx.ruta("*.txt")) if re.fullmatch(r"[0-9a-f]{32}\.txt", os.path.basename(f))]
    sin = sorted(sm - env_)
    pct = 100 * len(sm & env_) / max(1, len(sm))
    return {"estado": "ok" if pct >= 80 and clave else "aviso", "resumen": "%.0f %% del sitemap avisado a IndexNow (%d de %d) · archivo de clave: %s" % (pct, len(sm & env_), len(sm), "sí" if clave else "NO"),
            "acciones": ["Enviar a IndexNow las %d páginas sin avisar" % len(sin)] if pct < 80 else [], "detalle": sin[:20]}


@motor("email_entregabilidad_dns", R_EMAIL, "Comprueba por DNS público que el dominio del correo de la marca tiene SPF, DKIM de Brevo y DMARC (sin ellos los correos de venta caen en spam)", "DNS público (DoH)", "semanal", ventas=True)
def email_entregabilidad_dns(ctx):
    dom = EMAIL.split("@")[-1]
    txt = doh(dom, "TXT")
    if txt is None:
        return {"estado": "ok", "resumen": "Consulta DNS no disponible desde esta ejecución; se repite la semana próxima"}
    spf = [t for t in txt if t.lower().startswith("v=spf1")]
    dmarc = doh("_dmarc." + dom, "TXT") or []
    dkim = [s for s in ("brevo1._domainkey.", "brevo2._domainkey.", "mail._domainkey.") if doh(s + dom, "CNAME") or doh(s + dom, "TXT")]
    prob = []
    if not spf:
        prob.append("sin SPF")
    elif not re.search(r"brevo|sendinblue", spf[0], re.I):
        prob.append("el SPF no incluye Brevo")
    if not any("v=dmarc1" in d.lower() for d in dmarc):
        prob.append("sin DMARC")
    if not dkim:
        prob.append("sin DKIM de Brevo")
    return resultado(prob, "SPF, DKIM y DMARC correctos en %s" % dom, "%d ajustes de DNS de correo pendientes", "Añadir en Cloudflare DNS: %s", prob,
                     {"dueno": ["Añadir en Cloudflare los registros SPF/DKIM/DMARC de Brevo para %s: %s" % (dom, ", ".join(prob))] if prob else []})


@motor("certificado_tls", R_ING, "Mide los días que le quedan al certificado HTTPS del dominio y avisa con tiempo", "conexión TLS", "semanal")
def certificado_tls(ctx):
    d = cert_dias(HOST)
    if d is None:
        return {"estado": "ok", "resumen": "No se pudo medir el certificado desde esta ejecución"}
    return {"estado": "ok" if d > 21 else "aviso", "resumen": "El certificado de %s caduca en %d días" % (HOST, d), "acciones": ["Revisar la renovación del certificado de %s" % HOST] if d <= 21 else [], "metricas": {"dias": d}}


@motor("velocidad_psi", R_ING, "Mide con PageSpeed Insights (gratis) la nota móvil de 2 páginas al día (rotan) y guarda la evolución", "API PageSpeed Insights", "diaria", ventas=True)
def velocidad_psi(ctx):
    urls = [SITE + "/", SITE + "/aprende/", SITE + "/temas/", SITE + "/glosario/", SITE + "/articulos/", SITE + "/p/trading-course-in-spanish/"]
    res = []
    for u in rotar(urls, 2):
        try:
            d = json_url("https://www.googleapis.com/pagespeedonline/v5/runPagespeed?strategy=mobile&category=performance&url=%s%s" % (u, ("&key=" + env("PSI_API_KEY")) if env("PSI_API_KEY") else ""), 60)
            lh = d["lighthouseResult"]
            res.append({"url": u, "nota": round(100 * lh["categories"]["performance"]["score"]), "lcp": lh["audits"]["largest-contentful-paint"]["displayValue"]})
        except Exception as e:  # noqa: BLE001
            res.append({"url": u, "error": str(e)[:60]})
    ok = [r for r in res if "nota" in r]
    bajos = [r for r in ok if r["nota"] < 70]
    return {"estado": "ok" if not bajos else "aviso", "resumen": "PSI móvil: %s" % ("; ".join("%s → %d (LCP %s)" % (r["url"].replace(SITE, "") or "/", r["nota"], r["lcp"]) for r in ok) or "sin respuesta de la API hoy (cuota o red)"),
            "acciones": ["Mejorar la velocidad de " + bajos[0]["url"]] if bajos else [], "detalle": res,
            "dueno": ["Crear una clave gratuita de PageSpeed Insights (Google Cloud) y guardarla como secreto PSI_API_KEY: sin ella Google limita las medidas"] if res and not ok and any("429" in r.get("error", "") for r in res) else []}


@motor("nap_consistencia", R_CUMP, "Comprueba que nombre, dirección, teléfono y correo de la empresa sean idénticos en todas las páginas (requisito de Google Merchant y confianza del comprador)", "HTML del repo", "semanal", ventas=True)
def nap_consistencia(ctx):
    cfg = ctx.json("data/config.json", {}) or {}
    dir_ok = cfg.get("company_address", "")
    mal = []
    var = Counter()
    for r, h in paginas_de_contenido(ctx).items():
        t = texto_plano(h)
        for m in re.finditer(r"500 4th St NW[^·|<]{0,60}", t):
            var[m.group(0).strip(" ,.")[:70]] += 1
        for m in re.finditer(r"[\w.+-]+@[\w-]+\.[a-z]{2,}", t):
            if m.group(0).lower() not in (EMAIL.lower(),):
                var["correo:" + m.group(0).lower()] += 1
    base = dir_ok[:48]
    for k, n in var.items():
        if k.startswith("correo:"):
            mal.append("%s (%d páginas)" % (k, n))
        elif base and not k.startswith(base[:30]):
            mal.append("dirección distinta «%s» (%d páginas)" % (k, n))
    return resultado(mal, "Dirección y correo coinciden en todas las páginas", "%d variantes de datos de empresa", "Unificar: %s", mal)


@motor("noindex_accidental", R_SEO, "Detecta páginas con noindex que están en el sitemap o que son contenido principal (se perderían en Google sin querer)", "HTML + sitemap", "diaria")
def noindex_accidental(ctx):
    sm = ctx.leer("sitemap.xml")
    mal = []
    for r, h in paginas_de_contenido(ctx).items():
        if re.search(r'(?i)<meta[^>]+name=["\']robots["\'][^>]*noindex', h):
            if ctx.url_de(r) in sm or r.startswith(("p/", "articulos/", "aprende/", "learn/", "temas/", "topics/")):
                mal.append(r)
    return resultado(mal, "Ninguna página importante tiene noindex", "%d páginas importantes con noindex", "Quitar noindex: %s", mal)


@motor("texto_anchor_generico", R_SEO, "Cuenta los enlaces con texto genérico («aquí», «click here», «leer más») que no dicen a dónde llevan y los marca para reescribir", "HTML del repo", "semanal")
def texto_anchor_generico(ctx):
    pat = re.compile(r"^(aqu[ií]|click here|here|read more|leer m[aá]s|ver m[aá]s|m[aá]s informaci[oó]n|more|link|enlace)$", re.I)
    mal = []
    for r, h in paginas_de_contenido(ctx).items():
        for href, t, _ in enlaces(h):
            if pat.match(t.strip(" →>.")):
                mal.append("%s: «%s» → %s" % (r, t, href[:40]))
    return resultado(mal, "Todos los enlaces tienen un texto descriptivo", "%d enlaces con texto genérico", "Reescribir el texto del enlace: %s", mal)


@motor("contenido_duplicado", R_ED, "Detecta páginas del mismo idioma con texto casi igual (más del 60 % de frases coincidentes) que compiten entre sí en Google", "HTML del repo", "semanal")
def contenido_duplicado(ctx):
    def sh(t):
        p = re.findall(r"[a-záéíóúñ0-9]+", t.lower())
        return {" ".join(p[i:i + 6]) for i in range(0, max(0, len(p) - 5), 3)}
    docs = {}
    for r, h in paginas_de_contenido(ctx).items():
        if r.startswith(("p/", "legal", "cart")) or r == "index.html":
            continue
        t = texto_plano(h)
        if len(t.split()) > 120:
            docs[r] = (_lang(h), sh(t))
    mal = []
    ks = sorted(docs)
    for i, a in enumerate(ks):
        for b in ks[i + 1:]:
            if docs[a][0] == docs[b][0]:
                u = len(docs[a][1] | docs[b][1])
                if u and len(docs[a][1] & docs[b][1]) / u > 0.6:
                    mal.append("%s ≈ %s" % (a, b))
    return resultado(mal, "%d páginas sin duplicados internos" % len(docs), "%d pares de páginas casi idénticas", "Diferenciar o unir: %s", mal)
