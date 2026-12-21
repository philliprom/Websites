"""Folge 8: Familienfotos für die Fotowand zuschneiden.

Die Fotos werden als Standbilder gerendert (1080×1920, siehe Ende von shots.py):
  EGL_PLATFORM=surfaceless FOTOS=1 bl/bin/python render_shot.py standbild foto_1:100.5 build build/foto_1.png
Dieses Skript schneidet je Foto den passenden Ausschnitt (Seitenverhältnis des Rahmens aus set_eltern.FOTOS), gibt
ihm einen weißen Fotorand und einen leicht warmen Abzug-Look und schreibt assets/foto_k.png.
Die Fotos zeigen nur die Familie aus Nummer 13, nie dich (das ist der Hinweis „Du bist auf keinem mehr drauf“).
"""
import os

from PIL import Image, ImageEnhance

HERE = os.path.dirname(os.path.abspath(__file__))
# Rahmengrößen (Breite, Höhe in m) wie in set_eltern.FOTOS, Mitte des Ausschnitts (y im 1920er-Bild)
FOTOS = {1: ((0.44, 0.33), 875), 2: ((0.34, 0.45), 1040), 3: ((0.44, 0.33), 875), 4: ((0.38, 0.29), 950),
         5: ((0.44, 0.30), 1000)}
BREITE = 800


def schneiden(k):
    (w, h), my = FOTOS[k]
    im = Image.open(os.path.join(HERE, "build", f"foto_{k}.png")).convert("RGB")
    W, H = im.size
    r = w / h
    cw, ch = (W, round(W / r)) if r >= W / H * 1.0 and W / r <= H else (round(H * r), H)
    if ch > H:
        cw, ch = round(H * r), H
    y0 = min(max(0, my - ch // 2), H - ch)
    x0 = (W - cw) // 2
    im = im.crop((x0, y0, x0 + cw, y0 + ch))
    bw = BREITE if r >= 1 else round(BREITE * r)
    im = im.resize((bw, round(bw / r)), Image.LANCZOS)
    # Abzug: etwas weniger Kontrast, leicht warm
    im = ImageEnhance.Contrast(im).enhance(0.92)
    rr, gg, bb = im.split()
    im = Image.merge("RGB", (rr.point(lambda v: min(255, v * 1.03 + 4)), gg, bb.point(lambda v: v * 0.95)))
    rand = round(im.width * 0.035)
    out = Image.new("RGB", (im.width + 2 * rand, im.height + 2 * rand), (248, 246, 240))
    out.paste(im, (rand, rand))
    p = os.path.join(HERE, "assets", f"foto_{k}.png")
    out.save(p)
    print(p, out.size)


if __name__ == "__main__":
    for k in FOTOS:
        schneiden(k)
