"""Schnitt SO HIGH · Folge 8 „Der dritte Advent“ (Vorlage Folge 7): Farbstimmung je Einstellung (Nachbarwohnzimmer
warm, draußen kalter Wintertag), Leuchten von Kerzen und Lichterkette, Wort-für-Wort-Untertitel (Schlüsselwörter gelb,
kleine Wörter kleiner, Mama am Telefon rosa), Schilder und Geräuschwörter (Uhr „312 STUNDEN“, „GRRR“, Handy „MAMA“,
„TATÜTATA“), Blaulicht-Flackern ab der Sirene (im Takt des Fensters im Bild), Refrain-Effekt (Ranzoom, wackelndes HIGH,
Funkeln). Das Ende läuft in den Anfang („Du bist so fucking high.“).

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
ROSA = (255, 178, 214)     # Folge 8: Mama am Telefon
EIS_DUNKEL = (14, 70, 150)
CAP_Y = 1000                 # Mitte der Wort-Untertitel
CAP_Y_SHOT = {"01a_dose": 760,                                   # zwischen Omas Kinn und der Dose
              "04a_vorher": 640, "12a_karton": 560, "11a_muetze": 520, "16a_dackel": 560,   # über Dose, Karton, Mütze, Dackel
              "09b_drei": 1180, "09c_zwei": 1180, "09d_eins": 1180, "10a_bernd": 1150,
              "08c_refrain": 1150, "16b_hatte": 1080}                    # Refrain: HIGH unter Grinsen bzw. Kinn      # unter Mund und Kinn
# Sprecherfarben der Aussagen (Erzähler weiß; Schlüsselwörter gelb)
FARBE_WER = {"oma": (255, 206, 160), "bernd": (172, 236, 182), "gabi": (255, 178, 214), "lena": (160, 220, 255),
             "nachbar": (212, 194, 255)}
COUNTDOWN = {"drei", "zwei", "eins"}
WORT_MAX = 840               # größte Wortbreite: frei von den TikTok-Knöpfen rechts (ab x ≈ 960)
# Schilder, die nicht auf der Standardposition sitzen: Text -> (dx, y-Mitte)
SCHILD_POS = {"TATÜTATA": (175, 520), "GRRR": (-290, 950)}   # Krimi 16b: GRRR links über dem Dackel (über „HATTE“)   # Folge 8: Sirene über dem blauen Fenster (rechts, über den TikTok-Knöpfen)
SCHILD_T = {}   # Folge 5: alle Schilder zum Wort
GER_FARBE = {"FLUPP": (255, 214, 70), "HICKS": (255, 150, 200), "ZISCH": (150, 236, 160), "WAU WAU": (255, 150, 60),
             "LA LA LAAA": (255, 255, 255), "#@!%!": (255, 90, 90), "KLOPF KLOPF": (255, 214, 70),
             "GRRR": (255, 140, 60), "TATÜTATA": (110, 175, 255)}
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
        farbe = FARBE_WER.get(l["who"], WEISS)
        if high or (l["id"] == "p09" and key.strip("-") in COUNTDOWN):
            img = text_bild(anzeige(w), 190, GELB, stroke=13, maxb=WORT_MAX)
        elif key in gelb or key.strip("-") in gelb:
            img = text_bild(anzeige(w), 128, GELB, maxb=WORT_MAX)
        elif key in KLEIN:
            img = text_bild(anzeige(w), 88, farbe, maxb=WORT_MAX)
        else:
            img = text_bild(anzeige(w), 118, farbe, maxb=WORT_MAX)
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
    elif art == "zeit":
        img = pille(text, 62, (255, 236, 200), DUNKEL, icon=icon_uhr)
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
    elif text == "VIP":
        img = pille(text, 84, GELB, DUNKEL)
    else:
        img = text_bild(text, 96, WEISS)
    _seite = -_seite
    winkel = {"uhr": 0.0, "kalt": -4.0, "haken": -3.0, "zeit": 0.0}.get(art, (-7.0 if _seite > 0 else 6.0))
    if winkel:
        img = img.rotate(winkel, resample=Image.BICUBIC, expand=True)
    dx = {"uhr": 0, "kalt": 0, "zeit": 0}.get(art, 170 * _seite)
    y = {"uhr": 640, "kalt": 470, "handy": 430, "zeit": 400}.get(art, 600)
    if text in SCHILD_POS:
        dx, y = SCHILD_POS[text]
    t_s = SCHILD_T.get(text, e["t"])
    dauer = 1.15 if art != "zeit" else 9.0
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
RUECKBLENDE = {"04a_vorher"}
SEPIA = np.array([[0.393, 0.349, 0.272], [0.769, 0.686, 0.534], [0.189, 0.168, 0.131]], dtype=np.float32)
DRAUSSEN = {"02a_sms", "02b_klingel", "03a_frau", "13b_refrain"}       # Folge 8: kalter Wintertag vor der Tür
# Blaulicht: Beginn je Einstellung relativ zum Einstellungsbeginn (wie raum(blau=…) in shots.py), Takt 0,25 s
BLAU_AB = {"12b_blaulicht": 0.05, "12c_gabi": -0.3, "13a_stueck": -0.2, "13b_refrain": -0.1}
BLAU_TAKT = 0.25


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
    if shot["id"] in RUECKBLENDE:        # Krimi: Rückblende in Sepia, starke Vignette (Körnung in compose)
        g = a @ SEPIA
        a = 0.82 * g + 0.18 * a
        return a * vignette(0.75)
    if st in ("eltern", "nachbarn", "krimi"):     # warmes Wohnzimmerlicht, etwas gedämpft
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



# ---------------------------------------------------------------- Krimi: Namen, Kreise, Rückspulen, Körnung
PUNKTE = {}


def punkte_laden(pdir):
    for sh in SHOTS:
        p = os.path.join(pdir, f'punkte_{sh["id"]}.json')
        if os.path.exists(p):
            d = json.load(open(p))
            PUNKTE[sh["id"]] = {int(k): v for k, v in d.items()}


def punkt(sid, key, t):
    """Bildposition (px) und Größe eines markierten Punkts zur Zeit t (nächstes gerendertes Bild)."""
    d = PUNKTE.get(sid)
    if not d:
        return None
    f = int(round(t * FPS)) + 1
    ks = sorted(d)
    f = min(max(f, ks[0]), ks[-1])
    while f not in d and f > ks[0]:
        f -= 1
    v = d.get(f, {}).get(key)
    if v is None:
        return None
    return v[0] * W, v[1] * H, v[2]


def namensschild(text, size=74):
    """Fahndungsfoto-Tafel: schwarz mit weißer Schrift."""
    img = pille(text, size, (24, 22, 30), (255, 255, 255))
    return img


NAMEN_FOTO = {"05a_bernd": "#1  BERND", "06a_gabi": "#2  GABI", "07a_lena": "#3  LENA", "08a_nachbar": "#4  DU"}
NAMEN_IMG = {sid: namensschild(t) for sid, t in NAMEN_FOTO.items()}
TAG_TEXT = {"Nachbar": "DU"}                     # der vierte Verdächtige bist du (SO-HIGH-Typ)
TAG_IMG = {nm: pille(TAG_TEXT.get(nm, nm.upper()), 46, (255, 255, 255), DUNKEL) for nm in ("Bernd", "Gabi", "Lena", "Nachbar")}
TAG_SHOTS = {"09a_na"}
# Rote Kreise: Einstellung -> (Zeit, Radius in m am Objekt, Mindestradius px)
KREISE = {"11a_muetze": (WT("p11", 7), 0.23, 120), "12a_karton": (WT("p12", 2), 0.27, 140),
          "14a_lena_folie": (WT("p13", 8), 0.08, 85)}
RUECKSPUL = {"11a_muetze": 0.55}
ENDE_TEXT = (LINE["p16"]["end"] + 0.3, "RICHTIG GERATEN?")
ENDE_Y = 1000                                   # Mitte der Endpille: auf dem Hoodie (oben hältst du den Zimtstern hoch)
ENDE_IMG = pille(ENDE_TEXT[1], 74, GELB, DUNKEL)


def kreis(img, t, shot):
    k = KREISE.get(shot["id"])
    if not k or t < k[0]:
        return
    pt = punkt(shot["id"], "kreis", t)
    if pt is None:
        return
    x, y, r = pt
    rad = max(k[2], r * k[1] / 16.0 * W)
    u = min(1.0, (t - k[0]) / 0.3)
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    box = (x - rad * 1.15, y - rad, x + rad * 1.15, y + rad)
    end = -80 + 380 * ease(u)
    d.arc(box, -80, end, fill=(255, 255, 255, 235), width=22)
    d.arc(box, -80, end, fill=ROT + (255,), width=13)
    img.alpha_composite(lay)


def rueckspulen(a, t, shot):
    """VHS-Rückspulen am Anfang der Einstellung: Zeilen verschoben, Farbsäume, Rauschband."""
    dur = RUECKSPUL.get(shot["id"])
    if dur is None:
        return a
    u = t - shot["t0"]
    if not 0 <= u < dur:
        return a
    st = 1.0 - u / dur
    rg = np.random.RandomState(int(t * 1000) % 100000)
    out = a.copy()
    rows = np.arange(H)
    shift = (np.sin(rows / 37.0 + t * 40) * 26 * st + rg.randn(H) * 7 * st).astype(int)
    for y0 in range(0, H, 8):
        out[y0:y0 + 8] = np.roll(a[y0:y0 + 8], shift[y0], axis=1)
    out[..., 0] = np.roll(out[..., 0], int(14 * st), axis=1)
    out[..., 2] = np.roll(out[..., 2], -int(14 * st), axis=1)
    by = int((u / dur) * H * 1.3) % H
    band = slice(max(0, by - 40), min(H, by + 40))
    out[band] = out[band] * 0.4 + rg.uniform(120, 255, out[band].shape).astype(np.float32) * 0.6
    return out * (1 - 0.15 * st) + 18 * st


def spul_icon(img, t, shot):
    dur = RUECKSPUL.get(shot["id"])
    if dur is None:
        return
    u = t - shot["t0"]
    if not 0 <= u < dur + 0.35:
        return
    al = int(255 * min(1.0, (dur + 0.35 - u) / 0.35))
    d = ImageDraw.Draw(img)
    x0, y0, s_ = 90, 330, 64
    for k in range(2):
        xx = x0 + k * s_ * 0.85
        d.polygon([(xx + s_, y0), (xx + s_, y0 + s_), (xx, y0 + s_ / 2)], fill=(255, 255, 255, al),
                  outline=(20, 16, 26, al))
    f = font(54)
    d.text((x0 + 2 * s_ * 0.85 + 26, y0 + 2), "ZURÜCK", font=f, fill=(255, 255, 255, al), stroke_width=5,
           stroke_fill=(20, 16, 26, al))


def koernung(a, t, shot):
    if shot["id"] not in RUECKBLENDE:
        return a
    rg = np.random.RandomState(int(t * FPS) + 11)
    n_ = rg.randn(H // 2, W // 2).astype(np.float32)
    n_ = np.repeat(np.repeat(n_, 2, axis=0), 2, axis=1)[..., None] * 9.0
    flick = 1.0 + 0.04 * math.sin(t * 47.0)
    return a * flick + n_


def namen(img, t, shot):
    if shot["id"] in NAMEN_IMG:
        ov = NAMEN_IMG[shot["id"]]
        u = t - shot["t0"]
        sc = 1.0 + 0.25 * max(0.0, 1 - u / 0.12)
        if sc > 1.001:
            ov = ov.resize((int(ov.width * sc), int(ov.height * sc)), Image.BILINEAR)
        img.alpha_composite(ov, ((W - ov.width) // 2, 330 - ov.height // 2))
    if shot["id"] in TAG_SHOTS:
        u = t - shot["t0"]
        for k_, nm in enumerate(("Bernd", "Gabi", "Lena", "Nachbar")):
            pt = punkt(shot["id"], nm, t)
            if pt is None or u < 0.15 * k_:
                continue
            ov = TAG_IMG[nm]
            x = int(min(max(pt[0] - ov.width / 2, 8), W - ov.width - 8))
            img.alpha_composite(ov, (x, int(pt[1] - ov.height)))
    if t >= ENDE_TEXT[0]:
        ov = ENDE_IMG
        u = t - ENDE_TEXT[0]
        sc = 1.0 + 0.3 * max(0.0, 1 - u / 0.12)
        if sc > 1.001:
            ov = ov.resize((int(ov.width * sc), int(ov.height * sc)), Image.BILINEAR)
        img.alpha_composite(ov, ((W - ov.width) // 2, ENDE_Y - ov.height // 2))


def compose(frame, t, fdir):
    shot = set_at(t)
    fx = shot.get("fx") or []
    a = np.asarray(frame.resize((W, H), Image.LANCZOS) if frame.size != (W, H) else frame, dtype=np.float32)
    a = grade(a, shot)
    if shot["set"] == "zimmer":
        a = bloom(a, 185, 0.7)
    elif shot["set"] == "kiosk":
        a = bloom(a, 205, 0.45)
    elif shot["set"] in ("eltern", "nachbarn", "krimi"):         # Kerzen am Adventskranz, Lichterkette
        a = bloom(a, 215, 0.35)
    elif shot["set"] in ("markt", "schlange"):   # Folge 6/7: warme Birnen an Buden und Lichterketten
        a = bloom(a, 215, 0.4)
    a = blaulicht(a, t, shot)
    a = koernung(a, t, shot)
    a = rueckspulen(a, t, shot)
    img = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).convert("RGBA")
    z = refrain_zoom(t)
    if z > 1.0005:
        zw, zh = int(W * z), int(H * z)
        img = img.resize((zw, zh), Image.BILINEAR).crop(((zw - W) // 2, (zh - H) // 2, (zw - W) // 2 + W,
                                                          (zh - H) // 2 + H))
    frost(img, t)
    kreis(img, t, shot)
    namen(img, t, shot)
    spul_icon(img, t, shot)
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
    punkte_laden(os.path.join(BUILD, "punkte"))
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
    varianten = [("wer_wars_omas_plaetzchen.mp4", "mix_ohne_musik.wav")]   # nur ohne Musik (Sound kommt in TikTok)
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
