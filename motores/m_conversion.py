# -*- coding: utf-8 -*-
"""Oleada 150 · conversión y ventas de Valmont & Co. Todo es PROPUESTA o auditoría: nada de precios, pagos ni correos solos."""
import json
import re
import xml.etree.ElementTree as ET

from base import HOY, esc, motor, rotar, texto_plano, titulo_de
from ayudas import corto, bloques_ia, enlaces, head_ok, md_tabla, resultado, tamano_imagen
from m_ventas import ETIQ, de_pago, ficha_datos, gratis, tit, url_p
from perfil import EMAIL, R_CONV, R_EMAIL, R_PROD, R_SEO, R_VENTAS, SITE

NS = {"g": "http://base.google.com/ns/1.0"}


def _legal_texto(ctx, frag):
    """Primera frase de las páginas legales que menciona `frag` (para citar la política real y no inventarla)."""
    for rel in ("legal/index.html", "legal/en/index.html"):
        t = texto_plano(ctx.leer(rel))
        for s in re.split(r"(?<=[.!?])\s+", t):
            if re.search(frag, s, re.I) and 25 < len(s) < 300:
                return s.strip()
    return ""


def _ficha(ctx, p):
    return ctx.leer("p/%s/index.html" % p["id"])


@motor("ofertas_de_entrada", R_VENTAS, "Diseña la oferta de entrada gratuita que lleva del recurso gratis al primer libro (sin tocar precios ni crear códigos)", "catálogo + embudo", "mensual", ventas=True, ia=True)
def ofertas_de_entrada(ctx):
    specs = []
    for lang, nom in (("es", "español"), ("en", "inglés")):
        g, pg = gratis(ctx, lang), sorted(de_pago(ctx, lang), key=lambda p: p["price_usd"])
        if not (g and pg):
            continue
        pl = ("**Opción A · Mini-curso por correo (7 días):** el recurso gratis «%s» se entrega por partes; el día 7 se muestra «%s» como siguiente lectura. Coste: 0.\n\n"
              "**Opción B · Capítulo + checklist:** un capítulo de «%s» como muestra gratuita (ya existe en la ficha) y un checklist de 1 página; el botón final lleva a la ficha.\n\n"
              "**Opción C · Ruta guiada:** página «Empieza aquí» con 3 pasos: gratis → libro de entrada ($%.2f) → curso. Sin urgencia falsa.\n\n"
              "Medir: altas de suscriptores y clics a ficha por opción durante 14 días. Los precios y cualquier descuento los decide solo el dueño." % (
                  corto(tit(g[0]), 60), corto(tit(pg[0]), 60), corto(tit(pg[0]), 60), pg[0]["price_usd"]))
        specs.append(("Oferta de entrada (%s)" % lang.upper(), "Diseña en %s tres ofertas de entrada GRATUITAS para Valmont & Co. que lleven del recurso gratis al primer libro, sin descuentos nuevos ni urgencia falsa, con qué medir. Datos: gratis: %s | primer libro: %s" % (
            nom, ficha_datos(g[0]), ficha_datos(pg[0])), pl))
    ruta, n = bloques_ia(ctx, "ofertas_de_entrada", "Ofertas de entrada (gratis → primer libro)", specs)
    return {"resumen": "%d ofertas de entrada diseñadas (%d con IA); cero cambios de precio" % (len(specs) * 3, n), "acciones": ["Elegir una oferta de entrada y activarla con el formulario de Brevo"],
            "dueno": ["Elegir la oferta de entrada en propuestas/ofertas_de_entrada.md"]}


