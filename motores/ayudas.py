# -*- coding: utf-8 -*-
"""Utilidades comunes de los motores de la oleada 150 (solo Python estándar, solo este negocio).

Todo lo que lee o escribe es de ESTE repositorio. Las redes externas se usan en modo lectura y con tiempos cortos.
"""
import html as _html
import json
import os
import re
import socket
import ssl
import struct
import urllib.parse
import urllib.request
from datetime import datetime, timezone

from base import HOY, UA, limpiar, texto_plano

A_RE = re.compile(r'(?is)<a\b([^>]*?)href=["\']([^"\']+)["\']([^>]*)>(.*?)</a>')
IMG_RE = re.compile(r"(?is)<img\b[^>]*>")
CONTENIDO = ("p/", "articulos/", "aprende/", "learn/", "temas/", "topics/", "esparta/", "glosario/", "glossary/", "legal/", "acciones/",
             "indicadores/", "preguntas/", "transparencia/", "en/", "web/")


def enlaces(h):
    """[(href, texto_visible, atributos)] de todos los <a>."""
    out = []
    for m in A_RE.finditer(h or ""):
        out.append((_html.unescape(m.group(2)).strip(), texto_plano(m.group(4)), (m.group(1) + " " + m.group(3)).lower()))
    return out


def a_rel(ctx, href, desde=""):
    """Convierte un enlace interno en ruta relativa del repo (o None si es externo / ancla / mailto)."""
    if not href or href.startswith(("mailto:", "tel:", "javascript:", "#", "data:", "sms:", "whatsapp:")):
        return None
    site = ctx.p["SITE"]
    if href.startswith("//"):
        return None
    if href.startswith("http"):
        if not href.startswith(site):
            return None
        href = href[len(site):] or "/"
    href = href.split("#")[0].split("?")[0]
    if not href:
        return None
    if href.startswith("/"):
        rel = href.lstrip("/")
    else:
        base = os.path.dirname(desde)
        rel = os.path.normpath(os.path.join(base, href)).replace(os.sep, "/")
    return "index.html" if rel in ("", ".") else rel


def destino_existe(ctx, rel):
    if rel is None:
        return True
    cand = [rel, rel + "/index.html", rel.rstrip("/") + "/index.html", rel + ".html"]
    return any(os.path.exists(ctx.ruta(c)) for c in cand)


def normaliza(rel):
    """Ruta de archivo → ruta lógica de página (sin index.html)."""
    rel = rel.replace("\\", "/")
    if rel.endswith("index.html"):
        rel = rel[:-len("index.html")]
    return rel.strip("/")


def paginas_de_contenido(ctx):
    return {r: h for r, h in ctx.paginas().items() if not r.startswith(("googleca", "assets/", "kit/")) and not r.endswith("404.html")}


def resultado(problemas, ok_txt, mal_txt, accion=None, detalle=None, extra=None, ventas=False):
    """Respuesta estándar de un motor de auditoría."""
    n = len(problemas)
    r = {"estado": "ok" if n == 0 else "aviso",
         "resumen": ok_txt if n == 0 else mal_txt % n if "%d" in mal_txt else mal_txt,
         "acciones": [accion % problemas[0] if "%s" in accion else accion] if (accion and n) else [],
         "detalle": (detalle if detalle is not None else [str(p) for p in problemas])[:40]}
    if extra:
        r.update(extra)
    return r


def dias_desde(fecha_iso):
    try:
        d = datetime.strptime(str(fecha_iso)[:10], "%Y-%m-%d").replace(tzinfo=timezone.utc)
        return (datetime.now(timezone.utc) - d).days
    except ValueError:
        return None


