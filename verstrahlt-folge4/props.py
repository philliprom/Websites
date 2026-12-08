"""Requisiten für SO HIGH · Folge 2: Nikolausstiefel mit Schokolade, Schoko-Nikolaus, Energydose, Lichterkette,
Folienpapierchen. Werden in den Sets und als Dinge in der Hand (render_shot.hand_props) gebaut.
"""
import math
import random

from mathutils import Vector

import toon as T


def _stab(name, p0, p1, r, mat, parent=None, line=0.0):
    """Zylinder von p0 nach p1 (Kabel)."""
    p0, p1 = Vector(p0), Vector(p1)
    d = p1 - p0
    e = T.empty(f"{name}_achse", tuple(p0), parent)
    e.rotation_mode = "QUATERNION"
    e.rotation_quaternion = d.normalized().to_track_quat("Z", "Y")
    T.cylinder(name, r, d.length, mat, loc=(0, 0, d.length / 2), parent=e, line=line, segs=6)
    return e


def schoko_nikolaus(name, parent=None, loc=(0, 0, 0), s=1.0, rot=0.0, kipp=(0, 0)):
    """Schoko-Nikolaus in roter Folie (Höhe ≈ 0,19 m bei s = 1), Fuß im Ursprung."""
    piv = T.empty(name, loc, parent)
    piv.rotation_euler = (math.radians(kipp[0]), math.radians(kipp[1]), math.radians(rot))
    rot_m = T.mat("Folie_rot", "#d42a32")
    gold = T.mat("Folie_gold", "#e8b83a")
    haut = T.mat("Folie_haut", "#f2cfb0")
    weiss = T.mat("Folie_weiss", "#f6f4ef")
    T.cylinder(f"{name}_koerper", 0.042 * s, 0.11 * s, rot_m, loc=(0, 0, 0.055 * s), parent=piv, line=0.003, segs=16,
               r2=0.032 * s)
    T.cylinder(f"{name}_guertel", 0.038 * s, 0.012 * s, gold, loc=(0, 0, 0.06 * s), parent=piv, line=0, segs=16)
    T.ellipsoid(f"{name}_kopf", (0.062 * s, 0.06 * s, 0.062 * s), haut, loc=(0, 0, 0.135 * s), parent=piv, line=0.003,
                segs=14, rings=8)
    T.ellipsoid(f"{name}_bart", (0.058 * s, 0.032 * s, 0.05 * s), weiss, loc=(0, -0.022 * s, 0.118 * s), parent=piv,
                line=0.002, segs=12, rings=6)
    T.cylinder(f"{name}_muetze", 0.033 * s, 0.065 * s, rot_m, loc=(0, 0.004 * s, 0.185 * s), parent=piv, line=0.003,
               segs=14, r2=0.004 * s)
    T.ellipsoid(f"{name}_bommel", (0.016 * s, 0.016 * s, 0.016 * s), weiss, loc=(0, 0.004 * s, 0.22 * s), parent=piv,
                line=0.002, segs=8, rings=6)
    return piv


def stiefel(name, parent=None, loc=(0, 0, 0), rot=0.0, voll=True, s=1.0, line=0.005):
    """Roter Filz-Nikolausstiefel mit weißem Pelzrand (Spitze nach −Y), gefüllt mit Schoko-Nikolaus, Mandarinen,
    Goldtalern und Nüssen. Sohle im Ursprung."""
    piv = T.empty(name, loc, parent)
    piv.rotation_euler[2] = math.radians(rot)
    rot_m = T.mat("Stiefel_rot", "#c8242e")
    pelz = T.mat("Pelz", "#f4f1ea")
    sohle = T.mat("Stiefel_sohle", "#3a2a24")
    T.cylinder(f"{name}_schaft", 0.085 * s, 0.25 * s, rot_m, loc=(0, 0.03 * s, 0.17 * s), parent=piv, line=line, segs=20,
               r2=0.09 * s)
    T.ellipsoid(f"{name}_fuss", (0.17 * s, 0.30 * s, 0.15 * s), rot_m, loc=(0, -0.06 * s, 0.075 * s), parent=piv,
                line=line)
    T.ellipsoid(f"{name}_sohle", (0.175 * s, 0.31 * s, 0.05 * s), sohle, loc=(0, -0.06 * s, 0.012 * s), parent=piv,
                line=line * 0.8)
    T.torus(f"{name}_rand", 0.09 * s, 0.03 * s, pelz, loc=(0, 0.03 * s, 0.295 * s), parent=piv, line=line * 0.8,
            axis="Z", segs=24, rsegs=8)
    T.cylinder(f"{name}_innen", 0.08 * s, 0.01 * s, T.mat("Stiefel_innen", "#5e1216"), loc=(0, 0.03 * s, 0.288 * s),
               parent=piv, line=0, segs=20)
    if voll:
        schoko_nikolaus(f"{name}_schoko", piv, (0.015 * s, 0.045 * s, 0.25 * s), s=1.05 * s, rot=-8, kipp=(-8, 6))
        orange = T.mat("Mandarine", "#f08a1c")
        for k, (x, y, z) in enumerate(((-0.05, 0.0, 0.31), (0.055, 0.07, 0.305))):
            T.ellipsoid(f"{name}_mandarine_{k}", (0.07 * s, 0.07 * s, 0.062 * s), orange, loc=(x * s, y * s, z * s),
                        parent=piv, line=line * 0.7, segs=14, rings=8)
        gold = T.mat("Folie_gold", "#e8b83a")
        for k, (x, y, z, a) in enumerate(((-0.03, 0.09, 0.30, 30), (0.06, -0.01, 0.31, -25), (-0.07, 0.06, 0.295, 60))):
            o = T.cylinder(f"{name}_taler_{k}", 0.024 * s, 0.006 * s, gold, loc=(x * s, y * s, z * s), parent=piv,
                           line=0.002, segs=14)
            o.rotation_euler = (math.radians(a), math.radians(a * 0.5), 0)
        nuss = T.mat("Nuss", "#8a5a32")
        T.ellipsoid(f"{name}_nuss", (0.04 * s, 0.034 * s, 0.036 * s), nuss, loc=(0.0, -0.02 * s, 0.30 * s), parent=piv,
                    line=0.002, segs=10, rings=6)
    return piv


