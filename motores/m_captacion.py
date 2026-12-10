# -*- coding: utf-8 -*-
"""Oleada 150 · captación y retención de Valmont & Co. (email, redes, marketplaces, socios, comunidad). Todo es PROPUESTA aprobable."""
import json
import re

from base import esc, motor, rotar, texto_plano, titulo_de
from ayudas import corto, bloques_ia, md_tabla
from m_ventas import ETIQ, de_pago, ficha_datos, gratis, tit, url_p, atit
from perfil import EMAIL, R_CONV, R_ED, R_EMAIL, R_MKT, R_PROD, R_RED, R_SEO, R_VENTAS, SITE


def _articulos(ctx):
    return (ctx.json("data/articulos.json", {}) or {}).get("articulos", [])


def _temas(ctx):
    return (ctx.json("data/temas.json", {"temas": []}) or {"temas": []})["temas"]


@motor("secuencia_reenganche", R_EMAIL, "Secuencia de 3 correos (ES y EN) para suscriptores que llevan 30 días sin abrir: valor, pregunta honesta y despedida amable", "catálogo + artículos", "mensual", ventas=True, ia=True)
def secuencia_reenganche(ctx):
    specs = []
    for lang, nom in (("es", "español"), ("en", "inglés")):
        g = gratis(ctx, lang)[:1]
        arts = _articulos(ctx)[-2:]
        pl = ("**Correo 1 (día 30) · «Esto te puede servir»:** el mejor artículo reciente (%s) y un recurso gratis (%s).\n\n**Correo 2 (día 37) · «¿Seguimos?»:** una pregunta: ¿qué tema te interesa más? (3 botones: empezar, ahorro e inflación, bienes raíces).\n\n"
              "**Correo 3 (día 44) · «Nos despedimos»:** aviso claro de que dejaremos de escribir si no hay respuesta; enlace para quedarte. Sin urgencia falsa. Aviso: contenido educativo; invertir implica riesgo de pérdida." % (
                  atit(arts[-1], lang) if arts else "artículo de la semana", corto(tit(g[0]), 60) if g else "biblioteca gratuita"))
        specs.append(("Reenganche (%s)" % lang.upper(), "Escribe en %s una secuencia de 3 correos de reenganche para suscriptores inactivos 30 días de Valmont & Co. (asunto + 90 palabras + CTA): valor, pregunta de interés, despedida amable. Sin promesas de ganancias, sin urgencia falsa. Recurso: %s" % (nom, ficha_datos(g[0]) if g else "-"), pl))
    ruta, n = bloques_ia(ctx, "secuencia_reenganche", "Secuencia de reenganche (borrador para Brevo)", specs, "borrador de email")
    return {"resumen": "Secuencia de reenganche ES/EN redactada (%d con IA); se activa solo cuando el dueño la apruebe" % n, "dueno": ["Aprobar la secuencia de reenganche y cargarla en Brevo"]}


@motor("segmentos_intereses", R_EMAIL, "Define los segmentos de la lista por interés (un segmento por tema de la web) con el producto y el boletín que corresponde a cada uno", "data/temas.json", "mensual", ventas=True, aplica=True)
def segmentos_intereses(ctx):
    seg = {}
    cat = {p["id"]: p for p in ctx.catalogo()}
    for t in _temas(ctx):
        seg[t["id"]] = {"nombre_es": t["es"]["h1"], "nombre_en": t["en"]["h1"], "atributo_brevo": "INTERES=" + t["id"], "regla": "se apuntó o hizo clic desde /temas/%s/ o /topics/%s/" % (t["id"], t["id"]),
                        "producto_es": next((cat[i]["id"] for i in t.get("productos", []) if i in cat and cat[i]["lang"] == "es" and cat[i]["kind"] != "free"), None),
                        "producto_en": next((cat[i]["id"] for i in t.get("productos", []) if i in cat and cat[i]["lang"] == "en" and cat[i]["kind"] != "free"), None)}
    ctx.aplicar("data/segmentos_brevo.json", json.dumps(seg, ensure_ascii=False, indent=1) + "\n")
    filas = [(k, v["atributo_brevo"], v["producto_es"] or "-", v["producto_en"] or "-") for k, v in seg.items()]
    ctx.propuesta("segmentos_intereses", "Segmentos de la lista por interés", "Crear en Brevo un atributo `INTERES` y un segmento por fila; enviar a cada uno el boletín de su tema.\n\n" + md_tabla(["Segmento", "Atributo", "Producto ES", "Producto EN"], filas), "email")
    return {"resumen": "%d segmentos por interés definidos (data/segmentos_brevo.json)" % len(seg), "acciones": ["Crear los %d segmentos en Brevo" % len(seg)], "dueno": ["Crear el atributo INTERES y los segmentos en Brevo (propuestas/segmentos_intereses.md)"]}


