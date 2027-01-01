"""Set „zimmer“ (Folge 5: Kaktus mit Lametta, Kalender DEZEMBER, Baumsuche am Monitor, der Riese im Zimmer):
dunkles Gamer-Zimmer. Zwei Monitore (Spiel, Chat), Dosen überall, Pizzakarton, Bett, Mini-Kühlschrank
(leer, Tür beweglich), Fenster mit Rollladen (beweglich), Kalender, Poster, Neon-Leiste.
Folge 2: draußen ist Nacht (6. Dezember, halb fünf): verschneite Straße, gegenüber ein Haus mit erleuchteten Fenstern
und rot-grüner Lichterkette (zwei bewegliche Leuchtgruppen), Mond. Dazu beweglich: Nikolausstiefel und Papierchen
(Ende: Stiefel leer gegessen).

Koordinaten: Raum x −2,1…2,1, y −2…2, Höhe 2,6. Schreibtisch an der Nordwand (+Y), der Gamer sitzt davor mit Blick +Y.
"""
import math
import os

import props as P
import toon as T
from nacht import Nacht

HERE = os.path.dirname(os.path.abspath(__file__))
A = os.path.join(HERE, "assets")

W, D, H = 4.2, 4.0, 2.6
SITZ = (0.0, 0.92, 0.0)            # Wurzel des sitzenden Gamers (rot 180: Blick zum Schreibtisch)
MONI = [(-0.36, 1.80, 12.0), (0.36, 1.80, -12.0)]   # (x, y, Drehung) der Monitore
KUEHL = (1.80, 1.15)               # Mitte des Kühlschranks (an der Ostwand, Tür zeigt nach −X)
KUEHL_TUER = (1.545, 0.90)         # Scharnier vorn links
KUEHL_H = 1.70                     # hoher Kühlschrank (Kamera passt aufs oberste Fach)
KUEHL_FAECHER = (0.44, 0.86, 1.26)
FENSTER = (-2.1, 0.45, 1.55)       # Mitte der Fensteröffnung in der Westwand (Breite 1,2, Höhe 1,3)
F_B, F_H, F_U = 1.2, 1.3, 0.9      # Fensterbreite, -höhe, Brüstung
ROLL_AUF = 1.32                    # Rollladen-Versatz in z: 0 = ganz unten (zu); +1,32 = ganz oben (offen)
ROLL_START = 0.0                   # Folge 3: ganz zu (Tag sieben, kein Licht von draußen)
TUER = (1.25, -2.0)
NOTIZ = (-0.56, 1.37, 0.7735)      # Folge 4: Notizblock (Mitte, liegt flach links neben der Tastatur)
NOTIZ_GR = (0.17, 0.226)
NOTIZ_ROT = 10.0
TUETE = (-0.8, -1.55, 0.17)        # Folge 4: Kiosk-Tüte neben dem Bett (Boden), Elch schaut heraus
KAKTUS = (-0.8, 1.86, 0.77)        # Folge 5: Kaktus mit Lametta (letztes Jahr der „Baum“), hinten links auf dem Tisch
ZBAUM = (0.95, -0.75)              # Folge 5: Stammfuß des Riesen im Zimmer (Spitze unter der Decke nach −X)
BILD_MONI = ("bildschirm_markt.png", "bildschirm_stream.png")   # (links, rechts); S2F2: Spiel, Stream mit 8
STADT = False                     # „In dieser Stadt“: schwarze Abdeckungen vor den Monitoren (beweglich: moni_aus_k,
                                  # Skalierung 0 = an, 1 = aus), kein Riese, kein Stiefel