def dose(name, parent=None, loc=(0, 0, 0), rot=(0, 0, 0), line=0.004):
    """Leere Energydose (Fantasiemarke: neongrün mit weißem Band), Boden im Ursprung."""
    piv = T.empty(name, loc, parent)
    piv.rotation_euler = tuple(math.radians(a) for a in rot)
    T.cylinder(f"{name}_koerper", 0.033, 0.122, T.mat("Dose_gruen", "#4fe04a"), loc=(0, 0, 0.061), parent=piv, line=line,
               segs=14)
    T.cylinder(f"{name}_band", 0.0335, 0.03, T.mat("Dose_band", "#f4f4f0"), loc=(0, 0, 0.073), parent=piv, line=0,
               segs=14)
    T.cylinder(f"{name}_deckel", 0.028, 0.01, T.mat("Dose_deckel", "#b9bec6"), loc=(0, 0, 0.125), parent=piv,
               line=line * 0.7, segs=14)
    return piv


def papierchen(name, mitte, n=12, streu=0.3, seed=4, parent=None, z=0.0):
    """Zerknüllte Folienpapierchen (rot/gold) um einen Punkt (Ende: Stiefel leer gegessen)."""
    rnd = random.Random(seed)
    piv = T.empty(name, (0, 0, 0), parent)
    mats = [T.mat("Folie_rot", "#d42a32"), T.mat("Folie_gold", "#e8b83a")]
    for k in range(n):
        a = rnd.uniform(0, 2 * math.pi)
        r = streu * math.sqrt(rnd.random())
        p = (mitte[0] + r * math.cos(a), mitte[1] + r * math.sin(a), z + 0.012)
        o = T.ellipsoid(f"{name}_{k}", (0.05, 0.04, 0.025), mats[k % 2], loc=p, parent=piv, line=0.002, segs=8, rings=5)
        o.rotation_euler = (rnd.uniform(-0.6, 0.6), rnd.uniform(-0.6, 0.6), rnd.uniform(0, 3.1))
    return piv


LICHT_ROT, LICHT_GRUEN = "#ff2b2b", "#38ff6a"


