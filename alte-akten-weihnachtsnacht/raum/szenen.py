"""3D-Modelle für Fall 07: szenen.py <name>[,<name>…] [breite höhe proben] [ordner]

hausmodell  aufgeschnittenes Haus, das obere Stockwerk schwebt über dem unteren (vereinfacht, nicht nach Plan)
tal         verschneites Tal mit Ort, Feuerwache und dem einzelnen Haus, dazwischen die Straße (vereinfacht)
uhr         Wanduhr ohne Zeiger; uhr_h und uhr_m sind die Zeiger mit durchsichtigem Grund (in 12-Uhr-Stellung), szenen.py (im Hauptordner) dreht sie
Schreibt <name>.png und <name>.json (Bildpunkte wichtiger Orte)."""
import json
import math
import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
import numpy as np
from mathutils import Vector

import bau as B
import teile as T
from teile import K_, kisten, kugeln, masse, staebe

PUNKTE = {}


# ================================================================== das Haus
def mauer(p0, p1, z, h, dick=.16, offen=()):
    """Mauer von p0 nach p1 mit Öffnungen (von, bis, Unterkante) in Metern ab p0; Unterkante 0 = Tür."""
    (x0, y0), (x1, y1) = p0, p1
    L, w = math.hypot(x1 - x0, y1 - y0), math.atan2(y1 - y0, x1 - x0)
    teile, a = [], 0.0
    for s, e, u in sorted(offen):
        teile.append((a, s, h))
        if u > 0:
            teile.append((s, e, u))
        a = e
    teile.append((a, L, h))
    out = [K_(x0 + (s + e) / 2 * math.cos(w), y0 + (s + e) / 2 * math.sin(w), z + q / 2, e - s, dick, q, w) for s, e, q in teile if e - s > .01]
    return np.concatenate(out)


def bett(x, y, z, b, l, m, seed=0, kopf=1, zurueck=False):
    """Bett: Gestell, Matratze, Kissen, Decke; Kopfende bei +y (kopf=1) oder −y."""
    kisten("gestell", np.r_[K_(x, y, z + .17, b, l, .10), K_(x, y + kopf * l / 2, z + .42, b, .07, .84), K_(x, y - kopf * l / 2, z + .28, b, .07, .56)], m["holz"], fase=.012)
    kisten("matratze", K_(x, y, z + .31, b - .06, l - .10, .20), m["weiss"], fase=.05)
    n = 2 if b > 1.2 else 1
    for k in range(n):
        T.haube(x + (k - (n - 1) / 2) * b / n - .24, x + (k - (n - 1) / 2) * b / n + .24, y + kopf * (l / 2 - .38) - .16, y + kopf * (l / 2 - .38) + .16, z + .41, .13, m["weiss"], seed + k, 14)
    r = np.random.default_rng(seed)
    l2 = l * (.40 if zurueck else .62)
    y0 = y - kopf * (l / 2 - .06)
    u, v = np.meshgrid(np.linspace(-1, 1, 26), np.linspace(0, 1, 26))
    falten = .05 * T.rausch2(26, 26, 7, seed + 9) + (.10 * np.exp(-((v - .95) / .10) ** 2) if zurueck else .03 * np.exp(-((v - .97) / .06) ** 2))
    Z = z + .43 + falten - .24 * np.clip(np.abs(u) - .86, 0, 1) / .14
    T.tuch("decke", x + u * (b / 2 + .03), y0 + kopf * v * l2 + .05 * r.normal() * v, Z, m["stoff"][seed % len(m["stoff"])])