@motor("objeciones_faq", R_CONV, "Detecta qué dudas de compra (entrega, devolución, idioma, nivel, riesgo) NO se contestan en cada ficha y redacta la respuesta verdadera", "fichas + políticas legales", "semanal", ventas=True)
def objeciones_faq(ctx):
    dev = _legal_texto(ctx, r"devol|refund") or "La política de devoluciones está en /legal/."
    reglas = [("entrega", r"descarg|download|entrega|delivery|instant", "Recibes el archivo digital tras el pago seguro con Stripe (descarga inmediata)."),
              ("devolucion", r"devol|refund|reembols", dev),
              ("nivel", r"principiante|beginner|desde cero|from scratch|nivel|level", "Indicar para qué nivel es (principiante / intermedio) en la primera frase de la ficha."),
              ("idioma", r"espa[ñn]ol|english|ingl[eé]s|spanish", "Indicar el idioma de la edición y enlazar la edición del otro idioma."),
              ("riesgo", r"asesoramiento|financial advice|riesgo|risk", "Aviso educativo: no es asesoramiento financiero; invertir implica riesgo de pérdida.")]
    filas, falta_total = [], 0
    for p in de_pago(ctx):
        t = texto_plano(_ficha(ctx, p))
        faltan = [(k, r) for k, pat, r in reglas if not re.search(pat, t, re.I)]
        falta_total += len(faltan)
        if faltan:
            filas.append((corto(tit(p), 45), ", ".join(k for k, _ in faltan), " / ".join(r for _, r in faltan)[:220]))
    cuerpo = ("Dudas sin respuesta visible en la ficha (se contestan junto al botón de compra). Las respuestas usan solo políticas reales de la web.\n\n" +
              (md_tabla(["Ficha", "Duda sin contestar", "Respuesta propuesta"], filas) if filas else "Todas las fichas contestan las cinco dudas."))
    ctx.propuesta("objeciones_faq", "Dudas de compra sin respuesta por ficha", cuerpo, "conversión")
    return {"estado": "ok" if not filas else "aviso", "resumen": "%d fichas con dudas sin contestar (%d huecos en total)" % (len(filas), falta_total), "acciones": ["Añadir la respuesta de «%s» a %s" % (filas[0][1].split(",")[0], filas[0][0])] if filas else []}


@motor("prueba_titulares", R_CONV, "Prepara pruebas de título (SERP) para guías y temas: 2 variantes honestas por página, una prueba cada vez, medida en Search Console", "guías /aprende /learn y temas", "semanal", ventas=True)
def prueba_titulares(ctx):
    pags = [(r, h) for r, h in sorted(ctx.paginas().items()) if r.startswith(("aprende/", "learn/", "temas/", "topics/")) and r.count("/") >= 2]
    filas = []
    for r, h in rotar(pags, 5):
        t = re.sub(r"\s*·\s*Valmont.*$", "", titulo_de(h)).strip()
        es = r.startswith(("aprende/", "temas/"))
        base = re.sub(r"[:\-–].*$", "", t).strip()
        v1 = ("¿%s? Guía clara para empezar" % base.rstrip("?")) if es else ("%s: a clear beginner's guide" % base)
        v2 = ("%s: pasos, errores y preguntas frecuentes" % base) if es else ("%s: steps, mistakes and FAQ" % base)
        filas.append((r, t, v1[:62], v2[:62]))
    cuerpo = ("Regla: cambiar UN título cada vez, esperar 14 días y comparar el CTR en Search Console. Nada de promesas ni cifras de ganancias.\n\n" +
              md_tabla(["Página", "Título actual", "Variante A", "Variante B"], filas))
    ctx.propuesta("prueba_titulares", "Pruebas de título para esta semana", cuerpo, "SEO/CTR")
    return {"resumen": "%d pruebas de título preparadas esta semana" % len(filas), "acciones": ["Probar la variante A en " + filas[0][0]] if filas else []}