def _dosen(rnd_seed=5):
    """Leere Energydosen auf Tisch und Boden (eigene Fantasiemarke: neongrün mit weißem Band)."""
    import random
    rnd = random.Random(rnd_seed)
    gruen = T.mat("Dose_gruen", "#4fe04a")
    band = T.mat("Dose_band", "#f4f4f0")
    deckel = T.mat("Dose_deckel", "#b9bec6")
    plaetze = []
    for k in range(9):    # auf dem Tisch (stehend)
        plaetze.append(((-0.85 + 0.21 * k + rnd.uniform(-0.05, 0.05), 1.42 + rnd.uniform(-0.12, 0.2), 0.83), 0, 0))
    for k in range(16):   # auf dem Boden (liegend, verstreut)
        x = rnd.uniform(-1.7, 1.3)
        y = rnd.uniform(-1.6, 1.1)
        if abs(x - SITZ[0]) < 0.45 and abs(y - SITZ[1]) < 0.55:
            continue
        plaetze.append(((x, y, 0.035), 90, rnd.uniform(0, 180)))
    for k, (p, kipp, dreh) in enumerate(plaetze):
        piv = T.empty(f"dose_{k}", p)
        piv.rotation_euler = (math.radians(kipp), 0, math.radians(dreh))
        T.cylinder(f"dose_{k}_koerper", 0.033, 0.122, gruen, parent=piv, line=0.004, segs=14)
        T.cylinder(f"dose_{k}_band", 0.0335, 0.03, band, loc=(0, 0, 0.012), parent=piv, line=0, segs=14)
        T.cylinder(f"dose_{k}_deckel", 0.028, 0.01, deckel, loc=(0, 0, 0.064), parent=piv, line=0.003, segs=14)


GEGEN_X = -12.0                   # Fassade des Hauses gegenüber (schaut nach +X)
SCHREIBTISCH_STIEFEL = (0.8, 1.78, 0.77)   # Folge 4: leerer Nikolausstiefel rechts hinten auf dem Tisch


FEUERWERK = False                  # „Neujahrsmorgen“: Feuerwerk vor dem Fenster (feuer_0…7, je Einstellung gezündet)
N_FEUER = 8


def feuerwerk():
    """Acht Feuerwerksblumen am Himmel vor dem Fenster: je Drehpunkt feuer_<k> 40 leuchtende Funken mit Schweif in zwei
    Kränzen. Die Einstellungen zünden sie (Skalierung 0 → 1) und lassen sie absinken und verlöschen."""
    farben = (("#ffd23f", "#fff4c2"), ("#ff5d6c", "#ffd0d4"), ("#4fd6ff", "#d8f6ff"), ("#7dff7a", "#e2ffe0"),
              ("#ff8ae2", "#ffe0f7"), ("#ffa63f", "#ffe7c4"), ("#b08aff", "#e9deff"), ("#ffffff", "#ffd23f"))
    out = []
    for k in range(N_FEUER):
        piv = T.empty(f"feuer_{k}", (-30, -40, -30))
        fa, fb = farben[k]
        for j in range(40):
            ring = j % 2
            a = 2 * math.pi * j / 40 + 0.2 * k
            r = 1.0 if ring else 0.62
            y, z = r * math.cos(a), r * math.sin(a)
            P._stab(f"feuer_{k}_schweif_{j}", (0, y * 0.45, z * 0.45), (0, y * 0.93, z * 0.93), 0.012, T.mat(f"L_funke_{fa}", fa), piv, 0)
            T.ellipsoid(f"feuer_{k}_funke_{j}", (0.06, 0.075, 0.075), T.mat(f"L_funke_{fb}", fb), loc=(0, y, z), parent=piv, line=0,
                        segs=8, rings=5)
        T.ellipsoid(f"feuer_{k}_kern", (0.06, 0.2, 0.2), T.mat("L_funke_#ffffff", "#ffffff"), parent=piv, line=0, segs=10, rings=6)
        out.append(piv)
    for k in range(4):                 # aufsteigende Raketen
        piv = T.empty(f"steiger_{k}", (-30, -40, -30))
        T.ellipsoid(f"steiger_{k}_kopf", (0.07, 0.09, 0.12), T.mat("L_funke_#ffffff", "#ffffff"), parent=piv, line=0, segs=8, rings=5)
        P._stab(f"steiger_{k}_spur", (0, 0, -0.05), (0, 0.05, -1.1), 0.022, T.mat("L_funke_#ffa63f", "#ffa63f"), piv, 0)
        out.append(piv)
    return out


