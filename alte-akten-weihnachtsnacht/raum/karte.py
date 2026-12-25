"""Reliefkarte der USA mit West Virginia (Umrisse: Natural Earth, gemeinfrei; Berge frei gerechnet, vereinfacht).

  karte.py <karte|karte_nah> <breite> <höhe> <proben> [ordner]     -> raum/bild/<name>.png und .json (Orte als Bildpunkte)
Flächentreue Kegelprojektion, 1 Einheit = 1 Breitengrad."""
import json
import math
import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
import numpy as np
from mathutils import Vector, noise
from mathutils.geometry import delaunay_2d_cdt

import bau as B
from vieleck import innen

_p1, _p2, _p0, _l0 = (math.radians(q) for q in (29.5, 45.5, 38.0, -90.0))
_n = (math.sin(_p1) + math.sin(_p2)) / 2
_c = math.cos(_p1) ** 2 + 2 * _n * math.sin(_p1)
_r0 = math.sqrt(_c - 2 * _n * math.sin(_p0)) / _n


def albers(p):
    q = np.radians(np.asarray(p, float).reshape(-1, 2))
    r, a = np.sqrt(_c - 2 * _n * np.sin(q[:, 1])) / _n, _n * (q[:, 0] - _l0)
    return np.c_[r * np.sin(a), _r0 - r * np.cos(a)] * 57.2958


ORTE = {k: albers(v)[0] for k, v in dict(fayetteville=(-81.10, 38.05), wv=(-80.75, 38.65), usa=(-98.0, 39.5)).items()}
# Kammlinien (grob): Appalachen, Rocky Mountains, Kaskaden und Sierra Nevada; dazu Breite und Höhe
KETTEN = [(albers([(-86.6, 33.6), (-84.2, 35.2), (-82.0, 36.6), (-80.6, 38.0), (-79.4, 39.4), (-77.6, 40.9), (-75.4, 42.0), (-73.8, 43.8), (-71.4, 44.4), (-69.0, 46.0)]), 2.1, .62),
          (albers([(-105.2, 31.5), (-106.0, 35.5), (-106.2, 39.0), (-109.0, 42.6), (-111.0, 44.6), (-113.8, 47.6), (-115.4, 50.0)]), 3.7, 1.0),
          (albers([(-117.2, 33.8), (-118.6, 36.6), (-120.4, 39.0), (-121.9, 42.0), (-121.8, 45.5), (-121.4, 49.0)]), 1.8, .95),
          (albers([(-112.0, 33.8), (-112.6, 37.0), (-114.8, 40.0)]), 2.6, .45)]


def _hoehe(p):
    """Berghöhe 0…1 an den Punkten p (n, 2)."""
    h = np.zeros(len(p))
    for kamm, br, st in KETTEN:
        d = np.full(len(p), 1e9)
        for q, r in zip(kamm[:-1], kamm[1:]):
            v = r - q
            u = np.clip(((p - q) @ v) / (v @ v), 0, 1)
            d = np.minimum(d, np.hypot(*(p - q - u[:, None] * v).T))
        h = np.maximum(h, st * np.clip(1 - (d / br) ** 2, 0, 1) ** 1.2)
    return h


def _gebirge(staaten, name, m, z0, schritt=.075, hoch=.9, nur=None):
    """Bergland als feines Gitter, für jeden Staat eigene Kanten, damit die Fugen zwischen den Staaten sichtbar bleiben."""
    alle = np.concatenate([r for q in staaten.values() for r in q])
    (x0, y0), (x1, y1) = alle.min(0), alle.max(0)
    X, Y = np.meshgrid(np.arange(x0, x1, schritt), np.arange(y0, y1, schritt))
    P = np.c_[X.ravel(), Y.ravel()]
    H = _hoehe(P)
    wer = np.zeros(len(P), int)
    k = np.nonzero(H > .02)[0]
    for i, q in enumerate(staaten.values()):
        wer[k[innen(P[k], q)]] = i + 1
    z = np.zeros(len(P))
    for j in np.nonzero(wer)[0]:
        z[j] = H[j] * (.06 + .50 * noise.ridged_multi_fractal(Vector((P[j, 0] * 1.25, P[j, 1] * 1.25, 0)), 1.0, 2.1, 7, 1.0, 2.0)) * hoch
    n, mm = X.shape
    idx = np.arange(n * mm).reshape(n, mm)
    F = np.stack([idx[:-1, :-1], idx[:-1, 1:], idx[1:, 1:], idx[1:, :-1]], -1).reshape(-1, 4)
    F = F[(wer[F] > 0).all(1) & (wer[F] == wer[F][:, :1]).all(1)]
    nutz, F2 = np.unique(F, return_inverse=True)
    B.netz(name, np.c_[P[nutz], z0 + z[nutz] - .012].tolist(), F2.reshape(-1, 4).tolist(), m, glatt=True)


