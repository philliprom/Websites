"""Texturen für SO HIGH · Folge 7 „Die Schlange“ (PIL):

  nur_heute.png         Giebelschild der Weihnachtsmann-Hütte: NUR HEUTE! (er hält es für einen Konsolen-Verkauf)
  schild_wm.png         Schild an der Rückwand innen: WEIHNACHTSMANN (erst bei der Auflösung im Bild)
  wunschzettel_1..3.png Wunschzettel der Kinder („Lieber Weihnachtsmann …“, Kinderschrift, Bildchen)
  zettel_gamer.png      sein Zettel: Kassenbon vom Kiosk (12 Energy), darauf mit Edding KONSOLE / 2 CONTROLLER / SCHLAF

  python3 tex_folge7.py
"""
import math
import os

from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
A = os.path.join(HERE, "assets")
F = os.path.join(A, "fonts")
GOLD = (236, 190, 72)


def font(name, size):
    return ImageFont.truetype(os.path.join(F, name), size)


def mitte(d, y, text, name, size, W, fill, rand=30, x0=0, stroke=0, stroke_fill=None):
    while size > 8:
        f = font(name, size)
        w = d.textlength(text, font=f)
        if w <= W - 2 * rand:
            break
        size -= 2
    d.text((x0 + (W - w) / 2, y), text, font=f, fill=fill, stroke_width=stroke, stroke_fill=stroke_fill)
    return f


def stern(d, cx, cy, r, fill, zacken=5, innen=0.45, drehung=-90):
    pts = []
    for k in range(2 * zacken):
        rr = r if k % 2 == 0 else r * innen
        a = math.radians(drehung + 180 * k / zacken)
        pts.append((cx + rr * math.cos(a), cy + rr * math.sin(a)))
    d.polygon(pts, fill=fill)


def nur_heute():
    W, H = 1500, 500
    im = Image.new("RGB", (W, H), (28, 74, 46))
    d = ImageDraw.Draw(im)
    d.rectangle((10, 10, W - 11, H - 11), outline=GOLD, width=16)
    d.rectangle((40, 40, W - 41, H - 41), outline=(246, 232, 190), width=4)
    mitte(d, 70, "NUR HEUTE!", "Oswald-Bold.woff", 300, W, GOLD, rand=170, stroke=6, stroke_fill=(120, 80, 20))
    for cx in (110, W - 110):
        stern(d, cx, H / 2, 62, GOLD)
        stern(d, cx, H / 2, 26, (255, 246, 210))
    im.save(os.path.join(A, "nur_heute.png"))


def schild_wm():
    W, H = 1072, 300
    im = Image.new("RGB", (W, H), (250, 244, 228))
    d = ImageDraw.Draw(im)
    d.rectangle((6, 6, W - 7, H - 7), outline=GOLD, width=14)
    mitte(d, 46, "WEIHNACHTSMANN", "Oswald-Bold.woff", 170, W, (190, 30, 40), rand=60)
    for cx in (40, W - 40):
        stern(d, cx, 40, 22, GOLD)
    im.save(os.path.join(A, "schild_wm.png"))


ZETTEL = [
    ("Lieber Weinachtsman!", ["ein Pony", "Schlitten"], (220, 60, 60), "pony"),
    ("Lieber Weihnachtsmann", ["Teddy", "Kekse"], (60, 110, 210), "teddy"),
    ("LIEBER WEIHNACHTSMANN", ["Rakete", "Hund"], (40, 150, 80), "rakete"),
]


