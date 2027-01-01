"""Texturen „Mit dem Staubsauger Gassi“: Schilder im Park, Ladestation, Bilder im Flur. Selbst gezeichnet.

  python3 -I folgen/gassi/tex.py      -> folgen/gassi/assets/*.png
"""
import math
import os
import random

from PIL import Image, ImageDraw, ImageFont

HIER = os.path.dirname(os.path.abspath(__file__))
A = os.path.join(HIER, "assets")
FO = os.path.join(HIER, "..", "..", "assets", "fonts")


def F(s, datei="Nunito-Black.ttf"):
    return ImageFont.truetype(os.path.join(FO, datei), s)


def M(s):
    return F(s, "PermanentMarker.woff")


def speichern(im, name):
    im.save(os.path.join(A, name + ".png"))


def dackel(d, x, y, s, farbe):
    """Dackel als Piktogramm (Seitenansicht), s = Länge."""
    d.rounded_rectangle((x - 0.42 * s, y - 0.12 * s, x + 0.34 * s, y + 0.10 * s), 0.1 * s, fill=farbe)
    for dx in (-0.36, -0.24, 0.16, 0.28):
        d.rounded_rectangle((x + dx * s - 0.035 * s, y, x + dx * s + 0.035 * s, y + 0.24 * s), 0.03 * s, fill=farbe)
    d.ellipse((x + 0.24 * s, y - 0.32 * s, x + 0.50 * s, y - 0.06 * s), fill=farbe)
    d.rounded_rectangle((x + 0.36 * s, y - 0.22 * s, x + 0.66 * s, y - 0.09 * s), 0.06 * s, fill=farbe)
    d.line((x - 0.40 * s, y - 0.06 * s, x - 0.56 * s, y - 0.24 * s), fill=farbe, width=max(2, int(0.045 * s)))


def schilder():
    im = Image.new("RGB", (440, 560), (36, 118, 74))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((16, 16, 424, 544), 28, outline=(240, 246, 236), width=10)
    dackel(d, 212, 190, 260, (240, 246, 236))
    d.line((120, 96, 60, 40), fill=(240, 246, 236), width=8)
    d.multiline_text((220, 404), "HUNDE AN\nDIE LEINE!", font=F(66), fill=(255, 214, 77), anchor="mm", align="center", spacing=10)
    speichern(im, "leine_schild")

    im = Image.new("RGB", (360, 460), (250, 250, 244))
    d = ImageDraw.Draw(im)
    d.rectangle((0, 0, 360, 120), fill=(214, 54, 50))
    d.text((180, 62), "HUNDETÜTEN", font=F(50), fill=(255, 255, 255), anchor="mm")
    dackel(d, 170, 250, 200, (60, 50, 46))
    d.ellipse((60, 300, 100, 326), fill=(122, 84, 52))
    d.ellipse((66, 286, 94, 306), fill=(122, 84, 52))
    d.text((180, 400), "MACHT'S WEG!", font=F(44), fill=(60, 50, 46), anchor="mm")
    speichern(im, "tueten_schild")


def flur():
    im = Image.new("RGB", (420, 520), (255, 238, 204))          # gerahmtes Foto: der Dackel
    d = ImageDraw.Draw(im)
    d.rectangle((0, 330, 420, 520), fill=(126, 190, 120))
    dackel(d, 196, 320, 280, (138, 75, 37))
    d.text((210, 74), "WALDI", font=M(78), fill=(214, 54, 50), anchor="mm")
    speichern(im, "foto_hund")

    im = Image.new("RGB", (620, 420), (250, 246, 236))
    d = ImageDraw.Draw(im)
    d.rectangle((10, 10, 610, 410), outline=(60, 90, 140), width=12)
    d.multiline_text((310, 210), "TRAUTES HEIM,\nDACKEL SEIN.", font=F(64), fill=(60, 90, 140), anchor="mm", align="center", spacing=18)
    speichern(im, "spruch")

    im = Image.new("RGB", (700, 400), (126, 96, 70))            # Fußmatte
    d = ImageDraw.Draw(im)
    d.rectangle((16, 16, 684, 384), outline=(70, 50, 36), width=14)
    d.text((350, 200), "WUFF.", font=F(190), fill=(70, 50, 36), anchor="mm")
    speichern(im, "matte")

    im = Image.new("RGB", (300, 170), (22, 26, 34))             # Anzeige der Ladestation
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((26, 46, 120, 124), 12, outline=(110, 240, 140), width=8)
    d.rectangle((122, 70, 132, 100), fill=(110, 240, 140))
    d.rectangle((38, 58, 96, 112), fill=(110, 240, 140))
    d.text((214, 86), "80%", font=F(64), fill=(110, 240, 140), anchor="mm")
    speichern(im, "anzeige")

    im = Image.new("RGB", (512, 512), (96, 190, 170))           # Tapete: Pfoten
    d = ImageDraw.Draw(im)
    for j, (x, y) in enumerate(((128, 128), (384, 128), (0, 384), (256, 384), (512, 384))):
        f = (112, 204, 184)
        d.ellipse((x - 30, y - 18, x + 30, y + 30), fill=f)
        for dx, dy in ((-36, -24), (-13, -42), (13, -42), (36, -24)):
            d.ellipse((x + dx - 11, y + dy - 14, x + dx + 11, y + dy + 14), fill=f)
    speichern(im, "tapete")


if __name__ == "__main__":
    os.makedirs(A, exist_ok=True)
    schilder()
    flur()
    print("fertig", len(os.listdir(A)), "Bilder")
