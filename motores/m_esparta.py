# -*- coding: utf-8 -*-
"""Zona Esparta (Valmont & Co.): sección real de disciplina, rutinas y carácter. Contenido gratis; cursos en preparación;
opiniones solo reales; sin promesas de ingresos; precios de los cursos solo como propuesta."""
import json

from base import claims_ok, esc, motor, rotar, texto_plano
from perfil import EMAIL, R_ESP, SITE
from m_seo import añadir_a_sitemap, pagina_base
from m_ventas import entrega

BASE_ES, BASE_EN = "/esparta/", "/esparta/en/"


def _datos(ctx):
    return ctx.json("data/esparta.json", {}) or {}


def _opiniones_validas(ctx):
    op = (ctx.json("data/esparta_opiniones.json", {"opiniones": []}) or {}).get("opiniones", [])
    ok, malas = [], []
    for o in op:
        txt = o.get("texto", "")
        if o.get("permiso") is True and txt and o.get("origen") and o.get("fecha") and o.get("nombre") and claims_ok(txt)[0] and not any(c in txt for c in ("$", "€")):
            ok.append(o)
        else:
            malas.append(o)
    return ok, malas


def _cuerpo_articulo(a, L, lang, d, prods):
    secs = ""
    for s in L["sec"]:
        li = "".join("<li>%s</li>" % esc(x) for x in s["li"])
        secs += "<h2>%s</h2><p>%s</p>%s" % (esc(s["h"]), esc(s["p"]), "<ul>%s</ul>" % li if li else "")
    rel = "".join('<div class="card"><h3><a href="/p/%s/">%s</a></h3><p><a class="btn gh" href="/p/%s/">%s</a></p></div>' % (
        p["id"], esc(p["title"].strip('"')[:90]), p["id"], "Ver" if lang == "es" else "View") for p in prods)
    base = BASE_ES if lang == "es" else BASE_EN
    return ('<p class="tag">%s · %d min</p><h1>%s</h1><p class="lead">%s</p>%s<p><strong>%s</strong></p>'
            '<h2>%s</h2><div class="cards">%s</div><p><a class="btn gh" href="%s">← %s</a></p><div class="aviso">%s</div>') % (
        esc(d[lang]["titulo"]), a["min"], esc(L["title"]), esc(L["intro"]), secs, esc(L["cierre"]),
        "Sigue aprendiendo" if lang == "es" else "Keep learning", rel, base, d[lang]["titulo"], esc(d[lang]["aviso"]))


@motor("esparta_web", R_ESP, "Construye la Zona Esparta (hub, 6 artículos gratis, reto de 7 días, esquemas de cursos y guías, opiniones reales) en español e inglés", "data/esparta.json + catálogo",
       ventas=True, aplica=True)
