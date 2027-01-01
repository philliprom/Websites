"""Texturen „Aus Versehen eine Bank überfallen“: Strickmütze, Schilder, Plakate, Spielgeld. Selbst gezeichnet, keine echten Marken, kein echter Schein.

  python3 -I folgen/bank/tex.py      -> folgen/bank/assets/*.png
"""
import math
import os

from PIL import Image, ImageDraw, ImageFont

HIER = os.path.dirname(os.path.abspath(__file__))
A = os.path.join(HIER, "assets")
FO = os.path.join(HIER, "..", "..", "assets", "fonts")
ROT, DUNKEL, WEISS, GELB, PETROL = (222, 52, 46), (38, 40, 52), (252, 251, 246), (255, 211, 77), (24, 96, 104)
ROSA = (246, 156, 176)


def F(s, datei="Nunito-Black.ttf"):
    return ImageFont.truetype(os.path.join(FO, datei), s)


def M(s):
    return F(s, "PermanentMarker.woff")


def sp(im, name):
    im.save(os.path.join(A, name + ".png"))


def mitte(d, xy, t, f, farbe):
    d.text(xy, t, font=f, fill=farbe, anchor="mm")


def muetze():
    """Strickmuster rundum (Breite = einmal um den Kopf): kräftige Streifen, Zacken, Punkte, Maschen. Klein gehalten, sonst flimmert es."""
    b, h, k4 = 768, 384, 4
    im = Image.new("RGB", (b * k4, h * k4), (255, 176, 46))
    d = ImageDraw.Draw(im)
    PET, ROT_, ORA = (34, 160, 152), (236, 84, 62), (255, 176, 46)
    for y0, y1, f in ((0, 70, PET), (70, 84, WEISS), (84, 136, ORA), (136, 150, WEISS), (150, 200, ROT_), (200, 214, WEISS), (214, 268, ORA), (268, 282, WEISS), (282, 330, PET), (330, 344, WEISS), (344, h, ROT_)):
        d.rectangle((0, y0 * k4, b * k4, y1 * k4), fill=f)
    n = 24
    w = b * k4 / n
    for y, hoch, f in ((110, 30, ROT_), (241, 32, PET)):     # Zackenbänder
        for k in range(n):
            d.polygon([(w * k, (y + hoch / 2) * k4), (w * (k + 0.5), (y - hoch / 2) * k4), (w * (k + 1), (y + hoch / 2) * k4)], fill=f)
    for y in (175, 306):                                     # Punkte
        for k in range(n):
            x, r = w * (k + 0.5), 8 * k4
            d.ellipse((x - r, y * k4 - r, x + r, y * k4 + r), fill=WEISS)
    m = Image.new("L", im.size, 0)                           # Maschen
    dm = ImageDraw.Draw(m)
    for y in range(0, h, 12):
        for x in range(0, b, 16):
            dm.line((x * k4, y * k4, (x + 8) * k4, (y + 7) * k4), fill=40, width=2 * k4)
            dm.line(((x + 16) * k4, y * k4, (x + 8) * k4, (y + 7) * k4), fill=40, width=2 * k4)
    im.paste((40, 30, 40), (0, 0), m)
    sp(im.resize((b, h), Image.LANCZOS), "muetze")


def schweinchen(d, x, y, s, f=ROSA):
    """Sparschwein von der Seite."""
    dk = tuple(int(v * 0.72) for v in f)
    d.ellipse((x - 0.62 * s, y - 0.44 * s, x + 0.52 * s, y + 0.40 * s), fill=f, outline=dk, width=int(0.035 * s))
    for u in (-0.36, 0.20):
        d.rounded_rectangle((x + u * s - 0.09 * s, y + 0.26 * s, x + u * s + 0.09 * s, y + 0.56 * s), 0.04 * s, fill=f, outline=dk, width=int(0.03 * s))
    d.ellipse((x + 0.20 * s, y - 0.36 * s, x + 0.78 * s, y + 0.20 * s), fill=f, outline=dk, width=int(0.035 * s))
    d.rounded_rectangle((x + 0.66 * s, y - 0.17 * s, x + 0.90 * s, y + 0.09 * s), 0.07 * s, fill=dk)
    d.polygon([(x + 0.30 * s, y - 0.30 * s), (x + 0.26 * s, y - 0.58 * s), (x + 0.50 * s, y - 0.36 * s)], fill=dk)
    d.ellipse((x + 0.48 * s, y - 0.17 * s, x + 0.56 * s, y - 0.07 * s), fill=DUNKEL)
    d.rounded_rectangle((x - 0.20 * s, y - 0.44 * s, x + 0.06 * s, y - 0.37 * s), 0.02 * s, fill=DUNKEL)
    d.arc((x - 0.80 * s, y - 0.18 * s, x - 0.58 * s, y + 0.06 * s), 90, 360, fill=dk, width=int(0.045 * s))


