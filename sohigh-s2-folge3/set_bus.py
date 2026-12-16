"""Set „bus“ für SO HIGH · Staffel 2, Folge 2 „Der Follower“: zwei Orte in einer Szene (weit auseinander).

1. Im Bus (um den Ursprung, Fahrtrichtung +X): Viererplatz links (y > 0): du am Fenster mit Blick +X, die Oma neben
   dir am Gang, gegenüber zwei leere Sitze (Blick −X). Weitere Sitzreihen, gelbe Haltestangen, STOP-Knöpfe, Entwerter,
   Anzeige „Nächster Halt: Marktplatz“, an der Tür (rechts, y < 0) der Aufkleber „Ohne gültigen Fahrschein: 60 €“.
   Draußen vor den Fenstern ziehen verschneite Häuser vorbei (beweglich: bus_draussen, fährt in −X).
2. Haltestelle draußen (um AUSSEN = (0, −60)): Straße in X, der Bus hält am Bordstein (beweglich, Türseite −Y),
   Gehweg mit Schnee, Wartehäuschen, H-Schild „Marktplatz“, Laterne, Häuser auf der Gehwegseite (Blick +Y).

Koordinaten: rot 0 schaut nach −Y, rot 90 nach +X. Sitzende Figuren stehen mit der Wurzel in der Sitzmitte (Sitz 0,46).
"""
import math
import os
import random

import toon as T

HERE = os.path.dirname(os.path.abspath(__file__))
A = os.path.join(HERE, "assets")
SITZ_Z = 0.46
VERSTECK = (0.0, -80.0, -40.0)

# ------------------------------------------------------------------ 1. Im Bus
BX, BY = (-5.0, 5.0), (-1.25, 1.25)        # Innenraum (Länge in X)
BH = 2.3                                    # Deckenhöhe
FENSTER_U, FENSTER_O = 0.95, 1.95           # Fensterband
GANG = 0.36                                 # halbe Gangbreite
# Viererplatz links: du (Fenster) und Oma (Gang) mit Blick +X, gegenüber zwei Sitze mit Blick −X
VIER_X = -1.4                               # eure Sitzreihe (Sitzmitte)
VIER_GEGEN_X = 0.0                          # gegenüber
GAMER_SITZ = (VIER_X, 0.86)
OMA_SITZ = (VIER_X, 0.42)
KONTR_SITZ = (2.4, -0.42)                   # hier sitzt er, bevor er aufsteht (rechts am Gang, Blick +X)
KONTR_GANG = (-0.55, 0.0)                   # er steht im Gang vor euch (Blick −X … zu dir)
TUER_X = (0.9, 2.3)                         # Tür in der rechten Wand (y = −1,25), zwei Flügel
HINWEIS = (1.25, BY[0] + 0.008, 1.55)       # Aufkleber innen auf dem linken Türflügel
ANZEIGE = (4.2, 0.0, 2.08)

# ------------------------------------------------------------------ 2. Haltestelle draußen
AUSSEN = (0.0, -60.0)
BUS_AUSSEN = (AUSSEN[0], AUSSEN[1] + 1.6)  # Mitte des Busses (Länge 11 in X, Breite 2,55), Türseite −Y
BUS_BREITE = 2.55
BORD_Y = AUSSEN[1] + 0.1                    # Bordsteinkante (Gehweg y < BORD_Y)
TUER_AUSSEN_X = (BUS_AUSSEN[0] + 0.9, BUS_AUSSEN[0] + 2.3)
HAUS_Y = AUSSEN[1] - 6.5                    # Häuserfront auf der Gehwegseite (Blick +Y)
HALT_SCHILD = (AUSSEN[0] - 2.6, AUSSEN[1] - 0.6)
HAEUSCHEN = (AUSSEN[0] + 5.2, AUSSEN[1] - 1.9)


def _mat_tex(name, datei):
    return T.mat(f"Tex_{datei}", "#ffffff", tex=os.path.join(A, datei))


def _bild(name, datei, size, loc, rot=(90, 0, 0)):
    return T.plane(name, size, _mat_tex(name, datei), loc=loc, rot=rot)