def weihnachtsbaum(x, y, z, h, m):
    r = np.random.default_rng(5)
    k = 26
    a = np.linspace(0, 2 * np.pi, k, endpoint=False)
    q, n = [], 9
    for j in range(n):
        zz, zo = z + .25 + (h - .3) * j / n, z + .25 + (h - .3) * (j + 1.25) / n
        ra = .30 * h * (1 - j / n) ** .9
        zack = 1 + .10 * np.cos(a * 13 + j)
        P0 = np.c_[x + ra * zack * np.cos(a), y + ra * zack * np.sin(a), np.full(k, zz)]
        P1 = np.c_[x + ra * .30 * np.cos(a), y + ra * .30 * np.sin(a), np.full(k, min(zo, z + h))]
        B.ringe("tanne", [P0, P1], m["tanne"], (True, True), False)
    s = r.random((70, 2))
    hh = s[:, 0] ** .8
    ra = .29 * h * (1 - hh) ** .9
    w = s[:, 1] * 2 * np.pi
    kugeln("lichter", np.c_[x + ra * np.cos(w), y + ra * np.sin(w), z + .28 + (h - .35) * hh], .034, m["licht"], stufen=(8, 5))
    kugeln("stern", [(x, y, z + h + .04)], .075, m["licht"])
    staebe("stamm", [(x, y, z)], [(x, y, z + .4)], .05, m["holz"])


