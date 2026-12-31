"""Set „eltern“ (Folge 4). Weihnachts-Special (HEILIGABEND): Omas Wohnzimmer an Heiligabend, abends: Festessen
mit Kartoffelsalat und Würstchen, Baum mit Geschenken, Brettspiel auf dem Couchtisch, Steckdose neben dem Baum.

 das Haus seiner Eltern am Vormittag. Außen: verschneiter Vorgarten, Weg zur Haustür,
Klingel, Lampe, Fenster, gegenüber Häuser. Die Haustür (beweglich, Türkranz) öffnet nach innen direkt ins Wohnzimmer.
Innen: Sofa an der Rückwand (Papa liegt darauf, Beine Richtung +X), Couchtisch mit Adventskranz (zwei Kerzen brennen:
zweiter Advent), Fernseher an der Ostwand, leerer Esstisch (nur Obstschale), in der Ecke ein LEERER Christbaumständer.

Koordinaten: Fassade bei y = 0 (Haus nach +Y, Straße nach −Y), Türöffnung x −0,55…0,55, Höhe 2,2.
Wohnzimmer x −3,6…3,6, y 0,3…6,6, Höhe 2,6.
"""
import math
import os

import props as P
import toon as T
from set_strasse import dach, fenster, haus_gegenueber, tanne

HERE = os.path.dirname(os.path.abspath(__file__))
A = os.path.join(HERE, "assets")

TUER_B, TUER_H = 1.1, 2.2
KLINGEL = (0.82, -0.03, 1.25)
RAUM = (-3.6, 3.6, 0.3, 6.6)            # x0, x1, y0, y1
RH = 2.6
SOFA = (0.8, 6.0)                       # Mitte der Sitzfläche
SOFA_X = (-0.45, 2.05)                  # Armlehnen innen
SITZ_Z = 0.46
PAPA = (-0.06, 6.0)                     # Wurzel (sitzend gebaut, rot 90: Blick/Beine nach +X)
TISCH = (0.85, 4.95)                    # Couchtisch
KRANZ = (0.6, 4.95, 0.44)
TV = (3.45, 5.0)
STAENDER = (-2.85, 5.95)                # leerer Christbaumständer in der Ecke
ESSTISCH = (-2.2, 3.1)
MAMA = (0.0, 0.55)                      # in der Tür (Blick −Y)
G_TUER = (0.0, -0.78)                   # er vor der Tür (Blick +Y: rot 180)
G_KLINGEL = (0.55, -0.7)

# Folge 8: das Nachbarhaus Nr. 13 (gleicher Grundriss wie das Elternhaus), dritter Advent, Kaffeetafel am Esstisch.
NACHBARN = False
HEILIGABEND = False                     # Weihnachts-Special: Grundriss wie NACHBARN, Festessen statt Kaffeetafel
TAPE = False                            # „Das Last-Minute-Geschenk“: Geschenke unter dem Baum in Panzertape
STRICK = False                          # „In dieser Stadt“: Oma strickt nachts auf dem Sofa (Schalberg, Wollkorb)
OMA_STRICK = (1.62, 5.92)               # Wurzel der sitzenden Oma (Blick −Y)
SCHALBERG = (0.82, 6.02, 0.5)           # Stapel aus 39 fertigen Schals neben ihr auf dem Sofa
WOLLKORB = (2.45, 5.35, 0.0)
TAFEL_Z = 0.78                          # Oberkante der Tischplatte
KRANZ8 = (ESSTISCH[0] - 0.12, ESSTISCH[1], TAFEL_Z + 0.008)   # Adventskranz mitten auf der Tafel (drei Kerzen brennen)
TORTE = (ESSTISCH[0] + 0.32, ESSTISCH[1] + 0.02)              # Kirschtorte auf der Etagere
# Plätze: (Stuhlmitte = Wurzel der sitzend gebauten Figur, Blick rot); rot 0 schaut nach −Y
PLATZ = {"west": ((ESSTISCH[0] - 0.95, ESSTISCH[1]), 90.0),    # Kopfende: du
         "ost": ((ESSTISCH[0] + 0.95, ESSTISCH[1]), -90.0),    # Kopfende gegenüber: Omas Platz
         "sw": ((ESSTISCH[0] - 0.4, ESSTISCH[1] - 0.7), 180.0),
         "so": ((ESSTISCH[0] + 0.4, ESSTISCH[1] - 0.7), 180.0),
         "nw": ((ESSTISCH[0] - 0.4, ESSTISCH[1] + 0.7), 0.0),
         "no": ((ESSTISCH[0] + 0.4, ESSTISCH[1] + 0.7), 0.0)}
TELLER = {"west": (-0.6, 0.0), "ost": (0.6, 0.0), "sw": (-0.4, -0.3), "so": (0.4, -0.3), "nw": (-0.4, 0.3),
          "no": (0.4, 0.3)}             # Teller relativ zur Tischmitte
KUECHE_Y = (1.75, 2.65)                 # Küchentür in der Ostwand (Öffnung y, Höhe 2,1)
KUECHE = (RAUM[1] - 0.35, sum(KUECHE_Y) / 2)   # da steht man in der Küchentür
FOTOWAND_X = RAUM[0] + 0.012            # Familienfotos an der Westwand (südlich vom Fenster)
FOTOS = [(1.25, 1.86, 0.44, 0.33), (1.86, 1.93, 0.34, 0.45), (2.47, 1.84, 0.44, 0.33), (1.5, 1.36, 0.38, 0.29),
         (2.2, 1.34, 0.44, 0.3)]        # (y, z, Breite, Höhe) je Foto foto_1..5.png
BAUM8 = (-2.95, 5.85)                   # geschmückter Baum in der Nordwestecke (statt Regal und leerem Ständer)
# Weihnachts-Special: Salatschüssel direkt vor deinem Platz (West), Adventskranz mit vier Flammen, Brettspiel,
# Steckdose an der Nordwand rechts vom Baum, Hocker für Gabi vor dem Couchtisch.
SCHUESSEL = (ESSTISCH[0] - 0.36, ESSTISCH[1], TAFEL_Z + 0.008)
KRANZ_HL = (ESSTISCH[0] + 0.3, ESSTISCH[1] + 0.06, TAFEL_Z + 0.008)
BRETT = (TISCH[0] - 0.05, TISCH[1] - 0.02, 0.428)
STECKDOSE = (-2.15, RAUM[3] - 0.012, 0.32)
HOCKER = (TISCH[0] + 0.05, TISCH[1] - 0.72)
GESCHENKE = [(-2.45, 5.55, 0.34, 0.26, 0.22, "#c8242e", "#f2c84a"), (-2.62, 5.25, 0.26, 0.26, 0.3, "#2e64c8", "#f4f4f0"),
             (-3.3, 5.3, 0.3, 0.22, 0.18, "#2f8a4e", "#d8232e"), (-2.25, 5.95, 0.22, 0.22, 0.16, "#e3b341", "#c8242e"),
             (-3.05, 5.2, 0.2, 0.3, 0.12, "#8a4ac8", "#f2c84a")]   # (x, y, Breite, Tiefe, Höhe, Papier, Schleife)


