# -*- coding: utf-8 -*-
"""Ventas y captación de alumnos de Valmont & Co. Todo es PROPUESTA: nada se publica, envía ni cobra solo."""
import re
from datetime import date

from base import HOY, motor, rotar, texto_plano
from perfil import (EMAIL, R_CONV, R_EMAIL, R_MKT, R_PROD, R_SEO, R_VENTAS, SITE)

ETIQ = {"book": "libro digital", "guide": "guía", "course": "curso en vídeo", "free": "recurso gratuito", "subscription": "suscripción"}
ETIQ_EN = {"book": "digital book", "guide": "guide", "course": "video course", "free": "free resource", "subscription": "subscription"}


def atit(a, lang="es"):
    d = a.get(lang)
    return d.get("title") if isinstance(d, dict) and d.get("title") else a.get("slug", "")


def tit(p):
    return re.sub(r"\s+", " ", p["title"].strip('"“”« »')).strip()


def url_p(p):
    return "%s/p/%s/" % (SITE, p["id"])


def resumen(p, n=220):
    return texto_plano(p.get("body", ""))[:n].rsplit(" ", 1)[0]


def de_pago(ctx, lang=None):
    return [p for p in ctx.catalogo() if p.get("price_usd", 0) > 0 and p["kind"] in ("book", "guide", "course") and (lang is None or p["lang"] == lang)]


def gratis(ctx, lang=None):
    return [p for p in ctx.catalogo() if p["kind"] == "free" and (lang is None or p["lang"] == lang)]


def ficha_datos(p):
    return "Título: %s | Tipo: %s | Idioma: %s | Precio actual: $%.2f USD | Resumen: %s | URL: %s" % (
        tit(p), ETIQ.get(p["kind"], p["kind"]), p["lang"], p.get("price_usd", 0), resumen(p), url_p(p))


def entrega(ctx, id, titulo, bloques, tipo="propuesta"):
    """bloques: lista de (subtitulo, texto, origen). Guarda un único archivo en propuestas/."""
    cuerpo = []
    for sub, texto, origen in bloques:
        cuerpo.append("## %s\n_(redacción: %s)_\n\n%s\n" % (sub, "IA gratuita + filtro de promesas" if origen == "ia" else "plantilla con datos reales", texto))
    return ctx.propuesta(id, titulo, "\n".join(cuerpo), tipo)


@motor("embudo_gratis_pago", R_VENTAS, "Mapa del embudo gratis → pago: qué recurso gratis lleva a qué libro/curso y dónde hay huecos por idioma", "catálogo", "semanal", ventas=True)
def embudo_gratis_pago(ctx):
    lineas = []
    huecos = []
    for lang in ("es", "en"):
        g, pg = gratis(ctx, lang), de_pago(ctx, lang)
        lineas.append("### Idioma: %s — %d gratis · %d de pago" % (lang.upper(), len(g), len(pg)))
        for p in pg:
            origen = g[hash(p["id"]) % len(g)] if g else None
            lineas.append("- %s (%s $%.2f) ← entrada sugerida: %s" % (tit(p)[:70], ETIQ[p["kind"]], p["price_usd"], tit(origen)[:60] if origen else "NO HAY recurso gratis en este idioma"))
        if not g and pg:
            huecos.append(lang)
    cursos = [p for p in de_pago(ctx) if p["kind"] == "course"]
    if cursos and not [p for p in de_pago(ctx, "en") if p["kind"] == "course"]:
        huecos.append("cursos en inglés (subtítulos EN ya los prepara el motor de subtítulos)")
    ctx.propuesta("embudo_gratis_pago", "Embudo gratis → pago", "\n".join(lineas), "mapa de embudo")
    return {"resumen": "Embudo mapeado: %d productos de pago, huecos: %s" % (len(de_pago(ctx)), ", ".join(huecos) or "ninguno"), "acciones": ["Cerrar hueco del embudo: " + h for h in huecos[:2]]}