def hausmodell():
    B.leer([(0, .012), (.5, .02), (1, .03)], 1.0)
    W, D, H, DY, OB = 10.0, 6.4, 1.30, 4.6, 4.2                    # Breite, Tiefe, Wandhöhe, Versatz des oberen Stockwerks
    m = dict(holz=T.holz("moebel", .16), weiss=B.mat("laken", .80, .85), wand=T.putz("wand", .60, 1.4, .18), aussen=T.holz("schalung", .30, (1, 1, 12)), tanne=T.putz("tanne", .055, 4, .6),
             licht=B.mat("licht", .9, .3, leuchten=26), dunkel=B.mat("dunkel", .02, .5), metall=B.mat("metall", .35, .35, .8), stoff=[T.stoff(f"stoff{k}", h) for k, h in enumerate((.42, .22, .55, .30))])
    bo = [T.dielen("dielen_u", .20, .17, "x"), T.dielen("dielen_o", .17, .17, "x")]
    grund = B.mat("tisch", .030, .42, spiegel=.6)
    B.netz("grund", [(-60, -40, -.32), (60, -40, -.32), (60, 60, -.32), (-60, 60, -.32)], [(0, 1, 2, 3)], grund)
    x0, x1 = -W / 2, W / 2
    n0 = set(bpy.context.scene.objects)
    # ------------------------------------------------ unten: Wohnzimmer, Küche, Flur mit Treppe, Telefon, Schlafzimmer der Eltern
    z, y0 = 0.0, 0.0
    y1 = y0 + D
    kisten("boden", K_(0, (y0 + y1) / 2, z - .11, W + .2, D + .2, .22), bo[0], fase=.01)
    fe = lambda a: (a, a + 1.0, .62)
    L = [mauer((x0, y0), (x1, y0), z, H, .2, [fe(1.1), (4.35, 5.65, 0), fe(7.9)]), mauer((x0, y1), (x1, y1), z, H, .2, [fe(1.2), fe(7.8)]), mauer((x0, y0), (x0, y1), z, H, .2, [fe(1.4), fe(4.4)]),
         mauer((x1, y0), (x1, y1), z, H, .2, [fe(1.0), fe(4.2)]), mauer((-1.35, y0), (-1.35, y1), z, H, .13, [(1.2, 2.5, 0), (4.6, 5.5, 0)]), mauer((1.35, y0), (1.35, y1), z, H, .13, [(.8, 1.7, 0), (3.0, 3.9, 0)]),
         mauer((x0, 3.7), (-1.35, 3.7), z, H, .13, [(2.2, 3.1, 0)]), mauer((1.35, 2.5), (x1, 2.5), z, H, .13)]
    kisten("mauern", L, m["wand"])
    kisten("mauerkrone", [np.c_[q[:, :2], np.full(len(q), z + H + .012), q[:, 3], q[:, 4] + .01, np.full(len(q), .024), q[:, 6]] for q in (l[l[:, 5] > 1.0] for l in L)], B.mat("krone", .9, .6))
    weihnachtsbaum(-4.1, 2.75, z, 1.95, m)
    B.lampe((-4.0, 2.2, 1.6), None, 26, .3, art="POINT")
    # Sofa, Teppich, Spielzeug
    kisten("sofa", np.r_[K_(-2.3, .62, z + .24, 1.7, .74, .42), K_(-2.3, .32, z + .52, 1.7, .20, .66), K_(-3.10, .62, z + .40, .18, .76, .60), K_(-1.52, .62, z + .40, .18, .76, .60)], m["stoff"][1], fase=.06)
    T.haube(-3.5, -1.9, 1.35, 2.95, z + .005, .028, m["stoff"][2], 3, 20)
    kisten("kloetze", K_(np.array([-3.2, -3.0, -2.75, -2.5, -2.62, -3.3]), np.array([1.7, 2.35, 2.05, 1.65, 2.5, 2.6]), z + .09, .13, .13, .13, np.array([.2, .9, .4, 1.2, .1, .7])), m["weiss"], fase=.01)
    kisten("zug", K_(np.array([-3.05, -2.82, -2.59]), 2.72, z + .10, .19, .11, .13), m["metall"], fase=.015)
    # Küche
    kisten("tisch", np.r_[K_(-3.4, 5.15, z + .72, 1.7, .95, .06), K_(np.array([-4.15, -2.65, -4.15, -2.65]), np.array([4.78, 4.78, 5.52, 5.52]), z + .35, .07, .07, .70)], m["holz"], fase=.01)
    sx, sy = np.array([-3.9, -3.4, -2.9, -3.9, -3.4, -2.9]), np.array([4.35, 4.35, 4.35, 5.95, 5.95, 5.95])
    kisten("stuehle", np.r_[K_(sx, sy, z + .42, .38, .38, .05), K_(sx, sy + np.where(sy < 5, -.17, .17), z + .66, .38, .04, .50)], m["holz"], fase=.01)
    kisten("ofen", np.r_[K_(-1.75, 4.15, z + .45, .55, .62, .90)], m["dunkel"], fase=.02)
    # Flur, Treppe
    st = 11
    kisten("treppe", K_(0, y0 + 2.9 + np.arange(st) * .26, z + (np.arange(st) + 1) * .20 / 2, 1.5, .27, (np.arange(st) + 1) * .20), T.holz("stufen", .28), fase=.01)
    staebe("gelaender", [(-.82, 2.8, z + .9)], [(-.82, 2.9 + st * .26, z + .9 + st * .20)], .035, m["holz"])
    # Büro mit Telefon
    kisten("schreibtisch", np.r_[K_(3.6, .55, z + .74, 1.5, .70, .06), K_(np.array([3.0, 4.2]), .55, z + .36, .30, .62, .70)], m["holz"], fase=.01)
    kisten("telefon", np.r_[K_(3.35, .55, z + .84, .24, .20, .13), K_(3.35, .55, z + .95, .34, .08, .07)], m["dunkel"], fase=.025)
    kisten("stuhl2", np.r_[K_(3.6, 1.25, z + .44, .42, .42, .05), K_(3.6, 1.45, z + .72, .42, .05, .56)], m["holz"], fase=.01)
    # Schlafzimmer der Eltern: Doppelbett, Kinderbett, Schrank
    bett(3.1, 5.10, z, 1.7, 2.0, m, 3)
    bett(4.55, 5.45, z, .62, 1.25, m, 0)
    kisten("gitter", np.r_[K_(4.24, 5.45 + np.linspace(-.6, .6, 9), z + .55, .025, .025, .60), K_(4.86, 5.45 + np.linspace(-.6, .6, 9), z + .55, .025, .025, .60), K_(np.array([4.24, 4.86]), 5.45, z + .86, .04, 1.25, .04)], m["weiss"])
    kisten("schrank", K_(1.78, 4.75, z + .60, .55, 1.3, 1.2), m["holz"], fase=.02)
    # ------------------------------------------------ oben: zwei Zimmer an den Enden, Flur mit Treppenloch, Zimmer der großen Brüder
    unten = set(bpy.context.scene.objects) - n0
    n1 = set(bpy.context.scene.objects)
    z, y0 = OB, DY
    y1 = y0 + D
    t0, t1 = y0 + 2.7, y0 + 5.5                                    # Treppenloch
    kisten("boden_o", np.r_[K_((x0 - .1 - .85) / 2, (y0 + y1) / 2, z - .11, 4.25, D + .2, .22), K_((x1 + .1 + .85) / 2, (y0 + y1) / 2, z - .11, 4.25, D + .2, .22),
                            K_(0, (y0 - .1 + t0) / 2, z - .11, 1.7, t0 - y0 + .1, .22), K_(0, (t1 + y1 + .1) / 2, z - .11, 1.7, y1 + .1 - t1, .22)], bo[1], fase=.008)
    L = [mauer((x0, y0), (x1, y0), z, H, .2, [fe(1.6), fe(4.5), fe(7.4)]), mauer((x0, y1), (x1, y1), z, H, .2, [fe(1.6), fe(7.4)]), mauer((x0, y0), (x0, y1), z, H, .2, [fe(2.6)]), mauer((x1, y0), (x1, y1), z, H, .2, [fe(3.6)]),
         mauer((-1.35, y0), (-1.35, y1), z, H, .13, [(1.3, 2.2, 0)]), mauer((1.35, y0), (1.35, y1), z, H, .13, [(.7, 1.6, 0), (2.7, 3.6, 0)]), mauer((1.35, y0 + 2.4), (x1, y0 + 2.4), z, H, .13)]
    kisten("mauern_o", L, m["wand"])
    kisten("mauerkrone_o", [np.c_[q[:, :2], np.full(len(q), z + H + .012), q[:, 3], q[:, 4] + .01, np.full(len(q), .024), q[:, 6]] for q in (l[l[:, 5] > 1.0] for l in L)], bpy.data.materials["krone"])
    staebe("gel_o", [(-.85, t0, z + .85), (.85, t0, z + .85)], [(-.85, t1, z + .85), (.85, t1, z + .85)], .03, m["holz"])
    maedchen = [(-4.25, y0 + 4.9), (-3.15, y0 + 4.9), (-2.05, y0 + 4.9)]
    jungen = [(2.35, y0 + 5.0), (3.95, y0 + 5.0)]
    brueder = [(3.0, y0 + 1.2), (4.35, y0 + 1.2)]
    for k, (x, y) in enumerate(maedchen + jungen):
        bett(x, y, z, .86, 1.8, m, k + 4, zurueck=True)
    for k, (x, y) in enumerate(brueder):
        bett(x, y, z, .86, 1.7, m, k + 11, -1, zurueck=True)
    kisten("kommode", np.r_[K_(-4.55, y0 + 1.2, z + .42, .5, 1.2, .84), K_(4.6, y0 + 3.2, z + .42, .5, 1.0, .84)], m["holz"], fase=.02)
    T.haube(-3.9, -2.2, y0 + 1.3, y0 + 2.9, z + .005, .028, m["stoff"][0], 8, 20)
    kisten("puppe", np.r_[K_(-2.9, y0 + 2.0, z + .12, .14, .10, .22), K_(-3.3, y0 + 2.3, z + .09, .15, .15, .15, .5), K_(3.3, y0 + 3.3, z + .08, .30, .13, .12, .3)], m["weiss"], fase=.02)
    for o in set(bpy.context.scene.objects) - n1:                  # das obere Stockwerk wirft keinen Schatten auf das untere
        o.visible_shadow = False
    # ------------------------------------------------ Licht und Kamera
    B.lampe((-9, -9, 17), (0, 5, 2), 2600, 5)
    B.lampe((13, -4, 12), (0, 5, 2), 700, 6)
    B.lampe((0, 22, 16), (0, 6, 2), 900, 8)
    zb = .95
    PUNKTE.update(vater=(2.75, 4.95, zb), mutter=(3.45, 4.95, zb), baby=(4.55, 5.35, zb), marion=(-2.3, .75, .95), john=(3.0, y0 + 1.3, z + zb), george=(4.35, y0 + 1.3, z + zb),
                  k1=(*maedchen[0], z + zb), k2=(*maedchen[1], z + zb), k3=(*maedchen[2], z + zb), k4=(*jungen[0], z + zb), k5=(*jungen[1], z + zb), treppe_o=(0, t0 + .3, z + .1), treppe_u=(0, 2.6, .5), flur_o=(0, y0 + 1.2, z + .4),
                  tuer=(0, 0, .5), t_eltern=(1.35, 3.45, .5), t_wohn=(-1.35, 1.85, .5), t_brueder=(1.35, y0 + 1.15, z + .5), flur=(0, 1.4, .5), telefon=(3.35, .55, 1.0), baum=(-4.1, 2.75, 1.2),
                  a1=(-1.9, -1.3, 0), a2=(-1.15, -1.55, 0), a3=(-.4, -1.35, 0), a4=(.4, -1.6, 0), a5=(1.15, -1.35, 0), a6=(1.9, -1.55, 0), feuer=(0, 4.4, 1.6), feuer_o=(0, y0 + 4.0, z + .1), feuer_b=(3.3, .6, 1.0))
    B.kamera((0, -24.0, 22.8), (0, 5.55, -1.35), 51)