def _aussen():
    schnee = T.mat("H_schnee", "#eef3fa")
    T.box("e_garten", (40, 30, 0.1), schnee, loc=(0, -14.0, -0.05), line=0)
    weg = T.mat("H_gehweg", "#b8bec8")
    for k in range(6):
        T.box(f"e_wegplatte_{k}", (1.2, 0.62, 0.04), weg, loc=(0, -0.55 - 0.68 * k, 0.0), line=0.004, bevel=0.01)
    T.box("e_matte", (0.9, 0.55, 0.02), T.mat("S_matte", "#7a5c3e"), loc=(0, -0.42, 0.03), line=0.004)
    # Zaun mit Pforte, Straße, Häuser gegenüber
    holz = T.mat("E_zaun", "#e8e2d6")
    for k in range(-14, 15):
        if abs(k) <= 1:
            continue
        T.box(f"e_zaunlatte_{k}", (0.1, 0.05, 0.9), holz, loc=(k * 0.45, -4.6, 0.45), line=0.004)
    for z in (0.3, 0.7):
        T.box(f"e_zaunquer_{z}", (13, 0.04, 0.07), holz, loc=(0, -4.62, z), line=0.003)
    T.box("e_strasse", (60, 7.0, 0.1), T.mat("S_asphalt", "#4c5058"), loc=(0, -9.0, -0.07), line=0)
    for k, (xa, xb, hh, col, _d) in enumerate(((-20, -12.1, 8.0, "#e6c9a8", ""), (-12, -4.1, 7.0, "#bcd3c2", ""),
                                               (-4, 4.9, 8.6, "#d6c3e0", ""), (5, 13, 7.4, "#e8d39a", ""),
                                               (13.1, 22, 8.2, "#f0e6d2", ""))):
        haus_gegenueber(k, xa, xb, hh, col, y=-13.5)
    tanne("e_tanne_1", -3.6, -2.4, 3.4)
    tanne("e_tanne_2", 4.2, -3.0, 2.8)
    for k, (x, y) in enumerate(((-2.2, -1.2), (2.3, -1.3))):   # verschneite Büsche
        T.ellipsoid(f"e_busch_{k}", (1.1, 0.8, 0.7), T.mat("E_busch", "#3f7a4a"), loc=(x, y, 0.25), line=0.006)
        T.ellipsoid(f"e_buschschnee_{k}", (0.9, 0.62, 0.3), schnee, loc=(x, y, 0.52), line=0.004)


def _fassade():
    farbe = T.mat("E_haus", "#f3d9b0")
    x0, x1, hh = -5.0, 5.0, 3.0
    tb, th = TUER_B, TUER_H
    T.box("e_haus_l", (-tb / 2 - x0, 0.3, hh), farbe, loc=((x0 - tb / 2) / 2, 0.15, hh / 2), line=0.012)
    T.box("e_haus_r", (x1 - tb / 2, 0.3, hh), farbe, loc=((x1 + tb / 2) / 2, 0.15, hh / 2), line=0.012)
    T.box("e_haus_o", (tb, 0.3, hh - th), farbe, loc=(0, 0.15, (hh + th) / 2), line=0.012)
    T.box("e_haus_sockel", (x1 - x0, 0.06, 0.4), T.mat("S_sockel", "#8d8a84"), loc=(0, -0.03, 0.2), line=0.006)
    dach("e_haus", x0, x1, 0.0, 7.0, hh)
    zarge = T.mat("S_zarge", "#f4f2ec")
    T.box("e_zarge_o", (tb + 0.24, 0.1, 0.12), zarge, loc=(0, -0.03, th + 0.06), line=0.006)
    for sx in (-1, 1):
        T.box(f"e_zarge_{sx}", (0.12, 0.1, th), zarge, loc=(sx * (tb / 2 + 0.06), -0.03, th / 2), line=0.006)
    T.box("e_vordach", (1.8, 0.9, 0.08), T.mat("S_vordach", "#5a5f6e"), loc=(0, -0.45, th + 0.45), line=0.008)
    T.box("e_vordachschnee", (1.76, 0.86, 0.07), T.mat("H_schnee", "#eef3fa"), loc=(0, -0.45, th + 0.52), line=0.006)
    T.box("e_lampe", (0.16, 0.1, 0.22), T.mat("L_lampe", "#fff2c4"), loc=(-0.9, -0.06, th + 0.05), line=0.006)
    kx, ky, kz = KLINGEL
    T.box("e_klingel", (0.12, 0.04, 0.2), T.mat("S_klingel", "#c9ced6"), loc=KLINGEL, line=0.004)
    T.cylinder("e_klingelknopf", 0.022, 0.02, T.mat("L_klingel", "#ffb347"), loc=(kx, ky - 0.03, kz + 0.02), line=0.002,
               axis="Y", segs=14)
    T.box("e_namensschild", (0.08, 0.01, 0.026), T.mat("S_schild", "#f4f2ec"), loc=(kx, ky - 0.022, kz - 0.05), line=0)
    if NACHBARN:   # Folge 8: blaues Emailschild „13“ neben der Tür (beim Klingeln groß im Bild)
        T.box("e_hausnummer_rand", (0.34, 0.02, 0.255), T.mat("S_nummer_rand", "#f0f4fa"), loc=(0.99, -0.02, 1.84),
              line=0.003)
        T.plane("e_hausnummer", (0.31, 0.227), T.mat("S_nummer13", "#ffffff", tex=os.path.join(A, "hausnummer_13.png")),
                loc=(0.99, -0.031, 1.84))
    else:
        T.box("e_hausnummer", (0.22, 0.02, 0.16), T.mat("S_nummer", "#2b2d33"), loc=(0.95, -0.02, 2.0), line=0.003)
    for k, fx in enumerate((-3.4, -1.9, 1.9, 3.4)):
        fenster(f"e_fenster_{k}", fx, 0.0, 1.55, 1.0, 1.2)


