"""Bewegte 3D-Einstellungen mit durchsichtigem Hintergrund (30 Bilder/s); Himmel, Wolken, Dschungel, Blitze und Feuer kommen in video.py dazu.

  film.py <name> <proben> [von bis schritt]      -> raum/film/<name>_%03d.png und <name>.json (Bildpunkte für Feuer und Funken)
flug: Maschine im Gewitter · bruch: sie zerbricht · oben: Sitzreihe im freien Fall von oben · seite: dieselbe von schräg hinten,
sie kippt nach hinten, bis das Mädchen kopfüber hängt · kopf: kopfüber von schräg vorn (nicht mehr verwendet, der Umriss war schwer zu lesen)
suche: Suchflugzeug senkrecht von oben (ein Bild) · tragflaeche: Blick vom Fensterplatz hinter der Tragfläche (ein Bild, für bilder/fertig.py)"""
import json
import math
import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
import numpy as np
from mathutils import Matrix, Vector

import bau as B
import modelle as M

ORD = os.path.join(B.HERE, "film")
GR = dict(flug=(720, 1280), bruch=(720, 1280), oben=(880, 880), kopf=(880, 1160), seite=(960, 1040), suche=(520, 520), tragflaeche=(756, 1068))
N = dict(flug=66, bruch=60, oben=112, kopf=100, seite=112, suche=1, tragflaeche=1)
FPS = 30
Z = math.sin, math.cos
rot = lambda w, a: Matrix.Rotation(math.radians(w), 4, a)
weg = lambda x, y, z: Matrix.Translation((x, y, z))


def klar():
    sc = B.leer([(0, .05), (.45, .10), (.55, .20), (1, .34)], 1.0); sc.render.film_transparent = True; sc.render.image_settings.color_mode = "RGBA"
    sc.cycles.transparent_max_bounces = 16; return sc


def flug(i):
    t = i / FPS; klar(); e, _ = M.flugzeug(drehen=t * 47.0, hell=.62)
    e.matrix_world = weg(.25 * math.sin(2.9 * t), .5 * math.sin(2.1 * t + 1), .55 * math.sin(3.7 * t)) @ rot(-9 + 7 * math.sin(2.6 * t + .4), "X") @ rot(3 + 2.6 * math.sin(3.3 * t), "Y") @ rot(2.0 * math.sin(1.9 * t), "Z") @ weg(-14, 0, 0)
    B.lampe((6, 22, 26), (0, 0, 0), 26000, 14).visible_glossy = False; B.lampe((-30, -20, -6), (-6, 0, 0), 5200, 12).visible_glossy = False; B.lampe((24, -24, 8), (4, 0, 0), 9000, 9)
    u = i / N["flug"]; B.kamera((-29 + 3.5 * u, -14.5 + 1.5 * u, -7.5), (-2.2, .4, .3), 33, math.radians(24 - 5 * u)); return {}


