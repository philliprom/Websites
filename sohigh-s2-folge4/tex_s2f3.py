"""Texturen für SO HIGH · Staffel 2, Folge 3 „Das Casting“ (PIL):

  plakat_untoten.png     Filmplakat im Warteraum: „DIE UNTOTEN“ mit Zombie-Hand (fairer Hinweis)
  zettel_casting.png     dein Zettel: CASTING! HAUPTROLLE GESUCHT! Keine Erfahrung nötig. Kleingedruckt:
                         „Film: DIE UNTOTEN · Rolle: Zombie Nr. 1“ (wer hinschaut, weiß es)
  banner_casting.png     Banner über der Tür: „CASTING HEUTE“
  schild_castingraum.png Türschild: „CASTING · Bitte leise!“
  schild_maske.png       Schild über den Spiegeln: „MASKE“
  regiestuhl.png         Lehne des Regiestuhls: „REGIE“
  klappe.png             Filmklappe: DIE UNTOTEN · SZENE 1 · TAKE 17
  drehplan.png           Drehplan für dich: Morgen 5:00 Uhr, Rolle: Zombie Nr. 1
  boden_x.png            Markierung auf dem Boden (gelbes Klebeband-X)
  spiegel.png            Spiegelglas (hellblaugrau mit schrägen Lichtstreifen)

  python3 tex_s2f3.py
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
GRUEN = (128, 214, 92)
GIFT = (170, 236, 96)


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


def zombie_hand(d, cx, by, s, fill, umriss=None):
    """Hand mit gespreizten Fingern, die aus dem Boden ragt (Unterkante by)."""
    w = s * 0.55
    d.rounded_rectangle((cx - w * 0.42, by - s * 0.95, cx + w * 0.42, by), radius=int(s * 0.08), fill=fill)
    d.ellipse((cx - w * 0.6, by - s * 1.35, cx + w * 0.6, by - s * 0.75), fill=fill)
    for k, (dx, ln, a) in enumerate(((-0.52, 0.42, -28), (-0.26, 0.6, -10), (0.02, 0.66, 2), (0.3, 0.58, 14),
                                     (0.62, 0.36, 48))):
        x0, y0 = cx + dx * w, by - s * 1.18
        r = math.radians(a)
        x1, y1 = x0 + math.sin(r) * ln * s, y0 - math.cos(r) * ln * s
        d.line((x0, y0, x1, y1), fill=fill, width=int(s * 0.17))
        d.ellipse((x1 - s * 0.085, y1 - s * 0.085, x1 + s * 0.085, y1 + s * 0.085), fill=fill)
    if umriss:
        pass


def tropfschrift(im, y, text, size, fill, W):
    """Titel mit herunterlaufenden Tropfen (grün, wie Schleim)."""
    d = ImageDraw.Draw(im)
    while True:                             # so lange verkleinern, bis der Titel mit Rand passt
        f = font(size)
        bb = d.textbbox((0, 0), text, font=f, stroke_width=6)
        if bb[2] - bb[0] <= W - 50 or size < 30:
            break
        size -= 2
    x = (W - (bb[2] - bb[0])) / 2 - bb[0]
    d.text((x, y - bb[1]), text, font=f, fill=fill, stroke_width=6, stroke_fill=(20, 30, 18))
    rnd = random.Random(len(text))
    for k in range(14):
        tx = x + rnd.uniform(0.04, 0.96) * (bb[2] - bb[0])
        ln = rnd.uniform(0.12, 0.42) * size
        ty = y + (bb[3] - bb[1]) - size * 0.08
        wd = rnd.uniform(0.05, 0.09) * size
        d.rounded_rectangle((tx - wd / 2, ty, tx + wd / 2, ty + ln), radius=int(wd / 2), fill=fill)
        d.ellipse((tx - wd * 0.75, ty + ln - wd * 0.5, tx + wd * 0.75, ty + ln + wd), fill=fill)


def plakat_untoten():
    W, H = 600, 860
    im = Image.new("RGB", (W, H), (16, 24, 20))
    d = ImageDraw.Draw(im)
    for y in range(H):                      # Himmel: nach unten grünlich
        k = y / H
        d.line((0, y, W, y), fill=(int(14 + 30 * k), int(22 + 60 * k), int(26 + 20 * k)))
    d.ellipse((W * 0.58, 70, W * 0.58 + 190, 260), fill=(236, 240, 214))      # Vollmond
    d.ellipse((W * 0.58 + 40, 110, W * 0.58 + 80, 150), fill=(214, 220, 190))
    rnd = random.Random(3)
    for k in range(9):                      # Grabsteine
        x = rnd.uniform(20, W - 80)
        h = rnd.uniform(70, 130)
        y = H - 250 + rnd.uniform(-20, 30)
        d.rounded_rectangle((x, y - h, x + 64, y), radius=26, fill=(52, 64, 58))
    d.rectangle((0, H - 250, W, H), fill=(28, 40, 30))
    for k in range(3):                      # Hände aus der Erde (unter der Schrift)
        zombie_hand(d, 120 + k * 180, H - 120 + (k % 2) * 24, 118 - (k % 2) * 24, (150, 182, 128))
    tropfschrift(im, 300, "DIE UNTOTEN", 104, GIFT, W)
    d = ImageDraw.Draw(im)
    mitte(d, 450, "Sie schlafen nie.", 46, W, (230, 236, 220))
    d.rectangle((0, H - 84, W, H), fill=(12, 16, 13))
    mitte(d, H - 66, "BALD IM KINO", 44, W, (230, 236, 220))
    d.rectangle((0, 0, W - 1, H - 1), outline=(10, 12, 10), width=10)
    im.save(os.path.join(A, "plakat_untoten.png"))


def zettel_casting():
    W, H = 600, 860
    im = Image.new("RGB", (W, H), (252, 250, 242))
    d = ImageDraw.Draw(im)
    d.rectangle((0, 0, W, 170), fill=ROT)
    mitte(d, 30, "CASTING!", 120, W, (255, 255, 255))
    y = mitte(d, 220, "HAUPTROLLE", 104, W, DUNKEL)
    mitte(d, y + 22, "GESUCHT!", 104, W, DUNKEL)
    d.line((60, 470, W - 60, 470), fill=(210, 206, 196), width=4)
    mitte(d, 500, "Keine Erfahrung nötig.", 52, W, (60, 66, 78))
    mitte(d, 576, "Heute · 10 Uhr · Halle 3", 40, W, (110, 116, 128))
    zombie_hand(d, W / 2, 790, 70, (160, 176, 150))
    mitte(d, 806, "Film: DIE UNTOTEN · Rolle: Zombie Nr. 1", 22, W, (150, 154, 160), rand=60)
    d.rectangle((0, 0, W - 1, H - 1), outline=(200, 196, 186), width=4)
    im.save(os.path.join(A, "zettel_casting.png"))


def banner_casting():
    W, H = 1200, 240
    im = Image.new("RGB", (W, H), (22, 22, 26))
    d = ImageDraw.Draw(im)
    for k in range(0, W, 60):               # Absperrband-Streifen oben und unten
        d.polygon([(k, 0), (k + 30, 0), (k + 10, 26), (k - 20, 26)], fill=GELB)
        d.polygon([(k, H), (k + 30, H), (k + 50, H - 26), (k + 20, H - 26)], fill=GELB)
    mitte(d, 48, "CASTING HEUTE", 150, W, GELB, rand=40)
    im.save(os.path.join(A, "banner_casting.png"))


def schild_castingraum():
    W, H = 600, 300
    im = Image.new("RGB", (W, H), (245, 245, 240))
    d = ImageDraw.Draw(im)
    d.rectangle((0, 0, W, 120), fill=(22, 22, 26))
    mitte(d, 18, "CASTING", 92, W, GELB)
    mitte(d, 150, "Bitte leise!", 70, W, DUNKEL)
    d.ellipse((W / 2 - 26, 236, W / 2 + 26, 288), fill=ROT)
    d.rectangle((0, 0, W - 1, H - 1), outline=DUNKEL, width=8)
    im.save(os.path.join(A, "schild_castingraum.png"))


def schild_maske():
    W, H = 800, 200
    im = Image.new("RGB", (W, H), (30, 30, 34))
    d = ImageDraw.Draw(im)
    mitte(d, 30, "MASKE", 130, W, (255, 255, 255))
    for k in range(8):
        x = 30 + k * 104
        d.ellipse((x, 6, x + 18, 24), fill=(255, 236, 170))
        d.ellipse((x, H - 24, x + 18, H - 6), fill=(255, 236, 170))
    im.save(os.path.join(A, "schild_maske.png"))


def regiestuhl():
    W, H = 600, 200
    im = Image.new("RGB", (W, H), (24, 24, 28))
    d = ImageDraw.Draw(im)
    mitte(d, 34, "REGIE", 128, W, (255, 255, 255))
    im.save(os.path.join(A, "regiestuhl.png"))


def klappe():
    W, H = 600, 470
    im = Image.new("RGB", (W, H), (26, 26, 30))
    d = ImageDraw.Draw(im)
    for k in range(-2, 10):                 # Streifen oben (die Klappe)
        x = k * 80
        d.polygon([(x, 0), (x + 40, 0), (x + 80, 90), (x + 40, 90)], fill=(255, 255, 255))
    d.rectangle((0, 90, W, 98), fill=(255, 255, 255))
    d.text((26, 118), "FILM", font=font(30), fill=(200, 200, 200))
    d.text((26, 150), "DIE UNTOTEN", font=font(70), fill=(255, 255, 255))
    for k, (lab, val) in enumerate((("SZENE", "1"), ("TAKE", "17"))):
        x = 26 + k * 290
        d.rectangle((x - 8, 262, x + 270, 440), outline=(255, 255, 255), width=4)
        d.text((x + 8, 272), lab, font=font(30), fill=(200, 200, 200))
        d.text((x + 8, 312), val, font=font(100), fill=(255, 255, 255))
    im.save(os.path.join(A, "klappe.png"))


def drehplan():
    W, H = 600, 820
    im = Image.new("RGB", (W, H), (252, 250, 242))
    d = ImageDraw.Draw(im)
    d.rectangle((0, 0, W, 130), fill=(22, 22, 26))
    mitte(d, 26, "DREHPLAN", 86, W, GELB)
    mitte(d, 170, "DIE UNTOTEN", 64, W, DUNKEL)
    d.line((60, 270, W - 60, 270), fill=(210, 206, 196), width=4)
    d.text((60, 300), "Wann:", font=font(42), fill=(110, 116, 128))
    d.text((60, 352), "Morgen, 5:00 Uhr", font=font(58), fill=ROT)
    d.text((60, 460), "Rolle:", font=font(42), fill=(110, 116, 128))
    d.text((60, 512), "ZOMBIE NR. 1", font=font(64), fill=DUNKEL)
    d.text((60, 620), "Maske:", font=font(42), fill=(110, 116, 128))
    d.text((60, 672), "nicht nötig", font=font(58), fill=(60, 140, 80))
    d.rectangle((0, 0, W - 1, H - 1), outline=(200, 196, 186), width=4)
    im.save(os.path.join(A, "drehplan.png"))


def boden_x():
    W = H = 512
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    for a in (45, -45):
        r = math.radians(a)
        cx, cy, L, w = W / 2, H / 2, 230, 52
        dx, dy = math.cos(r) * L, math.sin(r) * L
        nx, ny = -math.sin(r) * w / 2, math.cos(r) * w / 2
        d.polygon([(cx - dx + nx, cy - dy + ny), (cx + dx + nx, cy + dy + ny), (cx + dx - nx, cy + dy - ny),
                   (cx - dx - nx, cy - dy - ny)], fill=(255, 210, 40, 255))
    im.save(os.path.join(A, "boden_x.png"))


def spiegel():
    W, H = 420, 520
    im = Image.new("RGB", (W, H), (176, 192, 204))
    d = ImageDraw.Draw(im)
    for y in range(H):
        k = y / H
        d.line((0, y, W, y), fill=(int(196 - 30 * k), int(210 - 26 * k), int(220 - 22 * k)))
    for x0, w in ((60, 70), (170, 26), (300, 46)):
        d.polygon([(x0, H), (x0 + w, H), (x0 + w + 260, 0), (x0 + 260, 0)], fill=(222, 232, 240))
    im = im.filter(ImageFilter.GaussianBlur(3))
    im.save(os.path.join(A, "spiegel.png"))


if __name__ == "__main__":
    plakat_untoten()
    zettel_casting()
    banner_casting()
    schild_castingraum()
    schild_maske()
    regiestuhl()
    klappe()
    drehplan()
    boden_x()
    spiegel()
    print("Texturen S2F3 fertig")
