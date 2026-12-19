"""Schnitt SO HIGH · Weihnachts-Special „Heiligabend-Bingo“: warmes Wohnzimmerlicht mit leuchtenden Kerzen und
Lichterketten, Wort-für-Wort-Untertitel (Schlüsselwörter gelb, kleine Wörter kleiner; Oma rosa, Mama grün, Papa
hellblau), Schilder („576 STUNDEN“, „+100 HP“), die Bingo-Karte (fliegt bei „Bingo“ groß ins Bild, sitzt danach klein
oben links; je Feld ein Stempel mit Namensschild; bei „Bingo!“ wieder groß mit BINGO-Schriftzug), Refrain-Effekt
(Ranzoom, wackelndes HIGH, Funkeln), FOLGEN-Pfeil zum Profilbild bei „Und folg ihm“.

  python3 assemble.py <frames-ordner> [vorschau t1,t2,…]     vorschau: Standbilder nach build/check_<t>.png
"""
import json
import math
import os
import re
import subprocess
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
BUILD = os.path.join(HERE, "build")
OUT = os.path.join(HERE, "out")
FONT = os.path.join(HERE, "assets", "fonts", "Nunito-Black.ttf")
FPS = 30
W, H = 1080, 1920
TL = json.load(open(os.path.join(HERE, "timeline.json"), encoding="utf-8"))
SHOTS = json.load(open(os.path.join(BUILD, "shots.json"), encoding="utf-8"))
LINE = {l["id"]: l for l in TL["lines"]}
TOTAL = TL["total"]


def WT(i, k):
    """Beginn von Wort k der Zeile i (s)."""
    return LINE[i]["start"] + LINE[i]["words"][k][0]


def WE(i, k):
    """Ende von Wort k der Zeile i (s)."""
    return LINE[i]["start"] + LINE[i]["words"][k][1]


def shot_by_id(sid):
    return next(s for s in SHOTS if s["id"] == sid)


def set_ende(t):
    """Ende der Einstellung, die zur Zeit t läuft."""
    for s in SHOTS:
        if s["t0"] <= t + 1e-6 < s["t1"]:
            return s["t1"]
    return TOTAL


GELB = (255, 210, 31)
WEISS = (255, 255, 255)
ROT = (255, 59, 48)
DUNKEL = (20, 16, 26)
EIS = (214, 240, 255)
ROSA = (255, 178, 214)     # Folge 8: Mama am Telefon
FARBE_WER = {"oma": ROSA, "mama": (150, 236, 160), "papa": (170, 212, 255)}
EIS_DUNKEL = (14, 70, 150)
CAP_Y = 1180                 # Mitte der Wort-Untertitel (unten in der sicheren Zone, unter den Gesichtern)
CAP_Y_SHOT = {}
WORT_MAX = 840               # größte Wortbreite: frei von den TikTok-Knöpfen rechts (ab x ≈ 960)
# Schilder, die nicht auf der Standardposition sitzen: Text -> (dx, y-Mitte)
SCHILD_POS = {"576 STUNDEN": (70, 560), "+100 HP": (180, 640)}   # rechts neben der kleinen Bingo-Karte
SCHILD_T = {}
GER_FARBE = {"FLUPP": (255, 214, 70), "HICKS": (255, 150, 200), "ZISCH": (150, 236, 160), "WAU WAU": (255, 150, 60),
             "LA LA LAAA": (255, 255, 255), "#@!%!": (255, 90, 90), "KLOPF KLOPF": (255, 214, 70),
             "GRRR": (255, 140, 60), "TATÜTATA": (110, 175, 255),
             "SNIFF": (150, 236, 160), "MIAU": (255, 150, 200), "MIAU!": (200, 160, 255), "MAMPF": (255, 176, 0),
             "GÄÄÄHN": (196, 168, 255), "RUMMS": (255, 140, 60)}
KLEIN = {"du", "so", "ist", "die", "der", "den", "am", "es", "er", "in", "im", "und", "da", "mit", "zu", "dir", "ein",
         "eine", "einen", "für", "das", "wie", "alle", "auf", "dein", "dich", "an", "was", "seit", "zum", "mal", "sind",
         "dann", "doch", "wenn", "sich"}
_F = {}


def font(sz):
    if sz not in _F:
        _F[sz] = ImageFont.truetype(FONT, sz)
    return _F[sz]


def ease(x):
    x = min(1.0, max(0.0, x))
    return 1 - (1 - x) ** 3


def norm(w):
    return re.sub(r"[^\wäöüß-]", "", w.lower())


def mit_schatten(img, blur=7, dy=6, alpha=0.55):
    sh = Image.new("RGBA", img.size, (0, 0, 0, 0))
    sh.putalpha(img.getchannel("A").filter(ImageFilter.GaussianBlur(blur)).point(lambda v: int(v * alpha)))
    out = Image.new("RGBA", (img.width, img.height + dy), (0, 0, 0, 0))
    out.alpha_composite(sh, (0, dy))
    out.alpha_composite(img, (0, 0))
    return out


