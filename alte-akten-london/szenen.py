"""Hintergrundbilder (16:9, 1920×1080) für ALTE AKTEN · Fall 02 (London 1952): prozedural gezeichnet, einfarbig, später rot getönt.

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


# ---------------------------------------------------------------- Grundszenen
def papier_szene(seed=13):
    """Papier auf dunklem Tisch, Text kommt in der Karte darauf."""
    b = 0.04 + 0.05 * wolke(H, W, 150, seed, 3)
    blatt = papier(H - 120, 1500, seed + 1)
    b[60:H - 60, 210:1710] = blatt
    schatten = maske(lambda d: d.rectangle([225, 75, 1725, H - 45], fill=255), weich=18)
    b = np.where(b > 0.2, b, b * (1 - 0.6 * schatten))
    b *= 0.75 + 0.25 * leuchten(900, 400, 900)
    return np.clip(b, 0, 1)


def mappe(seed=17):
    """Aktendeckel: dunkle Pappe mit Struktur (für Titel- und Endkarte)."""
    b = 0.10 + 0.08 * wolke(H, W, 140, seed, 4) + 0.04 * wolke(H, W, 6, seed + 1, 2)
    b += 0.25 * leuchten(960, 480, 700, sx=1.3)
    kante = maske(lambda d: d.rectangle([120, 90, 1800, 990], outline=255, width=6), weich=2)
    b = auf(b, kante, 0.05)
    return np.clip(b, 0, 1)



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


# ---------------------------------------------------------------- Szenen: London 1952
def haeuser(d, y0, seed, n=26, hmin=90, hmax=230, schornsteine=True, x0=-40, x1=W + 40):
    """Reihe von Dächern mit Schornsteinen (Silhouette), Unterkante bis H."""
    rng = np.random.default_rng(seed)
    x = x0
    while x < x1:
        bw = rng.uniform(70, 150)
        hh = rng.uniform(hmin, hmax)
        d.rectangle([x, y0 - hh, x + bw, H], fill=255)
        if rng.random() < 0.5:                                   # Satteldach
            d.polygon([(x - 4, y0 - hh), (x + bw / 2, y0 - hh - bw * 0.32), (x + bw + 4, y0 - hh)], fill=255)
        if schornsteine:
            for _ in range(int(rng.integers(1, 3))):
                cx = x + rng.uniform(10, bw - 26)
                ch = rng.uniform(26, 60)
                top = y0 - hh - ch - (bw * 0.1 if rng.random() < 0.5 else 0)
                d.rectangle([cx, top, cx + 20, y0 - hh + 4], fill=255)
                for k in range(int(rng.integers(1, 4))):            # Schornsteinköpfe
                    d.rectangle([cx + 1 + k * 6, top - 9, cx + 5 + k * 6, top], fill=255)
        x += bw - 2


def rauchsaeulen(xs, y_unten, y_deckel, seed, breite=40):
    """Rauch aus Schornsteinen: steigt auf, breitet sich unter dem Deckel flach aus (Maske 0..1)."""
    rng = np.random.default_rng(seed)

    def z(d):
        for x in xs:
            y = y_unten
            r = breite * rng.uniform(0.4, 0.7)
            dx = 0.0
            while y > y_deckel:
                d.ellipse([x + dx - r, y - r, x + dx + r, y + r], fill=int(rng.uniform(120, 220)))
                y -= r * 0.6
                r *= 1.05
                dx += rng.uniform(-6, 10)
            for k in range(14):                                    # flach unter dem Deckel
                xx = x + dx + (k - 4) * r * 0.8
                d.ellipse([xx - r * 1.5, y_deckel - r * 0.6, xx + r * 1.5, y_deckel + r * 0.9],
                          fill=int(rng.uniform(100, 200)))
    return maske(z, weich=10)


def turm(d, x, y, s, wert=255):
    """Uhrturm (neugotisch, angelehnt an Londoner Türme, vereinfacht), Fußpunkt (x, y), Höhe s."""
    k = s / 100.0
    d.rectangle([x - 7 * k, y - 70 * k, x + 7 * k, y], fill=wert)                  # Schaft
    d.rectangle([x - 8.5 * k, y - 82 * k, x + 8.5 * k, y - 68 * k], fill=wert)       # Uhrgeschoss
    d.polygon([(x - 8.5 * k, y - 82 * k), (x + 8.5 * k, y - 82 * k), (x + 5 * k, y - 90 * k),
               (x - 5 * k, y - 90 * k)], fill=wert)
    d.polygon([(x - 5 * k, y - 90 * k), (x + 5 * k, y - 90 * k), (x, y - 100 * k)], fill=wert)  # Spitze
    for dx in (-8.5, 8.5):
        d.line([(x + dx * k, y - 82 * k), (x + dx * k, y - 88 * k)], fill=wert, width=max(1, int(1.2 * k)))


def kuppel(d, x, y, s, wert=255):
    """Kuppelbau (Silhouette), Fußpunkt (x, y), Breite s."""
    k = s / 100.0
    d.rectangle([x - 50 * k, y - 30 * k, x + 50 * k, y], fill=wert)
    d.rectangle([x - 22 * k, y - 48 * k, x + 22 * k, y - 28 * k], fill=wert)
    d.pieslice([x - 22 * k, y - 72 * k, x + 22 * k, y - 26 * k], 180, 360, fill=wert)
    d.rectangle([x - 3 * k, y - 84 * k, x + 3 * k, y - 70 * k], fill=wert)
    d.polygon([(x - 2 * k, y - 84 * k), (x + 2 * k, y - 84 * k), (x, y - 92 * k)], fill=wert)
    for dx in (-40, 40):
        d.rectangle([x + dx * k - 5 * k, y - 46 * k, x + dx * k + 5 * k, y - 28 * k], fill=wert)
        d.polygon([(x + dx * k - 5 * k, y - 46 * k), (x + dx * k + 5 * k, y - 46 * k), (x + dx * k, y - 54 * k)],
                  fill=wert)


def mensch(d, x, y, s, wert=255, hut=True, tuch=False):
    """Passant im Mantel (Silhouette), Fußpunkt (x, y), Höhe s; tuch = Hand mit Tuch vor dem Mund."""
    k = s / 100.0
    d.ellipse([x - 7 * k, y - 92 * k, x + 7 * k, y - 78 * k], fill=wert)
    if hut:
        d.rectangle([x - 7 * k, y - 99 * k, x + 7 * k, y - 89 * k], fill=wert)
        d.rectangle([x - 11 * k, y - 91 * k, x + 11 * k, y - 88 * k], fill=wert)
    d.polygon([(x - 12 * k, y - 77 * k), (x + 12 * k, y - 77 * k), (x + 15 * k, y - 18 * k), (x - 15 * k, y - 18 * k)],
              fill=wert)
    d.polygon([(x - 10 * k, y - 19 * k), (x - 2 * k, y - 19 * k), (x - 3 * k, y), (x - 9 * k, y)], fill=wert)
    d.polygon([(x + 2 * k, y - 19 * k), (x + 10 * k, y - 19 * k), (x + 9 * k, y), (x + 3 * k, y)], fill=wert)
    if tuch:
        d.polygon([(x + 10 * k, y - 72 * k), (x + 14 * k, y - 70 * k), (x + 6 * k, y - 84 * k), (x + 2 * k, y - 84 * k)],
                  fill=wert)
        d.ellipse([x - 2 * k, y - 87 * k, x + 9 * k, y - 79 * k], fill=wert)


def polizist(d, x, y, s, wert=255):
    """Londoner Polizist mit hohem Helm, rechter Arm hoch (hält eine Fackel), Fußpunkt (x, y), Höhe s."""
    k = s / 100.0
    d.ellipse([x - 7 * k, y - 90 * k, x + 7 * k, y - 76 * k], fill=wert)
    d.chord([x - 8 * k, y - 104 * k, x + 8 * k, y - 80 * k], 180, 360, fill=wert)   # hoher Helm
    d.rectangle([x - 8 * k, y - 92 * k, x + 8 * k, y - 84 * k], fill=wert)
    d.ellipse([x - 2 * k, y - 107 * k, x + 2 * k, y - 102 * k], fill=wert)
    d.polygon([(x - 12 * k, y - 75 * k), (x + 12 * k, y - 75 * k), (x + 14 * k, y - 20 * k), (x - 14 * k, y - 20 * k)],
              fill=wert)
    d.polygon([(x - 10 * k, y - 21 * k), (x - 2 * k, y - 21 * k), (x - 3 * k, y), (x - 9 * k, y)], fill=wert)
    d.polygon([(x + 2 * k, y - 21 * k), (x + 10 * k, y - 21 * k), (x + 9 * k, y), (x + 3 * k, y)], fill=wert)
    d.polygon([(x + 10 * k, y - 73 * k), (x + 14 * k, y - 70 * k), (x + 26 * k, y - 108 * k),
               (x + 22 * k, y - 110 * k)], fill=wert)                                   # Arm hoch
    d.rectangle([x + 21 * k, y - 122 * k, x + 25 * k, y - 106 * k], fill=wert)          # Fackelstiel


def bus(d, x, y, s, wert=255):
    """Doppeldeckerbus von vorn (Silhouette), Mitte unten (x, y), Höhe s."""
    k = s / 100.0
    d.rounded_rectangle([x - 34 * k, y - 100 * k, x + 34 * k, y - 6 * k], int(8 * k), fill=wert)
    d.rectangle([x - 30 * k, y - 6 * k, x - 20 * k, y], fill=wert)
    d.rectangle([x + 20 * k, y - 6 * k, x + 30 * k, y], fill=wert)


def bus_fenster(d, x, y, s, wert=255):
    """Fenster des Doppeldeckers (für die Lichtmaske): oberes Deck, Frontscheibe, Zielschild."""
    k = s / 100.0
    for i in range(3):
        d.rectangle([x - 30 * k + i * 20.5 * k, y - 90 * k, x - 12 * k + i * 20.5 * k, y - 70 * k], fill=wert)
    d.rectangle([x - 30 * k, y - 56 * k, x + 30 * k, y - 34 * k], fill=wert)
    d.rectangle([x - 20 * k, y - 98 * k, x + 20 * k, y - 93 * k], fill=wert)


def nebelschicht(seed, staerke=0.5, hoehe=0.55, zelle=240):
    """Smog: weiche, schmutzige Schwaden, nach unten dichter."""
    n = wolke(H, W, zelle, seed, 5)
    y = np.linspace(0, 1, H, dtype=np.float32)[:, None]
    dichte = np.clip((y - (1 - hoehe) * 0.6) / 0.7, 0, 1) ** 0.8
    return staerke * (0.55 + 0.45 * n) * (0.35 + 0.65 * dichte)


def smog_bild(b, seed, staerke=0.55, hell=0.42):
    """Bild unter Smog legen: Kontrast weg, alles zieht zu einem trüben Grau."""
    s = nebelschicht(seed, staerke)
    return b * (1 - s) + hell * s


def skyline(seed=21, smog=0.6, sonne=True):
    b = verlauf(0.30, 0.42) + 0.1 * wolke(H, W, 300, seed, 3)
    if sonne:
        b += 0.35 * leuchten(1380, 300, 70) + 0.18 * leuchten(1380, 300, 230)    # trübe Sonne
    m = maske(lambda d: (turm(d, 520, 860, 620), kuppel(d, 1240, 860, 380)))
    b = auf(b, m, 0.10)
    hinten = maske(lambda d: haeuser(d, 870, seed + 1, hmin=40, hmax=120))
    b = auf(b, hinten, 0.16)
    b = smog_bild(b, seed + 2, smog * 0.6, 0.36)
    vorn = maske(lambda d: haeuser(d, 1000, seed + 3, hmin=60, hmax=200))
    b = auf(b, vorn, 0.05)
    rauch = rauchsaeulen(np.linspace(60, 1860, 18), 820, 360, seed + 4, 34)
    b = b * (1 - 0.35 * rauch) + 0.2 * rauch * 0.35
    b = smog_bild(b, seed + 5, smog * 0.5, 0.38)
    return np.clip(b, 0, 1)


def nebel(seed=22):
    """Nur Smog mit zwei Laternen (Hintergrund für Zahlenkarten)."""
    b = verlauf(0.16, 0.30) + 0.2 * wolke(H, W, 200, seed, 5)
    for x, y, r in ((420, 430, 80), (1500, 380, 60)):
        b += 0.6 * leuchten(x, y, r * 0.3) + 0.25 * leuchten(x, y, r * 2.4)
        m = maske(lambda d, x=x, y=y: d.rectangle([x - 5, y + 20, x + 5, H], fill=255), weich=3)
        b = auf(b, m, 0.12)
    b = smog_bild(b, seed + 1, 0.6, 0.3)
    return np.clip(b, 0, 1)


def schornsteine(seed=23):
    b = verlauf(0.22, 0.34) + 0.25 * leuchten(1500, 240, 120) + 0.12 * leuchten(1500, 240, 320)
    rauch = rauchsaeulen((180, 430, 700, 1010, 1260, 1540, 1780), 640, 210, seed, 60)
    b = b * (1 - 0.6 * rauch) + 0.08 * rauch
    m = maske(lambda d: haeuser(d, 820, seed + 1, n=12, hmin=40, hmax=160))
    b = auf(b, m, 0.04)
    gross = maske(lambda d: [d.rectangle([x, 520, x + 90, H], fill=255) for x in (330, 900, 1450)] +
                  [d.rectangle([x - 8, 500, x + 98, 530], fill=255) for x in (330, 900, 1450)] +
                  [d.rectangle([x + 10 + j * 28, 470, x + 26 + j * 28, 505], fill=255) for x in (330, 900, 1450)
                   for j in range(3)])
    b = auf(b, gross, 0.03)
    b = smog_bild(b, seed + 2, 0.35, 0.3)
    return np.clip(b, 0, 1)


def kraftwerk(seed=24):
    b = verlauf(0.26, 0.36) + 0.2 * wolke(H, W, 260, seed, 3)
    rauch = rauchsaeulen((660, 840, 1120, 1300), 110, 40, seed, 70)
    b = b * (1 - 0.7 * rauch) + 0.06 * rauch

    def bau(d):
        d.rectangle([460, 420, 1460, 900], fill=255)
        d.rectangle([600, 330, 1320, 430], fill=255)
        for x in (620, 800, 1080, 1260):
            d.polygon([(x, 900), (x + 44, 110), (x + 76, 110), (x + 120, 900)], fill=255)
        d.rectangle([0, 860, W, 920], fill=255)
    m = maske(bau)
    b = auf(b, m, 0.05)
    fenster = maske(lambda d: [d.rectangle([520 + i * 60, 520, 540 + i * 60, 600], fill=255) for i in range(16)])
    b = auf(b, fenster, 0.3)
    wasser = np.zeros((H, W), np.float32)
    wasser[920:] = 1
    b = auf(b, wasser, 0.14 + 0.06 * wolke(H, W, 30, seed + 3, 2))
    b = smog_bild(b, seed + 4, 0.4, 0.34)
    return np.clip(b, 0, 1)


def deckel(seed=25, schrift=True):
    """Inversion: oben warme Luft (hell), darunter Rauch, unten die Stadt."""
    b = verlauf(0.62, 0.18)
    b += 0.10 * wolke(H, W, 240, seed, 3)
    band = np.exp(-((np.arange(H)[:, None] - 330) / 40.0) ** 2).astype(np.float32)
    b = b + 0.25 * band
    rauch = rauchsaeulen(np.linspace(120, 1800, 12), 860, 380, seed + 1, 40)
    b = b * (1 - 0.55 * rauch) + 0.12 * rauch
    stadt = maske(lambda d: (haeuser(d, 960, seed + 2, hmin=50, hmax=170), turm(d, 1500, 960, 380)))
    b = auf(b, stadt, 0.04)
    im = Image.fromarray((np.clip(b, 0, 1) * 255).astype(np.uint8))
    if schrift:
        d = ImageDraw.Draw(im)
        f = font("anton", 64)
        d.text((1250, 230), "WARME LUFT", font=f, fill=235, anchor="mm")     # Mitte rechts: nicht unter TikToks Knöpfen
        d.line([(990, 330), (1510, 330)], fill=235, width=6)
        d.text((1250, 430), "KALTE LUFT + RAUCH", font=f, fill=40, anchor="mm")
    return np.asarray(im, dtype=np.float32) / 255


def strasse(seed=26, mit_bus=True, mit_polizist=False):
    b = gasse(seed, figur=False, soldaten=0, licht=0.7)
    if mit_bus:
        m = maske(lambda d: bus(d, 960, 700, 330))
        b = auf(b, m, 0.05)
        b = auf(b, maske(lambda d: bus_fenster(d, 960, 700, 330)), 0.32)
        for x in (912, 1008):
            b += 0.9 * leuchten(x, 680, 10) + 0.4 * leuchten(x, 680, 70)
        m2 = maske(lambda d: (bus(d, 640, 640, 190), bus(d, 1300, 650, 210)))
        b = auf(b, m2, 0.1)
    if mit_polizist:
        m = maske(lambda d: polizist(d, 760, 900, 360))
        fx, fy = 760 + 23 * 3.6, 900 - 126 * 3.6
        b += 1.2 * leuchten(fx, fy, 30) + 0.6 * leuchten(fx, fy, 120) + 0.3 * leuchten(fx, fy, 420)
        b = auf(b, m, 0.0)
    b = smog_bild(b, seed + 9, 0.7, 0.34)
    return np.clip(b, 0, 1)


def polizei(seed=27):
    return strasse(seed, mit_bus=True, mit_polizist=True)


def zimmer(seed=28):
    """Wohnzimmer, Smog dringt durchs Fenster herein."""
    b = 0.08 + 0.04 * wolke(H, W, 120, seed, 3)
    tapete = 0.5 + 0.5 * np.sin(np.linspace(0, 70 * math.pi, W))[None, :]
    b += 0.03 * tapete
    fen = maske(lambda d: d.rectangle([1150, 180, 1650, 760], fill=255))
    b = auf(b, fen, 0.55 + 0.1 * wolke(H, W, 80, seed + 1, 3))
    kreuz = maske(lambda d: (d.rectangle([1390, 180, 1410, 760], fill=255), d.rectangle([1150, 450, 1650, 470], fill=255),
                             d.rectangle([1130, 160, 1670, 780], outline=255, width=26)))
    b = auf(b, kreuz, 0.05)
    schwaden = wolke(H, W, 160, seed + 2, 5)
    y, x = np.mgrid[:H, :W]
    fahne = np.exp(-((x - 1150) / 700.0) ** 2) * np.exp(-((y - 480) / 380.0) ** 2) * (x < 1300)
    b += 0.75 * schwaden * fahne + 0.12 * schwaden
    moebel = maske(lambda d: (d.rectangle([260, 640, 780, 700], fill=255), d.rectangle([290, 700, 320, 900], fill=255),
                              d.rectangle([720, 700, 750, 900], fill=255), d.rectangle([380, 470, 560, 640], fill=255),
                              d.rectangle([0, 900, W, H], fill=255)))
    b = auf(b, moebel, 0.04)
    return np.clip(b, 0, 1)


def theater(seed=29):
    b = 0.05 + 0.04 * wolke(H, W, 140, seed, 3)
    buehne = maske(lambda d: d.rectangle([380, 220, 1540, 760], fill=255))
    b = auf(b, buehne, 0.42)
    b += 0.5 * leuchten(960, 520, 300, sx=1.6) * buehne
    vorhang = maske(lambda d: [d.polygon([(x, 180), (x + 60, 180), (x + 40 + (x - 380) * 0.1, 780),
                                          (x - 20 + (x - 380) * 0.1, 780)], fill=255)
                               for x in list(range(260, 560, 70)) + list(range(1400, 1700, 70))])
    b = auf(b, vorhang, 0.12)
    rahmen = maske(lambda d: (d.rectangle([300, 120, 1620, 230], fill=255), d.rectangle([0, 0, 300, H], fill=255),
                              d.rectangle([1620, 0, W, H], fill=255)))
    b = auf(b, rahmen, 0.06)
    saenger = maske(lambda d: (mensch(d, 880, 700, 190, hut=False), mensch(d, 1060, 700, 180, hut=False)))
    b = auf(b, saenger, 0.12)
    koepfe = maske(lambda d: [d.ellipse([x - 34, y - 40, x + 34, y + 40], fill=255)
                              for r, y in enumerate((900, 980, 1060)) for x in range(80 + 40 * (r % 2), W, 105)])
    b = auf(b, koepfe, 0.02)
    b = smog_bild(b, seed + 3, 0.55, 0.3)
    return np.clip(b, 0, 1)


def menge(seed=30):
    """Passanten im Smog, manche halten Tücher vor den Mund."""
    b = verlauf(0.26, 0.34) + 0.12 * wolke(H, W, 220, seed, 4)
    rng = np.random.default_rng(seed)
    for reihe, (yy, ss, wert) in enumerate(((760, 230, 0.2), (880, 330, 0.1), (1040, 470, 0.03))):
        def z(d, yy=yy, ss=ss, reihe=reihe):
            x = rng.uniform(40, 200)
            while x < W:
                mensch(d, x, yy, ss * rng.uniform(0.9, 1.08), hut=rng.random() < 0.7, tuch=rng.random() < 0.6)
                x += ss * rng.uniform(0.45, 0.8)
        b = auf(b, maske(z), wert)
        b = smog_bild(b, seed + reihe, 0.22, 0.32)
    return np.clip(b, 0, 1)


def klar(seed=31):
    """Der Smog zieht ab: klarer Himmel, Sonne, Skyline scharf."""
    b = verlauf(0.55, 0.3) + 0.55 * leuchten(1380, 300, 90) + 0.25 * leuchten(1380, 300, 420)
    b += 0.5 * strahlen(1380, 300, 150, 60, 22, seed, 2200) * 0.6
    m = maske(lambda d: (turm(d, 520, 860, 620), kuppel(d, 1240, 860, 380), haeuser(d, 1000, seed + 3, hmin=60,
                                                                                      hmax=200)))
    b = auf(b, m, 0.05)
    rest = nebelschicht(seed + 4, 0.25, 0.3)
    b = b * (1 - rest) + 0.4 * rest
    return np.clip(b, 0, 1)


def bericht(seed=32):
    b = papier_szene(seed)
    im = Image.fromarray((b * 255).astype(np.uint8))
    d = ImageDraw.Draw(im)
    tinte = 40
    d.text((330, 140), "VORLÄUFIGER BERICHT", font=font("schreib", 92), fill=tinte)
    d.line([(330, 260), (1600, 260)], fill=tinte, width=5)
    zeilen = ["Betreff: Todesfälle im Winter 1952/53", "Zeitraum: Dezember 1952 – März 1953",
              "Erhöhte Sterblichkeit nach dem Nebel", "Vermutete Ursache:"]
    for i, z in enumerate(zeilen):
        d.text((340, 320 + i * 96), z, font=font("schreib", 60), fill=tinte)
    d.text((1060, 600), "Grippe?", font=font("fraktur", 130), fill=30)
    d.ellipse([1020, 600, 1560, 790], outline=30, width=7)
    return np.asarray(im, dtype=np.float32) / 255


def raster(seed=33):
    """Dunkles Millimeterpapier für Kurven."""
    b = papier_szene(seed) * 0.95
    im = Image.fromarray((b * 255).astype(np.uint8))
    d = ImageDraw.Draw(im)
    for x in range(260, 1700, 40):
        d.line([(x, 90), (x, H - 90)], fill=150 if (x - 260) % 200 else 110, width=1 if (x - 260) % 200 else 2)
    for y in range(90, H - 80, 40):
        d.line([(230, y), (1690, y)], fill=150 if (y - 90) % 200 else 110, width=1 if (y - 90) % 200 else 2)
    return np.asarray(im, dtype=np.float32) / 255


def labor(seed=34):
    b = 0.06 + 0.05 * wolke(H, W, 160, seed, 3) + 0.35 * leuchten(960, 420, 420, sx=1.8)
    tisch = maske(lambda d: d.rectangle([0, 760, W, H], fill=255))
    b = auf(b, tisch, 0.05)

    def glas(d):
        for x, s in ((420, 1.0), (700, 0.8), (1250, 1.1), (1500, 0.75)):
            d.rectangle([x - 18 * s, 520 - 160 * s, x + 18 * s, 640 - 60 * s], fill=255)       # Hals
            d.polygon([(x - 18 * s, 640 - 60 * s), (x + 18 * s, 640 - 60 * s), (x + 110 * s, 760),
                       (x - 110 * s, 760)], fill=255)                                       # Kolben
    m = maske(glas)
    b = auf(b, m, 0.5)
    fluessig = maske(lambda d: [d.polygon([(x - 80 * s, 700), (x + 80 * s, 700), (x + 110 * s, 760), (x - 110 * s, 760)],
                                          fill=255) for x, s in ((420, 1.0), (700, 0.8), (1250, 1.1), (1500, 0.75))])
    b = auf(b, fluessig, 0.85)
    mikro = maske(lambda d: (d.rectangle([900, 700, 1080, 760], fill=255), d.rectangle([1040, 380, 1080, 700], fill=255),
                             d.polygon([(930, 360), (1060, 330), (1080, 380), (950, 420)], fill=255),
                             d.rectangle([900, 560, 1040, 590], fill=255)))
    b = auf(b, mikro, 0.04)
    return np.clip(b, 0, 1)


def tropfen(seed=35):
    """Nebeltropfen in Nahaufnahme."""
    b = 0.12 + 0.12 * wolke(H, W, 200, seed, 4)
    rng = np.random.default_rng(seed)
    for _ in range(70):
        x, y = rng.uniform(0, W), rng.uniform(0, H)
        r = rng.uniform(14, 110) * (1.6 if rng.random() < 0.1 else 1)
        b += 0.35 * leuchten(x, y, r) - 0.25 * leuchten(x + r * 0.25, y + r * 0.25, r * 0.7)
        b += 0.5 * leuchten(x - r * 0.35, y - r * 0.35, r * 0.18)
    return np.clip(b, 0, 1)


def parlament(seed=36):
    b = verlauf(0.6, 0.38) + 0.3 * leuchten(1500, 240, 260)

    def bau(d):
        d.rectangle([140, 600, 1780, 900], fill=255)
        for i, x in enumerate(range(160, 1780, 64)):
            hh = 70 + (40 if i % 5 == 0 else 0)
            d.rectangle([x, 600 - hh, x + 22, 600], fill=255)
            d.polygon([(x - 4, 600 - hh), (x + 26, 600 - hh), (x + 11, 600 - hh - 40)], fill=255)
        turm(d, 300, 900, 900)
        d.rectangle([1500, 300, 1660, 900], fill=255)
        d.polygon([(1490, 300), (1670, 300), (1580, 200)], fill=255)
    m = maske(bau)
    b = auf(b, m, 0.05)
    fenster = maske(lambda d: [d.rectangle([180 + i * 64, 660, 196 + i * 64, 760], fill=255) for i in range(25)])
    b = auf(b, fenster, 0.22)
    wasser = np.zeros((H, W), np.float32)
    wasser[900:] = 1
    b = auf(b, wasser, 0.3 + 0.1 * wolke(H, W, 30, seed + 1, 2))
    return np.clip(b, 0, 1)


SZENEN = {
    "skyline": skyline, "nebel": nebel, "schornsteine": schornsteine, "kraftwerk": kraftwerk, "deckel": deckel,
    "strasse": strasse, "polizei": polizei, "zimmer": zimmer, "theater": theater, "menge": menge, "klar": klar,
    "bericht": bericht, "raster": raster, "labor": labor, "tropfen": tropfen, "parlament": parlament,
    "mappe": mappe, "skyline_dicht": lambda: skyline(41, smog=1.2, sonne=False),
    "deckel_nah": lambda: deckel(schrift=False),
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