@motor("lead_magnets", R_EMAIL, "Propone imanes de suscriptores (checklists, plantillas) a partir de capítulos de los libros, para captar el email a cambio de valor", "catálogo", "semanal", ventas=True, ia=True)
def lead_magnets(ctx):
    bl = []
    for p in rotar(de_pago(ctx), 3):
        plantilla = ("**Imán sugerido:** «Checklist de 1 página: %s».\n- Contenido: 7 puntos extraídos del propio %s (sin datos nuevos).\n- Entrega: página de descarga + email de bienvenida con enlace a la ficha.\n- Idioma: %s." % (
            tit(p)[:60], ETIQ[p["kind"]], p["lang"]))
        t, o = ctx.borrador("Propón UN imán de suscriptores gratuito (checklist o plantilla de 1 página) para este producto de Valmont & Co. Da: título, qué contiene (7 viñetas, solo educativo), "
                            "cómo se entrega y el texto de la caja de suscripción (2 líneas). Datos: " + ficha_datos(p), plantilla, max_tokens=700)
        bl.append((tit(p)[:80], t, o))
    entrega(ctx, "lead_magnets", "Imanes de suscriptores propuestos", bl)
    return {"resumen": "%d imanes propuestos esta semana (propuestas/lead_magnets.md)" % len(bl), "acciones": ["Aprobar un imán y publicarlo como descarga gratis con formulario de Brevo"]}


@motor("email_bienvenida", R_EMAIL, "Redacta la secuencia de bienvenida de 5 correos (ES y EN) para Brevo: valor primero, venta suave al final", "catálogo + guías", "mensual", ventas=True, ia=True)
def email_bienvenida(ctx):
    bl = []
    for lang, nom in (("es", "español"), ("en", "inglés")):
        g, pg = gratis(ctx, lang), de_pago(ctx, lang)
        base = g[0] if g else None
        pl = "\n".join(["**Correo %d** (día %d)" % (i + 1, d) for i, d in enumerate((0, 2, 4, 7, 10))]) + (
            "\n\n1. Bienvenida + enlace al recurso gratis «%s».\n2. Una idea clave de inversión explicada con un ejemplo (educativa).\n3. Error frecuente del principiante y cómo evitarlo.\n"
            "4. Cómo leer una cuenta de resultados en 5 minutos.\n5. Invitación suave al libro más adecuado: %s. Incluir siempre: contenido educativo, no asesoramiento, riesgo de pérdida; enlace de baja." % (
                tit(base) if base else "-", tit(pg[0]) if pg else "-"))
        t, o = ctx.borrador("Escribe en %s una secuencia de bienvenida de 5 correos (asunto, texto de 120-160 palabras, CTA) para suscriptores de Valmont & Co. Primero valor educativo, "
                            "el correo 5 invita de forma suave al producto. Sin promesas de ganancias. Incluye aviso de riesgo y enlace de baja. Productos: %s" % (
                                nom, " || ".join(ficha_datos(p) for p in (g[:1] + pg[:2])) or "sin datos"), pl, max_tokens=1800)
        bl.append(("Secuencia de bienvenida (%s)" % lang.upper(), t, o))
    entrega(ctx, "email_bienvenida", "Secuencia de bienvenida para Brevo (borrador)", bl, "borrador de email")
    return {"resumen": "Secuencias de bienvenida ES/EN redactadas; se envían solo cuando el dueño las active en Brevo", "acciones": ["Revisar y cargar la secuencia en Brevo (automatización «alta de suscriptor»)"],
            "dueno": ["Aprobar en Brevo la secuencia de bienvenida (propuestas/email_bienvenida.md)"]}


@motor("email_recuperacion", R_EMAIL, "Redacta los correos de recuperación: carrito abandonado, «¿te quedaste con dudas?» y reactivación de suscriptores dormidos", "catálogo + política de devoluciones", "mensual", ventas=True, ia=True)
def email_recuperacion(ctx):
    pg = de_pago(ctx)
    ej = rotar(pg, 1)[0] if pg else None
    pl = ("**Carrito abandonado (1 h después):** Asunto «¿Te ayudo con %s?». Texto: recordatorio amable, 3 respuestas a dudas (entrega inmediata, pago con Stripe, devolución en 14 días), un botón a la ficha.\n\n"
          "**Dudas (48 h):** pregunta qué falta para decidir; ofrece la edición gratis como alternativa.\n\n**Reactivación (30 días sin abrir):** un artículo útil y opción de baja. "
          "Sin descuentos automáticos (los códigos de descuento solo los crea el dueño)." % (tit(ej) if ej else "tu lectura"))
    t, o = ctx.borrador("Redacta tres correos de recuperación para Valmont & Co. (carrito abandonado, dudas, reactivación), cada uno con asunto, cuerpo de 80-120 palabras y CTA, tono respetuoso, "
                        "sin presión ni urgencia falsa, sin promesas de ganancias, sin inventar descuentos. Producto de ejemplo: " + (ficha_datos(ej) if ej else ""), pl, max_tokens=1200)
    entrega(ctx, "email_recuperacion", "Correos de recuperación (borrador)", [("Flujos de recuperación", t, o)], "borrador de email")
    return {"resumen": "3 flujos de recuperación redactados (carrito, dudas, reactivación); no se envía nada sin aprobación", "acciones": ["Aprobar flujo de carrito abandonado en Brevo"]}


