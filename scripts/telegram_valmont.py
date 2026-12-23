#!/usr/bin/env python3
"""
Valmont & Co. — ASISTENTE por Telegram (cada hora).

Le escribes al bot de Valmont en español normal y:
  • te contesta con los datos reales de la academia (cursos, libros, guías, informe, reunión semanal);
  • "informe" → te manda el informe del día ahora;
  • cualquier petición de mejora (web, cursos, contenido gratis, redes, plataformas…) se guarda como
    ORDEN DEL DUEÑO: la reunión semanal y los motores de la academia la tienen en cuenta;
  • botón «🚫 No publicar» de las piezas de redes: la pieza queda cancelada para siempre y el mensaje
    cambia a «Cancelada». Si no lo pulsas, la pieza (ya revisada) sale sola a las 2 horas.
Nunca toca precios ni pagos. Necesita los secretos TELEGRAM_BOT_TOKEN, TELEGRAM_CHAT_ID y GEMINI_API_KEY.
"""

import glob
import json
import os
import re
import sys
import urllib.request

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import DATA, TODAY, env, load_json, save_json, telegram, tg_ready, gemini_models  # noqa: E402


def log(m):
    print(f"[asistente] {m}", flush=True)


def gemini(prompt):
    keys = [env(k) for k in ("GEMINI_API_KEY", "GEMINI_API_KEY_2") if env(k)]
    body = json.dumps({"contents": [{"role": "user", "parts": [{"text": prompt}]}],
                       "generationConfig": {"temperature": 0.4}}).encode()
    for key in keys:
        for model in gemini_models(key):
            try:
                req = urllib.request.Request(
                    f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent?key={key}",
                    data=body, headers={"Content-Type": "application/json"})
                with urllib.request.urlopen(req, timeout=90) as r:
                    return json.loads(r.read())["candidates"][0]["content"]["parts"][0]["text"]
            except Exception:
                continue
    # Relevo gratuito: Groq -> OpenRouter
    for url, k, model in (("https://api.groq.com/openai/v1/chat/completions", env("GROQ_API_KEY"), "openai/gpt-oss-120b"),
                          ("https://openrouter.ai/api/v1/chat/completions", env("OPENROUTER_API_KEY"), "meta-llama/llama-3.3-70b-instruct:free")):
        if not k:
            continue
        try:
            b = json.dumps({"model": model, "messages": [{"role": "user", "content": prompt}], "temperature": 0.4}).encode()
            req = urllib.request.Request(url, data=b, headers={"Content-Type": "application/json", "Authorization": f"Bearer {k}"})
            with urllib.request.urlopen(req, timeout=90) as r:
                return json.loads(r.read())["choices"][0]["message"]["content"]
        except Exception:
            continue
    return None


def contexto():
    """Resumen corto de todo lo que hay en data/ (cursos, libros, informes, reuniones…)."""
    out = {}
    for f in sorted(glob.glob(os.path.join(DATA, "*.json")))[:40]:
        name = os.path.basename(f)
        if name in ("telegram_valmont.json",):
            continue
        try:
            with open(f, encoding="utf-8") as fh:
                txt = fh.read()
            out[name] = txt[:900]
        except Exception:
            pass
    reu = load_json("reunion.json", {})
    if reu.get("last"):
        out["ultima_reunion"] = json.dumps(load_json(f"reuniones/{reu['last']}.json", {}), ensure_ascii=False)[:2500]
    out["ordenes_del_dueno"] = (load_json("ordenes_dueno.json", {}).get("ordenes") or [])[-10:]
    return out


def responder(t):
    low = t.lower().strip()
    if low in ("informe", "/informe", "resumen", "como vamos", "cómo vamos"):
        try:
            os.environ["INFORME_YA"] = "1"
            st = load_json("informe.json", {})
            st["last"] = ""
            save_json("informe.json", st)
            import informe_diario
            informe_diario.main()
            return "📊 Te acabo de mandar el informe de hoy de Valmont."
        except Exception as e:
            return f"No pude preparar el informe ahora: {str(e)[:120]}"
    if low in ("/start", "/ayuda", "ayuda"):
        return ("Soy el asistente de Valmont & Co. Pregúntame cómo va la academia, pídeme mejoras "
                "(web, cursos, contenido gratis, redes, plataformas) o escribe «informe».")
    prompt = ("Eres el director automático de la academia de inversión Valmont & Co. y hablas con su dueño por Telegram. "
              "Respondes en español sencillo, cercano y en positivo, máximo 10 líneas, sin inventar cifras. "
              "Datos reales:\n" + json.dumps(contexto(), ensure_ascii=False)[:9000] +
              f"\n\nMensaje del dueño: «{t}»\n\n"
              "Si pide un cambio o mejora, termina con una línea que empiece exactamente por 'ORDEN:' y la resuma en una frase.")
    ans = gemini(prompt)
    if not ans:
        return ("Para pensar las respuestas necesito la clave de Gemini guardada en el repositorio de Valmont "
                "(secreto GEMINI_API_KEY). Mientras tanto puedes escribir «informe».")
    m = re.search(r"^ORDEN:\s*(.+)$", ans, re.M)
    if m:
        st = load_json("ordenes_dueno.json", {"ordenes": []})
        st["ordenes"] = (st.get("ordenes") or [])[-50:] + [{"fecha": TODAY, "orden": m.group(1).strip(), "texto": t}]
        save_json("ordenes_dueno.json", st)
        ans = re.sub(r"^ORDEN:.*$", "", ans, flags=re.M).strip() + \
            "\n\n📝 Apuntado como orden tuya: la reunión semanal y los motores lo aplicarán."
    return ans[:3900]


def main():
    if not tg_ready():
        log("Sin TELEGRAM_BOT_TOKEN/TELEGRAM_CHAT_ID.")
        return 0
    try:
        telegram("deleteWebhook")
    except Exception:
        pass
    try:
        telegram("getMe")
    except Exception as e:
        if "401" in str(e):
            # Token caducado o cambiado: el asistente espera sin fallar hasta que llegue el nuevo (autorizaciones, punto 21).
            print("::warning::El token del bot de Valmont ya no vale (error 401). Falta el token nuevo de @BotFather en el secreto TELEGRAM_BOT_TOKEN.")
            stt = load_json("telegram_valmont.json", {"offset": 0})
            stt["token"] = "caducado"
            save_json("telegram_valmont.json", stt)
            return 0
        raise
    st = load_json("telegram_valmont.json", {"offset": 0})
    st.pop("token", None)
    res = telegram("getUpdates", {"offset": st.get("offset", 0), "timeout": 0}) or {}
    chat_ok = str(env("TELEGRAM_CHAT_ID"))
    for u in res.get("result", []):
        st["offset"] = u["update_id"] + 1
        cq = u.get("callback_query") or {}
        if cq.get("data", "").startswith(("vveto:", "vno:", "vpub:")):   # botón «🚫 No publicar» de redes
            try:
                from contenido_diario import handle_veto
                handle_veto(cq)
            except Exception as e:
                log(f"no pude atender el botón: {str(e)[:120]}")
            continue
        msg = u.get("message") or {}
        if str((msg.get("chat") or {}).get("id")) != chat_ok:
            continue
        text = msg.get("text") or msg.get("caption") or ""
        if not text.strip():
            continue
        try:
            telegram("sendMessage", {"chat_id": chat_ok, "text": responder(text)})
        except Exception as e:
            log(f"no pude responder: {e}")
    save_json("telegram_valmont.json", st)
    return 0


if __name__ == "__main__":
    sys.exit(main())