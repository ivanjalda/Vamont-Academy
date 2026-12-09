# -*- coding: utf-8 -*-
"""Redes y comunidades de Valmont & Co. Calendarios y borradores: la publicación real pasa por el aviso «🚫 No publicar»."""
from base import motor, rotar
from perfil import R_RED, R_VENTAS, SITE
from m_ventas import atit, de_pago, ficha_datos, gratis, tit, url_p, entrega, resumen

VISUAL = ("Imagen: foto real o escena de estudio con el producto/lección, con el logo de Valmont & Co. visible; "
          "prohibido: render digital plano, recorte de fondo con borde feo, capturas pixeladas (ver data/redes_calidad.json).")
GANCHOS_ES = ["La pregunta que todo principiante se hace antes de comprar su primera acción", "3 errores que cometí al leer un balance (y cómo evitarlos)",
              "Esto es lo que mide el PER (y lo que no)", "Qué es un ETF, en 30 segundos", "Por qué el interés compuesto necesita tiempo, no suerte",
              "Cómo leer un gráfico sin complicarte: soportes y resistencias", "Lo primero que haría con 100 dólares: aprender (no apostar)"]
GANCHOS_EN = ["The question every beginner asks before buying a first stock", "3 mistakes I made reading a balance sheet (and how to avoid them)",
              "What the P/E ratio measures (and what it doesn't)", "What an ETF is, in 30 seconds", "Why compound interest needs time, not luck",
              "Reading a chart without the jargon: support and resistance", "First thing to do with $100: learn, don't gamble"]


def _prods(ctx, n, salto=0):
    return rotar(de_pago(ctx) + gratis(ctx), n, salto)


@motor("pinterest_pines", R_RED, "Calendario de 7 pines (título, descripción con palabras clave, tablero) con el producto y el logo; formato 2:3", "catálogo + feed", "semanal", ventas=True, ia=True)
def pinterest_pines(ctx):
    bl = []
    for p in _prods(ctx, 3):
        g = (GANCHOS_ES if p["lang"] == "es" else GANCHOS_EN)[hash(p["id"]) % 7]
        pl = "**Pin:** %s\n**Descripción:** %s Más en %s #bolsa #inversión\n**Tablero:** Aprende a invertir\n**Enlace:** %s\n**%s**" % (g, resumen(p, 160), SITE, url_p(p), VISUAL)
        t, o = ctx.borrador("Escribe 3 pines de Pinterest (título ≤ 80 car., descripción 200-300 car. con palabras clave de búsqueda, nombre de tablero) en idioma '%s' para este producto. "
                            "Educativo, sin promesas. %s" % (p["lang"], ficha_datos(p)), pl, max_tokens=600)
        bl.append((tit(p)[:80], t + "\n\n" + VISUAL if o == "ia" else t, o))
    entrega(ctx, "pinterest_pines", "Pines de Pinterest de la semana", bl, "calendario de redes")
    return {"resumen": "%d productos con pines propuestos (aprobación por «No publicar»)" % len(bl)}


@motor("tiktok_ganchos", R_RED, "Guiones de 20-30 s para TikTok/Reels con gancho, 3 puntos y cierre, por idioma; rotan sin repetirse", "catálogo + banco de ganchos", "semanal", ventas=True, ia=True)
def tiktok_ganchos(ctx):
    bl = []
    for i, p in enumerate(_prods(ctx, 3, 1)):
        g = (GANCHOS_ES if p["lang"] == "es" else GANCHOS_EN)[(hash(p["id"]) + i) % 7]
        pl = "**Gancho (0-3 s):** %s\n**Desarrollo:** 3 ideas del %s, una por plano.\n**Cierre:** «Más en el enlace de mi perfil» + aviso «contenido educativo».\n**%s**" % (g, tit(p)[:50], VISUAL)
        t, o = ctx.borrador("Guion de TikTok de 25 segundos en idioma '%s' (gancho, 3 planos con texto en pantalla, cierre con CTA suave). Educativo, sin promesas de dinero ni cifras inventadas. %s" % (p["lang"], ficha_datos(p)), pl, max_tokens=500)
        bl.append((tit(p)[:80], t, o))
    entrega(ctx, "tiktok_ganchos", "Guiones de TikTok/Reels", bl, "calendario de redes")
    return {"resumen": "%d guiones listos" % len(bl)}


@motor("instagram_carruseles", R_RED, "Carruseles de 6-8 diapositivas (texto por diapositiva + pie con aviso) a partir de artículos y capítulos", "artículos + catálogo", "semanal", ventas=True, ia=True)
def instagram_carruseles(ctx):
    arts = (ctx.json("data/articulos.json", {}) or {}).get("articulos", [])
    bl = []
    for a in rotar(arts, 2):
        pl = "**Carrusel:** %s\n1. Portada con el título y el logo.\n2-6. Una idea por diapositiva (extraída del artículo %s/articulos/%s/).\n7. Resumen en 3 viñetas.\n8. «Guarda esto» + enlace + aviso: contenido educativo.\n**%s**" % (atit(a), SITE, a["slug"], VISUAL)
        t, o = ctx.borrador("Convierte el tema '%s' en un carrusel de Instagram de 8 diapositivas (texto breve por diapositiva) en español, educativo, sin promesas, y un pie de foto de 40 palabras con aviso de riesgo." % atit(a), pl, max_tokens=600)
        bl.append((atit(a)[:80], t, o))
    if bl:
        entrega(ctx, "instagram_carruseles", "Carruseles de Instagram", bl, "calendario de redes")
    return {"resumen": "%d carruseles propuestos desde artículos" % len(bl)}


