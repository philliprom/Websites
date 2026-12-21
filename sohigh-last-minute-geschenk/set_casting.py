"""Set „casting“ für SO HIGH · Staffel 2, Folge 3 „Das Casting“: zwei Orte in einer Szene (weit auseinander).

1. Warteraum mit Maske (um den Ursprung): Stuhlreihe an der Nordwand (Blick −Y) mit dir zwischen Zombie-Komparsen,
   daneben das Filmplakat „DIE UNTOTEN“ und die Tür zum Casting-Raum (Banner „CASTING HEUTE“, Schild „Bitte leise!“).
   An der Ostwand zwei Schminkplätze: Spiegel mit Glühbirnen, Theke mit Pinseln, Farbtöpfen und Perückenkopf, davor
   schwarze Schminkstühle (Blick +X zum Spiegel), Schild „MASKE“. Westwand: Kleiderstange mit zerrissenen Kostümen.
2. Casting-Raum (um CR = (20, 0)): schwarzer Raum mit Vorhängen, hellgrauer Fotohintergrund im Westen, gelbes X auf
   dem Boden (da stehst du), zwei Softboxen, Filmkamera auf dem Stativ, Regietisch mit Filmklappe, Monitor und Kaffee,
   Regiestuhl „REGIE“ (Blick −X). In der Nordwand eine offene Tür zum hellen Flur (dort schauen die Zombies zu).

Koordinaten: rot 0 schaut nach −Y, rot 90 nach +X. Sitzende Figuren stehen mit der Wurzel in der Sitzmitte (Sitz 0,46).
"""
import math
import os
import random

import props as P
import toon as T

HERE = os.path.dirname(os.path.abspath(__file__))
A = os.path.join(HERE, "assets")
H = 2.7
SITZ_Z = 0.46
VERSTECK = (0.0, -80.0, -40.0)

# ------------------------------------------------------------------ 1. Warteraum mit Maske
WX, WY = (-3.5, 3.5), (-2.6, 2.6)
STUHL_Y = 2.15
STUHL_X = (-2.4, -1.7, -1.0, -0.3, 0.4)
GAMER_PLATZ = (STUHL_X[2], STUHL_Y)
PLAKAT = (1.25, WY[1] - 0.012, 1.55)
TUER_C = (2.45, WY[1])                     # Tür zum Casting-Raum (Mitte unten), Nordwand
THEKE_X0 = WX[1] - 0.5                     # Schminktheke an der Ostwand (x 3,0 … 3,5)
THEKE_Z = 0.84
SPIEGEL_Y = (-1.6, -0.2)                   # Mitte der beiden Spiegel
SPIEGEL_Z = 1.5
SCHMINK = [(2.5, y) for y in SPIEGEL_Y]    # Schminkstühle (Blick +X zum Spiegel)

# ------------------------------------------------------------------ 2. Casting-Raum
CR = (20.0, 0.0)
CX, CY = (16.0, 24.0), (-3.5, 3.5)
CH = 3.2
X_MARKE = (17.6, 0.0)                      # gelbes X: hier stehst du (Blick +X zum Regisseur)
REGIETISCH = (21.5, 0.0)                   # Mitte, lang in Y
TISCH_Z = 0.75
REGIESTUHL = (22.05, 0.0)                  # Blick −X
FILMKAMERA = (20.85, 0.85)                 # Stativ, Objektiv zeigt zum X
TUER_N = (17.0, CY[1])                     # offene Tür zum Flur (Nordwand)
SOFTBOX = [(18.95, 1.85), (18.95, -1.85)]


def _tex(datei):
    return T.mat(f"Tex_{datei}", "#ffffff", tex=os.path.join(A, datei))


def _bild(name, datei, size, loc, rot=(90, 0, 0)):
    return T.plane(name, size, _tex(datei), loc=loc, rot=rot)


def _stuhl(name, x, y, rot=0.0, farbe="#3d4a6b"):
    """Wartezimmerstuhl: Schalensitz aus Kunststoff auf Metallbeinen, Lehne hinten (Blick rot)."""
    st = T.empty(name, (x, y, 0))
    st.rotation_euler[2] = math.radians(rot)
    sm = T.mat(f"Stuhl_{farbe}", farbe)
    met = T.mat("Stuhl_metall", "#9aa0a8")
    T.box(f"{name}_sitz", (0.46, 0.44, 0.06), sm, loc=(0, 0, SITZ_Z - 0.01), parent=st, line=0.004, bevel=0.025)
    o = T.box(f"{name}_lehne", (0.46, 0.05, 0.44), sm, loc=(0, 0.21, SITZ_Z + 0.27), parent=st, line=0.004,
              bevel=0.025)
    o.rotation_euler[0] = math.radians(-8)
    for j, (a, b) in enumerate(((-0.19, -0.17), (0.19, -0.17), (-0.19, 0.17), (0.19, 0.17))):
        T.cylinder(f"{name}_bein_{j}", 0.014, SITZ_Z - 0.04, met, loc=(a, b, (SITZ_Z - 0.04) / 2), parent=st,
                   line=0.002, segs=8)
    return st


