"""Bühnenbilder „Aus Versehen eine Bank überfallen“: Schalterhalle und Straße vor der Bank, dazu deine Strickmütze.

Halle: Blick +Y zum Schalter (Vorderkante y = THEKE), Eingang hinten bei y = −4,8. Straße: Bankfassade y = 3 (schaut nach −Y),
Gehweg 0,2 … 3, Fahrbahn darunter, Häuser gegenüber. Der Streifenwagen fährt nach −X.
"""
import math
import random

import bmesh
import bpy
from mathutils import Matrix, Vector

import kulissen as KU
import pfad
import props as P
import toon as T
from set_strasse import laterne, tanne

THEKE, TH_Z = 1.35, 1.08                       # Schalter: Vorderkante, Höhe
N_GELD, N_HAUCH, N_FLOCKE = 30, 6, 22
PX, PY = -3.15, 1.75                           # das Riesensparschwein


# ---------------------------------------------------------------- Die ganz warme Mütze
def strickhaube(name, parent, hs, cz):
    """Runde Strickmütze übers ganze Gesicht: Streifenmuster, Öffnungen für Augen und Mund, rote Nase, dicker Bommel, Zöpfchen."""
    B, D, H = 0.27 * hs + 0.052, 0.265 * hs + 0.050, 0.31 * hs + 0.050
    z0 = cz + 0.006
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=128, v_segments=96, radius=0.5)
    bmesh.ops.scale(bm, vec=Vector((B, D, H)), verts=bm.verts)
    loecher = ((0.055 * hs, 0.014 * hs, 0.050 * hs, 0.058 * hs), (-0.055 * hs, 0.014 * hs, 0.050 * hs, 0.058 * hs), (0.0, -0.084 * hs, 0.078 * hs, 0.050 * hs))
    weg = []
    for f in bm.faces:
        m = f.calc_center_median()
        if m.y < 0 and any(((m.x - x) / rx) ** 2 + ((m.z - z) / rz) ** 2 < 1 for x, z, rx, rz in loecher):
            weg.append(f)
        elif m.z < -0.43 * H:                                # unten offen (Hals)
            weg.append(f)
    bmesh.ops.delete(bm, geom=weg, context="FACES")
    uv = bm.loops.layers.uv.new("UVMap")                     # einmal rundum, Mitte des Bildes = Gesicht
    for f in bm.faces:
        us = [math.atan2(l.vert.co.x, -l.vert.co.y) / (2 * math.pi) + 0.5 for l in f.loops]
        if max(us) - min(us) > 0.5:
            us = [u + 1 if u < 0.5 else u for u in us]
        for l, u in zip(f.loops, us):
            l[uv].uv = (min(0.999, u), l.vert.co.z / H + 0.5)
    T._obj(f"{name}_schale", bm, T.mat("Strick", "#ffffff", tex=pfad.asset("muetze.png")), parent, True, 0.008, (0, 0, z0))
    rand = T.mat("Strick_rand", "#ffd34d")
    for k, (x, z, rx, rz) in enumerate(loecher):             # gestrickter Wulst um jede Öffnung
        n, pts = 26, []
        for j in range(n):
            a = 2 * math.pi * j / n
            px, pz = x + rx * math.cos(a), z + rz * math.sin(a)
            pts.append(Vector((px, -0.5 * D * math.sqrt(max(0.02, 1 - (2 * px / B) ** 2 - (2 * pz / H) ** 2)) - 0.002, z0 + pz)))
        for j in range(n):
            P._stab(f"{name}_rand{k}_{j}", tuple(pts[j]), tuple(pts[(j + 1) % n]), 0.0105, rand, parent, 0.0028)
    T.torus(f"{name}_kragen", 0.098 * hs, 0.026, rand, loc=(0, 0.0, cz - 0.150 * hs), parent=parent, axis="Z", segs=32, rsegs=10, line=0.006)
    T.ellipsoid(f"{name}_nase", (0.066, 0.055, 0.062), T.mat("Strick_nase", "#e23b4a"), loc=(0, -0.5 * D - 0.008, cz - 0.030 * hs), parent=parent, line=0.005, segs=18, rings=12)
    bo = T.mat("Bommel", "#fff6e2")
    T.ellipsoid(f"{name}_bommel", (0.17, 0.17, 0.16), bo, loc=(0, 0.01, cz + 0.5 * H + 0.055), parent=parent, line=0.008)
    rnd = random.Random(3)
    for j in range(16):                                      # Fransen am Bommel
        a, b = rnd.uniform(0, 6.28), rnd.uniform(-0.5, 1.3)
        v = Vector((math.cos(a) * math.cos(b), math.sin(a) * math.cos(b), math.sin(b))) * 0.078
        T.ellipsoid(f"{name}_franse{j}", (0.05, 0.05, 0.05), bo, loc=(v.x, 0.01 + v.y, cz + 0.5 * H + 0.055 + v.z * 0.95), parent=parent, line=0.004, segs=10, rings=6)
    for s in (-1, 1):                                        # Zöpfchen mit kleinen Bommeln
        for j in range(5):
            T.ellipsoid(f"{name}_zopf{s}{j}", (0.032, 0.032, 0.036), T.mat(f"Zopf_{j % 2}", ("#ffb02e", "#22a098")[j % 2]), loc=(s * (0.128 * hs + 0.003 * j), -0.055, cz - 0.150 * hs - 0.026 * j), parent=parent, line=0.004, segs=10, rings=8)
        T.ellipsoid(f"{name}_zb{s}", (0.062, 0.062, 0.062), T.mat("Strick_nase", "#e23b4a"), loc=(s * (0.128 * hs + 0.016), -0.055, cz - 0.150 * hs - 0.160), parent=parent, line=0.005, segs=14, rings=10)


