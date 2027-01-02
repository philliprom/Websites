"""Texturen „Chef gefeuert“: Skyline im Winter, Bildschirme, Whiteboard, Schilder, Stempel. Selbst gezeichnet.

  python3 -I folgen/chef/tex.py      -> folgen/chef/assets/*.png
"""
import math
import os
import random

from PIL import Image, ImageDraw, ImageFilter, ImageFont

HIER = os.path.dirname(os.path.abspath(__file__))
A = os.path.join(HIER, "assets")
FO = os.path.join(HIER, "..", "..", "assets", "fonts")


def F(s, datei="Nunito-Black.ttf"):
    return ImageFont.truetype(os.path.join(FO, datei), s)


def M(s):
    return F(s, "PermanentMarker.woff")


GROESSE = {"whiteboard": 620, "teamgeist": 420, "montag": 420, "uhr": 340, "banner": 900, "schirm_0": 520, "schirm_1": 520, "schirm_2": 520, "schirm_4": 520}


def speichern(im, name):
    """Was nur von Weitem zu sehen ist, klein speichern: sonst flimmern feine Linien (Workbench hat keine Mipmaps)."""
    if name in GROESSE:
        im = im.resize((GROESSE[name], round(im.height * GROESSE[name] / im.width)), Image.LANCZOS)
    im.save(os.path.join(A, name + ".png"))


def skyline():
    """Blick aus dem 9. Stock: Wintermorgen, bunte Häuser mit Schneedächern (keine echte Stadt), Wolken."""
    b, h = 2200, 1100
    im = Image.new("RGB", (b, h))
    d = ImageDraw.Draw(im)
    for y in range(h):
        u = y / h
        d.line((0, y, b, y), fill=tuple(int(p + (q - p) * u) for p, q in zip((104, 176, 232), (255, 226, 190))))
    rnd = random.Random(5)
    for x, y, r in ((260, 190, 70), (980, 120, 90), (1620, 230, 76), (2050, 110, 60)):
        for k in range(5):
            d.ellipse((x + (k - 2) * r * 0.8 - r * 0.7, y - r * (0.9 - 0.2 * abs(k - 2)), x + (k - 2) * r * 0.8 + r * 0.7, y + r * 0.45), fill=(255, 255, 255))
    for lage, (farben, oben, breit) in enumerate(((((150, 184, 210), (164, 196, 218)), 430, (120, 220)), (((112, 142, 182), (206, 142, 122), (136, 164, 190)), 560, (150, 250)),
                                                  (((74, 92, 140), (178, 88, 78), (222, 168, 92), (92, 124, 150)), 720, (190, 300)))):
        x = -rnd.randint(0, 80)
        while x < b:
            w, ho = rnd.randint(*breit), oben + rnd.randint(-120, 110)
            f = rnd.choice(farben)
            d.rectangle((x, ho, x + w, h), fill=f)
            d.rounded_rectangle((x - 8, ho - 18, x + w + 8, ho + 14), 14, fill=(248, 251, 255))
            if lage and rnd.random() < 0.5:
                d.rectangle((x + w * 0.6, ho - 62, x + w * 0.6 + 26, ho - 14), fill=tuple(int(v * 0.8) for v in f))
            g, ab = (22, 46) if lage == 0 else (30, 58)
            for yy in range(ho + 44, h, ab + 14):
                for xx in range(x + 22, x + w - g, ab):
                    an = rnd.random()
                    d.rectangle((xx, yy, xx + g, yy + g + 8), fill=(255, 226, 138) if an < 0.35 else tuple(int(v * 0.72) for v in f))
            x += w + rnd.randint(-6, 26)
    speichern(im, "skyline")


def schirm(name, malen, b=960, h=560):
    im = Image.new("RGB", (b, h), (30, 34, 46))
    d = ImageDraw.Draw(im)
    malen(im, d, b, h)
    speichern(im, name)