def _sitz(name, x, y, blick=1, stoff=None):
    """Bussitz (Blick +X bei blick=1, −X bei −1): Polster mit Bezug, Lehne, Griff oben, Fuß in der Gangmitte."""
    st = T.empty(name, (x, y, 0))
    st.rotation_euler[2] = 0.0 if blick > 0 else math.pi
    stoff = stoff or T.mat("Bus_sitzbezug", "#2c4a8f")
    schale = T.mat("Bus_schale", "#3a3f4a")
    T.box(f"{name}_polster", (0.44, 0.42, 0.1), stoff, loc=(0, 0, SITZ_Z - 0.03), parent=st, line=0.004, bevel=0.03)
    T.box(f"{name}_schale", (0.46, 0.44, 0.05), schale, loc=(0, 0, SITZ_Z - 0.1), parent=st, line=0.003)
    T.box(f"{name}_lehne", (0.1, 0.42, 0.62), stoff, loc=(-0.25, 0, SITZ_Z + 0.32), parent=st, line=0.004, bevel=0.03)
    T.box(f"{name}_muster", (0.104, 0.3, 0.05), T.mat("Bus_sitzmuster", "#e8a23a"), loc=(-0.25, 0, SITZ_Z + 0.42),
          parent=st, line=0)
    T.box(f"{name}_lehnenschale", (0.05, 0.44, 0.66), schale, loc=(-0.315, 0, SITZ_Z + 0.31), parent=st, line=0.003)
    T.cylinder(f"{name}_griff", 0.018, 0.36, T.mat("Bus_gelb", "#f2c230"), loc=(-0.29, 0, SITZ_Z + 0.68), parent=st,
               line=0.003, axis="Y", segs=10)
    T.box(f"{name}_fuss", (0.1, 0.1, SITZ_Z - 0.12), schale, loc=(0, 0, (SITZ_Z - 0.12) / 2), parent=st, line=0.003)
    return st


def _stange(name, x, y, z0=0.0, z1=BH):
    T.cylinder(name, 0.022, z1 - z0, T.mat("Bus_gelb", "#f2c230"), loc=(x, y, (z0 + z1) / 2), line=0.003, segs=12)


def _stopknopf(name, x, y, z):
    T.box(f"{name}_dose", (0.07, 0.06, 0.1), T.mat("Bus_stopdose", "#f4f4f0"), loc=(x, y, z), line=0.002)
    T.cylinder(f"{name}_knopf", 0.022, 0.02, T.mat("L_stop", "#e8343c"), loc=(x + 0.03, y, z), line=0.002, axis="X",
               segs=12)


