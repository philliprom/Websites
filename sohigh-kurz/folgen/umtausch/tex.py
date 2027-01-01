"""Bilder für „Oma umgetauscht“: Schilder, Gutschein, Kassenzettel, Preisschilder, Puppenkartons, Strickmuster mit Rentier.
Start: FOLGE=umtausch python3 folgen/umtausch/tex.py   (schreibt folgen/umtausch/assets/)"""
import math
import os
import random

from PIL import Image, ImageDraw, ImageFont

EP = os.path.dirname(os.path.abspath(__file__))
A = os.path.join(EP, "assets")
FO = os.path.join(EP, "..", "..", "assets", "fonts")
NUN, MARK, OSW = (os.path.join(FO, f) for f in ("Nunito-Black.ttf", "PermanentMarker.woff", "Oswald-Bold.woff"))
DUNKEL, WEISS, GELB, ROT, BLAU, PETROL = "#1d1a24", "#fbfaf4", "#ffd21f", "#d8232e", "#22315a", "#17868c"


def F(p, s):
    return ImageFont.truetype(p, s)


def mitte(d, x, y, t, p, s, fill, maxb=None, **kw):
    while maxb and d.textlength(t, font=F(p, s)) > maxb:
        s -= 4
    d.text((x, y), t, font=F(p, s), fill=fill, anchor="mm", **kw)


def pfeilkreis(d, x, y, r, col, w):
    """Zwei gebogene Pfeile im Kreis (Umtausch-Zeichen)."""
    for a0 in (200, 20):
        d.arc([x - r, y - r, x + r, y + r], a0, a0 + 130, fill=col, width=w)
        a = math.radians(a0 + 134)
        ex, ey = x + (r - w / 2) * math.cos(a), y + (r - w / 2) * math.sin(a)
        t = a + math.pi / 2
        s = w * 1.25
        d.polygon([(ex + s * 1.25 * math.cos(t), ey + s * 1.25 * math.sin(t)), (ex + s * math.cos(a), ey + s * math.sin(a)),
                   (ex - s * math.cos(a), ey - s * math.sin(a))], fill=col)


def neu(b, h, farbe):
    im = Image.new("RGB", (b, h), farbe)
    return im, ImageDraw.Draw(im)


def speichern(im, name):
    im.save(os.path.join(A, name))


def schilder():
    im, d = neu(1800, 430, BLAU)
    d.rectangle([14, 14, 1785, 415], outline=GELB, width=12)
    pfeilkreis(d, 215, 215, 125, GELB, 40)
    pfeilkreis(d, 1585, 215, 125, GELB, 40)
    mitte(d, 900, 212, "UMTAUSCH", NUN, 250, WEISS, 1080)
    speichern(im, "schild_umtausch.png")
    im, d = neu(1900, 330, ROT)
    d.rectangle([12, 12, 1887, 317], outline=WEISS, width=10)
    mitte(d, 950, 160, "ZURÜCKGEGEBEN", NUN, 230, WEISS, 1780)
    speichern(im, "schild_zurueck.png")
    # Regeln neben der Kasse, daneben ein handgeschriebener Zettel
    im, d = neu(760, 1060, WEISS)
    d.rectangle([0, 0, 760, 250], fill=PETROL)
    mitte(d, 380, 125, "UMTAUSCH", NUN, 150, WEISS, 680)
    mitte(d, 380, 370, "NUR MIT", NUN, 130, DUNKEL)
    mitte(d, 380, 530, "KASSEN-", NUN, 160, ROT)
    mitte(d, 380, 690, "ZETTEL!", NUN, 160, ROT)
    d.line([80, 820, 680, 820], fill="#c9ccd3", width=8)
    mitte(d, 380, 930, "Ausnahmen: keine", NUN, 74, "#5a5f6e")
    speichern(im, "plakat_regeln.png")
    im, d = neu(900, 640, "#fff3a0")
    for k, t in enumerate(("EX-FREUNDE", "NEHMEN WIR", "NICHT MEHR!")):
        mitte(d, 450, 130 + 190 * k, t, MARK, 140, ROT if k != 1 else DUNKEL, 840)
    speichern(im, "zettel_ex.png")
    # Hängende Banner
    im, d = neu(520, 1180, ROT)
    for k, c in enumerate("SALE"):
        mitte(d, 260, 170 + 205 * k, c, NUN, 250, WEISS)
    d.rectangle([0, 930, 520, 1180], fill=GELB)
    mitte(d, 260, 1055, "%", NUN, 230, ROT)
    speichern(im, "banner_sale.png")
    im, d = neu(520, 1180, GELB)
    mitte(d, 260, 250, "NACH", NUN, 150, DUNKEL)
    mitte(d, 260, 420, "DEN", NUN, 150, DUNKEL)
    mitte(d, 260, 600, "FESTEN", NUN, 130, DUNKEL, 480)
    d.ellipse([60, 740, 460, 1140], fill=ROT)
    mitte(d, 260, 940, "-50%", NUN, 160, WEISS, 350)
    speichern(im, "banner_fest.png")
    im, d = neu(620, 300, "#16171c")
    d.rectangle([8, 8, 611, 291], outline="#3a3f4a", width=10)
    mitte(d, 310, 60, "NUMMER", NUN, 62, "#c9ccd3")
    mitte(d, 310, 185, "733", OSW, 190, "#ff4438")
    speichern(im, "nummer.png")
    im, d = neu(800, 300, "#2f8f4e")
    mitte(d, 400, 148, "AUSGANG", NUN, 170, WEISS, 720)
    speichern(im, "ausgang.png")
    im, d = neu(700, 420, "#ffe14a")
    mitte(d, 350, 205, "MONTAG", MARK, 190, DUNKEL, 640)
    speichern(im, "zettel_montag.png")


