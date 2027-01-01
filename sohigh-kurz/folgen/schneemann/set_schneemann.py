"""Bühnenbild „Stube und Garten“ (Einem Fremden das Leben gerettet): dein Wohnzimmer mit Terrassentür, Fenster und Heizung, davor der
verschneite Garten in der blauen Stunde. Der Schneemann ist zerlegbar (Kugeln, Kohlen, Möhre, Hut, Stöcke), damit er schmelzen kann.

Maße in Metern. Gartenwand bei y = 0 (Zimmer y 0…4,8 nach +Y, Garten nach −Y), Zimmer x −2,7…2,9, Höhe 2,6.
rot 0 = Blick −Y (zum Garten), 180 = Blick +Y (ins Zimmer).
"""
import math
import random

import bmesh
import bpy
from mathutils import Vector

import pfad
import props as P
import toon as T
from figur import _uv_vorn, _wiederholen
from set_strasse import tanne

X0, X1, Y1, H = -2.7, 2.9, 4.8, 2.6
TUER = (-1.85, -0.25)                 # Öffnung der zweiflügeligen Terrassentür (x), Höhe 2,2
TUER_H = 2.2
FENSTER = (0.35, 2.15, 0.98, 2.15)    # x0, x1, z0, z1
HEIZ = (0.55, 1.95)                   # Heizkörper unter dem Fenster (x)
TEPPICH = (1.05, 1.42)                # Mitte, 2,5 × 1,75
PLATZ = (1.15, 0.80)                  # hier „wärmt“ sich der Schneemann auf (Blick +Y)
LIEGT = (0.78, 1.45)                  # hier liegt er im Refrain (Herzmassage)
GARTEN = (-0.75, -4.0)                # hier stand er
TISCH = (0.55, 3.05)                  # Couchtisch
GZ = -0.14                            # Gartenboden (eine Stufe tiefer)
N_TRAENEN, N_DAMPF = 8, 9


def bild(name, datei, size, loc, rot=(90, 0, 0), parent=None):
    return T.plane(name, size, T.mat(f"Bild_{datei}", "#ffffff", tex=pfad.asset(datei + ".png")), loc=loc, rot=rot, parent=parent)


