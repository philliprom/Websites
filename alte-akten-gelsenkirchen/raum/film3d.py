"""Bewegte 3D-Einstellungen: film3d.py <welle|flug> <breite> <höhe> <proben> [von bis] ; Bilder nach raum/film/<name>_%04d.png
welle: 15 Bilder/s, Kamera wie „zu“/„auf“, die Fächer platzen von vorn nach hinten auf.  flug: 30 Bilder/s durch das Bohrloch."""
import math, os, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
import numpy as np
from mathutils import Vector
import bau as B
import szenen3d as Z

ORD = os.path.join(B.HERE, "film")
WELLE_S, FLUG_S = 2.6, 1.7            # Dauer
WN, FN = 40, 51


def start(y):
    return .10 + (np.asarray(y) / 12.0) ** .62 * 1.55


def welle(i):
    t = i / 15
    B.leer(); B.raum()
    o, r, n = B.plaetze()
    rng = B.zufall(77)
    mitte = o + r * .15
    seit = t - (start(mitte[:, 1]) + rng.uniform(-.09, .16, B.ANZAHL))
    B.faecher(Z.grad(), seit=seit)
    B.truemmer(9000, Z.GAENGE, kassetten=230, dosen=300, start=start, jetzt=t)
    Z.licht()
    B.kamera((Z.MITTE_L + .12, .35, 1.42), (Z.MITTE_L, 9, 1.18), 19)


def bahn(u):
    """Kamerafahrt: 0 = Bild „loch“, 1 = im rechten Gang."""
    lx, lz, r = B.LOCH
    P = np.array([(lx + .10, -2.15, 1.18), (lx + .03, -1.25, 1.06), (lx, -.62, lz), (lx, .15, lz), (lx, 1.5, 1.16)])
    T = np.array([(lx, -.5, 1.0), (lx, -.2, 1.0), (lx, 1.2, lz), (lx, 4.0, 1.03), (lx, 9.0, 1.1)])
    from scipy.interpolate import PchipInterpolator
    s = np.array([0, .3, .52, .7, 1.0])
    return PchipInterpolator(s, P)(u), PchipInterpolator(s, T)(u)


def flug_bau():
    Z.zimmer(None); Z.licht(1.15)
    Z.archiv()
    lx, lz, r = B.LOCH
    B.lampe((lx - .9, -3.0, 1.9), (lx + .1, -.5, .8), 260, .06, art="SPOT", winkel=58)
    B.lampe((lx + 1.0, -1.1, .25), (lx, -.5, 1.2), 14, .05, art="SPOT", winkel=95)
    c = B.kamera((0, 0, 0), (0, 1, 0), 24)
    c.data.clip_start = .005
    return c


if __name__ == "__main__":
    os.makedirs(ORD, exist_ok=True)
    name, b, h, n = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4])
    von, bis = (int(sys.argv[5]), int(sys.argv[6])) if len(sys.argv) > 6 else (0, WN if name == "welle" else FN)
    f = int(os.environ.get("THREADS", 0))
    if name == "flug":
        cam = flug_bau()
        bpy.context.scene.render.use_persistent_data = True         # nur die Kamera bewegt sich: Szene nicht jedes Mal neu aufbauen
    rueck = -1 if os.environ.get("RUECK") else 1                               # RUECK=1: von hinten, zweiter Prozess daneben
    halb = 2 if name == "flug" else 1                                           # Flug: erst jedes zweite Bild, dann die dazwischen
    for i in sorted(range(von, bis), key=lambda q: (q % halb, rueck * q)):
        p = f"{ORD}/{name}_{i:04d}.png"
        if os.path.exists(p):
            continue
        t = time.time()
        if name == "welle":
            welle(i)
        else:
            u = i / (FN - 1)
            e = u * u * (3 - 2 * u) * .75 + u * .25
            o, z = bahn(e)
            cam.location = o
            cam.rotation_euler = (Vector(z) - Vector(o)).to_track_quat("-Z", "Y").to_euler()
            cam.data.lens = 26 - 5 * e
        B.rendern(p, b, h, n, f)
        print(name, i, f"{time.time() - t:.1f} s", flush=True)
