"""Bilder für „Neujahrsmorgen“: Plakat GUTEN RUTSCH!, Zettel GESCHLOSSEN, Schild Sackgasse, ausgeschaltetes Kioskschild,
Böllerfetzen mit Aufdruck, Handybild „Mama ruft …“. Start: python3 tex_neujahr.py"""
import math
import os
import random

from PIL import Image, ImageDraw, ImageEnhance, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
A = os.path.join(HERE, "assets")
NUN = os.path.join(A, "fonts", "Nunito-Black.ttf")
MARK = os.path.join(A, "fonts", "PermanentMarker.woff")
OSW = os.path.join(A, "fonts", "Oswald-Bold.woff")


def F(p, s):
    return ImageFont.truetype(p, s)


def mitte(d, x, y, t, f, fill, **kw):
    d.text((x, y), t, font=f, fill=fill, anchor="mm", **kw)


def kleeblatt(d, x, y, r, w=0.0):
    for k in range(4):
        a = math.pi / 4 + k * math.pi / 2 + w
        cx, cy = x + r * 0.72 * math.cos(a), y + r * 0.72 * math.sin(a)
        d.ellipse([cx - r * 0.62, cy - r * 0.62, cx + r * 0.62, cy + r * 0.62], fill="#3a9a4a")
    d.line([x, y, x + r * 0.4, y + r * 2.0], fill="#2f7d3c", width=max(3, int(r * 0.18)))


def rakete(d, x, y, s, farbe):
    d.line([x, y, x, y + 3.2 * s], fill="#b98a4a", width=int(s * 0.25))
    d.rectangle([x - s * 0.5, y - s * 1.6, x + s * 0.5, y + s * 0.6], fill=farbe, outline="#2b2624", width=int(s * 0.12))
    d.polygon([(x - s * 0.75, y - s * 1.6), (x + s * 0.75, y - s * 1.6), (x, y - s * 2.7)], fill="#ffd23f", outline="#2b2624")
    for k in range(7):
        a = math.radians(-160 + k * 23)
        d.line([x + s * 1.2 * math.cos(a), y - s * 3.2 + s * 1.2 * math.sin(a), x + s * 2.4 * math.cos(a), y - s * 3.2 + s * 2.4 * math.sin(a)],
               fill=("#e8483f", "#3aa0e0", "#ffd23f")[k % 3], width=int(s * 0.22))


def plakat():
    im = Image.new("RGB", (1120, 1460), "#fbf7ea")
    d = ImageDraw.Draw(im)
    d.rectangle([24, 24, 1095, 1435], outline="#d8343f", width=14)
    mitte(d, 560, 300, "GUTEN", F(MARK, 270), "#d8343f")
    mitte(d, 560, 620, "RUTSCH!", F(MARK, 250), "#d8343f")
    d.line([150, 770, 970, 745], fill="#2b2624", width=12)
    mitte(d, 560, 1290, "Euer Kiosk", F(MARK, 120), "#2b2d33")
    rakete(d, 270, 1010, 46, "#3aa0e0")
    kleeblatt(d, 850, 965, 78)
    # Glücksschwein
    x, y = 560, 1030
    d.ellipse([x - 130, y - 95, x + 130, y + 95], fill="#ff9fb8", outline="#2b2624", width=8)
    d.ellipse([x + 70, y - 100, x + 200, y + 30], fill="#ff9fb8", outline="#2b2624", width=8)
    d.ellipse([x + 140, y - 60, x + 215, y - 5], fill="#ff7fa0", outline="#2b2624", width=6)
    for dx in (160, 185):
        d.ellipse([x + dx, y - 42, x + dx + 10, y - 26], fill="#2b2624")
    d.ellipse([x + 105, y - 78, x + 121, y - 60], fill="#2b2624")
    for dx in (-90, -40, 40, 85):
        d.rectangle([x + dx, y + 80, x + dx + 26, y + 128], fill="#ff9fb8", outline="#2b2624", width=6)
    im.save(os.path.join(A, "guten_rutsch.png"))


