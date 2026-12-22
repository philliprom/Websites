"""Bewegung in den gezeichneten Szenen (Rückmeldung 22.12.: „der Hintergrund ist zu langweilig, mehr Animation“).

Jede Szene bekommt Ebenen, die sich bewegen. Alles liegt in Szenen-Koordinaten (1920×1080) und wird mit demselben
Ausschnitt wie die Kamerafahrt ins 16:9-Feld gebracht; Nah-Einstellungen zeigen die Bewegung also vergrößert.
  smog     zwei Smog-Ebenen, die verschieden schnell ziehen (Tiefe), dazu dunkle Schwaden, die schnell vorne vorbeiziehen
  rauch    Rauch, der aus Schornsteinen aufsteigt und mit dem Wind abknickt (Inversion: staut sich unter dem Deckel)
  flocken  Rußflocken (dunkel) und Glut-/Staubteilchen (hell), die treiben
  lichter  Laternen, Fackel, Sonne, Bühne, Scheinwerfer: flackern und leuchten auf jeder Kick auf
  Extras   Funken der Fackel, Blasen im Labor, vorbeitreibende Tropfen, Smog durchs Fenster, Lichtschimmer auf Papier
"""
import math
import zlib

import numpy as np
from PIL import Image

import szenen as SZ

W, H = SZ.W, SZ.H
PW, PH = 1080, 608
ROT_HELL = np.array([214, 50, 44], np.float32)
ROT_FERN = np.array([190, 34, 30], np.float32)
RAUCH = np.array([34, 4, 5], np.float32)
RUSS = np.array([24, 2, 3], np.float32)
GLUT = np.array([255, 150, 120], np.float32)
LICHT = np.array([255, 112, 92], np.float32)


def _gasse_lampen():
    out = []
    for u in (0.25, 0.5, 0.68, 0.8):
        for s in (-1, 1):
            k = (1 - u) ** 1.4
            out.append((960 + s * 920 * k, 465 + 230 * k, (60 * (1 - u) + 10) * 2.6, 0.30))
    return out


FACKEL = (760 + 23 * 3.6, 900 - 126 * 3.6)
_STRASSE = dict(smog=(0.24, 0.20), flocken=70,
                lichter=_gasse_lampen() + [(912, 680, 80, 0.45), (1008, 680, 80, 0.45)])
_DECKEL = dict(smog=(0.10, 0.10), vorbei=False, flocken=50, rauch=[(x, 860, 34) for x in np.linspace(120, 1800, 12)], deckel=330)
ANIM = {
    "nebel": dict(smog=(0.34, 0.26), flocken=80, lichter=[(420, 430, 150, 0.55), (1500, 380, 120, 0.55)]),
    "skyline": dict(smog=(0.24, 0.18), flocken=70, lichter=[(1380, 300, 230, 0.35)]),
    "skyline_dicht": dict(smog=(0.34, 0.26), flocken=80),
    "schornsteine": dict(smog=(0.18, 0.12), flocken=110, lichter=[(1500, 240, 170, 0.28)],
                         rauch=[(375, 470, 46), (945, 470, 46), (1495, 470, 46)]),
    "kraftwerk": dict(smog=(0.16, 0.12), flocken=100,
                      rauch=[(680, 112, 30), (860, 112, 30), (1140, 112, 30), (1320, 112, 30)]),
    "deckel": _DECKEL,
    "deckel_nah": _DECKEL,
    "strasse": _STRASSE,
    "polizei": dict(_STRASSE, lichter=_STRASSE["lichter"] + [(FACKEL[0], FACKEL[1], 230, 0.85)], funken=FACKEL),
    "zimmer": dict(fenster=True, flocken=40, lichter=[(1400, 470, 360, 0.22)]),
    "theater": dict(smog=(0.10, 0.08), staub=60, lichter=[(960, 470, 480, 0.28)]),
    "menge": dict(smog=(0.30, 0.24), flocken=80),
    "klar": dict(smog=(0.22, 0.16), abzug=True, flocken=30, lichter=[(1380, 300, 300, 0.45)]),
    "raster": dict(staub=30),
    "bericht": dict(staub=40, glanz=True),
    "labor": dict(staub=30, blasen=[(420, 1.0), (700, 0.8), (1250, 1.1), (1500, 0.75)], lichter=[(960, 420, 480, 0.22)]),
    "tropfen": dict(tropfen=26),
    "parlament": dict(smog=(0.24, 0.18), flocken=70, lichter=[(1500, 240, 300, 0.35)]),
    "mappe": dict(smog=(0.10, 0.08), vorbei=False, staub=30),
}

