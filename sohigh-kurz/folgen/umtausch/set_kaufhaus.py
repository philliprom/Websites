"""Bühnenbild „Kaufhaus“ (Oma umgetauscht): Umtausch-Schalter am ersten Samstag nach den Feiertagen. Erfundener Laden ohne Namen.

Raum x −4,8…4,8, y −6…3,6, Höhe 3,4. Hinten (+Y) die Theke unter dem Schild UMTAUSCH, dahinter Regale voller Rückgaben; links
(Front +X) drei mannshohe Puppenkartons „ZURÜCKGEGEBEN“: EX, OMA, ONKEL; rechts Wandregale mit gefalteten Pullovern; in der Mitte
Kleiderständer, Tisch mit Pullovern, Schaufensterpuppen, hängende Banner; vorn (−Y) Schaufenster mit Winterhimmel und Ausgang.
rot 0 = Blick −Y, 90 = +X, 180 = +Y.
"""
import math
import random

import bpy

import pfad
import props as P
import toon as T
from figur import _uv_vorn, _uv_zyl, _wiederholen

X0, X1, Y0, Y1, H = -4.8, 4.8, -6.0, 3.6, 3.4
THEKE = (0.0, 1.55)                    # Mitte; x −2,3…2,3, y 1,15…1,95
THEKE_L, THEKE_T, THEKE_Z = 4.6, 0.8, 0.94
OMA_SITZ = (-0.02, 1.42)               # hier sitzt Oma auf der Theke (Blick −Y)
OMA_SITZ_Z = THEKE_Z - 0.395           # Wurzel der sitzenden Figur
VERK = (0.72, 2.32)                    # Verkäuferin hinter der Theke
VERK_NAH = (0.56, 2.10)                # … direkt neben Oma (scannt sie)
DU = (-0.86, 0.95)                     # dein Platz vor der Theke
KARTON_X = X0 + 0.42                   # Mitte der Puppenkartons (Front +X)
KARTON_Y = {"ex": -2.05, "oma": -1.0, "onkel": 0.05}
KARTON = (0.92, 0.62, 1.84)            # Breite, Tiefe, Innenhöhe
SOCKEL = 0.24
N_MUENZEN = 18
SCHLANGE = [(1.72, 0.55), (1.95, -0.35), (1.75, -1.2), (2.0, -2.1)]


def bild(name, datei, size, loc, rot=(90, 0, 0), parent=None):
    return T.plane(name, size, T.mat(f"Bild_{datei}", "#ffffff", tex=pfad.asset(datei + ".png")), loc=loc, rot=rot, parent=parent)


def _rahmenbild(name, datei, size, loc, rahmen="#2b2f3a"):
    """Schild an einer Wand mit Blick −Y."""
    T.box(f"{name}_r", (size[0] + 0.07, 0.05, size[1] + 0.07), T.mat(f"Rahmen_{rahmen}", rahmen), loc=(loc[0], loc[1] + 0.03, loc[2]), line=0.005)
    bild(name, datei, size, loc)