def schirme():
    def tabelle(im, d, b, h):
        d.rectangle((0, 0, b, h), fill=(246, 250, 246))
        d.rectangle((0, 0, b, 70), fill=(44, 138, 92))
        rnd = random.Random(1)
        for r in range(9):
            for s in range(6):
                x, y = s * 160, 70 + r * 56
                d.rectangle((x, y, x + 160, y + 56), outline=(196, 212, 200), width=3)
                if s == 0 or rnd.random() < 0.7:
                    d.rounded_rectangle((x + 16, y + 18, x + 16 + rnd.randint(50, 126), y + 38), 8, fill=(232, 84, 74) if rnd.random() < 0.3 else (126, 142, 150))

    def karten(im, d, b, h):                              # Kartenspiel statt Arbeit
        d.rectangle((0, 0, b, h), fill=(34, 130, 82))
        for s in range(7):
            for r in range(s % 4 + 2):
                x, y = 40 + s * 128, 60 + r * 62
                d.rounded_rectangle((x, y, x + 108, y + 150), 12, fill=(252, 252, 252), outline=(60, 70, 70), width=4)
                rot = (s + r) % 2
                d.text((x + 14, y + 4), "KDB987"[(s + r) % 6], font=F(46), fill=(214, 48, 48) if rot else (30, 30, 36))

    def katze(im, d, b, h):                               # Katzenvideo
        d.rectangle((0, 0, b, h), fill=(255, 196, 112))
        d.rectangle((0, h - 60, b, h), fill=(26, 26, 32))
        d.rectangle((30, h - 34, b - 200, h - 24), fill=(110, 110, 120))
        d.rectangle((30, h - 34, 340, h - 24), fill=(232, 60, 50))
        cx, cy, f = 480, 290, (92, 92, 104)
        d.ellipse((cx - 170, cy - 130, cx + 170, cy + 170), fill=f)
        for s in (-1, 1):
            d.polygon([(cx + s * 160, cy - 30), (cx + s * 150, cy - 220), (cx + s * 40, cy - 110)], fill=f)
            d.ellipse((cx + s * 74 - 44, cy - 46, cx + s * 74 + 44, cy + 42), fill=(250, 250, 180))
            d.ellipse((cx + s * 74 - 20, cy - 34, cx + s * 74 + 20, cy + 32), fill=(20, 20, 24))
        d.ellipse((cx - 40, cy + 56, cx + 40, cy + 130), fill=(178, 60, 70))
        d.polygon([(cx - 20, cy + 34), (cx + 20, cy + 34), (cx, cy + 54)], fill=(240, 150, 160))

    def kurve(im, d, b, h):
        d.rectangle((0, 0, b, h), fill=(250, 250, 252))
        for k, w in enumerate((420, 330, 240, 130)):
            d.rounded_rectangle((90 + k * 130, h - 60 - w, 180 + k * 130, h - 60), 12, fill=((62, 132, 220), (80, 180, 130), (244, 176, 62), (232, 84, 74))[k])
        d.line((640, 100, 760, 220, 800, 190, 900, 420), fill=(232, 60, 50), width=18, joint="curve")
        d.polygon([(930, 470), (868, 428), (924, 396)], fill=(232, 60, 50))
        d.line((60, h - 56, b - 40, h - 56), fill=(70, 76, 90), width=8)

    def urlaub(im, d, b, h):
        d.rectangle((0, 0, b, h), fill=(124, 208, 244))
        d.rectangle((0, 360, b, h), fill=(40, 150, 206))
        d.ellipse((-120, 410, 720, 760), fill=(250, 220, 150))
        d.ellipse((740, 50, 880, 190), fill=(255, 222, 90))
        d.line((300, 470, 340, 220), fill=(142, 92, 52), width=30)
        for a in (-160, -130, -95, -50, -20):
            x, y = 340 + 190 * math.cos(math.radians(a)), 220 + 130 * math.sin(math.radians(a)) + 70
            d.line((340, 220, x, y), fill=(46, 156, 84), width=32)
        d.text((620, 290), "Urlaub!", font=F(110), fill=(255, 255, 255), anchor="mm", stroke_width=8, stroke_fill=(20, 80, 120))
    for n, f in (("schirm_0", tabelle), ("schirm_1", karten), ("schirm_2", katze), ("schirm_3", kurve), ("schirm_4", urlaub)):
        schirm(n, f)


