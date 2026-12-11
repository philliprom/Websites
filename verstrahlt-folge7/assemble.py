"""Schnitt SO HIGH · Folge 6 „Weihnachtsmarkt“ (Vorlage Folge 5): Farbstimmung je Set (Zimmer Monitorlila, Markt/Straße klarer Wintertag, Kiosk
warm, Elternwohnung warm gedämpft), Leuchten von Monitoren, Kühlschränken und Kerzen, Wort-für-Wort-Untertitel in der
Bildmitte (Schlüsselwörter gelb, kleine Wörter kleiner), Schilder und Geräuschwörter (Uhr „216 STUNDEN“, Haken-Schilder
„HEUTE: 24.12.“ und „MIT HOSE“, rotes „27.12.“ mit weißem Schlag), Refrain-Effekt (Ranzoom, wackelndes HIGH, Funkeln),
Sprechblasen (Kassierer, Mama). Das Ende läuft in den Anfang („Du bist so fucking high.“).

  python3 assemble.py <frames-ordner> [vorschau t1,t2,…]     vorschau: Standbilder nach build/check_<t>.png
  python3 assemble.py <frames-ordner> ohne_musik              zweite Fassung mit Ton ohne Musik (für einen TikTok-Sound)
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
EIS_DUNKEL = (14, 70, 150)
CAP_Y = 1000                 # Mitte der Wort-Untertitel
CAP_Y_SHOT = {"01c_suche": 520,        # Folge 6: über dem Monitor, alle Suchergebnisse frei
              "02b_ohr": 1190, "04b_stand": 1180, "13a_null": 1180,       # unter Gesicht / Kopf / Etikett
              "05c_bestellen": 560, "08a_karussell": 620, "10a_ausgang": 520,  # über ihm
              "11a_handy": 360}                                             # über dem Kopf, das Handy bleibt frei
WORT_MAX = 840               # größte Wortbreite: frei von den TikTok-Knöpfen rechts (ab x ≈ 960)
# Schilder, die nicht auf der Standardposition sitzen: Text -> (dx, y-Mitte)
SCHILD_POS = {"264 STUNDEN": (0, 520), "0,0 %": (0, 400)}   # Folge 6: Kalender frei; „0,0 %“ über dem Etikett
SCHILD_T = {}   # Folge 5: alle Schilder zum Wort
GER_FARBE = {"FLUPP": (255, 214, 70), "HICKS": (255, 150, 200), "ZISCH": (150, 236, 160), "WAU WAU": (255, 150, 60),
             "LA LA LAAA": (255, 255, 255), "#@!%!": (255, 90, 90), "KLOPF KLOPF": (255, 214, 70)}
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
            img = text_bild(anzeige(w), 88, WEISS, maxb=WORT_MAX)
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
        img = text_bild(text, 124, ROT, stroke=11)
    elif art == "haken":
        img = pille(text, 74, (255, 255, 255), DUNKEL, icon=icon_haken)
    elif art == "klein":
        img = pille(text, 70, GELB, DUNKEL)
    elif text == "VIP":
        img = pille(text, 84, GELB, DUNKEL)
    else:
        img = text_bild(text, 96, WEISS)
    _seite = -_seite
    winkel = {"uhr": 0.0, "kalt": -4.0, "haken": -3.0}.get(art, (-7.0 if _seite > 0 else 6.0))
    if winkel:
        img = img.rotate(winkel, resample=Image.BICUBIC, expand=True)
    dx = {"uhr": 0, "kalt": 0}.get(art, 170 * _seite)
    y = {"uhr": 640, "kalt": 470, "handy": 430}.get(art, 600)
    if text in SCHILD_POS:
        dx, y = SCHILD_POS[text]
    t_s = SCHILD_T.get(text, e["t"])
    dauer = 1.15
    rest = set_ende(t_s) - 0.02 - t_s            # Folge 4: jedes Schild endet am Schnitt (gehört zu seinem Bild),
    if rest >= 0.35:                             # außer es stünde dann kürzer als 0,35 s
        dauer = min(dauer, rest)
    SCHILDER.append(dict(t0=t_s, t1=t_s + dauer, img=img, x=(W - img.width) // 2 + dx, y=y - img.height // 2,
                         art=art))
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


BLASE_POS = {"kassierer": (0, 290, "links"), "mama": (0, 290, "links")}   # wer -> (dx, y oben, Schwanzseite)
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


def set_at(t):
    cur = SHOTS[0]
    for s in SHOTS:
        if s["t0"] <= t + 1e-6:
            cur = s
    return cur


def grade(a, shot):
    """a: float32-Bild. Zimmer: Monitorlila, Straße: klarer, kalter Wintertag, Kiosk: warmes Ladenlicht,
    Eltern: warmes, gedämpftes Wohnzimmer."""
    st = shot["set"]
    if st == "zimmer":
        a = a * np.array([0.96, 0.93, 1.08], dtype=np.float32) + np.array([3, 0, 10], dtype=np.float32)
        return a * vignette(0.55)
    if st in ("strasse", "markt"):
        grau = a.mean(axis=2, keepdims=True)
        a = grau + (a - grau) * 1.1
        a = a * np.array([0.98, 1.0, 1.04], dtype=np.float32) + np.array([0, 1, 4], dtype=np.float32)
        return a * vignette(0.3)
    if st == "eltern":     # warmes Wohnzimmerlicht, etwas gedämpft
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
BLITZE = []     # Folge 5: keine Blitze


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


# ---------------------------------------------------------------- Handy: Blitzfoto geht viral
VIRAL_FOTO = (33.8, (0.0, 0.16, 0.81, 0.75))  # Folge 6: Tanz mit dem Dackel (07b), Ausschnitt (x0, y0, x1, y1 relativ)
VIRAL_POS = (790, 330)       # Mitte x, Oberkante y des Handys (rechts neben seinem Gesicht)
SW, SH = 340, 600            # Bildschirm
_VIRAL = {}


def viral_foto(fdir):
    if "foto" not in _VIRAL:
        im = Image.open(frame_path(fdir, int(VIRAL_FOTO[0] * FPS) + 1)).convert("RGB")
        x0, y0, x1, y1 = VIRAL_FOTO[1]
        im = im.crop((int(x0 * im.width), int(y0 * im.height), int(x1 * im.width), int(y1 * im.height)))
        fh = int(SH * 0.70)
        sc = max(SW / im.width, fh / im.height)
        im = im.resize((int(im.width * sc + 1), int(im.height * sc + 1)), Image.LANCZOS)
        im = im.crop(((im.width - SW) // 2, (im.height - fh) // 2, (im.width - SW) // 2 + SW, (im.height - fh) // 2 + fh))
        a = np.asarray(im, dtype=np.float32)                 # Blitz-Look: hell, flach, heller Kern
        y, x = np.mgrid[0:fh, 0:SW].astype(np.float32)
        r = np.sqrt(((x - SW / 2) / (SW / 2)) ** 2 + ((y - fh * 0.45) / (fh / 2)) ** 2)
        a = a * 1.22 + 22 + 40 * np.clip(1 - r, 0, 1)[..., None]
        a = a * (1 - 0.35 * np.clip(r - 0.75, 0, 1))[..., None]
        _VIRAL["foto"] = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
    return _VIRAL["foto"]


def zahl_text(n):
    return f"{n:,}".replace(",", ".")


VIRAL_ZIEL = 100_000          # Folge 6: „Hunderttausend Aufrufe“


def viral_ende():
    return WT("p11", 13) + 0.35


def zaehler(t, shot):
    """Aufrufe: von 7 exponentiell auf 100.000 bis „Hunderttausend“."""
    a, b = shot["t0"] + 0.3, viral_ende()
    if t <= a:
        return 7
    if t >= b:
        return VIRAL_ZIEL
    u = (t - a) / (b - a)
    return int(round(10 ** (math.log10(7) + (math.log10(VIRAL_ZIEL) - math.log10(7)) * u ** 1.25)))


def icon_auge(d, cx, cy, s, col):
    d.ellipse((cx - s, cy - s * 0.58, cx + s, cy + s * 0.58), outline=col, width=max(4, int(s / 5)))
    d.ellipse((cx - s * 0.32, cy - s * 0.32, cx + s * 0.32, cy + s * 0.32), fill=col)


def icon_herz(d, cx, cy, s, col):
    d.ellipse((cx - s, cy - s * 0.75, cx, cy + s * 0.2), fill=col)
    d.ellipse((cx, cy - s * 0.75, cx + s, cy + s * 0.2), fill=col)
    d.polygon([(cx - s * 0.97, cy - s * 0.12), (cx + s * 0.97, cy - s * 0.12), (cx, cy + s * 0.95)], fill=col)


def handy_bild(fdir, n):
    scr = Image.new("RGBA", (SW, SH), (24, 20, 32, 255))
    scr.paste(viral_foto(fdir), (0, 0))
    d = ImageDraw.Draw(scr)
    fh = int(SH * 0.70)
    d.rounded_rectangle((SW // 2 - 50, 12, SW // 2 + 50, 34), radius=11, fill=(14, 12, 18))     # Kamera-Aussparung
    y = fh + 12
    icon_auge(d, 34, y + 20, 18, GELB)
    d.text((62, y + 2), "AUFRUFE", font=font(32), fill=GELB)
    zt = zahl_text(n)
    sz = 64
    while d.textlength(zt, font=font(sz)) > SW - 36 and sz > 30:
        sz -= 2
    d.text(((SW - d.textlength(zt, font=font(sz))) / 2, y + 44), zt, font=font(sz), fill=WEISS)
    icon_herz(d, 40, y + 146, 15, (255, 59, 92))
    d.text((64, y + 128), zahl_text(int(n * 0.21)) if n > 50 else "1", font=font(30), fill=WEISS)
    m = Image.new("L", (SW, SH), 0)
    ImageDraw.Draw(m).rounded_rectangle((0, 0, SW - 1, SH - 1), radius=46, fill=255)
    scr.putalpha(m)
    rb = 18
    img = Image.new("RGBA", (SW + 2 * rb + 20, SH + 2 * rb + 20), (0, 0, 0, 0))
    ImageDraw.Draw(img).rounded_rectangle((10, 10, 10 + SW + 2 * rb, 10 + SH + 2 * rb), radius=64, fill=(22, 18, 28),
                                          outline=DUNKEL, width=6)
    img.alpha_composite(scr, (10 + rb, 10 + rb))
    return mit_schatten(img, blur=12, dy=12, alpha=0.6)


def viral(img, t, shot, fdir):
    u = t - shot["t0"]
    k = ease(u / 0.3)
    ov = handy_bild(fdir, zaehler(t, shot))
    rot = -4.0 + 1.2 * math.sin(u * 3.0)
    if t >= viral_ende():                                 # Ziel erreicht: kurzer Hüpfer
        rot += 3.0 * math.sin((t - viral_ende()) * 26) * math.exp(-(t - viral_ende()) * 5)
    ov = ov.rotate(rot, resample=Image.BICUBIC, expand=True)
    x = VIRAL_POS[0] - ov.width // 2
    y = int(VIRAL_POS[1] + (1 - k) * (H - VIRAL_POS[1]))
    img.alpha_composite(ov, (x, y))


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


def compose(frame, t, fdir):
    shot = set_at(t)
    fx = shot.get("fx") or []
    a = np.asarray(frame.resize((W, H), Image.LANCZOS) if frame.size != (W, H) else frame, dtype=np.float32)
    a = grade(a, shot)
    if shot["set"] == "zimmer":
        a = bloom(a, 185, 0.7)
    elif shot["set"] == "kiosk":
        a = bloom(a, 205, 0.45)
    elif shot["set"] == "eltern":         # Kerzen am Adventskranz
        a = bloom(a, 215, 0.35)
    elif shot["set"] == "markt":          # Folge 6: warme Birnen an Buden, Karussell und Lichterketten
        a = bloom(a, 215, 0.4)
    img = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).convert("RGBA")
    z = refrain_zoom(t)
    if z > 1.0005:
        zw, zh = int(W * z), int(H * z)
        img = img.resize((zw, zh), Image.BILINEAR).crop(((zw - W) // 2, (zh - H) // 2, (zw - W) // 2 + W,
                                                          (zh - H) // 2 + H))
    frost(img, t)
    if "glitzer" in fx:
        glitzer(img, t, shot)
    if "viral" in fx:
        viral(img, t, shot, fdir)
    col, al = blitz(t)
    if al > 0.005:
        img.alpha_composite(Image.new("RGBA", (W, H), col + (int(255 * min(1.0, al)),)))
    for s in SCHILDER:
        if s["t0"] <= t <= s["t1"]:
            u = t - s["t0"]
            sc = 1.0 + 0.3 * max(0.0, 1 - u / 0.1)
            ov = s["img"]
            if s["art"] == "geraeusch":
                ov = ov.rotate(3 * math.sin(t * 40), resample=Image.BILINEAR)
            if sc > 1.001:
                ov = ov.resize((int(ov.width * sc), int(ov.height * sc)), Image.BILINEAR)
            sx, sy = s["x"], s["y"]
            img.alpha_composite(ov, (max(0, min(W - ov.width, sx - (ov.width - s["img"].width) // 2)),
                                     max(0, sy - (ov.height - s["img"].height) // 2)))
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
    varianten = [("so_high_folge6_ohne_musik.mp4", "mix_ohne_musik.wav")]   # nur ohne Musik (Sound kommt in TikTok)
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