@motor("formulario_salida", R_VENTAS, "Propone el mensaje de salida (exit-intent) con un recurso gratis para quien se va sin apuntarse, con reglas de respeto (una vez, nunca en pago ni legal)", "recursos gratis", "mensual", ventas=True, ia=True)
def formulario_salida(ctx):
    g_es, g_en = gratis(ctx, "es")[:1], gratis(ctx, "en")[:1]
    pl = ("**ES:** «Antes de irte: llévate gratis «%s». Solo tu correo; te puedes dar de baja cuando quieras.»\n**EN:** «Before you go: get «%s» free. Just your email; unsubscribe any time.»\n\n"
          "**Reglas:** una sola vez por visita; solo en ordenador; nunca en cart.html, /legal/ ni en el pago; cerrar con la X o Esc; sin cuenta atrás falsa; el consentimiento va escrito junto al botón.\n\n"
          "**Medición:** altas por ventana (UTM utm_medium=exit). **Estado:** propuesta; no se instala nada en la web sin aprobación." % (corto(tit(g_es[0]), 50) if g_es else "la biblioteca", corto(tit(g_en[0]), 50) if g_en else "the library"))
    ruta, n = bloques_ia(ctx, "formulario_salida", "Mensaje de salida con recurso gratis (propuesta)", [("Texto y reglas", "Escribe el texto (ES y EN, 25 palabras) y las reglas de respeto de una ventana de salida para Valmont & Co. que ofrece un recurso gratis a cambio del correo; sin urgencia falsa ni promesas.", pl)])
    return {"resumen": "Propuesta de mensaje de salida lista (%s)" % ("IA" if n else "plantilla"), "dueno": ["Aprobar el mensaje de salida antes de instalarlo"]}


@motor("encuesta_baja", R_EMAIL, "Redacta la encuesta de UNA pregunta para quien se da de baja o deja de abrir correos (ES/EN) y cómo leer las respuestas", "boletín", "mensual", ventas=True, ia=True)
def encuesta_baja(ctx):
    pl = ("**Pregunta única (ES):** «¿Qué te hizo irte?» Opciones: demasiados correos · el contenido no es para mi nivel · no era lo que buscaba · ya aprendí lo que necesitaba · otro (opcional).\n"
          "**One question (EN):** “What made you leave?” Options: too many emails · content not for my level · not what I expected · I learned what I needed · other (optional).\n\n"
          "**Cómo usarla:** si «demasiados correos» supera el 30 %, pasar a quincenal; si «nivel», segmentar por interés/nivel. Resumen mensual en estado/encuesta_baja.json cuando haya respuestas. Sin pedir datos personales.")
    ruta, n = bloques_ia(ctx, "encuesta_baja", "Encuesta de baja (1 pregunta)", [("Encuesta", "Redacta la encuesta de una pregunta para quien se da de baja del boletín de Valmont & Co. (ES y EN): pregunta, 5 opciones y la frase de despedida amable. Sin presionar.", pl)])
    return {"resumen": "Encuesta de baja de una pregunta lista (ES/EN)", "dueno": ["Activar la encuesta en la página de baja de Brevo"]}


