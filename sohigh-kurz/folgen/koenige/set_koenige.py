"""Bühnenbild „Drei Könige ausgeraubt“: deine Haustür mit Vordach im Schnee (draußen −Y, Abendhimmel), dahinter dein Flur (+Y).

Podest z = 0 (gleich hoch wie der Flur), Gelände z = GZ. Türblatt: Scharnier links (x = −TB/2), geht nach innen auf (positiver Winkel).
"""
import math
import random

import bmesh
import bpy

import kulissen as KU
import props as P
import toon as T
from set_strasse import laterne, tanne

TB, TH = 1.06, 2.12                            # Haustür
H, GZ = 2.62, -0.17
N_FLOCKE, N_TRAENE, N_NOTE = 26, 24, 6
GOLD = ("#f7c52f", "#d9981a")


# ---------------------------------------------------------------- Requisiten
def krone(name, parent, z, r, farbe=GOLD, steine=("#e23b4a", "#3f8fe0", "#36a06c"), zacken=7, hoch=0.15, kipp=(0, 0), y=0.0):
    """Pappkrone: Reif mit Zacken, innen dunkler, Kugeln auf den Spitzen, Steine vorn. Drehpunkt = Mitte der Unterkante."""
    piv = T.empty(name, (0, y, z), parent, rot=(kipp[0], kipp[1], 0))
    n = zacken * 8
    for teil, f, dr in (("a", farbe[0], 0.0), ("i", farbe[1], -0.010)):
        bm = bmesh.new()
        ring = []
        for k in range(n):
            a = 2 * math.pi * k / n
            u = abs(((k / 8.0) % 1.0) - 0.5) * 2              # 0 in der Mitte des Zackens, 1 im Tal
            h = hoch * (0.50 + 0.50 * (1 - u))
            ring.append([bm.verts.new(((r + dr + 0.22 * zz) * math.sin(a), -(r + dr + 0.22 * zz) * math.cos(a), zz)) for zz in (0.0, h)])
        for k in range(n):
            q = [ring[k][0], ring[(k + 1) % n][0], ring[(k + 1) % n][1], ring[k][1]]
            bm.faces.new(q if teil == "a" else q[::-1])
        bm.normal_update()
        T._obj(f"{name}_{teil}", bm, T.mat(f"Krone_{f}", f), piv, True, 0)
    schwarz = T.mat("Kante", "#14100c")
    pts = []
    for k in range(0, 2 * zacken):                           # Kontur: Tal, Spitze, Tal …
        a = math.pi * k / zacken
        h = hoch * (1.0 if k % 2 else 0.5)
        pts.append(((r + 0.22 * h) * math.sin(a), -(r + 0.22 * h) * math.cos(a), h))
    for k in range(len(pts)):
        P._stab(f"{name}_k{k}", pts[k], pts[(k + 1) % len(pts)], 0.0045, schwarz, piv, 0)
        if k % 2:
            T.ellipsoid(f"{name}_sp{k}", (0.030, 0.030, 0.030), T.mat("Krone_perle", "#fff3c9"), loc=pts[k], parent=piv, line=0.003, segs=12, rings=8)
    T.torus(f"{name}_reif", r + 0.004, 0.012, T.mat(f"Krone_{farbe[1]}", farbe[1]), loc=(0, 0, 0.012), parent=piv, axis="Z", segs=40, rsegs=8, line=0.004)
    for k, w in enumerate((-50, -25, 0, 25, 50)):
        a = math.radians(w)
        T.ellipsoid(f"{name}_st{k}", (0.034, 0.018, 0.040), T.mat(f"Stein_{steine[k % 3]}", steine[k % 3]), loc=((r + 0.014) * math.sin(a), -(r + 0.014) * math.cos(a), 0.050), parent=piv, line=0.003, segs=12, rings=8)
    return piv


def _zacken_stern(name, parent, n, ra, ri, dicke, m, y=0.0, start=90.0, line=0.006):
    pts = []
    for k in range(2 * n):
        a = math.radians(start + 180.0 * k / n)
        r = ri if k % 2 else ra
        pts.append((r * math.cos(a), r * math.sin(a)))
    return P._prisma(name, pts, dicke, m, parent=parent, loc=(0, y, 0), line=line)


