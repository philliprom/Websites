"""Muster und Tapeten (selbst gezeichnet) → build/tex/*.png"""
import math
import os
import random

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

HIER = os.path.dirname(os.path.abspath(__file__)); T = HIER + "/build/tex/"; ANTON = HIER + "/assets/fonts/Anton-Regular.ttf"


def koernig(im, a=5, s=1):
    r = np.random.default_rng(s); x = np.asarray(im.convert("RGB"), float); g = np.asarray(Image.fromarray((r.random((x.shape[0] // 4, x.shape[1] // 4)) * 255).astype(np.uint8)).resize(im.size, 3), float)[..., None] / 255 - .5
    return Image.fromarray(np.clip(x + g * a * 4 + r.normal(0, a * .4, x.shape), 0, 255).astype(np.uint8))


def tapete(datei, grund, linie, punkt, n=8):
    im = Image.new("RGB", (1024, 1024), grund); d = ImageDraw.Draw(im); w = 1024 / n
    for i in range(-1, n + 1):
        for j in range(-1, n + 1):
            x, y = (i + .5 * (j % 2)) * w + w / 2, j * w + w / 2; r = w * .5
            d.polygon([(x, y - r), (x + r * .62, y), (x, y + r), (x - r * .62, y)], outline=linie, width=5); q = w * .13; d.ellipse([x - q, y - q, x + q, y + q], fill=punkt)
            for a in range(6): b = a * math.pi / 3; d.ellipse([x + math.cos(b) * w * .23 - 5, y + math.sin(b) * w * .23 - 5, x + math.cos(b) * w * .23 + 5, y + math.sin(b) * w * .23 + 5], fill=linie)
    koernig(im, 4).save(T + datei)


def dielen(datei, farben, n=8, quer=False):
    R = random.Random(5); im = Image.new("RGB", (1024, 1024)); d = ImageDraw.Draw(im); w = 1024 // n
    for i in range(n):
        y = R.randrange(1024); s = [y, y + 380 + R.randrange(200)]
        for a, b in ((-600, s[0]), (s[0], s[1]), (s[1], 1700)):
            f = R.choice(farben); d.rectangle([i * w, a, (i + 1) * w - 1, b], fill=f); dk = tuple(int(c * .55) for c in Image.new("RGB", (1, 1), f).getpixel((0, 0)))
            for _ in range(12): x = i * w + R.randrange(6, w - 6); yy = R.randrange(max(0, a), max(1, min(1024, b)) + 1) if min(1024, b) > max(0, a) else 0; d.line([(x, yy), (x + R.randrange(-4, 5), yy + R.randrange(60, 220))], fill=tuple(int(c * .86) for c in Image.new("RGB", (1, 1), f).getpixel((0, 0))), width=3)
            d.line([(i * w, b), ((i + 1) * w, b)], fill=dk, width=5)
        d.line([(i * w, 0), (i * w, 1024)], fill=dk, width=6)
    im = koernig(im, 5); (im.rotate(90) if quer else im).save(T + datei)


def karo(datei, a, b, n=8):
    im = Image.new("RGB", (1024, 1024), a); x = np.asarray(im, float).copy(); f = np.array(Image.new("RGB", (1, 1), b).getpixel((0, 0)), float); w = 1024 // n
    st = (np.arange(1024) // (w // 2)) % 2 == 0; x[st] = x[st] * .5 + f * .5; x[:, st] = x[:, st] * .5 + f * .5; im = Image.fromarray(x.astype(np.uint8)); koernig(im, 6).save(T + datei)


def ziegel(datei, farben, fuge, reihen=12):
    R = random.Random(9); im = Image.new("RGB", (1024, 1024), fuge); d = ImageDraw.Draw(im); h = 1024 / reihen; b = 1024 / 6
    for j in range(reihen):
        for i in range(-1, 7):
            x = (i + .5 * (j % 2)) * b; R2 = random.Random((i % 6) * 100 + j); d.rounded_rectangle([x + 5, j * h + 5, x + b - 5, (j + 1) * h - 5], 10, fill=R2.choice(farben))
    koernig(im, 9).save(T + datei)


def beton(datei, grund, flecken=26, risse=5, s=3):
    R = random.Random(s); im = Image.new("RGB", (1024, 1024), grund); l = Image.new("L", im.size, 0); d = ImageDraw.Draw(l)
    for _ in range(flecken): x, y, r = R.randrange(1024), R.randrange(1024), R.randrange(40, 190); d.ellipse([x - r, y - r * .7, x + r, y + r * .7], fill=R.randrange(18, 60))
    im = Image.composite(Image.new("RGB", im.size, tuple(int(c * .62) for c in im.getpixel((0, 0)))), im, l.filter(ImageFilter.GaussianBlur(38))); d = ImageDraw.Draw(im); dk = tuple(int(c * .55) for c in im.getpixel((5, 5)))
    for _ in range(risse):
        x, y = R.randrange(1024), R.randrange(1024)
        for _ in range(9): x2, y2 = x + R.randrange(-34, 35), y + R.randrange(16, 46); d.line([(x, y), (x2, y2)], fill=dk, width=3); x, y = x2, y2
    koernig(im, 9, s).save(T + datei)


def panel(datei, a, b, c):
    im = Image.new("RGB", (1024, 1024), a); d = ImageDraw.Draw(im)
    for i in range(3):
        for j in range(2):
            x, y = i * 341, j * 512; d.rounded_rectangle([x + 30, y + 30, x + 311, y + 482], 14, fill=b, outline=c, width=9); d.rounded_rectangle([x + 62, y + 62, x + 279, y + 450], 10, outline=c, width=5)
    x = np.asarray(im, float); y = np.sin(np.arange(1024)[:, None] * .02 + np.random.default_rng(1).normal(0, 1, (1, 1024)).cumsum(1) * .12) * 5; Image.fromarray(np.clip(x + y[..., None], 0, 255).astype(np.uint8)).save(T + datei)


def pulli(datei):
    """Bernds Silvesterpullover: Zickzack, Sterne und kleine Pfännchen"""
    im = Image.new("RGB", (512, 1024), "#c23a2e"); d = ImageDraw.Draw(im); W, Y, S = "#f3ead7", "#f7c63c", "#23262c"
    def zick(y, f, h=26, n=8):
        w = 512 / n
        for i in range(n): d.line([(i * w, y + h), (i * w + w / 2, y), ((i + 1) * w, y + h)], fill=f, width=15)
    zick(610, W); zick(655, Y); zick(330, W); zick(290, Y)
    for i in range(2):                                                           # Pfännchen
        x = 128 + 256 * i; d.rounded_rectangle([x - 62, 420, x + 62, 520], 16, fill=S); d.rounded_rectangle([x - 48, 432, x + 48, 508], 12, fill=Y); d.rounded_rectangle([x - 13, 520, x + 13, 588], 10, fill=S)
        for a, b in ((-24, 452), (14, 470), (-8, 490), (28, 446)): d.ellipse([x + a - 9, b - 9, x + a + 9, b + 9], fill="#e0861f")
        x = 256 * i
        for a in range(3):                                                       # Sterne
            c = a * math.pi / 3
            for xx in (x, x + 512): d.line([(xx + math.cos(c) * 44, 470 + math.sin(c) * 44), (xx - math.cos(c) * 44, 470 - math.sin(c) * 44)], fill=W, width=12)
    for y in (750, 800, 170, 220): 
        for i in range(8): d.ellipse([i * 64 + 22, y, i * 64 + 42, y + 20], fill=W)
    im.transpose(Image.FLIP_TOP_BOTTOM).transpose(Image.FLIP_TOP_BOTTOM).save(T + datei)


def nacht(datei, w=1024, h=1024):
    R = random.Random(3); a = np.linspace(0, 1, h)[:, None, None]; im = Image.fromarray((np.array([18, 26, 66]) * (1 - a) + np.array([74, 84, 148]) * a).repeat(w, 1).astype(np.uint8)); d = ImageDraw.Draw(im)
    for _ in range(90): x, y = R.randrange(w), R.randrange(int(h * .6)); r = R.choice((1, 1, 2, 3)); d.ellipse([x - r, y - r, x + r, y + r], fill=(220, 226, 255))
    x = -20
    while x < w:
        b, hh = R.randrange(90, 190), R.randrange(170, 420); d.rectangle([x, h - hh, x + b, h], fill=(22, 24, 52)); d.polygon([(x - 8, h - hh), (x + b / 2, h - hh - 70), (x + b + 8, h - hh)], fill=(210, 220, 245))
        for i in range(int(b // 40)):
            for j in range(int(hh // 62)):
                if R.random() < .62: d.rectangle([x + 14 + i * 40, h - hh + 22 + j * 62, x + 36 + i * 40, h - hh + 54 + j * 62], fill=R.choice(((255, 214, 120), (255, 190, 96), (120, 110, 130))))
        x += b + R.randrange(4, 18)
    im.save(T + datei)


def teppich(datei):
    im = Image.new("RGB", (1024, 1024), "#8d2f3b"); d = ImageDraw.Draw(im)
    for k, f in ((40, "#e9c46a"), (70, "#8d2f3b"), (100, "#2f5d62"), (170, "#8d2f3b"), (190, "#e9c46a"), (205, "#8d2f3b")): d.rounded_rectangle([k, k, 1024 - k, 1024 - k], 30, fill=f)
    for i in range(5):
        for j in range(5): x, y = 290 + i * 111, 290 + j * 111; f = "#e9c46a" if (i + j) % 2 else "#2f8f86"; d.polygon([(x, y - 44), (x + 44, y), (x, y + 44), (x - 44, y)], fill=f); d.ellipse([x - 13, y - 13, x + 13, y + 13], fill="#8d2f3b")
    koernig(im, 8).save(T + datei)


def fahndung(datei, titel, art):
    """Zettel für die Pinnwand im Verhörraum"""
    im = Image.new("RGB", (512, 640), "#f4ecd8"); d = ImageDraw.Draw(im); f = ImageFont.truetype(ANTON, 88); w = d.textlength(titel, font=f); d.text((256 - w / 2, 508), titel, font=f, fill="#1c1c1c"); d.rectangle([36, 36, 476, 490], fill="#cfd8d6")
    if art == "pfanne": d.rounded_rectangle([110, 110, 402, 330], 34, fill="#26262a"); d.rounded_rectangle([138, 134, 374, 306], 26, fill="#f7b92e"); d.rounded_rectangle([232, 330, 280, 470], 22, fill="#c8322b")
    if art == "kaese": d.polygon([(90, 330), (420, 200), (420, 380), (90, 400)], fill="#f7c63c"); d.polygon([(90, 330), (420, 200), (350, 160), (110, 280)], fill="#ffdc7a"); [d.ellipse([x - r, y - r, x + r, y + r], fill="#d99a1c") for x, y, r in ((180, 352, 22), (270, 320, 28), (360, 330, 18))]
    if art == "mais": d.ellipse([190, 80, 322, 440], fill="#ffd23a"); [d.line([(196, y), (316, y)], fill="#d9a51c", width=5) for y in range(120, 420, 26)]; [d.line([(x, 90), (x, 430)], fill="#d9a51c", width=5) for x in (222, 256, 290)]; d.polygon([(256, 470), (150, 250), (200, 440)], fill="#5aa844"); d.polygon([(256, 470), (362, 250), (312, 440)], fill="#5aa844")
    if art == "ananas":
        l = Image.new("RGB", im.size, "#e9a92c"); m = Image.new("L", im.size, 0); e = ImageDraw.Draw(l); ImageDraw.Draw(m).ellipse([166, 180, 346, 460], fill=255)
        for k in range(-120, 220, 46): e.line([(150 + k, 180), (290 + k, 470)], fill="#a86a14", width=6); e.line([(360 - k, 180), (220 - k, 470)], fill="#a86a14", width=6)
        im.paste(l, (0, 0), m); [d.polygon([(256 + x * .3, 190), (256 + x, 60 + abs(x) * .5), (256 + x * .3 + 26, 190)], fill="#3f8f3c") for x in (-90, -50, 0, 50, 90)]
    if art == "frage": f2 = ImageFont.truetype(ANTON, 380); d.text((256 - d.textlength("?", font=f2) / 2, -20), "?", font=f2, fill="#c2281f")
    koernig(im, 4).save(T + datei)


def tag(datei, w=1024, h=1024):
    """verschneite Stadt am Tag"""
    R = random.Random(5); a = np.linspace(0, 1, h)[:, None, None]; im = Image.fromarray((np.array([150, 186, 226]) * (1 - a) + np.array([222, 234, 246]) * a).repeat(w, 1).astype(np.uint8)); d = ImageDraw.Draw(im); x = -20
    for k in range(7): cx, cy = R.randrange(w), R.randrange(60, 420); [d.ellipse([cx + i * 34 - 40, cy - 22 - 14 * (i % 2), cx + i * 34 + 40, cy + 26], fill=(244, 248, 253)) for i in range(4)]
    while x < w:
        b, hh = R.randrange(90, 190), R.randrange(190, 470); f = R.choice(((196, 142, 118), (212, 190, 152), (150, 166, 178), (188, 120, 104))); d.rectangle([x, h - hh, x + b, h], fill=f); d.polygon([(x - 8, h - hh), (x + b / 2, h - hh - 70), (x + b + 8, h - hh)], fill=(250, 252, 255))
        for i in range(int(b // 40)):
            for j in range(int(hh // 62)): d.rectangle([x + 14 + i * 40, h - hh + 22 + j * 62, x + 36 + i * 40, h - hh + 54 + j * 62], fill=R.choice(((92, 112, 138), (112, 134, 160), (255, 226, 160))))
        x += b + R.randrange(4, 18)
    im.save(T + datei)


if __name__ == "__main__":
    os.makedirs(T, exist_ok=True)
    tapete("tapete.png", "#2d6a70", "#3f858a", "#d9a441"); dielen("dielen.png", ["#a8703e", "#b47a45", "#9c6638", "#ad7440"]); karo("karo.png", "#f7f0e2", "#c23a2e", 10); ziegel("ziegel.png", ["#a4553f", "#94493a", "#b0604a", "#8b4436", "#9e5040"], "#cbbfb0"); ziegel("ziegel_grau.png", ["#8d9298", "#838890", "#969ba1", "#7b8088"], "#6a6f76")
    beton("beton.png", "#8fa09c"); beton("beton_zelle.png", "#b9b4a4", s=8, risse=8); ziegel("sandstein.png", ["#d9cbb0", "#d2c3a6", "#dfd2ba", "#cdbd9f"], "#b3a489", 7); panel("panel.png", "#7a4a2a", "#8a5632", "#5e371e"); pulli("pulli.png"); nacht("nacht.png"); teppich("teppich.png"); dielen("parkett.png", ["#8f5c34", "#9a6539", "#83532e"], 10)
    for a, b in (("pfanne", "BERNDS"), ("kaese", "KÄSE?"), ("mais", "MAIS?"), ("ananas", "ANANAS?"), ("frage", "WARUM?")): fahndung(f"zettel_{a}.png", b, a)
    tapete("tapete2.png", "#4b3560", "#5d4474", "#e0a24a"); tag("tag.png"); karo("decke.png", "#2f7f8f", "#f0b93a", 6)
    print("fertig")
