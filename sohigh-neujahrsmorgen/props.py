"""Requisiten für SO HIGH · Folge 2: Nikolausstiefel mit Schokolade, Schoko-Nikolaus, Energydose, Lichterkette,
Folienpapierchen. Werden in den Sets und als Dinge in der Hand (render_shot.hand_props) gebaut.
"""
import math
import os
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
DACKEL_RINGE = None   # „In dieser Stadt“: Farbe der Augenringe des Dackels (None = keine)


def teddy(name, loc=(0, 0, 0), rot=0.0, s=1.0, parent=None, line=0.004):
    """Kuscheltier (sitzender Teddy, Blick −Y), Höhe ≈ 0,42 m · s."""
    fell = T.mat("Teddy_fell", "#c98a4b")
    hell = T.mat("Teddy_hell", "#ecc89a")
    schwarz = T.mat("Teddy_nase", "#1a1412")
    root = T.empty(name, loc, parent)
    root.rotation_euler[2] = math.radians(rot)
    root.scale = (s, s, s)
    T.ellipsoid(f"{name}_bauch", (0.2, 0.17, 0.24), fell, loc=(0, 0, 0.13), parent=root, line=line)
    T.ellipsoid(f"{name}_bauchfleck", (0.12, 0.04, 0.14), hell, loc=(0, -0.075, 0.12), parent=root, line=0)
    T.ellipsoid(f"{name}_kopf", (0.19, 0.17, 0.17), fell, loc=(0, -0.01, 0.33), parent=root, line=line)
    T.ellipsoid(f"{name}_schnauze", (0.08, 0.06, 0.06), hell, loc=(0, -0.085, 0.31), parent=root, line=line)
    T.ellipsoid(f"{name}_nase", (0.03, 0.02, 0.02), schwarz, loc=(0, -0.115, 0.33), parent=root, line=0)
    for sx in (1, -1):
        T.ellipsoid(f"{name}_ohr_{sx}", (0.07, 0.04, 0.07), fell, loc=(sx * 0.08, 0.0, 0.41), parent=root, line=line)
        T.ellipsoid(f"{name}_auge_{sx}", (0.018, 0.012, 0.022), schwarz, loc=(sx * 0.04, -0.085, 0.36), parent=root, line=0)
        T.ellipsoid(f"{name}_arm_{sx}", (0.06, 0.06, 0.14), fell, loc=(sx * 0.12, -0.03, 0.14), parent=root, line=line)
        T.ellipsoid(f"{name}_bein_{sx}", (0.07, 0.12, 0.06), fell, loc=(sx * 0.08, -0.08, 0.03), parent=root, line=line)
        T.ellipsoid(f"{name}_sohle_{sx}", (0.05, 0.01, 0.05), hell, loc=(sx * 0.08, -0.2, 0.035), parent=root, line=0)
    return root


def schalberg(name, loc=(0, 0, 0), rot=0.0, n=9, parent=None, seed=3):
    """Stapel gestrickter Schals (gerollt und gefaltet, gestreift), daneben ein Korb mit Wollknäueln."""
    import random
    rnd = random.Random(seed)
    farben = ("#e8434f", "#f4efe6", "#3f8f57", "#2e64c8", "#f2c84a", "#8a4bb8", "#e07ab5")
    root = T.empty(name, loc, parent)
    root.rotation_euler[2] = math.radians(rot)
    for k in range(n):
        a, b = farben[k % 7], farben[(k + 3) % 7]
        z = 0.06 + 0.085 * k
        o = T.box(f"{name}_schal_{k}", (0.5 + rnd.uniform(-0.06, 0.06), 0.3 + rnd.uniform(-0.04, 0.04), 0.08),
                  T.mat(f"Schalberg_{a}", a), loc=(rnd.uniform(-0.04, 0.04), rnd.uniform(-0.03, 0.03), z), parent=root,
                  line=0.003, bevel=0.03)
        o.rotation_euler[2] = math.radians(rnd.uniform(-14, 14))
        for j in (-1, 1):
            T.box(f"{name}_streifen_{k}_{j}", (0.08, 0.31, 0.082), T.mat(f"Schalberg_{b}", b),
                  loc=(j * 0.15, 0, 0), parent=o, line=0)
    return root


def wollkorb(name, loc=(0, 0, 0), parent=None):
    """Korb mit Wollknäueln (am Boden neben dem Sofa)."""
    root = T.empty(name, loc, parent)
    T.cylinder(f"{name}_korb", 0.2, 0.22, T.mat("Korb", "#a8754a"), loc=(0, 0, 0.11), parent=root, line=0.004, segs=20)
    for k, (dx, dy, col) in enumerate(((-0.07, 0.03, "#e8434f"), (0.07, 0.02, "#3f8f57"), (0.0, -0.07, "#2e64c8"),
                                        (0.02, 0.08, "#f2c84a"))):
        T.ellipsoid(f"{name}_knaeuel_{k}", (0.11, 0.11, 0.1), T.mat(f"Wolle_{col}", col), loc=(dx, dy, 0.24),
                    parent=root, line=0.003, segs=12, rings=8)
    return root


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
        if DACKEL_RINGE:   # „In dieser Stadt“: dunkle Augenringe unter den Augen, Lider halb zu
            T.ellipsoid(f"{name}_augenring_{sx}", (0.042, 0.014, 0.022), T.mat("Dackel_ringe", DACKEL_RINGE),
                        loc=(sx * 0.036, -0.093, 0.024), parent=kopf, line=0)
            T.ellipsoid(f"{name}_lid_{sx}", (0.037, 0.022, 0.022), T.mat("Dackel_lid", "#7a4220"),
                        loc=(sx * 0.035, -0.098, 0.072), parent=kopf, line=0)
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


# ---------------------------------------------------------------- Folge 5 „Der Baum“
GRUEN5 = ("#2c5a3a", "#356946")


def _etagen(name, piv, z0, laenge, r, n, line=0.012, segs=20):
    """n Kegel-Etagen entlang +Z (lokal) ab z0 über laenge, unten Radius r, oben spitz."""
    hk = laenge / n * 1.9
    for k in range(n):
        f = k / n
        rk = r * (1.0 - f * 0.86)
        zb = z0 + (laenge - hk * 0.55) * f
        T.cylinder(f"{name}_etage_{k}", rk, hk, T.mat(f"Tanne5_{k % 2}", GRUEN5[k % 2]), loc=(0, 0, zb + hk / 2),
                   parent=piv, line=line, segs=segs, r2=rk * 0.1)
    return z0 + laenge


def riesenbaum(name, loc=(0, 0, 0), hoehe=8.0, r=1.35, stamm=1.0, parent=None, preis=None):
    """Der Riese vom Baumverkauf (8 m): kahler Stamm unten, darüber Kegel-Etagen. Ursprung am Stammfuß, wächst nach
    +Z (zum Ziehen in der Szene drehen). preis: Textur des Preisschilds (hängt am Stamm)."""
    piv = T.empty(name, loc, parent)
    T.cylinder(f"{name}_stamm", 0.12, stamm + 0.8, T.mat("Stamm5", "#6b4a32"), loc=(0, 0, (stamm + 0.8) / 2), parent=piv,
               line=0.008, segs=14)
    T.cylinder(f"{name}_schnitt", 0.105, 0.012, T.mat("Schnitt5", "#e0c49a"), loc=(0, 0, -0.001), parent=piv, line=0,
               segs=14)
    _etagen(name, piv, stamm, hoehe - stamm, r, 9)
    if preis:
        T.plane(f"{name}_preis", (0.26, 0.19), T.mat("Preis5", "#ffffff", tex=preis), loc=(0, -0.135, stamm * 0.62),
                parent=piv)
    return piv


def netztanne(name, loc=(0, 0, 0), h=2.0, kipp=(0, 0), rot=0.0, parent=None):
    """Schon eingenetzter kleiner Baum (schlank, hellgrün mit weißen Netzringen) – so sieht „Netz drum“ aus."""
    piv = T.empty(name, loc, parent)
    piv.rotation_euler = (math.radians(kipp[0]), math.radians(kipp[1]), math.radians(rot))
    T.cylinder(f"{name}_stamm", 0.04, 0.35, T.mat("Stamm5", "#6b4a32"), loc=(0, 0, 0.17), parent=piv, line=0.004,
               segs=10)
    T.cylinder(f"{name}_krone", 0.19, h - 0.3, T.mat("Netztanne5", "#4f7d58"), loc=(0, 0, 0.3 + (h - 0.3) / 2),
               parent=piv, line=0.006, segs=14, r2=0.03)
    netzm = T.mat("Netz5", "#eef0ea")
    for k in range(5):
        f = (k + 0.5) / 5
        z = 0.3 + (h - 0.3) * f
        rr = 0.19 + (0.03 - 0.19) * f
        T.torus(f"{name}_ring_{k}", rr + 0.006, 0.007, netzm, loc=(0, 0, z), parent=piv, axis="Z", segs=16, rsegs=4)
    return piv


