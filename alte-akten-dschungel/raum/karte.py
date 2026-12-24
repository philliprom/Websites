"""Reliefkarte von Südamerika mit Peru (Umrisse und Flüsse: Natural Earth, gemeinfrei; Berge und Wald frei gerechnet, vereinfacht).

  karte.py <karte|karte_nah> <breite> <höhe> <proben> [ordner]     -> raum/bild/<name>.png und .json (Orte als Bildpunkte)
1 Einheit = 1 Grad."""
import json
import math
import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
import numpy as np
from mathutils import Vector
from mathutils.geometry import delaunay_2d_cdt
from mathutils import noise

import bau as B

ORTE = dict(lima=(-77.04, -12.05), pucallpa=(-74.55, -8.38), iquitos=(-73.25, -3.75), absturz=(-74.9, -9.6), peru=(-75.3, -9.0))
# Kammlinie der Anden (grob), Breite in Grad
ANDEN = np.array([(-72.5, 10.5), (-73.5, 7.5), (-75.2, 4.5), (-76.8, 1.5), (-78.6, -1.0), (-79.0, -4.0), (-78.4, -7.0), (-77.0, -9.5), (-75.4, -12.0), (-72.6, -14.6), (-69.6, -16.6), (-68.2, -19.5), (-67.6, -23.5), (-69.0, -28.0), (-70.0, -33.0), (-71.5, -40.0)])


def _hoehe(p):
    """Berghöhe 0…1 an den Punkten p (n, 2)."""
    a, b = ANDEN[:-1], ANDEN[1:]
    d = np.full(len(p), 1e9)
    for q, r in zip(a, b):
        v = r - q
        u = np.clip(((p - q) @ v) / (v @ v), 0, 1)
        d = np.minimum(d, np.hypot(*(p - q - u[:, None] * v).T))
    br = 1.9
    return np.clip(1 - (d / br) ** 2, 0, 1) ** 1.3


def _gebirge(ringe, name, m, h0):
    """Gelände über den Anden: feines Gitter, nur innerhalb des Landes, mit gefaltetem Rauschen."""
    x = np.arange(-83, -60, .055)
    y = np.arange(-27, 11, .055)
    X, Y = np.meshgrid(x, y)
    P = np.c_[X.ravel(), Y.ravel()]
    H = _hoehe(P)
    from vieleck import innen
    I = innen(P, ringe)
    H = H * I
    z = np.zeros(len(P))
    for k in np.nonzero(H > .02)[0]:
        q = Vector((P[k, 0] * 1.15, P[k, 1] * 1.15, 0))
        r = noise.ridged_multi_fractal(q, 1.0, 2.1, 7, 1.0, 2.0) * .5
        z[k] = H[k] * (.10 + .62 * r)
    n, mm = X.shape
    idx = np.arange(n * mm).reshape(n, mm)
    F = np.stack([idx[:-1, :-1], idx[:-1, 1:], idx[1:, 1:], idx[1:, :-1]], -1).reshape(-1, 4)
    voll = (H[F] > .02).all(1)
    F = F[voll]
    nutz, F2 = np.unique(F, return_inverse=True)
    v = np.c_[P[nutz], h0 + z[nutz] - .012]
    B.netz(name, v.tolist(), F2.reshape(-1, 4).tolist(), m, glatt=True)