def lichterkette(name, punkte, n, r=0.05, kabel="#141418", teil="leuchten"):
    """Lichterkette entlang einer Polylinie: Kabel und n Birnen abwechselnd rot/grün.
    teil="statisch" (in bauen()): Kabel und unbeleuchtete Birnen, fest im Set.
    teil="leuchten" (in beweglich()): die leuchtenden Birnen in zwei beweglichen Gruppen <name>_rot / <name>_gruen
    (zum Blinken an ihren Platz oder weg schieben); gibt beide Gruppen zurück."""
    km = T.mat("Kabel", kabel)
    pts = [Vector(p) for p in punkte]
    if teil == "statisch":
        for k in range(len(pts) - 1):
            _stab(f"{name}_kabel_{k}", pts[k], pts[k + 1], 0.008, km)
    laengen = [(pts[k + 1] - pts[k]).length for k in range(len(pts) - 1)]
    total = sum(laengen)
    aus_r, aus_g = T.mat("Birne_rot_aus", "#5a1a1e"), T.mat("Birne_gruen_aus", "#1d4a2a")
    an_r, an_g = T.mat("L_birne_rot", LICHT_ROT), T.mat("L_birne_gruen", LICHT_GRUEN)
    g_rot = g_gruen = None
    if teil != "statisch":
        g_rot = T.empty(f"{name}_rot", (0, 0, 0))
        g_gruen = T.empty(f"{name}_gruen", (0, 0, 0))
    for i in range(n):
        d = total * (i + 0.5) / n
        k = 0
        while k < len(laengen) - 1 and d > laengen[k]:
            d -= laengen[k]
            k += 1
        p = pts[k].lerp(pts[k + 1], min(1.0, d / max(laengen[k], 1e-6))) + Vector((0, 0, -r * 0.9))
        rot_ = i % 2 == 0
        if teil == "statisch":
            T.ellipsoid(f"{name}_birne_{i}", (r, r, r * 1.4), aus_r if rot_ else aus_g, loc=tuple(p), line=0.003, segs=10,
                        rings=6)
        else:
            T.ellipsoid(f"{name}_licht_{i}", (r * 1.25, r * 1.25, r * 1.7), an_r if rot_ else an_g, loc=tuple(p),
                        parent=g_rot if rot_ else g_gruen, line=0.0, segs=10, rings=6)
    return g_rot, g_gruen


# ---------------------------------------------------------------- Folge 3
def dackel(name, loc=(0, 0, 0), rot=0.0, line=0.005):
    """Rauhaardackel (Blick nach −Y): langer Körper, kurze Beine, langer Kopf mit Schlappohren, rotes Halsband.
    Drehpunkte: name (Wurzel), name_kopf (Kopf nicken/drehen), name_schwanz (wedeln). Höhe ≈ 0,32 m."""
    braun = T.mat("Dackel_braun", "#8a4b25")
    dunkel = T.mat("Dackel_dunkel", "#5e2f15")
    schwarz = T.mat("Dackel_nase", "#1a1412")
    weiss = T.mat("Augenweiss", "#fbfbf8")
    root = T.empty(name, loc)
    root.rotation_euler[2] = math.radians(rot)
    T.capsule(f"{name}_koerper", 0.085, 0.36, braun, loc=(0, -0.2, 0.2), parent=root, line=line, axis="Y")
    for k, (x, y) in enumerate(((0.05, -0.2), (-0.05, -0.2), (0.05, 0.12), (-0.05, 0.12))):
        T.capsule(f"{name}_bein_{k}", 0.032, 0.09, braun, loc=(x, y, 0.13), parent=root, line=line, r2=0.03)
        T.ellipsoid(f"{name}_pfote_{k}", (0.06, 0.08, 0.04), braun, loc=(x, y - 0.015, 0.015), parent=root, line=line)
    kopf = T.empty(f"{name}_kopf", (0, -0.30, 0.285), root)
    T.ellipsoid(f"{name}_schaedel", (0.14, 0.15, 0.13), braun, loc=(0, -0.03, 0.03), parent=kopf, line=line)
    T.ellipsoid(f"{name}_schnauze", (0.085, 0.17, 0.08), braun, loc=(0, -0.13, -0.005), parent=kopf, line=line)
    T.ellipsoid(f"{name}_nasenspitze", (0.04, 0.03, 0.032), schwarz, loc=(0, -0.21, 0.012), parent=kopf, line=0)
    for sx in (1, -1):
        o = T.ellipsoid(f"{name}_ohr_{sx}", (0.03, 0.08, 0.13), dunkel, loc=(sx * 0.075, -0.0, -0.03), parent=kopf,
                        line=line)
        o.rotation_euler[1] = math.radians(sx * 12)
        T.ellipsoid(f"{name}_auge_{sx}", (0.034, 0.02, 0.038), weiss, loc=(sx * 0.035, -0.095, 0.055), parent=kopf,
                    line=0)
        T.ellipsoid(f"{name}_pupille_{sx}", (0.02, 0.012, 0.024), schwarz, loc=(sx * 0.035, -0.104, 0.053),
                    parent=kopf, line=0)
        T.ellipsoid(f"{name}_braue_{sx}", (0.03, 0.012, 0.01), dunkel, loc=(sx * 0.036, -0.098, 0.085), parent=kopf,
                    line=0)
    hb = T.torus(f"{name}_halsband", 0.068, 0.016, T.mat("Halsband_rot", "#d8343f"), loc=(0, -0.265, 0.26),
                 parent=root, line=0.003, axis="Y", segs=20, rsegs=6)
    hb.rotation_euler[0] = math.radians(-35)
    sw = T.empty(f"{name}_schwanz", (0, 0.235, 0.25), root)
    o = T.cylinder(f"{name}_schwanzform", 0.018, 0.16, braun, loc=(0, 0.05, 0.06), parent=sw, line=line, segs=10,
                   r2=0.006)
    o.rotation_euler[0] = math.radians(-35)
    return root