# ================================================================== das Tal
def _mitte(y):
    return 2.2 * np.sin(y * .135 + .4) + 1.0 * np.sin(y * .31 + 1.3)


def tal():
    B.leer([(0, .05), (.35, .025), (1, .012)], 1.0)
    n = 330
    X, Y = np.meshgrid(np.linspace(-21, 21, n), np.linspace(-16, 62, int(n * 1.65)))
    q = np.abs(X - _mitte(Y))
    u = np.clip((q - 2.6) / 9.5, 0, 1)
    hang = u * u * (3 - 2 * u)
    ra = T.rausch2(*X.shape, 60, 3, 6)
    O_ = 12.0                                                      # Mitte des Ortes im Tal
    ort = np.exp(-(((X - _mitte(O_)) / 5.5) ** 2 + ((Y - O_) / 5.0) ** 2))
    Z = hang * (3.0 + 6.2 * ra) * (1 - .85 * ort) + .10 * ra * np.clip((q - .5) / 1.2, 0, 1)
    k = B.Knoten("schneeland", .25)
    n1, n2 = k.rauschen(.55, 9, lokal=False), k.rauschen(7.0, 7, lokal=False)
    k.l.new(k.grau(k.re("MULTIPLY", k.bereich(n1, .3, .7, .62, 1.10), k.bereich(n2, .3, .7, .40, .66))), k.b.inputs["Base Color"])
    k.setze("Roughness", .75); k.beule(k.re("ADD", n2, k.re("MULTIPLY", n1, .5)), .8, .12)
    T.tuch("land", X, Y, Z, k.m)
    from scipy.ndimage import map_coordinates

    def hoehe(x, y):
        """Höhe des Geländes an einem Punkt (Zahl) oder an vielen (Feld)."""
        q = map_coordinates(Z, [(np.atleast_1d(np.asarray(y, float)) + 16) / 78 * (Z.shape[0] - 1), (np.atleast_1d(np.asarray(x, float)) + 21) / 42 * (Z.shape[1] - 1)], order=1, mode="nearest")
        return q if np.ndim(x) else float(q[0])
    # Wald: Kegel auf den Hängen
    r = np.random.default_rng(6)
    P = np.c_[r.uniform(-20.5, 20.5, 28500), r.uniform(-15.5, 61, 28500)]
    qq = np.abs(P[:, 0] - _mitte(P[:, 1]))
    dichte = np.clip((qq - 2.9) / 3.0, 0, 1) * (.35 + .75 * map_coordinates(ra, [(P[:, 1] + 16) / 78 * (Z.shape[0] - 1), (P[:, 0] + 21) / 42 * (Z.shape[1] - 1)], order=1))
    haus = np.array([_mitte(37.5) + 1.25, 37.5])
    P = P[(r.random(len(P)) < dichte) & (np.hypot(P[:, 0] - _mitte(O_), (P[:, 1] - O_)) > 5.2) & (np.hypot(*(P - haus).T) > 1.9)]
    h = r.uniform(.45, .95, len(P))
    z0 = hoehe(P[:, 0], P[:, 1])
    fuss = np.c_[P, z0 - .05]
    staebe("tannen", fuss, fuss + np.c_[np.zeros((len(P), 2)), h], .17 * h / .7 + .03, T.putz("tannen", .045, 2, .5), 7, .004, glatt=False)
    s_ = r.random(len(P)) < .7
    staebe("tannenschnee", fuss[s_] + np.c_[np.zeros((s_.sum(), 2)), h[s_] * .55], fuss[s_] + np.c_[np.zeros((s_.sum(), 2)), h[s_] * 1.03], .085 * h[s_] / .7 + .01, B.mat("tannenschnee", .62, .8), 7, .003, glatt=False)
    # Straße
    y = np.linspace(-16, 60, 460)
    x = _mitte(y)
    w = .23
    t = np.c_[np.gradient(x), np.gradient(y)]; t /= np.hypot(*t.T)[:, None]
    nn = np.c_[-t[:, 1], t[:, 0]]
    zz = hoehe(x, y) + .05
    v = np.r_[np.c_[np.c_[x, y] + nn * w, zz], np.c_[np.c_[x, y] - nn * w, zz]]
    k_ = len(x)
    B.netz("strasse", v.tolist(), [(i, i + k_, i + 1 + k_, i + 1) for i in range(k_ - 1)], T.putz("strasse", .10, 3, .5))
    # Häuser im Ort, das einzelne Haus, die Feuerwache
    ms, wa, fen = B.mat("dachschnee", .74, .7), T.putz("haeuser", .30, 3), B.mat("fenster", .9, .3, leuchten=7)

    def haus_(x, y, b, t_, h_, w_, first=.6, hell=True):
        z = float(hoehe(x, y)) - .03
        c, s = math.cos(w_), math.sin(w_)
        ro = lambda q: np.c_[x + q[:, 0] * c - q[:, 1] * s, y + q[:, 0] * s + q[:, 1] * c, z + q[:, 2]]
        kisten("haus", K_(x, y, z + h_ / 2, b, t_, h_, w_), wa)
        u_ = .06
        q = np.array([(-b / 2 - u_, -t_ / 2 - u_, h_ - .04), (0, -t_ / 2 - u_, h_ + first * b), (b / 2 + u_, -t_ / 2 - u_, h_ - .04), (-b / 2 - u_, t_ / 2 + u_, h_ - .04), (0, t_ / 2 + u_, h_ + first * b), (b / 2 + u_, t_ / 2 + u_, h_ - .04)])
        B.netz("dach", ro(q), [(0, 1, 4, 3), (1, 2, 5, 4), (0, 2, 1), (3, 4, 5), (0, 3, 5, 2)], ms)
        if hell:
            f_ = []
            for a in np.linspace(-b * .28, b * .28, 2 if b < .8 else 3):
                f_.append((a, -t_ / 2 - .008, h_ * .55))
            f_ = ro(np.array(f_))
            kisten("fenster", K_(f_[:, 0], f_[:, 1], f_[:, 2], .10, .02, .14, w_), fen)
        return z
    r = np.random.default_rng(11)
    gesetzt = [np.array([_mitte(O_ + 2.4) - 1.15, O_ + 2.4])]
    for _ in range(900):
        if len(gesetzt) > 46:
            break
        p = np.array([_mitte(O_) + r.normal(0, 2.9), O_ + .2 + r.normal(0, 2.9)])
        if abs(p[0] - _mitte(p[1])) < .62 or min(np.hypot(*(p - g)) for g in gesetzt) < .92 or p[1] < O_ - 5.5:
            continue
        gesetzt.append(p)
        haus_(*p, r.uniform(.46, .62), r.uniform(.5, .75), r.uniform(.32, .46), r.choice([0, math.pi / 2]) + r.normal(0, .12) + .1)
    fx, fy = gesetzt[0]
    haus_(fx, fy, 1.05, 1.0, .62, .05, .35, False)
    kisten("tore", K_(np.array([fx - .26, fx + .26]), fy - .52, float(hoehe(fx, fy)) + .24, .40, .03, .44, .05), B.mat("tor", .9, .3, leuchten=3.2))
    kisten("turm", K_(fx + .62, fy + .2, float(hoehe(fx, fy)) + .75, .26, .26, 1.5), wa)
    B.netz("turmdach", [(fx + .62 + a * .19, fy + .2 + b * .19, float(hoehe(fx, fy)) + 1.5) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))] + [(fx + .62, fy + .2, float(hoehe(fx, fy)) + 1.95)], [(0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4)], ms)
    hz = haus_(*haus, 1.05, .95, .78, .12, .62, True)
    B.lampe((haus[0], haus[1] - .2, hz + 1.9), None, 900, .5, art="POINT")
    B.lampe((fx, fy - 1.3, float(hoehe(fx, fy)) + .8), None, 60, .2, art="POINT")
    # Mond von links hinten, schwaches Himmelslicht
    T.sonne(140, 34, 1.15, 1.2)
    T.sonne(-60, 55, .22, 6)
    yw = np.linspace(fy, haus[1] - .3, 28)
    for i, a in enumerate(yw):
        PUNKTE[f"w{i:02d}"] = (float(_mitte(a)), float(a), float(hoehe(_mitte(a), a)) + .10)
    PUNKTE.update(feuerwehr=(fx, fy, float(hoehe(fx, fy)) + .6), haus=(*haus, hz + .7), haus_fuss=(*haus, hz + .5))
    B.kamera((1.2, -23.5, 33.5), (.2, 17.4, 0), 36)


