"""Texturen „Einem Fremden das Leben gerettet“: Abendhimmel, Wolldecke, Teppich, Wandbilder. Alles selbst gezeichnet.

  python3 -I folgen/schneemann/tex.py      -> folgen/schneemann/assets/*.png
"""
import math
import os
import random

from PIL import Image, ImageDraw, ImageFilter, ImageFont

HIER = os.path.dirname(os.path.abspath(__file__))
A = os.path.join(HIER, "assets")
FONTS = os.path.join(HIER, "..", "..", "assets", "fonts")
NUN = os.path.join(FONTS, "Nunito-Black.ttf")


def F(p, s):
    return ImageFont.truetype(p, s)


def himmel():
    """Blaue Stunde: oben Nachtblau, unten Abendrot; Sterne und Mondsichel-Scheibe."""
    b, h = 1600, 900
    im = Image.new("RGB", (b, h))
    d = ImageDraw.Draw(im)
    st = [(0.0, (24, 30, 82)), (0.42, (70, 58, 132)), (0.68, (186, 92, 138)), (0.86, (246, 150, 104)), (1.0, (255, 198, 128))]
    for y in range(h):
        u = y / (h - 1)
        for (a, ca), (e, ce) in zip(st, st[1:]):
            if a <= u <= e:
                w = (u - a) / (e - a)
                d.line((0, y, b, y), fill=tuple(round(p + (q - p) * w) for p, q in zip(ca, ce)))
                break
    rnd = random.Random(8)
    for _ in range(90):
        x, y = rnd.randrange(b), int(h * 0.5 * rnd.random() ** 1.4)
        r = rnd.choice((1, 1, 2, 3))
        d.ellipse((x - r, y - r, x + r, y + r), fill=(255, 246, 220))
    d.ellipse((1120, 90, 1240, 210), fill=(255, 244, 206))
    d.ellipse((1148, 120, 1172, 144), fill=(240, 224, 180))
    d.ellipse((1190, 156, 1210, 176), fill=(240, 224, 180))
    im.save(os.path.join(A, "himmel.png"))


def decke():
    """Karierte Wolldecke, kachelbar."""
    n = 512
    im = Image.new("RGB", (n, n), (196, 42, 46))
    o = Image.new("RGBA", (n, n), (0, 0, 0, 0))
    d = ImageDraw.Draw(o)
    for a, b_, f in ((60, 150, (24, 62, 48, 150)), (316, 406, (24, 62, 48, 150)), (232, 246, (250, 214, 92, 210)), (488, 502, (250, 214, 92, 210)),
                     (196, 204, (250, 240, 226, 170)), (452, 460, (250, 240, 226, 170))):
        d.rectangle((a, 0, b_, n), fill=f)
        q = Image.new("RGBA", (n, n), (0, 0, 0, 0))
        ImageDraw.Draw(q).rectangle((0, a, n, b_), fill=f)
        o.alpha_composite(q)
    im.paste(o, (0, 0), o)
    d = ImageDraw.Draw(im)
    im.save(os.path.join(A, "decke.png"))


def teppich():
    """Heller Teppich mit buntem Rand (nasse Stellen fallen sofort auf)."""
    b, h = 1280, 900
    im = Image.new("RGB", (b, h), (242, 226, 196))
    d = ImageDraw.Draw(im)
    for k, f in enumerate(((198, 78, 60), (244, 190, 84), (46, 120, 124), (242, 226, 196))):
        d.rectangle((k * 26, k * 26, b - 1 - k * 26, h - 1 - k * 26), fill=f)
    for x in range(150, b - 120, 98):
        for y, s in ((138, 1), (h - 139, -1)):
            d.polygon([(x, y), (x + 34, y + s * 34), (x + 68, y)], fill=(198, 78, 60))
    for k in range(5):
        cx, cy = 260 + k * 190, h // 2
        d.polygon([(cx, cy - 120), (cx + 80, cy), (cx, cy + 120), (cx - 80, cy)], fill=(46, 120, 124))
        d.polygon([(cx, cy - 76), (cx + 50, cy), (cx, cy + 76), (cx - 50, cy)], fill=(244, 190, 84))
        d.polygon([(cx, cy - 36), (cx + 24, cy), (cx, cy + 36), (cx - 24, cy)], fill=(198, 78, 60))
    im.save(os.path.join(A, "teppich.png"))


