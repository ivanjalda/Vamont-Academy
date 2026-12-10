# -*- coding: utf-8 -*-
"""Perfil del negocio: Valmont & Co. (valmontco.com). Equipo Bóveda. Solo este negocio."""
MARCA = "Valmont & Co."
EQUIPO = "Bóveda"
EQUIPO_FIRMA = "Equipo Bóveda · Valmont & Co."
JEFE_EQUIPO = "Jefatura de Bóveda"
DIRECCION_TXT = "RIGEL (Ventas, Ecommerce y Monetización) y ALTAIR (Producto y Contenido)"
SITE = "https://valmontco.com"
EMAIL = "info@valmontco.com"

MODULOS = ["m_seo", "m_calidad", "m_ventas", "m_social", "m_esparta", "m_conversion", "m_captacion", "m_live", "m_confianza"]

REGLAS_IA = ("Eres parte del equipo de Valmont & Co., academia de libros, guías y cursos de inversión en bolsa. "
             "Contenido solo educativo. PROHIBIDO: prometer o insinuar ganancias, rentabilidades, ingresos o resultados; garantías; "
             "'sin riesgo'; consejos personalizados; predicciones de precios; testimonios inventados; cifras inventadas. "
             "Usa solo los datos que se te dan. Tono profesional, claro y positivo. Menciona que invertir implica riesgo cuando proceda.")

ROLES = {
    "Jefa de SEO": {"persona": "Lleva Google y Bing como si fueran clientes: cada página debe responder una pregunta real de un inversor principiante en EE. UU.",
                    "obsesion": "Que cada búsqueda útil tenga una página nuestra rápida, bilingüe y bien enlazada.", "kpis": "páginas indexadas, brechas de palabras clave cerradas, errores técnicos = 0"},
    "Editor jefe": {"persona": "Cuida que todo lo que se publica enseñe de verdad y no prometa nada que no pueda cumplirse.",
                    "obsesion": "Claridad, frescura y pares ES/EN siempre completos.", "kpis": "artículos al día, contenido delgado = 0, legibilidad"},
    "Responsable de Producto": {"persona": "Conoce cada libro, guía y curso: qué resuelve, para quién es y qué le falta.",
                    "obsesion": "Catálogo sano: fichas completas, imágenes, enlaces de compra y ediciones en los dos idiomas.", "kpis": "fichas completas, enlaces de pago activos, cobertura ES/EN"},
    "Jefe de Ventas Directas": {"persona": "Convierte visitas en alumnos: embudos, ofertas de entrada y propuestas de paquetes (sin tocar precios por su cuenta).",
                    "obsesion": "El camino gratis → pago sin fricción y sin presión.", "kpis": "visitas a ficha, clics de compra, tasa gratis→pago"},
    "Responsable de Email y Embudos": {"persona": "Escribe las secuencias de bienvenida, recuperación y boletín que Brevo enviará cuando el dueño las apruebe.",
                    "obsesion": "Cada correo aporta valor antes de vender.", "kpis": "suscriptores, aperturas, clics, bajas"},
    "Responsable de Marketplaces": {"persona": "Prepara las fichas para Amazon KDP, Hotmart, Gumroad, Udemy y similares, cada una adaptada a su plataforma.",
                    "obsesion": "Estar donde el comprador ya busca, con la marca y el logo siempre visibles.", "kpis": "fichas listas, plataformas activas"},
    "Responsable de Redes": {"persona": "Calendarios y ganchos para Pinterest, TikTok, Instagram, YouTube y LinkedIn; todo pasa por la aprobación «No publicar».",
                    "obsesion": "Fotos reales con el logo; nada de renders planos ni recortes feos.", "kpis": "piezas aprobadas, guardados, clics"},
    "Analista de Conversión": {"persona": "Mide cada ficha como un comprador impaciente y propone pruebas de textos y botones.",
                    "obsesion": "Cada ficha con precio, botón, confianza y respuestas a las dudas.", "kpis": "puntuación de conversión por ficha, pruebas lanzadas"},
    "Cumplimiento y Calidad": {"persona": "Guardián de las reglas: sin promesas de dinero, avisos legales visibles, sin secretos ni datos personales en un repo público.",
                    "obsesion": "Cero promesas de ganancias y cero datos que no deban estar a la vista.", "kpis": "incumplimientos = 0, avisos presentes"},
    "Ingeniería Web": {"persona": "Mantiene la web rápida, accesible y sin enlaces rotos, a coste cero.",
                    "obsesion": "Que todo cargue rápido y nada devuelva error.", "kpis": "enlaces rotos = 0, peso de página, ejecuciones en verde"},
    "Editor de Zona Esparta": {"persona": "Responsable de la sección Zona Esparta: disciplina, rutinas y carácter, con contenido gratis útil y cursos en preparación.",
                    "obsesion": "Contenido real y ético: sin promesas de ingresos, sin testimonios inventados.", "kpis": "lecturas de la sección, paso a los libros de disciplina financiera"},
}
ROLES_INTRO = "Roles del equipo Bóveda. Reportan a ALTAIR (contenido y producto) y a RIGEL (ventas) mediante INFORME_AL_DIRECTOR.md."
ROL_DE = {}  # se rellena en ejecutar (id de motor → rol)

