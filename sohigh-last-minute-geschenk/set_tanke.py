"""Set „tanke“ (Das Last-Minute-Geschenk): Tankstelle am 23.12. kurz vor Mitternacht, ohne Marken.

Innen (Tagfarben, warmes Licht): Shop x −3,6…3,6, y −2,6…2,6, Höhe 2,9. Eingang vorn (−Y) als offene Schiebetür bei
x −2,6…−1,5, daneben große Fenster (Blick auf die Zapfsäulen). Theke hinten (+Y) mit Kasse, Würstchengrill,
Duftbaum-Ständer und Adventskalendern; links ein Wandregal mit Autozubehör (Scheibenwischwasser, Öl, Starthilfekabel),
in der Mitte ein Regal mit Snacks und einem Haken voller Nackenkissen, rechts der Getränkekühlschrank.

Außen (Nachtfarben): Vorplatz mit Tankdach (beleuchtete Unterseite), zwei Inseln mit je zwei Zapfsäulen, Preismast,
Schneehaufen, Bäume, Mond. Die Außenhaut des Shops ist eine eigene Schicht (nachtblau), damit die Innenwände hell
bleiben. Fenster ohne Glas: von außen sieht man direkt in den hellen Shop.

Koordinaten: rot 0 schaut nach −Y (zur Tür bzw. zum Vorplatz).
"""
import math
import random

import props as P
import toon as T
from nacht import Nacht

W, D, H = 7.2, 5.2, 2.9
X0, X1, Y0, Y1 = -W / 2, W / 2, -D / 2, D / 2
TUER_X = (-2.6, -1.5)                 # offene Schiebetür (Öffnung) in der Vorderwand
FENSTER_X = (-1.05, 3.2)              # Fensterband vorn
FENSTER_Z = (0.75, 2.45)
THEKE = (1.0, 1.55)                   # Mitte der Theke (Länge 3,4 entlang x, Tiefe 0,7)
THEKE_L, THEKE_T, THEKE_Z = 3.4, 0.7, 1.0
KASSIERER = (1.75, 2.2)               # hinter der Kasse (Blick −Y)
KASSE = (1.75, 1.5)                   # Kasse auf der Theke
GRILL = (0.15, 1.5)                   # Würstchengrill auf der Theke
DUFT = (-0.55, 1.42)                  # Duftbaum-Ständer auf der Theke (vorn links)
KALENDER = (2.45, 1.42)               # Aufsteller mit Adventskalendern (rechts)
REGAL_X = X0 + 0.25                   # Wandregal links (Front zeigt nach +X)
REGAL_Y = (-1.9, 1.3)
REGAL_Z = (0.32, 0.78, 1.24, 1.7)     # Regalböden
GONDEL = (-0.9, -0.35)                # Mittelregal (Mitte), Länge 2,0 entlang y, Höhe 1,45
NACKEN = (-0.9, -1.55)                # Haken mit Nackenkissen an der Stirnseite des Mittelregals (zur Tür)
KUEHL_X = X1 - 0.35
# Schlange vor der Kasse: von der Theke Richtung Tür (Blick +Y, zur Kasse)
SCHLANGE = [(1.65, 0.85), (1.55, 0.15), (1.25, -0.55), (0.85, -1.2), (0.25, -1.7), (-0.45, -2.0)]
# Außen
DACH = (0.4, -8.6)                    # Mitte des Tankdachs
DACH_B, DACH_T, DACH_Z = 11.0, 7.0, 4.6
INSELN = [(-2.0, -8.6), (2.8, -8.6)]  # Zapfsäulen-Inseln (lang entlang y)
SAEULEN = [(x, y + dy) for (x, y) in INSELN for dy in (0.85, -0.85)]
PREISMAST = (6.6, -13.2)
SCHLANGE_AUSSEN = [(-2.05, -3.05), (-2.85, -3.25), (-3.6, -3.2), (-4.35, -3.35), (-5.1, -3.3), (-5.85, -3.45)]


