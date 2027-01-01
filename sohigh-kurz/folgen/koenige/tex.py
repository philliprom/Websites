"""Texturen „Drei Könige ausgeraubt“: Spendenkasse, Spielgeld, Handybilder, Kreideschrift, Fußmatte. Selbst gezeichnet, keine echten Marken, kein echter Schein.

  python3 -I folgen/koenige/tex.py      -> folgen/koenige/assets/*.png
"""
import os
import random

from PIL import Image, ImageDraw, ImageFilter, ImageFont

HIER = os.path.dirname(os.path.abspath(__file__))
A = os.path.join(HIER, "assets")
FO = os.path.join(HIER, "..", "..", "assets", "fonts")
ROT, DUNKEL, WEISS, GELB, GRUEN = (214, 48, 50), (38, 40, 52), (252, 251, 246), (255, 211, 77), (74, 190, 110)


def F(s, datei="Nunito-Black.ttf"):
    return ImageFont.truetype(os.path.join(FO, datei), s)


def M(s):
    return F(s, "PermanentMarker.woff")


def sp(im, name):
    im.save(os.path.join(A, name + ".png"))


def mitte(d, xy, t, f, farbe):
    d.text(xy, t, font=f, fill=farbe, anchor="mm")


def herz(d, x, y, s, f):
    d.ellipse((x - 0.5 * s, y - 0.42 * s, x + 0.02 * s, y + 0.10 * s), fill=f)
    d.ellipse((x - 0.02 * s, y - 0.42 * s, x + 0.5 * s, y + 0.10 * s), fill=f)
    d.polygon([(x - 0.46 * s, y - 0.02 * s), (x + 0.46 * s, y - 0.02 * s), (x, y + 0.5 * s)], fill=f)
    d.ellipse((x - 0.1 * s, y - 0.2 * s, x + 0.1 * s, y + 0.05 * s), fill=f)


def kasse():
    im = Image.new("RGB", (640, 480), WEISS)
    d = ImageDraw.Draw(im)
    d.rectangle((8, 8, 631, 471), outline=ROT, width=16)
    mitte(d, (320, 122), "FÜR ARME", F(104), DUNKEL)
    mitte(d, (320, 244), "KINDER", F(132), ROT)
    herz(d, 320, 386, 118, ROT)
    sp(im, "kasse")


def schein():
    """Spielgeld: 20 mit Krone."""
    im = Image.new("RGB", (760, 380), (112, 168, 226))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((20, 20, 740, 360), 22, outline=(44, 92, 158), width=12)
    mitte(d, (262, 190), "20", F(300), WEISS)
    d.polygon([(500, 262), (488, 130), (546, 190), (588, 104), (630, 190), (688, 130), (676, 262)], fill=GELB, outline=(44, 92, 158))
    d.rectangle((500, 262, 676, 292), fill=GELB)
    sp(im, "schein20")


def handy(zeilen, name, rand=DUNKEL):
    im = Image.new("RGB", (560, 1150), (16, 17, 22))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((26, 26, 533, 1123), 46, fill=WEISS)
    d.rounded_rectangle((200, 44, 360, 70), 13, fill=(16, 17, 22))
    zeilen(d)
    sp(im, name)


def konto(d):
    d.rounded_rectangle((26, 90, 533, 200), 0, fill=(36, 84, 168))
    mitte(d, (280, 146), "MEIN KONTO", F(68), WEISS)
    mitte(d, (280, 272), "Kontostand", F(54), (110, 114, 128))
    mitte(d, (280, 386), "−843 €", F(138), ROT)
    for k, (a, b) in enumerate((("Chips", "−212 €"), ("Pizza", "−386 €"), ("Chips", "−98 €"), ("Snacks", "−152 €"), ("Oma", "+5 €"))):
        y = 540 + 104 * k
        d.line((56, y - 50, 504, y - 50), fill=(206, 210, 220), width=4)
        d.text((56, y), a, font=F(58), fill=DUNKEL, anchor="lm")
        d.text((504, y), b, font=F(58), fill=GRUEN if "+" in b else ROT, anchor="rm")


