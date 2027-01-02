"""Bühnenbilder „Mit dem Staubsauger Gassi“: verschneiter Parkweg vor bunten Häusern und der Flur zu Hause.

Park: Der Weg läuft entlang X (Mitte y = 0, 2,6 m breit). Häuser bei +Y (Fassaden y = 8,5, Blick −Y), Wiese bei −Y.
Flur: Zimmer x −2,0…2,2, y 0…3,4, Wand mit der Ladestation bei y = 3,4 (Blick +Y).
"""
import math
import random

import kulissen as KU
import props as P
import toon as T
from set_strasse import laterne, tanne

BAUM = (3.2, 1.05)                    # den rammt er
N_LEINE, N_PLEINE, N_BLATT, N_BOELLER, N_SCHNEE, N_STAUB = 8, 6, 30, 14, 18, 7
DOCK = (0.35, 3.05)                   # Ladestation im Flur
H = 2.6


def kahlbaum(name, x, y, h=4.2, seed=1, parent=None):
    """Kahler Winterbaum mit Schnee auf den Ästen."""
    e = T.empty(name, (x, y, 0), parent)
    ho, sn = T.mat("Rinde", "#6b4a38"), T.mat("Schneeboden", "#eaf1fb")
    T.cylinder(f"{name}_stamm", 0.17, h * 0.70, ho, loc=(0, 0, h * 0.35), parent=e, line=0.012, r2=0.085)
    rnd = random.Random(seed)
    for k in range(9):
        a, z0 = 40 * k + rnd.uniform(-14, 14), h * (0.38 + 0.035 * k)
        l = h * rnd.uniform(0.22, 0.34)
        p0 = (0.06 * math.cos(math.radians(a)), 0.06 * math.sin(math.radians(a)), z0)
        p1 = (l * math.cos(math.radians(a)), l * math.sin(math.radians(a)), z0 + l * rnd.uniform(0.65, 1.05))
        P._stab(f"{name}_ast{k}", p0, p1, 0.05, ho, e, 0.006)
        m = tuple(p0[i] + 0.62 * (p1[i] - p0[i]) for i in range(3))
        for j in (-1, 1):
            b = a + j * rnd.uniform(28, 50)
            q = (m[0] + 0.45 * l * math.cos(math.radians(b)), m[1] + 0.45 * l * math.sin(math.radians(b)), m[2] + 0.34 * l)
            P._stab(f"{name}_zw{k}{j}", m, q, 0.026, ho, e, 0.004)
        o = T.ellipsoid(f"{name}_sn{k}", (0.46, 0.20, 0.13), sn, loc=(m[0], m[1], m[2] + 0.07), parent=e, line=0.006, segs=16, rings=8)
        o.rotation_euler = (0, math.radians(-38), math.radians(a))
    T.ellipsoid(f"{name}_fuss", (0.9, 0.8, 0.22), sn, loc=(0, 0, 0.02), parent=e, line=0.006)
    return e


def zaun(name, x0, x1, y, farbe="#fbf8f0"):
    m, sn = T.mat(f"Zaun_{farbe}", farbe), T.mat("Schneeboden", "#eaf1fb")
    for z in (0.32, 0.72):
        T.box(f"{name}_q{z}", (x1 - x0, 0.04, 0.08), m, loc=((x0 + x1) / 2, y, z), line=0.004)
    k, x = 0, x0 + 0.1
    while x < x1:
        T.box(f"{name}_l{k}", (0.11, 0.05, 0.95), m, loc=(x, y - 0.04, 0.48), line=0.005, bevel=0.01)
        T.box(f"{name}_s{k}", (0.13, 0.08, 0.05), sn, loc=(x, y - 0.04, 0.97), line=0.003, bevel=0.015)
        x, k = x + 0.26, k + 1


