#!/usr/bin/env python3
"""
Valmont & Co. — CONTENIDO DIARIO AUTOMÁTICO para TikTok, Instagram y Facebook.

Cada día, solo:
  • 13:00 (hora de Madrid) → VÍDEO de la academia (planos de bolsa + libros/cursos + logo) → TikTok, Reels de Instagram y Facebook.
  • 20:00 (hora de Madrid) → LECCIÓN DEL DÍA (pieza de lujo con el logo) → foto en Instagram y Facebook,
                              y la misma lección en vídeo para TikTok.
Todo lleva el logo de Valmont, textos en español e inglés y el enlace a valmontco.com.

Publica donde haya llave:
  META_PAGE_TOKEN                                        → Instagram + Facebook
  THREADS_TOKEN                                          → Threads
  TIKTOK_CLIENT_KEY + TIKTOK_CLIENT_SECRET + TIKTOK_REFRESH_TOKEN → TikTok
Antes de publicar te manda la pieza por Telegram con dos botones (✅ Publicar ya / ❌ No publicar);
si no contestas en 24 horas, se publica sola.
Lo publicado se guarda en data/contenido_diario.json (nunca repite la misma lección ni el mismo producto seguido).
"""

import io
import json
import os
import random
import subprocess
import sys
import tempfile
import time
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime, timedelta, timezone

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import ROOT, env, load_json, notify, save_json, telegram, tg_ready  # noqa: E402

SITE = "https://valmontco.com"
SLOTS_MADRID = {13: "video", 20: "leccion"}      # hora de Madrid -> tipo de pieza
STATE_FILE = "contenido_diario.json"
TAGS = "#Valmont #Inversiones #Bolsa #EducacionFinanciera #Investing #StockMarket #FinanzasPersonales #ValorIntrinseco"
TT_TAGS = "#valmont #bolsa #inversion #finanzas #investing #stockmarket #educacionfinanciera #fyp"

