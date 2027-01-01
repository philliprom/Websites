"""Texturen „Familie aus den Flammen gerettet“: Kaminvideo im Fernseher (Hintergrund, Titelleiste, Zeitleiste). Selbst gezeichnet.

  python3 -I folgen/kamin/tex.py      -> folgen/kamin/assets/*.png        (Himmel, Teppich, Bilder: aus folgen/schneemann)
"""
import math
import os
import random

from PIL import Image, ImageDraw, ImageFilter, ImageFont

HIER = os.path.dirname(os.path.abspath(__file__))
A = os.path.join(HIER, "assets")
NUN = os.path.join(HIER, "..", "..", "assets", "fonts", "Nunito-Black.ttf")


def F(s):
    return ImageFont.truetype(NUN, s)


def kamin():
    """Backsteinkamin, dunkle Feuerstelle mit Glut; die Flammen stehen als bewegliche Formen davor."""
    b, h = 1680, 944
    im = Image.new("RGB", (b, h), (92, 40, 30))
    d = ImageDraw.Draw(im)
    rnd = random.Random(2)
    zh, zb = 74, 168
    for r in range(h // zh + 1):
        for k in range(-1, b // zb + 2):
            x = k * zb + (zb // 2 if r % 2 else 0)
            f = rnd.choice(((168, 74, 50), (182, 86, 58), (150, 62, 44), (194, 98, 66)))
            d.rounded_rectangle((x + 5, r * zh + 5, x + zb - 5, r * zh + zh - 5), 8, fill=f)
    # Feuerstelle (Bogen)
    cx, w0, oben = b // 2, 560, 190
    d.rounded_rectangle((cx - w0 - 34, oben - 34, cx + w0 + 34, h + 60), 190, fill=(222, 196, 158))
    d.rounded_rectangle((cx - w0, oben, cx + w0, h + 60), 160, fill=(34, 12, 12))
    g = Image.new("RGB", (b, h), (0, 0, 0))
    e = ImageDraw.Draw(g)
    for k in range(40):
        u = k / 40
        e.ellipse((cx - 560 * (1 - u), h - 40 - 560 * (1 - u), cx + 560 * (1 - u), h - 40 + 560 * (1 - u)), fill=(int(40 + 200 * u), int(8 + 74 * u), int(4 + 8 * u)))
    maske = Image.new("L", (b, h), 0)
    ImageDraw.Draw(maske).rounded_rectangle((cx - w0, oben, cx + w0, h + 60), 160, fill=255)
    im.paste(g.filter(ImageFilter.GaussianBlur(30)), (0, 0), maske)
    im.save(os.path.join(A, "tv_kamin.png"))


def leisten():
    """Oben der Videotitel, unten die Zeitleiste: Jeder erkennt sofort ein Kaminvideo."""
    b, h = 1680, 150
    im = Image.new("RGB", (b, h), (18, 18, 24))
    d = ImageDraw.Draw(im)
    d.polygon([(52, 38), (52, 112), (112, 75)], fill=(255, 255, 255))
    d.text((146, 75), "KAMINFEUER · 10 STUNDEN", font=F(92), fill=(255, 255, 255), anchor="lm")
    x = 1480
    d.rounded_rectangle((x, 34, x + 150, 116), 16, fill=(232, 60, 50))
    d.text((x + 75, 76), "4K", font=F(70), fill=(255, 255, 255), anchor="mm")
    im.save(os.path.join(A, "tv_titel.png"))
    h = 110
    im = Image.new("RGB", (b, h), (18, 18, 24))
    d = ImageDraw.Draw(im)
    d.text((44, 57), "3:12:08", font=F(58), fill=(255, 255, 255), anchor="lm")
    d.text((b - 44, 57), "10:00:00", font=F(58), fill=(190, 190, 200), anchor="rm")
    d.rounded_rectangle((300, 46, 1350, 66), 10, fill=(96, 96, 108))
    d.rounded_rectangle((300, 46, 300 + 336, 66), 10, fill=(255, 70, 56))
    d.ellipse((300 + 336 - 24, 32, 300 + 336 + 24, 80), fill=(255, 70, 56))
    im.save(os.path.join(A, "tv_zeit.png"))


def aus():
    im = Image.new("RGB", (1680, 944), (20, 21, 27))
    d = ImageDraw.Draw(im)
    d.polygon([(0, 0), (620, 0), (180, 944), (0, 944)], fill=(30, 32, 41))
    d.polygon([(760, 0), (940, 0), (500, 944), (320, 944)], fill=(30, 32, 41))
    im.save(os.path.join(A, "tv_aus.png"))


def feuerwehr():
    """Rückenaufschrift und Türschild, neutral (kein Wappen)."""
    im = Image.new("RGB", (900, 190), (242, 233, 78))
    d = ImageDraw.Draw(im)
    d.text((450, 98), "FEUERWEHR", font=F(140), fill=(24, 30, 48), anchor="mm")
    im.save(os.path.join(A, "feuerwehr.png"))
    im = Image.new("RGB", (1400, 260), (214, 38, 36))
    d = ImageDraw.Draw(im)
    d.text((700, 132), "FEUERWEHR", font=F(220), fill=(255, 255, 255), anchor="mm")
    im.save(os.path.join(A, "auto_schrift.png"))


if __name__ == "__main__":
    kamin(); leisten(); aus(); feuerwehr()
    print("ok")
