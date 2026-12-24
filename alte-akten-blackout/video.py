"""Bildmischer für ALTE AKTEN · Fall 05 (1080×1920, 30 Bilder/s, bildschirmfüllend).

  vx/bin/python video.py <von> <bis>      -> build/frames/f_%05d.jpg
  vx/bin/python video.py bild <sek>…      -> build/probe_<sek>.jpg

Jede Einstellung ist ein Standbild mit Tiefenkarte (3D-Modell: echte Tiefe, KI-Bild: geschätzte Tiefe). Die Kamera bewegt
sich wirklich durch die Tiefe (nahe Dinge wandern schneller als ferne). Szenen mit Strom gibt es in zwei Zuständen, an und
aus; das Licht erlischt Block für Block nach einer Karte aus dem 3D-Modell. Feuer, Rauch, Glut und fahrende Autos entstehen hier.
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
import handy as HA  # noqa: E402

cv2.setNumThreads(1)
FPS = 30
BW, BH = 1080, 1920
UB, UH = 540, 960                       # Raster der Bewegungskarte (danach vergrößert)

clip01, ease_out, ease_io = G.clip01, G.ease_out, G.ease_io


# ---------------------------------------------------------------- Bildquellen
_Q, _AUS = {}, {}


def _tonpar(L, mitte=None):
    """Belichtung angleichen: Schwarz- und Weißpunkt, dann die Mitte auf einen festen Wert."""
    a, b = np.percentile(L, 0.6), np.percentile(L, 99.6)
    e = 1.0
    if mitte:
        q = np.clip((L - a) / max(b - a, 1e-3), 0, 1)
        m = float(np.clip(np.mean(np.sqrt(q)) ** 2, .01, .9))
        e = float(np.clip(math.log(mitte) / math.log(m), .55, 1.6))
    return float(a), float(b), e


def _tonwert(L, par):
    a, b, e = par
    return (np.clip((L - a) / max(b - a, 1e-3), 0, 1.15) ** e).astype(np.float32)


def _platzhalter(name, e):
    """PROBE=<ordner>: solange ein Bild noch gerechnet wird, das kleine Testbild (oder irgendein fertiges) nehmen."""
    o = os.environ.get("PROBE")
    if not o or os.path.exists(os.path.join(HERE, e["datei"])):
        return e
    k = os.path.join(o, name)
    if os.path.exists(k + ".png"):
        return dict(e, datei=k + ".png", aus=k + "_aus.png" if e.get("aus") and os.path.exists(k + "_aus.png") else None, tiefe=None, folge=None)
    return _platzhalter("akte", P.BILDER["akte"])


def _laden(datei, skala):
    """Bilddatei als Helligkeit 0…1, auf 9:16 beschnitten und auf Arbeitsgröße gebracht."""
    im = cv2.imread(os.path.join(HERE, datei), cv2.IMREAD_COLOR)
    assert im is not None, datei
    g = (im.astype(np.float32) @ np.array([.16, .52, .32], np.float32)) / 255.0
    h, w = g.shape
    zb = min(w, h * BW / BH)
    zh = zb * BH / BW
    x0, y0 = (w - zb) / 2, (h - zh) / 2
    g = g[int(round(y0)):int(round(y0 + zh)), int(round(x0)):int(round(x0 + zb))]
    ziel = (int(BW * skala), int(BH * skala))
    if g.shape[1] != ziel[0]:
        g = cv2.resize(g, ziel, interpolation=cv2.INTER_LANCZOS4 if g.shape[1] < ziel[0] else cv2.INTER_AREA)
        g = g + .45 * (g - cv2.GaussianBlur(g, (0, 0), 1.6))
    return g, y0, h


def quelle(name):
    """Bild (Helligkeit 0…1, 1080×1920) und Tiefe: ("naehe", 0…1) bei KI-Bildern, ("meter", Z, Brennweite) im Modell."""
    if name in _Q:
        return _Q[name]
    if len(_Q) > 9:
        alt = next(iter(_Q))
        _Q.pop(alt)
        _AUS.pop(alt, None)
    e = P.BILDER[name]
    e = _platzhalter(name, e)
    skala = e.get("skala", 1.0)
    g, y0, h = _laden(e["datei"], skala)
    par = _tonpar(g, e.get("mitte", .17))
    g = _tonwert(g, par)
    if e.get("aus"):                                                # zweiter Zustand: ohne Strom, gleiche Belichtung
        q, _, _ = _laden(e["aus"], skala)
        q = np.clip((q - np.percentile(q, .6)) / max(par[1] - par[0], 1e-3), 0, 1.15) ** (par[2] * e.get("aus_kurve", .80)) * e.get("aus_hell", 1.0)
        o = cv2.imread(os.path.join(HERE, e["folge"]), cv2.IMREAD_UNCHANGED) if e.get("folge") else None
        o = np.repeat(np.linspace(0, 1, UH, dtype=np.float32)[:, None], UB, 1) if o is None else o.astype(np.float32) / 65535.0
        _AUS[name] = (q.astype(np.float32), cv2.resize(o, (g.shape[1], g.shape[0]), interpolation=cv2.INTER_LINEAR))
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


def aufnahme(name, f, statt=None):
    """Bild (oder statt: ein gleich großes Ersatzbild) aus Sicht der Kamera f: z Zoom, x/y Bildmitte (0…1), px/py seitliche Bewegung, pz Fahrt nach vorn, dreh Grad."""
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
    if statt is not None:
        g, skala = statt, statt.shape[1] / BW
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


_xx = (np.arange(BW, dtype=np.float32) / BW)[None]
_yy = (np.arange(BH, dtype=np.float32) / BH)[:, None]


# ---------------------------------------------------------------- Strom weg, Strom wieder da
_WEG = (np.array([-.02, 0, .034, .068, .102, .136, .17, .26], np.float32), np.array([1, .12, .92, .08, .55, .05, .16, 0], np.float32))
_DA = (np.array([-.02, 0, .034, .068, .102, .136, .22, .50], np.float32), np.array([0, .80, .06, 1.0, .25, 1.30, 1.12, 1], np.float32))


def _verlauf(tau, tab):
    """Helligkeit nach Zeit seit dem Umschalten, für ein ganzes Feld über eine feine Tabelle."""
    n = 640
    q = np.interp(np.linspace(-.04, .60, n), *tab).astype(np.float32)
    return q[np.clip((tau + .04) * ((n - 1) / .64), 0, n - 1).astype(np.int32)]


def strom(name, s, t):
    """Mischung der beiden Zustände: s["strom"] = "aus" oder dict(ab, dauer, an, zuck). Jeder Block hat seinen eigenen Zeitpunkt."""
    A = quelle(name)[0]
    B, o = _AUS[name]
    e = s.get("strom")
    if e == "aus":
        return B
    if s.get("feuer"):                                              # Feuerschein statt Netz: flackert, wächst
        return B + (A - B) * feuerschein(s, t)
    if not e:
        return A
    tau = t - e["ab"]
    d = e.get("dauer", .5)
    if tau < -.03:
        w = 0.0 if e.get("an") else 1.0
    elif tau > d + .55:
        w = 1.0 if e.get("an") else 0.0
    else:
        w = _verlauf(tau - o * d, _DA if e.get("an") else _WEG)
    for z in e.get("zuck", ()):                                     # Spannung sackt kurz ab
        q = t - z
        if 0 <= q < .30:
            w = w * float(np.interp(q, [0, .034, .068, .102, .17, .30], [.45, .95, .35, .80, .62, 1]))
    return B + (A - B) * w


# ---------------------------------------------------------------- Feuer, Rauch, Glut
def _wabern(t, ph=0.0):
    """Unruhe des Feuers, 0…1."""
    return .5 + .22 * math.sin(t * 11.3 + ph) + .16 * math.sin(t * 17.9 + 2.1 * ph + 1) + .12 * math.sin(t * 29.7 + ph * .7 + 2)


def _wuchs(s, t):
    e = s["feuer"]
    return ease_out((t - e["ab"]) / e.get("wachs", .7)) if t >= e["ab"] else 0.0


def feuerschein(s, t):
    g = _wuchs(s, t)
    stich = 1.5 * math.exp(-max(0.0, t - s["feuer"]["ab"]) / .07) if t >= s["feuer"]["ab"] else 0.0        # Lichtbogen im ersten Augenblick
    return (.72 + .50 * (_wabern(t) - .5)) * g * s["feuer"].get("schein", 1.0) + stich


def _kachel(seed):
    """Rauschen 256×256, in beiden Richtungen nahtlos."""
    r = np.random.default_rng(seed)
    a = np.zeros((256, 256), np.float32)
    for k, amp in ((4, 1.0), (8, .6), (16, .36), (32, .2)):
        q = np.tile(r.random((k, k)).astype(np.float32), (3, 3))
        a += amp * cv2.resize(q, (768, 768), interpolation=cv2.INTER_CUBIC)[256:512, 256:512]
    a -= a.min()
    return a / a.max()


def _hol(n, x, y):
    if n not in _FELD:
        _FELD[n] = _kachel(n)
    return cv2.remap(_FELD[n], np.mod(x, 255.0).astype(np.float32), np.mod(y, 255.0).astype(np.float32), cv2.INTER_LINEAR)


def flamme(L, t, x, y, b, h, ph=0.0, staerke=1.0, deck=None):
    """Eine Flammenzunge: Fuß bei (x, y), halbe Breite b, Höhe h (Pixel); deck = was davorsteht (1 = verdeckt)."""
    if h < 8 or b < 4:
        return
    st = 2
    x0, x1, y0, y1 = int(x - 1.7 * b), int(x + 1.7 * b), int(y - 1.45 * h), int(y + .10 * h)
    x0, x1, y0, y1 = max(0, x0), min(BW, x1), max(0, y0), min(BH, y1)
    if x1 - x0 < 8 or y1 - y0 < 8:
        return
    X, Y = np.meshgrid(np.arange(x0, x1, st, dtype=np.float32), np.arange(y0, y1, st, dtype=np.float32))
    v = (y - Y) / h
    zug = _hol(901, X * .10 + ph * 37, Y * .16 + t * 95 + ph * 71) - .5                              # Zunge weicht seitlich aus
    u = (X - x) / b + 1.5 * zug * np.clip(v, 0, 1.4)
    n = .62 * _hol(902, u * 34 + ph * 53, v * 46 + t * 118 + ph * 29) + .38 * _hol(903, u * 74 + ph * 11, v * 92 + t * 205 + ph * 7)
    breite = np.sqrt(np.clip(1.12 - v, .0, 1)) * (.62 + .50 * np.clip(v * 3.2, 0, 1) * np.clip(1.3 - v, 0, 1))
    k = 1 - np.abs(u) / np.maximum(breite, .03)
    I = np.clip(k * 1.35 + (n - .52) * (1.3 + 2.1 * np.clip(v, 0, 1.3)) - .42 * np.clip(v, 0, 2), 0, 1) * np.clip((v + .10) / .12, 0, 1)
    I = cv2.resize(I, (x1 - x0, y1 - y0), interpolation=cv2.INTER_LINEAR)
    if deck is not None:
        I = I * (1 - .86 * deck[y0:y1, x0:x1])
    q = L[y0:y1, x0:x1]
    q *= 1 - .80 * I
    q += staerke * (1.18 * I ** 1.15)


def rauch(L, t, x, y, b, h, dichte=.6, schein=.16):
    """Schwarzer Qualm steigt auf und zieht nach rechts weg, unten vom Feuer angeleuchtet."""
    st = 4
    X, Y = np.meshgrid(np.arange(0, BW, st, dtype=np.float32), np.arange(0, BH, st, dtype=np.float32))
    v = (y - Y) / h
    m = x + b * (.55 * v + .95 * np.clip(v, 0, 3) ** 1.6)
    p = np.clip(1.15 - np.abs(X - m) / (b * (.55 + 1.5 * np.clip(v, 0, 3))), 0, 1) * np.clip(v / .15, 0, 1) * np.clip(1.9 - v, 0, 1)
    n = .60 * _hol(904, X * .115 - t * 9, Y * .115 + t * 46) + .40 * _hol(905, X * .30 - t * 16, Y * .30 + t * 88)
    d = np.clip((n - .30) * 2.6, 0, 1) * np.clip(p * 1.6, 0, 1)
    hell = d * (.35 + 1.1 * n) * np.exp(-np.clip(v, 0, 9) * 1.5) * schein * (.7 + .6 * _wabern(t))
    d, hell = (cv2.resize(q, (BW, BH), interpolation=cv2.INTER_CUBIC) for q in (d.astype(np.float32), hell.astype(np.float32)))
    return L * (1 - dichte * np.clip(d, 0, 1)) + np.clip(hell, 0, 1)


def glut(L, t, x, y, b, h, n=60, seed=14, staerke=1.0):
    """Glutfunken steigen aus dem Feuer auf, taumeln und verlöschen."""
    r = np.random.default_rng(seed)
    k = np.zeros((BH // 2, BW // 2), np.float32)
    for i in range(n):
        T, ph = r.uniform(.8, 2.1), r.random()
        u0 = t / T + ph
        u = u0 % 1.0
        q = np.random.default_rng(int(u0) * 131 + i)
        a, wx, tief = q.uniform(-1, 1), q.uniform(-.4, 1.5), q.uniform(.35, 1.0)
        def ort(w):
            return x + b * (a * .8 + wx * w * 1.6 + .22 * math.sin(9 * w + 6 * ph)), y - h * (.25 + 1.75 * tief * w ** .85)
        (xa, ya), (xb, yb) = ort(max(0, u - .035)), ort(u)
        cv2.line(k, (int(xa * 4), int(ya * 4)), (int(xb * 4), int(yb * 4)), float((1.25 - .9 * u) * (1 if q.random() < .8 else .5)), 2 if tief > .8 else 1, cv2.LINE_AA, 3)
    k = k + 1.1 * cv2.GaussianBlur(k, (0, 0), 3.5)
    return L + staerke * cv2.resize(k, (BW, BH), interpolation=cv2.INTER_LINEAR)


def _davor(name, f, Z):
    """Was näher ist als Z (Meter), aus Sicht der Kamera: 1 = steht vor dem Feuer."""
    art, K, _ = quelle(name)[1]
    if art != "meter":
        return None
    m = cv2.resize(np.clip((Z - K) / .35, 0, 1).astype(np.float32), (BW, BH), interpolation=cv2.INTER_LINEAR)
    return aufnahme(name, f, statt=m)


def feuer(L, s, t, f):
    """Brand an den Punkten aus dem 3D-Modell: Qualm hinten, Flammen, Glut; Größe in Metern, damit es überall stimmt."""
    g, name, e = _wuchs(s, t), s["bild"], s["feuer"]
    if g <= 0:
        return L
    q = P.punkte(name)
    brenn = P.BILDER[name]["linse"] / 36.0 * BH
    orte = [(k, *G.schirm(f, *q[k][:3], brenn), q[k][2]) for k in ("feuer2", "feuer") if k in q]
    m = [brenn / max(1.0, z - f.get("pz", 0)) * f["z"] for *_, z in orte]                             # Pixel je Meter
    k, x, y, z = orte[-1]
    st = e.get("staerke", 1.0) * g
    L = rauch(L, t, x, y - .8 * m[-1], 1.5 * m[-1], 5.2 * m[-1], .62 * min(1, st), .20 * st)
    hof = np.exp(-(((_xx * BW - x) / (3.4 * m[-1])) ** 2 + ((_yy * BH - y + 1.0 * m[-1]) / (2.9 * m[-1])) ** 2))
    L = L + hof.astype(np.float32) * .30 * st * (.6 + .8 * _wabern(t))
    for (k, x, y, z), p in zip(orte, m):
        d = _davor(name, f, z - .55)
        for j, (dx, b, h) in enumerate(((-1.35, .50, 1.5), (1.25, .55, 1.7), (-.55, .62, 2.5), (.60, .60, 2.2), (.05, .78, 3.1))):
            ph = j * 1.7 + (3.1 if k == "feuer" else 0)
            hh = h * p * st * (.80 + .42 * _wabern(t, ph))
            flamme(L, t, x + dx * p * (.4 + .6 * g), y + .25 * p, b * p * (.55 + .45 * g), hh, ph, 1.0, d)
    return glut(L, t, x, y, 1.6 * m[-1], 4.4 * m[-1], int(70 * min(1, st)), staerke=min(1.0, st))


# ---------------------------------------------------------------- Autos auf der Allee: im Dunkeln das Einzige, was noch leuchtet
_KAM = dict(stadt=((-9, -58, 74), (16, 900, 14), 25), handy=((.10, -2.62, 3.05), (.06, .10, .02), 38))


def _welt(name, p):
    """Weltpunkte (n,3) -> Bildpunkt und Tiefe, gleiche Kamera wie im 3D-Modell."""
    o, z, l_ = _KAM[name]
    o, z = np.array(o, float), np.array(z, float)
    v = (z - o) / np.linalg.norm(z - o)
    re = np.cross(v, [0, 0, 1.0])
    re /= np.linalg.norm(re)
    q = np.asarray(p, float) - o
    T = q @ v
    b = l_ / 36.0 * BH
    return BW / 2 + b * (q @ re) / T, BH / 2 - b * (q @ np.cross(re, v)) / T, T


def verkehr(L, t, name, f, n=30, staerke=1.0):
    r = np.random.default_rng(17)
    k, b = np.zeros((BH // 2, BW // 2), np.float32), P.BILDER[name]["linse"] / 36.0 * BH
    boden = np.zeros_like(k)
    for x, richtung, v in ((-7.9, -1, 17.0), (-12.0, -1, 14.5), (7.9, 1, 16.5), (12.0, 1, 14.0)):
        y0 = np.cumsum(r.uniform(18, 95, n))
        lang = y0[-1] + 40
        y = 12 + np.mod(y0 + richtung * v * t, lang)
        for yy in y:
            if yy > 1500:
                continue
            X, Y, Z = _welt(name, [(x - .62, yy, .7), (x + .62, yy, .7), (x, yy + richtung * 9, .05), (x, yy + richtung * 15, .05)])
            P_ = [G.schirm(f, a, b_, z, b) for a, b_, z in zip(X, Y, Z)]
            p = b / Z[0] * f["z"]
            ran = min(1.0, (yy - 8) / 30) * min(1.0, (1500 - yy) / 300)
            for px, py in P_[:2]:
                cv2.circle(k, (int(px * 4), int(py * 4)), int(max(3.4, .42 * p * 4)), float((1.5 if richtung < 0 else .62) * ran), -1, cv2.LINE_AA, 3)
            if richtung < 0:                                        # Lichtkegel auf der Straße
                cv2.line(boden, tuple(int(q * 4) for q in P_[2]), tuple(int(q * 4) for q in P_[3]), float(.62 * ran), max(1, int(1.7 * p / 2)), cv2.LINE_AA, 3)
    k = k + 1.6 * cv2.GaussianBlur(k, (0, 0), 3.0) + 1.2 * cv2.GaussianBlur(k, (0, 0), 9) + cv2.GaussianBlur(boden, (0, 0), 2.6)
    return L + staerke * cv2.resize(k, (BW, BH), interpolation=cv2.INTER_LINEAR)


def kerzen(L, t, name, f, orte, r=300, staerke=.30):
    """Kerzenlicht atmet: der Schein um jede Flamme schwankt."""
    q = P.punkte(name)
    for j, k in enumerate(orte):
        x, y = G.schirm(f, *(q[k][:2] if isinstance(k, str) else (k[0] * BW, k[1] * BH)))
        d = ((_xx * BW - x) ** 2 + (_yy * BH - y) ** 2) / (r * f["z"]) ** 2
        w = staerke * (_wabern(t * .62, j * 2.3) - .5) * 2
        L = L * (1 + w * np.exp(-d * .8)) + .05 * (1 + w) * np.exp(-d * 5)
    return L.astype(np.float32)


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
    quelle(name)
    if name in _AUS and (s.get("strom") or s.get("feuer")):
        L = aufnahme(name, f, statt=strom(name, s, t))
    elif s.get("handy"):                                            # Bildschirm im Modell lebt: Akku, Netzbalken, Meldungen
        g = quelle(name)[0]
        X, Y, _ = _welt(name, HA.ecken_im_modell())
        k = g.shape[1] / BW
        L = aufnahme(name, f, statt=HA.aufsetzen(g, [(a * k, b * k) for a, b in zip(X, Y)], t, s["handy"]))
    else:
        L = aufnahme(name, f)
    if s.get("feuer"):
        L = feuer(np.maximum(L, 0).astype(np.float32), s, t, f)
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
    if "verkehr" in fx:
        L = verkehr(L, t, name, f, staerke=fx["verkehr"])
    if "dunst" in fx:
        L = dunst(L, t, fx["dunst"])
    if "staub" in fx:
        L = staub(L, t, staerke=fx["staub"])
    if "schnee" in fx:
        L = schnee(L, t, staerke=fx["schnee"])
    if "regen" in fx:
        L = regen(L, t, staerke=fx["regen"])
    if "kerzen" in fx:
        L = kerzen(L, t, name, f, fx["kerzen"])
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


def bild(i):
    t = (i - 1) / FPS
    S = P.schnitte()
    k = max(0, np.searchsorted([s["t0"] for s in S], t + 1e-6) - 1)
    s = S[k]
    L, f, u = einstellung(s, t, i)
    L = L * VIG
    p = faerben(L)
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