def bruch(i):
    t = i / FPS; klar(); bx = 17.2; alles, T = M.flugzeug(drehen=t * 41, hell=.62, bruch=bx, laeuft=True, deck=.16); q = max(0.0, t - .10); k = 1 - math.exp(-3.2 * q)
    grund = rot(-14 - 10 * t, "X") @ rot(5 + 4 * t, "Y") @ weg(-14, 0, 0)
    vorn = weg(-1.2 * q - .4 * k, 0, -1.9 * q * q) @ weg(9, 0, 0) @ rot(-3 * k - 17 * q ** 1.5, "Y") @ rot(-10 * q, "X") @ weg(-9, 0, 0)
    hinten = weg(1.6 * k + 5.0 * q, -1.2 * k - 1.3 * q, 1.0 * k + .7 * q - .8 * q * q) @ weg(24, 0, 0) @ rot(15 * k + 27 * q, "Z") @ rot(11 * k + 20 * q, "Y") @ rot(30 * q, "X") @ weg(-24, 0, 0)
    rechts = vorn @ weg(.9 * k + 4.4 * q, 1.0 * k + 1.7 * q, 1.2 * k + 3.4 * q) @ weg(13, 1.2, -1) @ rot(15 * k + 44 * q, "X") @ rot(-26 * q, "Z") @ rot(24 * q, "Y") @ weg(-13, -1.2, 1)
    for n, m in (("vorn", vorn), ("links", vorn), ("hinten", hinten), ("rechts", rechts)):
        T[n].matrix_world = grund @ m
    alles.matrix_world = Matrix.Identity(4)
    for n, m in (("vorn", vorn), ("links", vorn), ("hinten", hinten), ("rechts", rechts)):
        T[n].parent = None; T[n].matrix_world = grund @ m
    if q > 0:
        M.truemmer(q, 170, 8, tuple((grund @ Vector((bx, 0, 0)))[:3])); M.truemmer(q, 60, 9, tuple((grund @ Vector((13.5, 1.6, -.6)))[:3]), .8)
    glut = 26000 * math.exp(-((t - .18) / .16) ** 2) + 5200 * (q > 0) * (.7 + .3 * math.sin(61 * t) * math.sin(37 * t))
    for p, w in (((bx + .2, 0, .2), 1.0), ((13.0, 2.0, -.2), .7)):          # Licht des Risses
        l = B.lampe(tuple((grund @ vorn @ Vector(p))[:3]), None, glut * w * .30, .4, art="POINT"); l.visible_glossy = False
    B.lampe((6, 22, 26), (0, 0, 0), 24000, 14).visible_glossy = False; B.lampe((-30, -20, -6), (-6, 0, 0), 5200, 12).visible_glossy = False; B.lampe((24, -24, 8), (4, 0, 0), 9000, 9)
    u = i / N["bruch"]; B.kamera((-27 - 2 * u, -21 - 3 * u, -6.5), (1.6 + 2.2 * u, .6, .4 + .6 * u), 30, math.radians(20 - 4 * u))
    P = {n: B.punkt2d(m @ Vector(p), 1.0, 1.0) for n, m, p in (("rissvorn", grund @ vorn, (bx - .3, 0, .3)), ("risshinten", grund @ hinten, (bx + .3, 0, .3)), ("wurzel", grund @ rechts, (12.8, 1.7, -.6)), ("motor", grund @ rechts, (9.6, 4.75, -.3)))}
    return P


def _licht_sitz(seite=False):
    """Hartes Hauptlicht und helle Kante von hinten, damit sich die Reihe vom Dschungel abhebt."""
    if seite:
        B.lampe((-3.2, 1.0, 3.2), (0, 0, 0), 420, .7); B.lampe((-2.2, -3.6, .6), (0, 0, 0), 300, .8); B.lampe((4.4, 2.6, 2.4), (0, 0, 0), 120, .9)
    else:
        B.lampe((-3.6, 2.6, 2.6), (0, 0, .1), 300, .6); B.lampe((3.8, -3.0, .6), (0, 0, .1), 220, .7); B.lampe((.6, -1.0, 5.5), (0, 0, .1), 22, 1.6)


def _reihe(R, t, wind=(0, 0, 1), mitte=(-.12, .12, -.62), griff=(), gurt=.60, kamera=None):
    e = M.leerobjekt("reihe"); w = np.array(R.to_3x3().inverted() @ Vector(wind).normalized()); M.sitzreihe(e, w, t, gurt); M.maedchen(e, w, t, -1, 1900, griff, None if kamera is None else np.array(R.to_3x3().inverted() @ Vector(kamera))); e.matrix_world = R @ weg(*mitte); return e


def oben(i):
    """Kamera fällt senkrecht über der Reihe mit: Blick auf das Mädchen im Gurt; Haare, Arme und Gurte wehen im Fahrtwind."""
    t = i / FPS; klar(); R = rot(196 + 24 * t + 9 * math.sin(1.1 * t), "Z") @ rot(-13 + 23 * math.sin(1.45 * t + .5), "Y") @ rot(15 * math.sin(1.9 * t + .6), "X")
    _reihe(R, t, (.62 * math.cos(2.6 + .7 * t), .62 * math.sin(2.6 + .7 * t), .9), kamera=(0, 0, 1)); _licht_sitz()
    B.kamera((0, 0, 4.9), (0, 0, 0), 60, 0); bpy.context.scene.camera.rotation_euler = (0, 0, 0); return {}


