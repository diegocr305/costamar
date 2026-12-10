# -*- coding: utf-8 -*-
"""Piezas para redes sociales de Costa Mar con la marca (colores, logo y tipografias del correo del Club).

    post(foto, salida, ...)      -> JPG 1080x1350 (feed Instagram/Facebook, 4:5)
    historia(foto, salida, ...)  -> JPG 1080x1920 (historias, 9:16)
    reel(fuentes, salida, ...)   -> MP4 1080x1920 con FFmpeg. Acepta fotos (zoom suave) y videos (tramo elegido).

Los textos se dibujan con Pillow y se superponen con FFmpeg, asi no dependemos de fuentes dentro de FFmpeg.
Requiere: pip install pillow ; FFmpeg en el PATH (winget install Gyan.FFmpeg)."""
from __future__ import annotations

import shutil
import subprocess
import tempfile
from dataclasses import dataclass
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageOps

ROOT = Path(__file__).resolve().parents[2]
LOGO = ROOT / "apps" / "web" / "src" / "assets" / "brand" / "costamar-logo.png"
FONTS = Path(r"C:\Windows\Fonts")

NAVY, TEAL, TEAL_L, ORANGE, CREAM, INK = "#193D48", "#70C2C0", "#A6DEDB", "#E08316", "#F7F4EE", "#172E38"
SERIF, SANS, SANS_B, SANS_SB = "georgia.ttf", "segoeui.ttf", "segoeuib.ttf", "seguisb.ttf"
CUENTA = "@costamarbarracevichera"
VIDEO_EXT = {".mp4", ".mov", ".m4v", ".avi", ".mkv", ".3gp", ".webm"}


def font(name: str, size: int) -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(str(FONTS / name), size)


def ffmpeg_bin() -> str:
    exe = shutil.which("ffmpeg")
    if exe:
        return exe
    for p in (Path.home() / "AppData/Local/Microsoft/WinGet/Packages").glob("Gyan.FFmpeg*/**/bin/ffmpeg.exe"):
        return str(p)
    raise RuntimeError("No encuentro FFmpeg. Instalar con: winget install Gyan.FFmpeg")


def cover(img: Image.Image, w: int, h: int, focus_y: float = .5) -> Image.Image:
    """Recorta para llenar w x h sin deformar. focus_y = donde esta lo importante (0 arriba, 1 abajo)."""
    img = ImageOps.exif_transpose(img).convert("RGB")
    s = max(w / img.width, h / img.height)
    img = img.resize((round(img.width * s), round(img.height * s)), Image.LANCZOS)
    x = (img.width - w) // 2
    y = int((img.height - h) * min(max(focus_y, 0), 1))
    return img.crop((x, y, x + w, y + h))


def wrap(draw: ImageDraw.ImageDraw, text: str, fnt, max_w: int) -> list[str]:
    lines, cur = [], ""
    for word in text.split():
        t = (cur + " " + word).strip()
        if draw.textlength(t, font=fnt) <= max_w:
            cur = t
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def logo_chip(height: int) -> Image.Image:
    lg = Image.open(LOGO).convert("RGBA")
    lg = lg.resize((round(lg.width * height / lg.height), height), Image.LANCZOS)
    pad = height // 6
    chip = Image.new("RGBA", (lg.width + 2 * pad, lg.height + 2 * pad), (0, 0, 0, 0))
    ImageDraw.Draw(chip).rounded_rectangle((0, 0, chip.width - 1, chip.height - 1), radius=pad * 2, fill="white")
    chip.alpha_composite(lg, (pad, pad))
    return chip


def gradient(w: int, h: int, start: float, alpha: int = 235) -> Image.Image:
    """Degradado azul marino de abajo hacia arriba desde 'start' (0..1) para que el texto se lea sobre la foto."""
    g = Image.new("L", (1, h), 0)
    for y in range(h):
        t = (y / h - start) / (1 - start)
        g.putpixel((0, y), int(alpha * min(max(t, 0), 1) ** .75))
    mask = g.resize((w, h))
    layer = Image.new("RGBA", (w, h), NAVY)
    layer.putalpha(mask)
    return layer


