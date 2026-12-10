# -*- coding: utf-8 -*-
"""Inventario del material de contenido/entrada: datos de cada foto y video + hojas de miniaturas numeradas.

Uso:  python tools/redes/catalogo.py
Salida: contenido/catalogo/inventario.csv y contenido/catalogo/hojas/hoja-NN.jpg
Cada archivo recibe un ID (F001 fotos, V001 videos) que se usa en el plan de la semana."""
from __future__ import annotations

import csv
import json
import subprocess
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageOps

sys.path.insert(0, str(Path(__file__).parent))
from piezas import SANS_B, ffmpeg_bin, font  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
ENTRADA = ROOT / "contenido" / "entrada"
CAT = ROOT / "contenido" / "catalogo"
FOTO_EXT = {".jpg", ".jpeg", ".png", ".webp", ".heic"}
VIDEO_EXT = {".mp4", ".mov", ".m4v", ".avi", ".mkv", ".3gp", ".webm"}
COLS, ROWS, TW, TH = 6, 4, 300, 380


def ffprobe() -> str:
    return str(Path(ffmpeg_bin()).with_name("ffprobe.exe")) if ffmpeg_bin().endswith(".exe") else "ffprobe"


def video_info(p: Path) -> dict:
    out = subprocess.run([ffprobe(), "-v", "error", "-select_streams", "v:0", "-show_entries",
                          "stream=width,height:stream_side_data=rotation:stream_tags=rotate:format=duration:format_tags=creation_time",
                          "-of", "json", str(p)], capture_output=True, text=True).stdout
    j = json.loads(out or "{}")
    s = (j.get("streams") or [{}])[0]
    w, h = s.get("width", 0), s.get("height", 0)
    rot = 0
    for sd in s.get("side_data_list", []) or []:
        rot = int(sd.get("rotation", 0) or 0)
    rot = rot or int((s.get("tags") or {}).get("rotate", 0) or 0)
    if abs(rot) in (90, 270):
        w, h = h, w
    f = j.get("format", {})
    return {"w": w, "h": h, "dur": round(float(f.get("duration", 0) or 0), 1),
            "fecha": ((f.get("tags") or {}).get("creation_time") or "")[:10]}


def frame(p: Path, t: float, dst: Path) -> None:
    subprocess.run([ffmpeg_bin(), "-y", "-loglevel", "error", "-ss", f"{t}", "-i", str(p), "-frames:v", "1",
                    "-vf", "scale=600:-2", str(dst)], check=True)


def orient(w: int, h: int) -> str:
    if not w or not h:
        return "?"
    r = w / h
    return "vertical" if r < .9 else "horizontal" if r > 1.1 else "cuadrada"


def main() -> None:
    files = sorted(p for p in ENTRADA.rglob("*") if p.is_file() and p.suffix.lower() in FOTO_EXT | VIDEO_EXT)
    thumbs = CAT / "miniaturas"
    (CAT / "hojas").mkdir(parents=True, exist_ok=True)
    thumbs.mkdir(parents=True, exist_ok=True)
    rows, nf, nv = [], 0, 0
    for p in files:
        rel = p.relative_to(ENTRADA).as_posix()
        if p.suffix.lower() in VIDEO_EXT:
            nv += 1
            fid = f"V{nv:03d}"
            info = video_info(p)
            th = thumbs / f"{fid}.jpg"
            if not th.exists():
                try:
                    frame(p, max(min(info["dur"] * .4, info["dur"] - .2), 0), th)
                except subprocess.CalledProcessError:
                    pass
            if th.exists():  # FFmpeg ya aplica la rotacion del celular: la miniatura tiene la orientacion real
                with Image.open(th) as im_t:
                    if (im_t.width < im_t.height) != (info["w"] < info["h"]):
                        info["w"], info["h"] = info["h"], info["w"]
        else:
            nf += 1
            fid = f"F{nf:03d}"
            th = thumbs / f"{fid}.jpg"
            try:
                im = ImageOps.exif_transpose(Image.open(p))
                info = {"w": im.width, "h": im.height, "dur": "", "fecha": ""}
                exif = im.getexif()
                info["fecha"] = (exif.get(306) or "")[:10].replace(":", "-")
                if not th.exists():
                    im.convert("RGB").thumbnail((600, 600))
                    im.convert("RGB").resize((600, round(600 * im.height / im.width))).save(th, quality=80)
            except Exception:
                info = {"w": 0, "h": 0, "dur": "", "fecha": ""}
        rows.append({"id": fid, "archivo": rel, "tipo": "video" if fid[0] == "V" else "foto",
                     "ancho": info["w"], "alto": info["h"], "orientacion": orient(info["w"], info["h"]),
                     "duracion_s": info["dur"], "fecha": info["fecha"], "mb": round(p.stat().st_size / 2**20, 1),
                     "plato_o_tema": "", "calidad": "", "usar_en": "", "notas": ""})
    with open(CAT / "inventario.csv", "w", newline="", encoding="utf-8-sig") as fh:
        wr = csv.DictWriter(fh, fieldnames=list(rows[0].keys()), delimiter=";")
        wr.writeheader()
        wr.writerows(rows)
    # hojas de miniaturas
    for old in (CAT / "hojas").glob("*.jpg"):
        old.unlink()
    per = COLS * ROWS
    f_id = font(SANS_B, 26)
    for k in range(0, len(rows), per):
        sheet = Image.new("RGB", (COLS * TW, ROWS * TH), "#193D48")
        d = ImageDraw.Draw(sheet)
        for i, r in enumerate(rows[k:k + per]):
            x, y = (i % COLS) * TW, (i // COLS) * TH
            th = thumbs / f"{r['id']}.jpg"
            if th.exists():
                im = Image.open(th).convert("RGB")
                im.thumbnail((TW - 10, TH - 50))
                sheet.paste(im, (x + (TW - im.width) // 2, y + 5))
            label = f"{r['id']}  {r['orientacion'][:4]}" + (f" {r['duracion_s']}s" if r["tipo"] == "video" else "")
            d.rectangle((x, y + TH - 42, x + TW, y + TH), fill="#E08316" if r["tipo"] == "video" else "#70C2C0")
            d.text((x + 8, y + TH - 38), label, font=f_id, fill="#172E38")
        sheet.save(CAT / "hojas" / f"hoja-{k // per + 1:02d}.jpg", quality=72)
    print(f"OK {nf} fotos, {nv} videos, {(len(rows) + per - 1) // per} hojas")


if __name__ == "__main__":
    main()
