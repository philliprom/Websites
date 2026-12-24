"""Bildmischer für ALTE AKTEN · Fall 04 (1080×1920, 30 Bilder/s, bildschirmfüllend).

  vx/bin/python video.py <von> <bis>      -> build/frames/f_%05d.jpg
  vx/bin/python video.py bild <sek>…      -> build/probe_<sek>.jpg

Jede Einstellung ist ein Standbild mit Tiefenkarte (3D-Modell: echte Tiefe, KI-Bild: geschätzte Tiefe) oder eine
Bildfolge aus dem 3D-Modell. Die Kamera bewegt sich wirklich durch die Tiefe (nahe Dinge wandern schneller als ferne).
Gerechnet wird in Helligkeit, am Ende färbt eine Kurve alles rot (schwarz – dunkelrot – rot – creme).
"""
import math
import os
import sys

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import plan as P  # noqa: E402
import grafik as G  # noqa: E402

cv2.setNumThreads(1)
FPS = 30
BW, BH = 1080, 1920
UB, UH = 540, 960                       # Raster der Bewegungskarte (danach vergrößert)

clip01, ease_out, ease_io = G.clip01, G.ease_out, G.ease_io


# ---------------------------------------------------------------- Bildquellen
_Q, _ROT = {}, {}


def _tonwert(L, mitte=None):
    """Belichtung angleichen: Schwarz- und Weißpunkt, dann die Mitte auf einen festen Wert."""
    a, b = np.percentile(L, 0.6), np.percentile(L, 99.6)
    L = np.clip((L - a) / max(b - a, 1e-3), 0, 1.15)
    if mitte:
        m = float(np.clip(np.mean(np.sqrt(np.clip(L, 0, 1))) ** 2, .01, .9))
        L = np.clip(L, 0, None) ** float(np.clip(math.log(mitte) / math.log(m), .55, 1.6))
    return L.astype(np.float32)


def _platzhalter(name, e):
    """PROBE=<ordner>: solange ein Bild noch gerechnet wird, das kleine Testbild (oder irgendein fertiges) nehmen."""
    o = os.environ.get("PROBE")
    d = e["datei"] % 0 if e.get("folge") else e["datei"]
    if not o or e.get("radar") or os.path.exists(os.path.join(HERE, d)):
        return e
    k = os.path.join(o, {"sitze": "schnitt_sitze", "tanks": "schnitt_tanks", "start": "rollen"}.get(name, name) + ".png")
    return dict(e, datei=k, tiefe=None, folge=False) if os.path.exists(k) else P.BILDER["akte"]


def quelle(name):
    """Bild (Helligkeit 0…1, 1080×1920) und Tiefe: ("naehe", 0…1) bei KI-Bildern, ("meter", Z, Brennweite) im Modell."""
    if name in _Q:
        return _Q[name]
    if len(_Q) > 14:
        _Q.pop(next(iter(_Q)))
    e = P.BILDER[name]
    e = _platzhalter(name, e)
    im = cv2.imread(os.path.join(HERE, e["datei"]), cv2.IMREAD_COLOR)
    assert im is not None, e["datei"]
    if e.get("rotmaske"):                                           # Rotes im Bild merken: bleibt später als Einziges rot
        q = im.astype(np.float32)
        m = np.clip((q[..., 2] - np.maximum(q[..., 0], q[..., 1]) - 30) / 60, 0, 1)
        _ROT[name] = cv2.resize(np.dstack([cv2.GaussianBlur(m, (0, 0), .8), q[..., 2] / 255.0]), (BW, BH), interpolation=cv2.INTER_CUBIC)
    g = (im.astype(np.float32) @ np.array([.16, .52, .32], np.float32)) / 255.0
    h, w = g.shape
    zb = min(w, h * BW / BH)
    zh = zb * BH / BW
    x0, y0 = (w - zb) / 2, (h - zh) / 2
    g = g[int(round(y0)):int(round(y0 + zh)), int(round(x0)):int(round(x0 + zb))]
    skala = e.get("skala", 1.0)
    ziel = (int(BW * skala), int(BH * skala))
    if g.shape[1] != ziel[0]:
        g = cv2.resize(g, ziel, interpolation=cv2.INTER_LANCZOS4 if g.shape[1] < ziel[0] else cv2.INTER_AREA)
        g = g + .45 * (g - cv2.GaussianBlur(g, (0, 0), 1.6))
    g = _tonwert(g, e.get("mitte", .17))
    if e.get("tiefe"):
        p = os.path.join(HERE, e["tiefe"])
        if p.endswith(".npz"):
            Z = np.load(p)["z"].astype(np.float32)
            Z = cv2.resize(np.minimum(Z, 400.0), (UB, UH), interpolation=cv2.INTER_AREA)
            Z = cv2.erode(Z, np.ones((5, 5), np.uint8))                 # Kanten gehören zum Vordergrund, dann franst nichts aus
            Z = 1 / cv2.GaussianBlur(1 / np.maximum(Z, .25), (0, 0), 1.1)
            t = ("meter", Z, e["linse"] / 36.0 * BH)
        else:
            D = cv2.imread(p, cv2.IMREAD_GRAYSCALE).astype(np.float32) / 255.0
            D = D[int(D.shape[0] * y0 / h):, :] if y0 > 1 else D
            D = cv2.resize(D, (UB, UH), interpolation=cv2.INTER_AREA)
            t = ("naehe", cv2.GaussianBlur(D, (0, 0), 2.0), 0)
    else:
        t = ("flach", None, 0)
    _Q[name] = (g, t, skala)
    return _Q[name]