def _raum():
    a, b = T.mat("K_fliese_a", "#efe6d6"), T.mat("K_fliese_b", "#dccfb9")
    n = 0
    for i in range(-8, 8):
        for j in range(-10, 6):
            T.box(f"k_fliese_{n}", (0.6, 0.6, 0.06), a if (i + j) % 2 == 0 else b, loc=(i * 0.6 + 0.3, j * 0.6 + 0.3, -0.03), line=0)
            n += 1
    T.box("k_laeufer", (1.5, 6.6, 0.012), T.mat("K_laeufer", "#17868c"), loc=(-0.3, -2.3, 0.006), line=0.003)
    wand, wand2 = T.mat("K_wand", "#f7eddc"), T.mat("K_wand_seite", "#ffe2b8")
    T.box("k_wand_n", (X1 - X0, 0.08, H), wand, loc=(0, Y1 + 0.04, H / 2), line=0)
    T.box("k_wand_w", (0.08, Y1 - Y0, H), wand2, loc=(X0 - 0.04, (Y0 + Y1) / 2, H / 2), line=0)
    T.box("k_wand_o", (0.08, Y1 - Y0, H), wand2, loc=(X1 + 0.04, (Y0 + Y1) / 2, H / 2), line=0)
    T.box("k_decke", (X1 - X0, Y1 - Y0, 0.08), T.mat("K_decke", "#fbf8f0"), loc=(0, (Y0 + Y1) / 2, H + 0.04), line=0)
    for i in range(3):
        for j in range(4):
            T.box(f"k_lampe_{i}_{j}", (1.5, 0.42, 0.05), T.mat("K_lampe", "#fffef2"), loc=(-3.0 + 3.0 * i, -4.9 + 2.3 * j, H - 0.02), line=0.004)
    for nm, sz, lc in (("n", (X1 - X0, 0.06, 0.16), (0, Y1 - 0.03, 2.36)), ("w", (0.06, Y1 - Y0, 0.16), (X0 + 0.03, (Y0 + Y1) / 2, 2.36)),
                       ("o", (0.06, Y1 - Y0, 0.16), (X1 - 0.03, (Y0 + Y1) / 2, 2.36))):
        T.box(f"k_band_{nm}", sz, T.mat("K_band", "#17868c"), loc=lc, line=0.003)
    # Vorderwand: großes Schaufenster, Glastür mit AUSGANG
    for nm, x0, x1, z0, z1 in (("l", X0, -3.9, 0, H), ("m", -2.3, -1.9, 0, H), ("bruest", -1.9, 4.2, 0, 0.5), ("sturz", X0, X1, 2.5, H), ("r", 4.2, X1, 0, H)):
        T.box(f"k_vorn_{nm}", (x1 - x0, 0.08, z1 - z0), wand, loc=((x0 + x1) / 2, Y0 - 0.04, (z0 + z1) / 2), line=0)
    rm = T.mat("K_rahmen", "#3a3f4a")
    for k, x in enumerate((-3.9, -3.1, -2.3, -1.9, 0.13, 2.16, 4.2)):
        T.box(f"k_sprosse_{k}", (0.07, 0.12, 2.5), rm, loc=(x, Y0 + 0.01, 1.25), line=0.004)
    for k, z in enumerate((0.5, 2.5)):
        T.box(f"k_riegel_{k}", (6.1, 0.12, 0.07), rm, loc=(1.15, Y0 + 0.01, z), line=0.004)
    _rahmenbild("k_ausgang", "ausgang", (1.1, 0.41), (-3.1, Y0 + 0.05, 2.86))
    bpy.data.objects["k_ausgang"].rotation_euler[2] = math.pi
    bpy.data.objects["k_ausgang"].location.y = Y0 + 0.09
    # draußen: Himmel, Schnee, Häuserzeile
    T.box("k_himmel", (60, 0.1, 26), T.mat("K_himmel", "#bfe0f5"), loc=(0, -26, 9), line=0)
    T.box("k_schnee", (60, 20, 0.1), T.mat("K_schnee", "#f4f8fd"), loc=(0, Y0 - 10.2, -0.2), line=0)
    for k, (x, b_, h_, f) in enumerate(((-9, 5, 6, "#e6a07a"), (-3.6, 5, 7.5, "#f0c987"), (1.9, 5, 6.4, "#a9c7a0"), (7.4, 5, 7.2, "#c9a5c0"))):
        T.box(f"k_haus_{k}", (b_, 3, h_), T.mat(f"K_haus_{k}", f), loc=(x, -18, h_ / 2), line=0.02)
        T.box(f"k_hausdach_{k}", (b_ + 0.5, 3.4, 0.5), T.mat("K_schnee", "#f4f8fd"), loc=(x, -18, h_ + 0.2), line=0.02)
        for i in range(3):
            for j in range(3):
                T.box(f"k_hausfenster_{k}_{i}_{j}", (0.8, 0.05, 1.0), T.mat("K_hausfenster", "#5d7fa0"), loc=(x - 1.5 + 1.5 * i, -16.47, 1.4 + 1.9 * j), line=0.01)


def _garderobe(name, x, y, rot, farben, n=11, laenge=1.5):
    """Kleiderständer: Rohrgestell auf Rollen, n Kleidungsstücke auf Bügeln."""
    rnd = random.Random(name)
    piv = T.empty(name, (x, y, 0), rot=(0, 0, rot))
    ch = T.mat("K_chrom", "#b9c0ca")
    for s in (-1, 1):
        P._stab(f"{name}_pf{s}", (s * laenge / 2, 0, 0.06), (s * laenge / 2, 0, 1.52), 0.018, ch, piv, 0.003)
        T.box(f"{name}_fuss{s}", (0.05, 0.56, 0.045), ch, loc=(s * laenge / 2, 0, 0.05), parent=piv, line=0.003)
    P._stab(f"{name}_stange", (-laenge / 2, 0, 1.52), (laenge / 2, 0, 1.52), 0.018, ch, piv, 0.003)
    for k in range(n):
        f = farben[k % len(farben)]
        xx = -laenge / 2 + 0.1 + (laenge - 0.2) * k / (n - 1)
        h = rnd.uniform(0.66, 0.86)
        m = T.mat(f"K_stoff_{f}", f)
        q = T.empty(f"{name}_b{k}", (xx, 0, 1.47), piv, rot=(0, rnd.uniform(-3, 3), rnd.uniform(-7, 7)))
        T.box(f"{name}_kleid{k}", (0.07, 0.44, h), m, loc=(0, 0, -0.06 - h / 2), parent=q, line=0.005, bevel=0.03)
        for s in (-1, 1):
            a = T.box(f"{name}_aermel{k}{s}", (0.06, 0.11, 0.5), m, loc=(0, s * 0.245, -0.33), parent=q, line=0.005, bevel=0.025)
            a.rotation_euler[0] = math.radians(s * 9)
        P._stab(f"{name}_haken{k}", (0, 0, -0.05), (0, 0, 0.05), 0.006, ch, q, 0)
    return piv


