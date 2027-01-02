"""Bühnenbild „Chef gefeuert“: Großraumbüro am ersten Arbeitstag, dahinter das gläserne Chefbüro, gleich daneben (gut sichtbar!) das WC.

Großraum: x −4,6…4,6, y −7…0,6, Gang in der Mitte, Schreibtische links und rechts, Aufzug bei y = −7 (Blick −Y).
Rückwand y = 0,6: links die WC-Tür (x −3,35…−2,45), rechts ab x = −1,5 die Glasfront mit der Cheftür (x −1,15…−0,15).
Chefbüro: x −1,5…4,6, y 0,6…4,2, Fenster mit Blick über die Stadt, riesiger Sessel bei SESSEL, Schreibtisch davor.
"""
import math
import random

import bmesh

import kulissen as KU
import props as P
import toon as T
import pfad

X0, X1, Y0, Y1, YW, H = -4.6, 4.6, -7.0, 4.2, 0.6, 3.2
SESSEL = (1.6, 3.12)                   # Chefsessel (Drehpunkt), schaut nach −Y
TISCH = (1.6, 2.02)                    # Chefschreibtisch
WC = (-3.35, -2.45)
TUER = (-1.15, -0.15)
SITZ = 0.27                            # so viel höher als ein normaler Stuhl (die Füße baumeln)
PLAETZE = ((-2.95, -1.55), (-2.95, -3.55), (-2.95, -5.45), (2.95, -1.55), (2.95, -3.55), (2.95, -5.45))      # Schreibtische
N_ZETTEL, N_GELD, N_PIZZA, N_KONFETTI = 14, 18, 12, 34


def glasstreifen(name, x0, x1, y, z0, z1, n=2, seed=1):
    """Glas andeuten: zwei schräge, helle Streifen."""
    rnd = random.Random(seed)
    for k in range(n):
        x = x0 + (x1 - x0) * (0.22 + 0.5 * k / max(1, n) + 0.1 * rnd.random())
        b = (x1 - x0) * rnd.uniform(0.018, 0.040)
        s = 0.5 * (z1 - z0) * 0.55
        KU._dreieck(f"{name}_{k}a", "x", y, [(x, z0 + 0.1), (x + b, z0 + 0.1), (x + s + b, z1 - 0.1)], T.mat("L_glasstreif", "#f2fbff"), dicke=0.004, line=0)
        KU._dreieck(f"{name}_{k}b", "x", y, [(x, z0 + 0.1), (x + s + b, z1 - 0.1), (x + s, z1 - 0.1)], T.mat("L_glasstreif", "#f2fbff"), dicke=0.004, line=0)


def topf(name, loc, parent=None, s=1.0, blaetter=9, seed=2, traurig=0.0):
    """Büropflanze (Gummibaum-Art) im Topf, Fuß im Ursprung, Höhe etwa 0,8 m bei s = 1."""
    e = T.empty(name, loc, parent)
    T.cylinder(f"{name}_t", 0.115 * s, 0.22 * s, T.mat("Topf_terra", "#d0643c"), loc=(0, 0, 0.11 * s), parent=e, line=0.007, r2=0.15 * s)
    T.cylinder(f"{name}_r", 0.16 * s, 0.045 * s, T.mat("Topf_terra", "#d0643c"), loc=(0, 0, 0.215 * s), parent=e, line=0.006)
    T.cylinder(f"{name}_e", 0.14 * s, 0.01 * s, T.mat("Erde", "#4a3226"), loc=(0, 0, 0.236 * s), parent=e, line=0)
    rnd = random.Random(seed)
    for k in range(blaetter):
        a = 360 / blaetter * k * 2.4
        h = (0.30 + 0.055 * k) * s
        r = (0.24 - 0.012 * k) * s
        st = T.empty(f"{name}_s{k}", (0, 0, h), e, rot=(0, 0, a))
        P._stab(f"{name}_st{k}", (0, 0, -0.10 * s), (r * 0.35, 0, 0.05 * s), 0.009 * s, T.mat("Stiel", "#3f7a3a"), st, 0)
        b = T.ellipsoid(f"{name}_b{k}", (0.30 * s, 0.17 * s, 0.022 * s), T.mat(f"Blatt_{k % 3}", ("#3f9a4e", "#57b35c", "#2f8446")[k % 3]), loc=(r * 0.85, 0, 0.07 * s), parent=st, line=0.005, segs=16, rings=8)
        b.rotation_euler[1] = math.radians(rnd.uniform(-38, -12) + 60 * traurig)
    return e


