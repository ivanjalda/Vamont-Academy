# -*- coding: utf-8 -*-
"""Cumplimiento, calidad de datos y salud técnica de Valmont & Co."""
import hashlib
import json
import os
import re
from collections import Counter

from base import HOY, PII_RE, claims_ok, motor, texto_plano
from perfil import EMAIL, R_CUMP, R_ED, R_ING, R_PROD, R_RED, SITE


@motor("claims_cumplimiento", R_CUMP, "Rastrea todas las páginas y datos en busca de promesas de ganancias, garantías o «sin riesgo» (inversión: tolerancia cero)", "HTML + JSON del repo")
def claims_cumplimiento(ctx):
    malos = []
    for rel, h in ctx.paginas().items():
        ok, lista = claims_ok(texto_plano(h))
        if not ok:
            malos.append((rel, lista[:4]))
    for rel in ("data/catalog.json", "data/textos.json", "data/articulos.json", "data/guias_seo.json"):
        ok, lista = claims_ok(ctx.leer(rel))
        if not ok:
            malos.append((rel, lista[:4]))
    return {"estado": "ok" if not malos else "aviso", "resumen": "%d archivos revisados · %d con frases que parecen promesa de ganancias" % (len(ctx.paginas()) + 4, len(malos)),
            "acciones": ["Reescribir sin promesas: %s → %s" % (malos[0][0], malos[0][1])] if malos else [], "detalle": malos[:20],
            "dueno": ["Revisar y retirar frases con promesas de rentabilidad en: " + ", ".join(m[0] for m in malos[:3])] if malos else []}


@motor("disclaimers", R_CUMP, "Comprueba que cada página con contenido de inversión lleve el aviso «no es asesoramiento financiero / riesgo de pérdida»", "HTML del repo")
def disclaimers(ctx):
    falta = []
    pat = re.compile(r"asesoramiento|financial advice|riesgo de p[ée]rdida|risk of loss", re.I)
    for rel, h in ctx.paginas().items():
        if rel.startswith(("legal", "cart", "asistente", "googleca")) or rel == "index.html":
            continue
        if rel.startswith(("p/", "articulos/", "aprende/", "learn/", "temas/", "topics/", "esparta/", "glosario/", "glossary/")) and not pat.search(h):
            falta.append(rel)
    return {"estado": "ok" if not falta else "aviso", "resumen": "%d páginas de contenido sin aviso legal de inversión" % len(falta),
            "acciones": ["Añadir el aviso a " + ", ".join(falta[:3])] if falta else [], "detalle": falta[:30]}


@motor("secretos_pii", R_CUMP, "Busca claves, tokens y correos personales en un repositorio público (se avisa sin mostrar el valor)", "todo el repo")
def secretos_pii(ctx):
    hallazgos = []
    for dp, dn, fn in os.walk(ctx.root):
        dn[:] = [d for d in dn if d not in (".git", "node_modules", "__pycache__")]
        for f in fn:
            if f.endswith((".png", ".jpg", ".jpeg", ".webp", ".mp4", ".woff", ".woff2", ".ico", ".pdf", ".gif")):
                continue
            p = os.path.join(dp, f)
            try:
                if os.path.getsize(p) > 2_000_000:
                    continue
                t = open(p, encoding="utf-8", errors="ignore").read()
            except OSError:
                continue
            m = PII_RE.search(t)
            if m:
                tipo = "correo personal" if "@" in m.group(0) else "posible clave"
                hallazgos.append((os.path.relpath(p, ctx.root), tipo))
    hallazgos = [h for h in hallazgos if not h[0].startswith(("motores/", "estado/", "propuestas/"))]
    return {"estado": "ok" if not hallazgos else "aviso", "resumen": "%d archivos con posibles secretos o correos personales (valores NO mostrados)" % len(hallazgos),
            "acciones": ["Revisar %s (%s)" % hallazgos[0]] if hallazgos else [], "detalle": hallazgos[:20],
            "dueno": ["Hay un correo personal o una clave visible en el repo público: %s" % hallazgos[0][0]] if hallazgos else []}


