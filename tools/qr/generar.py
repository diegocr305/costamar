# -*- coding: utf-8 -*-
"""QR de las cartas de Costa Mar para imprimir.

    python tools/qr/generar.py

Genera en tools/qr/salida/:
  qr-comida.png / .svg, qr-tragos.png / .svg, qr-mesa.png / .svg   (solo el codigo, para Canva o imprenta)
  tarjeta-comida.pdf, tarjeta-tragos.pdf, tarjeta-mesa.pdf          (A4 con 4 tarjetas A6 por hoja, con guias de corte)
Verifica que cada QR se lea (OpenCV) antes de terminar. Requiere: pip install segno opencv-python-headless ; Microsoft Edge.
El parametro ?o=qr permite contar visitas desde los QR en los registros del servidor."""
from __future__ import annotations

import base64
import subprocess
from pathlib import Path

import cv2
import segno

ROOT = Path(__file__).resolve().parents[2]
OUT = Path(__file__).parent / "salida"
LOGO = ROOT / "apps" / "web" / "src" / "assets" / "brand" / "costamar-logo.png"
EDGE = r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"
BASE = "https://restaurantecostamar.cl"

QRS = {
    "comida": dict(url=f"{BASE}/noche/comida?o=qr", titulo="COMIDA", sub="Rondas, tríos, tequeños y chorrillanas", lema="Escanea y pide al centro de la mesa"),
    "tragos": dict(url=f"{BASE}/noche/tragos?o=qr", titulo="TRAGOS", sub="Tragos de autor y clásicos", lema="Escanea y elige con qué brindar"),
    "mesa": dict(url=f"{BASE}/mesa?o=qr", titulo="NUESTRA CARTA", sub="Día y noche", lema="Escanea y elige tu carta"),
}
NOCHE, CREAM, GOLD = "#0C171C", "#F7F4EE", "#F2A541"


def b64(path: Path) -> str:
    return base64.b64encode(path.read_bytes()).decode()


def crear_qr(nombre: str, url: str) -> Path:
    qr = segno.make(url, error=segno.consts.ERROR_LEVELS["H"] if hasattr(segno.consts, "ERROR_LEVELS") else "h", micro=False)
    png = OUT / f"qr-{nombre}.png"
    qr.save(png, scale=24, border=3, dark=NOCHE, light="#FFFFFF")
    qr.save(OUT / f"qr-{nombre}.svg", scale=10, border=3, dark=NOCHE, light="#FFFFFF")
    return png


def verificar(png: Path, url: str) -> None:
    img = cv2.imread(str(png))
    for ancho in (img.shape[1], 600, 300, 180):  # tambien a tamano chico, como una foto desde lejos
        im = cv2.resize(img, (ancho, ancho), interpolation=cv2.INTER_AREA)
        leido, _, _ = cv2.QRCodeDetector().detectAndDecode(im)
        if leido != url:
            raise SystemExit(f"El QR {png.name} no se lee bien a {ancho}px (leyó {leido!r})")


def tarjeta(c: dict, qr_png: Path) -> str:
    return f"""<div class="card">
  <img class="logo" src="data:image/png;base64,{b64(LOGO)}" alt="">
  <p class="eyebrow">NOCHE COSTA MAR</p>
  <h2>{c['titulo']}</h2>
  <p class="sub">{c['sub']}</p>
  <div class="qr"><img src="data:image/png;base64,{b64(qr_png)}" alt="QR {c['titulo']}"></div>
  <p class="lema">{c['lema']}</p>
  <p class="pie">Costa Mar Barra Cevichera · Quillota</p>
</div>"""


CSS = f"""
@page {{ size: A4 portrait; margin: 0; }}
* {{ box-sizing: border-box; }}
body {{ margin: 0; font-family: 'Segoe UI', Arial, sans-serif; background: #fff; }}
.hoja {{ width: 210mm; height: 297mm; display: grid; grid-template-columns: 105mm 105mm; grid-template-rows: 148.5mm 148.5mm; position: relative; }}
.card {{ width: 105mm; height: 148.5mm; padding: 8mm 7mm 6mm; text-align: center; color: {CREAM};
  background: radial-gradient(120% 60% at 50% 0%, #1d3f4b 0%, {NOCHE} 62%); outline: .2mm dashed #9fb6ba; outline-offset: -.2mm;
  display: flex; flex-direction: column; align-items: center; }}
.logo {{ width: 22mm; height: 22mm; }}
.eyebrow {{ margin: 3mm 0 0; font-size: 7pt; letter-spacing: .3em; color: {GOLD}; font-weight: 700; }}
h2 {{ margin: 1mm 0 0; font: 700 25pt/1 Georgia, 'Times New Roman', serif; letter-spacing: .02em; color: {CREAM}; }}
.sub {{ margin: 1.6mm 0 0; font-size: 8.5pt; color: #a9bdc2; }}
.qr {{ margin: 4.5mm 0 0; padding: 3.2mm; background: #fff; border-radius: 5mm; }}
.qr img {{ display: block; width: 47mm; height: 47mm; }}
.lema {{ margin: 4mm 0 0; font: italic 13pt Georgia, serif; color: {GOLD}; }}
.pie {{ margin: auto 0 0; font-size: 6.5pt; letter-spacing: .12em; color: #8aa3a8; text-transform: uppercase; }}
"""


def pdf(nombre: str, c: dict, qr_png: Path) -> None:
    html = OUT / f"tarjeta-{nombre}.html"
    html.write_text(f"<!doctype html><meta charset='utf-8'><style>{CSS}</style><div class='hoja'>{tarjeta(c, qr_png) * 4}</div>", encoding="utf-8")
    dst = OUT / f"tarjeta-{nombre}.pdf"
    subprocess.run([EDGE, "--headless=new", "--disable-gpu", "--no-pdf-header-footer", f"--print-to-pdf={dst}", html.as_uri()],
                   check=True, capture_output=True, timeout=120)
    html.unlink()


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    for nombre, c in QRS.items():
        png = crear_qr(nombre, c["url"])
        verificar(png, c["url"])
        pdf(nombre, c, png)
        print("OK", nombre, c["url"])


if __name__ == "__main__":
    main()
