#!/usr/bin/env python3
"""
Valmont & Co. — MANTENIMIENTO Y REVISIÓN DIARIA (solo Python estándar).

Revisa cada día que todo esté bien y te avisa por Telegram SOLO de lo que falle
(si todo está bien, te manda una sola línea al día: «todo bien»):
  • que existan todas las fotos de los productos;
  • que cada producto de pago tenga su botón de compra de Stripe (https://buy.stripe.com/…);
  • que la web, el catálogo y los fragmentos gratis respondan en Internet;
  • que los botones de pago de Stripe abran bien;
  • que el catálogo para Google/Pinterest/Bing (feeds/catalogo.xml) esté bien hecho;
  • que el mapa del sitio (sitemap.xml) y la portada (index.html) estén bien;
  • que los motores de GitHub (Actions) no hayan fallado y que el de redes haya funcionado en las últimas 26 h;
  • que ninguna publicación revisada lleve más de 6 h esperando (deberían salir solas a las 2 h);
  • auditoría de redes: turnos de los últimos 3 días sin publicar y redes que fallan una y otra vez;
  • enlaces rotos: abre cada página del mapa del sitio y comprueba todos sus enlaces e imágenes internos.
No cambia nada de la web: solo revisa e informa. El último informe queda en data/mantenimiento.json.
Uso: python scripts/mantenimiento.py            (todo)
     python scripts/mantenimiento.py --sin-red   (solo lo que no necesita Internet)
"""

import html
import os
import re
import sys
import time
import urllib.error
import urllib.request
import xml.etree.ElementTree as ET
from datetime import datetime, timedelta, timezone
from zoneinfo import ZoneInfo

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import NOW, ROOT, TODAY, env, load_json, notify, request, save_json  # noqa: E402

CFG = load_json("config.json", {})
SITE = CFG.get("site_url", "https://valmontco.com").rstrip("/")
G = "{http://base.google.com/ns/1.0}"
BROWSER_UA = "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0 Safari/537.36"
PAID = ("book", "guide", "course")


def name(p):
    return str(p.get("title") or p.get("id") or "?").strip('"“” ')[:55]


def log(m):
    print(f"[mantenimiento] {m}", flush=True)


def http_status(url, timeout=25):
    """Código de respuesta de una dirección (200 = bien). Prueba HEAD y, si no vale, GET."""
    last = None
    for method in ("HEAD", "GET"):
        for attempt in range(2):
            try:
                req = urllib.request.Request(url, method=method, headers={"User-Agent": BROWSER_UA})
                with urllib.request.urlopen(req, timeout=timeout) as r:
                    return r.status
            except urllib.error.HTTPError as e:
                last = e.code
                if e.code in (405, 403, 400) and method == "HEAD":
                    break  # algunos servidores no aceptan HEAD: probamos GET
                if e.code in (429, 500, 502, 503, 504) and attempt == 0:
                    time.sleep(3)
                    continue
                return e.code
            except Exception as e:
                last = f"sin respuesta ({str(e)[:60]})"
                if attempt == 0:
                    time.sleep(2)
                    continue
                break
    return last


# ------------------------------------------------------------------ comprobaciones sin Internet
def check_catalog(cat, problems, ok):
    prods = cat.get("products", [])
    if not prods:
        problems.append("El catálogo (data/catalog.json) está vacío.")
        return
    miss_img, no_pay, bad_pay = [], [], []
    for p in prods:
        for i in p.get("images") or []:
            if not os.path.exists(os.path.join(ROOT, i)):
                miss_img.append(f"{p['id'][:50]} → {i}")
        if not p.get("images"):
            miss_img.append(f"{p['id'][:50]} → sin ninguna foto")
        if p.get("kind") in PAID and (p.get("price_usd") or 0) > 0:
            u = str(p.get("pay_url") or "")
            if not u:
                no_pay.append(name(p))
            elif not u.startswith("https://buy.stripe.com/"):
                bad_pay.append(name(p))
    if miss_img:
        problems.append(f"Fotos que faltan ({len(miss_img)}):\n   - " + "\n   - ".join(miss_img[:10]))
    if no_pay:
        problems.append(f"Productos de pago sin botón de compra, aún no se pueden comprar ({len(no_pay)}):\n   - " + "\n   - ".join(no_pay[:10]))
    if bad_pay:
        problems.append(f"{len(bad_pay)} botones de compra que no son de Stripe:\n   - " + "\n   - ".join(bad_pay[:10]))
    ok.append(f"catálogo: {len(prods)} productos revisados (fotos y botones)")


