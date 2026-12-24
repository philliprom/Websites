"""Animierte Einstellungen für ALTE AKTEN · Fall 06: 3D-Filme mit durchsichtigem Grund (raum/film) vor gerechnetem Himmel und Wald.

sturz: senkrechter Blick nach unten, das Blätterdach dreht sich und kommt endlos näher, Wolken rauschen vorbei, davor fällt die Sitzreihe.
kopfueber: dieselbe Reihe von der Seite, Wolken jagen nach oben.   weit: winzige Reihe im riesigen Himmel.
flug: Maschine im Gewitter.   bruch: sie zerbricht (Feuer, Rauch, Funken an den Rissen).   suche: Flugzeug kreist über dem Blätterdach.
Jede Funktion bekommt (Einstellung, Zeit, Anteil 0…1, Kamera, video) und gibt das Bild als Helligkeit zurück."""
import functools
import glob
import json
import math
import os

import cv2
import numpy as np

import wirkung as W

HERE = os.path.dirname(os.path.abspath(__file__))
BW, BH = 1080, 1920
FILM = os.environ.get("FILM", os.path.join(HERE, "raum", "film"))
KURVE = dict(oben=(1.05, .92), seite=(1.15, .92), kopf=(1.55, .80), flug=(1.35, .86), bruch=(1.35, .86), suche=(1.3, .9))      # Verstärkung, Gamma je Film
clip01, ease_out, ease_io = W.clip01, W.ease_out, W.ease_io
_BILD = {}


@functools.lru_cache(None)
def _vorhanden(name):
    return sorted(int(p[-7:-4]) for p in glob.glob(os.path.join(FILM, name + "_[0-9][0-9][0-9].png")) if os.path.getsize(p))


def film(name, k):
    """Bild k eines 3D-Films: (Helligkeit mal Deckkraft, Deckkraft). Fehlt es noch, das nächstgelegene."""
    da = _vorhanden(name)
    k = min(da, key=lambda q: abs(q - k))
    if (name, k) not in _BILD:
        if len(_BILD) > 6:
            _BILD.pop(next(iter(_BILD)))
        im = cv2.imread(os.path.join(FILM, f"{name}_{k:03d}.png"), cv2.IMREAD_UNCHANGED).astype(np.float32) / 255.0
        a, g = KURVE[name]
        l_ = np.clip((im[..., :3] @ np.array([.16, .52, .32], np.float32)) * a, 0, 1.15) ** g
        _BILD[(name, k)] = l_ * im[..., 3], im[..., 3], k
    return _BILD[(name, k)]


def einsetzen(L, stueck, x, y, breite, dreh=0.0, hell=1.0, deck=1.0):
    """Film ins Bild setzen: Mitte (x, y) und Breite in Pixeln, dreh in Grad."""
    q, a = stueck[:2]
    h, w = a.shape
    s = breite / w
    if s < .6:
        w2, h2 = max(2, int(round(breite))), max(2, int(round(h * s)))
        q, a = cv2.resize(q, (w2, h2), interpolation=cv2.INTER_AREA), cv2.resize(a, (w2, h2), interpolation=cv2.INTER_AREA)
        h, w, s = h2, w2, breite / w2
    c, n = s * math.cos(math.radians(dreh)), s * math.sin(math.radians(dreh))
    M = np.float32([[c, -n, x - c * w / 2 + n * h / 2], [n, c, y - n * w / 2 - c * h / 2]])
    A = cv2.warpAffine(a, M, (BW, BH), flags=cv2.INTER_LINEAR) * deck
    return L * (1 - A) + cv2.warpAffine(q, M, (BW, BH), flags=cv2.INTER_LINEAR) * hell * deck


