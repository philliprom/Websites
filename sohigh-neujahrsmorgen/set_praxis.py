"""Set „praxis“ für SO HIGH · Staffel 2, Folge 1 „Der Tierarzt“: drei Orte in einer Szene (weit auseinander).

1. Wartezimmer mit Anmeldung (um den Ursprung): Stuhlreihe an der Nordwand (Blick −Y): Typ, Dackel (steht auf dem
   Stuhl), du, Oma mit Katzenbox, ein freier Stuhl. Poster „Geimpft?“, „Zeckenhalsband: hält 6 Monate“, Schild „Bitte
   Hunde anleinen!“, Wassernapf, Tierwaage, Halsband-Ständer. Theke „Anmeldung“ im Osten (die Frau dahinter schaut
   nach −X), Tür „Behandlung“ in der Nordwand.
2. Behandlungszimmer (um BZ = (20, 0)): Edelstahltisch, Poster ZECKEN! FLÖHE! WÜRMER!, Schrank mit Leckerli-Glas,
   Tür im Westen (dort kommt Dr. Krause herein).
3. Draußen (um AUSSEN = (0, −60)): Hausfront mit Glastür, Praxisschild „Dr. Krause / TIERARZT“; auf „TIER“ liegt
   Schnee (beweglich, rutscht am Schluss ab), Gehweg mit Schnee, Laterne, Nachbarhäuser.

Koordinaten: rot 0 schaut nach −Y. Sitzende Figuren stehen mit der Wurzel in der Stuhlmitte (Sitz 0,46 hoch).
"""
import math
import os
import random

import props as P
import toon as T

HERE = os.path.dirname(os.path.abspath(__file__))
H = 2.7
# ------------------------------------------------------------------ 1. Wartezimmer und Anmeldung
WX, WY = (-3.4, 3.4), (-2.6, 2.6)
SITZ_Z = 0.46
STUHL_Y = 2.2
STUHL_X = (-2.0, -1.34, -0.67, 0.0, 0.67)
TYP_PLATZ = (STUHL_X[0], STUHL_Y)
HUND_STUHL = (STUHL_X[1], STUHL_Y + 0.08, SITZ_Z + 0.025)    # Dackel steht auf dem Stuhl neben dir
GAMER_PLATZ = (STUHL_X[2], STUHL_Y)
OMA_PLATZ = (STUHL_X[3], STUHL_Y)
BOX_SCHOSS = (STUHL_X[3], STUHL_Y - 0.2, 0.56)               # Katzenbox auf Omas Schoß (Mitte der Unterseite)
THEKE = (2.35, 0.3)                                           # Mitte der Theke (lang in Y)
MON_DY = -0.62          # Monitor seitlich (−Y), damit ihr Gesicht frei bleibt
THEKE_Z = 1.08
EMPFANG_POS = (2.98, 0.3)                                     # hinter der Theke, Blick −X (rot −90)
KUNDE_POS = (1.72, 0.3)                                       # vor der Theke, Blick +X (rot 90)
TUER_BEH = (1.55, WY[1])                                      # Tür „Behandlung“ in der Nordwand (Mitte unten)
EINGANG = (-2.55, WY[0])
VERSTECK = (0.0, -80.0, -40.0)

# ------------------------------------------------------------------ 2. Behandlungszimmer
BZ = (20.0, 0.0)
BX_, BY_ = (BZ[0] - 3.0, BZ[0] + 3.0), (-2.4, 2.4)
TISCH = (BZ[0] + 0.2, 0.45)                                   # Edelstahltisch (lang in X), Platte 0,88 hoch
TISCH_Z = 0.88
POSTER_BZ = [(BZ[0] - 0.8, "poster_zecken.png"), (BZ[0], "poster_floehe.png"), (BZ[0] + 0.8, "poster_wuermer.png")]
POSTER_Z = 1.72
GLAS = (BX_[1] - 0.32, 0.25, 0.92)                            # Leckerli-Glas auf dem Schrank an der Ostwand
BZ_TUER = (BX_[0], -0.6)                                      # Tür in der Westwand (Mitte), öffnet nach innen

# ------------------------------------------------------------------ 3. Draußen
AUSSEN = (0.0, -60.0)
FASSADE_Y = AUSSEN[1] + 2.0                                   # Vorderseite der Hausfront (zeigt nach −Y)
SCHILD = (AUSSEN[0] - 1.05, FASSADE_Y - 0.035, 2.45)          # Mitte des Praxisschilds
SCHILD_GR = (1.4, 0.62)
TUER_A = (AUSSEN[0] + 0.75, FASSADE_Y)                        # Haustür (Mitte unten)
# Schnee auf „TIER“: Bereich im Schild (Anteil der Breite 0,16…0,53, untere Zeile)
SCHNEE_TIER = (SCHILD[0] - 0.7 + 0.385 * 1.4, SCHILD[1] - 0.05, SCHILD[2] - 0.15)   # deckt Pfote+TIER, „ARZT“ frei


def _wandbild(name, datei, size, loc, rot=(90, 0, 0), rahmen=None, tiefe=0.012):
    """Bild an der Wand (Fläche mit Textur), dahinter optional ein Rahmen."""
    m = T.mat(f"Tex_{datei}", "#ffffff", tex=os.path.join(HERE, "assets", datei))
    T.plane(name, size, m, loc=loc, rot=rot)
    if rahmen:
        rz = math.radians(rot[2])
        nx, ny = math.sin(rz), -math.cos(rz)     # Normale der Fläche (zeigt zum Betrachter)
        o = T.box(f"{name}_rahmen", (size[0] + 0.04, tiefe, size[1] + 0.04), T.mat(f"Rahmen_{rahmen}", rahmen),
                  loc=(loc[0] - nx * (tiefe / 2 + 0.002), loc[1] - ny * (tiefe / 2 + 0.002), loc[2]), line=0.003)
        o.rotation_euler[2] = rz


