"""Texturen für SO HIGH · „Das Last-Minute-Geschenk“ (PIL), ohne Marken:

  tanke_schild.png    Leuchtschild über dem Eingang: „SHOP · 24 h“
  tanke_preise.png    Preismast am Rand: Tropfen-Symbol, SUPER, DIESEL, 24 h
  tanke_dach.png      Leuchtband am Tankdach: rot mit weißem Streifen und „TANKEN · SHOP“
  tanke_plakat.png    Plakat im Shop: „HEISSE WURST 2,50 €“
  zettel_kalender.png Schild „NUR NOCH 1 TÜRCHEN!“ (nicht im Bild, Reserve)

  python3 tex_tanke.py
"""
import os

from PIL import Image, ImageDraw

from tex_s2f2 import A, mitte, font

ROT = (206, 38, 46)
WEISS = (255, 255, 255)
NACHTBLAU = (18, 28, 58)
GELB = (255, 206, 38)


def schild():
    W, H = 1600, 300
    im = Image.new("RGB", (W, H), ROT)
    d = ImageDraw.Draw(im)
    d.rectangle((0, H - 34, W, H), fill=(150, 22, 30))
    mitte(d, 52, "SHOP · 24 h", 190, W, WEISS)
    im.save(os.path.join(A, "tanke_schild.png"))


def preise():
    W, H = 500, 1200
    im = Image.new("RGB", (W, H), NACHTBLAU)
    d = ImageDraw.Draw(im)
    d.rectangle((0, 0, W, 300), fill=ROT)
    # Tropfen
    cx, cy = W // 2, 150
    d.polygon([(cx, cy - 110), (cx - 70, cy + 10), (cx + 70, cy + 10)], fill=WEISS)
    d.ellipse((cx - 72, cy - 40, cx + 72, cy + 100), fill=WEISS)
    d.ellipse((cx - 30, cy + 10, cx - 4, cy + 56), fill=(255, 190, 190))
    for k, (sorte, preis) in enumerate((("SUPER", "1,79"), ("DIESEL", "1,69"))):
        y = 340 + k * 300
        d.rounded_rectangle((26, y, W - 26, y + 270), 22, fill=(8, 12, 26), outline=(70, 80, 110), width=4)
        mitte(d, y + 18, sorte, 64, W, WEISS)
        mitte(d, y + 110, preis, 120, W - 40, GELB)
        d.text((W - 96, y + 120), "9", font=font(56), fill=GELB)
    d.rounded_rectangle((26, 960, W - 26, 1170), 22, fill=ROT)
    mitte(d, 990, "24 h", 130, W, WEISS)
    im.save(os.path.join(A, "tanke_preise.png"))


def dachband():
    W, H = 2400, 200
    im = Image.new("RGB", (W, H), ROT)
    d = ImageDraw.Draw(im)
    d.rectangle((0, 128, W, 150), fill=WEISS)
    for x0 in (200, 1400):
        mitte(d, 26, "TANKEN · SHOP", 92, 800, WEISS, x0=x0)
    im.save(os.path.join(A, "tanke_dach.png"))


def plakat():
    W, H = 600, 800
    im = Image.new("RGB", (W, H), GELB)
    d = ImageDraw.Draw(im)
    mitte(d, 60, "HEISSE", 120, W, ROT)
    mitte(d, 200, "WURST", 140, W, ROT)
    # Wurst im Brötchen
    d.rounded_rectangle((90, 420, 510, 520), 50, fill=(222, 170, 98))
    d.rounded_rectangle((70, 395, 530, 465), 35, fill=(176, 70, 46))
    d.line((120, 430, 480, 430), fill=(255, 214, 0), width=10)
    mitte(d, 590, "2,50 €", 150, W, (30, 30, 34))
    im.save(os.path.join(A, "tanke_plakat.png"))


def kalenderzettel():
    W, H = 700, 260
    im = Image.new("RGB", (W, H), WEISS)
    d = ImageDraw.Draw(im)
    d.rectangle((0, 0, W - 1, H - 1), outline=ROT, width=12)
    mitte(d, 40, "NUR NOCH", 80, W, ROT)
    mitte(d, 140, "1 TÜRCHEN!", 80, W, ROT)
    im.save(os.path.join(A, "zettel_kalender.png"))


if __name__ == "__main__":
    schild()
    preise()
    dachband()
    plakat()
    kalenderzettel()
    print("Texturen geschrieben")