@motor("youtube_guiones", R_RED, "Guiones de YouTube (vídeo largo + 3 Shorts) de los temas con más búsquedas, con capítulos y descripción optimizada", "temas + brechas SEO", "mensual", ventas=True, ia=True)
def youtube_guiones(ctx):
    temas = ctx.json("data/temas.json", {"temas": []})["temas"]
    t0 = rotar(temas, 1)[0] if temas else None
    if not t0:
        return {"estado": "aviso", "resumen": "Sin temas definidos"}
    L = t0["es"]
    pl = "**Vídeo:** %s (8-10 min)\nCapítulos: 0:00 Introducción · 1:00 Concepto · 3:00 Ejemplo · 6:00 Errores comunes · 8:00 Cierre\n**Descripción:** %s %s/temas/%s/\n**3 Shorts:** una pregunta de la FAQ cada uno.\n**Aviso en pantalla y descripción:** contenido educativo; no asesoramiento." % (
        L["h1"], L["desc"], SITE, t0["id"])
    t, o = ctx.borrador("Guion completo de YouTube (8 min) sobre '%s' en español para principiantes, con capítulos con marca de tiempo, título y descripción optimizados, y 3 ideas de Shorts. "
                        "Sin promesas de ganancias; incluye aviso educativo." % L["h1"], pl, max_tokens=1500)
    entrega(ctx, "youtube_guiones", "Guion de YouTube del mes", [(L["h1"], t, o)], "calendario de redes")
    return {"resumen": "Guion de YouTube del tema «%s»" % L["h1"]}


@motor("linkedin_hilos", R_RED, "Hilos para LinkedIn y X sobre educación financiera (sin consejos personales), con enlace al hub temático correspondiente", "temas + artículos", "semanal", ventas=True, ia=True)
def linkedin_hilos(ctx):
    temas = ctx.json("data/temas.json", {"temas": []})["temas"]
    bl = []
    for t0 in rotar(temas, 2):
        L = t0["en"]
        pl = "**Hilo (EN):** %s\n1/ Hook: la pregunta que responde la guía.\n2-5/ Cuatro ideas del hub %s/topics/%s/.\n6/ Cierre con enlace y aviso: educational content, not advice." % (L["h1"], SITE, t0["id"])
        t, o = ctx.borrador("Write a 6-post thread for LinkedIn/X in English about '%s' for beginner investors in the U.S. Educational only, no promises, no personal advice; last post links %s/topics/%s/ with a risk disclaimer." % (L["h1"], SITE, t0["id"]), pl, max_tokens=600)
        bl.append((L["h1"], t, o))
    if bl:
        entrega(ctx, "linkedin_hilos", "Hilos de LinkedIn/X", bl, "calendario de redes")
    return {"resumen": "%d hilos redactados" % len(bl)}


@motor("reddit_quora", R_VENTAS, "Borradores de respuestas útiles y transparentes para Reddit/Quora/foros (declara que somos Valmont, aporta valor antes de enlazar, cero spam)", "temas + FAQ", "semanal", ventas=True, ia=True)
def reddit_quora(ctx):
    temas = ctx.json("data/temas.json", {"temas": []})["temas"]
    bl = []
    for t0 in rotar(temas, 2, 3):
        q, a = t0["en"]["faq"][0]
        pl = ("**Pregunta tipo:** %s\n**Respuesta (borrador):** %s\n\nTransparencia: «Trabajo en Valmont & Co., que publica guías educativas; hay una guía gratuita sobre esto si te sirve: %s/topics/%s/». "
              "Reglas: responder solo si la pregunta existe de verdad, leer las normas de cada comunidad y no enlazar si lo prohíben." % (q, a, SITE, t0["id"]))
        t, o = ctx.borrador("Redacta una respuesta de foro (Reddit/Quora) completa y útil, de 120-180 palabras en inglés, a la pregunta: '%s'. Aporta valor real, declara afiliación a Valmont & Co. al final con un enlace opcional, "
                            "sin promesas ni consejos personales, con nota de riesgo." % q, pl, max_tokens=500)
        bl.append((q[:80], t, o))
    if bl:
        entrega(ctx, "reddit_quora", "Respuestas para foros (revisión humana obligatoria)", bl, "borrador de comunidad")
    return {"resumen": "%d respuestas útiles redactadas; se publican solo a mano tras revisar las normas de cada foro" % len(bl)}