def muetze_aufsetzen(nm, R, hs=1.14):
    """Mütze über den Kopf: Haare weg (stechen sonst durch), Augenbrauen sitzen außen auf der Wolle."""
    kopf = R["kopf"]
    for n in [o.name for o in kopf.children_recursive if o.name.startswith((f"{nm}_pony", f"{nm}_haar", f"{nm}_locke", f"{nm}_nase", f"{nm}_ohr", f"{nm}_augenring"))]:
        bpy.data.objects.remove(bpy.data.objects[n], do_unlink=True)
    strickhaube(f"{nm}_strick", kopf, hs, 0.15 * hs)
    for b in R["brauen"]:
        for o in b.children:
            o.location.y -= 0.036
            o.location.z += 0.012


def geldsack(name):
    """Jutesack mit Eurozeichen, oben gucken Scheine heraus; Schild „1.000.000 €“ vorn und hinten."""
    e = T.empty(name)
    m, d = T.mat("Sack", "#c99a5e"), T.mat("Sack_d", "#a87a42")
    T.ellipsoid(f"{name}_a", (0.64, 0.54, 0.62), m, loc=(0, 0, 0.30), parent=e, line=0.010, cut=lambda v: v.z < -0.285)
    T.ellipsoid(f"{name}_b", (0.44, 0.38, 0.36), m, loc=(0, 0, 0.52), parent=e, line=0.008)
    T.cylinder(f"{name}_h", 0.115, 0.06, T.mat("Seil", "#f2e6c8"), loc=(0, 0, 0.690), parent=e, line=0.006)
    T.cylinder(f"{name}_o", 0.10, 0.16, m, loc=(0, 0, 0.78), parent=e, line=0.008, r2=0.19, caps=False)
    T.cylinder(f"{name}_i", 0.165, 0.02, d, loc=(0, 0, 0.835), parent=e, line=0)
    for s in (-1, 1):
        KU.bild(f"{name}_e{s}", "euro", (0.30, 0.30), (0, s * 0.277, 0.31), rot=(90, 0, 180 if s > 0 else 0), parent=e)
        T.box(f"{name}_sr{s}", (0.40, 0.012, 0.145), T.mat("Papier", "#fbfaf5"), loc=(0.02, s * 0.262, 0.575), parent=e, line=0.005).rotation_euler[1] = math.radians(-s * 5)
        KU.bild(f"{name}_s{s}", "million", (0.385, 0.132), (0.02, s * 0.270, 0.575), rot=(90, 0, 180 if s > 0 else 0), parent=e).rotation_euler[1] = math.radians(-5 if s < 0 else 5)
    rnd = random.Random(4)
    for k in range(7):
        a = T.empty(f"{name}_g{k}", (0.10 * math.cos(k * 0.9), 0.08 * math.sin(k * 0.9), 0.86 + 0.02 * (k % 3)), e, rot=(rnd.uniform(-25, 25), rnd.uniform(50, 120), k * 51))
        T.box(f"{name}_gr{k}", (0.20, 0.005, 0.10), T.mat("Geld_r", "#76c47e"), parent=a, line=0.004)
        KU.bild(f"{name}_gv{k}", "geld", (0.192, 0.096), (0, -0.0038, 0), parent=a)
        KU.bild(f"{name}_gh{k}", "geld", (0.192, 0.096), (0, 0.0038, 0), rot=(90, 0, 180), parent=a)
    return e