def bus_innen():
    x0, x1 = BX
    y0, y1 = BY
    stoff = T.mat("Bus_sitzbezug", "#2c4a8f")
    wand = T.mat("Bus_wand", "#e6e9ec")
    verk = T.mat("Bus_verkleidung", "#c9ced6")
    rahmen = T.mat("Bus_rahmen", "#4a505b")
    # Boden (grauer Noppenbelag, gelbe Kante an der Tür), Decke mit Lichtband
    T.box("b_boden", (x1 - x0, y1 - y0, 0.06), T.mat("Bus_boden", "#7b818b"), loc=(0, 0, -0.03), line=0)
    rnd = random.Random(3)
    for k in range(120):
        T.cylinder(f"b_noppe_{k}", 0.025, 0.004, T.mat("Bus_noppe", "#6c727c"),
                   loc=(rnd.uniform(x0, x1), rnd.uniform(-GANG, GANG), 0.002), line=0, segs=8)
    T.box("b_tuerkante", (TUER_X[1] - TUER_X[0], 0.08, 0.01), T.mat("Bus_gelb", "#f2c230"),
          loc=((TUER_X[0] + TUER_X[1]) / 2, y0 + 0.1, 0.005), line=0)
    T.box("b_decke", (x1 - x0, y1 - y0, 0.06), T.mat("Bus_decke", "#f2f3f4"), loc=(0, 0, BH + 0.03), line=0)
    for sy in (-1, 1):
        T.box(f"b_licht_{sy}", (x1 - x0 - 0.4, 0.16, 0.02), T.mat("L_buslicht", "#fffdf0"),
              loc=(0, sy * 0.62, BH - 0.01), line=0)
        T.box(f"b_gepaeck_{sy}", (x1 - x0, 0.36, 0.06), verk, loc=(0, sy * (y1 - 0.18), BH - 0.22), line=0.003)
    # Seitenwände: unten Verkleidung, Fensterband mit Holmen, oben Wand; rechts die Türöffnung
    for sy, y in ((1, y1), (-1, y0)):
        segs = [(x0, x1)] if sy > 0 else [(x0, TUER_X[0]), (TUER_X[1], x1)]
        for k, (a, b) in enumerate(segs):
            T.box(f"b_unten_{sy}_{k}", (b - a, 0.08, FENSTER_U), verk, loc=((a + b) / 2, y + sy * 0.04, FENSTER_U / 2),
                  line=0.003)
            T.box(f"b_oben_{sy}_{k}", (b - a, 0.08, BH - FENSTER_O), wand,
                  loc=((a + b) / 2, y + sy * 0.04, (BH + FENSTER_O) / 2), line=0.003)
            T.box(f"b_brett_{sy}_{k}", (b - a, 0.12, 0.04), rahmen, loc=((a + b) / 2, y - sy * 0.02, FENSTER_U),
                  line=0.003)
            n = max(1, int(round((b - a) / 1.6)))
            for i in range(n + 1):
                x = a + (b - a) * i / n
                T.box(f"b_holm_{sy}_{k}_{i}", (0.08, 0.1, FENSTER_O - FENSTER_U), rahmen,
                      loc=(x, y + sy * 0.03, (FENSTER_U + FENSTER_O) / 2), line=0.003)
        # Scheiben: fast durchsichtig (leicht bläulich), damit draußen die Häuser vorbeiziehen
    T.box("b_front", (0.08, y1 - y0, BH), wand, loc=(x1 + 0.04, 0, BH / 2), line=0.003)
    T.box("b_heck", (0.08, y1 - y0, BH), wand, loc=(x0 - 0.04, 0, BH / 2), line=0.003)
    T.box("b_front_fenster", (0.09, 1.9, 0.9), T.mat("Bus_frontglas", "#bcd6ea"), loc=(x1 + 0.03, 0, 1.45), line=0)
    # Tür: zwei Glasflügel (zu), Gummikante, Haltestange, Entwerter
    tm = (TUER_X[0] + TUER_X[1]) / 2
    for k, xx in enumerate((TUER_X[0] + 0.35, TUER_X[1] - 0.35)):
        T.box(f"b_tuerfluegel_{k}", (0.66, 0.05, 2.05), rahmen, loc=(xx, y0 - 0.02, 1.03), line=0.004)
        T.box(f"b_tuerglas_{k}", (0.54, 0.055, 1.6), T.mat("Bus_tuerglas", "#a9c4da"), loc=(xx, y0 - 0.025, 1.15),
              line=0)
    T.box("b_tuer_oben", (TUER_X[1] - TUER_X[0], 0.08, BH - 2.05), wand, loc=(tm, y0 - 0.04, (BH + 2.05) / 2),
          line=0.003)
    _stange("b_stange_tuer_a", TUER_X[0] - 0.08, y0 + 0.16)
    _stange("b_stange_tuer_b", TUER_X[1] + 0.08, y0 + 0.16)
    _stopknopf("b_stop_tuer", TUER_X[0] - 0.05, y0 + 0.16, 1.35)
    T.box("b_entwerter", (0.16, 0.12, 0.24), T.mat("Bus_entwerter", "#f08a1c"), loc=(TUER_X[1] + 0.08, y0 + 0.26, 1.3),
          line=0.003, bevel=0.02)
    T.box("b_entwerter_schlitz", (0.1, 0.01, 0.02), T.mat("Bus_schwarz", "#1a1a1e"),
          loc=(TUER_X[1] + 0.08, y0 + 0.32, 1.36), line=0)
    # Aufkleber „Ohne gültigen Fahrschein: 60 €“ an der Wand neben der Tür (zeigt nach +Y in den Bus)
    _bild("b_hinweis", "bus_hinweis.png", (0.36, 0.456), (TUER_X[0] + 0.35, y0 + 0.008, HINWEIS[2]), rot=(90, 0, 180))
    # Anzeige vorn unter der Decke (zeigt nach −X)
    T.box("b_anzeige_kasten", (0.1, 1.3, 0.26), T.mat("Bus_schwarz", "#1a1a1e"), loc=(ANZEIGE[0] + 0.06, 0, ANZEIGE[2]),
          line=0.003)
    _bild("b_anzeige", "bus_anzeige.png", (1.2, 0.2), (ANZEIGE[0], 0, ANZEIGE[2]), rot=(90, 0, -90))
    # Sitzreihen: links (y > 0) zwei Plätze, rechts (y < 0) zwei Plätze; Viererplatz links bei VIER_X/VIER_GEGEN_X
    reihen = [(-4.2, 1), (-3.35, 1), (-2.5, 1), (VIER_X, 1), (VIER_GEGEN_X, -1), (3.1, 1), (3.95, 1)]
    for k, (x, bl) in enumerate(reihen):
        for j, y in enumerate((0.86, 0.42)):
            _sitz(f"b_sitz_l_{k}_{j}", x, y, bl, stoff)
    rechts = [(-4.2, 1), (-3.35, 1), (-2.5, 1), (-1.4, 1), (-0.55, 1), (2.4, 1), (3.25, 1), (4.1, 1)]
    for k, (x, bl) in enumerate(rechts):
        if TUER_X[0] - 0.4 < x < TUER_X[1] + 0.4:
            continue
        for j, y in enumerate((-0.86, -0.42)):
            _sitz(f"b_sitz_r_{k}_{j}", x, y, bl, stoff)
    # Haltestangen am Gang, Deckenstangen, STOP-Knöpfe
    for k, x in enumerate((-3.8, -2.0, 0.35, 3.5)):   # S2F2: Stange nicht vor eurem Viererplatz
        _stange(f"b_stange_l_{k}", x, GANG + 0.02)
        _stopknopf(f"b_stop_l_{k}", x + 0.03, GANG + 0.02, 1.3)
    for k, x in enumerate((-3.8, -2.0, 2.8)):
        _stange(f"b_stange_r_{k}", x, -GANG - 0.02)
    for sy in (-1, 1):
        T.cylinder(f"b_deckenstange_{sy}", 0.02, x1 - x0 - 0.4, T.mat("Bus_gelb", "#f2c230"),
                   loc=(0, sy * (GANG + 0.02), 1.98), line=0.003, axis="X", segs=10)
    # Fenster-Hinweis gegenüber deinem Platz: STOP-Schild klein
    T.box("b_trennwand", (0.06, 0.8, 0.9), T.mat("Bus_glaswand", "#d4e2ee"), loc=(4.6, 0.65, 1.1), line=0.003)