def _draussen():
    """Blick aus dem Fenster: verschneiter Boden, Straße, Haus gegenüber mit Fenstern und Tür, Himmel, Mond."""
    schnee = T.mat("H_schnee", "#eef3fa")
    T.box("z_aussen_boden", (10.2, 18.0, 0.04), schnee, loc=(-7.1, 0.5, -0.02), line=0)
    T.box("z_aussen_strasse", (4.6, 18.0, 0.05), T.mat("S_asphalt", "#4c5058"), loc=(-6.8, 0.5, -0.01), line=0)
    for k in range(-3, 4):
        T.box(f"z_aussen_linie_{k}", (0.13, 1.6, 0.006), T.mat("S_linie", "#f2f2ee"), loc=(-6.8, 0.5 + k * 3.0, 0.02), line=0)
    fass = T.mat("S_fassade_gegen", "#f0e6d2")
    hh = 8.6
    T.box("z_gegen_haus", (6.0, 18.0, hh), fass, loc=(GEGEN_X - 3.0, 0.5, hh / 2), line=0.012)
    warm = T.mat("L_glas_warm", "#ffd98a")
    dunkel = T.mat("S_glas", "#2c4560")
    rahmen = T.mat("S_rahmen", "#f4f2ec")
    an = {(0, 0), (1, 1), (2, 0), (3, 1), (1, 0)}
    for i, y in enumerate((-3.2, -0.9, 2.1, 4.4)):
        for j, z in enumerate((1.75, 5.8)):
            T.box(f"z_gegen_rahmen_{i}_{j}", (0.08, 1.24, 1.44), rahmen, loc=(GEGEN_X + 0.03, y, z), line=0.008)
            T.box(f"z_gegen_glas_{i}_{j}", (0.09, 1.1, 1.3), warm if (i, j) in an else dunkel, loc=(GEGEN_X + 0.05, y, z),
                  line=0)
            T.box(f"z_gegen_sprosse_{i}_{j}", (0.1, 0.05, 1.3), rahmen, loc=(GEGEN_X + 0.055, y, z), line=0)
            T.box(f"z_gegen_bankschnee_{i}_{j}", (0.16, 1.3, 0.05), schnee, loc=(GEGEN_X + 0.1, y, z - 0.7), line=0.004)
    T.box("z_gegen_tuer", (0.08, 1.05, 2.1), T.mat("S_tuer_gegen", "#7a2a2a"), loc=(GEGEN_X + 0.04, 0.6, 1.05), line=0.008)
    T.box("z_gegen_lampe", (0.1, 0.15, 0.2), T.mat("L_lampe", "#fff2c4"), loc=(GEGEN_X + 0.07, 1.4, 2.2), line=0.005)
    for s_ in (-1, 1):   # Schneedach
        o = T.box(f"z_gegen_dach_{s_}", (4.0, 18.4, 0.18), T.mat("H_schnee_dach", "#e6edf5"),
                  loc=(GEGEN_X - 3.0 + s_ * 1.5, 0.5, hh + 1.2), line=0.012)
        o.rotation_euler[1] = math.radians(-s_ * 38)
    P.lichterkette("lichter", lichterkette_punkte(), 46, r=0.075, teil="statisch")
    T.plane("z_himmel", (90.0, 60.0), T.mat("L_himmel", "#0b1330"), loc=(-45.0, 0.5, 20.0), rot=(90, 0, -90))
    T.cylinder("z_mond", 2.2, 0.2, T.mat("L_mond", "#fff4d2"), loc=(-44.0, -3.5, 15.5), line=0, axis="X", segs=40)


