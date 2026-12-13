"""Set „eltern“ (Folge 4): das Haus seiner Eltern am Vormittag. Außen: verschneiter Vorgarten, Weg zur Haustür,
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

# WER WAR'S? „Omas Plätzchen“ (Krimi): dasselbe Wohnzimmer, aber das Westfenster ist eine echte Öffnung (dahinter
# Abenddämmerung und fallender Schnee), Messlatte an der Südwand (Gegenüberstellung), Lichterkette im Karton auf der
# Fensterbank, keine Torte, auf dem Tisch Lenas Bild und Wachsmalstifte, Energydosen neben dem Sofa.
KRIMI = False
FENSTER_Y, FENSTER_Z, FENSTER_B, FENSTER_H = 3.8, 1.5, 1.3, 1.2   # Westfenster: Mitte (y, z), Breite, Höhe
FENSTERBANK_Z = FENSTER_Z - FENSTER_H / 2                         # 0,9
KARTON = (RAUM[0] + 0.1, FENSTER_Y - 0.36)                        # Karton auf der Fensterbank (x, y), Bild nach +X
MESSLATTE_X = (0.75, 3.35)                                        # Messlatte an der Südwand (x von … bis)
DOSE_TISCH = (TISCH[0] - 0.22, TISCH[1] - 0.06)                    # volle Dose auf dem Couchtisch (Rückblende)
DOSEN_SOFA = (SOFA_X[1] + 0.34, SOFA[1] - 0.62)                    # Energydosen neben dem Sofa (Nachbar)
BILD_LENA = (ESSTISCH[0] - 0.4, ESSTISCH[1] - 0.28)                # Lenas Bild vor ihrem Platz (sw)
SCHNEE_P = 1.6                                                    # Musterhöhe des Schneefalls (für den Endlos-Lauf)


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
    if KRIMI:   # Westwand mit echter Fensteröffnung
        ya, yb = FENSTER_Y - FENSTER_B / 2, FENSTER_Y + FENSTER_B / 2
        za, zb = FENSTER_Z - FENSTER_H / 2, FENSTER_Z + FENSTER_H / 2
        wx = x0 - 0.05
        T.box("e_wand_w_s", (0.1, ya - y0, RH), wand, loc=(wx, (y0 + ya) / 2, RH / 2), line=0)
        T.box("e_wand_w_n", (0.1, y1 - yb, RH), wand, loc=(wx, (yb + y1) / 2, RH / 2), line=0)
        T.box("e_wand_w_u", (0.1, yb - ya, za), wand, loc=(wx, FENSTER_Y, za / 2), line=0)
        T.box("e_wand_w_o", (0.1, yb - ya, RH - zb), wand, loc=(wx, FENSTER_Y, (RH + zb) / 2), line=0)
    else:
        T.box("e_wand_w", (0.1, y1 - y0, RH), wand, loc=(x0 - 0.05, (y0 + y1) / 2, RH / 2), line=0)
    if NACHBARN:   # Ostwand mit Küchentür
        ka, kb = KUECHE_Y
        T.box("e_wand_o_s", (0.1, ka - y0, RH), wand, loc=(x1 + 0.05, (y0 + ka) / 2, RH / 2), line=0)
        T.box("e_wand_o_n", (0.1, y1 - kb, RH), wand, loc=(x1 + 0.05, (kb + y1) / 2, RH / 2), line=0)
        T.box("e_wand_o_o", (0.1, kb - ka, RH - 2.1), wand, loc=(x1 + 0.05, (ka + kb) / 2, (RH + 2.1) / 2), line=0)
    else:
        T.box("e_wand_o", (0.1, y1 - y0, RH), wand, loc=(x1 + 0.05, (y0 + y1) / 2, RH / 2), line=0)
    T.box("e_fussleiste_n", (x1 - x0, 0.03, 0.08), T.mat("E_leiste", "#f6f2ea"), loc=(0, y1 - 0.015, 0.04), line=0.003)
    if KRIMI:
        _fenster_krimi()
    else:
        T.plane("e_fenster_innen", (1.3, 1.2), T.mat("L_tageslicht", "#dff0ff"), loc=(x0 + 0.004, 3.8, 1.5),
                rot=(90, 0, 90))
    for nm, sz, lc in (("u", (0.08, 1.4, 0.07), (x0 + 0.03, 3.8, 0.9)), ("o", (0.08, 1.4, 0.07), (x0 + 0.03, 3.8, 2.1)),
                       ("m", (0.06, 0.06, 1.2), (x0 + 0.03, 3.8, 1.5))):
        if KRIMI:
            break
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
    if not NACHBARN:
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
    if NACHBARN:   # Kaffeetafel für sechs: zwei Stühle an den Kopfenden
        stuehle += ((-0.95, 0.0, -90), (0.95, 0.0, 90))
    for k, (dx, dy, rz) in enumerate(stuehle):
        st = T.empty(f"e_stuhl_{k}", (ex + dx, ey + dy, 0))
        st.rotation_euler[2] = math.radians(rz)
        T.box(f"e_stuhlsitz_{k}", (0.44, 0.42, 0.05), holz, loc=(0, 0, 0.46), parent=st, line=0.004)
        T.box(f"e_stuhllehne_{k}", (0.44, 0.05, 0.45), holz, loc=(0, -0.19, 0.72), parent=st, line=0.004)
        for j, (a, b) in enumerate(((-0.19, -0.18), (0.19, -0.18), (-0.19, 0.18), (0.19, 0.18))):
            T.box(f"e_stuhlbein_{k}_{j}", (0.04, 0.04, 0.44), holz, loc=(a, b, 0.22), parent=st, line=0.003)
    if NACHBARN:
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
    if KRIMI:   # abgeräumt: nur Lenas Bild, Wachsmalstifte und eine Tasse Kaffee (Gabis)
        bx, by = BILD_LENA
        T.plane("e_lena_bild", (0.297, 0.21), T.mat("E_lena_bild", "#ffffff", tex=os.path.join(A, "lena_bild.png")),
                loc=(bx, by, z + 0.0095), rot=(0, 0, 180))   # über der Decke (Oberkante z + 0,008)
        P.stifte("e_stifte", loc=(bx + 0.2, by + 0.02, z + 0.006))
        P.kaffeetasse("e_tasse_gabi", loc=(ex + 0.45, ey + 0.25, z + 0.009), rot=-90)
        return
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


def _nachbarn_deko():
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
    if KRIMI:
        _krimi_deko()
    else:
        P.plaetzchenteller("e_plaetzchen_couch", loc=(tx - 0.2, ty, 0.42))


def _fenster_krimi():
    """Westfenster als Öffnung: Rahmen ringsum mit Kreuz, Fensterbank innen und außen (mit Schnee), Blick nach draußen
    (Bild in 0,8 m Abstand hinter der Wand). Der fallende Schnee hängt beweglich am Drehpunkt „schneefall“."""
    x0 = RAUM[0]
    ya, yb = FENSTER_Y - FENSTER_B / 2, FENSTER_Y + FENSTER_B / 2
    za, zb = FENSTER_Z - FENSTER_H / 2, FENSTER_Z + FENSTER_H / 2
    rahmen = T.mat("Z_rahmen", "#e9e6df")
    for nm, sz, lc in (("u", (0.08, FENSTER_B + 0.08, 0.07), (x0 + 0.03, FENSTER_Y, za)),
                       ("o", (0.08, FENSTER_B + 0.08, 0.07), (x0 + 0.03, FENSTER_Y, zb)),
                       ("l", (0.08, 0.07, FENSTER_H), (x0 + 0.03, ya, FENSTER_Z)),
                       ("r", (0.08, 0.07, FENSTER_H), (x0 + 0.03, yb, FENSTER_Z)),
                       ("m", (0.06, 0.06, FENSTER_H), (x0 + 0.03, FENSTER_Y, FENSTER_Z)),
                       ("q", (0.06, FENSTER_B, 0.05), (x0 + 0.03, FENSTER_Y, FENSTER_Z + 0.18))):
        T.box(f"e_fensterrahmen_{nm}", sz, rahmen, loc=lc, line=0.004)
    laibung = T.mat("E_laibung", "#f4ede0")
    for nm, sz, lc in (("s", (0.12, 0.012, FENSTER_H), (x0 - 0.05, ya + 0.006, FENSTER_Z)),
                       ("n", (0.12, 0.012, FENSTER_H), (x0 - 0.05, yb - 0.006, FENSTER_Z)),
                       ("o", (0.12, FENSTER_B, 0.012), (x0 - 0.05, FENSTER_Y, zb - 0.006))):
        T.box(f"e_laibung_{nm}", sz, laibung, loc=lc, line=0)
    T.box("e_fensterbank", (0.24, FENSTER_B + 0.24, 0.035), T.mat("E_fensterbank", "#f7f5f0"),
          loc=(x0 + 0.06, FENSTER_Y, za - 0.0175), line=0.004, bevel=0.006)
    T.box("e_fensterbank_aussen", (0.2, FENSTER_B + 0.1, 0.04), T.mat("S_sockel", "#8d8a84"),
          loc=(x0 - 0.2, FENSTER_Y, za - 0.03), line=0.004)
    schnee = T.mat("H_schnee", "#eef3fa")
    T.box("e_fensterbank_schnee", (0.18, FENSTER_B + 0.04, 0.06), schnee, loc=(x0 - 0.2, FENSTER_Y, za + 0.02),
          line=0.004, bevel=0.025)
    for k, (dy, h) in enumerate(((-0.42, 0.1), (0.05, 0.07), (0.4, 0.12))):   # Schneehäufchen am Rahmen
        T.ellipsoid(f"e_schneehaufen_{k}", (0.16, 0.34, h), schnee, loc=(x0 - 0.16, FENSTER_Y + dy, za + 0.05),
                    line=0.003)
    T.plane("e_draussen", (5.0, 3.6), T.mat("E_draussen", "#ffffff", tex=os.path.join(A, "fenster_draussen.png")),
            loc=(x0 - 0.85, FENSTER_Y, 1.1), rot=(90, 0, 90))


def _krimi_deko():
    """Messlatte (Südwand, östlich der Haustür), Karton mit der Lichterkette auf der Fensterbank (Bild zum Raum),
    fünf leere Energydosen neben dem Sofa, eine Steckdosen-Lichterkette am Baum ist schon da."""
    x0 = RAUM[0]
    xa, xb = MESSLATTE_X
    T.plane("e_messlatte", (xb - xa, 2.2), T.mat("E_messlatte", "#ffffff", tex=os.path.join(A, "messlatte.png")),
            loc=((xa + xb) / 2, RAUM[2] + 0.012, 1.1), rot=(90, 0, 180))
    kx, ky = KARTON
    P.karton_lichterkette("e_karton", loc=(kx + 0.02, ky, FENSTERBANK_Z), rot=90,
                          tex=os.path.join(A, "karton_lichterkette.png"))
    dx, dy = DOSEN_SOFA
    for k, (ox, oy, kipp) in enumerate(((0, 0, 0), (0.08, 0.03, 0), (0.04, -0.07, 0), (-0.06, 0.06, 0),
                                        (0.13, -0.08, 90))):
        P.dose(f"e_dose_{k}", loc=(dx + ox, dy + oy, 0.033 if kipp else 0.0), rot=(kipp, 0, 30 * k))


def bauen():
    _aussen()
    _fassade()
    _wohnzimmer()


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
    n = 3 if NACHBARN else 2
    kranz = P.adventskranz("adventskranz", loc=KRANZ8 if NACHBARN else KRANZ, brennend=n)
    out.append(kranz)
    for k in range(n):
        out.append(bpy_obj(f"adventskranz_flamme_{k}"))
    if NACHBARN:
        out.append(P.dackel("dackel", loc=(ESSTISCH[0] + 1.3, ESSTISCH[1] - 0.25, 0.0), rot=90))
        out.append(bpy_obj("dackel_kopf"))
        out.append(bpy_obj("dackel_schwanz"))
        if KRIMI:
            # das letzte Plätzchen im Maul des Dackels (Zimtstern hochkant, Zuckerguss zur Kamera)
            P._prisma("dackel_keks", P._stern5(0.04, 0.019), 0.014, T.mat("Keks_braun", "#9a5a2c"),
                      parent=bpy_obj("dackel_kopf"), loc=(0.0, -0.212, -0.05))
            P._prisma("dackel_keks_guss", P._stern5(0.033, 0.015), 0.004, T.mat("Keks_guss", "#fbf6ec"),
                      parent=bpy_obj("dackel_kopf"), loc=(0.0, -0.2205, -0.05), line=0)
            out.append(_schneefall())
            dx, dy = DOSE_TISCH
            out.append(P.keksdose("dose_voll", loc=(dx, dy, 0.42), voll=True))
        bl = T.empty("blaulicht", (RAUM[0] + 0.01, 3.8, 1.5))
        T.plane("blaulicht_flaeche", (1.3, 1.2), T.mat("L_blaulicht", "#3f7dff"), parent=bl, rot=(90, 0, 90))
        out.append(bl)
    else:
        out.append(P.chipstuete("chips", loc=(0.35, 5.92, 0.86), rot=(-20, 0, 90), s=0.9))
    return out


def _schneefall():
    """Flocken hinter dem Westfenster (zwischen Wand und Bild), Muster in z periodisch (SCHNEE_P): Im Schnitt sinkt
    der Drehpunkt gleichmäßig um SCHNEE_P und springt dann zurück, das sieht man nicht."""
    import random
    rnd = random.Random(5)
    x0 = RAUM[0]
    sf = T.empty("schneefall", (x0 - 0.42, FENSTER_Y, FENSTER_Z - FENSTER_H / 2 - 0.2))
    weiss = T.mat("L_flocke", "#ffffff")
    for k in range(110):
        x = rnd.uniform(-0.3, 0.3)
        y = rnd.uniform(-FENSTER_B / 2 - 0.45, FENSTER_B / 2 + 0.45)
        z = rnd.uniform(0.0, SCHNEE_P)
        d = rnd.uniform(0.028, 0.05)
        for rep in (0, 1):
            T.ellipsoid(f"schneefall_{k}_{rep}", (d, d, d), weiss, loc=(x, y, z + rep * SCHNEE_P), parent=sf, line=0,
                        segs=8, rings=5)
    return sf


def bpy_obj(name):
    import bpy
    return bpy.data.objects[name]
