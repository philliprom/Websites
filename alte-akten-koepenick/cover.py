"""Titelbild für ALTE AKTEN (1080×1920): Bild aus dem Video plus Schlagzeile über dem 16:9-Feld.

  vx/bin/python cover.py <sekunde> [ausgabe.png]      -> out/titelbild.png
Schrift im sicheren Bereich und in der Mitte (3:4), die TikTok im Profilraster zeigt.
"""
import os
import sys

from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import plan as P  # noqa: E402
import video as V  # noqa: E402

ZEILEN = [("EIN SCHUSTER", V.CREME), ("BESETZT EIN RATHAUS", (236, 52, 48))]
UNTEN = "ALTE AKTEN · FALL 01: KÖPENICK 1906"


def main():
    t = float(sys.argv[1])
    out = sys.argv[2] if len(sys.argv) > 2 else os.path.join(HERE, "out", "titelbild.png")
    ks = P.karten()
    im = V.bild(ks, int(round(t * V.FPS)) + 1).convert("RGBA")
    d = ImageDraw.Draw(im)
    y = 330
    for text, farbe in ZEILEN:
        f = V.passend("anton", 132, text, 980)
        d.text((540, y), text, font=f, fill=farbe + (255,), anchor="mt", stroke_width=8, stroke_fill=(12, 2, 3, 255))
        y += f.getbbox(text)[3] + 22
    f = V.F("mono", 34)
    d.text((540, V.PY + V.PH + 40), UNTEN, font=f, fill=V.CREME + (255,), anchor="mt", stroke_width=4,
           stroke_fill=(12, 2, 3, 255))
    os.makedirs(os.path.dirname(out), exist_ok=True)
    im.convert("RGB").save(out)
    print(out)


if __name__ == "__main__":
    main()
