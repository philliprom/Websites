"""Bilder für ALTE AKTEN (1080×1920, 30 fps): 16:9-Feld mittig, unscharfe rote Kopie oben und unten.

  vx/bin/python video.py <von> <bis> [ordner]        Bilder von..bis (1-basiert) -> build/frames/f_#####.jpg
  vx/bin/python video.py standbild <sekunde> <png>   ein einzelnes Bild zum Prüfen
"""
import math
import os
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy.ndimage import gaussian_filter

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import belebung as BL  # noqa: E402
import plan as P  # noqa: E402
import szenen as SZ  # noqa: E402
from scipy.ndimage import uniform_filter1d  # noqa: E402

FPS = 30
BW, BH = 1080, 1920
PW, PH = 1080, 608
PY = 640                      # Oberkante des 16:9-Felds (Mitte bei 944, sichere Zone 288–1248)
RAND = 44
SCHWARZ = (20, 3, 4)
CREME = (246, 232, 222)
ROT = (196, 20, 28)
RECHTS_MAX = 905             # rechts davon liegen TikToks Knöpfe
MITTE_MAX = int(2 * (RECHTS_MAX - PW / 2)) - 20   # Breite mittiger Schrift, damit sie rechts nicht unter die Knöpfe ragt
TIPPEN = 48.0                # Zeichen je Sekunde der Schreibmaschinen-Schrift (vorher 30: zu langsam)

_F = {}


def F(name, size):
    if (name, size) not in _F:
        _F[(name, size)] = SZ.font(name, size)
    return _F[(name, size)]


def clip01(x):
    return min(1.0, max(0.0, x))


def ease_out(x):
    x = clip01(x)
    return 1 - (1 - x) ** 3


def ease_inout(x):
    x = clip01(x)
    return x * x * (3 - 2 * x)


def ease_back(x):
    x = clip01(x)
    c = 2.2
    return 1 + (c + 1) * (x - 1) ** 3 + c * (x - 1) ** 2


def passend(name, size, text, breite):
    while size > 20 and F(name, size).getlength(text) > breite:
        size -= 4
    return F(name, size)


# ---------------------------------------------------------------- Bausteine (zwischengespeichert)
_CACHE = {}


def text_bild(text, font, farbe, abstand=0):
    key = ("t", text, id(font), farbe, abstand)
    if key not in _CACHE:
        if abstand:
            breite = int(sum(font.getlength(ch) + abstand for ch in text)) + 8
        else:
            breite = int(font.getlength(text)) + 8
        asc, desc = font.getmetrics()
        im = Image.new("RGBA", (breite, asc + desc + 8), (0, 0, 0, 0))
        d = ImageDraw.Draw(im)
        if abstand:
            x = 2
            for ch in text:
                d.text((x, 2), ch, font=font, fill=farbe + (255,))
                x += font.getlength(ch) + abstand
        else:
            d.text((2, 2), text, font=font, fill=farbe + (255,))
        bb = im.getbbox() or (0, 0, 1, 1)
        _CACHE[key] = (im.crop((0, 0, im.width, bb[3] + 2)), asc)
    return _CACHE[key]


def stempel_bild(text, stil, drehung, seed):
    key = ("s", text, stil, drehung)
    if key in _CACHE:
        return _CACHE[key]
    f = F("anton", 66 if stil == "voll" else 92)
    bb = f.getbbox(text)
    tw, th = bb[2] - bb[0], bb[3] - bb[1]
    px, py = (26, 16) if stil == "voll" else (34, 20)
    w, h = tw + 2 * px, th + 2 * py
    im = Image.new("RGBA", (w + 24, h + 24), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    o = 12
    if stil == "voll":
        d.rectangle([o, o, o + w, o + h], fill=ROT + (255,))
        d.rectangle([o + 6, o + 6, o + w - 6, o + h - 6], outline=CREME + (255,), width=4)
        d.text((o + px - bb[0], o + py - bb[1]), text, font=f, fill=CREME + (255,))
    else:
        farbe = (225, 36, 40, 255)
        d.rectangle([o, o, o + w, o + h], outline=farbe, width=7)
        d.rectangle([o + 12, o + 12, o + w - 12, o + h - 12], outline=farbe, width=3)
        d.text((o + px - bb[0], o + py - bb[1]), text, font=f, fill=farbe)
    a = np.asarray(im.split()[3], dtype=np.float32)
    rng = np.random.default_rng(seed)
    flecken = gaussian_filter(rng.random(a.shape).astype(np.float32), 1.4)
    flecken = (flecken - flecken.min()) / (np.ptp(flecken) + 1e-6)
    grob = gaussian_filter(rng.random(a.shape).astype(np.float32), 9)
    grob = (grob - grob.min()) / (np.ptp(grob) + 1e-6)
    a = a * np.where(flecken > 0.70, 0.12, 1.0) * (0.78 + 0.22 * grob)
    im.putalpha(Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)))
    im = im.rotate(drehung, expand=True, resample=Image.BICUBIC)
    _CACHE[key] = im
    return im


