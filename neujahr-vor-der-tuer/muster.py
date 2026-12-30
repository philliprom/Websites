"""Eigene Bilder dieses Videos: Nachthimmel, Zettel vom neuen Jahr, Nebenkostenabrechnung → build/tex/*.png (die Tapeten und Ziegel macht bilder.py)"""
import os

import numpy as np
from PIL import Image, ImageDraw, ImageFont

HIER = os.path.dirname(os.path.abspath(__file__)); T = HIER + "/build/tex/"; ANTON, HAND, NUNITO = (HIER + "/assets/fonts/" + n for n in ("Anton-Regular.ttf", "Caveat.ttf", "Nunito-Black.ttf"))


def himmel():
    r = np.random.default_rng(5); W, H = 1024, 512; f = lambda h: np.array([int(h[i:i + 2], 16) for i in (1, 3, 5)], float); u, m, o = f("#5a5fae"), f("#2a2f78"), f("#10153f"); t = np.linspace(0, 1, H)[:, None, None]
    a = np.where(t < .55, o + (m - o) * (t / .55), m + (u - m) * ((t - .55) / .45)) * np.ones((H, W, 1)); im = np.zeros((H, W))
    for _ in range(420): im[r.integers(3, int(H * .72)), r.integers(3, W - 3)] = r.uniform(.35, 1)
    for _ in range(26): x, z = r.integers(3, W - 3), r.integers(3, int(H * .6)); im[z - 1:z + 2, x] = 1; im[z, x - 1:x + 2] = 1
    Image.fromarray(np.clip(a + im[..., None] * (255 - a) * .9, 0, 255).astype(np.uint8)).save(T + "himmel.png")


def schrift(p, g, fett=None):
    f = ImageFont.truetype(p, g)
    if fett: f.set_variation_by_axes([fett])
    return f


def zettel():
    r = np.random.default_rng(1); W, H = 900, 1120; a = np.full((H, W, 3), (255, 233, 130), float) + r.normal(0, 3, (H, W, 1)); a[:150] *= .955; im = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)); d = ImageDraw.Draw(im); b = (38, 52, 120)
    for y in range(250, H - 60, 118): d.line((40, y, W - 40, y + 3), fill=(222, 196, 96), width=4)
    d.text((78, 178), "Schade.", font=schrift(HAND, 190, 700), fill=b)
    for i, z in enumerate(("Im Auto war", "noch dein", "Lottogewinn.")): d.text((78 + 6 * i, 418 + 152 * i), z, font=schrift(HAND, 172, 700), fill=(196, 34, 40) if i == 2 else b)
    d.line((88, 895, 720, 884), fill=(196, 34, 40), width=9); d.text((470, 925), "– 2027", font=schrift(HAND, 150, 700), fill=b); im.save(T + "zettel.png")


def rechnung():
    r = np.random.default_rng(2); W, H = 640, 2400; a = np.full((H, W, 3), (250, 247, 238), float) + r.normal(0, 2.5, (H, W, 1)); im = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)); d = ImageDraw.Draw(im); k = (40, 42, 52); d.rectangle((0, 0, W, 120), fill=(196, 34, 40)); d.text((W / 2, 60), "NEBENKOSTEN", font=schrift(ANTON, 88), fill=(255, 246, 226), anchor="mm")
    P = (("HEIZUNG", "912,40"), ("WASSER", "388,10"), ("MÜLL", "214,75"), ("TREPPENLICHT", "96,20"), ("HAUSMEISTER", "340,00"), ("NOCHMAL MÜLL", "214,75"), ("LUFT", "61,90"), ("GRUNDLOS", "150,00")); y = 175
    for n, (z, e) in enumerate(P * 2): d.text((34, y), z, font=schrift(ANTON, 56), fill=k); d.text((W - 34, y), e, font=schrift(ANTON, 56), fill=k, anchor="ra"); d.line((34, y + 84, W - 34, y + 84), fill=(200, 196, 184), width=4); y += 112
    d.rectangle((20, y + 14, W - 20, y + 236), fill=(196, 34, 40)); d.text((W / 2, y + 70), "NACHZAHLUNG", font=schrift(ANTON, 74), fill=(255, 246, 226), anchor="mm"); d.text((W / 2, y + 170), "2.847,13 €", font=schrift(ANTON, 104), fill=(255, 226, 60), anchor="mm"); im.crop((0, 0, W, y + 260)).save(T + "rechnung.png"); print("Rechnung", (W, y + 260))


if __name__ == "__main__":
    os.makedirs(T, exist_ok=True); himmel(); zettel(); rechnung(); print("fertig")
