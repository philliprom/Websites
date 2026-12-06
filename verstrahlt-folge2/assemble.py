"""Schnitt SO HIGH · Folge 1: Farbstimmung je Set, Sonnenglanz mit Strahlen, Wort-für-Wort-Untertitel in der Bildmitte
(Schlüsselwörter gelb, kleine Wörter kleiner), Schilder und Geräuschwörter, Refrain-Effekt (Ranzoom, wackelndes HIGH,
Funkeln), Sprechblasen (Kassierer, Mama am Telefon), „TAG 4“ am Ende (das Video läuft in den Anfang).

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
TOTAL = TL["total"]
GELB = (255, 210, 31)
WEISS = (255, 255, 255)
ROT = (255, 59, 48)
DUNKEL = (20, 16, 26)
CAP_Y = 1000                 # Mitte der Wort-Untertitel
WORT_MAX = 840               # größte Wortbreite: frei von den TikTok-Knöpfen rechts (ab x ≈ 960)
ZEIGER_Y = {"SOCKEN": 420}   # Zeiger-Schilder, die nicht auf y 610 sitzen sollen (Socken liegen bei y 520–800)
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


def icon_handy(d, x, y, s, col):
    d.rounded_rectangle((x + s * 0.22, y, x + s * 0.78, y + s), radius=s // 8, outline=col, width=max(4, s // 10))
    d.ellipse((x + s * 0.44, y + s * 0.8, x + s * 0.56, y + s * 0.92), fill=col)


def kalender_bild(text):
    s = 190
    img = Image.new("RGBA", (s + 30, s + 30), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.rounded_rectangle((15, 15, 15 + s, 15 + s), radius=22, fill=(252, 250, 246), outline=DUNKEL, width=7)
    d.rounded_rectangle((15, 15, 15 + s, 70), radius=22, fill=(220, 60, 60), outline=DUNKEL, width=7)
    d.rectangle((22, 50, 8 + s, 70), fill=(220, 60, 60))
    f = font(92)
    tw = d.textlength(text, font=f)
    d.text((15 + (s - tw) / 2, 72), text, font=f, fill=(40, 40, 40))
    d.ellipse((30, 82, s, 188), outline=(40, 110, 230), width=8)
    return mit_schatten(img)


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


SCHILDER = []
_seite = 1
for k, e in enumerate([e for e in TL["events"] if e["kind"] == "schild"]):
    art, text = e["art"], e["text"]
    if art == "uhr":
        img = pille(text, 70, (255, 255, 255), DUNKEL, icon=icon_uhr)
    elif art == "handy":
        img = pille(text, 78, (255, 255, 255), DUNKEL, icon=icon_handy)
    elif art == "kalender":
        img = kalender_bild(text)
    elif art == "geraeusch":
        img = geraeusch_bild(text)
    elif art == "zeiger":
        img = zeiger_bild(text)
    elif art == "rot":
        img = text_bild(text, 124, ROT, stroke=11)
    elif art == "gross":
        img = text_bild(text, 250, GELB, stroke=18)
    else:
        img = text_bild(text, 96, WEISS)
    _seite = -_seite
    winkel = {"gross": 0.0, "zeiger": 0.0}.get(art, (-7.0 if _seite > 0 else 6.0))
    if winkel:
        img = img.rotate(winkel, resample=Image.BICUBIC, expand=True)
    dx = {"gross": 0, "zeiger": 0, "kalender": 250 * _seite, "uhr": 0}.get(art, 170 * _seite)
    y = {"gross": 560, "zeiger": 610, "kalender": 520, "uhr": 640}.get(art, 600)
    y = ZEIGER_Y.get(text, y) if art == "zeiger" else y
    SCHILDER.append(dict(t0=e["t"], t1=e["t"] + (99.0 if art == "gross" else 1.15), img=img, x=(W - img.width) // 2 + dx,
                         y=y - img.height // 2, art=art, folge="sonne" if text == "FEUERBALL" else None))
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
    if telefon:
        icon_handy(d, 20 + bw - 70, 2, 64, DUNKEL)
    return mit_schatten(img)


for l in TL["lines"]:
    if l.get("sprechblase"):
        img = blase(l["sub"], telefon=l["who"] == "mama", gelb_w={norm(g) for g in l["gelb"]})
        BLASEN.append(dict(t0=l["start"] - 0.05, t1=l["end"] + 0.45, img=img,
                           x=(W - img.width) // 2 + (60 if l["who"] == "mama" else -40), y=430))

REFRAINS = [e for e in TL["events"] if e["kind"] == "refrain"]


# ---------------------------------------------------------------- Sonne: Glanz und Strahlen (Sprites)
def _glanz_sprite(n=512):
    y, x = np.mgrid[-1:1:complex(0, n), -1:1:complex(0, n)]
    r = np.sqrt(x * x + y * y)
    a = np.clip(1 - r, 0, 1) ** 2.2
    return a.astype(np.float32)


def _strahlen_sprite(n=1024, k=12):
    y, x = np.mgrid[-1:1:complex(0, n), -1:1:complex(0, n)]
    r = np.sqrt(x * x + y * y) + 1e-6
    ang = np.arctan2(y, x)
    s = (np.cos(ang * k) * 0.5 + 0.5) ** 6
    a = s * np.clip(1 - r, 0, 1) ** 1.3 * np.clip(r * 3, 0, 1)
    return a.astype(np.float32)


GLANZ = _glanz_sprite()
STRAHL = Image.fromarray((_strahlen_sprite() * 255).astype(np.uint8), "L")
PUNKTE = {}


def sonne(arr, t, f_nr):
    p = PUNKTE.get(f_nr, {}).get("sonne")
    if not p:
        return arr
    x, y, r, frei = p
    cx, cy = x * W, y * H
    R = r * W                                      # Scheibenradius in Pixeln
    out = arr.astype(np.float32) / 255.0
    k = 1.0 if frei else 0.45
    # weicher Glanz (3 × Scheibe)
    gr = int(min(1600, max(40, R * 3.4)))
    g = np.asarray(Image.fromarray((GLANZ * 255).astype(np.uint8), "L").resize((2 * gr, 2 * gr), Image.BILINEAR),
                   dtype=np.float32) / 255.0
    # Strahlen, drehen langsam
    sr = int(min(2000, max(60, R * 5.5)))
    st = STRAHL.rotate(t * 9.0, resample=Image.BILINEAR).resize((2 * sr, 2 * sr), Image.BILINEAR)
    s = np.asarray(st, dtype=np.float32) / 255.0
    for spr, rad, col, amt in ((g, gr, (1.0, 0.93, 0.55), 0.85 * k), (s, sr, (1.0, 0.88, 0.35), 0.55 * k)):
        x0, y0 = int(cx - rad), int(cy - rad)
        x1, y1 = x0 + spr.shape[1], y0 + spr.shape[0]
        ax0, ay0, ax1, ay1 = max(0, x0), max(0, y0), min(W, x1), min(H, y1)
        if ax0 >= ax1 or ay0 >= ay1:
            continue
        a = spr[ay0 - y0:ay1 - y0, ax0 - x0:ax1 - x0, None] * amt
        sub = out[ay0:ay1, ax0:ax1]
        c = np.array(col, dtype=np.float32)
        out[ay0:ay1, ax0:ax1] = 1 - (1 - sub) * (1 - a * c)          # Screen
    return np.clip(out * 255, 0, 255).astype(np.uint8)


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


def grade(arr, t, shot):
    a = arr.astype(np.float32)
    st = shot["set"]
    if st == "zimmer":
        a = a * np.array([0.95, 0.93, 1.07], dtype=np.float32) + np.array([2, 0, 9], dtype=np.float32)
        a = a * vignette(0.55)
    elif st == "strasse":
        grau = a.mean(axis=2, keepdims=True)
        a = grau + (a - grau) * 1.12
        a = a * np.array([1.05, 1.02, 0.95], dtype=np.float32) + 6
        a = a * vignette(0.25)
    else:
        a = a * np.array([1.04, 1.0, 0.95], dtype=np.float32)
        a = a * vignette(0.3)
    return np.clip(a, 0, 255).astype(np.uint8)


EV_SCHILD = {(e["id"], e["text"]): e["t"] for e in TL["events"] if e["kind"] == "schild"}
T_KNARZ = EV_SCHILD.get(("p04", "KNARZ"), -9)
T_TSSS = EV_SCHILD.get(("p05", "TSSS!"), -9)


def blitz(t, shot):
    """Lichtblitze: Tür geht auf (Sonnenlicht flutet rein), Augen brennen."""
    al = 0.0
    u = t - (T_KNARZ + 0.25)
    if 0 <= u < 0.7:
        al = max(al, 0.75 * (1 - u / 0.7))
    if shot["id"] == "09_augen":
        u = t - shot["t0"]
        al = max(al, 0.45 * max(0.0, 1 - u / 0.6), 0.18 + 0.08 * math.sin(t * 9.0))
    if shot["id"] == "08_sonne":
        u = t - shot["t0"]
        al = max(al, 0.55 * max(0.0, 1 - u / 0.45))
    return al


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
    f_nr = int(round(t * FPS)) + 1
    arr = np.asarray(frame.resize((W, H), Image.LANCZOS) if frame.size != (W, H) else frame)
    arr = grade(arr, t, shot)
    arr = sonne(arr, t, f_nr)
    z = refrain_zoom(t)
    img = Image.fromarray(arr)
    if z > 1.0005:
        zw, zh = int(W * z), int(H * z)
        img = img.resize((zw, zh), Image.BILINEAR).crop(((zw - W) // 2, (zh - H) // 2, (zw - W) // 2 + W,
                                                          (zh - H) // 2 + H))
    img = img.convert("RGBA")
    al = blitz(t, shot)
    if al > 0.005:
        img.alpha_composite(Image.new("RGBA", (W, H), (255, 246, 205, int(255 * min(1.0, al)))))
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
            p = PUNKTE.get(f_nr, {}).get("sonne") if s.get("folge") == "sonne" else None
            if p:                                   # Zeiger sitzt über der Sonne und zeigt auf sie
                sx = int(p[0] * W - s["img"].width / 2)
                sy = max(300, int(p[1] * H - p[2] * W - s["img"].height - 6))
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
            img.alpha_composite(ov, (max(0, x), CAP_Y - ov.height // 2))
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


def punkte_laden(fdir):
    for s in SHOTS:
        p = os.path.join(fdir, f'punkte_{s["id"]}.json')
        if os.path.exists(p):
            for k, v in json.load(open(p)).items():
                PUNKTE[int(k)] = v


def main():
    fdir = sys.argv[1]
    punkte_laden(fdir)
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
    varianten = [("so_high_folge1_tiktok.mp4", "mix.wav"), ("so_high_folge1_ohne_musik.mp4", "mix_ohne_musik.wav")]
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
