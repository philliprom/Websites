"""Texturen für SO HIGH · Staffel 2, Folge 4 „Der Aufzug“ (PIL):

  plakette_2019.png    runde Prüfplakette am Tastenfeld: „NÄCHSTE PRÜFUNG 2019“ (dein „Code“; längst abgelaufen)
  zettel_wartung.png   Zettel der Hausverwaltung: „ACHTUNG! Aufzug wird am 18.12. gewartet. Bitte die TREPPE
                       benutzen!“, mit Edding dazugeschrieben: „HEUTE!!!“ (fairer Hinweis, hängt drinnen und draußen)
  tableau.png          Tastenfeld: Anzeige „3“, Lautsprecher, Tasten 0–9, Tür auf/zu (die Notruftaste ist ein eigenes Teil)
  schild_630kg.png     Schild „8 Personen · 630 kg“
  notausstieg.png      Aufkleber an der Deckenluke „NOTAUSSTIEG“
  handy_keinnetz.png   Handy des Mannes: „Kein Netz“
  handy_sterne.png     dein Handy: Bewertung „Escape Room ‚Aufzug‘“ mit fünf Sternen
  boden_noppen.png     Noppen-Gummiboden der Kabine
  stahl.png            gebürsteter Edelstahl (Wände, Türen)
  etage_4.png          Stockwerksschild im Hausflur: „4“

  python3 tex_s2f4.py
"""
import math
import os
import random

from PIL import Image, ImageDraw, ImageFilter, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
A = os.path.join(HERE, "assets")
F = os.path.join(A, "fonts")
DUNKEL = (34, 38, 46)
ROT = (214, 52, 60)
CREME = (250, 247, 238)
GELB = (255, 214, 0)
GOLD = (255, 196, 40)


def font(size, name="Nunito-Black.ttf"):
    return ImageFont.truetype(os.path.join(F, name), size)


def mitte(d, y, text, size, W, fill, x0=0, rand=20, name="Nunito-Black.ttf", stroke=0, stroke_fill=None):
    while size > 8:
        f = font(size, name)
        bb = d.textbbox((0, 0), text, font=f, stroke_width=stroke)
        if bb[2] - bb[0] <= W - 2 * rand:
            break
        size -= 2
    bb = d.textbbox((0, 0), text, font=f, stroke_width=stroke)
    d.text((x0 + (W - (bb[2] - bb[0])) / 2 - bb[0], y - bb[1]), text, font=f, fill=fill, stroke_width=stroke,
           stroke_fill=stroke_fill)
    return y + bb[3] - bb[1]


def text_mitte_xy(d, cx, cy, text, f, fill, stroke=0, stroke_fill=None):
    bb = d.textbbox((0, 0), text, font=f, stroke_width=stroke)
    d.text((cx - (bb[2] - bb[0]) / 2 - bb[0], cy - (bb[3] - bb[1]) / 2 - bb[1]), text, font=f, fill=fill,
           stroke_width=stroke, stroke_fill=stroke_fill)


def stern(d, cx, cy, r, fill, umriss=None, w=0):
    pts = []
    for k in range(10):
        a = -math.pi / 2 + k * math.pi / 5
        rr = r if k % 2 == 0 else r * 0.45
        pts.append((cx + rr * math.cos(a), cy + rr * math.sin(a)))
    d.polygon(pts, fill=fill, outline=umriss, width=w)


def plakette():
    """Runde Prüfplakette: orange, Monatszahlen im Kreis, oben „NÄCHSTE PRÜFUNG“, Mitte groß „2019“."""
    W = 600
    im = Image.new("RGB", (W, W), (186, 192, 200))   # Ecken in Wandfarbe (keine Transparenz im Render)
    d = ImageDraw.Draw(im)
    c = W / 2
    d.ellipse((6, 6, W - 6, W - 6), fill=(246, 142, 36), outline=(40, 30, 20), width=8)
    d.ellipse((96, 96, W - 96, W - 96), fill=(252, 186, 92), outline=(40, 30, 20), width=5)
    f = font(46)
    for m in range(1, 13):   # Monate rundherum (12 oben)
        a = -math.pi / 2 + (m % 12) * math.pi / 6
        text_mitte_xy(d, c + 248 * math.cos(a) * 0.86, c + 248 * math.sin(a) * 0.86, str(m), f, (30, 24, 18))
    text_mitte_xy(d, c, c - 92, "NÄCHSTE", font(40), (30, 24, 18))
    text_mitte_xy(d, c, c - 48, "PRÜFUNG", font(40), (30, 24, 18))
    text_mitte_xy(d, c, c + 40, "2019", font(132), (20, 16, 12))
    text_mitte_xy(d, c, c + 128, "GEPRÜFT", font(34), (30, 24, 18))
    im.save(os.path.join(A, "plakette_2019.png"))


