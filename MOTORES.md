# MOTORES — Valmont & Co.

Equipo **Bóveda** (RIGEL (Ventas, Ecommerce y Monetización) y ALTAIR (Producto y Contenido)). Total: **86 motores reales** (26 existentes que ya funcionaban + 60 nuevos). Motores nuevos de ventas/captación: 35 de 60 (≥ la mitad). Todos trabajan solo dentro de este negocio.

Los motores nuevos corren juntos en UNA pasada diaria (`motores/ejecutar.py`, workflow `motores.yml`, menos de 4 minutos); los semanales y mensuales rotan solos por día. Los existentes mantienen sus propios workflows.

Reglas: nada de precios, pagos, Stripe, códigos de descuento, correos a clientes ni publicaciones públicas sin aprobación (quedan como PROPUESTA en `propuestas/` o pasan por el aviso de Telegram «🚫 No publicar»). Sin secretos ni datos personales en el repo.

| # | Motor | Rol | Qué hace | Datos | Frecuencia | Ventas | Estado |
|---|---|---|---|---|---|---|---|
| 1 | enlaces_pago_stripe | Jefe de Ventas Directas | Crea/actualiza los enlaces de pago de cada producto (scripts/academy.py) | Stripe (lectura/enlaces ya existentes) | cada hora (academia.yml) | sí | activo |
| 2 | ventas_nuevas | Jefe de Ventas Directas | Detecta ventas nuevas y avisa por Telegram | Stripe + Telegram | cada hora (academia.yml) | sí | activo |
| 3 | web_estatica | Ingeniería Web | Genera fichas /p/, catálogo, feed Pinterest/Bing/Meta, sitemap y catálogo fijo | data/products.json | cada hora (academia.yml) | sí | activo |
| 4 | vigilante_academia | Ingeniería Web | Vigila que fotos, enlaces de pago y fichas existan | repo | cada hora (academia.yml) |  | activo |
| 5 | video_diario | Responsable de Redes | Vídeo diario de la academia a TikTok/Instagram/Facebook (con aviso «No publicar») | catálogo + FFmpeg | diario 13:00 (redes.yml) | sí | activo |
| 6 | leccion_diaria | Responsable de Redes | Lección del día con logo a redes (aviso «No publicar») | artículos + catálogo | diario 20:00 (redes.yml) | sí | activo |
| 7 | estudio_imagen | Responsable de Redes | Piezas de campaña con logo desde la foto del producto (scripts/social_studio.py) | assets/img | con cada pieza |  | activo |
| 8 | video_de_marca | Responsable de Redes | Vídeo vertical de marca con FFmpeg y planos libres (scripts/brand_reel.py) | Pexels libre + catálogo | con cada vídeo |  | activo |
| 9 | meta_publicador | Responsable de Redes | Publicación diaria en Facebook/Instagram (scripts/meta_publisher.py) | Meta API | diario (si hay token) | sí | activo |
| 10 | articulo_diario | Editor jefe | Artículo educativo ES/EN del día con página propia y sitemap (web_diaria.py) | Gemini + lista de temas | diario (mantenimiento.yml) | sí | activo |
| 11 | destacado_diario | Jefe de Ventas Directas | Producto destacado del día en la portada (web_diaria.py) | catálogo | diario (mantenimiento.yml) | sí | activo |
| 12 | indexnow | Jefa de SEO | Avisa a Bing/Yandex de páginas nuevas (indexnow.py) | IndexNow | diario (mantenimiento.yml) | sí | activo |
| 13 | competencia | Analista de Conversión | Estudio diario de señales de venta de la competencia (competencia.py) | páginas públicas | diario (mantenimiento.yml) | sí | activo |
| 14 | mantenimiento_web | Ingeniería Web | Revisión diaria y aviso solo de lo que falla (mantenimiento.py) | repo + web | diario (mantenimiento.yml) |  | activo |
| 15 | plataformas_donde_vender | Responsable de Marketplaces | Lista viva de plataformas gratis para vender (plataformas.py) | data/plataformas.json | semanal (mantenimiento.yml) | sí | activo |
| 16 | reunion_semanal | Jefe de Ventas Directas | Comité semanal de IA sobre datos reales (reunion.py) | datos del repo | semanal (reunion-semanal.yml) | sí | activo |
| 17 | informe_telegram | Cumplimiento y Calidad | Informe diario por Telegram (informe_diario.py) | datos del día | diario (reunion-semanal.yml) |  | activo |
| 18 | subtitulos_cursos | Responsable de Producto | Subtítulos en inglés de los cursos con Whisper (subtitulos.py) | vídeos de los cursos | bajo demanda (subtitulos.yml) |  | bajo demanda |
| 19 | suscriptores | Responsable de Email y Embudos | Cuenta altas de suscriptores (suscriptores.py) | data/suscriptores_altas.json | diario (suscriptores.yml) | sí | en seco hasta que exista el almacén de altas |
| 20 | viralidad | Responsable de Redes | Mide qué publicaciones funcionan (viralidad.py) | Instagram Graph API | diario (viralidad.yml) | sí | activo si hay token |
| 21 | prediccion_semanal | Analista de Conversión | Tendencia semanal con datos reales (prediccion_semanal.py) | data/viralidad.json | semanal (prediccion-semanal.yml) |  | activo |
| 22 | asistente_telegram | Cumplimiento y Calidad | Asistente por Telegram que contesta con datos reales (telegram_valmont.py) | Telegram + repo | cada hora (asistente-telegram.yml) |  | activo |
| 23 | asistente_virtual_kb | Editor jefe | Base de conocimiento del asistente virtual de la web (asistente/motor.py) | HTML del repo | diario (asistente.yml) | sí | activo |
| 24 | director_yarvis | Ingeniería Web | Estado del negocio para YARVIS (yarvis/director.py) | repo + web | cada 3 h (director-yarvis.yml) |  | activo |
| 25 | guias_seo_eeuu | Jefa de SEO | Páginas /learn/ y /aprende/ con FAQ y datos estructurados (guias_seo.py) | data/guias_seo.json | con cada web (academia.yml) | sí | activo |
| 26 | paginas_legales | Cumplimiento y Calidad | Páginas /legal/ ES/EN visibles (legal_pages.py) | texto legal | con cada web (academia.yml) |  | activo |
| 27 | seo_brechas | Jefa de SEO | Compara las búsquedas objetivo de inversión (EN/ES, EE. UU.) con las páginas que ya tenemos y propone las que faltan | lista de búsquedas + páginas del repo | semanal | sí | ok |
| 28 | titulos_meta | Jefa de SEO | Audita títulos y descripciones: longitud, vacíos y duplicados en todas las páginas | HTML del repo | diaria |  | aviso |
| 29 | schema_json | Jefa de SEO | Valida que todo el JSON-LD (schema.org) de cada página sea JSON correcto y tenga los campos básicos | HTML del repo | diaria |  | ok |
| 30 | hreflang_pares | Jefa de SEO | Comprueba que cada página con hreflang tenga su par recíproco ES/EN y que apunte a una página que existe | HTML del repo | diaria |  | ok |
| 31 | sitemap_cobertura | Jefa de SEO | Compara las páginas del repo con sitemap.xml (faltan, sobran, fechas) y valida robots.txt | sitemap.xml + HTML | diaria |  | ok |
| 32 | enlaces_rotos | Ingeniería Web | Revisa todos los enlaces internos de todas las páginas y lista los que no llevan a ningún archivo | HTML del repo | diaria |  | ok |
| 33 | alt_imagenes | Jefa de SEO | Pone texto alternativo (alt) a las imágenes sin él en artículos y guías (accesibilidad + SEO de imágenes) | HTML de artículos/guías | diaria |  | ok |
| 34 | peso_paginas | Ingeniería Web | Mide el peso de cada página y de las imágenes (PNG sin WebP, archivos enormes) para mantener la web rápida | archivos del repo | diaria |  | aviso |
| 35 | encabezados | Jefa de SEO | Revisa que cada página tenga un único H1 y que los niveles H2/H3 sigan un orden lógico | HTML del repo | diaria |  | aviso |
| 36 | accesibilidad | Ingeniería Web | Comprueba lo básico de accesibilidad: idioma, viewport, texto de enlaces, contraste declarado y etiquetas de formulario | HTML del repo | diaria |  | ok |
| 37 | contenido_delgado | Editor jefe | Detecta páginas con muy poco texto (riesgo de contenido pobre para Google) y propone ampliarlas | HTML del repo | diaria |  | aviso |
| 38 | legibilidad | Editor jefe | Calcula la legibilidad (longitud de frases y palabras largas) de los artículos y avisa de los más densos | artículos | diaria |  | ok |
| 39 | hubs_tematicos | Jefa de SEO | Crea páginas-hub /temas/ (ES) y /topics/ (EN) que reúnen artículos, guías y productos de cada tema, con FAQ y datos estructurados | catálogo + artículos + guías | diaria | sí | ok |
| 40 | enlaces_internos | Jefa de SEO | Calcula para cada producto y artículo los 3 enlaces internos más relacionados (por tema) y los guarda para las fichas | catálogo + artículos | diaria | sí | ok |
| 41 | faq_productos | Responsable de Producto | Genera preguntas frecuentes verdaderas para cada ficha (formato, entrega, devoluciones, para quién es) con datos estructurados FAQPage | catálogo + política de devoluciones | diaria | sí | ok |
| 42 | glosario_bolsa | Jefa de SEO | Publica el glosario de bolsa ES/EN (/glosario/ y /glossary/) con definiciones educativas y enlaces a artículos y libros | data/glosario.json | diaria | sí | ok |
| 43 | claims_cumplimiento | Cumplimiento y Calidad | Rastrea todas las páginas y datos en busca de promesas de ganancias, garantías o «sin riesgo» (inversión: tolerancia cero) | HTML + JSON del repo | diaria |  | aviso |
| 44 | disclaimers | Cumplimiento y Calidad | Comprueba que cada página con contenido de inversión lleve el aviso «no es asesoramiento financiero / riesgo de pérdida» | HTML del repo | diaria |  | ok |
| 45 | secretos_pii | Cumplimiento y Calidad | Busca claves, tokens y correos personales en un repositorio público (se avisa sin mostrar el valor) | todo el repo | diaria |  | ok |
| 46 | email_marca | Cumplimiento y Calidad | Verifica que el contacto visible sea solo el correo de la marca y que no aparezca el gmail personal en páginas públicas | HTML + config | diaria |  | ok |
| 47 | catalogo_salud | Responsable de Producto | Audita cada ficha: título, texto, imágenes, precio, enlace de compra/descarga y idioma | data/catalog.json | diaria |  | ok |
| 48 | pares_idioma | Responsable de Producto | Comprueba que cada obra tenga su edición en español y en inglés enlazada y con el mismo contenido | catálogo + data/textos.json | diaria |  | ok |
| 49 | precios_coherencia | Responsable de Producto | Compara precios entre ediciones ES/EN y por tipo; SOLO propone, nunca cambia ningún precio | catálogo | diaria | sí | ok |
| 50 | redes_calidad | Responsable de Redes | Aplica el filtro de calidad de redes (fotos reales con logo, sin renders planos ni recortes feos) a las piezas listas para publicar | data/redes_calidad.json + piezas | diaria | sí | ok |
| 51 | uptime_urls | Ingeniería Web | Comprueba que la portada, las fichas, los hubs y la Zona Esparta respondan 200 desde internet | valmontco.com | diaria |  | aviso |
| 52 | actions_salud | Ingeniería Web | Lee las últimas ejecuciones de GitHub Actions de este repo y avisa de las que fallaron en las últimas 24 h | GitHub API | diaria |  | aviso |
| 53 | cambios_catalogo | Responsable de Producto | Guarda una huella del catálogo cada día y avisa si cambian precios, títulos o enlaces de pago (detecta cambios inesperados) | data/catalog.json | diaria |  | ok |
| 54 | articulos_frescura | Editor jefe | Mide cuántos días hace del último artículo y qué artículos llevan más de 90 días sin actualizar (candidatos a refrescar) | data/articulos.json | diaria |  | ok |
| 55 | articulos_pares | Editor jefe | Verifica que cada artículo tenga su versión en inglés publicada (página /en/) y enlazada con hreflang | artículos | diaria |  | ok |
| 56 | stripe_enlaces | Responsable de Producto | Revisa (solo lectura del catálogo) que cada producto de pago apunte a un enlace de pago de Stripe con formato válido; no toca Stripe | catálogo | diaria | sí | ok |
| 57 | cobertura_legal | Cumplimiento y Calidad | Comprueba que /legal/ ES y EN existan y estén enlazadas en el pie de las páginas generadas | HTML del repo | diaria |  | ok |
| 58 | embudo_gratis_pago | Jefe de Ventas Directas | Mapa del embudo gratis → pago: qué recurso gratis lleva a qué libro/curso y dónde hay huecos por idioma | catálogo | semanal | sí | ok |
| 59 | lead_magnets | Responsable de Email y Embudos | Propone imanes de suscriptores (checklists, plantillas) a partir de capítulos de los libros, para captar el email a cambio de valor | catálogo | semanal (IA) | sí | ok |
| 60 | email_bienvenida | Responsable de Email y Embudos | Redacta la secuencia de bienvenida de 5 correos (ES y EN) para Brevo: valor primero, venta suave al final | catálogo + guías | mensual (IA) | sí | ok |
| 61 | email_recuperacion | Responsable de Email y Embudos | Redacta los correos de recuperación: carrito abandonado, «¿te quedaste con dudas?» y reactivación de suscriptores dormidos | catálogo + política de devoluciones | mensual (IA) | sí | ok |
| 62 | newsletter_semanal | Responsable de Email y Embudos | Prepara el boletín semanal con el artículo de la semana, la lección y un producto relacionado, listo para pegar en Brevo | artículos + catálogo | semanal (IA) | sí | ok |
| 63 | bundles_precios | Jefe de Ventas Directas | Propone paquetes (libro + guía + curso) y rangos de precio con el cálculo del descuento; SOLO propuesta, nunca toca precios ni Stripe | catálogo | mensual | sí | ok |
| 64 | cross_sell | Jefe de Ventas Directas | Define qué producto recomendar después de cada compra o descarga (venta cruzada) por tema e idioma | catálogo + temas | semanal | sí | ok |
| 65 | cro_paginas | Analista de Conversión | Puntúa cada ficha de producto como un comprador (precio, botón, imagen, confianza, FAQ, aviso) y ordena las que más conversión pierden | páginas /p/ | diaria |  | ok |
| 66 | cta_variantes | Analista de Conversión | Propone variantes de texto para el botón y el titular de cada ficha (pruebas A/B sencillas), siempre honestas | catálogo | semanal (IA) | sí | ok |
| 67 | merchant_listo | Jefe de Ventas Directas | Comprueba que el feed de producto cumple lo que pide Google Merchant (fichas gratis): imagen, precio, disponibilidad, categoría, páginas de políticas | feeds/catalogo.xml | diaria | sí | ok |
| 68 | afiliados_socios | Jefe de Ventas Directas | Lista de socios y afiliados objetivo (blogs de finanzas, newsletters, YouTubers educativos) con plantilla de contacto honesta | plataformas + catálogo | mensual (IA) | sí | ok |
| 69 | prensa_pitches | Jefe de Ventas Directas | Prepara ángulos de prensa y respuestas a periodistas (tipo Qwoted/Featured) sobre educación financiera, con datos verificables propios | artículos + catálogo | mensual (IA) | sí | ok |
| 70 | amazon_kdp | Responsable de Marketplaces | Borradores de ficha para Amazon KDP (título, subtítulo, descripción, 7 palabras clave, categorías) por libro, con el logo/portada de la marca | catálogo | semanal (IA) | sí | ok |
| 71 | marketplaces_borradores | Responsable de Marketplaces | Fichas para Hotmart, Gumroad, Payhip, Udemy y Skillshare adaptadas a cada plataforma (cursos y libros), con reglas propias de cada una | catálogo + data/plataformas.json | semanal (IA) | sí | ok |
| 72 | calendario_estacional | Jefe de Ventas Directas | Calendario de campañas por fechas reales (declaración de impuestos, Roth IRA, inicio de año, vuelta al cole, Black Friday) con el contenido y el producto de cada una | calendario fiscal EE. UU. + catálogo | mensual | sí | ok |
| 73 | hispanos_eeuu | Jefa de SEO | Investiga y propone páginas para el público hispano de EE. UU. (ITIN, cuentas, remesas a inversión) con intención de búsqueda y enlace a producto | lista de búsquedas + páginas existentes | mensual | sí | ok |
| 74 | competencia_posicion | Analista de Conversión | Convierte el estudio de competencia en acciones: qué señales de venta tienen ellos y nosotros no (garantía, FAQ, comunidad, boletín…) | data/competencia.json + web propia | semanal | sí | ok |
| 75 | resenas_reales | Jefe de Ventas Directas | Gestiona solo opiniones REALES: valida las que existan en data/opiniones.json (con permiso) y redacta la petición honesta de reseña a compradores | data/opiniones.json | semanal | sí | ok |
| 76 | pinterest_pines | Responsable de Redes | Calendario de 7 pines (título, descripción con palabras clave, tablero) con el producto y el logo; formato 2:3 | catálogo + feed | semanal (IA) | sí | ok |
| 77 | tiktok_ganchos | Responsable de Redes | Guiones de 20-30 s para TikTok/Reels con gancho, 3 puntos y cierre, por idioma; rotan sin repetirse | catálogo + banco de ganchos | semanal (IA) | sí | ok |
| 78 | instagram_carruseles | Responsable de Redes | Carruseles de 6-8 diapositivas (texto por diapositiva + pie con aviso) a partir de artículos y capítulos | artículos + catálogo | semanal (IA) | sí | ok |
| 79 | youtube_guiones | Responsable de Redes | Guiones de YouTube (vídeo largo + 3 Shorts) de los temas con más búsquedas, con capítulos y descripción optimizada | temas + brechas SEO | mensual (IA) | sí | ok |
| 80 | linkedin_hilos | Responsable de Redes | Hilos para LinkedIn y X sobre educación financiera (sin consejos personales), con enlace al hub temático correspondiente | temas + artículos | semanal (IA) | sí | ok |
| 81 | reddit_quora | Jefe de Ventas Directas | Borradores de respuestas útiles y transparentes para Reddit/Quora/foros (declara que somos Valmont, aporta valor antes de enlazar, cero spam) | temas + FAQ | semanal (IA) | sí | ok |
| 82 | esparta_web | Editor de Zona Esparta | Construye la Zona Esparta (hub, 6 artículos gratis, reto de 7 días, esquemas de cursos y guías, opiniones reales) en español e inglés | data/esparta.json + catálogo | diaria | sí | ok |
| 83 | esparta_calidad | Editor de Zona Esparta | Controla la Zona Esparta: sin promesas de ingresos, aviso en cada página, pares ES/EN completos, texto suficiente y sin precios publicados | páginas /esparta/ | diaria |  | ok |
| 84 | esparta_opiniones | Editor de Zona Esparta | Valida opiniones de lectores (solo reales, con permiso, origen y fecha; sin cifras de dinero) y prepara la petición honesta; ninguna se inventa | data/esparta_opiniones.json | semanal | sí | ok |
| 85 | esparta_calendario | Editor de Zona Esparta | Calendario semanal de publicaciones de Zona Esparta (Instagram, TikTok, Pinterest) sacado de los artículos reales, con foto real y logo | data/esparta.json | semanal (IA) | sí | ok |
| 86 | esparta_cursos | Editor de Zona Esparta | Prepara fichas de venta (Hotmart/Gumroad/Udemy) y una PROPUESTA de precios para los cursos y guías de Zona Esparta; nada se publica ni se crea en Stripe | data/esparta.json | mensual (IA) | sí | ok |