def _ware(name, x, y0, y1, z, rnd, art):
    """Eine Reihe Ware auf einem Regalboden des Wandregals (Front +X)."""
    y = y0
    k = 0
    while y < y1 - 0.12:
        if art == "kanister":
            farbe = rnd.choice(("#3f9be8", "#3f9be8", "#58b4f2", "#e8574a"))
            P.kanister(f"{name}_{k}", loc=(x, y + 0.1, z), rot=(0, 0, 90), farbe=farbe, s=0.95)
            y += 0.215
        elif art == "oel":
            farbe = rnd.choice(("#f2c230", "#2c2f36", "#f2c230", "#3a7bd5"))
            m = T.mat(f"Oel_{farbe}", farbe)
            T.box(f"{name}_{k}", (0.09, 0.14, 0.24), m, loc=(x, y + 0.08, z + 0.12), line=0.003, bevel=0.012)
            T.cylinder(f"{name}_{k}_deckel", 0.022, 0.035, T.mat("Oel_deckel", "#e8e8e8"), loc=(x, y + 0.11, z + 0.255),
                       line=0.002, segs=10)
            y += 0.17
        elif art == "kabel":
            P.starthilfekabel(f"{name}_{k}", loc=(x + 0.02, y + 0.12, z + 0.22), rot=(0, 0, 90), s=0.95, zangen=False)
            y += 0.26
        else:   # Eiskratzer / Kleinkram: bunte Schachteln
            farbe = rnd.choice(("#e64545", "#f2b134", "#45b864", "#9b5bd6", "#3f8fe0"))
            h = rnd.uniform(0.14, 0.24)
            T.box(f"{name}_{k}", (0.16, 0.12, h), T.mat(f"K_snack_{farbe}", farbe), loc=(x, y + 0.07, z + h / 2),
                  line=0.003)
            y += 0.15
        k += 1


def _snacks(name, x0, x1, y, z, rnd, tiefe=0.24):
    farben = ["#e64545", "#f2b134", "#3f8fe0", "#45b864", "#9b5bd6", "#f07ab0", "#ffde4a", "#ff8a30"]
    x = x0
    k = 0
    while x < x1 - 0.1:
        b = rnd.uniform(0.11, 0.2)
        h = rnd.uniform(0.16, 0.28)
        T.box(f"{name}_{k}", (b - 0.015, tiefe, h), T.mat(f"K_snack_{farben[k % 8]}", rnd.choice(farben)),
              loc=(x + b / 2, y, z + h / 2), line=0.003)
        x += b
        k += 1


def _snacks_y(name, x, y0, y1, z, rnd, tiefe=0.26):
    farben = ["#e64545", "#f2b134", "#3f8fe0", "#45b864", "#9b5bd6", "#f07ab0", "#ffde4a", "#ff8a30"]
    y = y0
    k = 0
    while y < y1 - 0.1:
        b = rnd.uniform(0.11, 0.2)
        h = rnd.uniform(0.16, 0.28)
        T.box(f"{name}_{k}", (tiefe, b - 0.015, h), T.mat(f"K_snack_{rnd.choice(farben)}", rnd.choice(farben)),
              loc=(x, y + b / 2, z + h / 2), line=0.003)
        y += b
        k += 1