def kopf(i):
    """Kopfüber im Gurt, von schräg vorn auf gleicher Höhe; Haare und Arme wehen nach oben."""
    t = i / FPS; klar(); R = rot(9 * math.sin(1.7 * t), "Y") @ rot(180 + 12 * math.sin(1.3 * t + .8), "X") @ rot(-4 + 9 * t, "Z"); _reihe(R, t, (.18 * math.sin(2.2 * t), .12, 1)); _licht_sitz(True)
    B.kamera((2.5, 4.3, .30 + .25 * math.sin(1.1 * t)), (.10, .10, -.02), 74, math.radians(5 * math.sin(.9 * t))); return {}


def seite(i):
    """Von schräg hinten auf gleicher Höhe: Sitzlehnen, Mädchen, Haare und Beine geben einen klaren Umriss. Die Reihe kippt in 3,7 s um 150 Grad."""
    t = i / FPS; klar(); R = rot(-18 - 41 * t - 5 * math.sin(2.3 * t), "Y") @ rot(24 - 2.6 * t + 4 * math.sin(1.4 * t), "Z") @ rot(5 * math.sin(1.8 * t + .5), "X")
    _reihe(R, t, (.06 - .09 * t + .10 * math.sin(2.4 * t), .05, 1), (-.12, .30, -.70), (1,), .16, (.25, -1, .1))
    B.lampe((-3.0, -1.2, 3.4), (0, 0, 0), 235, .5); B.lampe((2.6, -3.8, .8), (0, 0, 0), 95, .9); B.lampe((-4.2, 2.8, 1.8), (0, 0, 0), 150, .6)
    B.kamera((0, -4.55, .34), (0, 0, .27), 60, math.radians(3 * math.sin(1.1 * t))); return {}


def suche(i):
    klar(); e, _ = M.flugzeug(drehen=.4, hell=.75); e.matrix_world = weg(-15.5, 0, 0); B.lampe((-20, 16, 40), (0, 0, 0), 60000, 12); B.kamera((0, 0, 60), (0, 0, 0), 64); bpy.context.scene.camera.rotation_euler = (0, 0, math.radians(-90)); return {}


def tragflaeche(i):
    klar(); M.flugzeug(drehen=.9, hell=.55); B.lampe((4, 26, 22), (12, 7, 0), 30000, 10).visible_glossy = False; B.lampe((30, 14, 10), (12, 7, 0), 5200, 8); B.lampe((-14, 18, -4), (10, 8, 0), 6000, 8); B.kamera((18.6, 1.95, .75), (11.4, 8.4, -.60), 26, math.radians(6)); return {}


if __name__ == "__main__":
    name, proben = sys.argv[1], int(sys.argv[2]); von, bis, schritt = (int(q) for q in sys.argv[3:6]) if len(sys.argv) > 5 else (0, N[name], 1)
    os.makedirs(ORD, exist_ok=True); ziel = os.environ.get("ZIEL", ORD); os.makedirs(ziel, exist_ok=True); b, h = GR[name]; f = float(os.environ.get("KLEIN", 1)); b, h = int(b * f), int(h * f); t0 = time.time()
    for i in range(von, bis, schritt):
        p = f"{ziel}/{name}_{i:03d}.png"
        if os.path.exists(p) and not os.environ.get("NEU"):
            continue
        q = globals()[name](i)
        if q:
            json.dump(q, open(p[:-4] + ".json", "w"))
        B.rendern(p, b, h, proben, int(os.environ.get("FAEDEN", 0)))
        if i % 10 == 0 or schritt > 1:
            print(f"BILD {name} {i} {time.time() - t0:.0f} s", flush=True)
    print("FERTIG", name, flush=True)
