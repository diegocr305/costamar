# Contenido para redes (Instagram y Facebook)

Herramientas para preparar la semana de contenido de lunes a jueves con la marca de Costa Mar.
El material (fotos y videos) vive en `contenido/`, que **no** va a git.

```
contenido/
  entrada/     <- el dueño deja aquí fotos y videos tal como salen del celular
  catalogo/    <- material revisado y clasificado
  semanas/<lunes>/   <- piezas listas, calendario.html y textos.txt
```

## Uso

```powershell
python tools/redes/semana.py 2026-11-23   # fecha = lunes de la semana
```

Genera por cada día: publicación del feed (post 1080x1350 o reel 1080x1920), historia "hoy" e historia
"mañana" (adelanto del día siguiente), más `calendario.html` con horarios, textos para copiar y casilla
"Programado". El dueño programa en Meta Business Suite y agrega la música de los reels desde Instagram.

- `piezas.py`: `post`, `historia`, `reel` (fotos con zoom suave o tramos de video) y placa final.
- `semana.py`: el plan de la semana (`PLAN`). Las promos son una **propuesta**: el dueño confirma promos y precios.
  `foto` acepta un código Fudo (usa la foto de la carta en `docs/fichas/img`) o una ruta dentro de `contenido/`.

Requiere Pillow (`pip install pillow`) y FFmpeg (`winget install Gyan.FFmpeg`).