def _zimmer():
    wand, wand2 = T.mat("W_wand", "#f2cf9c"), T.mat("W_wand2", "#e9bd86")
    T.box("w_boden", (X1 - X0, Y1, 0.06), T.mat("W_boden", "#b0703f"), loc=((X0 + X1) / 2, Y1 / 2, -0.03), line=0)
    for k in range(14):
        T.box(f"w_diele_{k}", (0.012, Y1, 0.004), T.mat("W_fuge", "#8c5530"), loc=(X0 + 0.2 + 0.42 * k, Y1 / 2, 0.002), line=0)
    T.box("w_decke", (X1 - X0, Y1, 0.1), T.mat("W_decke", "#fbf1de"), loc=((X0 + X1) / 2, Y1 / 2, H + 0.05), line=0)
    # Gartenwand mit Tür und Fenster (innen warm, außen Putz)
    aussen = T.mat("W_putz", "#e8b06e")
    fx0, fx1, fz0, fz1 = FENSTER
    teile = ((X0, TUER[0], 0, H), (TUER[1], fx0, 0, H), (TUER[0], TUER[1], TUER_H, H), (fx0, fx1, 0, fz0), (fx0, fx1, fz1, H), (fx1, X1, 0, H))
    for k, (a, b, z0, z1) in enumerate(teile):
        T.box(f"w_garten_i_{k}", (b - a, 0.08, z1 - z0), wand, loc=((a + b) / 2, -0.04, (z0 + z1) / 2), line=0)
        T.box(f"w_garten_a_{k}", (b - a, 0.08, z1 - z0), aussen, loc=((a + b) / 2, -0.12, (z0 + z1) / 2), line=0)
    T.box("w_wand_n", (X1 - X0, 0.08, H), wand, loc=((X0 + X1) / 2, Y1 + 0.04, H / 2), line=0)
    T.box("w_wand_w", (0.08, Y1, H), wand2, loc=(X0 - 0.04, Y1 / 2, H / 2), line=0)
    T.box("w_wand_o", (0.08, Y1, H), wand2, loc=(X1 + 0.04, Y1 / 2, H / 2), line=0)
    leiste = T.mat("W_leiste", "#fbf6ea")
    for nm, sz, lc in (("n", (X1 - X0, 0.03, 0.1), (0.1, Y1 - 0.015, 0.05)), ("w", (0.03, Y1, 0.1), (X0 + 0.015, Y1 / 2, 0.05)),
                       ("o", (0.03, Y1, 0.1), (X1 - 0.015, Y1 / 2, 0.05))):
        T.box(f"w_leiste_{nm}", sz, leiste, loc=lc, line=0.003)
    # Fensterrahmen, Fensterbank mit Pflanzen, Vorhänge
    rm = T.mat("W_rahmen", "#fdfbf4")
    xm = (fx0 + fx1) / 2
    for nm, sz, lc in (("u", (fx1 - fx0 + 0.1, 0.1, 0.07), (xm, -0.06, fz0)), ("o", (fx1 - fx0 + 0.1, 0.1, 0.07), (xm, -0.06, fz1)),
                       ("l", (0.07, 0.1, fz1 - fz0), (fx0, -0.06, (fz0 + fz1) / 2)), ("r", (0.07, 0.1, fz1 - fz0), (fx1, -0.06, (fz0 + fz1) / 2)),
                       ("m", (0.06, 0.09, fz1 - fz0), (xm, -0.06, (fz0 + fz1) / 2)), ("bank", (fx1 - fx0 + 0.3, 0.26, 0.045), (xm, 0.1, fz0 - 0.05))):
        T.box(f"w_fenster_{nm}", sz, rm, loc=lc, line=0.005)
    for nm, sz, lc in (("l", (0.07, 0.18, TUER_H), (TUER[0] - 0.02, -0.08, TUER_H / 2)), ("r", (0.07, 0.18, TUER_H), (TUER[1] + 0.02, -0.08, TUER_H / 2)),
                       ("o", (TUER[1] - TUER[0] + 0.1, 0.18, 0.08), ((TUER[0] + TUER[1]) / 2, -0.08, TUER_H + 0.02))):
        T.box(f"w_tuerrahmen_{nm}", sz, rm, loc=lc, line=0.005)
    vm = T.mat("W_vorhang", "#17868c")
    T.cylinder("w_stange", 0.018, 2.5, T.mat("W_messing", "#d9a93a"), loc=(xm, 0.12, 2.34), line=0.003, axis="X")
    for s, x in ((-1, fx0 - 0.1), (1, fx1 + 0.14)):
        for j in range(4):
            T.capsule(f"w_vorhang_{s}_{j}", 0.05, 1.22, vm, loc=(x + 0.072 * (j - 1.5), 0.12, 2.28), line=0.005)
    # Heizkörper mit Thermostat auf 5
    hm = T.mat("W_heizung", "#fbfbf6")
    n = 12
    for k in range(n):
        x = HEIZ[0] + (HEIZ[1] - HEIZ[0]) * (k + 0.5) / n
        T.box(f"w_rippe_{k}", (0.088, 0.13, 0.68), hm, loc=(x, 0.13, 0.48), line=0.005, bevel=0.035)
    for z in (0.2, 0.76):
        T.cylinder(f"w_heizrohr_{z}", 0.024, HEIZ[1] - HEIZ[0] + 0.16, hm, loc=(xm + 0.0, 0.13, z), line=0.003, axis="X")
    T.cylinder("w_thermostat", 0.055, 0.1, T.mat("W_rahmen", "#fdfbf4"), loc=(HEIZ[0] - 0.12, 0.13, 0.76), line=0.004, axis="X")
    o = T.cylinder("w_thermostat_zahl", 0.05, 0.02, T.mat("Bild_thermostat", "#ffffff", tex=pfad.asset("thermostat.png")), loc=(HEIZ[0] - 0.12, 0.2, 0.76), line=0, axis="Y")
    _uv_vorn(o, 0.1, 0.1, spiegeln=True)
    # Teppich
    bild("w_teppich", "teppich", (2.5, 1.75), (TEPPICH[0], TEPPICH[1], 0.008), rot=(0, 0, 180))
    # Pflanzen auf der Fensterbank
    for k, x in enumerate((0.55, 1.98)):
        T.cylinder(f"w_topf_{k}", 0.07, 0.11, T.mat("W_topf", "#d9663a"), loc=(x, 0.1, fz0 + 0.03), line=0.004, r2=0.085)
        for j in range(6):
            a = j * 60 + 20 * k
            o = T.ellipsoid(f"w_blatt_{k}_{j}", (0.05, 0.03, 0.2), T.mat("W_blatt", "#3c9a55"), loc=(x + 0.05 * math.cos(math.radians(a)), 0.1 + 0.03 * math.sin(math.radians(a)), fz0 + 0.17),
                            line=0.003, rot=("Y", 26 * math.cos(math.radians(a))))
    # Mondbild zwischen Tür und Fenster, Schafe hinten
    for nm, datei, sz, lc, r in (("mond", "bild_mond", (0.34, 0.44), (0.05, 0.03, 1.66), 180), ("schaf", "bild_schafe", (1.0, 0.77), (0.45, Y1 - 0.03, 1.72), 0)):
        T.box(f"w_bild_{nm}_r", (sz[0] + 0.06, 0.03, sz[1] + 0.06), T.mat("W_bilderrahmen", "#5a3a24"), loc=(lc[0], lc[1] + (0.01 if r == 0 else -0.01), lc[2]), line=0.005)
        bild(f"w_bild_{nm}", datei, sz, (lc[0], lc[1] + (-0.012 if r == 0 else 0.012), lc[2]), rot=(90, 0, r))