def zettel_wartung():
    """A4-Zettel der Hausverwaltung, schief angeklebt, mit Edding-Nachtrag."""
    W, H = 840, 1188
    im = Image.new("RGB", (W, H), (252, 251, 246))
    d = ImageDraw.Draw(im)
    d.rectangle((0, 0, W - 1, H - 1), outline=(214, 212, 204), width=4)
    y = mitte(d, 70, "ACHTUNG!", 170, W, ROT, rand=60)
    d.rectangle((70, y + 34, W - 70, y + 44), fill=ROT)
    y = mitte(d, y + 90, "Der Aufzug wird am", 68, W, DUNKEL, rand=60)
    y = mitte(d, y + 24, "18.12. gewartet.", 96, W, DUNKEL, rand=60)
    y = mitte(d, y + 50, "Bitte die TREPPE", 74, W, DUNKEL, rand=60)
    y = mitte(d, y + 24, "benutzen!", 74, W, DUNKEL, rand=60)
    y = mitte(d, y + 60, "Ihre Hausverwaltung", 44, W, (110, 112, 120), rand=60)
    # Nachtrag mit Edding: „HEUTE!!!“ schräg, unterstrichen
    lay = Image.new("RGBA", (W, 300), (0, 0, 0, 0))
    ld = ImageDraw.Draw(lay)
    mitte(ld, 40, "HEUTE!!!", 150, W, (24, 40, 160), rand=120, name="PermanentMarker.woff")
    ld.line((180, 230, 660, 214), fill=(24, 40, 160), width=12)
    lay = lay.rotate(6, resample=Image.BICUBIC)
    im.paste(lay, (0, H - 320), lay)
    im.save(os.path.join(A, "zettel_wartung.png"))


def tableau():
    """Tastenfeld 0,26 × 0,80 m (520 × 1600 px): Anzeige, Lautsprecher, Tasten 0–9, Tür auf/zu. Notruftaste (gelb,
    unten) ist ein eigenes 3D-Teil, hier nur der Ring."""
    W, H = 520, 1600
    im = Image.new("RGB", (W, H), (196, 201, 208))
    d = ImageDraw.Draw(im)
    rnd = random.Random(4)
    for x in range(0, W, 2):   # gebürstet
        g = 196 + rnd.randint(-7, 7)
        d.line((x, 0, x, H), fill=(g, g + 4, g + 10))
    d.rectangle((0, 0, W - 1, H - 1), outline=(120, 126, 134), width=6)
    # Anzeige oben: schwarzes Fenster mit roter „3“ und Pfeil
    d.rounded_rectangle((90, 60, W - 90, 260), radius=18, fill=(14, 14, 18), outline=(80, 84, 92), width=6)
    text_mitte_xy(d, W / 2 + 30, 160, "3", font(150), (255, 70, 50))
    d.polygon(((150, 190), (190, 120), (230, 190)), fill=(255, 70, 50))
    # Lautsprecher: Lochraster
    for r in range(5):
        for k in range(9):
            x, y = 130 + k * 32, 320 + r * 30
            d.ellipse((x - 7, y - 7, x + 7, y + 7), fill=(60, 64, 72))
    # Tasten 0–9 in zwei Spalten (von unten nach oben), Taste = Ring + Zahl
    f = font(64)
    for n in range(10):
        col = n % 2
        row = n // 2
        cx = 160 + col * 200
        cy = 1250 - row * 150
        d.ellipse((cx - 58, cy - 58, cx + 58, cy + 58), fill=(150, 156, 164), outline=(90, 94, 102), width=5)
        d.ellipse((cx - 46, cy - 46, cx + 46, cy + 46), fill=(214, 218, 224))
        text_mitte_xy(d, cx, cy, str(n), f, (36, 38, 44))
    # Tür auf / Tür zu
    for k, (cx, sym) in enumerate(((160, "<|>"), (360, ">|<"))):
        cy = 1410
        d.ellipse((cx - 50, cy - 50, cx + 50, cy + 50), fill=(150, 156, 164), outline=(90, 94, 102), width=5)
        d.ellipse((cx - 40, cy - 40, cx + 40, cy + 40), fill=(214, 218, 224))
        text_mitte_xy(d, cx, cy, sym, font(34), (36, 38, 44))
    # Ring für die Notruftaste (3D-Teil sitzt darauf, Mitte bei y 1530)
    d.ellipse((W / 2 - 64, 1530 - 64, W / 2 + 64, 1530 + 64), fill=(60, 60, 64))
    im.save(os.path.join(A, "tableau.png"))


