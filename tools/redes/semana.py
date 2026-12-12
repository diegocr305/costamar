# -*- coding: utf-8 -*-
"""Arma la semana de contenido (lunes a jueves) de Costa Mar: piezas listas + calendario + textos.

Uso:  python tools/redes/semana.py 2026-11-23
Salida: contenido/semanas/<lunes>/ con posts, historias, reels, calendario.html y textos.txt

El plan de cada semana vive en PLAN (abajo). Las fotos salen de contenido/catalogo cuando existan;
mientras tanto usa las fotos de la carta (docs/fichas/img/<codigo Fudo>.webp)."""
from __future__ import annotations

import datetime as dt
import html
import json
import unicodedata
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from piezas import Textos, Toma, cierre, historia, post, reel  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
FOTOS_CARTA = ROOT / "docs" / "fichas" / "img"
SALIDA = ROOT / "contenido" / "semanas"
WHATSAPP = "+56 9 6283 8538"
DIAS = ["Lunes", "Martes", "Miércoles", "Jueves", "Viernes", "Sábado", "Domingo"]
TAGS_BASE = "#CostaMar #CostaMarBarraCevichera #Quillota #ComidaPeruana #Cevicheria #RegionDeValparaiso"


_INV: dict[str, str] | None = None


def inventario() -> dict[str, str]:
    """ID del catalogo (F001, V001...) -> ruta del archivo en contenido/entrada."""
    global _INV
    if _INV is None:
        import csv
        f = ROOT / "contenido" / "catalogo" / "inventario.csv"
        _INV = {}
        if f.exists():
            with open(f, encoding="utf-8-sig") as fh:
                _INV = {r["id"]: r["archivo"] for r in csv.DictReader(fh, delimiter=";")}
    return _INV


def foto(ref) -> Path:
    """ref = codigo Fudo (foto de la carta), ID del catalogo (F058, V032) o ruta dentro de contenido/."""
    if isinstance(ref, int):
        return FOTOS_CARTA / f"{ref}.webp"
    if isinstance(ref, str) and ref[:1] in "FV" and ref[1:].isdigit():
        rel = inventario().get(ref)
        if not rel:
            raise SystemExit(f"No encuentro {ref} en contenido/catalogo/inventario.csv")
        return ROOT / "contenido" / "entrada" / rel
    p = Path(ref)
    return p if p.is_absolute() else ROOT / "contenido" / p


def toma(x, texto=None, dur=2.2) -> Toma:
    """x = ref simple o dict {"id": "V032", "inicio": 1.0, "dur": 2.5, "focus_y": .5}."""
    if isinstance(x, dict):
        return Toma(foto(x["id"]), texto, inicio=x.get("inicio", 0.0), dur=x.get("dur", dur), focus_y=x.get("focus_y", .55),
                    rotulo=x.get("rotulo", ""))
    return Toma(foto(x), texto, dur=dur)


def cargar_plan(lunes: dt.date) -> list[dict]:
    """Usa contenido/planes/<lunes>.json si existe; si no, el PLAN base de este archivo."""
    f = ROOT / "contenido" / "planes" / f"{lunes.isoformat()}.json"
    return json.loads(f.read_text(encoding="utf-8")) if f.exists() else PLAN