def bilder():
    """Wandbilder: ein Schaf (zum Schlafen zählen), ein Mond, ein Spruch."""
    im = Image.new("RGB", (600, 460), (126, 186, 222))
    d = ImageDraw.Draw(im)
    d.rectangle((0, 300, 600, 460), fill=(110, 176, 92))
    for cx, cy, n in ((170, 270, "1"), (410, 290, "792")):
        for dx, dy in ((-60, 0), (-25, -34), (25, -34), (60, 0), (30, 30), (-30, 30), (0, 0)):
            d.ellipse((cx + dx - 46, cy + dy - 40, cx + dx + 46, cy + dy + 40), fill=(250, 248, 240), outline=(40, 34, 40), width=3)
        d.ellipse((cx - 50, cy - 44, cx + 50, cy + 44), fill=(250, 248, 240))
        d.ellipse((cx + 56, cy - 40, cx + 118, cy + 26), fill=(44, 38, 44))
        d.text((cx - 4, cy), n, font=F(NUN, 52), fill=(200, 48, 52), anchor="mm")
        for dx in (-34, 34):
            d.rectangle((cx + dx - 7, cy + 60, cx + dx + 7, cy + 104), fill=(44, 38, 44))
    im.save(os.path.join(A, "bild_schafe.png"))
    im = Image.new("RGB", (460, 600), (30, 36, 84))
    d = ImageDraw.Draw(im)
    rnd = random.Random(3)
    for _ in range(60):
        x, y = rnd.randrange(460), rnd.randrange(600)
        d.ellipse((x - 2, y - 2, x + 2, y + 2), fill=(255, 244, 206))
    d.ellipse((120, 130, 340, 350), fill=(255, 226, 140))
    d.ellipse((190, 110, 400, 320), fill=(30, 36, 84))
    d.text((230, 470), "GUTE NACHT", font=F(NUN, 58), fill=(255, 255, 255), anchor="mm")
    d.text((230, 530), "(irgendwann)", font=F(NUN, 36), fill=(255, 210, 90), anchor="mm")
    im.save(os.path.join(A, "bild_mond.png"))


def heizung_knopf():
    """Thermostat: Zahlen 1–5, Zeiger auf 5."""
    n = 300
    im = Image.new("RGB", (n, n), (246, 246, 242))
    d = ImageDraw.Draw(im)
    d.ellipse((8, 8, n - 8, n - 8), fill=(250, 250, 248), outline=(60, 60, 66), width=8)
    for k in range(1, 6):
        a = math.radians(200 - (k - 1) * 55)
        d.text((n / 2 + 98 * math.cos(a), n / 2 - 98 * math.sin(a)), str(k), font=F(NUN, 56 if k == 5 else 44), fill=(224, 40, 40) if k == 5 else (70, 70, 76), anchor="mm")
    im.save(os.path.join(A, "thermostat.png"))


def vermisst():
    """Suchzettel des Nachbarskinds: Wachsmalerei vom Schneemann."""
    b, h = 720, 900
    rnd = random.Random(11)
    im = Image.new("RGB", (b, h), (255, 251, 238))
    d = ImageDraw.Draw(im)
    HAND = os.path.join(FONTS, "PermanentMarker.woff")
    d.text((b // 2, 92), "VERMISST", font=F(HAND, 122), fill=(214, 34, 40), anchor="mm")
    d.line((60, 176, 656, 168), fill=(214, 34, 40), width=9)

    def kritzel(box, farbe, w, runden=3):
        x0, y0, x1, y1 = box
        for _ in range(runden):
            pts = []
            for k in range(37):
                a = 2 * math.pi * k / 36
                pts.append(((x0 + x1) / 2 + (x1 - x0) / 2 * math.cos(a) + rnd.uniform(-5, 5), (y0 + y1) / 2 + (y1 - y0) / 2 * math.sin(a) + rnd.uniform(-5, 5)))
            d.line(pts, fill=farbe, width=w, joint="curve")
    blau, schwarz = (70, 130, 214), (34, 32, 40)
    for bx in ((196, 560, 524, 812), (244, 400, 476, 590), (276, 268, 444, 424)):
        d.ellipse(bx, fill=(240, 248, 255))
        kritzel(bx, blau, 7)
    d.rectangle((292, 196, 428, 288), fill=schwarz)
    d.line((244, 290, 476, 284), fill=schwarz, width=16)
    for x in (328, 392):
        d.ellipse((x - 10, 322, x + 10, 344), fill=schwarz)
    d.polygon([(356, 352), (356, 376), (452, 372)], fill=(255, 138, 31))
    d.line([(262, 412), (360, 438), (460, 410)], fill=(214, 34, 40), width=24, joint="curve")
    d.line((420, 430, 436, 520), fill=(214, 34, 40), width=24)
    for y in (470, 520, 560):
        d.ellipse((350, y - 9, 370, y + 9), fill=schwarz)
    for g in (1, -1):
        x0 = 360 + g * 112
        d.line([(x0, 490), (x0 + g * 130, 420)], fill=(120, 76, 46), width=11)
        d.line([(x0 + g * 96, 438), (x0 + g * 130, 470)], fill=(120, 76, 46), width=9)
    for _ in range(26):
        x, y = rnd.randrange(30, b - 30), rnd.randrange(200, 820)
        if not 180 < x < 540:
            d.ellipse((x - 6, y - 6, x + 6, y + 6), outline=blau, width=4)
    d.text((b // 2, 856), "hört auf: NICHTS", font=F(HAND, 50), fill=(46, 90, 170), anchor="mm")
    im.save(os.path.join(A, "vermisst.png"))


if __name__ == "__main__":
    for f in (himmel, decke, teppich, bilder, heizung_knopf, vermisst):
        f()