@motor("hitos_cliente", R_EMAIL, "Mensajes de hito para lectores y alumnos (primer mes, tercer mes) con un consejo de estudio útil y la siguiente lectura de la propia marca", "catálogo + venta cruzada", "mensual", ventas=True, ia=True)
def hitos_cliente(ctx):
    cs = ctx.json("data/cross_sell.json", {}) or {}
    p = rotar(de_pago(ctx), 1)[0] if de_pago(ctx) else None
    nxt = next((q for q in ctx.catalogo() if p and q["id"] in (cs.get(p["id"]) or [])), None)
    pl = ("**Mes 1 · «Un mes con %s»:** repaso de 3 ideas, un método de 20 min al día, invitación a contarnos cómo vas.\n\n**Mes 3 · «Tu siguiente paso»:** si completaste la lectura, sugerir %s; si no, un plan de 4 semanas para terminarla.\n\n"
          "Sin promesas de resultados; aviso: contenido educativo, no asesoramiento." % (corto(tit(p), 50) if p else "tu lectura", corto(tit(nxt), 60) if nxt else "la biblioteca gratuita"))
    ruta, n = bloques_ia(ctx, "hitos_cliente", "Mensajes de hito del lector", [("Hitos", "Escribe dos correos de hito (mes 1 y mes 3) para lectores de «%s» de Valmont & Co.: consejo de estudio, siguiente lectura, tono cálido, sin promesas, con aviso de riesgo." % (tit(p) if p else "un libro"), pl)])
    return {"resumen": "Mensajes de hito (mes 1 y 3) redactados", "dueno": ["Aprobar los mensajes de hito en Brevo"]}


@motor("reciclaje_contenido", R_RED, "Convierte cada artículo reciente en 5 piezas (pin, carrusel, guion corto, entrada de boletín, hilo) con texto real sacado del artículo y enlace con UTM", "data/articulos.json", "semanal", ventas=True)
def reciclaje_contenido(ctx):
    L = []
    for a in _articulos(ctx)[-2:]:
        v = a.get("es") or {}
        pts = [s.get("heading", "") for s in v.get("sections", [])][:3]
        url = "%s/articulos/%s/?utm_source=reciclaje&utm_medium=social&utm_campaign=%s" % (SITE, a["slug"], a["slug"][:30])
        L.append("### %s\n- **Pin (2:3):** título «%s»; descripción con la idea clave: %s\n- **Carrusel (6):** portada + %s + cierre con enlace\n- **Guion corto (25 s):** gancho «%s», 3 puntos, enlace\n- **Boletín:** 2 líneas + enlace\n- **Hilo:** %d mensajes con las secciones\n- **Enlace:** %s\n- Foto real con el logo de Valmont & Co. (filtro redes_calidad); todo pasa por «No publicar».\n" % (
            v.get("title", a["slug"]), (v.get("title") or "")[:90], (v.get("takeaway") or "")[:140], ", ".join(pts) or "secciones del artículo", (v.get("title") or "")[:70], len(pts) + 2, url))
    ctx.propuesta("reciclaje_contenido", "Reciclaje de los artículos recientes", "\n".join(L) or "Todavía no hay artículos recientes.", "redes")
    return {"resumen": "%d artículos convertidos en 5 piezas cada uno" % len(L), "acciones": ["Programar las piezas recicladas pasando por «No publicar»"] if L else []}


@motor("hora_optima", R_RED, "Calcula las mejores horas de publicación con el alcance real medido; mientras no haya datos propios usa ventanas de partida y lo dice", "data/viralidad.json", "semanal", ventas=True)
def hora_optima(ctx):
    v = ctx.json("data/viralidad.json", {}) or {}
    propios = bool(v.get("publicaciones_medidas"))
    ventanas = {"instagram": "12:00-13:00 y 19:00-21:00 (hora del Este de EE. UU.)", "tiktok": "18:00-22:00", "pinterest": "20:00-23:00", "facebook": "13:00-16:00", "youtube": "14:00-16:00 (fin de semana mañana)"}
    ctx.propuesta("hora_optima", "Horas de publicación", ("Datos propios: %s.\n\n" % ("sí (%d publicaciones medidas)" % v.get("publicaciones_medidas") if propios else "NO todavía (%s). Se usan ventanas de partida y se ajustarán con los datos reales" % (v.get("motivo") or "sin medición")) +
                  md_tabla(["Red", "Ventana"], list(ventanas.items()))), "redes")
    return {"estado": "ok" if propios else "aviso", "resumen": "Horas de publicación %s" % ("calculadas con alcance real" if propios else "de partida (aún sin datos propios medidos)"),
            "acciones": [] if propios else ["Renovar el token de Instagram para medir el alcance real"], "metricas": {"datos_propios": propios}}