def _stapel(name, x, y, z, n, farbe, rot=0.0, b=0.36, t=0.3):
    for k in range(n):
        o = T.box(f"{name}_{k}", (b, t, 0.062), T.mat(f"K_stoff_{farbe}", farbe), loc=(x, y, z + 0.032 + 0.064 * k), line=0.004, bevel=0.022)
        o.rotation_euler[2] = math.radians(rot + 3 * math.sin(k * 2.1 + x))


def _puppe(name, x, y, rot, farbe, gemustert=False):
    """Schaufensterpuppe ohne Gesicht im Pullover."""
    piv = T.empty(name, (x, y, 0), rot=(0, 0, rot))
    w, ch = T.mat("K_puppe", "#f0e3d4"), T.mat("K_chrom", "#b9c0ca")
    T.cylinder(f"{name}_teller", 0.2, 0.025, ch, loc=(0, 0, 0.0125), parent=piv, line=0.003)
    for s in (-1, 1):
        T.capsule(f"{name}_bein{s}", 0.07, 0.72, T.mat("K_jeans", "#3d5a8c"), loc=(s * 0.09, 0, 0.84), parent=piv, line=0.006)
        T.capsule(f"{name}_arm{s}", 0.06, 0.46, T.mat(f"K_stoff_{farbe}", farbe), loc=(s * 0.235, 0, 1.33), parent=piv, line=0.006)
        T.ellipsoid(f"{name}_hand{s}", (0.07, 0.08, 0.11), w, loc=(s * 0.235, 0, 0.8), parent=piv, line=0.004)
    o = T.ellipsoid(f"{name}_rumpf", (0.45, 0.27, 0.68), T.mat(f"K_stoff_{farbe}", farbe), loc=(0, 0, 1.12), parent=piv, line=0.006)
    if gemustert:
        o.data.materials.clear()
        o.data.materials.append(_wiederholen(T.mat("K_pulli_gelb", "#ffffff", tex=pfad.asset("pulli_gelb.png"))))
        _uv_zyl(o, ru=3.0, sv=0.34)
    T.cylinder(f"{name}_hals", 0.055, 0.12, w, loc=(0, 0, 1.47), parent=piv, line=0.004)
    T.ellipsoid(f"{name}_kopf", (0.22, 0.23, 0.29), w, loc=(0, 0, 1.64), parent=piv, line=0.006)


def _banner(name, x, y, datei, z=2.62):
    for s, r in ((-1, 0), (1, 180)):
        bild(f"{name}_{s}", datei, (0.52, 1.18), (x, y + s * 0.012, z), rot=(90, 0, r))
    T.box(f"{name}_kante", (0.56, 0.018, 0.03), T.mat("K_rahmen", "#3a3f4a"), loc=(x, y, z + 0.6), line=0.003)
    for s in (-1, 1):
        P._stab(f"{name}_seil{s}", (x + s * 0.22, y, z + 0.6), (x + s * 0.22, y, H), 0.005, T.mat("K_rahmen", "#3a3f4a"))


def _paket(name, x, y, z, b, t, h, papier, band, rot=0.0):
    piv = T.empty(name, (x, y, z), rot=(0, 0, rot))
    T.box(f"{name}_k", (b, t, h), T.mat(f"K_papier_{papier}", papier), loc=(0, 0, h / 2), parent=piv, line=0.005, bevel=0.008)
    bm = T.mat(f"K_schleife_{band}", band)
    T.box(f"{name}_b1", (b * 0.17, t + 0.008, h + 0.006), bm, loc=(0, 0, h / 2), parent=piv, line=0)
    T.box(f"{name}_b2", (b + 0.008, t * 0.17, h + 0.006), bm, loc=(0, 0, h / 2), parent=piv, line=0)
    for s in (-1, 1):
        T.ellipsoid(f"{name}_s{s}", (0.11, 0.05, 0.07), bm, loc=(s * 0.05, 0, h + 0.03), parent=piv, line=0.004, rot=("Y", s * -24))