def tanne_klein(name, loc=(0, 0, 0), h=2.1, r=0.75, kipp=(0, 0), rot=0.0, parent=None):
    """Kleiner, offener Baum (lehnt am Gestell)."""
    piv = T.empty(name, loc, parent)
    piv.rotation_euler = (math.radians(kipp[0]), math.radians(kipp[1]), math.radians(rot))
    T.cylinder(f"{name}_stamm", 0.05, 0.5, T.mat("Stamm5", "#6b4a32"), loc=(0, 0, 0.25), parent=piv, line=0.004, segs=10)
    _etagen(name, piv, 0.35, h - 0.35, r, 4, line=0.008, segs=16)
    return piv


def netzmaschine(name, loc=(0, 0, 0), rot=0.0, schild=None):
    """Einnetz-Trichter (Metallring mit kurzem Rohr) auf einem Bock, das Netz hängt am Auslauf; Schild NETZ 5 €."""
    piv = T.empty(name, loc)
    piv.rotation_euler[2] = math.radians(rot)
    blau = T.mat("Netzmaschine5", "#3d6f8f")
    grau = T.mat("Bock5", "#41454d")
    z = 0.82
    T.cylinder(f"{name}_trichter", 0.36, 0.42, blau, loc=(0, 0, z), parent=piv, line=0.006, segs=22, axis="X",
               r2=0.15, caps=False)
    T.torus(f"{name}_rand", 0.36, 0.022, grau, loc=(-0.21, 0, z), parent=piv, axis="X", segs=24, rsegs=6, line=0.003)
    T.cylinder(f"{name}_rohr", 0.15, 0.3, blau, loc=(0.36, 0, z), parent=piv, line=0.005, segs=18, axis="X")
    netzm = T.mat("Netz5", "#eef0ea")
    T.cylinder(f"{name}_netz", 0.16, 0.22, netzm, loc=(0.62, 0, z), parent=piv, line=0.004, segs=16, axis="X", r2=0.1)
    for k in range(3):
        T.torus(f"{name}_netzfalte_{k}", 0.155 - 0.02 * k, 0.012, netzm, loc=(0.54 + 0.07 * k, 0, z), parent=piv,
                axis="X", segs=16, rsegs=4, line=0.002)
    T.box(f"{name}_kurbel", (0.03, 0.03, 0.2), grau, loc=(0.36, -0.17, z + 0.08), parent=piv, line=0.003)
    for sx in (-0.15, 0.4):
        for sy in (-1, 1):
            _stab(f"{name}_bein_{sx}_{sy}", (sx, sy * 0.06, z - 0.1), (sx + 0.04, sy * 0.3, 0.0), 0.022, grau, piv, 0.003)
    if schild:   # Schild NETZ 5 € auf einem Pfosten neben dem Auslauf
        _stab(f"{name}_pfosten", (0.95, -0.2, 0.0), (0.95, -0.2, 1.2), 0.025, grau, piv, 0.003)
        T.plane(f"{name}_schild", (0.42, 0.27), T.mat("Netzschild5", "#ffffff", tex=schild), loc=(0.95, -0.23, 1.31),
                parent=piv)
    return piv


def kaktus(name, loc=(0, 0, 0), lametta=True, parent=None, s=1.0):
    """Letztes Jahr: ein Kaktus mit Lametta (Topf, Körper, zwei Arme, silberne Fäden, kleiner Stern)."""
    piv = T.empty(name, loc, parent)
    T.cylinder(f"{name}_topf", 0.06 * s, 0.085 * s, T.mat("Topf5", "#c4633a"), loc=(0, 0, 0.0425 * s), parent=piv,
               line=0.004, segs=16, r2=0.075 * s)
    T.cylinder(f"{name}_erde", 0.068 * s, 0.01 * s, T.mat("Erde5", "#3b2a20"), loc=(0, 0, 0.083 * s), parent=piv, line=0,
               segs=16)
    km = T.mat("Kaktus5", "#3f8a4a")
    T.capsule(f"{name}_koerper", 0.034 * s, 0.13 * s, km, loc=(0, 0, 0.215 * s), parent=piv, line=0.004)
    for sx, z, l in ((-1, 0.16, 0.05), (1, 0.19, 0.04)):
        T.capsule(f"{name}_arm_{sx}", 0.018 * s, l * s, km, loc=(sx * 0.06 * s, 0, (z + 0.06) * s), parent=piv,
                  line=0.003)
        _stab(f"{name}_ast_{sx}", (sx * 0.02 * s, 0, z * s), (sx * 0.06 * s, 0, z * s), 0.016 * s, km, piv, 0.003)
    if lametta:   # Lametta hängt von Kopf und Armen herab (feine silberne Fäden)
        lm = T.mat("L_lametta", "#e4e8f0")
        n = 0
        for (cx, cz, rr, m) in ((0.0, 0.25, 0.036, 10), (-0.06, 0.235, 0.02, 6), (0.06, 0.255, 0.02, 6)):
            for k in range(m):
                a = 2 * math.pi * (k + 0.3) / m
                x, y = (cx + math.cos(a) * rr) * s, math.sin(a) * rr * s
                l = (0.07 + 0.03 * ((k * 3) % 4)) * s
                _stab(f"{name}_lametta_{n}", (x, y, cz * s), (x * 1.08 + math.cos(a) * 0.006 * s, y * 1.25, cz * s - l),
                      0.0016 * s, lm, piv, 0)
                n += 1
        T.ellipsoid(f"{name}_stern", (0.03 * s, 0.012 * s, 0.03 * s), T.mat("L_stern5", "#ffd34a"), loc=(0, 0, 0.262 * s),
                    parent=piv, line=0.002)
    return piv


def socke(name, loc=(0, 0, 0), rot=(0, 0, 0), parent=None, s=1.0):
    """Weiße Tennissocke mit zwei roten Ringeln (hängt am Baum, Schaft oben)."""
    piv = T.empty(name, loc, parent)
    piv.rotation_euler = tuple(math.radians(a) for a in rot)
    wm, rm = T.mat("Socke5", "#f4f4f0"), T.mat("Socke5_rot", "#d23f3f")
    T.box(f"{name}_schaft", (0.075 * s, 0.05 * s, 0.2 * s), wm, loc=(0, 0, -0.1 * s), parent=piv, line=0.004, bevel=0.012)
    T.box(f"{name}_fuss", (0.07 * s, 0.13 * s, 0.065 * s), wm, loc=(0, 0.045 * s, -0.215 * s), parent=piv, line=0.004,
          bevel=0.015)
    for k, z in enumerate((-0.025, -0.05)):
        T.box(f"{name}_ring_{k}", (0.077 * s, 0.052 * s, 0.012 * s), rm, loc=(0, 0, z * s), parent=piv, line=0)
    return piv


def schein(name, loc=(0, 0, 0), rot=(0, 0, 0), tex=None, parent=None):
    """Gezeichneter Fünfziger (flach)."""
    piv = T.empty(name, loc, parent)
    piv.rotation_euler = tuple(math.radians(a) for a in rot)
    T.plane(f"{name}_blatt", (0.15, 0.08), T.mat("Schein5", "#f09a3c", tex=tex), parent=piv, rot=(0, 0, 0))
    return piv