def drehstuhl(name, x, y, rot, farbe="#3b6ea8", parent=None):
    """Normaler Bürostuhl, Sitzhöhe 0,45, Lehne hinten (Blick −Y bei rot 0)."""
    e = T.empty(name, (x, y, 0), parent, rot=(0, 0, rot))
    st, gr = T.mat(f"Stuhl_{farbe}", farbe), T.mat("Gestell", "#3a3f4b")
    T.box(f"{name}_s", (0.50, 0.48, 0.09), st, loc=(0, 0.02, 0.405), parent=e, line=0.007, bevel=0.03)
    T.box(f"{name}_l", (0.46, 0.08, 0.56), st, loc=(0, 0.27, 0.80), parent=e, line=0.007, bevel=0.03)
    T.cylinder(f"{name}_m", 0.03, 0.28, gr, loc=(0, 0.02, 0.22), parent=e, line=0.004)
    for k in range(5):
        a = math.radians(72 * k + 18)
        P._stab(f"{name}_f{k}", (0, 0.02, 0.09), (0.27 * math.cos(a), 0.02 + 0.27 * math.sin(a), 0.05), 0.02, gr, e, 0.003)
        T.ellipsoid(f"{name}_r{k}", (0.06, 0.06, 0.06), gr, loc=(0.28 * math.cos(a), 0.02 + 0.28 * math.sin(a), 0.03), parent=e, line=0.003, segs=10, rings=6)
    return e


def chefsessel(name="sessel"):
    """Der dickste Stuhl: cognacfarbenes Leder, Knöpfe, Ohren, goldene Krone oben drauf. Blick −Y, Sitzhöhe 0,45 + SITZ."""
    e = T.empty(name)
    l, d, g, gr = T.mat("Leder", "#b5622c"), T.mat("Leder_d", "#8f4a20"), T.mat("Gold", "#f0b93a"), T.mat("Gestell", "#3a3f4b")
    z = 0.45 + SITZ
    T.box(f"{name}_sitz", (0.86, 0.80, 0.24), l, loc=(0, 0.02, z - 0.13), parent=e, line=0.010, bevel=0.09)
    T.box(f"{name}_kissen", (0.74, 0.66, 0.10), T.mat("Leder_h", "#c9743a"), loc=(0, -0.05, z - 0.03), parent=e, line=0.007, bevel=0.045)
    T.box(f"{name}_lehne", (1.00, 0.24, 1.22), l, loc=(0, 0.44, z + 0.55), parent=e, line=0.010, bevel=0.10)
    T.ellipsoid(f"{name}_kopf", (1.00, 0.26, 0.62), l, loc=(0, 0.44, z + 1.14), parent=e, line=0.010)
    for s in (-1, 1):
        T.box(f"{name}_ohr_{s}", (0.15, 0.44, 0.74), d, loc=(s * 0.50, 0.24, z + 0.86), parent=e, line=0.009, bevel=0.06)
        T.box(f"{name}_arm_{s}", (0.20, 0.70, 0.17), d, loc=(s * 0.50, 0.02, z + 0.24), parent=e, line=0.009, bevel=0.07)
        T.box(f"{name}_arm_s_{s}", (0.10, 0.50, 0.26), d, loc=(s * 0.48, 0.05, z + 0.06), parent=e, line=0.007, bevel=0.03)
    for r in range(4):
        for k in range(4 if r % 2 else 3):
            T.ellipsoid(f"{name}_kn_{r}_{k}", (0.055, 0.03, 0.055), g, loc=((k - (1.5 if r % 2 else 1.0)) * 0.25, 0.315, z + 0.28 + 0.25 * r), parent=e, line=0.003, segs=12, rings=6)
    T.cylinder(f"{name}_kr", 0.15, 0.09, g, loc=(0, 0.44, z + 1.47), parent=e, line=0.006, r2=0.17)
    for k in range(6):
        a = math.radians(60 * k)
        T.cylinder(f"{name}_kz{k}", 0.05, 0.13, g, loc=(0.15 * math.cos(a), 0.44 + 0.15 * math.sin(a), z + 1.56), parent=e, line=0.004, r2=0.004, segs=8)
        T.ellipsoid(f"{name}_kp{k}", (0.045, 0.045, 0.045), T.mat("Rubin", "#e23b4a"), loc=(0.155 * math.cos(a), 0.44 + 0.155 * math.sin(a), z + 1.64), parent=e, line=0.003, segs=8, rings=6)
    T.cylinder(f"{name}_m", 0.07, z - 0.32, gr, loc=(0, 0.05, (z - 0.32) / 2 + 0.08), parent=e, line=0.006)
    for k in range(5):
        a = math.radians(72 * k + 18)
        P._stab(f"{name}_f{k}", (0, 0.05, 0.12), (0.42 * math.cos(a), 0.05 + 0.42 * math.sin(a), 0.07), 0.035, g, e, 0.005)
        T.ellipsoid(f"{name}_r{k}", (0.10, 0.10, 0.10), gr, loc=(0.44 * math.cos(a), 0.05 + 0.44 * math.sin(a), 0.05), parent=e, line=0.004, segs=12, rings=8)
    return e


