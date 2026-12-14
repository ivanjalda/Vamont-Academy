# Evolución del equipo de motores · 2026-12-14

> PROPUESTA (no se aplica sola, no se borra ningún motor). — Equipo Bóveda · Valmont & Co.

Basado en `estado/aprendizaje.json` (puntuación de utilidad en las últimas 30 ejecuciones).

## Sustituciones y reformas (10 % peor de cada grupo)
- **alt_imagenes** (motor, 71/100, área: Datos y producto). Aportar más: hoy repite casi lo mismo cada día. Pasarlo a semanal, o cambiar su salida para que genere acciones o piezas listas.
  - Sustituto posible `fuente_alternativa`: Añadir una segunda fuente de datos gratuita para contrastar la principal y avisar de discrepancias
  - Sustituto posible `cuadro_de_mando_datos`: Panel único con frescura, cobertura y errores de cada conjunto de datos
- **cambios_catalogo** (motor, 71/100, área: Datos y producto). Aportar más: hoy repite casi lo mismo cada día. Pasarlo a semanal, o cambiar su salida para que genere acciones o piezas listas.
  - Sustituto posible `fuente_alternativa`: Añadir una segunda fuente de datos gratuita para contrastar la principal y avisar de discrepancias
  - Sustituto posible `cuadro_de_mando_datos`: Panel único con frescura, cobertura y errores de cada conjunto de datos
- **catalogo_salud** (motor, 71/100, área: Fiabilidad y coste). Aportar más: hoy repite casi lo mismo cada día. Pasarlo a semanal, o cambiar su salida para que genere acciones o piezas listas.
- **cobertura_legal** (motor, 71/100, área: Calidad y cumplimiento). Aportar más: hoy repite casi lo mismo cada día. Pasarlo a semanal, o cambiar su salida para que genere acciones o piezas listas.
  - Sustituto posible `revision_claims_ia`: Segunda revisión de cada texto generado por IA contra una lista de frases prohibidas antes de publicarlo
  - Sustituto posible `auditoria_enlaces_afiliados`: Comprobar que cada enlace de afiliación lleve su aviso visible
- **mantenimiento.yml** (workflow, 65/100, área: Fiabilidad y coste). Aportar más: hoy repite casi lo mismo cada día. Pasarlo a semanal, o cambiar su salida para que genere acciones o piezas listas.
- **asistente-telegram.yml** (workflow, 67/100, área: Comunidad y soporte). Arreglar primero la fiabilidad: revisar el último error, añadir reintentos y degradar con elegancia si falla la fuente.
  - Sustituto posible `preguntas_sin_respuesta`: Detectar las preguntas que el asistente no supo contestar y escribir la respuesta para su base de conocimiento
  - Sustituto posible `moderacion_comunidad`: Reglas y resumen semanal de moderación para el canal de Telegram

## Motores nuevos propuestos hoy para los huecos
- Todas las áreas tienen al menos 3 motores.

## Propuestas anteriores que siguen pendientes de aprobar
- `prueba_titulares` (2026-12-09): Probar dos titulares por página clave y quedarse con el que más clics lleva al botón principal
- `objeciones_faq` (2026-12-09): Convertir las dudas más repetidas del asistente en preguntas frecuentes visibles junto al botón de compra
- `cursos_sin_inscripcion` (2026-12-09): Detectar cursos con visitas y sin inscripciones para proponer mejoras de la ficha
- `ofertas_de_entrada` (2026-12-09): Diseñar una oferta de entrada gratuita que lleve al plan de pago (solo propuesta, sin tocar precios)
- `presupuesto_minutos` (2026-12-11): Medir los minutos de Actions por workflow y proponer qué agrupar o espaciar
- `pruebas_de_humo` (2026-12-11): Prueba de humo semanal de las páginas clave en móvil

— Equipo Bóveda · Valmont & Co.