def schild(name, datei, x, y, b, h, z, rot=0, stange=True):
    if stange:
        T.cylinder(f"{name}_m", 0.03, z, T.mat("Mast", "#6d7682"), loc=(x, y + 0.02, z / 2), line=0.004)
    e = T.empty(f"{name}_e", (x, y, z), rot=(0, 0, rot))
    T.box(f"{name}_r", (b + 0.05, 0.03, h + 0.05), T.mat("Mast_h", "#9aa4b0"), loc=(0, 0.012, 0), parent=e, line=0.006)
    KU.bild(f"{name}_b", datei, (b, h), (0, -0.01, 0), parent=e)


class Park:
    OHNE_SCHATTEN = ("himmel", "fern_")

    @staticmethod
    def bauen():
        KU.schneeland("park", -40, 40, -34, 30, z=-0.02, huegel=60, seed=4, frei=[(x, 0, 2.6) for x in range(-38, 40, 3)])
        we, ka = T.mat("Weg", "#cfd6e2"), T.mat("Kante", "#b9c2d2")
        T.box("weg", (80, 2.6, 0.03), we, loc=(0, 0, 0.0), line=0)
        for s in (-1, 1):
            T.box(f"weg_k{s}", (80, 0.14, 0.10), T.mat("Schneeboden", "#eaf1fb"), loc=(0, s * 1.36, 0.03), line=0.005, bevel=0.03)
        rnd = random.Random(8)
        for k in range(90):                               # festgetretene Spuren
            x, y = rnd.uniform(-20, 20), rnd.uniform(-1.1, 1.1)
            T.ellipsoid(f"spur_{k}", (0.20, 0.09, 0.008), ka, loc=(x, y, 0.016), line=0, segs=10, rings=4)
        KU.himmel_rund("himmel", "himmel_tag", mitte=(0, 0), start=15)
        farben = ("#f2a65a", "#8fc0e8", "#f5d36a", "#e88a7a", "#9fd0a0", "#d9a6d8", "#f2c49a")
        for k in range(9):
            KU.haus(f"haus_{k}", -24 + 6.0 * k, 9.2 + 0.5 * (k % 2), 4.9, (5.2, 6.4, 5.6)[k % 3], farben[k % 7], seed=k + 2, front=-1, licht=0.25)
            T.box(f"haus_t{k}", (0.95, 0.10, 2.0), T.mat(f"Tuer_{k % 3}", ("#3f6fb5", "#b8443c", "#3f8a5a")[k % 3]), loc=(-24 + 6.0 * k + 0.05, 9.14 + 0.5 * (k % 2), 1.0), line=0.01)
        zaun("zaun", -26, 26, 4.6)
        for k, (x, y, hh) in enumerate(((-9.5, 2.5, 4.6), (-4.2, 2.3, 4.0), (8.0, 2.4, 4.5), (13.5, 2.3, 4.2), (-14.5, 2.5, 4.4), (-7.0, -3.6, 4.4), (6.2, -4.2, 4.8), (0.5, -7.5, 4.6))):
            kahlbaum(f"baum_{k}", x, y, hh, seed=k + 3)
        for k, (x, y, hh) in enumerate(((-12, 5.7, 3.2), (-1.5, 6.2, 3.6), (10.5, 6.0, 3.4), (-11, -8, 4.2), (-3.5, -11, 4.6), (9.5, -9.5, 4.4), (15, -6, 4.0), (4, -15, 5))):
            tanne(f"tanne_{k}", x, y, hh)
        for k in range(8):                                # Häuser auf der anderen Seite des Parks
            KU.haus(f"fern_{k}", -28 + 8 * k, -27, 6.4, (6, 7.5, 6.8)[k % 3], farben[(k + 3) % 7], seed=k + 20, front=1, licht=0.25, line=0.03)
        KU.sitzbank("bank", -2.2, 2.15, rot=0)
        KU.sitzbank("bank2", 5.4, -2.2, rot=180, farbe="#4f7a9a")
        for k, x in enumerate((-7.4, 1.1, 10.2)):
            laterne(f"laterne_{k}", x, 1.75, 1)
        schild("leine", "leine_schild", 2.05, 1.95, 0.50, 0.64, 1.85)
        # Tütenspender mit Mülleimer
        schild("tueten", "tueten_schild", -0.55, 1.90, 0.40, 0.51, 1.55)
        T.box("tueten_k", (0.34, 0.16, 0.30), T.mat("Spender", "#d63632"), loc=(-0.55, 1.90, 1.08), line=0.006, bevel=0.02)
        T.cylinder("eimer", 0.20, 0.62, T.mat("Eimer", "#3f7a5a"), loc=(-1.05, 1.95, 0.36), line=0.008, r2=0.23)
        T.ellipsoid("eimer_s", (0.46, 0.46, 0.16), T.mat("Schneeboden", "#eaf1fb"), loc=(-1.05, 1.95, 0.69), line=0.006)
        # Reste von Silvester: ein alter Christbaum am Zaun, rote Fetzen, Batterie, Raketenstäbe
        e = T.empty("altbaum", (4.6, 3.6, 0.45), rot=(0, 82, 20))
        for k in range(4):
            T.cylinder(f"altbaum_{k}", 0.72 - 0.15 * k, 0.62, T.mat("Tanne_alt", "#5d7a3e"), loc=(0, 0, 0.3 + 0.38 * k), parent=e, line=0.008, r2=0.06, segs=14)
        T.cylinder("altbaum_s", 0.06, 0.4, T.mat("Rinde", "#6b4a38"), loc=(0, 0, -0.1), parent=e, line=0.005)
        for k in range(70):
            x, y = rnd.gauss(-4.6, 1.0), rnd.gauss(0.5, 0.5)
            o = T.box(f"fetzen_{k}", (rnd.uniform(0.03, 0.08), rnd.uniform(0.02, 0.05), 0.006), T.mat(f"Fetzen_{k % 3}", ("#d8343f", "#e8606a", "#f2b84a")[k % 3]), loc=(x, y, 0.022), line=0)
            o.rotation_euler[2] = rnd.uniform(0, 3)
        T.box("batterie", (0.42, 0.34, 0.26), T.mat("Batterie", "#3a4fa8"), loc=(-4.2, 1.15, 0.14), line=0.007, bevel=0.01)
        for k in range(12):
            T.cylinder(f"batterie_{k}", 0.042, 0.04, T.mat("Rohr", "#26283a"), loc=(-4.2 + 0.10 * (k % 4 - 1.5), 1.15 + 0.10 * (k // 4 - 1), 0.28), line=0.002, segs=12)
        for k in range(5):
            P._stab(f"stab_{k}", (-5.2 + 0.5 * k, 0.9 - 0.3 * (k % 3), 0.03), (-5.0 + 0.5 * k, 1.45 - 0.3 * (k % 3), 0.04), 0.007, T.mat("Holzstab", "#d9b27a"), None, 0.002)

    @staticmethod
    def beweglich():
        out = [sauger("sauger"), pudel("pudel"), P.dackel("dackel"), haeufchen("haeufchen"), tuetchen("tuetchen"), handschuh("handschuh")]
        out.append(kahlbaum("rammbaum", BAUM[0], BAUM[1], 4.4, seed=21))
        for nm, n, f in (("leine", N_LEINE, "#e23b4a"), ("pleine", N_PLEINE, "#3f6fe0")):
            for k in range(n):                            # Leinenstück: Ursprung am Anfang, Länge 1 nach −Y
                e = T.empty(f"{nm}_{k}")
                T.cylinder(f"{nm}_{k}_z", 0.011, 1.0, T.mat(f"Leine_{nm}", f), loc=(0, -0.5, 0), parent=e, line=0.0035, axis="Y", segs=10)
                out.append(e)
        rnd = random.Random(3)
        for k in range(N_BLATT):
            e = T.empty(f"blatt_{k}")
            o = T.ellipsoid(f"blatt_{k}_b", (rnd.uniform(0.13, 0.20), rnd.uniform(0.08, 0.12), 0.014), T.mat(f"Laub_{k % 4}", ("#b5622c", "#d98a2e", "#8a4a22", "#c7a03a")[k % 4]), parent=e, line=0.003, segs=12, rings=6)
            o.rotation_euler[0] = rnd.uniform(-0.3, 0.3)
            out.append(e)
        for k in range(N_BOELLER):
            e = T.empty(f"boeller_{k}")
            T.cylinder(f"boeller_{k}_b", 0.030, 0.125, T.mat(f"Boeller_{k % 3}", ("#d8343f", "#3f8fe0", "#f2b84a")[k % 3]), parent=e, line=0.003, axis="X", segs=12)
            T.cylinder(f"boeller_{k}_r", 0.0305, 0.020, T.mat("Gold", "#f0b93a"), loc=(0.03, 0, 0), parent=e, line=0, axis="X", segs=12)
            out.append(e)
        for k in range(N_SCHNEE):
            e = T.empty(f"schnee_{k}")
            g = rnd.uniform(0.07, 0.20)
            T.ellipsoid(f"schnee_{k}_b", (g, g * 0.9, g * 0.8), T.mat("Schneeboden", "#eaf1fb"), parent=e, line=0.006, segs=12, rings=8)
            out.append(e)
        for k in range(N_STAUB):
            e = T.empty(f"staub_{k}")
            g = rnd.uniform(0.10, 0.18)
            T.ellipsoid(f"staub_{k}_b", (g, g, g * 0.8), T.mat(f"Staub_{k % 2}", ("#9a9ca4", "#b4b6bd")[k % 2]), parent=e, line=0.004, segs=12, rings=8)
            out.append(e)
        out.append(haube("haube_kopf"))
        return out


def haube(name):
    """Schneehaube auf deinem Kopf."""
    e = T.empty(name)
    T.ellipsoid(f"{name}_a", (0.34, 0.33, 0.24), T.mat("Schneeboden", "#eaf1fb"), loc=(0, 0, 0.02), parent=e, line=0.008)
    T.ellipsoid(f"{name}_b", (0.22, 0.20, 0.16), T.mat("Schneeboden", "#eaf1fb"), loc=(0.03, 0.02, 0.13), parent=e, line=0.007)
    return e


def sauger(name):
    """Saugroboter mit Hundehalsband: Ursprung am Boden in der Mitte, fährt nach −Y. Augen = zwei Leuchten vorn."""
    e = T.empty(name)
    we, du = T.mat("Sauger", "#f3f5f8"), T.mat("Sauger_d", "#2c313c")
    T.cylinder(f"{name}_k", 0.215, 0.095, we, loc=(0, 0, 0.068), parent=e, line=0.008, segs=40, r2=0.205)
    T.cylinder(f"{name}_u", 0.19, 0.03, du, loc=(0, 0, 0.018), parent=e, line=0.004, segs=32)
    T.cylinder(f"{name}_o", 0.165, 0.012, du, loc=(0, 0, 0.120), parent=e, line=0.004, segs=36)
    T.torus(f"{name}_ring", 0.060, 0.009, T.mat("L_ring", "#5df2a0"), loc=(0, 0, 0.128), parent=e, line=0, axis="Z", segs=28, rsegs=8)
    T.cylinder(f"{name}_turm", 0.045, 0.035, we, loc=(0, 0.10, 0.140), parent=e, line=0.005, segs=20)
    hb = T.torus(f"{name}_halsband", 0.213, 0.021, T.mat("Halsband_rot", "#d8343f"), loc=(0, 0, 0.066), parent=e, line=0.005, axis="Z", segs=44, rsegs=10)
    hb.scale = (1, 1, 1)
    T.ellipsoid(f"{name}_marke", (0.07, 0.02, 0.07), T.mat("Gold", "#f0b93a"), loc=(0, -0.238, 0.045), parent=e, line=0.005, segs=18, rings=10)
    for s in (-1, 1):
        T.ellipsoid(f"{name}_auge{s}", (0.050, 0.02, 0.040), T.mat("L_auge", "#7df7ff"), loc=(s * 0.060, -0.196, 0.098), parent=e, line=0.005, segs=16, rings=10)
    b = T.empty(f"{name}_buerste", (-0.155, -0.150, 0.012), e)
    for k in range(3):
        a = math.radians(120 * k)
        P._stab(f"{name}_bo{k}", (0, 0, 0), (0.095 * math.cos(a), 0.095 * math.sin(a), 0), 0.006, T.mat("Borste", "#5a6270"), b, 0.002)
    return e


def pudel(name):
    """Weißer Pudel (Blick nach −Y), Drehpunkte name_kopf, name_schwanz. Höhe etwa 0,62 m."""
    e = T.empty(name)
    we, ro, sw = T.mat("Pudel", "#fdf6f0"), T.mat("Pudel_haut", "#f2c9c0"), T.mat("Dackel_nase", "#1a1412")
    T.ellipsoid(f"{name}_rumpf", (0.22, 0.40, 0.24), we, loc=(0, 0.02, 0.36), parent=e, line=0.007)
    T.ellipsoid(f"{name}_brust", (0.27, 0.26, 0.28), we, loc=(0, -0.12, 0.38), parent=e, line=0.007)
    for k, (x, y) in enumerate(((0.07, -0.14), (-0.07, -0.14), (0.07, 0.16), (-0.07, 0.16))):
        T.capsule(f"{name}_b{k}", 0.026, 0.20, ro, loc=(x, y, 0.27), parent=e, line=0.005, r2=0.024)
        T.ellipsoid(f"{name}_p{k}", (0.11, 0.11, 0.11), we, loc=(x, y, 0.09), parent=e, line=0.006, segs=16, rings=10)
        T.ellipsoid(f"{name}_f{k}", (0.06, 0.08, 0.04), ro, loc=(x, y - 0.02, 0.02), parent=e, line=0.004, segs=12, rings=8)
    ko = T.empty(f"{name}_kopf", (0, -0.20, 0.52), e)
    T.ellipsoid(f"{name}_hals", (0.11, 0.13, 0.20), ro, loc=(0, 0.02, -0.03), parent=ko, line=0.005)
    T.ellipsoid(f"{name}_schaedel", (0.15, 0.16, 0.14), ro, loc=(0, -0.02, 0.08), parent=ko, line=0.006)
    T.ellipsoid(f"{name}_schnauze", (0.07, 0.17, 0.065), ro, loc=(0, -0.13, 0.055), parent=ko, line=0.005)
    T.ellipsoid(f"{name}_nase", (0.036, 0.03, 0.03), sw, loc=(0, -0.215, 0.068), parent=ko, line=0)
    for k, (x, y, z, g) in enumerate(((0, 0.0, 0.19, 0.20), (0.06, 0.03, 0.17, 0.14), (-0.06, 0.03, 0.17, 0.14))):
        T.ellipsoid(f"{name}_pu{k}", (g, g, g * 0.9), we, loc=(x, y, z), parent=ko, line=0.006, segs=18, rings=12)
    for s in (-1, 1):
        T.ellipsoid(f"{name}_ohr{s}", (0.09, 0.11, 0.17), we, loc=(s * 0.105, 0.01, 0.05), parent=ko, line=0.006, segs=16, rings=10)
        T.ellipsoid(f"{name}_au{s}", (0.040, 0.02, 0.044), T.mat("Augenweiss", "#fbfbf8"), loc=(s * 0.038, -0.088, 0.105), parent=ko, line=0.002, segs=12, rings=8)
        T.ellipsoid(f"{name}_pp{s}", (0.022, 0.012, 0.027), sw, loc=(s * 0.038, -0.098, 0.104), parent=ko, line=0, segs=10, rings=6)
    T.torus(f"{name}_hb", 0.066, 0.016, T.mat("Halsband_blau", "#3f6fe0"), loc=(0, 0.02, -0.05), parent=ko, line=0.003, axis="Z", segs=20, rsegs=8)
    sc = T.empty(f"{name}_schwanz", (0, 0.20, 0.45), e)
    T.capsule(f"{name}_s0", 0.016, 0.10, ro, loc=(0, 0.02, 0.12), parent=sc, line=0.004)
    T.ellipsoid(f"{name}_s1", (0.11, 0.11, 0.11), we, loc=(0, 0.03, 0.17), parent=sc, line=0.006, segs=16, rings=10)
    return e


def haeufchen(name):
    """Häufchen aus Staub: grau, flauschig, mit Wollmaus und Büroklammer."""
    e = T.empty(name)
    a, b = T.mat("Staub_0", "#9a9ca4"), T.mat("Staub_1", "#b4b6bd")
    for k, (x, y, z, g) in enumerate(((0, 0, 0.035, 0.24), (0.06, 0.03, 0.05, 0.15), (-0.07, 0.01, 0.045, 0.15), (0.0, -0.05, 0.05, 0.14), (0.01, 0.0, 0.10, 0.15), (0.0, 0.0, 0.155, 0.085))):
        T.ellipsoid(f"{name}_{k}", (g, g * 0.95, g * 0.58), a if k % 2 == 0 else b, loc=(x, y, z), parent=e, line=0.006, segs=18, rings=12)
    rnd = random.Random(4)
    for k in range(9):
        w = rnd.uniform(0, 6.28)
        P._stab(f"{name}_f{k}", (0.08 * math.cos(w), 0.08 * math.sin(w), 0.07), (0.13 * math.cos(w + 0.4), 0.13 * math.sin(w + 0.4), 0.09 + 0.04 * rnd.random()), 0.003, T.mat("Faser", "#6f7178"), e, 0)
    T.ellipsoid(f"{name}_kn", (0.035, 0.035, 0.012), T.mat("Knopf", "#3f8fe0"), loc=(0.07, -0.075, 0.075), parent=e, line=0.003, segs=14, rings=8)
    return e


def tuetchen(name):
    """Schwarze Hundetüte mit Knoten (Ursprung am Knoten, hängt nach −Z)."""
    e = T.empty(name)
    m = T.mat("Tuete", "#2b2e3a")
    T.ellipsoid(f"{name}_b", (0.15, 0.13, 0.17), m, loc=(0, 0, -0.12), parent=e, line=0.006, segs=18, rings=12)
    T.cylinder(f"{name}_h", 0.018, 0.05, m, loc=(0, 0, -0.03), parent=e, line=0.004)
    for s in (-1, 1):
        o = T.ellipsoid(f"{name}_o{s}", (0.035, 0.02, 0.09), m, loc=(s * 0.03, 0, 0.03), parent=e, line=0.004, segs=12, rings=8)
        o.rotation_euler[1] = math.radians(s * 30)
    return e


def handschuh(name):
    """Halber roter Strickhandschuh: schaut vorn aus dem Sauger (Finger nach −Y)."""
    e = T.empty(name)
    r, w = T.mat("Strick_rot", "#e8483f"), T.mat("Strick_weiss", "#fff4e6")
    T.ellipsoid(f"{name}_h", (0.13, 0.13, 0.05), r, loc=(0, -0.02, 0.03), parent=e, line=0.006, segs=18, rings=10)
    for k in range(4):
        T.capsule(f"{name}_f{k}", 0.019, 0.07 + 0.015 * (k in (1, 2)), r, loc=(-0.048 + 0.032 * k, -0.07, 0.032), parent=e, line=0.005, axis="Y")
    T.capsule(f"{name}_d", 0.019, 0.05, r, loc=(0.080, -0.01, 0.032), parent=e, line=0.005, axis="Y")
    for k in range(3):
        T.ellipsoid(f"{name}_m{k}", (0.03, 0.03, 0.012), w, loc=(-0.035 + 0.035 * k, -0.02, 0.054), parent=e, line=0, segs=10, rings=6)
    return e


class Flur:
    OHNE_SCHATTEN = ("wand_", "decke", "lampe")

    @staticmethod
    def bauen():
        x0, x1, y1 = -2.0, 2.2, 3.4
        T.box("boden", (x1 - x0, y1 + 0.2, 0.06), T.mat("Dielen", "#c98a52"), loc=((x0 + x1) / 2, y1 / 2, -0.03), line=0)
        for k in range(11):
            T.box(f"boden_f{k}", (0.010, y1, 0.003), T.mat("Dielen_f", "#a86e3c"), loc=(x0 + 0.2 + 0.4 * k, y1 / 2, 0.001), line=0)
        T.box("decke", (x1 - x0, y1, 0.1), T.mat("Decke_f", (1.45, 1.38, 1.22)), loc=((x0 + x1) / 2, y1 / 2, H + 0.05), line=0)
        ti = T.mat("Wand_mint", "#7fcdb8")
        KU.wand("wand_n", "x", y1, x0, x1, H, mat=ti)
        KU.wand("wand_w", "y", x0, 0, y1, H, mat=T.mat("Wand_mint_d", "#6fbfaa"))
        KU.wand("wand_o", "y", x1, 0, y1, H, mat=T.mat("Wand_mint_d", "#6fbfaa"))
        hz = T.mat("Holz_weiss", "#fbf6ea")
        T.box("leiste_n", (x1 - x0, 0.03, 0.12), hz, loc=((x0 + x1) / 2, y1 - 0.075, 0.06), line=0.004)
        T.box("vertaefelung", (x1 - x0, 0.03, 0.05), hz, loc=((x0 + x1) / 2, y1 - 0.075, 1.02), line=0.004)
        for k in range(14):
            T.box(f"verta_{k}", (0.02, 0.02, 0.92), T.mat("Holz_weiss_d", "#e9e0cc"), loc=(x0 + 0.15 + 0.3 * k, y1 - 0.07, 0.55), line=0.002)
        T.box("verta_f", (x1 - x0, 0.015, 0.92), T.mat("Holz_creme", "#f7ecd2"), loc=((x0 + x1) / 2, y1 - 0.065, 0.55), line=0)
        for k, (d, x, z, b, h) in enumerate((("foto_hund", -0.55, 1.62, 0.42, 0.52), ("spruch", 1.25, 1.68, 0.62, 0.42))):
            KU.bild(f"b_{d}", d, (b, h), (x, y1 - 0.09, z))
            T.box(f"b_r{k}", (b + 0.07, 0.03, h + 0.07), T.mat("Rahmen_h", "#8a5a34"), loc=(x, y1 - 0.072, z), line=0.006)
        # Garderobe links, Schuhe, Körbchen rechts (leer), Matte
        T.box("gard", (0.06, 1.3, 0.14), T.mat("Rahmen_h", "#8a5a34"), loc=(x0 + 0.09, 2.2, 1.75), line=0.006)
        for k, (y, f) in enumerate(((1.75, "#3f6fb5"), (2.15, "#e0a03a"), (2.55, "#b8443c"))):
            T.ellipsoid(f"jacke_{k}", (0.22, 0.34, 0.86), T.mat(f"Jacke_{k}", f), loc=(x0 + 0.20, y, 1.28), line=0.008)
            T.cylinder(f"haken_{k}", 0.014, 0.12, T.mat("Gold", "#f0b93a"), loc=(x0 + 0.14, y, 1.74), axis="X", line=0.002)
        for k, (y, f) in enumerate(((1.6, "#3a2c28"), (1.95, "#8a4a2c"), (2.35, "#d8343f"))):
            for j in (0, 1):
                T.ellipsoid(f"schuh_{k}{j}", (0.28, 0.11, 0.12), T.mat(f"Schuh_{k}", f), loc=(x0 + 0.24, y + 0.13 * j, 0.06), line=0.006)
        KU.bild("matte", "matte", (0.80, 0.46), (-0.95, 0.75, 0.012), rot=(0, 0, 0))
        for k in range(14):
            a = 2 * math.pi * k / 14
            T.ellipsoid(f"korb_{k}", (0.20, 0.16, 0.16), T.mat("Korb", "#b98148"), loc=(1.62 + 0.34 * math.cos(a), 2.85 + 0.27 * math.sin(a), 0.09), line=0.005, segs=12, rings=8)
        T.ellipsoid("korb_k", (0.66, 0.50, 0.12), T.mat("Korbkissen", "#e8606a"), loc=(1.62, 2.85, 0.06), line=0.006)
        T.ellipsoid("knochen_m", (0.15, 0.04, 0.035), T.mat("Knochen", "#fbf4e2"), loc=(1.60, 2.66, 0.14), line=0.004)
        for s in (-1, 1):
            for j in (-1, 1):
                T.ellipsoid(f"knochen_{s}{j}", (0.05, 0.045, 0.045), T.mat("Knochen", "#fbf4e2"), loc=(1.60 + 0.07 * s, 2.66 + 0.02 * j, 0.14), line=0.004, segs=12, rings=8)
        # Ladestation: Rückteil mit Anzeige, Rampe, Kabel zur Steckdose
        dx, dy = DOCK
        du, we = T.mat("Dock_d", "#2c313c"), T.mat("Dock", "#f3f5f8")
        T.box("dock_r", (0.52, 0.12, 0.34), we, loc=(dx, dy + 0.20, 0.17), line=0.008, bevel=0.03)
        T.box("dock_p", (0.56, 0.50, 0.03), du, loc=(dx, dy - 0.08, 0.016), line=0.006, bevel=0.008)
        for s in (-1, 1):
            T.box(f"dock_ko{s}", (0.05, 0.12, 0.014), T.mat("Gold", "#f0b93a"), loc=(dx + s * 0.12, dy - 0.02, 0.036), line=0.002)
        KU.bild("dock_a", "anzeige", (0.26, 0.147), (dx, dy + 0.135, 0.22))
        T.box("dock_l", (0.40, 0.012, 0.018), T.mat("L_ring", "#5df2a0"), loc=(dx, dy + 0.136, 0.315), line=0)
        P._stab("dock_kabel", (dx + 0.26, dy + 0.24, 0.05), (dx + 0.62, y1 - 0.08, 0.28), 0.009, du, None, 0.002)
        T.box("steckdose", (0.10, 0.02, 0.10), hz, loc=(dx + 0.62, y1 - 0.085, 0.32), line=0.004, bevel=0.01)
        T.box("stecker", (0.05, 0.05, 0.05), du, loc=(dx + 0.62, y1 - 0.11, 0.32), line=0.003, bevel=0.01)
        KU.deckenlampe("lampe", 0.2, 1.7, H, b=0.3, t=0.9)
        # Kommode mit Schüssel und Pflanze
        T.box("kom", (0.9, 0.36, 0.86), T.mat("Kommode", "#f0b43c"), loc=(-1.2, y1 - 0.26, 0.43), line=0.008, bevel=0.01)
        for k in range(3):
            T.box(f"kom_s{k}", (0.82, 0.02, 0.24), T.mat("Kommode_h", "#f7c65c"), loc=(-1.2, y1 - 0.45, 0.16 + 0.27 * k), line=0.004)
            T.ellipsoid(f"kom_k{k}", (0.05, 0.03, 0.05), T.mat("Holz_weiss", "#fbf6ea"), loc=(-1.2, y1 - 0.47, 0.16 + 0.27 * k), line=0.003)
        T.cylinder("vase", 0.07, 0.22, T.mat("Vase", "#3f8fe0"), loc=(-1.4, y1 - 0.26, 0.97), line=0.005, r2=0.05)
        for k in range(6):
            a = math.radians(60 * k)
            P._stab(f"zweig_{k}", (-1.4, y1 - 0.26, 1.05), (-1.4 + 0.14 * math.cos(a), y1 - 0.26 + 0.08 * math.sin(a), 1.38), 0.006, T.mat("Rinde", "#6b4a38"), None, 0.002)
            T.ellipsoid(f"beere_{k}", (0.045, 0.045, 0.045), T.mat("Beere", "#e23b4a"), loc=(-1.4 + 0.14 * math.cos(a), y1 - 0.26 + 0.08 * math.sin(a), 1.39), line=0.003, segs=10, rings=6)

    @staticmethod
    def beweglich():
        out = [sauger("sauger"), P.dackel("dackel"), haube("haube_kopf"), handschuh("handschuh")]
        T.mat("Dackel_dunkel", "#3a1c0d")                    # dunkle Ohren, sonst sehen sie von vorn wie Pfoten aus
        return out