def kassiererarm(name, loc=(0, 0, 0), aermel="#d23f3f", haut="#c98b62", line=0.005):
    """Arm des Kassierers, der aus dem Baum winkt: Ärmel kommt aus den Zweigen (−Z), Hand oben, Handfläche nach −Y.
    Drehpunkt = Ellbogen (zum Winken um Y wackeln)."""
    piv = T.empty(name, loc)
    am, hm = T.mat("Karm5_aermel", aermel), T.mat("Karm5_haut", haut)
    _stab(f"{name}_aermel", (0, 0, -0.5), (0, 0, 0.22), 0.05, am, piv, line)
    T.cylinder(f"{name}_manschette", 0.056, 0.04, T.mat("Karm5_hemd", "#f4efe6"), loc=(0, 0, 0.22), parent=piv,
               line=line, segs=14)
    T.ellipsoid(f"{name}_hand", (0.095, 0.045, 0.1), hm, loc=(0, 0, 0.31), parent=piv, line=line)
    for k in range(4):
        T.capsule(f"{name}_finger_{k}", 0.011, 0.05, hm, loc=(-0.035 + 0.023 * k, 0.0, 0.43), parent=piv, line=line)
    T.capsule(f"{name}_daumen", 0.012, 0.045, hm, loc=(0.065, 0.0, 0.33), parent=piv, line=line)
    return piv


def netz(name, loc=(0, 0, 0), r=0.32, h=0.7, parent=None):
    """Weißes Baumnetz als lockere Röhre (um den Kassierer gewickelt): Ringe und Längsfäden."""
    piv = T.empty(name, loc, parent)
    nm = T.mat("Netz5", "#eef0ea")
    for k in range(5):
        z = -h / 2 + h * k / 4
        rr = r * (1.0 - 0.08 * ((k * 3) % 4))
        T.torus(f"{name}_ring_{k}", rr, 0.008, nm, loc=(0, 0, z), parent=piv, axis="Z", segs=20, rsegs=4)
    for k in range(10):
        a = 2 * math.pi * k / 10
        b = a + 0.5
        _stab(f"{name}_faden_{k}", (math.cos(a) * r, math.sin(a) * r, -h / 2), (math.cos(b) * r, math.sin(b) * r, h / 2),
              0.006, nm, piv, 0)
    return piv


def _kegel(name, piv, z, r, hk, mat, line=0.012, segs=20):
    """Eine Kegel-Etage (Grundfläche bei lokal z, Spitze nach +Z)."""
    return T.cylinder(name, r, hk, mat, loc=(0, 0, z + hk / 2), parent=piv, line=line, segs=segs, r2=r * 0.1)


def zimmerbaum(name, loc=(0, 0, 0), deko=True):
    """Der Riese im Zimmer: senkrecht bis unter die Decke (2,6 m), dort umgebogen und platt an der Decke entlang nach −X,
    am Ende hängt die Spitze herunter. Geschmückt mit Dosen, Socken und Lametta.
    Ursprung = Stammfuß im Ständer. Etagen unten: Grundflächen z = 0,30 … 1,75 (r 0,95 … 0,72), Höhe 0,75."""
    piv = T.empty(name, loc)
    gr = [T.mat(f"Tanne5_{k}", c) for k, c in enumerate(GRUEN5)]
    T.cylinder(f"{name}_staender", 0.24, 0.14, T.mat("Staender_rot", "#c8242e"), loc=(0, 0, 0.07), parent=piv,
               line=0.006, segs=18, r2=0.2)
    T.cylinder(f"{name}_stamm", 0.1, 2.2, T.mat("Stamm5", "#6b4a32"), loc=(0, 0, 1.1), parent=piv, line=0.006, segs=12)
    unten = []
    for k in range(5):
        zb = 0.30 + k * (1.75 - 0.30) / 4
        r = 0.95 - k * (0.95 - 0.72) / 4
        _kegel(f"{name}_etage_{k}", piv, zb, r, 0.75, gr[k % 2])
        unten.append((zb, r))
    # Knick: zwei schräge Etagen, dann flach an der Decke (lokal X = oben, um 0,4 gestaucht)
    for k, (x, z, w, r, sx) in enumerate(((-0.06, 2.0, -35, 0.7, 0.85), (-0.24, 2.2, -65, 0.66, 0.6))):
        e = T.empty(f"{name}_knick_{k}", (x, 0, z), piv, rot=(0, w, 0))
        e.scale = (sx, 1, 1)
        _kegel(f"{name}_knick_{k}_k", e, 0.0, r, 0.6, gr[k % 2])
    decke = T.empty(f"{name}_decke", (-0.35, 0, 2.3), piv, rot=(0, -90, 0))
    decke.scale = (0.4, 1, 1)
    oben = []
    for k in range(6):
        s = k * 0.4
        r = 0.68 - k * 0.06
        _kegel(f"{name}_decke_{k}", decke, s, r, 0.62, gr[(k + 1) % 2])
        oben.append((s, r))
    spitze = T.empty(f"{name}_spitze", (-2.62, 0, 2.3), piv, rot=(0, 180, 0))
    spitze.scale = (0.75, 1, 1)
    _kegel(f"{name}_spitze_k", spitze, 0.0, 0.3, 0.62, gr[0])
    if not deko:
        return [piv]
    dp = T.empty(f"{name}_deko", loc)     # Schmuck an eigenem Drehpunkt: in 12a noch ausgeblendet
    lm = T.mat("L_lametta", "#e4e8f0")
    n = 0
    for k, (zb, r) in enumerate(unten):   # Lametta an den unteren Etagen (hängt vom Rand herab)
        for j in range(9):
            a = 2 * math.pi * (j + 0.37 * k) / 9
            rr = r * 0.93
            x, y = math.cos(a) * rr, math.sin(a) * rr
            l = 0.16 + 0.07 * ((j * 5 + k) % 3)
            _stab(f"{name}_lametta_{n}", (x, y, zb + 0.03), (x * 1.01, y * 1.01, zb + 0.03 - l), 0.0045, lm, dp, 0)
            n += 1
    for k, (s, r) in enumerate(oben):   # … und an der flachen Decken-Partie (hängt nach unten)
        for j in range(5):
            y = (-0.7 + 0.35 * j) * r
            x = -0.35 - s - 0.05
            zr = 2.3 - 0.4 * math.sqrt(max(0.0, r * r - y * y))
            l = 0.18 + 0.08 * ((j + k) % 3)
            _stab(f"{name}_lametta_{n}", (x, y, zr + 0.02), (x, y, zr - l), 0.0045, lm, dp, 0)
            n += 1
    # Dosen (stehen schräg auf den Zweigen) und Socken (hängen am Rand)
    for j, (k, a, kipp) in enumerate(((0, 200, 25), (1, 250, 20), (2, 300, 25), (3, 225, 18), (1, 160, 22),
                                       (0, 320, 28), (4, 270, 15), (2, 120, 20))):
        zb, r = unten[k]
        aa = math.radians(a)
        x, y = math.cos(aa) * r * 0.82, math.sin(aa) * r * 0.82
        dose(f"{name}_dose_{j}", dp, loc=(x, y, zb + 0.06),
             rot=(kipp * math.sin(aa), -kipp * math.cos(aa), 0)).scale = (1.6,) * 3
    for j, (k, a) in enumerate(((1, 235), (3, 285), (0, 265), (2, 205), (4, 315))):
        zb, r = unten[k]
        aa = math.radians(a)
        x, y = math.cos(aa) * r * 0.97, math.sin(aa) * r * 0.97
        socke(f"{name}_socke_{j}", (x, y, zb + 0.04), rot=(0, 0, a - 90), parent=dp, s=1.25)
    for j, (k, yo) in enumerate(((0, -0.25), (2, 0.2), (4, -0.1))):
        s, r = oben[k]
        x = -0.35 - s - 0.1
        zr = 2.3 - 0.4 * math.sqrt(max(0.0, r * r - yo * yo))
        socke(f"{name}_dsocke_{j}", (x, yo, zr + 0.03), rot=(0, 0, 90), parent=dp, s=1.25)
        dose(f"{name}_ddose_{j}", dp, loc=(x - 0.18, -yo, zr + 0.02), rot=(180, 0, 0)).scale = (1.6,) * 3
    return [piv, dp]


def netzrolle(name, parent=None, loc=(0, 0, 0), rot=(0, 0, 0)):
    """Zusammengeraffter weißer Netzschlauch (Bündel), den der Kassierer trägt."""
    piv = T.empty(name, loc, parent)
    piv.rotation_euler = tuple(math.radians(a) for a in rot)
    nm = T.mat("Netz5", "#eef0ea")
    T.cylinder(f"{name}_buendel", 0.09, 0.34, nm, parent=piv, line=0.004, segs=12, r2=0.07)
    for k in range(4):
        T.torus(f"{name}_falte_{k}", 0.088 - 0.005 * k, 0.012, nm, loc=(0, 0, -0.13 + 0.085 * k), parent=piv, axis="Z",
                segs=14, rsegs=4, line=0.003)
    return piv