_gx, _gy = np.meshgrid((np.arange(UB, dtype=np.float32) + .5) * BW / UB, (np.arange(UH, dtype=np.float32) + .5) * BH / UH)


def _probe(K, X, Y):
    return cv2.remap(K, X * (K.shape[1] / BW) - .5, Y * (K.shape[0] / BH) - .5, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)


def aufnahme(name, f, rot=False, statt=None):
    """Bild (rot=True: die Rotmaske) aus Sicht der Kamera f: z Zoom, x/y Bildmitte (0…1), px/py seitliche Bewegung, pz Fahrt nach vorn, dreh Grad."""
    g, (art, K, brenn), skala = quelle(name)
    gx, gy = _gx, _gy
    if f.get("dreh"):
        a = math.radians(f["dreh"])
        c, s = math.cos(a), math.sin(a)
        dx, dy = gx - BW / 2, gy - BH / 2
        gx, gy = BW / 2 + c * dx - s * dy, BH / 2 + s * dx + c * dy
    cx = min(max(f["x"], .5 / f["z"]), 1 - .5 / f["z"]) * BW
    cy = min(max(f["y"], .5 / f["z"]), 1 - .5 / f["z"]) * BH
    X0 = cx + (gx - BW / 2) / f["z"]
    Y0 = cy + (gy - BH / 2) / f["z"]
    X, Y = X0, Y0
    px, py, pz = f.get("px", 0.0), f.get("py", 0.0), f.get("pz", 0.0)
    if art == "meter" and (px or py or pz):
        for _ in range(7):
            Z = np.maximum(_probe(K, X, Y), .25)
            q = pz / Z                                               # ganz Nahes bewegt sich höchstens so weit, dass nichts aufreißt
            q = q / (1 + np.abs(q) / .42)
            sx, sy = brenn * px / Z, brenn * py / Z
            X = X0 - (X0 - BW / 2) * q + sx / (1 + np.abs(sx) / 95.0)
            Y = Y0 - (Y0 - BH / 2) * q + sy / (1 + np.abs(sy) / 95.0)
    elif art == "naehe" and (px or py or pz):
        for _ in range(4):
            d = _probe(K, X, Y) - .45
            X = X0 - px * d - (X0 - cx) * pz * d
            Y = Y0 - py * d - (Y0 - cy) * pz * d
    if rot:
        g, skala = _ROT[name], 1.0
    if statt is not None:
        g = statt
    mx = cv2.resize(X, (BW, BH), interpolation=cv2.INTER_LINEAR) * skala - .5
    my = cv2.resize(Y, (BW, BH), interpolation=cv2.INTER_LINEAR) * skala - .5
    return cv2.remap(g, mx, my, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT_101)


# ---------------------------------------------------------------- Farbe
_stufen = [(0.0, (7, 1, 2)), (.05, (20, 2, 4)), (.16, (70, 5, 9)), (.34, (146, 13, 17)), (.52, (206, 28, 28)), (.70, (240, 84, 62)),
           (.86, (253, 172, 134)), (1.0, (255, 238, 220)), (1.2, (255, 250, 242))]
_LUT = np.stack([np.interp(np.arange(1229) / 1024.0, [a for a, _ in _stufen], [c[k] for _, c in _stufen]) for k in range(3)], 1).astype(np.float32)


def faerben(L):
    return _LUT[np.clip(L * 1024.0, 0, 1228).astype(np.int32)]


def _vignette():
    y, x = np.ogrid[:BH, :BW]
    r = np.hypot((x - BW / 2) / (BW * .62), (y - BH * .46) / (BH * .60))
    v = 1 - .62 * np.clip(r - .42, 0, None) ** 1.5
    oben = np.clip(1 - (.30 - np.arange(BH) / BH) / .30, .62, 1)[:, None]
    return (np.clip(v, .16, 1) * oben).astype(np.float32)


VIG = _vignette()
_KORN = {}