@motor("newsletter_semanal", R_EMAIL, "Prepara el boletín semanal con el artículo de la semana, la lección y un producto relacionado, listo para pegar en Brevo", "artículos + catálogo", "semanal", ventas=True, ia=True)
def newsletter_semanal(ctx):
    arts = (ctx.json("data/articulos.json", {}) or {}).get("articulos", [])[-3:]
    pg = rotar(de_pago(ctx, "es"), 1)
    pl = "Asunto: Lo que aprendimos esta semana\n\n" + "\n".join("- %s: %s/articulos/%s/" % (atit(a), SITE, a["slug"]) for a in arts) + (
        "\n\nRecomendado: %s → %s\n\nContenido educativo, no asesoramiento financiero. Invertir implica riesgo de pérdida. Para darte de baja responde «baja»." % (tit(pg[0]), url_p(pg[0])) if pg else "")
    t, o = ctx.borrador("Escribe el boletín semanal de Valmont & Co. en español (asunto + 250 palabras + 3 enlaces + CTA suave) con estos artículos: %s. Producto relacionado: %s. "
                        "Sin promesas de ganancias; incluye aviso de riesgo." % ("; ".join("%s/articulos/%s/ (%s)" % (SITE, a["slug"], atit(a)) for a in arts), ficha_datos(pg[0]) if pg else "-"), pl, max_tokens=900)
    entrega(ctx, "newsletter_semanal", "Boletín semanal (borrador para Brevo)", [("Boletín de la semana", t, o)], "borrador de email")
    return {"resumen": "Boletín semanal listo con %d artículos recientes" % len(arts)}


@motor("bundles_precios", R_VENTAS, "Propone paquetes (libro + guía + curso) y rangos de precio con el cálculo del descuento; SOLO propuesta, nunca toca precios ni Stripe", "catálogo", "mensual", ventas=True)
def bundles_precios(ctx):
    L = ["Los precios de abajo son PROPUESTAS de cálculo. Para activarlos haría falta que el dueño crease el producto y el enlace en Stripe (no lo hace ningún motor)."]
    for lang in ("es", "en"):
        libros = [p for p in de_pago(ctx, lang) if p["kind"] == "book"]
        cursos = [p for p in de_pago(ctx, lang) if p["kind"] == "course"]
        if len(libros) >= 2:
            sel = sorted(libros, key=lambda p: p["price_usd"])[:3]
            total = sum(p["price_usd"] for p in sel)
            L.append("\n### Pack «Empieza a invertir» (%s)\n- Incluye: %s\n- Suma individual: $%.2f · propuesta de pack: $%.2f (ahorro de $%.2f ≈ 20 %%)" % (
                lang.upper(), "; ".join(tit(p)[:50] for p in sel), total, round(total * 0.8 - 0.01, 2), round(total * 0.2 + 0.01, 2)))
        if cursos and libros:
            c = cursos[0]
            L.append("\n### Curso + libro de apoyo (%s)\n- %s + %s\n- Suma: $%.2f · propuesta: $%.2f" % (lang.upper(), tit(c)[:50], tit(libros[0])[:50], c["price_usd"] + libros[0]["price_usd"], round((c["price_usd"] + libros[0]["price_usd"]) * 0.85 - 0.01, 2)))
    ctx.propuesta("bundles_precios", "Paquetes y precios propuestos", "\n".join(L), "propuesta de precios (requiere aprobación)")
    return {"resumen": "Paquetes propuestos por idioma (propuestas/bundles_precios.md); sin cambios de precio", "dueno": ["Decidir si se crean los packs propuestos (crear el producto en Stripe lo hace el dueño)"]}