def _stuhl(name, x, y, rot=0.0, farbe="#2f8f86"):
    """Wartezimmerstuhl: Schalensitz aus Kunststoff auf Metallbeinen, Lehne hinten (Blick rot)."""
    st = T.empty(name, (x, y, 0))
    st.rotation_euler[2] = math.radians(rot)
    sm = T.mat(f"Stuhl_{farbe}", farbe)
    met = T.mat("Stuhl_metall", "#9aa0a8")
    T.box(f"{name}_sitz", (0.46, 0.44, 0.06), sm, loc=(0, 0, SITZ_Z - 0.01), parent=st, line=0.004, bevel=0.025)
    o = T.box(f"{name}_lehne", (0.46, 0.05, 0.44), sm, loc=(0, 0.21, SITZ_Z + 0.27), parent=st, line=0.004, bevel=0.025)
    o.rotation_euler[0] = math.radians(-8)
    for j, (a, b) in enumerate(((-0.19, -0.17), (0.19, -0.17), (-0.19, 0.17), (0.19, 0.17))):
        T.cylinder(f"{name}_bein_{j}", 0.014, SITZ_Z - 0.04, met, loc=(a, b, (SITZ_Z - 0.04) / 2), parent=st, line=0.002,
                   segs=8)
    return st


def _pflanze(name, loc, h=1.3):
    topf = T.mat("Topf_terra", "#c0673a")
    blatt = T.mat("Blatt_gruen", "#3f8a4a")
    blatt2 = T.mat("Blatt_hell", "#5aa65e")
    T.cylinder(f"{name}_topf", 0.2, 0.36, topf, loc=(loc[0], loc[1], 0.18), line=0.004, segs=20, r2=0.24)
    T.cylinder(f"{name}_stamm", 0.025, h * 0.6, T.mat("Stamm", "#6a4a2a"), loc=(loc[0], loc[1], 0.36 + h * 0.3),
               line=0.002, segs=8)
    rnd = random.Random(len(name))
    for k in range(9):
        a = k * 2.4
        r = 0.18 + 0.1 * rnd.random()
        z = 0.36 + h * (0.45 + 0.5 * rnd.random())
        T.ellipsoid(f"{name}_blatt_{k}", (0.32, 0.22, 0.2), blatt if k % 2 else blatt2,
                    loc=(loc[0] + r * math.cos(a), loc[1] + r * math.sin(a), z), line=0.004)