def _wohnzimmer():
    x0, x1, y0, y1 = RAUM
    wand = T.mat("E_wand", "#efe2cc")
    T.box("e_boden", (x1 - x0, y1 - y0, 0.06), T.mat("E_boden", "#b98a5e"), loc=(0, (y0 + y1) / 2, -0.02), line=0)
    for k in range(-8, 9):   # Dielenfugen
        T.box(f"e_diele_{k}", (0.012, y1 - y0, 0.004), T.mat("E_fuge", "#9c7049"), loc=(k * 0.42, (y0 + y1) / 2, 0.011),
              line=0)
    T.box("e_decke", (x1 - x0, y1 - y0, 0.1), T.mat("E_decke", "#f6efe2"), loc=(0, (y0 + y1) / 2, RH + 0.05), line=0)
    T.box("e_wand_n", (x1 - x0, 0.1, RH), wand, loc=(0, y1 + 0.05, RH / 2), line=0)
    T.box("e_wand_w", (0.1, y1 - y0, RH), wand, loc=(x0 - 0.05, (y0 + y1) / 2, RH / 2), line=0)
    if NACHBARN or HEILIGABEND:   # Ostwand mit Küchentür
        ka, kb = KUECHE_Y
        T.box("e_wand_o_s", (0.1, ka - y0, RH), wand, loc=(x1 + 0.05, (y0 + ka) / 2, RH / 2), line=0)
        T.box("e_wand_o_n", (0.1, y1 - kb, RH), wand, loc=(x1 + 0.05, (kb + y1) / 2, RH / 2), line=0)
        T.box("e_wand_o_o", (0.1, kb - ka, RH - 2.1), wand, loc=(x1 + 0.05, (ka + kb) / 2, (RH + 2.1) / 2), line=0)
    else:
        T.box("e_wand_o", (0.1, y1 - y0, RH), wand, loc=(x1 + 0.05, (y0 + y1) / 2, RH / 2), line=0)
    T.box("e_fussleiste_n", (x1 - x0, 0.03, 0.08), T.mat("E_leiste", "#f6f2ea"), loc=(0, y1 - 0.015, 0.04), line=0.003)
    if HEILIGABEND:   # abends: dunkelblauer Himmel mit Schneeflocken
        T.plane("e_fenster_innen", (1.3, 1.2), T.mat("L_abendfenster", "#24345e"), loc=(x0 + 0.004, 3.8, 1.5),
                rot=(90, 0, 90))
        for k in range(14):
            fy, fz = 3.25 + (k * 0.37) % 1.1, 1.0 + (k * 0.53) % 1.0
            T.ellipsoid(f"e_flocke_{k}", (0.012, 0.03, 0.03), T.mat("L_flocke", "#eef4ff"), loc=(x0 + 0.01, fy, fz),
                        line=0, segs=6, rings=4)
    else:
        T.plane("e_fenster_innen", (1.3, 1.2), T.mat("L_tageslicht", "#dff0ff"), loc=(x0 + 0.004, 3.8, 1.5),
                rot=(90, 0, 90))
    for nm, sz, lc in (("u", (0.08, 1.4, 0.07), (x0 + 0.03, 3.8, 0.9)), ("o", (0.08, 1.4, 0.07), (x0 + 0.03, 3.8, 2.1)),
                       ("m", (0.06, 0.06, 1.2), (x0 + 0.03, 3.8, 1.5))):
        T.box(f"e_fensterrahmen_{nm}", sz, T.mat("Z_rahmen", "#e9e6df"), loc=lc, line=0.004)
    # Teppich, Sofa mit Kissen, Couchtisch, Fernseher, Stehlampe
    T.box("e_teppich", (2.6, 1.8, 0.012), T.mat("E_teppich", "#a8433f"), loc=(0.8, 5.0, 0.006), line=0)
    sm = T.mat("E_sofa", "#5f7a8a")
    sd = T.mat("E_sofa_d", "#4c6472")
    sx0, sx1 = SOFA_X
    sy = SOFA[1]
    T.box("e_sofa_sitz", (sx1 - sx0, 0.85, 0.24), sm, loc=((sx0 + sx1) / 2, sy, SITZ_Z - 0.12), line=0.008, bevel=0.05)
    T.box("e_sofa_sockel", (sx1 - sx0 + 0.3, 0.9, 0.2), sd, loc=((sx0 + sx1) / 2, sy + 0.02, 0.12), line=0.008,
          bevel=0.03)
    T.box("e_sofa_lehne", (sx1 - sx0 + 0.3, 0.26, 0.62), sm, loc=((sx0 + sx1) / 2, sy + 0.42, 0.62), line=0.008,
          bevel=0.08)
    for k, x in enumerate((sx0 - 0.12, sx1 + 0.12)):
        T.box(f"e_sofa_arm_{k}", (0.26, 0.9, 0.56), sm, loc=(x, sy + 0.02, 0.4), line=0.008, bevel=0.08)
    T.ellipsoid("e_kissen_papa", (0.24, 0.5, 0.42), T.mat("E_kissen_gelb", "#e8c04a"), loc=(sx0 + 0.06, sy - 0.02, 0.7),
                line=0.006, rot=("Y", -18))
    T.ellipsoid("e_kissen_2", (0.42, 0.18, 0.38), T.mat("E_kissen_rot", "#c8463e"), loc=(sx1 - 0.25, sy + 0.25, 0.68),
                line=0.006)
    T.box("e_decke_sofa", (0.7, 0.86, 0.05), T.mat("E_wolldecke", "#7a9a6a"), loc=(sx1 - 0.3, sy, SITZ_Z + 0.01),
          line=0.004, bevel=0.02)
    tx, ty = TISCH
    T.box("e_couchtisch", (1.15, 0.62, 0.06), T.mat("E_tisch", "#7a5236"), loc=(tx, ty, 0.39), line=0.006, bevel=0.01)
    for k, (dx, dy) in enumerate(((-0.5, -0.24), (0.5, -0.24), (-0.5, 0.24), (0.5, 0.24))):
        T.box(f"e_couchtischbein_{k}", (0.05, 0.05, 0.36), T.mat("E_tisch", "#7a5236"), loc=(tx + dx, ty + dy, 0.18),
              line=0.004)
    T.cylinder("e_tasse", 0.045, 0.09, T.mat("E_tasse", "#f2f2ee"), loc=(tx + 0.35, ty - 0.1, 0.465), line=0.003, segs=14)
    T.box("e_fernbedienung", (0.06, 0.18, 0.025), T.mat("E_fb", "#202024"), loc=(tx + 0.18, ty + 0.15, 0.435),
          line=0.002, bevel=0.008)
    vx, vy = TV
    T.box("e_sideboard", (0.45, 1.6, 0.5), T.mat("E_sideboard", "#f2eee6"), loc=(vx - 0.05, vy, 0.25), line=0.006)
    T.box("e_tv", (0.06, 1.3, 0.76), T.mat("E_tv", "#151518"), loc=(vx - 0.05, vy, 0.95), line=0.006, bevel=0.01)
    T.box("e_tvbild", (0.02, 1.22, 0.68), T.mat("L_tv", "#5d8fd6"), loc=(vx - 0.085, vy, 0.95), line=0)
    T.cylinder("e_lampenfuss", 0.02, 1.5, T.mat("E_messing", "#c9a446"), loc=(sx1 + 0.45, sy + 0.1, 0.75), line=0.003)
    T.cylinder("e_lampenschirm", 0.22, 0.3, T.mat("L_schirm", "#fff1cc"), loc=(sx1 + 0.45, sy + 0.1, 1.55), line=0.005,
               r2=0.14)
    T.cylinder("e_lampenteller", 0.18, 0.03, T.mat("E_messing", "#c9a446"), loc=(sx1 + 0.45, sy + 0.1, 0.015), line=0.003)
    # Bilder an der Rückwand, Regal
    for k, (x, z, w, h, c) in enumerate(((-1.2, 1.55, 0.6, 0.45, "#7fb0d8"), (0.5, 1.75, 0.45, 0.6, "#e0a870"),
                                        (1.6, 1.55, 0.5, 0.4, "#9ccf9a"))):
        T.box(f"e_bild_{k}", (w + 0.08, 0.03, h + 0.08), T.mat("E_bilderrahmen", "#4a3422"), loc=(x, y1 - 0.02, z),
              line=0.004)
        T.box(f"e_bildflaeche_{k}", (w, 0.034, h), T.mat(f"E_bild_{k}", c), loc=(x, y1 - 0.024, z), line=0)
    if not (NACHBARN or HEILIGABEND):
        T.box("e_regal", (0.35, 1.2, 1.9), T.mat("E_regal", "#8a6040"), loc=(x0 + 0.2, 5.6, 0.95), line=0.006)
        farben = ["#c8463e", "#3f7ac8", "#e8c04a", "#4a9a5a", "#8a5ac8", "#e07a3a"]
        for r, z in enumerate((0.45, 0.95, 1.45)):
            for k in range(7):
                T.box(f"e_buch_{r}_{k}", (0.24, 0.1, 0.3 - 0.03 * (k % 3)), T.mat(f"E_buch_{farben[(r + k) % 6]}",
                                                                                  farben[(r + k) % 6]),
                      loc=(x0 + 0.22, 5.15 + 0.13 * k, z + 0.15 - 0.015 * (k % 3)), line=0.003)
    # Esstisch (leer: nur Obstschale und Zeitung), Stühle
    ex, ey = ESSTISCH
    holz = T.mat("E_esstisch", "#9a6a42")
    T.box("e_esstisch", (1.5, 0.95, 0.06), holz, loc=(ex, ey, 0.75), line=0.006, bevel=0.01)
    for k, (dx, dy) in enumerate(((-0.65, -0.4), (0.65, -0.4), (-0.65, 0.4), (0.65, 0.4))):
        T.box(f"e_esstischbein_{k}", (0.06, 0.06, 0.72), holz, loc=(ex + dx, ey + dy, 0.36), line=0.004)
    stuehle = ((-0.4, -0.7, 0), (0.4, -0.7, 0), (-0.4, 0.7, 180), (0.4, 0.7, 180))
    if NACHBARN or HEILIGABEND:   # Tafel für sechs: zwei Stühle an den Kopfenden
        stuehle += ((-0.95, 0.0, -90), (0.95, 0.0, 90))
    for k, (dx, dy, rz) in enumerate(stuehle):
        st = T.empty(f"e_stuhl_{k}", (ex + dx, ey + dy, 0))
        st.rotation_euler[2] = math.radians(rz)
        T.box(f"e_stuhlsitz_{k}", (0.44, 0.42, 0.05), holz, loc=(0, 0, 0.46), parent=st, line=0.004)
        T.box(f"e_stuhllehne_{k}", (0.44, 0.05, 0.45), holz, loc=(0, -0.19, 0.72), parent=st, line=0.004)
        for j, (a, b) in enumerate(((-0.19, -0.18), (0.19, -0.18), (-0.19, 0.18), (0.19, 0.18))):
            T.box(f"e_stuhlbein_{k}_{j}", (0.04, 0.04, 0.44), holz, loc=(a, b, 0.22), parent=st, line=0.003)
    if HEILIGABEND:
        _festessen()
        _heiligabend_deko()
    elif NACHBARN:
        _kaffeetafel()
        _nachbarn_deko()
    else:
        T.cylinder("e_obstschale", 0.17, 0.07, T.mat("E_schale", "#e8e4dc"), loc=(ex + 0.2, ey, 0.815), line=0.004,
                   segs=20, r2=0.1)
        for k, (dx, dy, c) in enumerate(((0.15, 0.04, "#d8343f"), (0.25, -0.04, "#e8c04a"), (0.2, 0.08, "#7ac04a"))):
            T.ellipsoid(f"e_apfel_{k}", (0.08, 0.08, 0.075), T.mat(f"E_obst_{c}", c), loc=(ex + dx, ey + dy, 0.87),
                        line=0.003)
        T.box("e_zeitung", (0.32, 0.42, 0.012), T.mat("E_zeitung", "#ecebe6"), loc=(ex - 0.35, ey + 0.05, 0.786),
              line=0.002)
        # Die leere Ecke: kein Baum, nur der leere Ständer
        P.baumstaender("e_staender", loc=(STAENDER[0], STAENDER[1], 0.0))
    # Deckenlampe
    T.cylinder("e_deckenlampe", 0.3, 0.12, T.mat("L_deckenlampe", "#fff6dc"), loc=(0.5, 4.2, RH - 0.08), line=0.004,
               r2=0.22)


