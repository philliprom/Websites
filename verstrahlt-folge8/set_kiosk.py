"""Set „kiosk“: kleiner, heller Kiosk innen. Theke mit Kasse (Kassierer dahinter), Regale voller Snacks, Getränkekühlschrank,
Glastür mit Glöckchen (beweglich), zwölf Energydosen für die Theke (bewegliche Gruppe, erst ab „zwölf Energy“ sichtbar).

Koordinaten: Raum x −2,6…2,6, y −2,2…2,2, Höhe 2,8. Eingang vorn (−Y) bei x = −1,4, Theke hinten (+Y).
"""
import math
import random

import props as P
import toon as T

W, D, H = 5.2, 4.4, 2.8
TUER = (-1.4, -2.2)
THEKE = (0.3, 1.05)               # Mitte der Theke
KASSIERER = (0.35, 1.72)
OMA = (-1.55, 0.2)
JOGGERIN = (0.95, 0.15)
DOSEN12 = (0.0, 0.92, 1.06)       # Mitte der zwölf Dosen auf der Theke (sichtbar)
VERSTECK = (0.0, 0.92, -6.0)      # Dosen unter dem Boden versteckt
# Folge 4: Weihnachtsware auf der Theke
ELCH = (0.55, 0.9, 1.05)          # singender Elch (Blick −Y, zum Kunden)
KALENDER = (-0.25, 1.0)           # Aufsteller mit Adventskalendern
DUFT = (-0.78, 0.95)              # Ständer mit Duftbäumen


def lichter_punkte():
    """Lichterkette an den Rückregalen hinter dem Kassierer (Bögen)."""
    pts = []
    for k in range(13):
        x = -1.5 + 3.4 * k / 12
        pts.append((x, 1.87, 2.32 if k % 2 == 0 else 2.17))
    return pts


def _snacks(name, x0, x1, y, z, tiefe, front, rnd, n=None):
    """Reihe bunter Packungen auf einem Regalbrett."""
    farben = ["#e64545", "#f2b134", "#3f8fe0", "#45b864", "#9b5bd6", "#f07ab0", "#ffde4a", "#ff8a30"]
    x = x0
    k = 0
    while x < x1 - 0.1:
        b = rnd.uniform(0.11, 0.2)
        h = rnd.uniform(0.18, 0.3)
        T.box(f"{name}_{k}", (b - 0.015, tiefe, h), T.mat(f"K_snack_{farben[k % 8]}", rnd.choice(farben)),
              loc=(x + b / 2, y, z + h / 2), line=0.004)
        x += b
        k += 1


def _snacks_y(name, x, y0, y1, z, tiefe, rnd):
    """Reihe Packungen entlang y (Seitenwandregal)."""
    farben = ["#e64545", "#f2b134", "#3f8fe0", "#45b864", "#9b5bd6", "#f07ab0", "#ffde4a", "#ff8a30"]
    y = y0
    k = 0
    while y < y1 - 0.1:
        b = rnd.uniform(0.11, 0.2)
        h = rnd.uniform(0.18, 0.3)
        T.box(f"{name}_{k}", (tiefe, b - 0.015, h), T.mat(f"K_snack_{rnd.choice(farben)}", rnd.choice(farben)),
              loc=(x, y + b / 2, z + h / 2), line=0.004)
        y += b
        k += 1


