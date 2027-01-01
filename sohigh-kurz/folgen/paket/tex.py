"""Texturen „Selbst verschickt“: Aufkleber, Fahrkartenautomat, Plakate, Türschilder. Selbst gezeichnet, keine echten Marken.

  python3 -I folgen/paket/tex.py      -> folgen/paket/assets/*.png
"""
import os
import random

from PIL import Image, ImageDraw, ImageFont

HIER = os.path.dirname(os.path.abspath(__file__))
A = os.path.join(HIER, "assets")
FO = os.path.join(HIER, "..", "..", "assets", "fonts")
ROT, DUNKEL, WEISS, GELB = (222, 52, 46), (38, 40, 52), (252, 251, 246), (255, 211, 77)


def F(s, datei="Nunito-Black.ttf"):
    return ImageFont.truetype(os.path.join(FO, datei), s)


def M(s):
    return F(s, "PermanentMarker.woff")


def sp(im, name):
    im.save(os.path.join(A, name + ".png"))


def glas(d, x, y, s, f):
    """Glas-Symbol (zerbrechlich) mit Sprung."""
    d.polygon([(x - 0.30 * s, y - 0.5 * s), (x + 0.30 * s, y - 0.5 * s), (x + 0.20 * s, y + 0.05 * s), (x - 0.20 * s, y + 0.05 * s)], fill=f)
    d.rectangle((x - 0.035 * s, y, x + 0.035 * s, y + 0.38 * s), fill=f)
    d.rounded_rectangle((x - 0.24 * s, y + 0.36 * s, x + 0.24 * s, y + 0.46 * s), 0.04 * s, fill=f)
    d.line([(x + 0.05 * s, y - 0.5 * s), (x - 0.05 * s, y - 0.32 * s), (x + 0.07 * s, y - 0.20 * s), (x, y - 0.04 * s)], fill=WEISS, width=max(3, int(0.05 * s)))


def strichcode(d, x, y, b, h, seed=3):
    rnd = random.Random(seed)
    u = x
    while u < x + b - 6:
        w = rnd.choice((3, 3, 5, 8))
        d.rectangle((u, y, u + w, y + h), fill=DUNKEL)
        u += w + rnd.choice((4, 5, 8))


def aufkleber():
    im = Image.new("RGB", (900, 420), ROT)
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((22, 22, 878, 398), 26, fill=WEISS)
    glas(d, 130, 214, 250, ROT)
    d.text((548, 150), "VORSICHT!", font=F(104), fill=ROT, anchor="mm")
    d.text((548, 278), "ZERBRECHLICH", font=F(75), fill=ROT, anchor="mm")
    sp(im, "zerbrechlich")

    im = Image.new("RGB", (640, 460), WEISS)
    d = ImageDraw.Draw(im)
    d.rectangle((6, 6, 634, 454), outline=DUNKEL, width=6)
    d.text((34, 24), "VON:", font=F(40), fill=DUNKEL)
    d.text((160, 12), "MIR", font=M(66), fill=(40, 80, 190))
    d.line((30, 108, 610, 108), fill=DUNKEL, width=5)
    d.text((34, 126), "AN:", font=F(50), fill=DUNKEL)
    d.text((160, 112), "OMA", font=M(150), fill=(40, 80, 190))
    strichcode(d, 40, 320, 560, 104)
    sp(im, "adresse")

    im = Image.new("RGB", (480, 160), (18, 20, 28))             # Anzeige am Scanner
    d = ImageDraw.Draw(im)
    d.text((240, 78), "INHALT: ?", font=F(92), fill=(110, 255, 150), anchor="mm")
    sp(im, "scanner_schild")

    im = Image.new("RGB", (360, 260), WEISS)                    # kleine Etiketten der anderen Pakete
    d = ImageDraw.Draw(im)
    strichcode(d, 24, 130, 310, 100, 8)
    for k in range(3):
        d.rectangle((24, 24 + 32 * k, 220 - 40 * k, 40 + 32 * k), fill=(110, 114, 128))
    sp(im, "etikett")


def automat():
    im = Image.new("RGB", (620, 760), (22, 62, 132))
    d = ImageDraw.Draw(im)
    d.rectangle((0, 0, 620, 110), fill=(12, 40, 92))
    d.text((310, 56), "FAHRKARTEN", font=F(70), fill=WEISS, anchor="mm")
    d.text((310, 190), "NACH: OMA", font=F(84), fill=GELB, anchor="mm")
    d.rounded_rectangle((34, 262, 586, 474), 26, fill=WEISS)
    d.text((310, 366), "140,00 €", font=F(120), fill=ROT, anchor="mm")
    for k, (t, p) in enumerate((("Sitzplatz", "+ 9,90 €"), ("Heizung", "+ 7,50 €"), ("Ankunft", "+ 120 Min."))):
        y = 536 + 74 * k
        d.text((50, y), t, font=F(50), fill=(176, 206, 255), anchor="lm")
        d.text((572, y), p, font=F(50), fill=(176, 206, 255), anchor="rm")
    sp(im, "automat")

    im = Image.new("RGB", (900, 360), (16, 20, 34))
    d = ImageDraw.Draw(im)
    for k, (z, t, f) in enumerate((("12:04", "fällt aus", ROT), ("13:04", "+ 95 Min.", GELB), ("14:04", "fällt auch aus", ROT))):
        y = 62 + 118 * k
        d.text((34, y), z, font=F(74), fill=WEISS, anchor="lm")
        d.text((260, y), "OMA", font=F(74), fill=WEISS, anchor="lm")
        d.text((872, y), t, font=F(56), fill=f, anchor="rm")
    sp(im, "anzeige")