def omaarm(name, loc=(0, 0, 0), aermel="#a5394a", haut="#f2d3bd", line=0.005):
    """Arm von oben (Ärmel + Hand mit Fingern), der dem Dackel die Augen zuhält. Drehpunkt = Handgelenk; der Ärmel
    geht nach oben/hinten aus dem Bild. Handfläche zeigt nach +Y (zum Dackel), Finger nach unten."""
    piv = T.empty(name, loc)
    am = T.mat("Omaarm_aermel", aermel)
    hm = T.mat("Omaarm_haut", haut)
    _stab(f"{name}_aermel", (0, 0.02, 0.06), (0, 0.38, 0.75), 0.055, am, piv, line)
    T.ellipsoid(f"{name}_hand", (0.10, 0.05, 0.11), hm, loc=(0, 0.0, 0.0), parent=piv, line=line)
    for k in range(4):
        T.capsule(f"{name}_finger_{k}", 0.012, 0.05, hm, loc=(-0.036 + 0.024 * k, -0.002, -0.04), parent=piv, line=line)
    T.capsule(f"{name}_daumen", 0.013, 0.045, hm, loc=(0.06, 0.0, -0.005), parent=piv, line=line)
    T.cylinder(f"{name}_manschette", 0.06, 0.035, am, loc=(0, 0.035, 0.07), parent=piv, line=line, segs=16)
    return piv