def schreibtisch(name, x, y, k):
    """Arbeitsplatz: Wer hier arbeitet, schaut nach +Y; der Bildschirm zeigt zur Kamera (−Y)."""
    pl, be = T.mat("Platte", "#f1dcb4"), T.mat("Gestell", "#3a3f4b")
    T.box(f"{name}_p", (1.55, 0.75, 0.05), pl, loc=(x, y, 0.75), line=0.008, bevel=0.01)
    for s in (-1, 1):
        T.box(f"{name}_b{s}", (0.06, 0.66, 0.73), be, loc=(x + s * 0.72, y, 0.365), line=0.006)
    T.box(f"{name}_c", (0.38, 0.55, 0.56), T.mat(f"Container_{k % 3}", ("#e2674a", "#3fa08f", "#f0b43c")[k % 3]), loc=(x + 0.46, y + 0.05, 0.36), line=0.007, bevel=0.02)
    for j in range(3):
        T.box(f"{name}_g{j}", (0.12, 0.02, 0.02), be, loc=(x + 0.46, y - 0.23, 0.20 + 0.17 * j), line=0.002)
    # Bildschirm, Tastatur, Becher, Stapel, Foto
    T.box(f"{name}_bs", (0.72, 0.05, 0.44), T.mat("Schwarz", "#1e2029"), loc=(x - 0.12, y + 0.17, 1.08), line=0.007, bevel=0.012)
    KU.bild(f"{name}_bild", f"schirm_{k % 5}", (0.66, 0.385), (x - 0.12, y + 0.142, 1.08))
    T.cylinder(f"{name}_bf", 0.03, 0.12, be, loc=(x - 0.12, y + 0.19, 0.84), line=0.003)
    T.box(f"{name}_bp", (0.26, 0.17, 0.015), be, loc=(x - 0.12, y + 0.18, 0.785), line=0.003)
    T.box(f"{name}_ta", (0.44, 0.14, 0.02), T.mat("Weissgrau", "#e9ebee"), loc=(x - 0.12, y - 0.15, 0.785), line=0.004)
    T.cylinder(f"{name}_be", 0.042, 0.10, T.mat(f"Becher_{k % 4}", ("#e8483f", "#3f8fe0", "#ffd34d", "#8a5cc2")[k % 4]), loc=(x + 0.34, y - 0.12, 0.825), line=0.004)
    rnd = random.Random(k)
    for j in range(5):
        o = T.box(f"{name}_st{j}", (0.22, 0.30, 0.022), T.mat(f"Mappe_{(j + k) % 4}", ("#f5f2ea", "#7fb7e8", "#f5f2ea", "#f5a25c")[(j + k) % 4]), loc=(x + 0.56, y + 0.12, 0.787 + 0.023 * j), line=0.003)
        o.rotation_euler[2] = rnd.uniform(-0.16, 0.16)
    if k % 2:
        T.cylinder(f"{name}_ka", 0.05, 0.07, T.mat("Topf_gelb", "#f5d65c"), loc=(x - 0.64, y + 0.14, 0.81), line=0.004)
        T.ellipsoid(f"{name}_kb", (0.09, 0.09, 0.16), T.mat("Kaktus", "#4fae5c"), loc=(x - 0.64, y + 0.14, 0.90), line=0.004, segs=12, rings=8)


