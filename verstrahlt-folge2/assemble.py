"""Schnitt SO HIGH · Folge 2 „Der Nikolaus“: Nachtstimmung je Set, Leuchten der Lichter (Bloom), Schneefall auf der
Straße, Fischauge mit runder Maske beim Blick durch den Türspion, Rot/Grün-Licht im Gesicht im Takt der Wörter,
Wort-für-Wort-Untertitel in der Bildmitte (Schlüsselwörter gelb, „Rot“/„Grün“ farbig, kleine Wörter kleiner),
Schilder und Geräuschwörter, Endgegner-Schild mit Lebensbalken, Refrain-Effekt (Ranzoom, wackelndes HIGH, Funkeln),
Sprechblasen (Nikolaus durch die Tür, Mama am Telefon), „TAG 6“ am Ende (das Video läuft in den Anfang).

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


def set_ende(t):
    """Ende der Einstellung, die zur Zeit t läuft."""
    for s in SHOTS:
        if s["t0"] <= t + 1e-6 < s["t1"]:
            return s["t1"]
    return TOTAL


TOTAL = TL["total"]
GELB = (255, 210, 31)
WEISS = (255, 255, 255)
ROT = (255, 59, 48)
GRUEN = (64, 232, 96)
DUNKEL = (20, 16, 26)
CAP_Y = 1000                 # Mitte der Wort-Untertitel
CAP_Y_SHOT = {"03b_stiefel": 660}   # Einstellungen, in denen die Wörter höher stehen (Stiefel unten frei)
WORT_MAX = 840               # größte Wortbreite: frei von den TikTok-Knöpfen rechts (ab x ≈ 960)
ZEIGER_POS = {"STIEFEL": (-120, 870)}   # Zeiger-Schilder, die nicht mittig auf y 610 sitzen: Text -> (dx, y)
OHNE_SCHILD = {"HEADSET", "SACK"}   # HEADSET: Nahaufnahme, der Zeiger träfe die Stirn; SACK: das Wort steht schon auf dem Sack
KLEIN = {"du", "so", "ist", "die", "der", "den", "am", "es", "er", "in", "und", "da", "mit", "zu", "dir", "ein",
         "eine", "für", "das", "wie", "alle", "auf", "dein", "dich", "an", "was", "seit", "zum", "mal", "sind"}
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
BLASEN = []
for l in TL["lines"]:
    if l.get("sprechblase"):
        continue
    gelb = {norm(g) for g in l["gelb"]}
    farbe = l.get("farbe", {})
    ws = l["words"]
    rk = l.get("refrain")
    for i, (a, b, w) in enumerate(ws):
        t0 = l["start"] + a
        t1 = l["start"] + (ws[i + 1][0] if i + 1 < len(ws) else b + 0.18)
        key = norm(w).replace("hai", "high")
        high = rk is not None and i == rk + 4
        if high:
            img = text_bild(anzeige(w), 176, GELB, stroke=13, maxb=WORT_MAX)
        elif str(i) in farbe:
            img = text_bild(anzeige(w), 150, ROT if farbe[str(i)] == "rot" else GRUEN, stroke=12, maxb=WORT_MAX)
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


def icon_handy(d, x, y, s, col):
    d.rounded_rectangle((x + s * 0.22, y, x + s * 0.78, y + s), radius=s // 8, outline=col, width=max(4, s // 10))
    d.ellipse((x + s * 0.44, y + s * 0.8, x + s * 0.56, y + s * 0.92), fill=col)


def geraeusch_bild(text, col=(255, 176, 0), size=112):
    img = text_bild(text, size, col, stroke=11, stroke_col=DUNKEL)
    return img


def zeiger_bild(text):
    p = pille(text, 64, (255, 255, 255), DUNKEL)
    img = Image.new("RGBA", (p.width, p.height + 90), (0, 0, 0, 0))
    img.alpha_composite(p, (0, 0))
    d = ImageDraw.Draw(img)
    cx = p.width // 2
    d.polygon([(cx - 26, p.height - 14), (cx + 26, p.height - 14), (cx, p.height + 70)], fill=(255, 255, 255),
              outline=DUNKEL, width=5)
    return img


def boss_bild(text):
    """Endgegner-Einblendung wie im Spiel: kleiner Kopf „BOSS“, großer roter Name, darunter leerer Lebensbalken
    (die Füllung läuft im Schnitt hoch)."""
    titel = text_bild(text, 112, ROT, stroke=11)
    kopf = text_bild("BOSS", 54, WEISS, stroke=7)
    bw, bh = 660, 46
    img = Image.new("RGBA", (max(titel.width, bw + 40), kopf.height + titel.height + bh + 10), (0, 0, 0, 0))
    img.alpha_composite(kopf, ((img.width - kopf.width) // 2, 0))
    img.alpha_composite(titel, ((img.width - titel.width) // 2, kopf.height - 28))
    by = kopf.height + titel.height - 30
    bx = (img.width - bw) // 2
    d = ImageDraw.Draw(img)
    d.rounded_rectangle((bx, by, bx + bw, by + bh), radius=12, fill=(30, 24, 34), outline=DUNKEL, width=7)
    return img, (bx + 7, by + 7, bx + bw - 7, by + bh - 7)


SCHILDER = []
_seite = 1
for k, e in enumerate([e for e in TL["events"] if e["kind"] == "schild" and e["text"] not in OHNE_SCHILD]):
    art, text = e["art"], e["text"]
    balken = None
    if art == "uhr":
        img = pille(text, 70, (255, 255, 255), DUNKEL, icon=icon_uhr)
    elif art == "handy":
        img = pille(text, 78, (255, 255, 255), DUNKEL, icon=icon_handy)
    elif art == "geraeusch":
        img = geraeusch_bild(text)
    elif art == "zeiger":
        img = zeiger_bild(text)
    elif art == "rot":
        img = text_bild(text, 124, ROT, stroke=11)
    elif art == "gross":
        img = text_bild(text, 250, GELB, stroke=18)
    elif art == "boss":
        img, balken = boss_bild(text)
    else:
        img = text_bild(text, 96, WEISS)
    _seite = -_seite
    winkel = {"gross": 0.0, "zeiger": 0.0, "boss": 0.0}.get(art, (-7.0 if _seite > 0 else 6.0))
    if winkel:
        img = img.rotate(winkel, resample=Image.BICUBIC, expand=True)
    dx = {"gross": 0, "zeiger": 0, "uhr": 0, "boss": 0}.get(art, 170 * _seite)
    y = {"gross": 560, "zeiger": 610, "uhr": 640, "boss": 470, "handy": 430}.get(art, 600)
    if art == "zeiger" and text in ZEIGER_POS:
        dx, y = ZEIGER_POS[text]
    dauer = {"gross": 99.0, "boss": 1.6}.get(art, 1.15)
    if art in ("zeiger", "boss"):               # gehört zu etwas im Bild: endet spätestens mit der Einstellung
        dauer = min(dauer, max(0.45, set_ende(e["t"]) - 0.02 - e["t"]))
    for _s in SHOTS:                             # dort stehen die Wörter höher: Schilder von davor enden am Schnitt
        if _s["id"] in CAP_Y_SHOT and e["t"] < _s["t0"] < e["t"] + dauer:
            dauer = _s["t0"] - 0.02 - e["t"]
    SCHILDER.append(dict(t0=e["t"], t1=e["t"] + dauer, img=img, x=(W - img.width) // 2 + dx, y=y - img.height // 2,
                         art=art, balken=balken))
SCHILDER.sort(key=lambda x: x["t0"])
for cur, nxt in zip(SCHILDER, SCHILDER[1:]):     # nicht zwei Schilder übereinander
    if cur["art"] != "gross":
        cur["t1"] = min(cur["t1"], nxt["t0"] - 0.02)


# ---------------------------------------------------------------- Sprechblasen
def blase(text, telefon=False, gelb_w=()):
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
    bg = (240, 244, 250) if telefon else (255, 255, 255)
    d.polygon([(70, bh), (150, bh), (60, bh + 90)], fill=bg, outline=DUNKEL, width=7)
    d.rounded_rectangle((20, 20, 20 + bw, 20 + bh), radius=48, fill=bg, outline=DUNKEL, width=7)
    d.polygon([(76, bh + 10), (144, bh + 10), (66, bh + 78)], fill=bg)
    y = 20 + 35
    for z in zeilen:
        x = 20 + (bw - d0.textlength(" ".join(z), font=f)) / 2
        for w in z:
            col = (230, 160, 0) if norm(w) in gelb_w else DUNKEL
            d.text((x, y), w, font=f, fill=col)
            x += d0.textlength(w + " ", font=f)
        y += lh
    if telefon:                                 # Anruf-Abzeichen oben rechts: dunkler Kreis mit weißem Handy
        cx, cy, r = 20 + bw - 34, 32, 32
        d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=DUNKEL, outline=(255, 255, 255), width=4)
        icon_handy(d, cx - 20, cy - 20, 40, (255, 255, 255))
    return mit_schatten(img)


for l in TL["lines"]:
    if l.get("sprechblase"):
        img = blase(l["sub"], telefon=l["who"] == "mama", gelb_w={norm(g) for g in l["gelb"]})
        BLASEN.append(dict(t0=l["start"] - 0.05, t1=l["end"] + 0.45, img=img,
                           x=(W - img.width) // 2 + (60 if l["who"] == "mama" else -40),
                           y=430 if l["who"] == "mama" else 300))     # Nikolaus: über seinem Gesicht im Spion

REFRAINS = [e for e in TL["events"] if e["kind"] == "refrain"]


# ---------------------------------------------------------------- Farbstimmung (Nacht)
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
    """a: float32-Bild. Zimmer: Monitorlila, Straße: kalte Winternacht, Flur: warmes Deckenlicht."""
    st = shot["set"]
    if st == "zimmer":
        a = a * np.array([0.96, 0.93, 1.08], dtype=np.float32) + np.array([3, 0, 10], dtype=np.float32)
        return a * vignette(0.55)
    if st == "strasse":
        grau = a.mean(axis=2, keepdims=True)
        a = grau + (a - grau) * 1.15
        a = a * np.array([0.93, 0.98, 1.1], dtype=np.float32) + np.array([0, 2, 8], dtype=np.float32)
        return a * vignette(0.4)
    a = a * np.array([1.05, 1.0, 0.92], dtype=np.float32)
    return a * vignette(0.35)


def bloom(a, schwelle, stark, blau_weg=False):
    """Leuchten: helle/gesättigte Lichter (Fenster, Lichterkette, Laternen, Monitore) weich überstrahlen."""
    klein = np.asarray(Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).resize((W // 4, H // 4), Image.BILINEAR),
                       dtype=np.float32)
    m = klein.max(axis=2, keepdims=True)
    sat = (m - klein.min(axis=2, keepdims=True)) / np.maximum(m, 1.0)
    w = np.clip((m - schwelle) / (255.0 - schwelle), 0, 1) ** 1.2 * (0.3 + 0.7 * sat)   # farbige Lichter > Weiß
    if blau_weg:   # Nacht: Lichter sind warm, rot oder grün; Blaues/Lila (Hoodie im Türlicht, Schnee) leuchtet nicht
        blau = klein[..., 2:3] - np.maximum(klein[..., 0:1], klein[..., 1:2])
        w = w * (1.0 - 0.85 * np.clip(blau / 40.0, 0, 1))
    hell = klein * w
    hb = Image.fromarray(np.clip(hell * 1.6, 0, 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(5))  # kleine Birnen größer
    g = (np.asarray(hb.filter(ImageFilter.GaussianBlur(3)), dtype=np.float32) * 0.9
         + np.asarray(hb.filter(ImageFilter.GaussianBlur(12)), dtype=np.float32) * 1.0)
    g = np.asarray(Image.fromarray(np.clip(g, 0, 255).astype(np.uint8)).resize((W, H), Image.BILINEAR),
                   dtype=np.float32) * stark
    return 255.0 - (255.0 - a) * (255.0 - np.clip(g, 0, 255)) / 255.0          # Screen


# ---------------------------------------------------------------- Schneefall (Straße)
_rng = np.random.default_rng(6)
N_FLOCKEN = 190
FL_X = _rng.uniform(0, W, N_FLOCKEN)
FL_Y = _rng.uniform(0, H, N_FLOCKEN)
FL_GR = np.where(_rng.random(N_FLOCKEN) < 0.08, _rng.uniform(10, 16, N_FLOCKEN), _rng.uniform(2.2, 6.0, N_FLOCKEN))
FL_V = 50 + FL_GR * 22 + _rng.uniform(0, 40, N_FLOCKEN)           # große (nahe) Flocken fallen schneller
FL_PH = _rng.uniform(0, 2 * math.pi, N_FLOCKEN)
FL_F = _rng.uniform(0.6, 1.5, N_FLOCKEN)
FL_A = np.where(FL_GR > 9, 150, _rng.uniform(150, 235, N_FLOCKEN))


def schnee(img, t):
    klein = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    gross = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    dk, dg = ImageDraw.Draw(klein), ImageDraw.Draw(gross)
    for i in range(N_FLOCKEN):
        y = (FL_Y[i] + FL_V[i] * t) % (H + 80) - 40
        x = (FL_X[i] + 22 * math.sin(t * FL_F[i] + FL_PH[i]) + 14 * t) % (W + 60) - 30
        r = FL_GR[i]
        d = dg if r > 9 else dk
        d.ellipse((x - r, y - r, x + r, y + r), fill=(238, 243, 255, int(FL_A[i])))
    img.alpha_composite(gross.filter(ImageFilter.GaussianBlur(3.5)))
    img.alpha_composite(klein.filter(ImageFilter.GaussianBlur(0.8)))


# ---------------------------------------------------------------- Türspion: Fischauge mit runder Maske
SPION_C = (540.0, 800.0)
SPION_R = 505.0
_SPION = {}


def _spion_karten():
    y, x = np.mgrid[0:H, 0:W].astype(np.float32)
    dx, dy = x - SPION_C[0], y - SPION_C[1]
    r = np.sqrt(dx * dx + dy * dy) / SPION_R
    k = 1.25 * (0.55 + 0.45 * np.minimum(r, 1.05) ** 2)            # Mitte vergrößert, Rand gestaucht
    sx = np.clip(SPION_C[0] + dx * k, 0, W - 1.001)
    sy = np.clip(SPION_C[1] + dy * k, 0, H - 1.001)
    x0, y0 = np.floor(sx).astype(np.int64), np.floor(sy).astype(np.int64)
    wx, wy = (sx - x0)[..., None], (sy - y0)[..., None]
    i00 = y0 * W + x0
    # Helligkeit: Rand innen abdunkeln, außen schwarz mit Messingring
    innen = 1.0 - 0.8 * np.clip((r - 0.72) / 0.28, 0, 1) ** 2
    ring = np.clip(1 - np.abs(r - 1.015) / 0.018, 0, 1)
    rand = np.clip((r - 1.0) / 0.006, 0, 1)                          # weiche Kante
    _SPION.update(i00=i00, wx=wx.astype(np.float32), wy=wy.astype(np.float32), innen=innen[..., None].astype(np.float32),
                  ring=ring[..., None].astype(np.float32), rand=rand[..., None].astype(np.float32))


def spion(a):
    if not _SPION:
        _spion_karten()
    q = _SPION
    flach = a.reshape(-1, 3)
    i00 = q["i00"]
    p00, p01, p10, p11 = flach[i00], flach[i00 + 1], flach[i00 + W], flach[i00 + W + 1]
    wx, wy = q["wx"], q["wy"]
    out = (p00 * (1 - wx) + p01 * wx) * (1 - wy) + (p10 * (1 - wx) + p11 * wx) * wy
    out = out * q["innen"]
    aussen = np.array([10, 9, 14], dtype=np.float32)
    out = out * (1 - q["rand"]) + aussen * q["rand"]
    messing = np.array([150, 128, 82], dtype=np.float32)
    return out * (1 - q["ring"] * 0.85) + messing * q["ring"] * 0.85


# ---------------------------------------------------------------- Rot/Grün-Licht der Lichterkette im Gesicht
def _blinkplan():
    """Wie lichter() in shots.py: vor „Rot.“ schnelles Wechselblinken, auf „Rot. Grün. Rot. Grün.“ genau im Wort-Takt,
    danach alle 0,42 s."""
    l = next(x for x in TL["lines"] if x["id"] == "p09")
    t9 = l["start"]
    w = [l["start"] + l["words"][k][0] for k in range(4, 9)]
    ev, t, flip = [], t9 + 0.05, True
    while t < w[0] - 0.08:
        ev.append((t, "rot" if flip else "gruen"))
        flip = not flip
        t += 0.3
    ev += [(w[0], "rot"), (w[1], "gruen"), (w[2], "rot"), (w[3], "gruen")]
    t, flip = w[4], True
    while t < TOTAL + 1:
        ev.append((t, "rot" if flip else "gruen"))
        flip = not flip
        t += 0.42
    return ev


BLINK = _blinkplan()
_LICHT = {}


def rotgruen(a, t):
    farbe = None
    for tt, f in BLINK:
        if tt <= t:
            farbe = f
    if farbe is None:
        return a
    if "maske" not in _LICHT:                       # Licht fällt von links (Fenster) ein
        y, x = np.mgrid[0:H, 0:W].astype(np.float32)
        _LICHT["maske"] = (0.55 + 0.45 * np.clip(1.0 - x / W, 0, 1))[..., None]
    c = np.array((255, 50, 45) if farbe == "rot" else (50, 255, 95), dtype=np.float32)
    s = 0.42 * _LICHT["maske"]
    return a * (1 - s) + (a * c / 255.0 * 1.35 + c * 0.08) * s


# ---------------------------------------------------------------- Blitze
EV_SCHILD = {e["text"]: e["t"] for e in TL["events"] if e["kind"] == "schild"}


def blitz(t):
    """Weißer Blitz beim Müllmann, roter Puls bei „FALLE!“ – (Farbe, Deckkraft)."""
    u = t - EV_SCHILD.get("MÜLLMANN?!", -9)
    if 0 <= u < 0.35:
        return (255, 255, 255), 0.6 * (1 - u / 0.35)
    u = t - EV_SCHILD.get("FALLE!", -9)
    if 0 <= u < 0.4:
        return (255, 40, 40), 0.3 * (1 - u / 0.4)
    return None, 0.0


def refrain_zoom(t):
    """Ranzoom beim Wort „high“: 1,0 -> 1,08 schnell, dann auf 1,04 zurück, nach dem Wort aus."""
    for e in REFRAINS:
        u = t - e["high"]
        if -0.02 <= u < 1.0:
            if u < 0.1:
                return 1.0 + 0.08 * ease(u / 0.1)
            return 1.08 - 0.04 * ease((u - 0.1) / 0.4) - 0.04 * ease((u - 0.6) / 0.4)
    return 1.0


def funkeln(img, t):
    """Kleine Sterne kreisen um das HIGH."""
    for e in REFRAINS:
        u = t - e["high"]
        if 0 <= u < 1.0:
            d = ImageDraw.Draw(img)
            al = int(255 * min(1.0, u / 0.12, (1.0 - u) / 0.25))
            for k in range(7):
                a = 2 * math.pi * k / 7 + u * 3.2
                rx, ry = 330 + 25 * math.sin(u * 7 + k), 150 + 18 * math.cos(u * 6 + k)
                x, y = W / 2 + rx * math.cos(a), CAP_Y + ry * math.sin(a)
                s = 16 + 9 * math.sin(u * 12 + k * 1.7)
                col = (255, 236, 120, al) if k % 2 else (190, 255, 200, al)
                d.polygon([(x, y - s * 1.8), (x + s * 0.45, y - s * 0.45), (x + s * 1.8, y), (x + s * 0.45, y + s * 0.45),
                           (x, y + s * 1.8), (x - s * 0.45, y + s * 0.45), (x - s * 1.8, y), (x - s * 0.45, y - s * 0.45)],
                          fill=col)


def compose(frame, t):
    shot = set_at(t)
    fx = shot.get("fx") or []
    a = np.asarray(frame.resize((W, H), Image.LANCZOS) if frame.size != (W, H) else frame, dtype=np.float32)
    a = grade(a, shot)
    if "rotgruen" in fx:
        a = rotgruen(a, t)
    if shot["set"] == "strasse":
        a = bloom(a, 140, 1.0, blau_weg=True)
    elif shot["set"] == "zimmer":
        a = bloom(a, 185, 0.7)
    img = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).convert("RGBA")
    if shot["set"] == "strasse":
        schnee(img, t)
    if "spion" in fx:
        a = spion(np.asarray(img.convert("RGB"), dtype=np.float32))
        img = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).convert("RGBA")
    z = refrain_zoom(t)
    if z > 1.0005:
        zw, zh = int(W * z), int(H * z)
        img = img.resize((zw, zh), Image.BILINEAR).crop(((zw - W) // 2, (zh - H) // 2, (zw - W) // 2 + W,
                                                          (zh - H) // 2 + H))
    col, al = blitz(t)
    if al > 0.005:
        img.alpha_composite(Image.new("RGBA", (W, H), col + (int(255 * min(1.0, al)),)))
    for s in SCHILDER:
        if s["t0"] <= t <= s["t1"]:
            u = t - s["t0"]
            sc = 1.0 + 0.3 * max(0.0, 1 - u / 0.1)
            ov = s["img"]
            if s["balken"]:                         # Lebensbalken läuft voll
                ov = ov.copy()
                x0, y0, x1, y1 = s["balken"]
                f = ease(u / 0.35)
                if f > 0.01:
                    ImageDraw.Draw(ov).rounded_rectangle((x0, y0, x0 + (x1 - x0) * f, y1), radius=8, fill=(232, 36, 40))
            if s["art"] == "geraeusch":
                ov = ov.rotate(3 * math.sin(t * 40), resample=Image.BILINEAR)
            if sc > 1.001:
                ov = ov.resize((int(ov.width * sc), int(ov.height * sc)), Image.BILINEAR)
            sx, sy = s["x"], s["y"]
            if s["art"] == "boss" and u < 0.25:      # kurzes Beben beim Erscheinen
                sx += int(9 * math.sin(u * 90))
            img.alpha_composite(ov, (max(0, min(W - ov.width, sx - (ov.width - s["img"].width) // 2)),
                                     max(0, sy - (ov.height - s["img"].height) // 2)))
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
            img.alpha_composite(ov, (max(0, x), CAP_Y_SHOT.get(shot["id"], CAP_Y) - ov.height // 2))
            break
    funkeln(img, t)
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
                compose(Image.open(p).convert("RGB"), (f - 1) / FPS).save(os.path.join(BUILD, f"check_{tt:06.2f}.png"))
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
            enc.stdin.write(compose(last, (f - 1) / FPS).tobytes())
            if f % 300 == 0:
                print(f"{f}/{nf}", flush=True)
        enc.stdin.close()
        enc.wait()
    varianten = [("so_high_folge2_tiktok.mp4", "mix.wav"), ("so_high_folge2_ohne_musik.mp4", "mix_ohne_musik.wav")]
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