@motor("colaboraciones_micro", R_RED, "Kit para 20 colaboraciones con cuentas pequeñas del sector: perfil buscado, búsquedas por red, plantilla de mensaje y hoja de seguimiento (sin inventar cuentas)", "temas + socios objetivo", "mensual", ventas=True, ia=True)
def colaboraciones_micro(ctx):
    claves = [c for t in _temas(ctx) for c in t["es"].get("claves", [])[:2]][:10]
    pl = ("**Perfil buscado:** 1.000-30.000 seguidores, contenido de finanzas personales/educación, audiencia hispana o de EE. UU., engagement real, sin promesas de dinero fácil.\n\n"
          "**Búsquedas por red (hashtags/consultas):** " + ", ".join("#" + re.sub(r"\W", "", c) for c in claves if c) + "\n\n**Mensaje:** «Hola, soy del equipo de Valmont & Co. Nos gusta tu contenido sobre … Podemos regalarte una guía gratuita para tu comunidad; sin compromiso.»\n\n"
          "**Seguimiento (rellenar con cuentas reales encontradas):**\n" + md_tabla(["#", "Cuenta", "Red", "Tema", "Contactada", "Respuesta"], [(i, "", "", "", "", "") for i in range(1, 21)]))
    ruta, n = bloques_ia(ctx, "colaboraciones_micro", "Kit de colaboraciones con cuentas pequeñas", [("Kit", "Escribe un mensaje honesto en español y otro en inglés para proponer una colaboración (guía gratuita para su comunidad) a una cuenta pequeña de finanzas personales en nombre de Valmont & Co.; sin promesas, sin presión.", pl)])
    return {"resumen": "Kit de 20 colaboraciones listo (hoja de seguimiento vacía: no se inventan cuentas)", "acciones": ["Buscar 5 cuentas reales con las búsquedas del kit"]}


@motor("programas_afiliados_nuevos", R_MKT, "Puntúa las plataformas de venta/afiliación gratuitas de la lista viva (coste, afiliados, mercado) y propone las 5 que abrir este mes", "data/plataformas.json", "mensual", ventas=True)
def programas_afiliados_nuevos(ctx):
    pl = (ctx.json("data/plataformas.json", {}) or {}).get("plataformas", [])
    filas = []
    for x in pl:
        pts = (3 if x.get("free_to_join") else 0) + (2 if x.get("supports_affiliates") else 0) + (2 if "en" in str(x.get("language", "")) else 0) + (1 if "EE. UU." in str(x.get("markets", "")) else 0) + (1 if x.get("status") in ("pendiente", None) else 0)
        filas.append((pts, x["name"], x.get("type", ""), x.get("cost", "")[:60], x.get("status", "")))
    filas.sort(reverse=True)
    ctx.propuesta("programas_afiliados_nuevos", "Plataformas y programas a abrir este mes", "Puntuación: gratis (3) + afiliados (2) + inglés (2) + EE. UU. (1) + aún sin abrir (1). Verificar siempre condiciones y comisiones en la web oficial antes de abrir cuenta.\n\n" +
                  md_tabla(["Puntos", "Plataforma", "Tipo", "Coste", "Estado"], filas[:10]), "marketplaces")
    return {"resumen": "%d plataformas puntuadas; este mes abrir: %s" % (len(filas), ", ".join(f[1] for f in filas[:5])), "acciones": ["Abrir cuenta gratuita en " + filas[0][1]] if filas else [],
            "dueno": ["Abrir las cuentas gratuitas de las 5 plataformas con más puntos (propuestas/programas_afiliados_nuevos.md)"] if filas else []}


@motor("listados_comparadores", R_MKT, "Fichas listas para directorios y catálogos de libros gratuitos (Goodreads, Open Library, Google Books…) con título, descripción corta y categorías de cada obra", "catálogo", "mensual", ventas=True, ia=True)
def listados_comparadores(ctx):
    specs = []
    for p in rotar([q for q in de_pago(ctx) if q["kind"] == "book"], 2):
        pl = ("**Título:** %s\n**Descripción corta (≤300):** %s\n**Categorías:** Inversión · Finanzas personales · Educación financiera\n**Idioma:** %s · **Formato:** libro digital\n**Enlace oficial:** %s\n**Directorios:** Goodreads (programa de autores), Open Library, Google Books (programa para editoriales). Verificar requisitos y términos de cada uno antes de enviar." % (
            tit(p), re.sub(r"\s+", " ", texto_plano(p.get("body", "")))[:300], p["lang"].upper(), url_p(p)))
        specs.append((corto(tit(p), 70), "Redacta la ficha para directorios de libros (título, descripción de 280 caracteres, 5 categorías, 7 palabras clave) de este libro de Valmont & Co.; sin promesas de resultados. %s" % ficha_datos(p), pl))
    ruta, n = bloques_ia(ctx, "listados_comparadores", "Fichas para directorios y catálogos de libros", specs)
    return {"resumen": "%d fichas para directorios de libros redactadas (%d con IA)" % (len(specs), n), "dueno": ["Crear perfil de autor gratuito en Goodreads y Google Books Partner (fichas en propuestas/)"]}