def stern(name="stern"):
    """Der Stern am Stock: Drehpunkt = Griff, 0,95 m darüber dreht sich <name>_rad."""
    piv = T.empty(name)
    P._stab(f"{name}_stock", (0, 0, -0.72), (0, 0, 0.95), 0.018, T.mat("Stock", "#8a5a34"), piv, 0.005)
    for k in range(6):                                       # rotes Band um den Stock
        T.torus(f"{name}_band{k}", 0.019, 0.006, T.mat("Band", "#e23b4a"), loc=(0, 0, 0.22 + 0.11 * k), parent=piv, axis="Z", segs=16, rsegs=6, line=0)
    rad = T.empty(f"{name}_rad", (0, -0.045, 0.98), piv)
    _zacken_stern(f"{name}_r1", rad, 8, 0.36, 0.17, 0.03, T.mat("Stern_d", "#e2931f"), start=90 + 22.5)
    _zacken_stern(f"{name}_r2", rad, 8, 0.33, 0.16, 0.03, T.mat("L_stern", "#ffd84a"), y=-0.025)
    T.ellipsoid(f"{name}_m", (0.17, 0.06, 0.17), T.mat("L_sternmitte", "#fff3c0"), loc=(0, -0.05, 0), parent=rad, line=0.005)
    for s in (-1, 1):                                        # kleines Gesicht: der Stern freut sich
        T.ellipsoid(f"{name}_au{s}", (0.022, 0.014, 0.032), T.mat("Auge_s", "#1b1d22"), loc=(s * 0.033, -0.078, 0.014), parent=rad, line=0, segs=10, rings=8)
    return piv


def kasse(name="kasse"):
    """Spendenkasse mit Schlitz und Klappdeckel (<name>_deckel, Scharnier hinten). Drehpunkt = Mitte des Bodens, Vorderseite −Y."""
    piv = T.empty(name)
    rot, du = T.mat("Kasse", "#d8343f"), T.mat("Kasse_d", "#9c2230")
    b, t, h, w = 0.34, 0.22, 0.25, 0.014
    T.box(f"{name}_bo", (b, t, 0.02), du, loc=(0, 0, 0.01), parent=piv, line=0.006)
    for s in (-1, 1):
        T.box(f"{name}_s{s}", (w, t, h), rot, loc=(s * (b - w) / 2, 0, h / 2), parent=piv, line=0.006)
        T.box(f"{name}_v{s}", (b, w, h), rot, loc=(0, s * (t - w) / 2, h / 2), parent=piv, line=0.006)
    KU.bild(f"{name}_schild", "kasse", (0.305, 0.229), (0, -t / 2 - 0.006, h / 2), parent=piv)
    T.box(f"{name}_inhalt", (b - 0.03, t - 0.03, 0.02), T.mat("Kasse_i", "#5a1420"), loc=(0, 0, 0.12), parent=piv, line=0)
    rnd = random.Random(3)
    for k in range(20):                                      # Münzen und Spielgeld drin
        T.cylinder(f"{name}_mu{k}", 0.020, 0.006, T.mat(f"Muenze_{k % 2}", ("#f7c52f", "#d7dbe2")[k % 2]), loc=(rnd.uniform(-0.13, 0.13), rnd.uniform(-0.07, 0.07), 0.135 + 0.004 * (k % 5)), parent=piv, line=0.002, segs=14)
    for k in range(4):
        KU.bild(f"{name}_sc{k}", "schein20", (0.15, 0.075), (rnd.uniform(-0.09, 0.09), rnd.uniform(-0.03, 0.03), 0.165 + 0.008 * k), rot=(rnd.uniform(8, 24), 0, rnd.uniform(-60, 60)), parent=piv)
    d = T.empty(f"{name}_deckel", (0, t / 2, h), piv)
    T.box(f"{name}_db", (b + 0.02, t + 0.02, 0.024), rot, loc=(0, -t / 2, 0.012), parent=d, line=0.006, bevel=0.006)
    T.box(f"{name}_ds", (0.12, 0.022, 0.004), T.mat("Auge_s", "#1b1d22"), loc=(0, -t / 2, 0.026), parent=d, line=0)
    return piv