def check_feed(problems, ok):
    path = os.path.join(ROOT, "feeds", "catalogo.xml")
    if not os.path.exists(path):
        problems.append("No existe el catálogo para Google/Pinterest (feeds/catalogo.xml).")
        return
    with open(path, encoding="utf-8") as f:
        raw = f.read()
    try:
        root = ET.fromstring(raw.encode("utf-8"))
    except ET.ParseError as e:
        problems.append(f"El catálogo feeds/catalogo.xml está roto (XML no válido): {e}")
        return
    items = root.findall("./channel/item")
    if not items:
        problems.append("El catálogo feeds/catalogo.xml no tiene productos.")
    need = [("id", G + "id"), ("title", "title"), ("description", "description"), ("link", "link"),
            ("image_link", G + "image_link"), ("price", G + "price"), ("availability", G + "availability")]
    bad = []
    for it in items:
        gid = (it.findtext(G + "id") or "?")[:50]
        falt = [n for n, tag in need if not (it.findtext(tag) or "").strip()]
        if falt:
            bad.append(f"{gid}: le falta {', '.join(falt)}")
        price = it.findtext(G + "price") or ""
        if price and not re.match(r"^\d+(\.\d{1,2})? [A-Z]{3}$", price.strip()):
            bad.append(f"{gid}: precio con formato raro «{price}»")
        for tag in ("title", "description"):
            txt = it.findtext(tag) or ""
            if re.search(r"&(amp|lt|gt|quot|#\d+|#x[0-9a-fA-F]+);", txt):
                bad.append(f"{gid}: el texto de {tag} lleva códigos tipo «&amp;» (doble escape)")
                break
    if "&amp;amp;" in raw:
        bad.append("hay «&amp;amp;» (doble escape) dentro del archivo")
    if bad:
        problems.append(f"Catálogo para Google/Pinterest con {len(bad)} fallos:\n   - " + "\n   - ".join(bad[:10]))
    ok.append(f"catálogo de Google: {len(items)} productos")


def check_sitemap(problems, ok):
    path = os.path.join(ROOT, "sitemap.xml")
    if not os.path.exists(path):
        problems.append("No existe el mapa del sitio (sitemap.xml).")
        return []
    try:
        root = ET.parse(path).getroot()
    except ET.ParseError as e:
        problems.append(f"El mapa del sitio (sitemap.xml) está roto: {e}")
        return []
    ns = "{http://www.sitemaps.org/schemas/sitemap/0.9}"
    locs = [(u.findtext(ns + "loc") or "").strip() for u in root.findall(ns + "url")]
    wrong = [u for u in locs if not u.startswith(SITE + "/")]
    if not locs:
        problems.append("El mapa del sitio (sitemap.xml) está vacío.")
    if wrong:
        problems.append(f"El mapa del sitio tiene {len(wrong)} direcciones de otra web: {wrong[0][:80]}")
    missing = []
    for u in locs:
        rel = u[len(SITE):].strip("/")
        if rel and not os.path.exists(os.path.join(ROOT, rel, "index.html")) and not os.path.exists(os.path.join(ROOT, rel)):
            missing.append(rel)
    if missing:
        problems.append(f"El mapa del sitio enlaza {len(missing)} páginas que no existen: {missing[0][:80]}")
    ok.append(f"mapa del sitio: {len(locs)} direcciones")
    return locs


def check_index(problems, ok):
    path = os.path.join(ROOT, "index.html")
    if not os.path.exists(path):
        problems.append("¡No existe la portada index.html!")
        return
    with open(path, encoding="utf-8") as f:
        raw = f.read()
    if not re.search(r'<meta[^>]+name="viewport"', raw):
        problems.append("La portada (index.html) no tiene la etiqueta para móviles (viewport).")
    if not re.search(r'<link[^>]+rel="canonical"[^>]+href="' + re.escape(SITE) + r'/"', raw):
        problems.append(f"La portada (index.html) no tiene la dirección principal (canonical {SITE}/).")
    ok.append("portada: móvil y dirección principal")


def check_pending(problems, ok):
    st = load_json("contenido_diario.json", {})
    old = []
    for it in st.get("pending", []) or []:
        try:
            hours = (time.time() - float(it.get("created", 0))) / 3600
        except (TypeError, ValueError):
            continue
        if hours > 6:
            old.append(f"{it.get('summary') or it.get('slot')} (hace {int(hours)} h)")
    if old:
        problems.append(f"{len(old)} publicaciones esperan desde hace más de 6 h (deberían salir solas a las 2 h si no las frenas):\n   - "
                        + "\n   - ".join(old[:8]))
    ok.append("publicaciones pendientes revisadas")