# ------------------------------------------------------------------ lecciones (ES / EN)
LESSONS = [
    ("MARGEN DE SEGURIDAD", "Compra por debajo de lo que vale", "Graham enseñó a comprar solo cuando el precio está claramente por debajo del valor del negocio. Ese margen te protege de tus propios errores.",
     "MARGIN OF SAFETY", "Buy below what it's worth", "Graham taught us to buy only when the price is clearly below the value of the business. That margin protects you from your own mistakes."),
    ("VALOR INTRÍNSECO", "Precio no es lo mismo que valor", "El precio es lo que pagas; el valor es lo que recibes. Calcula lo que vale el negocio antes de mirar la cotización.",
     "INTRINSIC VALUE", "Price is not the same as value", "Price is what you pay; value is what you get. Work out what the business is worth before you look at the quote."),
    ("INTERÉS COMPUESTO", "El tiempo multiplica tu dinero", "100 al mes durante 20 años al 7 % anual se convierten en unos 52.000. Lo que hace el trabajo no es la suerte: es el tiempo.",
     "COMPOUND INTEREST", "Time multiplies your money", "100 a month for 20 years at 7% a year grows to about 52,000. It isn't luck doing the work: it's time."),
    ("DIVERSIFICACIÓN", "No pongas todos los huevos en una cesta", "Reparte entre sectores, países y tipos de activo. Ninguna sorpresa debería poder hundir tu cartera.",
     "DIVERSIFICATION", "Don't put all your eggs in one basket", "Spread across sectors, countries and asset types. No single surprise should be able to sink your portfolio."),
    ("EL PER", "Cuántos años de beneficios pagas", "Precio de la acción entre beneficio por acción. Compáralo siempre con su sector y con su propia historia.",
     "THE P/E RATIO", "How many years of profit you pay", "Share price divided by earnings per share. Always compare it with its sector and its own history."),
    ("ROE", "Lo que gana con el dinero de sus dueños", "Beneficio neto entre patrimonio. Un ROE alto y estable durante años suele delatar un negocio excelente.",
     "ROE", "What it earns with its owners' money", "Net income divided by equity. A high, stable ROE over many years often points to an excellent business."),
    ("DEUDA / EBITDA", "¿Puede pagar lo que debe?", "Deuda neta entre EBITDA. Cuanto más bajo, más tranquilo duermes cuando llegan los años malos.",
     "DEBT / EBITDA", "Can it pay what it owes?", "Net debt divided by EBITDA. The lower it is, the better you sleep when the bad years come."),
    ("COSTES BAJOS", "Cada comisión te resta", "Bogle lo demostró: las comisiones se comen la rentabilidad compuesta. Un 1 % al año durante 30 años es una fortuna perdida.",
     "LOW COSTS", "Every fee costs you", "Bogle proved it: fees eat into compound returns. 1% a year over 30 years is a fortune lost."),
    ("INVIERTE EN LO QUE ENTIENDES", "Las mejores ideas están cerca", "Peter Lynch buscaba empresas cuyos productos conocía. Si no sabes explicar cómo gana dinero, no inviertas.",
     "INVEST IN WHAT YOU KNOW", "The best ideas are close to you", "Peter Lynch looked for companies whose products he knew. If you can't explain how it makes money, don't invest."),
    ("PACIENCIA", "Pocas decisiones, muy bien pensadas", "Munger decía que el dinero se gana esperando. Evitar los grandes errores vale más que buscar genialidades.",
     "PATIENCE", "Few decisions, very well made", "Munger said the money is made by waiting. Avoiding big mistakes is worth more than chasing brilliance."),
    ("STOP-LOSS", "Decide tu salida antes de entrar", "Una orden stop-loss cierra la operación si el precio cae a tu nivel. Protege tu capital de tus emociones.",
     "STOP-LOSS", "Decide your exit before you enter", "A stop-loss order closes the trade if the price drops to your level. It protects your capital from your emotions."),
    ("ETF", "Cientos de empresas en un solo clic", "Un ETF cotiza como una acción y replica un índice entero. Diversificación barata desde el primer euro.",
     "ETF", "Hundreds of companies in one click", "An ETF trades like a stock and tracks a whole index. Cheap diversification from your very first dollar."),
    ("DIVIDENDOS", "Cobra por ser dueño", "El dividendo es la parte del beneficio que la empresa te reparte. Reinvertirlo acelera el interés compuesto.",
     "DIVIDENDS", "Get paid for being an owner", "A dividend is the share of profit the company pays you. Reinvesting it speeds up compounding."),
    ("INFLACIÓN", "El impuesto invisible", "Si tu dinero rinde menos que la inflación, cada año compras menos. Invertir es la forma de defender tu poder adquisitivo.",
     "INFLATION", "The invisible tax", "If your money earns less than inflation, you buy less every year. Investing is how you defend your purchasing power."),
    ("REIT", "Inmuebles sin hipoteca", "Un REIT posee edificios que generan rentas y debe repartir al menos el 90 % de sus ingresos imponibles. Ladrillo con la liquidez de la bolsa.",
     "REIT", "Real estate with no mortgage", "A REIT owns income-producing buildings and must pay out at least 90% of its taxable income. Property with stock market liquidity."),
    ("MERCADO BAJISTA", "Las rebajas del inversor", "Cuando todo cae, los buenos negocios se venden con descuento. El que tiene liquidez y método aprovecha.",
     "BEAR MARKET", "The investor's sale season", "When everything falls, good businesses go on sale. Those with cash and a method take advantage."),
    ("PROMEDIAR (DCA)", "Invierte lo mismo cada mes", "Aportar una cantidad fija cada mes suaviza la volatilidad y elimina la tentación de adivinar el momento perfecto.",
     "DOLLAR-COST AVERAGING", "Invest the same every month", "Investing a fixed amount every month smooths volatility and removes the temptation to time the market."),
    ("FONDO DE EMERGENCIA", "Primero, tu colchón", "Antes de invertir, ahorra de 3 a 6 meses de gastos. Así nunca tendrás que vender en el peor momento.",
     "EMERGENCY FUND", "Your safety net comes first", "Before investing, save 3 to 6 months of expenses. That way you'll never have to sell at the worst moment."),
    ("FLUJO DE CAJA LIBRE", "El dinero que de verdad queda", "Caja de las operaciones menos inversiones. Es el dinero con el que la empresa paga dividendos, recompra y crece.",
     "FREE CASH FLOW", "The money that's really left", "Operating cash flow minus capital spending. It's the money a company uses to pay dividends, buy back shares and grow."),
    ("VENTAJA COMPETITIVA", "El foso que protege el castillo", "Marcas, patentes, costes bajos o redes. Buffett busca negocios que la competencia no puede copiar.",
     "ECONOMIC MOAT", "The moat that protects the castle", "Brands, patents, low costs or networks. Buffett looks for businesses competitors can't copy."),
    ("EMOCIONES", "El miedo y la avaricia cuestan caro", "Las peores decisiones se toman con prisa. Un plan escrito decide por ti cuando el mercado grita.",
     "EMOTIONS", "Fear and greed are expensive", "The worst decisions are made in a hurry. A written plan decides for you when the market is shouting."),
    ("HORIZONTE TEMPORAL", "¿Para cuándo es ese dinero?", "Lo que necesitas en un año no va a bolsa. Lo que no tocarás en diez, sí. Define el plazo antes que el producto.",
     "TIME HORIZON", "When do you need that money?", "What you need within a year doesn't go into stocks. What you won't touch for ten years can. Set the horizon before the product."),
    ("DIVERSIFICACIÓN REAL", "Activos que se mueven distinto", "Ray Dalio combina activos que reaccionan de forma diferente a cada entorno económico. Equilibrio antes que apuestas.",
     "TRUE DIVERSIFICATION", "Assets that move differently", "Ray Dalio combines assets that react differently to each economic environment. Balance before bets."),
    ("ANÁLISIS FUNDAMENTAL", "Lee el negocio, no el gráfico", "Cuenta de resultados, balance y flujo de caja. Tres documentos que te dicen si una empresa merece tu dinero.",
     "FUNDAMENTAL ANALYSIS", "Read the business, not the chart", "Income statement, balance sheet and cash flow. Three documents that tell you whether a company deserves your money."),
    ("ANÁLISIS TÉCNICO", "El precio deja huellas", "Tendencias, soportes y resistencias ayudan a elegir cuándo entrar y salir. Úsalo con reglas, nunca con corazonadas.",
     "TECHNICAL ANALYSIS", "Price leaves footprints", "Trends, support and resistance help you choose when to enter and exit. Use it with rules, never with hunches."),
    ("LIQUIDEZ", "Poder vender cuando quieras", "Un activo líquido se vende rápido sin mover el precio. Antes de comprar, piensa también en cómo saldrás.",
     "LIQUIDITY", "Being able to sell when you want", "A liquid asset sells quickly without moving the price. Before you buy, think about how you'll get out."),
    ("ÍNDICES", "El termómetro del mercado", "S&P 500, Nasdaq, Euro Stoxx o IBEX resumen en un número cómo van cientos de empresas. Aprende a leerlos.",
     "INDICES", "The market's thermometer", "The S&P 500, Nasdaq, Euro Stoxx or IBEX sum up hundreds of companies in one number. Learn to read them."),
    ("10-K Y 10-Q", "Las cuentas oficiales", "Las empresas de EE. UU. publican su informe anual (10-K) y trimestral (10-Q). Es la fuente directa, gratis y sin ruido.",
     "10-K AND 10-Q", "The official accounts", "US companies publish their annual (10-K) and quarterly (10-Q) reports. The direct source, free and without noise."),
    ("BONOS", "Prestar a cambio de intereses", "Un bono es un préstamo a una empresa o a un Estado. Aporta ingresos estables y equilibra la volatilidad de las acciones.",
     "BONDS", "Lending in exchange for interest", "A bond is a loan to a company or government. It brings steady income and balances stock volatility."),
    ("EL MÉTODO VALMONT", "Entender antes de invertir", "Primero los fundamentos, luego el análisis, después la estrategia y, por último, la práctica diaria. Sin atajos.",
     "THE VALMONT METHOD", "Understand before you invest", "Foundations first, then analysis, then strategy and finally daily practice. No shortcuts."),
]