def innen():
    rnd = random.Random(7)
    wand = T.mat("T_wand", "#f1ede4")
    # Boden: große graue Fliesen
    a, b = T.mat("T_fliese_a", "#d9dbe0"), T.mat("T_fliese_b", "#c9ccd3")
    n = 0
    for i in range(-6, 6):
        for j in range(-5, 5):
            T.box(f"t_fliese_{n}", (0.6, 0.6, 0.06), a if (i + j) % 2 == 0 else b, loc=(i * 0.6 + 0.3, j * 0.6 + 0.3, -0.03),
                  line=0)
            n += 1
    T.box("t_matte", (1.3, 0.9, 0.012), T.mat("T_matte", "#3a3f4a"), loc=(sum(TUER_X) / 2, Y0 + 0.5, 0.006), line=0)
    T.box("t_decke", (W + 0.3, D + 0.3, 0.08), T.mat("T_decke", "#f7f5ef"), loc=(0, 0, H + 0.04), line=0)
    for k, (x, y) in enumerate(((-1.8, -0.9), (0.6, -0.9), (-1.8, 1.0), (0.6, 1.0), (2.6, 0.0))):
        T.box(f"t_lampe_{k}", (1.3, 0.3, 0.05), T.mat("T_lampe", "#fffef6"), loc=(x, y, H - 0.03), line=0.003)
    # Wände innen (dünne Schichten innen vor der Außenhaut)
    T.box("t_wand_n", (W, 0.06, H), wand, loc=(0, Y1 - 0.03, H / 2), line=0)
    T.box("t_wand_w", (0.06, D, H), wand, loc=(X0 + 0.03, 0, H / 2), line=0)
    T.box("t_wand_o", (0.06, D, H), wand, loc=(X1 - 0.03, 0, H / 2), line=0)
    rotband = T.mat("T_rotband", "#cf2a33")
    for nm, sz, lc in (("n", (W, 0.07, 0.22), (0, Y1 - 0.04, H - 0.32)), ("w", (0.07, D, 0.22), (X0 + 0.04, 0, H - 0.32)),
                       ("o", (0.07, D, 0.22), (X1 - 0.04, 0, H - 0.32))):
        T.box(f"t_band_{nm}", sz, rotband, loc=lc, line=0)
    # Vorderwand innen: links der Tür, Brüstung und Sturz um das Fensterband, rechts
    yv = Y0 + 0.03
    T.box("t_vorn_l", (TUER_X[0] - X0, 0.06, H), wand, loc=((X0 + TUER_X[0]) / 2, yv, H / 2), line=0)
    T.box("t_vorn_tuersturz", (TUER_X[1] - TUER_X[0], 0.06, H - 2.25), wand,
          loc=(sum(TUER_X) / 2, yv, (H + 2.25) / 2), line=0)
    T.box("t_vorn_steg", (FENSTER_X[0] - TUER_X[1], 0.06, H), wand, loc=((TUER_X[1] + FENSTER_X[0]) / 2, yv, H / 2),
          line=0)
    T.box("t_vorn_bruestung", (FENSTER_X[1] - FENSTER_X[0], 0.06, FENSTER_Z[0]), wand,
          loc=(sum(FENSTER_X) / 2, yv, FENSTER_Z[0] / 2), line=0)
    T.box("t_vorn_sturz", (FENSTER_X[1] - FENSTER_X[0], 0.06, H - FENSTER_Z[1]), wand,
          loc=(sum(FENSTER_X) / 2, yv, (H + FENSTER_Z[1]) / 2), line=0)
    T.box("t_vorn_r", (X1 - FENSTER_X[1], 0.06, H), wand, loc=((FENSTER_X[1] + X1) / 2, yv, H / 2), line=0)
    rahmen = T.mat("T_rahmen", "#3a3e48")
    for k, x in enumerate((FENSTER_X[0], 0.4, 1.8, FENSTER_X[1])):
        T.box(f"t_fenstersprosse_{k}", (0.06, 0.1, FENSTER_Z[1] - FENSTER_Z[0]), rahmen,
              loc=(x, Y0, sum(FENSTER_Z) / 2), line=0.003)
    for k, z in enumerate(FENSTER_Z):
        T.box(f"t_fensterriegel_{k}", (FENSTER_X[1] - FENSTER_X[0], 0.1, 0.06), rahmen, loc=(sum(FENSTER_X) / 2, Y0, z),
              line=0.003)
    for k, x in enumerate(TUER_X):   # Türrahmen und zur Seite geschobene Glasflügel (offen)
        T.box(f"t_tuerrahmen_{k}", (0.07, 0.12, 2.25), rahmen, loc=(x, Y0, 1.125), line=0.003)
    T.box("t_tuerrahmen_o", (TUER_X[1] - TUER_X[0], 0.12, 0.07), rahmen, loc=(sum(TUER_X) / 2, Y0, 2.25), line=0.003)
    # Theke
    tx, ty = THEKE
    T.box("t_theke", (THEKE_L, THEKE_T, THEKE_Z), T.mat("T_theke", "#cf2a33"), loc=(tx, ty, THEKE_Z / 2), line=0.007)
    T.box("t_thekenplatte", (THEKE_L + 0.12, THEKE_T + 0.1, 0.05), T.mat("T_platte", "#eceae4"),
          loc=(tx, ty, THEKE_Z + 0.025), line=0.005)
    T.box("t_thekenstreifen", (THEKE_L + 0.01, 0.01, 0.08), T.mat("T_streifen", "#f7f7f2"),
          loc=(tx, ty - THEKE_T / 2 - 0.004, 0.62), line=0)
    kx, ky = KASSE
    T.box("t_kasse", (0.46, 0.38, 0.2), T.mat("T_kasse", "#2a2c31"), loc=(kx, ky + 0.05, THEKE_Z + 0.15), line=0.005,
          bevel=0.01)
    o = T.box("t_kasse_display", (0.32, 0.03, 0.15), T.mat("T_display", "#5fe39a"), loc=(kx, ky - 0.12, THEKE_Z + 0.33),
              line=0.004)
    o.rotation_euler[0] = math.radians(-20)
    T.box("t_kartenleser", (0.1, 0.16, 0.05), T.mat("T_leser", "#3a3e48"), loc=(kx - 0.45, ky - 0.12, THEKE_Z + 0.075),
          line=0.003, bevel=0.008)
    P.rollergrill("t_grill", loc=(GRILL[0], GRILL[1], THEKE_Z + 0.05))
    dx_, dy_ = DUFT
    st = T.mat("T_staender", "#c9ced6")
    T.cylinder("t_duftstange", 0.01, 0.52, st, loc=(dx_, dy_, THEKE_Z + 0.31), line=0.002, segs=8)
    T.box("t_duftquer", (0.38, 0.015, 0.015), st, loc=(dx_, dy_, THEKE_Z + 0.56), line=0.002)
    T.cylinder("t_duftfuss", 0.08, 0.02, st, loc=(dx_, dy_, THEKE_Z + 0.06), line=0.002, segs=16)
    for k, x in enumerate((-0.16, -0.08, 0.0, 0.08, 0.16)):
        P.duftbaum(f"t_duftbaum_{k}", loc=(dx_ + x, dy_ - 0.01, THEKE_Z + 0.555), rot=(0, 0, 8 * (k - 2)), s=1.0)
    kx_, ky_ = KALENDER
    T.box("t_kalender_kiste", (0.4, 0.22, 0.1), T.mat("T_kiste", "#d8b77a"), loc=(kx_, ky_, THEKE_Z + 0.1), line=0.004)
    for k in range(3):
        P.adventskalender(f"t_kalender_{k}", loc=(kx_, ky_ - 0.06 + 0.05 * k, THEKE_Z + 0.27 + 0.02 * k),
                          rot=(-12, 0, 0), s=0.9)
    # Rückwand hinter der Theke: Regale mit Snacks, Plakat „Heiße Wurst“, Uhr
    for k, z in enumerate((1.2, 1.62, 2.04)):
        T.box(f"t_rueckregal_{k}", (3.2, 0.3, 0.03), T.mat("T_regal", "#8a6a4a"), loc=(1.3, Y1 - 0.2, z), line=0.004)
        _snacks(f"t_rueckware_{k}", -0.25, 2.85, Y1 - 0.21, z + 0.015, rnd, tiefe=0.2)
    T.plane("t_plakat", (0.6, 0.8), T.mat("T_plakat", "#ffffff", tex=P._os.path.join(P._A, "tanke_plakat.png")),
            loc=(-1.15, Y1 - 0.065, 1.75), rot=(90, 0, 0))
    T.cylinder("t_uhr", 0.17, 0.04, T.mat("T_uhr", "#fbfbf6"), loc=(-2.35, Y1 - 0.07, 2.3), line=0.005, axis="Y")
    T.box("t_uhr_zeiger_h", (0.016, 0.01, 0.1), T.mat("T_zeiger", "#1c1d22"), loc=(-2.35, Y1 - 0.095, 2.34), line=0)
    o = T.box("t_uhr_zeiger_m", (0.012, 0.01, 0.14), T.mat("T_zeiger", "#1c1d22"), loc=(-2.32, Y1 - 0.095, 2.28), line=0)
    o.rotation_euler[1] = math.radians(-115)
    # Wandregal links mit Autozubehör (Front +X)
    holz = T.mat("T_regal", "#8a6a4a")
    T.box("t_regal_rueck", (0.04, REGAL_Y[1] - REGAL_Y[0], 2.1), T.mat("T_regalrueck", "#dfe3ea"),
          loc=(X0 + 0.08, sum(REGAL_Y) / 2, 1.05), line=0.003)
    for k, z in enumerate(REGAL_Z):
        T.box(f"t_regal_boden_{k}", (0.42, REGAL_Y[1] - REGAL_Y[0], 0.03), holz, loc=(REGAL_X, sum(REGAL_Y) / 2, z),
              line=0.004)
    _ware("t_ware_kanister_0", REGAL_X, REGAL_Y[0] + 0.05, REGAL_Y[1], REGAL_Z[0] + 0.015, rnd, "kanister")
    _ware("t_ware_kanister_1", REGAL_X, REGAL_Y[0] + 0.05, REGAL_Y[1], REGAL_Z[1] + 0.015, rnd, "kanister")
    _ware("t_ware_oel", REGAL_X, REGAL_Y[0] + 0.05, REGAL_Y[1], REGAL_Z[2] + 0.015, rnd, "oel")
    _ware("t_ware_kabel", REGAL_X, REGAL_Y[0] + 0.05, REGAL_Y[1], REGAL_Z[3] + 0.015, rnd, "kabel")
    T.box("t_regal_schild", (0.02, 1.2, 0.2), T.mat("T_schild_auto", "#1f5fae"), loc=(X0 + 0.11, sum(REGAL_Y) / 2, 2.3),
          line=0.003)
    # Mittelregal (Gondel) mit Snacks auf beiden Seiten
    gx, gy = GONDEL
    T.box("t_gondel", (0.5, 2.0, 1.45), T.mat("T_gondel", "#e4e7ec"), loc=(gx, gy, 0.725), line=0.005)
    for k, z in enumerate((0.25, 0.68, 1.11)):
        for sx in (-1, 1):
            T.box(f"t_gondel_boden_{k}_{sx}", (0.2, 2.0, 0.025), holz, loc=(gx + sx * 0.35, gy, z), line=0.003)
            _snacks_y(f"t_gondel_ware_{k}_{sx}", gx + sx * 0.36, gy - 0.95, gy + 0.95, z + 0.012, rnd, tiefe=0.17)
    T.box("t_gondel_dach", (0.62, 2.06, 0.05), rotband, loc=(gx, gy, 1.47), line=0.004)
    # Haken mit Nackenkissen an der Stirnseite (zur Tür)
    nx, ny = NACKEN
    T.box("t_nacken_brett", (0.5, 0.04, 0.9), T.mat("T_lochwand", "#c9ced6"), loc=(nx, gy - 1.02, 0.95), line=0.003)
    for k, (dx, dz, farbe) in enumerate(((-0.12, 1.22, "#ff9f1c"), (0.12, 1.22, "#3fb7e8"), (-0.12, 0.86, "#e64592"),
                                         (0.12, 0.86, "#7ed957"))):
        P.nackenkissen(f"t_nacken_{k}", loc=(nx + dx, gy - 1.09, dz), rot=(90, 0, 0), s=0.75, farbe=farbe)
    # Getränkekühlschrank rechts
    T.box("t_kuehl_korpus", (0.7, 2.4, 2.1), T.mat("T_kuehl", "#e8ecf2"), loc=(KUEHL_X + 0.05, 0.3, 1.05), line=0.007)
    T.box("t_kuehl_innen", (0.02, 2.2, 1.8), T.mat("T_kuehl_innen", "#f5fbff"), loc=(KUEHL_X - 0.31, 0.3, 1.1), line=0)
    flaschen = ["#e64545", "#3f8fe0", "#ff8a30", "#45b864", "#f2c230"]
    for r, z in enumerate((0.35, 0.8, 1.25, 1.7)):
        for k in range(12):
            c = flaschen[(r * 3 + k) % 5]
            T.cylinder(f"t_flasche_{r}_{k}", 0.045, 0.3, T.mat(f"K_fl_{c}", c),
                       loc=(KUEHL_X - 0.36, -0.68 + k * 0.175, z + 0.15), line=0.003, segs=10)
    for k, y in enumerate((-0.82, 0.3, 1.42)):
        T.box(f"t_kuehl_rahmen_{k}", (0.06, 0.05, 2.0), T.mat("T_rahmen2", "#9aa0aa"), loc=(KUEHL_X - 0.3, y, 1.05),
              line=0.003)
    # Zeitungsständer unter dem Fenster
    T.box("t_zeitung", (1.1, 0.3, 0.7), T.mat("T_zeitung_st", "#5a6070"), loc=(2.3, Y0 + 0.3, 0.35), line=0.004)
    for k in range(5):
        T.box(f"t_zeitung_{k}", (0.19, 0.03, 0.26), T.mat(f"T_heft_{k}", ["#f2b134", "#e64545", "#3f8fe0", "#f4f4f0",
                                                                         "#45b864"][k]),
              loc=(1.86 + 0.22 * k, Y0 + 0.16, 0.78), line=0.002)
    # Weihnachtsdeko: Lichterkette über der Theke
    P.lichterkette("tlichter", lichter_punkte(), 30, r=0.045, teil="statisch")