def check_social(problems, ok):
    """Auditoría de lo publicado fuera: turnos de redes sin publicar y redes que fallan una y otra vez."""
    st = load_json("contenido_diario.json", {})
    done = set(st.get("done", []) or [])
    waiting = {it.get("slot") for it in st.get("pending", []) or []}
    madrid = NOW.astimezone(ZoneInfo("Europe/Madrid"))
    first = min((s[:10] for s in done if re.match(r"^\d{4}-\d{2}-\d{2}-\d{2}$", s)), default=None)
    missing = []
    for back in range(3, 0, -1):                      # los 3 días completos anteriores
        day = (madrid - timedelta(days=back)).strftime("%Y-%m-%d")
        if first and day < first:
            continue
        for hour in (13, 20):
            slot = f"{day}-{hour}"
            if slot not in done and slot not in waiting:
                missing.append(f"{day} a las {hour}:00")
    if missing:
        problems.append(f"Redes: {len(missing)} turnos sin publicar en los últimos 3 días: " + ", ".join(missing))
    log_items = [x for x in (st.get("log", []) or []) if x.get("decision") not in (None, "", "cancelada")][-6:]
    fails = {}
    for x in log_items:
        if x.get("meta_error"):          # la llave de Meta no vale: no sale ni en Facebook ni en Instagram
            fails.setdefault("meta", []).append(f"{x.get('slot')}: {str(x['meta_error'])[:90]}")
        for net in ("instagram", "facebook", "threads", "tiktok"):
            err = x.get(f"{net}_error")
            if err:
                fails.setdefault(net, []).append(f"{x.get('slot')}: {str(err)[:90]}")
    for net, errs in fails.items():
        if len(errs) >= 2:
            name = "Facebook e Instagram (la llave de Meta no vale)" if net == "meta" else net.capitalize()
            problems.append(f"Redes: {name} falló en {len(errs)} de las últimas {len(log_items)} publicaciones:\n   - "
                            + "\n   - ".join(errs[:3]))
    ok.append(f"redes: turnos de 3 días y últimas {len(log_items)} publicaciones revisadas")


# ------------------------------------------------------------------ comprobaciones con Internet
def check_links(problems, ok, base="https://valmontco.com"):
    """Enlaces rotos: abre cada página del mapa del sitio y comprueba todos sus enlaces internos."""
    def fetch(url):
        req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (ValmontLinkCheck)"})
        with urllib.request.urlopen(req, timeout=30) as r:
            return r.status, r.read().decode("utf-8", "replace")
    _, xml = fetch(base + "/sitemap.xml")
    pages = [re.sub(r"^https?://[^/]+", base, u.strip()) for u in re.findall(r"<loc>([^<]+)</loc>", xml)][:200]
    seen, bad = {}, []

    def status(url):
        if url not in seen:
            try:
                seen[url] = fetch(url)[0]
            except urllib.error.HTTPError as e:
                seen[url] = e.code
            except Exception:
                seen[url] = 0
        return seen[url]

    for page in pages:
        try:
            _, body = fetch(page)
            seen[page] = 200
        except Exception as e:
            bad.append(f"{page.replace(base, '') or '/'} no abre ({str(e)[:40]})")
            continue
        for href in sorted(set(re.findall(r'(?:href|src)="(/[^"#?]*)', body))):
            if href.startswith("//") or len(seen) > 600:
                continue
            code = status(base + href)
            if code != 200:
                bad.append(f"{page.replace(base, '') or '/'} → {href} ({code or 'sin respuesta'})")
    if bad:
        uniq = list(dict.fromkeys(bad))
        problems.append(f"Enlaces rotos: {len(uniq)} en la web:\n   - " + "\n   - ".join(uniq[:6]))
    ok.append(f"enlaces: {len(pages)} páginas y {len(seen)} direcciones internas comprobadas")


def check_live(cat, problems, ok):
    urls = [f"{SITE}/", f"{SITE}/data/catalog.json", f"{SITE}/data/muestras.json", f"{SITE}/feeds/catalogo.xml", f"{SITE}/sitemap.xml"]
    bad = []
    for u in urls:
        st = http_status(u)
        if st != 200:
            bad.append(f"{u} → {st}")
    if bad:
        problems.append("La web no responde bien:\n   - " + "\n   - ".join(bad))
    links = sorted({p["pay_url"] for p in cat.get("products", []) if str(p.get("pay_url") or "").startswith("https://")})
    bad_links = []
    for u in links:
        st = http_status(u)
        if st != 200:
            names = [name(p) for p in cat["products"] if p.get("pay_url") == u]
            bad_links.append(f"{names[0] if names else u} → {st}")
    if bad_links:
        problems.append(f"{len(bad_links)} botones de pago de Stripe no abren:\n   - " + "\n   - ".join(bad_links[:10]))
    ok.append(f"web en Internet: {len(urls)} direcciones · {len(links)} botones de Stripe")


