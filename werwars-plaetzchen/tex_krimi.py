"""Texturen für WER WAR'S? „Omas Plätzchen“ (PIL):

  messlatte.png              Messlatte für die Gegenüberstellung (Südwand neben der Haustür), Striche alle 10 cm
  fenster_draussen.png       Blick aus dem Westfenster: Abenddämmerung, Schnee, Tannen, Nachbarhaus mit Licht
  karton_lichterkette.png    Vorderseite des Kartons auf der Fensterbank: „LICHTERKETTE 200 LED“ (der zweite Hinweis)
  lena_bild.png              Lenas Kinderzeichnung: Schneemann, Haus und „PAPA“ mit der blauen Dose (Bonus-Hinweis)

  python3 tex_krimi.py
"""
import math
import os
import random

from PIL import Image, ImageDraw, ImageFilter, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
A = os.path.join(HERE, "assets")
F = os.path.join(A, "fonts")


def font(name, size):
    return ImageFont.truetype(os.path.join(F, name), size)


def verlauf(W, H, oben, unten):
    im = Image.new("RGB", (W, H))
    d = ImageDraw.Draw(im)
    for y in range(H):
        t = y / (H - 1)
        d.line((0, y, W, y), fill=tuple(int(a + (b - a) * t) for a, b in zip(oben, unten)))
    return im


def messlatte():
    """2,6 m breit, 2,2 m hoch (Boden bis 2,2 m): 1 px = 2,5 mm."""
    W, H = 1040, 880
    im = Image.new("RGB", (W, H), (226, 232, 240))
    d = ImageDraw.Draw(im)
    f = font("Oswald-Bold.woff", 34)

    def y_von(m):
        return H - m / 2.2 * H

    for cm in range(0, 221, 10):
        y = y_von(cm / 100)
        dick = cm % 50 == 0
        d.line((0, y, W, y), fill=(58, 64, 76) if dick else (120, 128, 142), width=5 if dick else 2)
        if cm >= 100 and cm % 20 == 0 and cm <= 200:
            txt = f"{cm // 100},{cm % 100:02d}"
            for x in (14, W - 14 - d.textlength(txt, font=f)):
                d.text((x, y - 44), txt, font=f, fill=(46, 52, 64))
    im.save(os.path.join(A, "messlatte.png"))


def tanne(d, x, y, h, dunkel=(28, 52, 58), schnee=(236, 242, 250)):
    for k in range(4):
        yy = y - h * (0.25 + 0.22 * k)
        b = h * (0.42 - 0.08 * k)
        d.polygon([(x - b, yy + h * 0.28), (x + b, yy + h * 0.28), (x, yy - h * 0.12)], fill=dunkel)
        d.polygon([(x - b * 0.55, yy + h * 0.06), (x + b * 0.5, yy + h * 0.08), (x, yy - h * 0.1)], fill=schnee)
    d.rectangle((x - h * 0.03, y - h * 0.08, x + h * 0.03, y), fill=(52, 40, 34))


def fenster_draussen():
    """3,6 m (y) × 2,7 m (z) hinter dem Fenster: Unterkante z = −0,4."""
    W, H = 1440, 1080
    im = verlauf(W, H, (38, 54, 96), (128, 146, 186))
    d = ImageDraw.Draw(im)
    rnd = random.Random(7)
    # Nachbarhaus links hinten mit warmem Licht in den Fenstern, verschneites Dach
    d.rectangle((120, 470, 560, 760), fill=(178, 150, 132))
    d.polygon([(90, 480), (590, 480), (340, 330)], fill=(92, 66, 60))
    d.polygon([(110, 470), (570, 470), (340, 345), (335, 352)], fill=(240, 244, 252))
    for x in (170, 300, 430):
        d.rectangle((x, 540, x + 70, 620), fill=(255, 214, 120))
        d.line((x + 35, 540, x + 35, 620), fill=(120, 96, 80), width=5)
    # Hügel mit Schnee
    d.ellipse((-400, 640, 900, 1300), fill=(222, 230, 244))
    d.ellipse((500, 600, 1900, 1350), fill=(232, 238, 248))
    d.rectangle((0, 820, W, H), fill=(236, 241, 250))
    # Tannen
    for x, y, h in ((700, 860, 330), (860, 900, 420), (1040, 870, 300), (1250, 910, 470), (40, 900, 260)):
        tanne(d, x, y, h)
    # Zaun
    for x in range(0, W, 46):
        d.rectangle((x, 860, x + 16, 950), fill=(226, 220, 208))
        d.rectangle((x, 852, x + 16, 862), fill=(246, 248, 252))
    d.rectangle((0, 882, W, 892), fill=(214, 208, 196))
    # gemalte Flocken (zusätzlich zu den fallenden 3D-Flocken)
    for _ in range(420):
        x, y = rnd.uniform(0, W), rnd.uniform(0, H)
        r = rnd.choice((2, 3, 3, 4, 5))
        d.ellipse((x - r, y - r, x + r, y + r), fill=(246, 249, 255))
    im = im.filter(ImageFilter.GaussianBlur(1.2))
    im.save(os.path.join(A, "fenster_draussen.png"))