def lichter_punkte():
    pts = []
    for k in range(13):
        x = -0.5 + 3.6 * k / 12
        pts.append((x, Y1 - 0.12, 2.48 if k % 2 == 0 else 2.33))
    return pts


def _zapfsaeule(name, x, y):
    weiss, rot = T.mat("A_saeule", "#eef0f3"), T.mat("L_saeule_rot", "#cf2a33")
    T.box(f"{name}_k", (0.62, 0.42, 1.55), weiss, loc=(x, y, 0.15 + 0.775), line=0.006, bevel=0.03)
    T.box(f"{name}_band", (0.64, 0.44, 0.16), rot, loc=(x, y, 1.62), line=0.004)
    for sx in (-1, 1):   # Anzeige und Zapfpistole auf beiden Seiten (zur Fahrspur, ±X)
        T.box(f"{name}_anzeige_{sx}", (0.02, 0.3, 0.22), T.mat("L_anzeige", "#9ff0c0"), loc=(x + sx * 0.315, y, 1.28),
              line=0.002)
        T.box(f"{name}_halter_{sx}", (0.06, 0.16, 0.2), T.mat("A_halter", "#2b2f38"), loc=(x + sx * 0.33, y + 0.08, 0.85),
              line=0.003)
        T.box(f"{name}_pistole_{sx}", (0.08, 0.06, 0.16), T.mat("A_pistole", "#1c1e24"),
              loc=(x + sx * 0.37, y + 0.08, 0.8), line=0.003)
        P._stab(f"{name}_schlauch_{sx}", (x + sx * 0.37, y + 0.08, 0.72), (x + sx * 0.4, y + 0.2, 0.25), 0.02,
                T.mat("A_schlauch", "#1c1e24"), None, 0.002)
        P._stab(f"{name}_schlauch2_{sx}", (x + sx * 0.4, y + 0.2, 0.25), (x + sx * 0.3, y + 0.21, 1.1), 0.02,
                T.mat("A_schlauch", "#1c1e24"), None, 0.002)