@motor("checkout_friccion", R_CONV, "Recorre el camino ficha → botón de pago → aviso de devolución y detecta fricción (sin enlace de pago, sin precio, sin política cerca del botón)", "fichas /p/ + cart.html", "diaria", ventas=True)
def checkout_friccion(ctx):
    problemas, detalle = [], []
    for p in ctx.catalogo():
        if p["kind"] == "free":
            continue
        h = _ficha(ctx, p)
        t = texto_plano(h)
        pay = re.search(r"https://buy\.stripe\.com/[A-Za-z0-9_]+", h)
        if not pay:
            problemas.append(p["id"])
            detalle.append("%s: sin botón de pago (tipo %s, precio $%.2f)" % (p["id"][:45], p["kind"], p.get("price_usd", 0)))
            continue
        i = h.find(pay.group(0))
        cerca = texto_plano(h[max(0, i - 1500):i + 1500])
        if not re.search(r"devol|refund|reembols|legal", cerca, re.I):
            problemas.append(p["id"])
            detalle.append("%s: sin aviso de devolución cerca del botón" % p["id"][:45])
        if not re.search(r"\$\s?\d", t):
            problemas.append(p["id"])
            detalle.append("%s: precio no visible" % p["id"][:45])
    if not ctx.existe("cart.html"):
        detalle.append("falta cart.html")
    sin_pago = [d for d in detalle if "sin botón de pago" in d]
    return {"estado": "ok" if not problemas else "aviso", "resumen": "%d puntos de fricción en el camino de compra (%d fichas de pago sin botón)" % (len(problemas), len(sin_pago)),
            "acciones": ["Corregir: " + detalle[0]] if detalle else [], "detalle": detalle[:30],
            "dueno": ["Crear en Stripe el enlace de pago de las suscripciones (solo el dueño crea productos de cobro)"] if sin_pago else []}


@motor("cta_sobre_el_pliegue", R_CONV, "Mide si el botón principal aparece pronto en cada ficha (primer 40 % de la página) y propone mover o repetir el botón", "fichas /p/", "diaria", ventas=True)
def cta_sobre_el_pliegue(ctx):
    tarde, sin = [], []
    for p in ctx.catalogo():
        h = _ficha(ctx, p)
        m = re.search(r'class="btn[^"]*"', h)
        if not m:
            sin.append(p["id"][:40])
            continue
        # se mide desde <body>: el CSS de <head> no lo ve el cliente y antes daba falsos avisos
        b = h.find("<body")
        b = b if 0 <= b < m.start() else 0
        pos = (m.start() - b) / max(1, len(h) - b)
        if pos > 0.40:
            tarde.append("%s (%.0f %%)" % (p["id"][:40], 100 * pos))
    prob = tarde + sin
    return {"estado": "ok" if not prob else "aviso", "resumen": "%d fichas con botón tarde y %d sin botón" % (len(tarde), len(sin)),
            "acciones": ["Subir el botón en " + prob[0]] if prob else [], "detalle": prob}


@motor("pagina_gracias", R_VENTAS, "Redacta la página de «gracias por tu compra» y el primer correo: cómo descargar, qué leer después (venta cruzada propia), petición honesta de opinión", "catálogo + venta cruzada", "mensual", ventas=True, ia=True)
def pagina_gracias(ctx):
    cs = ctx.json("data/cross_sell.json", {}) or {}
    specs = []
    for p in rotar(de_pago(ctx), 3):
        sig = [q for q in ctx.catalogo() if q["id"] in (cs.get(p["id"]) or [])]
        nxt = tit(sig[0]) if sig else "nuestra biblioteca gratuita"
        pl = ("**Gracias por tu compra de «%s».**\n\n1. Descarga: sigue el enlace del recibo de Stripe (el archivo es digital, entrega inmediata).\n2. Cómo empezar: lee primero la introducción y marca 3 ideas.\n"
              "3. Siguiente lectura sugerida: %s.\n4. ¿Nos cuentas qué te pareció? Responde a este correo (%s); solo publicamos opiniones reales y con tu permiso.\n"
              "5. Si algo falla, escríbenos y lo resolvemos. Contenido educativo; no es asesoramiento financiero." % (corto(tit(p), 70), nxt, EMAIL))
        specs.append((corto(tit(p), 70), "Redacta (ES o EN según la ficha) la página de gracias y el correo de entrega para este producto de Valmont & Co.: tono cálido, 5 pasos, siguiente lectura sugerida «%s», petición honesta de opinión, sin presión, sin promesas de resultados. %s" % (nxt, ficha_datos(p)), pl))
    ruta, n = bloques_ia(ctx, "pagina_gracias", "Página y correo de gracias por la compra (borrador)", specs, "borrador de email")
    return {"resumen": "%d textos de «gracias» redactados (%d con IA)" % (len(specs), n), "dueno": ["Pegar el texto de gracias en la confirmación de Stripe / Brevo cuando lo apruebes"]}