def _rueckgaben(name, x0, x1, y, z, rnd):
    """Ein Regalbrett voller Rückgaben: Toaster, Vase, Teddy, Pakete, Topf, Handtuchstapel."""
    x, k = x0 + 0.12, 0
    while x < x1 - 0.2:
        art = rnd.choice(("paket", "paket", "toaster", "vase", "teddy", "topf", "pulli", "buch"))
        nm = f"{name}_{k}"
        if art == "paket":
            b, h = rnd.uniform(0.24, 0.36), rnd.uniform(0.16, 0.3)
            _paket(nm, x + b / 2, y, z, b, 0.24, h, rnd.choice(("#d8232e", "#2f8f4e", "#3557b8", "#f0a81c", "#8a4fb0")),
                   rnd.choice(("#ffd21f", "#fbfaf4", "#ff9fc4")), rnd.uniform(-9, 9))
        elif art == "toaster":
            b = 0.34
            T.box(f"{nm}_k", (0.3, 0.19, 0.2), T.mat("K_toaster", "#d6dbe2"), loc=(x + b / 2, y, z + 0.11), line=0.005, bevel=0.04)
            for s in (-1, 1):
                T.box(f"{nm}_schlitz{s}", (0.22, 0.025, 0.012), T.mat("K_dunkel", "#23252c"), loc=(x + b / 2, y + s * 0.035, z + 0.212), line=0)
            T.box(f"{nm}_hebel", (0.03, 0.04, 0.025), T.mat("K_dunkel", "#23252c"), loc=(x + b / 2 + 0.16, y, z + 0.14), line=0.003)
        elif art == "vase":
            b = 0.22
            f = rnd.choice(("#3fb7c8", "#e0457f", "#f0c64a"))
            T.ellipsoid(f"{nm}_k", (0.19, 0.19, 0.23), T.mat(f"K_vase_{f}", f), loc=(x + b / 2, y, z + 0.11), line=0.005)
            T.cylinder(f"{nm}_h", 0.045, 0.12, T.mat(f"K_vase_{f}", f), loc=(x + b / 2, y, z + 0.26), line=0.004, r2=0.07)
        elif art == "teddy":
            b = 0.27
            P.teddy(nm, loc=(x + b / 2, y, z), s=0.95)
        elif art == "topf":
            b = 0.32
            T.cylinder(f"{nm}_k", 0.13, 0.15, T.mat("K_topf", "#e0523a"), loc=(x + b / 2, y, z + 0.078), line=0.005)
            T.cylinder(f"{nm}_d", 0.135, 0.02, T.mat("K_topfdeckel", "#f4efe6"), loc=(x + b / 2, y, z + 0.163), line=0.004)
            T.ellipsoid(f"{nm}_g", (0.05, 0.05, 0.04), T.mat("K_dunkel", "#23252c"), loc=(x + b / 2, y, z + 0.19), line=0.003)
        elif art == "pulli":
            b = 0.38
            _stapel(nm, x + b / 2, y, z, rnd.choice((2, 3, 4)), rnd.choice(("#8a4fb0", "#2f8f4e", "#f0a81c", "#d8232e")))
        else:
            b = 0.2
            for j in range(3):
                T.box(f"{nm}_{j}", (0.05, 0.19, 0.24), T.mat(f"K_buch_{j}", ("#3557b8", "#d8232e", "#f0c64a")[j]), loc=(x + 0.04 + 0.056 * j, y, z + 0.12), line=0.004)
        x += b + 0.05
        k += 1