def esparta_web(ctx):
    d = _datos(ctx)
    if not d:
        return {"estado": "error", "resumen": "Falta data/esparta.json"}
    prods = {p["id"]: p for p in ctx.catalogo()}
    ops, _ = _opiniones_validas(ctx)
    urls, cambios = [], 0
    for lang in ("es", "en"):
        base = BASE_ES if lang == "es" else BASE_EN
        otra = BASE_EN if lang == "es" else BASE_ES
        rel_prods = [prods[i] for i in d["productos_relacionados"][lang] if i in prods]
        for a in d["articulos"]:
            L = a[lang]
            ld = {"@context": "https://schema.org", "@type": "Article", "headline": L["title"], "description": L["desc"], "inLanguage": lang,
                  "author": {"@type": "Organization", "name": "Valmont & Co."}, "publisher": {"@type": "Organization", "name": "Valmont & Co.", "logo": {"@type": "ImageObject", "url": SITE + "/assets/brand/vc-seal-96.png"}},
                  "mainEntityOfPage": "%s%s%s/" % (SITE, base, L["slug"]), "datePublished": "2026-12-09", "dateModified": ctx.hoy}
            otro_slug = a["en" if lang == "es" else "es"]["slug"]
            page = pagina_base(lang, L["title"], L["desc"], "%s%s%s/" % (SITE, base, L["slug"]), "%s%s%s/" % (SITE, otra, otro_slug), _cuerpo_articulo(a, L, lang, d, rel_prods), [ld], "article")
            cambios += ctx.aplicar(base.strip("/") + "/" + L["slug"] + "/index.html", page)
            urls.append("%s%s%s/" % (SITE, base, L["slug"]))
        # reto de 7 días
        R = d["reto"][lang]
        cuerpo = '<p class="tag">%s</p><h1>%s</h1><p class="lead">%s</p><ol>%s</ol><p><strong>%s</strong></p><p><a class="btn gh" href="%s">← %s</a></p><div class="aviso">%s</div>' % (
            esc(d[lang]["titulo"]), esc(R["title"]), esc(R["desc"]), "".join("<li>%s</li>" % esc(x) for x in R["dias"]), esc(R["cierre"]), base, d[lang]["titulo"], esc(d[lang]["aviso"]))
        otro_r = d["reto"]["en" if lang == "es" else "es"]["slug"]
        cambios += ctx.aplicar(base.strip("/") + "/" + R["slug"] + "/index.html", pagina_base(lang, R["title"], R["desc"], "%s%s%s/" % (SITE, base, R["slug"]), "%s%s%s/" % (SITE, otra, otro_r), cuerpo))
        urls.append("%s%s%s/" % (SITE, base, R["slug"]))
        # hub
        H = d[lang]
        pilares = "".join('<div class="card"><h3>%s</h3><p>%s</p><ul>%s</ul></div>' % (esc(t), esc(s), "".join(
            '<li><a href="%s%s/">%s</a></li>' % (base, a[lang]["slug"], esc(a[lang]["title"])) for a in d["articulos"] if a["pilar"] == k)) for k, t, s in H["pilares"])
        cursos = "".join('<div class="card"><span class="tag">%s</span><h3>%s</h3><p><em>%s</em></p><p>%s</p><details><summary>%s</summary><ul>%s</ul></details></div>' % (
            "En preparación" if lang == "es" else "In preparation", esc(c[lang]["titulo"]), esc(c[lang]["para"]), esc(c[lang]["formato"]),
            "Ver el temario" if lang == "es" else "See the outline", "".join("<li>%s</li>" % esc(m) for m in c[lang]["modulos"])) for c in d["cursos"])
        if ops:
            testi = "".join('<div class="card"><p>«%s»</p><p class="muted">— %s, %s · %s</p></div>' % (esc(o["texto"]), esc(o["nombre"]), esc(o["origen"]), esc(o["fecha"])) for o in ops)
        else:
            testi = '<p class="muted">%s</p>' % esc(H["testi_vacio"])
        rel = "".join('<li><a href="/p/%s/">%s</a></li>' % (p["id"], esc(p["title"].strip('"')[:100])) for p in rel_prods)
        cuerpo = ('<p class="tag">Valmont &amp; Co.</p><h1>%s</h1><p class="lead">%s</p><p>%s</p><h2>%s</h2><div class="cards">%s</div>'
                  '<h2>%s</h2><div class="cards"><div class="card"><h3><a href="%s%s/">%s</a></h3><p>%s</p></div>%s</div>'
                  '<h2>%s</h2><div class="cards">%s</div><h2>%s</h2>%s<h2>%s</h2><ul>%s</ul><div class="aviso">%s</div>') % (
            esc(H["titulo"]), esc(H["lema"]), esc(H["intro"]), "Los cuatro pilares" if lang == "es" else "The four pillars", pilares,
            H["gratis_h"], base, R["slug"], esc(H["reto_h"]), esc(R["desc"]),
            "".join('<div class="card"><h3><a href="%s%s/">%s</a></h3><p>%s</p></div>' % (base, a[lang]["slug"], esc(a[lang]["title"]), esc(a[lang]["desc"])) for a in d["articulos"]),
            H["cursos_h"], cursos, H["testi_h"], testi, H["enlace_pago"], rel, esc(H["aviso"]))
        ld = {"@context": "https://schema.org", "@type": "CollectionPage", "name": H["titulo"], "description": H["desc"], "inLanguage": lang, "url": "%s%s" % (SITE, base),
              "isPartOf": {"@type": "WebSite", "name": "Valmont & Co.", "url": SITE}}
        cambios += ctx.aplicar(base.strip("/") + "/index.html", pagina_base(lang, H["titulo"] + " — " + H["lema"][:60], H["desc"], SITE + base, SITE + otra, cuerpo, [ld]))
        urls.append(SITE + base)
    añadir_a_sitemap(ctx, urls)
    return {"resumen": "Zona Esparta publicada: %d páginas ES/EN (%d nuevas o cambiadas), %d opiniones reales mostradas, %d cursos/guías en preparación" % (len(urls), cambios, len(ops), len(d["cursos"])),
            "metricas": {"paginas": len(urls), "opiniones": len(ops)}}


@motor("esparta_calidad", R_ESP, "Controla la Zona Esparta: sin promesas de ingresos, aviso en cada página, pares ES/EN completos, texto suficiente y sin precios publicados", "páginas /esparta/", ventas=False)
def esparta_calidad(ctx):
    prob = []
    pags = {r: h for r, h in ctx.paginas().items() if r.startswith("esparta/")}
    for r, h in pags.items():
        t = texto_plano(h)
        ok, malos = claims_ok(t)
        if not ok:
            prob.append((r, "promesa: %s" % malos[:2]))
        if "asesoramiento" not in t and "financial advice" not in t and "advice" not in t:
            prob.append((r, "sin aviso"))
        if len(t.split()) < 120 and not r.endswith("index.html"):
            prob.append((r, "texto corto"))
        if any(x in t for x in ("$9", "$19", "$29", "$49", "€")) and "Valmont" in t and "esparta/index" not in r:
            prob.append((r, "precio visible en página de contenido (los precios son solo propuesta)"))
    d = _datos(ctx)
    for a in d.get("articulos", []):
        for lang, base in (("es", "esparta/"), ("en", "esparta/en/")):
            if not ctx.existe(base + a[lang]["slug"] + "/index.html"):
                prob.append((base + a[lang]["slug"], "falta la página"))
    return {"estado": "ok" if not prob else "aviso", "resumen": "%d páginas de Zona Esparta revisadas · %d problemas" % (len(pags), len(prob)), "detalle": prob[:20],
            "acciones": ["Corregir Zona Esparta: %s (%s)" % prob[0]] if prob else []}