@motor("email_marca", R_CUMP, "Verifica que el contacto visible sea solo el correo de la marca y que no aparezca el gmail personal en páginas públicas", "HTML + config")
def email_marca(ctx):
    visibles = Counter()
    gmail = []
    for rel, h in ctx.paginas().items():
        for e in re.findall(r"[\w.+-]+@[\w-]+\.[\w.]+", h):
            visibles[e.lower()] += 1
            if re.search(r"@(gmail|hotmail|outlook|yahoo)\.", e, re.I):
                gmail.append(rel)
    cfg = ctx.json("data/config.json", {}) or {}
    cfg_ok = cfg.get("contact_email") == EMAIL
    return {"estado": "ok" if not gmail and cfg_ok else "aviso", "resumen": "Correos visibles: %s · personales en páginas: %d · config.json contact_email %s" % (dict(visibles.most_common(3)), len(gmail), "ok" if cfg_ok else "pendiente de cambiar a " + EMAIL),
            "acciones": ["Cambiar el correo personal por " + EMAIL + " en " + gmail[0]] if gmail else []}


@motor("catalogo_salud", R_PROD, "Audita cada ficha: título, texto, imágenes, precio, enlace de compra/descarga y idioma", "data/catalog.json")
def catalogo_salud(ctx):
    prods = ctx.catalogo()
    fallos = []
    for p in prods:
        f = []
        if not p.get("images"):
            f.append("sin imágenes")
        elif any(not ctx.existe(i) for i in p["images"][:3]):
            f.append("imagen no existe")
        if len(texto_plano(p.get("body", "")).split()) < 25:
            f.append("texto corto")
        paid = p.get("price_usd", 0) > 0 and p["kind"] != "subscription"
        if paid and not p.get("pay_url"):
            f.append("sin enlace de pago")
        if p["kind"] == "free" and not p.get("free_url"):
            f.append("sin enlace de descarga")
        if f:
            fallos.append((p["id"][:50], f))
    return {"estado": "ok" if not fallos else "aviso", "resumen": "%d fichas revisadas · %d con problemas" % (len(prods), len(fallos)),
            "acciones": ["Completar %s: %s" % (fallos[0][0], ", ".join(fallos[0][1]))] if fallos else [], "detalle": fallos[:20]}


@motor("pares_idioma", R_PROD, "Comprueba que cada obra tenga su edición en español y en inglés enlazada y con el mismo contenido", "catálogo + data/textos.json")
def pares_idioma(ctx):
    tx = ctx.json("data/textos.json", {}) or {}
    prods = {p["id"]: p for p in ctx.catalogo()}
    sin = [i for i, p in prods.items() if p["kind"] in ("book", "guide", "course") and not (isinstance(tx.get(i), dict) and tx[i].get("pair") in prods)]
    return {"estado": "ok" if len(sin) < 5 else "aviso", "resumen": "%d obras de pago sin su edición pareja enlazada en el otro idioma (candidatas a traducir): %d cursos/libros" % (len(sin), len(sin)),
            "acciones": ["Preparar edición pareja de: " + ", ".join(s[:40] for s in sin[:2])] if sin else [], "detalle": sin[:20]}


@motor("precios_coherencia", R_PROD, "Compara precios entre ediciones ES/EN y por tipo; SOLO propone, nunca cambia ningún precio", "catálogo", ventas=True)
def precios_coherencia(ctx):
    prods = ctx.catalogo()
    por_tipo = {}
    for p in prods:
        if p.get("price_usd", 0) > 0:
            por_tipo.setdefault(p["kind"], []).append((p["price_usd"], p["id"]))
    tx = ctx.json("data/textos.json", {}) or {}
    dif = []
    ids = {p["id"]: p for p in prods}
    for i, p in ids.items():
        par = (tx.get(i) or {}).get("pair") if isinstance(tx.get(i), dict) else None
        if par in ids and i < par and abs(ids[par].get("price_usd", 0) - p.get("price_usd", 0)) > 0.01:
            dif.append((i[:40], p["price_usd"], par[:40], ids[par]["price_usd"]))
    lineas = ["Rango de precios por tipo (USD):"] + ["- %s: %s" % (k, ", ".join("$%.2f" % x for x, _ in sorted(v)[:8])) for k, v in por_tipo.items()]
    lineas.append("\nParejas ES/EN con precio distinto (¿intencional?):")
    lineas += ["- %s ($%.2f) vs %s ($%.2f)" % d for d in dif] or ["- Ninguna."]
    ctx.propuesta("precios_coherencia", "Coherencia de precios (solo informe; ningún precio se toca)", "\n".join(lineas), "propuesta de precios")
    return {"resumen": "%d parejas ES/EN con precio distinto; informe en propuestas/precios_coherencia.md (ningún precio se modifica)" % len(dif), "detalle": dif[:10]}