def tafeln():
    im = Image.new("RGB", (1500, 940), (252, 252, 250))
    d = ImageDraw.Draw(im)
    d.text((750, 110), "ZIELE 2027", font=M(150), fill=(28, 70, 160), anchor="mm")
    d.line((330, 200, 1180, 190), fill=(28, 70, 160), width=12)
    for k, (t, f) in enumerate((("1. Mehr arbeiten", (30, 30, 36)), ("2. Noch mehr arbeiten", (30, 30, 36)), ("3. Pünktlich sein!!!", (210, 44, 44)))):
        d.text((110, 330 + 190 * k), t, font=M(118), fill=f, anchor="lm")
    speichern(im, "whiteboard")

    im = Image.new("RGB", (2100, 300), (255, 214, 74))
    d = ImageDraw.Draw(im)
    d.rectangle((14, 14, 2086, 286), outline=(214, 60, 52), width=14)
    d.text((1050, 146), "FROHES NEUES, TEAM!", font=F(168), fill=(190, 40, 44), anchor="mm")
    speichern(im, "banner")

    im = Image.new("RGB", (700, 440), (28, 92, 170))          # WC-Schild, von überall zu sehen
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((12, 12, 688, 428), 40, outline=(255, 255, 255), width=14)
    d.text((452, 218), "WC", font=F(240), fill=(255, 255, 255), anchor="mm")
    cx = 150
    d.ellipse((cx - 38, 62, cx + 38, 138), fill=(255, 255, 255))
    d.rounded_rectangle((cx - 52, 150, cx + 52, 274), 26, fill=(255, 255, 255))
    for s in (-1, 1):
        d.rounded_rectangle((cx + s * 26 - 20, 240, cx + s * 26 + 20, 372), 18, fill=(255, 255, 255))
        d.rounded_rectangle((cx + s * 68 - 14, 160, cx + s * 68 + 14, 262), 14, fill=(255, 255, 255))
    speichern(im, "wc")

    im = Image.new("RGB", (640, 260), (38, 32, 28))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((12, 12, 628, 248), 24, outline=(240, 194, 82), width=12)
    d.text((320, 128), "CHEF", font=F(170), fill=(250, 208, 96), anchor="mm")
    speichern(im, "chef")

    im = Image.new("RGB", (700, 940), (70, 52, 120))           # Teamgeist
    d = ImageDraw.Draw(im)
    d.ellipse((190, 210, 510, 560), fill=(250, 250, 255))
    d.rectangle((190, 380, 510, 690), fill=(250, 250, 255))
    for k in range(4):
        d.ellipse((190 + 80 * k, 650, 270 + 80 * k, 740), fill=(250, 250, 255))
    for s in (-1, 1):
        d.ellipse((350 + s * 66 - 26, 360, 350 + s * 66 + 26, 430), fill=(30, 24, 50))
    d.ellipse((322, 464, 378, 530), fill=(30, 24, 50))
    d.text((350, 120), "TEAMGEIST", font=F(112), fill=(255, 214, 74), anchor="mm")
    d.text((350, 842), "Er ist immer da.", font=F(76), fill=(255, 255, 255), anchor="mm")
    speichern(im, "teamgeist")

    im = Image.new("RGB", (700, 940), (244, 120, 84))
    d = ImageDraw.Draw(im)
    d.text((350, 190), "MONTAG", font=F(138), fill=(255, 255, 255), anchor="mm")
    d.text((350, 440), "nur noch", font=F(96), fill=(90, 26, 20), anchor="mm")
    d.text((350, 640), "51", font=F(300), fill=(255, 222, 92), anchor="mm")
    d.text((350, 842), "mal dieses Jahr", font=F(80), fill=(90, 26, 20), anchor="mm")
    speichern(im, "montag")

    im = Image.new("RGB", (560, 560), (250, 250, 248))         # Uhr: 11:20
    d = ImageDraw.Draw(im)
    d.ellipse((6, 6, 554, 554), fill=(40, 44, 56))
    d.ellipse((34, 34, 526, 526), fill=(252, 252, 250))
    for k in range(12):
        a = math.radians(30 * k - 90)
        d.line((280 + 190 * math.cos(a), 280 + 190 * math.sin(a), 280 + 226 * math.cos(a), 280 + 226 * math.sin(a)), fill=(40, 44, 56), width=20 if k % 3 == 0 else 10)
    for grad, l, w in ((340, 120, 26), (120, 190, 18)):
        a = math.radians(grad - 90)
        d.line((280, 280, 280 + l * math.cos(a), 280 + l * math.sin(a)), fill=(214, 48, 48) if w == 18 else (40, 44, 56), width=w)
    d.ellipse((256, 256, 304, 304), fill=(40, 44, 56))
    speichern(im, "uhr")

    im = Image.new("RGB", (520, 300), (255, 255, 255))
    d = ImageDraw.Draw(im)
    d.rectangle((8, 8, 512, 292), outline=(214, 48, 48), width=14)
    d.text((260, 146), "DEFEKT", font=F(118), fill=(214, 48, 48), anchor="mm")
    speichern(im, "defekt")