def _rechts(rot):
    """Rechte Hand eines Sitzenden mit Blick rot (rot 0 schaut nach −Y)."""
    a = math.radians(rot)
    return -math.cos(a), -math.sin(a)


def _kaffeetafel():
    """Folge 8: weiße Tischdecke mit rotem Läufer, sechs Gedecke (Teller mit Kuchenstück, Tasse rechts daneben),
    Kirschtorte auf der Etagere, Plätzchenteller. Dein Teller (West) mit drei Stück übereinander, Omas Platz leer."""
    ex, ey = ESSTISCH
    z = TAFEL_Z
    decke = T.mat("E_tischdecke", "#fbf8f2")
    T.box("e_tischdecke", (1.64, 1.09, 0.012), decke, loc=(ex, ey, z + 0.002), line=0.003)
    for sy in (-1, 1):
        T.box(f"e_tischdecke_saum_{sy}", (1.64, 0.012, 0.16), decke, loc=(ex, ey + sy * 0.545, z - 0.074), line=0.003)
    for sx in (-1, 1):
        T.box(f"e_tischdecke_kopf_{sx}", (0.012, 1.09, 0.16), decke, loc=(ex + sx * 0.82, ey, z - 0.074), line=0.003)
    T.box("e_laeufer", (1.66, 0.3, 0.004), T.mat("E_laeufer", "#b8262f"), loc=(ex, ey, z + 0.01), line=0.002)
    porz = T.mat("E_porzellan", "#fbfbf7")
    gold = T.mat("E_porzellan_rand", "#c8a046")
    for nm, (dx, dy) in TELLER.items():
        x, y = ex + dx, ey + dy
        rot = PLATZ[nm][1]
        T.cylinder(f"e_teller_{nm}", 0.1, 0.012, porz, loc=(x, y, z + 0.015), line=0.002, segs=24, r2=0.085)
        T.torus(f"e_tellerrand_{nm}", 0.093, 0.0035, gold, loc=(x, y, z + 0.0215), axis="Z", segs=24, rsegs=4, line=0)
        n = 3 if nm == "west" else (0 if nm == "ost" else 1)
        for j in range(n):   # Bogen zur Tischmitte (Blickrichtung des Sitzenden), Stück mittig auf dem Teller
            sa, ca = math.sin(math.radians(rot)), math.cos(math.radians(rot))
            P.kuchenstueck(f"e_stueck_{nm}_{j}", loc=(x - 0.057 * sa, y + 0.057 * ca, z + 0.022 + j * 0.077),
                           rot=(0, 0, rot - 90 + (12 if j == 1 else -8 if j == 2 else 0)))
        rx, ry = _rechts(rot)
        P.kaffeetasse(f"e_tasse_{nm}", loc=(x + 0.17 * rx, y + 0.17 * ry, z + 0.009), rot=rot + 90)
        # Kuchengabel links vom Teller
        lx, ly = -rx, -ry
        o = T.box(f"e_gabel_{nm}", (0.012, 0.16, 0.004), T.mat("E_silber", "#c9ccd2"),
                  loc=(x + 0.125 * lx, y + 0.125 * ly, z + 0.012), line=0.001)
        o.rotation_euler[2] = math.radians(rot)
    P.torte("e_torte", loc=(TORTE[0], TORTE[1], z + 0.008))
    P.plaetzchenteller("e_plaetzchen", loc=(ex - 0.12, ey - 0.33, z + 0.008))