def _baum(name, x, y, h=4.5):
    T.cylinder(f"{name}_stamm", 0.15, 0.8, T.mat("A_stamm", "#5a3a24"), loc=(x, y, 0.4), line=0.004)
    for k, (z, r) in enumerate(((1.2, 1.3), (2.2, 1.0), (3.1, 0.7))):
        T.cylinder(f"{name}_kegel_{k}", r * h / 4.5, 1.4 * h / 4.5, T.mat("A_tanne", "#2f6b46"), loc=(x, y, z * h / 4.5),
                   line=0.006, r2=0.0, segs=12)
        T.cylinder(f"{name}_schnee_{k}", r * h / 4.5 * 0.55, 0.45 * h / 4.5, T.mat("H_schnee_t", "#eef3fa"),
                   loc=(x, y, (z + 0.5) * h / 4.5), line=0.0, r2=0.0, segs=12)


def aussen():
    with Nacht():
        # Boden: Asphalt, unter dem Dach heller (Licht), Schnee am Rand
        T.box("a_asphalt", (60, 40, 0.1), T.mat("A_asphalt", "#4a505c"), loc=(0, -18.0, -0.06), line=0)
        T.box("a_lichtfeld", (DACH_B + 1.0, DACH_T + 1.6, 0.02), T.mat("H_lichtfeld", "#9aa2b0"),
              loc=(DACH[0], DACH[1], -0.004), line=0)
        T.box("a_gehweg", (12.0, 1.4, 0.12), T.mat("H_gehweg", "#b8bec8"), loc=(0, Y0 - 0.75, -0.05), line=0)
        for k, (x, y, sx, sy) in enumerate(((-9.0, -6.0, 5.0, 3.0), (9.5, -5.5, 4.0, 2.6), (-8.0, -16.5, 6.0, 2.8),
                                            (10.5, -17.0, 5.0, 3.0))):
            T.ellipsoid(f"a_schneehaufen_{k}", (sx, sy, 1.1), T.mat("H_schnee", "#eef3fa"), loc=(x, y, -0.1), line=0.008)
        # Außenhaut des Shops (nachtblau) mit Dach und Schnee
        haut = T.mat("A_haut", "#e9e4da")
        ya = Y0 - 0.06
        T.box("a_vorn_l", (TUER_X[0] - X0 + 0.12, 0.06, H + 0.4), haut, loc=((X0 - 0.12 + TUER_X[0]) / 2, ya, (H + 0.4) / 2),
              line=0.004)
        T.box("a_vorn_tuersturz", (TUER_X[1] - TUER_X[0], 0.06, H + 0.4 - 2.25), haut,
              loc=(sum(TUER_X) / 2, ya, (H + 0.4 + 2.25) / 2), line=0.004)
        T.box("a_vorn_steg", (FENSTER_X[0] - TUER_X[1], 0.06, H + 0.4), haut,
              loc=((TUER_X[1] + FENSTER_X[0]) / 2, ya, (H + 0.4) / 2), line=0.004)
        T.box("a_vorn_bruestung", (FENSTER_X[1] - FENSTER_X[0], 0.06, FENSTER_Z[0]), haut,
              loc=(sum(FENSTER_X) / 2, ya, FENSTER_Z[0] / 2), line=0.004)
        T.box("a_vorn_sturz", (FENSTER_X[1] - FENSTER_X[0], 0.06, H + 0.4 - FENSTER_Z[1]), haut,
              loc=(sum(FENSTER_X) / 2, ya, (H + 0.4 + FENSTER_Z[1]) / 2), line=0.004)
        T.box("a_vorn_r", (X1 + 0.12 - FENSTER_X[1], 0.06, H + 0.4), haut,
              loc=((FENSTER_X[1] + X1 + 0.12) / 2, ya, (H + 0.4) / 2), line=0.004)
        T.box("a_seite_w", (0.06, D + 0.12, H + 0.4), haut, loc=(X0 - 0.09, 0, (H + 0.4) / 2), line=0.004)
        T.box("a_seite_o", (0.06, D + 0.12, H + 0.4), haut, loc=(X1 + 0.09, 0, (H + 0.4) / 2), line=0.004)
        T.box("a_rueck", (W + 0.24, 0.06, H + 0.4), haut, loc=(0, Y1 + 0.09, (H + 0.4) / 2), line=0.004)
        T.box("a_dach", (W + 0.5, D + 0.5, 0.25), T.mat("A_dachrand", "#3a3f4a"), loc=(0, 0, H + 0.45), line=0.005)
        T.box("a_dach_schnee", (W + 0.4, D + 0.4, 0.12), T.mat("H_schnee", "#eef3fa"), loc=(0, 0, H + 0.62), line=0.004)
        # Tankdach auf vier Stützen, Unterseite leuchtet, Leuchtband rundum
        dx, dy = DACH
        T.box("a_dach_k", (DACH_B, DACH_T, 0.6), T.mat("A_tankdach", "#d9dde4"), loc=(dx, dy, DACH_Z + 0.3), line=0.008)
        T.box("a_dach_schnee2", (DACH_B - 0.2, DACH_T - 0.2, 0.15), T.mat("H_schnee", "#eef3fa"),
              loc=(dx, dy, DACH_Z + 0.66), line=0.004)
        for i in range(3):
            for j in range(2):
                T.box(f"a_dachlicht_{i}_{j}", (2.2, 1.1, 0.02), T.mat("L_dachlicht", "#fffbe8"),
                      loc=(dx - 3.4 + 3.4 * i, dy - 1.5 + 3.0 * j, DACH_Z - 0.012), line=0)
        for x in (-2.3, 2.9):
            for y in (dy + 2.6, dy - 2.6):
                T.box(f"a_stuetze_{x}_{y}", (0.34, 0.34, DACH_Z), T.mat("A_stuetze", "#e4e7ec"),
                      loc=(x, y, DACH_Z / 2), line=0.005)
        for k, (x, y) in enumerate(INSELN):
            T.box(f"a_insel_{k}", (1.0, 3.6, 0.15), T.mat("H_insel", "#c4c9d2"), loc=(x, y, 0.075), line=0.004)
            for sy in (-1, 1):
                T.box(f"a_poller_{k}_{sy}", (0.16, 0.16, 0.7), T.mat("L_poller", "#f2c230"),
                      loc=(x, y + sy * 1.72, 0.35), line=0.003)
        for k, (x, y) in enumerate(SAEULEN):
            _zapfsaeule(f"a_saeule_{k}", x, y)
        # Preismast
        px, py = PREISMAST
        T.box("a_mast", (0.3, 0.3, 3.2), T.mat("A_mast", "#5a6070"), loc=(px, py, 1.6), line=0.004)
        # Bäume, Mond, Häuser in der Ferne
        for k, (x, y, h) in enumerate(((-9.5, 3.5, 5.0), (-7.5, 6.0, 4.0), (8.5, 4.0, 5.5), (10.5, 7.0, 4.2),
                                       (-12.0, -9.0, 4.6), (13.0, -11.0, 5.0))):
            _baum(f"a_baum_{k}", x, y, h)
        T.ellipsoid("a_mond", (7.0, 7.0, 7.0), T.mat("L_mond", "#f6f1d8"), loc=(-40.0, 120.0, 60.0), line=0)
        for k, (x, w, h) in enumerate(((-30, 9, 7), (-18, 8, 9), (18, 10, 8), (31, 8, 6))):
            T.box(f"a_haus_{k}", (w, 6, h), T.mat("A_haus", "#5b6478"), loc=(x, 22.0, h / 2), line=0.006)
            for j in range(3):
                T.box(f"a_haus_{k}_fenster_{j}", (0.9, 0.05, 1.1), T.mat("L_fenster", "#ffd27a"),
                      loc=(x - w / 3 + j * w / 3, 18.97, h * 0.55), line=0)
    # Leuchtschilder (Texturen bleiben hell): über dem Eingang, Band am Tankdach, Preistafel
    T.plane("a_schild", (4.4, 0.7), T.mat("L_schild", "#ffffff", tex=P._os.path.join(P._A, "tanke_schild.png")),
            loc=(-0.2, Y0 - 0.3, 2.9), rot=(90, 0, 0))
    dx, dy = DACH
    T.plane("a_dachband_v", (DACH_B, 0.6), T.mat("L_dachband", "#ffffff", tex=P._os.path.join(P._A, "tanke_dach.png")),
            loc=(dx, dy - DACH_T / 2 - 0.01, DACH_Z + 0.3), rot=(90, 0, 0))
    T.plane("a_dachband_h", (DACH_B, 0.6), T.mat("L_dachband", "#ffffff", tex=P._os.path.join(P._A, "tanke_dach.png")),
            loc=(dx, dy + DACH_T / 2 + 0.01, DACH_Z + 0.3), rot=(90, 0, 180))
    for sx in (-1, 1):
        T.plane(f"a_dachband_s{sx}", (DACH_T, 0.6), T.mat("L_dachband", "#ffffff",
                                                          tex=P._os.path.join(P._A, "tanke_dach.png")),
                loc=(dx + sx * (DACH_B / 2 + 0.01), dy, DACH_Z + 0.3), rot=(90, 0, 90 * sx))
    px, py = PREISMAST
    T.box("a_preis_kasten", (1.3, 0.3, 3.1), T.mat("A_preis_k", "#1c2440"), loc=(px, py, 4.6), line=0.005)
    T.plane("a_preis", (1.2, 2.88), T.mat("L_preis", "#ffffff", tex=P._os.path.join(P._A, "tanke_preise.png")),
            loc=(px, py - 0.16, 4.6), rot=(90, 0, 0))


def bauen():
    innen()
    aussen()


def beweglich():
    """Lichterkette (zwei Leuchtgruppen), Münzen auf der Theke (erscheinen einzeln), Wurstzange."""
    out = list(P.lichterkette("tlichter", lichter_punkte(), 30, r=0.045))
    kx, ky = KASSE
    for k in range(8):   # Omas Kleingeld: liegt verteilt vor der Kasse (versteckt, erscheint per Skalierung)
        out.append(P.muenze(f"muenze_{k}", loc=(kx - 0.42 + 0.06 * (k % 4) + 0.01 * (k // 4), ky - 0.26 + 0.05 * (k // 4),
                                                 THEKE_Z + 0.052 + 0.0027 * (k % 3)),
                            gold=(k % 3 != 1)))
    return out