def _schalter():
    """Theke, Kasse, Schild, Regale dahinter, Plakate."""
    rnd = random.Random(11)
    tx, ty = THEKE
    T.box("k_theke", (THEKE_L, THEKE_T - 0.08, THEKE_Z - 0.05), T.mat("K_theke", "#22315a"), loc=(tx, ty, (THEKE_Z - 0.05) / 2), line=0.008)
    T.box("k_theke_platte", (THEKE_L + 0.1, THEKE_T + 0.06, 0.06), T.mat("K_platte", "#f4d9a6"), loc=(tx, ty, THEKE_Z - 0.03), line=0.006, bevel=0.012)
    for k in range(6):
        T.box(f"k_theke_leiste_{k}", (0.03, 0.012, 0.72), T.mat("K_theke_hell", "#ffd21f"), loc=(tx - 1.9 + 0.76 * k, ty - THEKE_T / 2 + 0.034, 0.44), line=0)
    kx = 1.55
    T.box("k_kasse", (0.5, 0.42, 0.13), T.mat("K_kasse", "#2b2f3a"), loc=(kx, ty + 0.06, THEKE_Z + 0.065), line=0.005, bevel=0.015)
    T.cylinder("k_kasse_fuss", 0.03, 0.2, T.mat("K_kasse", "#2b2f3a"), loc=(kx, ty + 0.1, THEKE_Z + 0.2), line=0.003)
    o = T.box("k_kasse_schirm", (0.44, 0.04, 0.3), T.mat("K_kasse", "#2b2f3a"), loc=(kx, ty + 0.1, THEKE_Z + 0.42), line=0.005, bevel=0.012)
    o.rotation_euler[0] = math.radians(-8)
    bild("k_nummer", "nummer", (0.38, 0.185), (kx, ty + 0.072, THEKE_Z + 0.425), rot=(82, 0, 0))
    _paket("k_theke_paket", -1.72, ty + 0.1, THEKE_Z, 0.42, 0.34, 0.28, "#2f8f4e", "#ffd21f", 12)
    _stapel("k_theke_stapel", -1.18, ty + 0.16, THEKE_Z, 4, "#8a4fb0", 6)
    T.cylinder("k_klingel_u", 0.06, 0.015, T.mat("K_dunkel", "#23252c"), loc=(1.02, ty - 0.22, THEKE_Z + 0.008), line=0.003)
    T.ellipsoid("k_klingel", (0.1, 0.1, 0.085), T.mat("K_gold", "#f2c230"), loc=(1.02, ty - 0.22, THEKE_Z + 0.028), line=0.004)
    # Regal hinter der Theke
    holz = T.mat("K_regal", "#a8693c")
    T.box("k_regal_rueck", (6.6, 0.04, 2.1), T.mat("K_regal_rueck", "#c98d5a"), loc=(0, Y1 - 0.03, 1.1), line=0.004)
    for k, z in enumerate((0.45, 0.98, 1.5, 2.02)):
        T.box(f"k_regal_brett_{k}", (6.6, 0.36, 0.045), holz, loc=(0, Y1 - 0.2, z), line=0.005)
        if k < 3:
            _rueckgaben(f"k_rueck_{k}", -3.2, 3.2, Y1 - 0.2, z + 0.024, rnd)
    for k, x in enumerate((-3.3, -1.1, 1.1, 3.3)):
        T.box(f"k_regal_wange_{k}", (0.05, 0.37, 2.1), holz, loc=(x, Y1 - 0.2, 1.08), line=0.005)
    T.box("k_schild_kante", (3.06, 0.09, 0.79), T.mat("K_gold", "#f2c230"), loc=(0, Y1 - 0.3, 2.72), line=0.008)
    bild("k_schild", "schild_umtausch", (2.96, 0.707), (0, Y1 - 0.352, 2.72))
    _rahmenbild("k_regeln", "plakat_regeln", (0.56, 0.78), (1.36, Y1 - 0.42, 1.72), "#17868c")
    _rahmenbild("k_zettel_ex", "zettel_ex", (0.56, 0.4), (-1.5, Y1 - 0.42, 1.78), "#e6d989")


def _karton(name, k):
    """Mannshoher Puppenkarton mit Folienfenster: Kopfzeile, Spruch unten, Rabattaufkleber. Front nach +X."""
    b, t, h = KARTON
    farbe = {"oma": "#e0457f", "ex": "#3557b8", "onkel": "#2f8f4e"}[k]
    piv = T.empty(name, (KARTON_X, KARTON_Y[k], SOCKEL), rot=(0, 0, 90))
    m = T.mat(f"K_karton_{k}", farbe)
    hp, fp = 0.36, 0.2
    bild(f"{name}_wand", f"karton_{k}_wand", (b - 0.04, h), (0, t / 2 - 0.02, fp + h / 2), parent=piv)
    T.box(f"{name}_rueck", (b, 0.03, h + hp + fp), m, loc=(0, t / 2, (h + hp + fp) / 2), parent=piv, line=0.007)
    for s in (-1, 1):
        T.box(f"{name}_seite{s}", (0.035, t, h + fp + hp), m, loc=(s * b / 2, 0, (h + fp + hp) / 2), parent=piv, line=0.007)
        T.box(f"{name}_rahmen{s}", (0.07, 0.03, h), m, loc=(s * (b / 2 - 0.03), -t / 2, fp + h / 2), parent=piv, line=0.005)
    T.box(f"{name}_boden", (b, t, fp), m, loc=(0, 0, fp / 2), parent=piv, line=0.007)
    T.box(f"{name}_deckel", (b, t, hp), m, loc=(0, 0, fp + h + hp / 2), parent=piv, line=0.007)
    bild(f"{name}_kopf", f"karton_{k}_kopf", (b - 0.03, hp - 0.02), (0, -t / 2 - 0.012, fp + h + hp / 2), parent=piv)
    bild(f"{name}_fuss", f"karton_{k}_fuss", (b - 0.03, fp - 0.015), (0, -t / 2 - 0.012, fp / 2), parent=piv)
    # Rabattaufkleber: runde Scheibe oben rechts auf dem Karton
    sx, sz = b / 2 - 0.09, fp + h - 0.04
    o = T.cylinder(f"{name}_aufkleber_r", 0.215, 0.02, T.mat("K_weiss", "#fbfaf4"), loc=(sx, -t / 2 - 0.05, sz), parent=piv, line=0.006, axis="Y", segs=40)
    o = T.cylinder(f"{name}_aufkleber", 0.2, 0.02, T.mat(f"Bild_sticker_{k}", "#ffffff", tex=pfad.asset(f"sticker_{k}.png")),
                   loc=(sx, -t / 2 - 0.058, sz), parent=piv, line=0, axis="Y", segs=40)
    _uv_vorn(o, 0.4, 0.4)
    return piv