def sparschwein(name, x, y, s=1.0, rot=0.0, parent=None, loc_z=0.0):
    e = T.empty(name, (x, y, loc_z), parent, rot=(0, 0, rot))
    m, d = T.mat("Schwein", "#f79cb4"), T.mat("Schwein_d", "#d9708e")
    T.ellipsoid(f"{name}_k", (1.0 * s, 1.35 * s, 0.95 * s), m, loc=(0, 0, 0.62 * s), parent=e, line=0.012)
    T.ellipsoid(f"{name}_ko", (0.72 * s, 0.62 * s, 0.66 * s), m, loc=(0, -0.62 * s, 0.76 * s), parent=e, line=0.011)
    T.cylinder(f"{name}_r", 0.16 * s, 0.16 * s, d, loc=(0, -0.96 * s, 0.70 * s), parent=e, axis="Y", line=0.009)
    for q in (-1, 1):
        T.ellipsoid(f"{name}_n{q}", (0.05 * s, 0.02 * s, 0.08 * s), T.mat("Schwein_n", "#8c3f58"), loc=(q * 0.06 * s, -1.045 * s, 0.70 * s), parent=e, line=0)
        T.ellipsoid(f"{name}_a{q}", (0.12 * s, 0.07 * s, 0.15 * s), T.mat("Auge_w", "#ffffff"), loc=(q * 0.16 * s, -0.875 * s, 0.88 * s), parent=e, line=0.005)
        T.ellipsoid(f"{name}_p{q}", (0.055 * s, 0.03 * s, 0.07 * s), T.mat("Auge_s", "#1b1d22"), loc=(q * 0.155 * s, -0.915 * s, 0.875 * s), parent=e, line=0)
        T.ellipsoid(f"{name}_oh{q}", (0.20 * s, 0.10 * s, 0.26 * s), d, loc=(q * 0.24 * s, -0.56 * s, 1.08 * s), parent=e, line=0.007).rotation_euler[1] = math.radians(q * 24)
        for j, u in enumerate((-0.38, 0.38)):
            T.cylinder(f"{name}_f{q}{j}", 0.12 * s, 0.30 * s, m, loc=(q * 0.27 * s, u * s, 0.15 * s), parent=e, line=0.009)
    T.box(f"{name}_sl", (0.07 * s, 0.34 * s, 0.03 * s), T.mat("Auge_s", "#1b1d22"), loc=(0, 0.02 * s, 1.09 * s), parent=e, line=0)
    return e