def paketschild():
    im = Image.new("RGB", (760, 980), (255, 138, 42))
    d = ImageDraw.Draw(im)
    d.text((380, 104), "PAKET", font=F(190), fill=WEISS, anchor="mm")
    d.polygon([(190, 330), (380, 250), (570, 330), (380, 410)], fill=(226, 178, 118))
    d.polygon([(190, 330), (380, 410), (380, 610), (190, 530)], fill=(200, 146, 88))
    d.polygon([(570, 330), (380, 410), (380, 610), (570, 530)], fill=(176, 122, 68))
    d.polygon([(268, 297), (306, 281), (496, 361), (458, 377)], fill=(246, 222, 170))
    d.rounded_rectangle((60, 660, 700, 872), 34, fill=WEISS)
    d.text((380, 764), "6,99 €", font=F(178), fill=ROT, anchor="mm")
    d.text((380, 926), "EGAL WOHIN!", font=F(66), fill=WEISS, anchor="mm")
    sp(im, "paket_preis")

    im = Image.new("RGB", (1100, 240), (58, 46, 110))
    d = ImageDraw.Draw(im)
    d.text((550, 122), "PAKETE", font=F(190), fill=(255, 138, 42), anchor="mm")
    sp(im, "pakete_schild")


def halle():
    im = Image.new("RGB", (1500, 320), (255, 138, 42))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((18, 18, 1482, 302), 30, outline=WEISS, width=10)
    d.text((750, 162), "WIR TRAGEN JEDES PAKET AUF HÄNDEN", font=F(64), fill=WEISS, anchor="mm")
    sp(im, "halle_motto")
    im = Image.new("RGB", (620, 420), WEISS)
    d = ImageDraw.Draw(im)
    d.rectangle((8, 8, 612, 412), outline=ROT, width=16)
    d.multiline_text((310, 214), "NICHT\nWERFEN!", font=F(112), fill=ROT, anchor="mm", align="center", spacing=8)
    sp(im, "nicht_werfen")
    im = Image.new("RGB", (512, 128), (250, 200, 50))           # Warnstreifen
    d = ImageDraw.Draw(im)
    for k in range(-2, 9):
        d.polygon([(64 * k, 128), (64 * k + 32, 128), (64 * k + 96, 0), (64 * k + 64, 0)], fill=DUNKEL)
    sp(im, "warnstreifen")


def haus():
    for n, t, f in (("schild_oma", "OMA", (226, 86, 143)), ("schild_nachbar", "HAMSTER", (70, 110, 60))):
        im = Image.new("RGB", (420, 150), WEISS)
        d = ImageDraw.Draw(im)
        d.rounded_rectangle((8, 8, 412, 142), 22, outline=f, width=10)
        d.text((210, 76), t, font=F(86 if t == "OMA" else 70), fill=f, anchor="mm")
        sp(im, n)
    im = Image.new("RGB", (420, 420), (255, 240, 150))
    d = ImageDraw.Draw(im)
    d.multiline_text((210, 214), "BIN\nKUCHEN\nKAUFEN!\nOMA", font=M(84), fill=(40, 60, 150), anchor="mm", align="center", spacing=0)
    sp(im, "zettel_oma")
    im = Image.new("RGB", (700, 380), (150, 70, 90))
    d = ImageDraw.Draw(im)
    d.rectangle((16, 16, 684, 364), outline=(250, 226, 200), width=12)
    d.text((350, 190), "HALLO!", font=F(150), fill=(250, 226, 200), anchor="mm")
    sp(im, "matte_oma")
    im = Image.new("RGB", (700, 380), (84, 96, 80))
    d = ImageDraw.Draw(im)
    d.rectangle((16, 16, 684, 364), outline=(214, 222, 200), width=12)
    d.text((350, 190), "MEINS.", font=F(150), fill=(214, 222, 200), anchor="mm")
    sp(im, "matte_nachbar")


if __name__ == "__main__":
    os.makedirs(A, exist_ok=True)
    aufkleber()
    automat()
    paketschild()
    halle()
    haus()
    print("fertig", len(os.listdir(A)), "Bilder")