@motor("referidos_alumnos", R_VENTAS, "Diseña el programa de recomendación entre lectores SIN dinero en efectivo (recompensa digital propia: capítulo extra o guía)", "catálogo", "mensual", ventas=True, ia=True)
def referidos_alumnos(ctx):
    g = gratis(ctx, "es")[:1] + gratis(ctx, "en")[:1]
    pl = ("**Mecánica:** cada lector recibe un enlace con su código en la URL (utm_source=referido). Cuando 3 personas se suscriban con ese enlace, recibe un recurso digital extra de la propia biblioteca (%s).\n\n"
          "**Reglas honestas:** sin dinero en efectivo, sin comisiones, sin promesas; recompensa solo digital y propia; baja cuando quiera.\n\n"
          "**Medición:** altas por enlace de referido (analítica propia con consentimiento). **Texto de invitación (ES):** «Te recomiendo la biblioteca gratuita de Valmont & Co. para aprender a invertir con calma» + enlace.\n"
          "**Needs the owner:** aprobar la recompensa y activar el formulario." % ("; ".join(corto(tit(x), 50) for x in g) or "capítulos gratis"))
    ruta, n = bloques_ia(ctx, "referidos_alumnos", "Programa de recomendación entre lectores (propuesta)", [("Programa", "Diseña un programa de recomendación para una academia de inversión digital: recompensa solo digital, sin dinero, sin presión, con mecánica, reglas, texto de invitación y medición. Marca: Valmont & Co.", pl)])
    return {"resumen": "Programa de recomendación redactado (%s); no se activa nada sin aprobación" % ("IA" if n else "plantilla"), "acciones": ["Aprobar la recompensa digital del programa de recomendación"]}


@motor("suscripcion_valor", R_VENTAS, "Audita las suscripciones (qué incluyen, cómo se cancela, enlace de pago) y propone la estructura gratis / mensual / anual; los precios solo los decide el dueño", "fichas de suscripción + competencia", "mensual", ventas=True, ia=True)
def suscripcion_valor(ctx):
    subs = [p for p in ctx.catalogo() if p["kind"] == "subscription"]
    comp = ctx.json("data/competencia.json", {}) or {}
    huecos = [h["senal"] for h in comp.get("huecos", [])]
    filas = []
    for p in subs:
        t = texto_plano(_ficha(ctx, p))
        filas.append((corto(tit(p), 50), "sí" if re.search(r"incluye|includes|what you get", t, re.I) else "NO", "sí" if re.search(r"cancel", t, re.I) else "NO",
                      "sí" if re.search(r"buy\.stripe\.com", _ficha(ctx, p)) else "NO"))
    pl = ("**Estructura propuesta:** (1) Gratis: biblioteca y boletín. (2) Mensual: lo que hoy incluye la suscripción. (3) Anual: pago único equivalente a 10 meses (el dueño fija el importe).\n\n"
          "**Por qué:** los competidores observados ofrecen: %s. Un precio demasiado bajo puede transmitir poca confianza; conviene sostener el valor con contenido visible, cancelación clara y garantía de devolución.\n\n"
          "**No se toca ningún precio ni enlace de Stripe desde aquí.**" % (", ".join(huecos) or "plan anual, comunidad, prueba gratuita"))
    bl = md_tabla(["Suscripción", "Dice qué incluye", "Dice cómo cancelar", "Botón de pago"], filas) if filas else "No hay suscripciones en el catálogo."
    ruta, n = bloques_ia(ctx, "suscripcion_valor", "Suscripciones: auditoría y estructura propuesta", [("Auditoría", "", bl), ("Estructura gratis / mensual / anual", "Propón la estructura de suscripción gratis/mensual/anual para una academia de inversión educativa (sin fijar precios), con qué incluye cada nivel, cancelación clara y 3 pruebas de valor. Competencia: " + ", ".join(huecos), pl)])
    return {"resumen": "%d suscripciones auditadas; propuesta de estructura lista" % len(subs), "acciones": ["Añadir «qué incluye» y «cómo cancelar» a las fichas de suscripción"] if any("NO" in f for f in filas) else [],
            "dueno": ["Decidir el plan anual y el precio de las suscripciones (propuestas/suscripcion_valor.md)"]}


