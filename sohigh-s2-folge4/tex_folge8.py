"""Texturen für SO HIGH · Folge 8 „Der dritte Advent“ (PIL):

  hausnummer_13.png   blaues Emailschild „13“ neben der Haustür der Nachbarn (der faire Hinweis: Oma wohnt in der 31)
  handy_sms.png       Mamas Nachricht: Heute 15 Uhr, Kaffee & Kuchen bei Oma, Hausnummer 31, „Und zieh eine Hose an.“
  handy_anruf.png     eingehender Anruf: Mama ruft an …
  foto_1..5.png       Platzhalter für die Familienfotos (werden durch gerenderte Fotos der Nachbarsfamilie ersetzt:
                      render_shot.py standbild foto_*; nur anlegen, wenn sie noch fehlen)

  python3 tex_folge8.py
"""
import math
import os

from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
A = os.path.join(HERE, "assets")
F = os.path.join(A, "fonts")
LILA = (86, 44, 128)


def font(name, size):
    return ImageFont.truetype(os.path.join(F, name), size)


def mitte(d, y, text, name, size, W, fill, rand=20, x0=0):
    while size > 8:
        f = font(name, size)
        if d.textlength(text, font=f) <= W - 2 * rand:
            break
        size -= 2
    d.text((x0 + (W - d.textlength(text, font=f)) / 2, y), text, font=f, fill=fill)
    return f


def herz(d, cx, cy, r, fill):
    d.ellipse((cx - r, cy - r * 0.9, cx, cy + r * 0.1), fill=fill)
    d.ellipse((cx, cy - r * 0.9, cx + r, cy + r * 0.1), fill=fill)
    d.polygon([(cx - r * 0.98, cy - r * 0.25), (cx + r * 0.98, cy - r * 0.25), (cx, cy + r * 1.05)], fill=fill)


def verlauf(W, H, oben, unten):
    im = Image.new("RGB", (W, H))
    d = ImageDraw.Draw(im)
    for y in range(H):
        t = y / (H - 1)
        d.line((0, y, W, y), fill=tuple(int(a + (b - a) * t) for a, b in zip(oben, unten)))
    return im


def hausnummer():
    W, H = 600, 440
    im = Image.new("RGB", (W, H), (240, 244, 250))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((8, 8, W - 9, H - 9), radius=60, fill=(26, 70, 150))
    d.rounded_rectangle((30, 30, W - 31, H - 31), radius=44, outline=(246, 248, 252), width=14)
    f = font("Oswald-Bold.woff", 330)
    bb = d.textbbox((0, 0), "13", font=f)
    d.text(((W - (bb[2] - bb[0])) / 2 - bb[0], (H - (bb[3] - bb[1])) / 2 - bb[1]), "13", font=f, fill=(250, 251, 253))
    im.save(os.path.join(A, "hausnummer_13.png"))


def blase(d, x0, y0, x1, text, f, fill=(255, 255, 255), farbe=(30, 30, 36), rechts=False):
    zeilen = text.split("\n")
    lh = f.size * 1.18
    h = int(lh * len(zeilen) + 26)
    d.rounded_rectangle((x0, y0, x1, y0 + h), radius=22, fill=fill)
    spitze = [(x0 + 6, y0 + h - 22), (x0 - 10, y0 + h), (x0 + 26, y0 + h - 6)] if not rechts else \
        [(x1 - 6, y0 + h - 22), (x1 + 10, y0 + h), (x1 - 26, y0 + h - 6)]
    d.polygon(spitze, fill=fill)
    for k, z in enumerate(zeilen):
        d.text((x0 + 18, y0 + 12 + k * lh), z, font=f, fill=farbe)
    return y0 + h


def handy_sms():
    W, H = 300, 620
    im = Image.new("RGB", (W, H), (236, 229, 221))
    d = ImageDraw.Draw(im)
    d.rectangle((0, 0, W, 92), fill=LILA)                        # Kopfzeile mit Mama
    d.ellipse((14, 26, 66, 78), fill=(255, 205, 225))
    herz(d, 40, 54, 15, (226, 44, 84))
    d.text((80, 24), "Mama", font=font("Nunito-Black.ttf", 34), fill=(255, 255, 255))
    d.text((81, 62), "online", font=font("Nunito-Black.ttf", 17), fill=(214, 196, 240))
    fb = font("Nunito-Black.ttf", 25)
    y = 116
    y = blase(d, 22, y, 252, "Schatz! Heute\n15 Uhr Kaffee &\nKuchen bei Oma", fb) + 16
    y = blase(d, 22, y, 230, "Hausnummer 31!", font("Nunito-Black.ttf", 27), farbe=(200, 24, 60)) + 16
    y = blase(d, 22, y, 262, "Und zieh eine\nHose an.", fb) + 14
    herz(d, 236, y - 34, 11, (226, 44, 84))
    d.rounded_rectangle((12, H - 66, W - 70, H - 18), radius=24, fill=(255, 255, 255))   # Eingabe
    d.ellipse((W - 60, H - 66, W - 12, H - 18), fill=LILA)
    im.save(os.path.join(A, "handy_sms.png"))


def handy_anruf():
    W, H = 300, 620
    im = verlauf(W, H, (70, 36, 104), (134, 62, 150))
    d = ImageDraw.Draw(im)
    d.ellipse((90, 120, 210, 240), fill=(255, 205, 225))
    herz(d, 150, 186, 36, (226, 44, 84))
    mitte(d, 280, "Mama", "Nunito-Black.ttf", 66, W, (255, 255, 255))
    mitte(d, 364, "ruft an …", "Nunito-Black.ttf", 30, W, (226, 210, 246))
    for cx, col, gruen in ((80, (232, 58, 52), False), (220, (52, 190, 90), True)):
        d.ellipse((cx - 36, 494, cx + 36, 566), fill=col)
        if gruen:   # Hörer
            d.arc((cx - 18, 512, cx + 18, 548), 200, 340, fill=(255, 255, 255), width=9)
        else:
            d.rounded_rectangle((cx - 18, 524, cx + 18, 536), radius=6, fill=(255, 255, 255))
    im.save(os.path.join(A, "handy_anruf.png"))


def foto_platzhalter():
    farben = [(232, 214, 190), (200, 220, 236), (214, 232, 204), (240, 214, 214), (226, 216, 240)]
    for k, c in enumerate(farben, 1):
        p = os.path.join(A, f"foto_{k}.png")
        if os.path.exists(p):
            continue
        im = Image.new("RGB", (400, 300), c)
        ImageDraw.Draw(im).rectangle((0, 0, 399, 299), outline=(250, 250, 250), width=14)
        im.save(p)


if __name__ == "__main__":
    hausnummer()
    handy_sms()
    handy_anruf()
    foto_platzhalter()
    print("Texturen geschrieben")