def chefzimmer():
    cx, cy = TISCH
    ho, g = T.mat("Mahagoni", "#7c3a24"), T.mat("Gold", "#f0b93a")
    T.box("cz_p", (2.10, 0.92, 0.07), ho, loc=(cx, cy, 0.80), line=0.009, bevel=0.015)
    T.box("cz_v", (1.96, 0.06, 0.74), T.mat("Mahagoni_h", "#94492e"), loc=(cx, cy - 0.38, 0.40), line=0.008)
    for s in (-1, 1):
        T.box(f"cz_b{s}", (0.46, 0.80, 0.76), ho, loc=(cx + s * 0.76, cy, 0.38), line=0.008, bevel=0.01)
        T.box(f"cz_gr{s}", (0.56, 0.02, 0.44), T.mat("Mahagoni", "#7c3a24"), loc=(cx + s * 0.50, cy - 0.415, 0.42), line=0.006)
    T.box("cz_gold", (2.12, 0.94, 0.02), g, loc=(cx, cy, 0.765), line=0.003)
    # Lampe, rotes Telefon, Namensschild, Becher, Aktenstapel
    T.cylinder("cz_l0", 0.09, 0.025, g, loc=(cx - 0.80, cy - 0.02, 0.85), line=0.004)
    P._stab("cz_l1", (cx - 0.80, cy - 0.02, 0.85), (cx - 0.80, cy - 0.02, 1.14), 0.014, g, None, 0.003)
    T.cylinder("cz_l2", 0.075, 0.30, T.mat("Schirm_gruen", "#2f9a62"), loc=(cx - 0.80, cy - 0.04, 1.17), axis="X", line=0.006)
    T.box("cz_t0", (0.24, 0.20, 0.07), T.mat("Telefon", "#d8342f"), loc=(cx + 0.78, cy + 0.10, 0.87), line=0.005, bevel=0.02)
    T.capsule("cz_t1", 0.028, 0.20, T.mat("Telefon", "#d8342f"), loc=(cx + 0.68, cy + 0.10, 0.935), axis="X", line=0.004)
    T.box("cz_n", (0.46, 0.07, 0.16), T.mat("Schwarz", "#1e2029"), loc=(cx + 0.28, cy - 0.34, 0.915), line=0.005, bevel=0.01)
    KU.bild("cz_nb", "chef", (0.42, 0.15), (cx + 0.28, cy - 0.378, 0.915))
    T.cylinder("cz_be", 0.045, 0.11, T.mat("Becher_0", "#e8483f"), loc=(cx - 0.50, cy + 0.20, 0.89), line=0.004)
    for j in range(7):
        T.box(f"cz_a{j}", (0.25, 0.32, 0.03), T.mat(f"Mappe_{j % 4}", "#f5f2ea"), loc=(cx + 0.84 + 0.015 * (j % 3), cy - 0.24, 0.85 + 0.031 * j), line=0.003)
    # Teppich, Regal mit Pokalen, Bild, Golfschläger-Ecke
    T.box("cz_teppich", (3.3, 2.5, 0.014), T.mat("Teppich_rot", "#b8383e"), loc=(cx, 2.45, 0.008), line=0)
    T.box("cz_teppich_r", (3.5, 2.7, 0.010), T.mat("Teppich_gold", "#e9b64a"), loc=(cx, 2.45, 0.005), line=0)
    T.box("cz_reg", (0.34, 1.5, 2.1), ho, loc=(4.38, 1.65, 1.05), line=0.008)
    for j in range(4):
        T.box(f"cz_rf{j}", (0.30, 1.36, 0.42), T.mat("Regal_innen", "#4f2416"), loc=(4.34, 1.65, 0.32 + 0.50 * j), line=0.003)
        for q in range(4):
            y, z = 1.15 + 0.33 * q, 0.14 + 0.50 * j
            if (j + q) % 3 == 0:
                T.cylinder(f"cz_po{j}{q}", 0.03, 0.14, g, loc=(4.20, y, z + 0.07), line=0.003)
                T.ellipsoid(f"cz_pk{j}{q}", (0.16, 0.16, 0.17), g, loc=(4.20, y, z + 0.21), line=0.004, segs=14, rings=8)
            else:
                for w in range(3):
                    T.box(f"cz_bu{j}{q}{w}", (0.2, 0.07, 0.28 + 0.03 * ((w + q) % 3)), T.mat(f"Buch_{(w + q + j) % 5}", ("#3f6fb5", "#e0a03a", "#4f9a5f", "#c8484a", "#e9e2d2")[(w + q + j) % 5]),
                          loc=(4.20, y - 0.08 + 0.08 * w, z + 0.16), line=0.003)
    KU.bild("cz_kurve", "schirm_3", (1.15, 0.67), (-0.95, 4.13, 1.75))
    T.box("cz_kurve_r", (1.24, 0.04, 0.76), g, loc=(-0.95, 4.16, 1.75), line=0.006)