def _schminkstuhl(name, x, y, rot=90.0):
    """Schwarzer Schminkstuhl: Polster, hohe Lehne, Armlehnen, Chromfuß (Blick rot)."""
    st = T.empty(name, (x, y, 0))
    st.rotation_euler[2] = math.radians(rot)
    leder = T.mat("Schmink_leder", "#1e1f24")
    chrom = T.mat("Chrom", "#c9ced6")
    T.box(f"{name}_sitz", (0.5, 0.5, 0.1), leder, loc=(0, 0, SITZ_Z - 0.03), parent=st, line=0.005, bevel=0.04)
    T.box(f"{name}_lehne", (0.5, 0.09, 0.62), leder, loc=(0, 0.26, SITZ_Z + 0.36), parent=st, line=0.005, bevel=0.04)
    for sx in (-1, 1):
        T.box(f"{name}_arm_{sx}", (0.07, 0.42, 0.06), leder, loc=(sx * 0.28, 0.02, SITZ_Z + 0.2), parent=st,
              line=0.004, bevel=0.02)
        T.cylinder(f"{name}_armstuetze_{sx}", 0.015, 0.2, chrom, loc=(sx * 0.28, 0.02, SITZ_Z + 0.08), parent=st,
                   line=0.002, segs=8)
    T.cylinder(f"{name}_saeule", 0.04, SITZ_Z - 0.1, chrom, loc=(0, 0, (SITZ_Z - 0.1) / 2 + 0.03), parent=st,
               line=0.003, segs=12)
    T.cylinder(f"{name}_fuss", 0.3, 0.03, chrom, loc=(0, 0, 0.015), parent=st, line=0.003, segs=24)
    return st


def _gluehbirnen(name, cx, cy, cz, w, h, normal_x=-1, n_oben=7, n_seite=5):
    """Glühbirnen rings um einen Spiegel an der Ostwand (Spiegel zeigt nach −X)."""
    birne = T.mat("Birne", "#fff4c8")
    fass = T.mat("Birne_fassung", "#d9c79a")
    pts = [(cy - w / 2 + w * k / (n_oben - 1), cz + h / 2 + 0.07) for k in range(n_oben)]
    for sy in (-1, 1):
        pts += [(cy + sy * (w / 2 + 0.07), cz - h / 2 + h * k / (n_seite - 1)) for k in range(n_seite)]
    for k, (y, z) in enumerate(pts):
        T.cylinder(f"{name}_fassung_{k}", 0.022, 0.04, fass, loc=(cx + normal_x * 0.02, y, z), line=0.002,
                   axis="X", segs=10)
        T.ellipsoid(f"{name}_birne_{k}", (0.055, 0.055, 0.055), birne, loc=(cx + normal_x * 0.06, y, z), line=0.002,
                    segs=14, rings=8)