def bauen():
    rnd = random.Random(3)
    wand = T.mat("K_wand", "#f4e6c6")
    # Boden: Schachbrettfliesen
    a, b = T.mat("K_fliese_a", "#ddd6c8"), T.mat("K_fliese_b", "#c4bcad")
    n = 0
    for i in range(-6, 6):
        for j in range(-5, 5):
            T.box(f"k_fliese_{n}", (0.5, 0.5, 0.06), a if (i + j) % 2 == 0 else b, loc=(i * 0.5 + 0.25, j * 0.5 + 0.25, -0.03),
                  line=0)
            n += 1
    T.box("k_decke", (W + 0.4, D + 0.4, 0.1), T.mat("K_decke", "#f7f2e6"), loc=(0, 0, H + 0.05), line=0)
    for k, x in enumerate((-1.2, 1.2)):
        T.box(f"k_lampe_{k}", (1.4, 0.24, 0.06), T.mat("K_lampe", "#fffdf2"), loc=(x, 0.2, H - 0.03), line=0.004)
    T.box("k_wand_n", (W, 0.1, H), wand, loc=(0, D / 2 + 0.05, H / 2), line=0)
    T.box("k_wand_w", (0.1, D, H), wand, loc=(-W / 2 - 0.05, 0, H / 2), line=0)
    T.box("k_wand_o", (0.1, D, H), wand, loc=(W / 2 + 0.05, 0, H / 2), line=0)
    # Front mit Tür (x −1,9…−0,9) und großem Fenster (x 0…2,3)
    ys = -D / 2 - 0.05
    tx = TUER[0]
    T.box("k_front_l", (tx - 0.5 + W / 2, 0.1, H), wand, loc=((-W / 2 + tx - 0.5) / 2, ys, H / 2), line=0)
    T.box("k_front_m", (0.9 + 0.0, 0.1, H), wand, loc=(-0.45, ys, H / 2), line=0)
    T.box("k_front_r", (W / 2 - 2.3, 0.1, H), wand, loc=((2.3 + W / 2) / 2, ys, H / 2), line=0)
    T.box("k_front_tueroben", (1.0, 0.1, H - 2.2), wand, loc=(tx, ys, (H + 2.2) / 2), line=0)
    T.box("k_front_fu", (2.3, 0.1, 0.6), wand, loc=(1.15, ys, 0.3), line=0)
    T.box("k_front_fo", (2.3, 0.1, 0.5), wand, loc=(1.15, ys, H - 0.25), line=0)
    hell = T.mat("K_draussen", "#fff3c8")
    T.plane("k_draussen", (6.0, 3.2), hell, loc=(0, -D / 2 - 0.6, 1.5), rot=(90, 0, 180))
    rahmen = T.mat("K_rahmen", "#2b2d33")
    for nm, sz, lc in (("fu", (2.4, 0.08, 0.06), (1.15, ys + 0.06, 0.6)), ("fo", (2.4, 0.08, 0.06), (1.15, ys + 0.06, H - 0.5)),
                       ("fl", (0.06, 0.08, H - 1.1), (0.0, ys + 0.06, (H - 1.1) / 2 + 0.6)),
                       ("fr", (0.06, 0.08, H - 1.1), (2.3, ys + 0.06, (H - 1.1) / 2 + 0.6))):
        T.box(f"k_fensterrahmen_{nm}", sz, rahmen, loc=lc, line=0.004)
    # Theke, Kasse, Süßigkeiten
    tx_, ty_ = THEKE
    T.box("k_theke", (2.8, 0.62, 1.0), T.mat("K_theke", "#b8452c"), loc=(tx_, ty_, 0.5), line=0.008)
    T.box("k_thekenplatte", (2.95, 0.72, 0.05), T.mat("K_platte", "#efe7d6"), loc=(tx_, ty_, 1.025), line=0.006)
    T.box("k_kasse", (0.44, 0.36, 0.2), T.mat("K_kasse", "#2a2c31"), loc=(tx_ + 0.75, ty_ + 0.05, 1.15), line=0.006,
          bevel=0.01)
    o = T.box("k_kasse_display", (0.3, 0.03, 0.14), T.mat("K_display", "#5fe39a"), loc=(tx_ + 0.75, ty_ - 0.1, 1.32),
              line=0.004)
    o.rotation_euler[0] = math.radians(-20)
    for k in range(6):
        T.box(f"k_suess_{k}", (0.09, 0.09, 0.16), T.mat(f"K_suess_{k}", ["#e64545", "#ffde4a", "#3f8fe0", "#45b864",
                                                                         "#f07ab0", "#ff8a30"][k]),
              loc=(tx_ - 1.25 + k * 0.1, ty_ - 0.2, 1.13), line=0.003)
    # Rückwand hinter dem Kassierer: Regal mit Packungen, Schild
    for k, z in enumerate((1.15, 1.6, 2.05)):
        T.box(f"k_rueckregal_{k}", (3.4, 0.3, 0.03), T.mat("K_regal", "#8a6a4a"), loc=(0.2, D / 2 - 0.15, z), line=0.005)
        _snacks(f"k_rueckware_{k}", -1.45, 1.85, D / 2 - 0.16, z + 0.015, 0.22, -1, rnd)
    # linke Wand: Regal mit Snacks
    for k, z in enumerate((0.35, 0.8, 1.25, 1.7)):
        T.box(f"k_regal_w_{k}", (0.4, 2.6, 0.03), T.mat("K_regal", "#8a6a4a"), loc=(-W / 2 + 0.2, 0.2, z), line=0.005)
        _snacks_y(f"k_ware_w_{k}", -W / 2 + 0.2, -1.05, 1.45, z + 0.015, 0.3, rnd)
    # rechte Wand: Getränkekühlschrank (Glas weggelassen), Reihen Flaschen und Dosen
    kx = W / 2 - 0.35
    T.box("k_kuehl_korpus", (0.7, 1.6, 2.1), T.mat("K_kuehl", "#e8ecf2"), loc=(kx + 0.05, 0.8, 1.05), line=0.008)
    T.box("k_kuehl_innen", (0.02, 1.4, 1.8), T.mat("K_kuehl_innen", "#f5fbff"), loc=(kx - 0.31, 0.8, 1.1), line=0)
    flaschen = ["#e64545", "#3f8fe0", "#ff8a30", "#45b864", "#4fe04a"]
    for r, z in enumerate((0.35, 0.8, 1.25, 1.7)):
        for k in range(8):
            y = 0.18 + k * 0.175
            c = flaschen[(r * 3 + k) % 5] if r != 2 else "#4fe04a"
            T.cylinder(f"k_flasche_{r}_{k}", 0.045, 0.32 if r != 2 else 0.14, T.mat(f"K_fl_{c}", c),
                       loc=(kx - 0.36, y, z + (0.16 if r != 2 else 0.07)), line=0.003, segs=10)
    T.box("k_kuehl_rahmen", (0.06, 1.62, 0.08), T.mat("K_rahmen2", "#9aa0aa"), loc=(kx - 0.3, 0.8, 2.08), line=0.004)
    # Folge 4: Adventskalender-Aufsteller, Duftbaum-Ständer, Lichterkette (Kabel und dunkle Birnen)
    kx_, ky_ = KALENDER
    T.box("k_kalender_kiste", (0.4, 0.22, 0.1), T.mat("K_kiste", "#d8b77a"), loc=(kx_, ky_, 1.1), line=0.004)
    for k in range(3):
        P.adventskalender(f"k_kalender_{k}", loc=(kx_, ky_ - 0.06 + 0.05 * k, 1.27 + 0.02 * k), rot=(-12, 0, 0), s=0.9)
    dx_, dy_ = DUFT
    st = T.mat("K_staender", "#c9ced6")
    T.cylinder("k_duftstange", 0.01, 0.5, st, loc=(dx_, dy_, 1.3), line=0.002, segs=8)
    T.box("k_duftquer", (0.36, 0.015, 0.015), st, loc=(dx_, dy_, 1.55), line=0.002)
    T.cylinder("k_duftfuss", 0.08, 0.02, st, loc=(dx_, dy_, 1.06), line=0.002, segs=16)
    for k, x in enumerate((-0.15, -0.075, 0.0, 0.075, 0.15)):
        P.duftbaum(f"k_duftbaum_{k}", loc=(dx_ + x, dy_ - 0.01, 1.545), rot=(0, 0, 8 * (k - 2)), s=1.0)
    P.lichterkette("klichter", lichter_punkte(), 30, r=0.045, teil="statisch")
    # Plakat, Uhr
    T.box("k_plakat", (0.02, 0.8, 0.6), T.mat("K_plakat", "#ffde4a"), loc=(-W / 2 + 0.01, -1.6, 2.15), line=0.004)
    T.cylinder("k_uhr", 0.18, 0.04, T.mat("K_uhr", "#fbfbf6"), loc=(-1.0, D / 2 - 0.03, 2.35), line=0.006, axis="Y")