def icon_bild(name, groesse):
    key = ("i", name, groesse)
    if key in _CACHE:
        return _CACHE[key]
    s = groesse
    im = Image.new("L", (s * 2, s * 2), 0)
    d = ImageDraw.Draw(im)
    c = s
    if name == "kopf":
        SZ.kopf_front(d, c, 2 * s - 2, s * 0.95)
    elif name == "muetze":
        d.polygon([(c - 0.42 * s, c - 0.05 * s), (c - 0.36 * s, c - 0.34 * s), (c + 0.4 * s, c - 0.4 * s),
                   (c + 0.42 * s, c - 0.05 * s)], fill=255)
        d.rectangle([c - 0.44 * s, c - 0.08 * s, c + 0.44 * s, c + 0.08 * s], fill=255)
        d.polygon([(c - 0.44 * s, c + 0.05 * s), (c - 0.75 * s, c + 0.2 * s), (c - 0.4 * s, c + 0.14 * s)], fill=255)
        d.ellipse([c - 0.06 * s, c - 0.24 * s, c + 0.06 * s, c - 0.12 * s], fill=0)
    elif name == "mantel":
        d.polygon([(c - 0.22 * s, c - 0.5 * s), (c + 0.22 * s, c - 0.5 * s), (c + 0.4 * s, c + 0.5 * s),
                   (c - 0.4 * s, c + 0.5 * s)], fill=255)
        d.polygon([(c - 0.22 * s, c - 0.5 * s), (c - 0.42 * s, c - 0.38 * s), (c - 0.5 * s, c + 0.1 * s),
                   (c - 0.34 * s, c + 0.12 * s)], fill=255)
        d.polygon([(c + 0.22 * s, c - 0.5 * s), (c + 0.42 * s, c - 0.38 * s), (c + 0.5 * s, c + 0.1 * s),
                   (c + 0.34 * s, c + 0.12 * s)], fill=255)
        for k in range(5):
            for dx in (-0.07, 0.07):
                yy = c - 0.32 * s + k * 0.17 * s
                d.ellipse([c + dx * s - 0.035 * s, yy - 0.035 * s, c + dx * s + 0.035 * s, yy + 0.035 * s], fill=0)
    elif name == "saebel":
        d.line([(c - 0.45 * s, c + 0.45 * s), (c + 0.35 * s, c - 0.42 * s)], fill=255, width=max(3, int(0.07 * s)))
        d.line([(c - 0.32 * s, c + 0.18 * s), (c - 0.12 * s, c + 0.4 * s)], fill=255, width=max(3, int(0.08 * s)))
        d.arc([c - 0.62 * s, c + 0.2 * s, c - 0.28 * s, c + 0.6 * s], 200, 340, fill=255, width=max(2, int(0.05 * s)))
    elif name == "schleife":
        w = max(4, int(0.1 * s))
        d.arc([c - 0.6 * s, c - 0.6 * s, c + 0.6 * s, c + 0.6 * s], 200, 340, fill=255, width=w)
        d.arc([c - 0.6 * s, c - 0.6 * s, c + 0.6 * s, c + 0.6 * s], 20, 160, fill=255, width=w)
        for wink in (340, 160):
            a = math.radians(wink)
            x, y = c + 0.6 * s * math.cos(a), c + 0.6 * s * math.sin(a)
            t = a + math.pi / 2
            d.polygon([(x + 0.22 * s * math.cos(t), y + 0.22 * s * math.sin(t)),
                       (x + 0.16 * s * math.cos(t + 2.3), y + 0.16 * s * math.sin(t + 2.3)),
                       (x + 0.16 * s * math.cos(t - 2.3), y + 0.16 * s * math.sin(t - 2.3))], fill=255)
    elif name == "pass":
        d.rounded_rectangle([c - 0.36 * s, c - 0.5 * s, c + 0.36 * s, c + 0.5 * s], int(0.06 * s), fill=255)
        d.ellipse([c - 0.17 * s, c - 0.3 * s, c + 0.17 * s, c + 0.04 * s], outline=0, width=max(2, int(0.035 * s)))
        f = F("anton", int(0.17 * s))
        d.text((c, c + 0.27 * s), "PASS", font=f, fill=0, anchor="mm")
    elif name == "handschellen":
        w = max(4, int(0.09 * s))
        d.ellipse([c - 0.62 * s, c - 0.1 * s, c - 0.08 * s, c + 0.44 * s], outline=255, width=w)
        d.ellipse([c + 0.08 * s, c - 0.1 * s, c + 0.62 * s, c + 0.44 * s], outline=255, width=w)
        for k in range(3):
            x = c - 0.12 * s + k * 0.12 * s
            d.ellipse([x - 0.06 * s, c - 0.22 * s, x + 0.06 * s, c - 0.1 * s], outline=255, width=max(2, w // 2))
    elif name == "krone":
        d.polygon([(c - 0.5 * s, c + 0.3 * s), (c - 0.55 * s, c - 0.3 * s), (c - 0.28 * s, c),
                   (c, c - 0.42 * s), (c + 0.28 * s, c), (c + 0.55 * s, c - 0.3 * s), (c + 0.5 * s, c + 0.3 * s)],
                  fill=255)
        d.rectangle([c - 0.5 * s, c + 0.32 * s, c + 0.5 * s, c + 0.44 * s], fill=255)
        for x in (-0.55, 0, 0.55):
            d.ellipse([c + x * s - 0.07 * s, c - 0.5 * s + (0.1 * s if x else -0.04 * s) - 0.07 * s,
                       c + x * s + 0.07 * s, c - 0.5 * s + (0.1 * s if x else -0.04 * s) + 0.07 * s], fill=255)
    elif name == "thermometer":
        w = max(3, int(0.06 * s))
        d.rounded_rectangle([c - 0.13 * s, c - 0.62 * s, c + 0.13 * s, c + 0.3 * s], int(0.13 * s), fill=255)
        d.ellipse([c - 0.25 * s, c + 0.16 * s, c + 0.25 * s, c + 0.66 * s], fill=255)
        d.rounded_rectangle([c - 0.06 * s, c - 0.55 * s, c + 0.06 * s, c + 0.25 * s], int(0.06 * s), fill=0)
        d.rectangle([c - 0.06 * s, c + 0.12 * s, c + 0.06 * s, c + 0.3 * s], fill=255)      # kaum Quecksilber
        for k in range(5):
            yy = c - 0.45 * s + k * 0.13 * s
            d.line([(c + 0.2 * s, yy), (c + 0.34 * s, yy)], fill=255, width=w)
        d.line([(c - 0.56 * s, c - 0.42 * s), (c - 0.3 * s, c - 0.42 * s)], fill=255, width=max(4, int(0.09 * s)))
    elif name == "schneeflocke":
        w = max(3, int(0.07 * s))
        for k in range(6):
            a = k * math.pi / 3
            d.line([(c, c), (c + 0.6 * s * math.cos(a), c + 0.6 * s * math.sin(a))], fill=255, width=w)
            for f in (0.32, 0.5):
                bx, by = c + f * s * math.cos(a), c + f * s * math.sin(a)
                for da in (0.75, -0.75):
                    d.line([(bx, by), (bx + 0.17 * s * math.cos(a + da), by + 0.17 * s * math.sin(a + da))],
                           fill=255, width=w)
    elif name == "kohle":
        rng = np.random.default_rng(7)
        for n, yy in ((3, 0.4), (2, 0.1), (1, -0.2)):
            for k in range(n):
                xx = (k - (n - 1) / 2) * 0.38
                pts = []
                for j in range(7):
                    a = j * 2 * math.pi / 7 + rng.uniform(-0.25, 0.25)
                    rr = 0.21 * rng.uniform(0.8, 1.15)
                    pts.append((c + (xx + rr * math.cos(a)) * s, c + (yy + rr * 0.85 * math.sin(a)) * s))
                d.polygon(pts, fill=255, outline=0, width=max(2, int(0.035 * s)))
                d.line([pts[1], pts[4]], fill=0, width=max(2, int(0.025 * s)))
    elif name == "lunge":
        w = max(4, int(0.08 * s))
        d.ellipse([c - 0.62 * s, c - 0.4 * s, c - 0.1 * s, c + 0.62 * s], fill=255)
        d.ellipse([c + 0.1 * s, c - 0.4 * s, c + 0.62 * s, c + 0.62 * s], fill=255)
        d.rectangle([c - 0.14 * s, c - 0.12 * s, c + 0.14 * s, c + 0.64 * s], fill=0)
        d.line([(c, c - 0.66 * s), (c, c - 0.2 * s)], fill=255, width=w)
        for sx in (-1, 1):
            d.line([(c, c - 0.22 * s), (c + sx * 0.22 * s, c - 0.04 * s)], fill=255, width=w)
            d.line([(c + sx * 0.22 * s, c - 0.04 * s), (c + sx * 0.36 * s, c + 0.24 * s)], fill=0, width=max(2, w // 2))
            d.line([(c + sx * 0.28 * s, c + 0.08 * s), (c + sx * 0.46 * s, c + 0.12 * s)], fill=0, width=max(2, w // 2))
    elif name == "tropfen":
        d.ellipse([c - 0.4 * s, c - 0.05 * s, c + 0.4 * s, c + 0.75 * s], fill=255)
        d.polygon([(c, c - 0.68 * s), (c - 0.37 * s, c + 0.22 * s), (c + 0.37 * s, c + 0.22 * s)], fill=255)
        d.ellipse([c - 0.26 * s, c + 0.2 * s, c - 0.12 * s, c + 0.44 * s], fill=0)
    elif name == "paragraph":
        d.text((c, c), "§", font=F("anton", int(1.3 * s)), fill=255, anchor="mm")
    bb = im.getbbox() or (0, 0, 1, 1)
    m = im.crop(bb)
    out = Image.new("RGBA", m.size, SCHWARZ + (0,))
    out.putalpha(m)
    _CACHE[key] = out
    return out


def halo(groesse):
    """Weicher heller Fleck hinter Symbolen (dunkle Symbole auf dunklem Grund lesbar machen)."""
    key = ("h", groesse)
    if key not in _CACHE:
        y, x = np.ogrid[:groesse, :groesse]
        r = np.hypot(x - groesse / 2, y - groesse / 2) / (groesse / 2)
        a = np.clip(np.exp(-(r / 0.55) ** 2) * 1.25 - 0.08, 0, 1) * 200
        im = Image.new("RGBA", (groesse, groesse), (214, 40, 32, 0))
        im.putalpha(Image.fromarray(a.astype(np.uint8)))
        _CACHE[key] = im
    return _CACHE[key]


def pille():
    key = ("pille",)
    if key not in _CACHE:
        f = F("anton", 76)
        t = "+  FOLGEN"
        bb = f.getbbox(t)
        w, h = bb[2] - bb[0] + 110, bb[3] - bb[1] + 56
        im = Image.new("RGBA", (w + 16, h + 16), (0, 0, 0, 0))
        d = ImageDraw.Draw(im)
        d.rounded_rectangle([8, 8, 8 + w, 8 + h], h // 2, fill=CREME + (255,))
        d.text((8 + 55 - bb[0], 8 + 28 - bb[1]), t, font=f, fill=ROT + (255,))
        _CACHE[key] = im
    return _CACHE[key]


def balken_bild(text, gr):
    """Schwarzer Kasten mit heller Schrift (wie die Schlagzeilen-Kästen im Nachrichten-Stil)."""
    key = ("b", text, gr)
    if key not in _CACHE:
        f = F("anton", gr)
        bb = f.getbbox(text)
        px, py = int(gr * 0.3), int(gr * 0.17)
        im = Image.new("RGBA", (bb[2] - bb[0] + 2 * px, bb[3] - bb[1] + 2 * py), (12, 2, 3, 240))
        ImageDraw.Draw(im).text((px - bb[0], py - bb[1]), text, font=f, fill=CREME + (255,))
        _CACHE[key] = im
    return _CACHE[key]


def ziel_teile(r):
    """Fadenkreuz in doppelter Auflösung: fester Teil (Kreuz, innerer Kreis) und drehender Ring mit Skala."""
    key = ("z", r)
    if key not in _CACHE:
        ss = 2
        R = r * ss
        g = 2 * R + 60 * ss
        c = g / 2
        farbe = SCHWARZ + (240,)
        fest = Image.new("RGBA", (g, g), (0, 0, 0, 0))
        ring = Image.new("RGBA", (g, g), (0, 0, 0, 0))
        df, dr = ImageDraw.Draw(fest), ImageDraw.Draw(ring)
        df.ellipse([c - 0.56 * R, c - 0.56 * R, c + 0.56 * R, c + 0.56 * R], outline=farbe, width=3 * ss)
        for k in range(4):
            a = k * math.pi / 2
            df.line([(c + 0.2 * R * math.cos(a), c + 0.2 * R * math.sin(a)),
                     (c + 1.16 * R * math.cos(a), c + 1.16 * R * math.sin(a))], fill=farbe, width=4 * ss)
        df.ellipse([c - 6 * ss, c - 6 * ss, c + 6 * ss, c + 6 * ss], fill=(214, 30, 36, 255))
        box = [c - R, c - R, c + R, c + R]
        for k in range(4):
            dr.arc(box, k * 90 + 12, k * 90 + 78, fill=farbe, width=7 * ss)
        for k in range(48):
            a = math.radians(k * 7.5)
            lang = 0.16 if k % 12 == 6 else 0.07
            dr.line([(c + 1.04 * R * math.cos(a), c + 1.04 * R * math.sin(a)),
                     (c + (1.04 + lang) * R * math.cos(a), c + (1.04 + lang) * R * math.sin(a))],
                    fill=farbe, width=(4 if lang > 0.1 else 2) * ss)
        _CACHE[key] = (fest, ring)
    return _CACHE[key]


# Verlauf der Todesfälle (schematisch, ohne Zahlen): Tag 0 = 30. 11. 1952, Smog 5.–9. 12., erhöht bis Februar
KX0, KX1, KYB, KYO, KTAGE = 90, 860, 540, 235, 110
NORMAL = 0.25


def kx(tag):
    return KX0 + (KX1 - KX0) * tag / KTAGE


def kurve_wert(tag):
    if tag < 5:
        return NORMAL
    if tag < 8.5:
        u = (tag - 5) / 3.5
        return NORMAL + (1 - NORMAL) * u * u * (3 - 2 * u)
    if tag < 10:
        return 1.0 - 0.06 * (tag - 8.5) / 1.5
    if tag < 16:
        u = (tag - 10) / 6
        return 0.94 - 0.42 * u * u * (3 - 2 * u)
    return NORMAL + 0.27 * math.exp(-(tag - 16) / 40)


def kurve_punkte():
    if "kp" not in _CACHE:
        tage = np.linspace(0, KTAGE, 420)
        rng = np.random.default_rng(52)
        rausch = gaussian_filter(rng.normal(0, 0.03, len(tage)), 2.0)
        v = np.array([kurve_wert(x) for x in tage]) + rausch
        _CACHE["kp"] = [(float(kx(a)), float(KYB - (KYB - KYO) * b)) for a, b in zip(tage, v)]
    return _CACHE["kp"]


def kurve_basis():
    if "kb" not in _CACHE:
        im = Image.new("RGBA", (PW, PH), (0, 0, 0, 0))
        d = ImageDraw.Draw(im)
        d.rectangle([kx(5), KYO - 34, kx(9.5), KYB], fill=SCHWARZ + (80,))
        d.text(((kx(5) + kx(9.5)) / 2, KYO - 40), "SMOG", font=F("anton", 36), fill=SCHWARZ + (255,), anchor="mb")
        for k in range(1, 5):
            y = KYB - k * (KYB - KYO) / 4.2
            d.line([(KX0, y), (KX1, y)], fill=SCHWARZ + (45,), width=2)
        yn = KYB - (KYB - KYO) * NORMAL
        for x in range(KX0, KX1, 30):
            d.line([(x, yn), (x + 15, yn)], fill=SCHWARZ + (210,), width=3)
        d.text((KX1, yn + 10), "NORMAL", font=F("mono", 22), fill=SCHWARZ + (255,), anchor="rt")
        d.line([(KX0, KYO - 40), (KX0, KYB)], fill=SCHWARZ + (255,), width=5)
        d.line([(KX0, KYB), (KX1 + 12, KYB)], fill=SCHWARZ + (255,), width=5)
        for tag in (1, 32, 63, 91):
            d.line([(kx(tag), KYB), (kx(tag), KYB + 12)], fill=SCHWARZ + (255,), width=3)
        for tag, name in ((16, "DEZ. 1952"), (47.5, "JAN. 1953"), (77, "FEB."), (100.5, "MÄRZ")):
            d.text((kx(tag), KYB + 14), name, font=F("mono", 22), fill=SCHWARZ + (255,), anchor="mt")
        _CACHE["kb"] = im
    return _CACHE["kb"]


_PLATTEN = {}


def platte(name, schild=None):
    key = (name, schild)
    if key not in _PLATTEN:
        im = SZ.laden(name).copy()
        if schild:
            d = ImageDraw.Draw(im)
            f = passend("anton", 96, schild, 560)
            d.text((1120, 212), schild, font=f, fill=(28, 4, 4), anchor="mm")
        _PLATTEN[key] = im
    return _PLATTEN[key]


_KICKS = []


def pumpen(t):
    """Bild pumpt mit der Kick: kurz 2,8 % (Eins) bzw. 1,4 % größer, klingt in ~0,1 s ab; in Beat-Aussetzern ruhig."""
    if not _KICKS:
        _KICKS.extend(P.kicks())
    k = max(0, np.searchsorted([a for a, _ in _KICKS], t + 1e-6) - 1)
    tk, staerke = _KICKS[k]
    if tk > t or t - tk > 0.6:
        return 1.0
    return 1 + 0.028 * staerke * math.exp(-(t - tk) / 0.10)


def kick_puls(t):
    """0..1: wie stark die letzte Kick gerade nachwirkt (für Lichter und Flackern)."""
    if not _KICKS:
        _KICKS.extend(P.kicks())
    k = max(0, np.searchsorted([a for a, _ in _KICKS], t + 1e-6) - 1)
    tk, staerke = _KICKS[k]
    if tk > t or t - tk > 0.6:
        return 0.0
    return min(1.0, 0.5 + staerke * 0.5) * math.exp(-(t - tk) / 0.12)


def kamerafahrt(c, t):
    e_ = P.einstellung(c, t)
    if e_["art"] == "orig":
        z0, z1, fx0, fy0, fx1, fy1 = c.get("kb", (1.0, 1.08, .5, .5, .5, .5))
        u = (t - c["t0"]) / max(0.1, c["t1"] - c["t0"])
        e = ease_inout(u) * 0.85 + 0.15 * clip01(u)
        name = c["bild"]
    else:
        (z0, fx0, fy0), (z1, fx1, fy1) = e_["von"], e_["nach"]
        u = clip01((t - e_["t"]) / max(0.1, e_["t_ende"] - e_["t"]))
        e = 0.35 * u + 0.65 * ease_out(u)           # zügig losfahren, dann ausrollen
        name = e_.get("bild") or c["bild"]
    z = z0 + (z1 - z0) * e
    fx, fy = fx0 + (fx1 - fx0) * e, fy0 + (fy1 - fy0) * e
    if e_["t"] > c["t0"] + 1e-6:                    # Schnitt in der Karte: kurzer Ruck (6 % größer, rastet ein)
        z *= 1 + 0.06 * (1 - ease_out(clip01((t - e_["t"]) / 0.14)))
    z *= pumpen(t)
    cw, ch = SZ.W / z, SZ.H / z
    cx = min(max(fx * SZ.W, cw / 2), SZ.W - cw / 2)
    cy = min(max(fy * SZ.H, ch / 2), SZ.H - ch / 2)
    im = platte(name, c.get("schild") if name == c["bild"] else None)
    box = (cx - cw / 2, cy - ch / 2, cx + cw / 2, cy + ch / 2)
    return im.resize((PW, PH), Image.BILINEAR, box=box), name, box


def _wasch_maske(layout):
    key = ("w", layout)
    if key not in _CACHE:
        y, x = np.ogrid[:PH, :PW]
        if layout == "links":
            m = np.exp(-(((x - 330) / 560) ** 2 + ((y - 170) / 250) ** 2))
        elif layout in ("mitte", "titel", "ende"):
            m = np.exp(-(((x - 540) / 600) ** 2 + ((y - 290) / 300) ** 2))
        elif layout == "kurve":
            m = np.full((PH, PW), 1.15)
        else:
            m = np.zeros((PH, PW))
        _CACHE[key] = (0.62 * m)[..., None].astype(np.float32)
    return _CACHE[key]


def _vignette():
    if "vig" not in _CACHE:
        y, x = np.ogrid[:PH, :PW]
        r = np.hypot((x - PW / 2) / (PW / 2), (y - PH / 2) / (PH / 2))
        v = 1 - 0.38 * np.clip(r - 0.45, 0, None) ** 1.6
        rand = np.ones(PH, np.float32)
        for k in range(30):
            rand[k] = rand[PH - 1 - k] = 0.45 + 0.55 * k / 30
        v = v * rand[:, None]
        v[34:36, :] *= 0.55
        v[PH - 37:PH - 35, :] *= 0.55
        _CACHE["vig"] = v[..., None].astype(np.float32)
    return _CACHE["vig"]


def _korn(i):
    key = ("korn", i % 6)
    if key not in _CACHE:
        # grobes, schwaches Korn (2×2-Klumpen): sieht nach Film aus, bläht die Datei aber nicht auf
        rng = np.random.default_rng(100 + i % 6)
        k = rng.normal(0, 3.2, (BH // 2, BW // 2)).astype(np.float32)
        k = np.asarray(Image.fromarray(k, mode="F").resize((BW, BH), Image.BILINEAR), dtype=np.float32)
        _CACHE[key] = k[..., None]
    return _CACHE[key]


# ---------------------------------------------------------------- Karte zeichnen
def setze(panel, im, x, y, skala=1.0, alpha=1.0, anker="lt"):
    if alpha <= 0.01:
        return
    if skala != 1.0:
        im = im.resize((max(1, int(im.width * skala)), max(1, int(im.height * skala))), Image.BICUBIC)
    if alpha < 1.0:
        a = im.split()[3].point(lambda v: int(v * alpha))
        im = im.copy()
        im.putalpha(a)
    if anker == "mm":
        x, y = x - im.width / 2, y - im.height / 2
    elif anker == "mt":
        x = x - im.width / 2
    elif anker == "lm":
        y = y - im.height / 2
    panel.alpha_composite(im, (int(round(x)), int(round(y))))


def pop(panel, im, x, y, tau, anker="lt"):
    if tau < 0:
        return
    s = 1 + 0.16 * (1 - ease_out(tau / 0.16))
    a = clip01(tau / 0.06)
    if anker == "lt":       # um die Mitte skalieren, Lage wie bei Skala 1
        x, y, anker = x + im.width / 2, y + im.height / 2, "mm"
    setze(panel, im, x, y, s, a, anker)


def wisch(panel, im, x, y, tau, dauer=0.14):
    if tau < 0:
        return
    w = int(im.width * ease_out(tau / dauer))
    if w > 0:
        panel.alpha_composite(im.crop((0, 0, w, im.height)), (int(x), int(y)))


def hintergrundwort(text):
    """Wort in riesiger Schrift, dunkelrot und halb durchsichtig (wie in der Referenz „SCHON“ hinter „SCHON WIEDER?“)."""
    key = ("hw", text)
    if key not in _CACHE:
        f = F("anton", 520)
        im, _ = text_bild(text, f, (96, 6, 10))
        a = im.split()[3].point(lambda v: int(v * 0.42))
        im = im.copy()
        im.putalpha(a)
        _CACHE[key] = im
    return _CACHE[key]


def streifen(p, rng, n, weite):
    """Versetzte waagerechte Bildstreifen (Glitch)."""
    for _ in range(n):
        y0 = int(rng.integers(0, PH - 30))
        hgt = int(rng.integers(6, 46))
        p[y0:y0 + hgt] = np.roll(p[y0:y0 + hgt], int(rng.integers(-weite, weite + 1)), axis=1)


FLACKER = np.array([236, 64, 58], np.float32)


def aufflackern(p, nr, i, staerke=1.0):
    """Schnitt wie in der Referenz (Rote Fakten): Bild 0 hell ausgewaschen (fast einfarbig, das neue Bild schimmert
    durch), Bild 1 waagerecht verschmiert mit Geisterbild, Bild 2 versetzte Streifen und Farbversatz, dann ruhig."""
    rng = np.random.default_rng(i)
    if nr == 0:
        a = 0.74 * staerke
        p = p * (1 - a) + FLACKER * a
    elif nr == 1:
        unscharf = uniform_filter1d(p, size=int(15 + 60 * staerke), axis=1, mode="nearest")
        geist = np.roll(p, -int(40 * staerke), axis=1)
        p = 0.45 * unscharf + 0.30 * p + 0.25 * geist
        p = p * (1 - 0.2 * staerke) + FLACKER * 0.2 * staerke
        streifen(p, rng, int(3 + 4 * staerke), int(10 + 34 * staerke))
    elif nr == 2:
        streifen(p, rng, int(2 + 3 * staerke), int(6 + 18 * staerke))
        p[..., 0] = np.roll(p[..., 0], 3, axis=1)
        p[..., 2] = np.roll(p[..., 2], -2, axis=1)
    return p


def zahl_text(z, wert):
    s = f"{int(round(wert)):,}".replace(",", ".")
    return z["fmt"].format(s)


def karte(c, t):
    """Panel (RGBA, 1080×608) und Erschütterung (dx, dy, blitz) zur Zeit t."""
    bild, name, box = kamerafahrt(c, t)
    layout = c.get("layout", "links")
    arr = np.array(bild.convert("RGB"), dtype=np.float32)
    arr = BL.anwenden(arr, name, box, t, t - c["t0"], kick_puls(t))     # Smog, Rauch, Flocken, Lichter, …
    m = _wasch_maske(layout)
    if m.any():
        arr = arr * (1 - m) + np.array([206, 34, 28], np.float32) * m
    if layout in ("titel", "ende"):
        arr *= 0.85
    panel = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8)).convert("RGBA")
    if "wort" in c:                     # riesiges Hintergrundwort hinter der Schrift, zieht langsam zur Seite
        hw = hintergrundwort(c["wort"])
        u = (t - c["t0"]) / max(0.1, c["t1"] - c["t0"])
        x = PW / 2 + 70 - 150 * u
        setze(panel, hw, x, PH / 2 + 10, 1.0 + 0.04 * u, 1.0, "mm")
    d = ImageDraw.Draw(panel)
    y_stapel = 40

    if layout == "links":
        y = 40
        if "gross" in c:
            f = passend("anton", 104, c["gross"][0], RECHTS_MAX - 2 * RAND)
            im, _ = text_bild(c["gross"][0], f, SCHWARZ)
            pop(panel, im, RAND, y, t - c["gross_t"])
            y += im.height + 2
        if "klein" in c:
            f = passend("anton", 66, c["klein"][0], RECHTS_MAX - 2 * RAND)
            im, _ = text_bild(c["klein"][0], f, SCHWARZ)
            wisch(panel, im, RAND + 2, y, t - c["klein_t"])
            y += im.height + 10
        if "mini" in c:
            n = int(clip01((t - c["mini_t"]) / (len(c["mini"][0]) / TIPPEN)) * len(c["mini"][0]))
            if t >= c["mini_t"] and n > 0:
                im, _ = text_bild(c["mini"][0][:n], F("mono", 24), SCHWARZ, abstand=2)
                panel.alpha_composite(im, (RAND + 4, int(y)))
            y += 34
        y_stapel = y
    elif layout == "mitte":
        if "ueber" in c and t >= c["ueber_t"]:
            im, _ = text_bild(c["ueber"][0], passend("anton", 54, c["ueber"][0], MITTE_MAX), SCHWARZ)
            pop(panel, im, PW / 2, 92, t - c["ueber_t"], "mm")
        if "gross" in c and t >= c["gross_t"]:
            tau = t - c["gross_t"]
            im, _ = text_bild(c["gross"][0], passend("anton", 190, c["gross"][0], MITTE_MAX), SCHWARZ)
            setze(panel, im, PW / 2, 262, 1 + 0.14 * (1 - ease_out(tau / 0.18)), clip01(tau / 0.05), "mm")
        if "zahl" in c and t >= c["zahl_t"]:
            z = c["zahl"]
            tau = t - c["zahl_t"]
            wert = z["ziel"] * (ease_out(tau / z["dauer"]) if z["dauer"] > 0 else 1.0)
            txt = zahl_text(z, wert)
            f = passend("anton", 200, zahl_text(z, z["ziel"]), MITTE_MAX)
            im, _ = text_bild(txt, f, SCHWARZ)
            s = 1 + 0.12 * (1 - ease_out(tau / 0.18))
            setze(panel, im, PW / 2, 262, s, 1.0 if c.get("sofort") else clip01(tau / 0.05), "mm")
        if "label" in c and t >= c["label_t"]:
            im, _ = text_bild(c["label"][0], passend("anton", 66, c["label"][0], MITTE_MAX), SCHWARZ)
            pop(panel, im, PW / 2, 432, t - c["label_t"], "mm")
        if "mini" in c and t >= c["mini_t"]:
            n = int(clip01((t - c["mini_t"]) / (len(c["mini"][0]) / TIPPEN)) * len(c["mini"][0]))
            if n:
                im, _ = text_bild(c["mini"][0][:n], F("mono", 24), SCHWARZ, abstand=2)
                full, _ = text_bild(c["mini"][0], F("mono", 24), SCHWARZ, abstand=2)
                panel.alpha_composite(im, (int(PW / 2 - full.width / 2), 492))
    elif layout == "kurve":
        panel.alpha_composite(kurve_basis())
        if "gross" in c and t >= c["gross_t"]:
            im, _ = text_bild(c["gross"][0], passend("anton", 70, c["gross"][0], RECHTS_MAX - 2 * RAND), SCHWARZ)
            pop(panel, im, RAND, 22, t - c["gross_t"])
        if "mini" in c and t >= c["mini_t"]:
            n = int(clip01((t - c["mini_t"]) / (len(c["mini"][0]) / TIPPEN)) * len(c["mini"][0]))
            if n:
                im, _ = text_bild(c["mini"][0][:n], F("mono", 22), SCHWARZ, abstand=2)
                panel.alpha_composite(im, (RAND + 4, 112))
        if t >= c["kurve_t"]:
            u = ease_inout((t - c["kurve_t"]) / c["kurve"]["dauer"]) * 0.9 + 0.1 * clip01(
                (t - c["kurve_t"]) / c["kurve"]["dauer"])
            pts = kurve_punkte()
            n = max(2, int(u * len(pts)))
            lage = Image.new("RGBA", (PW, PH), (0, 0, 0, 0))
            dl = ImageDraw.Draw(lage)
            dl.polygon([(pts[0][0], KYB)] + pts[:n] + [(pts[n - 1][0], KYB)], fill=SCHWARZ + (70,))
            panel.alpha_composite(lage)
            d.line(pts[:n], fill=SCHWARZ + (255,), width=8, joint="curve")
            x, y = pts[n - 1]
            d.ellipse([x - 11, y - 11, x + 11, y + 11], fill=CREME + (255,), outline=SCHWARZ + (255,), width=4)
    elif layout == "titel":
        u = clip01((t - c["t0"]) / 0.25)
        bw, bh = 660, 300
        x0, y0 = PW / 2 - bw / 2, PH / 2 - bh / 2 + (1 - ease_out(u)) * 40
        d.rectangle([x0, y0, x0 + bw, y0 + bh], fill=(12, 2, 3, int(240 * u)))
        d.rectangle([x0, y0, x0 + bw, y0 + bh], outline=(214, 30, 36, int(255 * u)), width=4)
        if "gross" in c and t >= c["gross_t"]:
            n = int(clip01((t - c["gross_t"]) / (len(c["gross"][0]) / (TIPPEN + 4))) * len(c["gross"][0]))
            im, _ = text_bild(c["gross"][0][:max(1, n)], F("mono", 28), CREME, abstand=3)
            panel.alpha_composite(im, (int(x0 + 30), int(y0 + 28)))
    elif layout == "ende":
        if "gross" in c and t >= c["gross_t"]:
            im, _ = text_bild(c["gross"][0], F("anton", 104), SCHWARZ)
            pop(panel, im, PW / 2, 150, t - c["gross_t"], "mm")
        if "folgen_t" in c and t >= c["folgen_t"]:
            tau = t - c["folgen_t"]
            s = 0.6 + 0.4 * ease_back(tau / 0.3)
            s *= 1 + 0.045 * math.sin(max(0.0, tau - 0.3) * 2 * math.pi * 1.6)
            setze(panel, pille(), 440, 372, s, clip01(tau / 0.08), "mm")
            if tau > 0.25:      # Pfeil zum Folgen-Knopf (rechts, etwa x 948, y 880 im Bild)
                a = clip01((tau - 0.25) / 0.2)
                x1, y1 = 650 + 190 * a, 340 - 80 * a
                d.line([(650, 340), (x1, y1)], fill=CREME + (255,), width=12)
                if a >= 1:
                    d.polygon([(870, 247), (822, 248), (850, 290)], fill=CREME + (255,))

    if "balken" in c:
        x, y = c.get("balken_xy", (RAND, y_stapel + 6))
        for k, (text, _w) in enumerate(c["balken"]):
            gr = c.get("balken_gr", 60)
            while gr > 30 and balken_bild(text, gr).width > RECHTS_MAX - x:
                gr -= 4
            im = balken_bild(text, gr)
            tau = t - c["balken_t"][k]
            if tau >= 0:
                u = ease_out(tau / 0.15)
                w = max(1, int(im.width * u))
                panel.alpha_composite(im.crop((0, 0, w, im.height)), (int(x), int(y)))
                if u < 0.98:                                  # heller Rand vorn, solange der Kasten wächst
                    d.rectangle([x + w - 7, y, x + w, y + im.height], fill=CREME + (255,))
            y += im.height + 12

    if "ziel" in c and t >= c["ziel_t"]:
        x, y, r, _w = c["ziel"]
        tau = t - c["ziel_t"]
        fest, ring = ziel_teile(r)
        im = fest.copy()
        im.alpha_composite(ring.rotate(-28 * tau - 40 * (1 - ease_out(tau / 0.35)), resample=Image.BICUBIC))
        im = im.resize((im.width // 2, im.height // 2), Image.LANCZOS)
        a = clip01(tau / 0.08)
        if 0.3 < tau < 0.52 and int(tau * 28) % 2 == 0:      # Einrasten: kurzes Blinken
            a *= 0.3
        setze(panel, im, x, y, 1 + 0.75 * (1 - ease_out(tau / 0.3)), a, "mm")

    for k, (name, _w, x, y, gr) in enumerate(c.get("icons", [])):
        tau = t - c["icons_t"][k]
        if tau >= 0:
            im = icon_bild(name, gr)
            if name != "kopf":
                setze(panel, halo(int(max(im.width, im.height) * 1.9)), x, y - im.height / 2, 1.0,
                      0.85 * clip01(tau / 0.1), "mm")
            s = 0.55 + 0.45 * ease_back(tau / 0.22)
            setze(panel, im, x, y - im.height / 2 if name != "kopf" else y - im.height / 2, s, clip01(tau / 0.06),
                  "mm")

    dx = dy = 0.0
    blitz = 0.0
    if "stempel" in c and t >= c["stempel_t"]:
        text, _w, x, y, rot = c["stempel"][:5]
        stil = c["stempel"][5] if len(c["stempel"]) > 5 else "voll"
        im = stempel_bild(text, stil, rot, hash(text) % 1000)
        x = min(x, RECHTS_MAX - im.width / 2)
        tau = t - c["stempel_t"]
        if tau < P.SLAM:
            s = 2.3 - 1.3 * (tau / P.SLAM) ** 2
            setze(panel, im, x, y, s, clip01(tau / 0.04) * 0.9, "mm")
        else:
            setze(panel, im, x, y, 1.0, 1.0, "mm")
            nach = tau - P.SLAM
            if nach < 0.4:
                amp = 13 * math.exp(-nach / 0.09)
                dx = amp * math.sin(2 * math.pi * 17 * nach)
                dy = 0.6 * amp * math.cos(2 * math.pi * 13 * nach)
                blitz = max(0.0, 1 - nach / 0.07) * 0.22
    return panel, dx, dy, blitz


def bild(ks, i):
    t = (i - 1) / FPS
    c = next(k for k in reversed(ks) if k["t0"] <= t + 1e-6)
    panel, dx, dy, blitz = karte(c, t)
    p = np.asarray(panel.convert("RGB"), dtype=np.float32) * _vignette()
    # Aufflackern bei jedem Schnitt (Kartenwechsel und Schnitte im Takt), wie in der Referenz
    e_ = P.einstellung(c, t)
    nr_e = int(math.floor((t - e_["t"]) * FPS + 1e-6))      # erstes Bild nach dem Schnitt = 0 (auch wenn der Schlag zwischen zwei Bildern liegt)
    if nr_e < 3:
        p = aufflackern(p, nr_e, i, 0.85 if e_["t"] <= 0 else 1.0)
    else:
        # Eins des Takts ohne Schnitt in der Nähe: schwächer aufflackern (Effekt auf dem Beat)
        if "schnittzeiten" not in _CACHE:
            _CACHE["schnittzeiten"] = np.array(sorted(e["t"] for k in ks for e in k["einstellungen"]))
        if not _KICKS:
            _KICKS.extend(P.kicks())
        k = max(0, np.searchsorted([x for x, _ in _KICKS], t + 1e-6) - 1)
        tk, staerke = _KICKS[k]
        nr_k = int(math.floor((t - tk) * FPS + 1e-6))
        if staerke >= 1 and 0 <= nr_k < 2 and np.min(np.abs(_CACHE["schnittzeiten"] - tk)) > 0.45:
            p = aufflackern(p, nr_k, i, 0.42)
    # alter Film: leichtes Flackern, Kratzer, Staub
    rng = np.random.default_rng(10_000 + i)
    p *= 1 + 0.03 * (rng.random() - 0.5)
    for _ in range(int(rng.integers(0, 3))):
        x = int(rng.integers(0, PW - 2))
        hell = rng.random() < 0.5
        p[:, x:x + 2] = p[:, x:x + 2] * 0.7 + (60 if hell else 0) * 0.3
    for _ in range(int(rng.integers(2, 8))):
        x, y = int(rng.integers(0, PW - 4)), int(rng.integers(0, PH - 4))
        r = int(rng.integers(1, 3))
        p[y:y + r + 1, x:x + r + 1] *= 0.45
    if blitz:
        p = p * (1 + blitz) + 18 * blitz
    p = np.clip(p, 0, 255)
    # Hintergrund: stark vergrößerte, unscharfe, dunklere Kopie des Felds
    klein = Image.fromarray(p.astype(np.uint8)).resize((PW // 8, PH // 8), Image.BILINEAR)
    kw = BW / 3.1 / 8
    x0 = (klein.width - kw) / 2
    hg = klein.resize((BW // 4, BH // 4), Image.BICUBIC, box=(x0, 0, x0 + kw, klein.height))
    hg = np.asarray(hg, dtype=np.float32)
    hg = gaussian_filter(hg, (6, 6, 0))
    hg = np.asarray(Image.fromarray(np.clip(hg, 0, 255).astype(np.uint8)).resize((BW, BH), Image.BICUBIC),
                    dtype=np.float32)
    yy = np.arange(BH, dtype=np.float32)
    nah = np.minimum(np.abs(yy - PY), np.abs(yy - (PY + PH)))
    schatten = 0.38 + 0.30 * (1 - np.exp(-nah / 150))
    frame = hg * schatten[:, None, None]
    ox, oy = int(round(dx)), int(round(dy))
    ya, yb = PY + oy, PY + oy + PH
    xa, xb = max(0, ox), min(BW, PW + ox)
    frame[ya:yb, xa:xb] = p[:, xa - ox:xb - ox]
    frame += _korn(i)
    return Image.fromarray(np.clip(frame, 0, 255).astype(np.uint8))


def main():
    ks = P.karten()
    if sys.argv[1] == "standbild":
        t = float(sys.argv[2])
        bild(ks, int(round(t * FPS)) + 1).save(sys.argv[3])
        return
    von, bis = int(sys.argv[1]), int(sys.argv[2])
    ordner = sys.argv[3] if len(sys.argv) > 3 else os.path.join(HERE, "build", "frames")
    os.makedirs(ordner, exist_ok=True)
    for i in range(von, bis + 1):
        bild(ks, i).save(os.path.join(ordner, f"f_{i:05d}.jpg"), quality=90)
        if i % 150 == 0:
            print(f"{i}/{bis}", flush=True)


if __name__ == "__main__":
    main()
