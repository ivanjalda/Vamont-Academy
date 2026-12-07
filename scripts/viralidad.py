#!/usr/bin/env python3
"""Motor de viralidad (diario). Mide que publicaciones propias funcionan y guarda data/viralidad.json.

- Con META_TOKEN + IG_USER_ID (secretos del repo) lee las ultimas publicaciones de Instagram
  y sus estadisticas reales (alcance, guardados, compartidos, comentarios, me gusta) por la API oficial de Meta.
- Sin ellos trabaja EN SECO: no inventa nada, deja el archivo con modo "seco" y el motivo.
- Puntua ganchos, preguntas, formatos y horarios. Solo recomienda si hay datos suficientes.
- Los clics a la web se leeran de la analitica propia con consentimiento (data/analitica_resumen.json) cuando exista.
- El publicador elige con preferencia(): from viralidad import preferencia. El veto "No publicar" NO cambia.
- NEGOCIO_CUIDADO=1 (salud mental): se omiten ganchos de alarma o urgencia; solo tono de cuidado.
Solo libreria estandar de Python."""
import datetime, json, os, re, statistics, sys, urllib.parse, urllib.request

API = "https://graph.facebook.com/v21.0"
SALIDA = os.environ.get("VIRALIDAD_SALIDA", "data/viralidad.json")
MIN_TOTAL, MIN_GRUPO = 8, 3
CUIDADO = os.environ.get("NEGOCIO_CUIDADO", "0") == "1"


def llamar(ruta, params):
    url = f"{API}/{ruta}?{urllib.parse.urlencode(params)}"
    with urllib.request.urlopen(url, timeout=30) as r:
        return json.load(r)


def gancho(texto):
    t = (texto or "").strip()
    primera = t.split("\n")[0] if t else ""
    if "?" in primera or "¿" in primera:
        return "pregunta"
    if re.match(r"^\d", primera) or re.search(r"\b\d+\s+(claves|pasos|errores|razones|formas|trucos|ideas|tips|ways|steps|mistakes|reasons|tricks)\b", primera, re.I):
        return "lista_o_numero"
    if re.search(r"\d+\s*%|\bcifras?\b|\bdatos?\b|\bstats?\b", primera, re.I):
        return "dato"
    if re.match(r"^(c[oó]mo|how)\b", primera, re.I):
        return "como_hacer"
    return "afirmacion"


def puntos(m):
    return m.get("guardados", 0) * 5 + m.get("compartidos", 0) * 5 + m.get("comentarios", 0) * 3 + m.get("me_gusta", 0) + m.get("alcance", 0) * 0.05


def leer_instagram(token, ig):
    datos = llamar(f"{ig}/media", {"fields": "id,caption,media_type,media_product_type,timestamp,like_count,comments_count,permalink", "limit": 50, "access_token": token})
    res = []
    for p in datos.get("data", []):
        m = {"id": p["id"], "fecha": p.get("timestamp"), "formato": (p.get("media_product_type") or p.get("media_type") or "").lower(),
             "gancho": gancho(p.get("caption")), "pregunta": gancho(p.get("caption")) == "pregunta",
             "me_gusta": p.get("like_count") or 0, "comentarios": p.get("comments_count") or 0, "alcance": 0, "guardados": 0, "compartidos": 0, "enlace": p.get("permalink")}
        try:
            ins = llamar(f"{p['id']}/insights", {"metric": "reach,saved,shares", "access_token": token})
            for i in ins.get("data", []):
                v = (i.get("values") or [{}])[0].get("value", 0)
                m[{"reach": "alcance", "saved": "guardados", "shares": "compartidos"}[i["name"]]] = v or 0
        except Exception:
            m["sin_estadisticas"] = True
        res.append(m)
    return res


def resumen(grupos):
    out = {}
    for k, v in grupos.items():
        if v:
            out[k] = {"publicaciones": len(v), "puntos_medios": round(statistics.mean(v), 1)}
    return out


def mejor(grupos):
    c = {k: statistics.mean(v) for k, v in grupos.items() if len(v) >= MIN_GRUPO}
    return max(c, key=c.get) if c else None


def analizar(pubs):
    g = {"formato": {}, "gancho": {}, "hora_utc": {}, "pregunta": {}}
    for m in pubs:
        if m.get("sin_estadisticas"):
            continue
        pt = puntos(m)
        m["puntos"] = round(pt, 1)
        h = (m.get("fecha") or "")[11:13]
        for clave, val in (("formato", m["formato"]), ("gancho", m["gancho"]), ("hora_utc", h), ("pregunta", "con_pregunta" if m["pregunta"] else "sin_pregunta")):
            if val:
                g[clave].setdefault(val, []).append(pt)
    return g


def main():
    token = (os.environ.get("META_TOKEN") or os.environ.get("META_PAGE_TOKEN") or "").strip()
    ig = os.environ.get("IG_USER_ID", "").strip()
    salida = {"actualizado": datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"), "modo": "seco", "motivo": "", "publicaciones_medidas": 0,
              "clics": None, "nota_clics": "Los clics se medirán con la analítica propia con consentimiento cuando esté activa.", "recomendacion": None}
    pubs = []
    if token:
        try:
            if not ig:
                ig = (llamar("me", {"fields": "instagram_business_account", "access_token": token}).get("instagram_business_account") or {}).get("id", "")
            if not ig:
                raise ValueError("sin Instagram enlazado")
            pubs = leer_instagram(token, ig)
            salida["modo"] = "real"
        except Exception as e:
            salida["motivo"] = f"No se pudo leer Instagram ({type(e).__name__}); revisar el token. No se inventa nada."
    else:
        salida["motivo"] = "Falta el token de Meta (META_TOKEN o META_PAGE_TOKEN) en los secretos del repo: en seco, sin datos."
    medidas = [m for m in pubs if not m.get("sin_estadisticas")]
    salida["publicaciones_medidas"] = len(medidas)
    if medidas:
        g = analizar(medidas)
        salida["por_formato"], salida["por_gancho"], salida["por_horario_utc"], salida["por_pregunta"] = (resumen(g["formato"]), resumen(g["gancho"]), resumen(g["hora_utc"]), resumen(g["pregunta"]))
        top = sorted(medidas, key=lambda m: m["puntos"], reverse=True)[:5]
        salida["mejores"] = [{k: m[k] for k in ("fecha", "formato", "gancho", "puntos", "alcance", "guardados", "enlace")} for m in top]
        if len(medidas) >= MIN_TOTAL:
            salida["recomendacion"] = {"formato": mejor(g["formato"]), "gancho": mejor(g["gancho"]), "hora_utc": mejor(g["hora_utc"]),
                                       "pregunta": (mejor(g["pregunta"]) == "con_pregunta") if mejor(g["pregunta"]) else None}
        else:
            salida["motivo"] = f"Solo {len(medidas)} publicaciones medidas; hacen falta {MIN_TOTAL} para recomendar."
    os.makedirs(os.path.dirname(SALIDA) or ".", exist_ok=True)
    json.dump(salida, open(SALIDA, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("viralidad:", salida["modo"], salida["publicaciones_medidas"], salida["motivo"])


def preferencia(ruta=SALIDA):
    """Para el publicador: devuelve la recomendacion o None (entonces se sigue como siempre)."""
    try:
        return json.load(open(ruta, encoding="utf-8")).get("recomendacion")
    except Exception:
        return None


if __name__ == "__main__":
    try:
        main()
    except Exception as e:  # nunca romper el flujo diario
        print("viralidad: fallo controlado", type(e).__name__)
        sys.exit(0)