def streifenwagen(name):
    """Kleiner Bus der Polizei, Fahrtrichtung −X, Fenster offen (man sieht hinein). Blaulicht: name_blau_0/1."""
    e = T.empty(name)
    w, bl, s, g = T.mat("Pol_weiss", "#f6f7fa"), T.mat("Pol_blau", "#1e4ca0"), T.mat("Reifen", "#23252b"), T.mat("Pol_grau", "#8f99a8")
    T.box(f"{name}_u", (3.95, 1.90, 0.74), w, loc=(0.32, 0, 0.72), parent=e, line=0.016, bevel=0.07)
    T.box(f"{name}_nase", (0.95, 1.86, 0.62), w, loc=(-1.95, 0, 0.66), parent=e, line=0.016, bevel=0.16)
    T.box(f"{name}_dach", (3.72, 1.84, 0.22), w, loc=(0.42, 0, 1.94), parent=e, line=0.016, bevel=0.09)
    T.box(f"{name}_heck", (0.10, 1.84, 0.95), w, loc=(2.24, 0, 1.45), parent=e, line=0.012)
    for q in (-1, 1):
        for x, dx in ((-1.30, -0.16), (-0.02, 0.0), (1.12, 0.0), (2.20, 0.0)):
            P._stab(f"{name}_s{q}{x}", (x + dx, q * 0.90, 1.05), (x, q * 0.88, 1.86), 0.055, w, e, 0.008)
        T.box(f"{name}_st{q}", (3.97, 0.02, 0.30), bl, loc=(0.32, q * 0.957, 0.80), parent=e, line=0.005)
        KU.bild(f"{name}_sch{q}", "polizei", (1.55, 0.344), (0.55, q * 0.975, 0.80), rot=(90, 0, 180 if q > 0 else 0), parent=e)
        for x in (-1.55, 1.50):
            T.cylinder(f"{name}_r{q}{x}", 0.36, 0.22, s, loc=(x, q * 0.88, 0.36), parent=e, axis="Y", line=0.010, segs=28)
            T.cylinder(f"{name}_fe{q}{x}", 0.18, 0.24, g, loc=(x, q * 0.89, 0.36), parent=e, axis="Y", line=0.006, segs=18)
        T.ellipsoid(f"{name}_li{q}", (0.10, 0.30, 0.24), T.mat("L_scheinwerfer", "#fff6cf"), loc=(-2.41, q * 0.62, 0.74), parent=e, line=0.008)
        T.box(f"{name}_sp{q}", (0.08, 0.18, 0.16), T.mat("Reifen", "#23252b"), loc=(-1.50, q * 1.04, 1.20), parent=e, line=0.007, bevel=0.02)
    T.box(f"{name}_stoss", (0.12, 1.80, 0.16), g, loc=(-2.44, 0, 0.42), parent=e, line=0.008, bevel=0.03)
    KU.bild(f"{name}_front", "polizei_klein", (0.62, 0.238), (-2.445, 0, 0.72), rot=(90, 0, -90), parent=e)
    T.box(f"{name}_armatur", (0.30, 1.7, 0.16), T.mat("Innen", "#3d4352"), loc=(-1.25, 0, 1.08), parent=e, line=0.006)
    for x in (-0.05, 1.15):                                  # Sitzlehnen
        for q in (-1, 1):
            T.box(f"{name}_le{x}{q}", (0.14, 0.62, 0.62), T.mat("Innen", "#3d4352"), loc=(x + 0.12, q * 0.42, 1.28), parent=e, line=0.007, bevel=0.05)
    T.box(f"{name}_balken", (0.34, 1.30, 0.07), T.mat("Innen", "#3d4352"), loc=(-0.25, 0, 2.08), parent=e, line=0.007)
    for k, y in enumerate((-0.40, 0.40)):
        T.ellipsoid(f"{name}_b{k}", (0.30, 0.46, 0.26), T.mat("L_blaulicht", "#3d8bff"), loc=(-0.25, y, 2.15), parent=e, line=0.008)
        b = T.empty(f"{name}_blau_{k}", (-0.25, y, 2.17), e)
        T.ellipsoid(f"{name}_blau_{k}_h", (0.40, 0.58, 0.36), T.mat("L_blau_h", "#bfe0ff"), parent=b, line=0)
    return e


def lampe_alarm(name):
    e = T.empty(name)
    T.ellipsoid(f"{name}_a", (0.26, 0.26, 0.26), T.mat("L_rot", "#ff3b30"), parent=e, line=0.008)
    return e


def _geld(out):
    for k in range(N_GELD):
        e = T.empty(f"geld_{k}")
        T.box(f"geld_{k}_b", (0.26, 0.005, 0.13), T.mat("Geld_r", "#76c47e"), parent=e, line=0.004)
        KU.bild(f"geld_{k}_v", "geld", (0.25, 0.125), (0, -0.0038, 0), parent=e)
        KU.bild(f"geld_{k}_h", "geld", (0.25, 0.125), (0, 0.0038, 0), rot=(90, 0, 180), parent=e)
        out.append(e)


def pflanze(name, x, y, seed=3, s=1.0):
    T.cylinder(f"{name}_t", 0.22 * s, 0.42 * s, T.mat("Topf_b", "#f6efe2"), loc=(x, y, 0.21 * s), line=0.008, r2=0.17 * s)
    rnd = random.Random(seed)
    for k in range(12):
        a, l = rnd.uniform(0, 6.28), rnd.uniform(0.5, 0.85) * s
        o = T.ellipsoid(f"{name}_b{k}", (0.17 * s, 0.05, l), T.mat(f"Blatt_{k % 2}", ("#3f9a56", "#57b36a")[k % 2]), loc=(x + 0.2 * s * math.cos(a), y + 0.2 * s * math.sin(a), 0.5 * s + 0.36 * l), line=0.005, segs=14, rings=10)
        o.rotation_euler = (-0.5 * math.sin(a), 0.5 * math.cos(a), a)


def anziehen(nm, key, R):
    if key == "gamer_warm":
        muetze_aufsetzen(nm, R)