def tamano_imagen(ruta):
    """(ancho, alto) de PNG / JPEG / WebP / GIF leyendo solo la cabecera; None si no se puede."""
    try:
        with open(ruta, "rb") as f:
            d = f.read(65536)
    except OSError:
        return None
    if d[:8] == b"\x89PNG\r\n\x1a\n" and len(d) > 24:
        return struct.unpack(">II", d[16:24])
    if d[:6] in (b"GIF87a", b"GIF89a"):
        return struct.unpack("<HH", d[6:10])
    if d[:4] == b"RIFF" and d[8:12] == b"WEBP":
        if d[12:16] == b"VP8X":
            return (1 + int.from_bytes(d[24:27], "little"), 1 + int.from_bytes(d[27:30], "little"))
        if d[12:16] == b"VP8 " and len(d) > 30:
            return struct.unpack("<HH", d[26:30])
        if d[12:16] == b"VP8L" and len(d) > 25:
            b = d[21:25]
            w = 1 + (((b[1] & 0x3F) << 8) | b[0])
            h = 1 + (((b[3] & 0xF) << 10) | (b[2] << 2) | ((b[1] & 0xC0) >> 6))
            return (w, h)
    if d[:2] == b"\xff\xd8":
        i = 2
        while i + 9 < len(d):
            if d[i] != 0xFF:
                i += 1
                continue
            mk = d[i + 1]
            if mk in (0xC0, 0xC1, 0xC2, 0xC3):
                return (struct.unpack(">H", d[i + 7:i + 9])[0], struct.unpack(">H", d[i + 5:i + 7])[0])
            if mk in (0xD8, 0x01) or 0xD0 <= mk <= 0xD7:
                i += 2
                continue
            i += 2 + struct.unpack(">H", d[i + 2:i + 4])[0]
    return None


def doh(nombre, tipo="TXT", timeout=10):
    """Consulta DNS pública (DNS sobre HTTPS de Cloudflare). Devuelve lista de textos; [] si no hay o falla."""
    url = "https://cloudflare-dns.com/dns-query?name=%s&type=%s" % (urllib.parse.quote(nombre), tipo)
    req = urllib.request.Request(url, headers={"accept": "application/dns-json", "User-Agent": UA})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            d = json.loads(r.read().decode())
    except Exception:  # noqa: BLE001
        return None
    return [str(x.get("data", "")).strip('"') for x in d.get("Answer", []) or []]


def cert_dias(host, timeout=10):
    """Días que le quedan al certificado TLS de un dominio (None si no se puede medir)."""
    try:
        ctxs = ssl.create_default_context()
        with socket.create_connection((host, 443), timeout=timeout) as s:
            with ctxs.wrap_socket(s, server_hostname=host) as ss:
                c = ss.getpeercert()
        fin = datetime.strptime(c["notAfter"], "%b %d %H:%M:%S %Y %Z").replace(tzinfo=timezone.utc)
        return (fin - datetime.now(timezone.utc)).days
    except Exception:  # noqa: BLE001
        return None


def head_ok(url, timeout=12):
    """(código, ok). Usa GET corto porque algunos servidores no aceptan HEAD."""
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            return r.status, True
    except urllib.error.HTTPError as e:
        return e.code, False
    except Exception:  # noqa: BLE001
        return 0, False


def json_url(url, timeout=40):
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "application/json"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return json.loads(r.read().decode())


def md_tabla(cab, filas):
    out = ["| " + " | ".join(cab) + " |", "|" + "---|" * len(cab)]
    for f in filas:
        out.append("| " + " | ".join(str(x).replace("|", "/").replace("\n", " ") for x in f) + " |")
    return "\n".join(out)


def bloques_ia(ctx, id, titulo, specs, tipo="propuesta", max_tokens=1100):
    """specs: lista de (subtítulo, prompt para la IA, plantilla de respaldo con datos reales). Guarda un único .md en propuestas/.
    Devuelve (ruta, cuántos bloques los redactó la IA)."""
    cuerpo, n_ia = [], 0
    for sub, prompt, plantilla in specs:
        if prompt:
            t, o = ctx.borrador(prompt, plantilla, max_tokens=max_tokens)
        else:
            t, o = plantilla, "datos"
        n_ia += 1 if o == "ia" else 0
        cuerpo.append("## %s\n_(redacción: %s)_\n\n%s\n" % (sub, {"ia": "IA gratuita + filtro de promesas", "datos": "medición con datos reales"}.get(o, "plantilla con datos reales"), t))
    return ctx.propuesta(id, titulo, "\n".join(cuerpo), tipo), n_ia


def resumen_texto(txt, n=200):
    t = re.sub(r"\s+", " ", texto_plano(txt))
    return t[:n].rsplit(" ", 1)[0] if len(t) > n else t


def corto(t, n):
    """Recorta un texto en el límite de una palabra (sin cortar a mitad ni dejar signos colgando)."""
    t = re.sub(r"\s+", " ", str(t or "")).strip()
    if len(t) <= n:
        return t
    return t[:n].rsplit(" ", 1)[0].rstrip(" —–-:,;(") + "…"


__all__ = [n for n in dir() if not n.startswith("_")]
_ = limpiar, HOY
