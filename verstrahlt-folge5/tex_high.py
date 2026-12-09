"""Texturen für SO HIGH (PIL): Monitorbilder, Kalender, Kiosk-Schild und -Fenster, Poster, Handy-Anruf „Mama“.

  python3 tex_high.py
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


def mitte(d, text, f, y, W, fill, stroke=0, sf=None):
    w = d.textlength(text, font=f)
    d.text(((W - w) / 2, y), text, font=f, fill=fill, stroke_width=stroke, stroke_fill=sf)


def bildschirm_spiel():
    """Monitor 1: Spielszene (Neon-Landschaft, Fadenkreuz, Lebensbalken) – eigenes Fantasie-Spiel."""
    W, H = 640, 380
    im = Image.new("RGB", (W, H))
    d = ImageDraw.Draw(im)
    for y in range(H):   # Himmel lila -> pink
        k = y / H
        d.line((0, y, W, y), fill=(int(40 + 120 * k), int(20 + 30 * k), int(90 + 60 * k)))
    d.ellipse((430, 50, 540, 160), fill=(255, 120, 200))
    rnd = random.Random(4)
    for k in range(9):   # Berge
        x = k * 90 - 40
        h = rnd.randint(90, 170)
        d.polygon([(x, H - 90), (x + 70, H - 90 - h), (x + 150, H - 90)], fill=(30, 20, 70))
    d.rectangle((0, H - 92, W, H), fill=(20, 12, 40))
    for k in range(12):  # Gitterlinien (Retro-Boden)
        d.line((W / 2, H - 92, -400 + k * 130, H), fill=(0, 230, 255), width=2)
    for k in range(4):
        y = H - 92 + int(92 * (k / 4) ** 1.6)
        d.line((0, y, W, y), fill=(0, 200, 255), width=2)
    cx, cy = W // 2, H // 2 - 10   # Fadenkreuz
    d.ellipse((cx - 22, cy - 22, cx + 22, cy + 22), outline=(90, 255, 140), width=3)
    for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        d.line((cx + dx * 10, cy + dy * 10, cx + dx * 34, cy + dy * 34), fill=(90, 255, 140), width=3)
    d.rectangle((20, 20, 230, 44), outline=(255, 255, 255), width=2)   # Lebensbalken
    d.rectangle((23, 23, 80, 41), fill=(255, 60, 60))
    f = font("Nunito-Black.ttf", 26)
    d.text((W - 190, 18), "KILLS 287", font=f, fill=(255, 230, 80))
    d.text((20, H - 40), "72:04:13", font=f, fill=(255, 255, 255))
    im.save(os.path.join(A, "bildschirm_spiel.png"))


def bildschirm_chat():
    """Monitor 2: Chat mit bunten Zeilen und eine Karte."""
    W, H = 640, 380
    im = Image.new("RGB", (W, H), (16, 14, 26))
    d = ImageDraw.Draw(im)
    d.rectangle((0, 0, W, 40), fill=(48, 30, 90))
    f = font("Nunito-Black.ttf", 22)
    d.text((14, 8), "LIVE-CHAT", font=f, fill=(255, 255, 255))
    d.ellipse((W - 40, 12, W - 22, 30), fill=(255, 60, 60))
    rnd = random.Random(7)
    cols = [(255, 120, 200), (90, 220, 255), (255, 220, 80), (120, 255, 150), (200, 160, 255)]
    y = 56
    while y < H - 20:
        d.rounded_rectangle((14, y, 14 + rnd.randint(60, 110), y + 18), 6, fill=cols[rnd.randint(0, 4)])
        d.rounded_rectangle((140, y + 2, 140 + rnd.randint(140, 460), y + 16), 6, fill=(150, 150, 170))
        y += 30
    im.save(os.path.join(A, "bildschirm_chat.png"))


def kalender():
    """Wandkalender: Wochentage, Mo–Do durchgestrichen, Mo eingekreist."""
    W, H = 360, 440
    im = Image.new("RGB", (W, H), (248, 246, 240))
    d = ImageDraw.Draw(im)
    d.rectangle((0, 0, W, 90), fill=(214, 64, 64))
    mitte(d, "WOCHE", font("Oswald-Bold.woff", 60), 6, W, (255, 255, 255))
    tage = ["MO", "DI", "MI", "DO", "FR", "SA", "SO"]
    f = font("Oswald-Bold.woff", 40)
    for k, tg in enumerate(tage):
        x, y = 30 + (k % 4) * 80, 120 + (k // 4) * 150
        d.text((x, y), tg, font=f, fill=(40, 40, 40))
        if k < 4:
            d.line((x - 6, y + 8, x + 60, y + 56), fill=(200, 30, 30), width=7)
            d.line((x - 6, y + 56, x + 60, y + 8), fill=(200, 30, 30), width=7)
    d.ellipse((14, 106, 104, 196), outline=(30, 90, 220), width=6)
    im.save(os.path.join(A, "kalender.png"))


def kiosk_schild():
    W, H = 900, 220
    im = Image.new("RGB", (W, H), (200, 36, 46))
    d = ImageDraw.Draw(im)
    mitte(d, "KIOSK", font("Oswald-Bold.woff", 150), -12, W, (255, 255, 255))
    mitte(d, "GETRÄNKE · SNACKS · ZEITUNGEN", font("Oswald-Bold.woff", 34), 166, W, (255, 226, 120))
    d.rectangle((6, 6, W - 7, H - 7), outline=(255, 255, 255), width=8)
    im.save(os.path.join(A, "kiosk_schild.png"))


def kiosk_fenster():
    """Schaufenster: hellblaues Glas mit Aufklebern."""
    W, H = 700, 500
    im = Image.new("RGB", (W, H), (150, 196, 222))
    d = ImageDraw.Draw(im)
    for k in range(6):   # Spiegelung
        d.line((60 + k * 140, H, 260 + k * 140, 0), fill=(190, 222, 240), width=26)
    d.rounded_rectangle((40, 50, 300, 190), 18, fill=(255, 214, 64))
    mitte_x = 170
    f = font("Oswald-Bold.woff", 56)
    d.text((mitte_x - d.textlength("EIS", font=f) / 2, 82), "EIS", font=f, fill=(200, 36, 46))
    d.rounded_rectangle((380, 60, 660, 200), 18, fill=(40, 170, 90))
    f2 = font("Oswald-Bold.woff", 40)
    for k, t in enumerate(("GETRÄNKE", "EISKALT")):
        d.text((520 - d.textlength(t, font=f2) / 2, 72 + k * 56), t, font=f2, fill=(255, 255, 255))
    d.rounded_rectangle((200, 290, 500, 440), 18, fill=(255, 255, 255))
    f3 = font("Oswald-Bold.woff", 64)
    d.text((350 - d.textlength("OFFEN", font=f3) / 2, 318), "OFFEN", font=f3, fill=(214, 40, 40))
    im.save(os.path.join(A, "kiosk_fenster.png"))


def poster(name, text, bg, fg, motiv="dreieck"):
    W, H = 400, 560
    im = Image.new("RGB", (W, H), bg)
    d = ImageDraw.Draw(im)
    if motiv == "dreieck":
        d.polygon([(200, 90), (340, 360), (60, 360)], outline=fg, width=16)
        d.polygon([(200, 170), (290, 330), (110, 330)], fill=fg)
    else:
        for k in range(5):
            d.ellipse((200 - 40 * k - 30, 230 - 40 * k - 30, 200 + 40 * k + 30, 230 + 40 * k + 30), outline=fg, width=8)
    f = font("Oswald-Bold.woff", 92)
    mitte(d, text, f, 400, W, fg)
    im.save(os.path.join(A, f"{name}.png"))


def handy_mama():
    """Anrufbildschirm „Mama“ (ausgehender Anruf)."""
    W, H = 300, 620
    im = Image.new("RGB", (W, H))
    d = ImageDraw.Draw(im)
    for y in range(H):
        k = y / H
        d.line((0, y, W, y), fill=(int(70 + 60 * k), int(40 + 20 * k), int(110 + 40 * k)))
    d.ellipse((90, 120, 210, 240), fill=(255, 205, 225))
    # Herz im Kreis
    cx, cy, r = 150, 186, 30
    d.ellipse((cx - r, cy - r - 10, cx, cy - 10 + 4), fill=(230, 50, 90))
    d.ellipse((cx, cy - r - 10, cx + r, cy - 10 + 4), fill=(230, 50, 90))
    d.polygon([(cx - r + 1, cy - 14), (cx + r - 1, cy - 14), (cx, cy + 26)], fill=(230, 50, 90))
    mitte(d, "Mama", font("Nunito-Black.ttf", 64), 270, W, (255, 255, 255))
    mitte(d, "wird angerufen …", font("Nunito-Black.ttf", 24), 352, W, (225, 215, 240))
    d.ellipse((115, 500, 185, 570), fill=(235, 60, 50))
    d.rounded_rectangle((132, 530, 168, 542), 6, fill=(255, 255, 255))
    im.save(os.path.join(A, "handy_mama.png"))


def main():
    bildschirm_spiel()
    bildschirm_chat()
    kalender()
    kiosk_schild()
    kiosk_fenster()
    poster("poster_lvl", "LVL 99", (24, 22, 40), (120, 255, 170))
    poster("poster_neon", "GG", (60, 20, 70), (255, 120, 220), motiv="kreise")
    handy_mama()
    print("Texturen fertig")


if __name__ == "__main__":
    main()