def _moebel():
    # Sofa hinten (Blick −Y)
    sm, sd = T.mat("W_sofa", "#d9574a"), T.mat("W_sofa_d", "#b3423a")
    sx, sy = 0.55, 4.25
    T.box("w_sofa_sitz", (1.9, 0.8, 0.24), sm, loc=(sx, sy, 0.36), line=0.008, bevel=0.05)
    T.box("w_sofa_sockel", (2.1, 0.84, 0.2), sd, loc=(sx, sy, 0.13), line=0.008, bevel=0.03)
    T.box("w_sofa_lehne", (2.1, 0.26, 0.6), sm, loc=(sx, sy + 0.38, 0.62), line=0.008, bevel=0.08)
    for s in (-1, 1):
        T.box(f"w_sofa_arm_{s}", (0.24, 0.84, 0.5), sm, loc=(sx + s * 1.06, sy, 0.42), line=0.008, bevel=0.08)
    for k, (x, f) in enumerate(((-0.05, "#f0c64a"), (1.15, "#17868c"))):
        T.ellipsoid(f"w_kissen_{k}", (0.42, 0.18, 0.38), T.mat(f"W_kissen_{f}", f), loc=(x, sy + 0.18, 0.66), line=0.006)
    # Couchtisch mit Keksteller, Teekanne, Gamepad
    tx, ty = TISCH
    T.box("w_tisch", (1.15, 0.6, 0.06), T.mat("W_tisch", "#7a4a2c"), loc=(tx, ty, 0.42), line=0.006, bevel=0.012)
    for k, (dx, dy) in enumerate(((-0.5, -0.23), (0.5, -0.23), (-0.5, 0.23), (0.5, 0.23))):
        T.box(f"w_tischbein_{k}", (0.05, 0.05, 0.4), T.mat("W_tisch", "#7a4a2c"), loc=(tx + dx, ty + dy, 0.2), line=0.004)
    kt = P.plaetzchenteller("w_kekse", loc=(tx - 0.1, ty, 0.45))
    kt.scale = (1.7, 1.7, 1.7)
    P.kaffeekanne("w_kanne", loc=(tx + 0.34, ty + 0.05, 0.45), s=1.0)
    # Stehlampe, Bücherregal, Küchentür, Fernseher, Garderobe
    T.cylinder("w_lampenfuss", 0.02, 1.55, T.mat("W_messing", "#d9a93a"), loc=(2.35, 3.9, 0.78), line=0.003)
    T.cylinder("w_lampenschirm", 0.24, 0.32, T.mat("L_schirm", "#fff1cc"), loc=(2.35, 3.9, 1.66), line=0.006, r2=0.15)
    T.cylinder("w_lampenteller", 0.18, 0.03, T.mat("W_messing", "#d9a93a"), loc=(2.35, 3.9, 0.015), line=0.003)
    T.box("w_regal", (1.1, 0.32, 2.0), T.mat("W_regal", "#8f5a34"), loc=(-1.95, Y1 - 0.17, 1.0), line=0.006)
    farben = ["#c8463e", "#3f7ac8", "#e8c04a", "#4a9a5a", "#8a5ac8", "#e07a3a"]
    for r, z in enumerate((0.28, 0.76, 1.24, 1.72)):
        T.box(f"w_regalfach_{r}", (1.0, 0.03, 0.4), T.mat("W_regal_d", "#6a4024"), loc=(-1.95, Y1 - 0.34, z + 0.02), line=0)
        for k in range(10):
            f = farben[(r * 2 + k) % 6]
            hb = 0.33 - 0.04 * ((k + r) % 3)
            T.box(f"w_buch_{r}_{k}", (0.075, 0.2, hb), T.mat(f"W_buch_{f}", f), loc=(-2.38 + 0.094 * k, Y1 - 0.42, z - 0.17 + hb / 2), line=0.003)
    T.box("w_sideboard", (0.42, 1.7, 0.5), T.mat("W_sideboard", "#fbf6ea"), loc=(X1 - 0.24, 2.6, 0.25), line=0.006)
    T.box("w_tv", (0.06, 1.35, 0.8), T.mat("W_tv", "#17171c"), loc=(X1 - 0.16, 2.6, 0.98), line=0.006, bevel=0.01)
    T.box("w_tvbild", (0.02, 1.27, 0.72), T.mat("L_tv", "#7d5bd0"), loc=(X1 - 0.2, 2.6, 0.98), line=0)
    for k, (y, f) in enumerate(((1.7, "#3557b8"), (2.05, "#f0a81c"), (2.4, "#2f8f4e"))):
        T.ellipsoid(f"w_haken_{k}", (0.06, 0.05, 0.05), T.mat("W_messing", "#d9a93a"), loc=(X0 + 0.04, y, 1.75), line=0.003)
        T.box(f"w_jacke_{k}", (0.14, 0.34, 0.8), T.mat(f"W_jacke_{f}", f), loc=(X0 + 0.1, y, 1.32), line=0.006, bevel=0.05)
    # kleiner Weihnachtsbaum in der Ecke neben dem Fenster (Lichter, Kugeln)
    bx, by = 2.42, 0.72
    P.tanne_klein("w_baum", loc=(bx, by, 0.0), h=1.9, r=0.52)
    T.cylinder("w_baumtopf", 0.15, 0.2, T.mat("W_topf", "#d9663a"), loc=(bx, by, 0.1), line=0.005)
    rnd = random.Random(4)
    for k in range(26):
        u = 0.18 + 0.72 * k / 26
        r = 0.52 * (1 - u) * 0.98 + 0.03
        a = k * 2.4
        f = ("#e8483f", "#f0c64a", "#4f9fe0", "#fff3b0", "#fff3b0")[k % 5]
        T.ellipsoid(f"w_kugel_{k}", (0.07, 0.07, 0.07) if k % 5 < 3 else (0.035, 0.035, 0.05), T.mat(f"L_kugel_{f}", f),
                    loc=(bx + r * math.cos(a), by + r * math.sin(a), 0.22 + 1.7 * u), line=0.004, segs=12, rings=8)