def schilder():
    im = Image.new("RGB", (1500, 420), PETROL)               # großes Bankschild
    d = ImageDraw.Draw(im)
    schweinchen(d, 216, 214, 224)
    mitte(d, (958, 212), "BANK", F(322), WEISS)
    sp(im, "bank")

    im = Image.new("RGB", (700, 880), WEISS)                 # Mützen bitte abnehmen!
    d = ImageDraw.Draw(im)
    d.rectangle((0, 0, 699, 879), outline=ROT, width=26)
    cx, cy = 350, 300
    d.ellipse((cx - 40, cy - 236, cx + 40, cy - 156), fill=(236, 84, 62))
    d.pieslice((cx - 150, cy - 172, cx + 150, cy + 130), 180, 360, fill=(34, 160, 152))
    d.rounded_rectangle((cx - 170, cy - 30, cx + 170, cy + 46), 26, fill=(255, 176, 46))
    d.ellipse((cx - 240, cy - 262, cx + 240, cy + 218), outline=ROT, width=34)
    d.line((cx - 168, cy - 190, cx + 168, cy + 146), fill=ROT, width=34)
    mitte(d, (350, 606), "MÜTZEN", F(138), DUNKEL)
    mitte(d, (350, 718), "BITTE", F(92), DUNKEL)
    mitte(d, (350, 806), "ABNEHMEN!", F(100), ROT)
    sp(im, "muetzen_ab")

    im = Image.new("RGB", (760, 980), GELB)                  # Werbeplakat
    d = ImageDraw.Draw(im)
    mitte(d, (380, 110), "SPAREN", F(170), DUNKEL)
    mitte(d, (380, 250), "MACHT REICH*", F(98), ROT)
    schweinchen(d, 360, 560, 360)
    mitte(d, (380, 880), "*in 900 Jahren", F(62), DUNKEL)
    sp(im, "plakat")

    im = Image.new("RGB", (900, 360), (20, 24, 30))          # Zinsanzeige
    d = ImageDraw.Draw(im)
    mitte(d, (450, 96), "ZINSEN HEUTE", F(88), (255, 170, 60))
    mitte(d, (450, 240), "0,01 %", F(160), (110, 255, 150))
    sp(im, "zinsen")

    im = Image.new("RGB", (620, 220), DUNKEL)
    d = ImageDraw.Draw(im)
    mitte(d, (310, 108), "KASSE", F(150), WEISS)
    sp(im, "kasse")

    im = Image.new("RGB", (640, 300), (18, 20, 28))          # Thermometer an der Hauswand
    d = ImageDraw.Draw(im)
    mitte(d, (320, 148), "−12 °C", F(168), (120, 214, 255))
    sp(im, "minus12")

    im = Image.new("RGB", (620, 400), WEISS)                 # dein Auszahlungsschein
    d = ImageDraw.Draw(im)
    d.rectangle((8, 8, 611, 391), outline=PETROL, width=12)
    d.rectangle((8, 8, 611, 104), fill=PETROL)
    mitte(d, (310, 56), "AUSZAHLUNG", F(72), WEISS)
    d.text((310, 246), "10 €", font=M(190), fill=(40, 80, 190), anchor="mm")
    sp(im, "beleg")

    im = Image.new("RGB", (700, 240), WEISS)                 # Anhänger am Geldsack
    d = ImageDraw.Draw(im)
    d.rectangle((6, 6, 693, 233), outline=DUNKEL, width=10)
    mitte(d, (350, 118), "1.000.000 €", F(112), DUNKEL)
    sp(im, "million")

    im = Image.new("RGBA", (420, 420), (0, 0, 0, 0))         # Eurozeichen auf dem Sack
    d = ImageDraw.Draw(im)
    d.text((210, 206), "€", font=F(400), fill=(92, 60, 30, 255), anchor="mm")
    sp(im, "euro")

    im = Image.new("RGB", (900, 200), (30, 76, 160))         # Streifen auf dem Streifenwagen
    d = ImageDraw.Draw(im)
    mitte(d, (450, 98), "POLIZEI", F(168), WEISS)
    sp(im, "polizei")

    im = Image.new("RGB", (520, 200), (30, 76, 160))
    d = ImageDraw.Draw(im)
    mitte(d, (260, 98), "POLIZEI", F(118), WEISS)
    sp(im, "polizei_klein")


def geld():
    """Spielgeld mit Sparschwein."""
    im = Image.new("RGB", (760, 380), (118, 196, 126))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((22, 22, 738, 358), 22, outline=(60, 130, 74), width=12)
    d.ellipse((250, 60, 510, 320), fill=(206, 236, 200))
    schweinchen(d, 372, 196, 150)
    for x, y in ((104, 84), (656, 296)):
        mitte(d, (x, y), "€", F(118), (40, 104, 56))
    sp(im, "geld")


if __name__ == "__main__":
    os.makedirs(A, exist_ok=True)
    muetze()
    schilder()
    geld()
    print("fertig", len(os.listdir(A)), "Bilder")
