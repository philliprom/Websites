"""Hintergrundbilder (16:9, 1920×1080) für ALTE AKTEN: prozedural gezeichnet, einfarbig, später rot getönt.

Jede Szene liefert ein Graubild (float32, 0..1). Keine Fotos, keine fremden Bilder: Silhouetten, Nebel, Licht, Texturen.
  vx/bin/python szenen.py bogen build/szenen.jpg     Kontaktbogen aller Szenen
"""
import math
import os
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy.ndimage import gaussian_filter

HERE = os.path.dirname(os.path.abspath(__file__))
W, H = 1920, 1080
FONTS = os.path.join(HERE, "assets", "fonts")


def font(name, size):
    pfad = {"anton": os.path.join(FONTS, "Anton-Regular.ttf"),
            "schreib": os.path.join(FONTS, "SpecialElite-Regular.ttf"),
            "fraktur": os.path.join(FONTS, "UnifrakturMaguntia-Book.ttf"),
            "serif": "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf",
            "serif_b": "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf",
            "mono": "/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf"}[name]
    return ImageFont.truetype(pfad, size)


# ---------------------------------------------------------------- Grundbausteine
def wolke(h, w, zelle, seed, oktaven=4):
    """Weiches Rauschen 0..1 (Nebel, Flecken)."""
    rng = np.random.default_rng(seed)
    out = np.zeros((h, w), np.float32)
    amp, tot = 1.0, 0.0
    for _ in range(oktaven):
        gh, gw = max(2, int(h / zelle) + 2), max(2, int(w / zelle) + 2)
        g = rng.random((gh, gw)).astype(np.float32)
        out += amp * np.asarray(Image.fromarray(g, mode="F").resize((w, h), Image.BICUBIC))
        tot += amp
        amp *= 0.5
        zelle = max(2.0, zelle / 2)
    out /= tot
    return (out - out.min()) / (np.ptp(out) + 1e-6)


def leuchten(cx, cy, r, h=H, w=W, sx=1.0):
    y, x = np.ogrid[:h, :w]
    return np.exp(-(((x - cx) / sx) ** 2 + (y - cy) ** 2) / (r * r)).astype(np.float32)


def verlauf(oben, unten, h=H, w=W):
    return np.repeat(np.linspace(oben, unten, h, dtype=np.float32)[:, None], w, 1)


def maske(zeichne, h=H, w=W, weich=0.0):
    """Zeichenfunktion d(ImageDraw) -> Maske 0..1."""
    im = Image.new("L", (w, h), 0)
    zeichne(ImageDraw.Draw(im))
    m = np.asarray(im, dtype=np.float32) / 255
    return gaussian_filter(m, weich) if weich > 0 else m


def auf(bild, m, wert):
    """Fläche mit Maske m auf Wert (Zahl oder Array) setzen."""
    return bild * (1 - m) + np.asarray(wert, np.float32) * m


def strahlen(ox, oy, winkel, breite, n, seed, laenge=1800):
    """Lichtstrahlen (Gottesstrahlen) von (ox, oy) in Richtung winkel (Grad, 90 = nach unten)."""
    rng = np.random.default_rng(seed)

    def z(d):
        for _ in range(n):
            a = math.radians(winkel + rng.uniform(-breite, breite))
            b = math.radians(rng.uniform(0.6, 2.2))
            p1 = (ox + laenge * math.cos(a - b), oy + laenge * math.sin(a - b))
            p2 = (ox + laenge * math.cos(a + b), oy + laenge * math.sin(a + b))
            d.polygon([(ox, oy), p1, p2], fill=int(rng.uniform(40, 110)))
    m = maske(z, weich=14)
    y, x = np.ogrid[:H, :W]
    abfall = np.exp(-np.hypot(x - ox, y - oy) / 900)
    return m * abfall


