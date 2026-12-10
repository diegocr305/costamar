import subprocess
import sys
from pathlib import Path

from PIL import Image

sys.path.insert(0, "tools/redes")
from piezas import ffmpeg_bin  # noqa: E402

video, salida, tiempos = sys.argv[1], sys.argv[2], [float(x) for x in sys.argv[3:]]
ims = []
for i, t in enumerate(tiempos):
    f = Path(f"tmp/_c{i}.jpg")
    subprocess.run([ffmpeg_bin(), "-loglevel", "error", "-y", "-ss", str(t), "-i", video, "-frames:v", "1",
                    "-vf", "scale=270:-2", str(f)], check=True)
    ims.append(Image.open(f))
s = Image.new("RGB", (sum(i.width for i in ims), ims[0].height))
x = 0
for i in ims:
    s.paste(i, (x, 0))
    x += i.width
s.save(salida)
print("ok", salida)