class Buero:
    OHNE_SCHATTEN = ("wand_", "decke", "lampe_", "himmel", "sky", "gs_", "banner", "fr_", "aufz_", "wimpel")

    @staticmethod
    def bauen():
        wa, we = T.mat("Wand_creme", "#f8e3b6"), T.mat("Weiss", "#f6f5f0")
        # Boden: helles Holz im Gang, türkiser Teppich unter den Tischen
        T.box("boden", (X1 - X0, Y1 - Y0, 0.1), T.mat("Teppich_blau", "#4f9fa8"), loc=(0, (Y0 + Y1) / 2, -0.05), line=0)
        T.box("boden_gang", (3.3, YW - Y0, 0.012), T.mat("Gang", "#ecd9ae"), loc=(0, (Y0 + YW) / 2, 0.004), line=0.004)
        for k in range(19):
            T.box(f"boden_fuge_{k}", (3.3, 0.012, 0.003), T.mat("Gang_f", "#cdb583"), loc=(0, Y0 + 0.4 * k, 0.0115), line=0)
        T.box("boden_chef", (X1 + 1.5, Y1 - YW, 0.012), T.mat("Parkett", "#a8632f"), loc=((X1 - 1.5) / 2, (YW + Y1) / 2, 0.001), line=0)
        T.box("decke", (X1 - X0, Y1 - Y0, 0.1), T.mat("Decke", (1.50, 1.44, 1.32)), loc=(0, (Y0 + Y1) / 2, H + 0.05), line=0)
        for k, (x, y) in enumerate(((-2.6, -5.6), (-2.6, -3.4), (-2.6, -1.2), (2.6, -5.6), (2.6, -3.4), (2.6, -1.2), (0.4, 2.4), (2.8, 2.4))):
            KU.deckenlampe(f"lampe_{k}", x, y, H, b=0.34, t=1.3)
        # Außenwände: rechts und im Chefbüro Fenster, links Poster
        KU.wand("wand_r", "y", X1, Y0, Y1, H, loecher=((-6.1, -3.9, 0.95, 2.5), (-3.3, -1.1, 0.95, 2.5)), mat=T.mat("Wand_koralle", "#f0997a"))
        KU.wand("wand_l", "y", X0, Y0, Y1, H, mat=wa)
        KU.wand("wand_h", "x", Y1, X0, X1, H, loecher=((-0.1, 3.9, 0.85, 2.75),), mat=T.mat("Wand_petrol", "#2f6f86"))
        KU.wand("wand_v", "x", Y0, X0, X1, H, loecher=((-0.75, 0.75, 0.0, 2.25),), mat=T.mat("Wand_koralle", "#f0997a"))
        ra = T.mat("Rahmen", "#f4f4f0")
        for k, (a, b) in enumerate(((-6.1, -3.9), (-3.3, -1.1))):
            KU.rahmen(f"fr_r{k}", "y", X1, a, b, 0.95, 2.5, ra, mitte=((a + b) / 2,), bank=(0.22, -1))
        KU.rahmen("fr_h", "x", Y1, -0.1, 3.9, 0.85, 2.75, ra, mitte=(1.23, 2.57), bank=(0.22, -1))
        KU.bild("himmel_h", "skyline", (13.0, 6.5), (1.9, 8.2, 1.9))
        KU.bild("himmel_r", "skyline", (13.0, 6.5), (8.6, -3.6, 1.9), rot=(90, 0, -90))
        KU.wand("wand_cl", "y", -1.5, YW, Y1, H, mat=T.mat("Wand_petrol", "#2f6f86"))
        # Rückwand mit WC-Tür, daneben die Glasfront des Chefs
        KU.wand("wand_wc", "x", YW, X0, -1.5, H, loecher=((WC[0], WC[1], 0.0, 2.1),), mat=wa)
        T.box("wand_wc_i", (1.9, 0.05, 2.5), T.mat("Kacheln", "#bfe6f2"), loc=(-2.9, 2.0, 1.25), line=0)
        T.box("wand_wc_b", (1.9, 1.4, 0.02), T.mat("Kacheln_b", "#8fc4d8"), loc=(-2.9, 1.3, 0.012), line=0)
        for s in (-1, 1):
            T.box(f"wand_wc_s{s}", (0.05, 1.4, 2.5), T.mat("Kacheln", "#bfe6f2"), loc=(-2.9 + s * 0.93, 1.3, 1.25), line=0)
        for k in range(6):
            T.box(f"wc_fuge_{k}", (1.85, 0.01, 0.012), T.mat("Kacheln_f", "#8fc4d8"), loc=(-2.9, 1.97, 0.3 + 0.36 * k), line=0)
        we_k = T.mat("Keramik", "#fbfdff")
        T.ellipsoid("klo_b", (0.42, 0.52, 0.42), we_k, loc=(-2.9, 1.52, 0.28), line=0.008)
        T.ellipsoid("klo_d", (0.44, 0.54, 0.09), T.mat("Klobrille", "#f2c14e"), loc=(-2.9, 1.50, 0.47), line=0.007)
        T.box("klo_s", (0.44, 0.18, 0.42), we_k, loc=(-2.9, 1.84, 0.72), line=0.008, bevel=0.03)
        T.box("klo_f", (0.24, 0.3, 0.26), we_k, loc=(-2.9, 1.60, 0.13), line=0.006, bevel=0.03)
        T.cylinder("klo_r", 0.07, 0.13, we_k, loc=(-2.28, 1.45, 0.82), axis="X", line=0.004)
        KU.rahmen("fr_wc", "x", YW - 0.02, WC[0], WC[1], 0.02, 2.1, T.mat("Rahmen_blau", "#2f6fb0"), tiefe=0.2, br=0.08)
        T.box("wc_arm", (0.05, 0.62, 0.05), T.mat("Gestell", "#3a3f4b"), loc=(-2.14, YW - 0.35, 2.72), line=0.004)
        for s, r in ((-1, -90), (1, 90)):
            KU.bild(f"wc_fahne_{s}", "wc", (0.72, 0.45), (-2.14 + s * 0.022, YW - 0.40, 2.44), rot=(90, 0, r))
        T.box("wc_fahne_k", (0.04, 0.74, 0.47), T.mat("Rahmen_blau", "#2f6fb0"), loc=(-2.14, YW - 0.40, 2.44), line=0.006)
        KU.bild("wc_oben", "wc", (0.84, 0.53), (-2.9, YW - 0.075, 2.50))
        gr = T.mat("Alu", "#4a5262")
        for k, x in enumerate((-1.5, TUER[0], TUER[1], 1.45, 3.05, X1)):
            T.box(f"fr_g{k}", (0.07, 0.09, H), gr, loc=(x, YW, H / 2), line=0.006)
        T.box("fr_go", (X1 + 1.5, 0.09, 0.08), gr, loc=((X1 - 1.5) / 2, YW, 2.25), line=0.006)
        T.box("fr_gu", (X1 - TUER[1], 0.09, 0.10), gr, loc=((X1 + TUER[1]) / 2, YW, 0.05), line=0.006)
        for k, (a, b) in enumerate(((TUER[1], 1.45), (1.45, 3.05), (3.05, X1))):
            glasstreifen(f"gs_{k}", a + 0.05, b - 0.05, YW, 0.12, 2.18, seed=k)
        KU.bild("chefschild", "chef", (0.92, 0.37), ((TUER[0] + TUER[1]) / 2, YW - 0.06, 2.55))
        T.box("chefschild_r", (0.98, 0.04, 0.43), T.mat("Gold", "#f0b93a"), loc=((TUER[0] + TUER[1]) / 2, YW - 0.035, 2.55), line=0.006)
        KU.bild("chefschild_i", "chef", (0.92, 0.37), ((TUER[0] + TUER[1]) / 2, YW - 0.01, 2.55), rot=(90, 0, 180))
        chefzimmer()
        for k, (x, y) in enumerate(PLAETZE):
            schreibtisch(f"tisch_{k}", x, y, k)
            drehstuhl(f"stuhl_{k}", x - 0.1 + 0.12 * (k % 2), y - 0.66, 180 + (20, -14, 30, -24, 12, -30)[k], ("#3b6ea8", "#d8593f", "#4f9a5f")[k % 3])
        # links: Poster, Uhr, Kaffeemaschine (defekt), Wasserspender
        KU.bild("po_geist", "teamgeist", (0.78, 1.05), (X0 + 0.07, -2.45, 1.75), rot=(90, 0, 90))
        KU.bild("po_montag", "montag", (0.78, 1.05), (X0 + 0.07, -4.55, 1.75), rot=(90, 0, 90))
        T.box("sb", (0.56, 1.5, 0.92), T.mat("Kueche", "#3fa08f"), loc=(X0 + 0.32, -6.15, 0.46), line=0.008, bevel=0.01)
        T.box("sb_p", (0.62, 1.56, 0.05), T.mat("Platte", "#f1dcb4"), loc=(X0 + 0.33, -6.15, 0.95), line=0.006)
        T.box("km", (0.36, 0.40, 0.52), T.mat("Schwarz", "#1e2029"), loc=(X0 + 0.30, -6.2, 1.24), line=0.008, bevel=0.03)
        KU.bild("km_z", "defekt", (0.34, 0.20), (X0 + 0.49, -6.2, 1.34), rot=(90, 0, 90))
        # rechts: Kopierer, Whiteboard an der Rückwand des Großraums gibt es nicht (Glas), also neben dem Aufzug
        T.box("kop", (0.62, 0.9, 0.95), T.mat("Weissgrau", "#e9ebee"), loc=(X1 - 0.40, -0.35, 0.475), line=0.009, bevel=0.03)
        T.box("kop_o", (0.66, 0.94, 0.14), T.mat("Schwarz", "#1e2029"), loc=(X1 - 0.40, -0.35, 1.02), line=0.007, bevel=0.03)
        T.box("kop_d", (0.10, 0.22, 0.13), T.mat("L_anzeige", "#7ff0c8"), loc=(X1 - 0.70, -0.60, 1.0), line=0.003)
        KU.bild("wb", "whiteboard", (1.75, 1.10), (-2.75, Y0 + 0.094, 1.75), rot=(90, 0, 180))
        T.box("wb_r", (1.84, 0.05, 1.18), T.mat("Alu", "#4a5262"), loc=(-2.75, Y0 + 0.055, 1.75), line=0.006)
        KU.bild("uhr", "uhr", (0.62, 0.62), (-1.98 + 0.05, YW - 0.07, 1.62))
        KU.bild("banner", "banner", (3.3, 0.47), (1.55, YW - 0.12, 2.78))
        for k, (x, y, s) in enumerate(((-1.72, 0.2, 1.5), (4.15, -6.5, 1.5), (-4.15, -0.05, 1.35), (1.3, -6.6, 1.2), (4.2, 3.75, 1.5))):
            topf(f"pf_{k}", (x, y, 0), s=s, seed=k + 3)
        # Aufzug
        st = T.mat("Edelstahl", "#b9c4cf")
        T.box("aufz_h", (1.8, 0.1, 2.5), T.mat("Kabine", "#d8c08a"), loc=(0, Y0 - 1.5, 1.2), line=0)
        for s in (-1, 1):
            T.box(f"aufz_s{s}", (0.1, 1.45, 2.5), T.mat("Kabine_d", "#c4a968"), loc=(s * 0.88, Y0 - 0.78, 1.2), line=0)
            T.box(f"aufz_r{s}", (0.14, 0.24, 2.32), st, loc=(s * 0.80, Y0 + 0.02, 1.14), line=0.007)
        T.box("aufz_d", (1.8, 1.5, 0.06), T.mat("L_kabine", "#fff6d8"), loc=(0, Y0 - 0.75, 2.42), line=0)
        T.box("aufz_b", (1.8, 1.5, 0.04), T.mat("Kabine_b", "#6a5a44"), loc=(0, Y0 - 0.75, -0.005), line=0)
        T.box("aufz_o", (1.74, 0.30, 0.17), st, loc=(0, Y0 + 0.02, 2.325), line=0.007)
        T.box("aufz_st", (1.6, 0.03, 0.06), T.mat("Alu", "#4a5262"), loc=(0, Y0 - 1.43, 0.95), line=0.004)
        T.box("aufz_k", (0.14, 0.04, 0.26), st, loc=(1.05, Y0 + 0.08, 1.15), line=0.005)
        T.cylinder("aufz_kn", 0.035, 0.03, T.mat("L_knopf", "#ffb03a"), loc=(1.05, Y0 + 0.105, 1.15), axis="Y", line=0.003)

    @staticmethod
    def beweglich():
        out = [chefsessel("sessel")]
        for k, (a, b) in enumerate((((X0, -0.9, 3.0), (X1, -2.6, 3.0)), ((X0, -3.2, 3.0), (X1, -4.9, 3.0)))):      # verschiebbar: sonst hängen sie vor Gesichtern
            e = T.empty(f"wimpel_{k}")
            KU.wimpel(f"wimpel_{k}", a, b, n=19, tief=0.2, parent=e)
            out.append(e)
        # Aufzugtüren
        for s, n in ((-1, "l"), (1, "r")):
            e = T.empty(f"lift_{n}", (s * 0.37, Y0 - 0.02, 0))
            T.box(f"lift_{n}_b", (0.74, 0.05, 2.22), T.mat("Edelstahl", "#b9c4cf"), loc=(0, 0, 1.12), parent=e, line=0.007)
            T.box(f"lift_{n}_s", (0.05, 0.055, 2.0), T.mat("Edelstahl_h", "#dfe7ee"), loc=(s * 0.1, 0, 1.12), parent=e, line=0)
            out.append(e)
        e = KU.tuerblatt("wc_tuer", (WC[1], YW, 0), 180, b=0.9, farbe="#3f86c8")
        KU.bild("wc_tuer_s", "wc", (0.46, 0.29), (0.45, 0.032, 1.55), rot=(90, 0, 180), parent=e)
        KU.bild("wc_tuer_s2", "wc", (0.46, 0.29), (0.45, -0.032, 1.55), parent=e)
        out.append(e)
        out.append(topf("pflanze", (0, 0, 0), s=0.95, seed=9, blaetter=8, traurig=0.55))
        # Stempel: Griff, Kissen, Farbe unten (Ursprung am Griff, Stempelfläche nach −Z)
        e = T.empty("stempel")
        T.ellipsoid("stempel_k", (0.085, 0.085, 0.085), T.mat("Mahagoni", "#7c3a24"), loc=(0, 0, 0.0), parent=e, line=0.005, segs=18, rings=10)
        T.cylinder("stempel_s", 0.022, 0.10, T.mat("Mahagoni", "#7c3a24"), loc=(0, 0, -0.07), parent=e, line=0.004)
        T.box("stempel_p", (0.24, 0.095, 0.045), T.mat("Mahagoni_h", "#94492e"), loc=(0, 0, -0.135), parent=e, line=0.005, bevel=0.008)
        T.box("stempel_f", (0.235, 0.09, 0.018), T.mat("Stempelrot", "#d4262c"), loc=(0, 0, -0.165), parent=e, line=0.003)
        out.append(e)
        # Stempel von vorn: Spiegelschrift auf der Fläche (−Y), Griff nach hinten (+Y); für den Schlag in die Kamera
        e = T.empty("stempel_v")
        T.ellipsoid("stempel_vk", (0.10, 0.10, 0.10), T.mat("Mahagoni", "#7c3a24"), loc=(0, 0.17, 0), parent=e, line=0.005, segs=18, rings=10)
        T.cylinder("stempel_vs", 0.026, 0.12, T.mat("Mahagoni", "#7c3a24"), loc=(0, 0.09, 0), parent=e, axis="Y", line=0.004)
        T.box("stempel_vp", (0.36, 0.055, 0.145), T.mat("Mahagoni_h", "#94492e"), loc=(0, 0.02, 0), parent=e, line=0.006, bevel=0.008)
        T.box("stempel_vf", (0.34, 0.022, 0.125), T.mat("Stempelrot", "#d4262c"), loc=(0, -0.014, 0), parent=e, line=0.003)
        KU.bild("stempel_vb", "gefeuert_spiegel", (0.335, 0.120), (0, -0.0265, 0), parent=e)
        out.append(e)
        out.append(abdruck("abdruck"))
        rnd = random.Random(12)
        for k in range(N_ZETTEL):
            e = T.empty(f"zettel_{k}")
            T.box(f"zettel_{k}_b", (0.21, 0.008, 0.29), T.mat("Papier", "#ffffff"), parent=e, line=0.004)
            for j in range(4):
                T.box(f"zettel_{k}_z{j}", (0.15 - 0.03 * (j % 2), 0.0095, 0.014), T.mat("Tinte", "#5a6a8a"), loc=(-0.01, 0, 0.09 - 0.05 * j), parent=e, line=0)
            out.append(e)
        for k in range(N_GELD):
            e = T.empty(f"geld_{k}")
            T.box(f"geld_{k}_b", (0.30, 0.006, 0.15), T.mat("Geld_r", "#76c47e"), parent=e, line=0.004)
            KU.bild(f"geld_{k}_v", "geld", (0.29, 0.145), (0, -0.0042, 0), parent=e)
            KU.bild(f"geld_{k}_h", "geld", (0.29, 0.145), (0, 0.0042, 0), rot=(90, 0, 180), parent=e)
            out.append(e)
        for k in range(N_PIZZA):
            e = T.empty(f"pizza_{k}")
            T.box(f"pizza_{k}_b", (0.42, 0.42, 0.05), T.mat("Pizzakarton", "#e2b074"), parent=e, line=0.006)
            KU.bild(f"pizza_{k}_o", "pizza", (0.40, 0.40), (0, 0, 0.0262), rot=(0, 0, 0), parent=e)
            out.append(e)
        for k in range(N_KONFETTI):
            e = T.empty(f"konfetti_{k}")
            g = rnd.uniform(0.05, 0.085)
            T.box(f"konfetti_{k}_b", (g, 0.006, g * 0.7), T.mat(f"Konf_{k % 5}", ("#ff5a5a", "#ffd34d", "#46c27a", "#4aa3ff", "#ff8ad0")[k % 5]), parent=e, line=0.002)
            out.append(e)
        for k in range(4):
            out.append(strohhut(f"hut_{k}", ("#3f8fe0", "#e8483f", "#46a86c", "#8a5cc2")[k]))
        for k in range(2):
            out.append(schwimmring(f"ring_{k}", ("#ff5a5a", "#ffb02e")[k]))
        return out


