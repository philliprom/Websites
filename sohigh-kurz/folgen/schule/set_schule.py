"""Bühnenbilder „In die Schule eingebrochen“: Klassenzimmer in den Ferien (Stühle hochgestellt) und verschneiter Schulhof.

Klasse: das Klassenzimmer aus „Der Feueralarm“ (feueralarm-teil1/set_klasse.py), ebenerdig, ohne erste Tischreihe, mit kaputtem Fenster.
  Tafel bei y = 6 (Blick +Y), Fensterwand x = −4, Flurtür x = +4 bei y = 4,55.
Hof: Schulfassade entlang X bei y = 0, Hof nach −Y, Eingang bei x = 0, Klassenfenster bei x = 3,6.
"""
import importlib.util
import math
import os
import random

import bpy

import kulissen as KU
import pfad
import props as P
import toon as T
from set_strasse import tanne

_p = os.path.join(pfad.HERE, "..", "feueralarm-teil1", "set_klasse.py")
_s = importlib.util.spec_from_file_location("set_klasse_alt", _p)
K = importlib.util.module_from_spec(_s)
_s.loader.exec_module(K)

FENSTER_Y = 1.15                       # Mitte des kaputten Fensters (x = −4)
PLATZ = (-0.33, 1.6)                   # dein Platz (erste Reihe, Mitte), Blick +Y
TAFEL_Y = 5.93
TUER = (3.94, 5.05)                    # Scharnier der Flurtür
ALARM = (2.95, 5.9, 2.28)
N_SCHERBEN = 22
DEKO = ((-2.6, 4.6, 0.30), (-1.0, 3.4, 0.22), (0.9, 4.9, 0.18), (2.2, 3.7, 0.30), (-2.0, 1.6, 0.25), (0.9, 1.5, 0.28), (2.7, 1.0, 0.2), (-0.6, -0.6, 0.3), (1.8, -1.4, 0.24), (-2.6, -1.0, 0.2))      # Papierflocken an der Decke
HOF_FENSTER = (2.65, 4.55, 0.95, 2.6)  # Klassenfenster von außen (x0, x1, z0, z1)


def _alt_tex(name):
    p = pfad.asset(name)
    return p if os.path.exists(p) else os.path.join(K.A, name)


def _weg(*anf):
    """Teile des alten Klassenzimmers samt Anhang entfernen."""
    namen = [o.name for o in bpy.data.objects if o.name.startswith(anf)]
    namen += [c.name for n in namen for c in bpy.data.objects[n].children_recursive]
    for n in dict.fromkeys(namen):
        if n in bpy.data.objects:
            bpy.data.objects.remove(bpy.data.objects[n], do_unlink=True)


def sirene(name="alarm"):
    """Alarmleuchte: roter Sockel, leuchtende Kuppel (beweglicher Teil alarm_licht)."""
    piv = T.empty(name, ALARM)
    T.box(f"{name}_kasten", (0.50, 0.24, 0.22), T.mat("Alarm_kasten", "#f4f4f0"), loc=(0, -0.04, -0.2), parent=piv, line=0.007, bevel=0.03)
    T.cylinder(f"{name}_sockel", 0.19, 0.08, T.mat("Alarm_dunkel", "#33363f"), loc=(0, -0.04, -0.05), parent=piv, line=0.006)
    l = T.empty(f"{name}_licht", (0, -0.04, 0.0), piv)
    T.ellipsoid(f"{name}_kuppel", (0.33, 0.33, 0.44), T.mat("L_alarm", "#ff3b30"), loc=(0, 0, 0.06), parent=l, line=0.007)
    T.box(f"{name}_spiegel", (0.2, 0.02, 0.16), T.mat("L_alarm_hell", "#ffd0a0"), loc=(0, -0.15, 0.1), parent=l, line=0.003)
    return piv, l