def beweglich():
    """Glastür (Scharnier links, öffnet nach innen), Glöckchen, zwölf Dosen (versteckt)."""
    out = []
    tx, ty = TUER
    tuer = T.empty("kiosk_tuer", (tx - 0.5, ty + 0.02, 0.0))
    T.box("kiosk_tuer_rahmen", (1.0, 0.06, 2.2), T.mat("K_rahmen", "#2b2d33"), loc=(0.5, 0, 1.1), parent=tuer, line=0.006)
    T.box("kiosk_tuer_glas", (0.84, 0.065, 2.0), T.mat("K_glas", "#d8f0fa"), loc=(0.5, 0, 1.1), parent=tuer, line=0)
    T.box("kiosk_tuer_griff", (0.05, 0.12, 0.45), T.mat("K_griff", "#c9ced6"), loc=(0.86, 0.06, 1.1), parent=tuer,
          line=0.004)
    out.append(tuer)
    glocke = T.empty("gloeckchen", (tx, ty + 0.12, 2.32))
    T.box("gloeckchen_halter", (0.02, 0.1, 0.02), T.mat("K_halter", "#6e6a63"), loc=(0, -0.05, 0.05), parent=glocke, line=0)
    T.ellipsoid("gloeckchen_form", (0.12, 0.12, 0.14), T.mat("K_gold", "#e0b43a"), loc=(0, -0.1, -0.04), parent=glocke,
                line=0.004)
    out.append(glocke)
    dosen = T.empty("dosen12", VERSTECK)
    gruen = T.mat("Dose_gruen", "#4fe04a")
    band = T.mat("Dose_band", "#f4f4f0")
    deckel = T.mat("Dose_deckel", "#b9bec6")
    for k in range(12):
        x = -0.3 + (k % 4) * 0.2
        y = -0.09 + (k // 4) * 0.09 - 0.0
        piv = T.empty(f"dosen12_{k}", (x, y, 0.07), dosen)
        T.cylinder(f"dosen12_{k}_koerper", 0.04, 0.14, gruen, parent=piv, line=0.004, segs=14)
        T.cylinder(f"dosen12_{k}_band", 0.0405, 0.035, band, loc=(0, 0, 0.014), parent=piv, line=0, segs=14)
        T.cylinder(f"dosen12_{k}_deckel", 0.034, 0.01, deckel, loc=(0, 0, 0.073), parent=piv, line=0.003, segs=14)
    out.append(dosen)
    # Folge 4: singender Elch (Kopf, Maul, Nase eigene Drehpunkte), Lichterkette (zwei Leuchtgruppen)
    out.append(P.elch("elch", loc=ELCH, rot=-8))
    import bpy
    for k in ("elch_kopf", "elch_maul", "elch_nase"):
        out.append(bpy.data.objects[k])
    out += list(P.lichterkette("klichter", lichter_punkte(), 30, r=0.045))
    out.append(P.adventskalender("kalkasse", loc=(0, 0.9, -6.0), s=0.9))   # hält der Kassierer hoch
    return out