def _nachbarn_deko(couch=True):
    """Folge 8: Familienfotos (Westwand), geschmückter Baum (Nordwestecke), Küche hinter der Ostwand, Plätzchen auf
    dem Couchtisch."""
    x0, x1, y0, y1 = RAUM
    rahmen = T.mat("E_fotorahmen", "#3a2a1e")
    for k, (y, z, w, h) in enumerate(FOTOS, 1):
        T.box(f"e_fotorahmen_{k}", (0.025, w + 0.05, h + 0.05), rahmen, loc=(x0 + 0.012, y, z), line=0.003)
        T.plane(f"e_foto_{k}", (w, h), T.mat(f"E_foto_{k}", "#ffffff", tex=os.path.join(A, f"foto_{k}.png")),
                loc=(FOTOWAND_X + 0.014, y, z), rot=(90, 0, 90))   # Vorderseite in den Raum (Rückseiten werden ausgeblendet)
    # Baum mit Kugeln, Stern und Lichtern
    bx, by = BAUM8
    P.baumstaender("e_baum8_staender", loc=(bx, by, 0.0))
    P.tanne_klein("e_baum8", loc=(bx, by, 0.12), h=2.15, r=0.62)
    farben = ("#d8232e", "#e3b341", "#d9dde4", "#2e64c8")
    for k in range(22):
        f = (k % 11) / 11.0
        zk = 0.55 + f * 1.45
        rk = 0.62 * (1.0 - (zk - 0.45) / 1.85) * 0.9 + 0.03
        a = 2.399 * k
        T.ellipsoid(f"e_baumkugel_{k}", (0.07, 0.07, 0.07), T.mat(f"E_kugel_{k % 4}", farben[k % 4]),
                    loc=(bx + rk * math.cos(a), by + rk * math.sin(a), 0.12 + zk), line=0.002, segs=10, rings=6)
    for k in range(30):
        f = k / 30.0
        zk = 0.5 + f * 1.55
        rk = 0.62 * (1.0 - (zk - 0.45) / 1.85) * 0.95 + 0.02
        a = 0.9 * k
        T.ellipsoid(f"e_baumlicht_{k}", (0.028, 0.028, 0.034), T.mat("L_baumlicht", "#ffe28a"),
                    loc=(bx + rk * math.cos(a), by + rk * math.sin(a), 0.12 + zk), line=0, segs=8, rings=5)
    stern = []
    for k in range(10):
        r = 0.11 if k % 2 == 0 else 0.045
        a = math.radians(90 + 36 * k)
        stern.append((r * math.cos(a), r * math.sin(a)))
    P._prisma("e_baumstern", stern, 0.03, T.mat("L_stern", "#ffd23a"), loc=(bx, by, 2.42))
    # Küche hinter der Küchentür (Fliesen, Zeile mit Arbeitsplatte, Oberschränke, Kaffeemaschine)
    ka, kb = KUECHE_Y
    zarge = T.mat("S_zarge", "#f4f2ec")
    T.box("e_kuechenzarge_o", (0.14, kb - ka + 0.2, 0.1), zarge, loc=(x1 + 0.04, (ka + kb) / 2, 2.15), line=0.004)
    for yy in (ka - 0.05, kb + 0.05):
        T.box(f"e_kuechenzarge_{yy:.2f}", (0.14, 0.1, 2.1), zarge, loc=(x1 + 0.04, yy, 1.05), line=0.004)
    fliese = T.mat("E_kuechenwand", "#e3ece6")
    T.box("e_kuechenboden", (2.2, 3.2, 0.06), T.mat("E_kuechenboden", "#cfc6b6"), loc=(x1 + 1.2, 2.2, -0.02), line=0)
    T.box("e_kuechenwand_o", (0.1, 3.2, RH), fliese, loc=(x1 + 2.0, 2.2, RH / 2), line=0)
    for yy in (0.6, 3.8):
        T.box(f"e_kuechenwand_{yy}", (2.2, 0.1, RH), fliese, loc=(x1 + 1.0, yy, RH / 2), line=0)
    T.box("e_kuechendecke", (2.2, 3.2, 0.1), T.mat("E_decke", "#f6efe2"), loc=(x1 + 1.0, 2.2, RH + 0.05), line=0)
    T.box("e_kuechenzeile", (0.62, 2.6, 0.88), T.mat("E_kuechenfront", "#f2efe8"), loc=(x1 + 1.64, 2.2, 0.44),
          line=0.006)
    T.box("e_arbeitsplatte", (0.66, 2.64, 0.04), T.mat("E_arbeitsplatte", "#5a4a3c"), loc=(x1 + 1.63, 2.2, 0.9),
          line=0.004)
    T.box("e_oberschrank", (0.36, 2.6, 0.7), T.mat("E_kuechenfront", "#f2efe8"), loc=(x1 + 1.77, 2.2, 1.85), line=0.006)
    T.box("e_kaffeemaschine", (0.22, 0.2, 0.3), T.mat("E_maschine", "#2a2a30"), loc=(x1 + 1.7, 1.9, 1.07), line=0.004)
    T.cylinder("e_kuechenlampe", 0.18, 0.08, T.mat("L_deckenlampe", "#fff6dc"), loc=(x1 + 1.0, 2.2, RH - 0.06),
               line=0.003)
    tx, ty = TISCH
    if couch:
        P.plaetzchenteller("e_plaetzchen_couch", loc=(tx - 0.2, ty, 0.42))


def _tischdecke():
    ex, ey = ESSTISCH
    z = TAFEL_Z
    decke = T.mat("E_tischdecke", "#fbf8f2")
    T.box("e_tischdecke", (1.64, 1.09, 0.012), decke, loc=(ex, ey, z + 0.002), line=0.003)
    for sy in (-1, 1):
        T.box(f"e_tischdecke_saum_{sy}", (1.64, 0.012, 0.16), decke, loc=(ex, ey + sy * 0.545, z - 0.074), line=0.003)
    for sx in (-1, 1):
        T.box(f"e_tischdecke_kopf_{sx}", (0.012, 1.09, 0.16), decke, loc=(ex + sx * 0.82, ey, z - 0.074), line=0.003)
    T.box("e_laeufer", (1.66, 0.3, 0.004), T.mat("E_laeufer", "#b8262f"), loc=(ex, ey, z + 0.01), line=0.002)


