"""Titelbild SO HIGH · „Das Last-Minute-Geschenk“ (1080×1920): du stehst nachts in der Tankstelle und hältst stolz
einen Kanister Scheibenwischwasser hoch (Bild aus build/frames mit derselben Farbstimmung wie im Schnitt, ohne
Untertitel), oben die Schlagzeile. Die Pointe (die ganze Familie war auch an der Tankstelle) bleibt offen.
  python3 make_cover.py <bildnummer> [ausgabe.png]   ->  out/titelbild.png
Schrift im sicheren Bereich (y 288–1248) bzw. in der Mitte (3:4), die TikTok im Raster zeigt.
"""
import os
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageFont

import assemble as A

HERE = os.path.dirname(os.path.abspath(__file__))
FONT = os.path.join(HERE, "assets", "fonts", "Nunito-Black.ttf")
W, H = 1080, 1920
GELB = (255, 210, 31)
DUNKEL = (14, 10, 20)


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


def bild(f_nr):
    """Bild wie im Schnitt (Farbe, Leuchten), ohne Schrift."""
    t = (f_nr - 1) / A.FPS
    shot = A.set_at(t)
    src = Image.open(A.frame_path(os.path.join(HERE, "build", "frames"), f_nr)).convert("RGB")
    a = A.grade(np.asarray(src.resize((W, H), Image.LANCZOS), dtype=np.float32), shot)
    if shot["set"] in ("zimmer", "zimmer2", "zimmernacht", "zimmerpack"):
        a = A.bloom(a, 185, 0.7)
    elif shot["set"] == "tanke":
        a = A.bloom(a, 205, 0.45 if shot["id"] in A.TANKE_AUSSEN else 0.35)
    elif shot["set"] == "bescherung":
        a = A.bloom(a, 215, 0.35)
    elif shot["set"] == "stadt":
        a = A.bloom(a, 175, 0.6)
    elif shot["set"] in ("kiosknacht", "omanacht"):
        a = A.bloom(a, 210, 0.4)
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).convert("RGB")


def main():
    roh = bild(int(sys.argv[1]))
    runter = int(os.environ.get("RUNTER", "0"))      # Bild etwas nach unten schieben: Platz für die Schrift oben
    img = Image.new("RGB", (W, H), (10, 9, 14))
    img.paste(roh.crop((0, 0, W, H - runter)), (0, runter))
    if runter > 0:
        img.paste(roh.crop((0, 0, W, runter)).transpose(Image.FLIP_TOP_BOTTOM), (0, 0))
    img = ImageEnhance.Contrast(img).enhance(1.08)
    img = ImageEnhance.Color(img).enhance(1.1)
    shade = Image.new("L", (W, H), 0)                 # oben abdunkeln (Schrift über Himmel und Fenstern)
    sd = ImageDraw.Draw(shade)
    unten = int(os.environ.get("SCHATTEN_BIS", "760"))
    for y in range(0, unten):
        sd.line((0, y, W, y), fill=int(200 * (1 - y / unten) ** 1.3))
    img = Image.composite(Image.new("RGB", (W, H), (0, 0, 0)), img, shade).convert("RGBA")
    d = ImageDraw.Draw(img)
    t = "SO HIGH"
    f = font(54)
    tw = d.textlength(t, font=f)
    d.rounded_rectangle(((W - tw) / 2 - 34, 300, (W + tw) / 2 + 34, 384), radius=42, fill=(255, 255, 255),
                        outline=DUNKEL, width=6)
    d.text(((W - tw) / 2, 312), t, font=f, fill=DUNKEL)
    y = 400
    y = zeile(img, y, "ALLE GESCHENKE", 118, (255, 255, 255), 14, winkel=-3.0, maxb=940) - 30
    zeile(img, y, "VON DER TANKE", 132, GELB, 15, winkel=-3.0, maxb=960)
    ziel = sys.argv[2] if len(sys.argv) > 2 else os.path.join(HERE, "out", "titelbild.png")
    os.makedirs(os.path.dirname(os.path.abspath(ziel)), exist_ok=True)
    img.convert("RGB").save(ziel)
    print(ziel)


if __name__ == "__main__":
    main()