class Klasse:
    OHNE_SCHATTEN = ("wand_", "decke", "pfeiler_", "flur_wand", "flur_decke", "flur_ende", "lampe_", "hof_haus", "wimpel_", "so_")

    @staticmethod
    def bauen():
        K.tex = _alt_tex
        K.ROWS = (1.6, 0.0, -1.6)
        K.build(people=False, outside=False)
        T.mat("Wand", "#ffdf9e")                             # das alte Zimmer bekommt warme Wände und einen hellen Boden
        T.mat("Linoleum", "#d9b98c")
        T.mat("Decke", (1.50, 1.46, 1.37))
        _weg("lautsprecher", "regler", "flurtuer", "fenster_pfosten_1_0.0", "tafel_dummy")
        # Ferien: Stühle stehen kopfüber auf den Tischen (nur deiner nicht)
        for cx in K.COLS:
            for ry in K.ROWS:
                for sx in (-1, 1):
                    x = cx + sx * K.SEAT_DX
                    e = bpy.data.objects.get(f"stuhl_{x:.2f}_{ry - 0.05:.2f}")
                    if e is None:
                        print("FEHLER: Stuhl fehlt", x, ry)
                        continue
                    if abs(x - PLATZ[0]) < 0.01 and ry == PLATZ[1]:
                        continue
                    e.location = (x, ry + 0.37, 1.22)
                    e.rotation_euler = (0, math.pi, 0)
        _weg("heft_", "etui_", "flasche_")
        # Farbe ins Zimmer: türkiser Sockel rundum, Wimpelketten
        so = T.mat("Sockel_tuerkis", "#3fa7b5")
        T.box("so_vorn", (8.0, 0.02, 0.86), so, loc=(0, 5.985, 0.43), line=0.004)
        T.box("so_hinten", (8.0, 0.02, 0.86), so, loc=(0, -2.985, 0.43), line=0.004)
        T.box("so_rechts", (0.02, 7.0, 0.86), so, loc=(3.985, 0.5, 0.43), line=0.004)
        T.box("so_rechts_b", (0.02, 0.9, 0.86), so, loc=(3.985, 5.55, 0.43), line=0.004)
        T.box("so_links", (0.02, 9.0, 0.86), so, loc=(-3.985, 1.5, 0.43), line=0.004)
        for k, (a, b) in enumerate((((-3.9, 5.6, 2.98), (3.9, 5.6, 2.98)), ((-3.9, -2.6, 2.98), (3.9, 2.4, 2.98)), ((3.9, -2.6, 2.98), (-3.9, 2.9, 2.98)))):
            KU.wimpel(f"wimpel_{k}", a, b, n=17, tief=0.22)
        # Glasreste, Schnee auf der Fensterbank, Scherben am Boden
        KU.zacken("rest", "y", -3.98, FENSTER_Y - 0.93, FENSTER_Y + 0.93, 0.97, 2.49, n=17, tief=0.30, seed=8)
        T.box("bank_schnee", (0.3, 1.7, 0.07), T.mat("Schneeboden", "#eaf1fb"), loc=(-3.92, FENSTER_Y, 0.95), line=0.005, bevel=0.03)
        rnd = random.Random(3)
        for k in range(18):
            g = rnd.uniform(0.05, 0.12)
            a = rnd.uniform(0, 6.28)
            x, y = rnd.uniform(-3.7, -2.3), rnd.uniform(0.3, 2.3)
            pts = [(x + g * math.cos(a + b), y + g * math.sin(a + b)) for b in (0, 2.2, 4.1)]
            o = KU._dreieck(f"bodenglas_{k}", "x", 0.0, [(p[0] - x, p[1] - y) for p in pts], T.mat("Scherbe", "#cdeafa"), line=0.003)
            o.location = (x, y, 0.012)
            o.rotation_euler = (math.radians(90), 0, 0)
        # Flur hinter der Tür
        T.box("flur_boden", (3.4, 5.0, 0.1), T.mat("Linoleum", "#d9b98c"), loc=(5.8, 4.5, -0.05), line=0)
        T.box("flur_wand", (0.1, 5.0, 3.1), T.mat("Flurwand", "#ffd98a"), loc=(7.2, 4.5, 1.55), line=0)
        T.box("flur_streifen", (0.11, 5.0, 0.9), T.mat("Flursockel", "#4aa3b8"), loc=(7.19, 4.5, 0.45), line=0)
        T.box("flur_decke", (3.4, 5.0, 0.1), T.mat("Decke", (1.50, 1.46, 1.37)), loc=(5.8, 4.5, 3.15), line=0)
        for s, y in ((-1, 2.2), (1, 6.8)):
            T.box(f"flur_ende_{s}", (3.4, 0.1, 3.1), T.mat("Flurwand2", "#f4c46c"), loc=(5.8, y, 1.55), line=0)
        for k in range(5):
            T.box(f"flur_haken_{k}", (0.1, 0.05, 0.05), T.mat("Metall", "#5d6672"), loc=(7.1, 3.6 + 0.4 * k, 1.5), line=0.003)
        for z, h_ in ((1.06, 2.12),):
            T.box("tz_a", (0.16, 0.08, h_), T.mat("Metall", "#5d6672"), loc=(3.96, 4.01, z), line=0.007)
            T.box("tz_b", (0.16, 0.08, h_), T.mat("Metall", "#5d6672"), loc=(3.96, 5.09, z), line=0.007)
            T.box("tz_c", (0.16, 1.16, 0.08), T.mat("Metall", "#5d6672"), loc=(3.96, 4.55, 2.14), line=0.007)
        KU.bild("schild_alarm", "schild_alarm", (0.60, 0.30), (ALARM[0], 5.97, ALARM[2] - 0.52))
        # Winter vor den Fenstern
        T.box("hof_schnee", (40, 60, 0.1), T.mat("Schneeboden", "#eaf1fb"), loc=(-24.3, 2, -0.55), line=0)
        KU.bild("hof_himmel", "himmel", (70, 39), (-38, 3, 10), rot=(90, 0, 90))
        for k, (x, y, h_) in enumerate(((-11, -3.6, 4.2), (-13, 4.6, 5.0), (-9.5, 7.2, 3.6), (-15, 0.4, 5.4), (-12, 11, 4.6))):
            tanne(f"hof_tanne_{k}", x, y, h_)
        for k, (y, f) in enumerate(((-8, "#d98a6a"), (1.5, "#7fa8c9"), (11, "#e0b860"))):
            e = T.empty(f"hof_haus_{k}", (-26, y, 0), rot=(0, 0, 90))
            vorher = set(bpy.data.objects)
            KU.haus(f"hof_haus_{k}_g", 0, 0, 7.5, 5.2, f, seed=k, front=-1, z=-0.6)
            for o in set(bpy.data.objects) - vorher:
                if o.parent is None:
                    o.parent = e

    @staticmethod
    def beweglich():
        out = []
        out += KU.scherben(N_SCHERBEN, seed=7)
        for k, (x, y, l) in enumerate(DEKO):
            out.append(KU.flocke(f"deko_{k}", (x, y, 3.08), laenge=l, r=0.17 + 0.03 * (k % 3), farbe=("#ffffff", "#bfe6ff", "#ffe08a")[k % 3]))
        out.append(KU.tuerblatt("flurtuer", (TUER[0], TUER[1], 0), -90, b=1.0, farbe="#c98a4a", glas="#cfe6f2"))
        a, l = sirene()
        out += [a, l]
        for nm, dy in (("eins", 0.012), ("eins_stern", 0.018)):
            e = T.empty(nm)
            KU.bild(f"{nm}_bild", "tafel_" + nm, (3.66, 1.2), (0, 0, 0), parent=e)
            e.location = (0.3, TAFEL_Y - dy, 1.56)
            out.append(e)
        b = T.empty("klassenbuch")                            # aufgeklappt, Seite nach −Y
        T.box("kb_deckel", (0.50, 0.03, 0.37), T.mat("KB_blau", "#245896"), loc=(0, 0.016, 0), parent=b, line=0.005)
        KU.bild("kb_seite", "klassenbuch", (0.47, 0.342), (0, -0.0035, 0), parent=b)
        out.append(b)
        s = T.empty("jstuhl")                                 # dein Stuhl (Lehne hinten = −Y, wenn er nach +Y schaut)
        st, me = T.mat("Stuhl", "#3d6fb0"), T.mat("Metall", "#5d6672")
        T.box("js_sitz", (0.42, 0.40, 0.03), st, loc=(0, 0, 0.45), parent=s, line=0.006, bevel=0.012)
        T.box("js_lehne", (0.42, 0.03, 0.26), st, loc=(0, -0.21, 0.74), parent=s, line=0.006, bevel=0.012)
        for dx in (-0.18, 0.18):
            for dy in (-0.17, 0.17):
                T.cylinder(f"js_bein_{dx}_{dy}", 0.012, 0.45, me, loc=(dx, dy, 0.225), parent=s, line=0.004, segs=8)
            T.cylinder(f"js_holm_{dx}", 0.012, 0.30, me, loc=(dx, -0.205, 0.6), parent=s, line=0.004, segs=8)
        out.append(s)
        kr = T.empty("kreide")
        T.cylinder("kreide_k", 0.014, 0.11, T.mat("Kreideweiss", "#ffffff"), parent=kr, line=0.003, segs=10)
        out.append(kr)
        out.append(taschenlampe())
        return out

    anziehen = staticmethod(lambda nm, key, R: None)