def _garten():
    schnee = T.mat("G_schnee", "#dfe9fb")
    T.box("g_boden", (44, 30, 0.1), schnee, loc=(0, -15.17, GZ - 0.05), line=0)
    bild("g_himmel", "himmel", (56, 31.5), (2, -27, 9.5), rot=(90, 0, 180))
    T.box("g_terrasse", (3.0, 1.5, 0.05), T.mat("G_platten", "#aeb7cc"), loc=(-1.0, -0.95, GZ + 0.025), line=0.006)
    rnd = random.Random(6)
    for k in range(16):       # Schneehügel
        x, y = rnd.uniform(-8, 8), rnd.uniform(-9, -2.6)
        if abs(x - GARTEN[0]) < 1.6 and abs(y - GARTEN[1]) < 1.6:
            continue
        T.ellipsoid(f"g_huegel_{k}", (rnd.uniform(1.2, 2.6), rnd.uniform(0.9, 1.6), rnd.uniform(0.14, 0.32)), schnee, loc=(x, y, GZ), line=0.006)
    # Lattenzaun mit Schneehauben
    zm = T.mat("G_zaun", "#8a5a44")
    for k in range(34):
        x = -8.2 + 0.5 * k
        T.box(f"g_latte_{k}", (0.13, 0.04, 1.0), zm, loc=(x, -8.6, GZ + 0.5), line=0.007)
        T.ellipsoid(f"g_latte_s_{k}", (0.17, 0.1, 0.1), schnee, loc=(x, -8.6, GZ + 1.02), line=0.005, segs=10, rings=6)
    for z in (0.3, 0.75):
        T.box(f"g_zaunriegel_{z}", (17.2, 0.05, 0.08), zm, loc=(0, -8.64, GZ + z), line=0.005)
    for k, (x, y, h_) in enumerate(((-4.6, -6.6, 3.6), (3.6, -7.2, 4.2), (5.6, -5.0, 3.2), (-7.0, -5.2, 4.4))):
        tanne(f"g_tanne_{k}", x, y, h_)
    # Nachbarhäuser mit warmen Fenstern
    for k, (x, b_, h_, f) in enumerate(((-7.5, 6.5, 4.6, "#8a6a9a"), (0.8, 7.0, 5.0, "#a06a74"), (9.2, 6.5, 4.4, "#6f78a8"))):
        y = -15.5 - 0.6 * k
        T.box(f"g_haus_{k}", (b_, 4.0, h_), T.mat(f"G_haus_{k}", f), loc=(x, y - 2, GZ + h_ / 2), line=0.02)
        P._prisma(f"g_dach_{k}", [(-b_ / 2 - 0.4, 0), (b_ / 2 + 0.4, 0), (0, 2.1)], 4.6, schnee, loc=(x, y - 2, GZ + h_), line=0.02)
        for i in range(3):
            for j in range(2):
                hell = (i + j + k) % 3 != 0
                T.box(f"g_fenster_{k}_{i}_{j}", (1.0, 0.05, 1.1), T.mat("L_hausfenster" if hell else "G_fenster_dunkel", "#ffd67a" if hell else "#3c4474"),
                      loc=(x - 2.0 + 2.0 * i, y + 0.03, GZ + 1.3 + 2.0 * j), line=0.012)
    # Schlitten, Schneeschaufel
    P._prisma("g_schlitten", [(-0.5, 0.0), (0.55, 0.0), (0.66, 0.14), (-0.5, 0.06)], 0.05, T.mat("G_schlitten", "#c0392b"), loc=(2.0, -3.3, GZ + 0.04), line=0.006)
    for k in range(4):
        T.box(f"g_schlittenlatte_{k}", (1.0, 0.07, 0.03), T.mat("G_holz", "#d9a066"), loc=(2.0, -3.42 + 0.09 * k, GZ + 0.24), line=0.005)
    for s in (-1, 1):
        T.box(f"g_kufe_{s}", (1.15, 0.03, 0.06), T.mat("G_schlitten", "#c0392b"), loc=(2.0, -3.29 + s * 0.2, GZ + 0.04), line=0.005)
        for x in (1.65, 2.35):
            T.box(f"g_schlittenbein_{s}_{x}", (0.03, 0.03, 0.2), T.mat("G_schlitten", "#c0392b"), loc=(x, -3.29 + s * 0.2, GZ + 0.14), line=0.003)
    # Hausfassade von außen: Dachkante mit Schnee, Lichterkette
    T.box("g_traufe", (X1 - X0 + 1.2, 0.5, 0.14), T.mat("W_rahmen", "#fdfbf4"), loc=(0.1, -0.36, H + 0.14), line=0.01)
    T.box("g_dachschnee", (X1 - X0 + 1.3, 0.62, 0.16), schnee, loc=(0.1, -0.38, H + 0.3), line=0.01, bevel=0.06)
    for k in range(13):
        f = ("#ffd34d", "#ff6b5e", "#6fd08c", "#6ab7ff")[k % 4]
        T.ellipsoid(f"g_birne_{k}", (0.07, 0.07, 0.1), T.mat(f"L_birne_{f}", f), loc=(X0 - 0.2 + 0.48 * k, -0.6, H + 0.02 - 0.07 * math.sin(math.pi * ((k % 4) / 4))), line=0.004, segs=10, rings=7)


def bauen():
    _zimmer()
    _moebel()
    _garten()