# ---------------------------------------------------------------- Folge 6: Weihnachtsmarkt
def bude(name, loc=(0, 0, 0), rot=0.0, schild=None, dach="#2f6b46", holz="#a8754a"):
    """Marktbude (2,4 m breit, Theke nach −Y vor der Drehung): Theke, Rück- und Seitenwände, schräges Dach mit
    Schneekante, Schild über der Öffnung, Tannengirlande mit warmen Birnen. Ursprung: Mitte der Bodenfläche."""
    piv = T.empty(name, loc)
    piv.rotation_euler[2] = math.radians(rot)
    hm = T.mat(f"Bude_holz_{holz}", holz)
    dunkel = T.mat("Bude_innen", "#4a3424")
    T.box(f"{name}_theke", (2.4, 0.5, 1.0), hm, loc=(0, -0.55, 0.5), parent=piv, line=0.008)
    T.box(f"{name}_platte", (2.56, 0.62, 0.06), T.mat("Bude_platte", "#7a5232"), loc=(0, -0.6, 1.03), parent=piv,
          line=0.006)
    for k in range(5):   # senkrechte Bretterfugen vorn
        T.box(f"{name}_fuge_{k}", (0.025, 0.01, 0.9), dunkel, loc=(-0.96 + 0.48 * k, -0.805, 0.5), parent=piv, line=0)
    T.box(f"{name}_rueck", (2.4, 0.1, 2.4), hm, loc=(0, 0.75, 1.2), parent=piv, line=0.008)
    T.box(f"{name}_innenwand", (2.3, 0.02, 1.3), dunkel, loc=(0, 0.69, 1.7), parent=piv, line=0)
    for sx in (-1, 1):
        T.box(f"{name}_seite_{sx}", (0.1, 1.6, 2.4), hm, loc=(sx * 1.2, 0.0, 1.2), parent=piv, line=0.008)
    d = T.box(f"{name}_dach", (2.9, 2.2, 0.1), T.mat(f"Bude_dach_{dach}", dach), loc=(0, -0.1, 2.62), parent=piv,
              line=0.01)
    d.rotation_euler[0] = math.radians(-14)
    s = T.box(f"{name}_schnee", (2.86, 2.1, 0.07), T.mat("H_schnee", "#eef3fa"), loc=(0, -0.08, 2.7), parent=piv,
              line=0.006, bevel=0.02)
    s.rotation_euler[0] = math.radians(-14)
    if schild:
        T.plane(f"{name}_schild", (2.2, 0.635), T.mat(f"Schild_{os.path.basename(schild)}", "#ffffff", tex=schild),
                loc=(0, -0.86, 2.06), parent=piv)
    gm = T.mat("Girlande", "#2f6a3c")
    for k in range(9):   # Tannengirlande als Bögen unter der Dachkante
        x = -1.2 + 0.3 * k
        T.ellipsoid(f"{name}_girlande_{k}", (0.2, 0.12, 0.1), gm, loc=(x, -0.92, 2.42 - 0.05 * math.sin(k * 1.7) ** 2),
                    parent=piv, line=0.004, segs=10, rings=6)
        T.ellipsoid(f"{name}_birne_{k}", (0.035, 0.035, 0.05), T.mat("L_birne_warm", "#ffd36a"),
                    loc=(x + 0.12, -0.98, 2.34), parent=piv, line=0.002, segs=8, rings=5)
    return piv


def punschtopf(name, loc=(0, 0, 0), etikett=None, parent=None, rot=0.0):
    """Großer Emaille-Topf mit dampfendem Punsch und Schöpfkelle; Etikett vorn (−Y). Ursprung: Topfboden."""
    piv = T.empty(name, loc, parent)
    piv.rotation_euler[2] = math.radians(rot)
    T.cylinder(f"{name}_topf", 0.21, 0.34, T.mat("Topf_rot", "#b3262e"), loc=(0, 0, 0.17), parent=piv, line=0.006,
               segs=24)
    T.torus(f"{name}_rand", 0.21, 0.014, T.mat("Topf_rand", "#e8e4dc"), loc=(0, 0, 0.34), parent=piv, axis="Z",
            segs=24, rsegs=6, line=0.003)
    T.cylinder(f"{name}_punsch", 0.198, 0.01, T.mat("Punsch", "#8a1e2a"), loc=(0, 0, 0.315), parent=piv, line=0,
               segs=24)
    for k in range(3):   # Orangenscheiben
        T.cylinder(f"{name}_orange_{k}", 0.04, 0.012, T.mat("Orange", "#f29a2e"),
                   loc=(-0.08 + 0.08 * k, 0.03 * (k - 1), 0.322), parent=piv, line=0.002, segs=14)
    for sx in (-1, 1):
        T.torus(f"{name}_griff_{sx}", 0.04, 0.012, T.mat("Topf_rand", "#e8e4dc"), loc=(sx * 0.22, 0, 0.27),
                parent=piv, axis="X", segs=12, rsegs=5, line=0.002)
    _stab(f"{name}_kelle_stiel", (0.07, 0.04, 0.3), (0.16, 0.1, 0.62), 0.012, T.mat("Kelle", "#c9ced6"), piv, 0.002)
    if etikett:
        T.plane(f"{name}_etikett", (0.3, 0.1), T.mat(f"Etikett_{os.path.basename(etikett)}", "#ffffff", tex=etikett),
                loc=(0, -0.215, 0.17), parent=piv)
    dm = T.mat("Dampf", "#f4f6f8")
    for k in range(4):
        T.ellipsoid(f"{name}_dampf_{k}", (0.07 - 0.008 * k, 0.07 - 0.008 * k, 0.06), dm,
                    loc=(0.04 * math.sin(k * 2.1), 0.03 * math.cos(k * 1.3), 0.42 + 0.1 * k), parent=piv, line=0,
                    segs=10, rings=6)
    return piv


def tasse(name, parent=None, loc=(0, 0, 0), rot=(0, 0, 0), s=1.0):
    """Riesen-Punschtasse „mit allem“: weiß mit rotem Rand, Rentiergesicht vorn (−Y), Sahnehaube mit bunten Streuseln.
    Ursprung: Tassenboden."""
    piv = T.empty(name, loc, parent)
    piv.rotation_euler = tuple(math.radians(a) for a in rot)
    r, h = 0.06 * s, 0.14 * s
    T.cylinder(f"{name}_koerper", r, h, T.mat("Tasse_weiss", "#f6f3ec"), loc=(0, 0, h / 2), parent=piv, line=0.004,
               segs=20, r2=r * 1.08)
    T.torus(f"{name}_rand", r * 1.08, 0.006 * s, T.mat("Tasse_rot", "#c4232e"), loc=(0, 0, h), parent=piv, axis="Z",
            segs=20, rsegs=5, line=0.002)
    T.torus(f"{name}_henkel", 0.032 * s, 0.009 * s, T.mat("Tasse_weiss", "#f6f3ec"), loc=(r * 1.05 + 0.018 * s, 0, h * 0.55),
            parent=piv, axis="Y", segs=14, rsegs=5, line=0.003)
    # Rentiergesicht vorn: Augen, rote Nase, Geweih
    for sx in (-1, 1):
        T.ellipsoid(f"{name}_auge_{sx}", (0.009 * s, 0.004 * s, 0.011 * s), T.mat("Tasse_auge", "#1a1412"),
                    loc=(sx * 0.018 * s, -r * 1.02, h * 0.58), parent=piv, line=0, segs=8, rings=5)
        _stab(f"{name}_geweih_{sx}", (sx * 0.02 * s, -r * 1.03, h * 0.74), (sx * 0.042 * s, -r * 1.03, h * 0.92),
              0.004 * s, T.mat("Tasse_geweih", "#8a5a32"), piv, 0)
    T.ellipsoid(f"{name}_nase", (0.013 * s, 0.008 * s, 0.012 * s), T.mat("L_elchnase", "#ff2b2b"),
                loc=(0, -r * 1.05, h * 0.45), parent=piv, line=0.002, segs=10, rings=6)
    # Sahne (drei Stufen) und Streusel
    sm = T.mat("Sahne", "#fbfaf6")
    for k, (rr, z) in enumerate(((r * 1.0, h + 0.012 * s), (r * 0.72, h + 0.04 * s), (r * 0.4, h + 0.065 * s))):
        T.ellipsoid(f"{name}_sahne_{k}", (rr, rr, 0.026 * s), sm, loc=(0, 0, z), parent=piv, line=0.003, segs=16,
                    rings=8)
    T.cylinder(f"{name}_spitze", 0.018 * s, 0.03 * s, sm, loc=(0, 0, h + 0.09 * s), parent=piv, line=0.002, segs=10,
               r2=0.002 * s)
    farben = ("#e8483f", "#4f7fd9", "#f0c64a", "#5bbf72", "#e07ab5", "#ffffff")
    rnd = random.Random(6)
    for k in range(22):
        a = rnd.uniform(0, 2 * math.pi)
        rr = rnd.uniform(0.0, 0.85)
        z = h + 0.075 * s - 0.05 * s * rr
        o = T.box(f"{name}_streusel_{k}", (0.012 * s, 0.004 * s, 0.004 * s), T.mat(f"Streusel_{k % 6}", farben[k % 6]),
                  loc=(math.cos(a) * rr * r, math.sin(a) * rr * r, z), parent=piv, line=0)
        o.rotation_euler = (rnd.uniform(0, 3), rnd.uniform(0, 3), rnd.uniform(0, 3))
    return piv


