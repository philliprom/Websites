"""Zeichenwerkzeug für den Schnitt der Kurzfolgen: Zeiten, Schrift, Schilder, Sprechblasen, Farbe, Sterne.

Benutzt von assemble.py (gemeinsamer Schnitt) und schnitt.py der Folge (was nur diese Folge braucht).
"""
import json
import math
import os
import re

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

import pfad

BUILD, OUT = pfad.BUILD, pfad.OUT
FONT = os.path.join(pfad.HERE, "assets", "fonts", "Nunito-Black.ttf")
FPS = 30
W, H = 1080, 1920
TL = json.load(open(os.path.join(pfad.EP, "timeline.json"), encoding="utf-8"))
SHOTS = json.load(open(os.path.join(BUILD, "shots.json"), encoding="utf-8"))
LINE = {l["id"]: l for l in TL["lines"]}
TOTAL = TL["total"]
GELB, WEISS, ROT, DUNKEL, GRUEN = (255, 210, 31), (255, 255, 255), (232, 48, 44), (20, 16, 26), (28, 150, 64)
WORT_MAX = 840               # größte Wortbreite: frei von den TikTok-Knöpfen rechts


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


def icon_euro(d, x, y, s, col):
    d.ellipse((x, y, x + s, y + s), outline=col, width=max(4, s // 10))
    d.text((x + s / 2, y + s * 0.49), "€", font=font(int(s * 0.72)), fill=col, anchor="mm")


def icon_thermo(d, x, y, s, col):
    w = s * 0.22
    cx = x + s / 2
    d.rounded_rectangle((cx - w / 2, y, cx + w / 2, y + s * 0.72), radius=w / 2, outline=col, width=max(4, s // 13))
    d.ellipse((cx - s * 0.2, y + s * 0.6, cx + s * 0.2, y + s), fill=col)
    d.line((cx, y + s * 0.42, cx, y + s * 0.75), fill=col, width=max(4, s // 12))


def icon_herz(d, x, y, s, col):
    r = s * 0.27
    for cx in (x + s * 0.27, x + s * 0.73):
        d.ellipse((cx - r, y + s * 0.08, cx + r, y + s * 0.08 + 2 * r), fill=col)
    d.polygon([(x + s * 0.045, y + s * 0.47), (x + s * 0.955, y + s * 0.47), (x + s * 0.5, y + s * 0.97)], fill=col)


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
    elif isinstance(schwanz, tuple):                        # (Ansatz, Spitze) in Pixeln ab dem linken Rand der Blase, zeigt genau auf den Kopf
        aussen = [(20 + schwanz[0] - 42 * k, y0 + bh - 20), (20 + schwanz[0] + 42 * k, y0 + bh - 20), (20 + schwanz[1], y0 + bh - 20 + s_h)]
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


# ---------------------------------------------------------------- Farbe
_VIG = {}


def vignette(stark):
    stark = round(stark, 2)
    if stark not in _VIG:
        y, x = np.mgrid[0:H, 0:W]
        r = np.sqrt(((x - W / 2) / (W / 2)) ** 2 + ((y - H / 2) / (H / 2)) ** 2)
        _VIG[stark] = (1 - stark * np.clip(r - 0.45, 0, 1) ** 1.4)[..., None].astype(np.float32)
    return _VIG[stark]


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


# ---------------------------------------------------------------- Sterne, Köpfe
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


def frame_path(fdir, f):
    p = os.path.join(fdir, f"f_{f:05d}.jpg")
    return p if os.path.exists(p) else os.path.join(fdir, f"f_{f:05d}.png")
