"""
Valmont & Co. — Herramientas comunes para todos los scripts (solo Python estándar).

IMPORTANTE: el repositorio es público y los registros de GitHub Actions también.
Por eso los scripts NUNCA escriben en pantalla nombres, correos ni direcciones de clientes.
"""

import json
import os
import re
import time
import urllib.error
import urllib.parse
import urllib.request
import uuid
from datetime import datetime, timezone

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(ROOT, "data")
NOW = datetime.now(timezone.utc)
TODAY = NOW.strftime("%Y-%m-%d")
UA = "Valmont-academy/1.0"


def env(name):
    return (os.environ.get(name) or "").strip()


def load_json(name, default):
    path = name if os.path.isabs(name) else os.path.join(DATA, name)
    if not os.path.exists(path):
        return default
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def save_json(name, obj):
    path = name if os.path.isabs(name) else os.path.join(DATA, name)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(obj, f, ensure_ascii=False, indent=2)
        f.write("\n")


def slug(text):
    text = (text or "").lower()
    for a, b in (("á", "a"), ("é", "e"), ("í", "i"), ("ó", "o"), ("ú", "u"), ("ñ", "n"), ("ü", "u")):
        text = text.replace(a, b)
    return re.sub(r"[^a-z0-9]+", "-", text).strip("-")


def request(url, method="GET", headers=None, form=None, body=None, timeout=60, retries=2):
    """Llamada web sencilla. form = datos tipo formulario (Stripe); body = JSON."""
    data = None
    hdrs = {"User-Agent": UA}
    hdrs.update(headers or {})
    if form is not None:
        data = urllib.parse.urlencode(form, doseq=True).encode("utf-8")
        hdrs.setdefault("Content-Type", "application/x-www-form-urlencoded")
    elif body is not None:
        data = json.dumps(body).encode("utf-8")
        hdrs.setdefault("Content-Type", "application/json")
    for attempt in range(retries + 1):
        req = urllib.request.Request(url, data=data, method=method, headers=hdrs)
        try:
            with urllib.request.urlopen(req, timeout=timeout) as r:
                raw = r.read().decode("utf-8")
                return json.loads(raw) if raw.strip() else {}
        except urllib.error.HTTPError as e:
            detail = e.read().decode("utf-8", "ignore")[:400]
            if e.code in (429, 500, 502, 503) and attempt < retries:
                time.sleep(3 * (attempt + 1))
                continue
            raise RuntimeError(f"HTTP {e.code}: {detail}")
        except urllib.error.URLError:
            if attempt < retries:
                time.sleep(3)
                continue
            raise


# ------------------------------------------------------------------ Stripe
def stripe(path, form=None, method=None):
    key = env("STRIPE_SECRET_KEY")
    return request(f"https://api.stripe.com/v1{path}", method or ("POST" if form is not None else "GET"),
                   {"Authorization": f"Bearer {key}"}, form=form)


def brevo(path, body=None, method=None):
    return request(f"https://api.brevo.com/v3{path}", method or ("POST" if body is not None else "GET"),
                   {"api-key": env("BREVO_API_KEY"), "Accept": "application/json"}, body=body)


# ---------------------------------------------------------------- Telegram
def tg_ready():
    return bool(env("TELEGRAM_BOT_TOKEN") and env("TELEGRAM_CHAT_ID"))


def telegram(method, fields=None, files=None):
    """Llama al bot. files = {"campo": ruta}. Devuelve la respuesta de Telegram."""
    token = env("TELEGRAM_BOT_TOKEN")
    url = f"https://api.telegram.org/bot{token}/{method}"
    if not files:
        return request(url, "POST", form=fields or {}, timeout=120)
    boundary = uuid.uuid4().hex
    body = b""
    for k, v in (fields or {}).items():
        body += f"--{boundary}\r\nContent-Disposition: form-data; name=\"{k}\"\r\n\r\n{v}\r\n".encode("utf-8")
    for field, path in files.items():
        with open(path, "rb") as f:
            data = f.read()
        body += (f"--{boundary}\r\nContent-Disposition: form-data; name=\"{field}\"; "
                 f"filename=\"{os.path.basename(path)}\"\r\nContent-Type: application/octet-stream\r\n\r\n").encode()
        body += data + b"\r\n"
    body += f"--{boundary}--\r\n".encode()
    req = urllib.request.Request(url, data=body, method="POST",
                                 headers={"Content-Type": f"multipart/form-data; boundary={boundary}", "User-Agent": UA})
    with urllib.request.urlopen(req, timeout=180) as r:
        return json.loads(r.read().decode())


def notify(text):
    """Mensaje privado para ti en Telegram (puede llevar datos de pedidos: solo lo ves tú)."""
    if not tg_ready():
        return
    try:
        for i in range(0, len(text), 3900):
            telegram("sendMessage", {"chat_id": env("TELEGRAM_CHAT_ID"), "text": text[i:i + 3900],
                                     "disable_web_page_preview": "true"})
    except Exception as e:
        print(f"[telegram] no se pudo enviar el aviso: {str(e)[:120]}")


_GEMINI_CACHE = {}
# Respaldo comprobado en la documentación de Google (16/12/2026). GEMINI_MODELS (separados por comas) va siempre primero.
GEMINI_FALLBACK = ("gemini-3.5-flash-lite", "gemini-3.6-flash", "gemini-3.1-flash-lite", "gemini-flash-latest", "gemini-flash-lite-latest")


def gemini_models(key):
    """Modelos de Gemini que hay HOY para esta clave (Google los cambia a menudo).
    Pregunta la lista a Google y elige los «flash» que escriben texto, del más nuevo al más viejo."""
    if key in _GEMINI_CACHE:
        return _GEMINI_CACHE[key]
    found = []
    try:
        req = urllib.request.Request(f"https://generativelanguage.googleapis.com/v1beta/models?pageSize=200&key={key}",
                                     headers={"User-Agent": UA})
        with urllib.request.urlopen(req, timeout=30) as r:
            for m in json.loads(r.read().decode()).get("models", []):
                name = m.get("name", "").split("/")[-1]
                if "generateContent" not in m.get("supportedGenerationMethods", []):
                    continue
                if "flash" not in name or re.search(r"image|tts|audio|live|embed|vision|thinking|exp", name):
                    continue
                found.append(name)
    except Exception as e:
        print(f"[gemini] no pude leer la lista de modelos: {str(e)[:120]}")

    def rank(n):
        v = re.search(r"gemini-(\d+(?:\.\d+)?)", n)
        return (-(float(v.group(1)) if v else 0), "preview" in n, "lite" in n, len(n))
    models = [m.strip() for m in os.environ.get("GEMINI_MODELS", "").split(",") if m.strip()]
    models += [m for m in sorted(set(found), key=rank)[:6] if m not in models]
    for f in GEMINI_FALLBACK:
        if f not in models:
            models.append(f)
    _GEMINI_CACHE[key] = models
    return models