@dataclass
class Textos:
    etiqueta: str = ""          # ej. "MIÉRCOLES FAMILIAR"
    titulo: str = ""            # ej. "Barco Costa Mar Familiar"
    detalle: str = ""           # ej. "+ 2 postres de regalo"
    pie: str = "Quillota · Reserva por WhatsApp +56 9 6283 8538"
    precio: str = ""            # ej. "$55.990" (opcional)


def overlay(w: int, h: int, t: Textos, zona: float) -> Image.Image:
    """Capa transparente con degradado, logo y textos. El bloque de texto se apila desde abajo segun su largo,
    sin subir de 'zona' (0..1); si no cabe, reduce la letra."""
    lay = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    m = round(w * .074)
    fp = font(SANS, round(w * .03))
    for escala in (1, .9, .8, .7):
        bloques = []  # (tipo, lineas, fuente, color, alto_linea)
        if t.etiqueta:
            f = font(SANS_B, round(w * .036 * escala))
            bloques.append(("tag", [t.etiqueta], f, INK, f.size + 2 * round(w * .016)))
        if t.titulo:
            f = font(SERIF, round(w * .085 * escala))
            bloques.append(("txt", wrap(d, t.titulo, f, w - 2 * m)[:3], f, "white", round(f.size * 1.12)))
        if t.detalle:
            f = font(SANS_SB, round(w * .046 * escala))
            bloques.append(("txt", wrap(d, t.detalle, f, w - 2 * m)[:3], f, TEAL_L, round(f.size * 1.3)))
        if t.precio:
            f = font(SANS_B, round(w * .06 * escala))
            bloques.append(("txt", [t.precio], f, "white", round(f.size * 1.3)))
        gap = round(w * .022)
        alto = sum(len(l) * lh for _, l, _, _, lh in bloques) + gap * (len(bloques) - 1)
        fondo = h - m - fp.size - round(w * .06)  # limite inferior del bloque (encima del pie)
        y = fondo - alto
        if y >= h * zona:
            break
    lay.alpha_composite(gradient(w, h, max(min(y / h - .2, zona - .2), .15)))
    d = ImageDraw.Draw(lay)
    chip = logo_chip(round(w * .085))
    lay.alpha_composite(chip, (m, m))
    sh = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    ds = ImageDraw.Draw(sh)
    ys = y
    for tipo, lineas, f, col, lh in bloques:
        if tipo != "tag":
            for line in lineas:
                ds.text((m + 2, ys + 3), line, font=f, fill=(0, 0, 0, 170))
                ys += lh
        else:
            ys += lh
        ys += gap
    lay.alpha_composite(sh.filter(ImageFilter.GaussianBlur(6)))
    d = ImageDraw.Draw(lay)
    for tipo, lineas, f, col, lh in bloques:
        if tipo == "tag":
            ph, pw = round(w * .016), round(w * .03)
            tw = d.textlength(lineas[0], font=f)
            d.rounded_rectangle((m, y, m + tw + 2 * pw, y + lh), radius=lh // 2, fill=ORANGE)
            d.text((m + pw, y + ph - round(f.size * .12)), lineas[0], font=f, fill=col)
            y += lh
        else:
            for line in lineas:
                d.text((m, y), line, font=f, fill=col)
                y += lh
        y += gap
    if t.pie:
        d.text((m, h - m - fp.size), t.pie, font=fp, fill="#DCE9EA")
        yl = h - m - fp.size - round(w * .025)
        d.line((m, yl, m + round(w * .12), yl), fill=TEAL, width=4)
    return lay


def imagen(src: Path | str, t: float = 0.0) -> Image.Image:
    """Abre una foto, o toma el cuadro del segundo t si es un video."""
    src = Path(src)
    if src.suffix.lower() not in VIDEO_EXT:
        return Image.open(src)
    with tempfile.TemporaryDirectory() as tmp:
        out = Path(tmp) / "cuadro.jpg"
        subprocess.run([ffmpeg_bin(), "-y", "-loglevel", "error", "-ss", f"{t}", "-i", str(src), "-frames:v", "1",
                        "-q:v", "2", str(out)], check=True)
        return Image.open(out).copy()


def _foto(src: Path | str, w: int, h: int, focus_y: float, t: float = 0.0) -> Image.Image:
    return cover(imagen(src, t), w, h, focus_y).convert("RGBA")


def pagina_chip(img: Image.Image, texto: str) -> None:
    """Indicador de carrusel arriba a la derecha (ej. 2/6)."""
    d = ImageDraw.Draw(img)
    f = font(SANS_B, 34)
    tw = d.textlength(texto, font=f)
    x1, y0 = img.width - 80, 96
    d.rounded_rectangle((x1 - tw - 44, y0, x1, y0 + 62), radius=31, fill=(25, 61, 72, 210))
    d.text((x1 - tw - 22, y0 + 9), texto, font=f, fill="white")


def rotulo(w: int, h: int, texto: str) -> Image.Image:
    """Capa de subtitulo corto para una toma de reel (3-6 palabras), legible sin sonido."""
    lay = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    lay.alpha_composite(logo_chip(90), (80, 80))
    d = ImageDraw.Draw(lay)
    f = font(SANS_B, 72)
    lineas = wrap(d, texto, f, w - 260)[:2]
    lh = round(f.size * 1.2)
    bw = max(d.textlength(l, font=f) for l in lineas) + 80
    bh = lh * len(lineas) + 50
    y0 = round(h * .70)
    d.rounded_rectangle(((w - bw) / 2, y0, (w + bw) / 2, y0 + bh), radius=28, fill=(25, 61, 72, 225))
    for i, l in enumerate(lineas):
        d.text(((w - d.textlength(l, font=f)) / 2, y0 + 22 + i * lh), l, font=f, fill="white")
    return lay


def post(foto, salida, t: Textos, focus_y: float = .45, pagina: str = "", inicio: float = 0.0) -> Path:
    w, h = 1080, 1350
    img = _foto(foto, w, h, focus_y, inicio)
    img.alpha_composite(overlay(w, h, t, .6))
    if pagina:
        pagina_chip(img, pagina)
    salida = Path(salida)
    salida.parent.mkdir(parents=True, exist_ok=True)
    img.convert("RGB").save(salida, quality=92)
    return salida


def historia(foto, salida, t: Textos, focus_y: float = .4, inicio: float = 0.0) -> Path:
    w, h = 1080, 1920
    img = _foto(foto, w, h, focus_y, inicio)
    img.alpha_composite(overlay(w, h, t, .62))
    salida = Path(salida)
    salida.parent.mkdir(parents=True, exist_ok=True)
    img.convert("RGB").save(salida, quality=92)
    return salida


def cierre(salida, titulo: str, detalle: str, pie: str = "Reserva por WhatsApp +56 9 6283 8538",
           h: int = 1920, extra: str = "", pagina: str = "") -> Path:
    """Placa final (reel 1080x1920 o carrusel 1080x1350): fondo de marca, logo grande, llamado a la accion."""
    w = 1080
    img = Image.new("RGBA", (w, h), NAVY)
    d = ImageDraw.Draw(img)
    d.rectangle((0, 0, w, 22), fill=TEAL)
    chip = logo_chip(260 if h > 1500 else 200)
    y0 = round(h * (.27 if h > 1500 else .12))
    img.alpha_composite(chip, ((w - chip.width) // 2, y0))
    y = y0 + chip.height + (90 if h > 1500 else 60)
    for txt, f, col in ((titulo, font(SERIF, 84), "white"), (detalle, font(SANS_SB, 50), TEAL_L)):
        for line in wrap(d, txt, f, w - 160):
            d.text(((w - d.textlength(line, font=f)) / 2, y), line, font=f, fill=col)
            y += round(f.size * 1.25)
        y += 30
    f = font(SANS_B, 44)
    bw = d.textlength(pie, font=f) + 90
    d.rounded_rectangle(((w - bw) / 2, y + 40, (w + bw) / 2, y + 40 + 110), radius=55, fill=ORANGE)
    d.text(((w - d.textlength(pie, font=f)) / 2, y + 68), pie, font=f, fill=INK)
    if extra:
        f = font(SANS_SB, 40)
        y2 = y + 200
        for line in wrap(d, extra, f, w - 200):
            d.text(((w - d.textlength(line, font=f)) / 2, y2), line, font=f, fill=TEAL_L)
            y2 += round(f.size * 1.3)
    f = font(SANS, 40)
    d.text(((w - d.textlength(CUENTA, font=f)) / 2, h - (200 if h > 1500 else 120)), CUENTA, font=f, fill="#DCE9EA")
    if pagina:
        pagina_chip(img, pagina)
    salida = Path(salida)
    img.convert("RGB").save(salida, quality=95)
    return salida


@dataclass
class Toma:
    fuente: str | Path          # foto o video
    texto: Textos | None = None # texto encima (None = sin texto)
    inicio: float = 0.0         # segundo de inicio si es video
    dur: float = 3.0            # duracion del tramo
    focus_y: float = .45
    rotulo: str = ""            # subtitulo corto de la toma (si no hay texto completo)



def reel(tomas: list[Toma], salida, cierre_titulo: str, cierre_detalle: str, fps: int = 30) -> Path:
    """Arma un reel vertical: cada toma (foto con zoom suave o tramo de video) con su texto, mas una placa final."""
    ff = ffmpeg_bin()
    w, h = 1080, 1920
    salida = Path(salida)
    salida.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory() as tmp:
        tmp = Path(tmp)
        partes = []
        for i, tm in enumerate(tomas + [None]):
            ov = tmp / f"ov{i}.png"
            if tm is None:  # placa final
                src = cierre(tmp / "cierre.jpg", cierre_titulo, cierre_detalle)
                Image.new("RGBA", (w, h), (0, 0, 0, 0)).save(ov)
                tm = Toma(src, None, dur=2.5)
            elif tm.texto:
                overlay(w, h, tm.texto, .64).save(ov)
            elif tm.rotulo:
                rotulo(w, h, tm.rotulo).save(ov)
            else:
                lay = Image.new("RGBA", (w, h), (0, 0, 0, 0))
                lay.alpha_composite(logo_chip(90), (80, 80))
                lay.save(ov)
            out = tmp / f"p{i}.mp4"
            n = round(tm.dur * fps)
            if Path(tm.fuente).suffix.lower() in VIDEO_EXT:
                vin = ["-ss", f"{tm.inicio}", "-t", f"{tm.dur}", "-i", str(tm.fuente)]
                vf = (f"[0:v]scale={w}:{h}:force_original_aspect_ratio=increase,crop={w}:{h},setsar=1,fps={fps}[b];"
                      f"[b][1:v]overlay=0:0,format=yuv420p[v]")
            else:
                base = tmp / f"f{i}.jpg"
                cover(imagen(tm.fuente), w * 2, h * 2, tm.focus_y).save(base, quality=95)  # margen para el zoom
                vin = ["-loop", "1", "-t", f"{tm.dur}", "-i", str(base)]
                vf = (f"[0:v]zoompan=z='min(1+0.10*on/{n},1.10)':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':"
                      f"d={n}:s={w}x{h}:fps={fps},setsar=1[b];[b][1:v]overlay=0:0,format=yuv420p[v]")
            cmd = [ff, "-y", "-loglevel", "error", *vin, "-i", str(ov), "-filter_complex", vf, "-map", "[v]",
                   "-frames:v", str(n), "-c:v", "libx264", "-preset", "medium", "-crf", "20", "-r", str(fps), "-an", str(out)]
            subprocess.run(cmd, check=True)
            partes.append(out)
        lista = tmp / "lista.txt"
        lista.write_text("".join(f"file '{p.as_posix()}'\n" for p in partes), encoding="utf-8")
        # sin audio: la musica se agrega en Instagram (biblioteca con derechos)
        subprocess.run([ff, "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", str(lista),
                        "-c:v", "libx264", "-preset", "medium", "-crf", "20", "-pix_fmt", "yuv420p",
                        "-movflags", "+faststart", str(salida)], check=True)
    return salida
