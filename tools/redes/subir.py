# -*- coding: utf-8 -*-
"""Sube una carpeta de contenido/semanas/<id> al bucket privado 'redes' de Supabase para verla en el panel admin.

Uso:  python tools/redes/subir.py 2026-12-12
Lee SUPABASE_URL y SUPABASE_SERVICE_ROLE_KEY del .env de la raiz (nunca los imprime).
Sube imagenes, videos, textos.txt y al final contenido.json (el panel solo muestra semanas con contenido.json)."""
from __future__ import annotations

import mimetypes
import sys
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
TIPOS = {".jpg": "image/jpeg", ".jpeg": "image/jpeg", ".png": "image/png", ".mp4": "video/mp4",
         ".json": "application/json", ".txt": "text/plain"}


def env() -> dict[str, str]:
    vals = {}
    for line in (ROOT / ".env").read_text(encoding="utf-8").splitlines():
        if "=" in line and not line.lstrip().startswith("#"):
            k, v = line.split("=", 1)
            vals[k.strip()] = v.strip().strip('"').strip("'")
    return vals


def subir(base: str, key: str, ruta: str, archivo: Path) -> None:
    url = f"{base}/storage/v1/object/redes/{urllib.parse.quote(ruta)}"
    tipo = TIPOS.get(archivo.suffix.lower()) or mimetypes.guess_type(archivo.name)[0] or "application/octet-stream"
    req = urllib.request.Request(url, data=archivo.read_bytes(), method="POST", headers={
        "Authorization": f"Bearer {key}", "apikey": key, "Content-Type": tipo,
        "x-upsert": "true", "cache-control": "3600"})
    try:
        urllib.request.urlopen(req, timeout=300).read()
    except urllib.error.HTTPError as e:
        raise SystemExit(f"Error subiendo {archivo.name}: HTTP {e.code} {e.read()[:300]!r}")


def main(semana: str) -> None:
    carpeta = ROOT / "contenido" / "semanas" / semana
    if not (carpeta / "contenido.json").exists():
        raise SystemExit(f"Falta {carpeta / 'contenido.json'}: genera la semana con semana.py primero")
    e = env()
    base, key = e["SUPABASE_URL"].rstrip("/"), e["SUPABASE_SERVICE_ROLE_KEY"]
    archivos = sorted(p for p in carpeta.iterdir() if p.suffix.lower() in TIPOS and p.name != "contenido.json")
    for i, p in enumerate(archivos, 1):
        subir(base, key, f"semanas/{semana}/{p.name}", p)
        print(f"  {i}/{len(archivos)} {p.name}")
    subir(base, key, f"semanas/{semana}/contenido.json", carpeta / "contenido.json")
    print("OK subido:", semana, len(archivos) + 1, "archivos")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit("Uso: python tools/redes/subir.py <carpeta de contenido/semanas>")
    main(sys.argv[1])