def _kartonwand():
    ys = [KARTON_Y[k] for k in ("ex", "oma", "onkel")]
    m = sum(ys) / 3
    T.box("k_sockel", (0.95, 3.5, SOCKEL), T.mat("K_sockel", "#f4d9a6"), loc=(X0 + 0.47, m, SOCKEL / 2), line=0.007)
    for k in KARTON_Y:
        _karton(f"karton_{k}", k)
    T.box("k_schild2_kante", (0.08, 3.2, 0.62), T.mat("K_gold", "#f2c230"), loc=(X0 + 0.34, m, 2.98), line=0.008)
    bild("k_schild2", "schild_zurueck", (3.1, 0.54), (X0 + 0.385, m, 2.98), rot=(90, 0, 90))
    # kleine Rückgaben links und rechts neben den Kartons
    for j, y in enumerate((-3.35, 1.35)):
        T.box(f"k_kartonregal_{j}", (0.5, 0.9, 1.9), T.mat("K_regal_rueck", "#c98d5a"), loc=(X0 + 0.26, y, 0.95), line=0.006)
        for i, z in enumerate((0.3, 0.86, 1.42)):
            T.box(f"k_kartonregal_{j}_{i}", (0.56, 0.96, 0.05), T.mat("K_regal", "#a8693c"), loc=(X0 + 0.28, y, z), line=0.004)
            for q in range(2):
                f = ("#d8232e", "#3557b8", "#f0a81c", "#8a4fb0", "#2f8f4e")[(i * 2 + q + j) % 5]
                _paket(f"k_kartonpaket_{j}_{i}_{q}", X0 + 0.44, y - 0.22 + 0.44 * q, z + 0.025, 0.24, 0.32, 0.26 + 0.1 * ((i + q) % 2), f,
                       ("#ffd21f", "#fbfaf4")[(i + q) % 2])


def _wandregal_rechts():
    farben = ["#d8232e", "#f0a81c", "#2f8f4e", "#3557b8", "#8a4fb0", "#e0457f", "#17a2a8", "#f4efe6"]
    T.box("k_rechts_rueck", (0.05, 7.2, 2.2), T.mat("K_regal_rueck", "#c98d5a"), loc=(X1 - 0.03, -1.9, 1.15), line=0.004)
    for i, z in enumerate((0.3, 0.84, 1.38, 1.92)):
        T.box(f"k_rechts_brett_{i}", (0.46, 7.2, 0.045), T.mat("K_regal", "#a8693c"), loc=(X1 - 0.25, -1.9, z), line=0.005)
        for j in range(15):
            _stapel(f"k_rechts_st_{i}_{j}", X1 - 0.27, -5.2 + 0.47 * j, z + 0.022, (4, 6, 5, 3)[(i + j) % 4], farben[(i * 3 + j) % 8], 90, 0.34, 0.32)


def _verkaufsflaeche():
    _garderobe("k_staender_1", -2.75, -3.6, 18, ["#3557b8", "#e0457f", "#f0c64a", "#17a2a8", "#8a4fb0"])
    _garderobe("k_staender_2", 3.1, -0.9, 84, ["#d8232e", "#2f8f4e", "#f4efe6", "#f0a81c", "#3557b8"], n=12, laenge=1.7)
    _garderobe("k_staender_3", 3.15, -3.5, 96, ["#17a2a8", "#e0457f", "#8a4fb0", "#f0c64a"])
    _garderobe("k_staender_4", 0.9, -4.9, 4, ["#f0a81c", "#3557b8", "#d8232e", "#2f8f4e", "#f4efe6"], n=12, laenge=1.8)
    _puppe("k_puppe_1", -3.5, 2.55, 40, "#f0a81c", True)
    _puppe("k_puppe_2", 3.55, 2.35, -40, "#8a4fb0")
    _puppe("k_puppe_3", -1.5, -5.2, 150, "#2f8f4e")
    # Tisch mit gefalteten Pullovern
    T.box("k_tisch", (1.3, 0.8, 0.06), T.mat("K_platte", "#f4d9a6"), loc=(-2.2, -5.0, 0.8), line=0.006)
    for sx in (-1, 1):
        for sy in (-1, 1):
            T.box(f"k_tischbein_{sx}{sy}", (0.06, 0.06, 0.8), T.mat("K_regal", "#a8693c"), loc=(-2.2 + sx * 0.58, -5.0 + sy * 0.33, 0.4), line=0.004)
    for k, f in enumerate(("#d8232e", "#17a2a8", "#f0c64a")):
        _stapel(f"k_tischstapel_{k}", -2.6 + 0.42 * k, -5.0, 0.83, 4 + k, f)
    for k, (x, y, d) in enumerate(((-1.75, 1.35, "banner_sale"), (2.55, 0.35, "banner_fest"), (-1.3, -3.75, "banner_fest"), (1.35, -2.9, "banner_sale"),
                                   (-3.3, -4.6, "banner_sale"), (3.1, -5.0, "banner_fest"))):
        _banner(f"k_banner_{k}", x, y, d)
    # Absperrpfosten der Warteschlange (rechts)
    ps = [(1.28, 0.75), (1.28, -0.35), (1.28, -1.45), (1.28, -2.55)]
    for k, (x, y) in enumerate(ps):
        T.cylinder(f"k_pfosten_{k}", 0.025, 0.95, T.mat("K_chrom", "#b9c0ca"), loc=(x, y, 0.48), line=0.004, segs=12)
        T.cylinder(f"k_pfostenfuss_{k}", 0.15, 0.03, T.mat("K_chrom", "#b9c0ca"), loc=(x, y, 0.015), line=0.004)
        T.ellipsoid(f"k_pfostenknauf_{k}", (0.07, 0.07, 0.07), T.mat("K_gold", "#f2c230"), loc=(x, y, 0.97), line=0.004)
    for k, (a, b) in enumerate(zip(ps, ps[1:])):
        T.box(f"k_gurt_{k}", (0.012, abs(b[1] - a[1]), 0.055), T.mat("K_gurt", "#d8232e"), loc=(1.28, (a[1] + b[1]) / 2, 0.86), line=0.003)