def stempel():
    """Abdruck GEFEUERT: rot, leicht fleckig, Hintergrund durchsichtig."""
    b, h = 1100, 330
    im = Image.new("RGBA", (b, h), (206, 30, 34, 0))
    m = Image.new("L", (b, h), 0)
    d = ImageDraw.Draw(m)
    d.rounded_rectangle((8, 8, b - 8, h - 8), 40, outline=255, width=22)
    d.text((b / 2, h / 2 - 4), "GEFEUERT", font=F(190), fill=255, anchor="mm", stroke_width=7)
    rnd = random.Random(3)
    for _ in range(260):
        x, y, r = rnd.randint(0, b), rnd.randint(0, h), rnd.choice((2, 2, 3, 4))
        d.ellipse((x - r, y - r, x + r, y + r), fill=0)
    im.putalpha(m)
    speichern(im, "gefeuert")
    sp = Image.new("RGB", (b, h), (150, 24, 32))              # Stempelfläche: erhabene Buchstaben, spiegelverkehrt
    sp.paste((255, 92, 84), (0, 0), m)
    speichern(sp.transpose(Image.FLIP_LEFT_RIGHT).resize((720, 258), Image.LANCZOS), "gefeuert_spiegel")


def dinge():
    im = Image.new("RGB", (700, 700), (226, 176, 116))         # Pizzakarton (Deckel)
    d = ImageDraw.Draw(im)
    d.rectangle((16, 16, 684, 684), outline=(190, 130, 76), width=12)
    d.ellipse((130, 190, 570, 630), fill=(214, 138, 62))
    d.ellipse((160, 220, 540, 600), fill=(250, 204, 92))
    for x, y in ((260, 320), (420, 300), (350, 430), (240, 480), (460, 460), (350, 540)):
        d.ellipse((x - 42, y - 42, x + 42, y + 42), fill=(206, 54, 44))
    d.text((350, 110), "PIZZA", font=F(150), fill=(206, 44, 40), anchor="mm")
    speichern(im, "pizza")

    im = Image.new("RGB", (760, 380), (118, 196, 126))         # Spielgeld, kein echter Schein
    d = ImageDraw.Draw(im)
    d.rectangle((18, 18, 742, 362), outline=(40, 120, 66), width=12)
    d.ellipse((270, 80, 490, 300), fill=(214, 240, 206), outline=(40, 120, 66), width=10)
    d.text((380, 190), "€", font=F(190), fill=(40, 120, 66), anchor="mm")
    for x, y in ((110, 84), (650, 296)):
        d.text((x, y), "100", font=F(84), fill=(30, 96, 54), anchor="mm")
    speichern(im, "geld")


if __name__ == "__main__":
    skyline()
    schirme()
    tafeln()
    stempel()
    dinge()
    print("fertig", len(os.listdir(A)), "Bilder")
