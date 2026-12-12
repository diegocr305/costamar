# -*- coding: utf-8 -*-
"""Piezas para redes de Costa Mar, estilo editorial: foto de protagonista con tono oscuro, titulo grande condensado,
acento manuscrito en naranjo, poco texto y el logo como firma.

    post(foto, salida, Textos)      -> JPG 1080x1350 (feed 4:5)
    historia(foto, salida, Textos)  -> JPG 1080x1920 (historias 9:16, con boton de reserva)
    reel([Toma...], salida, ...)    -> MP4 1080x1920 (FFmpeg). Fotos con zoom suave o tramos de video, subtitulos cortos.
    cierre(salida, ...)             -> placa final de reel o de carrusel

Logos sin fondo en tools/redes/marca (python tools/redes/logos.py).
Requiere Pillow y FFmpeg."""
from __future__ import annotations

import shutil
import subprocess
import tempfile
from dataclasses import dataclass
from pathlib import Path

from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageFont, ImageOps

ROOT = Path(__file__).resolve().parents[2]
MARCA = Path(__file__).parent / "marca"
LOGO_COLOR = MARCA / "costamar-logo-color.png"
LOGO_BLANCO = MARCA / "costamar-logo-blanco.png"
FONTS = Path(r"C:\Windows\Fonts")

NAVY, NOCHE, TEAL, TEAL_L, ORANGE, GOLD, CREAM, INK = (
    "#193D48", "#0C171C", "#70C2C0", "#A6DEDB", "#E08316", "#F2A541", "#F7F4EE", "#172E38")
SANS, SANS_B, SANS_SB = "segoeui.ttf", "segoeuib.ttf", "seguisb.ttf"
CUENTA = "@costamarbarracevichera"
VIDEO_EXT = {".mp4", ".mov", ".m4v", ".avi", ".mkv", ".3gp", ".webm"}


# ------------------------------------------------------------------ utilidades
def font(name: str, size: int) -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(str(FONTS / name), size)


def display(size: int) -> ImageFont.FreeTypeFont:
    """Titulo: Bahnschrift Bold Condensed (incluida en Windows)."""
    f = ImageFont.truetype(str(FONTS / "bahnschrift.ttf"), size)
    f.set_variation_by_name("Bold Condensed")
    return f


def script(size: int) -> ImageFont.FreeTypeFont:
    """Acento manuscrito: Brush Script MT; si no esta, Segoe Script."""
    p = FONTS / "BRUSHSCI.TTF"
    return ImageFont.truetype(str(p if p.exists() else FONTS / "segoescb.ttf"), size)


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


def tono(img: Image.Image) -> Image.Image:
    """Tono editorial: algo mas de contraste y color, un poco mas oscuro, vineta suave."""
    img = ImageEnhance.Contrast(img.convert("RGB")).enhance(1.08)
    img = ImageEnhance.Color(img).enhance(1.06)
    img = ImageEnhance.Brightness(img).enhance(.94)
    w, h = img.size
    vin = Image.new("L", (w, h), 0)
    ImageDraw.Draw(vin).ellipse((-w * .25, -h * .2, w * 1.25, h * 1.2), fill=255)
    vin = vin.filter(ImageFilter.GaussianBlur(w * .12))
    dark = Image.new("RGB", (w, h), NOCHE)
    return Image.composite(img, Image.blend(img, dark, .55), vin)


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


def logo(height: int, variante: str = "blanco") -> Image.Image:
    lg = Image.open(LOGO_BLANCO if variante == "blanco" else LOGO_COLOR).convert("RGBA")
    return lg.resize((round(lg.width * height / lg.height), height), Image.LANCZOS)


def degradado(w: int, h: int, desde: float, hasta: float, alpha: int, arriba: bool) -> Image.Image:
    """Franja oscura que se desvanece: arriba=True oscuro arriba; desde/hasta en fraccion de alto."""
    g = Image.new("L", (1, h), 0)
    for y in range(h):
        p = y / h
        t = (hasta - p) / (hasta - desde) if arriba else (p - desde) / (hasta - desde)
        g.putpixel((0, y), int(alpha * min(max(t, 0), 1) ** 1.4))
    lay = Image.new("RGBA", (w, h), NOCHE)
    lay.putalpha(g.resize((w, h)))
    return lay