def wartezimmer():
    wand = T.mat("W_wand", "#d6ece4")
    sockel = T.mat("W_sockel", "#8fc7bd")
    x0, x1 = WX
    y0, y1 = WY
    # Boden: helle Linoleumfliesen
    a, b = T.mat("W_fliese_a", "#e3e6e8"), T.mat("W_fliese_b", "#cfd5d9")
    n = 0
    for i in range(int((x1 - x0) / 0.6) + 1):
        for j in range(int((y1 - y0) / 0.6) + 1):
            T.box(f"w_fliese_{n}", (0.6, 0.6, 0.06), a if (i + j) % 2 == 0 else b,
                  loc=(x0 + 0.3 + i * 0.6, y0 + 0.3 + j * 0.6, -0.03), line=0)
            n += 1
    T.box("w_decke", (x1 - x0 + 0.4, y1 - y0 + 0.4, 0.1), T.mat("W_decke", "#f6f6f2"), loc=(0, 0, H + 0.05), line=0)
    for k, (x, y) in enumerate(((-1.6, 0.6), (1.4, 0.6), (-1.6, -1.4), (1.4, -1.4))):
        T.box(f"w_lampe_{k}", (1.2, 0.3, 0.05), T.mat("W_lampe", "#fffdf2"), loc=(x, y, H - 0.025), line=0.004)
    # Wände (Nordwand mit Türöffnung „Behandlung“, Südwand mit Eingang)
    tx = TUER_BEH[0]
    T.box("w_wand_n_l", (tx - 0.5 - x0, 0.1, H), wand, loc=((x0 + tx - 0.5) / 2, y1 + 0.05, H / 2), line=0)
    T.box("w_wand_n_r", (x1 - tx - 0.5, 0.1, H), wand, loc=((tx + 0.5 + x1) / 2, y1 + 0.05, H / 2), line=0)
    T.box("w_wand_n_o", (1.0, 0.1, H - 2.1), wand, loc=(tx, y1 + 0.05, (H + 2.1) / 2), line=0)
    ex = EINGANG[0]
    T.box("w_wand_s_l", (ex - 0.55 - x0, 0.1, H), wand, loc=((x0 + ex - 0.55) / 2, y0 - 0.05, H / 2), line=0)
    T.box("w_wand_s_r", (x1 - ex - 0.55, 0.1, H), wand, loc=((ex + 0.55 + x1) / 2, y0 - 0.05, H / 2), line=0)
    T.box("w_wand_s_o", (1.1, 0.1, H - 2.15), wand, loc=(ex, y0 - 0.05, (H + 2.15) / 2), line=0)
    T.box("w_wand_w", (0.1, y1 - y0, H), wand, loc=(x0 - 0.05, 0, H / 2), line=0)
    T.box("w_wand_o", (0.1, y1 - y0, H), wand, loc=(x1 + 0.05, 0, H / 2), line=0)
    for nm, sz, lc in (("n_l", (tx - 0.5 - x0, 0.02, 0.12), ((x0 + tx - 0.5) / 2, y1 - 0.01, 0.06)),
                       ("n_r", (x1 - tx - 0.5, 0.02, 0.12), ((tx + 0.5 + x1) / 2, y1 - 0.01, 0.06)),
                       ("w", (0.02, y1 - y0, 0.12), (x0 + 0.01, 0, 0.06)), ("o", (0.02, y1 - y0, 0.12), (x1 - 0.01, 0, 0.06))):
        T.box(f"w_sockel_{nm}", sz, sockel, loc=lc, line=0)
    # Türrahmen „Behandlung“ (Tür selbst beweglich), Schild darüber
    rahmen = T.mat("W_rahmen", "#f2f2ee")
    for sx in (-1, 1):
        T.box(f"w_tuerrahmen_{sx}", (0.07, 0.14, 2.12), rahmen, loc=(tx + sx * 0.5, y1, 1.06), line=0.003)
    T.box("w_tuerrahmen_o", (1.07, 0.14, 0.07), rahmen, loc=(tx, y1, 2.12), line=0.003)
    _wandbild("w_schild_beh", "tuer_behandlung.png", (0.62, 0.19), (tx, y1 - 0.012, 2.36))
    # Eingangstür (Glas, zu) mit Schnee dahinter
    T.box("w_eingang_glas", (1.0, 0.04, 2.1), T.mat("W_glas", "#dcefff"), loc=(ex, y0 - 0.03, 1.05), line=0)
    for sx in (-1, 1):
        T.box(f"w_eingang_rahmen_{sx}", (0.06, 0.1, 2.15), T.mat("W_alu", "#7a828c"), loc=(ex + sx * 0.52, y0 - 0.03,
                                                                                         1.075), line=0.003)
    # Stuhlreihe an der Nordwand, Tischchen mit Zeitschriften rechts
    for k, x in enumerate(STUHL_X):
        _stuhl(f"w_stuhl_{k}", x, STUHL_Y, 0.0)
    _stuhl("w_stuhl_w", x0 + 0.35, 0.9, -90.0)
    _stuhl("w_stuhl_w2", x0 + 0.35, 0.22, -90.0)
    T.box("w_tischchen", (0.5, 0.4, 0.04), T.mat("W_holz", "#c79a64"), loc=(1.15, STUHL_Y + 0.02, 0.5), line=0.004)
    T.cylinder("w_tischchen_bein", 0.03, 0.48, T.mat("Stuhl_metall", "#9aa0a8"), loc=(1.15, STUHL_Y + 0.02, 0.24),
               line=0.002, segs=8)
    for k, c in enumerate(("#e85a4f", "#4f8fe8", "#f0c64a")):
        o = T.box(f"w_zeitschrift_{k}", (0.21, 0.28, 0.012), T.mat(f"W_heft_{k}", c),
                  loc=(1.08 + 0.06 * k, STUHL_Y + 0.0 + 0.03 * k, 0.527 + 0.013 * k), line=0.002)
        o.rotation_euler[2] = math.radians(-12 + 14 * k)
    # Poster und Schilder an der Nordwand (über den Stühlen)
    _wandbild("w_poster_impfen", "poster_impfen.png", (0.56, 0.78), (-1.0, y1 - 0.012, 1.62), rahmen="#f4f4f0")
    _wandbild("w_poster_halsband", "poster_halsband.png", (0.48, 0.67), (0.35, y1 - 0.012, 1.62), rahmen="#f4f4f0")
    _wandbild("w_schild_anleinen", "schild_anleinen.png", (0.5, 0.33), (-2.4, y1 - 0.012, 1.62))
    # Westwand: Garderobe mit Leinen
    T.box("w_garderobe", (0.06, 0.9, 0.06), T.mat("W_holz", "#c79a64"), loc=(x0 + 0.04, -1.3, 1.65), line=0.003)
    for k, c in enumerate(("#d8343f", "#2f5fb8", "#f0a020")):
        y = -1.6 + 0.3 * k
        T.cylinder(f"w_haken_{k}", 0.012, 0.08, T.mat("Stuhl_metall", "#9aa0a8"), loc=(x0 + 0.09, y, 1.65),
                   line=0, axis="X", segs=8)
        P._stab(f"w_leine_{k}", (x0 + 0.12, y, 1.64), (x0 + 0.1, y + 0.05, 1.05), 0.012, T.mat(f"Leine_{c}", c),
                None, 0)
    # Wassernapf, Pflanzen, Tierwaage
    T.cylinder("w_napf", 0.15, 0.07, T.mat("Napf_blau", "#3f7fd0"), loc=(-2.65, 1.55, 0.035), line=0.003, segs=24,
               r2=0.12)
    T.cylinder("w_napf_wasser", 0.12, 0.01, T.mat("Wasser", "#bfe4ff"), loc=(-2.65, 1.55, 0.066), line=0, segs=24)
    _pflanze("w_pflanze", (x0 + 0.35, STUHL_Y + 0.05))
    _pflanze("w_pflanze2", (x1 - 0.35, -2.1), h=1.1)
    T.box("w_waage", (0.7, 0.5, 0.07), T.mat("W_waage", "#3a3f48"), loc=(0.9, -1.25, 0.035), line=0.004, bevel=0.01)
    T.box("w_waage_matte", (0.62, 0.42, 0.01), T.mat("W_waage_matte", "#5a6270"), loc=(0.9, -1.25, 0.075), line=0)
    T.cylinder("w_waage_saeule", 0.025, 0.9, T.mat("Stuhl_metall", "#9aa0a8"), loc=(0.9, -1.0 + 0.0, 0.5), line=0.002,
               segs=8)
    T.box("w_waage_display", (0.26, 0.06, 0.16), T.mat("W_waage", "#3a3f48"), loc=(0.9, -1.0, 0.98), line=0.004,
          bevel=0.01)
    T.box("w_waage_zahl", (0.2, 0.01, 0.08), T.mat("W_display", "#7df0a0"), loc=(0.9, -1.032, 0.99), line=0)
    # Halsband-Ständer neben dem Poster (Ware zum Verkauf)
    st = T.mat("Stuhl_metall", "#9aa0a8")
    T.cylinder("w_halsstaender", 0.015, 1.5, st, loc=(0.9, STUHL_Y + 0.15, 0.75), line=0.002, segs=8)
    T.box("w_halsstaender_quer", (0.5, 0.02, 0.02), st, loc=(0.9, STUHL_Y + 0.15, 1.45), line=0.002)
    for k, c in enumerate(("#d8343f", "#2f5fb8", "#f0a020", "#3f9a4a")):
        o = T.torus(f"w_halsband_{k}", 0.07, 0.012, T.mat(f"Halsband_{c}", c), loc=(0.72 + 0.12 * k, STUHL_Y + 0.13,
                                                                                    1.36), axis="Y", segs=20, rsegs=6)
    T.cylinder("w_halsstaender_fuss", 0.18, 0.02, st, loc=(0.9, STUHL_Y + 0.15, 0.01), line=0.002, segs=16)
    # Theke „Anmeldung“ (lang in Y), Computer, Klingel, Schale mit Leckerli, Ablage hinten
    tx_, ty_ = THEKE
    md_ = ty_ + MON_DY
    T.box("w_theke", (0.62, 2.0, THEKE_Z), T.mat("W_theke", "#2f8f86"), loc=(tx_, ty_, THEKE_Z / 2), line=0.008)
    T.box("w_theke_front", (0.02, 1.9, 0.5), T.mat("W_theke_holz", "#d9b07a"), loc=(tx_ - 0.32, ty_, 0.62), line=0.003)
    T.box("w_thekenplatte", (0.72, 2.1, 0.05), T.mat("W_platte", "#f4efe6"), loc=(tx_, ty_, THEKE_Z + 0.025),
          line=0.006)
    T.box("w_schreibtisch", (0.6, 2.0, 0.04), T.mat("W_platte", "#f4efe6"), loc=(tx_ + 0.6, ty_, 0.76), line=0.004)
    mon = T.mat("W_monitor", "#23262c")
    o = T.box("w_monitor", (0.06, 0.52, 0.34), mon, loc=(tx_ + 0.05, md_, THEKE_Z + 0.27), line=0.004,
              bevel=0.01)
    T.box("w_monitor_bild", (0.01, 0.46, 0.28), T.mat("W_monitor_bild", "#bfe0ff"), loc=(tx_ + 0.085, md_,
                                                                                         THEKE_Z + 0.27), line=0)
    T.cylinder("w_monitor_fuss", 0.02, 0.12, mon, loc=(tx_ + 0.07, md_, THEKE_Z + 0.08), line=0.002, segs=8)
    T.box("w_tastatur", (0.16, 0.42, 0.02), T.mat("W_tastatur", "#e8e8e8"), loc=(tx_ + 0.22, ty_ - 0.12, THEKE_Z + 0.06),
          line=0.002)
    T.cylinder("w_klingel", 0.045, 0.04, T.mat("W_gold", "#d9b43a"), loc=(tx_ - 0.22, ty_ + 0.55, THEKE_Z + 0.07),
               line=0.003, segs=16, r2=0.02)
    T.cylinder("w_schale", 0.12, 0.06, T.mat("W_schale", "#f0f0ea"), loc=(tx_ - 0.18, ty_ + 0.2, THEKE_Z + 0.08),
               line=0.003, segs=20, r2=0.09)
    for k in range(5):
        _knochen(f"w_schale_knochen_{k}", (tx_ - 0.2 + 0.03 * (k % 3), ty_ + 0.17 + 0.03 * k, THEKE_Z + 0.115),
                 rot=(0, 0, 40 * k), s=0.8)
    _wandbild("w_schild_anmeldung", "schild_anmeldung.png", (1.1, 0.24), (x1 - 0.012, ty_, 2.2), rot=(90, 0, -90))
    for k, z in enumerate((1.2, 1.6)):
        T.box(f"w_regal_{k}", (0.32, 1.6, 0.03), T.mat("W_holz", "#c79a64"), loc=(x1 - 0.16, ty_, z), line=0.003)
    farben = ["#e64545", "#f2b134", "#3f8fe0", "#45b864", "#9b5bd6", "#f07ab0"]
    for k in range(9):   # Futtersäcke und Dosen im Regal
        c = farben[k % 6]
        z = 1.2 if k < 5 else 1.6
        y = ty_ - 0.65 + 0.3 * (k if k < 5 else k - 5)
        T.box(f"w_ware_{k}", (0.2, 0.22, 0.3), T.mat(f"W_ware_{c}", c), loc=(x1 - 0.17, y, z + 0.165), line=0.003,
              bevel=0.02)
    T.cylinder("w_uhr", 0.17, 0.04, T.mat("W_uhr", "#fbfbf6"), loc=(-0.3, y1 - 0.02, 2.3), line=0.005, axis="Y")