def papiere():
    im, d = neu(1200, 720, "#fff7df")
    d.rectangle([20, 20, 1179, 699], outline=ROT, width=16)
    d.rectangle([20, 20, 1179, 205], fill=ROT)
    mitte(d, 600, 112, "GUTSCHEIN", NUN, 170, WEISS, 1080)
    mitte(d, 600, 410, "40 €", NUN, 360, DUNKEL)
    mitte(d, 600, 630, "für: 1 × Oma", MARK, 92, PETROL)
    speichern(im, "gutschein.png")
    im, d = neu(620, 1040, "#fdfcf6")
    mitte(d, 310, 90, "KASSENZETTEL", OSW, 92, DUNKEL, 560)
    d.line([40, 160, 580, 160], fill=DUNKEL, width=6)
    for k, (a, b) in enumerate((("1 Pullover", "40,00"), ("  kratzig", ""), ("1 Oma", "gratis"))):
        d.text((46, 215 + 120 * k), a, font=F(NUN, 66), fill=DUNKEL)
        d.text((578, 215 + 120 * k), b, font=F(NUN, 66), fill=ROT if b == "gratis" else DUNKEL, anchor="ra")
    d.line([40, 610, 580, 610], fill=DUNKEL, width=6)
    d.text((46, 646), "SUMME", font=F(NUN, 72), fill=DUNKEL)
    d.text((578, 646), "40,00", font=F(NUN, 72), fill=DUNKEL, anchor="ra")
    rnd, x = random.Random(4), 60
    while x < 560:
        b = rnd.choice((5, 9, 14))
        d.rectangle([x, 800, x + b, 960], fill=DUNKEL)
        x += b + rnd.choice((6, 9, 13))
    speichern(im, "kassenzettel.png")
    # Preisschild von Oma
    im, d = neu(900, 1000, WEISS)
    d.rectangle([14, 14, 885, 985], outline=ROT, width=18)
    d.rectangle([14, 14, 885, 300], fill=ROT)
    mitte(d, 450, 160, "-30 %", NUN, 250, GELB, 800)
    mitte(d, 450, 430, "40 €", NUN, 200, "#7d8290")
    d.line([210, 470, 690, 385], fill=ROT, width=26)
    mitte(d, 450, 740, "28 €", NUN, 400, DUNKEL, 800)
    speichern(im, "preis_oma.png")


KARTONS = {"oma": ("OMA", "redet die ganze Zeit!", "#e0457f", "#ffd6e5"), "ex": ("EX", "schreibt nur nachts", "#3557b8", "#cfdcff"),
           "onkel": ("ONKEL", "1 Witz, 1.000-mal", "#2f8f4e", "#d3f2dc")}


def kartons():
    for k, (titel, spruch, farbe, hell) in KARTONS.items():
        im, d = neu(1000, 400, farbe)
        rnd = random.Random(k)
        for _ in range(46):
            x, y, r = rnd.randrange(1000), rnd.randrange(400), rnd.choice((7, 11, 16))
            d.ellipse([x - r, y - r, x + r, y + r], fill=hell)
        mitte(d, 500, 200, titel, NUN, 330, WEISS, 900, stroke_width=22, stroke_fill=DUNKEL)
        speichern(im, f"karton_{k}_kopf.png")
        im, d = neu(1000, 230, GELB)
        mitte(d, 500, 115, spruch, NUN, 120, DUNKEL, 930)
        speichern(im, f"karton_{k}_fuss.png")
        im, d = neu(600, 1200, hell)          # Innenseite: Tapete mit Rauten
        for i in range(-2, 8):
            for j in range(-1, 14):
                x, y = i * 100 + (50 if j % 2 else 0), j * 100
                d.polygon([(x, y - 34), (x + 34, y), (x, y + 34), (x - 34, y)], fill=farbe)
        speichern(im, f"karton_{k}_wand.png")
    for nm, t, u in (("ex", "0 €", "GESCHENKT"), ("onkel", "-70", "PROZENT"), ("oma", "-30", "PROZENT")):
        im, d = neu(600, 600, ROT)
        d.ellipse([26, 26, 574, 574], outline=GELB, width=18)
        mitte(d, 300, 245, t, NUN, 250, WEISS, 440)
        mitte(d, 300, 425, u, NUN, 110, GELB, 420)
        speichern(im, f"sticker_{nm}.png")