# ================================================================== die Wanduhr
UM = (0.0, 0.0)


def _uhr_grund():
    B.leer([(0, .02), (1, .03)], 1.0)
    B.kamera((0, -7.2, -.62), (0, 0, -.62), 50)                    # Blick gerade auf die Wand (Wand liegt in x/z, y = 0); die Uhr sitzt über der Bildmitte, darunter ist Platz für den Untertitel
    B.lampe((-3.4, -3.6, 3.2), (0, 0, 0), 330, .9)
    B.lampe((3.6, -4.6, -1.8), (0, 0, 0), 55, 2.4)
    PUNKTE.update(mitte=(0, 0, 0), rand=(1.0, 0, 0))


def _scheibe(name, r0, r1, y0, y1, m, k=128):
    a = np.linspace(0, 2 * np.pi, k, endpoint=False)
    R = lambda r, y: np.c_[r * np.cos(a), np.full(k, y), r * np.sin(a)]
    if r0:
        return B.ringe(name, [R(r0, y0), R(r0, y1), R(r1, y1), R(r1, y0)], m, (False, False), True, None, 40)
    return B.ringe(name, [R(r1, y0), R(r1, y1)], m, (True, True), False)


def uhr():
    _uhr_grund()
    k = B.Knoten("tapete", .2)                                     # alte Tapete: feine Streifen, Flecken
    x, y, z = k.xyz(False)
    st = k.re("SINE", k.re("MULTIPLY", x, 34.0))
    fl = k.rauschen(1.3, 9, lokal=False)
    k.l.new(k.grau(k.re("MULTIPLY", k.re("MULTIPLY", k.bereich(st, -.35, .35, .62, 1.0), k.bereich(fl, .3, .7, .55, 1.15)), .20)), k.b.inputs["Base Color"])
    k.setze("Roughness", .85); k.beule(k.rauschen(60, 5, lokal=False), .25, .004)
    B.netz("wand", [(-9, .16, -9), (9, .16, -9), (9, .16, 9), (-9, .16, 9)], [(0, 1, 2, 3)], k.m)
    ho = T.holz("rahmen", .15, (3, 3, 3))
    a = np.linspace(0, 2 * np.pi, 160, endpoint=False)
    prof = [(1.06, .15), (1.24, .15), (1.27, .06), (1.24, -.06), (1.17, -.13), (1.09, -.13), (1.055, -.05), (1.045, .02)]
    B.ringe("holzring", [np.c_[r * np.cos(a), np.full(160, y_), r * np.sin(a)] for r, y_ in prof + prof[:1]], ho, (False, False), True, None, 50)
    _scheibe("messing", 1.035, 1.075, .03, -.035, B.mat("messing", .55, .25, .9))
    k = B.Knoten("blatt", .3)                                      # vergilbtes Zifferblatt
    n1, n2 = k.rauschen(1.6, 9, lokal=False), k.rauschen(30, 5, lokal=False)
    k.l.new(k.grau(k.re("MULTIPLY", k.bereich(n1, .32, .70, .56, .84), k.bereich(n2, .35, .7, .93, 1.03))), k.b.inputs["Base Color"])
    k.setze("Roughness", .55)
    _scheibe("blatt", 0, 1.05, .05, .0, k.m)
    sw = B.mat("schwarz", .015, .5)
    for i in range(60):
        w = math.radians(6 * i)
        gr = i % 5 == 0
        l, b = (.085, .024) if gr else (.045, .009)
        r_ = 1.0 - l / 2 - .015
        o = kisten("strich", K_(0, 0, 0, b, .004, l), sw)
        o.location, o.rotation_euler = (r_ * math.sin(w), -.003, r_ * math.cos(w)), (0, w, 0)
    for i in range(1, 13):
        w = math.radians(30 * i)
        T.schrift(str(i), (.765 * math.sin(w), -.004, .765 * math.cos(w) - .092), .255, sw, dick=.003)
    for r_ in (.60, .585):
        _scheibe("linie", r_ - .003, r_, .0, -.003, sw)