_C = {}


def _cache(key, fn):
    if key not in _C:
        _C[key] = fn()
    return _C[key]


def _glatt(x, a, b):
    u = np.clip((x - a) / (b - a), 0, 1)
    return u * u * (3 - 2 * u)


def _ausschnitt(feld, box, skala, versatz=(0.0, 0.0)):
    """Feld (float, Szene / skala) im Ausschnitt `box` (Szenen-Pixel), um versatz verschoben, auf Feldgröße."""
    x0, y0, x1, y1 = box
    fh, fw = feld.shape
    dx = min(max(versatz[0], -x0), fw * skala - x1)          # PIL verlangt einen Ausschnitt innerhalb des Felds
    dy = min(max(versatz[1], -y0), fh * skala - y1)
    im = Image.fromarray(feld, mode="F")
    b = ((x0 + dx) / skala, (y0 + dy) / skala, (x1 + dx) / skala, (y1 + dy) / skala)
    return np.asarray(im.resize((PW, PH), Image.BILINEAR, box=b), dtype=np.float32)


# ------------------------------------------------------------------ Smog
def _smog_textur(nr):
    def mach():
        t = SZ.wolke(H // 2, (W + 1400) // 2, 95 if nr else 150, 400 + nr, 4)
        return _glatt(t, 0.35, 0.9).astype(np.float32)
    return _cache(("smog", nr), mach)


def _smog(arr, cfg, box, t_rel):
    fern, nah = cfg["smog"]
    abzug = cfg.get("abzug")
    for nr, (st, v, farbe) in enumerate(((fern, 40.0, ROT_FERN), (nah, 110.0, ROT_HELL))):
        if st <= 0:
            continue
        start = 300
        if abzug:                                   # „Der Smog zieht ab“: schnell nach rechts, wird dünner
            v, st, start = -170.0, st * max(0.0, 1 - t_rel / 3.2), 1100
            if st <= 0.01:
                continue
        a = _ausschnitt(_smog_textur(nr), box, 2, (start + v * t_rel, 0)) * st
        arr *= 1 - a[..., None]
        arr += a[..., None] * farbe
    if not abzug and cfg.get("vorbei", True):       # dunkle Schwade, die schnell vorne durchs Bild zieht
        a = _ausschnitt(_vorbei_textur(), box, 2, (500 + 320 * t_rel, 0)) * 0.34
        arr *= 1 - a[..., None]
        arr += a[..., None] * RAUCH
    return arr


def _vorbei_textur():
    def mach():
        t = SZ.wolke(H // 2, (W + 3400) // 2, 230, 901, 3)
        return _glatt(t, 0.56, 0.93).astype(np.float32)
    return _cache("vorbei", mach)


def _fenster(arr, box, t_rel):
    """Zimmer: Smog dringt durchs Fenster herein (zieht vom Fenster nach links in den Raum)."""
    def maske():
        y, x = np.mgrid[:H // 2, :W // 2] * 2.0
        m = np.exp(-((x - 1150) / 650.0) ** 2) * np.exp(-((y - 470) / 330.0) ** 2) * (x < 1420)
        return m.astype(np.float32)
    m = _cache("fenster", maske)
    tex = _smog_textur(1)
    k = int((300 + 90 * t_rel) / 2)
    feld = tex[:, k:k + W // 2] * m
    a = _ausschnitt(np.ascontiguousarray(feld), box, 2) * 0.55
    arr *= 1 - a[..., None]
    arr += a[..., None] * ROT_HELL
    return arr


# ------------------------------------------------------------------ Rauch
def _rauch_maske(name, cfg):
    def mach():
        y, x = np.mgrid[:H // 2, :W // 2] * 2.0
        m = np.zeros(x.shape, np.float32)
        deckel = cfg.get("deckel")
        for xc, y_oben, b0 in cfg["rauch"]:
            hoehe = np.clip(y_oben - y, 0, None)
            breite = b0 + 0.42 * hoehe
            mitte = xc + 0.22 * hoehe                       # Wind: Rauch knickt nach rechts ab
            spalte = np.exp(-((x - mitte) / breite) ** 2) * (y < y_oben) * _glatt(hoehe, 0, 60)
            if deckel is None:
                spalte = spalte * (1 - _glatt(hoehe, 280, y_oben + 40))
            else:
                spalte = spalte * (y > deckel - 10)
            m = np.maximum(m, spalte)
        if cfg.get("deckel") is not None:                  # unter dem Deckel staut sich der Rauch zu einer Schicht
            band = np.exp(-((y - (cfg["deckel"] + 55)) / 50.0) ** 2)
            m = np.maximum(m, 0.8 * band)
        return m.astype(np.float32)
    return _cache(("rauchmaske", name), mach)


def _rauch_textur():
    def mach():
        return _glatt(SZ.wolke((H + 1400) // 2, W // 2, 60, 777, 4), 0.25, 0.85).astype(np.float32)
    return _cache("rauchtex", mach)


def _rauch(arr, name, cfg, box, t_rel):
    m = _rauch_maske(name, cfg)
    tex = _rauch_textur()
    k = int((700 - 55 * t_rel) / 2) if cfg.get("deckel") is None else int((700 - 32 * t_rel) / 2)
    k = max(0, k)
    feld = tex[k:k + H // 2] * m
    a = _ausschnitt(np.ascontiguousarray(feld), box, 2) * 0.62
    arr *= 1 - a[..., None]
    arr += a[..., None] * RAUCH
    return arr


# ------------------------------------------------------------------ Lichter
def _licht_karte(x, y, r):
    def mach():
        yy, xx = np.mgrid[:H // 4, :W // 4] * 4.0
        return np.exp(-((xx - x) ** 2 + (yy - y) ** 2) / (r * r)).astype(np.float32)
    return _cache(("licht", round(x), round(y), round(r)), mach)


def _flackern(t, k):
    return (0.78 + 0.10 * math.sin(t * 7.3 + k * 1.7) + 0.07 * math.sin(t * 13.1 + k * 2.9)
            + 0.05 * math.sin(t * 23.7 + k * 0.7))


def _lichter(arr, cfg, box, t, puls):
    summe = None
    for k, (x, y, r, st) in enumerate(cfg["lichter"]):
        i = st * (_flackern(t, k) + 0.75 * puls)
        f = _licht_karte(x, y, r) * i
        summe = f if summe is None else summe + f
    if summe is not None:
        a = _ausschnitt(summe, box, 4)
        arr += a[..., None] * LICHT * 0.55
    return arr


# ------------------------------------------------------------------ Teilchen
_SPRITES = {}


def _sprite(r):
    r = max(1, int(round(r)))
    if r not in _SPRITES:
        y, x = np.mgrid[-2 * r:2 * r + 1, -2 * r:2 * r + 1]
        _SPRITES[r] = np.exp(-(x * x + y * y) / (r * r)).astype(np.float32)
    return _SPRITES[r]


def _tupf(arr, px, py, r, alpha, farbe, hell):
    g = _sprite(r)
    h = g.shape[0] // 2
    x0, y0 = int(px) - h, int(py) - h
    xa, ya = max(0, x0), max(0, y0)
    xb, yb = min(PW, x0 + g.shape[1]), min(PH, y0 + g.shape[0])
    if xa >= xb or ya >= yb:
        return
    s = g[ya - y0:yb - y0, xa - x0:xb - x0, None] * alpha
    if hell:
        arr[ya:yb, xa:xb] += s * farbe
    else:
        arr[ya:yb, xa:xb] = arr[ya:yb, xa:xb] * (1 - s) + s * farbe


def _teilchen(name, n, art):
    def mach():
        rng = np.random.default_rng(zlib.crc32(f"{name}/{art}".encode()))   # gleich in allen Render-Prozessen
        return dict(x=rng.uniform(0, W, n), y=rng.uniform(0, H, n), vx=rng.uniform(-75, -25, n),
                    vy=rng.uniform(-6, 22, n), r=rng.uniform(1.6, 4.6, n), ph=rng.uniform(0, 6.3, n),
                    am=rng.uniform(5, 22, n), hell=rng.random(n) < (0.3 if art == "flocken" else 0.9),
                    a=rng.uniform(0.35, 0.8, n))
    return _cache(("teilchen", name, art), mach)


def _streuen(arr, name, n, art, box, t, puls):
    p = _teilchen(name, n, art)
    x0, y0, x1, y1 = box
    sx, sy = PW / (x1 - x0), PH / (y1 - y0)
    x = (p["x"] + p["vx"] * t + p["am"] * np.sin(1.3 * t + p["ph"])) % (W + 120) - 60
    y = (p["y"] + p["vy"] * t + 0.6 * p["am"] * np.cos(0.9 * t + p["ph"])) % (H + 120) - 60
    px, py = (x - x0) * sx, (y - y0) * sy
    for k in np.nonzero((px > -20) & (px < PW + 20) & (py > -20) & (py < PH + 20))[0]:
        if p["hell"][k]:
            _tupf(arr, px[k], py[k], p["r"][k] * sx * 0.8, p["a"][k] * (0.55 + 0.45 * puls), GLUT, True)
        else:
            _tupf(arr, px[k], py[k], p["r"][k] * sx, p["a"][k], RUSS, False)


def _funken(arr, quelle, box, t):
    x0, y0, x1, y1 = box
    sx, sy = PW / (x1 - x0), PH / (y1 - y0)
    rng = np.random.default_rng(55)
    n = 36
    per = rng.uniform(0.7, 1.3, n)
    ph = rng.uniform(0, 1.3, n)
    vx, vy = rng.uniform(-90, 90, n), rng.uniform(-260, -140, n)
    for k in range(n):
        alter = (t + ph[k]) % per[k]
        x = quelle[0] + vx[k] * alter
        y = quelle[1] + vy[k] * alter + 0.5 * 220 * alter * alter
        _tupf(arr, (x - x0) * sx, (y - y0) * sy, 2.2 * sx, 0.9 * (1 - alter / per[k]), GLUT, True)


def _blasen(arr, kolben, box, t):
    x0, y0, x1, y1 = box
    sx, sy = PW / (x1 - x0), PH / (y1 - y0)
    rng = np.random.default_rng(66)
    for j, (xk, s) in enumerate(kolben):
        for k in range(7):
            per = rng.uniform(1.6, 2.6)
            alter = (t + rng.uniform(0, per)) % per
            u = alter / per
            y_unten, y_oben = 752, 520 - 160 * s + 10
            y = y_unten - u * (y_unten - y_oben)
            breite = (100 * s) * (1 - _glatt(np.array(y_unten - y), 0, 90)) + 14 * s
            x = xk + float(breite) * 0.6 * math.sin(k * 2.1 + 3 * u)
            _tupf(arr, (x - x0) * sx, (y - y0) * sy, (2.5 + k % 3) * sx, 0.75 * (1 - u * 0.6), GLUT, True)


def _tropfen(arr, n, box, t):
    """Große Tropfen, die langsam vorbeitreiben (Bokeh), mit hellem Rand."""
    x0, y0, x1, y1 = box
    sx, sy = PW / (x1 - x0), PH / (y1 - y0)
    rng = np.random.default_rng(77)
    bx, by = rng.uniform(0, W, n), rng.uniform(0, H, n)
    vx, vy = rng.uniform(-40, -10, n), rng.uniform(15, 45, n)
    rr = rng.uniform(18, 60, n)
    for k in range(n):
        x = (bx[k] + vx[k] * t) % (W + 200) - 100
        y = (by[k] + vy[k] * t) % (H + 200) - 100
        a = 0.22 + 0.18 * math.sin(2.1 * t + k)
        _tupf(arr, (x - x0) * sx, (y - y0) * sy, rr[k] * sx, a, GLUT, True)


def _glanz(arr, box, t):
    """Lichtschimmer, der schräg über das Papier wandert (alle 2,4 s)."""
    x0, y0, x1, y1 = box
    sx = PW / (x1 - x0)
    u = (t % 2.4) / 2.4
    lage = -400 + u * (W + 800)
    yy, xx = np.mgrid[:PH, :PW]
    x_szene = x0 + xx / sx + 0.5 * (y0 + yy / sx)
    band = np.exp(-((x_szene - lage) / 90.0) ** 2).astype(np.float32) * 0.16
    arr += band[..., None] * np.array([255, 170, 150], np.float32)


# ------------------------------------------------------------------ alles zusammen
def anwenden(arr, name, box, t, t_rel, puls):
    """arr: Feld (PH×PW×3, float32) nach der Kamerafahrt; box: Ausschnitt in Szenen-Pixeln; puls 0..1 (Kick)."""
    cfg = ANIM.get(name)
    if not cfg:
        return arr
    if "rauch" in cfg:
        arr = _rauch(arr, name, cfg, box, t_rel)
    if "smog" in cfg:
        arr = _smog(arr, cfg, box, t_rel)
    if cfg.get("fenster"):
        arr = _fenster(arr, box, t_rel)
    if "lichter" in cfg:
        arr = _lichter(arr, cfg, box, t, puls)
    if "flocken" in cfg:
        _streuen(arr, name, cfg["flocken"], "flocken", box, t, puls)
    if "staub" in cfg:
        _streuen(arr, name, cfg["staub"], "staub", box, t, puls)
    if "funken" in cfg:
        _funken(arr, cfg["funken"], box, t)
    if "blasen" in cfg:
        _blasen(arr, cfg["blasen"], box, t)
    if "tropfen" in cfg:
        _tropfen(arr, cfg["tropfen"], box, t)
    if cfg.get("glanz"):
        _glanz(arr, box, t)
    return arr