# ---------------------------------------------------------------- bewegliche Teile
def _tuerfluegel(name, x, s):
    """Flügel der Terrassentür: Scharnier bei x, nach innen offen (s = Richtung der Türfläche)."""
    piv = T.empty(name, (x, -0.05, 0.0))
    rm = T.mat("W_rahmen", "#fdfbf4")
    b = 0.8
    for nm, sz, lc in (("u", (b, 0.05, 0.3), (s * b / 2, 0, 0.15)), ("o", (b, 0.05, 0.09), (s * b / 2, 0, TUER_H - 0.045)),
                       ("a", (0.08, 0.05, TUER_H), (s * 0.04, 0, TUER_H / 2)), ("b", (0.08, 0.05, TUER_H), (s * (b - 0.04), 0, TUER_H / 2)),
                       ("m", (b, 0.045, 0.06), (s * b / 2, 0, 1.15))):
        T.box(f"{name}_{nm}", sz, rm, loc=lc, parent=piv, line=0.005)
    T.box(f"{name}_griff", (0.03, 0.09, 0.14), T.mat("W_messing", "#d9a93a"), loc=(s * (b - 0.045), 0.03, 1.02), parent=piv, line=0.003)
    return piv


def _stock(name, p0, p1, parent):
    """Arm aus einem Ast mit drei Zweigen."""
    m = T.mat("SM_ast", "#6b4630")
    P._stab(f"{name}_ast", p0, p1, 0.017, m, parent, 0.005)
    d = Vector(p1) - Vector(p0)
    q = Vector(p1) - d * 0.12
    for k, (dx, dz) in enumerate(((0.35, 0.5), (0.75, -0.1), (-0.1, 0.75))):
        sg = 1 if d.x > 0 else -1
        P._stab(f"{name}_zweig{k}", tuple(q), tuple(q + Vector((sg * 0.13 * dx + sg * 0.05, 0.0, 0.13 * dz + 0.03))), 0.011, m, parent, 0.004)


def _hut(name, parent, loc=(0, 0, 0), rot=(0, 0, 0)):
    piv = T.empty(name, loc, parent, rot=rot)
    m = T.mat("SM_hut", "#24222c")
    T.cylinder(f"{name}_krempe", 0.215, 0.022, m, loc=(0, 0, 0.011), parent=piv, line=0.007, segs=36)
    T.cylinder(f"{name}_rohr", 0.137, 0.235, m, loc=(0, 0, 0.13), parent=piv, line=0.007, segs=36, r2=0.15)
    T.cylinder(f"{name}_band", 0.1415, 0.055, T.mat("SM_band", "#d8232e"), loc=(0, 0, 0.055), parent=piv, line=0, segs=36)
    return piv