class Bank:
    OHNE_SCHATTEN = ("wand_", "decke", "lampe", "himmel", "fern_")
    anziehen = staticmethod(anziehen)

    @staticmethod
    def bauen():
        X, Y0, Y1, H = 4.3, -4.8, 3.4, 3.4
        wa, wd = T.mat("Bank_wand", "#f4ead2"), T.mat("Bank_wand_d", "#e6d8b8")
        KU.wand("wand_n", "x", Y1, -X, X, H, mat=T.mat("Bank_petrol", "#1f6e74"))
        KU.wand("wand_w", "y", -X, Y0, Y1, H, mat=wd)
        KU.wand("wand_o", "y", X, Y0, Y1, H, mat=wd)
        KU.wand("wand_s", "x", Y0, -X, X, H, loecher=((-0.95, 0.95, 0, 2.40), (-3.5, -1.75, 0.7, 2.3), (1.75, 3.5, 0.7, 2.3)), mat=wa)
        for k, (u0, u1) in enumerate(((-3.5, -1.75), (1.75, 3.5))):
            KU.rahmen(f"fenster_{k}", "x", Y0, u0, u1, 0.7, 2.3, T.mat("Rahmen_b", "#2c3a46"), mitte=((u0 + u1) / 2,))
        KU.rahmen("tuer_r", "x", Y0, -0.95, 0.95, 0, 2.40, T.mat("Rahmen_b", "#2c3a46"))
        for j in range(12):                                  # Marmorboden
            for k in range(10):
                T.box(f"fliese_{j}_{k}", (0.87, 0.72, 0.03), T.mat(f"Marmor_{(j + k) % 2}", ("#efe9dd", "#cfdcdc")[(j + k) % 2]), loc=(-3.9 + 0.87 * k, -4.45 + 0.72 * j, -0.016), line=0)
        T.box("laeufer", (1.5, 5.0, 0.012), T.mat("Laeufer", "#b8323a"), loc=(0, -2.2, 0.006), line=0.004)
        for s in (-1, 1):
            T.box(f"laeufer_{s}", (0.06, 5.0, 0.014), T.mat("Gold", "#f0b93a"), loc=(s * 0.66, -2.2, 0.008), line=0)
        T.box("decke", (2 * X, Y1 - Y0, 0.1), T.mat("Decke", (1.46, 1.43, 1.34)), loc=(0, (Y0 + Y1) / 2, H + 0.05), line=0)
        for k, (x, y) in enumerate(((-2.1, -3.0), (2.1, -3.0), (-2.1, -0.4), (2.1, -0.4), (0, 2.2))):
            KU.deckenlampe(f"lampe_{k}", x, y, H, b=0.5, t=1.1)
        # Schalter
        T.box("theke", (5.6, 0.62, TH_Z - 0.05), T.mat("Theke_h", "#c98d52"), loc=(0, THEKE + 0.31, (TH_Z - 0.05) / 2), line=0.010, bevel=0.01)
        T.box("theke_p", (5.7, 0.74, 0.06), T.mat("Theke_pl", "#fbf6ea"), loc=(0, THEKE + 0.31, TH_Z - 0.02), line=0.008, bevel=0.012)
        for k in range(7):
            T.box(f"theke_f{k}", (0.66, 0.03, 0.74), T.mat("Theke_f", "#1f6e74"), loc=(-2.34 + 0.78 * k, THEKE - 0.01, 0.50), line=0.006, bevel=0.01)
        T.box("theke_s", (5.6, 0.05, 0.08), T.mat("Gold", "#f0b93a"), loc=(0, THEKE - 0.01, 0.06), line=0.004)
        KU.bild("bank_schild", "bank", (3.0, 0.84), (0, Y1 - 0.09, 2.78))
        T.box("bank_rahmen", (3.1, 0.04, 0.94), T.mat("Gold", "#f0b93a"), loc=(0, Y1 - 0.065, 2.78), line=0.008)
        T.box("zinsen_r", (1.30, 0.08, 0.56), T.mat("Auge_s", "#1b1d22"), loc=(-2.95, Y1 - 0.10, 2.66), line=0.008)
        KU.bild("zinsen_b", "zinsen", (1.22, 0.488), (-2.95, Y1 - 0.145, 2.66))
        T.box("kasse_r", (0.62, 0.04, 0.24), T.mat("Auge_s", "#1b1d22"), loc=(1.62, THEKE + 0.10, 1.62), line=0.006)
        KU.bild("kasse_b", "kasse", (0.58, 0.206), (1.62, THEKE + 0.075, 1.62))
        KU.bild("kasse_h", "kasse", (0.58, 0.206), (1.62, THEKE + 0.125, 1.62), rot=(90, 0, 180))
        for s in (-1, 1):
            T.cylinder(f"kasse_s{s}", 0.012, 0.42, T.mat("Griff", "#d9dde3"), loc=(1.62 + s * 0.24, THEKE + 0.10, 1.29), line=0.003)
        T.box("pc", (0.50, 0.05, 0.34), T.mat("Auge_s", "#1b1d22"), loc=(-0.72, THEKE + 0.50, 1.36), line=0.007, bevel=0.012)
        T.box("pc_f", (0.08, 0.08, 0.16), T.mat("Griff", "#d9dde3"), loc=(-0.72, THEKE + 0.52, 1.14), line=0.004)
        for k, x in enumerate((-2.1, -1.65, 2.35)):          # Prospekte, kleine Schweinchen
            sparschwein(f"mini_{k}", x, THEKE + 0.28, 0.20, rot=(20, -15, 10)[k], loc_z=TH_Z + 0.01)
        # Tresortür
        tx = 3.05
        T.cylinder("tresor", 0.92, 0.18, T.mat("Stahl", "#aab6c4"), loc=(tx, Y1 - 0.12, 1.25), axis="Y", line=0.014, segs=40)
        T.cylinder("tresor_i", 0.74, 0.10, T.mat("Stahl_h", "#cdd6e0"), loc=(tx, Y1 - 0.20, 1.25), axis="Y", line=0.010, segs=40)
        for k in range(10):
            a = 2 * math.pi * k / 10
            T.cylinder(f"tresor_b{k}", 0.045, 0.06, T.mat("Gold", "#f0b93a"), loc=(tx + 0.83 * math.cos(a), Y1 - 0.22, 1.25 + 0.83 * math.sin(a)), axis="Y", line=0.004, segs=12)
        T.torus("tresor_rad", 0.30, 0.030, T.mat("Gold", "#f0b93a"), loc=(tx, Y1 - 0.34, 1.25), axis="Y", line=0.005)
        for k in range(3):
            a = math.pi * k / 3
            P._stab(f"tresor_s{k}", (tx - 0.36 * math.cos(a), Y1 - 0.34, 1.25 - 0.36 * math.sin(a)), (tx + 0.36 * math.cos(a), Y1 - 0.34, 1.25 + 0.36 * math.sin(a)), 0.020, T.mat("Gold", "#f0b93a"), None, 0.004)
        # Riesensparschwein auf dem Sockel, Plakate, Pflanzen, Absperrung
        T.cylinder("sockel", 0.78, 0.36, T.mat("Theke_pl", "#fbf6ea"), loc=(PX, PY, 0.18), line=0.012, segs=36)
        sparschwein("riese", PX, PY, 1.12, rot=38, loc_z=0.36)
        for nm, x, rx in (("w", -X + 0.075, 90), ("o", X - 0.075, -90)):
            for k, y in enumerate((-3.4, -1.2)):
                KU.bild(f"plakat_{nm}{k}", ("plakat", "muetzen_ab")[(k + (nm == "o")) % 2], ((0.98, 1.264), (0.98, 1.232))[(k + (nm == "o")) % 2], (x, y, 1.75), rot=(90, 0, rx))
        for k, x in enumerate((-1.36, 1.36)):                # Schild links und rechts vom Eingang (innen und außen)
            KU.bild(f"ab_{k}", "muetzen_ab", (0.52, 0.654), (x, Y0 + 0.075, 1.62), rot=(90, 0, 180))
        pflanze("pfl1", -3.6, -4.2, 3)
        pflanze("pfl2", 3.6, -4.2, 5)
        pflanze("pfl3", 3.75, 1.0, 7, 1.1)
        po = ((-1.35, -0.55), (-1.35, -2.2), (1.35, -0.55), (1.35, -2.2))
        for k, (x, y) in enumerate(po):
            T.cylinder(f"pf_{k}", 0.026, 0.94, T.mat("Gold", "#f0b93a"), loc=(x, y, 0.47), line=0.005)
            T.cylinder(f"pf_f{k}", 0.15, 0.03, T.mat("Gold", "#f0b93a"), loc=(x, y, 0.02), line=0.005)
            T.ellipsoid(f"pf_k{k}", (0.075, 0.075, 0.075), T.mat("Gold", "#f0b93a"), loc=(x, y, 0.96), line=0.005)
        for a, b in ((0, 1), (2, 3)):
            pts = [Vector((po[a][0], po[a][1] + (po[b][1] - po[a][1]) * u / 8, 0.88 - 0.22 * 4 * (u / 8) * (1 - u / 8))) for u in range(9)]
            for j in range(8):
                P._stab(f"seil_{a}{j}", tuple(pts[j]), tuple(pts[j + 1]), 0.024, T.mat("Kordel", "#b8323a"), None, 0.005)
        T.cylinder("uhr", 0.24, 0.05, T.mat("Theke_pl", "#fbf6ea"), loc=(0, Y0 + 0.11, 2.86), axis="Y", line=0.009, segs=30)
        T.box("uhr_1", (0.02, 0.02, 0.17), T.mat("Auge_s", "#1b1d22"), loc=(0.0, Y0 + 0.14, 2.93), line=0)
        T.box("uhr_2", (0.12, 0.02, 0.02), T.mat("Auge_s", "#1b1d22"), loc=(0.055, Y0 + 0.14, 2.86), line=0)
        # Blick durch Tür und Fenster: verschneite Straße
        KU.schneeland("aussen", -22, 22, -34, Y0 - 0.12, z=-0.03, huegel=10)
        for k in range(5):
            KU.haus(f"fern_{k}", -12 + 6.0 * k, -16, 5.0, (6, 7.2, 5.6)[k % 3], ("#f2a65a", "#8fc0e8", "#f5d36a", "#e88a7a", "#9fd0a0")[k], seed=k + 4, front=1, licht=0.3)
        tanne("baum_a", -2.3, -9.5, 3.2)
        tanne("baum_b", 3.0, -10.5, 3.6)
        KU.himmel("himmel", "himmel_tag", 0, -46, 12, b=110, h=62, rot=180)

    @staticmethod
    def beweglich():
        out = [geldsack("sack"), lampe_alarm("alarm")]
        _geld(out)
        return out