def text_bild(text, size, col, stroke=None, stroke_col=DUNKEL, pad=30, maxb=None):
    """maxb: größte Textbreite in px; lange Wörter werden so lange verkleinert, bis sie passen."""
    d0 = ImageDraw.Draw(Image.new("RGBA", (10, 10)))
    while True:
        f = font(size)
        st = stroke if stroke is not None else max(6, size // 12)
        bb = d0.textbbox((0, 0), text, font=f, stroke_width=st)
        if maxb is None or bb[2] - bb[0] <= maxb or size <= 40:
            break
        size = max(40, min(size - 1, int(size * maxb / (bb[2] - bb[0]))))
    img = Image.new("RGBA", (bb[2] - bb[0] + 2 * pad, bb[3] - bb[1] + 2 * pad), (0, 0, 0, 0))
    ImageDraw.Draw(img).text((pad - bb[0], pad - bb[1]), text, font=f, fill=col, stroke_width=st,
                             stroke_fill=stroke_col)
    return mit_schatten(img)


# ---------------------------------------------------------------- Wort-Untertitel
def anzeige(w):
    w = w.replace("…", "").strip()
    w = re.sub(r"[.,:;]+$", "", w)
    return w.upper()


WORTE = []      # dict(t0, t1, img, high)
for l in TL["lines"]:
    if l.get("sprechblase"):
        continue
    gelb = {norm(g) for g in l["gelb"]}
    ws = l["words"]
    rk = l.get("refrain")
    for i, (a, b, w) in enumerate(ws):
        t0 = l["start"] + a
        t1 = l["start"] + (ws[i + 1][0] if i + 1 < len(ws) else b + 0.18)
        key = norm(w).replace("hai", "high")
        high = rk is not None and i == rk + 4
        if high:
            img = text_bild(anzeige(w), 176, GELB, stroke=13, maxb=WORT_MAX)
        elif key in gelb or key.strip("-") in gelb:
            img = text_bild(anzeige(w), 128, GELB, maxb=WORT_MAX)
        elif key in KLEIN:
            img = text_bild(anzeige(w), 88, FARBE_WER.get(l["who"], WEISS), maxb=WORT_MAX)
        else:
            img = text_bild(anzeige(w), 118, FARBE_WER.get(l["who"], WEISS), maxb=WORT_MAX)
        WORTE.append(dict(t0=t0 - 0.03, t1=t1, img=img, high=high))
WORTE.sort(key=lambda x: x["t0"])
for cur, nxt in zip(WORTE, WORTE[1:]):
    cur["t1"] = min(cur["t1"], nxt["t0"]) if nxt["t0"] - cur["t1"] < 0.4 else cur["t1"]


# ---------------------------------------------------------------- Schilder
def pille(text, size, bg, fg, icon=None):
    f = font(size)
    d0 = ImageDraw.Draw(Image.new("RGBA", (10, 10)))
    tw = d0.textlength(text, font=f)
    ih = int(size * 1.0) if icon else 0
    w, h = int(tw + 2 * size * 0.55 + ih + (size * 0.3 if icon else 0)), int(size * 1.45)
    img = Image.new("RGBA", (w + 20, h + 20), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.rounded_rectangle((10, 10, 10 + w, 10 + h), radius=h // 2, fill=bg, outline=DUNKEL, width=6)
    x = 10 + size * 0.55
    if icon:
        icon(d, int(x), int(10 + (h - ih) / 2), ih, fg)
        x += ih + size * 0.3
    d.text((x, 10 + (h - size * 1.2) / 2), text, font=f, fill=fg)
    return mit_schatten(img)


def icon_uhr(d, x, y, s, col):
    d.ellipse((x, y, x + s, y + s), outline=col, width=max(4, s // 9))
    cx, cy = x + s / 2, y + s / 2
    d.line((cx, cy, cx, y + s * 0.2), fill=col, width=max(4, s // 10))
    d.line((cx, cy, x + s * 0.75, cy), fill=col, width=max(4, s // 10))


def icon_haken(d, x, y, s, col):
    """Grüner Kreis mit weißem Haken (die Schriften haben kein ✔)."""
    d.ellipse((x, y, x + s, y + s), fill=(52, 199, 89), outline=DUNKEL, width=max(4, s // 12))
    w = max(6, s // 7)
    d.line((x + s * 0.26, y + s * 0.53, x + s * 0.43, y + s * 0.70, x + s * 0.75, y + s * 0.32), fill=(255, 255, 255),
           width=w, joint="curve")


def icon_handy(d, x, y, s, col):
    d.rounded_rectangle((x + s * 0.22, y, x + s * 0.78, y + s), radius=s // 8, outline=col, width=max(4, s // 10))
    d.ellipse((x + s * 0.44, y + s * 0.8, x + s * 0.56, y + s * 0.92), fill=col)


def icon_auge(d, x, y, s, col):
    """Auge (Zuschauerzahl): Mandelform mit Pupille."""
    w = max(4, s // 10)
    d.chord((x, y + s * 0.18, x + s, y + s * 1.02), 200, 340, outline=col, width=w)
    d.chord((x, y - s * 0.02, x + s, y + s * 0.82), 20, 160, outline=col, width=w)
    d.ellipse((x + s * 0.32, y + s * 0.32, x + s * 0.68, y + s * 0.68), fill=col)


def icon_thermo(d, x, y, s, col):
    """Thermometer: schmale Röhre, rote Kugel, kaum Quecksilber (kalt)."""
    cx, w, r = x + s / 2, s * 0.26, s * 0.21
    d.rounded_rectangle((cx - w / 2, y, cx + w / 2, y + s - r), radius=int(w / 2), fill=(255, 255, 255), outline=col,
                        width=max(4, s // 13))
    d.ellipse((cx - r, y + s - 2 * r, cx + r, y + s), fill=(232, 48, 44), outline=col, width=max(4, s // 14))
    d.rectangle((cx - w * 0.17, y + s * 0.62, cx + w * 0.17, y + s - r), fill=(232, 48, 44))


def kalt_bild(text, size=88):
    """Eisblaue Pille mit Thermometer, darunter hängen Eiszapfen."""
    f = font(size)
    d0 = ImageDraw.Draw(Image.new("RGBA", (10, 10)))
    tw = d0.textlength(text, font=f)
    ih = int(size)
    w, h = int(tw + 2 * size * 0.55 + ih + size * 0.3), int(size * 1.45)
    img = Image.new("RGBA", (w + 20, h + 20 + 56), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    rng = np.random.default_rng(3)
    x = 10 + h * 0.45
    while x < 10 + w - h * 0.5:
        b, l = rng.uniform(15, 24), rng.uniform(22, 52)
        d.polygon([(x, 10 + h - 10), (x + b, 10 + h - 10), (x + b * 0.5, 10 + h + l)], fill=(240, 250, 255),
                  outline=DUNKEL, width=4)
        x += b + rng.uniform(5, 18)
    d.rounded_rectangle((10, 10, 10 + w, 10 + h), radius=h // 2, fill=EIS, outline=DUNKEL, width=6)
    x = 10 + size * 0.55
    icon_thermo(d, int(x), int(10 + (h - ih) / 2), ih, EIS_DUNKEL)
    x += ih + size * 0.3
    d.text((x, 10 + (h - size * 1.2) / 2), text, font=f, fill=EIS_DUNKEL)
    return mit_schatten(img)


def icon_herz(d, x, y, s, col):
    """Rotes Herz (Leben) mit dunklem Rand."""
    pts = []
    for j in range(60):
        a = 2 * math.pi * j / 60
        hx = 16 * math.sin(a) ** 3
        hy = 13 * math.cos(a) - 5 * math.cos(2 * a) - 2 * math.cos(3 * a) - math.cos(4 * a)
        pts.append((x + s / 2 + hx * s / 34, y + s * 0.47 - hy * s / 34))
    d.polygon(pts, fill=(235, 52, 64), outline=DUNKEL, width=max(4, s // 14))
    d.ellipse((x + s * 0.24, y + s * 0.2, x + s * 0.38, y + s * 0.34), fill=(255, 190, 196))


def stern5(d, cx, cy, r, fill, outline=DUNKEL, width=6):
    pts = []
    for j in range(10):
        a = -math.pi / 2 + j * math.pi / 5
        rr = r if j % 2 == 0 else r * 0.47
        pts.append((cx + rr * math.cos(a), cy + rr * math.sin(a)))
    d.polygon(pts, fill=fill, outline=outline, width=width)


def sterne_bild(n=5, r=62):
    """Fünf goldene Sterne nebeneinander (die Schrift hat kein ★); jede Zelle ist 2,2·r breit."""
    zelle = int(r * 2.2)
    img = Image.new("RGBA", (zelle * n + 20, int(r * 2.3) + 20), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    for j in range(n):
        cx, cy = 10 + zelle * j + zelle / 2, 10 + r * 1.15
        stern5(d, cx, cy + 4, r, (255, 196, 0), width=7)
        stern5(d, cx - r * 0.12, cy - r * 0.05, r * 0.42, (255, 236, 140), outline=None, width=0)
    return mit_schatten(img), zelle


def geraeusch_bild(text, col=(255, 176, 0), size=112):
    return text_bild(text, size, col, stroke=11, stroke_col=DUNKEL)


SCHILDER = []
_seite = 1
for k, e in enumerate([e for e in TL["events"] if e["kind"] == "schild"]):
    art, text = e["art"], e["text"]
    if art == "uhr":
        img = pille(text, 70, (255, 255, 255), DUNKEL, icon=icon_uhr)
    elif art == "handy":
        img = pille(text, 78, (255, 255, 255), DUNKEL, icon=icon_handy)
    elif art == "kalt":
        img = kalt_bild(text)
    elif art == "geraeusch":
        img = geraeusch_bild(text, GER_FARBE.get(text, (255, 176, 0)))
    elif art == "rot":
        img = text_bild(text, 124, ROT, stroke=11, maxb=900)
    elif art == "haken":
        img = pille(text, 74, (255, 255, 255), DUNKEL, icon=icon_haken)
    elif art == "klein":
        img = pille(text, 70, GELB, DUNKEL)
    elif art == "auge":
        img = pille(text, 74, (255, 255, 255), DUNKEL, icon=icon_auge)
    elif text == "VIP":
        img = pille(text, 84, GELB, DUNKEL)
    elif art == "minus":       # S2F4: Punktabzug, rote Pille
        img = pille(text.replace("-", "−"), 78, (232, 48, 44), (255, 255, 255))
    elif art == "plus":        # S2F4: Leben dazu, weiße Pille mit Herz, grüne Schrift
        img = pille(text, 80, (255, 255, 255), (28, 150, 64), icon=icon_herz)
    elif art == "sterne":      # S2F4: fünf Sterne, erscheinen nacheinander (Zellbreite für compose)
        img, zelle_st = sterne_bild()
    else:
        img = text_bild(text, 96, WEISS)
    _seite = -_seite
    winkel = {"uhr": 0.0, "kalt": -4.0, "haken": -3.0, "sterne": 0.0}.get(art, (-7.0 if _seite > 0 else 6.0))
    if winkel:
        img = img.rotate(winkel, resample=Image.BICUBIC, expand=True)
    dx = {"uhr": 0, "kalt": 0, "sterne": 0}.get(art, 170 * _seite)
    y = {"uhr": 640, "kalt": 470, "handy": 430, "sterne": 420}.get(art, 600)
    if text in SCHILD_POS:
        dx, y = SCHILD_POS[text]
    t_s = SCHILD_T.get(text, e["t"])
    dauer = 1.15
    rest = set_ende(t_s) - 0.02 - t_s            # Folge 4: jedes Schild endet am Schnitt (gehört zu seinem Bild),
    if rest >= 0.35:                             # außer es stünde dann kürzer als 0,35 s
        dauer = min(dauer, rest)
    SCHILDER.append(dict(t0=t_s, t1=t_s + dauer, img=img, x=(W - img.width) // 2 + dx, y=y - img.height // 2,
                         art=art, zelle=zelle_st if art == "sterne" else 0))
SCHILDER.sort(key=lambda x: x["t0"])
for cur, nxt in zip(SCHILDER, SCHILDER[1:]):     # nicht zwei Schilder übereinander
    cur["t1"] = min(cur["t1"], nxt["t0"] - 0.02)


# ---------------------------------------------------------------- Sprechblasen
def blase(text, gelb_w=(), schwanz="links"):
    f = font(80)
    d0 = ImageDraw.Draw(Image.new("RGBA", (10, 10)))
    worte = text.split()
    zeilen, cur = [], []
    for w in worte:
        if cur and d0.textlength(" ".join(cur + [w]), font=f) > 760:
            zeilen.append(cur)
            cur = [w]
        else:
            cur.append(w)
    zeilen.append(cur)
    lh = 96
    tw = max(d0.textlength(" ".join(z), font=f) for z in zeilen)
    bw, bh = int(tw + 110), int(lh * len(zeilen) + 70)
    img = Image.new("RGBA", (bw + 40, bh + 110), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    bg = (255, 255, 255)
    if schwanz == "links":
        aussen, innen = [(70, bh), (150, bh), (60, bh + 90)], [(76, bh + 10), (144, bh + 10), (66, bh + 78)]
    elif schwanz == "mitte":      # Folge 7: Spitze mittig nach unten (Sprecher unter der Blase)
        cx = 20 + bw // 2
        aussen = [(cx - 42, bh), (cx + 42, bh), (cx, bh + 92)]
        innen = [(cx - 36, bh + 10), (cx + 36, bh + 10), (cx, bh + 80)]
    else:
        xr = bw + 40
        aussen = [(xr - 70, bh), (xr - 150, bh), (xr - 60, bh + 90)]
        innen = [(xr - 76, bh + 10), (xr - 144, bh + 10), (xr - 66, bh + 78)]
    d.polygon(aussen, fill=bg, outline=DUNKEL, width=7)
    d.rounded_rectangle((20, 20, 20 + bw, 20 + bh), radius=48, fill=bg, outline=DUNKEL, width=7)
    d.polygon(innen, fill=bg)
    y = 20 + 35
    for z in zeilen:
        x = 20 + (bw - d0.textlength(" ".join(z), font=f)) / 2
        for w in z:
            col = (230, 160, 0) if norm(w) in gelb_w else DUNKEL
            d.text((x, y), w, font=f, fill=col)
            x += d0.textlength(w + " ", font=f)
        y += lh
    return mit_schatten(img)


BLASE_POS = {"kassierer": (0, 290, "mitte"), "mama": (0, 290, "links")}   # wer -> (dx, y oben, Schwanzseite)
BLASEN = []
for l in TL["lines"]:
    if l.get("sprechblase"):
        dx, y, sw = BLASE_POS.get(l["who"], (0, 300, "links"))
        img = blase(l["sub"], gelb_w={norm(g) for g in l["gelb"]}, schwanz=sw)
        BLASEN.append(dict(t0=l["start"] - 0.05, t1=min(l["end"] + 0.45, set_ende(l["start"]) - 0.02), img=img,
                           x=(W - img.width) // 2 + dx, y=y, schwanz=sw))

REFRAINS = [e for e in TL["events"] if e["kind"] == "refrain"]


# ---------------------------------------------------------------- Farbstimmung
_VIG = {}


def vignette(stark):
    if stark not in _VIG:
        y, x = np.mgrid[0:H, 0:W]
        r = np.sqrt(((x - W / 2) / (W / 2)) ** 2 + ((y - H / 2) / (H / 2)) ** 2)
        _VIG[stark] = (1 - stark * np.clip(r - 0.45, 0, 1) ** 1.4)[..., None].astype(np.float32)
    return _VIG[stark]


HUETTE = set()
DRAUSSEN = set()
BEHANDLUNG = set()
BLAU_AB = {}
BLAU_TAKT = 0.25


def set_at(t):
    """Einstellung, deren gerenderte Bilder zur Zeit t laufen (gleiche Rundung wie render_shot.py: erstes Bild
    round(t0·FPS)+1), sonst bekäme das erste Bild nach manchen Schnitten Untertitelhöhe und Farbe der vorigen."""
    cur = SHOTS[0]
    for s in SHOTS:
        if round(s["t0"] * FPS) / FPS <= t + 1e-6:
            cur = s
    return cur


def grade(a, shot):
    """a: float32-Bild. Zimmer: Monitorlila, Straße: klarer, kalter Wintertag, Kiosk: warmes Ladenlicht,
    Eltern: warmes, gedämpftes Wohnzimmer."""
    st = shot["set"]
    if st == "aufzug":
        if shot["id"] < "14":   # S2F4: in der Kabine kühles, leicht grünliches Neonlicht
            a = a * np.array([0.98, 1.01, 1.03], dtype=np.float32) + np.array([0, 2, 4], dtype=np.float32)
            return a * vignette(0.42)
        a = a * np.array([1.03, 1.0, 0.95], dtype=np.float32) + np.array([3, 1, 0], dtype=np.float32)   # Flur
        return a * vignette(0.36)
    if st == "casting":
        if shot["id"] < "05":   # S2F3: Warteraum und Maske: helles, leicht kühles Neonlicht
            a = a * np.array([0.99, 1.0, 1.03], dtype=np.float32) + np.array([1, 2, 4], dtype=np.float32)
            return a * vignette(0.32)
        a = a * np.array([1.04, 0.99, 0.95], dtype=np.float32) + np.array([4, 1, 0], dtype=np.float32)   # Studio
        return a * vignette(0.5)
    if st in ("zimmer", "zimmer2"):
        a = a * np.array([0.96, 0.93, 1.08], dtype=np.float32) + np.array([3, 0, 10], dtype=np.float32)
        return a * vignette(0.55)
    if st == "bus" and shot["id"] not in DRAUSSEN:   # S2F2: im Bus klares, leicht kühles Tageslicht
        a = a * np.array([1.0, 1.0, 1.015], dtype=np.float32) + np.array([1, 1, 3], dtype=np.float32)
        return a * vignette(0.34)
    if shot["id"] in HUETTE:   # Folge 7: in der Hütte warmes Licht
        a = a * np.array([1.05, 1.0, 0.93], dtype=np.float32) + np.array([4, 2, 0], dtype=np.float32)
        return a * vignette(0.4)
    if st in ("strasse", "markt", "schlange"):
        grau = a.mean(axis=2, keepdims=True)
        a = grau + (a - grau) * 1.1
        a = a * np.array([0.98, 1.0, 1.04], dtype=np.float32) + np.array([0, 1, 4], dtype=np.float32)
        return a * vignette(0.3)
    if shot["id"] in DRAUSSEN:   # Folge 8: draußen klarer, kalter Wintertag
        grau = a.mean(axis=2, keepdims=True)
        a = grau + (a - grau) * 1.08
        a = a * np.array([0.97, 1.0, 1.05], dtype=np.float32) + np.array([0, 1, 5], dtype=np.float32)
        return a * vignette(0.3)
    if st == "praxis":                   # S2F1: Praxis klar und leicht kühl, Behandlungszimmer mit Neonlicht
        if shot["id"] in BEHANDLUNG:
            a = a * np.array([0.98, 1.01, 1.02], dtype=np.float32) + np.array([0, 2, 3], dtype=np.float32)
            return a * vignette(0.42)
        a = a * np.array([1.01, 1.0, 0.99], dtype=np.float32) + np.array([2, 1, 1], dtype=np.float32)
        return a * vignette(0.36)
    if st in ("eltern", "nachbarn", "heiligabend"):     # warmes Wohnzimmerlicht, etwas gedämpft
        a = a * np.array([1.03, 0.98, 0.93], dtype=np.float32) + np.array([3, 1, 0], dtype=np.float32)
        return a * vignette(0.45)
    a = a * np.array([1.05, 1.0, 0.92], dtype=np.float32) + np.array([4, 2, 0], dtype=np.float32)
    return a * vignette(0.38)


def bloom(a, schwelle, stark):
    """Leuchten: helle/gesättigte Lichter (Monitore, Kühlschränke) weich überstrahlen."""
    klein = np.asarray(Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).resize((W // 4, H // 4), Image.BILINEAR),
                       dtype=np.float32)
    m = klein.max(axis=2, keepdims=True)
    sat = (m - klein.min(axis=2, keepdims=True)) / np.maximum(m, 1.0)
    w = np.clip((m - schwelle) / (255.0 - schwelle), 0, 1) ** 1.2 * (0.3 + 0.7 * sat)   # farbige Lichter > Weiß
    hell = klein * w
    hb = Image.fromarray(np.clip(hell * 1.6, 0, 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(5))
    g = (np.asarray(hb.filter(ImageFilter.GaussianBlur(3)), dtype=np.float32) * 0.9
         + np.asarray(hb.filter(ImageFilter.GaussianBlur(12)), dtype=np.float32) * 1.0)
    g = np.asarray(Image.fromarray(np.clip(g, 0, 255).astype(np.uint8)).resize((W, H), Image.BILINEAR),
                   dtype=np.float32) * stark
    return 255.0 - (255.0 - a) * (255.0 - np.clip(g, 0, 255)) / 255.0          # Screen


# ---------------------------------------------------------------- Frostrand („-3 °C“, „kalt?“)
EV_SCHILD = {e["text"]: e["t"] for e in TL["events"] if e["kind"] == "schild"}
FROST = []      # Folge 4: kein Eisrand
_FROST = {}


def frost_bild():
    """Eisrand: weicher, weißblauer Rand mit glatter Wolkenstruktur und feinen Eisnadeln, die von außen hereinwachsen."""
    if "img" not in _FROST:
        rng = np.random.default_rng(11)
        y, x = np.mgrid[0:H, 0:W].astype(np.float32)
        rand = np.minimum(np.minimum(x, W - 1 - x), np.minimum(y, H - 1 - y))
        n = np.zeros((H, W), np.float32)
        for s, g in ((40, 0.55), (150, 0.45)):
            k = (rng.random((H // s + 3, W // s + 3)) * 255).astype(np.uint8)
            n += g * np.asarray(Image.fromarray(k).resize(((W // s + 3) * s, (H // s + 3) * s), Image.BICUBIC),
                                np.float32)[:H, :W] / 255.0
        tiefe = 110 + 190 * n
        a = np.clip(1 - rand / tiefe, 0, 1) ** 1.7
        rgba = np.zeros((H, W, 4), np.uint8)
        rgba[..., 0], rgba[..., 1], rgba[..., 2] = 236, 247, 255
        rgba[..., 3] = np.clip(a * 215, 0, 255).astype(np.uint8)
        img = Image.fromarray(rgba, "RGBA")
        nadeln = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        d = ImageDraw.Draw(nadeln)
        for _ in range(80):                                      # Eisnadeln vom Rand nach innen
            seite = rng.integers(4)
            u = rng.uniform(0, 1)
            x0, y0 = [(u * W, 0), (u * W, H), (0, u * H), (W, u * H)][seite]
            ri = [(0, 1), (0, -1), (1, 0), (-1, 0)][seite]
            wi = math.atan2(ri[1], ri[0]) + rng.uniform(-0.7, 0.7)
            l = rng.uniform(60, 190)
            x1, y1 = x0 + math.cos(wi) * l, y0 + math.sin(wi) * l
            d.line((x0, y0, x1, y1), fill=(250, 253, 255, 200), width=3)
            for f in (0.35, 0.6, 0.8):                           # kleine Seitenäste
                xm, ym = x0 + (x1 - x0) * f, y0 + (y1 - y0) * f
                for sg in (-1, 1):
                    wa = wi + sg * 0.7
                    la = l * 0.22 * (1 - f * 0.5)
                    d.line((xm, ym, xm + math.cos(wa) * la, ym + math.sin(wa) * la), fill=(250, 253, 255, 170), width=2)
        img.alpha_composite(nadeln.filter(ImageFilter.GaussianBlur(0.8)))
        _FROST["img"] = img
    return _FROST["img"]


def frost(img, t):
    for a, b in FROST:
        if a <= t <= b:
            k = min(1.0, (t - a) / 0.25, (b - t) / 0.18)
            fb = frost_bild()
            if k < 0.999:
                fb = fb.copy()
                fb.putalpha(fb.getchannel("A").point(lambda v: int(v * k)))
            img.alpha_composite(fb)


# ---------------------------------------------------------------- Blitze (Foto mit Blitz)
BLITZE = []     # Folge 8: kein Blitz


def blitz(t):
    for tb, st in BLITZE:
        u = t - tb
        if 0 <= u < 0.3:
            return (255, 255, 255), st * (1 - u / 0.3) ** 1.6
    return None, 0.0


# ---------------------------------------------------------------- Glitzer um den „Star“
GLITZER_ORT = {"08_star": (540, 760, 360, 520), "20b_star": (540, 760, 360, 520)}   # Mitte x, y, Halbachsen
_rg = np.random.default_rng(21)
N_GL = 18
GL_A = _rg.uniform(0, 2 * math.pi, N_GL)
GL_R = _rg.uniform(0.55, 1.0, N_GL)
GL_PH = _rg.uniform(0, 1, N_GL)
GL_P = _rg.uniform(0.45, 0.85, N_GL)
GL_S = _rg.uniform(16, 34, N_GL)


def stern(d, x, y, s, col):
    d.polygon([(x, y - s * 1.8), (x + s * 0.4, y - s * 0.4), (x + s * 1.8, y), (x + s * 0.4, y + s * 0.4),
               (x, y + s * 1.8), (x - s * 0.4, y + s * 0.4), (x - s * 1.8, y), (x - s * 0.4, y - s * 0.4)], fill=col)


def glitzer(img, t, shot):
    cx, cy, rx, ry = GLITZER_ORT.get(shot["id"], (540, 760, 360, 520))
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    u0 = t - shot["t0"]
    for i in range(N_GL):
        ph = u0 / GL_P[i] + GL_PH[i]
        k = math.sin(math.pi * (ph % 1.0))
        if k < 0.05:
            continue
        a = GL_A[i] + int(ph) * 2.4                      # jeder Funke taucht woanders wieder auf
        x, y = cx + rx * GL_R[i] * math.cos(a), cy + ry * GL_R[i] * math.sin(a)
        stern(d, x, y, GL_S[i] * k, (255, 246, 190, int(255 * min(1.0, k * 1.4))))
    img.alpha_composite(lay.filter(ImageFilter.GaussianBlur(7)))
    img.alpha_composite(lay)


# ---------------------------------------------------------------- Bingo-Karte (Weihnachts-Special)
sys.path.insert(0, HERE)
import story as ST   # noqa: E402  (FELDER, VERDECKT)

KARTE_ROT = (206, 38, 48)
KARTE_PAPIER = (255, 250, 238)
STEMPEL_ROT = (226, 46, 52)
STEMPEL_GOLD = (255, 190, 0)
ZELLE, LUECKE, RAND, KOPF = 190, 9, 26, 112
KW = 3 * ZELLE + 2 * LUECKE + 2 * RAND                       # 640
KH = RAND + KOPF + 12 + 3 * ZELLE + 2 * LUECKE + RAND       # 764
KM = 70                                                    # durchsichtiger Rand (Stempel ragen beim Aufprall heraus)
STEMPEL_EV = sorted([e for e in TL["events"] if e["kind"] == "stempel"], key=lambda e: e["t"])
BINGO_T = next(e["t"] for e in TL["events"] if e["kind"] == "bingo")
T_MITTE = next(e["t"] for e in STEMPEL_EV if e["feld"] in ST.VERDECKT)   # „DU PENNST“ wird aufgedeckt
T_GROSS = WT("p01", 16) - 0.02              # „Bingo.“: Karte fliegt groß in die Mitte
T_KLEIN = LINE["p02"]["end"] + 0.2          # nach „Spiel mit.“ zurück in die Ecke
T_FELDER = WT("p02", 0)                     # „Neun Felder“: die Felder leuchten nacheinander auf
T_BINGO_KLEIN = WT("p12", 3) - 0.02         # mit dem Refrain nach „Bingo!“ wieder klein
POPS = [WT("p12", 1), WT("o04", 4)]         # „Karte“, „Felder“: Karte hüpft kurz
MINI_B, MINI_X, MINI_Y = 300, 36, 300       # kleine Karte oben links (Breite, links, oben)
GROSS_MX, GROSS_Y = 500, 310                # große Karte (Mitte x, oben): frei von der Knopfspalte rechts
T_AUS = shot_by_id("18b_folgen")["t0"]      # zum Schluss gleitet die Karte links hinaus (Platz für die Socke)


def ease_io(x):
    x = min(1.0, max(0.0, x))
    return x * x * (3 - 2 * x)


def bump(u, dauer):
    return math.sin(math.pi * u / dauer) if 0 <= u < dauer else 0.0


def zelle_xy(k):
    r, c = divmod(k, 3)
    return KM + RAND + c * (ZELLE + LUECKE), KM + RAND + KOPF + 12 + r * (ZELLE + LUECKE)


def zell_text(d, text, x0, y0, col, groesse=44):
    """Text mittig in die Zelle; Umbruch an Leerzeichen und nach Bindestrichen, Schrift so groß wie möglich."""
    teile = re.findall(r"[^\s-]+-?", text)
    for sz in range(groesse, 20, -2):
        f = font(sz)
        zeilen, cur = [], ""
        for w in teile:
            probe = w if not cur else cur + ("" if cur.endswith("-") else " ") + w
            if cur and d.textlength(probe, font=f) > ZELLE - 24:
                zeilen.append(cur)
                cur = w
            else:
                cur = probe
        zeilen.append(cur)
        if max(d.textlength(z, font=f) for z in zeilen) <= ZELLE - 24 and len(zeilen) * sz * 1.1 <= ZELLE - 30:
            break
    lh = sz * 1.1
    y = y0 + ZELLE / 2 - lh * (len(zeilen) - 1) / 2
    for z in zeilen:
        d.text((x0 + ZELLE / 2, y), z, font=f, fill=col, anchor="mm")
        y += lh


_KB = {}


def karte_basis(aufgedeckt):
    """Karte ohne Stempel (mit Schatten), groß, mit durchsichtigem Rand KM."""
    if aufgedeckt in _KB:
        return _KB[aufgedeckt]
    img = Image.new("RGBA", (KW + 2 * KM, KH + 2 * KM), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    x0, y0 = KM, KM
    d.rounded_rectangle((x0, y0, x0 + KW, y0 + KH), radius=34, fill=KARTE_PAPIER, outline=DUNKEL, width=7)
    d.rounded_rectangle((x0 + 12, y0 + 12, x0 + KW - 12, y0 + RAND + KOPF - 4), radius=24, fill=KARTE_ROT,
                        outline=DUNKEL, width=4)
    titel = "HEILIGABEND-BINGO"
    sz = 60
    while d.textlength(titel, font=font(sz)) > KW - 150:
        sz -= 2
    d.text((x0 + KW / 2, y0 + 12 + (RAND + KOPF - 16) / 2), titel, font=font(sz), fill=WEISS, anchor="mm",
           stroke_width=4, stroke_fill=DUNKEL)
    for sx in (x0 + 42, x0 + KW - 42):
        stern(d, sx, y0 + 12 + (RAND + KOPF - 16) / 2, 9, (255, 226, 120))
    for k in range(9):
        cx0, cy0 = zelle_xy(k)
        mitte = k in ST.VERDECKT
        d.rounded_rectangle((cx0, cy0, cx0 + ZELLE, cy0 + ZELLE), radius=18,
                            fill=(255, 236, 160) if mitte else (255, 255, 255), outline=(70, 60, 70), width=4)
        if mitte and not aufgedeckt:
            d.text((cx0 + ZELLE / 2, cy0 + ZELLE / 2), ST.VERDECKT[k], font=font(84), fill=KARTE_ROT, anchor="mm",
                   stroke_width=3, stroke_fill=DUNKEL)
        else:
            zell_text(d, ST.FELDER[k], cx0, cy0, DUNKEL)
    _KB[aufgedeckt] = mit_schatten(img, blur=9, dy=8, alpha=0.5)
    return _KB[aufgedeckt]


def stempel_malen(d, k, u, gold=False):
    """Stempel in Zelle k, u Sekunden nach dem Aufprall: schlägt groß auf und schrumpft auf Zellgröße."""
    cx0, cy0 = zelle_xy(k)
    cx, cy = cx0 + ZELLE / 2, cy0 + ZELLE / 2
    s = 1.0 + 0.7 * (1 - ease(u / 0.14))
    al = min(1.0, u / 0.05)
    r = ZELLE * 0.43 * s
    fill = STEMPEL_GOLD if gold else STEMPEL_ROT
    d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=fill + (int(200 * al),), outline=(110, 12, 22, int(255 * al)),
              width=8)
    w = max(6, int(ZELLE * 0.1 * s))
    d.line([(cx - r * 0.46, cy + r * 0.02), (cx - r * 0.1, cy + r * 0.4), (cx + r * 0.52, cy - r * 0.38)],
           fill=(255, 255, 255, int(255 * al)), width=w, joint="curve")


def karte_bild(t):
    """Karte zur Zeit t (groß): Felder-Leuchten, Stempel, beim Bingo blinken die Stempel golden."""
    base = karte_basis(t >= T_MITTE - 0.04)
    lay = Image.new("RGBA", base.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    for k in range(9):                                   # „Neun Felder“: Welle über die Karte
        a = bump(t - (T_FELDER + 0.09 * k), 0.4)
        if a > 0:
            cx0, cy0 = zelle_xy(k)
            d.rounded_rectangle((cx0 - 4, cy0 - 4, cx0 + ZELLE + 4, cy0 + ZELLE + 4), radius=20,
                                fill=GELB + (int(150 * a),), outline=(230, 150, 0, int(255 * a)), width=8)
    gold = BINGO_T <= t < T_BINGO_KLEIN + 0.35 and int((t - BINGO_T) / 0.12) % 2 == 1
    for e in STEMPEL_EV:
        if t >= e["t"]:
            stempel_malen(d, e["feld"], t - e["t"], gold)
    img = base.copy()
    img.alpha_composite(lay)
    return img


def karte_lage(t):
    """(Mitte x, oben y, Breite) der Karte: klein oben links, groß bei „Bingo.“/„Neun Felder“ und bei „Bingo!“."""
    mini = (MINI_X + MINI_B / 2, MINI_Y, MINI_B)
    gross = (GROSS_MX, GROSS_Y, KW)
    k = 0.0
    if T_GROSS <= t < T_KLEIN + 0.4:
        k = ease_io((t - T_GROSS) / 0.35) if t < T_KLEIN else 1 - ease_io((t - T_KLEIN) / 0.4)
    elif BINGO_T <= t < T_BINGO_KLEIN + 0.35:
        k = ease_io((t - BINGO_T) / 0.3) if t < T_BINGO_KLEIN else 1 - ease_io((t - T_BINGO_KLEIN) / 0.35)
    return tuple(a + (b - a) * k for a, b in zip(mini, gross))


def namens_pille(text):
    for sz in range(58, 34, -2):
        img = pille(text, sz, (255, 255, 255), DUNKEL, icon=icon_haken)
        if img.width <= 570:
            return img
    return img


# Das aufgedeckte Mittelfeld („DU PENNST“) steht unter der Karte: in 16c sitzt Opas Gesicht rechts oben neben der Karte.
PILLEN = [dict(t0=e["t"] + 0.06, t1=min(e["t"] + 1.75, BINGO_T - 0.05), img=namens_pille(e["text"]),
               unten=e["feld"] in ST.VERDECKT) for e in STEMPEL_EV]
BINGO_BILD = text_bild("BINGO!", 190, GELB, stroke=15, maxb=760)


def bingo_karte(img, t):
    cx, top, b = karte_lage(t)
    if t >= T_AUS:
        cx -= (MINI_X + MINI_B + 90) * ease_io((t - T_AUS) / 0.45)
        if t >= T_AUS + 0.45:
            return
    pop = 1.0
    for e in STEMPEL_EV:
        pop += 0.12 * bump(t - e["t"], 0.3)
    for tp in POPS:
        pop += 0.1 * bump(t - tp, 0.35)
    sc = b / KW * pop
    k = karte_bild(t)
    ov = k.resize((max(1, int(k.width * sc)), max(1, int(k.height * sc))), Image.LANCZOS if sc < 0.7 else Image.BILINEAR)
    hoehe = KH * b / KW
    x = int(cx - ov.width / 2)
    y = int(top + hoehe / 2 - ov.height / 2)
    img.alpha_composite(ov, (x, y))
    # Namensschild rechts neben der kleinen Karte (das Mittelfeld darunter)
    for p_ in PILLEN:
        if p_["t0"] <= t < p_["t1"]:
            u = t - p_["t0"]
            a = min(1.0, u / 0.12, (p_["t1"] - t) / 0.2)
            pv = p_["img"]
            if a < 0.999:
                pv = pv.copy()
                pv.putalpha(pv.getchannel("A").point(lambda v: int(v * a)))
            if p_["unten"]:
                px = int(MINI_X - 50 * (1 - ease(u / 0.18)))
                py = int(MINI_Y + KH * MINI_B / KW + 22)      # unter der kleinen Karte
            else:
                px = int(MINI_X + MINI_B + 8 - 50 * (1 - ease(u / 0.18)))
                py = int(MINI_Y + 52 - pv.height / 2)         # an der Oberkante der Karte: über den Köpfen
            img.alpha_composite(pv, (px, py))
    # BINGO!-Schriftzug über der großen Karte, mit Funken
    u = t - BINGO_T - 0.06
    if 0 <= u and t < T_BINGO_KLEIN + 0.15:
        a = min(1.0, (T_BINGO_KLEIN + 0.15 - t) / 0.2)
        s2 = 0.3 + 0.88 * ease(u / 0.16) - 0.18 * ease_io((u - 0.16) / 0.18)
        s2 *= 1.0 + 0.04 * math.sin(u * 13)
        bv = BINGO_BILD.resize((int(BINGO_BILD.width * s2), int(BINGO_BILD.height * s2)), Image.BILINEAR)
        bv = bv.rotate(-7 + 3 * math.sin(u * 9), resample=Image.BICUBIC, expand=True)
        if a < 0.999:
            bv.putalpha(bv.getchannel("A").point(lambda v: int(v * a)))
        bx, by = int(cx - bv.width / 2), int(top + hoehe * 0.55 - bv.height / 2)
        img.alpha_composite(bv, (bx, by))
        d = ImageDraw.Draw(img)
        for i in range(10):
            w_ = 2 * math.pi * i / 10 + u * 2.4
            rx, ry = 380 + 30 * math.sin(u * 6 + i), 210 + 20 * math.cos(u * 5 + i)
            st_ = (14 + 10 * math.sin(u * 11 + i * 1.3)) * min(1.0, u / 0.15)
            stern(d, cx + rx * math.cos(w_), top + hoehe * 0.55 + ry * math.sin(w_), st_,
                  ((255, 236, 120) if i % 2 else (255, 255, 255)) + (int(255 * a),))


# ---------------------------------------------------------------- Refrain
def refrain_zoom(t):
    """Ranzoom beim Wort „high“: 1,0 -> 1,08 schnell, dann auf 1,04 zurück, nach dem Wort aus."""
    for e in REFRAINS:
        u = t - e["high"]
        if -0.02 <= u < 1.0:
            if u < 0.1:
                return 1.0 + 0.08 * ease(u / 0.1)
            return 1.08 - 0.04 * ease((u - 0.1) / 0.4) - 0.04 * ease((u - 0.6) / 0.4)
    return 1.0


def funkeln(img, t, cap_y):
    """Kleine Sterne kreisen um das HIGH."""
    for e in REFRAINS:
        u = t - e["high"]
        if 0 <= u < 1.0:
            d = ImageDraw.Draw(img)
            al = int(255 * min(1.0, u / 0.12, (1.0 - u) / 0.25))
            for k in range(7):
                a = 2 * math.pi * k / 7 + u * 3.2
                rx, ry = 330 + 25 * math.sin(u * 7 + k), 150 + 18 * math.cos(u * 6 + k)
                x, y = W / 2 + rx * math.cos(a), cap_y + ry * math.sin(a)
                s = 16 + 9 * math.sin(u * 12 + k * 1.7)
                col = (255, 236, 120, al) if k % 2 else (190, 255, 200, al)
                stern(d, x, y, s, col)


def blaulicht(a, t, shot):
    """Folge 8: Blaulicht von draußen, im selben Takt wie das Fenster im Bild (an: kräftig, aus: Nachglühen)."""
    if shot["id"] not in BLAU_AB:
        return a
    t_b = round(shot["t0"] * FPS) / FPS - 0.02 + BLAU_AB[shot["id"]]
    if t < t_b:
        return a
    an = int((t - t_b) / BLAU_TAKT) % 2 == 0
    u = (t - t_b) % BLAU_TAKT
    st = (0.2 + 0.06 * math.exp(-u * 20)) if an else 0.05
    if "glow" not in _VIG:
        y, x = np.mgrid[0:H, 0:W]
        r = np.sqrt(((x - W / 2) / (W / 2)) ** 2 + ((y - H / 2) / (H / 2)) ** 2)
        _VIG["glow"] = (0.45 + 0.55 * np.clip(r - 0.2, 0, 1))[..., None].astype(np.float32)
    k = st * _VIG["glow"]
    return a * (1 - k) + np.array([40, 105, 255], dtype=np.float32) * k


FLACKER_TAKT = 2 / 30.0     # je Stufe zwei Bilder (gleiches Muster wie in sound.py)
FLACKER = []


def flacker_faktor(t):
    """S2F4: Helligkeit des Kabinenlichts beim Flackern (1 = normal)."""
    for t0, muster in FLACKER:
        j = int((t - t0) / FLACKER_TAKT + 1e-6)
        if 0 <= j < len(muster):
            return muster[j]
    return 1.0


_SP = {}


def spiegel_rahmen():
    """S2F3: Blick aus dem Schminkspiegel: dunkler Rahmen mit warmen Glühbirnen rundherum."""
    if "img" not in _SP:
        img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        d = ImageDraw.Draw(img)
        b = 54
        d.rectangle((0, 0, W - 1, H - 1), outline=(46, 44, 56, 255), width=b)
        d.rectangle((b - 6, b - 6, W - b + 5, H - b + 5), outline=(20, 18, 26, 255), width=6)
        birnen = [(x, b // 2) for x in np.linspace(90, W - 90, 7)] + [(x, H - b // 2) for x in np.linspace(90, W - 90, 7)]
        birnen += [(b // 2, y) for y in np.linspace(230, H - 230, 9)]
        birnen += [(W - b // 2, y) for y in np.linspace(230, H - 230, 9)]
        glow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        dg = ImageDraw.Draw(glow)
        for x, y in birnen:
            dg.ellipse((x - 46, y - 46, x + 46, y + 46), fill=(255, 214, 140, 120))
        img.alpha_composite(glow.filter(ImageFilter.GaussianBlur(18)))
        d = ImageDraw.Draw(img)
        for x, y in birnen:
            d.ellipse((x - 21, y - 21, x + 21, y + 21), fill=(255, 246, 214, 255), outline=(200, 160, 90, 255), width=3)
            d.ellipse((x - 9, y - 12, x + 3, y), fill=(255, 255, 255, 255))
        _SP["img"] = img
    return _SP["img"]


def compose(frame, t, fdir):
    shot = set_at(t)
    fx = shot.get("fx") or []
    a = np.asarray(frame.resize((W, H), Image.LANCZOS) if frame.size != (W, H) else frame, dtype=np.float32)
    a = grade(a, shot)
    if shot["set"] in ("zimmer", "zimmer2"):
        a = bloom(a, 185, 0.7)
    elif shot["set"] == "kiosk":
        a = bloom(a, 205, 0.45)
    elif shot["set"] in ("eltern", "nachbarn", "heiligabend"):   # Kerzen am Adventskranz, Lichterketten
        a = bloom(a, 215, 0.35)
    elif shot["set"] in ("markt", "schlange"):   # Folge 6/7: warme Birnen an Buden und Lichterketten
        a = bloom(a, 215, 0.4)
    elif shot["set"] == "casting" and shot["id"] >= "05":   # S2F3: Softboxen und Spots glühen
        a = bloom(a, 228, 0.35)
    a = blaulicht(a, t, shot)
    fk = flacker_faktor(t)
    if fk < 0.999:                    # S2F4: Licht flackert (dunkel mit etwas kaltem Restlicht)
        a = a * fk + np.array([6, 10, 22], dtype=np.float32) * (1 - fk)
    img = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).convert("RGBA")
    z = refrain_zoom(t)
    if z > 1.0005:
        zw, zh = int(W * z), int(H * z)
        img = img.resize((zw, zh), Image.BILINEAR).crop(((zw - W) // 2, (zh - H) // 2, (zw - W) // 2 + W,
                                                          (zh - H) // 2 + H))
    frost(img, t)
    if "spiegel" in fx:
        img.alpha_composite(spiegel_rahmen())
    if "glitzer" in fx:
        glitzer(img, t, shot)
    col, al = blitz(t)
    if al > 0.005:
        img.alpha_composite(Image.new("RGBA", (W, H), col + (int(255 * min(1.0, al)),)))
    for s in SCHILDER:
        if s["t0"] <= t <= s["t1"]:
            u = t - s["t0"]
            sc = 1.0 + 0.3 * max(0.0, 1 - u / 0.1)
            ov = s["img"]
            if s["art"] == "sterne":     # S2F4: ein Stern je 0,09 s (wie die Plings in sound.py)
                n_v = min(5, 1 + int(u / 0.09))
                if n_v < 5:
                    ov = ov.crop((0, 0, 10 + s["zelle"] * n_v + 10, ov.height))
                    ov2 = Image.new("RGBA", s["img"].size, (0, 0, 0, 0))
                    ov2.alpha_composite(ov, (0, 0))
                    ov = ov2
            if s["art"] == "geraeusch":
                ov = ov.rotate(3 * math.sin(t * 40), resample=Image.BILINEAR)
            if sc > 1.001:
                ov = ov.resize((int(ov.width * sc), int(ov.height * sc)), Image.BILINEAR)
            sx, sy = s["x"], s["y"]
            img.alpha_composite(ov, (max(0, min(W - ov.width, sx - (ov.width - s["img"].width) // 2)),
                                     max(0, sy - (ov.height - s["img"].height) // 2)))
    bingo_karte(img, t)
    cap_y = CAP_Y_SHOT.get(shot["id"], CAP_Y)
    for w in WORTE:
        if w["t0"] <= t < w["t1"]:
            u = t - w["t0"]
            ov = w["img"]
            sc = 1.0 + 0.22 * max(0.0, 1 - u / 0.08)
            rot = 0.0
            if w["high"]:
                sc *= 1.0 + 0.06 * math.sin(u * 14)
                rot = 5.0 * math.sin(u * 9)
            if sc > 1.001 or rot:
                ov = ov.resize((int(ov.width * sc), int(ov.height * sc)), Image.BILINEAR)
                if rot:
                    ov = ov.rotate(rot, resample=Image.BICUBIC, expand=True)
            x = (W - ov.width) // 2
            img.alpha_composite(ov, (max(0, x), cap_y - ov.height // 2))
            break
    funkeln(img, t, cap_y)
    cta(img, t)
    for b in BLASEN:
        if b["t0"] <= t <= b["t1"]:
            u = t - b["t0"]
            k = ease(u / 0.15)
            ov = b["img"]
            sc = 0.6 + 0.4 * k
            if sc < 0.999:
                ov = ov.resize((int(ov.width * sc), int(ov.height * sc)), Image.BILINEAR)
            if t > b["t1"] - 0.15:
                ov = ov.copy()
                aa = max(0.0, (b["t1"] - t) / 0.15)
                ov.putalpha(ov.getchannel("A").point(lambda v: int(v * aa)))
            img.alpha_composite(ov, (b["x"] + (b["img"].width - ov.width) // 2, b["y"] + (b["img"].height - ov.height)))
    return img.convert("RGB")


CTA_T0 = WE("o04", 6) + 0.12            # in der Pause nach „hattest du?“, vor „Und folg ihm“ (wie sound.py)
CTA_ZIEL = (948, 880)                   # Pfeilspitze: Profilbild mit „+“ in der TikTok-Knopfspalte


def cta_bild():
    pil = pille("FOLGEN", 84, GELB, DUNKEL)
    pw, ph = pil.size
    L = 120
    img = Image.new("RGBA", (pw + L + 30, max(ph, 150)), (0, 0, 0, 0))
    img.alpha_composite(pil, (0, (img.height - ph) // 2))
    d = ImageDraw.Draw(img)
    cy = img.height // 2
    x0 = pw - 6
    pts = [(x0, cy - 17), (x0 + L - 52, cy - 17), (x0 + L - 52, cy - 46), (x0 + L, cy), (x0 + L - 52, cy + 46),
           (x0 + L - 52, cy + 17), (x0, cy + 17)]
    d.polygon(pts, fill=GELB, outline=DUNKEL, width=6)
    return mit_schatten(img)


CTA = cta_bild()


def cta(img, t):
    u = t - CTA_T0
    if u < 0:
        return
    sc = 0.5 + 0.5 * ease(min(1.0, u / 0.18)) + 0.08 * max(0.0, 1 - abs(u - 0.2) / 0.12)
    ov = CTA if abs(sc - 1) < 0.002 else CTA.resize((int(CTA.width * sc), int(CTA.height * sc)), Image.BILINEAR)
    wipp = 16 * math.sin(2 * math.pi * 1.8 * max(0.0, u - 0.3)) if u > 0.3 else 0.0
    x = int(CTA_ZIEL[0] - ov.width - 12 + wipp)
    y = int(CTA_ZIEL[1] - ov.height / 2)
    img.alpha_composite(ov, (max(0, x), y))


def frame_path(fdir, f):
    p = os.path.join(fdir, f"f_{f:05d}.jpg")
    return p if os.path.exists(p) else os.path.join(fdir, f"f_{f:05d}.png")


def main():
    fdir = sys.argv[1]
    nf = int(round(TOTAL * FPS))
    if len(sys.argv) > 2 and sys.argv[2] == "vorschau":
        for tt in [float(x) for x in sys.argv[3].split(",")]:
            f = min(nf, int(tt * FPS) + 1)
            p = frame_path(fdir, f)
            if os.path.exists(p):
                compose(Image.open(p).convert("RGB"), (f - 1) / FPS, fdir).save(os.path.join(BUILD, f"check_{tt:06.2f}.png"))
        return
    os.makedirs(OUT, exist_ok=True)
    tmp = os.path.join(BUILD, "video_ohne_ton.mp4")
    if not (len(sys.argv) > 2 and sys.argv[2] == "ohne_musik"):
        enc = subprocess.Popen(["ffmpeg", "-nostdin", "-y", "-hide_banner", "-loglevel", "error", "-f", "rawvideo",
                                "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-c:v", "libx264",
                                "-preset", "medium", "-crf", "20", "-pix_fmt", "yuv420p", tmp], stdin=subprocess.PIPE)
        last = None
        for f in range(1, nf + 1):
            p = frame_path(fdir, f)
            if os.path.exists(p):
                last = Image.open(p).convert("RGB")
            if last is None:
                raise SystemExit(f"Bild {f} fehlt")
            enc.stdin.write(compose(last, (f - 1) / FPS, fdir).tobytes())
            if f % 300 == 0:
                print(f"{f}/{nf}", flush=True)
        enc.stdin.close()
        enc.wait()
    varianten = [("so_high_bingo_heiligabend_ohne_musik.mp4", "mix_ohne_musik.wav")]   # nur ohne Musik (Sound kommt in TikTok)
    for name, mix in varianten:
        src = os.path.join(BUILD, mix)
        if not os.path.exists(src):
            continue
        out = os.path.join(OUT, name)
        subprocess.run(["ffmpeg", "-nostdin", "-y", "-hide_banner", "-loglevel", "error", "-i", tmp, "-i", src,
                        "-af", "loudnorm=I=-14:TP=-1.5:LRA=7,alimiter=limit=0.8:level=0", "-c:v", "copy", "-c:a", "aac",
                        "-b:a", "192k", "-ar", "44100", "-shortest", "-movflags", "+faststart", out], check=True)
        print("fertig:", out)


if __name__ == "__main__":
    main()