# ------------------------------------------------------------------ plan base (PROPUESTA: el dueno confirma promos y precios)
PLAN = [
    {   # lunes
        "tema": "Lunes de Menú",
        "etiqueta": "LUNES DE MENÚ",
        "titulo": "Menú ejecutivo",
        "detalle": "Entrada + fondo + jugo natural · socios del Club: postre de regalo",
        "precio": "$9.990",
        "foto": 59,
        "formato": "post",
        "texto": ("Arranca la semana con nuestro menú ejecutivo 🍽️ Entrada, plato de fondo y jugo natural por $9.990.\n"
                  "¿Eres socio del Club Costa Mar? Hoy tu postre va por la casa 🍮\n"
                  f"De 12:00 a 19:00 · Reserva o pide por WhatsApp {WHATSAPP}"),
        "tags": "#MenuEjecutivo #AlmuerzoQuillota #MenuDelDia",
        "manana": "Mañana: Martes de Jarra 🥤 jarra de limonada o chicha morada a $3.990 con tu plato de fondo",
    },
    {   # martes
        "tema": "Martes de Jarra",
        "etiqueta": "MARTES DE JARRA",
        "titulo": "Jarra de limonada o chicha morada",
        "detalle": "a $3.990 con cualquier plato de fondo",
        "precio": "",
        "foto": 62,
        "formato": "reel",
        "tomas": [62, 59, 101, 80],
        "texto": ("Los martes la jarra va por nuestra cuenta… casi 😉 Jarra de 1 litro de limonada o chicha morada a $3.990 "
                  "con cualquier plato de fondo (precio normal $6.990).\n"
                  f"Te esperamos de 12:00 a 19:00 · WhatsApp {WHATSAPP}"),
        "tags": "#ChichaMorada #Limonada #LomoSaltado #AlmuerzoQuillota",
        "manana": "Mañana: Miércoles Familiar 🚢 Barco Costa Mar Familiar con 2 postres de regalo",
    },
    {   # miercoles
        "tema": "Miércoles Familiar",
        "etiqueta": "MIÉRCOLES FAMILIAR",
        "titulo": "Barco Costa Mar Familiar",
        "detalle": "+ 2 postres de regalo",
        "precio": "$55.990",
        "foto": 109,
        "formato": "post",
        "texto": ("Miércoles en familia 🚢 Pide el Barco Costa Mar Familiar y te regalamos 2 postres (crema volteada o suspiro limeño).\n"
                  "Ceviche, chaufa de mariscos, arroz con mariscos, chicharrón de pescado, causa, papas y jarra de limonada para compartir.\n"
                  f"Reserva tu mesa por WhatsApp {WHATSAPP}"),
        "tags": "#BarcoFamiliar #ComidaParaCompartir #PlanEnFamilia #Ceviche",
        "manana": "Mañana: Jueves para Compartir 🦐 Trío Costero o ¡Habla Causa! con 2 limonadas de regalo",
    },
    {   # jueves
        "tema": "Jueves para Compartir",
        "etiqueta": "JUEVES PARA COMPARTIR",
        "titulo": "Trío Costero o ¡Habla Causa!",
        "detalle": "+ 2 limonadas de regalo",
        "precio": "$19.990",
        "foto": 74,
        "formato": "reel",
        "tomas": [74, 71, 97, 12],
        "texto": ("Jueves de previa 🦐 Comparte un Trío Costero o un ¡Habla Causa! y te regalamos 2 limonadas.\n"
                  "Ideal para juntarse después de la pega. Abiertos de 12:00 a 19:00.\n"
                  f"Reserva por WhatsApp {WHATSAPP}"),
        "tags": "#ParaCompartir #Causa #Ceviche #AfterOffice",
        "manana": "Este fin de semana abrimos hasta las 22:00 · Reserva tu mesa 🌊",
    },
]
HORA_POST, HORA_HOY, HORA_MANANA = "11:00", "12:00", "17:30"