def zettel():
    im = Image.new("RGB", (1040, 800), "#c49a62")
    d = ImageDraw.Draw(im)
    rnd = random.Random(2)
    for _ in range(60):
        y = rnd.randrange(800)
        d.line([0, y, 1040, y + rnd.randrange(-6, 6)], fill="#bb9058", width=3)
    mitte(d, 520, 140, "1. JANUAR:", F(MARK, 130), "#23211f")
    mitte(d, 520, 370, "ZU!", F(MARK, 270), "#c4232e")
    mitte(d, 520, 600, "FROHES NEUES", F(MARK, 118), "#23211f")
    mitte(d, 520, 720, "Euer Kiosk", F(MARK, 74), "#23211f")
    im.save(os.path.join(A, "geschlossen.png"))


def sackgasse():
    im = Image.new("RGB", (800, 800), "#1f5fb0")
    d = ImageDraw.Draw(im)
    d.rectangle([18, 18, 781, 781], outline="#f6f6f2", width=16)
    d.rectangle([340, 250, 460, 710], fill="#f6f6f2")
    d.rectangle([170, 130, 630, 262], fill="#d8343f")
    d.rectangle([170, 130, 630, 262], outline="#f6f6f2", width=12)
    im.save(os.path.join(A, "sackgasse.png"))


def kioskschild():
    im = Image.open(os.path.join(A, "kiosk_schild.png")).convert("RGB")
    im = ImageEnhance.Color(im).enhance(0.45)
    im = ImageEnhance.Brightness(im).enhance(0.62)
    im.save(os.path.join(A, "kiosk_schild_aus.png"))


def fetzen():
    """Roter Papierfetzen mit Aufdruck (abgerissene Ränder als weiße Zacken)."""
    im = Image.new("RGB", (900, 620), "#d8343f")
    d = ImageDraw.Draw(im)
    rnd = random.Random(5)
    mitte(d, 450, 210, "KNALLER", F(NUN, 178), "#ffd23f", stroke_width=8, stroke_fill="#7a1220")
    mitte(d, 450, 400, "100 STÜCK", F(NUN, 108), "#fbfaf4")
    for k in range(8):
        a = k * math.pi / 4
        d.line([450, 530, 450 + 60 * math.cos(a), 530 + 60 * math.sin(a)], fill="#ffd23f", width=14)
    for seite in range(4):
        n = 26
        for k in range(n):
            u, v = k / n, (k + 1) / n
            t = rnd.randrange(14, 46)
            if seite == 0:
                p = [(900 * u, 0), (900 * v, 0), (900 * (u + v) / 2, t)]
            elif seite == 1:
                p = [(900 * u, 620), (900 * v, 620), (900 * (u + v) / 2, 620 - t)]
            elif seite == 2:
                p = [(0, 620 * u), (0, 620 * v), (t, 620 * (u + v) / 2)]
            else:
                p = [(900, 620 * u), (900, 620 * v), (900 - t, 620 * (u + v) / 2)]
            d.polygon(p, fill="#f3e3d8")
    im.save(os.path.join(A, "knallerfetzen.png"))


def handy_ruft():
    """Handybild: Videoanruf an Mama (wählt)."""
    im = Image.new("RGB", (660, 1380), "#17212e")
    d = ImageDraw.Draw(im)
    for y in range(1380):
        u = y / 1380
        d.line([0, y, 660, y], fill=(int(36 + 30 * u), int(48 + 20 * u), int(84 + 40 * (1 - u))))
    d.ellipse([170, 260, 490, 580], fill="#f2a2c0", outline="#fbfaf4", width=12)
    mitte(d, 330, 420, "M", F(NUN, 210), "#fbfaf4")
    mitte(d, 330, 690, "MAMA", F(NUN, 130), "#fbfaf4")
    mitte(d, 330, 800, "Videoanruf …", F(NUN, 58), "#c9d6e6")
    d.ellipse([250, 1090, 410, 1250], fill="#e0353f")
    d.rounded_rectangle([285, 1155, 375, 1187], 14, fill="#fbfaf4")
    im.save(os.path.join(A, "handy_mama_ruft.png"))


if __name__ == "__main__":
    plakat(), zettel(), sackgasse(), kioskschild(), fetzen(), handy_ruft()
    print("Bilder fertig")