def parse_time(s):
    try:
        return datetime.strptime(s, "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=timezone.utc)
    except Exception:
        return None


def check_workflows(problems, ok):
    token, repo = env("GITHUB_TOKEN"), env("GITHUB_REPOSITORY")
    if not token or not repo:
        log("Sin GITHUB_TOKEN/GITHUB_REPOSITORY: no reviso los motores de GitHub.")
        return
    hdr = {"Authorization": f"Bearer {token}", "Accept": "application/vnd.github+json", "X-GitHub-Api-Version": "2022-11-28"}
    api = f"https://api.github.com/repos/{repo}/actions"
    try:
        wfs = request(f"{api}/workflows?per_page=100", headers=hdr, timeout=30).get("workflows", [])
    except Exception as e:
        problems.append(f"No pude leer los motores de GitHub: {str(e)[:120]}")
        return
    own = env("GITHUB_WORKFLOW")
    failed, checked = [], 0
    for wf in wfs:
        if wf.get("state") != "active":
            continue
        path = os.path.basename(wf.get("path", ""))
        try:
            runs = request(f"{api}/workflows/{wf['id']}/runs?per_page=10", headers=hdr, timeout=30).get("workflow_runs", [])
        except Exception as e:
            log(f"No pude leer {path}: {str(e)[:80]}")
            continue
        checked += 1
        done = [r for r in runs if r.get("status") == "completed" and r.get("conclusion") not in ("cancelled", "skipped")]
        if done and done[0].get("conclusion") not in ("success", "neutral") and wf.get("name") != own:
            when = (done[0].get("updated_at") or "")[:16].replace("T", " ")
            failed.append(f"{wf.get('name', path)} ({path}) falló en su última vuelta ({when} UTC): {done[0].get('html_url', '')}")
        if path == "redes.yml":
            last = parse_time(runs[0].get("created_at", "")) if runs else None
            if not last or (NOW - last).total_seconds() > 26 * 3600:
                ago = f"hace {int((NOW - last).total_seconds() // 3600)} h" if last else "nunca"
                problems.append(f"El motor de redes (redes.yml) no se ha puesto en marcha en más de 26 h (última vez: {ago}).")
    if failed:
        problems.append("Motores de GitHub con fallos:\n   - " + "\n   - ".join(failed))
    ok.append(f"motores de GitHub: {checked} revisados")


# ------------------------------------------------------------------ principal
def main():
    offline = "--sin-red" in sys.argv
    problems, ok = [], []
    cat = load_json("catalog.json", {"products": []})
    for fn in (lambda: check_catalog(cat, problems, ok), lambda: check_feed(problems, ok), lambda: check_sitemap(problems, ok),
               lambda: check_index(problems, ok), lambda: check_pending(problems, ok),
               lambda: check_social(problems, ok)):
        try:
            fn()
        except Exception as e:
            problems.append(f"Una revisión no pudo terminar: {str(e)[:120]}")
    if not offline:
        for fn in (lambda: check_live(cat, problems, ok), lambda: check_workflows(problems, ok),
                   lambda: check_links(problems, ok)):
            try:
                fn()
            except Exception as e:
                problems.append(f"Una revisión en Internet no pudo terminar: {str(e)[:120]}")
    for p in problems:
        log("PROBLEMA: " + p.replace("\n", " "))
    for o in ok:
        log("bien: " + o)

    last = load_json("mantenimiento.json", {})
    report = {"date": TODAY, "time": NOW.strftime("%Y-%m-%d %H:%M UTC"), "problems": problems, "ok": ok,
              "notified": last.get("notified", ""), "notified_problems": last.get("notified_problems", [])}
    if problems:
        # avisa si hay problemas nuevos o distintos, o si aún no avisaste hoy
        if problems != last.get("notified_problems") or last.get("notified") != TODAY:
            notify("🛠️ Mantenimiento de Valmont — hay que mirar esto:\n\n• " + "\n• ".join(problems) +
                   "\n\nEl resto está bien.")
            report.update(notified=TODAY, notified_problems=problems)
    elif last.get("notified") != TODAY or last.get("notified_problems"):
        notify(f"✦ Mantenimiento de Valmont: todo bien ({len(ok)} revisiones hechas).")
        report.update(notified=TODAY, notified_problems=[])
    save_json("mantenimiento.json", report)
    return 0


if __name__ == "__main__":
    sys.exit(main())
