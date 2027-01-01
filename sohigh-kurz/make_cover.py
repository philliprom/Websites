"""Titelbild einer Kurzfolge (1080×1920): Standbild, „SO HIGH“, darunter die Schlagzeile. Zeilen und Zeitpunkt stehen in schnitt.py der
Folge: TITELBILD = dict(t=<Sekunde>, zeilen=((Text, Größe, Farbe), …), runter=<Pixel>).

  FOLGE=x EGL_PLATFORM=surfaceless <bl>/bin/python render_shot.py standbild <shot:t> folgen/x/build folgen/x/build/titel.png
  FOLGE=x <vx>/bin/python -B make_cover.py <standbild.png oder bildnummer> [ausgabe.png]   ->  folgen/x/out/titelbild.png
  runter=170 in TITELBILD (oder RUNTER=170): Bild um so viele Pixel nach unten schieben, damit die Schrift keine Köpfe verdeckt;
  die Lücke oben wird gespiegelt, mit oben="rand" wird die oberste Reihe fortgesetzt
Schrift im sicheren Bereich (y 288–1248) und in der Mitte (3:4), die TikTok im Raster zeigt.
"""
import os
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageFont

import assemble as A
import pfad
import schnitt as F

FONT = os.path.join(pfad.HERE, "assets", "fonts", "Nunito-Black.ttf")
W, H = 1080, 1920
GELB, DUNKEL, WEISS = (255, 210, 31), (14, 10, 20), (255, 255, 255)
ZEILEN = F.TITELBILD["zeilen"]
T_BILD = F.TITELBILD["t"]                            # Zeitpunkt des Standbilds (Farbstimmung der Einstellung)


def font(sz):
    return ImageFont.truetype(FONT, sz)


def zeile(img, y, text, size, fill, stroke=14, winkel=0.0, maxb=960):
    d0 = ImageDraw.Draw(Image.new("RGBA", (10, 10)))
    while True:                                  # so lange verkleinern, bis die Zeile in den Rand passt
        f = font(size)
        bb = d0.textbbox((0, 0), text, font=f, stroke_width=stroke)
        if bb[2] - bb[0] <= maxb or size < 50:
            break
        size -= 2
    t = Image.new("RGBA", (bb[2] - bb[0] + 40, bb[3] - bb[1] + 40), (0, 0, 0, 0))
    ImageDraw.Draw(t).text((20 - bb[0], 20 - bb[1]), text, font=f, fill=fill, stroke_width=stroke, stroke_fill=DUNKEL)
    if winkel:
        t = t.rotate(winkel, resample=Image.BICUBIC, expand=True)
    sh = Image.new("RGBA", t.size, (0, 0, 0, 0))
    sh.putalpha(t.getchannel("A").filter(ImageFilter.GaussianBlur(9)).point(lambda v: int(v * 0.6)))
    img.alpha_composite(sh, ((W - t.width) // 2, y + 8))
    img.alpha_composite(t, ((W - t.width) // 2, y))
    return y + t.height


def main():
    quelle = sys.argv[1]
    vig, A.vignette = A.vignette, lambda stark: 1.0                  # Randabdunklung erst am Ende, sonst entsteht beim Schieben eine Kante
    if quelle.endswith(".png"):
        roh = A.farbe(Image.open(quelle).convert("RGB").resize((W, H)), T_BILD, A.set_at(T_BILD))
    else:
        roh = A.farbbild(os.path.join(pfad.BUILD, "frames"), int(quelle))      # Farbe wie im Schnitt, ohne Schrift
    runter = int(os.environ.get("RUNTER", F.TITELBILD.get("runter", 0)))
    img = Image.new("RGB", (W, H), (10, 9, 14))
    img.paste(roh.crop((0, 0, W, H - runter)), (0, runter))
    if runter > 0 and F.TITELBILD.get("oben") == "rand":             # oberste Reihe nach oben fortsetzen (glatte Wand)
        img.paste(roh.crop((0, 0, W, 4)).resize((W, runter + 2)), (0, 0))
    elif runter > 0:                                                 # sonst spiegeln (Decke mit Lampen)
        img.paste(roh.crop((0, 0, W, runter)).transpose(Image.FLIP_TOP_BOTTOM), (0, 0))
    img = Image.fromarray((np.asarray(img).astype(np.float32) * vig(0.30)).clip(0, 255).astype(np.uint8))
    img = ImageEnhance.Color(ImageEnhance.Contrast(img).enhance(1.08)).enhance(1.12).convert("RGBA")
    d = ImageDraw.Draw(img)
    t, f = "SO HIGH", font(54)
    tw = d.textlength(t, font=f)
    d.rounded_rectangle(((W - tw) / 2 - 34, 300, (W + tw) / 2 + 34, 384), radius=42, fill=WEISS, outline=DUNKEL, width=6)
    d.text(((W - tw) / 2, 312), t, font=f, fill=DUNKEL)
    y = 396
    for text, size, farbe in ZEILEN:
        y = zeile(img, y, text, size, farbe, 16, winkel=-3.0, maxb=940) - 36
    ziel = sys.argv[2] if len(sys.argv) > 2 else os.path.join(pfad.OUT, "titelbild.png")
    os.makedirs(os.path.dirname(os.path.abspath(ziel)), exist_ok=True)
    img.convert("RGB").save(ziel)
    print(ziel)


if __name__ == "__main__":
    main()