@motor("cross_sell", R_VENTAS, "Define qué producto recomendar después de cada compra o descarga (venta cruzada) por tema e idioma", "catálogo + temas", "semanal", ventas=True)
def cross_sell(ctx):
    temas = ctx.json("data/temas.json", {"temas": []})["temas"]
    mapa = {}
    for p in ctx.catalogo():
        blob = (tit(p) + " " + resumen(p, 400)).lower()
        cand = [q for q in ctx.catalogo() if q["id"] != p["id"] and q["lang"] == p["lang"] and q.get("price_usd", 0) > 0 and q["kind"] != "subscription"]
        def score(q):
            qb = (tit(q) + " " + resumen(q, 400)).lower()
            return sum(1 for t in temas for w in t["es"]["claves"] + t["en"]["claves"] if w in blob and w in qb) + (1 if q["kind"] != p["kind"] else 0)
        mapa[p["id"]] = [q["id"] for q in sorted(cand, key=score, reverse=True)[:2]]
    ctx.aplicar("data/cross_sell.json", __import__("json").dumps(mapa, ensure_ascii=False, indent=1) + "\n")
    return {"resumen": "Venta cruzada definida para %d productos (data/cross_sell.json, la usan fichas y correos)" % len(mapa)}


@motor("cro_paginas", R_CONV, "Puntúa cada ficha de producto como un comprador (precio, botón, imagen, confianza, FAQ, aviso) y ordena las que más conversión pierden", "páginas /p/")
def cro_paginas(ctx):
    res = []
    for rel, h in ctx.paginas().items():
        if not rel.startswith("p/") or rel == "p/index.html":
            continue
        pts = 0
        pts += 2 if "class=\"price\"" in h or "price" in h[:20000] else 0
        pts += 2 if re.search(r'class="btn"', h) else 0
        pts += 1 if "<img" in h else 0
        pts += 1 if "Stripe" in h else 0
        pts += 2 if "FAQPage" in h else 0
        pts += 1 if "legal" in h else 0
        pts += 1 if "Sigue aprendiendo" in h or "Keep learning" in h else 0
        res.append((pts, rel))
    res.sort()
    media = sum(a for a, _ in res) / max(1, len(res))
    return {"resumen": "%d fichas puntuadas · media %.1f/10 · peores: %s" % (len(res), media, ", ".join(r.split("/")[1][:28] for _, r in res[:2])),
            "acciones": ["Mejorar la ficha %s (%d/10)" % (res[0][1], res[0][0])] if res else [], "metricas": {"media": round(media, 1)}}


@motor("cta_variantes", R_CONV, "Propone variantes de texto para el botón y el titular de cada ficha (pruebas A/B sencillas), siempre honestas", "catálogo", "semanal", ventas=True, ia=True)
def cta_variantes(ctx):
    bl = []
    for p in rotar(de_pago(ctx), 3, salto=2):
        pl = ("- Botón A (actual): «Comprar · $%.2f»\n- Botón B: «Ver el libro por dentro y comprar»\n- Botón C: «Descargar ahora (entrega inmediata)»\n- Titular B: orientado a una pregunta que el lector se hace.\n"
              "Regla: ninguna variante promete resultados." % p["price_usd"])
        t, o = ctx.borrador("Escribe 3 variantes de botón y 3 de titular (en el idioma '%s') para la ficha de este producto, honestas, sin urgencia falsa ni promesas de ganancias. Datos: %s" % (p["lang"], ficha_datos(p)), pl, max_tokens=500)
        bl.append((tit(p)[:80], t, o))
    entrega(ctx, "cta_variantes", "Variantes de botón y titular para pruebas A/B", bl)
    return {"resumen": "%d fichas con variantes de CTA propuestas" % len(bl)}


@motor("merchant_listo", R_VENTAS, "Comprueba que el feed de producto cumple lo que pide Google Merchant (fichas gratis): imagen, precio, disponibilidad, categoría, páginas de políticas", "feeds/catalogo.xml", ventas=True)
def merchant_listo(ctx):
    feed = ctx.leer("feeds/catalogo.xml")
    items = re.findall(r"(?s)<item>(.*?)</item>", feed)
    falta = {"g:image_link": 0, "g:price": 0, "g:availability": 0, "g:google_product_category": 0, "g:brand": 0, "link": 0, "description": 0}
    for it in items:
        for k in falta:
            if "<%s>" % k not in it:
                falta[k] += 1
    pol = {"devoluciones": ctx.existe("legal/index.html"), "contacto": EMAIL in ctx.leer("index.html"), "privacidad": ctx.existe("legal/en/index.html")}
    ok = items and not any(falta.values()) and all(pol.values())
    return {"estado": "ok" if ok else "aviso", "resumen": "Feed con %d artículos · campos que faltan: %s · políticas visibles: %s" % (len(items), {k: v for k, v in falta.items() if v} or "ninguno", pol),
            "dueno": ["Crear la cuenta gratuita de Google Merchant Center y enviar feeds/catalogo.xml (el feed ya cumple los campos)"] if ok else [],
            "acciones": ["Subir feed a Merchant Center (fichas gratuitas)"] if ok else ["Completar campos del feed: %s" % [k for k, v in falta.items() if v]]}