def karussell(name, loc=(0, 0, 0), r=1.5):
    """Kinderkarussell: fester Sockel; Drehteil name (um Z) mit Plattform, Mittelsäule, Dach mit Zacken und Birnen,
    acht Stangen, drei kleinen Autos (Feuerwehr rot, blau, gelb) und einem Elch. Autos stehen auf dem Kreis r * 0,62,
    Blickrichtung tangential (gegen den Uhrzeigersinn). Gibt den Drehteil zurück; Autos: name_auto_k."""
    x0, y0, z0 = loc
    T.cylinder(f"{name}_sockel", r + 0.12, 0.12, T.mat("Kar_sockel", "#5b5f68"), loc=(x0, y0, 0.06), line=0.006, segs=40)
    piv = T.empty(name, (x0, y0, 0.12))
    T.cylinder(f"{name}_platte", r, 0.14, T.mat("Kar_platte", "#d8343f"), loc=(0, 0, 0.07), parent=piv, line=0.008,
               segs=40)
    T.torus(f"{name}_platte_rand", r, 0.035, T.mat("Kar_gold", "#f0c64a"), loc=(0, 0, 0.14), parent=piv, axis="Z",
            segs=40, rsegs=6, line=0.003)
    for k in range(6):   # Mittelsäule mit Ringen
        T.cylinder(f"{name}_saeule_{k}", 0.2, 0.42, T.mat("Kar_saeule_a" if k % 2 == 0 else "Kar_saeule_b",
                                                          "#f6f2ea" if k % 2 == 0 else "#4f7fd9"),
                   loc=(0, 0, 0.35 + 0.42 * k), parent=piv, line=0.005, segs=20)
    zh = 2.62
    T.cylinder(f"{name}_dach", r + 0.25, 0.85, T.mat("Kar_dach", "#d8343f"), loc=(0, 0, zh + 0.42), parent=piv,
               line=0.01, segs=32, r2=0.12)
    for k in range(16):   # weiße Streifen und Zacken am Dachrand
        a = 2 * math.pi * k / 16
        T.ellipsoid(f"{name}_zacke_{k}", (0.24, 0.07, 0.16), T.mat("Kar_zacke", "#f6f2ea"),
                    loc=((r + 0.24) * math.cos(a), (r + 0.24) * math.sin(a), zh - 0.05), rot=("Z", math.degrees(a) + 90),
                    parent=piv, line=0.003, segs=12, rings=6)
        T.ellipsoid(f"{name}_birne_{k}", (0.045, 0.045, 0.045), T.mat("L_birne_warm", "#ffd36a"),
                    loc=((r + 0.27) * math.cos(a + 0.2), (r + 0.27) * math.sin(a + 0.2), zh + 0.06), parent=piv,
                    line=0.002, segs=8, rings=5)
    T.ellipsoid(f"{name}_kugel", (0.16, 0.16, 0.16), T.mat("Kar_gold", "#f0c64a"), loc=(0, 0, zh + 0.92), parent=piv,
                line=0.004)
    for k in range(8):
        a = 2 * math.pi * (k + 0.5) / 8
        T.cylinder(f"{name}_stange_{k}", 0.025, zh - 0.14, T.mat("Kar_gold", "#f0c64a"),
                   loc=((r - 0.1) * math.cos(a), (r - 0.1) * math.sin(a), 0.14 + (zh - 0.14) / 2), parent=piv,
                   line=0.003, segs=8)
    rr = r * 0.62
    for k, farbe in enumerate(("#d8343f", "#2f6fd0", "#f0b62a")):
        a = 2 * math.pi * k / 4
        auto = T.empty(f"{name}_auto_{k}", (rr * math.cos(a), rr * math.sin(a), 0.14), piv)
        auto.rotation_euler[2] = a + math.pi / 2   # Fahrtrichtung (+X lokal) tangential, gegen den Uhrzeigersinn
        km = T.mat(f"Kar_auto_{k}", farbe)
        T.box(f"{name}_auto_{k}_wanne", (0.78, 0.5, 0.26), km, loc=(0, 0, 0.17), parent=auto, line=0.006, bevel=0.05)
        T.box(f"{name}_auto_{k}_haube", (0.26, 0.46, 0.16), km, loc=(0.3, 0, 0.36), parent=auto, line=0.005, bevel=0.04)
        T.torus(f"{name}_auto_{k}_lenkrad", 0.06, 0.012, T.mat("Kar_lenkrad", "#1d1d22"), loc=(0.14, 0, 0.42),
                parent=auto, axis="X", segs=14, rsegs=4, line=0.002)
        for sx in (-1, 1):
            for sy in (-1, 1):
                T.cylinder(f"{name}_auto_{k}_rad_{sx}_{sy}", 0.08, 0.06, T.mat("Kar_rad", "#1d1d22"),
                           loc=(sx * 0.26, sy * 0.25, 0.08), parent=auto, line=0.003, axis="Y", segs=14)
    elch(f"{name}_elch", parent=piv, loc=(rr * math.cos(1.5 * math.pi), rr * math.sin(1.5 * math.pi), 0.14), rot=90.0,
         s=2.6)
    return piv


def nadeln(name, parent=None, loc=(0, 0, 0), n=14, seed=11):
    """Tannennadeln im Vollbart (an den Kopf der Figur gehängt; Gesicht nach −Y)."""
    piv = T.empty(name, loc, parent)
    gm = T.mat("Nadel", "#3f7d4e")
    rnd = random.Random(seed)
    for k in range(n):
        a = rnd.uniform(-1.1, 1.1)                       # um das Kinn herum
        z = rnd.uniform(-0.03, 0.06)
        p = Vector((math.sin(a) * 0.105, -math.cos(a) * 0.112, z))
        d = Vector((rnd.uniform(-1, 1), rnd.uniform(-0.6, 0.2), rnd.uniform(-1, 1))).normalized() * 0.045
        _stab(f"{name}_{k}", tuple(p - d * 0.5), tuple(p + d * 0.5), 0.0035, gm, piv, 0)
    return piv