def _knochen(name, loc, rot=(0, 0, 0), s=1.0, parent=None):
    """Leckerli in Knochenform (Mitte = Drehpunkt, lang in X)."""
    m = T.mat("Leckerli_braun", "#b8763e")
    piv = T.empty(name, loc, parent)
    piv.rotation_euler = tuple(math.radians(v) for v in rot)
    T.cylinder(f"{name}_mitte", 0.012 * s, 0.07 * s, m, parent=piv, line=0.002, axis="X", segs=10)
    for sx in (-1, 1):
        for sy in (-1, 1):
            T.ellipsoid(f"{name}_ende_{sx}_{sy}", (0.026 * s, 0.026 * s, 0.024 * s), m,
                        loc=(sx * 0.037 * s, sy * 0.011 * s, 0), parent=piv, line=0.002, segs=10, rings=6)
    return piv


def behandlung():
    bx, by = BZ
    x0, x1 = BX_
    y0, y1 = BY_
    wand = T.mat("B_wand", "#dfe9ef")
    fliese = T.mat("B_fliese", "#f2f6f8")
    a, b = T.mat("B_boden_a", "#c9d3da"), T.mat("B_boden_b", "#b9c4cc")
    n = 0
    for i in range(int((x1 - x0) / 0.6) + 1):
        for j in range(int((y1 - y0) / 0.6) + 1):
            T.box(f"b_fliese_{n}", (0.6, 0.6, 0.06), a if (i + j) % 2 == 0 else b,
                  loc=(x0 + 0.3 + i * 0.6, y0 + 0.3 + j * 0.6, -0.03), line=0)
            n += 1
    T.box("b_decke", (x1 - x0 + 0.4, y1 - y0 + 0.4, 0.1), T.mat("W_decke", "#f6f6f2"), loc=(bx, by, H + 0.05), line=0)
    T.box("b_wand_n", (x1 - x0, 0.1, H), wand, loc=(bx, y1 + 0.05, H / 2), line=0)
    T.box("b_wand_s", (x1 - x0, 0.1, H), wand, loc=(bx, y0 - 0.05, H / 2), line=0)
    T.box("b_wand_o", (0.1, y1 - y0, H), wand, loc=(x1 + 0.05, by, H / 2), line=0)
    ty = BZ_TUER[1]
    T.box("b_wand_w_s", (0.1, ty - 0.5 - y0, H), wand, loc=(x0 - 0.05, (y0 + ty - 0.5) / 2, H / 2), line=0)
    T.box("b_wand_w_n", (0.1, y1 - ty - 0.5, H), wand, loc=(x0 - 0.05, (ty + 0.5 + y1) / 2, H / 2), line=0)
    T.box("b_wand_w_o", (0.1, 1.0, H - 2.1), wand, loc=(x0 - 0.05, ty, (H + 2.1) / 2), line=0)
    T.box("b_flur", (0.1, 2.0, H), T.mat("B_flur", "#c7d6cf"), loc=(x0 - 1.4, ty, H / 2), line=0)   # hinter der Tür
    for sy in (-1, 1):
        T.box(f"b_tuerrahmen_{sy}", (0.14, 0.07, 2.12), T.mat("W_rahmen", "#f2f2ee"), loc=(x0, ty + sy * 0.5, 1.06),
              line=0.003)
    T.box("b_tuerrahmen_o", (0.14, 1.07, 0.07), T.mat("W_rahmen", "#f2f2ee"), loc=(x0, ty, 2.12), line=0.003)
    # Fliesenspiegel an der Ostwand (über dem Schrank)
    T.box("b_fliesen_o", (0.02, 2.4, 0.7), fliese, loc=(x1 - 0.01, 0.4, 1.3), line=0)
    for k in range(9):
        T.box(f"b_fuge_o_{k}", (0.025, 0.006, 0.7), T.mat("B_fuge", "#c9d3da"), loc=(x1 - 0.012, -0.8 + 0.3 * k, 1.3),
              line=0)
    # Edelstahl-Behandlungstisch auf einer Säule
    stahl = T.mat("B_stahl", "#c9d0d6")
    stahl_d = T.mat("B_stahl_dunkel", "#8d969e")
    tx, ty_ = TISCH
    T.box("b_tischplatte", (1.25, 0.62, 0.05), stahl, loc=(tx, ty_, TISCH_Z - 0.025), line=0.006, bevel=0.012)
    T.box("b_tischrand", (1.27, 0.64, 0.02), stahl_d, loc=(tx, ty_, TISCH_Z - 0.06), line=0.003)
    T.cylinder("b_tischsaeule", 0.08, TISCH_Z - 0.1, stahl_d, loc=(tx, ty_, (TISCH_Z - 0.1) / 2 + 0.04), line=0.004,
               segs=16)
    T.box("b_tischfuss", (0.7, 0.45, 0.05), stahl_d, loc=(tx, ty_, 0.025), line=0.004, bevel=0.01)
    T.box("b_tischmatte", (0.6, 0.45, 0.012), T.mat("B_matte", "#5fb3a8"), loc=(tx + 0.25, ty_, TISCH_Z + 0.006),
          line=0.002)
    # Lampe darüber
    T.cylinder("b_lampe", 0.28, 0.08, T.mat("B_lampe", "#fbfaf2"), loc=(tx, ty_, H - 0.32), line=0.005, segs=24, r2=0.2)
    T.cylinder("b_lampenarm", 0.02, 0.3, stahl_d, loc=(tx, ty_, H - 0.14), line=0.002, segs=8)
    # Schrank an der Ostwand mit Spüle, Leckerli-Glas, Handschuhen
    T.box("b_schrank", (0.6, 2.2, 0.88), T.mat("B_schrank", "#f4f4f0"), loc=(x1 - 0.3, 0.4, 0.44), line=0.006)
    T.box("b_schrankplatte", (0.64, 2.24, 0.04), T.mat("B_platte", "#5c6670"), loc=(x1 - 0.32, 0.4, 0.9), line=0.004)
    for k in range(4):
        T.box(f"b_schranktuer_{k}", (0.01, 0.5, 0.7), T.mat("B_tuer", "#e6e8ea"), loc=(x1 - 0.605, -0.4 + 0.55 * k,
                                                                                     0.44), line=0.003)
        T.box(f"b_griff_{k}", (0.02, 0.12, 0.02), stahl_d, loc=(x1 - 0.62, -0.4 + 0.55 * k + 0.16, 0.7), line=0.002)
    T.box("b_spuele", (0.4, 0.5, 0.02), stahl, loc=(x1 - 0.32, 1.15, 0.915), line=0.003)
    T.cylinder("b_hahn", 0.015, 0.3, stahl, loc=(x1 - 0.12, 1.15, 1.05), line=0.002, segs=8)
    gx, gy, gz = GLAS
    T.cylinder("b_glas", 0.11, 0.3, T.mat("B_glas", "#dcecf2"), loc=(gx, gy, gz + 0.15), line=0.004, segs=24)
    T.cylinder("b_glas_deckel", 0.115, 0.05, T.mat("B_deckel", "#d8343f"), loc=(gx, gy, gz + 0.325), line=0.004,
               segs=24)
    T.cylinder("b_glas_knauf", 0.03, 0.03, T.mat("B_deckel", "#d8343f"), loc=(gx, gy, gz + 0.365), line=0.003, segs=12)
    m = T.mat("Tex_glas_leckerli.png", "#ffffff", tex=os.path.join(HERE, "assets", "glas_leckerli.png"))
    T.plane("b_glas_etikett", (0.2, 0.1), m, loc=(gx - 0.112, gy, gz + 0.14), rot=(90, 0, -90))
    for k in range(6):   # Knochen oben im Glas (durch den Deckelrand zu sehen)
        _knochen(f"b_glas_knochen_{k}", (gx - 0.04 + 0.03 * (k % 3), gy - 0.03 + 0.03 * (k // 3), gz + 0.27),
                 rot=(0, 15 * k, 50 * k), s=0.9)
    T.box("b_handschuhe", (0.14, 0.24, 0.1), T.mat("B_karton", "#7fb2e6"), loc=(gx, gy + 0.45, gz + 0.05), line=0.003)
    # Poster an der Nordwand: ZECKEN! FLÖHE! WÜRMER!
    for k, (x, datei) in enumerate(POSTER_BZ):
        _wandbild(f"b_poster_{k}", datei, (0.6, 0.84), (x, y1 - 0.012, POSTER_Z), rahmen="#f4f4f0")
    # Westwand: Waage-Tabelle, Haken mit Kittel; Südwand: Röntgen-Leuchtkasten
    T.box("b_leuchtkasten", (1.0, 0.04, 0.6), T.mat("B_leucht", "#eaf4ff"), loc=(bx + 0.6, y0 + 0.03, 1.6), line=0.004)
    T.box("b_hocker", (0.36, 0.36, 0.05), T.mat("B_hocker", "#2f8f86"), loc=(bx - 1.3, 1.6, 0.55), line=0.004,
          bevel=0.02)
    T.cylinder("b_hocker_saeule", 0.03, 0.5, stahl_d, loc=(bx - 1.3, 1.6, 0.27), line=0.002, segs=8)
    _pflanze("b_pflanze", (x0 + 0.35, y1 - 0.35), h=1.0)


def aussen():
    ax, ay = AUSSEN
    fy = FASSADE_Y
    putz = T.mat("A_putz", "#efe1c9")
    sockel = T.mat("A_sockel", "#8f8a84")
    schnee = T.mat("A_schnee", "#f6f9fc")
    schnee_s = T.mat("A_schnee_schatten", "#dde7f2")
    # Hausfront der Praxis (x −4…4) und Nachbarhäuser
    T.box("a_fassade", (8.0, 0.3, 7.0), putz, loc=(ax, fy + 0.15, 3.5), line=0.006)
    T.box("a_sockel", (8.02, 0.34, 0.5), sockel, loc=(ax, fy + 0.15, 0.25), line=0.004)
    for k, (x, c, hgt) in enumerate(((-7.0, "#c9d9e8", 8.0), (7.0, "#e8c9c0", 7.5), (-11.6, "#d8e3c4", 7.0),
                                     (11.6, "#d6cfe8", 8.0))):
        T.box(f"a_nachbar_{k}", (5.98, 0.3, hgt), T.mat(f"A_nachbar_{k}", c), loc=(ax + x, fy + 0.45, hgt / 2),
              line=0.006)
        for j in range(2):
            for i in range(2):
                T.box(f"a_nachbarfenster_{k}_{j}_{i}", (1.1, 0.06, 1.3), T.mat("A_fenster", "#6f8fae"),
                      loc=(ax + x - 1.4 + 2.8 * i, fy + 0.29, 1.6 + 2.8 * j), line=0.004)
                T.box(f"a_nachbarbank_{k}_{j}_{i}", (1.3, 0.2, 0.08), schnee,
                      loc=(ax + x - 1.4 + 2.8 * i, fy + 0.2, 0.92 + 2.8 * j), line=0.003)
    # Fenster der Praxis (mit Jalousien) und Fensterbänke mit Schnee
    for k, x in enumerate((-2.9, 2.6)):
        T.box(f"a_fenster_{k}", (1.5, 0.06, 1.5), T.mat("A_jalousie", "#e7ebee"), loc=(ax + x, fy - 0.01, 1.85),
              line=0.004)
        for j in range(7):
            T.box(f"a_lamelle_{k}_{j}", (1.44, 0.065, 0.012), T.mat("A_lamelle", "#c9d0d6"),
                  loc=(ax + x, fy - 0.02, 1.2 + 0.2 * j), line=0)
        T.box(f"a_fensterrahmen_{k}", (1.62, 0.08, 1.62), T.mat("A_rahmen", "#f6f6f2"), loc=(ax + x, fy + 0.02, 1.85),
              line=0.004)
        T.box(f"a_fensterbank_{k}", (1.7, 0.22, 0.06), sockel, loc=(ax + x, fy - 0.1, 1.06), line=0.003)
        T.ellipsoid(f"a_bankschnee_{k}", (1.72, 0.26, 0.12), schnee, loc=(ax + x, fy - 0.1, 1.1), line=0.004)
    for k, x in enumerate((-2.9, 2.6, 0.75)):
        T.box(f"a_fenster_oben_{k}", (1.3, 0.06, 1.4), T.mat("A_fenster", "#6f8fae"), loc=(ax + x, fy - 0.01, 4.6),
              line=0.004)
        T.box(f"a_fensterbank_oben_{k}", (1.45, 0.2, 0.06), sockel, loc=(ax + x, fy - 0.1, 3.88), line=0.003)
        T.ellipsoid(f"a_bankschnee_oben_{k}", (1.46, 0.24, 0.1), schnee, loc=(ax + x, fy - 0.1, 3.92), line=0.004)
    # Haustür aus Glas mit Vordach (Schnee drauf); die Tür selbst ist beweglich
    tx = TUER_A[0]
    T.box("a_tuerrahmen", (1.36, 0.12, 2.42), T.mat("A_alu", "#5c636c"), loc=(tx, fy - 0.02, 1.21), line=0.004)
    T.box("a_tuer_dunkel", (1.2, 0.1, 2.3), T.mat("A_innen", "#3c4652"), loc=(tx, fy + 0.02, 1.15), line=0)
    T.box("a_vordach", (1.9, 0.9, 0.1), T.mat("A_vordach", "#4a5561"), loc=(tx, fy - 0.45, 2.7), line=0.005)
    T.ellipsoid("a_vordach_schnee", (1.95, 0.95, 0.2), schnee, loc=(tx, fy - 0.45, 2.78), line=0.005)
    T.box("a_stufe", (1.8, 0.5, 0.14), sockel, loc=(tx, fy - 0.25, 0.07), line=0.004)
    T.ellipsoid("a_stufe_schnee", (1.7, 0.4, 0.08), schnee, loc=(tx - 0.1, fy - 0.3, 0.15), line=0.003)
    # Praxisschild (Textur) auf einer Platte, Schneekappe oben
    sx_, sy_, sz_ = SCHILD
    w, hh = SCHILD_GR
    T.box("a_schildplatte", (w + 0.08, 0.04, hh + 0.08), T.mat("A_schildplatte", "#2b7f86"), loc=(sx_, sy_ + 0.03, sz_),
          line=0.005)
    m = T.mat("Tex_praxis_schild.png", "#ffffff", tex=os.path.join(HERE, "assets", "praxis_schild.png"))
    T.plane("a_schild", (w, hh), m, loc=(sx_, sy_, sz_))
    T.ellipsoid("a_schild_schneekappe", (w + 0.16, 0.16, 0.13), schnee, loc=(sx_, sy_ + 0.02, sz_ + hh / 2 + 0.05),
                line=0.004)
    # Gehweg mit Schnee, Bordstein, Straße
    T.box("a_gehweg", (40.0, 4.2, 0.12), schnee, loc=(ax, fy - 2.1, -0.06), line=0)
    for k in range(14):   # Fußspuren zur Tür
        x = tx - 0.2 + (0.12 if k % 2 else -0.12) - 0.03 * k
        T.ellipsoid(f"a_spur_{k}", (0.13, 0.3, 0.02), schnee_s, loc=(ax + x - 0.5 + 0.06 * k, fy - 0.8 - 0.4 * k, 0.0),
                    line=0)
    T.box("a_bord", (40.0, 0.2, 0.16), sockel, loc=(ax, fy - 4.25, 0.02), line=0.003)
    T.box("a_strasse", (40.0, 8.0, 0.1), T.mat("A_strasse", "#5a5f68"), loc=(ax, fy - 8.35, -0.1), line=0)
    rnd = random.Random(5)
    for k in range(16):   # Schneehaufen am Bordstein
        x = -18 + 2.3 * k + rnd.uniform(-0.4, 0.4)
        T.ellipsoid(f"a_haufen_{k}", (rnd.uniform(0.9, 1.6), 0.7, rnd.uniform(0.35, 0.6)), schnee if k % 3 else schnee_s,
                    loc=(ax + x, fy - 4.0, 0.05), line=0.004)
    # Laterne
    lm = T.mat("A_laterne", "#2a2f36")
    T.cylinder("a_laternenmast", 0.06, 4.4, lm, loc=(ax + 3.9, fy - 3.7, 2.2), line=0.004, segs=12)
    T.box("a_laternenkopf", (0.4, 0.4, 0.3), lm, loc=(ax + 3.9, fy - 3.7, 4.5), line=0.004, bevel=0.03)
    T.box("a_laternenglas", (0.3, 0.3, 0.16), T.mat("A_lampe", "#fff1b8"), loc=(ax + 3.9, fy - 3.7, 4.3), line=0)
    T.ellipsoid("a_laternenschnee", (0.5, 0.5, 0.14), schnee, loc=(ax + 3.9, fy - 3.7, 4.68), line=0.003)
    # Hintergrund hinter der Kamera (falls sichtbar): Häuser auf der anderen Straßenseite
    T.box("a_gegenueber", (40.0, 0.3, 8.0), T.mat("A_gegenueber", "#cdd6e2"), loc=(ax, fy - 13.0, 4.0), line=0)


TEDDY = False     # „In dieser Stadt“: Kuscheltier auf dem Behandlungstisch (der Tierarzt hört es ab)


def bauen():
    wartezimmer()
    behandlung()
    aussen()
    if TEDDY:
        P.teddy("teddy", loc=(TISCH[0] - 0.15, TISCH[1] - 0.05, TISCH_Z), rot=0.0, s=1.0)


def beweglich():
    """Dackel (Wurzel, Kopf, Schwanz), Katzenbox (mit Augen im Dunkeln), Türen, Schnee auf „TIER“."""
    import bpy
    out = []
    out.append(P.dackel("hund", loc=HUND_STUHL, rot=0.0))
    out.append(bpy.data.objects["hund_kopf"])
    out.append(bpy.data.objects["hund_schwanz"])
    out.append(katzenbox("katzenbox", BOX_SCHOSS))
    out.append(bpy.data.objects["katzenbox_augen"])
    # Tür „Behandlung“ im Wartezimmer (Scharnier links, öffnet nach innen = +Y)
    tx, ty = TUER_BEH
    tuer = T.empty("w_tuer", (tx - 0.47, ty + 0.02, 0.0))
    T.box("w_tuer_blatt", (0.94, 0.05, 2.08), T.mat("W_tuerblatt", "#f6f6f2"), loc=(0.47, 0, 1.04), parent=tuer,
          line=0.005)
    T.box("w_tuer_griff", (0.12, 0.05, 0.03), T.mat("Stuhl_metall", "#9aa0a8"), loc=(0.82, -0.05, 1.02), parent=tuer,
          line=0.002)
    out.append(tuer)
    # Tür im Behandlungszimmer (Westwand, Scharnier im Süden, öffnet nach innen = +X)
    bx0 = BX_[0]
    bty = BZ_TUER[1]
    bt = T.empty("bz_tuer", (bx0 + 0.02, bty - 0.47, 0.0))
    T.box("bz_tuer_blatt", (0.05, 0.94, 2.08), T.mat("W_tuerblatt", "#f6f6f2"), loc=(0, 0.47, 1.04), parent=bt,
          line=0.005)
    T.box("bz_tuer_griff", (0.05, 0.12, 0.03), T.mat("Stuhl_metall", "#9aa0a8"), loc=(0.05, 0.82, 1.02), parent=bt,
          line=0.002)
    out.append(bt)
    # Haustür draußen (Glas, Scharnier rechts, öffnet nach außen = −Y)
    ax_ = TUER_A[0]
    at = T.empty("a_tuer", (ax_ + 0.58, FASSADE_Y - 0.05, 0.0))
    T.box("a_tuer_rahmen", (1.16, 0.06, 2.3), T.mat("A_alu", "#5c636c"), loc=(-0.58, 0, 1.15), parent=at, line=0.005)
    T.box("a_tuer_glas", (1.0, 0.065, 2.12), T.mat("A_glas", "#b9d6ea"), loc=(-0.58, 0, 1.15), parent=at, line=0)
    T.box("a_tuer_griff", (0.04, 0.1, 0.5), T.mat("Stuhl_metall", "#9aa0a8"), loc=(-1.0, -0.06, 1.1), parent=at,
          line=0.002)
    out.append(at)
    # Schnee auf „TIER“ (Drehpunkt unten an der Schildkante: rutscht/kippt nach vorn ab)
    sx, sy, sz = SCHNEE_TIER
    sn = T.empty("schnee_tier", (sx, sy, sz))
    sm = T.mat("A_schnee", "#f6f9fc")
    ss = T.mat("A_schnee_schatten", "#dde7f2")
    for k, (dx, dz, rx, rz, m) in enumerate(((-0.12, 0.0, 0.3, 0.3, sm), (0.1, 0.02, 0.26, 0.28, sm),
                                             (-0.02, 0.09, 0.42, 0.2, sm), (0.17, -0.06, 0.14, 0.18, ss),
                                             (-0.24, -0.05, 0.16, 0.18, ss))):
        T.ellipsoid(f"schnee_tier_{k}", (rx, 0.12, rz), m, loc=(dx, -0.02, dz), parent=sn, line=0.004)
    out.append(sn)
    return out


def katzenbox(name, loc):
    """Transportbox (lang in Y, Gittertür vorn = −Y): Kunststoffschale, Luftlöcher an den Seiten, Griff oben;
    drinnen leuchten zwei Katzenaugen (eigener Drehpunkt name_augen, über skal ein-/ausblendbar). loc = Mitte unten."""
    root = T.empty(name, loc)
    schale = T.mat("Box_schale", "#7fb2e6")
    deckel = T.mat("Box_deckel", "#e9eef3")
    dunkel = T.mat("Box_dunkel", "#1c2026")
    gitter = T.mat("Box_gitter", "#9aa0a8")
    L, B, Hh = 0.52, 0.36, 0.34
    T.box(f"{name}_unten", (B, L, Hh * 0.5), schale, loc=(0, 0, Hh * 0.25), parent=root, line=0.005, bevel=0.04)
    T.box(f"{name}_oben", (B, L, Hh * 0.52), deckel, loc=(0, 0, Hh * 0.74), parent=root, line=0.005, bevel=0.05)
    T.box(f"{name}_naht", (B + 0.01, L + 0.01, 0.02), schale, loc=(0, 0, Hh * 0.5), parent=root, line=0.003)
    T.box(f"{name}_innen", (B * 0.78, 0.02, Hh * 0.72), dunkel, loc=(0, -L / 2 - 0.002, Hh * 0.5), parent=root, line=0)
    for k in range(6):   # Gitterstäbe der Tür
        T.cylinder(f"{name}_stab_{k}", 0.006, Hh * 0.72, gitter, loc=(-B * 0.33 + k * B * 0.132, -L / 2 - 0.012,
                                                                      Hh * 0.5), parent=root, line=0, segs=6)
    for z in (Hh * 0.16, Hh * 0.84):
        T.box(f"{name}_gitterrand_{z:.2f}", (B * 0.8, 0.02, 0.02), gitter, loc=(0, -L / 2 - 0.012, z), parent=root,
              line=0)
    for sx in (-1, 1):   # Luftlöcher an beiden Seiten (zwei Reihen)
        for j in range(2):
            for i in range(4):
                T.cylinder(f"{name}_loch_{sx}_{j}_{i}", 0.017, 0.01, dunkel,
                           loc=(sx * (B / 2 + 0.001), -L * 0.28 + i * L * 0.19, Hh * (0.62 + 0.15 * j)), parent=root,
                           line=0, axis="X", segs=10)
    T.box(f"{name}_griff", (0.05, 0.2, 0.04), schale, loc=(0, 0, Hh + 0.04), parent=root, line=0.003, bevel=0.015)
    for sy in (-1, 1):
        T.box(f"{name}_griffbein_{sy}", (0.04, 0.03, 0.05), schale, loc=(0, sy * 0.085, Hh + 0.01), parent=root,
              line=0.002)
    au = T.empty(f"{name}_augen", (0, -L / 2 - 0.004, Hh * 0.55), root)   # vor der dunklen Innenfläche
    gelb = T.mat("Katzenauge", "#f2d23a")
    for sx in (-1, 1):
        T.ellipsoid(f"{name}_auge_{sx}", (0.05, 0.012, 0.036), gelb, loc=(sx * 0.045, 0.0, 0), parent=au, line=0)
        T.ellipsoid(f"{name}_pupille_{sx}", (0.012, 0.012, 0.032), dunkel, loc=(sx * 0.045, -0.004, 0), parent=au,
                    line=0)
    return root