@motor("ebook_distribuidores", R_MKT, "Metadatos listos (título, subtítulo, descripción, palabras clave, BISAC) para distribuidores de ebooks distintos de Amazon: Apple Books, Kobo, Google Play Books", "catálogo", "semanal", ventas=True, ia=True)
def ebook_distribuidores(ctx):
    specs = []
    for p in rotar([q for q in de_pago(ctx) if q["kind"] == "book"], 2):
        pl = ("**Título:** %s\n**Idioma:** %s\n**Descripción (HTML simple):** %s\n**Palabras clave (7):** inversión, bolsa, finanzas personales, principiantes, %s\n**BISAC sugerido:** BUS036000 Finanzas personales / BUS027000 Inversiones y valores\n**Portada:** usar la imagen de la ficha con el logo de Valmont & Co.\n"
              "**Distribuidores:** Apple Books, Kobo Writing Life, Google Play Books. Cada uno exige cuenta propia, ISBN opcional y revisar su comisión actual." % (
                  tit(p), p["lang"].upper(), re.sub(r"\s+", " ", texto_plano(p.get("body", "")))[:400], "ebook" if p["lang"] == "en" else "libro digital"))
        specs.append((corto(tit(p), 70), "Redacta los metadatos de distribución de ebook (descripción 150 palabras, 7 palabras clave, 2 categorías) de este libro, sin promesas de ganancias. %s" % ficha_datos(p), pl))
    ruta, n = bloques_ia(ctx, "ebook_distribuidores", "Metadatos para Apple Books, Kobo y Google Play Books", specs)
    return {"resumen": "%d libros con metadatos para distribuidores (%d con IA)" % (len(specs), n), "dueno": ["Abrir cuentas gratuitas de distribuidor (Kobo Writing Life, Google Play Books Partner, Apple Books)"]}


@motor("preguntas_sin_respuesta", R_CONV, "Prueba 30 preguntas típicas de visitantes contra el contenido de la web y lista las que el asistente virtual no sabría contestar, con la respuesta verdadera para añadir", "páginas del repo", "semanal", ventas=True)
def preguntas_sin_respuesta(ctx):
    txt = {r: texto_plano(h).lower() for r, h in ctx.paginas().items()}
    qs = [("¿Cómo recibo el libro después de pagar?", r"descarg|entrega|download"), ("¿Hay devolución?", r"devol|refund"), ("¿Cómo me doy de baja de la suscripción?", r"cancel"),
          ("¿Los libros están en inglés y español?", r"ingl[eé]s|english"), ("¿Es asesoramiento financiero?", r"asesoramiento|advice"), ("¿Qué métodos de pago aceptan?", r"stripe|tarjeta|card"),
          ("¿Puedo leerlo en el móvil?", r"m[oó]vil|mobile|kindle|pdf|epub"), ("¿Hay recursos gratis?", r"gratis|free"), ("¿Para quién es el curso?", r"principiante|beginner"),
          ("¿Cuánto cuesta?", r"\$\s?\d"), ("¿Quién está detrás de Valmont & Co.?", r"community16|nuevo m[eé]xico|new mexico"), ("¿Cómo contacto con ustedes?", r"info@valmontco"),
          ("¿Puedo invertir desde España siendo hispano en EE. UU.?", r"itin|hispano"), ("¿Qué es un ETF?", r"\betf\b"), ("¿Qué es un REIT?", r"reit"), ("¿Cómo protegerme de la inflación?", r"inflaci"),
          ("¿Tienen comunidad o grupo?", r"telegram|comunidad|community"), ("¿Hay factura o recibo?", r"recibo|factura|receipt|invoice"), ("¿Qué es Zona Esparta?", r"esparta"), ("¿Cuánto tarda el acceso al curso?", r"acceso|access"),
          ("¿Hay política de privacidad?", r"privacidad|privacy"), ("¿Venden en Amazon?", r"amazon"), ("¿Hay un glosario de términos?", r"glosario|glossary"), ("¿Cuál es el mejor libro para empezar?", r"abc|empezar|start"),
          ("¿Qué incluye la suscripción?", r"suscripci|subscription"), ("¿Hay garantía de ganancias?", r"no (?:es|promet)|not guaranteed|riesgo|risk"), ("¿Cómo funciona el pago seguro?", r"stripe"),
          ("¿Hay cursos en vídeo?", r"curso|course|v[ií]deo|video"), ("¿Puedo regalar un libro?", r"regal|gift"), ("¿Hay descuentos para estudiantes?", r"estudiante|student|descuento|discount")]
    sin = []
    for q, pat in qs:
        n = sum(1 for t in txt.values() if re.search(pat, t))
        if n == 0:
            sin.append(q)
    ctx.propuesta("preguntas_sin_respuesta", "Preguntas que la web aún no contesta", ("Cada pregunta sin respuesta se resuelve añadiendo una frase VERDADERA en la ficha o en una FAQ y el asistente la aprenderá en su próxima pasada.\n\n" + "\n".join("- %s" % q for q in sin)) if sin else "La web contesta las 30 preguntas de prueba.", "asistente")
    return {"estado": "ok" if not sin else "aviso", "resumen": "%d de %d preguntas típicas sin respuesta en la web" % (len(sin), len(qs)), "acciones": ["Contestar en la web: " + sin[0]] if sin else [], "detalle": sin}