def karte():
    d = json.load(open(os.path.join(B.HERE, "peru.json"), encoding="utf8"))
    B.leer([(0, .03), (.5, .10), (1, .16)], 1.0)
    k = B.Knoten("see", .5)
    k.setze("Roughness", k.bereich(k.rauschen(.5, 6, lokal=False), .4, .6, .30, .5))
    k.l.new(k.grau(k.re("MULTIPLY", k.bereich(k.rauschen(.12, 8, lokal=False), .35, .65, .6, 1.4), .016)), k.b.inputs["Base Color"])
    k.beule(k.rauschen(3.0, 8, lokal=False), .3, .05)
    B.netz("see", [(-140, -70, 0), (-20, -70, 0), (-20, 50, 0), (-140, 50, 0)], [(0, 1, 2, 3)], k.m)

    def boden(name, a, u, o):
        q = B.Knoten(name, .3)
        r = q.rauschen(1.1, 12, lokal=False)
        q.l.new(q.grau(q.re("MULTIPLY", q.bereich(r, .3, .7, u, o), a)), q.b.inputs["Base Color"])
        q.setze("Roughness", .85)
        q.beule(q.rauschen(9.0, 10, lokal=False), 1.0, .045)
        return q.m
    land, hell = boden("land", .13, .6, 1.4), boden("hell", .60, .72, 1.28)
    fels, felsh = boden("fels", .20, .6, 1.5), boden("felsh", .72, .7, 1.3)
    for a3, q in d["land"].items():
        peru = a3 == "PER"
        h = .20 if peru else .10
        for r in q["ringe"]:
            r = r[:-1] if r[0] == r[-1] else r
            if len(r) < 4:
                continue
            p = np.array(r, float)
            fl = .5 * np.sum(p[:, 0] * np.roll(p[:, 1], -1) - np.roll(p[:, 0], -1) * p[:, 1])
            t = np.roll(p, -1, 0) - np.roll(p, 1, 0)
            t /= np.maximum(np.hypot(*t.T), 1e-6)[:, None]
            p = p + np.c_[-t[:, 1], t[:, 0]] * (1 if fl > 0 else -1) * .022
            n = len(p)
            vo, _, fo, *_r = delaunay_2d_cdt([Vector(q_) for q_ in p.tolist()], [(i, (i + 1) % n) for i in range(n)], [], 1, 1e-5)
            o = len(vo)
            v = [(q_[0], q_[1], h) for q_ in vo] + [(*q_, 0.0) for q_ in p.tolist()] + [(*q_, h) for q_ in p.tolist()]
            f = []
            for q_ in fo:
                a, b_, e_ = (vo[i] for i in q_[:3])
                f.append(tuple(q_) if (b_[0] - a[0]) * (e_[1] - a[1]) - (b_[1] - a[1]) * (e_[0] - a[0]) > 0 else tuple(q_)[::-1])
            for i in range(n):
                j = (i + 1) % n
                f.append((o + i, o + j, o + n + j, o + n + i) if fl > 0 else (o + j, o + i, o + n + i, o + n + j))
            B.netz("land", v, f, hell if peru else land)
        if a3 in ("PER", "ECU", "COL", "BOL", "CHL", "ARG", "VEN"):
            _gebirge(q["ringe"], "berge" + a3, felsh if peru else fels, h)
    # Flüsse als flache, glänzende Bänder
    w = B.mat("wasser", .015, .12)
    from vieleck import innen
    peru = d["land"]["PER"]["ringe"]
    for q in d["fluss"]:
        p = np.array(q["p"], float)
        if len(p) < 3:
            continue
        br = {1: .085, 2: .075, 3: .06, 4: .05, 5: .042, 6: .036}.get(int(q["rang"]), .028)
        t = np.gradient(p, axis=0)
        t /= np.maximum(np.hypot(*t.T), 1e-6)[:, None]
        nn = np.c_[-t[:, 1], t[:, 0]] * br / 2
        z = np.where(innen(p, peru), .206, .106)
        v = np.r_[np.c_[p + nn, z], np.c_[p - nn, z]]
        n = len(p)
        B.netz("fluss", v.tolist(), [(i, i + n, i + 1 + n, i + 1) for i in range(n - 1)], w)
    B.lampe((-104, 6, 15), (-74, -9, 0), 21000, 5).visible_glossy = False
    B.lampe((-50, -22, 34), (-72, -9, 0), 5200, 24).visible_glossy = False


def main():
    name, b, h, n = sys.argv[1], *(int(q) for q in sys.argv[2:5])
    ziel = sys.argv[5] if len(sys.argv) > 5 else os.path.join(B.HERE, "bild")
    os.makedirs(ziel, exist_ok=True)
    t = time.time()
    karte()
    if name == "karte":
        B.kamera((-73.0, -34.5, 41), (-73.0, -9.2, 0), 47)
    else:
        B.kamera((-75.6, -19.2, 13.8), (-75.6, -9.9, 0), 46)
    r = bpy.context.scene.render
    r.resolution_x, r.resolution_y, r.resolution_percentage = b, h, 100
    bpy.context.view_layer.update()
    json.dump({k: B.punkt2d((*p, .24)) for k, p in ORTE.items()}, open(f"{ziel}/{name}.json", "w"))
    t1 = time.time()
    B.rendern(f"{ziel}/{name}.png", b, h, n, int(os.environ.get("FAEDEN", 0)))
    print(name, f"bauen {t1 - t:.1f} s, rechnen {time.time() - t1:.1f} s", flush=True)


if __name__ == "__main__":
    main()
