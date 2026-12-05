"""Texturen für den Bahnübergang Kreuzbach (Teil 2): Baken, Gefahrzeichen, Ortsschild, Zugzielanzeige, Uhr im Auto,
Laster-Heckklappe, Hochspannungs-Warnschild, Tempo-70-Schild.

  python3 tex_bahn.py  ->  assets/*.png
"""
import math
import os

from PIL import Image, ImageDraw, ImageFont

from story import UHR

HERE = os.path.dirname(os.path.abspath(__file__))
A = os.path.join(HERE, "assets")
FB = os.path.join(A, "fonts", "Nunito-Black.ttf")
ROT = (200, 22, 30)


def font(sz):
    return ImageFont.truetype(FB, sz)


def bake(n):
    """Bake (Vorsignal vor dem Bahnübergang): weiß, n rote Schrägstreifen."""
    w, h = 160, 900
    im = Image.new("RGB", (w, h), (246, 246, 242))
    d = ImageDraw.Draw(im)
    gap = h / (n + 1)
    for k in range(n):
        yc = gap * (k + 1)
        d.polygon([(0, yc + 40), (w, yc - 60), (w, yc + 10), (0, yc + 110)], fill=ROT)
    d.rectangle((0, 0, w - 1, h - 1), outline=(40, 40, 40), width=6)
    im.save(os.path.join(A, f"bake_{n}.png"))


def gefahrzeichen():
    """Zeichen 151 (Bahnübergang mit Schranken): rot umrandetes Dreieck, schwarzer Zaun."""
    s = 600
    im = Image.new("RGBA", (s, s), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    top, bl, br = (s / 2, 20), (20, s - 60), (s - 20, s - 60)
    d.polygon([top, bl, br], fill=ROT)
    k = 62
    d.polygon([(s / 2, 20 + k * 1.6), (20 + k * 1.4, s - 60 - k * 0.7), (s - 20 - k * 1.4, s - 60 - k * 0.7)],
              fill=(250, 250, 248))
    # Zaun: zwei Querlatten, fünf Pfähle
    y0, y1 = s - 200, s - 150
    for x in range(200, 420, 48):
        d.rectangle((x, y0 - 40, x + 18, s - 128), fill=(15, 15, 15))
    d.rectangle((182, y0 - 18, 418, y0 + 2), fill=(15, 15, 15))
    d.rectangle((182, y1 - 10, 418, y1 + 10), fill=(15, 15, 15))
    im.save(os.path.join(A, "schild_bue.png"))


def ortsschild():
    w, h = 1000, 460
    im = Image.new("RGB", (w, h), (252, 204, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((14, 14, w - 14, h - 14), 30, outline=(15, 15, 15), width=18)
    f = font(172)
    t = "Kreuzbach"
    d.text(((w - d.textlength(t, font=f)) / 2, 60), t, font=f, fill=(15, 15, 15))
    f2 = font(62)
    t2 = "Gemeinde Talheim"
    d.text(((w - d.textlength(t2, font=f2)) / 2, 318), t2, font=f2, fill=(15, 15, 15))
    im.save(os.path.join(A, "ortsschild.png"))


def zugziel():
    w, h = 1200, 150
    im = Image.new("RGB", (w, h), (10, 10, 12))
    d = ImageDraw.Draw(im)
    f = font(104)
    d.text((40, 10), "RB 7", font=f, fill=(255, 150, 20))
    d.text((360, 10), "Kreuzbach", font=f, fill=(255, 150, 20))
    im.save(os.path.join(A, "zugziel.png"))


def uhr(zeit):
    """Display in der Mittelkonsole (Radio + Uhr)."""
    w, h = 520, 200
    im = Image.new("RGB", (w, h), (8, 12, 16))
    d = ImageDraw.Draw(im)
    f = font(112)
    d.text((22, 24), zeit, font=f, fill=(120, 225, 255))
    f2 = font(38)
    d.text((398, 44), "FM", font=f2, fill=(120, 225, 255))
    d.text((392, 100), "98,4", font=f2, fill=(120, 225, 255))
    im.save(os.path.join(A, f"uhr_{zeit.replace(':', '')}.png"))


def laster_heck():
    w, h = 900, 300
    im = Image.new("RGB", (w, h), (236, 178, 22))
    d = ImageDraw.Draw(im)
    f = font(120)
    t = "KIES HAAG"
    d.text(((w - d.textlength(t, font=f)) / 2, 24), t, font=f, fill=(25, 25, 25))
    f2 = font(54)
    t2 = "Kreuzbach · Talheim"
    d.text(((w - d.textlength(t2, font=f2)) / 2, 190), t2, font=f2, fill=(25, 25, 25))
    im.save(os.path.join(A, "laster_heck.png"))


def warnschild_blitz():
    s = 400
    im = Image.new("RGBA", (s, s), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.polygon([(s / 2, 10), (10, s - 40), (s - 10, s - 40)], fill=(15, 15, 15))
    d.polygon([(s / 2, 46), (44, s - 60), (s - 44, s - 60)], fill=(252, 204, 0))
    d.polygon([(214, 120), (160, 240), (204, 240), (180, 320), (250, 200), (206, 200), (236, 120)], fill=(15, 15, 15))
    im.save(os.path.join(A, "warn_blitz.png"))


def tempo70():
    s = 500
    im = Image.new("RGBA", (s, s), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.ellipse((6, 6, s - 6, s - 6), fill=ROT)
    d.ellipse((66, 66, s - 66, s - 66), fill=(250, 250, 248))
    f = font(210)
    t = "70"
    d.text(((s - d.textlength(t, font=f)) / 2, 112), t, font=f, fill=(15, 15, 15))
    im.save(os.path.join(A, "tempo70.png"))


if __name__ == "__main__":
    for n in (1, 2, 3):
        bake(n)
    gefahrzeichen()
    ortsschild()
    zugziel()
    for z in sorted(set(UHR.values())):
        uhr(z)
    laster_heck()
    warnschild_blitz()
    tempo70()
    print("Texturen Bahnübergang fertig")