def schild_630kg():
    W, H = 600, 200
    im = Image.new("RGB", (W, H), (36, 40, 48))
    d = ImageDraw.Draw(im)
    d.rectangle((6, 6, W - 7, H - 7), outline=(200, 204, 210), width=5)
    mitte(d, 34, "8 Personen", 64, W, (240, 242, 246))
    mitte(d, 112, "630 kg", 58, W, (240, 242, 246))
    im.save(os.path.join(A, "schild_630kg.png"))


def notausstieg():
    W, H = 600, 160
    im = Image.new("RGB", (W, H), (230, 50, 44))
    d = ImageDraw.Draw(im)
    d.rectangle((6, 6, W - 7, H - 7), outline=(255, 255, 255), width=6)
    mitte(d, 40, "NOTAUSSTIEG", 84, W, (255, 255, 255))
    im.save(os.path.join(A, "notausstieg.png"))


def _handy_rahmen(W=540, H=1140, bg=(18, 20, 26)):
    im = Image.new("RGB", (W, H), bg)
    d = ImageDraw.Draw(im)
    d.text((40, 26), "14:32", font=font(40), fill=(240, 240, 244))
    return im, d


def handy_keinnetz():
    W, H = 540, 1140
    im, d = _handy_rahmen(W, H)
    # Statusleiste: Balken leer + X
    for k in range(4):
        x = W - 190 + k * 22
        d.rectangle((x, 62 - 10 - k * 9, x + 14, 62), outline=(150, 150, 156), width=3)
    d.line((W - 92, 28, W - 56, 64), fill=ROT, width=7)
    d.line((W - 92, 64, W - 56, 28), fill=ROT, width=7)
    # große Anzeige: Balken mit X, „KEIN NETZ“
    cx, cy = W / 2, 430
    for k in range(4):
        x = cx - 150 + k * 80
        h = 60 + k * 60
        d.rounded_rectangle((x, cy + 100 - h, x + 56, cy + 100), radius=10, outline=(110, 112, 120), width=8)
    d.line((cx - 170, cy - 140, cx + 170, cy + 130), fill=ROT, width=26)
    d.line((cx - 170, cy + 130, cx + 170, cy - 140), fill=ROT, width=26)
    mitte(d, 640, "KEIN NETZ", 110, W, (255, 255, 255), rand=30)
    mitte(d, 800, "Notruf nicht möglich", 46, W, (170, 172, 180), rand=30)
    im.save(os.path.join(A, "handy_keinnetz.png"))