def _platte(p, h, m, fuge=.03):
    """Landfläche als Platte mit Kante, am Rand um die halbe Fuge kleiner."""
    fl = .5 * np.sum(p[:, 0] * np.roll(p[:, 1], -1) - np.roll(p[:, 0], -1) * p[:, 1])
    t = np.roll(p, -1, 0) - np.roll(p, 1, 0)
    t /= np.maximum(np.hypot(*t.T), 1e-6)[:, None]
    p = p + np.c_[-t[:, 1], t[:, 0]] * (1 if fl > 0 else -1) * fuge
    n = len(p)
    vo, _, fo, *_r = delaunay_2d_cdt([Vector(q) for q in p.tolist()], [(i, (i + 1) % n) for i in range(n)], [], 1, 1e-5)
    o = len(vo)
    v = [(q[0], q[1], h) for q in vo] + [(*q, 0.0) for q in p.tolist()] + [(*q, h) for q in p.tolist()]
    f = []
    for q in fo:
        a, b, e = (vo[i] for i in q[:3])
        f.append(tuple(q) if (b[0] - a[0]) * (e[1] - a[1]) - (b[1] - a[1]) * (e[0] - a[0]) > 0 else tuple(q)[::-1])
    for i in range(n):
        j = (i + 1) % n
        f.append((o + i, o + j, o + n + j, o + n + i) if fl > 0 else (o + j, o + i, o + n + i, o + n + j))
    B.netz("land", v, f, m)
    return p


def karte(nah=False):
    d = json.load(open(os.path.join(B.HERE, "usa.json"), encoding="utf8"))
    B.leer([(0, .03), (.5, .10), (1, .16)], 1.0)
    k = B.Knoten("see", .5)
    k.setze("Roughness", k.bereich(k.rauschen(.5, 6, lokal=False), .4, .6, .30, .5))
    k.l.new(k.grau(k.re("MULTIPLY", k.bereich(k.rauschen(.12, 8, lokal=False), .35, .65, .6, 1.4), .016)), k.b.inputs["Base Color"])
    k.beule(k.rauschen(3.0, 8, lokal=False), .3, .05)
    B.netz("see", [(-140, -90, 0), (140, -90, 0), (140, 90, 0), (-140, 90, 0)], [(0, 1, 2, 3)], k.m)

    def boden(name, a, u, o):
        q = B.Knoten(name, .3)
        r = q.rauschen(1.1, 12, lokal=False)
        q.l.new(q.grau(q.re("MULTIPLY", q.bereich(r, .3, .7, u, o), a)), q.b.inputs["Base Color"])
        q.setze("Roughness", .85)
        q.beule(q.rauschen(9.0, 10, lokal=False), 1.0, .045)
        return q.m
    um, land, hell = boden("um", .045, .6, 1.4), boden("land", .19, .6, 1.4), boden("hell", .78, .78, 1.2)
    fels, felsh = boden("fels", .26, .6, 1.5), boden("felsh", .88, .75, 1.22)
    for q in d["um"].values():
        for r in q:
            _platte(albers(r[:-1] if r[0] == r[-1] else r), .07, um, .02)
    st, wv = {}, {}
    for a, q in d["staaten"].items():
        for r in q:
            p = _platte(albers(r[:-1] if r[0] == r[-1] else r), .52 if a == "WV" else .16, hell if a == "WV" else land)
            (wv if a == "WV" else st).setdefault(a, []).append(p)
    _gebirge(st, "berge", fels, .16, .055 if nah else .085)
    _gebirge(wv, "berge_wv", felsh, .52, .03, .75)
    if nah:
        x, y = ORTE["wv"]
        B.lampe((x - 9, y + 11, 9), (x, y, 0), 5200, 3).visible_glossy = False
        B.lampe((x + 14, y - 14, 20), (x, y, 0), 1500, 14).visible_glossy = False
    else:
        B.lampe((-46, 34, 34), (-4, 0, 0), 95000, 9).visible_glossy = False
        B.lampe((40, -34, 70), (6, 0, 0), 26000, 50).visible_glossy = False


def main():
    name, b, h, n = sys.argv[1], *(int(q) for q in sys.argv[2:5])
    ziel = sys.argv[5] if len(sys.argv) > 5 else os.path.join(B.HERE, "bild")
    os.makedirs(ziel, exist_ok=True)
    t = time.time()
    karte(name == "karte_nah")
    if name == "karte":
        B.kamera((-1.5, -58, 100), (-1.5, .5, 0), 47)
    else:
        x, y = ORTE["wv"]
        B.kamera((x - .2, y - 10.5, 16.5), (x - .2, y - .35, 0), 46)
    r = bpy.context.scene.render
    r.resolution_x, r.resolution_y, r.resolution_percentage = b, h, 100
    bpy.context.view_layer.update()
    json.dump({k: B.punkt2d((*p, .62 if k != "usa" else .2)) for k, p in ORTE.items()}, open(f"{ziel}/{name}.json", "w"))
    t1 = time.time()
    B.rendern(f"{ziel}/{name}.png", b, h, n, int(os.environ.get("FAEDEN", 0)))
    print(name, f"bauen {t1 - t:.1f} s, rechnen {time.time() - t1:.1f} s", flush=True)


if __name__ == "__main__":
    main()