def bus_draussen():
    """Häuser, Schnee und Laternen beiderseits des Busses (beweglich: zieht beim Fahren in −X vorbei)."""
    root = T.empty("bus_draussen", (0, 0, 0))
    rnd = random.Random(11)
    farben = ["#e8c9c0", "#c9d9e8", "#d8e3c4", "#d6cfe8", "#efe1c9", "#cfe3e0"]
    schnee = T.mat("D_schnee", "#f3f7fb")
    for sy in (-1, 1):
        x = -40.0
        k = 0
        while x < 40.0:
            w = rnd.uniform(5.0, 7.5)
            hgt = rnd.uniform(6.0, 9.0)
            yy = sy * rnd.uniform(9.0, 10.5)
            c = farben[(k + (0 if sy > 0 else 3)) % len(farben)]
            T.box(f"d_haus_{sy}_{k}", (w - 0.3, 1.0, hgt), T.mat(f"D_haus_{c}", c), loc=(x + w / 2, yy, hgt / 2 - 0.5),
                  parent=root, line=0.006)
            for j in range(2):
                for i in range(2):
                    T.box(f"d_fenster_{sy}_{k}_{j}_{i}", (1.0, 1.06, 1.2), T.mat("D_fenster", "#6f8fae"),
                          loc=(x + w / 2 - 1.3 + 2.6 * i, yy, 1.6 + 2.6 * j), parent=root, line=0.004)
            T.box(f"d_dachschnee_{sy}_{k}", (w - 0.2, 1.2, 0.3), schnee, loc=(x + w / 2, yy, hgt - 0.45), parent=root,
                  line=0.004)
            x += w
            k += 1
        # Gehweg mit Schnee und Laternen, dazwischen Schneehaufen
        T.box(f"d_gehweg_{sy}", (80.0, 3.0, 0.1), schnee, loc=(0, sy * 7.5, -0.45), parent=root, line=0)
        for k in range(12):
            xx = -38 + 7 * k
            T.cylinder(f"d_laterne_{sy}_{k}", 0.07, 4.4, T.mat("D_laterne", "#2a2f36"), loc=(xx, sy * 6.4, 1.7),
                       parent=root, line=0.004, segs=10)
            T.ellipsoid(f"d_haufen_{sy}_{k}", (1.4, 0.8, 0.5), schnee, loc=(xx + 3.0, sy * 6.0, -0.4), parent=root,
                        line=0.004)
    T.box("d_strasse", (80.0, 10.0, 0.1), T.mat("D_strasse", "#5a5f68"), loc=(0, 0, -0.62), parent=root, line=0)
    return root


