"""Texturen für SO HIGH · Folge 3 (PIL): Herzchen-Boxershorts (kachelbar), Aufschrift POLIZEI, Stream-Bildschirm mit
sieben Zuschauern, Handy-Bild „110“.

  python3 tex_folge3.py
"""
import math
import os
import random

from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
A = os.path.join(HERE, "assets")
F = os.path.join(A, "fonts")


def font(name, size):
    return ImageFont.truetype(os.path.join(F, name), size)


def herz(d, cx, cy, r, fill, outline=None, w=0):
    """Herz aus zwei Kreisen und einem Dreieck (Mitte cx, cy; Breite ca. 2r)."""
    pts = []
    for k in range(64):
        t = 2 * math.pi * k / 64
        x = 16 * math.sin(t) ** 3
        y = 13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t)
        pts.append((cx + x * r / 16, cy - y * r / 16))
    d.polygon(pts, fill=fill, outline=outline, width=w)


def boxer_herzen():
    """Kachel 512×512: zartrosa Grund, rote Herzen versetzt in zwei Reihen, kachelbar (Herzen am Rand wiederholt)."""
    S = 512
    im = Image.new("RGB", (S, S), (255, 214, 226))
    d = ImageDraw.Draw(im)
    pos = [(128, 128), (384, 128), (0, 384), (256, 384), (512, 384)]
    for (x, y) in pos:
        for dx in (-S, 0, S):
            for dy in (-S, 0, S):
                herz(d, x + dx, y + dy, 82, (226, 30, 62), outline=(150, 10, 40), w=6)
    im.save(os.path.join(A, "boxer_herzen.png"))


def polizei_text():
    W, H = 800, 200
    im = Image.new("RGB", (W, H), (32, 42, 70))
    d = ImageDraw.Draw(im)
    f = font("Oswald-Bold.woff", 170)
    t = "POLIZEI"
    w = d.textlength(t, font=f)
    d.text(((W - w) / 2, -38), t, font=f, fill=(236, 238, 242))
    im.save(os.path.join(A, "polizei_text.png"))


def bildschirm_stream():
    """Monitor: eigener Stream, LIVE, Zuschauerzahl 7, leerer Chat („bin kurz weg“)."""
    W, H = 640, 380
    im = Image.new("RGB", (W, H), (18, 14, 30))
    d = ImageDraw.Draw(im)
    for y in range(H - 120):   # Spielbild oben (Neon-Himmel)
        k = y / (H - 120)
        d.line((0, y, W, y), fill=(int(50 + 110 * k), int(24 + 30 * k), int(100 + 50 * k)))
    d.rectangle((0, H - 120, W, H), fill=(24, 18, 40))
    fb = font("Nunito-Black.ttf", 34)
    d.rounded_rectangle((16, 14, 112, 56), 10, fill=(235, 40, 50))
    d.text((26, 12), "LIVE", font=fb, fill=(255, 255, 255))
    d.rounded_rectangle((124, 14, 236, 56), 10, fill=(0, 0, 0))
    cx, cy = 150, 35   # Auge
    d.ellipse((cx - 15, cy - 9, cx + 15, cy + 9), outline=(255, 255, 255), width=4)
    d.ellipse((cx - 5, cy - 5, cx + 5, cy + 5), fill=(255, 255, 255))
    d.text((178, 12), "7", font=fb, fill=(255, 255, 255))
    f = font("Nunito-Black.ttf", 30)
    d.text((24, H - 110), "BIN KURZ WEG", font=fb, fill=(255, 230, 80))
    d.text((24, H - 62), "chat: ...", font=f, fill=(170, 170, 190))
    im.save(os.path.join(A, "bildschirm_stream.png"))


def main():
    os.makedirs(A, exist_ok=True)
    boxer_herzen()
    polizei_text()
    bildschirm_stream()
    print("Texturen geschrieben")


if __name__ == "__main__":
    main()