def build(lunes: dt.date) -> Path:
    out = SALIDA / lunes.isoformat()
    out.mkdir(parents=True, exist_ok=True)
    plan = cargar_plan(lunes)
    filas = []
    for i, d in enumerate(plan):
        fecha = dt.date.fromisoformat(d["fecha"]) if d.get("fecha") else lunes + dt.timedelta(days=i)
        horas = d.get("horas", {})
        H_POST, H_HOY, H_MAN = horas.get("post", HORA_POST), horas.get("hoy", HORA_HOY), horas.get("manana", HORA_MANANA)
        dia = DIAS[fecha.weekday()]
        base = f"{fecha.isoformat()}-{unicodedata.normalize('NFKD', dia.lower()).encode('ascii', 'ignore').decode()}"
        def tx(x, etiqueta=None):
            return Textos(etiqueta=x.get("etiqueta", "") if etiqueta is None else etiqueta, titulo=x.get("titulo", ""),
                          acento=x.get("acento", ""), detalle=x.get("detalle", ""), precio=x.get("precio", ""))
        t = tx(d)
        piezas = []
        # 1) publicacion del feed
        if d["formato"] == "reel":
            lst = d["tomas"]
            if d.get("gancho"):  # tomas con subtitulos y el texto completo en la ultima toma
                tomas = [toma(x) for x in lst[:-1]] + [toma(lst[-1], t, 3.2)]
            else:
                tomas = [toma(lst[0], t, 3.5)] + [toma(x) for x in lst[1:]]
            r = reel(tomas, out / f"{base}-reel.mp4", d["titulo"], d["detalle"], cierre_acento=d.get("acento", ""))
            portada = post(foto(d["foto"]), out / f"{base}-reel-portada.jpg", t, d.get("focus_y", .55))
            piezas.append(("Reel (feed + Facebook)", H_POST, r.name, portada.name, d["texto"] + "\n\n" + d["tags"] + " " + TAGS_BASE))
        elif d["formato"] == "carrusel":
            sl = d["slides"]
            n = len(sl) + 1
            nombres = []
            for k, x in enumerate(sl, 1):
                f = post(foto(x["foto"]), out / f"{base}-carrusel-{k:02d}.jpg",
                         tx(x),
                         x.get("focus_y", .55), pagina=f"{k}/{n}", inicio=x.get("inicio", 0.0))
                nombres.append(f.name)
            fin = d["cierre"]
            c = cierre(out / f"{base}-carrusel-{n:02d}.jpg", fin["titulo"], fin["detalle"], h=1350,
                       extra=fin.get("extra", ""), pagina=f"{n}/{n}", acento=fin.get("acento", ""))
            nombres.append(c.name)
            piezas.append((f"Carrusel de {n} imágenes (Instagram + Facebook)", H_POST, f"{nombres[0]} … {nombres[-1]}",
                           nombres[0], d["texto"] + "\n\n" + d["tags"] + " " + TAGS_BASE +
                           "\n\n[Subir en este orden: " + ", ".join(nombres) + "]"))
        else:
            p = post(foto(d["foto"]), out / f"{base}-post.jpg", t, d.get("focus_y", .55))
            piezas.append(("Post (Instagram + Facebook)", H_POST, p.name, p.name, d["texto"] + "\n\n" + d["tags"] + " " + TAGS_BASE))
        # 2) historia "hoy"
        h1 = historia(foto(d.get("foto_hoy", d["foto"])), out / f"{base}-historia-hoy.jpg",
                      tx(d, "HOY · " + d["etiqueta"]), d.get("focus_y", .5), d.get("inicio_hoy", 0.0))
        piezas.append(("Historia: hoy", H_HOY, h1.name, h1.name, "Agrega sticker de enlace a WhatsApp o de ubicación."))
        for k, x in enumerate(d.get("historias_extra", []), 1):
            hx = historia(foto(x["foto"]), out / f"{base}-historia-extra-{k}.jpg", tx(x), x.get("focus_y", .5), x.get("inicio", 0.0))
            piezas.append((f"Historia: {x.get('nombre', 'extra')}", x.get("hora", H_HOY), hx.name, hx.name, x.get("nota", "")))
        # 3) historia "manana" (adelanto del dia siguiente)
        sig = plan[i + 1] if i + 1 < len(plan) else d.get("siguiente")
        h2 = historia(foto(sig["foto"] if sig else d.get("foto_finde", 97)), out / f"{base}-historia-manana.jpg",
                      tx(sig, "MAÑANA") if sig else Textos(etiqueta="FIN DE SEMANA", titulo=d.get("finde_titulo", "Te esperamos"),
                                                            acento=d.get("finde_acento", ""),
                                                            detalle=d.get("finde_detalle", "Viernes y sábado hasta las 22:00")))
        piezas.append(("Historia: adelanto", H_MAN, h2.name, h2.name, d["manana"]))
        filas.append((fecha, dia, d["tema"], piezas))
    escribir_calendario(out, lunes, filas)
    return out