def gabe(name, art):
    """Was die Kinder drauflegen: Mandarine, Lolli, Schokotaler, Teddy. Drehpunkt = Unterkante."""
    if art == "teddy":
        piv = T.empty(name)
        P.teddy(f"{name}_t", parent=piv, s=0.62)
        return piv
    piv = T.empty(name)
    if art == "mandarine":
        T.ellipsoid(f"{name}_m", (0.095, 0.095, 0.080), T.mat("Mandarine", "#ff9a2e"), loc=(0, 0, 0.04), parent=piv, line=0.005)
        T.ellipsoid(f"{name}_b", (0.045, 0.02, 0.008), T.mat("Blatt_m", "#3f9a56"), loc=(0.02, 0, 0.082), parent=piv, line=0.003, segs=12, rings=6)
    elif art == "lolli":
        P._stab(f"{name}_s", (0, 0, 0), (0, 0, 0.18), 0.006, T.mat("Stiel", "#fbf8f0"), piv, 0.002)
        for k, (r, f) in enumerate(((0.062, "#ff5f8f"), (0.044, "#fff3f6"), (0.028, "#ff5f8f"), (0.012, "#fff3f6"))):
            T.cylinder(f"{name}_l{k}", r, 0.020 + 0.006 * k, T.mat(f"Lolli_{k % 2}", f), loc=(0, 0, 0.235), parent=piv, axis="Y", line=0.004 if k == 0 else 0, segs=28)
    elif art == "taler":
        T.cylinder(f"{name}_t", 0.055, 0.014, T.mat("Taler", "#f7c52f"), loc=(0, 0, 0.055), parent=piv, axis="Y", line=0.004, segs=28)
        T.torus(f"{name}_r", 0.044, 0.004, T.mat("Taler_d", "#c98a12"), loc=(0, -0.008, 0.055), parent=piv, axis="Y", segs=28, rsegs=6, line=0)
    return piv


def note(name, farbe, doppelt=False):
    """Musiknote aus Pappe (schaut nach −Y)."""
    piv, m = T.empty(name), T.mat(f"Note_{farbe}", farbe)
    for s in ((-1, 1) if doppelt else (0,)):
        o = T.ellipsoid(f"{name}_k{s}", (0.075, 0.03, 0.055), m, loc=(0.06 * s, 0, 0), parent=piv, line=0.005, segs=18, rings=10)
        o.rotation_euler[1] = math.radians(-22)
        T.box(f"{name}_h{s}", (0.013, 0.02, 0.17), m, loc=(0.06 * s + 0.032, 0, 0.085), parent=piv, line=0.004)
    if doppelt:
        T.box(f"{name}_b", (0.135, 0.02, 0.032), m, loc=(0.032, 0, 0.165), parent=piv, line=0.004)
    else:
        P._prisma(f"{name}_f", [(0.03, 0.17), (0.085, 0.10), (0.078, 0.145), (0.038, 0.185)], 0.02, m, parent=piv, line=0.004)
    return piv


# ---------------------------------------------------------------- Kostüm
def anziehen(nm, key, R):
    """Kronen für die drei Kinder (Pivot <Figur>_krone)."""
    if not key.startswith("koenig"):
        return
    k = int(key[-1]) - 1
    hs = 1.22
    krone(f"{nm}_krone", R["kopf"], 0.15 * hs + 0.078 * hs, 0.147 * hs, steine=(("#e23b4a", "#3f8fe0", "#36a06c"), ("#e07ab5", "#36a06c", "#e23b4a"), ("#3f8fe0", "#e23b4a", "#9b6bd1"))[k],
          zacken=(7, 6, 8)[k], hoch=(0.17, 0.15, 0.16)[k], kipp=((-4, 5), (-4, -6), (-4, 3))[k], y=0.004)