@motor("afiliados_socios", R_VENTAS, "Lista de socios y afiliados objetivo (blogs de finanzas, newsletters, YouTubers educativos) con plantilla de contacto honesta", "plataformas + catálogo", "mensual", ventas=True, ia=True)
def afiliados_socios(ctx):
    objetivos = ctx.json("data/socios_objetivo.json", {"objetivos": []})["objetivos"]
    pl = "\n".join("- **%s** (%s, %s): %s" % (o["tipo"], o["idioma"], o["como"], o["porque"]) for o in objetivos)
    pl += ("\n\n### Plantilla de contacto (ES)\nHola, soy del equipo de Valmont & Co. Hacemos libros y guías educativas de bolsa para principiantes. Creemos que «%s» puede ayudar a tu audiencia; "
           "te ofrecemos acceso gratuito para que lo evalúes y, si te gusta, una comisión por referido. Sin compromiso, y con aviso claro de que el contenido es educativo y no asesoramiento financiero. "
           "Un saludo, %s" % (tit(de_pago(ctx, "es")[0]) if de_pago(ctx, "es") else "nuestra guía gratuita", EMAIL))
    t, o = ctx.borrador("Mejora esta plantilla de alianza para Valmont & Co. (ES y EN), honesta, breve, sin promesas de ganancias:\n" + pl[-700:], pl, max_tokens=700)
    entrega(ctx, "afiliados_socios", "Socios y afiliados objetivo", [("Objetivos y mensaje", pl if o == "plantilla" else pl + "\n\n" + t, o)])
    return {"resumen": "%d tipos de socio objetivo con plantilla de contacto" % len(objetivos), "acciones": ["Contactar 3 socios de la lista (envío manual del dueño o aprobado)"]}


@motor("prensa_pitches", R_VENTAS, "Prepara ángulos de prensa y respuestas a periodistas (tipo Qwoted/Featured) sobre educación financiera, con datos verificables propios", "artículos + catálogo", "mensual", ventas=True, ia=True)
def prensa_pitches(ctx):
    pl = ("### Ángulos\n1. «Los errores más comunes al empezar a invertir» → lista de errores sin cifras inventadas.\n"
          "2. Educación financiera en español para hispanos en EE. UU. (ITIN, Roth IRA explicados).\n3. Cómo leer un balance en 10 minutos (caso práctico).\n\n"
          "### Nota de prensa base\nValmont & Co. publica guías y libros educativos de inversión en español e inglés. Contacto: %s. Contenido educativo, no asesoramiento financiero." % EMAIL)
    t, o = ctx.borrador("Escribe 3 ángulos de prensa y una nota de prensa de 150 palabras para Valmont & Co. (academia de libros y guías de bolsa, EE. UU., español e inglés). "
                        "Sin cifras inventadas ni promesas. Contacto " + EMAIL, pl, max_tokens=800)
    entrega(ctx, "prensa_pitches", "Ángulos y nota de prensa", [("Kit de prensa", t, o)])
    return {"resumen": "Kit de prensa renovado (ángulos + nota base)"}