def _moehre(name, parent, loc=(0, 0, 0), rot=(0, 0, 0), gruen=False):
    """Spitze nach −Y."""
    piv = T.empty(name, loc, parent, rot=rot)
    m = T.mat("SM_moehre", "#ff8a1f")
    bm = bmesh.new()
    n, ringe = 20, 7
    vs = []
    for j in range(ringe):
        u = j / (ringe - 1)
        r = 0.038 * (1 - u) ** 0.75 + 0.004
        vs.append([bm.verts.new((r * math.cos(2 * math.pi * i / n), 0.02 - 0.26 * u, r * math.sin(2 * math.pi * i / n))) for i in range(n)])
    for a, b in zip(vs, vs[1:]):
        for i in range(n):
            bm.faces.new((a[i], a[(i + 1) % n], b[(i + 1) % n], b[i]))
    bm.faces.new(vs[0][::-1])
    bm.faces.new(vs[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    T._obj(f"{name}_koerper", bm, m, piv, True, 0.006)
    for k, y in enumerate((-0.03, -0.09, -0.15)):
        T.torus(f"{name}_ring{k}", 0.036 * (1 - (0.02 - y) / 0.26) ** 0.75 + 0.0035, 0.0028, T.mat("SM_moehre_d", "#d96a10"), loc=(0, y, 0), parent=piv, axis="Y", segs=18, rsegs=5, line=0)
    if gruen:
        for k in range(4):
            a = math.radians(-30 + 20 * k)
            P._stab(f"{name}_gruen{k}", (0, 0.015, 0), (0.05 * math.sin(a), 0.085, 0.05 * math.cos(a) - 0.02), 0.007, T.mat("SM_gruen", "#3f9a3f"), piv, 0.003)
    return piv


def schneemann():
    """Drehpunkte: sm (Boden, Front −Y) > sm_unten, sm_mitte, sm_arm_l/r, sm_schal, sm_kopf > sm_kopfkugel, sm_mund, sm_auge_l/r, sm_nase, sm_hut."""
    w, k = T.mat("SM_schnee", "#f8fbff"), T.mat("SM_kohle", "#1f1d25")
    sm = T.empty("sm")
    unten, mitte, kopf = T.empty("sm_unten", (0, 0, 0.34), sm), T.empty("sm_mitte", (0, 0, 0.87), sm), T.empty("sm_kopf", (0, 0, 1.27), sm)
    T.ellipsoid("sm_unten_k", (0.80, 0.78, 0.70), w, parent=unten, line=0.009, segs=40, rings=22)
    T.ellipsoid("sm_mitte_k", (0.59, 0.57, 0.54), w, parent=mitte, line=0.009, segs=36, rings=20)
    for j, z in enumerate((0.11, 0.0, -0.11)):
        T.ellipsoid(f"sm_knopf_{j}", (0.045, 0.03, 0.045), k, loc=(0, -0.285 * math.cos(math.asin(min(1, abs(z) / 0.27))), z), parent=mitte, line=0.003, segs=12, rings=8)
    kugel = T.empty("sm_kopfkugel", (0, 0, 0), kopf)
    T.ellipsoid("sm_kopf_k", (0.44, 0.42, 0.42), w, parent=kugel, line=0.009, segs=36, rings=20)
    mund = T.empty("sm_mund", (0, 0, -0.095), kopf)
    for j in range(5):
        x = (j - 2) * 0.042
        T.ellipsoid(f"sm_mund_{j}", (0.026, 0.02, 0.026), k, loc=(x, -0.178 + 0.9 * x * x, -0.9 * x * x), parent=mund, line=0.002, segs=10, rings=7)
    augen = []
    for s, nm in ((1, "l"), (-1, "r")):
        a = T.empty(f"sm_auge_{nm}", (s * 0.082, -0.186, 0.05), kopf)
        T.ellipsoid(f"sm_auge_{nm}_k", (0.058, 0.036, 0.062), k, parent=a, line=0.003, segs=14, rings=9)
        T.ellipsoid(f"sm_auge_{nm}_g", (0.014, 0.01, 0.014), T.mat("SM_glanz", "#ffffff"), loc=(0.012, -0.018, 0.014), parent=a, line=0, segs=8, rings=6)
        augen.append(a)
    nase = _moehre("sm_nase", kopf, loc=(0, -0.2, -0.015))
    hut = _hut("sm_hut", kopf, loc=(0, 0.0, 0.165), rot=(0, 0, 0))
    arme = []
    for s, nm in ((1, "l"), (-1, "r")):
        a = T.empty(f"sm_arm_{nm}", (s * 0.25, 0, 0.95), sm)
        _stock(f"sm_arm_{nm}_s", (0, 0, 0), (s * 0.42, -0.06, 0.2), a)
        arme.append(a)
    schal = T.empty("sm_schal", (0, 0, 1.085), sm)
    sr, sw = T.mat("SM_schal_r", "#d8232e"), T.mat("SM_schal_w", "#fbf7ee")
    T.torus("sm_schal_t", 0.185, 0.05, sr, parent=schal, axis="Z", segs=32, rsegs=12, line=0.006)
    for j in range(5):
        T.box(f"sm_schal_e{j}", (0.1, 0.035, 0.066), (sr, sw)[j % 2], loc=(0.11, -0.235 - 0.008 * j, -0.05 - 0.066 * j), parent=schal, line=0.004, bevel=0.01)
    return [sm, unten, mitte, kopf, kugel, mund] + augen + [nase, hut] + arme + [schal]


def decke(name="decke"):
    """Wolldecke als Umhang: geschlossene Schale, vorn offen (Front −Y), Karomuster."""
    bm = bmesh.new()
    n, m, op, dicke = 44, 9, 40.0, 0.022
    z0, z1, rt, rb = 0.06, 1.05, 0.25, 0.50
    aus, inn = [], []
    for i in range(n + 1):
        a = math.radians(-90 + op + (360 - 2 * op) * i / n)
        sa, si = [], []
        for j in range(m + 1):
            u = j / m
            r = rt + (rb - rt) * (1 - (1 - u) ** 1.9) + 0.016 * math.sin(7 * a) * u
            z = z1 + (z0 - z1) * u
            sa.append(bm.verts.new((r * math.cos(a), r * math.sin(a), z)))
            si.append(bm.verts.new(((r - dicke) * math.cos(a), (r - dicke) * math.sin(a), z)))
        aus.append(sa)
        inn.append(si)
    uv = bm.loops.layers.uv.new("UVMap")

    def fl(vs, ij):
        f = bm.faces.new(vs)
        for lo, (i, j) in zip(f.loops, ij):
            lo[uv].uv = (i / n * 4.6, j / m * 1.9)
    for i in range(n):
        for j in range(m):
            fl((aus[i][j], aus[i][j + 1], aus[i + 1][j + 1], aus[i + 1][j]), ((i, j), (i, j + 1), (i + 1, j + 1), (i + 1, j)))
            fl((inn[i][j], inn[i + 1][j], inn[i + 1][j + 1], inn[i][j + 1]), ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1)))
        fl((aus[i][0], aus[i + 1][0], inn[i + 1][0], inn[i][0]), ((i, 0), (i + 1, 0), (i + 1, 0), (i, 0)))
        fl((aus[i][m], inn[i][m], inn[i + 1][m], aus[i + 1][m]), ((i, m), (i, m), (i + 1, m), (i + 1, m)))
    for i in (0, n):
        for j in range(m):
            fl((aus[i][j], inn[i][j], inn[i][j + 1], aus[i][j + 1]), ((i, j), (i, j), (i, j + 1), (i, j + 1)))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    piv = T.empty(name)
    T._obj(f"{name}_k", bm, _wiederholen(T.mat("SM_decke", "#ffffff", tex=pfad.asset("decke.png"))), piv, True, 0.007)
    return piv


