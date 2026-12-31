"""Schnitt SO HIGH · „Neujahrsmorgen“: Farbstimmung je Set (oranger Endzeit-Qualm, ab „heute ist Neujahr“ klarer
Wintertag, am Schluss kommt der Qualm zurück), Wort-für-Wort-Untertitel (Schlüsselwörter gelb, kleine Wörter kleiner),
Schilder („768 STUNDEN“, „MENSCHEN: 0“, „INFIZIERT“ …), Countdown 3-2-1, Lichtschein der Raketen, Mamas Videoanruf mit
Handy-Rahmen, Sprechblasen (die Horde mit drei Blasen), BAMM der Handtasche, Sternchen, Refrain-Effekt.

  <vx>/bin/python assemble.py <frames-ordner> vorschau t1,t2,…    Standbilder nach build/check_<t>.png
  <vx>/bin/python assemble.py <frames-ordner> teil <i> <n>        Teil i von n (ab 0) nach build/teil_<i>.mp4
  <vx>/bin/python assemble.py <frames-ordner> fertig <n>          Teile aneinanderhängen, Ton dazu -> out/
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
NAME = "so_high_neujahrsmorgen_ohne_musik.mp4"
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


def set_at(t):
    """Einstellung, deren gerenderte Bilder zur Zeit t laufen (gleiche Rundung wie render_shot.py)."""
    cur = SHOTS[0]
    for s in SHOTS:
        if round(s["t0"] * FPS) / FPS <= t + 1e-6:
            cur = s
    return cur


def set_ende(t):
    s = set_at(t)
    return s["t1"]


GELB, WEISS, ROT, DUNKEL = (255, 210, 31), (255, 255, 255), (232, 48, 44), (20, 16, 26)
CAP_Y = 1180                 # Mitte der Untertitel (in der sicheren Zone, unter den Gesichtern: koepfe.py prüft das)
CAP_Y_AB = {"01c_untergang": (WT("p01", 13) - 0.04, 905)}      # ab dann höher: Die Kamera steigt, sonst läge der Text auf seinem Kopf
WORT_MAX = 840               # größte Wortbreite: frei von den TikTok-Knöpfen rechts
KLEIN = {"du", "so", "ist", "die", "der", "den", "am", "es", "er", "in", "im", "und", "da", "mit", "zu", "dir", "ein",
         "eine", "einen", "für", "das", "wie", "alle", "auf", "dein", "dich", "an", "was", "seit", "zum", "mal", "sind",
         "dann", "doch", "wenn", "sich", "als", "wär", "hat", "bist", "von", "um", "aus", "ihn", "haben", "also"}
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
    ImageDraw.Draw(img).text((pad - bb[0], pad - bb[1]), text, font=f, fill=col, stroke_width=st, stroke_fill=stroke_col)
    return mit_schatten(img)


def legen(img, ov, cx, cy, sc=1.0, rot=0.0, al=1.0):
    """Bild ov mit Mitte (cx, cy) auflegen, skaliert, gedreht, durchsichtig."""
    if abs(sc - 1) > 0.002:
        ov = ov.resize((max(2, int(ov.width * sc)), max(2, int(ov.height * sc))), Image.BILINEAR)
    if abs(rot) > 0.05:
        ov = ov.rotate(rot, resample=Image.BICUBIC, expand=True)
    if al < 0.995:
        ov = ov.copy()
        ov.putalpha(ov.getchannel("A").point(lambda v: int(v * max(0.0, al))))
    x, y = int(cx - ov.width / 2), int(cy - ov.height / 2)
    x0, y0 = max(0, -x), max(0, -y)
    x1, y1 = min(ov.width, W - x), min(ov.height, H - y)
    if x1 > x0 and y1 > y0:
        img.alpha_composite(ov.crop((x0, y0, x1, y1)), (x + x0, y + y0))


# ---------------------------------------------------------------- Wort-Untertitel
def anzeige(w):
    w = w.replace("…", "").strip()
    w = re.sub(r"[.,:;]+$", "", w)
    return w.upper()


ZIFFERN = {"zweiunddreißig": "32"}      # Zahl als Ziffer: schneller zu lesen als das lange Wort
OHNE = {("p04", 6), ("p04", 7)}          # „Guten Rutsch“ steht groß auf dem Plakat
WORTE = []      # dict(t0, t1, img, high)
for l in TL["lines"]:
    if l.get("sprechblase"):
        continue
    gelb = {norm(g) for g in l["gelb"]}
    ws, rk = l["words"], l.get("refrain")
    for i, (a, b, w) in enumerate(ws):
        if (l["id"], i) in OHNE:
            continue
        t0 = l["start"] + a
        t1 = l["start"] + (ws[i + 1][0] if i + 1 < len(ws) else b + 0.18)
        key = norm(w).replace("hai", "high")
        high = rk is not None and i == rk + 4
        if high:
            img = text_bild(anzeige(w), 176, GELB, stroke=13, maxb=WORT_MAX)
        elif key in ZIFFERN:
            img = text_bild(ZIFFERN[key], 176, GELB, stroke=13, maxb=WORT_MAX)
        elif key in gelb or key.strip("-") in gelb:
            img = text_bild(anzeige(w), 128, GELB, maxb=WORT_MAX)
        elif key in KLEIN:
            img = text_bild(anzeige(w), 92, WEISS, maxb=WORT_MAX)
        else:
            img = text_bild(anzeige(w), 118, WEISS, maxb=WORT_MAX)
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
    d.line((cx, cy, cx, cy - s * 0.3), fill=col, width=max(4, s // 10))
    d.line((cx, cy, cx + s * 0.22, cy + s * 0.08), fill=col, width=max(4, s // 10))


def icon_mensch(d, x, y, s, col):
    r = s * 0.23
    cx = x + s / 2
    d.ellipse((cx - r, y, cx + r, y + 2 * r), fill=col)
    d.pieslice((x + s * 0.08, y + s * 0.52, x + s * 0.92, y + s * 1.42), 180, 360, fill=col)


def icon_pfote(d, x, y, s, col):
    d.ellipse((x + s * 0.24, y + s * 0.42, x + s * 0.76, y + s * 0.96), fill=col)
    for cx, cy in ((0.13, 0.42), (0.36, 0.16), (0.64, 0.16), (0.87, 0.42)):
        d.ellipse((x + s * (cx - 0.12), y + s * (cy - 0.15), x + s * (cx + 0.12), y + s * (cy + 0.15)), fill=col)


def icon_virus(d, x, y, s, col):
    cx, cy, r = x + s / 2, y + s / 2, s * 0.29
    for j in range(8):
        a = 2 * math.pi * j / 8
        x2, y2 = cx + s * 0.46 * math.cos(a), cy + s * 0.46 * math.sin(a)
        d.line((cx, cy, x2, y2), fill=col, width=max(4, s // 13))
        d.ellipse((x2 - s * 0.07, y2 - s * 0.07, x2 + s * 0.07, y2 + s * 0.07), fill=col)
    d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=col)
    for ax, ay, ar in ((-0.1, -0.08, 0.07), (0.1, 0.06, 0.055), (-0.04, 0.12, 0.045)):
        d.ellipse((cx + s * (ax - ar), cy + s * (ay - ar), cx + s * (ax + ar), cy + s * (ay + ar)), fill=ROT)


GRUEN = (28, 150, 64)
SCHILD_ART = {                    # Text -> (Bild, dx, y-Mitte, Winkel)
    "768 STUNDEN": (lambda t: pille(t, 74, WEISS, DUNKEL, icon_uhr), 0, 366, -3.0),
    "MENSCHEN: 0": (lambda t: pille(t, 78, ROT, WEISS, icon_mensch), 0, 400, -4.0),
    "MENSCHEN: 1": (lambda t: pille(t, 78, WEISS, GRUEN, icon_mensch), 0, 400, 4.0),
    "+1 DACKEL": (lambda t: pille(t, 78, WEISS, GRUEN, icon_pfote), 0, 380, -4.0),
    "INFIZIERT": (lambda t: pille(t, 88, ROT, WEISS, icon_virus), 0, 400, 4.0)}
SCHILDER = []
for e in [e for e in TL["events"] if e["kind"] == "schild"]:
    mach, dx, y, winkel = SCHILD_ART[e["text"]]
    img = mach(e["text"]).rotate(winkel, resample=Image.BICUBIC, expand=True)
    t_s = e["t"]
    dauer = min(1.35, max(0.35, set_ende(t_s) - 0.02 - t_s))       # jedes Schild endet am Schnitt
    SCHILDER.append(dict(t0=t_s, t1=t_s + dauer, img=img, cx=W / 2 + dx, cy=y))

ZAHLEN = [(WT("p02", 2 + j), WT("p02", 3 + j), text_bild(z, 330, GELB, stroke=24, pad=50)) for j, z in enumerate("321")]


# ---------------------------------------------------------------- Sprechblasen
def blase(text, gelb_w=(), schwanz="links", size=80, breite=760):
    f = font(size)
    k = size / 80
    d0 = ImageDraw.Draw(Image.new("RGBA", (10, 10)))
    zeilen, cur = [], []
    for w in text.split():
        if cur and d0.textlength(" ".join(cur + [w]), font=f) > breite:
            zeilen.append(cur)
            cur = [w]
        else:
            cur.append(w)
    zeilen.append(cur)
    lh = 96 * k
    tw = max(d0.textlength(" ".join(z), font=f) for z in zeilen)
    bw, bh = int(tw + 110 * k), int(lh * len(zeilen) + 70 * k)
    oben = schwanz == "oben"
    y0 = 110 if oben else 20
    img = Image.new("RGBA", (bw + 40, bh + 130), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    s_h = 92 * k
    if schwanz == "links":
        aussen = [(70 * k, y0 + bh - 20), (150 * k, y0 + bh - 20), (60 * k, y0 + bh - 20 + s_h)]
    elif schwanz == "rechts":
        xr = bw + 40
        aussen = [(xr - 70 * k, y0 + bh - 20), (xr - 150 * k, y0 + bh - 20), (xr - 60 * k, y0 + bh - 20 + s_h)]
    else:
        cx = 20 + bw // 2
        basis, spitze = (y0 + 20, y0 - s_h + 10) if oben else (y0 + bh - 20, y0 + bh - 20 + s_h)
        aussen = [(cx - 42 * k, basis), (cx + 42 * k, basis), (cx, spitze)]
    d.line(aussen + [aussen[0]], fill=DUNKEL, width=16, joint="curve")
    d.rounded_rectangle((20, y0, 20 + bw, y0 + bh), radius=int(48 * k), fill=WEISS, outline=DUNKEL, width=7)
    d.polygon(aussen, fill=WEISS)
    y = y0 + 35 * k
    for z in zeilen:
        x = 20 + (bw - d0.textlength(" ".join(z), font=f)) / 2
        for w in z:
            d.text((x, y), w, font=f, fill=(226, 120, 0) if norm(w) in gelb_w else DUNKEL)
            x += d0.textlength(w + " ", font=f)
        y += lh
    return mit_schatten(img)


BLASEN = []


def blase_dazu(t0, t1, text, gelb, cx, y, schwanz="mitte", rot=0.0, **kw):
    img = blase(text, {norm(g) for g in gelb}, schwanz, **kw)
    BLASEN.append(dict(t0=t0, t1=t1, img=img, cx=cx, cy=y + img.height / 2, rot=rot))


def _bis(t, ende):
    """Blase bis zum nächsten Schnitt, höchstens bis ende."""
    return min(ende, set_ende(t + 0.08) - 0.02)


_l = LINE["n01"]
blase_dazu(_l["start"] - 0.05, _bis(_l["start"], _l["end"] + 0.5), "Frohes Neueees…", ["Neueees"], W / 2, 290)
_l = LINE["n02"]
_e = _bis(_l["start"], _l["end"] + 0.5)
blase_dazu(_l["start"] - 0.05, _e, "Frohes Neueees…", ["Neueees"], W / 2 + 10, 280)
blase_dazu(_l["start"] + 0.12, _e, "Neueees…", ["Neueees"], 205, 520, "rechts", 5.0, size=54)
blase_dazu(_l["start"] + 0.27, _e, "Neueees…", ["Neueees"], 880, 500, "links", -5.0, size=54)
_l = LINE["m01"]
blase_dazu(_l["start"] - 0.05, _bis(_l["start"], _l["end"] + 0.45), "Frohes Neues, Schatz!", ["Schatz"], W / 2 - 24, 1066, "oben",
           size=70, breite=900)
_l = LINE["u01"]
blase_dazu(_l["start"] - 0.05, _bis(_l["start"], 1e9), "Junge…", ["Junge"], W / 2, 290)
blase_dazu(WT("u01", 1) - 0.04, _bis(WT("u01", 1), 1e9), "heute ist Neujahr.", ["Neujahr"], W / 2, 290, "links")
blase_dazu(WT("u01", 4) - 0.04, _bis(WT("u01", 4), _l["end"] + 0.4), "Und das ist ihr Hund.", ["ihr", "Hund"], W / 2, 290, "rechts",
           breite=900)
_l = LINE["o01"]
T_BAMM = WE("o01", 3) - 0.02 + 0.19                 # wie shots.py s20a: die Handtasche trifft
blase_dazu(_l["start"] - 0.05, T_BAMM, "Frohes Neues, du Hundedieb!", ["Hundedieb"], W / 2 - 14, 950, "oben",
           size=62, breite=560)                     # unter dem Kinn, damit man oben die Handtasche ausholen sieht

REFRAINS = [e for e in TL["events"] if e["kind"] == "refrain"]

# ---------------------------------------------------------------- Farbstimmung
_VIG = {}


def vignette(stark):
    stark = round(stark, 2)
    if stark not in _VIG:
        y, x = np.mgrid[0:H, 0:W]
        r = np.sqrt(((x - W / 2) / (W / 2)) ** 2 + ((y - H / 2) / (H / 2)) ** 2)
        _VIG[stark] = (1 - stark * np.clip(r - 0.45, 0, 1) ** 1.4)[..., None].astype(np.float32)
    return _VIG[stark]


T_KLAR = shot_by_id("19b_klar")["t0"] + 0.10        # wie shots.py: hier verzieht sich der Qualm …
T_WIEDER = shot_by_id("22d_high")["t0"] + 0.12      # … und hier kommt er zurück


def klar(t):
    """0 = Endzeit-Qualm, 1 = klarer Neujahrstag."""
    if t < T_KLAR:
        return 0.0
    if t < T_WIEDER:
        return ease((t - T_KLAR) / 0.55)
    return 1 - ease((t - T_WIEDER) / 0.7)


def grade(a, shot, t):
    st = shot["set"]
    if st == "mitternacht":      # dein Zimmer um Mitternacht: Monitorlila
        a = a * np.array([0.98, 0.95, 1.08], dtype=np.float32) + np.array([4, 1, 10], dtype=np.float32)
        return a * vignette(0.5)
    if st == "mama":             # Handykamera: warm, etwas heller
        a = a * np.array([1.05, 1.01, 0.96], dtype=np.float32) + np.array([4, 2, 0], dtype=np.float32)
        return a * vignette(0.25)
    k = klar(t)
    grau = a.mean(axis=2, keepdims=True)
    a = grau + (a - grau) * (1.12 + 0.06 * k)
    m = np.array([1.03, 1.0, 0.95], dtype=np.float32) * (1 - k) + np.array([1.03, 1.035, 1.06], dtype=np.float32) * k
    b = np.array([2, 0, 0], dtype=np.float32) * (1 - k) + np.array([1, 2, 5], dtype=np.float32) * k
    a = a * m + b
    return a * ((1 - k) * vignette(0.46) + k * vignette(0.24)) if 0.001 < k < 0.999 else a * vignette(0.46 if k < 0.5 else 0.24)


def bloom(a, schwelle, stark):
    """Leuchten: farbige Lichter (Monitore, Raketen) weich überstrahlen."""
    klein = np.asarray(Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).resize((W // 4, H // 4), Image.BILINEAR),
                       dtype=np.float32)
    m = klein.max(axis=2, keepdims=True)
    sat = (m - klein.min(axis=2, keepdims=True)) / np.maximum(m, 1.0)
    w = np.clip((m - schwelle) / (255.0 - schwelle), 0, 1) ** 1.2 * (0.3 + 0.7 * sat)
    hb = Image.fromarray(np.clip(klein * w * 1.6, 0, 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(5))
    g = (np.asarray(hb.filter(ImageFilter.GaussianBlur(3)), dtype=np.float32) * 0.9
         + np.asarray(hb.filter(ImageFilter.GaussianBlur(12)), dtype=np.float32) * 1.0)
    g = np.asarray(Image.fromarray(np.clip(g, 0, 255).astype(np.uint8)).resize((W, H), Image.BILINEAR),
                   dtype=np.float32) * stark
    return 255.0 - (255.0 - a) * (255.0 - np.clip(g, 0, 255)) / 255.0


# Raketen: Zeitpunkte wie in shots.py (s02b), Farben wie die Blumen am Himmel; sanfter Schein, kein Stroboskop
RAKETEN = {"02b_himmel": ((-0.1, .12, .34, .55, .75, .95), 26.0), "02c_gebrannt": ((-0.05, .28, .58, .92, 1.25), 58.0)}
R_FARBE = ((255, 214, 90), (255, 120, 180), (110, 200, 255), (140, 255, 150), (255, 150, 70), (200, 150, 255))


def raketenschein(a, t, shot):
    if shot["id"] not in RAKETEN:
        return a
    zeiten, stark = RAKETEN[shot["id"]]
    g = np.zeros(3, dtype=np.float32)
    for j, dt in enumerate(zeiten):
        u = t - shot["t0"] - dt
        if u >= 0:
            g += np.array(R_FARBE[j % 6], dtype=np.float32) / 255 * min(1.0, u / 0.07) * math.exp(-u / 0.26)
    return 255.0 - (255.0 - a) * (255.0 - np.clip(g * stark, 0, 120)) / 255.0


# ---------------------------------------------------------------- Sterne, Refrain
def stern(d, x, y, s, col):
    d.polygon([(x, y - s * 1.8), (x + s * 0.4, y - s * 0.4), (x + s * 1.8, y), (x + s * 0.4, y + s * 0.4),
               (x, y + s * 1.8), (x - s * 0.4, y + s * 0.4), (x - s * 1.8, y), (x - s * 0.4, y - s * 0.4)], fill=col)


def stern5(d, cx, cy, r, fill, outline=DUNKEL, width=5, dreh=0.0):
    pts = []
    for j in range(10):
        a = -math.pi / 2 + j * math.pi / 5 + dreh
        rr = r if j % 2 == 0 else r * 0.47
        pts.append((cx + rr * math.cos(a), cy + rr * math.sin(a)))
    d.polygon(pts, fill=fill, outline=outline, width=width)


def zoom(t, shot):
    """Refrain: beim Wort „high“ kurz heranzoomen; „Scheiße“ (13b): Stoß."""
    for e in REFRAINS:
        u = t - e["high"]
        if -0.02 <= u < 1.0:
            if u < 0.1:
                return 1.0 + 0.08 * ease(u / 0.1)
            return 1.08 - 0.04 * ease((u - 0.1) / 0.4) - 0.04 * ease((u - 0.6) / 0.4)
    if "punch" in (shot.get("fx") or []):
        return 1.0 + 0.10 * (1 - ease((t - shot["t0"]) / 0.22))
    if T_BAMM <= t < T_BAMM + 0.3:
        return 1.0 + 0.10 * (1 - ease((t - T_BAMM) / 0.3))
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
                s = 16 + 9 * math.sin(u * 12 + k * 1.7)
                stern(d, W / 2 + rx * math.cos(a), cap_y + ry * math.sin(a), s,
                      (255, 236, 120, al) if k % 2 else (190, 255, 200, al))


_KOPF = {}


def kopf_ort(fdir, sid, nm, t):
    """Bildposition der Augenhöhe einer Figur (aus gesicht_<shot>.json, render_shot.py)."""
    if sid not in _KOPF:
        p = os.path.join(fdir, f"gesicht_{sid}.json")
        d = json.load(open(p)) if os.path.exists(p) else {}
        _KOPF[sid] = sorted((int(f), r[nm]) for f, r in d.items() if nm in r)
    r = _KOPF[sid]
    if not r:
        return W / 2, 900.0
    f = t * FPS + 1
    fs = [x[0] for x in r]
    return (float(np.interp(f, fs, [x[1][0] for x in r])) * W, float(np.interp(f, fs, [x[1][2] for x in r])) * H)


def sternchen(img, t, shot, fdir):
    """Nach dem Handtaschen-Treffer kreisen Sternchen um den Kopf."""
    cx, cy = kopf_ort(fdir, shot["id"], "Gamer", t)
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    u = t - shot["t0"]
    for k in sorted(range(5), key=lambda k: math.sin(u * 5.2 + 2 * math.pi * k / 5)):
        a = u * 5.2 + 2 * math.pi * k / 5
        tiefe = math.sin(a)
        stern5(d, cx + 150 * math.cos(a), cy - 40 + 44 * tiefe, 27 + 8 * tiefe, (255, 214, 40) if tiefe > -0.3 else (222, 176, 30),
               dreh=u * 3 + k)
    img.alpha_composite(lay)


def bamm_bild():
    """Comic-Zacken mit BAMM!"""
    g = 760
    img = Image.new("RGBA", (g, g), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    for faktor, col in ((1.0, (232, 48, 44)), (0.80, (255, 210, 31))):
        pts = []
        for j in range(28):
            a = 2 * math.pi * j / 28
            r = (350 if j % 2 == 0 else 246) * faktor * (1 + 0.10 * math.sin(j * 2.7))
            pts.append((g / 2 + r * math.cos(a), g / 2 + r * 0.72 * math.sin(a)))
        d.polygon(pts, fill=col, outline=DUNKEL, width=10)
    tx = text_bild("BAMM!", 170, WEISS, stroke=16)
    img.alpha_composite(tx, ((g - tx.width) // 2, (g - tx.height) // 2))
    return mit_schatten(img)


BAMM = bamm_bild()

# ---------------------------------------------------------------- Mamas Videoanruf
_ANRUF = {}


def anruf_rahmen(fdir):
    """Handy-Rahmen: runde Ecken, „Mama“ mit Gesprächsdauer, dein kleines Bild oben rechts, Knöpfe unten."""
    if "img" in _ANRUF:
        return _ANRUF["img"]
    ss = 2
    maske = Image.new("L", (W * ss, H * ss), 255)
    ImageDraw.Draw(maske).rounded_rectangle((22 * ss, 22 * ss, (W - 22) * ss, (H - 22) * ss), radius=110 * ss, fill=0)
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    img.paste(Image.new("RGBA", (W, H), (16, 15, 20, 255)), (0, 0), maske.resize((W, H), Image.LANCZOS))
    d = ImageDraw.Draw(img)
    d.rounded_rectangle((21, 21, W - 22, H - 22), radius=110, outline=(70, 68, 84, 255), width=5)
    d.rounded_rectangle((W / 2 - 120, 52, W / 2 + 120, 96), radius=22, fill=(16, 15, 20, 255))
    # Name und Dauer
    d.ellipse((66, 300, 166, 400), fill=(240, 128, 170, 255), outline=(255, 255, 255, 255), width=5)
    d.text((116, 349), "M", font=font(62), fill=(255, 255, 255, 255), anchor="mm")
    d.text((188, 294), "Mama", font=font(58), fill=(255, 255, 255, 255), stroke_width=5, stroke_fill=DUNKEL)
    d.text((188, 360), "00:02", font=font(38), fill=(220, 255, 220, 255), stroke_width=4, stroke_fill=DUNKEL)
    # dein eigenes Bild (Standbild aus 16a: Schock mit Nudelsieb)
    s = shot_by_id("16a_ohnein")
    p = frame_path(fdir, int(round(s["t0"] * FPS)) + 4)
    if os.path.exists(p):
        q = Image.open(p).convert("RGB").resize((W, H), Image.LANCZOS)
        mx, my = kopf_ort(fdir, "16a_ohnein", "Gamer", s["t0"] + 0.1)
        bw, bh = 520, 700
        x0 = int(min(max(0, mx - bw / 2), W - bw))
        y0 = int(min(max(0, my - bh * 0.50), H - bh))
        q = q.crop((x0, y0, x0 + bw, y0 + bh)).resize((236, 318), Image.LANCZOS)
        m2 = Image.new("L", (236 * ss, 318 * ss), 0)
        ImageDraw.Draw(m2).rounded_rectangle((0, 0, 236 * ss - 1, 318 * ss - 1), radius=34 * ss, fill=255)
        img.paste(q.convert("RGBA"), (778, 296), m2.resize((236, 318), Image.LANCZOS))
        d.rounded_rectangle((776, 294, 1015, 615), radius=36, outline=(255, 255, 255, 255), width=6)
    # Knöpfe
    for cx, col in ((330, (60, 58, 72, 230)), (540, (232, 48, 44, 255)), (750, (60, 58, 72, 230))):
        d.ellipse((cx - 72, 1500 - 72, cx + 72, 1500 + 72), fill=col, outline=(255, 255, 255, 255), width=5)
    d.rounded_rectangle((313, 1462, 347, 1512), radius=17, fill=WEISS)                         # Mikrofon
    d.arc((300, 1474, 360, 1530), 0, 180, fill=WEISS, width=7)
    d.line((330, 1530, 330, 1544), fill=WEISS, width=7)
    d.arc((495, 1482, 585, 1572), 205, 335, fill=WEISS, width=24)                               # Auflegen
    d.rounded_rectangle((712, 1474, 762, 1526), radius=10, fill=WEISS)                         # Kamera
    d.polygon([(768, 1494), (792, 1478), (792, 1522), (768, 1506)], fill=WEISS)
    _ANRUF["img"] = img
    return img


# ---------------------------------------------------------------- Bild zusammensetzen
def farbe(frame, t, shot):
    """Bild auf 1080×1920 in der Farbstimmung des Schauplatzes, ohne Schrift."""
    a = np.asarray(frame.resize((W, H), Image.LANCZOS) if frame.size != (W, H) else frame, dtype=np.float32)
    a = grade(a, shot, t)
    if shot["set"] == "mitternacht":
        a = bloom(a, 175, 0.7)
        a = raketenschein(a, t, shot)
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))


def farbbild(fdir, nr):
    """Bild nr (ab 1) wie im Schnitt, ohne Schrift (für make_cover.py)."""
    t = (nr - 1) / FPS
    return farbe(Image.open(frame_path(fdir, nr)).convert("RGB"), t, set_at(t))


def compose(frame, t, fdir):
    shot = set_at(t)
    fx = shot.get("fx") or []
    img = farbe(frame, t, shot).convert("RGBA")
    z = zoom(t, shot)
    if z > 1.0005:
        zw, zh = int(W * z), int(H * z)
        img = img.resize((zw, zh), Image.BILINEAR).crop(((zw - W) // 2, (zh - H) // 2, (zw - W) // 2 + W, (zh - H) // 2 + H))
    if "anruf" in fx:
        img.alpha_composite(anruf_rahmen(fdir))
    if "sterne" in fx:
        sternchen(img, t, shot, fdir)
    u = t - T_BAMM
    if 0 <= u < 0.12:             # ein einzelner heller Schlag beim Treffer, das Bild bleibt erkennbar
        img.alpha_composite(Image.new("RGBA", (W, H), (255, 255, 255, int(130 * (1 - u / 0.12) ** 1.4))))
    if 0 <= u and t < shot_by_id("20a_hundedieb")["t1"]:
        legen(img, BAMM, 520, 700, sc=0.72 + 0.42 * ease(u / 0.12) - 0.08 * ease((u - 0.12) / 0.2), rot=-9 + 3 * math.sin(u * 40) * math.exp(-u * 6))
    for t0, t1, bild in ZAHLEN:
        if t0 <= t < t1:
            v = t - t0
            legen(img, bild, 365, 455, sc=1.0 + 0.45 * (1 - ease(v / 0.14)), rot=5 * math.sin(v * 9))
    for s in SCHILDER:
        if s["t0"] <= t <= s["t1"]:
            v = t - s["t0"]
            legen(img, s["img"], s["cx"], s["cy"], sc=1.0 + 0.3 * max(0.0, 1 - v / 0.1))
    ab, hoehe = CAP_Y_AB.get(shot["id"], (1e9, CAP_Y))
    cap_y = hoehe if t >= ab else CAP_Y
    for w in WORTE:
        if w["t0"] <= t < w["t1"]:
            v = t - w["t0"]
            sc = 1.0 + 0.22 * max(0.0, 1 - v / 0.08)
            rot = 0.0
            if w["high"]:
                sc *= 1.0 + 0.06 * math.sin(v * 14)
                rot = 5.0 * math.sin(v * 9)
            legen(img, w["img"], W / 2, cap_y, sc=sc, rot=rot)
            break
    funkeln(img, t, cap_y)
    for b in BLASEN:
        if b["t0"] <= t <= b["t1"]:
            v = t - b["t0"]
            legen(img, b["img"], b["cx"], b["cy"], sc=0.6 + 0.4 * ease(v / 0.15), rot=b["rot"],
                  al=min(1.0, (b["t1"] - t) / 0.1) if b["t1"] < set_ende(b["t0"] + 0.08) - 0.06 else 1.0)
    return img.convert("RGB")


def frame_path(fdir, f):
    p = os.path.join(fdir, f"f_{f:05d}.jpg")
    return p if os.path.exists(p) else os.path.join(fdir, f"f_{f:05d}.png")


NF = int(round(TOTAL * FPS))


def teil(fdir, i, n):
    """Bilder dieses Teils zusammensetzen und verlustarm zwischenspeichern (parallel in n Prozessen)."""
    a, b = NF * i // n, NF * (i + 1) // n
    ziel = os.path.join(BUILD, f"teil_{i}.mkv")
    enc = subprocess.Popen(["ffmpeg", "-nostdin", "-y", "-hide_banner", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt",
                            "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "pipe:0", "-c:v", "libx264", "-preset", "ultrafast",
                            "-qp", "8", "-pix_fmt", "yuv420p", "-threads", "2", ziel], stdin=subprocess.PIPE)
    last = None
    for f in range(a + 1, b + 1):
        p = frame_path(fdir, f)
        if os.path.exists(p):
            last = Image.open(p).convert("RGB")
        if last is None:
            raise SystemExit(f"Bild {f} fehlt")
        enc.stdin.write(compose(last, (f - 1) / FPS, fdir).tobytes())
        if (f - a) % 150 == 0:
            print(f"Teil {i}: {f - a}/{b - a}", flush=True)
    enc.stdin.close()
    if enc.wait():
        raise SystemExit("FEHLER beim Kodieren")
    print(f"Teil {i} fertig", flush=True)


def fertig(n):
    os.makedirs(OUT, exist_ok=True)
    liste = os.path.join(BUILD, "teile.txt")
    open(liste, "w").write("".join(f"file 'teil_{i}.mkv'\n" for i in range(n)))
    out = os.path.join(OUT, NAME)
    subprocess.run(["ffmpeg", "-nostdin", "-y", "-hide_banner", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", liste,
                    "-i", os.path.join(BUILD, "mix_ohne_musik.wav"), "-c:v", "libx264", "-preset", "medium", "-crf", "17",
                    "-pix_fmt", "yuv420p", "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709",
                    "-c:a", "aac", "-b:a", "192k", "-ar", "44100", "-shortest", "-movflags", "+faststart", out], check=True)
    print("fertig:", out)


if __name__ == "__main__":
    fdir, was = sys.argv[1], sys.argv[2]
    if was == "vorschau":
        for tt in [float(x) for x in sys.argv[3].split(",")]:
            f = min(NF, int(tt * FPS + 1e-6) + 1)
            p = frame_path(fdir, f)
            if os.path.exists(p):
                compose(Image.open(p).convert("RGB"), (f - 1) / FPS, fdir).save(os.path.join(BUILD, f"check_{tt:06.2f}.png"))
            else:
                print("fehlt:", p)
    elif was == "teil":
        teil(fdir, int(sys.argv[3]), int(sys.argv[4]))
    elif was == "fertig":
        fertig(int(sys.argv[3]))