@motor("amazon_kdp", R_MKT, "Borradores de ficha para Amazon KDP (título, subtítulo, descripción, 7 palabras clave, categorías) por libro, con el logo/portada de la marca", "catálogo", "semanal", ventas=True, ia=True)
def amazon_kdp(ctx):
    libros = [p for p in de_pago(ctx) if p["kind"] in ("book", "guide")]
    bl = []
    for p in rotar(libros, 2):
        pl = ("**Título:** %s\n**Subtítulo:** edición digital de Valmont & Co.\n**Descripción (≈150 palabras):** %s\n**Palabras clave (7):** bolsa para principiantes, invertir desde cero, "
              "análisis fundamental, ETF, dividendos, finanzas personales, libro de inversión\n**Categorías:** Business & Money > Investing; Kindle eBooks > Business > Investing\n"
              "**Portada:** usar la portada de assets/img con el logo de Valmont & Co.\n**Aviso:** contenido educativo, sin promesas de resultados." % (tit(p), resumen(p, 600)))
        t, o = ctx.borrador("Redacta la ficha de Amazon KDP (título, subtítulo, descripción de 150 palabras con HTML simple, 7 palabras clave, 2 categorías BISAC) para este libro de Valmont & Co. "
                            "Sin promesas de ganancias. Idioma: " + p["lang"] + ". " + ficha_datos(p), pl, max_tokens=900)
        bl.append((tit(p)[:80], t, o))
    entrega(ctx, "amazon_kdp", "Fichas Amazon KDP (borradores)", bl, "borrador de marketplace")
    return {"resumen": "%d fichas KDP redactadas esta semana" % len(bl), "dueno": ["Abrir cuenta gratuita de Amazon KDP cuando quiera vender allí"]}


@motor("marketplaces_borradores", R_MKT, "Fichas para Hotmart, Gumroad, Payhip, Udemy y Skillshare adaptadas a cada plataforma (cursos y libros), con reglas propias de cada una", "catálogo + data/plataformas.json", "semanal", ventas=True, ia=True)
def marketplaces_borradores(ctx):
    plat = {"Hotmart": "título ≤ 60, promesa honesta, módulos y bonus", "Gumroad": "página corta, portada cuadrada, enlace de descarga", "Payhip": "descripción en viñetas + vista previa",
            "Udemy": "objetivos de aprendizaje, público, requisitos; sin enlaces externos", "Skillshare": "proyecto de clase y duración"}
    bl = []
    p = rotar(de_pago(ctx), 1)
    p = p[0] if p else None
    for nombre, regla in list(plat.items())[(date.fromisoformat(HOY).toordinal() % 3)::3][:2]:
        pl = "**Plataforma:** %s (%s)\n**Título:** %s\n**Descripción:** %s\n**Imagen:** portada con logo de Valmont & Co.\n**Precio:** a decidir por el dueño (propuesta en bundles_precios)." % (nombre, regla, tit(p), resumen(p, 500))
        t, o = ctx.borrador("Redacta la ficha para %s (reglas: %s) de este producto de Valmont & Co., sin promesas de ganancias ni testimonios inventados. %s" % (nombre, regla, ficha_datos(p)), pl, max_tokens=800)
        bl.append((nombre, t, o))
    if p:
        entrega(ctx, "marketplaces_borradores", "Fichas para marketplaces (borradores)", bl, "borrador de marketplace")
    return {"resumen": "%d fichas de marketplace redactadas (%s)" % (len(bl), ", ".join(b[0] for b in bl)), "dueno": ["Crear cuentas gratuitas en Hotmart/Gumroad/Payhip/Udemy cuando quiera vender allí"]}