def lichterkette_punkte():
    """Girlande über den Fenstern im Erdgeschoss gegenüber (mit Durchhang), an den Enden herunter (vom Zimmer aus
    durchs Fenster zu sehen)."""
    x = GEGEN_X + 0.16
    y0, y1, z = -6.0, 7.0, 3.35
    pts = [(x, y0, 1.0), (x, y0, z)]
    n = 6
    for k in range(1, n + 1):
        pts.append((x, y0 + (y1 - y0) * (k - 0.5) / n, z - 0.38))
        pts.append((x, y0 + (y1 - y0) * k / n, z))
    pts.append((x, y1, 1.0))
    return pts


def bauen():
    wand = T.mat("Z_wand", "#2e2a48")
    boden = T.mat("Z_boden", "#3d302c")
    decke = T.mat("Z_decke", "#211f32")
    T.box("z_boden", (W + 0.4, D + 0.4, 0.1), boden, loc=(0, 0, -0.05), line=0)
    T.box("z_teppich", (1.9, 1.5, 0.012), T.mat("Z_teppich", "#45305e"), loc=(-0.2, 0.2, 0.006), line=0)
    T.box("z_decke", (W + 0.4, D + 0.4, 0.1), decke, loc=(0, 0, H + 0.05), line=0)
    T.box("z_wand_n", (W, 0.1, H), wand, loc=(0, D / 2 + 0.05, H / 2), line=0)
    T.box("z_wand_s", (W, 0.1, H), wand, loc=(0, -D / 2 - 0.05, H / 2), line=0)
    T.box("z_wand_o", (0.1, D, H), wand, loc=(W / 2 + 0.05, 0, H / 2), line=0)
    # Westwand mit Fensteröffnung
    fx, fy, fz = FENSTER
    y0, y1 = fy - F_B / 2, fy + F_B / 2
    z0, z1 = F_U, F_U + F_H
    xw = -W / 2 - 0.05
    T.box("z_wand_w_unten", (0.1, D, z0), wand, loc=(xw, 0, z0 / 2), line=0)
    T.box("z_wand_w_oben", (0.1, D, H - z1), wand, loc=(xw, 0, (H + z1) / 2), line=0)
    T.box("z_wand_w_links", (0.1, y0 + D / 2, F_H), wand, loc=(xw, (y0 - D / 2) / 2, (z0 + z1) / 2), line=0)
    T.box("z_wand_w_rechts", (0.1, D / 2 - y1, F_H), wand, loc=(xw, (y1 + D / 2) / 2, (z0 + z1) / 2), line=0)
    rahmen = T.mat("Z_rahmen", "#e9e6df")
    for nm, sz, lc in (("u", (0.12, F_B + 0.1, 0.06), (xw + 0.03, fy, z0)), ("o", (0.12, F_B + 0.1, 0.06), (xw + 0.03, fy, z1)),
                       ("l", (0.12, 0.06, F_H), (xw + 0.03, y0, (z0 + z1) / 2)),
                       ("r", (0.12, 0.06, F_H), (xw + 0.03, y1, (z0 + z1) / 2))):
        T.box(f"z_fensterrahmen_{nm}", sz, rahmen, loc=lc, line=0.006)
    T.box("z_fensterbank", (0.22, F_B + 0.2, 0.04), rahmen, loc=(xw + 0.12, fy, z0 - 0.02), line=0.006)
    with Nacht():
        _draussen()
    # Schreibtisch, Monitore, Tastatur, Maus
    holz = T.mat("Z_tisch", "#1d1c22")
    T.box("z_tischplatte", (1.95, 0.72, 0.05), holz, loc=(0, 1.62, 0.745), line=0.008, bevel=0.01)
    for sx in (-1, 1):
        T.box(f"z_tischbein_{sx}", (0.05, 0.6, 0.72), holz, loc=(sx * 0.92, 1.62, 0.36), line=0.006)
    rgb = T.mat("Z_rgb", "#39f08a")
    T.box("z_tastatur", (0.46, 0.15, 0.025), T.mat("Z_tastatur", "#26262e"), loc=(0, 1.40, 0.785), line=0.004,
          bevel=0.004)
    T.box("z_tastatur_rgb", (0.46, 0.012, 0.012), rgb, loc=(0, 1.322, 0.785), line=0)
    T.ellipsoid("z_maus", (0.06, 0.1, 0.035), T.mat("Z_maus", "#26262e"), loc=(0.36, 1.40, 0.785), line=0.004)
    T.box("z_mauspad", (0.3, 0.26, 0.006), T.mat("Z_mauspad", "#5b3aa8"), loc=(0.36, 1.42, 0.772), line=0)
    gehaeuse = T.mat("Z_monitor", "#121216")
    for k, (x, y, rz) in enumerate(MONI):
        piv = T.empty(f"z_monitor_{k}", (x, y, 1.13))
        piv.rotation_euler[2] = math.radians(rz)
        T.box(f"z_monitor_{k}_rahmen", (0.64, 0.035, 0.40), gehaeuse, parent=piv, line=0.006, bevel=0.006)
        tex = os.path.join(A, BILD_MONI[k])
        T.plane(f"z_monitor_{k}_bild", (0.6, 0.355), T.mat(f"Z_bild_{k}", "#7fd8ff", tex=tex), loc=(0, -0.019, 0),
                parent=piv)
        T.box(f"z_monitor_{k}_fuss", (0.06, 0.05, 0.26), gehaeuse, loc=(0, 0.04, -0.27), parent=piv, line=0.005)
        T.box(f"z_monitor_{k}_platte", (0.24, 0.18, 0.015), gehaeuse, loc=(0, 0.02, -0.375), parent=piv, line=0.005)
    # PC-Turm mit Leuchtstreifen
    T.box("z_pc", (0.22, 0.48, 0.48), T.mat("Z_pc", "#18181e"), loc=(0.78, 1.66, 0.24), line=0.006, bevel=0.008)
    T.box("z_pc_rgb", (0.012, 0.4, 0.012), T.mat("Z_pc_rgb", "#c04dff"), loc=(0.665, 1.66, 0.42), line=0)
    # Gamingstuhl (Sitz unter den Oberschenkeln, Lehne hinter dem Rücken)
    lila, schwarz = T.mat("Z_stuhl_lila", "#6b3fd0"), T.mat("Z_stuhl", "#1a1a20")
    sx_, sy_ = SITZ[0], SITZ[1]
    T.box("z_sitz", (0.54, 0.52, 0.1), schwarz, loc=(sx_, sy_ + 0.12, 0.42), line=0.007, bevel=0.03)
    T.box("z_lehne", (0.56, 0.12, 0.9), schwarz, loc=(sx_, sy_ - 0.24, 0.98), line=0.007, bevel=0.04)
    T.box("z_lehne_streifen", (0.12, 0.13, 0.86), lila, loc=(sx_, sy_ - 0.24, 0.98), line=0)
    T.box("z_kopfteil", (0.42, 0.13, 0.16), lila, loc=(sx_, sy_ - 0.25, 1.38), line=0.006, bevel=0.03)
    T.cylinder("z_stuhlsaeule", 0.035, 0.3, schwarz, loc=(sx_, sy_ + 0.1, 0.22), line=0.005)
    for k in range(5):
        a = 2 * math.pi * k / 5
        o = T.box(f"z_stuhlfuss_{k}", (0.32, 0.05, 0.04), schwarz, loc=(sx_ + 0.15 * math.cos(a), sy_ + 0.1 + 0.15 * math.sin(a),
                                                                       0.06), line=0.004)
        o.rotation_euler[2] = a
    # Bett (hinten links), zerwühlte Decke
    T.box("z_bettrahmen", (1.05, 2.0, 0.34), T.mat("Z_bett", "#3a2f3f"), loc=(-1.5, -0.95, 0.17), line=0.007)
    T.box("z_matratze", (1.0, 1.95, 0.16), T.mat("Z_matratze", "#e8e4ea"), loc=(-1.5, -0.95, 0.42), line=0.006,
          bevel=0.03)
    decke_m = T.mat("Z_bettdecke", "#3d6fb8")
    for k, (x, y, s) in enumerate(((-1.45, -1.1, 0.6), (-1.6, -0.6, 0.5), (-1.35, -1.5, 0.45))):
        T.ellipsoid(f"z_bettdecke_{k}", (s * 1.4, s * 1.5, 0.22), decke_m, loc=(x, y, 0.55), line=0.007)
    T.ellipsoid("z_kissen", (0.6, 0.36, 0.16), T.mat("Z_kissen", "#f2f0f4"), loc=(-1.5, -1.75, 0.56), line=0.006)
    # Kühlschrank (hohl, innen hell, leer) – Tür kommt beweglich dazu
    weiss = T.mat("Z_kuehl", "#e6e8ee")
    innen = T.mat("Z_kuehl_innen", "#f6fbff")
    kx, ky = KUEHL
    kh = KUEHL_H
    T.box("z_kuehl_hinten", (0.05, 0.5, kh), weiss, loc=(kx + 0.225, ky, kh / 2), line=0.006)
    T.box("z_kuehl_innenwand", (0.01, 0.42, kh - 0.1), innen, loc=(kx + 0.195, ky, kh / 2), line=0)
    for sy in (-1, 1):
        T.box(f"z_kuehl_seite_{sy}", (0.5, 0.04, kh), weiss, loc=(kx, ky + sy * 0.23, kh / 2), line=0.006)
    T.box("z_kuehl_deckel", (0.5, 0.5, 0.05), weiss, loc=(kx, ky, kh - 0.025), line=0.006)
    T.box("z_kuehl_boden", (0.5, 0.5, 0.06), weiss, loc=(kx, ky, 0.03), line=0.006)
    for k, fz in enumerate(KUEHL_FAECHER):
        T.box(f"z_kuehl_fach_{k}", (0.42, 0.42, 0.012), T.mat("Z_fach", "#c9ced8"), loc=(kx + 0.02, ky, fz), line=0.003)
    T.box("z_kuehl_lampe", (0.03, 0.12, 0.03), T.mat("Z_lampe", "#fffbe0"), loc=(kx + 0.17, ky, kh - 0.09), line=0)
    # einsames Senfglas auf dem obersten Fach (das Einzige im Kühlschrank, vorn im Bild der Kühlschrank-Einstellung)
    T.cylinder("z_senf", 0.032, 0.085, T.mat("Z_senf", "#e5c02a"), loc=(kx - 0.1, ky + 0.13, KUEHL_FAECHER[-1] + 0.049),
               line=0.004, segs=12)
    # Pizzakarton, Kalender, Poster, Neon-Leiste, Tür
    o = T.box("z_pizza", (0.38, 0.38, 0.045), T.mat("Z_pizza", "#c9a36b"), loc=(-0.75, 0.35, 0.025), line=0.006)
    o.rotation_euler[2] = math.radians(18)
    # Folge 5: Wandkalender DEZEMBER (1–9 durchgestrichen), Kaktus mit Lametta auf dem Tisch
    P.kaktus("z_kaktus", loc=KAKTUS, s=1.25)
    T.plane("z_kalender", (0.30, 0.37), T.mat("Z_kalender", "#ffffff", tex=os.path.join(A, "kalender6.png")),
            loc=(-1.05, D / 2 - 0.004, 1.5))
    T.plane("z_poster_1", (0.46, 0.64), T.mat("Z_poster_1", "#ffffff", tex=os.path.join(A, "poster_lvl.png")),
            loc=(1.2, D / 2 - 0.004, 1.55))
    T.plane("z_poster_2", (0.46, 0.64), T.mat("Z_poster_2", "#ffffff", tex=os.path.join(A, "poster_neon.png")),
            loc=(W / 2 - 0.004, -0.7, 1.55), rot=(90, 0, -90))
    T.box("z_neon", (W - 0.1, 0.03, 0.03), T.mat("Z_neon", "#c04dff"), loc=(0, D / 2 - 0.03, H - 0.06), line=0)
    T.box("z_neon_o", (0.03, D - 0.1, 0.03), T.mat("Z_neon", "#c04dff"), loc=(W / 2 - 0.03, 0, H - 0.06), line=0)
    tx, ty = TUER
    T.box("z_tuer", (0.92, 0.06, 2.06), T.mat("Z_tuer", "#d9d2c4"), loc=(tx, ty + 0.02, 1.03), line=0.007)
    T.ellipsoid("z_klinke", (0.12, 0.05, 0.03), T.mat("Z_klinke", "#b9bec6"), loc=(tx - 0.34, ty + 0.07, 1.02), line=0.004)
    _dosen()