def bauen():
    _raum()
    _schalter()
    _kartonwand()
    _wandregal_rechts()
    _verkaufsflaeche()


# ---------------------------------------------------------------- bewegliche Teile
def wagen(name="wagen"):
    """Einkaufswagen: Drahtkorb, Griff (rot), vier Rollen. Ursprung am Boden unter der Mitte, Front nach −Y."""
    piv = T.empty(name)
    d, g = T.mat("K_draht", "#8f99a8"), T.mat("K_griff", "#d8232e")
    z0, z1, bo, bu, lo, lu = 0.5, 0.98, 0.34, 0.27, 0.56, 0.44

    def ring(z, b, l, r, nm):
        p = [(-b, -l, z), (b, -l, z), (b, l, z), (-b, l, z)]
        for k in range(4):
            P._stab(f"{name}_{nm}{k}", p[k], p[(k + 1) % 4], r, d, piv, 0.003)
    ring(z1, bo, lo, 0.016, "o")
    ring(z0, bu, lu, 0.013, "u")
    ring((z0 + z1) / 2, (bo + bu) / 2, (lo + lu) / 2, 0.008, "m")
    for k in range(8):
        u = -1 + 2 * k / 7
        for s in (-1, 1):
            P._stab(f"{name}_l{k}{s}", (s * bu, u * lu, z0), (s * bo, u * lo, z1), 0.007, d, piv, 0)
    for k in range(6):
        u = -1 + 2 * k / 5
        for s in (-1, 1):
            P._stab(f"{name}_q{k}{s}", (u * bu, s * lu, z0), (u * bo, s * lo, z1), 0.007, d, piv, 0)
        P._stab(f"{name}_b{k}", (u * bu, -lu, z0), (u * bu, lu, z0), 0.007, d, piv, 0)
    for s in (-1, 1):
        P._stab(f"{name}_bein{s}", (s * 0.24, lu, z0), (s * 0.25, lu - 0.02, 0.1), 0.016, d, piv, 0.003)
        P._stab(f"{name}_kufe{s}", (s * 0.25, lu - 0.02, 0.12), (s * 0.22, -lu, 0.12), 0.016, d, piv, 0.003)
        P._stab(f"{name}_arm{s}", (s * bo, lo, z1), (s * (bo - 0.02), lo + 0.16, z1 + 0.1), 0.014, d, piv, 0.003)
        for y in (lu - 0.02, -lu + 0.02):
            T.cylinder(f"{name}_rad{s}{y > 0}", 0.055, 0.035, T.mat("K_dunkel", "#23252c"), loc=(s * 0.24, y, 0.055), parent=piv, line=0.003, axis="X", segs=16)
    P._stab(f"{name}_griff", (-bo, lo + 0.17, z1 + 0.105), (bo, lo + 0.17, z1 + 0.105), 0.024, g, piv, 0.004)
    return piv


def scanner(name="scanner"):
    """Handscanner (Griff in der Hand, Lichtfenster nach −Y)."""
    piv = T.empty(name)
    m = T.mat("K_scanner", "#2b2f3a")
    T.box(f"{name}_griff", (0.045, 0.055, 0.15), m, loc=(0, 0, -0.03), parent=piv, line=0.004, bevel=0.014)
    o = T.box(f"{name}_kopf", (0.085, 0.17, 0.06), T.mat("K_scanner_gelb", "#f2c230"), loc=(0, -0.05, 0.07), parent=piv, line=0.004, bevel=0.016)
    T.box(f"{name}_fenster", (0.066, 0.012, 0.036), T.mat("K_scanlicht", "#ff2a2a"), loc=(0, -0.138, 0.07), parent=piv, line=0)
    return piv