def texto_sombra(lay: Image.Image, xy, txt: str, f, fill, sombra: int = 150, radio: int = 8, espaciado: int = 0) -> None:
    sh = Image.new("RGBA", lay.size, (0, 0, 0, 0))
    dibujar(ImageDraw.Draw(sh), (xy[0] + 2, xy[1] + 4), txt, f, (0, 0, 0, sombra), espaciado)
    lay.alpha_composite(sh.filter(ImageFilter.GaussianBlur(radio)))
    dibujar(ImageDraw.Draw(lay), xy, txt, f, fill, espaciado)


def dibujar(d: ImageDraw.ImageDraw, xy, txt: str, f, fill, espaciado: int = 0) -> None:
    if not espaciado:
        d.text(xy, txt, font=f, fill=fill)
        return
    x, y = xy
    for ch in txt:
        d.text((x, y), ch, font=f, fill=fill)
        x += d.textlength(ch, font=f) + espaciado


def ancho(d: ImageDraw.ImageDraw, txt: str, f, espaciado: int = 0) -> float:
    return d.textlength(txt, font=f) + espaciado * max(len(txt) - 1, 0)


# ------------------------------------------------------------------ capa de texto editorial
@dataclass
class Textos:
    etiqueta: str = ""     # linea chica arriba, ej. "MIÉRCOLES"
    titulo: str = ""       # grande condensado, ej. "Barco Familiar"
    acento: str = ""       # manuscrito naranjo bajo el titulo, ej. "para compartir"
    detalle: str = ""      # una linea, ej. "+ 2 postres de regalo"
    precio: str = ""       # ej. "$55.990"
    pie: str = ""          # boton inferior (historias), ej. "Reserva por WhatsApp"


