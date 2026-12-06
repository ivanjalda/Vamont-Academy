#!/usr/bin/env python3
"""Avisa a Bing (y a los buscadores que usan IndexNow: Bing, Yandex, Seznam, Naver) de las páginas
nuevas o cambiadas de valmontco.com. Gratis y sin cuenta: la llave es pública por diseño y está
en la raíz de la web (<llave>.txt). Como mucho una vez al día; guarda lo enviado en data/indexnow.json."""
import glob
import json
import os
import re
import sys
import urllib.error
import urllib.request

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import ROOT, TODAY, load_json, save_json  # noqa: E402

SITE = "https://valmontco.com"
HOST = "valmontco.com"


def llave():
    for f in glob.glob(os.path.join(ROOT, "*.txt")):
        nombre = os.path.basename(f)[:-4]
        if re.fullmatch(r"[0-9a-f]{32}", nombre) and open(f, encoding="utf-8").read().strip() == nombre:
            return nombre
    return None


def urls_del_mapa():
    try:
        xml = open(os.path.join(ROOT, "sitemap.xml"), encoding="utf-8").read()
    except OSError:
        return []
    return [u for u in re.findall(r"<loc>([^<]+)</loc>", xml) if u.startswith(SITE)]


def main():
    key = llave()
    if not key:
        print("[indexnow] Falta el archivo de la llave en la raíz de la web.")
        return 0
    st = load_json("indexnow.json", {"fecha": "", "enviadas": []})
    if st.get("fecha") == TODAY and "--forzar" not in sys.argv:
        print("[indexnow] Hoy ya se avisó a Bing.")
        return 0
    todas = urls_del_mapa()
    nuevas = [u for u in todas if u not in set(st.get("enviadas", []))]
    lote = (nuevas or todas)[:10000]  # la primera vez van todas; después, las nuevas (o todas si no hay nuevas)
    if not lote:
        print("[indexnow] No hay direcciones en el mapa del sitio.")
        return 0
    cuerpo = json.dumps({"host": HOST, "key": key, "keyLocation": f"{SITE}/{key}.txt", "urlList": lote}).encode()
    req = urllib.request.Request("https://api.indexnow.org/indexnow", data=cuerpo, method="POST",
                                 headers={"Content-Type": "application/json; charset=utf-8", "User-Agent": "valmont-bot"})
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            codigo = r.status
    except urllib.error.HTTPError as e:
        codigo = e.code
    except Exception as e:
        print(f"[indexnow] No se pudo avisar a Bing: {str(e)[:120]}")
        return 0
    print(f"[indexnow] Bing avisado de {len(lote)} páginas (respuesta {codigo}).")
    if codigo in (200, 202):
        st["fecha"] = TODAY
        st["enviadas"] = sorted(set(st.get("enviadas", [])) | set(lote))[-5000:]
        save_json("indexnow.json", st)
    return 0


if __name__ == "__main__":
    sys.exit(main())