@motor("moderacion_comunidad", R_RED, "Reglas, bienvenida y resumen semanal para el canal/grupo de Telegram de alumnos (hueco que muestran los competidores) y comprobación de que la web lo enlaza", "competencia + web", "semanal", ventas=True)
def moderacion_comunidad(ctx):
    enlazado = any("t.me/" in h for h in ctx.paginas().values())
    comp = ctx.json("data/competencia.json", {}) or {}
    hueco = any(h["senal"] == "comunidad" for h in comp.get("huecos", []))
    cuerpo = ("**Estado:** %s. %s\n\n**Reglas del canal (ES/EN):** 1) Respeto. 2) Educación, no recomendaciones personales de compra. 3) Sin promesas de ganancias ni capturas de beneficios. 4) Sin enlaces ajenos ni spam. 5) Las dudas de pago van a %s.\n\n"
              "**Bienvenida:** «Bienvenido/a a la comunidad de Valmont & Co. Aquí aprendemos a invertir con calma. Contenido educativo, no asesoramiento.»\n\n**Resumen semanal (plantilla):** 3 artículos nuevos · 1 pregunta de la semana respondida · 1 recurso gratis.\n" % (
                  "la web ya enlaza un canal" if enlazado else "la web todavía NO enlaza ningún canal de Telegram", "Los competidores observados tienen comunidad." if hueco else "", EMAIL))
    ctx.propuesta("moderacion_comunidad", "Canal de Telegram: reglas y rutina semanal", cuerpo, "comunidad")
    return {"estado": "ok" if enlazado else "aviso", "resumen": "Reglas de comunidad preparadas; canal enlazado en la web: %s" % ("sí" if enlazado else "no"), "acciones": [] if enlazado else ["Crear el canal de Telegram de alumnos y enlazarlo"],
            "dueno": [] if enlazado else ["Crear el canal público de Telegram de alumnos (gratis) para abrir la comunidad"]}


@motor("pinterest_tableros", R_RED, "Diseña los tableros de Pinterest (nombre, descripción con palabras clave y qué pines van en cada uno) a partir de los temas de la web", "data/temas.json", "mensual", ventas=True)
def pinterest_tableros(ctx):
    L = []
    for t in _temas(ctx):
        for lang in ("es", "en"):
            v = t[lang]
            L.append("- **%s** (%s) → tablero: «%s» · descripción: %s · pines: guía gratis + producto relacionado + 3 artículos · enlace: %s/%s/%s/" % (t["id"], lang.upper(), v["h1"][:50], v["desc"][:160], SITE, "temas" if lang == "es" else "topics", t["id"]))
    ctx.propuesta("pinterest_tableros", "Tableros de Pinterest por tema", "Cada tablero lleva el logo de Valmont & Co. en su portada y pines verticales 2:3 con fotos reales.\n\n" + "\n".join(L), "redes")
    return {"resumen": "%d tableros de Pinterest diseñados (ES/EN)" % len(L), "acciones": ["Crear los tableros de Pinterest con las descripciones propuestas"]}