@motor("emails_postcompra", R_EMAIL, "Redacta los dos correos tras la compra (día 3: consejo de lectura; día 14: siguiente paso y opinión real) para cada producto de pago", "catálogo + venta cruzada", "semanal", ventas=True, ia=True)
def emails_postcompra(ctx):
    cs = ctx.json("data/cross_sell.json", {}) or {}
    specs = []
    for p in rotar(de_pago(ctx), 2):
        sig = [q for q in ctx.catalogo() if q["id"] in (cs.get(p["id"]) or [])]
        nxt = sig[0] if sig else None
        pl = ("**Día 3 · Asunto: «¿Ya empezaste %s?»** Un consejo para leerlo con método: 20 minutos al día, subrayar 3 ideas, resumirlas en una frase.\n\n"
              "**Día 14 · Asunto: «¿Qué leer después?»** Si te sirvió, una opción natural es %s (%s). ¿Nos cuentas tu opinión? Solo publicamos la que nos autorices por escrito. Aviso: contenido educativo; invertir implica riesgo de pérdida." % (
                  corto(tit(p), 50), corto(tit(nxt), 60) if nxt else "la biblioteca gratuita", url_p(nxt) if nxt else SITE + "/#/s/free"))
        specs.append((corto(tit(p), 70), "Escribe los 2 correos postcompra (día 3 y día 14) para quien compró este producto de Valmont & Co.; valor primero, siguiente lectura sugerida: %s; sin promesas de ganancias; aviso de riesgo; baja fácil. %s" % (
            tit(nxt) if nxt else "biblioteca gratuita", ficha_datos(p)), pl))
    ruta, n = bloques_ia(ctx, "emails_postcompra", "Correos postcompra (borrador para Brevo)", specs, "borrador de email")
    return {"resumen": "%d pares de correos postcompra (%d con IA); no se envía nada sin aprobar" % (len(specs), n)}


@motor("intencion_comercial", R_SEO, "Lista búsquedas de COMPRADOR (mejor libro, curso vs libro, opiniones) por idioma y marca cuáles ya tienen página nuestra y cuáles no", "catálogo + páginas del repo", "semanal", ventas=True)
def intencion_comercial(ctx):
    cubiertas = " ".join((titulo_de(h) + " " + texto_plano(h)[:600]).lower() for h in ctx.paginas().values())
    consultas = {"es": ["mejor libro para aprender a invertir en bolsa", "libros de bolsa para principiantes pdf", "curso de bolsa desde cero vale la pena", "libro o curso para aprender a invertir",
                        "guía de inversión inmobiliaria en bolsa reit", "cómo proteger el ahorro de la inflación libro", "curso de trading para principiantes en español"],
                 "en": ["best stock market book for beginners", "stock market course vs book", "best books to learn investing in the u.s.", "beginner trading guide pdf",
                        "real estate investing through the stock market book", "inflation protection guide for savers", "is a stock market course worth it"]}
    filas, huecos = [], []
    prod = {"es": de_pago(ctx, "es"), "en": de_pago(ctx, "en")}
    for lang, qs in consultas.items():
        for q in qs:
            pal = [w for w in re.findall(r"[a-záéíóúñ]{4,}", q.lower())]
            hit = sum(1 for w in pal if w in cubiertas) / max(1, len(pal))
            mejor = prod[lang][len(q) % len(prod[lang])] if prod[lang] else None
            filas.append((lang.upper(), q, "cubierta" if hit >= 0.8 else "SIN PÁGINA", corto(tit(mejor), 45) if mejor else "-"))
            if hit < 0.8:
                huecos.append(q)
    ctx.propuesta("intencion_comercial", "Búsquedas de comprador y páginas que faltan", "Cada búsqueda sin página se resuelve con una comparativa corta y honesta que enlace al producto más adecuado.\n\n" + md_tabla(["Idioma", "Búsqueda", "Estado", "Producto sugerido"], filas), "SEO comercial")
    return {"resumen": "%d búsquedas de comprador sin página propia de %d" % (len(huecos), len(filas)), "acciones": ["Crear página para: " + huecos[0]] if huecos else [], "metricas": {"huecos": len(huecos)}}