def taschenlampe(name="lampe"):
    """Taschenlampe in der Faust, leuchtet nach −Y."""
    e = T.empty(name)
    T.cylinder(f"{name}_griff", 0.024, 0.17, T.mat("TL_schwarz", "#25272e"), loc=(0, 0.03, 0), parent=e, axis="Y", line=0.004, segs=16)
    T.cylinder(f"{name}_kopf", 0.046, 0.06, T.mat("TL_gelb", "#f2c230"), loc=(0, -0.085, 0), parent=e, axis="Y", line=0.004, segs=18)
    T.cylinder(f"{name}_glas", 0.038, 0.012, T.mat("L_tl", "#fff6c4"), loc=(0, -0.118, 0), parent=e, axis="Y", line=0, segs=18)
    return e


class Hof:
    @staticmethod
    def bauen():
        fa, so, rm = T.mat("Fassade_gelb", "#ffc766"), T.mat("Fassade_rot", "#d9604a"), T.mat("Rahmen_weiss", "#fbf8f0")
        gl, gd = T.mat("Glas_blau", "#8fc0e6"), T.mat("Glas_dunkel", "#35506e")
        fx0, fx1, fz0, fz1 = HOF_FENSTER
        untere = [(-8.6, -6.7), (-5.4, -3.5), (fx0, fx1), (5.8, 7.7)]
        loch = [(a, b, 0.95, 2.6) for a, b in untere] + [(-1.0, 1.0, 0.0, 2.45)]
        KU.wand("fassade_unten", "x", 0.1, -10, 9, 3.3, sorted(loch), fa, dicke=0.2)
        obere = [(a, b, 4.25, 5.9) for a, b in untere] + [(-0.95, 0.95, 4.25, 5.9)]
        KU.wand("fassade_oben", "x", 0.1, -10, 9, 3.5, sorted(obere), fa, dicke=0.2, z0=3.3)
        T.box("sockel", (19, 0.28, 0.55), so, loc=(-0.5, 0.08, 0.275), line=0.006)
        T.box("sims", (19.2, 0.34, 0.14), rm, loc=(-0.5, 0.0, 3.3), line=0.008)
        T.box("sims_schnee", (19.1, 0.3, 0.08), T.mat("Schneeboden", "#eaf1fb"), loc=(-0.5, -0.02, 3.41), line=0.006, bevel=0.03)
        for j, (a, b) in enumerate(untere):
            for z0, z1 in ((0.95, 2.6), (4.25, 5.9)):
                kaputt = (a == fx0 and z0 < 2)
                KU.rahmen(f"fe_{j}_{z0}", "x", -0.02, a, b, z0, z1, rm, tiefe=0.12, mitte=() if kaputt else ((a + b) / 2,), bank=(0.26, -1))
                T.box(f"fe_schnee_{j}_{z0}", (b - a + 0.16, 0.22, 0.06), T.mat("Schneeboden", "#eaf1fb"), loc=((a + b) / 2, -0.15, z0 + 0.0), line=0.005, bevel=0.02)
                if kaputt:
                    continue
                T.box(f"fe_glas_{j}_{z0}", (b - a, 0.03, z1 - z0), gl if z0 > 2 else gd, loc=((a + b) / 2, 0.06, (z0 + z1) / 2), line=0)
                for s in (-0.45, 0.35):
                    o = T.box(f"fe_glanz_{j}_{z0}_{s}", (0.12, 0.034, (z1 - z0) * 1.05), T.mat("Glas_glanz", "#b9dcf5"), loc=((a + b) / 2 + s, 0.055, (z0 + z1) / 2), line=0)
                    o.rotation_euler[1] = math.radians(24)
        KU.rahmen("fe_mitte", "x", -0.02, -0.95, 0.95, 4.25, 5.9, rm, tiefe=0.12, mitte=(0.0,), bank=(0.26, -1))
        T.box("fe_mitte_glas", (1.9, 0.03, 1.65), gl, loc=(0, 0.06, 5.07), line=0)
        # Papiersterne in den Fenstern
        for k, (x, z, f) in enumerate(((-8.1, 2.1, "#ffd34d"), (-7.1, 1.7, "#ff8a8a"), (-4.9, 2.2, "#ffffff"), (-4.0, 1.8, "#ffd34d"), (6.3, 2.1, "#ffffff"), (7.2, 1.75, "#ff8a8a"))):
            stern_papier(f"stern_{k}", x, 0.03, z, 0.17, f)
        # hinter dem Klassenfenster: dunkles Zimmer mit Tafel
        T.box("innen_wand", (4.2, 0.1, 3.2), T.mat("Innen", "#8fae9a"), loc=(3.6, 3.2, 1.6), line=0)
        T.box("innen_boden", (4.2, 3.2, 0.1), T.mat("Innenboden", "#8a7f6c"), loc=(3.6, 1.7, -0.02), line=0)
        T.box("innen_decke", (4.2, 3.2, 0.1), T.mat("Innendecke", "#b9b5a6"), loc=(3.6, 1.7, 3.1), line=0)
        for s in (-1, 1):
            T.box(f"innen_seite_{s}", (0.1, 3.2, 3.2), T.mat("Innen2", "#7d9a88"), loc=(3.6 + s * 2.1, 1.7, 1.6), line=0)
        KU.bild("innen_tafel", "tafel", (2.6, 0.85), (3.6, 3.13, 1.6))
        # Eingang: Glastür mit Schild, Vordach, Stufen
        for s in (-1, 1):
            T.box(f"tuer_{s}", (0.98, 0.07, 2.4), T.mat("Tuer_blau", "#245896"), loc=(s * 0.5, 0.08, 1.2), line=0.008)
            T.box(f"tuer_glas_{s}", (0.74, 0.075, 1.6), gd, loc=(s * 0.5, 0.078, 1.45), line=0.005)
            T.cylinder(f"tuer_griff_{s}", 0.02, 0.5, T.mat("Griff", "#d9dde3"), loc=(s * 0.1, -0.02, 1.15), line=0.004)
        T.box("vordach", (3.4, 1.5, 0.16), T.mat("Tuer_blau", "#245896"), loc=(0, -0.7, 2.62), line=0.01)
        T.box("vordach_schnee", (3.36, 1.46, 0.14), T.mat("Schneeboden", "#eaf1fb"), loc=(0, -0.7, 2.76), line=0.008, bevel=0.05)
        for s in (-1, 1):
            T.cylinder(f"saeule_{s}", 0.06, 2.6, T.mat("Rahmen_weiss", "#fbf8f0"), loc=(s * 1.55, -1.32, 1.3), line=0.006)
        KU.bild("schild_ferien", "schild_ferien", (0.80, 0.55), (-0.5, 0.03, 1.72))
        T.box("schild_ferien_r", (0.84, 0.02, 0.59), T.mat("Schildrand", "#ffffff"), loc=(-0.5, 0.042, 1.72), line=0.005)
        KU.bild("schild_schule", "schild_schule", (4.0, 0.6), (0, -0.03, 3.78))
        T.box("schild_schule_r", (4.1, 0.05, 0.7), rm, loc=(0, 0.0, 3.78), line=0.008)
        # Banner an den linken Fenstern
        KU.bild("banner", "banner", (5.0, 1.056), (-6.05, -0.235, 3.42))
        T.box("banner_r", (5.06, 0.03, 1.1), T.mat("Bannerrand", "#c9402f"), loc=(-6.05, -0.215, 3.42), line=0.006)
        # Hof
        KU.schneeland("hof", -26, 26, -26, 0.0, z=0.0, seed=4, huegel=18, frei=((0, -3.4, 3.2), (-5, -3, 3), (4, -3, 3), (-9, -3, 3), (8, -3, 3), (0, -7, 2.6), (4, -7, 2)))
        T.box("weg", (26, 2.4, 0.02), T.mat("Weg_matsch", "#cfdbea"), loc=(0, -2.6, 0.005), line=0)
        for k in range(5):                                   # Fahrradständer mit Schnee
            T.torus(f"radst_{k}", 0.36, 0.022, T.mat("Griff", "#d9dde3"), loc=(6.0 + 0.5 * k, -1.0, 0.3), axis="X", line=0.004)
        KU.sitzbank("bank_1", -3.0, -0.95)
        for k, (x, y, h_) in enumerate(((-11.5, -3.2, 4.4), (11.5, -2.4, 5.0), (-12.5, -9.5, 5.2), (12.8, -9, 4.4), (-4.8, -17, 5), (7.2, -18, 5.6), (1.5, -19, 4.6))):
            tanne(f"ta_{k}", x, y, h_)
        for k, (x, b_, h_, f) in enumerate(((-15, 7, 5.2, "#d98a6a"), (-6, 7.5, 6, "#7fa8c9"), (3, 7, 5.2, "#e0b860"), (12, 7.5, 6, "#b48ac0"))):
            KU.haus(f"nachbar_{k}", x, -21.5, b_, h_, f, seed=k + 2, front=1)
        KU.himmel_rund("himmel", "himmel", mitte=(0, -7), start=22)
        # Basketballkorb
        T.cylinder("korb_mast", 0.07, 3.2, T.mat("Mast", "#5d6672"), loc=(8.6, -6.2, 1.6), line=0.006)
        T.box("korb_brett", (0.06, 1.3, 0.9), rm, loc=(8.3, -6.2, 3.1), line=0.008)
        T.torus("korb_ring", 0.22, 0.02, T.mat("Korbring", "#ff6a2a"), loc=(8.02, -6.2, 2.85), axis="Z", line=0.004)

    @staticmethod
    def beweglich():
        out = KU.scherben(12, seed=9)
        fx0, fx1, fz0, fz1 = HOF_FENSTER
        sb = T.empty("scheibe", ((fx0 + fx1) / 2, 0.0, (fz0 + fz1) / 2))               # noch heile Scheibe
        T.box("scheibe_g", (fx1 - fx0, 0.02, fz1 - fz0), T.mat("Glas_dunkel", "#35506e"), parent=sb, line=0)
        for dx in (-0.5, 0.0, 0.42):
            T.box(f"scheibe_gl_{dx}", (0.13, 0.024, (fz1 - fz0) * 1.02), T.mat("Glas_glanz", "#b9dcf5"), loc=(dx, 0, 0), parent=sb, line=0).rotation_euler[1] = math.radians(22)
        T.box("scheibe_m", (0.06, 0.05, fz1 - fz0), T.mat("Rahmen_weiss", "#fbf8f0"), parent=sb, line=0.005)
        out.append(sb)
        s = T.empty("karre")                                 # Sackkarre, Fahrtrichtung −Y (Griffe hinten bei +Y)
        m, r = T.mat("Karre_rot", "#e0342e"), T.mat("Reifen", "#23252b")
        for dx in (-0.2, 0.2):
            P._stab(f"ka_holm_{dx}", (dx, 0.05, 0.1), (dx, 0.62, 1.16), 0.02, m, s, 0.005)
            T.cylinder(f"ka_rad_{dx}", 0.15, 0.07, r, loc=(dx * 1.45, 0.1, 0.15), parent=s, axis="X", line=0.006, segs=22)
            T.cylinder(f"ka_nabe_{dx}", 0.05, 0.08, T.mat("Griff", "#d9dde3"), loc=(dx * 1.45, 0.1, 0.15), parent=s, axis="X", line=0.003, segs=14)
        for u in (0.25, 0.55, 0.85):
            P._stab(f"ka_quer_{u}", (-0.2, 0.05 + 0.57 * u, 0.1 + 1.06 * u), (0.2, 0.05 + 0.57 * u, 0.1 + 1.06 * u), 0.014, m, s, 0.004)
        T.box("ka_schaufel", (0.5, 0.42, 0.03), m, loc=(0, -0.14, 0.09), parent=s, line=0.006)
        st, me = T.mat("Stuhl", "#3d6fb0"), T.mat("Metall", "#5d6672")                       # der Stuhl steht auf der Schaufel (Blick −Y)
        z = 0.11
        T.box("ks_sitz", (0.42, 0.40, 0.03), st, loc=(0, -0.13, z + 0.45), parent=s, line=0.006, bevel=0.012)
        T.box("ks_lehne", (0.42, 0.03, 0.26), st, loc=(0, 0.08, z + 0.74), parent=s, line=0.006, bevel=0.012)
        for dx in (-0.18, 0.18):
            for dy in (-0.30, 0.04):
                T.cylinder(f"ks_bein_{dx}_{dy}", 0.012, 0.45, me, loc=(dx, dy, z + 0.225), parent=s, line=0.004, segs=8)
            T.cylinder(f"ks_holm_{dx}", 0.012, 0.30, me, loc=(dx, 0.075, z + 0.6), parent=s, line=0.004, segs=8)
        out.append(s)
        return out

    anziehen = staticmethod(lambda nm, key, R: None)


def stern_papier(name, x, y, z, r, farbe):
    """Fünfzackiger Papierstern (Vorderseite −Y)."""
    pts = []
    for j in range(10):
        a = math.radians(90 + 36 * j)
        rr = r if j % 2 == 0 else r * 0.42
        pts.append((rr * math.cos(a), rr * math.sin(a)))
    P._prisma(name, pts, 0.012, T.mat(f"Stern_{farbe}", farbe), loc=(x, y, z), line=0.004)