def handy_sterne():
    W, H = 540, 1140
    im, d = _handy_rahmen(W, H, bg=(250, 250, 252))
    d.text((40, 26), "14:32", font=font(40), fill=(30, 30, 36))
    d.rectangle((0, 96, W, 250), fill=(106, 69, 194))
    mitte(d, 120, "BEWERTUNG", 72, W, (255, 255, 255), rand=30)
    mitte(d, 300, "Escape Room", 66, W, DUNKEL, rand=30)
    mitte(d, 384, "„Aufzug“", 84, W, DUNKEL, rand=30)
    for k in range(5):   # fünf goldene Sterne
        stern(d, 62 + k * 104, 560, 50, GOLD, (180, 120, 0), 4)
    mitte(d, 660, "Mega Rätsel!", 56, W, DUNKEL, rand=40)
    mitte(d, 736, "Snacks inklusive.", 50, W, (90, 92, 100), rand=40)
    mitte(d, 806, "Gerne wieder!", 50, W, (90, 92, 100), rand=40)
    d.rounded_rectangle((70, 930, W - 70, 1040), radius=50, fill=(106, 69, 194))
    mitte(d, 958, "SENDEN", 58, W, (255, 255, 255), rand=90)
    im.save(os.path.join(A, "handy_sterne.png"))


def boden_noppen():
    W, H = 1020, 864
    im = Image.new("RGB", (W, H), (58, 61, 68))
    d = ImageDraw.Draw(im)
    for r in range(0, H + 30, 30):
        for k in range(0, W + 30, 30):
            x = k + (15 if (r // 30) % 2 else 0)
            d.ellipse((x - 8, r - 8, x + 8, r + 8), fill=(74, 78, 86))
            d.arc((x - 8, r - 8, x + 8, r + 8), 200, 340, fill=(92, 96, 104), width=2)
    im.save(os.path.join(A, "boden_noppen.png"))


def stahl():
    W, H = 512, 1024
    rnd = random.Random(9)
    im = Image.new("RGB", (W, H), (184, 190, 198))
    d = ImageDraw.Draw(im)
    for x in range(W):
        g = 184 + rnd.randint(-9, 9)
        d.line((x, 0, x, H), fill=(g, g + 5, g + 11))
    im = im.filter(ImageFilter.GaussianBlur(0.6))
    d = ImageDraw.Draw(im)
    for k in range(5):   # weiche Lichtstreifen
        x = rnd.randint(0, W)
        d.rectangle((x, 0, x + rnd.randint(20, 60), H), fill=(206, 212, 220))
    im = im.filter(ImageFilter.GaussianBlur(3))
    im.save(os.path.join(A, "stahl.png"))


def glocke():
    """Notruftaste: gelber Grund, schwarze Glocke."""
    W = 200
    im = Image.new("RGB", (W, W), (255, 210, 26))
    d = ImageDraw.Draw(im)
    d.chord((50, 40, 150, 150), 180, 360, fill=(20, 20, 24))
    d.rectangle((50, 94, 150, 130), fill=(20, 20, 24))
    d.rounded_rectangle((36, 124, 164, 142), radius=8, fill=(20, 20, 24))
    d.ellipse((86, 140, 114, 168), fill=(20, 20, 24))
    d.ellipse((90, 26, 110, 46), fill=(20, 20, 24))
    im.save(os.path.join(A, "glocke.png"))


def tasten_licht():
    """Leuchtende Tasten 2, 0, 1, 9: orangener Grund, dunkle Zahl."""
    for n in (2, 0, 1, 9):
        W = 200
        im = Image.new("RGB", (W, W), (255, 179, 26))
        d = ImageDraw.Draw(im)
        text_mitte_xy(d, W / 2, W / 2, str(n), font(150), (60, 30, 0))
        im.save(os.path.join(A, f"taste_{n}.png"))


def etage_4():
    W, H = 300, 300
    im = Image.new("RGB", (W, H), (36, 40, 48))
    d = ImageDraw.Draw(im)
    d.rectangle((6, 6, W - 7, H - 7), outline=(220, 224, 230), width=6)
    text_mitte_xy(d, W / 2, H / 2 - 10, "4", font(200), (255, 255, 255))
    text_mitte_xy(d, W / 2, H - 46, "OG", font(40), (200, 204, 210))
    im.save(os.path.join(A, "etage_4.png"))


if __name__ == "__main__":
    plakette()
    zettel_wartung()
    tableau()
    schild_630kg()
    notausstieg()
    handy_keinnetz()
    handy_sterne()
    boden_noppen()
    stahl()
    etage_4()
    glocke()
    tasten_licht()
    print("Texturen fertig")
