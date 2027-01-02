"""Texturen „Papa aus dem Fenster geworfen“: Abholschild, Müllwagen-Schriftzug, Klemmbrett, Aufkleber, Dekokiste, Familienfoto. Selbst gezeichnet, keine echten Marken.

  python3 -I folgen/baum/tex.py      -> folgen/baum/assets/*.png
"""
import os

from PIL import Image, ImageDraw, ImageFont

HIER = os.path.dirname(os.path.abspath(__file__))
A = os.path.join(HIER, "assets")
FO = os.path.join(HIER, "..", "..", "assets", "fonts")
ROT, DUNKEL, WEISS, GELB, GRUEN, ORANGE = (214, 48, 50), (38, 40, 52), (252, 251, 246), (255, 211, 77), (46, 132, 84), (255, 122, 26)


def F(s, datei="Nunito-Black.ttf"):
    return ImageFont.truetype(os.path.join(FO, datei), s)


def M(s):
    return F(s, "PermanentMarker.woff")


def sp(im, name):
    im.save(os.path.join(A, name + ".png"))


def mitte(d, xy, t, f, farbe):
    d.text(xy, t, font=f, fill=farbe, anchor="mm")


def tanne(d, x, y, s, f):
    """Tanne als Piktogramm, (x, y) = Fußpunkt, s = Höhe."""
    d.rectangle((x - 0.07 * s, y - 0.18 * s, x + 0.07 * s, y), fill=(122, 80, 48))
    for k, (b, u, o) in enumerate(((0.42, 0.14, 0.52), (0.33, 0.38, 0.76), (0.22, 0.62, 1.0))):
        d.polygon([(x - b * s, y - u * s), (x + b * s, y - u * s), (x, y - o * s)], fill=f)


def haken(d, x, y, s, f, b):
    d.line([(x - 0.45 * s, y), (x - 0.1 * s, y + 0.38 * s), (x + 0.5 * s, y - 0.45 * s)], fill=f, width=b, joint="curve")


def abholung():
    im = Image.new("RGB", (560, 640), WEISS)
    d = ImageDraw.Draw(im)
    d.rectangle((0, 0, 559, 639), outline=GRUEN, width=22)
    mitte(d, (280, 96), "BAUM-", F(112), DUNKEL)
    mitte(d, (280, 200), "ABHOLUNG", F(84), DUNKEL)
    tanne(d, 280, 470, 210, GRUEN)
    d.rectangle((22, 494, 537, 617), fill=ROT)
    mitte(d, (280, 556), "HEUTE", F(112), WEISS)
    sp(im, "abholung")


def wagen():
    im = Image.new("RGB", (700, 120), ORANGE)
    mitte(ImageDraw.Draw(im), (350, 60), "MÜLLABFUHR", F(94), WEISS)
    sp(im, "muellabfuhr")


def klemmbrett():
    """Die Liste der Müllabfuhr: Tanne, Tanne, Tanne, und einer mit Schnurrbart."""
    im = Image.new("RGB", (640, 860), WEISS)
    d = ImageDraw.Draw(im)
    d.rectangle((0, 0, 639, 138), fill=ORANGE)
    mitte(d, (320, 70), "ABGEHOLT", F(112), WEISS)
    for k in range(3):
        y = 232 + 138 * k
        d.rectangle((40, y - 46, 132, y + 46), outline=DUNKEL, width=9)
        haken(d, 88, y, 78, GRUEN, 20)
        d.text((168, y), "Tanne", font=F(100), fill=DUNKEL, anchor="lm")
    y = 664
    d.rectangle((40, y - 46, 132, y + 46), outline=DUNKEL, width=9)
    haken(d, 88, y, 78, GRUEN, 20)
    d.text((168, y - 6), "Tanne mit", font=F(88), fill=DUNKEL, anchor="lm")
    d.text((62, y + 110), "Schnurrbart", font=M(82), fill=ROT, anchor="lm")
    sp(im, "klemmbrett")


def aufkleber():
    im = Image.new("RGBA", (420, 300), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((6, 6, 413, 293), 40, fill=GRUEN, outline=WEISS, width=14)
    mitte(d, (210, 104), "BIO-", F(104), WEISS)
    mitte(d, (210, 200), "MÜLL", F(112), WEISS)
    sp(im, "aufkleber")


def kiste():
    im = Image.new("RGB", (460, 220), (206, 150, 92))
    d = ImageDraw.Draw(im)
    mitte(d, (230, 76), "WEIHNACHTS-", M(54), DUNKEL)
    mitte(d, (230, 156), "KRAM", M(92), ROT)
    sp(im, "kiste")


def foto():
    """Familienfoto: drei Köpfe, der größte mit Schnurrbart."""
    im = Image.new("RGB", (480, 380), (246, 214, 148))
    d = ImageDraw.Draw(im)
    for x, y, r, haar, pulli in ((150, 190, 62, (138, 129, 120), (154, 158, 166)), (330, 200, 56, (90, 51, 32), (47, 122, 82)), (240, 258, 50, (59, 42, 32), (106, 69, 194))):
        d.rounded_rectangle((x - 1.25 * r, y + 0.8 * r, x + 1.25 * r, 400), 40, fill=pulli)
        d.ellipse((x - 1.08 * r, y - 1.2 * r, x + 1.08 * r, y + 0.7 * r), fill=haar)
        d.ellipse((x - 0.9 * r, y - 0.86 * r, x + 0.9 * r, y + 1.02 * r), fill=(240, 200, 168))
        for s in (-1, 1):
            d.ellipse((x + s * 0.36 * r - 9, y - 12, x + s * 0.36 * r + 9, y + 8), fill=DUNKEL)
        if r == 62:
            d.ellipse((x - 42, y + 20, x + 4, y + 44), fill=(122, 112, 104))
            d.ellipse((x - 4, y + 20, x + 42, y + 44), fill=(122, 112, 104))
        else:
            d.arc((x - 24, y + 4, x + 24, y + 40), 10, 170, fill=(160, 60, 50), width=8)
    d.rectangle((0, 0, 479, 379), outline=(122, 78, 44), width=26)
    sp(im, "foto")


if __name__ == "__main__":
    os.makedirs(A, exist_ok=True)
    for f in (abholung, wagen, klemmbrett, aufkleber, kiste, foto):
        f()
    print(sorted(os.listdir(A)))