def karton():
    """Vorderseite 0,3 × 0,2 m."""
    W, H = 600, 400
    im = Image.new("RGB", (W, H), (198, 152, 96))
    d = ImageDraw.Draw(im)
    d.rectangle((0, 0, W, 22), fill=(176, 132, 80))
    d.rounded_rectangle((26, 40, W - 26, H - 26), radius=18, fill=(250, 248, 240))
    # Lichterkette im Bogen: Kabel und bunte Birnchen
    pts = [(60 + k * 16, 120 + 50 * math.sin(k / 30 * math.pi * 2)) for k in range(31)]
    d.line(pts, fill=(30, 34, 40), width=5)
    farben = ((230, 60, 60), (250, 200, 60), (70, 170, 90), (60, 120, 230))
    for k in range(1, 31, 3):
        x, y = pts[k]
        d.ellipse((x - 13, y - 4, x + 13, y + 28), fill=farben[(k // 3) % 4])
        d.ellipse((x - 5, y + 3, x + 3, y + 11), fill=(255, 255, 255))
    f = font("Oswald-Bold.woff", 78)
    t = "LICHTERKETTE"
    d.text(((W - d.textlength(t, font=f)) / 2, 196), t, font=f, fill=(170, 30, 40))
    f2 = font("Nunito-Black.ttf", 38)
    t2 = "200 LED · WARMWEISS"
    d.text(((W - d.textlength(t2, font=f2)) / 2, 302), t2, font=f2, fill=(40, 44, 56))
    im.save(os.path.join(A, "karton_lichterkette.png"))


def kreide(d, pts, fill, w=7, rnd=None):
    """Wachsmalstrich: leicht verwackelte Linie, doppelt gezogen."""
    rnd = rnd or random.Random(3)
    for k in range(2):
        q = [(x + rnd.uniform(-2, 2), y + rnd.uniform(-2, 2)) for x, y in pts]
        d.line(q, fill=fill, width=w, joint="curve")


def lena_bild():
    """DIN A4 quer (0,297 × 0,21 m)."""
    W, H = 891, 630
    im = Image.new("RGB", (W, H), (252, 251, 246))
    d = ImageDraw.Draw(im)
    rnd = random.Random(11)
    # Boden, Haus, Schneemann
    kreide(d, [(20, 520), (300, 505), (600, 525), (870, 510)], (120, 170, 230), 9, rnd)
    kreide(d, [(40, 520), (40, 330), (220, 330), (220, 520)], (210, 70, 60), 8, rnd)
    kreide(d, [(25, 335), (130, 230), (235, 335)], (150, 60, 50), 9, rnd)
    kreide(d, [(95, 520), (95, 430), (150, 430), (150, 520)], (110, 70, 40), 7, rnd)
    for cx, cy, r in ((770, 470, 52), (770, 380, 38), (770, 315, 28)):
        d.ellipse((cx - r, cy - r, cx + r, cy + r), outline=(90, 110, 140), width=6)
    d.line((800, 318, 840, 322), fill=(240, 130, 40), width=7)
    # „PAPA“ mit grüner Mütze, rotem Schal und der blauen Dose, Krümel am Mund
    x0, y0 = 450, 250
    d.ellipse((x0 - 45, y0 - 45, x0 + 45, y0 + 45), outline=(70, 50, 40), width=7)
    d.chord((x0 - 52, y0 - 80, x0 + 52, y0 + 10), 180, 360, fill=(46, 120, 80))
    d.ellipse((x0 - 15, y0 - 98, x0 + 15, y0 - 68), fill=(240, 240, 236), outline=(46, 120, 80), width=4)
    d.arc((x0 - 22, y0 + 5, x0 + 22, y0 + 28), 20, 160, fill=(70, 50, 40), width=6)
    for dx, dy in ((-12, -8), (14, -6)):
        d.ellipse((x0 + dx - 5, y0 + dy - 5, x0 + dx + 5, y0 + dy + 5), fill=(40, 40, 40))
    for dx, dy in ((30, 26), (40, 38), (22, 40)):
        d.ellipse((x0 + dx - 6, y0 + dy - 6, x0 + dx + 6, y0 + dy + 6), fill=(180, 120, 60))
    kreide(d, [(x0 - 40, y0 + 52), (x0 + 40, y0 + 58)], (200, 40, 50), 14, rnd)
    kreide(d, [(x0, y0 + 50), (x0, y0 + 190)], (70, 50, 40), 7, rnd)
    kreide(d, [(x0, y0 + 190), (x0 - 50, y0 + 270)], (70, 50, 40), 7, rnd)
    kreide(d, [(x0, y0 + 190), (x0 + 50, y0 + 270)], (70, 50, 40), 7, rnd)
    kreide(d, [(x0, y0 + 90), (x0 - 70, y0 + 60)], (70, 50, 40), 7, rnd)
    kreide(d, [(x0, y0 + 90), (x0 + 75, y0 + 105)], (70, 50, 40), 7, rnd)
    d.ellipse((x0 + 70, y0 + 85, x0 + 160, y0 + 135), fill=(40, 80, 170), outline=(230, 190, 70), width=5)
    for k in range(3):
        d.ellipse((x0 + 85 + 22 * k, y0 + 92, x0 + 101 + 22 * k, y0 + 106), fill=(210, 160, 90))
    f = font("PermanentMarker.woff", 70)
    d.text((x0 - 85, 70), "PAPA", font=f, fill=(46, 120, 80))
    im.save(os.path.join(A, "lena_bild.png"))


if __name__ == "__main__":
    messlatte()
    fenster_draussen()
    karton()
    lena_bild()
    print("Texturen geschrieben")