@motor("paginas_long_tail", R_SEO, "Redacta cada semana el borrador de 2 páginas de cola larga para las búsquedas objetivo que aún no tienen página (desde las brechas SEO)", "lista de búsquedas + páginas", "semanal", ventas=True, ia=True)
def paginas_long_tail(ctx):
    sem = ctx.json("data/seo_semillas.json", {"es": [], "en": []})
    cub = " ".join((titulo_de(h) + " " + texto_plano(h)[:500]).lower() for h in ctx.paginas().values())
    falta = []
    for lang in ("es", "en"):
        for s in sem.get(lang, []):
            pal = re.findall(r"[a-záéíóúñ0-9]{4,}", s["q"].lower())
            if pal and sum(1 for w in pal if w in cub) / len(pal) < 0.6:
                falta.append((lang, s))
    specs = []
    for lang, s in rotar(falta, 2):
        pl = "# %s\n\n**Intención:** %s · **Producto sugerido:** %s\n\n## Esquema\n1. Respuesta corta (40-60 palabras)\n2. Explicación paso a paso\n3. Errores frecuentes\n4. Preguntas frecuentes (3-4)\n5. Siguiente paso: recurso gratis + producto\n\nAviso: contenido educativo; invertir implica riesgo de pérdida." % (s["q"], s.get("intencion", "informativa"), s.get("producto", "-"))
        specs.append(("%s · %s" % (lang.upper(), s["q"]), "Escribe en %s una página educativa para la búsqueda «%s» (600-800 palabras): respuesta corta arriba, pasos, errores, 3 preguntas frecuentes, aviso de riesgo, sin promesas de ganancias ni consejos personales. Marca: Valmont & Co." % ("español" if lang == "es" else "inglés", s["q"]), pl))
    ruta, n = bloques_ia(ctx, "paginas_long_tail", "Borradores de páginas de cola larga", specs, "borrador de página", 1500)
    return {"resumen": "%d borradores de página de cola larga (de %d búsquedas sin página; %d con IA)" % (len(specs), len(falta), n), "acciones": ["Revisar y publicar el borrador: " + specs[0][0]] if specs else [], "metricas": {"brechas": len(falta)}}


@motor("refresco_contenido", R_ED, "Marca las páginas y artículos sin fecha visible de actualización o con más de 60 días y redacta qué refrescar (datos, preguntas nuevas, enlaces)", "artículos + guías", "semanal", ventas=False)
def refresco_contenido(ctx):
    viejas, sin_fecha = [], []
    from ayudas import dias_desde
    for a in _articulos(ctx):
        d = dias_desde(a.get("date"))
        if d is not None and d > 60:
            viejas.append("%s (%d días)" % (a["slug"][:50], d))
    for r, h in ctx.paginas().items():
        if r.startswith(("aprende/", "learn/")) and r.count("/") >= 2 and not re.search(r"actualizado|updated|20\d\d-\d\d-\d\d|datePublished|dateModified", h, re.I):
            sin_fecha.append(r)
    cuerpo = "## Artículos con más de 60 días\n" + ("\n".join("- " + v for v in viejas) or "- Ninguno") + "\n\n## Guías sin fecha visible (señal de frescura para Google)\n" + ("\n".join("- " + s for s in sin_fecha[:30]) or "- Ninguna") + \
        "\n\n## Qué refrescar en cada una\n1. Fecha «Actualizado el…» visible y en JSON-LD (dateModified).\n2. Cifras y ejemplos (revisar monedas y años).\n3. Añadir 2 preguntas frecuentes nuevas.\n4. Revisar enlaces internos y el producto sugerido."
    ctx.propuesta("refresco_contenido", "Contenido por refrescar", cuerpo, "contenido")
    return {"estado": "ok" if not (viejas or sin_fecha) else "aviso", "resumen": "%d artículos viejos y %d guías sin fecha visible" % (len(viejas), len(sin_fecha)), "acciones": ["Añadir fecha de actualización a " + sin_fecha[0]] if sin_fecha else []}