def strick(klein, name, z=18):
    """Aus einem kleinen Bild (1 Punkt = 1 Masche) ein gestricktes machen: jede Masche ein V mit Schatten."""
    b, h = klein.size
    im = Image.new("RGB", (b * z, h * z), "#000000")
    d = ImageDraw.Draw(im)
    px = klein.load()
    for j in range(h):
        for i in range(b):
            r, g, bl = px[i, j]
            dunkel = (int(r * 0.66), int(g * 0.66), int(bl * 0.66))
            hell = (min(255, int(r * 1.10 + 8)), min(255, int(g * 1.10 + 8)), min(255, int(bl * 1.10 + 8)))
            x, y = i * z, j * z
            d.rectangle([x, y, x + z, y + z], fill=dunkel)
            m = x + z / 2
            for s, c in ((-1, (r, g, bl)), (1, hell)):
                d.polygon([(m + s * z * 0.46, y - z * 0.30), (m + s * z * 0.46, y + z * 0.34), (m + s * z * 0.05, y + z * 0.98),
                           (m + s * z * 0.05, y + z * 0.36)], fill=c)
    im.save(os.path.join(A, name))


R, W, GR, BR, CR = (207, 32, 46), (250, 246, 236), (22, 110, 68), (128, 74, 38), (236, 204, 148)


def flocke(d, x, y, r, c=W):
    d.line([x - r, y, x + r, y], fill=c)
    d.line([x, y - r, x, y + r], fill=c)
    q = max(1, r - 1)
    d.line([x - q, y - q, x + q, y + q], fill=c)
    d.line([x - q, y + q, x + q, y - q], fill=c)


def zackenband(d, y, b, c1, c2):
    for x in range(b):
        k = x % 6
        h = (0, 1, 2, 3, 2, 1)[k]
        d.point((x, y + h), fill=c1)
        d.point((x, y + h + 1), fill=c1)
        d.point((x, y + 6 + (3 - h)), fill=c2)


def rentier():
    """Vorderseite des Pullovers: 56 × 80 Maschen, in der Mitte das Rentier mit roter Nase auf hellem Feld."""
    im = Image.new("RGB", (56, 80), R)
    d = ImageDraw.Draw(im)
    for y in (4, 70):
        zackenband(d, y, 56, W, GR)
    d.ellipse([10, 17, 45, 62], fill=W)
    # Geweih
    for s in (-1, 1):
        m = 28
        pts = [(m + s * 4, 33), (m + s * 7, 27), (m + s * 11, 22)]
        d.line(pts, fill=BR, width=2)
        d.line([(m + s * 7, 27), (m + s * 4, 21)], fill=BR, width=2)
        d.line([(m + s * 9, 25), (m + s * 14, 26)], fill=BR, width=2)
        d.polygon([(m + s * 7, 35), (m + s * 14, 33), (m + s * 9, 39)], fill=BR)          # Ohren
    d.ellipse([19, 30, 37, 50], fill=BR)
    d.ellipse([21, 41, 35, 57], fill=CR)
    for s in (-1, 1):                                                                       # schielende Augen
        x = 28 + s * 4
        d.ellipse([x - 3, 35, x + 2, 41], fill=W)
        d.rectangle([x - (0 if s < 0 else 2), 38, x - (0 if s < 0 else 2) + 1, 39], fill=(20, 18, 24))
    d.ellipse([24, 44, 32, 51], fill=(255, 30, 40))
    d.line([(25, 54), (28, 55), (31, 54)], fill=(90, 40, 30))
    for x, y, r in ((5, 30, 3), (51, 26, 3), (4, 50, 2), (52, 48, 3), (8, 64, 2), (48, 65, 2), (14, 14, 2), (42, 14, 2)):
        flocke(d, x, y, r)
    strick(im, "pulli_vorn.png", 16)


def aermel():
    im = Image.new("RGB", (36, 40), R)
    d = ImageDraw.Draw(im)
    zackenband(d, 3, 36, W, GR)
    zackenband(d, 23, 36, W, GR)
    for x in (4, 16, 28):
        flocke(d, x + 2, 17, 3)
        flocke(d, (x + 8) % 36, 36, 2)
    strick(im, "pulli_aermel.png", 16)
    im = Image.new("RGB", (36, 24), (236, 166, 44))                 # zweites Muster für die Pulloverstapel
    d = ImageDraw.Draw(im)
    zackenband(d, 7, 36, W, BLAU)
    strick(im, "pulli_gelb.png", 12)


if __name__ == "__main__":
    os.makedirs(A, exist_ok=True)
    schilder(), papiere(), kartons(), rentier(), aermel()
    print(sorted(os.listdir(A)))
