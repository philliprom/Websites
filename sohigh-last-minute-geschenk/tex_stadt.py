"""Texturen für „In dieser Stadt schläft keiner“ (Handybildschirme).

  handy_powerbank.png   dein Handy nach dem Stecker: Spiel läuft weiter, Akku mit Powerbank (grüner Blitz)
  handy_hotspot.png     dein Handy nach „Internet aus“: HOTSPOT AN, 1 Gerät verbunden
  handy_aus.png         Bildschirm schwarz (offline)

  python3 tex_stadt.py
"""
import os

from PIL import Image, ImageDraw

from tex_s2f2 import A, mitte, font

W, H = 540, 1140
NACHT = (21, 22, 28)
GRUEN = (64, 214, 110)
CYAN = (60, 220, 240)
GRAU = (150, 154, 164)
WEISS = (255, 255, 255)


def statusleiste(d, uhr, blitz=False, hotspot=False):
    d.text((40, 30), uhr, font=font(46), fill=WEISS)
    # Akku oben rechts (voll, mit Blitz an der Powerbank)
    x, y = 400, 38
    d.rounded_rectangle((x, y, x + 86, y + 40), 8, outline=WEISS, width=4)
    d.rectangle((x + 88, y + 12, x + 96, y + 28), fill=WEISS)
    d.rounded_rectangle((x + 7, y + 7, x + 79, y + 33), 4, fill=GRUEN)
    if blitz:
        d.polygon([(x + 48, y + 2), (x + 30, y + 22), (x + 44, y + 22), (x + 38, y + 38), (x + 58, y + 16),
                   (x + 44, y + 16)], fill=WEISS)
    if hotspot:   # kleines Hotspot-Symbol links neben dem Akku
        cx, cy = 352, 70
        for r in (12, 24, 36):
            d.arc((cx - r, cy - r, cx + r, cy + r), 225, 315, fill=CYAN, width=6)
        d.ellipse((cx - 6, cy - 6, cx + 6, cy + 6), fill=CYAN)


def spiel(d, x0, y0, x1, y1):
    """Mini-Spielbild wie auf dem Monitor: lila Himmel, Berge, rosa Sonne, Fadenkreuz, Gitterboden."""
    d.rectangle((x0, y0, x1, y1), fill=(70, 40, 120))
    w, h = x1 - x0, y1 - y0
    d.ellipse((x0 + w * 0.6, y0 + h * 0.12, x0 + w * 0.9, y0 + h * 0.42), fill=(255, 120, 190))
    pts = [(x0, y0 + h * 0.7)]
    for k in range(9):
        pts.append((x0 + w * (k + 0.5) / 9, y0 + h * (0.42 if k % 2 == 0 else 0.6)))
    pts += [(x1, y0 + h * 0.7), (x1, y0 + h * 0.75), (x0, y0 + h * 0.75)]
    d.polygon(pts, fill=(30, 22, 60))
    d.rectangle((x0, y0 + h * 0.75, x1, y1), fill=(16, 14, 40))
    for k in range(-6, 7):
        d.line((x0 + w / 2, y0 + h * 0.75, x0 + w / 2 + k * w / 5, y1), fill=CYAN, width=2)
    for k in range(4):
        yy = y0 + h * (0.78 + 0.06 * k * (k + 1) / 2)
        d.line((x0, yy, x1, yy), fill=CYAN, width=2)
    cx, cy = x0 + w * 0.5, y0 + h * 0.5
    d.ellipse((cx - 26, cy - 26, cx + 26, cy + 26), outline=(120, 255, 140), width=5)
    d.line((cx - 44, cy, cx - 14, cy), fill=(120, 255, 140), width=5)
    d.line((cx + 14, cy, cx + 44, cy), fill=(120, 255, 140), width=5)


def handy_powerbank():
    im = Image.new("RGB", (W, H), NACHT)
    d = ImageDraw.Draw(im)
    statusleiste(d, "4:12", blitz=True)
    sp = Image.new("RGB", (W - 60, 470))
    spiel(ImageDraw.Draw(sp), 0, 0, W - 61, 469)
    im.paste(sp, (30, 150))
    mitte(d, 690, "LÄDT ÜBER", 46, W, GRAU)
    mitte(d, 760, "POWERBANK", 84, W, GRUEN)
    mitte(d, 900, "Akku 100 %", 56, W, WEISS)
    im.save(os.path.join(A, "handy_powerbank.png"))


def handy_hotspot():
    im = Image.new("RGB", (W, H), NACHT)
    d = ImageDraw.Draw(im)
    statusleiste(d, "4:31", blitz=True, hotspot=True)
    cx, cy = W // 2, 470
    for r in (70, 140, 210):
        d.arc((cx - r, cy - r, cx + r, cy + r), 220, 320, fill=CYAN, width=28)
    d.ellipse((cx - 34, cy - 34, cx + 34, cy + 34), fill=CYAN)
    mitte(d, 600, "HOTSPOT", 96, W, WEISS)
    mitte(d, 715, "AN", 120, W, GRUEN)
    mitte(d, 900, "1 Gerät verbunden", 44, W, GRAU)
    im.save(os.path.join(A, "handy_hotspot.png"))


def handy_aus():
    Image.new("RGB", (W, H), (8, 8, 10)).save(os.path.join(A, "handy_aus.png"))


if __name__ == "__main__":
    handy_powerbank()
    handy_hotspot()
    handy_aus()
    print("ok")
