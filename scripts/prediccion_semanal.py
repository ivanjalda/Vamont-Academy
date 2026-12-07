#!/usr/bin/env python3
"""Motor semanal de predicciones. Usa SOLO datos reales ya guardados; nunca inventa cifras.
Lee data/viralidad.json (alcance/guardados de redes) y data/analitica_resumen.json (visitas propias, si existe).
Guarda una foto por semana en data/prediccion.json y, con 4 o mas semanas, estima la tendencia (recta simple).
Envia UN resumen a Telegram a la semana (TELEGRAM_BOT_TOKEN o TELEGRAM_TOKEN + TELEGRAM_CHAT_ID). Sin datos reales o sin claves: no envia."""
import datetime, json, os, urllib.parse, urllib.request

HIST = "data/prediccion.json"
NEGOCIO = os.environ.get("NEGOCIO", "El negocio")


def leer(ruta):
    try:
        return json.load(open(ruta, encoding="utf-8"))
    except Exception:
        return None


def tendencia(valores):
    n = len(valores)
    mx, my = (n - 1) / 2, sum(valores) / n
    den = sum((i - mx) ** 2 for i in range(n)) or 1
    b = sum((i - mx) * (v - my) for i, v in enumerate(valores)) / den
    return b, my - b * mx + b * n  # pendiente y valor estimado de la semana siguiente


def main():
    hist = leer(HIST) or {"semanas": []}
    vir, ana = leer("data/viralidad.json"), leer("data/analitica_resumen.json")
    semana = datetime.date.today().isocalendar()
    clave = f"{semana[0]}-S{semana[1]:02d}"
    foto = {"semana": clave}
    if vir and vir.get("modo") == "real" and vir.get("publicaciones_medidas"):
        foto["publicaciones_medidas"] = vir["publicaciones_medidas"]
        foto["puntos_totales"] = round(sum(x.get("puntos", 0) for x in vir.get("mejores", [])), 1)
    if ana and isinstance(ana.get("visitas_semana"), (int, float)):
        foto["visitas"] = ana["visitas_semana"]
    hist["semanas"] = [s for s in hist["semanas"] if s["semana"] != clave] + [foto]
    hist["semanas"] = hist["semanas"][-26:]
    json.dump(hist, open(HIST, "w", encoding="utf-8"), ensure_ascii=False, indent=1)

    lineas = [f"📊 {NEGOCIO}: resumen de la semana"]
    hay = False
    for campo, nombre in (("visitas", "visitas a la web"), ("puntos_totales", "puntos de las mejores publicaciones")):
        serie = [s[campo] for s in hist["semanas"] if campo in s]
        if not serie:
            continue
        hay = True
        lineas.append(f"• {nombre}: {serie[-1]} esta semana.")
        if len(serie) >= 4:
            b, prox = tendencia(serie)
            lineas.append(f"  Si sigue el ritmo, la próxima semana rondaría {max(0, round(prox))} ({'subiendo' if b > 0 else 'bajando' if b < 0 else 'estable'}). Es una estimación con {len(serie)} semanas de datos reales.")
        else:
            lineas.append(f"  Aún no se puede predecir: hay {len(serie)} semana(s) de datos y hacen falta 4.")
    if not hay:
        lineas.append("Todavía no hay datos reales suficientes (faltan la analítica con consentimiento o el acceso a las estadísticas de redes). No se inventa ninguna cifra.")
    texto = "\n".join(lineas)
    print(texto)
    tok = os.environ.get("TELEGRAM_BOT_TOKEN") or os.environ.get("TELEGRAM_TOKEN")
    chat = os.environ.get("TELEGRAM_CHAT_ID")
    if not hay:
        print("(sin datos reales: no se molesta a Telegram)")
    elif tok and chat and os.environ.get("MODO_SECO", "0") != "1":
        data = urllib.parse.urlencode({"chat_id": chat, "text": texto}).encode()
        try:
            urllib.request.urlopen(urllib.request.Request(f"https://api.telegram.org/bot{tok}/sendMessage", data=data), timeout=30)
        except Exception as e:
            print("telegram: no enviado", type(e).__name__)
    else:
        print("(seco: no se envía a Telegram)")


if __name__ == "__main__":
    main()