class Strasse:
    OHNE_SCHATTEN = ("himmel", "fern_")
    anziehen = staticmethod(anziehen)

    @staticmethod
    def bauen():
        KU.schneeland("boden", -40, 40, -40, 20, z=-0.10, huegel=26, seed=9, frei=[(x, -1.5, 5.5) for x in range(-38, 40, 4)])
        T.box("fahrbahn", (80, 5.6, 0.04), T.mat("Fahrbahn", "#8d97a8"), loc=(0, -2.7, -0.07), line=0)
        for k in range(20):
            T.box(f"strich_{k}", (1.5, 0.14, 0.01), T.mat("Strich", "#f2f5fa"), loc=(-38 + 4 * k, -2.7, -0.045), line=0)
        for nm, y0, y1 in (("gehweg", 0.15, 3.1), ("gehweg2", -8.2, -5.55)):
            T.box(nm, (80, y1 - y0, 0.14), T.mat("Gehweg", "#dfe6f0"), loc=(0, (y0 + y1) / 2, -0.07), line=0.006)
        for s in (-1, 1):                                    # Schneewall am Bordstein
            for k in range(26):
                x = -26 + 2.05 * k
                if s > 0 and abs(x - 0.6) < 4.2:
                    continue
                T.ellipsoid(f"wall_{s}{k}", (2.4, 0.7, 0.44), T.mat("Schneeboden", "#eaf1fb"), loc=(x, 0.10 if s > 0 else -5.55, 0.02), line=0.006)
        # Bankfassade
        fa = T.mat("Fassade", "#e9ddc2")
        KU.wand("bank_w", "x", 3.1, -6.0, 6.0, 6.2, loecher=((-0.95, 0.95, 0, 2.4), (-4.4, -2.0, 0.8, 2.4), (2.9, 5.0, 0.8, 2.4)), mat=fa, line=0.012)
        T.box("bank_innen", (11.8, 0.1, 6.0), T.mat("Innen_warm", "#f2c983"), loc=(0, 4.2, 3.0), line=0)
        for k, (u0, u1) in enumerate(((-4.4, -2.0), (2.9, 5.0))):
            KU.rahmen(f"bf_{k}", "x", 3.1, u0, u1, 0.8, 2.4, T.mat("Rahmen_b", "#2c3a46"), mitte=((u0 + u1) / 2,), bank=(0.20, -1))
        KU.rahmen("bt", "x", 3.1, -0.95, 0.95, 0, 2.4, T.mat("Rahmen_b", "#2c3a46"), mitte=(0,))
        for k in range(8):                                   # Säulen
            pass
        for x in (-1.45, 1.45, -5.4, 5.6):
            T.cylinder(f"saeule_{x}", 0.24, 2.9, T.mat("Theke_pl", "#fbf6ea"), loc=(x, 2.86, 1.45), line=0.012)
            T.box(f"saeule_o{x}", (0.62, 0.62, 0.16), T.mat("Theke_pl", "#fbf6ea"), loc=(x, 2.86, 2.95), line=0.010)
        T.box("gesims", (12.2, 0.7, 0.26), T.mat("Theke_pl", "#fbf6ea"), loc=(0, 2.86, 3.14), line=0.012)
        T.box("gesims_s", (12.2, 0.72, 0.12), T.mat("Schneeboden", "#eaf1fb"), loc=(0, 2.84, 3.32), line=0.008, bevel=0.04)
        KU.bild("bank_gross", "bank", (3.6, 1.008), (0, 2.96, 4.05))
        T.box("bank_gross_r", (3.74, 0.10, 1.14), T.mat("Gold", "#f0b93a"), loc=(0, 3.02, 4.05), line=0.010)
        T.box("thermo_r", (0.98, 0.12, 0.50), T.mat("Auge_s", "#1b1d22"), loc=(2.28, 2.98, 1.98), line=0.008)
        KU.bild("thermo_b", "minus12", (0.90, 0.422), (2.28, 2.915, 1.98))
        KU.bild("ab_aussen", "muetzen_ab", (0.62, 0.78), (-1.45, 2.60, 1.55))
        T.box("ab_aussen_r", (0.66, 0.02, 0.82), T.mat("Auge_s", "#1b1d22"), loc=(-1.45, 2.612, 1.55), line=0.006)
        KU.bild("plakat_f", "plakat", (0.98, 1.264), (-3.2, 4.10, 1.6))
        for k in range(3):                                   # Eiszapfen am Gesims
            pass
        rnd = random.Random(5)
        for k in range(34):
            x = -5.9 + 0.35 * k
            l = rnd.uniform(0.12, 0.42)
            T.cylinder(f"zapfen_{k}", 0.001, l, T.mat("Eis", "#cfeaf8"), loc=(x, 2.52, 3.02 - l / 2), line=0.004, segs=10, r2=0.035)
        farben = ("#f2a65a", "#8fc0e8", "#f5d36a", "#e88a7a", "#9fd0a0", "#d9a6d8")
        for k in range(4):                                   # Nachbarhäuser
            for s in (-1, 1):
                KU.haus(f"nb_{s}{k}", s * (8.6 + 5.4 * k), 3.2, 4.9, (5.6, 6.8, 5.2, 7.2)[k], farben[(k + (s > 0) * 2) % 6], seed=k + 7 + 10 * (s > 0), front=-1, licht=0.3)
        for k in range(10):
            KU.haus(f"fern_{k}", -26 + 5.8 * k, -9.4, 5.1, (6.4, 7.6, 5.8)[k % 3], farben[(k + 1) % 6], seed=k + 30, front=1, licht=0.35)
            T.box(f"fern_t{k}", (0.95, 0.10, 2.0), T.mat(f"Tuer_{k % 3}", ("#3f6fb5", "#b8443c", "#3f8a5a")[k % 3]), loc=(-26 + 5.8 * k, -9.34, 1.0), line=0.01)
        for k, x in enumerate((-7.5, 6.4, 14.0)):
            laterne(f"laterne_{k}", x, 0.75, -1)
        for k, (x, y, h) in enumerate(((-9.5, -7.0, 3.4), (4.2, -7.2, 3.0), (11.5, -7.0, 3.8))):
            tanne(f"tanne_{k}", x, y, h)
        KU.himmel_rund("himmel", "himmel_tag", mitte=(0, 0), start=15)

    @staticmethod
    def beweglich():
        out = [streifenwagen("taxi"), geldsack("sack")]
        out += [bpy.data.objects[f"taxi_blau_{k}"] for k in (0, 1)]     # Lampen blinken einzeln
        m = T.empty("muetze_los")                            # die Mütze allein, zum Hochhalten und Aufsetzen
        strickhaube("muetze_los_s", m, 1.14, 0.15 * 1.14)
        out.append(m)
        z = T.empty("nase_eis")
        T.cylinder("nase_eis_z", 0.001, 0.10, T.mat("Eis_h", "#a9def8"), loc=(0, 0, -0.05), parent=z, line=0.003, segs=12, r2=0.016)
        out.append(z)
        rnd = random.Random(2)
        for k in range(N_HAUCH):
            e = T.empty(f"hauch_{k}")
            g = 0.10 + 0.03 * k
            T.ellipsoid(f"hauch_{k}_b", (g, g, g * 0.85), T.mat("Hauch", "#f4f8fd"), parent=e, line=0.004, segs=14, rings=10)
            out.append(e)
        for k in range(N_FLOCKE):
            e = T.empty(f"flocke_{k}")
            g = rnd.uniform(0.025, 0.05)
            T.ellipsoid(f"flocke_{k}_b", (g, g, g), T.mat("Flocke", "#ffffff"), parent=e, line=0.002, segs=8, rings=6)
            out.append(e)
        return out