@motor("redes_calidad", R_RED, "Aplica el filtro de calidad de redes (fotos reales con logo, sin renders planos ni recortes feos) a las piezas listas para publicar", "data/redes_calidad.json + piezas",
       ventas=True)
def redes_calidad(ctx):
    regla = ctx.json("data/redes_calidad.json", {}) or {}
    cd = ctx.json("data/contenido_diario.json", {}) or {}
    piezas = cd if isinstance(cd, list) else (cd.get("log") or cd.get("piezas") or [])
    revisadas = malas = 0
    for z in piezas[-20:] if isinstance(piezas, list) else []:
        s = json.dumps(z, ensure_ascii=False).lower()
        revisadas += 1
        if any(w in s for w in regla.get("palabras_prohibidas", [])):
            malas += 1
    marcas = len([f for f in os.listdir(ctx.ruta("assets", "brand")) if f.endswith((".png", ".jpg"))]) if os.path.isdir(ctx.ruta("assets", "brand")) else 0
    return {"estado": "ok" if regla and not malas else "aviso", "resumen": "Filtro de calidad %s · %d piezas recientes revisadas · %d marcadas · %d archivos de logo disponibles" % (
        "activo (%d reglas)" % len(regla.get("reglas", [])) if regla else "FALTA data/redes_calidad.json", revisadas, malas, marcas)}


@motor("uptime_urls", R_ING, "Comprueba que la portada, las fichas, los hubs y la Zona Esparta respondan 200 desde internet", "valmontco.com")
def uptime_urls(ctx):
    pruebas = [SITE + "/", SITE + "/sitemap.xml", SITE + "/aprende/", SITE + "/learn/", SITE + "/esparta/", SITE + "/p/el-abc-de-la-bolsa/", SITE + "/legal/"]
    mal = []
    for u in pruebas:
        try:
            st, _ = ctx.get(u, 12)
            if st != 200:
                mal.append((u, st))
        except Exception as e:  # noqa: BLE001
            mal.append((u, str(e)[:40]))
    return {"estado": "ok" if not mal else "aviso", "resumen": "%d/%d direcciones responden 200%s" % (len(pruebas) - len(mal), len(pruebas), (" · fallan: " + ", ".join(u for u, _ in mal[:3])) if mal else ""),
            "detalle": mal}


@motor("actions_salud", R_ING, "Lee las últimas ejecuciones de GitHub Actions de este repo y avisa de las que fallaron en las últimas 24 h", "GitHub API")
def actions_salud(ctx):
    try:
        r = ctx.github("repos/ivanjalda/Vamont-Academy/actions/runs?per_page=60")
    except Exception as e:  # noqa: BLE001
        return {"estado": "aviso", "resumen": "No se pudo leer la API de GitHub: %s" % str(e)[:60]}
    if not r:
        return {"estado": "aviso", "resumen": "Sin GITHUB_TOKEN en esta ejecución"}
    runs = r.get("workflow_runs", [])
    mal = [x["name"] for x in runs if x.get("conclusion") == "failure" and x["created_at"][:10] >= HOY[:8] + "%02d" % max(1, int(HOY[8:]) - 1)]
    return {"estado": "ok" if not mal else "aviso", "resumen": "%d ejecuciones recientes · %d fallidas en 24 h%s" % (len(runs), len(mal), (": " + ", ".join(sorted(set(mal))[:3])) if mal else ""),
            "acciones": ["Revisar workflow fallido: " + mal[0]] if mal else []}