def _zeiger(l, b, hinten, breit):
    _uhr_grund()
    bpy.context.scene.render.film_transparent = True
    sw = B.mat("zeiger", .012, .35, .2)
    v = [(-b, -hinten), (b, -hinten), (breit, l * .62), (0, l), (-breit, l * .62)]
    n = len(v)
    B.netz("zeiger", [(x, -.05, z) for x, z in v] + [(x, -.075, z) for x, z in v], [tuple(range(n)), tuple(range(n, 2 * n))[::-1]] + [(i, i + n, (i + 1) % n + n, (i + 1) % n) for i in range(n)], sw)
    _scheibe("nabe", 0, .055 if l < .7 else .040, -.045, -.10, B.mat("nabe", .5, .25, .9), 40)


def uhr_h(): _zeiger(.56, .022, .15, .040)
def uhr_m(): _zeiger(.86, .014, .19, .026)


# ==================================================================
def main():
    namen = sys.argv[1].split(",")
    b, h, n = (int(q) for q in sys.argv[2:5]) if len(sys.argv) > 4 else (1080, 1920, 24)
    ziel = sys.argv[5] if len(sys.argv) > 5 else os.path.join(B.HERE, "bild")
    os.makedirs(ziel, exist_ok=True)
    for name in namen:
        t = time.time(); PUNKTE.clear(); T.STROM.clear(); T._BAUM.clear()
        try:
            globals()[name]()
            r = bpy.context.scene.render
            r.resolution_x, r.resolution_y, r.resolution_percentage = b, h, 100
            r.image_settings.color_mode = "RGBA" if r.film_transparent else "RGB"
            bpy.context.view_layer.update()
            json.dump({k: B.punkt2d(p) for k, p in PUNKTE.items()}, open(f"{ziel}/{name}.json", "w"))
            t1 = time.time()
            if not os.environ.get("NUR_PUNKTE"):
                B.rendern(f"{ziel}/{name}.png", b, h, n, int(os.environ.get("FAEDEN", 0)))
            print(name, f"bauen {t1 - t:.1f} s, rechnen {time.time() - t1:.1f} s", flush=True)
        except Exception as e:
            import traceback
            traceback.print_exc()
            print("FEHLER", name, e, flush=True)


if __name__ == "__main__":
    main()