def escribir_calendario(out: Path, lunes: dt.date, filas) -> None:
    txt = [f"CONTENIDO SEMANA {lunes:%d-%m-%Y} · Costa Mar\n"]
    cards = []
    for fecha, dia, tema, piezas in filas:
        txt.append(f"\n===== {dia} {fecha:%d-%m} · {tema} =====")
        items = []
        for tipo, hora, archivo, miniatura, texto in piezas:
            txt.append(f"\n[{hora}] {tipo} -> {archivo}\n{texto}\n")
            media = (f"<video src='{archivo}' poster='{miniatura}' controls muted playsinline></video>"
                     if archivo.endswith(".mp4") else f"<img src='{miniatura}' loading='lazy'>")
            items.append(f"""<div class="item"><div class="media">{media}</div><div class="meta">
<span class="hora">{hora}</span><b>{html.escape(tipo)}</b><span class="file">{html.escape(archivo)}</span>
<pre>{html.escape(texto)}</pre><button onclick="copiar(this)">Copiar texto</button>
<label><input type="checkbox"> Programado</label></div></div>""")
        cards.append(f"<section><h2>{dia} {fecha:%d-%m} <small>{html.escape(tema)}</small></h2>{''.join(items)}</section>")
    (out / "textos.txt").write_text("\n".join(txt), encoding="utf-8")
    # contenido.json: lo lee el panel admin (seccion Redes sociales) despues de subir.py
    dias = []
    for fecha, dia, tema, piezas in filas:
        lst = []
        for tipo, hora, archivo, miniatura, texto in piezas:
            if " … " in archivo and "[Subir en este orden: " in texto:
                archivos = texto.split("[Subir en este orden: ", 1)[1].rstrip("]").split(", ")
                texto = texto.split("\n\n[Subir en este orden: ", 1)[0]
            else:
                archivos = [archivo] + ([miniatura] if miniatura != archivo else [])
            lst.append({"tipo": tipo, "hora": hora, "archivos": archivos, "portada": miniatura, "texto": texto})
        dias.append({"fecha": fecha.isoformat(), "dia": dia, "tema": tema, "piezas": lst})
    titulo = " y ".join(f"{d['dia']} {d['fecha'][8:10]}" for d in dias) if len(dias) <= 2 else \
        f"Semana del {dias[0]['fecha'][8:10]}-{dias[0]['fecha'][5:7]} al {dias[-1]['fecha'][8:10]}-{dias[-1]['fecha'][5:7]}"
    (out / "contenido.json").write_text(json.dumps({"id": out.name, "titulo": titulo, "dias": dias},
                                                   ensure_ascii=False, indent=1), encoding="utf-8")
    (out / "calendario.html").write_text(f"""<!doctype html><html lang="es"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><title>Contenido semana {lunes:%d-%m}</title>
<style>
body{{margin:0;background:#F7F4EE;font-family:'Segoe UI',Arial,sans-serif;color:#193D48}}
header{{background:#193D48;color:#fff;padding:20px 24px;border-top:5px solid #70C2C0}}
header h1{{margin:0;font:normal 26px Georgia,serif}} header p{{margin:6px 0 0;color:#A6DEDB;font-size:14px}}
main{{max-width:1100px;margin:0 auto;padding:16px}}
section{{background:#fff;border-radius:16px;padding:16px;margin:16px 0;box-shadow:0 2px 10px #193d4812}}
h2{{margin:0 0 12px;font:normal 22px Georgia,serif}} h2 small{{font:700 12px 'Segoe UI';color:#fff;background:#E08316;border-radius:99px;padding:4px 10px;margin-left:8px;vertical-align:middle}}
.item{{display:grid;grid-template-columns:180px 1fr;gap:16px;padding:12px 0;border-top:1px solid #E3EBEA}}
.media img,.media video{{width:180px;border-radius:10px;display:block;background:#ddd}}
.meta b{{display:block;font-size:15px}} .hora{{display:inline-block;background:#EFF8F7;color:#36636B;font-weight:700;border-radius:8px;padding:2px 8px;font-size:13px;margin-bottom:4px}}
.file{{display:block;color:#6b7f84;font-size:12px;margin:2px 0 6px}}
pre{{white-space:pre-wrap;font:14px/1.5 'Segoe UI',Arial,sans-serif;background:#FAFCFC;border:1px solid #E3EBEA;border-radius:8px;padding:10px;margin:0 0 8px}}
button{{background:#E08316;color:#172E38;border:0;border-radius:8px;padding:8px 14px;font-weight:700;cursor:pointer;margin-right:12px}}
@media(max-width:640px){{.item{{grid-template-columns:1fr}} .media img,.media video{{width:100%;max-width:320px}}}}
</style>
<header><h1>Contenido de la semana · {lunes:%d-%m-%Y}</h1>
<p>Instagram @costamarbarracevichera y Facebook · Programar en Meta Business Suite · Reels: agregar música desde Instagram</p></header>
<main>{''.join(cards)}</main>
<script>function copiar(b){{navigator.clipboard.writeText(b.previousElementSibling.textContent);b.textContent='Copiado ✓';setTimeout(()=>b.textContent='Copiar texto',1500)}}</script>
</html>""", encoding="utf-8")


if __name__ == "__main__":
    hoy = dt.date.today()
    lunes = dt.date.fromisoformat(sys.argv[1]) if len(sys.argv) > 1 else hoy + dt.timedelta(days=(7 - hoy.weekday()) % 7 or 7)
    # la fecha es el primer dia del plan (normalmente un lunes; fines de semana usan "fecha" en cada dia)
    print("OK", build(lunes))
