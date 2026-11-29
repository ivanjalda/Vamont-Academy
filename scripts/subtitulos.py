#!/usr/bin/env python3
"""
Valmont & Co. — SUBTÍTULOS de los cursos en vídeo (gratis, en GitHub Actions).

Descarga los vídeos de un curso desde su carpeta de Google Drive (enlace «cualquiera con el enlace»),
los escucha con Whisper (inteligencia artificial gratuita que funciona dentro de GitHub) y crea:
  • subtítulos en INGLÉS (.en.srt) → para vender el curso también en inglés;
  • subtítulos en ESPAÑOL (.es.srt) → accesibilidad y Udemy/Hotmart.
Los archivos salen como «artifact» del workflow (botón de descarga en la página de la ejecución).
Uso: python scripts/subtitulos.py <id-del-curso>   (los ids están en COURSES)
"""
import glob
import json
import os
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
COURSES = {  # id del producto -> carpeta de Drive con los vídeos
    "trading-course-in-spanish": "16CC7NU_3G6NHWLbnNQIruzR7fGDFwuNp",
    "real-estate-courses-on-the-stock-market-in-spanish": "1SgkGG8EYvYyIbnxWainMJVt8I4wEDthR",
    "learn-about-the-stock-market-course-in-spanish": "1MZ4h5nyFetuxdgFWhOqHTSevq-SuLFHJ",
}
VIDEO = (".mp4", ".mov", ".m4v", ".mkv", ".webm")


def log(m):
    print(f"[subtitulos] {m}", flush=True)


def srt_time(t):
    h, r = divmod(t, 3600)
    m, s = divmod(r, 60)
    return f"{int(h):02d}:{int(m):02d}:{int(s):02d},{int((s % 1) * 1000):03d}"


def write_srt(segments, path):
    with open(path, "w", encoding="utf-8") as f:
        for i, s in enumerate(segments, 1):
            f.write(f"{i}\n{srt_time(s.start)} --> {srt_time(s.end)}\n{s.text.strip()}\n\n")


def main():
    cid = sys.argv[1] if len(sys.argv) > 1 else ""
    if cid not in COURSES:
        log(f"Curso desconocido. Usa uno de: {', '.join(COURSES)}")
        return 1
    src = os.path.join(ROOT, "_videos", cid)
    out = os.path.join(ROOT, "_subtitulos", cid)
    os.makedirs(src, exist_ok=True)
    os.makedirs(out, exist_ok=True)
    import gdown
    gdown.download_folder(id=COURSES[cid], output=src, quiet=False, remaining_ok=True)
    for arc in glob.glob(os.path.join(src, "**", "*.rar"), recursive=True) + glob.glob(os.path.join(src, "**", "*.zip"), recursive=True):
        log(f"Descomprimiendo {os.path.basename(arc)}")
        subprocess.run(["7z", "x", "-y", f"-o{os.path.dirname(arc)}", arc], check=False)
    vids = sorted(p for p in glob.glob(os.path.join(src, "**", "*"), recursive=True) if p.lower().endswith(VIDEO))
    log(f"{len(vids)} vídeos encontrados.")
    from faster_whisper import WhisperModel
    model = WhisperModel(os.environ.get("WHISPER_MODEL", "small"), device="cpu", compute_type="int8")
    done = []
    for v in vids:
        base = os.path.splitext(os.path.basename(v))[0]
        log(f"Español: {base}")
        seg, _ = model.transcribe(v, language="es", task="transcribe", vad_filter=True)
        write_srt(list(seg), os.path.join(out, base + ".es.srt"))
        log(f"Inglés: {base}")
        seg, _ = model.transcribe(v, language="es", task="translate", vad_filter=True)
        write_srt(list(seg), os.path.join(out, base + ".en.srt"))
        done.append(base)
    with open(os.path.join(out, "LEEME.txt"), "w", encoding="utf-8") as f:
        f.write("Subtítulos de Valmont & Co.\n.es.srt = español · .en.srt = inglés\n"
                "Súbelos junto a cada vídeo en Udemy, Hotmart o YouTube (opción «Subir subtítulos»), "
                "o guárdalos en la carpeta de Drive del curso con el mismo nombre que el vídeo.\n\n" + "\n".join(done))
    log(f"Listo: {len(done)} vídeos con subtítulos en español e inglés.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