def salat(name, loc, r=0.085, h=0.04, parent=None, stuecke=7):
    """Kartoffelsalat als Häufchen: gelber Berg mit Kartoffelwürfeln, Gurkenstücken und Schnittlauch."""
    x, y, z = loc
    T.ellipsoid(f"{name}_berg", (2 * r, 2 * r * 0.9, h), T.mat("E_kartoffelsalat", "#ecd27a"), loc=(x, y, z + h * 0.35),
                parent=parent, line=0.0025, segs=14, rings=7)
    farben = (("E_kartoffel", "#f3e19a"), ("E_gurke", "#6f9e3c"), ("E_kartoffel", "#f3e19a"), ("E_wurststueck", "#d9877a"))
    for k in range(stuecke):
        a = 2.399 * k
        rr = r * (0.25 + 0.5 * ((k * 0.37) % 1.0))
        nm, col = farben[k % 4]
        T.box(f"{name}_stueck_{k}", (0.018, 0.018, 0.016), T.mat(nm, col),
              loc=(x + rr * math.cos(a), y + rr * math.sin(a), z + h * (0.55 + 0.25 * (1 - rr / r))), parent=parent,
              line=0.0012)
    for k in range(4):
        a = 1.3 + 1.7 * k
        T.box(f"{name}_lauch_{k}", (0.004, 0.004, 0.012), T.mat("E_schnittlauch", "#2f7a3a"),
              loc=(x + r * 0.4 * math.cos(a), y + r * 0.4 * math.sin(a), z + h * 0.85), parent=parent, line=0)


def wuerstchen(name, loc, rot=0.0, parent=None, n=2, abstand=0.03, laenge=0.11):
    """Wiener Würstchen nebeneinander (längs in Richtung rot)."""
    x, y, z = loc
    a = math.radians(rot)
    for k in range(n):
        off = (k - (n - 1) / 2) * abstand
        T.ellipsoid(f"{name}_{k}", (laenge, 0.026, 0.026), T.mat("E_wuerstchen", "#c86f4c"),
                    loc=(x - off * math.sin(a), y + off * math.cos(a), z + 0.013), parent=parent, line=0.002, segs=12,
                    rings=6, rot=("Z", rot))


def _festessen():
    """Weihnachts-Special: Festessen an Heiligabend. An jedem Platz ein Teller mit Kartoffelsalat und zwei Würstchen,
    die große Salatschüssel steht direkt vor deinem Platz (West), in der Mitte eine Würstchenplatte. Dein Teller ist
    beweglich (siehe beweglich()). Keine Flaschen auf dem Tisch."""
    ex, ey = ESSTISCH
    z = TAFEL_Z
    _tischdecke()
    porz = T.mat("E_porzellan", "#fbfbf7")
    gold = T.mat("E_porzellan_rand", "#c8a046")
    silber = T.mat("E_silber", "#c9ccd2")
    for nm, (dx, dy) in TELLER.items():
        rot = PLATZ[nm][1]
        x, y = ex + dx, ey + dy
        rx, ry = _rechts(rot)
        if nm not in ("west", "sw"):   # sw bleibt frei: da steht später dein Tellerstapel
            T.cylinder(f"e_teller_{nm}", 0.085, 0.012, porz, loc=(x, y, z + 0.015), line=0.002, segs=24, r2=0.1)
            T.torus(f"e_tellerrand_{nm}", 0.093, 0.0035, gold, loc=(x, y, z + 0.0215), axis="Z", segs=24, rsegs=4, line=0)
            salat(f"e_portion_{nm}", (x - 0.02 * rx, y - 0.02 * ry, z + 0.021), r=0.05, h=0.03, stuecke=4)
            wuerstchen(f"e_wurst_{nm}", (x + 0.04 * rx, y + 0.04 * ry, z + 0.021), rot=rot + 90, n=2, laenge=0.09)
        for side, (nm2, lang) in ((1, ("messer", 0.17)), (-1, ("gabel", 0.16))):
            o = T.box(f"e_{nm2}_{nm}", (0.012, lang, 0.004), silber,
                      loc=(x + side * 0.125 * rx, y + side * 0.125 * ry, z + 0.012), line=0.001)
            o.rotation_euler[2] = math.radians(rot)
    # Große Salatschüssel vor deinem Platz
    sx, sy, sz = SCHUESSEL
    T.cylinder("e_schuessel", 0.1, 0.12, T.mat("E_schuessel", "#f6f3ec"), loc=(sx, sy, sz + 0.06), line=0.003, segs=28,
               r2=0.165)
    T.torus("e_schuesselrand", 0.163, 0.006, T.mat("E_schuessel_rand", "#2e64c8"), loc=(sx, sy, sz + 0.12), axis="Z",
            segs=28, rsegs=5, line=0)
    salat("e_schuesselsalat", (sx, sy, sz + 0.095), r=0.15, h=0.075, stuecke=14)
    # Holzlöffel steckt schräg im Salat (Stiel zeigt nach hinten links, weg von dir)
    holz = T.mat("E_holz_loeffel", "#c99a5a")
    P._stab("e_salatloeffel", (sx + 0.05, sy + 0.07, sz + 0.1), (sx + 0.12, sy + 0.25, sz + 0.27), 0.011, holz, None, 0.002)
    T.ellipsoid("e_salatloeffel_kelle", (0.045, 0.035, 0.02), holz, loc=(sx + 0.02, sy + 0.025, sz + 0.105), line=0.002,
                segs=12, rings=6)
    # Würstchenplatte in der Mitte
    T.ellipsoid("e_wurstplatte", (0.36, 0.22, 0.025), porz, loc=(ex + 0.02, ey - 0.12, z + 0.02), line=0.003, segs=24,
                rings=6)
    for k in range(6):
        wuerstchen(f"e_platte_wurst_{k}", (ex - 0.08 + 0.04 * k, ey - 0.12 + 0.02 * (k % 2), z + 0.03), rot=78, n=1,
                   laenge=0.12)
    # Brotkorb
    T.cylinder("e_brotkorb", 0.09, 0.06, T.mat("E_korb", "#b07a3e"), loc=(ex + 0.05, ey + 0.2, z + 0.03), line=0.003,
               segs=18, r2=0.11)
    for k in range(3):
        T.ellipsoid(f"e_broetchen_{k}", (0.08, 0.06, 0.05), T.mat("E_broetchen", "#d9a35a"),
                    loc=(ex + 0.02 + 0.04 * k, ey + 0.19 + 0.02 * (k % 2), z + 0.075), line=0.002, segs=12, rings=6)


def _geschenk(name, x, y, w, d, h, papier, schleife, z0=0.0, parent=None):
    T.box(f"{name}_box", (w, d, h), T.mat(f"E_papier_{papier}", papier), loc=(x, y, z0 + h / 2), parent=parent,
          line=0.004, bevel=0.006)
    sm = T.mat(f"E_schleife_{schleife}", schleife)
    T.box(f"{name}_band_x", (w + 0.006, 0.035, h + 0.006), sm, loc=(x, y, z0 + h / 2), parent=parent, line=0)
    T.box(f"{name}_band_y", (0.035, d + 0.006, h + 0.006), sm, loc=(x, y, z0 + h / 2), parent=parent, line=0)
    for k, a in enumerate((-35, 35)):
        T.ellipsoid(f"{name}_schleife_{k}", (0.07, 0.035, 0.05), sm, loc=(x + 0.025 * (1 if k else -1), y, z0 + h + 0.02),
                    parent=parent, line=0.002, segs=10, rings=6, rot=("Y", a))