def ziegel(h, w, bw, bh, seed, fuge=0.35):
    rng = np.random.default_rng(seed)
    out = np.zeros((h, w), np.float32)
    for r in range(h // bh + 1):
        off = (bw // 2) * (r % 2)
        for c in range(-1, w // bw + 2):
            x0, y0 = c * bw + off, r * bh
            out[y0 + 2:y0 + bh - 1, max(0, x0 + 2):max(0, min(w, x0 + bw - 1))] = rng.uniform(0.75, 1.0)
    out[out == 0] = fuge
    return out * (0.85 + 0.15 * wolke(h, w, 60, seed + 1, 3))


def papier(h, w, seed, hell=0.88):
    rng = np.random.default_rng(seed)
    p = hell - 0.10 * wolke(h, w, 220, seed, 4) - 0.05 * wolke(h, w, 18, seed + 3, 2)
    fasern = gaussian_filter(rng.random((h, w)).astype(np.float32), (0.6, 6)) - 0.5
    p += 0.06 * fasern
    y, x = np.ogrid[:h, :w]
    rand = np.minimum(np.minimum(x, w - 1 - x), np.minimum(y, h - 1 - y)).astype(np.float32)
    p -= 0.18 * np.exp(-rand / 40)
    return np.clip(p, 0, 1)


# ---------------------------------------------------------------- Figuren (Silhouetten)
def soldat(d, x, y, s, wert=255, gewehr=True):
    """Soldat mit Pickelhaube von vorn, Fußpunkt (x, y), Höhe s."""
    k = s / 100.0
    d.ellipse([x - 7 * k, y - 92 * k, x + 7 * k, y - 78 * k], fill=wert)              # Kopf
    d.chord([x - 9 * k, y - 99 * k, x + 9 * k, y - 83 * k], 180, 360, fill=wert)      # Helmglocke
    d.polygon([(x - 1.5 * k, y - 99 * k), (x + 1.5 * k, y - 99 * k), (x, y - 108 * k)], fill=wert)  # Spitze
    d.polygon([(x - 12 * k, y - 76 * k), (x + 12 * k, y - 76 * k), (x + 15 * k, y - 38 * k),
               (x + 13 * k, y - 22 * k), (x - 13 * k, y - 22 * k), (x - 15 * k, y - 38 * k)], fill=wert)  # Rock
    d.polygon([(x - 11 * k, y - 23 * k), (x - 2 * k, y - 23 * k), (x - 3 * k, y), (x - 10 * k, y)], fill=wert)
    d.polygon([(x + 2 * k, y - 23 * k), (x + 11 * k, y - 23 * k), (x + 10 * k, y), (x + 3 * k, y)], fill=wert)
    d.polygon([(x - 15 * k, y - 72 * k), (x - 12 * k, y - 72 * k), (x - 16 * k, y - 40 * k), (x - 19 * k, y - 41 * k)],
              fill=wert)
    d.polygon([(x + 12 * k, y - 72 * k), (x + 15 * k, y - 72 * k), (x + 19 * k, y - 41 * k), (x + 16 * k, y - 40 * k)],
              fill=wert)
    if gewehr:
        d.line([(x + 17 * k, y - 44 * k), (x + 21 * k, y - 118 * k)], fill=wert, width=max(2, int(3 * k)))


def hauptmann(d, x, y, s, wert=255, saebel=True):
    """Mann im langen Mantel mit Schirmmütze, Fußpunkt (x, y), Höhe s."""
    k = s / 100.0
    d.ellipse([x - 7 * k, y - 93 * k, x + 7 * k, y - 79 * k], fill=wert)
    d.polygon([(x - 10 * k, y - 92 * k), (x + 10 * k, y - 92 * k), (x + 8 * k, y - 99 * k), (x - 8 * k, y - 99 * k)],
              fill=wert)                                                                   # Mütze
    d.polygon([(x - 13 * k, y - 91 * k), (x + 6 * k, y - 91 * k), (x + 6 * k, y - 89 * k), (x - 14 * k, y - 88 * k)],
              fill=wert)                                                                   # Schirm
    d.polygon([(x - 13 * k, y - 77 * k), (x + 13 * k, y - 77 * k), (x + 17 * k, y - 40 * k), (x + 20 * k, y - 6 * k),
               (x - 20 * k, y - 6 * k), (x - 17 * k, y - 40 * k)], fill=wert)              # Mantel bis unten
    d.polygon([(x - 9 * k, y - 7 * k), (x - 3 * k, y - 7 * k), (x - 3 * k, y), (x - 10 * k, y)], fill=wert)
    d.polygon([(x + 3 * k, y - 7 * k), (x + 9 * k, y - 7 * k), (x + 10 * k, y), (x + 3 * k, y)], fill=wert)
    if saebel:
        d.line([(x - 14 * k, y - 45 * k), (x - 24 * k, y - 4 * k)], fill=wert, width=max(2, int(2.5 * k)))


def kopf_profil(d, x, y, s, wert=255):
    """Kopf und Schultern im Profil mit Schnurrbart-Andeutung (Silhouette), Mitte unten (x, y), Höhe s."""
    k = s / 100.0
    pts = [(-30, 0), (-28, -18), (-14, -26), (-12, -36), (-18, -44), (-19, -60), (-14, -76), (-2, -84), (12, -82),
           (20, -74), (22, -64), (26, -58), (22, -54), (24, -50), (19, -47), (20, -42), (14, -40), (12, -34),
           (16, -28), (34, -20), (38, 0)]
    d.polygon([(x + px * k, y + py * k) for px, py in pts], fill=wert)


def kopf_front(d, x, y, s, wert=255):
    """Brustbild von vorn mit Schirmmütze (Silhouette), Mitte unten (x, y), Höhe s."""
    k = s / 100.0
    d.pieslice([x - 50 * k, y - 42 * k, x + 50 * k, y + 42 * k], 180, 360, fill=wert)       # Schultern
    d.rectangle([x - 10 * k, y - 56 * k, x + 10 * k, y - 34 * k], fill=wert)              # Hals
    d.ellipse([x - 17 * k, y - 90 * k, x + 17 * k, y - 48 * k], fill=wert)                 # Kopf
    d.ellipse([x - 21 * k, y - 75 * k, x - 13 * k, y - 62 * k], fill=wert)                 # Ohren
    d.ellipse([x + 13 * k, y - 75 * k, x + 21 * k, y - 62 * k], fill=wert)
    d.polygon([(x - 19 * k, y - 85 * k), (x + 19 * k, y - 85 * k), (x + 25 * k, y - 98 * k),
               (x - 25 * k, y - 98 * k)], fill=wert)                                         # Mütze
    d.chord([x - 21 * k, y - 89 * k, x + 21 * k, y - 77 * k], 0, 180, fill=wert)           # Schirm


def lok(d, x, y, s, wert=255):
    """Dampflok von der Seite, Mitte unten (x, y), Länge s."""
    k = s / 100.0
    d.rectangle([x - 50 * k, y - 22 * k, x + 18 * k, y - 8 * k], fill=wert)            # Rahmen
    d.rounded_rectangle([x - 46 * k, y - 38 * k, x + 14 * k, y - 18 * k], 9 * k, fill=wert)  # Kessel
    d.rectangle([x + 12 * k, y - 50 * k, x + 38 * k, y - 8 * k], fill=wert)            # Führerhaus
    d.rectangle([x + 9 * k, y - 54 * k, x + 41 * k, y - 50 * k], fill=wert)
    d.rectangle([x - 38 * k, y - 56 * k, x - 31 * k, y - 36 * k], fill=wert)           # Schornstein
    d.rectangle([x - 40 * k, y - 59 * k, x - 29 * k, y - 55 * k], fill=wert)
    d.chord([x - 18 * k, y - 45 * k, x - 8 * k, y - 33 * k], 180, 360, fill=wert)      # Dom
    d.polygon([(x - 50 * k, y - 8 * k), (x - 58 * k, y), (x - 50 * k, y)], fill=wert)  # Räumer
    for cx in (-38, -22, -6, 26):
        r = 7 * k if cx != 26 else 6 * k
        d.ellipse([x + cx * k - r, y - r - 1, x + cx * k + r, y + r - 1], fill=wert)


# ---------------------------------------------------------------- Szenen
def gasse(seed=1, figur=True, soldaten=0, licht=1.0):
    vx, vy = 960, 470
    b = verlauf(0.04, 0.22) + 0.35 * leuchten(vx, vy + 20, 260, sx=2.2) * licht
    # Häuserfronten links und rechts (Fluchtpunkt-Perspektive)
    for seite in (-1, 1):
        def front(d, seite=seite):
            xa, xb = (0, 840) if seite < 0 else (W, 1080)
            d.polygon([(xa, -60), (xb, 330), (xb, 545), (xa, 1010)], fill=255)
        m = maske(front)
        b = auf(b, m, 0.07 + 0.03 * wolke(H, W, 90, seed + seite, 3))
        rng = np.random.default_rng(seed + 10 + seite)
        # Fenster
        fenster = np.zeros((H, W), np.float32)

        def fz(d, seite=seite):
            xa, xb = (0, 840) if seite < 0 else (W, 1080)
            for i in range(14):
                u0 = 1 - (1 - i / 14) ** 0.55
                u1 = 1 - (1 - (i + 0.45) / 14) ** 0.55
                for j in range(4):
                    v0, v1 = 0.12 + j * 0.2, 0.12 + j * 0.2 + 0.11
                    pts = []
                    for u, v in ((u0, v0), (u1, v0), (u1, v1), (u0, v1)):
                        xx = xa + (xb - xa) * u
                        top = -60 + (330 + 60) * u
                        bot = 1010 + (545 - 1010) * u
                        pts.append((xx, top + (bot - top) * v))
                    if rng.random() < 0.38:
                        d.polygon(pts, fill=int(255 * rng.uniform(0.55, 1.0)))
                    else:
                        d.polygon(pts, fill=18)
        fenster = maske(fz)
        b = np.maximum(b, fenster * 0.85)
        b += gaussian_filter(fenster, 18) * 0.35
    # Straße mit Pflaster
    def strasse(d):
        d.polygon([(0, 1010), (840, 545), (1080, 545), (W, 1010), (W, H), (0, H)], fill=255)
    m = maske(strasse)
    b = auf(b, m, 0.10)
    pfl = np.zeros((H, W), np.float32)
    rng = np.random.default_rng(seed + 5)

    def steine(d):
        y = 552.0
        z = 1.0
        while y < H:
            z += 0.22
            hoehe = 4 + 2.6 * z
            breite = 9 + 7 * z
            xl = vx - (y - vy) * 1.65
            x = xl + rng.uniform(0, breite)
            while x < W - xl + breite:
                d.ellipse([x, y, x + breite * rng.uniform(0.8, 1.0), y + hoehe * 0.85], fill=int(rng.uniform(60, 140)))
                x += breite
            y += hoehe
    pfl = maske(steine) * m
    b += pfl * 0.18
    # Laternen
    lam = np.zeros((H, W), np.float32)

    def laternen(d):
        for i, u in enumerate((0.25, 0.5, 0.68, 0.8)):
            for seite in (-1, 1):
                xb = vx + seite * (W / 2 - 40) * (1 - u) ** 1.4
                yb = vy + 560 * (1 - u) ** 1.4 + 20
                hh = 330 * (1 - u) ** 1.4 + 25
                d.line([(xb, yb), (xb, yb - hh)], fill=40, width=max(2, int(9 * (1 - u))))
    lam = maske(laternen)
    b = auf(b, lam > 0.1, 0.03)
    for u in (0.25, 0.5, 0.68, 0.8):
        for seite in (-1, 1):
            xb = vx + seite * (W / 2 - 40) * (1 - u) ** 1.4
            yb = vy + 560 * (1 - u) ** 1.4 + 20 - (330 * (1 - u) ** 1.4 + 25)
            r = 60 * (1 - u) + 10
            b += 0.95 * leuchten(xb, yb, r * 0.35) + 0.30 * leuchten(xb, yb, r * 2.2)
            b += 0.12 * leuchten(xb, 1000 - (1000 - yb) * 0.15, r * 0.8, sx=0.35) * licht   # Spiegelung nasses Pflaster
    if soldaten:
        b += 0.55 * leuchten(vx, 610, 330, sx=2.6) + 0.25 * wolke(H, W, 120, seed + 8, 3) * leuchten(vx, 600, 420, sx=2)
        def trupp(d):
            for r, (yy, ss) in enumerate(((820, 330), (735, 250))):
                for i in range(5):
                    soldat(d, vx - 2 * ss * 0.55 + i * ss * 0.55 + (r * ss * 0.27), yy, ss)
        m = maske(trupp)
        b = auf(b, m, 0.0)
    if figur:
        b += 0.45 * leuchten(930, 560, 150, sx=1.5)
        m = maske(lambda d: hauptmann(d, 930, 640, 170))
        b = auf(b, m, 0.0)
    nebel = wolke(H, W, 260, seed + 7, 4)
    b += 0.22 * nebel * np.exp(-((np.arange(H)[:, None] - 560) / 260) ** 2)
    return np.clip(b, 0, 1)


def soldaten(seed=2):
    return gasse(seed, figur=False, soldaten=1, licht=1.4)


def rathaus(seed=3, wachen=True, denkmal=False):
    b = verlauf(0.02, 0.16) + 0.5 * leuchten(960, 120, 300, sx=1.6)
    z = ziegel(H, W, 46, 18, seed)

    def bau(d):
        d.rectangle([220, 430, 1700, 1000], fill=255)
        for gx in (330, 960, 1590):                          # Staffelgiebel
            stufen = 5
            for i in range(stufen):
                bw = 240 - i * 44
                d.rectangle([gx - bw / 2, 430 - (i + 1) * 46, gx + bw / 2, 430 - i * 46], fill=255)
        d.rectangle([880, 90, 1040, 430], fill=255)            # Turm
        d.polygon([(870, 95), (1050, 95), (960, -40)], fill=255)
    m = maske(bau)
    b = auf(b, m, 0.17 * z + 0.03)

    def fenster(d):
        for reihe, (y0, hh) in enumerate(((500, 120), (690, 120))):
            for i in range(12):
                x0 = 270 + i * 118
                if 870 < x0 + 30 < 1050 and reihe == 1:
                    continue
                d.rectangle([x0, y0 + 25, x0 + 56, y0 + hh], fill=255)
                d.pieslice([x0, y0, x0 + 56, y0 + 50], 180, 360, fill=255)
    rng = np.random.default_rng(seed)
    f = maske(fenster)
    hell = (0.35 + 0.6 * (wolke(H, W, 120, seed + 9, 2) > 0.45)) * (1 if not denkmal else 0.6)
    b = auf(b, f, 0.75 * hell)
    b += gaussian_filter(f * hell, 16) * 0.35
    # Uhr und Tor
    b += 0.85 * leuchten(960, 270, 34) + 0.2 * leuchten(960, 270, 110)
    tor = maske(lambda d: (d.rectangle([905, 830, 1015, 1000], fill=255), d.pieslice([905, 775, 1015, 885], 180, 360, fill=255)))
    b = auf(b, tor, 0.55)
    b += gaussian_filter(tor, 30) * 0.4
    boden = maske(lambda d: d.rectangle([0, 1000, W, H], fill=255))
    b = auf(b, boden, 0.06)
    if wachen and not denkmal:
        m = maske(lambda d: [soldat(d, x, 1002, 150) for x in (840, 880, 1040, 1080)])
        b = auf(b, m, 0.0)
        m = maske(lambda d: hauptmann(d, 960, 1004, 165))
        b = auf(b, m, 0.0)
    if denkmal:
        def statue(d):
            d.rectangle([860, 870, 1060, 1010], fill=255)          # Sockel
            d.rectangle([840, 1000, 1080, 1030], fill=255)
            hauptmann(d, 960, 872, 340)
        m = maske(statue)
        b = auf(b, m, 0.02)
        b += 0.25 * leuchten(960, 700, 230)
    b += 0.2 * wolke(H, W, 300, seed + 4, 3) * verlauf(0.2, 1.0)
    return np.clip(b, 0, 1)


def gitter(seed=4, tuer_offen=False):
    z = ziegel(H, W, 70, 28, seed)
    b = 0.10 * z + 0.02
    fx0, fx1, fy0, fy1 = 1440, 1720, 110, 330
    fen = maske(lambda d: d.rectangle([fx0, fy0, fx1, fy1], fill=255))
    b = auf(b, fen, 1.0)
    b += 0.55 * strahlen((fx0 + fx1) / 2, (fy0 + fy1) / 2, 125, 14, 14, seed)
    b += 0.3 * leuchten((fx0 + fx1) / 2, (fy0 + fy1) / 2, 260)
    stab = maske(lambda d: [d.rectangle([x, fy0, x + 14, fy1], fill=255) for x in range(fx0 + 40, fx1 - 20, 62)])
    b = auf(b, stab, 0.05)
    boden = verlauf(0, 1) > 0.78
    b = np.where(boden, b * 0.6, b)
    # Gitterstäbe im Vordergrund, unscharf
    vg = maske(lambda d: [d.rectangle([x, 0, x + 46, H], fill=255) for x in range(60, W, 210)], weich=5)
    vg = np.maximum(vg, maske(lambda d: d.rectangle([0, 120, W, 160], fill=255), weich=5))
    b = auf(b, vg, 0.01)
    return np.clip(b, 0, 1)


def tor(seed=5):
    b = 0.05 + 0.06 * wolke(H, W, 200, seed, 3)
    tuer = maske(lambda d: (d.rectangle([760, 260, 1160, 960], fill=255), d.pieslice([760, 60, 1160, 460], 180, 360, fill=255)))
    b = auf(b, tuer, 1.0)
    b += 0.6 * strahlen(960, 400, 90, 40, 18, seed) + 0.35 * leuchten(960, 500, 420)
    boden = maske(lambda d: d.polygon([(760, 960), (1160, 960), (1700, H), (220, H)], fill=255), weich=10)
    b += boden * 0.35
    rahmen = maske(lambda d: (d.rectangle([720, 240, 760, 960], fill=255), d.rectangle([1160, 240, 1200, 960], fill=255)))
    b = auf(b, rahmen, 0.04)
    m = maske(lambda d: hauptmann(d, 990, 900, 320, saebel=False))
    b = auf(b, m, 0.0)
    return np.clip(b, 0, 1)


def troedler(seed=6):
    b = 0.06 + 0.05 * wolke(H, W, 150, seed, 3) + 0.45 * leuchten(960, 120, 380, sx=1.4)
    rng = np.random.default_rng(seed)

    def regale(d):
        for seite in (0, 1):
            x0 = 40 if seite == 0 else 1400
            for j in range(5):
                y = 180 + j * 170
                d.rectangle([x0, y, x0 + 480, y + 14], fill=200)
                x = x0 + 10
                while x < x0 + 460:
                    art = rng.integers(0, 4)
                    if art == 0:   # Flasche
                        hh = rng.uniform(60, 120)
                        d.rectangle([x, y - hh, x + 26, y], fill=140)
                        d.rectangle([x + 8, y - hh - 30, x + 18, y - hh], fill=140)
                        x += 40
                    elif art == 1:  # Kiste
                        ww, hh = rng.uniform(50, 110), rng.uniform(40, 90)
                        d.rectangle([x, y - hh, x + ww, y], fill=120)
                        x += ww + 10
                    elif art == 2:  # Uhr
                        d.ellipse([x, y - 70, x + 60, y - 10], fill=150)
                        d.rectangle([x + 10, y - 12, x + 50, y], fill=150)
                        x += 72
                    else:          # Krug
                        d.ellipse([x, y - 80, x + 50, y], fill=130)
                        x += 60
    m = maske(regale)
    b = auf(b, m > 0.01, m * 0.25)
    # Garderobe in der Mitte: Mantel, Mütze, Säbel
    def mantel(d):
        d.line([(960, 160), (960, 960)], fill=255, width=12)
        d.rectangle([900, 955, 1020, 975], fill=255)
        hauptmann(d, 960, 900, 700, saebel=True)
    m = maske(mantel)
    b = auf(b, m, 0.03)
    knopf = maske(lambda d: [d.ellipse([x - 7, y - 7, x + 7, y + 7], fill=255) for y in range(430, 760, 48)
                             for x in (938, 982)])
    b = auf(b, knopf, 0.7)
    b += gaussian_filter(knopf, 6) * 0.4
    b += 0.15 * wolke(H, W, 90, seed + 2, 3) * leuchten(960, 300, 600)
    return np.clip(b, 0, 1)


def uniform(seed=7):
    x = np.linspace(-1, 1, W)[None, :]
    y = np.linspace(-1, 1, H)[:, None]
    b = 0.05 + 0.25 * np.clip(1 - np.abs(x - 0.1) * 1.2, 0, 1) * (0.6 + 0.4 * wolke(H, W, 200, seed, 3))
    b *= (0.7 + 0.3 * (1 - y) / 2)
    knopf = np.zeros((H, W), np.float32)
    for yy in range(120, H, 170):
        for xx in (820, 1100):
            knopf += 0.9 * leuchten(xx, yy, 26) + 0.35 * leuchten(xx - 8, yy - 8, 8)
    b = np.maximum(b, knopf)
    kragen = maske(lambda d: d.polygon([(700, 0), (960, 230), (1220, 0)], fill=255), weich=3)
    b = auf(b, kragen, 0.02)
    litze = maske(lambda d: [d.rectangle([x, 40, x + 90, 52], fill=255) for x in (760, 1070)] +
                  [d.rectangle([x, 70, x + 90, 82], fill=255) for x in (760, 1070)], weich=1)
    b = auf(b, litze, 0.6)
    guertel = maske(lambda d: d.rectangle([0, 760, W, 840], fill=255), weich=2)
    b = auf(b, guertel, 0.06)
    b += 0.6 * leuchten(960, 800, 40, sx=1.4)
    return np.clip(b, 0, 1)


def zug(seed=8):
    b = verlauf(0.05, 0.15) + 0.4 * leuchten(1500, 200, 300)
    dampf = wolke(H, W, 240, seed, 5)
    b += 0.42 * leuchten(900, 430, 620, sx=1.7) + 0.25 * dampf * leuchten(900, 430, 700, sx=1.5)
    m = maske(lambda d: lok(d, 820, 800, 1150))
    b = auf(b, m, 0.02)
    b += 0.55 * dampf * leuchten(560, 240, 520, sx=1.6)
    bahnsteig = maske(lambda d: d.polygon([(0, 830), (W, 830), (W, H), (0, H)], fill=255))
    b = auf(b, bahnsteig, 0.12 + 0.05 * wolke(H, W, 30, seed + 2, 2))
    kante = maske(lambda d: d.rectangle([0, 826, W, 840], fill=255))
    b = auf(b, kante, 0.4)
    for x in (300, 1300, 1800):
        b = auf(b, maske(lambda d, x=x: d.line([(x, 830), (x, 420)], fill=255, width=10)), 0.03)
        b += 0.8 * leuchten(x, 410, 16) + 0.25 * leuchten(x, 410, 120)
    return np.clip(b, 0, 1)


def buero(seed=9):
    b = 0.08 + 0.06 * wolke(H, W, 160, seed, 3)
    fen = maske(lambda d: d.rectangle([1180, 120, 1640, 640], fill=255))
    b = auf(b, fen, 0.55 + 0.25 * wolke(H, W, 80, seed + 1, 2))
    kreuz = maske(lambda d: (d.rectangle([1400, 120, 1420, 640], fill=255), d.rectangle([1180, 370, 1640, 390], fill=255)))
    b = auf(b, kreuz, 0.05)
    b += 0.4 * strahlen(1410, 380, 150, 12, 10, seed)
    vorh = maske(lambda d: (d.polygon([(1110, 90), (1230, 90), (1190, 700), (1120, 700)], fill=255),
                            d.polygon([(1590, 90), (1710, 90), (1710, 700), (1630, 700)], fill=255)))
    b = auf(b, vorh, 0.06)
    bild = maske(lambda d: d.rectangle([380, 170, 640, 470], fill=255))
    b = auf(b, bild, 0.13)
    tisch = maske(lambda d: (d.rectangle([300, 640, 1500, 700], fill=255), d.rectangle([340, 700, 420, 1000], fill=255),
                             d.rectangle([1380, 700, 1460, 1000], fill=255), d.rectangle([700, 700, 1100, 900], fill=255)))
    b = auf(b, tisch, 0.03)
    stuhl = maske(lambda d: (d.rectangle([1560, 520, 1600, 980], fill=255), d.rectangle([1560, 760, 1760, 800], fill=255),
                             d.rectangle([1720, 800, 1750, 980], fill=255)))
    b = auf(b, stuhl, 0.02)
    lampe = maske(lambda d: (d.chord([520, 520, 680, 620], 180, 360, fill=255), d.rectangle([592, 570, 608, 640], fill=255)))
    b = auf(b, lampe, 0.05)
    b += 0.7 * leuchten(600, 600, 60, sx=2) + 0.25 * leuchten(600, 650, 260, sx=1.8)
    papiere = maske(lambda d: [d.polygon([(800 + i * 60, 640), (980 + i * 60, 628), (990 + i * 60, 640)], fill=255)
                               for i in range(3)])
    b = auf(b, papiere, 0.5)
    return np.clip(b, 0, 1)


def kasse(seed=10):
    b = 0.06 + 0.05 * wolke(H, W, 120, seed, 3) + 0.55 * leuchten(900, 420, 520, sx=1.5)
    rng = np.random.default_rng(seed)

    def box(d):
        d.polygon([(420, 300), (1500, 300), (1600, 980), (320, 980)], fill=40)
        d.polygon([(470, 340), (1450, 340), (1530, 930), (390, 930)], fill=10)
    m = maske(box)
    b = auf(b, m > 0, m * 0.5)

    def scheine(d):
        for i in range(9):
            x0 = 480 + (i % 3) * 330 + rng.uniform(-20, 20)
            y0 = 380 + (i // 3) * 170 + rng.uniform(-10, 10)
            for k in range(5):
                d.rectangle([x0 + k * 3, y0 - k * 5, x0 + 290 + k * 3, y0 + 140 - k * 5], fill=int(140 + k * 18))
                d.rectangle([x0 + k * 3 + 12, y0 - k * 5 + 12, x0 + 278 + k * 3, y0 + 128 - k * 5], outline=60, width=3)
            d.ellipse([x0 + 115, y0 - 20 + 30, x0 + 175, y0 + 40 + 30], outline=70, width=4)
    m = maske(scheine)
    b = auf(b, m > 0.01, m * 0.85)

    def muenzen(d):
        for _ in range(26):
            x, y = rng.uniform(380, 1540), rng.uniform(850, 1060)
            r = rng.uniform(28, 46)
            d.ellipse([x - r, y - r * 0.55, x + r, y + r * 0.55], fill=int(rng.uniform(150, 230)))
            d.ellipse([x - r * 0.75, y - r * 0.4, x + r * 0.75, y + r * 0.4], outline=90, width=3)
    m = maske(muenzen)
    b = auf(b, m > 0.01, m)
    return np.clip(b, 0, 1)


def amt(seed=11):
    b = 0.07 + 0.05 * wolke(H, W, 100, seed, 3)
    holz = 0.5 + 0.5 * np.sin(np.linspace(0, 60 * math.pi, W))[None, :] * 0.2
    b = b + 0.06 * holz * verlauf(1, 0.6)
    schalter = maske(lambda d: (d.rectangle([860, 330, 1380, 760], fill=255)))
    b = auf(b, schalter, 0.5 + 0.25 * wolke(H, W, 50, seed + 2, 2))
    stab = maske(lambda d: [d.rectangle([x, 330, x + 10, 760], fill=255) for x in range(900, 1360, 60)])
    b = auf(b, stab, 0.06)
    rahmen = maske(lambda d: d.rectangle([840, 310, 1400, 780], outline=255, width=24))
    b = auf(b, rahmen, 0.04)
    schild = maske(lambda d: d.rectangle([800, 150, 1440, 270], fill=255))
    b = auf(b, schild, 0.62 + 0.1 * wolke(H, W, 40, seed + 5, 2))
    theke = maske(lambda d: d.rectangle([0, 780, W, H], fill=255))
    b = auf(b, theke, 0.05 + 0.04 * wolke(H, W, 40, seed + 3, 2))
    stapel = maske(lambda d: [d.rectangle([260 + i * 4, 740 - i * 9, 520 + i * 4, 746 - i * 9], fill=255) for i in range(12)])
    b = auf(b, stapel, 0.55)
    b += 0.6 * leuchten(1120, 545, 260, sx=1.2)
    return np.clip(b, 0, 1)


def gericht(seed=12):
    b = 0.05 + 0.05 * wolke(H, W, 120, seed, 3)
    pan = np.zeros((H, W), np.float32)
    for x in range(0, W, 160):
        pan += maske(lambda d, x=x: d.rectangle([x + 10, 100, x + 150, 560], outline=255, width=6))
    b += 0.05 * pan
    b += 0.5 * strahlen(1500, -40, 120, 10, 12, seed) + 0.3 * leuchten(960, 300, 500)
    stuehle = maske(lambda d: [d.rounded_rectangle([x - 70, 300, x + 70, 640], 30, fill=255) for x in (640, 960, 1280)])
    b = auf(b, stuehle, 0.04)
    bank = maske(lambda d: (d.rectangle([260, 560, 1660, 860], fill=255)))
    b = auf(b, bank, 0.11 + 0.05 * holz_streifen(seed))
    kante = maske(lambda d: d.rectangle([240, 545, 1680, 575], fill=255))
    b = auf(b, kante, 0.3)
    schranke = maske(lambda d: (d.rectangle([0, 930, W, 950], fill=255),
                                [d.rectangle([x, 950, x + 16, H], fill=255) for x in range(20, W, 90)]))
    b = auf(b, schranke, 0.02)
    return np.clip(b, 0, 1)


def holz_streifen(seed):
    rng = np.random.default_rng(seed)
    s = gaussian_filter(rng.random((H, W)).astype(np.float32), (1, 40))
    return (s - s.min()) / (np.ptp(s) + 1e-6)


def papier_szene(seed=13):
    """Papier auf dunklem Tisch, Text kommt in der Karte darauf."""
    b = 0.04 + 0.05 * wolke(H, W, 150, seed, 3)
    blatt = papier(H - 120, 1500, seed + 1)
    b[60:H - 60, 210:1710] = blatt
    schatten = maske(lambda d: d.rectangle([225, 75, 1725, H - 45], fill=255), weich=18)
    b = np.where(b > 0.2, b, b * (1 - 0.6 * schatten))
    b *= 0.75 + 0.25 * leuchten(900, 400, 900)
    return np.clip(b, 0, 1)


def quittung(seed=14):
    b = papier_szene(seed)
    im = Image.fromarray((b * 255).astype(np.uint8))
    d = ImageDraw.Draw(im)
    tinte = 40
    d.text((330, 130), "Quittung", font=font("fraktur", 150), fill=tinte)
    zeilen = ["Über den Betrag von  ______  Mark", "aus der Stadtkasse Cöpenick", "richtig erhalten zu haben,",
              "bescheinigt", "Cöpenick, den 16. Oktober 1906"]
    for i, z in enumerate(zeilen):
        d.text((340, 360 + i * 92), z, font=font("schreib", 62), fill=tinte)
    # Unterschrift mit dem falschen Namen (so auf der echten Quittung), darunter ein Schnörkel
    d.text((1090, 770), "v. Malzahn", font=font("fraktur", 112), fill=tinte)
    pts = []
    for t in np.linspace(0, 1, 160):
        pts.append((1090 + 470 * t + 22 * math.sin(t * 25), 915 + 14 * math.sin(t * 13) - 18 * t))
    d.line(pts, fill=tinte, width=6)
    return np.asarray(im, dtype=np.float32) / 255


def zeitung(seed=15):
    b = 0.05 + 0.04 * wolke(H, W, 150, seed, 3)
    im = Image.fromarray((np.clip(b, 0, 1) * 255).astype(np.uint8))
    rng = np.random.default_rng(seed)
    for k, (x, y, rot) in enumerate(((1250, 130, 6), (180, 560, -8), (820, 500, -3))):
        p = papier(760, 980, seed + k, hell=0.82)
        bl = Image.fromarray((p * 255).astype(np.uint8))
        d = ImageDraw.Draw(bl)
        d.text((60, 40), "Extrablatt", font=font("fraktur", 120), fill=30)
        d.line([(50, 190), (930, 190)], fill=30, width=6)
        d.text((60, 215), "Der Hauptmann", font=font("fraktur", 92), fill=30)
        d.text((60, 315), "von Cöpenick", font=font("fraktur", 92), fill=30)
        for sp in range(3):
            for zl in range(12):
                x0 = 60 + sp * 300
                y0 = 440 + zl * 24
                d.line([(x0, y0), (x0 + rng.uniform(170, 270), y0)], fill=95, width=7)
        bl = bl.rotate(rot, expand=True, resample=Image.BICUBIC, fillcolor=0)
        mk = Image.new("L", (980, 760), 255).rotate(rot, expand=True, resample=Image.BICUBIC, fillcolor=0)
        im.paste(bl, (x, y), mk)
    return np.asarray(im, dtype=np.float32) / 255


def lexikon(seed=16):
    b = papier_szene(seed)
    im = Image.fromarray((b * 255).astype(np.uint8))
    d = ImageDraw.Draw(im)
    d.text((330, 170), "Kö|pe|ni|cki|a|de", font=font("serif_b", 118), fill=25)
    d.text((340, 330), "die; -, -n", font=font("serif", 64), fill=60)
    d.text((340, 440), "Täuschung durch eine angemaßte", font=font("serif", 64), fill=40)
    d.text((340, 520), "Autorität, nach dem Vorbild des", font=font("serif", 64), fill=40)
    d.text((340, 600), "„Hauptmanns von Köpenick“ (1906).", font=font("serif", 64), fill=40)
    return np.asarray(im, dtype=np.float32) / 255


def mappe(seed=17):
    """Aktendeckel: dunkle Pappe mit Struktur (für Titel- und Endkarte)."""
    b = 0.10 + 0.08 * wolke(H, W, 140, seed, 4) + 0.04 * wolke(H, W, 6, seed + 1, 2)
    b += 0.25 * leuchten(960, 480, 700, sx=1.3)
    kante = maske(lambda d: d.rectangle([120, 90, 1800, 990], outline=255, width=6), weich=2)
    b = auf(b, kante, 0.05)
    return np.clip(b, 0, 1)


SZENEN = {
    "gasse": gasse, "soldaten": soldaten, "rathaus": rathaus, "denkmal": lambda: rathaus(denkmal=True),
    "gitter": gitter, "tor": tor, "troedler": troedler, "uniform": uniform, "zug": zug, "buero": buero,
    "kasse": kasse, "amt": amt, "gericht": gericht, "quittung": quittung, "zeitung": zeitung, "lexikon": lexikon,
    "mappe": mappe,
}


def rot(b):
    """Graubild -> rote Tönung (Duoton schwarz → tiefrot → hellrot)."""
    stuetz = np.array([0.0, 0.28, 0.62, 1.0])
    r = np.interp(b, stuetz, [6, 96, 214, 255])
    g = np.interp(b, stuetz, [0, 6, 34, 196])
    bl = np.interp(b, stuetz, [0, 8, 30, 176])
    return np.stack([r, g, bl], -1).astype(np.uint8)


def laden(name, cache=os.path.join(HERE, "build", "szenen")):
    os.makedirs(cache, exist_ok=True)
    p = os.path.join(cache, f"{name}.png")
    if not os.path.exists(p):
        b = SZENEN[name]()
        Image.fromarray(rot(b)).save(p)
    return Image.open(p).convert("RGB")


if __name__ == "__main__":
    if sys.argv[1] == "bogen":
        namen = list(SZENEN)
        bilder = [laden(n).resize((480, 270)) for n in namen]
        sp = 4
        bogen = Image.new("RGB", (480 * sp, 270 * math.ceil(len(namen) / sp)))
        for i, (n, im) in enumerate(zip(namen, bilder)):
            ImageDraw.Draw(im).text((8, 6), n, fill=(255, 255, 255), font=font("mono", 22))
            bogen.paste(im, ((i % sp) * 480, (i // sp) * 270))
        bogen.save(sys.argv[2], quality=88)
