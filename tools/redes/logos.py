# -*- coding: utf-8 -*-
"""Versiones del logo para redes, desde apps/web/src/assets/brand/costamar-logo.png (circulo con interior blanco).

  costamar-logo-color.png  -> colores originales sin el blanco interior (sobre fotos y fondos oscuros)
  costamar-logo-blanco.png -> todo en blanco, linea fina (estilo firma, sobre fotos oscuras)
Salida: tools/redes/marca/"""
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
SRC = ROOT / "apps" / "web" / "src" / "assets" / "brand" / "costamar-logo.png"
OUT = Path(__file__).parent / "marca"


def main() -> None:
    OUT.mkdir(exist_ok=True)
    im = Image.open(SRC).convert("RGBA")
    color = Image.new("RGBA", im.size)
    blanco = Image.new("RGBA", im.size)
    pc, pb = color.load(), blanco.load()
    for y in range(im.height):
        for x in range(im.width):
            r, g, b, a = im.getpixel((x, y))
            dist = 255 - min(r, g, b)               # 0 = blanco puro
            k = min(max((dist - 18) / 50, 0), 1)    # rampa suave para bordes sin halo
            alpha = round(a * k)
            if alpha:
                # quitar el blanco mezclado en el borde (des-multiplicar contra blanco)
                f = alpha / 255
                rr, gg, bb = (min(max(round((c - 255 * (1 - k)) / max(k, 1e-3)), 0), 255) for c in (r, g, b))
                pc[x, y] = (rr, gg, bb, alpha)
                pb[x, y] = (255, 255, 255, alpha)
    bbox = color.getbbox()
    color.crop(bbox).save(OUT / "costamar-logo-color.png")
    blanco.crop(bbox).save(OUT / "costamar-logo-blanco.png")
    print("OK", OUT)


if __name__ == "__main__":
    main()