@motor("comparativas_borradores", R_SEO, "Redacta cada semana el borrador de una página comparativa honesta (ETF vs fondo indexado, curso vs libro…) con tabla, cuándo encaja cada opción y FAQ", "temas + guías existentes", "semanal", ventas=True, ia=True)
def comparativas_borradores(ctx):
    pares = [("Curso vs libro para aprender a invertir", "Course vs book to learn investing"), ("Análisis fundamental vs análisis técnico", "Fundamental vs technical analysis"),
             ("Ahorrar vs invertir", "Saving vs investing"), ("Acciones vs ETF", "Stocks vs ETFs"), ("Comprar vivienda vs REIT", "Buying property vs REITs"),
             ("Invertir solo vs con un plan escrito", "Investing alone vs with a written plan")]
    sel = rotar(pares, 1)[0]
    prod = de_pago(ctx)
    pl = ("# %s\n\n| Criterio | Opción A | Opción B |\n|---|---|---|\n| Para quién encaja | (completar con datos de la guía) | (completar) |\n| Coste y tiempo | | |\n| Riesgos | | |\n\n"
          "## Cuándo elegir cada una\n- A: …\n- B: …\n\n## Preguntas frecuentes\n(3 preguntas reales)\n\n## Siguiente paso\nEnlace al recurso gratis y al producto más adecuado: %s.\n\n"
          "Contenido educativo, no es asesoramiento financiero. Invertir implica riesgo de pérdida." % (sel[0], url_p(prod[0]) if prod else SITE))
    ruta, n = bloques_ia(ctx, "comparativas_borradores", "Borrador de comparativa: " + sel[0], [("ES: " + sel[0], "Escribe una página comparativa honesta y educativa «%s» en español (700-900 palabras): tabla, cuándo encaja cada opción, 3 FAQ, aviso de riesgo, sin promesas de ganancias ni recomendaciones personales. Marca Valmont & Co." % sel[0], pl),
                                                                                      ("EN: " + sel[1], "Write an honest educational comparison page '%s' in English for U.S. readers (700-900 words): table, when each fits, 3 FAQs, risk notice, no profit promises, no personal advice. Brand: Valmont & Co." % sel[1], pl.replace(sel[0], sel[1]))], max_tokens=1500)
    return {"resumen": "Borrador de comparativa «%s» listo (%s)" % (sel[0], "IA" if n else "esquema"), "acciones": ["Revisar y publicar la comparativa «%s»" % sel[0]]}


@motor("utm_enlaces", R_VENTAS, "Genera la tabla de enlaces con etiquetas UTM (canal × producto) para saber qué red o correo trae cada venta; la usan todas las propuestas", "catálogo", "semanal", ventas=True, aplica=True)
def utm_enlaces(ctx):
    canales = {"instagram": "social", "tiktok": "social", "pinterest": "social", "facebook": "social", "youtube": "social", "email": "email", "telegram": "social", "reddit": "community", "bio": "social"}
    salida = {}
    for p in ctx.catalogo():
        salida[p["id"]] = {c: "%s?utm_source=%s&utm_medium=%s&utm_campaign=%s" % (url_p(p), c, m, p["id"][:40]) for c, m in canales.items()}
    cambio = ctx.aplicar("data/utm_enlaces.json", json.dumps(salida, ensure_ascii=False, indent=1) + "\n")
    ctx.propuesta("utm_enlaces", "Enlaces con UTM por canal", "Usa estos enlaces en bios, correos y publicaciones para medir de dónde viene cada visita (los datos están en `data/utm_enlaces.json`).\n\n" +
                  md_tabla(["Producto", "Instagram", "Email"], [(corto(tit(p), 40), salida[p["id"]]["instagram"], salida[p["id"]]["email"]) for p in ctx.catalogo()[:8]]), "medición")
    return {"resumen": "%d productos × %d canales con UTM (%s)" % (len(salida), len(canales), "actualizado" if cambio else "sin cambios"), "acciones": []}