def beweglich():
    strahl = T.empty("strahl")
    T.box("strahl_k", (1.0, 0.012, 0.014), T.mat("K_scanlicht", "#ff2a2a"), parent=strahl, line=0)
    muenzen = [P.muenze(f"muenze_{k}", s=4.4, gold=k % 3 != 1) for k in range(N_MUENZEN)]      # Münzregen („Zwölf Euro Gewinn“)
    return [wagen(), scanner(), strahl] + muenzen


# ---------------------------------------------------------------- Omas Pullover
def _textur(o, datei, art, **kw):
    o.data.materials.clear()
    o.data.materials.append(_wiederholen(T.mat(f"Strick_{datei}", "#ffffff", tex=pfad.asset(datei + ".png"))))
    _uv_vorn(o, kw["sx"], kw["sz"]) if art == "vorn" else _uv_zyl(o, **kw)


def anziehen(nm, key, R):
    """Nach dem Bau der Figur: Oma bekommt den viel zu großen Rentierpullover (Ärmel bis über die Hände)."""
    if not nm.startswith("Oma"):
        return
    rot, torso, line = T.mat("Oma_strick", "#cf202e"), R["torso"], 0.0065
    sitzt = nm.endswith("_s")
    h, hh = 0.96, 0.84 if not sitzt else 0.72
    zc = 0.27 * h - (0.09 if not sitzt else 0.03)
    o = T.ellipsoid(f"{nm}_pulli", (0.53, 0.37, hh), rot, loc=(0, -0.012, zc), parent=torso, line=line, segs=40, rings=24)
    _textur(o, "pulli_vorn", "vorn", sx=0.53, sz=hh)
    hoch = 0.0
    if sitzt:                # Motiv etwas höher, damit der Saum im Schoß das Rentier nicht verdeckt
        hoch = 0.055
        for lp in o.data.uv_layers.active.data:
            lp.uv[1] = max(0.0, lp.uv[1] - hoch / hh)
    o = T.ellipsoid(f"{nm}_pullischulter", (0.52, 0.30, 0.25), rot, loc=(0, 0, 0.455 * h), parent=torso, line=line)
    T.torus(f"{nm}_rollkragen", 0.088, 0.036, rot, loc=(0, 0.0, 0.585 * h), parent=torso, line=line, axis="Z", segs=24, rsegs=10)
    if sitzt:        # im Sitzen liegt der lange Saum über dem Schoß
        T.ellipsoid(f"{nm}_schoss", (0.57, 0.50, 0.17), rot, loc=(0, -0.045, 0.0), parent=torso, line=line, segs=36, rings=14)
        bund = T.cylinder(f"{nm}_bund", 0.287, 0.06, T.mat("Oma_bund", "#9f1522"), loc=(0, -0.045, -0.035), parent=torso, line=line, segs=36)
        bund.scale = (1.0, 0.90, 1.0)
    else:
        bund = T.cylinder(f"{nm}_bund", 0.235, 0.09, T.mat("Oma_bund", "#9f1522"), loc=(0, -0.005, zc - hh * 0.43), parent=torso, line=line, segs=32)
        bund.scale = (1.0, 0.72, 1.0)
    # rote Bommelnase
    T.ellipsoid(f"{nm}_bommel", (0.07, 0.06, 0.07), T.mat("Oma_bommel", "#ff2436"), loc=(0, -0.012 - 0.185, zc - hh * 0.105 + hoch), parent=torso, line=0.004, segs=18, rings=10)
    for s, sx in (("l", 1), ("r", -1)):
        sh, el, hd = R[f"schulter_{s}"], R[f"ellbogen_{s}"], R[f"hand_{s}"]
        o = T.capsule(f"{nm}_ae_o_{s}", 0.085, 0.25 * h, rot, parent=sh, line=line, r2=0.082)
        _textur(o, "pulli_aermel", "zyl", ru=1.0, sv=0.56, z0=-0.1)
        o = T.capsule(f"{nm}_ae_u_{s}", 0.081, 0.21 * h, rot, parent=el, line=line, r2=0.084)
        _textur(o, "pulli_aermel", "zyl", ru=1.0, sv=0.56, z0=-0.28)
        T.cylinder(f"{nm}_ae_ende_{s}", 0.088, 0.15, rot, loc=(0, 0, -0.055), parent=hd, line=line, segs=20, r2=0.084)
        T.cylinder(f"{nm}_ae_saum_{s}", 0.092, 0.05, T.mat("Oma_bund", "#9f1522"), loc=(0, 0, -0.13), parent=hd, line=line, segs=20)