def reste(name="reste"):
    """Was vom „Fremden“ übrig ist: Hut, Schal, zwei Stöcke, Kohlen, die zusammengefallene Decke. Ursprung = Mitte der Pfütze."""
    piv = T.empty(name)
    _hut(f"{name}_hut", piv, loc=(-0.30, 0.16, 0.13), rot=(0, 62, 20))
    k = T.mat("SM_kohle", "#1f1d25")
    for j, (x, y) in enumerate(((0.05, 0.16), (-0.09, 0.22), (0.16, 0.05), (0.22, 0.24), (-0.02, 0.34), (0.1, 0.3), (-0.16, 0.06))):
        T.ellipsoid(f"{name}_kohle_{j}", (0.055, 0.05, 0.045), k, loc=(x, y, 0.035), parent=piv, line=0.003, segs=10, rings=7)
    _stock(f"{name}_stock_1", (0.36, -0.05, 0.03), (0.62, 0.36, 0.05), piv)
    _stock(f"{name}_stock_2", (-0.55, 0.30, 0.03), (-0.20, 0.50, 0.05), piv)
    sr, sw = T.mat("SM_schal_r", "#d8232e"), T.mat("SM_schal_w", "#fbf7ee")
    for j in range(9):
        o = T.box(f"{name}_schal_{j}", (0.1, 0.085, 0.03), (sr, sw)[j % 2], loc=(0.30 + 0.05 * math.sin(j * 0.8), -0.28 + 0.082 * j, 0.03), parent=piv, line=0.004, bevel=0.008)
        o.rotation_euler[2] = 0.45 * math.cos(j * 0.8)
    dm = _wiederholen(T.mat("SM_decke", "#ffffff", tex=pfad.asset("decke.png")))
    for j, (x, y, sx, sy, sz) in enumerate(((0.0, -0.36, 1.05, 0.42, 0.2), (-0.36, -0.2, 0.42, 0.5, 0.15), (0.34, -0.3, 0.45, 0.4, 0.13))):
        o = T.ellipsoid(f"{name}_decke_{j}", (sx, sy, sz), dm, loc=(x, y, 0.04), parent=piv, line=0.007)
        me = o.data
        uv = me.uv_layers[0] if me.uv_layers else me.uv_layers.new(name="UVMap")
        for li, lo in enumerate(me.loops):
            co = me.vertices[lo.vertex_index].co
            uv.data[li].uv = (co.x * 2.2 + 0.3 * j, co.y * 2.2 + co.z * 2.2)
    return piv


def pfuetze(name="pfuetze"):
    """Schmelzwasser: flache, unregelmäßige Lache mit Glanz."""
    piv = T.empty(name)
    w, g = T.mat("SM_wasser", "#8fd0f4"), T.mat("SM_wasserglanz", "#e9f8ff")
    bm = bmesh.new()
    n = 72
    mitte = bm.verts.new((0, 0, 0.022))
    rand = []
    for i in range(n):
        a = 2 * math.pi * i / n
        r = 0.72 + 0.10 * math.sin(3 * a + 0.6) + 0.06 * math.sin(5 * a + 1.9) + 0.035 * math.sin(8 * a)
        rand.append(bm.verts.new((r * 1.12 * math.cos(a), r * 0.86 * math.sin(a), 0.013)))
    for i in range(n):
        bm.faces.new((mitte, rand[i], rand[(i + 1) % n]))
    T._obj(f"{name}_k", bm, w, piv, True, 0.006)
    for k, (x, y, sx, sy, r) in enumerate(((-0.34, -0.2, 0.34, 0.07, 24), (0.38, 0.28, 0.26, 0.05, 24), (0.52, 0.16, 0.12, 0.035, 24))):
        o = T.ellipsoid(f"{name}_g{k}", (sx, sy, 0.008), g, loc=(x, y, 0.024), parent=piv, line=0, segs=18, rings=6)
        o.rotation_euler[2] = math.radians(r)
    return piv


def tee(name="tee"):
    """Großer Teebecher mit Beutelschild."""
    piv = T.empty(name)
    m = T.mat("SM_becher", "#f0c64a")
    T.cylinder(f"{name}_k", 0.062, 0.14, m, loc=(0, 0, 0.07), parent=piv, line=0.005, segs=28, r2=0.068)
    T.cylinder(f"{name}_t", 0.058, 0.01, T.mat("SM_tee", "#9a4a16"), loc=(0, 0, 0.138), parent=piv, line=0, segs=24)
    T.torus(f"{name}_h", 0.04, 0.011, m, loc=(0.08, 0, 0.075), parent=piv, axis="Y", segs=18, rsegs=8, line=0.004)
    P._stab(f"{name}_faden", (-0.03, -0.064, 0.142), (-0.035, -0.07, 0.06), 0.002, T.mat("SM_schal_w", "#fbf7ee"), piv, 0)
    T.box(f"{name}_schild", (0.036, 0.004, 0.04), T.mat("SM_gruen", "#3f9a3f"), loc=(-0.035, -0.072, 0.045), parent=piv, line=0.002)
    return piv