# ------------------------------------------------------------------ Folge 8: Kaffeetafel am dritten Advent
def _keil(name, r, h, winkel, mat, parent=None, loc=(0, 0, 0), line=0.002, n=6):
    """Tortenstück-Form: Kreissektor (Spitze im Ursprung, Bogen nach +X, Öffnungswinkel `winkel`) von z 0 bis h."""
    import bmesh
    bm = bmesh.new()
    pts = [(0.0, 0.0)] + [(r * math.cos(math.radians(-winkel / 2 + winkel * k / n)),
                           r * math.sin(math.radians(-winkel / 2 + winkel * k / n))) for k in range(n + 1)]
    unten = [bm.verts.new((x, y, 0.0)) for x, y in pts]
    oben = [bm.verts.new((x, y, h)) for x, y in pts]
    bm.faces.new(list(reversed(unten)))
    bm.faces.new(oben)
    m = len(pts)
    for k in range(m):
        bm.faces.new((unten[k], unten[(k + 1) % m], oben[(k + 1) % m], oben[k]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return T._obj(name, bm, mat, parent, False, line, loc)


def kuchenstueck(name, parent=None, loc=(0, 0, 0), rot=(0, 0, 0), s=1.0):
    """Stück Schwarzwälder Kirschtorte: zwei Schokoböden, zwei Sahneschichten, Sahnetuff mit Kirsche am Rand.
    Ursprung: Unterseite an der Spitze; Bogen nach +X (lokal), Höhe ≈ 0,085·s."""
    piv = T.empty(name, loc, parent)
    piv.rotation_euler = tuple(math.radians(a) for a in rot)
    schoko = T.mat("Torte_schoko", "#4a2618")
    sahne = T.mat("Sahne", "#fbfaf6")
    z = 0.0
    for k, (mat, h) in enumerate(((schoko, 0.026), (sahne, 0.012), (schoko, 0.024), (sahne, 0.014))):
        _keil(f"{name}_schicht_{k}", 0.115 * s, h * s, 38, mat, piv, (0, 0, z * s))
        z += h
    T.ellipsoid(f"{name}_tuff", (0.032 * s, 0.032 * s, 0.026 * s), sahne, loc=(0.092 * s, 0, (z + 0.01) * s), parent=piv,
                line=0.0015, segs=10, rings=6)
    T.ellipsoid(f"{name}_kirsche", (0.02 * s,) * 3, T.mat("Kirsche", "#c4122a"), loc=(0.092 * s, 0, (z + 0.03) * s),
                parent=piv, line=0.001, segs=10, rings=6)
    return piv


def torte(name, loc=(0, 0, 0), s=1.0, parent=None):
    """Kirschtorte auf einer Etagere (Fuß, Stiel, Platte); Sahnetuffs mit Kirschen im Kreis. Ursprung: Fuß unten."""
    piv = T.empty(name, loc, parent)
    glas = T.mat("Etagere", "#f2f2ee")
    T.cylinder(f"{name}_fuss", 0.075 * s, 0.012 * s, glas, loc=(0, 0, 0.006 * s), parent=piv, line=0.002, segs=24)
    T.cylinder(f"{name}_stiel", 0.018 * s, 0.08 * s, glas, loc=(0, 0, 0.05 * s), parent=piv, line=0.002, segs=12)
    T.cylinder(f"{name}_platte", 0.155 * s, 0.012 * s, glas, loc=(0, 0, 0.096 * s), parent=piv, line=0.002, segs=28)
    z0 = 0.102 * s
    sahne = T.mat("Sahne", "#fbfaf6")
    T.cylinder(f"{name}_boden", 0.125 * s, 0.07 * s, T.mat("Torte_schoko", "#4a2618"), loc=(0, 0, z0 + 0.035 * s),
               parent=piv, line=0.003, segs=28)
    T.cylinder(f"{name}_creme", 0.127 * s, 0.02 * s, sahne, loc=(0, 0, z0 + 0.08 * s), parent=piv, line=0.003, segs=28)
    for k in range(10):
        a = 2 * math.pi * k / 10
        x, y = math.cos(a) * 0.098 * s, math.sin(a) * 0.098 * s
        T.ellipsoid(f"{name}_tuff_{k}", (0.03 * s, 0.03 * s, 0.026 * s), sahne, loc=(x, y, z0 + 0.1 * s), parent=piv,
                    line=0.0015, segs=10, rings=6)
        T.ellipsoid(f"{name}_kirsche_{k}", (0.019 * s,) * 3, T.mat("Kirsche", "#c4122a"), loc=(x, y, z0 + 0.12 * s),
                    parent=piv, line=0.001, segs=10, rings=6)
    T.cylinder(f"{name}_raspel", 0.04 * s, 0.006 * s, T.mat("Torte_raspel", "#3a1c12"), loc=(0, 0, z0 + 0.093 * s),
               parent=piv, line=0, segs=16)
    return piv


def kaffeetasse(name, loc=(0, 0, 0), rot=0.0, parent=None, voll=False):
    """Weiße Tasse mit Goldrand auf Untertasse (Henkel nach +X lokal). Ursprung: Unterseite der Untertasse."""
    piv = T.empty(name, loc, parent, rot=(0, 0, rot))
    porz = T.mat("E_porzellan", "#fbfbf7")
    gold = T.mat("E_porzellan_rand", "#c8a046")
    T.cylinder(f"{name}_untertasse", 0.062, 0.008, porz, loc=(0, 0, 0.004), parent=piv, line=0.002, segs=22, r2=0.05)
    T.cylinder(f"{name}_tasse", 0.037, 0.062, porz, loc=(0, 0, 0.039), parent=piv, line=0.002, segs=18, r2=0.029)
    T.torus(f"{name}_goldrand", 0.037, 0.0025, gold, loc=(0, 0, 0.07), parent=piv, axis="Z", segs=18, rsegs=4, line=0)
    T.cylinder(f"{name}_innen", 0.033, 0.002, T.mat("Kaffee", "#3a2216") if voll else T.mat("E_porzellan_innen",
                                                                                          "#e6e4de"),
               loc=(0, 0, 0.0705), parent=piv, line=0, segs=16)
    T.torus(f"{name}_henkel", 0.019, 0.0055, porz, loc=(0.044, 0, 0.042), parent=piv, axis="Y", segs=12, rsegs=4,
            line=0.002)
    return piv


def kaffeekanne(name, parent=None, loc=(0, 0, 0), rot=(0, 0, 0), s=1.0):
    """Weiße Kaffeekanne mit Goldrand, Deckel mit Knauf, Tülle nach +X, Henkel nach −X. Ursprung: Henkelmitte
    (zum Halten in der Hand); der Kannenboden liegt 0,13·s darunter."""
    piv = T.empty(name, loc, parent)
    piv.rotation_euler = tuple(math.radians(a) for a in rot)
    porz = T.mat("E_porzellan", "#fbfbf7")
    gold = T.mat("E_porzellan_rand", "#c8a046")
    k = T.empty(f"{name}_koerper", (0.085 * s, 0, -0.13 * s), piv)
    T.cylinder(f"{name}_bauch", 0.075 * s, 0.2 * s, porz, loc=(0, 0, 0.1 * s), parent=k, line=0.003, segs=24, r2=0.055 * s)
    T.torus(f"{name}_rand", 0.056 * s, 0.004 * s, gold, loc=(0, 0, 0.2 * s), parent=k, axis="Z", segs=20, rsegs=4, line=0)
    T.cylinder(f"{name}_deckel", 0.05 * s, 0.025 * s, porz, loc=(0, 0, 0.212 * s), parent=k, line=0.002, segs=20,
               r2=0.02 * s)
    T.ellipsoid(f"{name}_knauf", (0.026 * s,) * 3, gold, loc=(0, 0, 0.232 * s), parent=k, line=0.001, segs=10, rings=6)
    _stab(f"{name}_tuelle", (0.06 * s, 0, 0.07 * s), (0.125 * s, 0, 0.17 * s), 0.014 * s, porz, k, 0.002)
    T.torus(f"{name}_henkel", 0.05 * s, 0.009 * s, porz, loc=(-0.075 * s, 0, 0.11 * s), parent=k, axis="Y", segs=16,
            rsegs=5, line=0.002)
    return piv


def plaetzchenteller(name, loc=(0, 0, 0), parent=None):
    """Teller mit Weihnachtsplätzchen (Sterne als flache Zylinder, Vanillekipferl als kleine Ellipsoide)."""
    piv = T.empty(name, loc, parent)
    T.cylinder(f"{name}_teller", 0.12, 0.012, T.mat("E_porzellan", "#fbfbf7"), loc=(0, 0, 0.006), parent=piv,
               line=0.002, segs=24, r2=0.1)
    farben = ("#d9a35a", "#7a4a2a", "#f0d9a8", "#c4122a")
    for j in range(9):
        a = 2 * math.pi * j / 9 + 0.3
        rr = 0.06 if j % 3 else 0.02
        T.cylinder(f"{name}_keks_{j}", 0.022, 0.01, T.mat(f"Keks_{j % 4}", farben[j % 4]),
                   loc=(math.cos(a) * rr, math.sin(a) * rr, 0.017 + 0.006 * (j % 2)), parent=piv, line=0.001, segs=10)
    return piv


# ================================================================== „Das Last-Minute-Geschenk“: Tankstellen-Ware
def _rot(piv, rot):
    piv.rotation_euler = tuple(math.radians(v) for v in rot)


def kanister(name, parent=None, loc=(0, 0, 0), rot=(0, 0, 0), s=1.0, farbe="#3f9be8", etikett=True, line=0.003):
    """Kanister Scheibenwischwasser (0,20 × 0,11 × 0,30 m bei s = 1), Griff oben, Deckel oben links, Etikett vorn
    (−Y) mit Schneeflocke. Ursprung = Mitte des Bodens."""
    piv = T.empty(name, loc, parent)
    _rot(piv, rot)
    m = T.mat(f"Kanister_{farbe}", farbe)
    T.box(f"{name}_k", (0.2 * s, 0.11 * s, 0.25 * s), m, loc=(0, 0, 0.125 * s), parent=piv, line=line, bevel=0.022 * s)
    T.box(f"{name}_griff", (0.12 * s, 0.03 * s, 0.026 * s), m, loc=(0.035 * s, 0.015 * s, 0.31 * s), parent=piv,
          line=line * 0.7, bevel=0.009 * s)
    for sx in (-1, 1):
        T.box(f"{name}_steg_{sx}", (0.024 * s, 0.03 * s, 0.06 * s), m, loc=(0.035 * s + sx * 0.048 * s, 0.015 * s,
                                                                           0.275 * s), parent=piv, line=line * 0.7)
    T.cylinder(f"{name}_hals", 0.02 * s, 0.03 * s, m, loc=(-0.06 * s, -0.01 * s, 0.26 * s), parent=piv,
               line=line * 0.7, segs=12)
    T.cylinder(f"{name}_deckel", 0.025 * s, 0.026 * s, T.mat("Kanister_deckel", "#f4f4f0"),
               loc=(-0.06 * s, -0.01 * s, 0.284 * s), parent=piv, line=line * 0.7, segs=12)
    if etikett:
        T.box(f"{name}_etikett", (0.165 * s, 0.006 * s, 0.13 * s), T.mat("Kanister_etikett", "#f7f7f2"),
              loc=(0, -0.055 * s, 0.115 * s), parent=piv, line=line * 0.5)
        T.box(f"{name}_streifen", (0.165 * s, 0.008 * s, 0.032 * s), T.mat("Kanister_streifen", "#1f5fae"),
              loc=(0, -0.056 * s, 0.16 * s), parent=piv, line=0)
        for k in range(3):
            o = T.box(f"{name}_flocke_{k}", (0.006 * s, 0.009 * s, 0.056 * s), T.mat("Kanister_flocke", "#4aa6ea"),
                      loc=(0, -0.058 * s, 0.09 * s), parent=piv, line=0)
            o.rotation_euler[1] = math.radians(60 * k)
    return piv


def zange(name, parent, loc, farbe, rot=(0, 0, 0), s=1.0):
    """Polzange des Starthilfekabels: Griff in Kabelfarbe, zwei Kupferbacken (Spitze nach −Z)."""
    piv = T.empty(name, loc, parent)
    _rot(piv, rot)
    T.box(f"{name}_griff", (0.032 * s, 0.024 * s, 0.06 * s), T.mat(f"Zange_{farbe}", farbe), loc=(0, 0, 0.0),
          parent=piv, line=0.0018, bevel=0.007 * s)
    ku = T.mat("Zange_kupfer", "#d29a52")
    for sx in (-1, 1):
        o = T.box(f"{name}_backe_{sx}", (0.012 * s, 0.02 * s, 0.06 * s), ku, loc=(sx * 0.009 * s, 0, -0.05 * s),
                  parent=piv, line=0.0015)
        o.rotation_euler[1] = math.radians(-sx * 9)
    return piv


def starthilfekabel(name, parent=None, loc=(0, 0, 0), rot=(0, 0, 0), s=1.0, zangen=True):
    """Starthilfekabel als Bündel: rote und schwarze Schlaufe (Ebene x-z, Front −Y), unten hängen vier Polzangen.
    Ursprung = Mitte des Bündels."""
    piv = T.empty(name, loc, parent)
    _rot(piv, rot)
    rm, sm = T.mat("Kabel_rot", "#d8343f"), T.mat("Kabel_schwarz", "#1e1f25")
    T.torus(f"{name}_rot", 0.085 * s, 0.012 * s, rm, loc=(0.01 * s, 0.006 * s, 0.004 * s), parent=piv, line=0.0018,
            axis="Y", segs=30, rsegs=7)
    T.torus(f"{name}_schwarz", 0.08 * s, 0.012 * s, sm, loc=(-0.012 * s, -0.01 * s, -0.008 * s), parent=piv,
            line=0.0018, axis="Y", segs=30, rsegs=7)
    T.torus(f"{name}_rot2", 0.075 * s, 0.011 * s, rm, loc=(0.0, -0.022 * s, 0.006 * s), parent=piv, line=0.0018,
            axis="Y", segs=30, rsegs=7)
    if zangen:
        for k, (x, farbe) in enumerate(((-0.07, "#d8343f"), (-0.03, "#1e1f25"), (0.03, "#d8343f"), (0.075, "#1e1f25"))):
            zz = -0.16 - 0.025 * (k % 2)
            zange(f"{name}_zange_{k}", piv, (x * s, -0.02 * s, zz * s), farbe, rot=(0, 8 * (k - 1.5), 0), s=s)
            _stab(f"{name}_ende_{k}", ((x * 0.6) * s, -0.02 * s, -0.075 * s), (x * s, -0.02 * s, (zz + 0.03) * s),
                  0.008 * s, rm if k % 2 == 0 else sm, piv, 0.0012)
    return piv


def bockwurst(name, parent=None, loc=(0, 0, 0), rot=(0, 0, 0), s=1.0, serviette=True):
    """Bockwurst (Länge 0,17 m entlang z, Ursprung = unteres Ende) in einer Papierserviette. Die obere Hälfte ist ein
    eigener Drehpunkt <name>_vorne (abbeißen: skalieren)."""
    piv = T.empty(name, loc, parent)
    _rot(piv, rot)
    wm = T.mat("Wurst", "#b5543a")
    T.capsule(f"{name}_hinten", 0.019 * s, 0.09 * s, wm, loc=(0, 0, 0.09 * s), parent=piv, line=0.0022)
    vorne = T.empty(f"{name}_vorne", (0, 0, 0.085 * s), piv)
    T.capsule(f"{name}_vorne_k", 0.019 * s, 0.08 * s, wm, loc=(0, 0, 0.08 * s), parent=vorne, line=0.0022)
    if serviette:
        T.box(f"{name}_serviette", (0.06 * s, 0.05 * s, 0.07 * s), T.mat("Serviette", "#f6f3ea"), loc=(0, 0, 0.015 * s),
              parent=piv, line=0.0018, bevel=0.006 * s)
    return piv


def _torusbogen(name, R, r, a0, a1, mat, parent=None, loc=(0, 0, 0), line=0.003, nu=26, nv=14, rz=1.0):
    """Torus-Stück um z von Winkel a0 bis a1 (Grad, 0 = +Y, im Uhrzeigersinn nach +X), runde Enden."""
    import bmesh
    bm = bmesh.new()
    rings = []
    for i in range(nu + 1):
        a = math.radians(a0 + (a1 - a0) * i / nu)
        ca, sa = math.cos(a), math.sin(a)
        ring = []
        for j in range(nv):
            b = 2 * math.pi * j / nv
            rr = R + r * math.cos(b)
            ring.append(bm.verts.new((rr * sa, rr * ca, r * rz * math.sin(b))))
        rings.append(ring)
    for i in range(nu):
        for j in range(nv):
            bm.faces.new((rings[i][j], rings[i][(j + 1) % nv], rings[i + 1][(j + 1) % nv], rings[i + 1][j]))
    bm.faces.new(list(reversed(rings[0])))
    bm.faces.new(rings[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    ob = T._obj(name, bm, mat, parent, True, line, loc)
    for a in (a0, a1):   # runde Enden
        aa = math.radians(a)
        T.ellipsoid(f"{name}_ende_{int(a)}", (2 * r, 2 * r, 2 * r * rz), mat,
                    loc=(loc[0] + R * math.sin(aa), loc[1] + R * math.cos(aa), loc[2]), parent=parent, line=line,
                    segs=16, rings=8)
    return ob


def nackenkissen(name, parent=None, loc=(0, 0, 0), rot=(0, 0, 0), s=1.0, farbe="#ff9f1c"):
    """U-förmiges Nackenkissen, Öffnung vorn (−Y), Ursprung = Mitte des U (Höhe der Mittellinie)."""
    piv = T.empty(name, loc, parent)
    _rot(piv, rot)
    m = T.mat(f"Nacken_{farbe}", farbe)
    _torusbogen(f"{name}_bogen", 0.112 * s, 0.05 * s, -132, 132, m, parent=piv, line=0.003, rz=0.95)
    T.box(f"{name}_knopf", (0.02 * s, 0.012 * s, 0.02 * s), T.mat("Nacken_knopf", "#f4f4f0"),
          loc=(0.0, 0.165 * s, 0.0), parent=piv, line=0.0015)
    return piv


def klebebandrolle(name, parent=None, loc=(0, 0, 0), rot=(0, 0, 0), s=1.0, voll=True):
    """Rolle Panzertape (Achse y), voll oder leer (nur der Papkern). Ursprung = Mitte."""
    piv = T.empty(name, loc, parent)
    _rot(piv, rot)
    T.torus(f"{name}_kern", 0.045 * s, 0.006 * s, T.mat("Tape_kern", "#c9a46a"), parent=piv, line=0.0015, axis="Y",
            segs=24, rsegs=6)
    T.cylinder(f"{name}_kernband", 0.047 * s, 0.045 * s, T.mat("Tape_kern", "#c9a46a"), parent=piv, line=0.0018,
               axis="Y", segs=24, caps=False)
    if voll:
        T.torus(f"{name}_band", 0.062 * s, 0.017 * s, T.mat("Tape_silber", "#b7bcc6"), parent=piv, line=0.002, axis="Y",
                segs=28, rsegs=8)
    return piv


def tapepaket(name, parent=None, loc=(0, 0, 0), rot=(0, 0, 0), groesse=(0.24, 0.14, 0.3), seed=1):
    """Ein Geschenk, komplett in Panzertape gewickelt: silberner Klumpen mit kreuz und quer laufenden Bändern.
    Ursprung = Mitte des Bodens."""
    piv = T.empty(name, loc, parent)
    _rot(piv, rot)
    w, d, h = groesse
    sil, dun = T.mat("Tape_silber", "#b7bcc6"), T.mat("Tape_dunkel", "#8d939e")
    T.box(f"{name}_k", (w, d, h), sil, loc=(0, 0, h / 2), parent=piv, line=0.0028, bevel=min(w, d, h) * 0.28)
    rnd = random.Random(seed)
    for k in range(5):
        o = T.box(f"{name}_band_{k}", (w * 1.06, d * 1.08, 0.045), dun if k % 2 else sil, loc=(0, 0, h * (0.2 + 0.15 * k)),
                  parent=piv, line=0.0018, bevel=0.012)
        o.rotation_euler = (math.radians(rnd.uniform(-14, 14)), math.radians(rnd.uniform(-18, 18)), 0)
    o = T.box(f"{name}_laengs", (0.045, d * 1.1, h * 1.04), dun, loc=(rnd.uniform(-0.03, 0.03), 0, h / 2), parent=piv,
              line=0.0018, bevel=0.012)
    o.rotation_euler[1] = math.radians(rnd.uniform(-10, 10))
    for k in range(4):   # Knitterbeulen
        T.ellipsoid(f"{name}_beule_{k}", (w * 0.35, d * 0.5, h * 0.22), sil,
                    loc=(rnd.uniform(-w / 3, w / 3), rnd.uniform(-d / 4, d / 4), rnd.uniform(h * 0.2, h * 0.9)),
                    parent=piv, line=0.0022, segs=14, rings=7)
    return piv


def muenze(name, parent=None, loc=(0, 0, 0), rot=(0, 0, 0), gold=True, s=1.0):
    piv = T.empty(name, loc, parent)
    _rot(piv, rot)
    T.cylinder(f"{name}_m", 0.012 * s, 0.0026 * s, T.mat("Muenze_gold" if gold else "Muenze_silber",
                                                         "#e3b341" if gold else "#c9ced6"),
               parent=piv, line=0.0008, segs=16)
    return piv


def rollergrill(name, loc=(0, 0, 0), rot=0.0, n_wurst=4):
    """Würstchengrill auf der Theke: Stahlgehäuse, sieben Walzen quer, Würstchen darauf (Front −Y)."""
    piv = T.empty(name, loc)
    piv.rotation_euler[2] = math.radians(rot)
    stahl, walze = T.mat("Grill_stahl", "#c3c9d2"), T.mat("Grill_walze", "#e2e6ec")
    T.box(f"{name}_sockel", (0.5, 0.36, 0.1), stahl, loc=(0, 0, 0.05), parent=piv, line=0.003, bevel=0.01)
    for sx in (-1, 1):
        T.box(f"{name}_wange_{sx}", (0.03, 0.36, 0.06), stahl, loc=(sx * 0.235, 0, 0.13), parent=piv, line=0.002)
    for k in range(7):
        T.cylinder(f"{name}_walze_{k}", 0.014, 0.44, walze, loc=(0, -0.135 + 0.045 * k, 0.12), parent=piv, line=0.0012,
                   axis="X", segs=12)
    wm = T.mat("Wurst", "#b5543a")
    for k in range(n_wurst):
        T.capsule(f"{name}_wurst_{k}", 0.019, 0.3, wm, loc=(-0.15 + 0.01 * (k % 2), -0.112 + 0.068 * k, 0.15), parent=piv,
                  line=0.0018, axis="X")
    return piv


# ---------------------------------------------------------------- „Neujahrsmorgen“
def handtasche(name, parent=None, loc=(0, 0, 0), rot=(0, 0, 0), s=1.0, farbe="#7a1f4a"):
    """Omas Bügel-Handtasche: Drehpunkt = Griff (in der Hand), Tasche hängt nach −Z, Vorderseite −Y."""
    piv = T.empty(name, loc, parent)
    _rot(piv, rot)
    le, le2, go = T.mat("Handtasche", farbe), T.mat("Handtasche_dunkel", "#5a1536"), T.mat("Handtasche_gold", "#e0b13a")
    T.box(f"{name}_koerper", (0.34 * s, 0.15 * s, 0.23 * s), le, loc=(0, 0, -0.32 * s), parent=piv, line=0.005 * s, bevel=0.035 * s)
    T.box(f"{name}_boden", (0.35 * s, 0.16 * s, 0.05 * s), le2, loc=(0, 0, -0.42 * s), parent=piv, line=0.004 * s, bevel=0.02 * s)
    T.box(f"{name}_buegel", (0.32 * s, 0.035 * s, 0.035 * s), go, loc=(0, 0, -0.205 * s), parent=piv, line=0.003 * s, bevel=0.01 * s)
    for sx in (-1, 1):
        T.ellipsoid(f"{name}_schnapp_{sx}", (0.04 * s, 0.04 * s, 0.04 * s), go, loc=(sx * 0.014 * s, 0, -0.175 * s), parent=piv, line=0.002 * s)
    pts = [Vector((0.12 * s * math.cos(math.pi * k / 10), 0, -0.2 * s + 0.2 * s * math.sin(math.pi * k / 10))) for k in range(11)]
    for k in range(10):
        _stab(f"{name}_henkel_{k}", pts[k], pts[k + 1], 0.013 * s, le2, piv, 0.003 * s)
    return piv


def besen(name, parent=None, loc=(0, 0, 0), rot=(0, 0, 0), s=1.0):
    """Straßenbesen: Stiel entlang Z (Drehpunkt = Griffstelle, 1,0 m über den Borsten), rote Borsten unten, breit entlang X."""
    piv = T.empty(name, loc, parent)
    _rot(piv, rot)
    T.cylinder(f"{name}_stiel", 0.017 * s, 1.42 * s, T.mat("Besenstiel", "#d8a862"), loc=(0, 0, -0.17 * s), parent=piv, line=0.004, segs=12)
    T.box(f"{name}_kopf", (0.5 * s, 0.08 * s, 0.06 * s), T.mat("Besenkopf", "#a8703a"), loc=(0, 0, -0.9 * s), parent=piv, line=0.005)
    T.box(f"{name}_borsten", (0.5 * s, 0.09 * s, 0.13 * s), T.mat("Besenborsten", "#d8343f"), loc=(0, 0, -0.99 * s), parent=piv, line=0.005)
    for k in range(9):
        T.box(f"{name}_rille_{k}", (0.006 * s, 0.092 * s, 0.12 * s), T.mat("Besenrille", "#a3222c"), loc=((-0.22 + 0.055 * k) * s, 0, -0.995 * s), parent=piv, line=0)
    return piv
