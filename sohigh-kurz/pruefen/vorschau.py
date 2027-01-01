"""Fertige Bilder (mit Schrift, Blasen, Farbe) nebeneinander; Hilfslinien: sichere Zone und TikTok-Knopfspalte.

  FOLGE=x <vx>/bin/python -B pruefen/vorschau.py <ziel.jpg> <spalten> <t1,t2,… | alle:<abstand s> | test[:shot,shot…]>     (BREITE=380, RAHMEN=0 ohne Linien)
  test = Probebilder aus build/test statt fertiger Bilder (Schrift, Blasen und Farbe prüfen, bevor alles gerechnet wird)
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from PIL import Image, ImageDraw

import assemble as A
import pfad

ziel, sp, ts = sys.argv[1], int(sys.argv[2]), sys.argv[3]
quelle = []                       # (Zeit, Bilddatei, Ordner mit gesicht_*.json)
if ts.startswith("test"):
    import glob
    nur = ts[5:].split(",") if ts[4:5] == ":" else None
    td = os.path.join(pfad.BUILD, "test")
    for p in sorted(glob.glob(os.path.join(td, "test_*.png"))):
        sid, nr = os.path.basename(p)[5:-4].rsplit("_", 1)
        if nur is None or any(sid.startswith(q) for q in nur):
            quelle.append(((int(nr) - 1) / A.FPS, p, td))
    ts = []
elif ts.startswith("alle:"):
    d = float(ts[5:])
    ts = [d * i + 0.02 for i in range(int(A.NF / A.FPS / d) + 1)]
else:
    ts = [float(x) for x in ts.split(",")]
B = int(os.environ.get("BREITE", "380"))
H = B * 16 // 9
fd = os.path.join(pfad.BUILD, "frames")
bilder = []
for t in ts:
    f = min(A.NF, int(t * A.FPS + 1e-6) + 1)
    p = A.frame_path(fd, f)
    if os.path.exists(p):
        quelle.append(((f - 1) / A.FPS, p, fd))
for t, p, ordner in quelle:
    im = A.compose(Image.open(p).convert("RGB").resize((1080, 1920)), t, ordner)
    d = ImageDraw.Draw(im)
    if os.environ.get("RAHMEN", "1") == "1":
        for q in ((0, 288, 1080, 288), (0, 1248, 1080, 1248), (920, 720, 920, 1920)):
            d.line(q, fill=(255, 0, 0), width=2)
    im = im.resize((B, H), Image.LANCZOS)
    ImageDraw.Draw(im).text((6, 4), f"{t:.2f} {A.set_at(t)['id']}", fill=(0, 0, 0), stroke_width=2, stroke_fill=(255, 255, 255))
    bilder.append(im)
z = (len(bilder) + sp - 1) // sp
g = Image.new("RGB", (B * sp, H * z))
for i, b in enumerate(bilder):
    g.paste(b, (B * (i % sp), H * (i // sp)))
g.save(ziel, quality=86)
print(len(bilder), "Bilder", g.size)