def korn(i):
    k = i % 7
    if k not in _KORN:
        r = np.random.default_rng(300 + k).normal(0, 1, (BH // 2, BW // 2)).astype(np.float32)
        _KORN[k] = cv2.resize(r, (BW, BH), interpolation=cv2.INTER_LINEAR)
    return _KORN[k]


# ---------------------------------------------------------------- Wetter, Staub, Licht (alles in Helligkeit)
def _rauschfeld(seed, zelle):
    """Wolkiges Rauschen, links und rechts nahtlos: so entsteht beim Ziehen keine Kante."""
    r = np.random.default_rng(seed)
    out = np.zeros((480, 270), np.float32)
    amp = 1.0
    for k in range(4):
        n = max(2, int(480 / zelle * 2 ** k)), max(2, int(270 / zelle * 2 ** k))
        q = np.tile(r.random(n).astype(np.float32), (1, 3))
        out += amp * cv2.resize(q, (810, 480), interpolation=cv2.INTER_CUBIC)[:, 270:540]
        amp *= .5
    return (out - out.min()) / np.ptp(out)


_FELD = {}


def _ziehen(f, x):
    """Feld waagerecht verschieben, auch um Bruchteile eines Punktes."""
    k = math.floor(x)
    return np.roll(f, k, 1) * (1 - (x - k)) + np.roll(f, k + 1, 1) * (x - k)


def dunst(L, t, staerke, tempo=14):
    """Zwei gegeneinander ziehende Nebelschleier."""
    if "d" not in _FELD:
        _FELD["d"] = [_rauschfeld(5, 130), _rauschfeld(6, 90)]
    a, b = _FELD["d"]
    s = (_ziehen(a, t * tempo) * _ziehen(b, -t * tempo * .7)).astype(np.float32)
    s = cv2.resize(s, (BW, BH), interpolation=cv2.INTER_LINEAR)
    return L + staerke * s * (1 - .6 * np.clip(L, 0, 1))


def _tupfer(teile, weich):
    """[(x, y, r, hell)] weich gezeichnet, Rechnung in halber Auflösung."""
    k = np.zeros((BH // 2, BW // 2), np.float32)
    for x, y, r, h in teile:
        if -40 < x < BW + 40 and -40 < y < BH + 40:
            cv2.circle(k, (int(x * 4), int(y * 4)), max(1, int(r * 4)), float(h), -1, cv2.LINE_AA, 3)
    return cv2.resize(cv2.GaussianBlur(k, (0, 0), weich), (BW, BH), interpolation=cv2.INTER_LINEAR)


def staub(L, t, n=70, staerke=.5, seed=3, tempo=1.0):
    r = np.random.default_rng(seed)
    x, y = r.uniform(-60, BW + 60, n), r.uniform(-60, BH + 60, n)
    vx, vy = r.normal(14, 26, n) * tempo, r.normal(-12, 22, n) * tempo
    g = r.uniform(1.2, 5.5, n)
    ph, w = r.uniform(0, 6.28, n), r.uniform(.6, 2.2, n)
    q = [((x[i] + vx[i] * t + 18 * math.sin(ph[i] + t * w[i])) % (BW + 120) - 60, (y[i] + vy[i] * t) % (BH + 120) - 60, g[i],
          (.35 + .65 * (.5 + .5 * math.sin(ph[i] + t * w[i] * 2))) * min(1, 3.2 / g[i])) for i in range(n)]
    licht = cv2.GaussianBlur(cv2.resize(L, (135, 240), interpolation=cv2.INTER_AREA), (0, 0), 9)
    licht = cv2.resize(licht, (BW, BH), interpolation=cv2.INTER_LINEAR)
    return L + staerke * _tupfer(q, 1.6) * (.25 + 1.4 * np.clip(licht, 0, 1))


def schnee(L, t, n=330, staerke=.95, seed=8):
    r = np.random.default_rng(seed)
    tiefe = r.random(n) ** 1.7
    x, y = r.uniform(-80, BW + 80, n), r.uniform(-60, BH + 60, n)
    v = 150 + 520 * tiefe
    ph = r.uniform(0, 6.28, n)
    q = [((x[i] + (30 + 60 * tiefe[i]) * t + (8 + 26 * tiefe[i]) * math.sin(ph[i] + 1.7 * t)) % (BW + 160) - 80, (y[i] + v[i] * t) % (BH + 120) - 60,
          1.3 + 7.5 * tiefe[i] ** 2, .45 + .5 * tiefe[i]) for i in range(n)]
    return L + staerke * _tupfer(q, 1.0)


def funken(L, t, ort, n=46, seed=4, staerke=1.0, weite=620):
    """Funken und Betonstaub, die von ort (0…1) wegspritzen; jede hat ihren eigenen Takt."""
    r = np.random.default_rng(seed)
    k = np.zeros((BH // 2, BW // 2), np.float32)
    ox, oy = ort[0] * BW, ort[1] * BH
    for _ in range(n):
        T, ph = r.uniform(.28, .62), r.random()
        u = (t / T + ph) % 1.0
        runde = int(t / T + ph)
        q = np.random.default_rng(runde * 97 + int(ph * 1e6))
        a, v = q.uniform(-2.9, -.2), q.uniform(.35, 1.0) * weite
        p = [(ox + math.cos(a) * v * s, oy + math.sin(a) * v * s + 900 * s * s) for s in (max(0, u - .10), u)]
        cv2.line(k, tuple(int(c * 4) for c in p[0]), tuple(int(c * 4) for c in p[1]), float(1.2 * (1 - u)), 2, cv2.LINE_AA, 3)
    k = k + 1.4 * cv2.GaussianBlur(k, (0, 0), 5)
    return L + staerke * cv2.resize(k, (BW, BH), interpolation=cv2.INTER_LINEAR)


def regen(L, t, n=420, staerke=.8, seed=12):
    """Schräger Starkregen mit Aufschlägen am unteren Rand."""
    r = np.random.default_rng(seed)
    k = np.zeros((BH // 2, BW // 2), np.float32)
    x, y, tiefe = r.uniform(-120, BW + 200, n), r.uniform(0, BH + 200, n), r.random(n)
    v_ = 2300 + 1700 * tiefe
    for i in range(n):
        yy = (y[i] + v_[i] * t) % (BH + 260) - 130
        xx_ = x[i] - .13 * yy
        l_ = 46 + 70 * tiefe[i]
        cv2.line(k, (int(xx_ * 4), int(yy * 4)), (int((xx_ - .13 * l_) * 4), int((yy + l_) * 4)), float(.16 + .34 * tiefe[i] ** 2), 1, cv2.LINE_AA, 3)
    return L + staerke * cv2.resize(cv2.GaussianBlur(k, (0, 0), .7), (BW, BH), interpolation=cv2.INTER_LINEAR)


def strahlen(L, t, staerke=.3, quelle=(.64, -.30)):
    """Lichtstrahlen unter Wasser, die langsam wandern: Fächer aus einem Punkt über der Oberfläche."""
    y, x = np.mgrid[0:240, 0:135].astype(np.float32)
    x, y = (x + .5) / 135, (y + .5) / 240
    a = np.arctan2((x - quelle[0]) * BW / BH, y - quelle[1])
    s = (.5 + .5 * np.sin(a * 47 + .9 * t)) * (.5 + .5 * np.sin(a * 83 - 1.4 * t + 1)) + .6 * (.5 + .5 * np.sin(a * 29 - .6 * t + 2)) ** 3 + .35 * (.5 + .5 * np.sin(a * 151 + 2.1 * t)) ** 2
    s = np.clip(s - .25, 0, 2) * np.exp(-np.maximum(y, 0) / .42) * np.exp(-(a / .52) ** 2)
    return L + staerke * cv2.resize(s, (BW, BH), interpolation=cv2.INTER_CUBIC) * (1 - .55 * np.clip(L, 0, 1))


def blasen(L, t, n=90, staerke=.8, seed=21):
    """Aufsteigende Luftblasen und schwebende Teilchen unter Wasser."""
    r = np.random.default_rng(seed)
    x, y, g = r.uniform(0, BW, n), r.uniform(0, BH, n), r.random(n) ** 3
    ph = r.uniform(0, 6.28, n)
    k = np.zeros((BH // 2, BW // 2), np.float32)
    for i in range(n):
        yy = (y[i] - (60 + 260 * g[i]) * t) % (BH + 80) - 40
        xx_ = x[i] + (6 + 14 * g[i]) * math.sin(ph[i] + 3.1 * t)
        rad = 1.5 + 11 * g[i]
        cv2.circle(k, (int(xx_ * 4), int(yy * 4)), max(4, int(rad * 4)), float(.35 + .3 * g[i]), 1 if rad > 4 else -1, cv2.LINE_AA, 3)
        if rad > 5:
            cv2.circle(k, (int((xx_ - rad * .35) * 4), int((yy - rad * .35) * 4)), max(3, int(rad * .22 * 4)), .8, -1, cv2.LINE_AA, 3)
    return L + staerke * cv2.resize(cv2.GaussianBlur(k, (0, 0), .8), (BW, BH), interpolation=cv2.INTER_LINEAR)


# ---------------------------------------------------------------- Radarschirm (ganz gerechnet)
def _radar_fest():
    """Ringe, Achsen, Gradstriche und die angolanische Küste (Natural Earth) um Luanda, 1 Pixel = 0,72 km."""
    ss = 2
    k = np.zeros((BH * ss, BW * ss), np.float32)
    c = (int(RADAR_M[0] * ss), int(RADAR_M[1] * ss))
    for q in range(1, 5):
        cv2.circle(k, c, int(RADAR_R * ss * q / 4), .46 if q < 4 else .80, (2 if q < 4 else 5) * ss // 2, cv2.LINE_AA)
    for w in range(0, 360, 5):
        a = math.radians(w)
        l_ = 26 if w % 30 == 0 else 13
        p, q = RADAR_R * ss, (RADAR_R - l_) * ss
        cv2.line(k, (int(c[0] + p * math.cos(a)), int(c[1] + p * math.sin(a))), (int(c[0] + q * math.cos(a)), int(c[1] + q * math.sin(a))), .70, ss, cv2.LINE_AA)
    for w in (0, 45, 90, 135):
        a = math.radians(w)
        p = RADAR_R * ss
        cv2.line(k, (int(c[0] - p * math.cos(a)), int(c[1] - p * math.sin(a))), (int(c[0] + p * math.cos(a)), int(c[1] + p * math.sin(a))), .32, ss, cv2.LINE_AA)
    import json
    d = json.load(open(os.path.join(HERE, "raum", "afrika.json"), encoding="utf8"))["land"]
    fl = np.zeros_like(k)
    for a3 in ("AGO", "COD", "COG", "GAB", "NAM"):
        for r in d[a3]["ringe"]:
            p = np.array(r)
            x = (p[:, 0] - 13.231) * 111.32 * math.cos(math.radians(8.86)) / .72
            y = -(p[:, 1] + 8.858) * 110.57 / .72
            q = np.c_[(x + RADAR_M[0]) * ss, (y + RADAR_M[1]) * ss].astype(np.int32)
            cv2.fillPoly(fl, [q], .20, cv2.LINE_AA)
            cv2.polylines(k, [q], True, .66, 2 * ss, cv2.LINE_AA)
    k = np.maximum(k, fl)
    k = cv2.resize(k, (BW, BH), interpolation=cv2.INTER_AREA)
    y, x = np.ogrid[:BH, :BW]
    d_ = np.hypot(x - RADAR_M[0], y - RADAR_M[1])
    innen = np.clip(RADAR_R + 3 - d_, 0, 1)
    grund = .125 + .085 * np.exp(-(d_ / (RADAR_R * .8)) ** 2)
    n = _rauschfeld(31, 40)
    n = cv2.resize(n, (BW, BH), interpolation=cv2.INTER_LINEAR)
    w = np.arctan2(y - RADAR_M[1], x - RADAR_M[0]).astype(np.float32)
    return (k * innen).astype(np.float32), (grund * innen + .030).astype(np.float32), (n * innen).astype(np.float32), w, d_.astype(np.float32), innen.astype(np.float32)


RADAR_M, RADAR_R = (540.0, 780.0), 452.0
RADAR_ZEILEN = (("TRANSPONDER", "AUS"), ("LICHTER", "AUS"), ("FUNK", "KEINE ANTWORT"), ("SIGNAL", "WEG"))
_RD = {}


def _radar_zeilen():
    """Messdaten unter dem Schirm: je Zeile ein Bild (0…1)."""
    from PIL import ImageDraw
    aus = []
    for j, (a, b) in enumerate(RADAR_ZEILEN):
        im = Image.new("L", (BW, BH), 0)
        d, y = ImageDraw.Draw(im), 1312 + 62 * j
        d.text((112, y), a, fill=150, font=G.F("mono", 32))
        d.text((560, y), b, fill=250 if j == 3 else 205, font=G.F("mono", 32))
        for x in range(112 + int(G.F("mono", 32).getlength(a)) + 18, 540, 14):
            d.rectangle((x, y + 26, x + 3, y + 29), fill=80)
        aus.append(np.asarray(im).astype(np.float32) / 255)
    return aus


def radar(t, u, ziel=None):
    """Umlaufender Strahl mit Nachleuchten; ziel = Anteil der Einstellung, nach dem der Punkt erlischt (None: leerer Schirm)."""
    if "f" not in _RD:
        _RD["f"], _RD["z"] = _radar_fest(), _radar_zeilen()
    k, grund, n, w, d, innen = _RD["f"]
    a = (t * 2.9) % (2 * math.pi)
    hinter = np.mod(a - w, 2 * math.pi)                                          # Winkel hinter dem Strahl
    schweif = np.exp(-hinter / .55) * innen
    L = grund + k * (.62 + .9 * schweif) + schweif * (.28 + .30 * n) + (hinter < .022) * innen * .80
    L = L + innen * .10 * (n > .74) * np.exp(-hinter / 1.6)                        # Störflecken
    if ziel is not None:
        q = min(1.0, u / ziel)
        x, y = RADAR_M[0] - 250 * q ** .9 * .74, RADAR_M[1] + 250 * q ** .9 * .67   # nach Südwesten, hinaus auf den Atlantik
        for j in range(9):                                                         # Spur der letzten Umläufe
            v_ = max(0.0, q - j * .10)
            xx_, yy_ = RADAR_M[0] - 250 * v_ ** .9 * .74, RADAR_M[1] + 250 * v_ ** .9 * .67
            an = (.75 ** j) * (1 if u < ziel else math.exp(-(u - ziel) / .05))
            if q - j * .10 >= 0 and an > .02:
                L = L + an * .9 * np.exp(-(((_xx * BW - xx_) ** 2 + (_yy * BH - yy_) ** 2) / (2 * (9 if j == 0 else 5) ** 2)))
        if u < ziel:
            r = 34 + 6 * math.sin(t * 18)
            L = L + .8 * np.exp(-((np.hypot(_xx * BW - x, _yy * BH - y) - r) / 2.6) ** 2)
        else:                                                                    # letzter Ort bleibt als verblassendes Kreuz
            b = math.exp(-(u - ziel) / .5)
            m = (np.minimum(np.abs((_xx * BW - x) - (_yy * BH - y)), np.abs((_xx * BW - x) + (_yy * BH - y))) < 5) & (np.hypot(_xx * BW - x, _yy * BH - y) < 40)
            L = L + m * .8 * b
    y0 = int(RADAR_M[1] + RADAR_R + 6)                                              # Spiegelung auf dem Pult
    n_ = min(BH - y0, y0)
    sp = cv2.GaussianBlur(L[y0 - n_:y0][::-1].astype(np.float32), (0, 0), 7)
    L[y0:y0 + n_] += .42 * sp * np.exp(-np.arange(n_, dtype=np.float32)[:, None] / 190)
    for j, z in enumerate(_RD["z"]):                                                # Zeilen erscheinen nacheinander, die letzte blinkt
        if u > .06 + .11 * j and (j < 3 or int(t * 7) % 3):
            L = L + z * .85
    return L.astype(np.float32)


# ---------------------------------------------------------------- drehendes Triebwerk
_FAN = {}


def drehen(name, s, t, von, bis, hell=7.0):
    """Schaufelrad im Einlauf drehen: Polarbild verschieben, mit der Drehzahl verwischen. von/bis = Drehzahl (rad/s)."""
    g, _, skala = quelle(name)
    q = P.punkte(name)
    if name not in _FAN:
        cx, cy = q["mitte"][0] * skala, q["mitte"][1] * skala
        r = math.hypot(q["rand"][0] - q["mitte"][0], q["rand"][1] - q["mitte"][1]) * skala * 1.0
        n = 1440
        pol = cv2.warpPolar(g, (int(r), n), (cx, cy), r, cv2.INTER_LINEAR | cv2.WARP_POLAR_LINEAR | cv2.WARP_FILL_OUTLIERS)
        licht = cv2.GaussianBlur(np.vstack([pol, pol, pol]), (0, 0), sigmaX=2, sigmaY=60)[n:2 * n]        # Beleuchtung bleibt stehen, nur die Schaufeln drehen sich
        muster = pol / np.maximum(licht, .02)
        w_ = np.arange(n, dtype=np.float32)[:, None] / n * 2 * np.pi
        for mitte, st in ((.5, .8), (2.7, .5), (4.4, .65)):                          # einzelne Schaufeln glänzen stärker: Drehung bleibt sichtbar
            muster = muster * (1 + st * np.exp(-(((w_ - mitte + np.pi) % (2 * np.pi) - np.pi) / .13) ** 2))
        rn = math.hypot(q["nabe"][0] - q["mitte"][0], q["nabe"][1] - q["mitte"][1]) * skala
        c_ = np.arange(int(r), dtype=np.float32)[None]
        ab = (w_ - c_ / rn * 2 * np.pi * 1.05 + np.pi) % (2 * np.pi) - np.pi
        spirale = np.clip((.30 - np.abs(ab)) / .10, 0, 1) * np.clip((rn * .93 - c_) / 3, 0, 1) * np.clip((c_ - rn * .12) / 4, 0, 1)
        yy, xx_ = np.mgrid[0:g.shape[0], 0:g.shape[1]].astype(np.float32)
        ring = np.hypot(xx_ - cx, yy - cy) / r
        ring = np.clip((ring - 1.0) / .03, 0, 1) * np.clip((1.50 - ring) / .06, 0, 1)                      # Einlauf heller, zum Rand hin mehr
        grund = g * (1 + 2.4 * ring)
        _FAN[name] = (cx, cy, r, n, muster, licht, spirale.astype(np.float32), grund.astype(np.float32))
    cx, cy, r, n, muster, licht, spirale, grund = _FAN[name]
    d = max(.1, s["t1"] - s["t0"])
    x = t - s["t0"]
    w = von + (bis - von) * x / d
    phi = von * x + .5 * (bis - von) * x * x / d
    k = int(round(phi / (2 * math.pi) * n))
    m, sp = np.roll(muster, k, axis=0), np.roll(spirale, k, axis=0)
    b = int(.45 * abs(w) / 60 / (2 * math.pi) * n) | 1
    if b > 1:
        m, sp = (cv2.blur(np.vstack([q_[-b:], q_, q_[:b]]), (1, b))[b:-b] for q_ in (m, sp))
    m = (m - .55) * 1.35 + .55                                                       # Schaufeln deutlicher
    R = int(math.ceil(r)) + 2
    x0, y0 = int(cx) - R, int(cy) - R
    h_ = np.maximum(m, 0) * licht * hell
    h_ = np.where(h_ < .60, h_, .60 + .30 * (1 - np.exp(-(h_ - .60) / .30)))                              # hell, ohne auszubrennen
    neu = cv2.warpPolar(np.maximum(h_, .92 * sp).astype(np.float32), (2 * R, 2 * R), (cx - x0, cy - y0), r,
                        cv2.INTER_LINEAR | cv2.WARP_INVERSE_MAP | cv2.WARP_POLAR_LINEAR | cv2.WARP_FILL_OUTLIERS)      # sonst bleibt außen zufälliger Speicher stehen
    yy, xx_ = np.mgrid[0:2 * R, 0:2 * R]
    rr = np.hypot(xx_ - (cx - x0), yy - (cy - y0))
    a = np.clip((r - 3 - rr) / 4, 0, 1)
    g = grund.copy()
    t_ = g[y0:y0 + 2 * R, x0:x0 + 2 * R]
    t_[:] = t_ * (1 - a) + neu * a
    return g


_xx = (np.arange(BW, dtype=np.float32) / BW)[None]
_yy = (np.arange(BH, dtype=np.float32) / BH)[:, None]


def rundumlicht(L, t, takt=.76, staerke=.9, mitte=.5):
    """Drehendes Warnlicht: heller Streifen läuft quer durchs Bild."""
    a = (t / takt) % 1.0
    x = -0.5 + 2.0 * a
    s = np.exp(-((_xx - x) / .20) ** 2)
    x2 = -0.5 + 2.0 * ((a + .5) % 1.0)
    s2 = np.exp(-((_xx - x2) / .14) ** 2) * .5
    return L * (.55 + staerke * 1.7 * (s + s2)) + .07 * (s + s2)


def taschenlampe(L, t, bahn, r=.30, dunkel=.22, stark=1.55):
    """Lichtkegel wandert: bahn = [(zeit 0…1, x, y)…] wird von plan mit u aufgerufen."""
    x, y = bahn
    d2 = ((_xx - x) * BW / (r * BW)) ** 2 + ((_yy - y) * BH / (r * BW)) ** 2
    k = np.exp(-d2 * 1.1)
    return L * (dunkel + stark * k) + .05 * k


def roehre(t, seed=1, staerke=.5):
    """Flackernde Leuchtstoffröhre: meist an, kurze Aussetzer."""
    k = int(t * 24)
    r = np.random.default_rng(seed * 1000 + k // 2)
    gr = np.random.default_rng(seed * 77 + int(t * 1.6))
    if gr.random() < .55 and r.random() < .45:
        return 1 - staerke * r.uniform(.5, 1.0)
    return 1.0


# ---------------------------------------------------------------- Aufflackern beim Schnitt
FLACKER = np.array([238, 66, 58], np.float32)


def _streifen(p, r, n, weite):
    for _ in range(n):
        y0 = int(r.integers(0, BH - 80))
        h = int(r.integers(12, 120))
        p[y0:y0 + h] = np.roll(p[y0:y0 + h], int(r.integers(-weite, weite + 1)), axis=1)


def aufflackern(p, nr, i, s=1.0):
    """Bild 0 hell ausgewaschen, Bild 1 verschmiert mit Geisterbild, Bild 2 Streifen und Farbversatz."""
    r = np.random.default_rng(i)
    if nr == 0:
        p = p * (1 - .72 * s) + FLACKER * .72 * s
    elif nr == 1:
        weich = cv2.blur(p, (int(15 + 90 * s), 1))
        p = .45 * weich + .30 * p + .25 * np.roll(p, -int(52 * s), axis=1)
        p = p * (1 - .18 * s) + FLACKER * .18 * s
        _streifen(p, r, int(4 + 5 * s), int(14 + 46 * s))
    elif nr == 2:
        p = p.copy()
        _streifen(p, r, int(2 + 4 * s), int(8 + 26 * s))
        p[..., 0] = np.roll(p[..., 0], 5, axis=1)
        p[..., 2] = np.roll(p[..., 2], -4, axis=1)
    return p


# ---------------------------------------------------------------- Einstellung
def _mix(a, u):
    return a[0] + (a[1] - a[0]) * u if isinstance(a, (tuple, list)) else a


def kamera(s, t):
    """Kamerawerte der Einstellung s zur Zeit t: gleitende Fahrt, Ruck nach dem Schnitt, Pumpen mit der Kick."""
    dauer = max(.1, s["t1"] - s["t0"])
    u = clip01((t - s["t0"]) / dauer)
    e = .55 * u + .45 * ease_out(u) if s.get("lauf", "zug") == "zug" else ease_io(u)
    f = {k: _mix(v, e) for k, v in s["fahrt"].items()}
    f.setdefault("z", 1.0)
    f.setdefault("x", .5)
    f.setdefault("y", .5)
    f["z"] *= 1 + .05 * (1 - ease_out((t - s["t0"]) / .16))
    f["z"] *= 1 + .020 * P.kick_puls(t)
    if s.get("beben"):                                             # Bohrer, Aufschlag
        a = s["beben"]
        f["x"] += a * .004 * math.sin(t * 97)
        f["y"] += a * .003 * math.sin(t * 113 + 1)
        f["dreh"] = f.get("dreh", 0) + a * .25 * math.sin(t * 81)
    f["z"] = max(f["z"], 1.0 + (abs(f.get("dreh", 0)) * .018))
    return f, u


def einstellung(s, t, i):
    f, u = kamera(s, t)
    name = s["bild"]
    e = P.BILDER[name]
    if e.get("radar"):
        L = radar(t, u, s["fx"]["radar"]["ziel"])
        M = np.float32([[1 / f["z"], 0, RADAR_M[0] * (1 - 1 / f["z"])], [0, 1 / f["z"], RADAR_M[1] * (1 - 1 / f["z"])]])
        L = cv2.warpAffine(L, M, (BW, BH), flags=cv2.INTER_LINEAR | cv2.WARP_INVERSE_MAP, borderMode=cv2.BORDER_REPLICATE)
    elif s.get("fx", {}).get("fan") and not (os.environ.get("PROBE") and not os.path.exists(os.path.join(HERE, e["datei"]))):
        L = aufnahme(name, f, statt=drehen(name, s, t, **s["fx"]["fan"]))
    elif _platzhalter(name, e).get("folge"):                         # Bildfolge aus dem 3D-Modell
        k = (t - s["t0"]) * s.get("schnell", 1.0) + s.get("ab", 0.0)
        k = int(min(max(0, k * e["fps"]), e["n"] - 1))
        L = folge(name, k, f)
    else:
        L = aufnahme(name, f)
    puls = P.kick_puls(t)
    fx = s.get("fx", {})
    if "roehre" in fx:
        L = L * roehre(t, fx["roehre"])
    if "lampe" in fx:
        b = fx["lampe"]
        x = np.interp(u, [q[0] for q in b["weg"]], [q[1] for q in b["weg"]]) + .012 * math.sin(t * 7.3)
        y = np.interp(u, [q[0] for q in b["weg"]], [q[2] for q in b["weg"]]) + .008 * math.sin(t * 9.1)
        L = taschenlampe(L, t, (x, y), b.get("r", .30), b.get("dunkel", .22), b.get("stark", 1.55))
    if "rundum" in fx:
        L = rundumlicht(L, t - s["t0"], fx["rundum"])
    if "dunst" in fx:
        L = dunst(L, t, fx["dunst"])
    if "staub" in fx:
        L = staub(L, t, staerke=fx["staub"])
    if "schnee" in fx:
        L = schnee(L, t, staerke=fx["schnee"])
    if "regen" in fx:
        L = regen(L, t, staerke=fx["regen"])
    if "strahlen" in fx:
        L = strahlen(L, t, fx["strahlen"])
    if "blasen" in fx:
        L = blasen(L, t, staerke=fx["blasen"])
    if "funken" in fx:
        L = funken(L, t, fx["funken"])
    if "blitz" in fx:                                              # Kamerablitz der Spurensicherung
        for b in fx["blitz"]:
            d = t - (s["t0"] + b)
            if 0 <= d < .5:
                L = L * (1 + 2.2 * math.exp(-d / .06)) + .35 * math.exp(-d / .05)
    if s.get("hell"):
        L = L * s["hell"]
    return L * (.93 + .17 * puls), f, u


_FOLGE = {}


def folge(name, k, f):
    """Ein Bild der 3D-Bildfolge, mit derselben Kamerabewegung wie Standbilder (Tiefe des Anfangsbilds)."""
    e = P.BILDER[name]
    if (name, k) not in _FOLGE:
        if len(_FOLGE) > 6:
            _FOLGE.pop(next(iter(_FOLGE)))
        im = cv2.imread(os.path.join(HERE, e["datei"] % k), cv2.IMREAD_COLOR)
        g = (im.astype(np.float32) @ np.array([.16, .52, .32], np.float32)) / 255.0
        if g.shape[1] != BW:
            g = cv2.resize(g, (BW, BH), interpolation=cv2.INTER_CUBIC)
            g = g + .5 * (g - cv2.GaussianBlur(g, (0, 0), 1.8))
        _FOLGE[(name, k)] = np.clip(g, 0, 1.1).astype(np.float32) ** e.get("gamma", .85)
    g = _FOLGE[(name, k)]
    z = f["z"]
    M = np.float32([[1 / z, 0, f["x"] * BW - BW / 2 / z], [0, 1 / z, f["y"] * BH - BH / 2 / z]])
    return cv2.warpAffine(g, M, (BW, BH), flags=cv2.INTER_LINEAR | cv2.WARP_INVERSE_MAP, borderMode=cv2.BORDER_REFLECT_101)


def bild(i):
    t = (i - 1) / FPS
    S = P.schnitte()
    k = max(0, np.searchsorted([s["t0"] for s in S], t + 1e-6) - 1)
    s = S[k]
    L, f, u = einstellung(s, t, i)
    L = L * VIG
    p = faerben(L)
    if s["bild"] in _ROT:                                          # graues Bild, nur das Rote leuchtet
        q = aufnahme(s["bild"], f, True)
        m = np.clip(q[..., :1], 0, 1)
        grau = np.clip(L, 0, 1.1)[..., None] ** 1.15 * np.array([214, 206, 208], np.float32) + np.array([8, 5, 6], np.float32)
        glut = cv2.GaussianBlur(cv2.resize(m[..., 0], (270, 480)), (0, 0), 14)
        glut = cv2.resize(glut, (BW, BH))[..., None] * np.array([120, 8, 10], np.float32) * (.75 + .5 * P.kick_puls(t))
        r = np.clip(q[..., 1:2], 0, 1) * (1.05 + .22 * P.kick_puls(t))
        p = grau * (1 - m) + np.minimum(255, r * np.array([262, 22, 28], np.float32) + np.clip(r - .8, 0, 1) * 120) * m + glut * (1 - .6 * m)
    if s.get("dunkel"):
        p *= s["dunkel"]
    # Schrift und Grafik
    dx = dy = blitz = 0.0
    lage = G.Lage(p, f)
    for o in P.einblendungen():
        if o["t0"] - 1e-6 <= t < o["t1"]:
            r = G.zeichne(lage, o, t, s, P)
            if r:
                dx, dy, blitz = dx + r[0], dy + r[1], max(blitz, r[2])
    G.untertitel(lage, t, P)
    G.kopfzeile(lage, t, s, P)
    p = lage.p
    if blitz:
        p = p + (255 - p) * blitz
    if abs(dx) + abs(dy) > .5:                                     # Erschütterung: leicht vergrößert, damit kein Rand aufreißt
        z = 1 + 2 * max(abs(dx) / BW, abs(dy) / BH)
        M = np.float32([[z, 0, dx - (z - 1) * BW / 2], [0, z, dy - (z - 1) * BH / 2]])
        p = cv2.warpAffine(p, M, (BW, BH), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    nr = int(round((t - s["t0"]) * FPS))
    if 0 <= nr <= 2 and (k > 0 or nr > 0):
        p = aufflackern(p, nr, i, s.get("flacker", 1.0))
    elif k >= 0:                                                   # zwischen den Schnitten: leichtes Zucken auf der Kick
        q = P.kick_bild(t)
        if q is not None and nr > 4:
            p = aufflackern(p, q, i, .34) if q < 2 else p
    p = p + korn(i)[..., None] * 4.2
    return Image.fromarray(np.clip(p, 0, 255).astype(np.uint8))


def main():
    if sys.argv[1] == "bild":
        for a in sys.argv[2:]:
            bild(int(round(float(a) * FPS)) + 1).save(os.path.join(HERE, "build", f"probe_{float(a):05.2f}.jpg"), quality=90)
        return
    von, bis = int(sys.argv[1]), int(sys.argv[2])
    ziel = os.path.join(HERE, "build", "frames")
    os.makedirs(ziel, exist_ok=True)
    for i in range(von, bis + 1):
        bild(i).save(os.path.join(ziel, f"f_{i:05d}.jpg"), quality=93)
        if i % 60 == 0:
            print(i, flush=True)


if __name__ == "__main__":
    main()