def moehre_halb(name="moehre_halb"):
    """Angebissene Möhre: vorn fehlt die Spitze, man sieht das helle Innere mit Bissrand."""
    piv = T.empty(name)
    bm = bmesh.new()
    n, ringe = 24, 5
    vs = []
    for j in range(ringe):
        u = 0.52 * j / (ringe - 1)
        r = 0.038 * (1 - u) ** 0.75 + 0.004
        vs.append([bm.verts.new((r * math.cos(2 * math.pi * i / n), 0.02 - 0.26 * u + (0.012 * math.sin(2 * math.pi * 3 * i / n) if j == ringe - 1 else 0.0),
                                 r * math.sin(2 * math.pi * i / n))) for i in range(n)])
    for a, b in zip(vs, vs[1:]):
        for i in range(n):
            bm.faces.new((a[i], a[(i + 1) % n], b[(i + 1) % n], b[i]))
    bm.faces.new(vs[0][::-1])
    bm.faces.new(vs[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    T._obj(f"{name}_koerper", bm, T.mat("SM_moehre", "#ff8a1f"), piv, True, 0.006)
    T.ellipsoid(f"{name}_innen", (0.042, 0.03, 0.042), T.mat("SM_moehre_i", "#ffc266"), loc=(0, -0.112, 0), parent=piv, line=0.002, segs=16, rings=8)
    for k, y in enumerate((-0.03, -0.085)):
        T.torus(f"{name}_ring{k}", 0.036 * (1 - (0.02 - y) / 0.26) ** 0.75 + 0.0035, 0.0028, T.mat("SM_moehre_d", "#d96a10"), loc=(0, y, 0), parent=piv, axis="Y", segs=18, rsegs=5, line=0)
    return piv


def liegekissen(name="liegekissen"):
    """Sofakissen unter dem Kopf des „Verletzten“."""
    piv = T.empty(name)
    T.ellipsoid(f"{name}_k", (0.44, 0.5, 0.2), T.mat("W_kissen_#f0c64a", "#f0c64a"), loc=(0, 0, 0.09), parent=piv, line=0.007)
    return piv


def beweglich():
    teile = [_tuerfluegel("tuer_l", TUER[0], 1), _tuerfluegel("tuer_r", TUER[1], -1)] + schneemann()
    teile += [decke(), reste(), pfuetze(), tee(), _moehre("moehre", None), moehre_halb(), liegekissen()]
    tm, dm = T.mat("SM_traene", "#58b8f2"), T.mat("SM_dampf", "#ffffff")
    for k in range(N_TRAENEN):
        p = T.empty(f"traene_{k}")
        T.ellipsoid(f"traene_{k}_k", (0.034, 0.03, 0.05), tm, parent=p, line=0.003, segs=12, rings=9)
        T.ellipsoid(f"traene_{k}_g", (0.01, 0.008, 0.014), T.mat("SM_glanz", "#ffffff"), loc=(0.006, -0.014, 0.008), parent=p, line=0, segs=8, rings=6)
        teile.append(p)
    for k in range(N_DAMPF):
        p = T.empty(f"dampf_{k}")
        for j, (dx, dz, r) in enumerate(((0, 0, 0.15), (0.07, -0.02, 0.10), (-0.07, -0.015, 0.11), (0.02, 0.06, 0.10))):
            T.ellipsoid(f"dampf_{k}_{j}", (r, r * 0.8, r), dm, loc=(dx, 0.01 * j, dz), parent=p, line=0.004, segs=18, rings=11)
        teile.append(p)
    for g in range(2):                     # Schneeflocken draußen (zwei Gruppen, unterschiedlich schnell)
        p = T.empty(f"flocken_{g}")
        rnd = random.Random(20 + g)
        for k in range(110):
            s = rnd.uniform(0.022, 0.05)
            T.ellipsoid(f"flocke_{g}_{k}", (s, s, s), T.mat("SM_glanz", "#ffffff"), loc=(rnd.uniform(-4.5, 4.5), rnd.uniform(-8.0, -0.75), rnd.uniform(-0.1, 9.0)),
                        parent=p, line=0, segs=6, rings=4)
        teile.append(p)
    return teile


# ---------------------------------------------------------------- das Nachbarskind bekommt Mütze, Schal und Handschuhe
def anziehen(nm, key, R):
    if nm != "Kind":
        return
    kopf, torso = R["kopf"], R["torso"]
    # Eisbär-Mütze mit Ohren und grüne Jacke: bewusst keine runde Bommelmütze in Blau-Gelb zur roten Jacke (das wäre eine bekannte
    # Zeichentrickfigur)
    weiss, rand = T.mat("Kind_muetze", "#f4ecdc"), T.mat("Kind_muetze_g", "#e2d4bb")
    innen, gelb = T.mat("Kind_ohr_i", "#f0a3ad"), T.mat("Kind_schal_m", "#f2b93b")
    T.ellipsoid("Kind_muetze_k", (0.375, 0.385, 0.33), weiss, loc=(0, 0.022, 0.300), parent=kopf, line=0.007, cut=lambda v: v.z < -0.02)
    T.torus("Kind_muetze_r", 0.178, 0.034, rand, loc=(0, 0.020, 0.298), parent=kopf, axis="Z", segs=32, rsegs=10, line=0.005)
    for sx in (-1, 1):
        T.ellipsoid(f"Kind_ohr_{sx}", (0.135, 0.075, 0.135), weiss, loc=(sx * 0.128, 0.022, 0.452), parent=kopf, line=0.006)
        T.ellipsoid(f"Kind_ohr_i{sx}", (0.078, 0.030, 0.078), innen, loc=(sx * 0.128, -0.010, 0.456), parent=kopf, line=0)
    for o in bpy.data.objects:                          # das Pony steckt sonst durch die Mütze
        if o.name.startswith("Kind_pony"):
            o.hide_render = True
            o.hide_viewport = True
    T.torus("Kind_schal", 0.085, 0.036, gelb, loc=(0, 0, 0.60 * 0.72), parent=torso, axis="Z", segs=24, rsegs=10, line=0.005)
