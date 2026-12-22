"""Bewegte 3D-Einstellungen: film3d.py <sitze|tanks|start|weg> <breite> <höhe> <proben> [von bis] ; Bilder nach raum/film/<name>_%04d.png
sitze: 15 Bilder/s, die Sitzreihen fliegen von vorn nach hinten aus der aufgeschnittenen Kabine.
tanks: 15 Bilder/s, zehn Tanks fallen nacheinander hinein.     start: 30 Bilder/s, Start über die Kamera hinweg."""
import math, os, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
import numpy as np
from mathutils import Matrix
import bau as B
import szenen3d as Z

ORD = os.path.join(B.HERE, "film")
N = dict(sitze=18, tanks=23, start=35)                              # so viele Bilder braucht der Schnitt


def fahrt(u, a=Z.SCHNITT_K, weit=1.0):
    """Langsame Kamerafahrt um den Schnitt herum."""
    (x, y, z), (tx, ty, tz), l = a
    w = math.radians((u - .5) * 7 * weit)
    dx, dy = x - tx, y - ty
    return (tx + dx * math.cos(w) - dy * math.sin(w), ty + dx * math.sin(w) + dy * math.cos(w), z - 1.0 * u), (tx, ty, tz), l


def sitze(i):
    t = i / 15
    s = np.clip(1 - (t - .12 - np.linspace(0, .56, len(Z.SITZ_X))) / .34, 0, 1)
    Z.schnitt_bau(s, None)
    B.kamera(*fahrt(i / 41))


def tanks(i):
    t = i / 15
    h = []
    for k in range(10):
        q = t - .02 - k * .098                                       # Fall, kleiner Rückprall
        if q < 0:
            h.append(None)
        elif q < .30:
            h.append(6.5 * (1 - (q / .30) ** 2))
        else:
            h.append(max(0.0, .22 * math.sin(min(1, (q - .30) / .18) * math.pi)) if q < .48 else 0.0)
    Z.schnitt_bau(None, h)
    B.kamera(*fahrt((18 + i) / 41))


def start_lage(t):
    """Lage des Flugzeugs beim Start: x, Höhe, Nase hoch (Grad)."""
    x = -112 + 104 * t
    q = max(0.0, t - .22)
    return x, 13.5 * q ** 1.6, 11.5 * min(1, max(0, (t - .02) / .45)) ** 1.2


def start_bau():
    B.leer(); Z.himmel(180, 1.6, .34, .9, 1.25, seed=9.4); Z.sonne(180, 4, 1.5, 1.0)
    Z.wiese(); Z.bahn(True, 1100, 45, (0, 0), 7.0)
    r = np.random.default_rng(3)
    for k in range(22):
        Z.palme(r.uniform(-420, -190), r.choice([-1, 1]) * r.uniform(48, 170), r.uniform(10, 17), k + 80)
    Z.tower(-230, 86, 30); Z.terminal(-300, -240, 100, 116, 10)
    e = B.flugzeug(klappen=.55, hell=.55)
    B.lampe((60, -30, 10), (0, 0, 6), 14000, 9).visible_glossy = False
    B.lampe((14, 10, .4), (0, 0, 8), 2200, 5).visible_glossy = False
    B.kamera((3.0, -3.4, 1.05), (-60, .6, 7.2), 24)
    return e


def start(i, e):
    sc = bpy.context.scene
    sc.render.use_motion_blur = True
    sc.render.motion_blur_shutter = .45
    for f, q in ((0, -1), (1, 0), (2, 1)):
        x, h, n = start_lage((i + q) / 30)
        e.matrix_world = Matrix.Identity(4)
        B.setzen(e, (x, .4), 0, n, 0, h)
        e.rotation_mode = "QUATERNION"
        e.keyframe_insert("location", frame=f); e.keyframe_insert("rotation_quaternion", frame=f); e.keyframe_insert("scale", frame=f)
    sc.frame_set(1)
    cam, u = sc.camera, i / 34
    x, h, _ = start_lage(i / 30)
    B.richten(cam, (3.0, -3.4, 1.05), (min(x + 10, -7), .5, max(5.0, h * .92 + 3.0)), math.radians(-2 + 5 * u))
    cam.data.lens = 34 - 13 * u


if __name__ == "__main__":
    os.makedirs(ORD, exist_ok=True)
    name, b, h, n = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4])
    von, bis = (int(sys.argv[5]), int(sys.argv[6])) if len(sys.argv) > 6 else (0, N[name])
    schritt = int(os.environ.get("SCHRITT", 1))
    e = start_bau() if name == "start" else None
    for i in range(von, bis, schritt):
        p = f"{os.environ.get('ZIEL', ORD)}/{name}_{i:04d}.png"
        if os.path.exists(p):
            continue
        t = time.time()
        start(i, e) if name == "start" else globals()[name](i)
        B.rendern(p, b, h, n, int(os.environ.get("THREADS", 0)))
        print(name, i, f"{time.time() - t:.1f} s", flush=True)