@motor("esparta_opiniones", R_ESP, "Valida opiniones de lectores (solo reales, con permiso, origen y fecha; sin cifras de dinero) y prepara la petición honesta; ninguna se inventa", "data/esparta_opiniones.json",
       "semanal", ventas=True)
def esparta_opiniones(ctx):
    ok, malas = _opiniones_validas(ctx)
    pet = ("Asunto: Tu opinión sobre Zona Esparta\n\nSi has leído algo de Zona Esparta, ¿nos cuentas con honestidad qué te ha servido y qué mejorarías? "
           "Solo publicaremos tu opinión con tu permiso por escrito, con el nombre que elijas y sin cifras de dinero ni promesas. Responde a este correo (%s)." % EMAIL)
    ctx.propuesta("esparta_opiniones", "Petición de opiniones reales (Zona Esparta)", pet + "\n\nOpiniones válidas ahora: %d · descartadas: %d." % (len(ok), len(malas)), "borrador de email")
    return {"resumen": "%d opiniones reales válidas, %d descartadas; no se publica ni se crea ninguna sin permiso" % (len(ok), len(malas)), "metricas": {"validas": len(ok)}}


@motor("esparta_calendario", R_ESP, "Calendario semanal de publicaciones de Zona Esparta (Instagram, TikTok, Pinterest) sacado de los artículos reales, con foto real y logo", "data/esparta.json",
       "semanal", ventas=True, ia=True)
def esparta_calendario(ctx):
    d = _datos(ctx)
    bl = []
    for a in rotar(d.get("articulos", []), 3):
        L = a["es"]
        pl = ("**Pieza:** %s\n- Gancho: «%s»\n- 3 ideas del artículo %s%s%s/\n- Cierre: «Guárdalo y empieza hoy con una acción pequeña». Aviso: contenido educativo.\n"
              "- Imagen: foto real (persona entrenando, escritorio ordenado, libro) con el logo de Valmont & Co.; sin render plano ni recorte feo." % (
                  L["title"], L["sec"][0]["h"], SITE, BASE_ES, L["slug"]))
        t, o = ctx.borrador("Crea un post de Instagram/TikTok en español (gancho + 3 viñetas + cierre, 60 palabras) a partir de este artículo: '%s' — %s. Tono sobrio y motivador; sin promesas de dinero ni de resultados. "
                            "Sin testimonios inventados." % (L["title"], L["intro"]), pl, max_tokens=400)
        bl.append((L["title"], t, o))
    entrega(ctx, "esparta_calendario", "Calendario de redes — Zona Esparta", bl, "calendario de redes")
    return {"resumen": "%d piezas de Zona Esparta propuestas para la semana (pasan por «No publicar»)" % len(bl)}


@motor("esparta_cursos", R_ESP, "Prepara fichas de venta (Hotmart/Gumroad/Udemy) y una PROPUESTA de precios para los cursos y guías de Zona Esparta; nada se publica ni se crea en Stripe", "data/esparta.json",
       "mensual", ventas=True, ia=True)
def esparta_cursos(ctx):
    d = _datos(ctx)
    bl = []
    propuestas = {"disciplina-30-dias": "curso: 39-59 USD (propuesta, validar contra competencia)", "manual-hombre-completo": "guía: 9-15 USD (propuesta)", "plan-financiero": "guía: 9-15 USD (propuesta)"}
    for c in d.get("cursos", []):
        L = c["es"]
        pl = ("**%s**\nPara: %s\nFormato: %s\nTemario:\n%s\n\n**Precio (PROPUESTA, no aprobado):** %s\n**Estado:** %s. No se vende hasta que el contenido exista y el dueño apruebe precio y producto.\n"
              "**Aviso para la ficha:** contenido educativo; no promete resultados ni ingresos." % (L["titulo"], L["para"], L["formato"], "\n".join("- " + m for m in L["modulos"]), propuestas.get(c["id"], "por definir"), c["estado"]))
        t, o = ctx.borrador("Redacta la descripción de venta (150 palabras, con viñetas del temario) para la plataforma de cursos, en español: '%s'. Para: %s. Temario: %s. "
                            "Sin promesas de resultados ni de ingresos, sin testimonios, sin números inventados." % (L["titulo"], L["para"], "; ".join(L["modulos"])), pl, max_tokens=500)
        bl.append((L["titulo"], pl + ("\n\n**Borrador de descripción:**\n" + t if o == "ia" else ""), o))
    entrega(ctx, "esparta_cursos", "Cursos y guías de Zona Esparta: fichas y propuesta de precios", bl, "propuesta (requiere aprobación)")
    return {"resumen": "%d cursos/guías con ficha de venta y propuesta de precio (en preparación, sin publicar)" % len(bl),
            "dueno": ["Decidir si se producen los cursos de Zona Esparta y aprobar precios (propuestas/esparta_cursos.md)"]}
