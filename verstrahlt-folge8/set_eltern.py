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
    T.box("e_wand_o", (0.1, y1 - y0, RH), wand, loc=(x1 + 0.05, (y0 + y1) / 2, RH / 2), line=0)
    T.box("e_fussleiste_n", (x1 - x0, 0.03, 0.08), T.mat("E_leiste", "#f6f2ea"), loc=(0, y1 - 0.015, 0.04), line=0.003)
    T.plane("e_fenster_innen", (1.3, 1.2), T.mat("L_tageslicht", "#dff0ff"), loc=(x0 + 0.004, 3.8, 1.5), rot=(90, 0, -90))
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
    for k, (dx, dy, rz) in enumerate(((-0.4, -0.7, 0), (0.4, -0.7, 0), (-0.4, 0.7, 180), (0.4, 0.7, 180))):
        st = T.empty(f"e_stuhl_{k}", (ex + dx, ey + dy, 0))
        st.rotation_euler[2] = math.radians(rz)
        T.box(f"e_stuhlsitz_{k}", (0.44, 0.42, 0.05), holz, loc=(0, 0, 0.46), parent=st, line=0.004)
        T.box(f"e_stuhllehne_{k}", (0.44, 0.05, 0.45), holz, loc=(0, -0.19, 0.72), parent=st, line=0.004)
        for j, (a, b) in enumerate(((-0.19, -0.18), (0.19, -0.18), (-0.19, 0.18), (0.19, 0.18))):
            T.box(f"e_stuhlbein_{k}_{j}", (0.04, 0.04, 0.44), holz, loc=(a, b, 0.22), parent=st, line=0.003)
    T.cylinder("e_obstschale", 0.17, 0.07, T.mat("E_schale", "#e8e4dc"), loc=(ex + 0.2, ey, 0.815), line=0.004, segs=20,
               r2=0.1)
    for k, (dx, dy, c) in enumerate(((0.15, 0.04, "#d8343f"), (0.25, -0.04, "#e8c04a"), (0.2, 0.08, "#7ac04a"))):
        T.ellipsoid(f"e_apfel_{k}", (0.08, 0.08, 0.075), T.mat(f"E_obst_{c}", c), loc=(ex + dx, ey + dy, 0.87), line=0.003)
    T.box("e_zeitung", (0.32, 0.42, 0.012), T.mat("E_zeitung", "#ecebe6"), loc=(ex - 0.35, ey + 0.05, 0.786), line=0.002)
    # Die leere Ecke: kein Baum, nur der leere Ständer
    P.baumstaender("e_staender", loc=(STAENDER[0], STAENDER[1], 0.0))
    # Deckenlampe
    T.cylinder("e_deckenlampe", 0.3, 0.12, T.mat("L_deckenlampe", "#fff6dc"), loc=(0.5, 4.2, RH - 0.08), line=0.004,
               r2=0.22)


def bauen():
    _aussen()
    _fassade()
    _wohnzimmer()


def beweglich():
    """Haustür (Scharnier links innen, öffnet nach innen) mit Türkranz; Adventskranz mit zwei Flammen (flackern)."""
    out = []
    tuer = T.empty("elterntuer", (-TUER_B / 2 + 0.02, 0.06, 0.0))
    T.box("elterntuer_blatt", (TUER_B - 0.04, 0.07, TUER_H - 0.02), T.mat("E_haustuer", "#7a2e2e"),
          loc=(TUER_B / 2 - 0.02, 0, TUER_H / 2), parent=tuer, line=0.008, bevel=0.01)
    for k, z in enumerate((0.55, 1.45)):
        T.box(f"elterntuer_kassette_{k}", (0.7, 0.02, 0.62), T.mat("E_haustuer_k", "#692626"),
              loc=(TUER_B / 2 - 0.02, -0.04, z), parent=tuer, line=0.004)
    T.ellipsoid("elterntuer_knauf", (0.08, 0.06, 0.08), T.mat("S_knauf", "#d9b44a"), loc=(TUER_B - 0.18, -0.07, 1.05),
                parent=tuer, line=0.004)
    P.tuerkranz("elterntuer_kranz", loc=(TUER_B / 2 - 0.02, -0.07, 1.58), s=0.9, parent=tuer)
    out.append(tuer)
    kranz = P.adventskranz("adventskranz", loc=KRANZ, brennend=2)
    out.append(kranz)
    for k in range(2):
        out.append(bpy_obj(f"adventskranz_flamme_{k}"))
    out.append(P.chipstuete("chips", loc=(0.35, 5.92, 0.86), rot=(-20, 0, 90), s=0.9))
    return out


def bpy_obj(name):
    import bpy
    return bpy.data.objects[name]