def warteraum():
    wand = T.mat("Wr_wand", "#ddd7e8")
    sockel = T.mat("Wr_sockel", "#5b5670")
    x0, x1 = WX
    y0, y1 = WY
    a, b = T.mat("Wr_boden_a", "#c6c9cf"), T.mat("Wr_boden_b", "#b5b9c1")
    n = 0
    for i in range(int((x1 - x0) / 0.7) + 1):
        for j in range(int((y1 - y0) / 0.7) + 1):
            T.box(f"wr_fliese_{n}", (0.7, 0.7, 0.06), a if (i + j) % 2 == 0 else b,
                  loc=(x0 + 0.35 + i * 0.7, y0 + 0.35 + j * 0.7, -0.03), line=0)
            n += 1
    T.box("wr_decke", (x1 - x0 + 0.4, y1 - y0 + 0.4, 0.1), T.mat("Wr_decke", "#f4f2f6"), loc=(0, 0, H + 0.05),
          line=0)
    for k, (x, y) in enumerate(((-1.8, 0.9), (1.2, 0.9), (-1.8, -1.3), (1.2, -1.3))):
        T.box(f"wr_lampe_{k}", (1.2, 0.3, 0.05), T.mat("Wr_lampe", "#fffdf2"), loc=(x, y, H - 0.025), line=0.004)
    # Nordwand mit Tür zum Casting-Raum
    tx = TUER_C[0]
    T.box("wr_wand_n_l", (tx - 0.5 - x0, 0.1, H), wand, loc=((x0 + tx - 0.5) / 2, y1 + 0.05, H / 2), line=0)
    T.box("wr_wand_n_r", (x1 - tx - 0.5, 0.1, H), wand, loc=((tx + 0.5 + x1) / 2, y1 + 0.05, H / 2), line=0)
    T.box("wr_wand_n_o", (1.0, 0.1, H - 2.1), wand, loc=(tx, y1 + 0.05, (H + 2.1) / 2), line=0)
    T.box("wr_flur", (1.6, 0.1, H), T.mat("Wr_flur", "#2a2a30"), loc=(tx, y1 + 1.2, H / 2), line=0)  # dunkler Flur
    T.box("wr_wand_s", (x1 - x0, 0.1, H), wand, loc=(0, y0 - 0.05, H / 2), line=0)
    T.box("wr_wand_w", (0.1, y1 - y0, H), wand, loc=(x0 - 0.05, 0, H / 2), line=0)
    T.box("wr_wand_o", (0.1, y1 - y0, H), wand, loc=(x1 + 0.05, 0, H / 2), line=0)
    for nm, sz, lc in (("n_l", (tx - 0.5 - x0, 0.02, 0.12), ((x0 + tx - 0.5) / 2, y1 - 0.01, 0.06)),
                       ("n_r", (x1 - tx - 0.5, 0.02, 0.12), ((tx + 0.5 + x1) / 2, y1 - 0.01, 0.06)),
                       ("s", (x1 - x0, 0.02, 0.12), (0, y0 + 0.01, 0.06)),
                       ("w", (0.02, y1 - y0, 0.12), (x0 + 0.01, 0, 0.06))):
        T.box(f"wr_sockel_{nm}", sz, sockel, loc=lc, line=0)
    rahmen = T.mat("Wr_rahmen", "#2b2b33")
    for sx in (-1, 1):
        T.box(f"wr_tuerrahmen_{sx}", (0.07, 0.14, 2.12), rahmen, loc=(tx + sx * 0.5, y1, 1.06), line=0.003)
    T.box("wr_tuerrahmen_o", (1.07, 0.14, 0.07), rahmen, loc=(tx, y1, 2.12), line=0.003)
    _bild("wr_banner", "banner_casting.png", (1.25, 0.25), (tx, y1 - 0.012, 2.38))
    # Stuhlreihe an der Nordwand, Plakat, Uhr
    for k, x in enumerate(STUHL_X):
        _stuhl(f"wr_stuhl_{k}", x, STUHL_Y, 0.0)
    _bild("wr_plakat", "plakat_untoten.png", (0.6, 0.86), PLAKAT)
    T.box("wr_plakat_rahmen", (0.64, 0.012, 0.9), T.mat("Wr_plakatrahmen", "#111114"),
          loc=(PLAKAT[0], y1 - 0.004, PLAKAT[2]), line=0.002)
    T.cylinder("wr_uhr", 0.17, 0.04, T.mat("Wr_uhr", "#fbfbf6"), loc=(-1.0, y1 - 0.02, 2.25), line=0.005, axis="Y")
    T.box("wr_uhr_zeiger", (0.012, 0.01, 0.12), T.mat("Wr_zeiger", "#1b1b1f"), loc=(-1.0, y1 - 0.045, 2.29), line=0)
    # Ostwand: Schminkplätze (Spiegel mit Glühbirnen, Theke, Stühle), Schild „MASKE“
    holz = T.mat("Wr_theke", "#2b2b33")
    platte = T.mat("Wr_platte", "#efe9df")
    y_lo, y_hi = SPIEGEL_Y[0] - 0.75, SPIEGEL_Y[1] + 0.75
    T.box("wr_theke", (x1 - THEKE_X0, y_hi - y_lo, THEKE_Z), holz, loc=((x1 + THEKE_X0) / 2, (y_lo + y_hi) / 2,
                                                                         THEKE_Z / 2), line=0.006)
    T.box("wr_thekenplatte", (x1 - THEKE_X0 + 0.04, y_hi - y_lo + 0.04, 0.04), platte,
          loc=((x1 + THEKE_X0) / 2, (y_lo + y_hi) / 2, THEKE_Z + 0.02), line=0.004)
    glas = _tex("spiegel.png")
    for k, sy in enumerate(SPIEGEL_Y):
        T.box(f"wr_spiegel_rahmen_{k}", (0.03, 0.92, 1.12), T.mat("Wr_spiegelrahmen", "#3a3a44"),
              loc=(x1 - 0.015, sy, SPIEGEL_Z), line=0.003)
        T.plane(f"wr_spiegel_{k}", (0.84, 1.04), glas, loc=(x1 - 0.032, sy, SPIEGEL_Z), rot=(90, 0, -90))
        _gluehbirnen(f"wr_spiegel_{k}", x1 - 0.03, sy, SPIEGEL_Z, 0.84, 1.04)
        _schminkstuhl(f"wr_schminkstuhl_{k}", SCHMINK[k][0], SCHMINK[k][1], 90.0)
    _bild("wr_schild_maske", "schild_maske.png", (1.0, 0.25), (x1 - 0.012, (SPIEGEL_Y[0] + SPIEGEL_Y[1]) / 2, 2.38),
          rot=(90, 0, -90))
    # Schminkzeug auf der Theke
    rnd = random.Random(11)
    farben = ["#8fa384", "#6f7f66", "#5b4a63", "#b9b2a0", "#3a2f2a", "#a33a3a"]
    tz = THEKE_Z + 0.04
    for k in range(10):   # Farbtöpfe
        y = y_lo + 0.2 + k * (y_hi - y_lo - 0.4) / 9 + rnd.uniform(-0.03, 0.03)
        if any(abs(y - sy) < 0.12 for sy in SPIEGEL_Y):
            continue
        c = farben[k % len(farben)]
        T.cylinder(f"wr_topf_{k}", 0.045, 0.05, T.mat(f"Wr_topf_{c}", "#f2f2ee"), loc=(x1 - 0.3, y, tz + 0.025),
                   line=0.002, segs=14)
        T.cylinder(f"wr_topf_farbe_{k}", 0.04, 0.008, T.mat(f"Wr_farbe_{c}", c), loc=(x1 - 0.3, y, tz + 0.052),
                   line=0, segs=14)
    for k, sy in enumerate(SPIEGEL_Y):
        T.cylinder(f"wr_pinselbecher_{k}", 0.045, 0.12, T.mat("Wr_becher", "#c9ced6"), loc=(x1 - 0.16, sy + 0.5,
                                                                                          tz + 0.06),
                   line=0.002, segs=14)
        for j in range(4):   # Pinsel im Becher
            a = j * 1.6
            P._stab(f"wr_pinsel_{k}_{j}", (x1 - 0.16 + 0.015 * math.cos(a), sy + 0.5 + 0.015 * math.sin(a), tz + 0.08),
                    (x1 - 0.16 + 0.05 * math.cos(a), sy + 0.5 + 0.05 * math.sin(a), tz + 0.27), 0.006,
                    T.mat("Wr_pinselstiel", "#c8a06a"), None, 0.0015)
        T.box(f"wr_palette_{k}", (0.22, 0.16, 0.015), T.mat("Wr_palette", "#1e1f24"), loc=(x1 - 0.28, sy - 0.45,
                                                                                        tz + 0.008),
              line=0.002)
        for j, c in enumerate(farben[:4]):
            T.cylinder(f"wr_palette_farbe_{k}_{j}", 0.022, 0.01, T.mat(f"Wr_farbe_{c}", c),
                       loc=(x1 - 0.34 + 0.06 * (j % 2), sy - 0.48 + 0.06 * (j // 2), tz + 0.02), line=0, segs=12)
    # Perückenkopf mit grauer Zottelperücke zwischen den Spiegeln
    pk = (x1 - 0.24, (SPIEGEL_Y[0] + SPIEGEL_Y[1]) / 2)
    T.cylinder("wr_perueckenstaender", 0.02, 0.2, T.mat("Chrom", "#c9ced6"), loc=(pk[0], pk[1], tz + 0.1),
               line=0.002, segs=8)
    T.ellipsoid("wr_perueckenkopf", (0.17, 0.2, 0.25), T.mat("Wr_styropor", "#f4f2ec"), loc=(pk[0], pk[1], tz + 0.32),
                line=0.003)
    T.ellipsoid("wr_peruecke", (0.2, 0.23, 0.17), T.mat("Wr_peruecke", "#8d8a84"), loc=(pk[0] + 0.02, pk[1],
                                                                                     tz + 0.42),
                line=0.003, cut=lambda v: v.z < -0.05)
    # Westwand: Kleiderstange mit zerrissenen Kostümen
    met = T.mat("Stuhl_metall", "#9aa0a8")
    for sy in (-1.7, 0.5):
        T.cylinder(f"wr_stange_fuss_{sy}", 0.02, 1.7, met, loc=(x0 + 0.4, sy, 0.85), line=0.002, segs=8)
    T.cylinder("wr_stange", 0.018, 2.3, met, loc=(x0 + 0.4, -0.6, 1.7), line=0.002, axis="Y", segs=8)
    for k in range(8):
        c = ["#6b5d4f", "#7a4b4b", "#55605a", "#5f5a6e", "#8c8170", "#4a4f58"][k % 6]
        y = -1.5 + k * 0.26
        T.box(f"wr_kostuem_{k}", (0.06, 0.4, 0.75), T.mat(f"Wr_kostuem_{c}", c), loc=(x0 + 0.4, y, 1.28), line=0.003)
        for j in range(3):   # Fransen unten (zerrissen)
            T.box(f"wr_kostuem_{k}_franse_{j}", (0.05, 0.08, 0.1 + 0.07 * ((k + j) % 3)), T.mat(f"Wr_kostuem_{c}", c),
                  loc=(x0 + 0.4, y - 0.13 + 0.13 * j, 0.88 - 0.03 * ((k + j) % 3)), line=0.002)
    # Südwand: Eingang, Wasserspender, Pflanze
    T.box("wr_eingang", (1.0, 0.05, 2.1), T.mat("Wr_tuerblatt", "#f2f0f4"), loc=(-2.4, y0 + 0.02, 1.05), line=0.004)
    T.box("wr_eingang_griff", (0.12, 0.05, 0.03), met, loc=(-2.05, y0 + 0.06, 1.02), line=0.002)
    T.box("wr_wasser", (0.32, 0.32, 1.0), T.mat("Wr_wasserspender", "#f4f4f2"), loc=(0.9, y0 + 0.25, 0.5),
          line=0.004, bevel=0.02)
    T.cylinder("wr_wasser_flasche", 0.13, 0.4, T.mat("Wr_wasser", "#9fd3f2"), loc=(0.9, y0 + 0.25, 1.2), line=0.003,
               segs=20)
    topf = T.mat("Topf_terra", "#c0673a")
    T.cylinder("wr_pflanze_topf", 0.2, 0.36, topf, loc=(2.9, y0 + 0.35, 0.18), line=0.004, segs=20, r2=0.24)
    for k in range(9):
        a = k * 2.4
        T.ellipsoid(f"wr_pflanze_blatt_{k}", (0.32, 0.22, 0.2), T.mat("Blatt_gruen", "#3f8a4a"),
                    loc=(2.9 + 0.22 * math.cos(a), y0 + 0.35 + 0.22 * math.sin(a), 0.9 + 0.08 * (k % 3)), line=0.004)


def _vorhang(name, x0, y0, x1, y1, h, tiefe=0.08):
    """Schwarzer Bühnenvorhang als Falten (abwechselnd dunkel) von (x0, y0) nach (x1, y1)."""
    a, b = T.mat("Vorhang_a", "#2b2740"), T.mat("Vorhang_b", "#363050")
    ln = math.hypot(x1 - x0, y1 - y0)
    n = max(1, int(ln / 0.32))
    for k in range(n):
        t = (k + 0.5) / n
        o = T.box(f"{name}_{k}", (ln / n + 0.01, tiefe if k % 2 else tiefe * 0.6, h), a if k % 2 else b,
                  loc=(x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, h / 2), line=0)
        o.rotation_euler[2] = math.atan2(y1 - y0, x1 - x0)


def _softbox(name, x, y, ziel):
    rot = math.degrees(math.atan2(ziel[0] - x, -(ziel[1] - y)))
    st = T.empty(name, (x, y, 0))
    st.rotation_euler[2] = math.radians(rot)
    met = T.mat("Stativ", "#2b2b30")
    for k in range(3):
        a = k * 2.094
        P._stab(f"{name}_bein_{k}", (0, 0, 0.5), (0.35 * math.cos(a), 0.35 * math.sin(a), 0.0), 0.014, met, st,
                0.002)
    T.cylinder(f"{name}_rohr", 0.018, 1.25, met, loc=(0, 0, 1.12), parent=st, line=0.002, segs=8)
    T.box(f"{name}_kasten", (0.62, 0.32, 0.62), T.mat("Softbox", "#18181c"), loc=(0, 0.05, 1.85), parent=st,
          line=0.004)
    T.box(f"{name}_licht", (0.56, 0.01, 0.56), T.mat("Softbox_licht", "#fffaf0"), loc=(0, -0.115, 1.85), parent=st,
          line=0)
    return st


def casting_raum():
    x0, x1 = CX
    y0, y1 = CY
    cx, cy = CR
    T.box("cr_boden", (x1 - x0, y1 - y0, 0.06), T.mat("Cr_boden", "#3b3946"), loc=(cx, cy, -0.03), line=0)
    for k in range(int((x1 - x0) / 0.8)):   # Bühnenboden: Bretterfugen
        T.box(f"cr_fuge_{k}", (0.01, y1 - y0, 0.002), T.mat("Cr_fuge", "#33313d"), loc=(x0 + 0.8 * (k + 1), cy, 0.001),
              line=0)
    T.box("cr_decke", (x1 - x0, y1 - y0, 0.1), T.mat("Cr_decke", "#1c1a26"), loc=(cx, cy, CH + 0.05), line=0)
    # Vorhänge (Nord mit Türöffnung, Süd, Ost), Westen: Fotohintergrund
    tx = TUER_N[0]
    _vorhang("cr_vorhang_n1", x0, y1, tx - 0.55, y1, CH)
    _vorhang("cr_vorhang_n2", tx + 0.55, y1, x1, y1, CH)
    T.box("cr_tuer_sturz", (1.1, 0.1, CH - 2.15), T.mat("Vorhang_a", "#16161b"), loc=(tx, y1, (CH + 2.15) / 2),
          line=0)
    _vorhang("cr_vorhang_s", x0, y0, x1, y0, CH)
    _vorhang("cr_vorhang_o", x1, y0, x1, y1, CH)
    T.box("cr_wand_w", (0.1, y1 - y0, CH), T.mat("Vorhang_a", "#16161b"), loc=(x0 - 0.05, cy, CH / 2), line=0)
    papier = T.mat("Cr_papier", "#d9d8d2")
    T.box("cr_papier_wand", (0.02, 4.4, 2.9), papier, loc=(x0 + 0.02, cy, 1.45), line=0)
    T.box("cr_papier_boden", (2.6, 4.4, 0.01), papier, loc=(x0 + 1.3, cy, 0.005), line=0)
    T.cylinder("cr_papier_rolle", 0.08, 4.6, T.mat("Cr_rolle", "#3a3a40"), loc=(x0 + 0.1, cy, 2.95), line=0.003,
               axis="Y", segs=16)
    T.plane("cr_x", (0.55, 0.55), _tex("boden_x.png"), loc=(X_MARKE[0], X_MARKE[1], 0.012), rot=(0, 0, 0))
    # Flur hinter der Tür (hell)
    # Querflur (breit in X): die Zombies rennen seitlich aus dem Bild
    T.box("cr_flur_boden", (8.0, 2.0, 0.06), T.mat("Cr_flur_boden", "#b9b0a0"), loc=(tx, y1 + 1.0, -0.03), line=0)
    T.box("cr_flur_wand", (8.0, 0.1, CH), T.mat("Cr_flur", "#efe6d2"), loc=(tx, y1 + 2.0, CH / 2), line=0)
    T.box("cr_flur_decke", (8.0, 2.0, 0.1), T.mat("Cr_flur_decke", "#f7f2e6"), loc=(tx, y1 + 1.0, CH + 0.05), line=0)
    for k in range(3):   # Sockelleiste und Türen gegenüber
        T.box(f"cr_flur_tuer_{k}", (0.9, 0.04, 2.05), T.mat("Cr_flur_tuer", "#9c8a6e"),
              loc=(tx - 2.6 + 2.6 * k, y1 + 1.96, 1.025), line=0.004)
    T.box("cr_flur_sockel", (8.0, 0.02, 0.1), T.mat("Cr_flur_sockel", "#7d7466"), loc=(tx, y1 + 1.94, 0.05), line=0)
    for sx in (-1, 1):
        T.box(f"cr_flur_seite_{sx}", (0.1, 2.0, CH), T.mat("Cr_flur", "#efe6d2"), loc=(tx + sx * 4.0, y1 + 1.0,
                                                                                    CH / 2), line=0)
        T.box(f"cr_tuerrahmen_{sx}", (0.07, 0.16, 2.17), T.mat("Wr_rahmen", "#2b2b33"), loc=(tx + sx * 0.52, y1,
                                                                                          1.085), line=0.003)
    T.box("cr_tuerrahmen_o", (1.11, 0.16, 0.07), T.mat("Wr_rahmen", "#2b2b33"), loc=(tx, y1, 2.17), line=0.003)
    T.box("cr_tuerblatt", (0.05, 0.98, 2.1), T.mat("Wr_tuerblatt", "#f2f0f4"), loc=(tx - 0.5, y1 + 0.5, 1.05),
          line=0.004)
    _bild("cr_tuerschild", "schild_castingraum.png", (0.5, 0.25), (tx - 0.47, y1 + 0.5, 1.55), rot=(90, 0, 90))
    # Lichttraverse mit Scheinwerfern
    tr = T.mat("Traverse", "#5a5a62")
    for y in (-1.2, 1.2):
        T.cylinder(f"cr_traverse_{y}", 0.03, x1 - x0 - 1.0, tr, loc=(cx, y, CH - 0.25), line=0.002, axis="X",
                   segs=8)
    for k, (x, y) in enumerate(((17.0, -1.2), (18.4, 1.2), (19.6, -1.2), (21.0, 1.2))):
        T.cylinder(f"cr_spot_{k}", 0.09, 0.22, T.mat("Spot", "#1b1b20"), loc=(x, y, CH - 0.4), line=0.003, segs=14)
        T.cylinder(f"cr_spot_glas_{k}", 0.075, 0.01, T.mat("Spot_glas", "#fff2c8"), loc=(x, y, CH - 0.515), line=0,
                   segs=14)
    for k, (x, y) in enumerate(SOFTBOX):
        _softbox(f"cr_softbox_{k}", x, y, X_MARKE)
    # Filmkamera auf dem Stativ (Objektiv zum X)
    fx, fy = FILMKAMERA
    kam = T.empty("cr_kamera", (fx, fy, 0))
    kam.rotation_euler[2] = math.atan2(X_MARKE[1] - fy, X_MARKE[0] - fx)   # lokale +X zum X
    met = T.mat("Stativ", "#2b2b30")
    for k in range(3):
        a = k * 2.094 + 0.5
        P._stab(f"cr_kamera_bein_{k}", (0, 0, 1.28), (0.42 * math.cos(a), 0.42 * math.sin(a), 0.0), 0.016, met, kam,
                0.002)
    T.box("cr_kamera_kopf", (0.16, 0.14, 0.08), met, loc=(0, 0, 1.32), parent=kam, line=0.003)
    schwarz = T.mat("Kamera_schwarz", "#151518")
    T.box("cr_kamera_body", (0.36, 0.16, 0.22), schwarz, loc=(0, 0, 1.47), parent=kam, line=0.004, bevel=0.015)
    T.cylinder("cr_kamera_objektiv", 0.065, 0.2, schwarz, loc=(0.27, 0, 1.47), parent=kam, line=0.003, axis="X",
               segs=20)
    T.cylinder("cr_kamera_glas", 0.05, 0.01, T.mat("Kamera_glas", "#3a5a8a"), loc=(0.375, 0, 1.47), parent=kam, line=0,
               axis="X", segs=20)
    T.box("cr_kamera_sucher", (0.14, 0.05, 0.06), schwarz, loc=(-0.2, 0.06, 1.55), parent=kam, line=0.003)
    T.box("cr_kamera_griff", (0.2, 0.03, 0.03), met, loc=(0.0, 0.0, 1.62), parent=kam, line=0.002)
    T.ellipsoid("cr_kamera_rec", (0.022, 0.022, 0.022), T.mat("Rec_rot", "#ff3030"), loc=(0.12, -0.085, 1.55),
                parent=kam, line=0.001, segs=10, rings=6)
    # Regietisch mit Filmklappe, Monitor, Kaffee, Papieren
    rx, ry = REGIETISCH
    holz = T.mat("Cr_tisch", "#3a3330")
    T.box("cr_tisch_platte", (0.75, 1.5, 0.04), holz, loc=(rx, ry, TISCH_Z), line=0.004)
    for sx in (-1, 1):
        for sy in (-1, 1):
            T.cylinder(f"cr_tisch_bein_{sx}_{sy}", 0.02, TISCH_Z - 0.02, met, loc=(rx + sx * 0.32, ry + sy * 0.68,
                                                                               (TISCH_Z - 0.02) / 2),
                       line=0.002, segs=8)
    kl = T.empty("cr_klappe", (rx - 0.18, ry - 0.48, TISCH_Z + 0.02))
    kl.rotation_euler = (0, math.radians(-18), math.radians(-70))
    T.box("cr_klappe_brett", (0.3, 0.02, 0.235), schwarz, loc=(0, 0, 0.12), parent=kl, line=0.002)
    T.plane("cr_klappe_bild", (0.29, 0.225), _tex("klappe.png"), loc=(0, -0.012, 0.12), rot=(90, 0, 0), parent=kl)
    T.box("cr_monitor", (0.05, 0.36, 0.24), schwarz, loc=(rx + 0.12, ry + 0.4, TISCH_Z + 0.2), line=0.003)
    T.box("cr_monitor_bild", (0.01, 0.32, 0.2), T.mat("Cr_monitor_bild", "#9ab8d8"), loc=(rx + 0.092, ry + 0.4,
                                                                                       TISCH_Z + 0.2), line=0)
    T.cylinder("cr_monitor_fuss", 0.02, 0.1, schwarz, loc=(rx + 0.12, ry + 0.4, TISCH_Z + 0.06), line=0.002, segs=8)
    T.cylinder("cr_kaffee", 0.04, 0.11, T.mat("Kaffeebecher", "#f2f2ee"), loc=(rx - 0.15, ry + 0.1, TISCH_Z + 0.075),
               line=0.002, segs=14)
    T.cylinder("cr_kaffee_deckel", 0.042, 0.015, T.mat("Kaffeedeckel", "#2b2b30"), loc=(rx - 0.15, ry + 0.1,
                                                                                     TISCH_Z + 0.137),
               line=0.001, segs=14)
    for k in range(3):
        o = T.box(f"cr_papier_{k}", (0.21, 0.297, 0.004), T.mat("Papier", "#fbfbf6"),
                  loc=(rx - 0.05 + 0.02 * k, ry - 0.1 + 0.03 * k, TISCH_Z + 0.022 + 0.004 * k), line=0.001)
        o.rotation_euler[2] = math.radians(-8 + 9 * k)
    # Regiestuhl (Holzrahmen, schwarzer Stoff, „REGIE“ hinten auf der Lehne)
    sx_, sy_ = REGIESTUHL
    rs = T.empty("cr_regiestuhl", (sx_, sy_, 0))
    rs.rotation_euler[2] = math.radians(-90.0)
    hz = T.mat("Regiestuhl_holz", "#c8a06a")
    st = T.mat("Regiestuhl_stoff", "#1b1b20")
    for a in (-1, 1):
        for b in (-1, 1):
            P._stab(f"cr_regiestuhl_bein_{a}_{b}", (a * 0.24, b * 0.2, 0.0), (-a * 0.22, b * 0.2, SITZ_Z - 0.04),
                    0.018, hz, rs, 0.002)
        T.cylinder(f"cr_regiestuhl_pfosten_{a}", 0.02, 0.5, hz, loc=(a * 0.25, 0.22, SITZ_Z + 0.25), parent=rs,
                   line=0.002, segs=8)
        T.box(f"cr_regiestuhl_arm_{a}", (0.05, 0.42, 0.04), hz, loc=(a * 0.25, 0.02, SITZ_Z + 0.2), parent=rs,
              line=0.002)
    T.box("cr_regiestuhl_sitz", (0.48, 0.42, 0.03), st, loc=(0, 0, SITZ_Z - 0.03), parent=rs, line=0.003)
    T.box("cr_regiestuhl_lehne", (0.52, 0.02, 0.2), st, loc=(0, 0.23, SITZ_Z + 0.4), parent=rs, line=0.003)
    T.plane("cr_regiestuhl_schrift", (0.48, 0.16), _tex("regiestuhl.png"), loc=(0, 0.242, SITZ_Z + 0.4),
            rot=(90, 0, 180), parent=rs)


def bauen():
    warteraum()
    casting_raum()


def beweglich():
    """Tür zum Casting-Raum im Warteraum (Scharnier links, öffnet nach außen = +Y)."""
    tx, ty = TUER_C
    tuer = T.empty("wr_tuer", (tx - 0.47, ty + 0.02, 0.0))
    T.box("wr_tuer_blatt", (0.94, 0.05, 2.08), T.mat("Wr_tuerblatt", "#f2f0f4"), loc=(0.47, 0, 1.04), parent=tuer,
          line=0.005)
    T.box("wr_tuer_griff", (0.12, 0.05, 0.03), T.mat("Stuhl_metall", "#9aa0a8"), loc=(0.82, -0.05, 1.02),
          parent=tuer, line=0.002)
    T.plane("wr_tuer_schild", (0.5, 0.25), _tex("schild_castingraum.png"), loc=(0.47, -0.027, 1.55), parent=tuer)
    return [tuer]