GOLD, IVORY, NAVY, MUTED = (201, 164, 92), (233, 237, 245), (11, 18, 32), (147, 160, 184)


def log(m):
    print(f"[contenido] {m}", flush=True)


# ------------------------------------------------------------------ piezas
def _wrap(draw, text, fnt, width):
    words, lines, cur = text.split(), [], ""
    for w in words:
        t = (cur + " " + w).strip()
        if draw.textlength(t, font=fnt) <= width:
            cur = t
        else:
            lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def lesson_card(lesson, lang="es", size=(1080, 1350)):
    """Pieza 'Lección del día' estilo editorial (azul noche, oro, mármol y escudo de Valmont)."""
    from PIL import Image, ImageDraw, ImageFilter
    from social_studio import SANS, SERIF, brand_logo, f, spaced
    W, H = size
    k, t, b = (lesson[0], lesson[1], lesson[2]) if lang == "es" else (lesson[3], lesson[4], lesson[5])
    marble = os.path.join(ROOT, "assets", "brand", "valmont-marble.jpg")
    if os.path.exists(marble):
        from PIL import ImageOps
        bg = ImageOps.fit(Image.open(marble).convert("RGB"), (W, H), Image.LANCZOS)
        bg = bg.filter(ImageFilter.GaussianBlur(2))
        shade = Image.new("RGB", (W, H), NAVY)
        can = Image.blend(bg, shade, 0.86).convert("RGBA")
    else:
        can = Image.new("RGBA", (W, H), NAVY + (255,))
    d = ImageDraw.Draw(can)
    d.rectangle([40, 40, W - 40, H - 40], outline=(201, 164, 92, 140), width=2)
    d.rectangle([52, 52, W - 52, H - 52], outline=(40, 52, 80), width=1)
    # cabecera: sello de Valmont (escudo V&C) y nombre de la casa
    seal_path = os.path.join(ROOT, "assets", "brand", "vc-seal.png")
    top = 96
    if os.path.exists(seal_path):
        seal = Image.open(seal_path).convert("RGBA")
        seal.thumbnail((190, 190), Image.LANCZOS)
        can.alpha_composite(seal, ((W - seal.width) // 2, top))
        top += seal.height + 30
        d = ImageDraw.Draw(can)
    else:
        logo = brand_logo("valmont", 150)
        if logo:
            can.alpha_composite(logo, ((W - logo.width) // 2, top))
            top += logo.height + 26
            d = ImageDraw.Draw(can)
    spaced(d, (W / 2, top), "VALMONT & CO.", f(SERIF, 36), GOLD, 12)
    spaced(d, (W / 2, top + 52), ("LECCIÓN DEL DÍA" if lang == "es" else "LESSON OF THE DAY"), f(SANS, 20, 600), MUTED, 8)
    head_end = top + 100
    foot_top = H - 190
    # bloque central, centrado en vertical entre cabecera y pie
    tf = f(SERIF, 84 if len(t) < 26 else 70)
    bf = f(SANS, 36, 400)
    tl = _wrap(d, t, tf, W - 200)
    bl = _wrap(d, b, bf, W - 230)
    block = 4 + 60 + 70 + len(tl) * 96 + 40 + len(bl) * 54
    y = head_end + max(30, (foot_top - head_end - block) // 2)
    d.line([(W / 2 - 60, y), (W / 2 + 60, y)], fill=GOLD, width=2)
    y += 60
    spaced(d, (W / 2, y), k, f(SANS, 28, 700), GOLD, 6)
    y += 80
    for ln in tl:
        d.text((W / 2, y), ln, font=tf, fill=IVORY, anchor="mm")
        y += 96
    y += 30
    for ln in bl:
        d.text((W / 2, y), ln, font=bf, fill=(210, 218, 232), anchor="mm")
        y += 54
    d.line([(W / 2 - 40, H - 170), (W / 2 + 40, H - 170)], fill=GOLD, width=1)
    spaced(d, (W / 2, H - 130), "VALMONTCO.COM", f(SANS, 26, 600), GOLD, 6)
    d.text((W / 2, H - 90), ("Escuela de Mercados · Biblioteca gratuita" if lang == "es" else "Markets School · Free library"),
           font=f(SANS, 21, 400), fill=MUTED, anchor="mm")
    return can.convert("RGB")


def run(cmd):
    p = subprocess.run(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)
    if p.returncode:
        raise RuntimeError(p.stderr.decode()[-300:])


def lesson_video(lesson, out):
    """La lección en vídeo vertical 9:16 (para TikTok y Reels): pieza con zoom lento + cierre con el logo."""
    from PIL import Image
    from brand_reel import end_card
    tmp = tempfile.mkdtemp(prefix="lec_")
    card = lesson_card(lesson, "es", (1080, 1920))
    a = os.path.join(tmp, "a.png")
    card.save(a)
    e = os.path.join(tmp, "e.png")
    end_card("valmont", e)
    s1, s2 = os.path.join(tmp, "s1.mp4"), os.path.join(tmp, "s2.mp4")
    run(["ffmpeg", "-y", "-loop", "1", "-i", a, "-filter_complex",
         "[0:v]scale=1620:2880,zoompan=z='min(zoom+0.0006,1.08)':d=270:x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':s=1080x1920:fps=30,"
         "format=yuv420p,fade=t=in:st=0:d=0.5,fade=t=out:st=8.5:d=0.5[o]", "-map", "[o]", "-t", "9", "-an",
         "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", s1])
    run(["ffmpeg", "-y", "-loop", "1", "-t", "2.5", "-i", e, "-vf", "fps=30,format=yuv420p,fade=t=in:st=0:d=0.4",
         "-an", "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", s2])
    lst = os.path.join(tmp, "l.txt")
    with open(lst, "w") as fh:
        fh.write(f"file '{s1}'\nfile '{s2}'\n")
    run(["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", lst, "-f", "lavfi", "-i",
         "anullsrc=channel_layout=stereo:sample_rate=44100", "-shortest", "-c:v", "libx264", "-preset", "veryfast",
         "-crf", "21", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "96k", "-movflags", "+faststart", out])
    return out


def product_video(items, out, seed):
    from PIL import Image
    from brand_reel import make_reel
    prods = []
    for p in items[:2]:
        img = (p.get("images") or [None])[0]
        path = os.path.join(ROOT, img) if img and not img.startswith("http") else None
        if path and os.path.exists(path):
            prods.append((Image.open(path), p.get("title", "")[:60]))
    make_reel("valmont", prods, out, seed=seed)
    return out


# ------------------------------------------------------------------ textos
def lesson_caption(l):
    return (f"{l[0].capitalize()} · {l[1]}\n{l[2]}\n\n"
            f"EN · {l[4]}: {l[5]}\n\n"
            f"Lee gratis el primer capítulo de nuestros libros · Free chapters at valmontco.com\n"
            f"Valmont & Co. · Academia de inversión\n\n{TAGS}")


def product_caption(items):
    names = " · ".join(p.get("title", "") for p in items[:2])
    return (f"{names}\n\nAprende a invertir con método · Learn to invest with a method.\n"
            f"Empieza gratis: capítulos, Escuela de Mercados y calculadora en valmontco.com\n"
            f"Valmont & Co. · Academia de inversión\n\n{TAGS}")


def tiktok_title(text):
    first = text.split("\n\n")[0].replace("\n", " ")
    return f"{first} · valmontco.com {TT_TAGS}"[:2100]


# ------------------------------------------------------------------ Meta (Instagram + Facebook)
def meta_publish(kind, media_path, cap):
    token = env("META_PAGE_TOKEN")
    if not token:
        return {"meta": "sin llave META_PAGE_TOKEN"}
    import meta_publisher as mp
    cfg = load_json("config.json", {})
    conf = {**mp.DEFAULTS, **{k: v for k, v in (cfg.get("meta_publisher") or {}).items() if v not in ("", None)}}
    conf = mp.discover(conf, token)
    if not conf.get("page_id"):
        return {"meta_error": "no encuentro la página de Facebook «Valmont & Co.» con esa llave"}
    page, ig = conf["page_id"], conf.get("ig_user_id")
    ptoken = mp.page_token(page, token)
    res = {}
    data = open(media_path, "rb").read()
    if kind == "photo":
        try:
            r = mp.upload_photo(page, ptoken, data, published=True, message=cap)
            res["facebook"] = r.get("post_id") or r.get("id")
        except Exception as e:
            res["facebook_error"] = str(e)[:250]
        if ig:
            try:
                tmp = mp.upload_photo(page, ptoken, data, published=False)
                info = mp.api(tmp["id"], {"fields": "images", "access_token": ptoken}, "GET")
                url = sorted(info.get("images", []), key=lambda x: -x.get("width", 0))[0]["source"]
                c = mp.api(f"{ig}/media", {"image_url": url, "caption": cap, "access_token": token})
                _wait_ig(mp, c["id"], token)
                res["instagram"] = mp.api(f"{ig}/media_publish", {"creation_id": c["id"], "access_token": token}).get("id")
            except Exception as e:
                res["instagram_error"] = str(e)[:250]
        return res
    # vídeo: Facebook (vídeo de la página) e Instagram Reels por subida directa
    try:
        body, ctype = mp._multipart({"access_token": ptoken, "description": cap, "published": "true"},
                                    "source", "valmont.mp4", data, "video/mp4")
        req = urllib.request.Request(f"https://graph-video.facebook.com/v23.0/{page}/videos", data=body,
                                     method="POST", headers={"Content-Type": ctype})
        with urllib.request.urlopen(req, timeout=300) as r:
            res["facebook"] = json.loads(r.read().decode()).get("id")
    except urllib.error.HTTPError as e:
        res["facebook_error"] = e.read().decode()[:250]
    except Exception as e:
        res["facebook_error"] = str(e)[:250]
    if ig:
        try:
            c = mp.api(f"{ig}/media", {"media_type": "REELS", "upload_type": "resumable", "caption": cap,
                                       "share_to_feed": "true", "access_token": token})
            req = urllib.request.Request(c["uri"], data=data, method="POST", headers={
                "Authorization": f"OAuth {token}", "offset": "0", "file_size": str(len(data))})
            with urllib.request.urlopen(req, timeout=300) as r:
                r.read()
            _wait_ig(mp, c["id"], token, tries=60, pause=10)
            res["instagram"] = mp.api(f"{ig}/media_publish", {"creation_id": c["id"], "access_token": token}).get("id")
        except urllib.error.HTTPError as e:
            res["instagram_error"] = e.read().decode()[:250]
        except Exception as e:
            res["instagram_error"] = str(e)[:250]
    return res


def _wait_ig(mp, cid, token, tries=30, pause=5):
    for _ in range(tries):
        st = mp.api(cid, {"fields": "status_code", "access_token": token}, "GET").get("status_code")
        if st == "FINISHED":
            return
        if st == "ERROR":
            raise RuntimeError("Instagram no pudo procesar la pieza")
        time.sleep(pause)
    raise RuntimeError("Instagram tardó demasiado en procesar la pieza")


# ------------------------------------------------------------------ TikTok (Content Posting API oficial, gratis)
TT = "https://open.tiktokapis.com/v2"


def _tt(url, payload=None, token=None, form=None):
    headers = {}
    if token:
        headers["Authorization"] = f"Bearer {token}"
    if form is not None:
        data = urllib.parse.urlencode(form).encode()
        headers["Content-Type"] = "application/x-www-form-urlencoded"
    else:
        data = json.dumps(payload or {}).encode()
        headers["Content-Type"] = "application/json; charset=UTF-8"
    req = urllib.request.Request(url, data=data, method="POST", headers=headers)
    try:
        with urllib.request.urlopen(req, timeout=120) as r:
            return json.loads(r.read().decode())
    except urllib.error.HTTPError as e:
        raise RuntimeError(e.read().decode()[:300])


def tiktok_publish(video_path, title, state):
    ck, cs, rt = env("TIKTOK_CLIENT_KEY"), env("TIKTOK_CLIENT_SECRET"), env("TIKTOK_REFRESH_TOKEN")
    if not (ck and cs and rt):
        return {"tiktok": "sin llaves de TikTok"}
    try:
        tok = _tt(f"{TT}/oauth/token/", form={"client_key": ck, "client_secret": cs,
                                              "grant_type": "refresh_token", "refresh_token": rt})
        access = tok.get("access_token")
        if not access:
            return {"tiktok_error": f"TikTok no dio acceso: {str(tok)[:200]}"}
        if tok.get("refresh_token") and tok["refresh_token"] != rt and not state.get("tt_refresh_warned"):
            state["tt_refresh_warned"] = True
            notify("ℹ️ TikTok ha renovado la llave de Valmont. Sigue funcionando; si un día deja de publicar, "
                   "vuelve a conectar TikTok y pega la nueva TIKTOK_REFRESH_TOKEN.")
        info = _tt(f"{TT}/post/publish/creator_info/query/", {}, access).get("data", {})
        opts = info.get("privacy_level_options") or ["SELF_ONLY"]
        privacy = next((o for o in ("PUBLIC_TO_EVERYONE", "MUTUAL_FOLLOW_FRIENDS", "FOLLOWER_OF_CREATOR", "SELF_ONLY")
                        if o in opts), opts[0])
        size = os.path.getsize(video_path)
        init = _tt(f"{TT}/post/publish/video/init/", {
            "post_info": {"title": title, "privacy_level": privacy, "disable_comment": False,
                          "disable_duet": False, "disable_stitch": False, "brand_content_toggle": False,
                          "brand_organic_toggle": True},
            "source_info": {"source": "FILE_UPLOAD", "video_size": size, "chunk_size": size, "total_chunk_count": 1},
        }, access).get("data", {})
        up = urllib.request.Request(init["upload_url"], data=open(video_path, "rb").read(), method="PUT", headers={
            "Content-Type": "video/mp4", "Content-Length": str(size), "Content-Range": f"bytes 0-{size - 1}/{size}"})
        with urllib.request.urlopen(up, timeout=300) as r:
            r.read()
        pid = init.get("publish_id")
        status = ""
        for _ in range(30):
            st = _tt(f"{TT}/post/publish/status/fetch/", {"publish_id": pid}, access).get("data", {})
            status = st.get("status", "")
            if status in ("PUBLISH_COMPLETE", "FAILED"):
                break
            time.sleep(10)
        if status == "FAILED":
            return {"tiktok_error": f"TikTok rechazó el vídeo ({st.get('fail_reason', '')})"}
        out = {"tiktok": pid, "tiktok_privacy": privacy}
        if privacy != "PUBLIC_TO_EVERYONE":
            out["tiktok_note"] = "publicado en privado: falta que TikTok apruebe la app para publicar en público"
        return out
    except Exception as e:
        return {"tiktok_error": str(e)[:250]}


# ------------------------------------------------------------------ copia pública de cada pieza (rama «redes» del repositorio)
def host_public(path, name):
    """Guarda la pieza en la rama «redes» de GitHub y devuelve su dirección pública (la usan Threads e Instagram)."""
    import base64
    tok, repo = env("GITHUB_TOKEN"), env("GITHUB_REPOSITORY")
    if not (tok and repo):
        return None
    api_base = f"https://api.github.com/repos/{repo}"
    h = {"Authorization": f"Bearer {tok}", "Accept": "application/vnd.github+json", "User-Agent": "valmont-bot"}

    def call(url, payload=None, method="GET"):
        data = json.dumps(payload).encode() if payload is not None else None
        req = urllib.request.Request(url, data=data, method=method, headers=h)
        with urllib.request.urlopen(req, timeout=120) as r:
            return json.loads(r.read().decode() or "{}")
    try:
        try:
            call(f"{api_base}/git/ref/heads/redes")
        except urllib.error.HTTPError:
            sha = call(f"{api_base}/git/ref/heads/main")["object"]["sha"]
            call(f"{api_base}/git/refs", {"ref": "refs/heads/redes", "sha": sha}, "POST")
        rel = f"redes/{name}"
        body = {"message": f"Pieza de redes {name}", "branch": "redes",
                "content": base64.b64encode(open(path, "rb").read()).decode()}
        try:   # si ya existe un archivo con ese nombre, se sustituye
            body["sha"] = call(f"{api_base}/contents/{rel}?ref=redes")["sha"]
        except Exception:
            pass
        call(f"{api_base}/contents/{rel}", body, "PUT")
        return f"https://raw.githubusercontent.com/{repo}/redes/{rel}"
    except Exception as e:
        log(f"No pude guardar la copia pública: {str(e)[:150]}")
        return None


# ------------------------------------------------------------------ Threads
def threads_publish(kind, url, text):
    token = env("THREADS_TOKEN")
    if not token:
        return {"threads": "sin llave THREADS_TOKEN"}
    if not url:
        return {"threads_error": "no hay dirección pública de la pieza"}
    base = "https://graph.threads.net/v1.0"
    try:
        import meta_publisher as mp
        try:   # renueva la llave para que no caduque (dura 60 días y se alarga en cada uso)
            req = urllib.request.Request(f"{base.rsplit('/v1.0', 1)[0]}/refresh_access_token?grant_type=th_refresh_token&access_token={token}")
            with urllib.request.urlopen(req, timeout=60) as r:
                token = json.loads(r.read().decode()).get("access_token", token)
        except Exception:
            pass
        fields = {"text": text[:480], "access_token": token}
        if kind == "photo":
            fields.update({"media_type": "IMAGE", "image_url": url})
        else:
            fields.update({"media_type": "VIDEO", "video_url": url})
        req = urllib.request.Request(f"{base}/me/threads", data=urllib.parse.urlencode(fields).encode(), method="POST")
        with urllib.request.urlopen(req, timeout=120) as r:
            cid = json.loads(r.read().decode())["id"]
        time.sleep(30 if kind == "photo" else 60)
        for _ in range(20):
            req = urllib.request.Request(f"{base}/{cid}?fields=status,error_message&access_token={token}")
            with urllib.request.urlopen(req, timeout=60) as r:
                st = json.loads(r.read().decode())
            if st.get("status") in ("FINISHED", None):
                break
            if st.get("status") == "ERROR":
                return {"threads_error": st.get("error_message", "Threads no pudo procesar la pieza")}
            time.sleep(10)
        req = urllib.request.Request(f"{base}/me/threads_publish", method="POST",
                                     data=urllib.parse.urlencode({"creation_id": cid, "access_token": token}).encode())
        with urllib.request.urlopen(req, timeout=120) as r:
            return {"threads": json.loads(r.read().decode()).get("id")}
    except urllib.error.HTTPError as e:
        return {"threads_error": e.read().decode()[:250]}
    except Exception as e:
        return {"threads_error": str(e)[:250]}


# ------------------------------------------------------------------ Telegram (copia de seguridad)
def telegram_piece(kind, path, cap, summary):
    if not tg_ready():
        return
    head = f"✦ Valmont · {summary}\n\n"
    try:
        if kind == "video":
            telegram("sendVideo", {"chat_id": env("TELEGRAM_CHAT_ID"), "caption": (head + cap)[:1000],
                                   "supports_streaming": "true"}, {"video": path})
        else:
            telegram("sendPhoto", {"chat_id": env("TELEGRAM_CHAT_ID"), "caption": (head + cap)[:1000]}, {"photo": path})
    except Exception as e:
        log(f"Telegram no aceptó la pieza: {str(e)[:150]}")


# ------------------------------------------------------------------ visto bueno por Telegram
APPROVALS = "aprobaciones.json"
WAIT_HOURS = 24


def ask_approval(item, files):
    """Manda la pieza por Telegram con dos botones: publicar ya / no publicar."""
    if not tg_ready():
        return False
    kb = json.dumps({"inline_keyboard": [[{"text": "✅ Publicar ya", "callback_data": f"vpub:{item['id']}"},
                                          {"text": "❌ No publicar", "callback_data": f"vno:{item['id']}"}]]})
    head = (f"✦ Valmont · {item['summary']}\n"
            f"Para Facebook, Instagram, Threads y TikTok. Si no contestas en {WAIT_HOURS} h, se publica sola.\n\n")
    ok = False
    for kind, path in files:
        try:
            last = kind == files[-1][0] and path == files[-1][1]
            fields = {"chat_id": env("TELEGRAM_CHAT_ID"), "caption": (head + item["caption"])[:1000]}
            if last:
                fields["reply_markup"] = kb
            telegram("sendVideo" if kind == "video" else "sendPhoto", fields,
                     {"video" if kind == "video" else "photo": path})
            ok = True
        except Exception as e:
            log(f"Telegram no aceptó la pieza: {str(e)[:150]}")
    return ok


def read_decisions():
    """Respuestas a los botones: las que guardó el asistente y las que aún esperan en Telegram."""
    dec = dict(load_json(APPROVALS, {}))
    if tg_ready():
        try:
            st = load_json("telegram_valmont.json", {"offset": 0})
            res = telegram("getUpdates", {"offset": st.get("offset", 0), "timeout": 0,
                                          "allowed_updates": json.dumps(["message", "callback_query"])}) or {}
            for u in res.get("result", []):
                cq = u.get("callback_query") or {}
                data = cq.get("data", "")
                if data.startswith(("vpub:", "vno:")):
                    act, iid = data.split(":", 1)
                    dec[iid] = "pub" if act == "vpub" else "no"
                    try:
                        telegram("answerCallbackQuery", {"callback_query_id": cq["id"],
                                                         "text": "✅ Se publica ahora" if act == "vpub" else "❌ No se publicará"})
                    except Exception:
                        pass
        except Exception as e:
            log(f"No pude leer las respuestas de Telegram: {str(e)[:120]}")
    return dec


def fetch(url, path, local=None):
    if not url:   # sin copia pública: se usa el archivo recién creado
        if local and os.path.exists(local):
            return local
        raise RuntimeError("la pieza no tiene copia pública ni archivo local")
    with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "valmont-bot"}), timeout=180) as r:
        open(path, "wb").write(r.read())
    return path


def publish_item(item, state):
    tmp = tempfile.mkdtemp(prefix="pub_")
    res = {"slot": item["slot"], "kind": item["kind"], "decision": item.get("decision", "")}
    cap = item["caption"]
    if item["kind"] == "leccion":
        loc = item.get("local", {})
        photo = fetch(item["urls"]["photo"], os.path.join(tmp, "leccion.jpg"), loc.get("photo"))
        video = fetch(item["urls"]["video"], os.path.join(tmp, "leccion.mp4"), loc.get("video"))
        res.update(meta_publish("photo", photo, cap))
        res.update(threads_publish("photo", item["urls"]["photo"], cap))
        res.update(tiktok_publish(video, tiktok_title(cap), state))
    else:
        video = fetch(item["urls"]["video"], os.path.join(tmp, "valmont.mp4"), item.get("local", {}).get("video"))
        res.update(meta_publish("video", video, cap))
        res.update(threads_publish("video", item["urls"]["video"], cap))
        res.update(tiktok_publish(video, tiktok_title(cap), state))
    ok = [n for n, k in (("Instagram", "instagram"), ("Facebook", "facebook"), ("Threads", "threads"), ("TikTok", "tiktok"))
          if res.get(k) and not str(res.get(k)).startswith("sin ")]
    errs = {k: v for k, v in res.items() if k.endswith("_error")}
    missing = [v for k, v in res.items() if k in ("meta", "threads", "tiktok") and str(v).startswith("sin ")]
    why = "con tu visto bueno" if item.get("decision") == "pub" else f"sin respuesta en {WAIT_HOURS} h"
    msg = f"✦ Valmont · {item['summary']} ({why}): publicado en {', '.join(ok) if ok else 'ninguna red todavía'}."
    if missing:
        msg += "\nFaltan llaves para: " + "; ".join(missing) + "."
    if errs:
        msg += "\n" + "\n".join(f"• {k.replace('_error', '')}: {v[:160]}" for k, v in errs.items())
    if res.get("tiktok_note"):
        msg += f"\n• TikTok: {res['tiktok_note']}"
    notify(msg)
    log(json.dumps(res, ensure_ascii=False))
    return res


def process_pending(state):
    pend = state.get("pending", [])
    if not pend:
        return
    dec = read_decisions()
    now = time.time()
    keep = []
    for it in pend:
        d = dec.get(it["id"])
        if d == "no":
            state["log"] = (state.get("log", []) + [{"slot": it["slot"], "kind": it["kind"], "decision": "rechazada"}])[-120:]
            notify(f"✦ Valmont · {it['summary']}: no se publica, como has pedido.")
            continue
        if d == "pub" or now - it["created"] >= WAIT_HOURS * 3600:
            it["decision"] = d or "auto"
            state["log"] = (state.get("log", []) + [publish_item(it, state)])[-120:]
            continue
        keep.append(it)
    state["pending"] = keep
    used = {it["id"] for it in pend}
    save_json(APPROVALS, {k: v for k, v in dec.items() if k not in used or k in {i["id"] for i in keep}})


# ------------------------------------------------------------------ principal
def current_slot(now_utc):
    """Devuelve TODOS los turnos de hoy que ya han pasado (para recuperar los perdidos)."""
    madrid = now_utc + timedelta(hours=1)   # Madrid en invierno (UTC+1)
    if 3 < madrid.month < 10 or (madrid.month == 3 and madrid.day >= 29) or (madrid.month == 10 and madrid.day < 25):
        madrid = now_utc + timedelta(hours=2)  # horario de verano aproximado
    passed = [(f"{madrid:%Y-%m-%d}-{h}", SLOTS_MADRID[h]) for h in sorted(SLOTS_MADRID) if h <= madrid.hour]
    return passed, madrid


def create_item(slot, kind, state):
    rng = random.Random(slot)
    tmp = tempfile.mkdtemp(prefix="valmont_")
    iid = slot.replace(":", "").replace(" ", "")
    if kind == "leccion":
        used = state.get("lessons", [])[-(len(LESSONS) - 1):]
        idx = rng.choice([i for i in range(len(LESSONS)) if i not in used] or list(range(len(LESSONS))))
        lesson = LESSONS[idx]
        state["lessons"] = (state.get("lessons", []) + [idx])[-60:]
        cap = lesson_caption(lesson)
        photo = os.path.join(tmp, "leccion.jpg")
        lesson_card(lesson, "es").save(photo, "JPEG", quality=93)
        video = lesson_video(lesson, os.path.join(tmp, "leccion.mp4"))
        item = {"id": iid, "slot": slot, "kind": kind, "caption": cap, "created": time.time(),
                "summary": f"Lección del día: {lesson[0].capitalize()}",
                "urls": {"photo": host_public(photo, f"{iid}-leccion.jpg"), "video": host_public(video, f"{iid}-leccion.mp4")}}
        files = [("photo", photo), ("video", video)]
    else:
        cat = [p for p in load_json("catalog.json", {"products": []}).get("products", [])
               if p.get("images") and p.get("kind") in ("book", "guide", "course")]
        used = set(state.get("products", [])[-12:])
        pool = [p for p in cat if p["id"] not in used] or cat
        rng.shuffle(pool)
        items, langs = [], set()
        for p in pool:
            if p.get("kind") + p.get("lang", "") in langs:
                continue
            langs.add(p.get("kind") + p.get("lang", ""))
            items.append(p)
            if len(items) == 2:
                break
        state["products"] = (state.get("products", []) + [p["id"] for p in items])[-60:]
        cap = product_caption(items)
        video = product_video(items, os.path.join(tmp, "valmont.mp4"), slot)
        item = {"id": iid, "slot": slot, "kind": kind, "caption": cap, "created": time.time(),
                "summary": "Vídeo del día", "urls": {"video": host_public(video, f"{iid}-video.mp4")}}
        files = [("video", video)]
    if not all(item["urls"].values()):
        log("Sin copia pública de la pieza: se publica directamente.")
        item["decision"] = "auto"
        item["local"] = dict(files)
        ask_approval(item, files)
        res = publish_item(item, state)
        item.pop("local", None)
        return res
    if not ask_approval(item, files):
        item["decision"] = "auto"
        return publish_item(item, state)
    state.setdefault("pending", []).append(item)
    return {"slot": slot, "kind": kind, "estado": "esperando tu visto bueno en Telegram"}


def main():
    force = "--ahora" in sys.argv
    now = datetime.now(timezone.utc)
    slots, madrid = current_slot(now)
    state = load_json(STATE_FILE, {"done": [], "lessons": [], "products": [], "log": [], "pending": []})
    for k in ("done", "lessons", "products", "log", "pending"):
        state.setdefault(k, [])
    process_pending(state)                     # 1) lo que ya tiene respuesta o lleva 24 h esperando
    save_json(STATE_FILE, state)
    if force:
        kind = sys.argv[sys.argv.index("--ahora") + 1] if len(sys.argv) > sys.argv.index("--ahora") + 1 else "leccion"
        slots = [(f"manual-{now:%Y%m%d%H%M}", kind)]
    todo = [(sl, kd) for sl, kd in slots if sl not in state["done"]]
    if not todo:
        log(f"Sin pieza nueva ahora (son las {madrid:%H:%M} en Madrid).")
    for slot, kind in todo:                    # 2) todas las piezas de hoy que falten
        try:
            res = create_item(slot, kind, state)
        except Exception as e:
            res = {"slot": slot, "error": str(e)[:300]}
            log(f"Error creando {slot}: {e}")
            try:
                notify(f"⚠️ Valmont redes: no se pudo crear la pieza {slot}. Se reintenta en la próxima vuelta.")
            except Exception:
                pass
            continue
        state["done"] = (state["done"] + [slot])[-200:]
        state["log"] = (state["log"] + [res])[-120:]
        log(json.dumps(res, ensure_ascii=False))
        save_json(STATE_FILE, state)           # se guarda tras cada pieza
    save_json(STATE_FILE, state)
    return 0


if __name__ == "__main__":
    sys.exit(main())