def _feed(ctx):
    try:
        return ET.fromstring(ctx.leer("feeds/catalogo.xml")).findall("./channel/item")
    except ET.ParseError:
        return []


def _g(it, k):
    e = it.find("g:" + k, NS)
    return (e.text or "").strip() if e is not None and e.text else ""


@motor("precio_feed_vs_ficha", R_PROD, "Compara precio y disponibilidad entre el feed de producto, el catálogo y la ficha visible (Google y Meta rechazan los feeds que no coinciden)", "feeds/catalogo.xml + catálogo + fichas", "diaria", ventas=True)
def precio_feed_vs_ficha(ctx):
    cat = {p["id"]: p for p in ctx.catalogo()}
    mal = []
    items = _feed(ctx)
    for it in items:
        i = _g(it, "id")
        p = cat.get(i)
        if not p:
            mal.append("%s: en el feed pero no en el catálogo" % i[:40])
            continue
        m = re.match(r"([\d.]+)", _g(it, "price"))
        if m and abs(float(m.group(1)) - float(p.get("price_usd", 0) or 0)) > 0.005:
            mal.append("%s: feed %s vs catálogo %.2f" % (i[:40], m.group(1), float(p["price_usd"])))
        h = _ficha(ctx, p)
        if m and h and ("%.2f" % float(m.group(1))) not in h:
            mal.append("%s: la ficha no muestra %s" % (i[:40], m.group(1)))
    return resultado(mal, "Feed, catálogo y fichas coinciden en %d artículos" % len(items), "%d diferencias de precio entre feed, catálogo y ficha", "Corregir: %s", mal)


@motor("feed_valores_validos", R_VENTAS, "Valida los valores del feed para Meta, Pinterest y Google (availability/condition permitidos, precio con moneda, ids únicos, enlaces de la propia web)", "feeds/catalogo.xml", "diaria", ventas=True)
def feed_valores_validos(ctx):
    mal, ids = [], set()
    for it in _feed(ctx):
        i = _g(it, "id")
        if i in ids:
            mal.append("id repetido " + i[:30])
        ids.add(i)
        if _g(it, "availability") not in ("in stock", "out of stock", "preorder", "backorder"):
            mal.append("%s: availability no válido" % i[:30])
        if _g(it, "condition") not in ("new", "refurbished", "used"):
            mal.append("%s: condition no válido" % i[:30])
        if not re.fullmatch(r"\d+(\.\d{2}) [A-Z]{3}", _g(it, "price")):
            mal.append("%s: precio sin formato «9.99 USD»" % i[:30])
        link = (it.findtext("link") or "").strip()
        if not link.startswith(SITE + "/"):
            mal.append("%s: enlace fuera de la web" % i[:30])
        if not _g(it, "image_link").startswith("https://"):
            mal.append("%s: imagen sin https" % i[:30])
    return resultado(mal, "Valores del feed válidos para Meta, Pinterest y Google", "%d valores del feed por corregir", "Corregir feed: %s", mal)


@motor("titulos_producto_feed", R_PROD, "Revisa los títulos de producto del feed (≤150 caracteres, formato y marca visibles, sin MAYÚSCULAS ni «oferta!!!») y propone el título mejorado", "feeds/catalogo.xml", "semanal", ventas=True)
def titulos_producto_feed(ctx):
    filas = []
    for it in _feed(ctx):
        t = (it.findtext("title") or "").strip()
        prob = []
        if len(t) > 150:
            prob.append("más de 150")
        if len(t) < 25:
            prob.append("muy corto")
        if t.isupper():
            prob.append("todo mayúsculas")
        if re.search(r"!{2,}|gratis!|oferta|descuento|%\s?off", t, re.I):
            prob.append("texto promocional")
        if not re.search(r"digital|ebook|e-book|guide|guía|course|curso|book|libro", t, re.I):
            prob.append("no dice el formato")
        if prob:
            filas.append((_g(it, "id")[:35], t[:60], ", ".join(prob), (t[:110] + " · Digital edition")[:140]))
    ctx.propuesta("titulos_producto_feed", "Títulos del feed por mejorar", md_tabla(["Producto", "Título actual", "Problema", "Propuesta"], filas) if filas else "Todos los títulos del feed cumplen.", "feed")
    return {"estado": "ok" if not filas else "aviso", "resumen": "%d títulos del feed por mejorar" % len(filas), "acciones": ["Mejorar el título de " + filas[0][0]] if filas else []}