def _bus_aussen():
    """Stadtbus von außen (beweglich): weiß-gelbe Karosserie, Fensterband, Türen auf der rechten Seite (−Y),
    Zielanzeige vorn „7 Marktplatz“, Räder. Wurzel = Mitte am Boden."""
    bx, by = BUS_AUSSEN
    root = T.empty("bus_aussen", (bx, by, 0.0))
    L, B, Hh = 11.0, BUS_BREITE, 3.0
    weiss = T.mat("BA_weiss", "#f4f4f0")
    gelb = T.mat("BA_gelb", "#f2c230")
    glas = T.mat("BA_glas", "#3c4f63")
    dunkel = T.mat("BA_dunkel", "#24272d")
    T.box("ba_karosserie", (L, B, Hh - 0.3), weiss, loc=(0, 0, 0.3 + (Hh - 0.3) / 2), parent=root, line=0.008,
          bevel=0.12)
    T.box("ba_streifen", (L + 0.01, B + 0.01, 0.32), gelb, loc=(0, 0, 0.62), parent=root, line=0.004)
    T.box("ba_dach", (L - 0.6, B - 0.4, 0.22), T.mat("BA_dachkasten", "#e2e4e6"), loc=(0, 0, Hh + 0.1), parent=root,
          line=0.005, bevel=0.05)
    for sy in (-1, 1):
        T.box(f"ba_fensterband_{sy}", (L - 1.4, 0.04, 1.0), glas, loc=(-0.2, sy * (B / 2 + 0.005), 1.85), parent=root,
              line=0.004)
        for i in range(7):
            T.box(f"ba_holm_{sy}_{i}", (0.1, 0.05, 1.0), weiss, loc=(-5.0 + 1.6 * i, sy * (B / 2 + 0.01), 1.85),
                  parent=root, line=0.003)
    T.box("ba_front", (0.05, B - 0.3, 1.4), glas, loc=(L / 2 + 0.005, 0, 1.75), parent=root, line=0.004)
    T.plane("ba_linie_front", (1.5, 0.24), _mat_tex("ba_linie", "bus_linie.png"), loc=(L / 2 + 0.035, 0, 2.7),
            rot=(90, 0, 90), parent=root)
    T.plane("ba_linie_seite", (1.3, 0.2), _mat_tex("ba_linie", "bus_linie.png"), loc=(3.6, -B / 2 - 0.03, 2.62),
            rot=(90, 0, 0), parent=root)
    T.box("ba_tueroeffnung", (1.36, 0.04, 2.3), T.mat("BA_innen", "#2f3640"), loc=(1.6, -B / 2 + 0.01, 1.45),
          parent=root, line=0)
    tueren = T.empty("bus_tueren", (1.6, -B / 2 - 0.02, 1.45), root)
    for k, dx in enumerate((-0.35, 0.35)):   # Türflügel (zu); skal 0,001 = offen, dann sieht man die dunkle Öffnung
        T.box(f"ba_tuer_{k}", (0.66, 0.05, 2.3), T.mat("BA_tuerrahmen", "#4a505b"), loc=(dx, 0, 0), parent=tueren,
              line=0.004)
        T.box(f"ba_tuerglas_{k}", (0.54, 0.055, 1.9), T.mat("BA_tuerglas", "#7fa0bc"), loc=(dx, -0.01, 0.1),
              parent=tueren, line=0)
    T.box("ba_tuer_hinten", (0.6, 0.05, 2.3), T.mat("BA_tuerrahmen", "#4a505b"), loc=(-3.0, -B / 2 - 0.02, 1.45),
          parent=root, line=0.004)
    for k, (xx, sy) in enumerate(((3.6, -1), (3.6, 1), (-3.4, -1), (-3.4, 1))):
        T.cylinder(f"ba_rad_{k}", 0.5, 0.32, dunkel, loc=(xx, sy * (B / 2 - 0.12), 0.5), parent=root, line=0.006,
                   axis="Y", segs=24)
        T.cylinder(f"ba_felge_{k}", 0.24, 0.33, T.mat("BA_felge", "#b9bec6"), loc=(xx, sy * (B / 2 - 0.12), 0.5),
                   parent=root, line=0, axis="Y", segs=16)
    for sy in (-1, 1):
        T.box(f"ba_scheinwerfer_{sy}", (0.04, 0.3, 0.16), T.mat("L_scheinwerfer", "#fff6d0"),
              loc=(L / 2 + 0.02, sy * (B / 2 - 0.35), 0.75), parent=root, line=0.002)
    return root