def bildchen(d, art, x, y, s):
    if art == "pony":
        d.ellipse((x, y + 20 * s, x + 110 * s, y + 70 * s), fill=(170, 110, 60))
        d.ellipse((x + 90 * s, y, x + 135 * s, y + 40 * s), fill=(170, 110, 60))
        for k in range(4):
            d.rectangle((x + (12 + 24 * k) * s, y + 60 * s, x + (20 + 24 * k) * s, y + 100 * s), fill=(120, 70, 40))
        d.line((x, y + 30 * s, x - 20 * s, y + 60 * s), fill=(90, 50, 30), width=int(8 * s))
    elif art == "teddy":
        c = (160, 105, 60)
        d.ellipse((x + 20 * s, y + 40 * s, x + 100 * s, y + 120 * s), fill=c)
        d.ellipse((x + 30 * s, y, x + 90 * s, y + 55 * s), fill=c)
        d.ellipse((x + 22 * s, y - 6 * s, x + 44 * s, y + 16 * s), fill=c)
        d.ellipse((x + 76 * s, y - 6 * s, x + 98 * s, y + 16 * s), fill=c)
        d.ellipse((x + 46 * s, y + 18 * s, x + 54 * s, y + 26 * s), fill=(20, 20, 20))
        d.ellipse((x + 66 * s, y + 18 * s, x + 74 * s, y + 26 * s), fill=(20, 20, 20))
    else:
        d.polygon([(x + 50 * s, y), (x + 80 * s, y + 50 * s), (x + 80 * s, y + 110 * s), (x + 20 * s, y + 110 * s),
                   (x + 20 * s, y + 50 * s)], fill=(200, 200, 210))
        d.ellipse((x + 38 * s, y + 50 * s, x + 62 * s, y + 74 * s), fill=(70, 140, 220))
        d.polygon([(x + 30 * s, y + 110 * s), (x + 70 * s, y + 110 * s), (x + 50 * s, y + 150 * s)], fill=(240, 140, 40))


def wunschzettel():
    W, H = 600, 800
    for k, (titel, wuensche, farbe, art) in enumerate(ZETTEL, start=1):
        im = Image.new("RGB", (W, H), (252, 251, 246))
        d = ImageDraw.Draw(im)
        for j in range(9):   # Linien wie im Schulheft
            d.line((30, 190 + 64 * j, W - 30, 190 + 64 * j), fill=(170, 200, 230), width=3)
        mitte(d, 40, titel, "PermanentMarker.woff", 64, W, farbe, rand=30)
        fz = font("PermanentMarker.woff", 58)
        for j, w in enumerate(wuensche):
            d.text((60, 210 + 130 * j), f"{j + 1}. {w}", font=fz, fill=(40, 40, 60))
        bildchen(d, art, 330, 520, 1.7)
        for j, (cx, cy) in enumerate(((80, 640), (520, 180), (110, 520))):
            stern(d, cx, cy, 34, (245, 196, 40))
        im.save(os.path.join(A, f"wunschzettel_{k}.png"))


def zettel_gamer():
    W, H = 360, 900
    im = Image.new("RGB", (W, H), (248, 247, 242))
    d = ImageDraw.Draw(im)
    fm = font("Oswald-Bold.woff", 34)
    fk = font("Oswald-Bold.woff", 26)
    mitte(d, 20, "KIOSK", "Oswald-Bold.woff", 52, W, (60, 60, 66))
    d.text((24, 96), "ENERGY 0,5L      x12", font=fk, fill=(110, 110, 116))
    d.text((24, 130), "PFAND              x12", font=fk, fill=(110, 110, 116))
    d.line((20, 176, W - 20, 176), fill=(140, 140, 146), width=2)
    d.text((24, 186), "SUMME            25,80", font=fm, fill=(90, 90, 96))
    # seine Edding-Schrift, schief und groß
    fe = font("PermanentMarker.woff", 74)
    for j, (t, dx, dw) in enumerate((("KONSOLE", 18, -6), ("2 CONTROLLER", 10, 4), ("SCHLAF", 40, -3))):
        lay = Image.new("RGBA", (W, 200), (0, 0, 0, 0))
        dl = ImageDraw.Draw(lay)
        size = 74
        while size > 20:
            f = font("PermanentMarker.woff", size)
            if dl.textlength(t, font=f) < W - 40:
                break
            size -= 4
        dl.text((dx, 40), t, font=f, fill=(20, 20, 26, 255))
        lay = lay.rotate(dw, resample=Image.BICUBIC)
        im.paste(lay, (0, 270 + 170 * j), lay)
    d.line((60, 880 - 70, 300, 880 - 90), fill=(20, 20, 26), width=7)   # Unterstrich unter SCHLAF
    im.save(os.path.join(A, "zettel_gamer.png"))


if __name__ == "__main__":
    nur_heute()
    schild_wm()
    wunschzettel()
    zettel_gamer()
    print("Texturen Folge 7 fertig")