NECESITA_DUENO = [
    "Aprobar (o descartar) las propuestas de precios, paquetes y correos en `propuestas/` antes de cualquier uso; nada de eso se aplica solo.",
    "Zona Esparta: si hay clientes reales que quieran dar su opinión, enviarla a info@valmontco.com con permiso por escrito; solo entonces se publica.",
    "Cuentas gratuitas por abrir cuando quiera vender allí: Amazon KDP, Hotmart, Gumroad, Udemy (las fichas ya están en `propuestas/`).",
]

PERFIL = {"SITE": SITE, "EQUIPO_FIRMA": EQUIPO_FIRMA, "ROL_DE": ROL_DE, "REGLAS_IA": REGLAS_IA, "MARCA": MARCA, "EMAIL": EMAIL}

R_SEO, R_ED, R_PROD, R_VENTAS, R_EMAIL, R_MKT, R_RED, R_CONV, R_CUMP, R_ING, R_ESP = (
    "Jefa de SEO", "Editor jefe", "Responsable de Producto", "Jefe de Ventas Directas", "Responsable de Email y Embudos",
    "Responsable de Marketplaces", "Responsable de Redes", "Analista de Conversión", "Cumplimiento y Calidad", "Ingeniería Web", "Editor de Zona Esparta")

# Motores que ya existían y funcionan (se cuentan dentro de los 80). Cada uno sigue en su workflow.
def _l(id, rol, desc, fuente, freq, estado="activo", ventas=False):
    return {"id": id, "rol": rol, "desc": desc, "fuente": fuente, "freq": freq, "estado": estado, "ventas": ventas}


