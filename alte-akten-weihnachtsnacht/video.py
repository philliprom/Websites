"""Bildmischer für ALTE AKTEN · Fall 07 (1080×1920, 30 Bilder/s, bildschirmfüllend).

  vx/bin/python video.py <von> <bis>      -> build/frames/f_%05d.jpg
  vx/bin/python video.py bild <sek>…      -> build/probe_<sek>.jpg

Standbilder (KI-Bild mit geschätzter Tiefe, 3D-Modelle) bekommen eine Kamerafahrt durch die Tiefe. Verschwinden, Uhr, Dach, Schild und
Foto sind echte Animationen (szenen.py). Feuer, Rauch, Glut, Schnee, Nebel und Licht entstehen in wirkung.py. Gerechnet wird in
Helligkeit, am Ende färbt eine Kurve alles rot (schwarz – dunkelrot – rot – creme).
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
import szenen as Z  # noqa: E402
import wirkung as W  # noqa: E402

cv2.setNumThreads(1)
FPS = 30
BW, BH = 1080, 1920
UB, UH = 540, 960                       # Raster der Bewegungskarte (danach vergrößert)

clip01, ease_out, ease_io = G.clip01, G.ease_out, G.ease_io


# ---------------------------------------------------------------- Bildquellen
_Q = {}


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
    """PROBE=<ordner>: solange ein Bild noch gerechnet wird, platz.jpg und platz_t.png aus dem Ordner nehmen (nur für Probebilder)."""
    if not os.environ.get("PROBE") or os.path.exists(os.path.join(HERE, e["datei"])):
        return e
    return dict(datei=os.path.join(os.environ["PROBE"], "platz.jpg"), tiefe=os.path.join(os.environ["PROBE"], "platz_t.png"))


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
    """Bild (Helligkeit 0…1, 1080×1920) und Tiefe: ("naehe", 0…1) bei KI-Bildern."""
    if name in _Q:
        return _Q[name]
    if len(_Q) > 9:
        _Q.pop(next(iter(_Q)))
    e = _platzhalter(name, P.BILDER[name])
    skala = e.get("skala", 1.0)
    g, y0, h = _laden(e["datei"], skala)
    if e.get("ton"):                                                # gleiche Belichtung wie das Bild, aus dem es entstanden ist
        q = _platzhalter(e["ton"], P.BILDER[e["ton"]])
        g = _tonwert(g, _tonpar(_laden(q["datei"], q.get("skala", 1.0))[0], q.get("mitte", .17)))
    else:
        g = _tonwert(g, _tonpar(g, e.get("mitte", .17)))
    t = ("flach", None, 0)
    if e.get("tiefe"):
        D = cv2.imread(os.path.join(HERE, e["tiefe"]), cv2.IMREAD_GRAYSCALE).astype(np.float32) / 255.0
        D = D[int(D.shape[0] * y0 / h):, :] if y0 > 1 else D
        t = ("naehe", cv2.GaussianBlur(cv2.resize(D, (UB, UH), interpolation=cv2.INTER_AREA), (0, 0), 2.0), 0)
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


def _naehe(name, f):
    """Nähe 0…1 je Bildpunkt aus Sicht der Kamera (für den Nebel)."""
    art, K, _ = quelle(name)[1]
    if art != "naehe":
        return np.full((BH, BW), .5, np.float32)
    return aufnahme(name, f, statt=K)


def einstellung(s, t, i):
    f, u = kamera(s, t)
    e = P.BILDER[s["bild"]]
    fx = s.get("fx", {})
    V = sys.modules[__name__]
    if e.get("szene"):                                              # echte Animation: Verschwinden, Uhr, Dach, Schild, Foto
        L = getattr(Z, e["szene"])(s, t, u, f, V)
    else:
        name, statt = s["bild"], None
        if s.get("wechsel"):                                        # Leiter weg, Haus fängt Feuer
            statt = Z.mischen(name, s["wechsel"], t, V)
        elif "brennt" in fx:
            statt = W.brennen(quelle(name)[0], t, name, fx["brennt"])
        L = aufnahme(name, f, statt=statt)
    L = np.asarray(L, np.float32)
    ort = lambda x, y: G.schirm(f, x * BW, y * BH)
    if "nebel" in fx:
        L = W.nebel(L, _naehe(s["bild"], f), t, _mix(fx["nebel"], ease_io(u)))
    for x, y, b, h, dichte, schein in fx.get("rauch", ()):          # Orte im Bild 0…1, Größen in Pixeln bei Zoom 1
        L = W.rauch(L, t, *ort(x, y), b * f["z"], h * f["z"], dichte, schein)
    if "flammen" in fx:
        L = L.copy()
        for x, y, b, h, ph in fx["flammen"]:
            W.flamme(L, t, *ort(x, y), b * f["z"], h * f["z"] * (.80 + .42 * W._wabern(t, ph)), ph, .95)
    if "first" in fx and t < fx.get("first_bis", 1e9):              # Flammen schlagen aus dem Dach, auf Wunsch erst ab first_ab oder nur bis first_bis
        wuchs = ease_out((t - fx["first_ab"]) / .50) if "first_ab" in fx else 1.0
        linie, h = fx["first"]
        L = W.feuerwand(L, t, [ort(x, y) for x, y in linie], h * f["z"] * wuchs)
    for x, y, b, h, n in fx.get("glut", ()):
        L = W.glut(L, t, *ort(x, y), b * f["z"], h * f["z"], n)
    if "funken" in fx and t - s["t0"] < .55:                           # Funkenschlag am Anfang der Einstellung
        x, y = ort(*fx["funken"])
        L = W.funken(L, t, (x / BW, y / BH), n=70, staerke=1.15 * (1 - clip01((t - s["t0"]) / .55)) ** .6, weite=760)
    if "lampen" in fx:                                              # Scheinwerfer gehen aus
        L = W.lampen(L, t, [(*ort(x, y), r * f["z"]) for x, y, r in fx["lampen"]], fx["lampen_aus"])
    if "feuerlicht" in fx:                                          # Widerschein: das ganze Bild atmet mit dem Feuer
        L = L * (1 + fx["feuerlicht"] * 1.5 * (W._wabern(t, 1.3) - .5))
    if "unscharf" in fx:
        L = W.unscharf(L, _mix(fx["unscharf"], ease_io(u)))
    if "strahlen" in fx:
        L = W.strahlen(L, t, **fx["strahlen"])
    if "kaefer" in fx:
        L = W.kaefer(L, t, staerke=fx["kaefer"])
    if "dunst" in fx:
        L = W.dunst(L, t, fx["dunst"])
    if "staub" in fx:
        L = W.staub(L, t, staerke=fx["staub"])
    if "blaetter" in fx:
        L = W.blaetter(L, t, staerke=fx["blaetter"])
    if "schnee" in fx:
        L = W.schnee(L, t, staerke=fx["schnee"])
    if "leuchten" in fx:
        L = W.leuchten(L, t, fx["leuchten"])
    if "blitze" in fx:
        L = W.blitze(L, t, fx["blitze"])
    if "regen" in fx:
        L = W.regen(L, t, staerke=fx["regen"])
    if "tropfen" in fx:
        L = W.tropfen(L.astype(np.float32), t, n=int(150 * fx["tropfen"]))
    if "wind" in fx:
        L = W.wind(L, t, staerke=fx["wind"])
    if "flackern" in fx:                                            # Kabinenlicht setzt aus
        L = L * W.roehre(t, 5, fx["flackern"])
    if "lider" in fx:
        L = W.lider(L, t - s["t0"])
    if s.get("hell"):
        L = L * s["hell"]
    return L * (.93 + .17 * P.kick_puls(t)), f, u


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
