"""Texturen „In die Schule eingebrochen“: Tafel, Klassenbuch, Schilder, Uhr. Alles selbst gezeichnet.

  python3 -I folgen/schule/tex.py      -> folgen/schule/assets/*.png
"""
import math
import os
import random

from PIL import Image, ImageDraw, ImageFilter, ImageFont

HIER = os.path.dirname(os.path.abspath(__file__))
A = os.path.join(HIER, "assets")
FONTS = os.path.join(HIER, "..", "..", "assets", "fonts")
NUN = os.path.join(FONTS, "Nunito-Black.ttf")
HAND = os.path.join(FONTS, "PermanentMarker.woff")


def F(p, s):
    return ImageFont.truetype(p, s)


def kreide(im, seed=3):
    """Kreideschrift rau machen: feine Lücken im Strich."""
    rnd = random.Random(seed)
    px = im.load()
    b, h = im.size
    for _ in range(b * h // 9):
        x, y = rnd.randrange(b), rnd.randrange(h)
        r, g, b_, a = px[x, y]
        if a:
            px[x, y] = (r, g, b_, int(a * rnd.uniform(0.25, 0.8)))
    return im


def mitte(d, xy, text, font, fill):
    l, o, r, u = d.textbbox((0, 0), text, font=font)
    d.text((xy[0] - (l + r) / 2, xy[1] - (o + u) / 2), text, font=font, fill=fill)


def tafel(name, eins):
    b, h = 1830, 600
    im = Image.new("RGB", (b, h), (38, 92, 70))
    rnd = random.Random(5)
    w = Image.new("RGBA", (b, h), (0, 0, 0, 0))             # Wischspuren
    dw = ImageDraw.Draw(w)
    for _ in range(26):
        x, y = rnd.randrange(-100, b), rnd.randrange(h)
        dw.line((x, y, x + rnd.randrange(300, 800), y + rnd.randrange(-60, 60)), fill=(200, 226, 210, 16), width=rnd.randrange(30, 90))
    im.paste(w.filter(ImageFilter.GaussianBlur(14)), (0, 0), w.filter(ImageFilter.GaussianBlur(14)))
    k = Image.new("RGBA", (b, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(k)
    weiss, gelb, rosa, blau = (246, 248, 240, 255), (255, 222, 92, 255), (255, 158, 178, 255), (150, 214, 255, 255)
    mitte(d, (520, 150), "Schöne", F(HAND, 220), weiss)
    mitte(d, (520, 372), "Ferien!", F(HAND, 262), gelb)
    d.line((210, 530, 850, 508), fill=rosa, width=12)
    # Schneemann aus Kreide
    for cy, r in ((440, 105), (275, 76), (155, 54)):
        d.ellipse((1110 - r, cy - r, 1110 + r, cy + r), outline=weiss, width=10)
    d.polygon([(1110, 150), (1178, 166), (1110, 176)], outline=(255, 166, 70, 255), width=8)
    for x in (1090, 1130):
        d.ellipse((x - 7, 130, x + 7, 144), fill=weiss)
    d.rectangle((1068, 50, 1152, 106), outline=blau, width=9)
    d.line((1040, 106, 1180, 106), fill=blau, width=10)
    for x, y, r in ((190, 90, 26), (960, 90, 22), (955, 470, 20), (210, 470, 22), (1270, 90, 24), (1290, 470, 22)):
        for j in range(3):
            a = math.radians(60 * j + 15)
            d.line((x - r * math.cos(a), y - r * math.sin(a), x + r * math.cos(a), y + r * math.sin(a)), fill=blau, width=7)
    if eins:                                                # seine eigene Note, riesig, mit Sternchen
        d.line((1470, 190, 1560, 96), fill=weiss, width=30)
        d.line((1560, 96, 1560, 500), fill=weiss, width=32)
        d.line((1480, 500, 1640, 500), fill=weiss, width=28)
    if eins == 2:
        P = []
        for j in range(10):
            a = math.radians(-90 + 36 * j)
            r = 78 if j % 2 == 0 else 33
            P.append((1712 + r * math.cos(a), 150 + r * math.sin(a)))
        d.line(P + [P[0], P[1]], fill=gelb, width=16, joint="curve")
    im.paste(kreide(k), (0, 0), k)
    im.save(os.path.join(A, name))


def klassenbuch():
    b, h = 1100, 800
    im = Image.new("RGB", (b, h), (252, 248, 236))
    d = ImageDraw.Draw(im)
    d.rectangle((0, 0, b - 1, 104), fill=(36, 88, 150))
    mitte(d, (b / 2, 52), "KLASSENBUCH", F(NUN, 74), (255, 255, 255))
    zeilen = (("Emma", "fehlt"), ("Ben", "fehlt"), ("Lea", "fehlt"), ("Can", "fehlt"), ("Mathelehrer", "fehlt"), ("ICH", "DA!!!"))
    for k, (n_, s) in enumerate(zeilen):
        y = 104 + 116 * k
        ich = n_ == "ICH"
        if ich:
            d.rectangle((0, y, b, y + 116), fill=(255, 232, 128))
        d.line((0, y + 116, b, y + 116), fill=(168, 190, 214), width=4)
        d.text((50, y + 18), n_, font=F(HAND, 86), fill=(28, 52, 110))
        mitte(d, (840, y + 60), s, F(HAND, 96 if ich else 84), (20, 130, 60) if ich else (206, 36, 40))
    d.line((640, 104, 640, h), fill=(206, 120, 120), width=4)
    im.save(os.path.join(A, "klassenbuch.png"))


def schilder():
    im = Image.new("RGB", (900, 620), (226, 42, 48))
    d = ImageDraw.Draw(im)
    d.rectangle((26, 26, 873, 593), outline=(255, 255, 255), width=14)
    mitte(d, (450, 190), "FERIEN", F(NUN, 218), (255, 255, 255))
    mitte(d, (450, 400), "Schule zu!", F(NUN, 138), (255, 226, 92))
    mitte(d, (450, 530), "Und bitte nicht durchs Fenster!", F(NUN, 50), (255, 255, 255))
    im.save(os.path.join(A, "schild_ferien.png"))
    im = Image.new("RGB", (2400, 360), (36, 88, 150))
    d = ImageDraw.Draw(im)
    mitte(d, (1200, 176), "GESAMTSCHULE", F(NUN, 250), (255, 255, 255))
    im.save(os.path.join(A, "schild_schule.png"))
    im = Image.new("RGB", (1800, 380), (255, 214, 64))
    d = ImageDraw.Draw(im)
    for k, x in enumerate(range(-60, 1900, 120)):
        d.polygon([(x, 0), (x + 60, 0), (x + 30, 44)], fill=(226, 42, 48) if k % 2 else (36, 150, 90))
        d.polygon([(x, 380), (x + 60, 380), (x + 30, 336)], fill=(36, 150, 90) if k % 2 else (226, 42, 48))
    mitte(d, (900, 190), "SCHÖNE FERIEN!", F(NUN, 196), (40, 36, 60))
    im.save(os.path.join(A, "banner.png"))
    im = Image.new("RGB", (400, 200), (250, 250, 246))
    d = ImageDraw.Draw(im)
    mitte(d, (200, 100), "ALARM", F(NUN, 104), (206, 30, 36))
    im.save(os.path.join(A, "schild_alarm.png"))


def uhr():
    n = 512
    im = Image.new("RGB", (n, n), (252, 252, 248))
    d = ImageDraw.Draw(im)
    for k in range(60):
        a = math.radians(6 * k)
        r0, w = (196, 12) if k % 5 == 0 else (222, 4)
        d.line((256 + r0 * math.sin(a), 256 - r0 * math.cos(a), 256 + 240 * math.sin(a), 256 - 240 * math.cos(a)), fill=(28, 30, 38), width=w)
    for ang, r, w, f in ((240, 128, 26, (28, 30, 38)), (0, 192, 18, (28, 30, 38))):          # acht Uhr
        a = math.radians(ang)
        d.line((256, 256, 256 + r * math.sin(a), 256 - r * math.cos(a)), fill=f, width=w)
    d.ellipse((236, 236, 276, 276), fill=(206, 30, 36))
    rund = Image.new("L", im.size, 0)                         # Ecken durchsichtig: Das Zifferblatt ist rund
    ImageDraw.Draw(rund).ellipse((6, 6, im.width - 6, im.height - 6), fill=255)
    im.putalpha(rund)
    im.save(os.path.join(A, "uhr.png"))


def himmel():
    """Wintermorgen: unten orange, oben blau, ein paar Wolken."""
    b, h = 1600, 900
    im = Image.new("RGB", (b, h))
    d = ImageDraw.Draw(im)
    st = [(0.0, (76, 142, 222)), (0.45, (140, 196, 240)), (0.72, (250, 214, 186)), (0.88, (255, 186, 128)), (1.0, (255, 214, 150))]
    for y in range(h):
        u = y / (h - 1)
        for (a, ca), (e, ce) in zip(st, st[1:]):
            if a <= u <= e:
                w = (u - a) / (e - a)
                d.line((0, y, b, y), fill=tuple(round(p + (q - p) * w) for p, q in zip(ca, ce)))
                break
    for cx, cy, s in ((260, 240, 1.2), (820, 150, 0.9), (1280, 300, 1.3), (600, 420, 0.8)):
        for dx, dy, r in ((-90, 12, 46), (-36, -12, 62), (34, -6, 56), (92, 14, 42)):
            d.ellipse((cx + dx * s - r * s, cy + dy * s - r * s * 0.7, cx + dx * s + r * s, cy + dy * s + r * s * 0.7), fill=(255, 250, 244))
    im.save(os.path.join(A, "himmel.png"))


if __name__ == "__main__":
    os.makedirs(A, exist_ok=True)
    tafel("tafel.png", 0)
    tafel("tafel_eins.png", 1)
    tafel("tafel_eins_stern.png", 2)
    klassenbuch()
    schilder()
    uhr()
    himmel()
    print("fertig")