@motor("cambios_catalogo", R_PROD, "Guarda una huella del catálogo cada día y avisa si cambian precios, títulos o enlaces de pago (detecta cambios inesperados)", "data/catalog.json")
def cambios_catalogo(ctx):
    previa = ctx.json("estado/_huella_catalogo.json", {}) or {}
    ahora = {p["id"]: hashlib.sha1(json.dumps([p.get("price_usd"), p.get("title"), p.get("pay_url")], sort_keys=True).encode()).hexdigest()[:10] for p in ctx.catalogo()}
    camb = [i for i in ahora if previa.get(i) and previa[i] != ahora[i]]
    nuevos = [i for i in ahora if i not in previa]
    quitados = [i for i in previa if i not in ahora]
    ctx.aplicar("estado/_huella_catalogo.json", json.dumps(ahora, indent=0) + "\n")
    return {"estado": "ok" if not (camb or quitados) else "aviso", "resumen": "Catálogo: %d productos · %d con precio/título/enlace cambiado · %d nuevos · %d desaparecidos" % (len(ahora), len(camb), len(nuevos) if previa else 0, len(quitados)),
            "detalle": {"cambiados": camb[:10], "quitados": quitados[:10]}}


@motor("articulos_frescura", R_ED, "Mide cuántos días hace del último artículo y qué artículos llevan más de 90 días sin actualizar (candidatos a refrescar)", "data/articulos.json")
def articulos_frescura(ctx):
    arts = (ctx.json("data/articulos.json", {}) or {}).get("articulos", [])
    from datetime import date
    hoy = date.fromisoformat(HOY)
    edades = sorted(((hoy - date.fromisoformat(a["date"])).days, a["slug"]) for a in arts if a.get("date"))
    ultimo = edades[0][0] if edades else 999
    viejos = [s for d, s in edades if d > 90]
    return {"estado": "ok" if ultimo <= 2 else "aviso", "resumen": "%d artículos · el último hace %d días · %d con más de 90 días (a refrescar)" % (len(arts), ultimo, len(viejos)),
            "acciones": ["Refrescar " + viejos[0]] if viejos else []}


@motor("articulos_pares", R_ED, "Verifica que cada artículo tenga su versión en inglés publicada (página /en/) y enlazada con hreflang", "artículos")
def articulos_pares(ctx):
    arts = (ctx.json("data/articulos.json", {}) or {}).get("articulos", [])
    faltan = [a["slug"] for a in arts if not ctx.existe("articulos/%s/en/index.html" % a["slug"]) or not ctx.existe("articulos/%s/index.html" % a["slug"])]
    return {"estado": "ok" if not faltan else "aviso", "resumen": "%d artículos · %d sin una de las dos versiones publicadas" % (len(arts), len(faltan)), "acciones": ["Regenerar " + faltan[0]] if faltan else []}


@motor("stripe_enlaces", R_PROD, "Revisa (solo lectura del catálogo) que cada producto de pago apunte a un enlace de pago de Stripe con formato válido; no toca Stripe", "catálogo", ventas=True)
def stripe_enlaces(ctx):
    mal = []
    pagos = 0
    for p in ctx.catalogo():
        if p.get("price_usd", 0) > 0 and p["kind"] != "subscription":
            pagos += 1
            u = p.get("pay_url") or ""
            if not re.match(r"https://(buy|checkout)\.stripe\.com/", u):
                mal.append(p["id"][:50])
    return {"estado": "ok" if not mal else "aviso", "resumen": "%d productos de pago · %d sin enlace válido de Stripe" % (pagos, len(mal)), "acciones": ["Revisar enlace de pago de " + mal[0]] if mal else [],
            "dueno": ["Productos de pago sin enlace de cobro: " + ", ".join(mal[:3])] if mal else []}


@motor("cobertura_legal", R_CUMP, "Comprueba que /legal/ ES y EN existan y estén enlazadas en el pie de las páginas generadas", "HTML del repo")
def cobertura_legal(ctx):
    sin_pie = [r for r, h in ctx.paginas().items() if r.startswith(("p/", "articulos/", "aprende/", "learn/", "temas/", "topics/", "esparta/")) and "/legal/" not in h]
    ok = ctx.existe("legal/index.html") and ctx.existe("legal/en/index.html")
    return {"estado": "ok" if ok and not sin_pie else "aviso", "resumen": "Páginas legales %s · %d páginas de contenido sin enlace legal en el pie" % ("presentes" if ok else "FALTAN", len(sin_pie)), "detalle": sin_pie[:20]}