def beweglich():
    """Kühlschranktür (Drehpunkt am Scharnier, öffnet nach −X) und Rollladen (Drehpunkt, Verschiebung in z)."""
    weiss = T.mat("Z_kuehl", "#e6e8ee")
    tx, ty = KUEHL_TUER
    tuer = T.empty("kuehl_tuer", (tx, ty, KUEHL_H / 2))
    T.box("kuehl_tuer_blatt", (0.045, 0.5, KUEHL_H), weiss, loc=(0, 0.25, 0), parent=tuer, line=0.006, bevel=0.01)
    T.box("kuehl_tuer_griff", (0.03, 0.03, 0.3), T.mat("Z_griff", "#9aa0aa"), loc=(-0.035, 0.44, 0.1), parent=tuer,
          line=0.004)
    T.box("kuehl_tuer_innen", (0.01, 0.42, KUEHL_H - 0.12), T.mat("Z_kuehl_innen", "#f6fbff"), loc=(0.026, 0.25, 0),
          parent=tuer,
          line=0)
    fx, fy, fz = FENSTER
    roll = T.empty("rollladen", (-W / 2 - 0.02, fy, F_U + F_H / 2))
    lam = T.mat("Z_lamelle", "#bfbab0")
    fuge = T.mat("Z_fuge", "#6e6a63")
    n = 13
    for k in range(n):
        z = -F_H / 2 + (k + 0.5) * F_H / n
        T.box(f"rollladen_lamelle_{k}", (0.03, F_B, F_H / n - 0.008), lam, loc=(0.03, 0, z), parent=roll, line=0)
        T.box(f"rollladen_fuge_{k}", (0.028, F_B, 0.008), fuge, loc=(0.03, 0, z - F_H / (2 * n)), parent=roll, line=0)
    T.box("rollladen_schiene", (0.04, F_B, 0.05), T.mat("Z_schiene", "#8f8a82"), loc=(0.04, 0, -F_H / 2 + 0.02),
          parent=roll, line=0.004)
    T.box("rollladen_gurt", (0.02, 0.04, 0.9), T.mat("Z_gurt", "#d7d2c8"), loc=(-W / 2 + 0.04, fy + F_B / 2 + 0.12, F_U + F_H / 2 - 0.2),
          line=0)
    out = [tuer, roll]
    with Nacht():
        out += list(P.lichterkette("lichter", lichterkette_punkte(), 46, r=0.075))
    if STADT:
        schwarz = T.mat("Z_moni_aus", "#050507")
        for k, (x, y, rz) in enumerate(MONI):
            piv = T.empty(f"moni_aus_{k}", (x, y, 1.13))
            piv.rotation_euler[2] = math.radians(rz)
            T.plane(f"moni_aus_{k}_flaeche", (0.6, 0.355), schwarz, loc=(0, -0.0205, 0), parent=piv)
            piv.scale = (0.001, 0.001, 0.001)
            out.append(piv)
        if FEUERWERK:
            out += feuerwerk()
        return out
    out.append(P.stiefel("stiefel", loc=SCHREIBTISCH_STIEFEL, rot=-25, voll=False))
    # Folge 5: der Riese im Zimmer (anfangs ausgeblendet: Skalierung 0)
    out += P.zimmerbaum("zimmerbaum", loc=(ZBAUM[0], ZBAUM[1], 0.0))   # Baum und Schmuck getrennt
    return out