# ---------------------------------------------------------------- Blätterdach
@functools.lru_cache(1)
def _dach():
    """Blätterdach als nahtlose Kachel (gespiegelt 2048×2048) in zwei Auflösungen, Helligkeit gleichmäßig gemacht."""
    p = os.path.join(HERE, "bilder", "fertig", "dach.jpg")
    im = cv2.imread(p, cv2.IMREAD_COLOR).astype(np.float32) @ np.array([.16, .52, .32], np.float32) / 255.0
    n = min(im.shape)
    im = cv2.resize(im[(im.shape[0] - n) // 2:(im.shape[0] + n) // 2, (im.shape[1] - n) // 2:(im.shape[1] + n) // 2], (1024, 1024), interpolation=cv2.INTER_AREA)
    im = im / (cv2.GaussianBlur(im, (0, 0), 90) + .02)
    a, b = np.percentile(im, 1), np.percentile(im, 99.5)
    im = np.clip((im - a) / (b - a), 0, 1.1) ** 1.25
    im = im * (.24 / im.mean())
    k = np.block([[im, im[:, ::-1]], [im[::-1], im[::-1, ::-1]]]).astype(np.float32)
    fertig = lambda q: np.pad(q, ((0, 2), (0, 2)), mode="wrap")
    return fertig(k), fertig(cv2.resize(k, (1024, 1024), interpolation=cv2.INTER_AREA)), float(im.mean())


def _raster(st):
    x = ((np.arange(BW // st, dtype=np.float32) + .5) * st - BW / 2) / BW
    y = ((np.arange(BH // st, dtype=np.float32) + .5) * st - BH / 2) / BW
    return np.meshgrid(x, y)


_R = {}


def _kachel(T, x, y, tile):
    """Kachel (Breite tile = eine ungespiegelte Kachel) an den Weltpunkten x, y."""
    n = T.shape[0] - 2
    return cv2.remap(T, np.mod(x / (2 * tile), 1.0).astype(np.float32) * n, np.mod(y / (2 * tile), 1.0).astype(np.float32) * n, cv2.INTER_LINEAR)


def unten(b, w, mx=0.0, my=0.0, ox=0.0, oy=0.0, st=2):
    """Senkrecht nach unten: b = sichtbare Breite in Metern, w = Drehung (Bogenmaß), (mx, my) Drehpunkt in Bildbreiten.
    Zwei Größenstufen desselben Waldes blenden ineinander, so nimmt der Sturz kein Ende."""
    if st not in _R:
        _R[st] = _raster(st)
    X, Y = _R[st]
    T, T2, m = _dach()
    c, s = math.cos(w), math.sin(w)
    x, y = (c * (X - mx) - s * (Y - my)) * b + ox, (s * (X - mx) + c * (Y - my)) * b + oy
    q = math.log2(900.0 / b)
    k = math.floor(q)
    f = q - k

    def stufe(k, T):
        a = 1.1 * k
        ca, sa = math.cos(a), math.sin(a)
        return _kachel(T, ca * x - sa * y + 317.0 * k, sa * x + ca * y - 173.0 * k, 900.0 / 2 ** k)
    f = ease_io(f)
    L = stufe(k, T) * (1 - f) + stufe(k + 1, T2) * f
    return (L - m) / math.sqrt(f * f + (1 - f) ** 2) + m


def wolken(L, d, w, seed, hell=.62, dicht=.52, mx=0.0, my=0.0, st=2):
    """Wolkenschicht d Meter unter der Kamera: kommt näher, reißt auf und rauscht vorbei."""
    if d <= 4 or d > 1700:
        return L
    X, Y = _R[st]
    b = .80 * d
    c, s = math.cos(w), math.sin(w)
    x, y = (c * (X - mx) - s * (Y - my)) * b, (s * (X - mx) + c * (Y - my)) * b
    n = .66 * W._hol(920 + seed, x * .26 + 40 * seed, y * .26) + .34 * W._hol(930 + seed, x * .85, y * .85 + 17 * seed)
    a = np.clip((n - dicht) * 3.6, 0, 1) * min(1.0, (1700 - d) / 700) * min(1.0, (d - 4) / 60)
    return L * (1 - .92 * a) + hell * (.45 + .9 * (n - dicht).clip(0, 1)) * a


def _gross(L):
    return cv2.resize(L.astype(np.float32), (BW, BH), interpolation=cv2.INTER_CUBIC) if L.shape[1] != BW else L


def _mix(a, u):
    return a[0] + (a[1] - a[0]) * u if isinstance(a, (tuple, list)) else a


def _strahlenkranz(L, t, n=54, staerke=.55, mx=0.0, my=0.0, seed=71):
    """Regen und Dunstfetzen schießen aus der Bildmitte nach außen: der Blick folgt dem Fall."""
    if staerke <= 0:
        return L
    r = np.random.default_rng(seed)
    k = np.zeros((BH // 2, BW // 2), np.float32)
    ox, oy = BW / 2 + mx * BW, BH / 2 + my * BW
    for i in range(n):
        T, ph, a, h = r.uniform(.24, .60), r.random(), r.uniform(0, 6.28), r.uniform(.15, .6)
        u = (t / T + ph) % 1.0
        r0, r1 = 90 + 1500 * max(0, u - .07) ** 1.9, 90 + 1500 * u ** 1.9
        p, q = ((ox + math.cos(a) * z, oy + math.sin(a) * z) for z in (r0, r1))
        cv2.line(k, (int(p[0] * 4), int(p[1] * 4)), (int(q[0] * 4), int(q[1] * 4)), float(h * min(1, u * 3)), 1 if u < .6 else 2, cv2.LINE_AA, 3)
    return L + staerke * cv2.resize(cv2.GaussianBlur(k, (0, 0), .8), (BW, BH), interpolation=cv2.INTER_LINEAR)


def verwischen(L, mx, my, zoom, dreh, k=5):
    """Bewegungsunschärfe einer Belichtung: zoom = ln(Breite vorher / nachher), dreh = Winkel vorher minus nachher (Bogenmaß).
    2^k Zwischenlagen entlang der Bahn, durch wiederholtes Mitteln in nur k Schritten: keine Stufen, kein Strickmuster."""
    h, w = L.shape
    cx, cy = w / 2 + mx * w, h / 2 + my * w
    weite = math.hypot(zoom, dreh) * math.hypot(w, h) / 2               # weitester Weg am Bildrand in Pixeln
    if weite < 1.2:
        return L
    k = min(k, max(1, math.ceil(math.log2(weite / 1.2))))
    L = L.astype(np.float32)
    for j in range(k):
        d = 2.0 ** (j - k)
        g, a = math.exp(zoom * d), dreh * d
        c, s_ = g * math.cos(a), g * math.sin(a)
        M = np.float32([[c, -s_, cx - c * cx + s_ * cy], [s_, c, cy - s_ * cx - c * cy]])
        L = .5 * (L + cv2.warpAffine(L, M, (w, h), flags=cv2.INTER_LINEAR | cv2.WARP_INVERSE_MAP, borderMode=cv2.BORDER_REFLECT_101))
    return L


def _wackeln(t, a=1.0):
    return a * (.012 * math.sin(7.1 * t) + .008 * math.sin(13.7 * t + 1)), a * (.010 * math.sin(8.3 * t + 2) + .008 * math.sin(15.1 * t))


def _blitzkraft(s, t):
    fx = s.get("fx", {})
    return max([W.blitzhell(t - q[0]) * q[-1] for q in tuple(fx.get("blitze", ())) + tuple(fx.get("leuchten", ()))] + [0.0])


def _filmbild(e, s, t):
    n, ab, tempo = e["film"]
    return film(n, int(round(ab + (t - s["t0"]) * 30 * tempo)))


def sturz(s, t, u, f, V):
    e = s["sturz"]
    b0, b1 = e.get("breite", (1500, 520))
    w0, w1 = (math.radians(q) for q in e.get("dreh", (0, 90)))
    mx, my = _wackeln(t, e.get("wackeln", 1.0))
    my += e.get("my", -.06)
    dauer = max(.1, s["t1"] - s["t0"])
    lage = lambda q: (b0 * (b1 / b0) ** q, w0 + (w1 - w0) * q)
    b, w = lage(u)
    b_, w_ = lage(u - e.get("belichtung", .024) / dauer)
    L = verwischen(unten(b, w, mx, my, e.get("ox", 0), e.get("oy", 0)), mx, my, math.log(b_ / b), w_ - w)
    hoch = clip01(math.log(max(b, 60) / 60) / math.log(1900 / 60))
    L = L * (1 - .34 * hoch) + .085 * hoch
    for j, (d0, tempo, dicht) in enumerate(e.get("wolken", ((900, 1100, .50), (1500, 1100, .56)))):
        L = wolken(L, d0 - tempo * (t - s["t0"]), w * (1 + .1 * j), j + e.get("wseed", 0), e.get("whell", .55), dicht, mx, my)
    L = _gross(L)
    if e.get("film"):
        x, y = e.get("ort", (.5, .44))
        g = _mix(e.get("gross", 1.02), u) * f["z"]
        L = einsetzen(L, _filmbild(e, s, t), (x + 1.4 * mx) * BW, y * BH + 1.4 * (my + .06) * BW, g * BW, e.get("kipp", 0), 1 + 1.3 * _blitzkraft(s, t))
    return _strahlenkranz(L, t, staerke=e.get("kranz", .55), mx=mx, my=my, seed=71 + e.get("wseed", 0))


def kopfueber(s, t, u, f, V):
    """Hintergrund: Bild mit Horizont (gedreht) oder Wolken; Dunst jagt senkrecht nach oben."""
    e = s["kopf"]
    d0, d1 = e.get("dreh", (-10, 14))
    g = dict(z=e.get("zoom", 1.45) * f["z"], x=.5, y=e.get("hoch", .5), dreh=d0 + (d1 - d0) * u)
    L = V.aufnahme(e["grund"], g)
    L = cv2.blur(L.astype(np.float32), (1, 25)) * e.get("hell", .9)
    k = _R.setdefault("k", np.meshgrid(np.arange(BW // 4, dtype=np.float32) * 4, np.arange(BH // 4, dtype=np.float32) * 4))
    n = .6 * W._hol(941, k[0] * .10, k[1] * .024 + t * 130) + .4 * W._hol(942, k[0] * .26, k[1] * .05 + t * 235)
    a = np.clip((n - .50) * 3.0, 0, 1)
    a = cv2.resize(a, (BW, BH), interpolation=cv2.INTER_CUBIC) * e.get("dunst", .55)
    L = L * (1 - .7 * a) + .46 * a
    x, y = e.get("ort", (.5, .43))
    mx, my = _wackeln(t, 1.0)
    L = einsetzen(L, _filmbild(e, s, t), (x + mx) * BW, (y + .6 * my) * BH, _mix(e.get("gross", 1.1), u) * BW * f["z"], e.get("kipp", 0) + 3 * math.sin(2.1 * t), 1 + 1.3 * _blitzkraft(s, t))
    n = .6 * W._hol(943, k[0] * .07 + 90, k[1] * .015 + t * 210) + .4 * W._hol(944, k[0] * .2, k[1] * .03 + t * 330)
    a = cv2.resize(np.clip((n - .60) * 3.2, 0, 1), (BW, BH), interpolation=cv2.INTER_CUBIC) * e.get("vorn", .42)
    return L * (1 - .75 * a) + .50 * a


def weit(s, t, u, f, V):
    """Die Sitzreihe als winziger Punkt vor dem riesigen Himmel."""
    e = s["weit"]
    L = V.aufnahme(e["grund"], f)
    x0, y0, x1, y1 = e.get("bahn", (.56, .28, .50, .46))
    g = e.get("gross", .12) * f["z"]
    x, y = x0 + (x1 - x0) * u, y0 + (y1 - y0) * u
    spur = np.exp(-((W._xx - x) / .004) ** 2) * np.clip((y - W._yy) / .30, 0, 1) * (W._yy < y) * np.exp(-np.maximum(y - W._yy, 0) / .10)
    return einsetzen(L + .16 * spur, _filmbild(e, s, t), x * BW, y * BH, g * BW, e.get("kipp", 0) + 40 * u, e.get("hell", 1.0) * (1 + 1.3 * _blitzkraft(s, t)))


# ---------------------------------------------------------------- Gewitterflug, Bruch
def _fetzen(L, t, seed, staerke, richtung=(-1, .22), gross=1.0, hell=.5, tempo=520):
    """Wolkenfetzen fliegen schräg vorbei."""
    k = _R.setdefault("k", np.meshgrid(np.arange(BW // 4, dtype=np.float32) * 4, np.arange(BH // 4, dtype=np.float32) * 4))
    sx, sy = -richtung[0] * tempo * t, -richtung[1] * tempo * t
    n = .62 * W._hol(950 + seed, (k[0] + sx) * .050 / gross, (k[1] + sy) * .075 / gross) + .38 * W._hol(955 + seed, (k[0] + 1.25 * sx) * .16 / gross, (k[1] + 1.25 * sy) * .22 / gross)
    a = cv2.resize(np.clip((n - .53) * 3.0, 0, 1), (BW, BH), interpolation=cv2.INTER_CUBIC) * staerke
    return L * (1 - .8 * a) + hell * (.5 + .8 * cv2.resize(n, (BW, BH), interpolation=cv2.INTER_LINEAR)) * a


def flug(s, t, u, f, V):
    e = s["flug"]
    L = V.aufnahme(e["grund"], f) * e.get("hell", .8)
    h = _blitzkraft(s, t)
    L = _fetzen(L, t, 0, .55, gross=1.6, hell=.30 + .5 * h, tempo=430)
    x, y = e.get("ort", (.5, .44))
    L = einsetzen(L, _filmbild(e, s, t), (x + .010 * math.sin(3.3 * t)) * BW, (y + .008 * math.sin(4.1 * t)) * BH, e.get("gross", 1.25) * f["z"] * BW, e.get("kipp", 0), .72 + 1.1 * h)
    return _fetzen(L, t, 2, e.get("vorn", .60), gross=2.3, hell=.30 + .6 * h, tempo=1150)


def bruch(s, t, u, f, V):
    e = s["bruch"]
    L = V.aufnahme(e["grund"], f) * e.get("hell", .8)
    h = _blitzkraft(s, t)
    L = _fetzen(L, t, 0, .50, gross=1.6, hell=.30 + .5 * h, tempo=330)
    q, a, k = _filmbild(e, s, t)
    x, y = e.get("ort", (.5, .44))
    g = e.get("gross", 1.25) * f["z"] * BW
    hh = g * a.shape[0] / a.shape[1]
    P = json.load(open(os.path.join(FILM, f"bruch_{k:03d}.json"))) if os.path.exists(os.path.join(FILM, f"bruch_{k:03d}.json")) else {}
    ort = {n: (x * BW + (p[0] - .5) * g, y * BH + (p[1] - .5) * hh, p[2]) for n, p in P.items()}
    d = max(0.0, k / 30 - .10)
    m = g / 32.0                                                    # ungefähr Pixel je Meter
    auf = ease_out(d / .35)
    if d > 0:
        for n, b in (("motor", 1.0), ("risshinten", .75)):          # Rauchfahnen hinter den Teilen
            if n in ort:
                L = W.rauch(L, t, ort[n][0], ort[n][1] + .5 * m, 1.6 * m * b * auf, 8.5 * m * b * auf + 4, .60 * auf, .34)
    L = einsetzen(L, (q, a), x * BW, y * BH, g, e.get("kipp", 0), .74 + 1.1 * h + .25 * math.exp(-d / .2) * (d > 0))
    if d > 0:
        L = L.astype(np.float32)
        for n, b in (("wurzel", 1.0), ("rissvorn", .8), ("risshinten", .8), ("motor", 1.3)):
            if n not in ort:
                continue
            X, Y, _ = ort[n]
            hof = np.exp(-(((W._xx * BW - X) ** 2 + (W._yy * BH - Y) ** 2) / (2 * (3.0 * m * b) ** 2)))
            L = (L + .34 * auf * b * (.7 + .5 * W._wabern(t, b)) * hof).astype(np.float32)
            for j, (dx, br, hoehe) in enumerate(((-.5, .55, 2.0), (.45, .60, 2.3), (0, .8, 3.1))):
                W.flamme(L, t, X + dx * m, Y + .5 * m, br * m * b * auf, hoehe * m * b * auf * (.8 + .4 * W._wabern(t, j)), j * 1.9 + b, .95)
        X, Y, _ = ort.get("rissvorn", (BW / 2, BH * .44, 0))
        L = W.funken(L, t, (X / BW, Y / BH), n=70, staerke=min(1.2, 1.5 * math.exp(-d / .8)), weite=1000)
        L = W.glut(L, t, X, Y, 3.2 * m, 6.5 * m, 60, staerke=.9 * auf)
        L = L + 1.1 * math.exp(-d / .07)
    return _fetzen(L, t, 2, e.get("vorn", .45), gross=2.3, hell=.30 + .6 * h, tempo=700)


# ---------------------------------------------------------------- Suche
SUCHE = dict(breite=430.0, bahn=(.5, .40, .33, .20))                     # sichtbare Breite (m); Kreisbahn: Mitte und Halbmesser in 0…1


def suche_ort(t, tempo=1.05, ph=.6, bahn=None):
    x, y, rx, ry = bahn or SUCHE["bahn"]
    a = -tempo * t + ph
    return x + rx * math.cos(a), y + ry * math.sin(a), math.degrees(math.atan2(-ry * math.cos(a) * BH, rx * math.sin(a) * BW))


def suche(s, t, u, f, V):
    """Lückenloses Blätterdach von oben, darüber kreist das Suchflugzeug mit seinem Schatten."""
    e = s["suche"]
    b = e.get("breite", SUCHE["breite"]) / f["z"]
    L = unten(b, .3 + .02 * t, 0, 0, 40 + 9 * t, 25 + 5 * t, st=1 if e.get("scharf", True) else 2)
    L = _gross(L) * 1.15
    x, y, w = suche_ort(t, ph=e.get("ph", .6), bahn=e.get("bahn"))
    g = e.get("gross", .30) * f["z"]
    q, a, _ = film("suche", 0)
    x, y = .5 + (x - .5) * f["z"], .44 + (y - .44) * f["z"]
    L = einsetzen(L, (q * 0, cv2.GaussianBlur(a, (0, 0), 9)), (x + .085) * BW, (y + .060) * BH, g * BW, w, 1, .78)
    return einsetzen(L, (q, a), x * BW, y * BH, g * BW, w, 1.1)