def wlan(d, gut):
    f = GRUEN if gut else (36, 84, 168)
    d.rounded_rectangle((26, 90, 533, 200), 0, fill=f)
    mitte(d, (280, 146), "WLAN", F(84), WEISS)
    for k, r in enumerate((210, 142, 74)):                  # Funkwellen
        d.arc((280 - r, 440 - r, 280 + r, 440 + r), 222, 318, fill=f, width=34)
    d.ellipse((254, 416, 306, 468), fill=f)
    mitte(d, (280, 560), "Passwort:", F(56), (110, 114, 128))
    d.rounded_rectangle((52, 604, 507, 716), 22, outline=DUNKEL, width=7)
    mitte(d, (280, 660), "20*C+M+B*27", F(58), DUNKEL)
    if gut:
        d.ellipse((190, 764, 370, 944), fill=GRUEN)
        d.line([(232, 856), (268, 894), (332, 814)], fill=WEISS, width=26, joint="curve")
        mitte(d, (280, 1022), "VERBUNDEN!", F(66), GRUEN)
    else:
        d.rounded_rectangle((90, 800, 470, 920), 34, fill=f)
        mitte(d, (280, 860), "verbinden …", F(58), WEISS)


def kreide():
    """Kreideschrift in drei Stücken (durchsichtiger Grund), dazu leicht körnig."""
    rnd = random.Random(5)
    for name, text, b in (("segen_0", "20*", 420), ("segen_1", "C+M+B", 700), ("segen_2", "*27", 420)):
        m = Image.new("L", (b, 300), 0)
        d = ImageDraw.Draw(m)
        f = M(214)
        while d.textbbox((0, 0), text, font=f)[2] > b - 16:
            f = M(f.size - 4)
        d.text((b / 2, 146), text, font=f, fill=255, anchor="mm")
        px = m.load()
        for _ in range(int(b * 300 * 0.05)):
            x, y = rnd.randrange(b), rnd.randrange(300)
            if px[x, y]:
                px[x, y] = 90
        m = m.filter(ImageFilter.GaussianBlur(0.8))
        im = Image.new("RGBA", (b, 300), (250, 250, 246, 0))
        im.putalpha(m)
        sp(im, name)


def matte():
    im = Image.new("RGB", (620, 340), (122, 62, 48))
    d = ImageDraw.Draw(im)
    d.rectangle((18, 18, 601, 321), outline=(232, 206, 160), width=10)
    mitte(d, (310, 116), "BITTE LEISE!", F(84), (246, 226, 186))
    mitte(d, (310, 230), "(bin eh wach)", F(66), (246, 226, 186))
    sp(im, "matte")


def himmel():
    """Abendhimmel in vier Farben mit weichen Wolken und ein paar Sternen (wird rundum gespiegelt gekachelt)."""
    B, H_ = 1400, 1100
    im = Image.new("RGB", (B, H_))
    px = ImageDraw.Draw(im)
    stufen = ((0.0, (58, 48, 128)), (0.36, (116, 84, 176)), (0.60, (214, 120, 172)), (0.76, (255, 168, 128)), (0.88, (255, 214, 150)), (1.0, (255, 226, 176)))
    for y in range(H_):
        u = y / (H_ - 1)
        for (a, fa), (b, fb) in zip(stufen, stufen[1:]):
            if a <= u <= b:
                k = (u - a) / (b - a)
                px.line((0, y, B, y), fill=tuple(round(p + (q - p) * k) for p, q in zip(fa, fb)))
                break
    rnd = random.Random(4)
    d = ImageDraw.Draw(im)
    for _ in range(46):                                      # Sterne nur oben
        x, y, r = rnd.uniform(10, B - 10), rnd.uniform(10, 430), rnd.uniform(1.6, 3.6)
        d.ellipse((x - r, y - r, x + r, y + r), fill=(255, 246, 214))
    for cx, cy, g, f in ((250, 640, 1.0, (236, 148, 184)), (760, 560, 1.25, (196, 120, 186)), (1160, 690, 0.95, (255, 184, 160)), (520, 770, 0.8, (255, 200, 168)), (1010, 450, 0.7, (148, 102, 184))):
        for k in range(7):
            x = cx + (k - 3) * 52 * g
            r = (58 - 11 * abs(k - 3)) * g * rnd.uniform(0.85, 1.1)
            d.ellipse((x - 1.5 * r, cy - r * 0.62, x + 1.5 * r, cy + r * 0.62), fill=f)
        d.rounded_rectangle((cx - 210 * g, cy + 4 * g, cx + 210 * g, cy + 32 * g), 14 * g, fill=f)
    sp(im.filter(ImageFilter.GaussianBlur(1.2)), "himmel_abend")


if __name__ == "__main__":
    os.makedirs(A, exist_ok=True)
    kasse()
    schein()
    handy(konto, "kontostand")
    handy(lambda d: wlan(d, False), "wlan_sucht")
    handy(lambda d: wlan(d, True), "wlan_da")
    kreide()
    matte()
    himmel()
    print("fertig", len(os.listdir(A)), "Bilder")