LEGACY = [
    _l("enlaces_pago_stripe", R_VENTAS, "Crea/actualiza los enlaces de pago de cada producto (scripts/academy.py)", "Stripe (lectura/enlaces ya existentes)", "cada hora (academia.yml)", ventas=True),
    _l("ventas_nuevas", R_VENTAS, "Detecta ventas nuevas y avisa por Telegram", "Stripe + Telegram", "cada hora (academia.yml)", ventas=True),
    _l("web_estatica", R_ING, "Genera fichas /p/, catálogo, feed Pinterest/Bing/Meta, sitemap y catálogo fijo", "data/products.json", "cada hora (academia.yml)", ventas=True),
    _l("vigilante_academia", R_ING, "Vigila que fotos, enlaces de pago y fichas existan", "repo", "cada hora (academia.yml)"),
    _l("video_diario", R_RED, "Vídeo diario de la academia a TikTok/Instagram/Facebook (con aviso «No publicar»)", "catálogo + FFmpeg", "diario 13:00 (redes.yml)", ventas=True),
    _l("leccion_diaria", R_RED, "Lección del día con logo a redes (aviso «No publicar»)", "artículos + catálogo", "diario 20:00 (redes.yml)", ventas=True),
    _l("estudio_imagen", R_RED, "Piezas de campaña con logo desde la foto del producto (scripts/social_studio.py)", "assets/img", "con cada pieza"),
    _l("video_de_marca", R_RED, "Vídeo vertical de marca con FFmpeg y planos libres (scripts/brand_reel.py)", "Pexels libre + catálogo", "con cada vídeo"),
    _l("meta_publicador", R_RED, "Publicación diaria en Facebook/Instagram (scripts/meta_publisher.py)", "Meta API", "diario (si hay token)", ventas=True),
    _l("articulo_diario", R_ED, "Artículo educativo ES/EN del día con página propia y sitemap (web_diaria.py)", "Gemini + lista de temas", "diario (mantenimiento.yml)", ventas=True),
    _l("destacado_diario", R_VENTAS, "Producto destacado del día en la portada (web_diaria.py)", "catálogo", "diario (mantenimiento.yml)", ventas=True),
    _l("indexnow", R_SEO, "Avisa a Bing/Yandex de páginas nuevas (indexnow.py)", "IndexNow", "diario (mantenimiento.yml)", ventas=True),
    _l("competencia", R_CONV, "Estudio diario de señales de venta de la competencia (competencia.py)", "páginas públicas", "diario (mantenimiento.yml)", ventas=True),
    _l("mantenimiento_web", R_ING, "Revisión diaria y aviso solo de lo que falla (mantenimiento.py)", "repo + web", "diario (mantenimiento.yml)"),
    _l("plataformas_donde_vender", R_MKT, "Lista viva de plataformas gratis para vender (plataformas.py)", "data/plataformas.json", "semanal (mantenimiento.yml)", ventas=True),
    _l("reunion_semanal", R_VENTAS, "Comité semanal de IA sobre datos reales (reunion.py)", "datos del repo", "semanal (reunion-semanal.yml)", ventas=True),
    _l("informe_telegram", R_CUMP, "Informe diario por Telegram (informe_diario.py)", "datos del día", "diario (reunion-semanal.yml)"),
    _l("subtitulos_cursos", R_PROD, "Subtítulos en inglés de los cursos con Whisper (subtitulos.py)", "vídeos de los cursos", "bajo demanda (subtitulos.yml)", "bajo demanda"),
    _l("suscriptores", R_EMAIL, "Cuenta altas de suscriptores (suscriptores.py)", "data/suscriptores_altas.json", "diario (suscriptores.yml)", "en seco hasta que exista el almacén de altas", ventas=True),
    _l("viralidad", R_RED, "Mide qué publicaciones funcionan (viralidad.py)", "Instagram Graph API", "diario (viralidad.yml)", "activo si hay token", ventas=True),
    _l("prediccion_semanal", R_CONV, "Tendencia semanal con datos reales (prediccion_semanal.py)", "data/viralidad.json", "semanal (prediccion-semanal.yml)"),
    _l("asistente_telegram", R_CUMP, "Asistente por Telegram que contesta con datos reales (telegram_valmont.py)", "Telegram + repo", "cada hora (asistente-telegram.yml)"),
    _l("asistente_virtual_kb", R_ED, "Base de conocimiento del asistente virtual de la web (asistente/motor.py)", "HTML del repo", "diario (asistente.yml)", ventas=True),
    _l("director_yarvis", R_ING, "Estado del negocio para YARVIS (yarvis/director.py)", "repo + web", "cada 3 h (director-yarvis.yml)"),
    _l("guias_seo_eeuu", R_SEO, "Páginas /learn/ y /aprende/ con FAQ y datos estructurados (guias_seo.py)", "data/guias_seo.json", "con cada web (academia.yml)", ventas=True),
    _l("paginas_legales", R_CUMP, "Páginas /legal/ ES/EN visibles (legal_pages.py)", "texto legal", "con cada web (academia.yml)"),
]