class Haustuer:
    OHNE_SCHATTEN = ("himmel", "fern_", "f_wand", "f_decke", "lampe", "wand_")
    anziehen = staticmethod(anziehen)

    @staticmethod
    def bauen():
        Haustuer._garten()
        Haustuer._fassade()
        Haustuer._flur()

    @staticmethod
    def _garten():
        sch = T.mat("Schneeboden", "#dfe3fb")
        KU.schneeland("boden", -40, 40, -44, 12, z=GZ, farbe="#dfe3fb", huegel=30, seed=5, frei=[(0, y, 1.9) for y in (-1, -2.5, -4, -5.5, -7)] + [(x, -11, 4.0) for x in range(-38, 40, 4)])
        T.box("weg", (1.25, 5.4, 0.03), T.mat("Weg", "#b9bfe6"), loc=(0, -4.4, GZ + 0.005), line=0.004)
        rnd = random.Random(8)
        for k in range(30):                                  # viele kleine Fußspuren bis zur Tür
            x, y = rnd.uniform(-0.48, 0.48), -6.9 + 0.17 * k
            o = T.ellipsoid(f"spur_{k}", (0.09, 0.19, 0.02), T.mat("Spur", "#9aa2d6"), loc=(x, y, GZ + 0.022), line=0, segs=12, rings=6)
            o.rotation_euler[2] = math.radians(rnd.uniform(-16, 16))
        T.box("podest", (3.0, 1.62, 0.17), T.mat("Podest", "#a7adc9"), loc=(0, -0.81, GZ / 2), line=0.010, bevel=0.01)
        for s in (-1, 1):                                    # freigeschaufelt: Schnee nur am Rand
            T.ellipsoid(f"pod_s{s}", (0.62, 1.5, 0.24), sch, loc=(s * 1.42, -0.85, 0.0), line=0.006)
            T.ellipsoid(f"pod_r{s}", (1.5, 0.7, 0.5), sch, loc=(s * 1.9, -1.95, GZ), line=0.006)
        KU.bild("matte", "matte", (0.92, 0.505), (0, -0.44, 0.012), rot=(0, 0, 0))
        # Zaun mit Tor, Büsche, Tannen, Schneemannreste, Straße, Häuser gegenüber
        we = T.mat("Zaun", "#f7f4ff")
        for s in (-1, 1):
            for k in range(16):
                x = s * (0.95 + 0.36 * k)
                T.box(f"zaun_{s}{k}", (0.12, 0.04, 0.86), we, loc=(x, -7.2, GZ + 0.43), line=0.006)
                T.ellipsoid(f"zaun_s{s}{k}", (0.17, 0.12, 0.10), sch, loc=(x, -7.2, GZ + 0.88), line=0.004, segs=12, rings=8)
            for z in (0.26, 0.64):
                T.box(f"zaun_q{s}{z}", (5.6, 0.03, 0.08), we, loc=(s * 3.7, -7.16, GZ + z), line=0.005)
        for k, (x, y, g) in enumerate(((-2.3, -1.2, 0.8), (-3.2, -1.0, 1.0), (2.4, -1.1, 0.9), (3.4, -1.0, 0.75))):
            T.ellipsoid(f"busch_{k}", (1.0 * g, 0.9 * g, 0.9 * g), T.mat("Busch", "#3c7a5c"), loc=(x, y, GZ + 0.34 * g), line=0.010)
            T.ellipsoid(f"busch_s{k}", (0.92 * g, 0.84 * g, 0.42 * g), sch, loc=(x, y, GZ + 0.66 * g), line=0.006)
        T.box("strasse", (80, 4.6, 0.03), T.mat("Fahrbahn", "#8f95c4"), loc=(0, -11.0, GZ + 0.005), line=0)
        for s in (-1, 1):
            for k in range(24):
                T.ellipsoid(f"wall_{s}{k}", (2.3, 0.7, 0.42), sch, loc=(-25 + 2.1 * k, -11.0 + s * 2.5, GZ), line=0.006)
        farben = ("#c98a9a", "#8f86c9", "#d9a27c", "#7fa0c4", "#c07a8a", "#a890c8")
        for k in range(10):
            KU.haus(f"fern_{k}", -25 + 5.6 * k, -15.2, 4.9, (4.6, 5.8, 4.4)[k % 3], farben[k % 6], seed=k + 20, front=1, licht=0.85, z=GZ)
            T.box(f"fern_t{k}", (0.95, 0.10, 2.0), T.mat(f"Tuer_{k % 3}", ("#5a4a8a", "#8a3a4a", "#3a6a6a")[k % 3]), loc=(-25 + 5.6 * k, -15.1, GZ + 1.0), line=0.01)
        for k, x in enumerate((-4.6, 4.4, 12.0)):
            laterne(f"laterne_{k}", x, -8.1, 1)
        for k, (x, y, h) in enumerate(((-5.4, -5.4, 3.4), (5.2, -5.0, 2.9), (-9.5, -3.5, 4.0), (9.4, -6.0, 3.6))):
            tanne(f"tanne_{k}", x, y, h)
        for k, (x, y, d, zz) in enumerate(((2.35, -3.7, 0.72, 0.28), (2.35, -3.7, 0.52, 0.78), (2.35, -3.7, 0.38, 1.16))):      # Schneemann mit Partyhut
            T.ellipsoid(f"sm_{k}", (d, d, d * 0.94), sch, loc=(x, y, GZ + zz), line=0.008)
        T.cylinder("sm_hut", 0.001, 0.30, T.mat("Partyhut", "#e0508a"), loc=(2.35, -3.7, GZ + 1.46), line=0.006, r2=0.11)
        T.cylinder("sm_nase", 0.001, 0.18, T.mat("Moehre", "#ff8a2a"), loc=(2.28, -3.52, GZ + 1.17), axis="Y", line=0.004, r2=0.028)
        for s in (-1, 1):
            T.ellipsoid(f"sm_a{s}", (0.04, 0.04, 0.05), T.mat("Auge_s", "#1b1d22"), loc=(2.33 + 0.08 * s, -3.53, GZ + 1.24), line=0, segs=10, rings=8)
            T.ellipsoid(f"sm_ah{s}", (0.04, 0.04, 0.05), T.mat("Auge_s", "#1b1d22"), loc=(2.35 + 0.08 * s, -3.88, GZ + 1.24), line=0, segs=10, rings=8)
        KU.himmel_rund("himmel", "himmel_abend", mitte=(0, 0), start=20, z0=-9, h=62)

    @staticmethod
    def _fassade():
        fa, we = T.mat("Fassade", "#e08a6a"), T.mat("Zierde", "#fdf3e2")
        KU.wand("wand_f", "x", 0.10, -6.5, 6.5, 5.6, loecher=((-TB / 2, TB / 2, 0, TH), (-4.3, -2.5, 0.85, 2.15), (2.5, 4.3, 0.85, 2.15)), mat=fa, dicke=0.20, z0=GZ, line=0.012)
        T.box("sockel_f1", (5.9, 0.06, 0.40), T.mat("Sockel", "#9a6a72"), loc=(-3.55, -0.02, GZ + 0.20), line=0.006)
        T.box("sockel_f2", (5.9, 0.06, 0.40), T.mat("Sockel", "#9a6a72"), loc=(3.55, -0.02, GZ + 0.20), line=0.006)
        for k, (u0, u1) in enumerate(((-4.3, -2.5), (2.5, 4.3))):
            T.box(f"fe_i{k}", (1.8, 0.02, 1.3), T.mat("L_fenster", "#ffd67a"), loc=((u0 + u1) / 2, 0.12, 1.5), line=0)
            KU.rahmen(f"fe_{k}", "x", 0.04, u0, u1, 0.85, 2.15, we, tiefe=0.20, mitte=((u0 + u1) / 2,), quer=(1.62,), bank=(0.22, -1))
            for s in (-1, 1):                                # Fensterläden
                T.box(f"laden_{k}{s}", (0.52, 0.05, 1.34), T.mat("Laden", "#2f6f72"), loc=((u0 + u1) / 2 + s * 1.20, -0.03, 1.5), line=0.008)
                for j in range(6):
                    T.box(f"laden_{k}{s}{j}", (0.42, 0.02, 0.05), T.mat("Laden_d", "#22555a"), loc=((u0 + u1) / 2 + s * 1.20, -0.065, 1.0 + 0.2 * j), line=0)
            T.box(f"fe_s{k}", (1.98, 0.24, 0.09), T.mat("Schneeboden", "#dfe3fb"), loc=((u0 + u1) / 2, -0.10, 0.865), line=0.005, bevel=0.03)
        # Türzarge, Oberlicht, Vordach mit Schnee und Lichterkette
        for s in (-1, 1):
            T.box(f"zarge_{s}", (0.12, 0.30, TH + 0.04), we, loc=(s * (TB / 2 + 0.05), 0.085, (TH + 0.04) / 2), line=0.007)
            T.box(f"pfosten_{s}", (0.13, 0.13, 2.46), we, loc=(s * 1.38, -1.42, 1.23), line=0.008)
            T.box(f"konsole_{s}", (0.10, 1.34, 0.10), we, loc=(s * 1.38, -0.72, 2.43), line=0.006)
        T.box("zarge_o", (TB + 0.22, 0.30, 0.14), we, loc=(0, 0.085, TH + 0.05), line=0.007)      # Unterkante 2 cm tiefer als die Wandöffnung
        T.box("vd_balken", (3.0, 0.12, 0.14), we, loc=(0, -1.42, 2.50), line=0.008)
        T.box("vd_decke", (3.0, 1.52, 0.05), T.mat("Vordach_i", "#f0d9b8"), loc=(0, -0.72, 2.585), line=0)
        P._prisma("vd_dach", [(-1.72, 0), (1.72, 0), (0, 0.78)], 1.66, T.mat("Dachziegel", "#7a4a62"), loc=(0, -0.72, 2.60), line=0.012)
        P._prisma("vd_schnee", [(-1.80, 0.02), (-1.72, -0.02), (0, 0.74), (1.72, -0.02), (1.80, 0.02), (0, 0.98)], 1.78, T.mat("Schneeboden", "#dfe3fb"), loc=(0, -0.74, 2.62), line=0.010)
        for k in range(17):
            x = -1.34 + 2.68 * k / 16
            f = ("#ffd34d", "#ff6b6b", "#6fd08c", "#6fb4ff")[k % 4]
            T.ellipsoid(f"licht_{k}", (0.065, 0.065, 0.085), T.mat(f"L_kette_{f}", f), loc=(x, -1.50, 2.38 - 0.045 * math.sin(math.pi * 4 * k / 16) ** 2), line=0.004, segs=12, rings=8)
        rnd = random.Random(6)
        for k in range(15):
            l = rnd.uniform(0.08, 0.26)
            T.cylinder(f"zapfen_{k}", 0.001, l, T.mat("Eis", "#cfe2fb"), loc=(-1.62 + 0.23 * k, -1.60, 2.60 - l / 2), line=0.003, segs=8, r2=0.024)
        # Klingel, Hauslaterne, überquellender Briefkasten, Pizzakartons, Kranz
        T.box("klingel", (0.12, 0.03, 0.18), T.mat("Griff", "#d9dde3"), loc=(0.84, -0.02, 1.16), line=0.005, bevel=0.01)
        T.cylinder("klingel_k", 0.030, 0.03, T.mat("Klingel", "#e0342e"), loc=(0.84, -0.045, 1.16), axis="Y", line=0.004)
        T.box("leuchte_w", (0.05, 0.16, 0.05), T.mat("Eisen", "#2b2e3a"), loc=(0.86, -0.08, 2.02), line=0.004)
        T.cylinder("leuchte", 0.075, 0.20, T.mat("L_leuchte", "#ffe08a"), loc=(0.86, -0.17, 1.90), line=0.006)
        T.cylinder("leuchte_d", 0.10, 0.06, T.mat("Eisen", "#2b2e3a"), loc=(0.86, -0.17, 2.03), line=0.005, r2=0.03)
        T.box("brief", (0.36, 0.13, 0.30), T.mat("Briefkasten", "#3f6fb5"), loc=(-0.98, -0.08, 1.22), line=0.007, bevel=0.01)
        for k in range(7):
            T.box(f"brief_p{k}", (0.20, 0.012, 0.13), T.mat(f"Post_{k % 3}", ("#fbf8f0", "#ffe3a3", "#ffb0a8")[k % 3]), loc=(-1.08 + 0.033 * k, -0.08 - 0.012 * (k % 3), 1.41 + 0.02 * (k % 2)), line=0.003).rotation_euler[1] = math.radians(-24 + 8 * k)
        for k in range(5):
            T.box(f"pizza_{k}", (0.40, 0.40, 0.045), T.mat(f"Pizzakarton_{k % 2}", ("#f2e3c8", "#e2c79c")[k % 2]), loc=(1.04, -0.42, 0.023 + 0.047 * k), line=0.005).rotation_euler[2] = math.radians((-8, 5, -3, 9, -5)[k])

    @staticmethod
    def _flur():
        x0, x1, y1 = -1.55, 1.75, 5.2
        T.box("f_boden", (x1 - x0, y1 - 0.1, 0.05), T.mat("Dielen", "#a8683e"), loc=((x0 + x1) / 2, (y1 + 0.1) / 2, -0.026), line=0)
        for k in range(9):
            T.box(f"f_bf{k}", (0.010, y1 - 0.2, 0.003), T.mat("Dielen_f", "#84492a"), loc=(x0 + 0.2 + 0.37 * k, y1 / 2, 0.001), line=0)
        T.box("f_decke", (x1 - x0, y1, 0.1), T.mat("Decke_f", (1.40, 1.28, 1.08)), loc=((x0 + x1) / 2, y1 / 2 + 0.2, H + 0.05), line=0)
        a, b = T.mat("Tapete", "#f2b265"), T.mat("Tapete_s", "#f8c680")
        KU.wand("f_wand_n", "x", y1, x0, x1, H, mat=a)
        KU.wand("f_wand_w", "y", x0, 0.2, y1, H, mat=a)
        KU.wand("f_wand_o", "y", x1, 0.2, y1, H, mat=a)
        for k in range(9):                                   # Streifentapete hinten und an den Seiten
            T.box(f"tap_n{k}", (0.17, 0.01, H), b, loc=(x0 + 0.2 + 0.37 * k, y1 - 0.066, H / 2), line=0)
        for k in range(13):
            for s, x in ((-1, x0 + 0.066), (1, x1 - 0.066)):
                T.box(f"tap_{s}{k}", (0.01, 0.17, H), b, loc=(x, 0.42 + 0.37 * k, H / 2), line=0)
        hz = T.mat("Holz_weiss", "#fdf3e2")
        T.box("leiste_n", (x1 - x0, 0.03, 0.12), hz, loc=((x0 + x1) / 2, y1 - 0.08, 0.06), line=0.004)
        for s, x in ((-1, x0 + 0.08), (1, x1 - 0.08)):
            T.box(f"leiste_{s}", (0.03, y1 - 0.3, 0.12), hz, loc=(x, y1 / 2 + 0.1, 0.06), line=0.004)
        KU.deckenlampe("lampe", 0.1, 2.3, H, b=0.34, t=0.8)
        # hinten die Zimmertür, offen: blaues Bildschirmlicht
        T.box("zt_r", (1.0, 0.06, 2.10), hz, loc=(0.45, y1 - 0.075, 1.05), line=0.008)
        T.box("zt_i", (0.84, 0.04, 2.0), T.mat("L_schirm", "#6fb4ff"), loc=(0.45, y1 - 0.105, 1.0), line=0)
        T.box("zt_b", (0.42, 0.05, 0.50), T.mat("Auge_s", "#1b1d22"), loc=(0.52, y1 - 0.13, 1.12), line=0.006)
        T.box("zt_bs", (0.37, 0.02, 0.42), T.mat("L_spiel", "#7df2c0"), loc=(0.52, y1 - 0.165, 1.13), line=0)
        T.box("zt_t", (0.84, 0.10, 0.06), T.mat("Rahmen_h", "#8a5a34"), loc=(0.45, y1 - 0.14, 0.80), line=0.006)
        # Garderobe rechts (x1), Spiegel, Bilder, Schuhberg, Teppich, Wäsche, Heizkörper links
        T.box("gard", (0.06, 1.5, 0.14), T.mat("Rahmen_h", "#8a5a34"), loc=(x1 - 0.10, 2.3, 1.78), line=0.006)
        for k, (y, f) in enumerate(((1.75, "#7a4fd0"), (2.1, "#3f6fb5"), (2.5, "#36a06c"), (2.9, "#d8343f"))):
            T.ellipsoid(f"jacke_{k}", (0.24, 0.36, 0.92), T.mat(f"Jacke_{k}", f), loc=(x1 - 0.22, y, 1.28), line=0.008)
        rnd = random.Random(2)
        for k in range(9):
            o = T.ellipsoid(f"schuh_{k}", (0.28, 0.12, 0.12), T.mat(f"Schuh_{k % 4}", ("#3a2c28", "#e8e4dc", "#d8343f", "#3f6fb5")[k % 4]), loc=(x1 - 0.30 + rnd.uniform(-0.08, 0.08), 1.35 + 0.19 * k, 0.06 + 0.07 * (k % 2)), line=0.006)
            o.rotation_euler[2] = math.radians(rnd.uniform(-40, 40))
        T.box("teppich", (1.15, 2.5, 0.014), T.mat("Teppich", "#3f7f8a"), loc=(0.05, 2.0, 0.006), line=0.004)
        for s in (-1, 1):
            T.box(f"teppich_r{s}", (0.07, 2.5, 0.016), T.mat("Teppich_r", "#f7e2b0"), loc=(0.05 + s * 0.48, 2.0, 0.007), line=0)
        for k in range(8):
            T.box(f"heiz_{k}", (0.09, 0.08, 0.62), hz, loc=(x0 + 0.13, 1.6 + 0.11 * k, 0.46), line=0.005, bevel=0.02)
        T.ellipsoid("socke", (0.14, 0.28, 0.07), T.mat("Socke", "#e8606a"), loc=(x0 + 0.14, 1.9, 0.80), line=0.005)
        for k, (y, z, bb, hh, f) in enumerate(((3.1, 1.6, 0.5, 0.62, "#8fc0e8"), (3.75, 1.72, 0.40, 0.40, "#f6a5b8"), (2.55, 1.78, 0.34, 0.46, "#a8dca0"))):
            T.box(f"bi_r{k}", (0.03, bb, hh), T.mat("Rahmen_h", "#8a5a34"), loc=(x0 + 0.085, y, z), line=0.006)
            T.box(f"bi_{k}", (0.03, bb - 0.09, hh - 0.09), T.mat(f"Bild_f{k}", f), loc=(x0 + 0.093, y, z), line=0)
            T.ellipsoid(f"bi_k{k}", (0.02, bb * 0.42, hh * 0.44), T.mat(f"Bild_m{k}", ("#ffd34d", "#fbf8f0", "#d2607c")[k]), loc=(x0 + 0.11, y, z - 0.02), line=0.004)

    @staticmethod
    def beweglich():
        t = T.empty("haustuer", (-TB / 2, 0.14, 0))          # Türblatt ohne Glas: die Kreide braucht dunkles Holz
        m, d = T.mat("Haustuer", "#1f5f63"), T.mat("Haustuer_d", "#174a4e")
        T.box("haustuer_b", (TB, 0.06, TH - 0.03), m, loc=(TB / 2, 0, (TH - 0.03) / 2), parent=t, line=0.008)
        for z, hh in ((0.42, 0.52), (1.02, 0.46)):
            for x in (0.30, 0.76):
                T.box(f"haustuer_f{z}{x}", (0.34, 0.074, hh), d, loc=(x, 0, z), parent=t, line=0.005, bevel=0.01)
        go = T.mat("Gold", "#f0b93a")
        for s in (-1, 1):
            T.ellipsoid(f"haustuer_k{s}", (0.075, 0.075, 0.075), go, loc=(TB - 0.10, s * 0.065, 1.02), parent=t, line=0.005)
        out = [t]
        for k, (datei, b, x) in enumerate((("segen_0", 0.300, -0.335), ("segen_1", 0.460, 0.020), ("segen_2", 0.300, 0.365))):
            e = T.empty(f"segen_{k}", (x, 0.100, 1.66))
            KU.bild(f"segen_{k}_b", datei, (b, b * 300 / (700 if k == 1 else 420)), (0, 0, 0), parent=e)
            out.append(e)
        out.append(kasse())
        out.append(bpy.data.objects["kasse_deckel"])
        out.append(stern())
        out.append(bpy.data.objects["stern_rad"])
        for k in range(3):
            out.append(krone(f"krone_{k}", None, 0.0, 0.152, steine=(("#e23b4a", "#3f8fe0", "#36a06c"), ("#e07ab5", "#36a06c", "#e23b4a"), ("#3f8fe0", "#e23b4a", "#9b6bd1"))[k], zacken=(7, 6, 8)[k], hoch=0.15))
        for k, art in enumerate(("teddy", "mandarine", "lolli", "taler", "mandarine", "taler")):
            out.append(gabe(f"gabe_{k}", art))
        for k in range(5):
            e = T.empty(f"schein_{k}")
            KU.bild(f"schein_{k}_v", "schein20", (0.19, 0.095), (0, -0.002, 0), parent=e)
            KU.bild(f"schein_{k}_h", "schein20", (0.19, 0.095), (0, 0.002, 0), rot=(90, 0, 180), parent=e)
            out.append(e)
        for nm, datei, r in (("handy_gross", "kontostand", 180), ("handy_sucht", "wlan_sucht", 0), ("handy_da", "wlan_da", 0)):      # r: wohin der Schirm zeigt (180 = +Y)
            e = T.empty(nm)
            T.box(f"{nm}_k", (0.196, 0.018, 0.400), T.mat("HandySchwarz", "#151518"), parent=e, line=0.005, bevel=0.010)
            KU.bild(f"{nm}_b", datei, (0.184, 0.378), (0, 0.0100 if r else -0.0100, 0), rot=(90, 0, r), parent=e)
            out.append(e)
        k = T.empty("kreide")
        T.cylinder("kreide_k", 0.012, 0.09, T.mat("Kreide", "#ffffff"), loc=(0, 0, 0.045), parent=k, line=0.003, segs=12)
        out.append(k)
        for k in range(N_NOTE):
            out.append(note(f"note_{k}", ("#ffd34d", "#ff8ad0", "#7df2c0", "#8fd0ff", "#ffb02e", "#ffffff")[k], doppelt=k % 2 == 1))
        rnd = random.Random(2)
        for k in range(N_TRAENE):
            e = T.empty(f"traene_{k}")
            T.ellipsoid(f"traene_{k}_b", (0.030, 0.030, 0.044), T.mat("Traene", "#8fd8ff"), parent=e, line=0.003, segs=10, rings=8)
            out.append(e)
        for k in range(N_FLOCKE):
            e = T.empty(f"flocke_{k}")
            g = rnd.uniform(0.026, 0.055)
            T.ellipsoid(f"flocke_{k}_b", (g, g, g), T.mat("Flocke", "#ffffff"), parent=e, line=0.002, segs=8, rings=6)
            out.append(e)
        return out