@motor("calendario_estacional", R_VENTAS, "Calendario de campañas por fechas reales (declaración de impuestos, Roth IRA, inicio de año, vuelta al cole, Black Friday) con el contenido y el producto de cada una", "calendario fiscal EE. UU. + catálogo", "mensual", ventas=True)
def calendario_estacional(ctx):
    ev = [("Ene", "Propósitos de año nuevo: empezar a invertir", "el-abc-de-la-bolsa"), ("Feb-Abr", "Temporada de impuestos EE. UU.: ITIN, cuentas de jubilación", "guia Roth IRA /aprende/"),
          ("Abr 15", "Fecha límite fiscal y aportes a IRA del año anterior", "artículo Roth IRA"), ("Jun", "Mitad de año: revisar la cartera con método", "curso de trading"),
          ("Sep", "Vuelta al estudio: aprender un oficio nuevo", "cursos"), ("Nov", "Black Friday: solo si el dueño aprueba una oferta de entrada", "pack propuesto"),
          ("Dic", "Regalos y planes del próximo año", "libros digitales como regalo")]
    L = ["| Cuándo | Idea de campaña | Producto/recurso |", "|---|---|---|"] + ["| %s | %s | %s |" % e for e in ev]
    ctx.propuesta("calendario_estacional", "Calendario de campañas del año", "\n".join(L), "calendario de ventas")
    hoy_m = date.fromisoformat(HOY).month
    prox = ev[min(len(ev) - 1, max(0, (hoy_m - 1) // 2))]
    return {"resumen": "Calendario de %d campañas; próxima: %s" % (len(ev), prox[1]), "acciones": ["Preparar contenido para: " + prox[1]]}


@motor("hispanos_eeuu", R_SEO, "Investiga y propone páginas para el público hispano de EE. UU. (ITIN, cuentas, remesas a inversión) con intención de búsqueda y enlace a producto", "lista de búsquedas + páginas existentes", "mensual", ventas=True)
def hispanos_eeuu(ctx):
    sem = [s for s in ctx.json("data/seo_semillas.json", {"es": []}).get("es", []) if s.get("hispano")]
    cub = " ".join(texto_plano(h)[:400].lower() for h in ctx.paginas().values())
    nuevas = [s for s in sem if not all(w in cub for w in re.findall(r"[a-záéíóúñ]{5,}", s["q"].lower())[:2])]
    ctx.propuesta("hispanos_eeuu", "Páginas para hispanos en EE. UU.", "\n".join("- **%s** → %s (%s)" % (s["q"], s.get("producto", ""), s.get("intencion", "")) for s in (nuevas or sem)), "propuesta de SEO")
    return {"resumen": "%d búsquedas hispanas objetivo (%d aún sin página)" % (len(sem), len(nuevas)), "acciones": ["Crear página: " + nuevas[0]["q"]] if nuevas else []}


@motor("competencia_posicion", R_CONV, "Convierte el estudio de competencia en acciones: qué señales de venta tienen ellos y nosotros no (garantía, FAQ, comunidad, boletín…)", "data/competencia.json + web propia", "semanal", ventas=True)
def competencia_posicion(ctx):
    c = ctx.json("data/competencia.json", {}) or {}
    comp = c.get("competidores", [])
    senales = {}
    for x in comp:
        for k, v in (x.get("senales") or {}).items():
            senales[k] = senales.get(k, 0) + (1 if v else 0)
    propias = {"faq": "FAQPage" in ctx.leer("p/el-abc-de-la-bolsa/index.html") or ctx.existe("data/faq_productos.json"), "garantia": "14 días" in ctx.leer("legal/index.html") or "14 days" in ctx.leer("legal/en/index.html"),
               "boletin_gratis": ctx.existe("data/suscriptores_altas.json"), "comunidad": ctx.existe("esparta/index.html") or ctx.existe("COMUNIDADES.md")}
    brechas = [k for k, n in sorted(senales.items(), key=lambda z: -z[1]) if n >= 1 and not propias.get(k, False)]
    ctx.propuesta("competencia_posicion", "Posicionamiento frente a la competencia", "Señales de la competencia (cuántos competidores las tienen): %s\n\nNuestras señales: %s\n\nBrechas a cerrar primero: %s" % (senales, propias, ", ".join(brechas) or "ninguna"), "análisis")
    return {"resumen": "%d competidores · brechas frente a ellos: %s" % (len(comp), ", ".join(brechas[:4]) or "ninguna"), "acciones": ["Cerrar brecha de venta: " + b for b in brechas[:2]]}


@motor("resenas_reales", R_VENTAS, "Gestiona solo opiniones REALES: valida las que existan en data/opiniones.json (con permiso) y redacta la petición honesta de reseña a compradores", "data/opiniones.json", "semanal", ventas=True)
def resenas_reales(ctx):
    op = (ctx.json("data/opiniones.json", {"opiniones": []}) or {}).get("opiniones", [])
    validas = [o for o in op if o.get("permiso") and o.get("texto") and o.get("origen")]
    inv = [o for o in op if o not in validas]
    pet = ("Asunto: ¿Nos cuentas qué tal te fue con %s?\n\nGracias por tu compra. Si quieres, escríbenos una opinión sincera (positiva o no) respondiendo a este correo. "
           "Solo la publicaremos con tu permiso expreso y sin inventar nada. — Valmont & Co." % "tu lectura")
    ctx.propuesta("resenas_reales", "Petición de reseñas reales", pet + "\n\nOpiniones reales con permiso en el archivo: %d." % len(validas), "borrador de email")
    return {"resumen": "%d opiniones reales válidas, %d descartadas por falta de permiso/origen; nada se inventa" % (len(validas), len(inv)), "metricas": {"validas": len(validas)}}