def haltestelle():
    ax, ay = AUSSEN
    schnee = T.mat("A_schnee", "#f6f9fc")
    schnee_s = T.mat("A_schnee_schatten", "#dde7f2")
    sockel = T.mat("A_sockel", "#8f8a84")
    # Straße (Bus steht darauf), Bordstein, Gehweg mit Schnee, Häuser auf der Gehwegseite
    T.box("h_strasse", (60.0, 12.0, 0.1), T.mat("A_strasse", "#5a5f68"), loc=(ax, BORD_Y + 6.0, -0.05), line=0)
    T.box("h_bord", (60.0, 0.2, 0.16), sockel, loc=(ax, BORD_Y - 0.1, 0.05), line=0.003)
    T.box("h_gehweg", (60.0, HAUS_Y - BORD_Y + 0.2, 0.12), schnee, loc=(ax, (BORD_Y + HAUS_Y) / 2, 0.06), line=0)
    rnd = random.Random(8)
    for k in range(18):
        x = -28 + 3.3 * k + rnd.uniform(-0.5, 0.5)
        if abs(x - ax) < 7.0:
            continue
        T.ellipsoid(f"h_haufen_{k}", (rnd.uniform(0.8, 1.4), 0.6, rnd.uniform(0.3, 0.55)), schnee if k % 3 else schnee_s,
                    loc=(ax + x, BORD_Y - 0.5, 0.12), line=0.004)
    farben = ["#efe1c9", "#c9d9e8", "#e8c9c0", "#d8e3c4", "#d6cfe8", "#cfe3e0", "#efd9b4"]
    x = -26.0
    k = 0
    while x < 26.0:
        w = rnd.uniform(5.5, 7.5)
        hgt = rnd.uniform(7.0, 9.0)
        c = farben[k % len(farben)]
        T.box(f"h_haus_{k}", (w - 0.2, 0.4, hgt), T.mat(f"H_haus_{c}", c), loc=(ax + x + w / 2, HAUS_Y - 0.2, hgt / 2),
              line=0.006)
        T.box(f"h_sockel_{k}", (w - 0.2, 0.44, 0.5), sockel, loc=(ax + x + w / 2, HAUS_Y - 0.2, 0.25), line=0.004)
        for j in range(2):
            for i in range(2):
                fx = ax + x + w / 2 - 1.35 + 2.7 * i
                T.box(f"h_fenster_{k}_{j}_{i}", (1.1, 0.06, 1.3), T.mat("A_fenster", "#6f8fae"),
                      loc=(fx, HAUS_Y + 0.02, 2.0 + 2.8 * j), line=0.004)
                T.box(f"h_fensterbank_{k}_{j}_{i}", (1.3, 0.2, 0.08), schnee, loc=(fx, HAUS_Y + 0.1, 1.3 + 2.8 * j),
                      line=0.003)
        T.box(f"h_dachschnee_{k}", (w - 0.1, 0.7, 0.3), schnee, loc=(ax + x + w / 2, HAUS_Y - 0.1, hgt), line=0.004)
        x += w
        k += 1
    # Häuser auf der anderen Straßenseite (hinter dem Bus)
    for k in range(9):
        c = farben[(k + 3) % len(farben)]
        T.box(f"h_gegenueber_{k}", (6.4, 0.4, 8.5), T.mat(f"H_haus_{c}", c), loc=(ax - 26 + 6.5 * k, BORD_Y + 13.0, 4.2),
              line=0.006)
        for i in range(2):
            T.box(f"h_gegenfenster_{k}_{i}", (1.1, 0.06, 1.3), T.mat("A_fenster", "#6f8fae"),
                  loc=(ax - 27.4 + 6.5 * k + 2.8 * i, BORD_Y + 12.78, 4.6), line=0.004)
    # H-Schild am Mast, Name darunter, Fahrplan
    hx, hy = HALT_SCHILD
    T.cylinder("h_mast", 0.045, 2.7, T.mat("A_mast", "#8a9098"), loc=(hx, hy, 1.35), line=0.004, segs=12)
    _bild("h_schild_h", "haltestelle.png", (0.6, 0.6), (hx, hy - 0.05, 2.55), rot=(90, 0, 0))
    _bild("h_schild_h_hinten", "haltestelle.png", (0.6, 0.6), (hx, hy + 0.05, 2.55), rot=(90, 0, 180))
    _bild("h_schild_name", "haltestelle_name.png", (0.66, 0.16), (hx, hy - 0.05, 2.12), rot=(90, 0, 0))
    T.box("h_fahrplan", (0.36, 0.04, 0.5), T.mat("A_fahrplan", "#f4f4f0"), loc=(hx, hy - 0.05, 1.45), line=0.003)
    # Wartehäuschen: Glas, Dach mit Schnee, Bank
    wx, wy = HAEUSCHEN
    alu = T.mat("A_alu", "#5c636c")
    T.box("h_haeuschen_dach", (3.2, 1.6, 0.1), alu, loc=(wx, wy, 2.4), line=0.004)
    T.ellipsoid("h_haeuschen_schnee", (3.3, 1.7, 0.2), schnee, loc=(wx, wy, 2.48), line=0.004)
    T.box("h_haeuschen_rueck", (3.1, 0.04, 2.1), T.mat("A_glas", "#b9d6ea"), loc=(wx, wy - 0.75, 1.3), line=0.003)
    for sx in (-1, 1):
        T.box(f"h_haeuschen_pfosten_{sx}", (0.08, 0.08, 2.4), alu, loc=(wx + sx * 1.55, wy - 0.75, 1.2), line=0.003)
        T.box(f"h_haeuschen_seite_{sx}", (0.04, 1.3, 2.0), T.mat("A_glas", "#b9d6ea"), loc=(wx + sx * 1.55, wy - 0.1, 1.3),
              line=0.003)
    T.box("h_bank", (2.4, 0.4, 0.06), T.mat("A_bank", "#a8754a"), loc=(wx, wy - 0.45, SITZ_Z), line=0.003)
    # Laterne
    lm = T.mat("A_laterne", "#2a2f36")
    T.cylinder("h_laternenmast", 0.06, 4.6, lm, loc=(ax - 6.0, BORD_Y - 0.6, 2.3), line=0.004, segs=12)
    T.box("h_laternenkopf", (0.4, 0.4, 0.3), lm, loc=(ax - 6.0, BORD_Y - 0.6, 4.6), line=0.004, bevel=0.03)
    T.ellipsoid("h_laternenschnee", (0.5, 0.5, 0.14), schnee, loc=(ax - 6.0, BORD_Y - 0.6, 4.78), line=0.003)


def bauen():
    bus_innen()
    haltestelle()


def beweglich():
    """Häuser vor den Busfenstern (fahren vorbei), der Bus an der Haltestelle (fährt am Schluss los)."""
    import bpy
    return [bus_draussen(), _bus_aussen(), bpy.data.objects["bus_tueren"]]