def capa(w: int, h: int, t: Textos, historia_: bool = False) -> Image.Image:
    """Capa transparente: sombra superior, bloque de titulo arriba, precio y logo abajo."""
    lay = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    m = round(w * .08)
    d = ImageDraw.Draw(lay)
    top = round(h * (.075 if historia_ else .06))
    # medir bloque superior para dimensionar la sombra
    size = round(w * (.15 if historia_ else .135))
    while True:
        ft = display(size)
        lineas = wrap(d, t.titulo.upper(), ft, w - 2 * m)
        if len(lineas) <= 2 or size < w * .08:
            break
        size -= 6
    lh = round(ft.size * .98)
    fe = font(SANS_B, round(w * .029))
    fa = script(round(w * (.105 if historia_ else .095)))
    fd = font(SANS_SB, round(w * .037))
    alto = (fe.size + round(w * .05) if t.etiqueta else 0) + len(lineas) * lh + \
        (round(fa.size * .75) if t.acento else 0) + (round(fd.size * 1.6) if t.detalle else 0)
    lay.alpha_composite(degradado(w, h, 0, min((top + alto) / h + .16, .62), 235, arriba=True))
    lay.alpha_composite(degradado(w, h, .74, 1, 215, arriba=False))
    y = top
    if t.etiqueta:
        txt = t.etiqueta.upper()
        texto_sombra(lay, (m, y), txt, fe, GOLD, 120, 6, espaciado=round(w * .006))
        lw = ancho(d, txt, fe, round(w * .006))
        d = ImageDraw.Draw(lay)
        d.line((m + lw + 18, y + fe.size * .62, m + lw + 18 + w * .08, y + fe.size * .62), fill=GOLD, width=3)
        y += fe.size + round(w * .05)
    for line in lineas:
        texto_sombra(lay, (m - round(w * .004), y), line, ft, CREAM, 140, 10)
        y += lh
    if t.acento:
        aw = ImageDraw.Draw(lay).textlength(t.acento, font=fa)
        x = max(m + round(w * .06), min(w - m - aw, m + round(w * .18)))
        texto_sombra(lay, (x, y - round(fa.size * .42)), t.acento, fa, GOLD, 160, 8)
        y += round(fa.size * .75)
    if t.detalle:
        texto_sombra(lay, (m, y + round(fd.size * .3)), t.detalle, fd, "white", 170, 8)
    # abajo: precio a la izquierda, logo firma al centro, boton en historias
    lg = logo(round(w * (.12 if historia_ else .13)))
    yb = h - m - lg.height
    if historia_ and t.pie:
        fb = font(SANS_B, round(w * .038))
        bw, bh = ImageDraw.Draw(lay).textlength(t.pie, font=fb) + 90, round(fb.size * 2.3)
        yb_btn = yb - bh - round(w * .05)
        d = ImageDraw.Draw(lay)
        d.rounded_rectangle(((w - bw) / 2, yb_btn, (w + bw) / 2, yb_btn + bh), radius=bh // 2, fill=ORANGE)
        d.text(((w - d.textlength(t.pie, font=fb)) / 2, yb_btn + (bh - fb.size) / 2 - fb.size * .12), t.pie, font=fb, fill=INK)
    if t.precio:
        fp = display(round(w * .085))
        yp = h - m - fp.size
        texto_sombra(lay, (m, yp), t.precio, fp, CREAM, 170, 8)
        dl = ImageDraw.Draw(lay)
        dl.line((m, yp - 18, m + w * .1, yp - 18), fill=GOLD, width=4)
        lay.alpha_composite(lg, (w - m - lg.width, yb))
    else:
        lay.alpha_composite(lg, ((w - lg.width) // 2, yb))
    return lay


def pagina_chip(img: Image.Image, texto: str) -> None:
    d = ImageDraw.Draw(img)
    f = font(SANS_SB, 30)
    tw = d.textlength(texto, font=f)
    x1, y0 = img.width - 60, 60
    d.rounded_rectangle((x1 - tw - 36, y0, x1, y0 + 52), radius=26, fill=(12, 23, 28, 170))
    d.text((x1 - tw - 18, y0 + 8), texto, font=f, fill=CREAM)


def _foto(src, w: int, h: int, focus_y: float, t: float = 0.0) -> Image.Image:
    return tono(cover(imagen(src, t), w, h, focus_y)).convert("RGBA")


def _guardar(img: Image.Image, salida) -> Path:
    salida = Path(salida)
    salida.parent.mkdir(parents=True, exist_ok=True)
    img.convert("RGB").save(salida, quality=93)
    return salida


def post(foto, salida, t: Textos, focus_y: float = .55, pagina: str = "", inicio: float = 0.0) -> Path:
    w, h = 1080, 1350
    img = _foto(foto, w, h, focus_y, inicio)
    img.alpha_composite(capa(w, h, t))
    if pagina:
        pagina_chip(img, pagina)
    return _guardar(img, salida)


def historia(foto, salida, t: Textos, focus_y: float = .5, inicio: float = 0.0) -> Path:
    w, h = 1080, 1920
    if not t.pie:
        t = Textos(t.etiqueta, t.titulo, t.acento, t.detalle, t.precio, "Reserva por WhatsApp")
    img = _foto(foto, w, h, focus_y, inicio)
    img.alpha_composite(capa(w, h, t, historia_=True))
    return _guardar(img, salida)


def cierre(salida, titulo: str, detalle: str, pie: str = "Reserva por WhatsApp +56 9 6283 8538",
           h: int = 1920, extra: str = "", pagina: str = "", acento: str = "") -> Path:
    """Placa final oscura: logo a color, titulo condensado, acento manuscrito, boton naranjo."""
    w = 1080
    img = Image.new("RGBA", (w, h), NOCHE)
    glow = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    ImageDraw.Draw(glow).ellipse((-200, -h * .1, w + 200, h * .75), fill=(25, 61, 72, 255))
    img.alpha_composite(glow.filter(ImageFilter.GaussianBlur(160)))
    d = ImageDraw.Draw(img)
    lg = logo(300 if h > 1500 else 230, "color")
    y = round(h * (.2 if h > 1500 else .1))
    img.alpha_composite(lg, ((w - lg.width) // 2, y))
    y += lg.height + (110 if h > 1500 else 70)
    ft = display(96)
    for line in wrap(d, titulo.upper(), ft, w - 160):
        texto_sombra(img, ((w - d.textlength(line, font=ft)) / 2, y), line, ft, CREAM)
        y += round(ft.size * .98)
    if acento:
        fa = script(86)
        texto_sombra(img, ((w - d.textlength(acento, font=fa)) / 2, y - 30), acento, fa, GOLD)
        y += 70
    fd = font(SANS_SB, 42)
    y += 30
    for line in wrap(d, detalle, fd, w - 180):
        d.text(((w - d.textlength(line, font=fd)) / 2, y), line, font=fd, fill=TEAL_L)
        y += round(fd.size * 1.3)
    fb = font(SANS_B, 42)
    bw, bh = d.textlength(pie, font=fb) + 100, 108
    y += 50
    d.rounded_rectangle(((w - bw) / 2, y, (w + bw) / 2, y + bh), radius=bh // 2, fill=ORANGE)
    d.text(((w - d.textlength(pie, font=fb)) / 2, y + (bh - fb.size) / 2 - 6), pie, font=fb, fill=INK)
    y += bh + 60
    if extra:
        fx = font(SANS, 36)
        for line in wrap(d, extra, fx, w - 200):
            d.text(((w - d.textlength(line, font=fx)) / 2, y), line, font=fx, fill=CREAM)
            y += round(fx.size * 1.35)
    fc = font(SANS, 34)
    d.text(((w - d.textlength(CUENTA, font=fc)) / 2, h - (150 if h > 1500 else 90)), CUENTA, font=fc, fill="#9FB6BA")
    if pagina:
        pagina_chip(img, pagina)
    return _guardar(img, salida)


# ------------------------------------------------------------------ reels
@dataclass
class Toma:
    fuente: str | Path
    texto: Textos | None = None   # capa editorial completa (portada o cierre de promo)
    inicio: float = 0.0
    dur: float = 3.0
    focus_y: float = .5
    rotulo: str = ""              # subtitulo corto (3-6 palabras) en el tercio inferior


def subtitulo(w: int, h: int, texto: str) -> Image.Image:
    """Subtitulo limpio, sin caja: texto crema con sombra suave en el tercio inferior y logo firma chico."""
    lay = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    lay.alpha_composite(degradado(w, h, .62, 1, 170, arriba=False))
    d = ImageDraw.Draw(lay)
    f = font(SANS_SB, 64)
    y = round(h * .74)
    for line in wrap(d, texto, f, w - 220)[:2]:
        texto_sombra(lay, ((w - d.textlength(line, font=f)) / 2, y), line, f, CREAM, 200, 10)
        y += round(f.size * 1.22)
    lg = logo(120)
    lay.alpha_composite(lg, ((w - lg.width) // 2, h - 90 - lg.height))
    return lay


def reel(tomas: list[Toma], salida, cierre_titulo: str, cierre_detalle: str, fps: int = 30,
         cierre_acento: str = "") -> Path:
    ff = ffmpeg_bin()
    w, h = 1080, 1920
    salida = Path(salida)
    salida.parent.mkdir(parents=True, exist_ok=True)
    gradeo = "eq=contrast=1.07:saturation=1.08:brightness=-0.025"
    with tempfile.TemporaryDirectory() as tmp:
        tmp = Path(tmp)
        partes = []
        for i, tm in enumerate(tomas + [None]):
            ov = tmp / f"ov{i}.png"
            if tm is None:
                src = cierre(tmp / "cierre.jpg", cierre_titulo, cierre_detalle, acento=cierre_acento)
                Image.new("RGBA", (w, h), (0, 0, 0, 0)).save(ov)
                tm = Toma(src, None, dur=2.6)
                es_placa = True
            else:
                es_placa = False
                if tm.texto:
                    capa(w, h, tm.texto, historia_=True).save(ov)
                elif tm.rotulo:
                    subtitulo(w, h, tm.rotulo).save(ov)
                else:
                    Image.new("RGBA", (w, h), (0, 0, 0, 0)).save(ov)
            out = tmp / f"p{i}.mp4"
            n = round(tm.dur * fps)
            if Path(tm.fuente).suffix.lower() in VIDEO_EXT:
                vin = ["-ss", f"{tm.inicio}", "-t", f"{tm.dur}", "-i", str(tm.fuente)]
                vf = (f"[0:v]scale={w}:{h}:force_original_aspect_ratio=increase,crop={w}:{h},{gradeo},setsar=1,fps={fps}[b];"
                      f"[b][1:v]overlay=0:0,format=yuv420p[v]")
            else:
                base = tmp / f"f{i}.jpg"
                img = imagen(tm.fuente)
                img = img if es_placa else tono(cover(img, w * 2, h * 2, tm.focus_y))
                img.convert("RGB").save(base, quality=95)
                zoom = "1" if es_placa else f"min(1+0.08*on/{n},1.08)"
                vin = ["-loop", "1", "-t", f"{tm.dur}", "-i", str(base)]
                vf = (f"[0:v]zoompan=z='{zoom}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':"
                      f"d={n}:s={w}x{h}:fps={fps},setsar=1[b];[b][1:v]overlay=0:0,format=yuv420p[v]")
            subprocess.run([ff, "-y", "-loglevel", "error", *vin, "-i", str(ov), "-filter_complex", vf, "-map", "[v]",
                            "-frames:v", str(n), "-c:v", "libx264", "-preset", "medium", "-crf", "19", "-r", str(fps),
                            "-an", str(out)], check=True)
            partes.append(out)
        lista = tmp / "lista.txt"
        lista.write_text("".join(f"file '{p.as_posix()}'\n" for p in partes), encoding="utf-8")
        subprocess.run([ff, "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", str(lista),
                        "-c:v", "libx264", "-preset", "medium", "-crf", "19", "-pix_fmt", "yuv420p",
                        "-movflags", "+faststart", str(salida)], check=True)
    return salida