def abdruck(name, hs=1.06, el=54.0, breite=0.205, hoehe=0.0615):
    """Stempelabdruck GEFEUERT: wie ein echter Stempel von schräg oben (el Grad) auf die Stirn gedrückt, liegt auf der Kopfform.
    Ursprung = Kopfmitte, schaut nach −Y."""
    e = T.empty(name)
    bm = bmesh.new()
    uv = bm.loops.layers.uv.new("UVMap")
    ax = (0.135 * hs + 0.004, 0.1325 * hs + 0.004, 0.155 * hs + 0.004)
    w = math.radians(el)
    n_, u_ = (0.0, -math.cos(w), math.sin(w)), (0.0, math.sin(w), math.cos(w))      # Stempelrichtung, „oben“ auf dem Abdruck
    n, m = 18, 8

    def punkt(x, v):
        p = (x, v * u_[1], v * u_[2])                     # Strahl p + s * n_ trifft das Ellipsoid (vordere Lösung)
        A_ = sum((n_[i] / ax[i]) ** 2 for i in range(3))
        B_ = sum(p[i] * n_[i] / ax[i] ** 2 for i in range(3))
        C_ = sum((p[i] / ax[i]) ** 2 for i in range(3)) - 1
        s_ = (-B_ + math.sqrt(max(0.0, B_ * B_ - A_ * C_))) / A_
        return tuple(p[i] + s_ * n_[i] for i in range(3))
    gitter = [[bm.verts.new(punkt(breite * (k / n - 0.5), hoehe * (j / m - 0.5))) for k in range(n + 1)] for j in range(m + 1)]
    for j in range(m):
        for k in range(n):
            f = bm.faces.new((gitter[j][k], gitter[j][k + 1], gitter[j + 1][k + 1], gitter[j + 1][k]))
            for l, (u, v) in zip(f.loops, ((k / n, j / m), ((k + 1) / n, j / m), ((k + 1) / n, (j + 1) / m), (k / n, (j + 1) / m))):
                l[uv].uv = (u, v)
    T._obj(f"{name}_f", bm, T.mat("Bild_gefeuert", "#ffffff", tex=pfad.asset("gefeuert.png")), parent=e, smooth=True, line=0)
    return e


def strohhut(name, band):
    e = T.empty(name)
    s = T.mat("Stroh", "#f2cf78")
    T.ellipsoid(f"{name}_kr", (0.62, 0.62, 0.05), s, parent=e, line=0.006, segs=28, rings=8)
    T.cylinder(f"{name}_k", 0.165, 0.16, s, loc=(0, 0, 0.08), parent=e, line=0.006, r2=0.14)
    T.cylinder(f"{name}_b", 0.170, 0.05, T.mat(f"Band_{band}", band), loc=(0, 0, 0.045), parent=e, line=0.003)
    return e


def schwimmring(name, farbe):
    e = T.empty(name)
    T.torus(f"{name}_r", 0.30, 0.095, T.mat(f"Ring_{farbe}", farbe), parent=e, line=0.008, axis="Z", segs=36, rsegs=12)
    for k in range(6):
        a = math.radians(60 * k)
        T.ellipsoid(f"{name}_p{k}", (0.09, 0.09, 0.05), T.mat("Weiss", "#f6f5f0"), loc=(0.34 * math.cos(a), 0.34 * math.sin(a), 0.082), parent=e, line=0, segs=12, rings=6)
    return e