@motor("imagenes_dimensiones", R_PROD, "Mide las fotos de producto del feed y marca las que no llegan al mínimo de Google (≥ 800 px recomendado), Meta (cuadrada) o Pinterest (vertical 2:3)", "assets/img", "semanal", ventas=True)
def imagenes_dimensiones(ctx):
    peq, formas = [], {"cuadrada": 0, "vertical": 0, "horizontal": 0}
    n = 0
    for it in _feed(ctx):
        u = _g(it, "image_link")
        if u.startswith(SITE + "/"):
            d = tamano_imagen(ctx.ruta(u[len(SITE) + 1:]))
            if not d:
                continue
            n += 1
            w, h = d
            formas["cuadrada" if abs(w - h) < 0.1 * max(w, h) else "vertical" if h > w else "horizontal"] += 1
            if min(w, h) < 800:
                peq.append("%s (%dx%d)" % (u.rsplit("/", 1)[-1][:45], w, h))
    return resultado(peq, "%d imágenes medidas, todas ≥ 800 px · formas %s" % (n, formas), "%d imágenes por debajo de 800 px", "Rehacer la imagen: %s", peq, {"metricas": formas})


@motor("descargas_gratis_vivas", R_VENTAS, "Comprueba que los enlaces de descarga de los recursos gratis siguen funcionando (si el gratis falla, se pierde el embudo entero)", "data/downloads.json", "diaria", ventas=True)
def descargas_gratis_vivas(ctx):
    d = ctx.json("data/downloads.json", {}) or {}
    urls = [(k, v) for k, v in d.items() if isinstance(v, str) and v.startswith("http")]
    caidas = []
    for k, u in rotar(urls, 5):
        cod, ok = head_ok(u)
        if not ok and cod not in (0, 429):
            caidas.append("%s → HTTP %s" % (k[:40], cod))
    return resultado(caidas, "%d de %d descargas gratis comprobadas hoy, todas responden" % (min(5, len(urls)), len(urls)), "%d descargas gratis no responden", "Arreglar la descarga: %s", caidas)


@motor("webinar_gratis_plan", R_VENTAS, "Plan mensual de una clase gratuita en directo (esquema, página de inscripción, correos y repetición) que lleva al primer libro o curso", "temas + catálogo", "mensual", ventas=True, ia=True)
def webinar_gratis_plan(ctx):
    temas = (ctx.json("data/temas.json", {"temas": []}) or {"temas": []})["temas"]
    t = rotar(temas, 1)[0] if temas else None
    nom = t["es"]["h1"] if t else "Cómo empezar a invertir con orden"
    prod = [q for q in ctx.catalogo() if t and q["id"] in t.get("productos", [])]
    pl = ("**Clase gratuita (30 min): «%s».**\n- 0-5 min: por qué este tema.\n- 5-20 min: 3 ideas con ejemplos (educativo, sin recomendaciones personales).\n- 20-25 min: preguntas.\n- 25-30 min: recursos gratis y siguiente lectura: %s.\n\n"
          "**Inscripción:** formulario de Brevo (consentimiento claro). **Correos:** confirmación, recordatorio 24 h, repetición. **Aviso:** contenido educativo; invertir implica riesgo de pérdida; sin promesas de resultados." % (nom, tit(prod[0]) if prod else "la biblioteca gratuita"))
    ruta, n = bloques_ia(ctx, "webinar_gratis_plan", "Clase gratuita del mes: " + nom, [("Plan de la clase", "Diseña una clase gratuita en directo de 30 minutos sobre «%s» para Valmont & Co.: esquema, página de inscripción, 3 correos y cierre con recurso propio; sin promesas de ganancias; aviso de riesgo." % nom, pl)])
    return {"resumen": "Clase gratuita del mes preparada: %s" % nom, "dueno": ["Elegir fecha y plataforma gratuita (YouTube Live / Zoom gratis) para la clase del mes"]}