def _heiligabend_deko():
    """Weihnachts-Special: Fotos, Baum und Küche wie in Folge 8, dazu Geschenke unter dem Baum, Steckdose an der
    Nordwand, Brettspiel-Schachtel auf dem Couchtisch, Hocker für Gabi."""
    _nachbarn_deko(couch=False)
    for k, (x, y, w, d, h, pap, sch) in enumerate(GESCHENKE):
        if TAPE:   # „Das Last-Minute-Geschenk“: alle Geschenke in Panzertape gewickelt (silberne Klumpen)
            P.tapepaket(f"e_geschenk_{k}", loc=(x, y, 0.0), rot=(0, 0, 7 * k - 12), groesse=(w * 1.05, d * 1.05, h * 1.1),
                        seed=k + 3)
        else:
            _geschenk(f"e_geschenk_{k}", x, y, w, d, h, pap, sch)
    # Steckdose (weiß, zwei Löcher) an der Nordwand
    sx, sy, sz = STECKDOSE
    T.box("e_steckdose", (0.085, 0.016, 0.085), T.mat("E_steckdose", "#f4f2ec"), loc=(sx, sy, sz), line=0.002, bevel=0.01)
    T.cylinder("e_steckdose_mulde", 0.03, 0.008, T.mat("E_steckdose_mulde", "#dcd8d0"), loc=(sx, sy - 0.009, sz),
               line=0.001, axis="Y", segs=16)
    for k in (-1, 1):
        T.cylinder(f"e_steckdose_loch_{k}", 0.0045, 0.01, T.mat("E_loch", "#1a1a1e"), loc=(sx + 0.0095 * k, sy - 0.012, sz),
                   line=0, axis="Y", segs=8)
    # Schachtel des Brettspiels (Deckel offen daneben) und Hocker
    tx, ty = TISCH
    T.box("e_spielschachtel", (0.3, 0.3, 0.05), T.mat("E_schachtel", "#e3b341"), loc=(tx + 0.42, ty + 0.12, 0.445),
          line=0.003)
    T.box("e_spielschachtel_bild", (0.22, 0.22, 0.004), T.mat("E_schachtel_bild", "#2e64c8"),
          loc=(tx + 0.42, ty + 0.12, 0.472), line=0)
    hx, hy = HOCKER
    T.cylinder("e_hocker", 0.2, 0.42, T.mat("E_hocker", "#8a5a9a"), loc=(hx, hy, 0.21), line=0.006, segs=22, r2=0.19)


def bauen():
    _aussen()
    _fassade()
    _wohnzimmer()
    if STRICK:
        P.schalberg("schalberg", loc=SCHALBERG, n=8, rot=4.0)
        P.wollkorb("wollkorb", loc=WOLLKORB)


def beweglich():
    """Haustür (Scharnier links innen, öffnet nach innen) mit Türkranz; Adventskranz mit zwei Flammen (flackern).
    Folge 8 (NACHBARN): grüne Tür, Adventskranz mit drei Flammen auf der Kaffeetafel, Dackel (Kopf und Schwanz
    beweglich), Blaulicht vor dem Westfenster (im Schnitt per skal 0 = aus, 1 = an)."""
    out = []
    tuer = T.empty("elterntuer", (-TUER_B / 2 + 0.02, 0.06, 0.0))
    blatt, kass = ("#2f5a46", "#264a3a") if NACHBARN else ("#7a2e2e", "#692626")
    T.box("elterntuer_blatt", (TUER_B - 0.04, 0.07, TUER_H - 0.02), T.mat("E_haustuer", blatt),
          loc=(TUER_B / 2 - 0.02, 0, TUER_H / 2), parent=tuer, line=0.008, bevel=0.01)
    for k, z in enumerate((0.55, 1.45)):
        T.box(f"elterntuer_kassette_{k}", (0.7, 0.02, 0.62), T.mat("E_haustuer_k", kass),
              loc=(TUER_B / 2 - 0.02, -0.04, z), parent=tuer, line=0.004)
    T.ellipsoid("elterntuer_knauf", (0.08, 0.06, 0.08), T.mat("S_knauf", "#d9b44a"), loc=(TUER_B - 0.18, -0.07, 1.05),
                parent=tuer, line=0.004)
    P.tuerkranz("elterntuer_kranz", loc=(TUER_B / 2 - 0.02, -0.07, 1.58), s=0.9, parent=tuer)
    out.append(tuer)
    n = 4 if HEILIGABEND else (3 if NACHBARN else 2)
    kranz = P.adventskranz("adventskranz", loc=KRANZ_HL if HEILIGABEND else (KRANZ8 if NACHBARN else KRANZ), brennend=n)
    out.append(kranz)
    for k in range(n):
        out.append(bpy_obj(f"adventskranz_flamme_{k}"))
    if NACHBARN or HEILIGABEND:
        out.append(P.dackel("dackel", loc=(ESSTISCH[0] + 1.3, ESSTISCH[1] - 0.25, 0.0), rot=90))
        out.append(bpy_obj("dackel_kopf"))
        out.append(bpy_obj("dackel_schwanz"))
    if NACHBARN:
        bl = T.empty("blaulicht", (RAUM[0] + 0.01, 3.8, 1.5))
        T.plane("blaulicht_flaeche", (1.3, 1.2), T.mat("L_blaulicht", "#3f7dff"), parent=bl, rot=(90, 0, 90))
        out.append(bl)
    elif HEILIGABEND:
        out += _heiligabend_beweglich()
    else:
        out.append(P.chipstuete("chips", loc=(0.35, 5.92, 0.86), rot=(-20, 0, 90), s=0.9))
    return out


SPIELFIGUREN = [(-0.17, -0.17, "#d8232e"), (-0.12, -0.19, "#d8232e"), (0.17, -0.17, "#2e64c8"), (0.19, -0.12, "#2e64c8"),
                (0.17, 0.17, "#e3b341"), (0.12, 0.19, "#e3b341"), (-0.17, 0.17, "#2f9a4e"), (-0.06, 0.0, "#2f9a4e")]
WUERFEL = [(0.33, -0.12), (0.36, -0.02)]   # neben dem Brett (relativ zur Brettmitte)
SPRITZER = [(0.22, 0.05, 0.16), (-0.05, 0.24, 0.2), (0.18, -0.2, 0.13), (-0.02, -0.26, 0.22), (0.28, 0.16, 0.08),
            (0.1, 0.3, 0.1), (0.3, -0.06, 0.24)]   # Kartoffelsalat fliegt beim Reinfallen (relativ zur Schüssel)


