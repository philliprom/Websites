"""Bewegte Wirkungen für ALTE AKTEN · Fall 07, alles gerechnet und in Helligkeit (0…1): Nebel, Staub, Regen, Tropfen auf der Scheibe,
verzweigte Blitze, fließendes Wasser, fallende Blätter, Sonnenstrahlen, Leuchtkäfer, Augenlider, Feuer, Rauch und Funken."""
import math

import cv2
import numpy as np

import grafik as G

BW, BH = 1080, 1920
clip01, ease_out, ease_io = G.clip01, G.ease_out, G.ease_io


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


# ---------------------------------------------------------------- Feuer, Rauch, Glut
def _wabern(t, ph=0.0):
    """Unruhe des Feuers, 0…1."""
    return .5 + .22 * math.sin(t * 11.3 + ph) + .16 * math.sin(t * 17.9 + 2.1 * ph + 1) + .12 * math.sin(t * 29.7 + ph * .7 + 2)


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


def feuerwand(L, t, linie, hoehe, staerke=1.0):
    """Feuer über einer Linie, zum Beispiel dem Dachfirst: eine ausgefranste Wand aus Flammenzungen. linie = [(x, y)…] und hoehe in Pixeln."""
    if hoehe < 12:
        return L
    q = 3
    xs, ys = np.float32(linie).T
    X, Y = np.meshgrid(np.arange(0, BW, q, dtype=np.float32), np.arange(0, BH, q, dtype=np.float32))
    yb = np.interp(X[0], xs, ys)[None].astype(np.float32)
    innen = np.clip(np.minimum(X[0] - xs[0], xs[-1] - X[0]) / 130, 0, 1)[None]
    v0 = np.clip((yb - Y) / hoehe, 0, 1.6)
    W_ = X + 150 * (_hol(941, X * .055, Y * .05 + t * 62) - .5) * v0 + 46 * (_hol(946, X * .16 + 9, Y * .13 + t * 118) - .5) * v0
    H = hoehe * (.62 + .85 * _hol(942, W_ * .17 + t * 9, np.full_like(X, 40 + t * 21))) * (.25 + .75 * innen)
    v = (yb - Y) / H
    n = .42 * _hol(943, W_ * .19, Y * .060 + t * 122) + .34 * _hol(944, W_ * .40, Y * .125 + t * 214) + .24 * _hol(945, W_ * .84, Y * .28 + t * 330)
    I = np.clip(1.12 - v + (n - .50) * (1.0 + 2.4 * np.clip(v, 0, 1.2)), 0, 1)
    fuss = np.clip((v + .16) / .30, 0, 1)
    I = I * fuss * fuss * (3 - 2 * fuss) * np.clip(innen * 3, 0, 1)
    hell = I ** 1.25 * (.30 + 1.15 * np.clip((n - .28) / .42, 0, 1)) * (1.10 - .45 * np.clip(v, 0, 1))
    hell, I = (cv2.resize(k.astype(np.float32), (BW, BH), interpolation=cv2.INTER_LINEAR) for k in (hell, I))
    hof = cv2.resize(cv2.GaussianBlur(cv2.resize(I, (BW // 8, BH // 8), interpolation=cv2.INTER_AREA), (0, 0), 9), (BW, BH))
    return L * (1 - .72 * I) + staerke * hell + .16 * hof * (.25 + L)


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


def lampen(L, t, orte, aus):
    """Scheinwerfer flackern kurz und gehen bei aus aus, mit ihnen ihr Licht auf dem Schnee. orte = [(x, y, Radius)…] in Pixeln."""
    d = t - aus
    if d < -1 / 3:
        return L
    an = 0.0 if d >= 0 else (1, .25, 1, .9, .1, .85, 0, .5, .05, .3)[min(9, int((d + 1 / 3) * 30))]
    y0, x0 = np.mgrid[0:BH // 8, 0:BW // 8].astype(np.float32) * 8 + 4
    m = np.zeros_like(x0)
    for x, y, r in orte:
        m = np.maximum(m, 1.25 * np.exp(-((x0 - x) ** 2 + (y0 - y) ** 2) / (2 * (1.5 * r) ** 2)))
        m = np.maximum(m, .86 * np.exp(-((x0 - x) / (6.5 * r)) ** 2 - ((y0 - y - 6.0 * r) / (5.2 * r)) ** 2))
    m = cv2.resize(np.clip(m, 0, .94), (BW, BH), interpolation=cv2.INTER_LINEAR)
    return L * (1 - (1 - an) * m)


_BM = {}


def brennen(g, t, name, stark=1.0):
    """Feuer in einem Standbild lebt: helle Stellen züngeln nach oben und flackern (vor der Kamerafahrt)."""
    h, w = g.shape
    hh, wh = h // 2, w // 2
    if (name, w) not in _BM:
        if len(_BM) > 3:
            _BM.pop(next(iter(_BM)))
        k = cv2.resize(g, (wh, hh), interpolation=cv2.INTER_AREA)
        q = np.clip((cv2.GaussianBlur(k, (0, 0), 4) - .40) / .36, 0, 1)
        m = np.clip(np.maximum(q, 1.25 * cv2.GaussianBlur(q, (0, 0), 13)), 0, 1)
        X, Y = np.meshgrid(np.arange(wh, dtype=np.float32) * 540 / wh, np.arange(hh, dtype=np.float32) * 960 / hh)
        _BM[(name, w)] = k, m, X, Y, cv2.resize(m, (w, h), interpolation=cv2.INTER_LINEAR)
    k, m, X, Y, M = _BM[(name, w)]
    n1 = _hol(921, X * .30, Y * .22 + t * 150) - .5
    n2 = _hol(922, X * .62 + 31, Y * .42 + t * 236) - .5
    n3 = _hol(923, X * .16, Y * .12 + t * 88) - .5
    a = 17 * stark * m * wh / 540
    klein = cv2.remap(k, X * wh / 540 + a * (n1 + .6 * n2), Y * hh / 960 + a * 1.6 * (n2 + .5 * n1), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    klein = klein * (1 + m * stark * (1.05 * n3 + .60 * n2 + .22 * (_wabern(t) - .5)))
    return g * (1 - M) + cv2.resize(np.maximum(klein, 0), (w, h), interpolation=cv2.INTER_LINEAR) * M


def nebel(L, D, t, menge, hell=.42):
    """Nebel nach Tiefe: menge 0 = klar, 1 = alles weg; D = Nähe 0…1 aus Sicht der Kamera."""
    x, y = np.meshgrid(np.arange(270, dtype=np.float32) / 270, np.arange(480, dtype=np.float32) / 480)
    n = cv2.resize(.62 * _hol(931, x * 300 - t * 9, y * 420 + t * 3) + .38 * _hol(932, x * 720 - t * 21, y * 900), (BW, BH), interpolation=cv2.INTER_CUBIC)
    d = 1 - np.exp(-menge * (1.0 + 5.5 * (1 - D) ** 1.3) * (.55 + .9 * n))
    if menge > .75:
        d = np.maximum(d, (menge - .75) / .25)
    return L * (1 - d) + hell * (.72 + .5 * n) * d


def roehre(t, seed=1, staerke=.5):
    """Flackernde Leuchtstoffröhre: meist an, kurze Aussetzer."""
    k = int(t * 24)
    r = np.random.default_rng(seed * 1000 + k // 2)
    gr = np.random.default_rng(seed * 77 + int(t * 1.6))
    if gr.random() < .55 and r.random() < .45:
        return 1 - staerke * r.uniform(.5, 1.0)
    return 1.0


# ---------------------------------------------------------------- Blitz
def _ast(r, a, b, rau, tief):
    """Gezackte Linie von a nach b durch fortgesetztes Halbieren."""
    p = np.array([a, b], np.float32)
    for k in range(tief):
        m = (p[:-1] + p[1:]) / 2
        d = p[1:] - p[:-1]
        n = np.c_[-d[:, 1], d[:, 0]] * r.normal(0, rau, len(m))[:, None]
        q = np.empty((len(p) + len(m), 2), np.float32)
        q[0::2], q[1::2] = p, m + n
        p = q
    return p


_STRAHL = {}


def _strahlbild(x0, y0, x1, y1, seed):
    """Blitz mit Nebenästen als Bild (halbe Auflösung): (Kern mit Schein, Hof)."""
    k = (x0, y0, x1, y1, seed)
    if k not in _STRAHL:
        r = np.random.default_rng(seed)
        m = np.zeros((BH // 2, BW // 2), np.float32)
        haupt = _ast(r, (x0 * BW / 2, y0 * BH / 2), (x1 * BW / 2, y1 * BH / 2), .17, 7)
        zeichne = lambda p, h, d: cv2.polylines(m, [(p * 8).astype(np.int32)], False, h, d, cv2.LINE_AA, 3)
        ri = haupt[-1] - haupt[0]
        for j in r.choice(np.arange(8, len(haupt) - 24), 6, replace=False):
            w = r.choice([-1, 1]) * r.uniform(.35, 1.0)
            d = np.array([ri[0] * math.cos(w) - ri[1] * math.sin(w), ri[0] * math.sin(w) + ri[1] * math.cos(w)]) * r.uniform(.12, .38)
            zeichne(_ast(r, haupt[j], haupt[j] + d, .20, 5), .55, 1)
        zeichne(haupt, 1.0, 3)
        gl = 1.25 * m + 1.5 * cv2.GaussianBlur(m, (0, 0), 3) + 2.6 * cv2.GaussianBlur(m, (0, 0), 11)
        hof = cv2.GaussianBlur(cv2.resize(m, (BW // 16, BH // 16), interpolation=cv2.INTER_AREA), (0, 0), 9)
        _STRAHL[k] = gl, cv2.resize(hof / max(hof.max(), 1e-6), (BW // 2, BH // 2), interpolation=cv2.INTER_CUBIC)
        if len(_STRAHL) > 10:
            _STRAHL.pop(next(iter(_STRAHL)))
    return _STRAHL[k]


def blitzhell(d):
    """Helligkeit eines Einschlags nach d Sekunden: mehrere Entladungen hintereinander."""
    if d < 0 or d > .62:
        return 0.0
    return float(np.interp(d, [0, .033, .066, .10, .15, .20, .26, .40, .62], [1.0, .30, .95, .30, .62, .16, .24, .07, 0]))


def blitze(L, t, liste):
    """liste = [(Zeit, x0, y0, x1, y1, seed, Stärke)…]; Orte 0…1. Erhellt Wolken ringsum und zeichnet den Strahl."""
    for z, x0, y0, x1, y1, seed, st in liste:
        h = blitzhell(t - z) * st
        if h <= .01:
            continue
        gl, hof = (cv2.resize(q, (BW, BH), interpolation=cv2.INTER_LINEAR) for q in _strahlbild(x0, y0, x1, y1, seed))
        L = L * (1 + h * (.55 + 2.3 * hof)) + h * (.05 + .16 * hof) + gl * h * 1.15
    return L


def leuchten(L, t, liste):
    """Wetterleuchten ohne sichtbaren Strahl: [(Zeit, x, y, Halbmesser, Stärke)…]."""
    for z, x, y, r, st in liste:
        h = blitzhell(t - z) * st
        if h > .01:
            hof = np.exp(-(((_xx - x) * BW / BH) ** 2 + (_yy - y) ** 2) / (2 * r * r))
            L = L * (1 + h * (.4 + 2.2 * hof)) + .10 * h * hof
    return L


# ---------------------------------------------------------------- Fahrtwind, Tropfen auf der Scheibe
def wind(L, t, n=46, staerke=.5, tempo=3400, winkel=0.0, seed=31):
    """Lange, dünne Streifen rasen von unten nach oben durchs Bild: der Fahrtwind im freien Fall."""
    r = np.random.default_rng(seed)
    k = np.zeros((BH // 2, BW // 2), np.float32)
    x, ph, tief, l_ = r.uniform(-200, BW + 200, n), r.uniform(0, 1, n), r.random(n), r.uniform(120, 520, n)
    c, s = math.cos(winkel), math.sin(winkel)
    for i in range(n):
        v = tempo * (.55 + .75 * tief[i])
        y = BH + 500 - ((ph[i] * (BH + 1100) + v * t) % (BH + 1100))
        a, b = (x[i] - BW / 2, y - BH / 2), (x[i] - BW / 2, y + l_[i] - BH / 2)
        p, q = ((BW / 2 + u * c - w * s, BH / 2 + u * s + w * c) for u, w in (a, b))
        cv2.line(k, (int(p[0] * 4), int(p[1] * 4)), (int(q[0] * 4), int(q[1] * 4)), float(.10 + .30 * tief[i] ** 2), 1 if tief[i] < .8 else 2, cv2.LINE_AA, 3)
    return L + staerke * cv2.resize(cv2.GaussianBlur(k, (0, 0), .9), (BW, BH), interpolation=cv2.INTER_LINEAR)


def tropfen(L, t, n=150, seed=41, laufend=14):
    """Regentropfen auf einer Scheibe: jeder zeigt das Bild dahinter auf dem Kopf, einige laufen herunter und ziehen eine Spur."""
    r = np.random.default_rng(seed)
    Q = [(r.uniform(0, BW), r.uniform(0, BH), 5 + 15 * r.random() ** 2.4, 0.0) for _ in range(n)]
    for _ in range(laufend):
        x, v, ph, g = r.uniform(0, BW), r.uniform(160, 620), r.uniform(0, 1), r.uniform(9, 17)
        y = (ph * (BH + 400) + v * (t + .22 * math.sin(3.1 * t + 9 * ph))) % (BH + 400) - 200
        Q.append((x + 9 * math.sin(y * .021 + 7 * ph), y, g, r.uniform(90, 260)))
    M = L.copy()
    for x, y, g, spur in Q:
        if spur:
            x0, x1, y0, y1 = int(x - g * .5), int(x + g * .5) + 1, int(y - spur), int(y)
            x0, x1, y0, y1 = max(0, x0), min(BW, x1), max(0, y0), min(BH, y1)
            if x1 - x0 > 2 and y1 - y0 > 2:
                M[y0:y1, x0:x1] = M[y0:y1, x0:x1] * .84 + .035
        R = int(g * 1.25) + 1
        x0, x1, y0, y1 = int(x) - R, int(x) + R + 1, int(y) - R, int(y) + R + 1
        if x0 < 0 or y0 < 0 or x1 > BW or y1 > BH:
            continue
        yy, xx = np.mgrid[-R:R + 1, -R:R + 1].astype(np.float32)
        d = np.hypot(xx / g, yy / (g * 1.16))
        a = np.clip((1 - d) * g * .7, 0, 1)
        X = np.clip(x - xx * 5.5, 0, BW - 1).astype(np.int32)
        Y = np.clip(y - yy * 5.5, 0, BH - 1).astype(np.int32)
        licht = .85 * np.exp(-((xx / g + .34) ** 2 + (yy / g + .42) ** 2) / .05) + .30 * np.exp(-((xx / g - .3) ** 2 + (yy / g - .52) ** 2) / .10)
        q = L[Y, X] * (.55 + .65 * (1 - d * d).clip(0, 1)) + .30 * licht * (.35 + L[Y, X])
        M[y0:y1, x0:x1] = M[y0:y1, x0:x1] * (1 - a) + q * a
    return M


# ---------------------------------------------------------------- Wasser im Bild
_WM = {}


def wasser(g, t, name, e):
    """Bewegt die Wasserfläche eines Bildes (vor der Kamerafahrt): e = dict(poly=[[(x, y)…]…] in 0…1, fluss=(vx, vy), hoch=y des Horizonts, stark)."""
    h, w = g.shape
    hh, wh = h // 2, w // 2
    if (name, w) not in _WM:
        m = np.zeros((hh, wh), np.float32)
        for p in e["poly"]:
            cv2.fillPoly(m, [np.int32([(x * wh, y * hh) for x, y in p])], 1.0, cv2.LINE_AA)
        m = cv2.GaussianBlur(m, (0, 0), e.get("weich", 9) * wh / 540)
        X, Y = np.meshgrid(np.arange(wh, dtype=np.float32) * 540 / wh, np.arange(hh, dtype=np.float32) * 960 / hh)
        per = np.clip((Y / 960 - e.get("hoch", .3)) / (1 - e.get("hoch", .3)), .06, 1)
        _WM[(name, w)] = m, X, Y, per
    m, X, Y, per = _WM[(name, w)]
    vx, vy = e.get("fluss", (0, 60))
    s = e.get("skala", 1.0)
    u, v = X * .55 / per ** .5 / s, Y * 1.5 / per ** .8 / s
    n1 = _hol(911, u * .9 - vx * t, v * .9 - vy * t) - .5
    n2 = _hol(912, u * 1.7 - vx * t * 1.45 + 31, v * 1.7 - vy * t * 1.45) - .5
    a = 13 * e.get("stark", 1.0) * per * m * wh / 540
    dx, dy = a * (n1 + .5 * n2), a * .7 * (n2 - .4 * n1)
    G0 = X * wh / 540, Y * hh / 960
    klein = cv2.remap(cv2.resize(g, (wh, hh), interpolation=cv2.INTER_AREA), G0[0] + dx, G0[1] + dy, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    glanz = np.clip((n1 + n2) * 1.9 - .42, 0, 1) * (.18 + 1.2 * klein) * e.get("glanz", .9)
    neu = cv2.resize(klein * (1 + .55 * (n1 + n2)) + glanz, (w, h), interpolation=cv2.INTER_LINEAR)
    M = cv2.resize(m, (w, h), interpolation=cv2.INTER_LINEAR)
    return g * (1 - M) + neu * M


# ---------------------------------------------------------------- Wald: Blätter, Strahlen, Käfer, Lider
def blaetter(L, t, n=15, staerke=1.0, seed=51, tempo=1.0):
    """Blätter trudeln herab: hintere hell und scharf, vordere groß, dunkel und unscharf."""
    r = np.random.default_rng(seed)
    hell, dunkel, nah = (np.zeros((BH // 2, BW // 2), np.float32) for _ in range(3))
    a = np.linspace(0, 2 * np.pi, 18, endpoint=False)
    form = np.c_[np.cos(a), .42 * np.sin(a) * (1 - .35 * np.cos(a))]
    for i in range(n):
        tief = r.random()
        g, v, ph, x0 = 6 + 26 * tief ** 2, (90 + 210 * tief) * tempo, r.uniform(0, 6.28), r.uniform(-60, BW + 60)
        y = (r.uniform(0, 1) * (BH + 300) + v * t) % (BH + 300) - 150
        x = x0 + (50 + 60 * tief) * math.sin(1.5 * t + ph) + 24 * t
        w, k = .9 * math.sin(1.5 * t + ph + .8) + ph, abs(math.cos(2.3 * t + ph)) * .85 + .15
        c, s = math.cos(w), math.sin(w)
        p = form * (g, g * k) @ np.array([[c, s], [-s, c]]) + (x, y)
        z = nah if tief > .72 else dunkel if r.random() < .45 else hell
        cv2.fillPoly(z, [(p * 4).astype(np.int32)], float(.45 + .4 * r.random()), cv2.LINE_AA, 3)
    gross = lambda q: cv2.resize(q, (BW, BH), interpolation=cv2.INTER_LINEAR)
    L = L + staerke * .75 * gross(cv2.GaussianBlur(hell, (0, 0), .8)) * (.35 + cv2.blur(L, (61, 61)) * 1.6)
    return L * (1 - staerke * np.clip(.80 * gross(cv2.GaussianBlur(dunkel, (0, 0), .8)) * 1.4 + 1.1 * gross(cv2.GaussianBlur(nah, (0, 0), 5)), 0, .92))


def strahlen(L, t, staerke=.3, quelle=(.62, -.10), breit=.62, lang=.62):
    """Sonnenstrahlen durch das Blätterdach, die langsam wandern."""
    y, x = np.mgrid[0:240, 0:135].astype(np.float32)
    x, y = (x + .5) / 135, (y + .5) / 240
    a = np.arctan2((x - quelle[0]) * BW / BH, np.maximum(y - quelle[1], 1e-3))
    s = (.5 + .5 * np.sin(a * 31 + .55 * t)) * (.5 + .5 * np.sin(a * 57 - .8 * t + 1)) + .7 * (.5 + .5 * np.sin(a * 17 - .35 * t + 2)) ** 3
    s = np.clip(s - .22, 0, 2) * np.exp(-np.maximum(y - quelle[1], 0) / lang) * np.exp(-(a / breit) ** 2)
    k = cv2.resize(s, (BW, BH), interpolation=cv2.INTER_CUBIC)
    return L * (1 + staerke * .9 * k) + staerke * .55 * k * (1 - .55 * np.clip(L, 0, 1))


def kaefer(L, t, n=26, staerke=1.0, seed=61, oben=.35):
    """Leuchtkäfer ziehen Bögen und glimmen auf und ab."""
    r = np.random.default_rng(seed)
    q = []
    for i in range(n):
        x, y, a, w, ph, g = r.uniform(0, BW), r.uniform(oben * BH, BH), r.uniform(30, 130), r.uniform(.3, .9), r.uniform(0, 6.28), r.uniform(2.2, 5.0)
        h = max(0.0, math.sin(t * (1.6 + 1.4 * w) + ph)) ** 2
        q.append((x + a * math.sin(w * t * 1.7 + ph), y + .6 * a * math.sin(w * t * 2.3 + 2 * ph), g, h))
    k = _tupfer(q, 1.4)
    return L + staerke * (k + 2.2 * cv2.resize(cv2.GaussianBlur(cv2.resize(k, (BW // 4, BH // 4), interpolation=cv2.INTER_AREA), (0, 0), 6), (BW, BH), interpolation=cv2.INTER_LINEAR))


def lider(L, d, folge=((0, 0), (.16, .0), (.42, .42), (.58, .10), (.95, 1.35))):
    """Blick eines Menschen, der langsam die Augen öffnet: folge = [(Sekunde, Öffnung)…]."""
    o = float(np.interp(d, [a for a, _ in folge], [b for _, b in folge]))
    if o >= 1.3:
        return L
    rand = o * (1 - ((_xx - .5) / .86) ** 2) * .5
    k = np.clip((rand - np.abs(_yy - .47)) / (.025 + .05 * o), 0, 1)
    return L * k


def unscharf(L, s):
    if s < .6:
        return L
    k = cv2.resize(L, (BW // 2, BH // 2), interpolation=cv2.INTER_AREA)
    return cv2.resize(cv2.GaussianBlur(k, (0, 0), s / 2), (BW, BH), interpolation=cv2.INTER_LINEAR)