def dosen12(name, loc=(0, 0, 0), parent=None, line=0.004):
    """Zwölf Energydosen (3 × 4) mit Schrumpffolie, als ein Paket in den Armen oder auf der Theke."""
    piv = T.empty(name, loc, parent)
    gruen = T.mat("Dose_gruen", "#4fe04a")
    band = T.mat("Dose_band", "#f4f4f0")
    deckel = T.mat("Dose_deckel", "#b9bec6")
    for k in range(12):
        x = -0.12 + (k % 4) * 0.08
        y = -0.08 + (k // 4) * 0.08
        T.cylinder(f"{name}_{k}_k", 0.038, 0.135, gruen, loc=(x, y, 0.0675), parent=piv, line=line, segs=14)
        T.cylinder(f"{name}_{k}_b", 0.0385, 0.032, band, loc=(x, y, 0.08), parent=piv, line=0, segs=14)
        T.cylinder(f"{name}_{k}_d", 0.032, 0.008, deckel, loc=(x, y, 0.137), parent=piv, line=0.002, segs=14)
    T.box(f"{name}_folie", (0.34, 0.26, 0.02), T.mat("Folie_klar", "#dfeef2"), loc=(0, 0, 0.14), parent=piv, line=0.003,
          bevel=0.008)
    return piv


def blitzlicht(name, parent=None, loc=(0, 0, 0)):
    """Weiße Leuchtscheibe am Handy (Blitz), im Schnitt kurz groß skaliert."""
    piv = T.empty(name, loc, parent)
    T.ellipsoid(f"{name}_form", (0.05, 0.02, 0.05), T.mat("L_blitz", "#ffffff"), parent=piv, line=0, segs=12, rings=8)
    piv.scale = (0.001, 0.001, 0.001)
    return piv


# ---------------------------------------------------------------- Folge 4
import os as _os

_A = _os.path.join(_os.path.dirname(_os.path.abspath(__file__)), "assets")


def _prisma(name, umriss, dicke, mat, parent=None, loc=(0, 0, 0), line=0.003):
    """Flache Pappform: Umriss (Punkte in x/z) mit Dicke entlang Y (Duftbaum, Schildchen)."""
    import bmesh
    bm = bmesh.new()
    vorn = [bm.verts.new((x, -dicke / 2, z)) for x, z in umriss]
    hinten = [bm.verts.new((x, dicke / 2, z)) for x, z in umriss]
    bm.faces.new(list(reversed(vorn)))
    bm.faces.new(hinten)
    n = len(umriss)
    for k in range(n):
        bm.faces.new((vorn[k], vorn[(k + 1) % n], hinten[(k + 1) % n], hinten[k]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return T._obj(name, bm, mat, parent, False, line, loc)


def elch(name, parent=None, loc=(0, 0, 0), rot=0.0, s=1.0, line=0.004):
    """Singender Plüsch-Elch (sitzend, Höhe ≈ 0,32 m bei s = 1, Blick nach −Y) mit Weihnachtsmütze und roter Leuchtnase.
    Drehpunkte: name (Wurzel), name_kopf (wippt beim Singen), name_maul (auf/zu), name_nase (blinkt)."""
    piv = T.empty(name, loc, parent)
    piv.rotation_euler[2] = math.radians(rot)
    braun = T.mat("Elch_braun", "#9a6436")
    hell = T.mat("Elch_hell", "#e0b884")
    dunkel = T.mat("Elch_dunkel", "#5e3a20")
    T.ellipsoid(f"{name}_bauch", (0.17 * s, 0.15 * s, 0.19 * s), braun, loc=(0, 0, 0.095 * s), parent=piv, line=line)
    T.ellipsoid(f"{name}_bauchfleck", (0.11 * s, 0.05 * s, 0.13 * s), hell, loc=(0, -0.058 * s, 0.09 * s), parent=piv,
                line=0)
    for sx in (1, -1):
        T.ellipsoid(f"{name}_bein_{sx}", (0.065 * s, 0.13 * s, 0.065 * s), braun, loc=(sx * 0.05 * s, -0.08 * s, 0.032 * s),
                    parent=piv, line=line)
        T.ellipsoid(f"{name}_huf_{sx}", (0.06 * s, 0.035 * s, 0.055 * s), dunkel, loc=(sx * 0.05 * s, -0.148 * s, 0.032 * s),
                    parent=piv, line=0)
        o = T.ellipsoid(f"{name}_arm_{sx}", (0.055 * s, 0.055 * s, 0.12 * s), braun,
                        loc=(sx * 0.088 * s, -0.035 * s, 0.11 * s), parent=piv, line=line)
        o.rotation_euler[1] = math.radians(sx * 25)
    kopf = T.empty(f"{name}_kopf", (0, -0.01 * s, 0.2 * s), piv)
    T.ellipsoid(f"{name}_schaedel", (0.14 * s, 0.13 * s, 0.13 * s), braun, loc=(0, 0, 0.045 * s), parent=kopf, line=line)
    T.ellipsoid(f"{name}_schnauze", (0.11 * s, 0.12 * s, 0.085 * s), hell, loc=(0, -0.075 * s, 0.015 * s), parent=kopf,
                line=line)
    maul = T.empty(f"{name}_maul", (0, -0.128 * s, -0.004 * s), kopf)
    T.ellipsoid(f"{name}_maulform", (0.055 * s, 0.02 * s, 0.026 * s), T.mat("Elch_maul", "#5a1f22"), parent=maul, line=0)
    nase = T.empty(f"{name}_nase", (0, -0.133 * s, 0.04 * s), kopf)
    T.ellipsoid(f"{name}_nasenform", (0.05 * s, 0.04 * s, 0.045 * s), T.mat("L_elchnase", "#ff2b2b"), parent=nase,
                line=0.002)
    weiss = T.mat("Augenweiss", "#fbfbf8")
    for sx in (1, -1):
        T.ellipsoid(f"{name}_auge_{sx}", (0.034 * s, 0.016 * s, 0.038 * s), weiss, loc=(sx * 0.034 * s, -0.058 * s, 0.075 * s),
                    parent=kopf, line=0)
        T.ellipsoid(f"{name}_pupille_{sx}", (0.018 * s, 0.01 * s, 0.022 * s), T.mat("Elch_pupille", "#1a1412"),
                    loc=(sx * 0.034 * s, -0.066 * s, 0.073 * s), parent=kopf, line=0)
        o = T.ellipsoid(f"{name}_ohr_{sx}", (0.03 * s, 0.022 * s, 0.075 * s), braun, loc=(sx * 0.075 * s, 0.0, 0.095 * s),
                        parent=kopf, line=line)
        o.rotation_euler[1] = math.radians(sx * 55)
        _stab(f"{name}_geweih_{sx}", (sx * 0.035 * s, 0.01 * s, 0.1 * s), (sx * 0.12 * s, 0.02 * s, 0.19 * s), 0.015 * s,
              hell, kopf, line)
        _stab(f"{name}_geweihende_{sx}", (sx * 0.085 * s, 0.016 * s, 0.153 * s), (sx * 0.072 * s, 0.012 * s, 0.215 * s),
              0.012 * s, hell, kopf, line)
    rot_m = T.mat("Folie_rot", "#d42a32")
    pelz = T.mat("Pelz", "#f4f1ea")
    T.cylinder(f"{name}_muetze", 0.055 * s, 0.1 * s, rot_m, loc=(0.012 * s, 0.012 * s, 0.15 * s), parent=kopf, line=line,
               segs=14, r2=0.008 * s)
    T.torus(f"{name}_muetzenrand", 0.055 * s, 0.013 * s, pelz, loc=(0.012 * s, 0.012 * s, 0.105 * s), parent=kopf, line=0,
            axis="Z", segs=16, rsegs=6)
    T.ellipsoid(f"{name}_bommel", (0.028 * s, 0.028 * s, 0.028 * s), pelz, loc=(0.012 * s, 0.012 * s, 0.205 * s),
                parent=kopf, line=0, segs=10, rings=6)
    return piv


def duftbaum(name, parent=None, loc=(0, 0, 0), rot=(0, 0, 0), s=1.0):
    """Duftbaum fürs Auto: flache grüne Tanne aus Pappe (Höhe ≈ 0,12 m bei s = 1) an einer Schlaufe. Ursprung = Schlaufe."""
    piv = T.empty(name, loc, parent)
    piv.rotation_euler = tuple(math.radians(v) for v in rot)
    gm = T.mat("Duftbaum_gruen", "#25a055")
    u = [(0.0, 0.0), (0.028, -0.032), (0.014, -0.032), (0.042, -0.066), (0.022, -0.066), (0.056, -0.104),
         (0.012, -0.104), (0.012, -0.124), (-0.012, -0.124), (-0.012, -0.104), (-0.056, -0.104), (-0.022, -0.066),
         (-0.042, -0.066), (-0.014, -0.032), (-0.028, -0.032)]
    _prisma(f"{name}_pappe", [(x * s, z * s) for x, z in u], 0.004 * s, gm, piv, loc=(0, 0, -0.012 * s), line=0.0025)
    T.torus(f"{name}_schlaufe", 0.008 * s, 0.0015 * s, T.mat("Duftbaum_faden", "#f4f1ea"), loc=(0, 0, -0.004 * s),
            parent=piv, line=0, axis="Y", segs=12, rsegs=4)
    return piv


# Adventskalender: Bild 600 × 800 px auf 0,30 × 0,40 m. Türchen-Raster 4 × 6 (siehe tex_folge4.py: KAL_*).
KAL_W, KAL_H = 0.30, 0.40


def adventskalender(name, parent=None, loc=(0, 0, 0), rot=(0, 0, 0), tex="adventskalender.png", s=1.0, tuer9=False):
    """Flacher Karton-Adventskalender (0,30 × 0,40 m bei s = 1), Bild vorn (−Y). tuer9: Türchen 9 als eigenes
    Klappteil (Drehpunkt <name>_tuer9, Scharnier links; Drehung um z öffnet es), dahinter das Schokostück."""
    piv = T.empty(name, loc, parent)
    piv.rotation_euler = tuple(math.radians(v) for v in rot)
    T.box(f"{name}_karton", (KAL_W * s, 0.022 * s, KAL_H * s), T.mat("Kalender_karton", "#b8323a"), parent=piv, line=0.003)
    T.plane(f"{name}_front", (KAL_W * s * 0.985, KAL_H * s * 0.985), T.mat(f"Kalender_{tex}", "#ffffff",
                                                                            tex=_os.path.join(_A, tex)),
            loc=(0, -0.0115 * s, 0), parent=piv)
    if tuer9:
        import tex_folge4 as TX
        (u0, v0, u1, v1) = TX.kal_tuer(9)
        x0 = (u0 / TX.KAL_PX[0] - 0.5) * KAL_W * s
        x1 = (u1 / TX.KAL_PX[0] - 0.5) * KAL_W * s
        z0 = (0.5 - v1 / TX.KAL_PX[1]) * KAL_H * s
        z1 = (0.5 - v0 / TX.KAL_PX[1]) * KAL_H * s
        t9 = T.empty(f"{name}_tuer9", (x0, -0.0135 * s, (z0 + z1) / 2), piv)
        T.plane(f"{name}_tuer9_bild", (x1 - x0, z1 - z0), T.mat("Kalender_tuer9", "#ffffff",
                                                                tex=_os.path.join(_A, "kal_tuer9.png")),
                loc=((x1 - x0) / 2, 0, 0), parent=t9)
        T.box(f"{name}_tuer9_pappe", (x1 - x0, 0.002 * s, z1 - z0), T.mat("Kalender_pappe", "#f2e6cc"),
              loc=((x1 - x0) / 2, 0.0012 * s, 0), parent=t9, line=0.0015)
        T.ellipsoid(f"{name}_schoko9", (0.026 * s, 0.01 * s, 0.03 * s), T.mat("Schoko", "#5a3420"),
                    loc=((x0 + x1) / 2, -0.0105 * s, (z0 + z1) / 2), parent=piv, line=0.0015, segs=12, rings=8)
    return piv


def schokostueck(name, parent=None, loc=(0, 0, 0), rot=(0, 0, 0), s=1.0):
    """Schokolade aus dem Adventskalender: kleine Glocke (≈ 4 cm hoch bei s = 1)."""
    piv = T.empty(name, loc, parent)
    piv.rotation_euler = tuple(math.radians(v) for v in rot)
    sm = T.mat("Schoko", "#5a3420")
    T.cylinder(f"{name}_glocke", 0.022 * s, 0.035 * s, sm, parent=piv, line=0.002, segs=16, r2=0.012 * s)
    T.ellipsoid(f"{name}_kuppe", (0.025 * s, 0.025 * s, 0.02 * s), sm, loc=(0, 0, 0.018 * s), parent=piv, line=0.002,
                segs=12, rings=6)
    T.ellipsoid(f"{name}_kloeppel", (0.012 * s, 0.012 * s, 0.01 * s), T.mat("Schoko_hell", "#7a4a2c"),
                loc=(0, 0, -0.02 * s), parent=piv, line=0, segs=8, rings=4)
    return piv


def chipstuete(name, parent=None, loc=(0, 0, 0), rot=(0, 0, 0), s=1.0):
    """Offene Chipstüte (0,22 × 0,30 m bei s = 1), oben schauen Chips heraus. Ursprung = Mitte."""
    piv = T.empty(name, loc, parent)
    piv.rotation_euler = tuple(math.radians(v) for v in rot)
    T.box(f"{name}_tuete", (0.22 * s, 0.075 * s, 0.30 * s), T.mat("Chips_rot", "#e23a2e"), parent=piv, line=0.004,
          bevel=0.03 * s)
    T.box(f"{name}_band", (0.224 * s, 0.077 * s, 0.07 * s), T.mat("Chips_gelb", "#ffd23b"), loc=(0, 0, 0.03 * s),
          parent=piv, line=0)
    T.ellipsoid(f"{name}_sonne", (0.06 * s, 0.01 * s, 0.06 * s), T.mat("Chips_gelb", "#ffd23b"),
                loc=(0.05 * s, -0.039 * s, -0.07 * s), parent=piv, line=0)
    cm = T.mat("Chip", "#f2c46a")
    for k in range(5):
        o = T.ellipsoid(f"{name}_chip_{k}", (0.055 * s, 0.012 * s, 0.045 * s), cm,
                        loc=((-0.07 + 0.035 * k) * s, (0.01 - 0.008 * k) * s, (0.155 + 0.012 * (k % 2)) * s), parent=piv,
                        line=0.002, segs=10, rings=6)
        o.rotation_euler = (math.radians(20 * (k % 3) - 15), math.radians(-30 + 15 * k), 0)
    return piv


def adventskranz(name, loc=(0, 0, 0), brennend=2, s=1.0, parent=None):
    """Adventskranz aus Tannengrün mit roten Beeren und vier roten Kerzen; die ersten `brennend` brennen (kürzer).
    Flammen je Kerze an eigenem Drehpunkt <name>_flamme_<k> (flackern)."""
    piv = T.empty(name, loc, parent)
    gruen = T.mat("Kranz_gruen", "#2e6b3a")
    dunkel = T.mat("Kranz_dunkel", "#245a30")
    T.torus(f"{name}_ring", 0.16 * s, 0.05 * s, gruen, loc=(0, 0, 0.04 * s), parent=piv, line=0.004, axis="Z", segs=28,
            rsegs=10)
    for k in range(14):
        a = 2 * math.pi * k / 14
        T.ellipsoid(f"{name}_zweig_{k}", (0.07 * s, 0.05 * s, 0.04 * s), dunkel if k % 2 else gruen,
                    loc=(math.cos(a) * 0.16 * s, math.sin(a) * 0.16 * s, 0.07 * s), parent=piv, line=0.003, segs=10,
                    rings=6, rot=("Z", math.degrees(a) + 90))
    beere = T.mat("Kranz_beere", "#d8232e")
    for k in range(8):
        a = 2 * math.pi * (k + 0.5) / 8
        T.ellipsoid(f"{name}_beere_{k}", (0.025 * s,) * 3, beere,
                    loc=(math.cos(a) * 0.19 * s, math.sin(a) * 0.19 * s, 0.085 * s), parent=piv, line=0, segs=8, rings=6)
    kerze = T.mat("Kerze_rot", "#c8242e")
    for k in range(4):
        a = 2 * math.pi * k / 4 + math.pi / 4
        x, y = math.cos(a) * 0.16 * s, math.sin(a) * 0.16 * s
        hk = (0.10 if k < brennend else 0.13) * s
        T.cylinder(f"{name}_kerze_{k}", 0.026 * s, hk, kerze, loc=(x, y, 0.08 * s + hk / 2), parent=piv, line=0.003,
                   segs=16)
        T.cylinder(f"{name}_docht_{k}", 0.003 * s, 0.015 * s, T.mat("Docht", "#1a1412"), loc=(x, y, 0.08 * s + hk + 0.006 * s),
                   parent=piv, line=0, segs=6)
        if k < brennend:
            fl = T.empty(f"{name}_flamme_{k}", (x, y, 0.08 * s + hk + 0.012 * s), piv)
            T.ellipsoid(f"{name}_flammenform_{k}", (0.034 * s, 0.034 * s, 0.078 * s), T.mat("L_flamme", "#ffcf3a"),
                        loc=(0, 0, 0.034 * s), parent=fl, line=0.0015, segs=10, rings=6)
            T.ellipsoid(f"{name}_flammenkern_{k}", (0.017 * s, 0.017 * s, 0.036 * s), T.mat("L_flammenkern", "#ff7a1a"),
                        loc=(0, -0.01 * s, 0.018 * s), parent=fl, line=0, segs=8, rings=5)
    return piv


def baumstaender(name, loc=(0, 0, 0), s=1.0):
    """Leerer Christbaumständer (grün, drei Füße, Schrauben): da gehört ein Baum hin."""
    piv = T.empty(name, loc)
    gm = T.mat("Staender_gruen", "#2f6b3a")
    rm = T.mat("Staender_rot", "#c8242e")
    T.cylinder(f"{name}_schale", 0.16 * s, 0.14 * s, gm, loc=(0, 0, 0.1 * s), parent=piv, line=0.004, segs=24, r2=0.12 * s)
    T.cylinder(f"{name}_rohr", 0.07 * s, 0.12 * s, rm, loc=(0, 0, 0.22 * s), parent=piv, line=0.004, segs=18)
    T.cylinder(f"{name}_loch", 0.05 * s, 0.01 * s, T.mat("Staender_loch", "#1a1412"), loc=(0, 0, 0.28 * s), parent=piv,
               line=0, segs=16)
    for k in range(3):
        a = 2 * math.pi * k / 3
        _stab(f"{name}_fuss_{k}", (math.cos(a) * 0.1 * s, math.sin(a) * 0.1 * s, 0.06 * s),
              (math.cos(a) * 0.3 * s, math.sin(a) * 0.3 * s, 0.01 * s), 0.022 * s, gm, piv, 0.003)
        _stab(f"{name}_schraube_{k}", (math.cos(a + 1) * 0.07 * s, math.sin(a + 1) * 0.07 * s, 0.24 * s),
              (math.cos(a + 1) * 0.13 * s, math.sin(a + 1) * 0.13 * s, 0.25 * s), 0.01 * s, rm, piv, 0)
    return piv


def tuerkranz(name, loc=(0, 0, 0), s=1.0, parent=None):
    """Türkranz (Blick −Y) mit roter Schleife."""
    piv = T.empty(name, loc, parent)
    T.torus(f"{name}_ring", 0.18 * s, 0.05 * s, T.mat("Kranz_gruen", "#2e6b3a"), parent=piv, line=0.004, axis="Y",
            segs=28, rsegs=10)
    for k in range(12):
        a = 2 * math.pi * k / 12
        T.ellipsoid(f"{name}_zweig_{k}", (0.08 * s, 0.04 * s, 0.05 * s), T.mat("Kranz_dunkel", "#245a30"),
                    loc=(math.cos(a) * 0.18 * s, -0.02 * s, math.sin(a) * 0.18 * s), parent=piv, line=0.003, segs=10,
                    rings=6, rot=("Y", -math.degrees(a)))
    rm = T.mat("Schleife_rot", "#d8232e")
    for sx in (1, -1):
        o = T.ellipsoid(f"{name}_schleife_{sx}", (0.11 * s, 0.04 * s, 0.07 * s), rm, loc=(sx * 0.055 * s, -0.05 * s, -0.17 * s),
                        parent=piv, line=0.003)
        o.rotation_euler[1] = math.radians(sx * 20)
        o = T.box(f"{name}_band_{sx}", (0.04 * s, 0.015 * s, 0.14 * s), rm, loc=(sx * 0.035 * s, -0.05 * s, -0.25 * s),
                  parent=piv, line=0.002)
        o.rotation_euler[1] = math.radians(-sx * 12)
    T.ellipsoid(f"{name}_knoten", (0.045 * s, 0.04 * s, 0.045 * s), rm, loc=(0, -0.06 * s, -0.17 * s), parent=piv, line=0.003)
    return piv


def tuete4(name, parent=None, loc=(0, 0, 0)):
    """Kiosk-Tüte mit dem Elch (schaut oben raus) und dem Duftbaum außen am Henkel."""
    piv = T.empty(name, loc, parent)
    T.box(f"{name}_k", (0.3, 0.16, 0.34), T.mat("Tuete", "#f3efe4"), parent=piv, line=0.004, bevel=0.02)
    elch(f"{name}_elch", piv, loc=(0.02, 0.0, 0.1), s=0.75)
    duftbaum(f"{name}_baum", piv, loc=(0.16, -0.02, 0.12), rot=(0, 0, 0), s=1.0)
    return piv