def _heiligabend_beweglich():
    """Weihnachts-Special, beweglich:
    - teller_west (dein Teller mit Würstchen) und teller_west_berg (Salatberg: Oma häuft auf, Skalierung),
      tellerstapel (vier leere Teller übereinander, ab „vier Teller“),
    - brett (Spielbrett auf dem Couchtisch), spielfigur_0…7, wuerfel_0/1 (fliegen beim Umwerfen),
    - stecker (Stecker der Lichterkette, steckt in der Steckdose; im Schnitt herausziehen/einstecken),
    - spritzer (Kartoffelsalat-Spritzer um die Schüssel, Skalierung 0 → 1 beim Reinfallen)."""
    out = []
    ex, ey = ESSTISCH
    z = TAFEL_Z
    porz = T.mat("E_porzellan", "#fbfbf7")
    gold = T.mat("E_porzellan_rand", "#c8a046")
    tw = T.empty("teller_west", (ex + TELLER["west"][0], ey, z + 0.015))
    T.cylinder("teller_west_k", 0.085, 0.012, porz, loc=(0, 0, 0), parent=tw, line=0.002, segs=24, r2=0.1)
    T.torus("teller_west_rand", 0.093, 0.0035, gold, loc=(0, 0, 0.0065), parent=tw, axis="Z", segs=24, rsegs=4, line=0)
    wuerstchen("teller_west_wurst", (0.0, 0.05, 0.006), rot=0, parent=tw, n=2, laenge=0.09)
    berg = T.empty("teller_west_berg", (-0.01, -0.015, 0.006), tw)
    salat("teller_west_salat", (0, 0, 0), r=0.06, h=0.045, parent=berg, stuecke=6)
    out += [tw, berg]
    st = T.empty("tellerstapel", (ex + TELLER["west"][0], ey, z + 0.015))
    for k in range(4):
        T.cylinder(f"tellerstapel_{k}", 0.085, 0.012, porz, loc=(0.004 * (k % 2), -0.003 * k, 0.014 * k), parent=st,
                   line=0.002, segs=24, r2=0.1)
        T.torus(f"tellerstapel_rand_{k}", 0.093, 0.0035, gold, loc=(0.004 * (k % 2), -0.003 * k, 0.014 * k + 0.0065),
                parent=st, axis="Z", segs=24, rsegs=4, line=0)
    T.ellipsoid("tellerstapel_rest", (0.05, 0.03, 0.01), T.mat("E_kartoffelsalat", "#ecd27a"), loc=(0.02, 0.01, 0.06),
                parent=st, line=0.001, segs=8, rings=4)
    out.append(st)
    # Spielbrett: grüne Platte, Laufweg aus weißen Feldern, vier farbige Ecken, Stern in der Mitte (keine Marke)
    bx, by, bz = BRETT
    br = T.empty("brett", (bx, by, bz), None)
    T.box("brett_platte", (0.52, 0.52, 0.016), T.mat("E_brett", "#2f8a4e"), loc=(0, 0, 0), parent=br, line=0.003)
    feld = T.mat("E_brettfeld", "#f6f2e6")
    for k in range(24):
        seite, j = divmod(k, 6)
        u = -0.2 + 0.08 * j
        px, py = ((u, -0.2), (0.2, u), (-u, 0.2), (-0.2, -u))[seite]
        T.box(f"brett_feld_{k}", (0.05, 0.05, 0.004), feld, loc=(px, py, 0.009), parent=br, line=0)
    for k, (px, py, col) in enumerate(((-0.17, -0.17, "#d8232e"), (0.17, -0.17, "#2e64c8"), (0.17, 0.17, "#e3b341"),
                                       (-0.17, 0.17, "#2f9a4e"))):
        T.box(f"brett_ecke_{k}", (0.1, 0.1, 0.005), T.mat(f"E_brettecke_{k}", col), loc=(px, py, 0.009), parent=br, line=0)
    stern = [(0.05 * math.cos(math.radians(90 + 36 * k)) * (1 if k % 2 == 0 else 0.45),
              0.05 * math.sin(math.radians(90 + 36 * k)) * (1 if k % 2 == 0 else 0.45)) for k in range(10)]
    P._prisma("brett_stern", stern, 0.004, T.mat("E_brettstern", "#e3b341"), parent=br, loc=(0, 0, 0.009))
    out.append(br)
    for k, (px, py, col) in enumerate(SPIELFIGUREN):
        f = T.empty(f"spielfigur_{k}", (bx + px, by + py, bz + 0.011), None)
        m = T.mat(f"E_spielfigur_{col}", col)
        T.cylinder(f"spielfigur_{k}_k", 0.018, 0.042, m, loc=(0, 0, 0.021), parent=f, line=0.0015, segs=12, r2=0.009)
        T.ellipsoid(f"spielfigur_{k}_kopf", (0.024, 0.024, 0.024), m, loc=(0, 0, 0.05), parent=f, line=0.0015, segs=10,
                    rings=6)
        out.append(f)
    for k, (px, py) in enumerate(WUERFEL):
        w = T.empty(f"wuerfel_{k}", (bx + px, by + py, bz - 0.008 + 0.016), None)
        T.box(f"wuerfel_{k}_k", (0.032, 0.032, 0.032), T.mat("E_wuerfel", "#fbfbf7"), loc=(0, 0, 0), parent=w,
              line=0.0015, bevel=0.005)
        for j, (a, b) in enumerate(((-0.008, -0.008), (0, 0), (0.008, 0.008))):
            T.ellipsoid(f"wuerfel_{k}_auge_{j}", (0.006, 0.006, 0.003), T.mat("E_wuerfelauge", "#1a1a1e"),
                        loc=(a, b, 0.0165), parent=w, line=0, segs=6, rings=4)
        out.append(w)
    # Stecker der Lichterkette (steckt in der Steckdose, Kabel hängt nach unten zum Baum)
    sx, sy, sz = STECKDOSE
    sk = T.empty("stecker", (sx, sy - 0.032, sz), None)
    T.box("stecker_k", (0.036, 0.04, 0.036), T.mat("E_stecker", "#f4f2ec"), loc=(0, -0.008, 0), parent=sk, line=0.002,
          bevel=0.008)
    T.cylinder("stecker_tuelle", 0.009, 0.03, T.mat("E_kabel_w", "#f4f2ec"), loc=(0, -0.04, 0), parent=sk, line=0.001,
               axis="Y", segs=10)
    for k in (-1, 1):
        T.cylinder(f"stecker_stift_{k}", 0.0035, 0.024, T.mat("E_stift", "#c9ccd2"), loc=(0.0095 * k, 0.022, 0), parent=sk,
                   line=0, axis="Y", segs=8)
    km = T.mat("Kabel_w", "#eeeeea")
    pts = [(0, -0.055, 0), (-0.02, -0.12, -0.08), (-0.08, -0.2, -0.22), (-0.25, -0.28, -0.3), (-0.5, -0.35, -0.31)]
    for k in range(len(pts) - 1):
        P._stab(f"stecker_kabel_{k}", pts[k], pts[k + 1], 0.005, km, sk)
    out.append(sk)
    # Spritzer (beim Reinfallen)
    qx, qy, qz = SCHUESSEL
    sp = T.empty("spritzer", (qx, qy, qz + 0.14), None)
    for k, (dx, dy, dz) in enumerate(SPRITZER):
        T.ellipsoid(f"spritzer_{k}", (0.035 + 0.01 * (k % 3), 0.03, 0.028), T.mat("E_kartoffelsalat", "#ecd27a"),
                    loc=(dx, dy, dz), parent=sp, line=0.0015, segs=10, rings=6)
    out.append(sp)
    return out


def bpy_obj(name):
    import bpy
    return bpy.data.objects[name]
