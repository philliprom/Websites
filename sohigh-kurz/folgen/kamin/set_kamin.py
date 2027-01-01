"""Bühnenbild „Familie aus den Flammen gerettet“: Wohnzimmer am Kaminabend (Raum und Garten aus „Schneemann“), an der hinteren Wand ein riesiger
Fernseher mit Kaminvideo, davor Papas Sessel. Man sieht das Feuer durch die offene Terrassentür bis in den Garten.

Gartenwand bei y = 0, Zimmer nach +Y, Garten nach −Y. rot 0 = Blick −Y (zum Garten), 180 = Blick +Y (zum Fernseher).
"""
import importlib.util
import math
import os
import random

import bmesh
import bpy

import kulissen as KU
import pfad
import props as P
import toon as T

_s = importlib.util.spec_from_file_location("set_schneemann_alt", os.path.join(pfad.HERE, "folgen", "schneemann", "set_schneemann.py"))
H_ = importlib.util.module_from_spec(_s)
_s.loader.exec_module(H_)

X0, X1, Y1, H, GZ = H_.X0, H_.X1, H_.Y1, H_.H, H_.GZ
TUER, FENSTER = H_.TUER, H_.FENSTER
TV = (-1.0, 4.62, 1.24)                # Mitte der Bildfläche
TV_B, TV_H = 2.10, 1.18
SESSEL = (-1.0, 2.55)                  # Papas Platz, Blick +Y
SOFA = (2.38, 2.75)                    # Oma strickt hier (Blick −X)
N_FLAMMEN, N_SCHERBEN, N_TROPFEN, N_MANN = 15, 18, 26, 12
AUTO = (0.5, -10.6)


def _flamme(name, x, z, b, h, farbe, y, par=None, seed=1):
    """Flammenzunge (Vorderseite −Y), Drehpunkt unten in der Mitte."""
    piv = T.empty(name, (x, y, z), par)
    rnd = random.Random(seed)
    k1, k2 = rnd.uniform(-0.16, 0.16), rnd.uniform(-0.10, 0.10)
    links, rechts = [], []
    n = 12
    for j in range(n + 1):
        u = j / n
        w = 0.5 * b * (math.sin(math.pi * min(1.0, 0.24 + 0.76 * u) ** 0.9) ** 0.85 if u < 1 else 0.0) * (1.0 - 0.35 * u)
        m = b * (k1 * math.sin(3.0 * u) + k2 * math.sin(7 * u))
        links.append((m - w, h * u))
        rechts.append((m + w, h * u))
    pts = links + rechts[::-1][1:]
    P._prisma(f"{name}_f", pts, 0.006, T.mat(f"L_feuer_{farbe}", farbe), piv, line=0)
    return piv


def fernseher():
    """Rahmen, Kaminbild, Titel- und Zeitleiste (fest); Flammen und Ausschaltbild sind beweglich."""
    x, y, z = TV
    T.box("tv_gehaeuse", (TV_B + 0.12, 0.09, TV_H + 0.12), T.mat("TV_schwarz", "#15151a"), loc=(x, y + 0.055, z), line=0.009, bevel=0.015)
    KU.bild("tv_bild", "tv_kamin", (TV_B, TV_H), (x, y, z))
    KU.bild("tv_titel", "tv_titel", (TV_B, TV_B * 150 / 1680), (x, y - 0.045, z + TV_H / 2 - TV_B * 75 / 1680))
    KU.bild("tv_zeit", "tv_zeit", (TV_B, TV_B * 110 / 1680), (x, y - 0.045, z - TV_H / 2 + TV_B * 55 / 1680))
    for k, (dx, dz, l, w) in enumerate(((-0.02, 0.0, 0.92, 4), (-0.16, 0.055, 0.66, -9), (0.20, 0.06, 0.60, 12))):        # Holzscheite
        o = T.cylinder(f"tv_scheit_{k}", 0.05, l, T.mat("Scheit", "#6b3a20"), loc=(x + dx, y - 0.012, z - 0.40 + dz), axis="X", line=0.004, segs=14)
        o.scale = (1, 0.16, 1)
        o.rotation_euler[1] += math.radians(w)
    T.box("tv_moebel", (2.7, 0.42, 0.46), T.mat("W_sideboard", "#fbf6ea"), loc=(x, Y1 - 0.24, 0.23), line=0.008, bevel=0.01)
    for k in range(3):
        T.box(f"tv_klappe_{k}", (0.82, 0.02, 0.34), T.mat("W_sideboard_d", "#e9dfc8"), loc=(x - 0.88 + 0.88 * k, Y1 - 0.455, 0.24), line=0.005)
        T.ellipsoid(f"tv_knauf_{k}", (0.04, 0.03, 0.04), T.mat("W_messing", "#d9a93a"), loc=(x - 0.88 + 0.88 * k, Y1 - 0.475, 0.34), line=0.003)


def _moebel():
    # Sofa an der Ostwand (Blick −X)
    e = T.empty("sofa", (SOFA[0], SOFA[1], 0), rot=(0, 0, -90))
    sm, sd = T.mat("W_sofa", "#d9574a"), T.mat("W_sofa_d", "#b3423a")
    T.box("w_sofa_sitz", (1.7, 0.78, 0.24), sm, loc=(0, 0, 0.33), parent=e, line=0.008, bevel=0.05)
    T.box("w_sofa_sockel", (1.9, 0.82, 0.2), sd, loc=(0, 0, 0.12), parent=e, line=0.008, bevel=0.03)
    T.box("w_sofa_lehne", (1.9, 0.24, 0.6), sm, loc=(0, 0.36, 0.62), parent=e, line=0.008, bevel=0.08)
    for s in (-1, 1):
        T.box(f"w_sofa_arm_{s}", (0.22, 0.82, 0.5), sm, loc=(s * 0.95, 0, 0.42), parent=e, line=0.008, bevel=0.08)
    for k, (x, f) in enumerate(((-0.62, "#f0c64a"), (0.62, "#17868c"))):
        T.ellipsoid(f"w_kissen_{k}", (0.40, 0.18, 0.38), T.mat(f"W_kissen_{f}", f), loc=(x, 0.16, 0.66), parent=e, line=0.006)
    # Regal mit Büchern neben dem Fernseher, Stehlampe, Wandbild, Garderobe
    rx = 1.25
    T.box("w_regal", (1.1, 0.32, 2.0), T.mat("W_regal", "#8f5a34"), loc=(rx, Y1 - 0.17, 1.0), line=0.006)
    farben = ["#c8463e", "#3f7ac8", "#e8c04a", "#4a9a5a", "#8a5ac8", "#e07a3a"]
    for r, z in enumerate((0.28, 0.76, 1.24, 1.72)):
        T.box(f"w_regalfach_{r}", (1.0, 0.03, 0.4), T.mat("W_regal_d", "#6a4024"), loc=(rx, Y1 - 0.34, z + 0.02), line=0)
        for k in range(10):
            f = farben[(r * 2 + k) % 6]
            hb = 0.33 - 0.04 * ((k + r) % 3)
            T.box(f"w_buch_{r}_{k}", (0.075, 0.2, hb), T.mat(f"W_buch_{f}", f), loc=(rx - 0.43 + 0.094 * k, Y1 - 0.42, z - 0.17 + hb / 2), line=0.003)
    T.cylinder("w_lampenfuss", 0.02, 1.55, T.mat("W_messing", "#d9a93a"), loc=(2.35, 4.25, 0.78), line=0.003)
    T.cylinder("w_lampenschirm", 0.26, 0.34, T.mat("L_schirm", "#fff1cc"), loc=(2.35, 4.25, 1.68), line=0.006, r2=0.16)
    T.cylinder("w_lampenteller", 0.18, 0.03, T.mat("W_messing", "#d9a93a"), loc=(2.35, 4.25, 0.015), line=0.003)
    for k, (y, f) in enumerate(((1.1, "#3557b8"), (1.5, "#f0a81c"), (1.9, "#2f8f4e"))):
        T.ellipsoid(f"w_haken_{k}", (0.06, 0.05, 0.05), T.mat("W_messing", "#d9a93a"), loc=(X0 + 0.04, y, 1.75), line=0.003)
        T.box(f"w_jacke_{k}", (0.14, 0.34, 0.8), T.mat(f"W_jacke_{f}", f), loc=(X0 + 0.1, y, 1.32), line=0.006, bevel=0.05)
    # Beistelltisch mit Keksen und Kakao
    bx, by = 0.02, 2.75
    T.cylinder("w_btisch", 0.30, 0.04, T.mat("W_tisch", "#7a4a2c"), loc=(bx, by, 0.50), line=0.006, segs=30)
    T.cylinder("w_btisch_f", 0.03, 0.5, T.mat("W_tisch", "#7a4a2c"), loc=(bx, by, 0.25), line=0.004)
    T.cylinder("w_btisch_t", 0.18, 0.03, T.mat("W_tisch", "#7a4a2c"), loc=(bx, by, 0.02), line=0.004, segs=24)
    P.plaetzchenteller("w_kekse", loc=(bx - 0.06, by, 0.52)).scale = (1.25, 1.25, 1.25)
    P.tasse("w_tasse", loc=(bx + 0.17, by - 0.1, 0.52), s=1.0)
    # Weihnachtsbaum in der Ecke neben dem Fenster
    bx, by = 2.42, 0.72
    P.tanne_klein("w_baum", loc=(bx, by, 0.0), h=1.9, r=0.52)
    T.cylinder("w_baumtopf", 0.15, 0.2, T.mat("W_topf", "#d9663a"), loc=(bx, by, 0.1), line=0.005)
    for k in range(26):
        u = 0.18 + 0.72 * k / 26
        r = 0.52 * (1 - u) * 0.98 + 0.03
        a = k * 2.4
        f = ("#e8483f", "#f0c64a", "#4f9fe0", "#fff3b0", "#fff3b0")[k % 5]
        T.ellipsoid(f"w_kugel_{k}", (0.07, 0.07, 0.07) if k % 5 < 3 else (0.035, 0.035, 0.05), T.mat(f"L_kugel_{f}", f),
                    loc=(bx + r * math.cos(a), by + r * math.sin(a), 0.22 + 1.7 * u), line=0.004, segs=12, rings=8)
    # Socken und Lichterkette über dem Fernseher
    for k in range(5):
        P.socke(f"w_socke_{k}", loc=(TV[0] - 0.84 + 0.42 * k, Y1 - 0.06, 2.24), s=0.9)
    T.cylinder("w_sockenleine", 0.006, 2.2, T.mat("W_leine", "#7a5a3a"), loc=(TV[0], Y1 - 0.05, 2.27), axis="X", line=0)


def _dach():
    """Haus von außen: verschneites Dach mit Schornstein, Eiszapfen, Fensterläden, Wandlampe, Abendhimmel dahinter."""
    schnee = T.mat("G_schnee", "#dfe9fb")
    b = X1 - X0 + 1.5
    o = T.box("g_dach", (b, 3.7, 0.2), schnee, loc=(0.1, 0.86, 3.72), line=0.012, bevel=0.06)
    o.rotation_euler[0] = math.radians(29)
    o = T.box("g_dach_ziegel", (b - 0.06, 3.66, 0.14), T.mat("G_ziegel", "#a8483c"), loc=(0.1, 0.92, 3.58), line=0.008)
    o.rotation_euler[0] = math.radians(29)
    T.box("g_sockel", (X1 - X0 + 0.34, 0.5, 0.5), T.mat("G_sockel", "#8d8478"), loc=((X0 + X1) / 2, 0.16, -0.262), line=0.008)
    T.box("g_schornstein", (0.6, 0.6, 1.5), T.mat("G_backstein", "#b4583f"), loc=(1.7, 1.5, 4.5), line=0.012)
    T.box("g_schornstein_s", (0.7, 0.7, 0.18), schnee, loc=(1.7, 1.5, 5.3), line=0.01, bevel=0.06)
    rnd = random.Random(8)
    for k in range(24):
        l = rnd.uniform(0.10, 0.30)
        T.cylinder(f"g_zapfen_{k}", 0.028, l, T.mat("Eis", "#cfeaff"), loc=(X0 - 0.45 + 0.27 * k, -0.64, H + 0.20 - l / 2), line=0.003, segs=8, r2=0.004)
    for x in (FENSTER[0] - 0.24, FENSTER[1] + 0.24):
        T.box(f"g_laden_{x}", (0.42, 0.05, FENSTER[3] - FENSTER[2] + 0.1), T.mat("G_laden", "#2f7f6a"), loc=(x, -0.19, (FENSTER[2] + FENSTER[3]) / 2), line=0.007, bevel=0.01)
        for j in range(5):
            T.box(f"g_lamelle_{x}_{j}", (0.34, 0.02, 0.05), T.mat("G_laden_d", "#256656"), loc=(x, -0.222, FENSTER[2] + 0.18 + 0.2 * j), line=0.003)
    T.box("g_lampe_h", (0.10, 0.10, 0.06), T.mat("W_tv", "#17171c"), loc=(-2.22, -0.21, 2.02), line=0.004)
    T.ellipsoid("g_lampe_g", (0.16, 0.16, 0.2), T.mat("L_schirm", "#fff1cc"), loc=(-2.22, -0.25, 1.88), line=0.006)
    KU.himmel("himmel_n", "himmel", 1.0, 15, 9, rot=0, b=56, h=31.5)


class Haus:
    OHNE_SCHATTEN = ("w_garten_", "w_wand_", "w_decke", "w_dachschnee", "g_traufe", "g_dachschnee", "g_dach", "g_schornstein", "himmel")

    @staticmethod
    def bauen():
        H_.TEPPICH = (SESSEL[0], SESSEL[1] - 0.05)
        H_._zimmer()
        T.mat("W_decke", (1.38, 1.26, 1.06))                  # Decke bekommt von unten kaum Licht: heller ansetzen
        H_._garten()
        for n in [o.name for o in bpy.data.objects if o.name.startswith(("w_fenster_m", "w_bild_schaf"))]:
            bpy.data.objects.remove(bpy.data.objects[n], do_unlink=True)
        T.box("w_bild_schaf2_r", (0.03, 1.06, 0.83), T.mat("W_bilderrahmen", "#5a3a24"), loc=(X1 - 0.02, SOFA[1], 1.72), line=0.005)
        KU.bild("w_bild_schaf2", "bild_schafe", (1.0, 0.77), (X1 - 0.04, SOFA[1], 1.72), rot=(90, 0, -90))
        fernseher()
        _moebel()
        _dach()
        KU.zacken("fensterrest", "x", -0.06, FENSTER[0] + 0.03, FENSTER[1] - 0.03, FENSTER[2] + 0.03, FENSTER[3] - 0.03, n=14, tief=0.16, seed=5)

    @staticmethod
    def beweglich():
        out = [H_._tuerfluegel("tuer_l", TUER[0], 1), H_._tuerfluegel("tuer_r", TUER[1], -1)]
        out += flammen() + [sessel(), fernbedienung(), P.dackel("dackel"), schneehaufen("haufen_0", 0.62), schneehaufen("haufen_1", 0.42)]
        out += schneehaube("haube_kopf", 0.15) + schneehaube("haube_bauch", 0.24)
        out += KU.scherben(N_SCHERBEN, seed=6) + KU.scherben(16, name="brocken", gross=0.10, seed=12, farbe="#ffffff")
        out += [wasser(), ente(), schwimmkissen(), feuerwehrauto(), scheibe()]
        for k in range(3):
            out += [strahl(f"strahl_{k}"), platsch(f"platsch_{k}"), schlauch(f"schlauch_{k}")]
        for k in range(N_TROPFEN):
            p = T.empty(f"tropfen_{k}")
            T.ellipsoid(f"tropfen_{k}_k", (0.045, 0.045, 0.06), T.mat("Wasser_hell", "#bfe9ff"), parent=p, line=0.003, segs=10, rings=8)
            out.append(p)
        for g in range(2):                     # Schneeflocken draußen (zwei Gruppen)
            p = T.empty(f"flocken_{g}")
            rnd = random.Random(20 + g)
            for k in range(110):
                f = rnd.uniform(0.022, 0.05)
                T.ellipsoid(f"flocke_{g}_{k}", (f, f, f), T.mat("Schneehaube", "#ffffff"), loc=(rnd.uniform(-4.5, 4.5), rnd.uniform(-8.0, -0.75), rnd.uniform(-0.1, 9.0)),
                            parent=p, line=0, segs=6, rings=4)
            out.append(p)
        x, y, z = TV
        a = T.empty("tv_aus", (x, y - 0.055, z))
        KU.bild("tv_aus_b", "tv_aus", (TV_B, TV_H), (0, 0, 0), parent=a)
        l = T.empty("tv_linie", (x, y - 0.06, z))
        T.box("tv_linie_b", (TV_B, 0.004, 0.035), T.mat("L_weiss", "#ffffff"), parent=l, line=0)
        out += [a, l]
        return out

    @staticmethod
    def anziehen(nm, key, R):
        if key.startswith("feuerwehr"):
            helm(nm, R, weiss=key == "feuerwehr_chef")


def flammen():
    """Drei Farbschichten hintereinander: rot, orange, gelb. Namen fl_0 …"""
    x, y, z = TV
    out = []
    u0 = z - 0.43
    plan = ([(dx, 0.34, h, "#ff4a1c", -0.014) for dx, h in ((-0.42, 0.50), (-0.21, 0.68), (0.0, 0.80), (0.21, 0.66), (0.42, 0.48))]
            + [(dx, 0.27, h, "#ff9420", -0.022) for dx, h in ((-0.32, 0.38), (-0.12, 0.55), (0.10, 0.60), (0.31, 0.40))]
            + [(dx, 0.19, h, "#ffdc4a", -0.030) for dx, h in ((-0.36, 0.22), (-0.20, 0.30), (-0.03, 0.40), (0.14, 0.34), (0.28, 0.26), (0.40, 0.18))])
    for k, (dx, b, h, f, dy) in enumerate(plan[:N_FLAMMEN]):
        out.append(_flamme(f"fl_{k}", x + dx, u0, b, h, f, y + dy, seed=k + 3))
    return out


def sessel(name="sessel"):
    """Großer grüner Ohrensessel (Front −Y), Sitzhöhe 0,45."""
    e = T.empty(name)
    m, d = T.mat("Sessel", "#2f8f72"), T.mat("Sessel_d", "#23705a")
    T.box(f"{name}_sockel", (0.92, 0.84, 0.20), d, loc=(0, 0.02, 0.16), parent=e, line=0.008, bevel=0.03)
    T.box(f"{name}_sitz", (0.66, 0.74, 0.20), m, loc=(0, -0.04, 0.34), parent=e, line=0.008, bevel=0.06)
    T.box(f"{name}_lehne", (0.84, 0.22, 0.98), m, loc=(0, 0.36, 0.76), parent=e, line=0.009, bevel=0.09)
    for s in (-1, 1):
        T.box(f"{name}_arm_{s}", (0.17, 0.80, 0.42), m, loc=(s * 0.415, -0.02, 0.44), parent=e, line=0.008, bevel=0.07)
        T.box(f"{name}_ohr_{s}", (0.12, 0.26, 0.46), m, loc=(s * 0.38, 0.20, 1.00), parent=e, line=0.008, bevel=0.05)
        for dy in (-0.32, 0.34):
            T.cylinder(f"{name}_fuss_{s}_{dy}", 0.035, 0.08, T.mat("W_tisch", "#7a4a2c"), loc=(s * 0.36, dy, 0.04), parent=e, line=0.004, segs=12)
    for dx in (-0.18, 0.0, 0.18):
        for dz in (0.72, 0.94):
            T.ellipsoid(f"{name}_knopf_{dx}_{dz}", (0.035, 0.03, 0.035), d, loc=(dx, 0.245, dz), parent=e, line=0.002, segs=10, rings=7)
    return e


def fernbedienung(name="fernbedienung"):
    """Liegt in der Hand, Knöpfe nach oben (+Z), Spitze nach −Y."""
    e = T.empty(name)
    T.box(f"{name}_k", (0.062, 0.21, 0.028), T.mat("FB_schwarz", "#2a2c36"), parent=e, line=0.004, bevel=0.01)
    T.cylinder(f"{name}_an", 0.014, 0.01, T.mat("FB_rot", "#ff3b30"), loc=(0, -0.075, 0.016), parent=e, line=0.002, segs=12)
    for j in range(3):
        for i in range(3):
            T.cylinder(f"{name}_t{i}{j}", 0.0075, 0.008, T.mat("FB_hell", "#e8eaf0"), loc=(-0.018 + 0.018 * i, -0.03 + 0.03 * j, 0.016), parent=e, line=0, segs=8)
    return e


def schneehaufen(name, r):
    e = T.empty(name)
    m = T.mat("G_schnee", "#dfe9fb")
    for j, (dx, dy, f, hh) in enumerate(((0, 0, 1.0, 0.44), (0.55, 0.12, 0.62, 0.30), (-0.52, -0.05, 0.66, 0.34), (0.1, -0.42, 0.6, 0.26))):
        T.ellipsoid(f"{name}_{j}", (2 * r * f, 1.7 * r * f, 2 * r * hh), m, loc=(dx * r, dy * r, 0), parent=e, line=0.007, segs=28, rings=14)
    return e


def schneehaube(name, r):
    e = T.empty(name)
    m = T.mat("Schneehaube", "#ffffff")
    T.ellipsoid(f"{name}_a", (2 * r, 1.9 * r, 0.9 * r), m, parent=e, line=0.006, segs=24, rings=12)
    T.ellipsoid(f"{name}_b", (1.2 * r, 1.2 * r, 0.8 * r), m, loc=(0.1 * r, 0, 0.3 * r), parent=e, line=0.006, segs=20, rings=10)
    return [e]


def wasser(name="wasser"):
    """Wasserspiegel im ganzen Zimmer (Oberkante bei z = 0 des Drehpunkts), mit hellen Wellenbögen."""
    e = T.empty(name)
    T.box(f"{name}_k", (X1 - X0 - 0.02, Y1 - 0.02, 0.6), T.mat("Wasser", "#4fb2ea"), loc=((X0 + X1) / 2, Y1 / 2, -0.3), parent=e, line=0)
    rnd = random.Random(4)
    for k in range(44):
        x, y, l = rnd.uniform(X0 + 0.3, X1 - 0.3), rnd.uniform(0.3, Y1 - 0.4), rnd.uniform(0.14, 0.42)
        o = T.ellipsoid(f"{name}_w{k}", (l, 0.03, 0.012), T.mat("Wasser_hell", "#bfe9ff"), loc=(x, y, 0.004), parent=e, line=0, segs=14, rings=5)
        o.rotation_euler[2] = rnd.uniform(-0.2, 0.2)
    return e


def ente(name="ente"):
    """Gelbe Gummiente (Blick −Y)."""
    e = T.empty(name)
    g, o = T.mat("Ente", "#ffd22e"), T.mat("Ente_s", "#ff8a1f")
    T.ellipsoid(f"{name}_k", (0.20, 0.27, 0.16), g, loc=(0, 0.02, 0.05), parent=e, line=0.006)
    T.ellipsoid(f"{name}_kopf", (0.15, 0.15, 0.15), g, loc=(0, -0.08, 0.17), parent=e, line=0.006)
    T.ellipsoid(f"{name}_schnabel", (0.08, 0.09, 0.03), o, loc=(0, -0.16, 0.16), parent=e, line=0.004)
    T.ellipsoid(f"{name}_schwanz", (0.07, 0.09, 0.08), g, loc=(0, 0.15, 0.11), parent=e, line=0.005)
    for s in (-1, 1):
        T.ellipsoid(f"{name}_auge_{s}", (0.022, 0.014, 0.028), T.mat("Ente_auge", "#1c1a20"), loc=(s * 0.036, -0.142, 0.195), parent=e, line=0)
    return e


def schwimmkissen(name="schwimmkissen"):
    """Sofapolster als Floß."""
    e = T.empty(name)
    T.box(f"{name}_k", (1.35, 0.74, 0.22), T.mat("W_sofa", "#d9574a"), loc=(0, 0, 0.02), parent=e, line=0.008, bevel=0.06)
    return e


def strahl(name):
    """Wasserstrahl der Länge 1 entlang −Y (in Y auf die Entfernung strecken), vorn breiter."""
    e = T.empty(name)
    bm = bmesh.new()
    n, m = 14, 12
    ringe = []
    for j in range(m + 1):
        u = j / m
        r = 0.032 + 0.075 * u + 0.012 * math.sin(9 * u)
        ringe.append([bm.verts.new((r * math.cos(2 * math.pi * i / n), -u, r * math.sin(2 * math.pi * i / n) + 0.10 * math.sin(math.pi * u))) for i in range(n)])
    for a, b in zip(ringe, ringe[1:]):
        for i in range(n):
            bm.faces.new((a[i], a[(i + 1) % n], b[(i + 1) % n], b[i]))
    bm.faces.new(ringe[0][::-1])
    bm.faces.new(ringe[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    T._obj(f"{name}_k", bm, T.mat("Wasser_strahl", "#7fd0f8"), e, True, 0.006)
    for s, (a, b) in enumerate(((0.05, 0.45), (0.35, 0.95))):
        P._stab(f"{name}_h{s}", (0.03 * (1 if s else -1), -a, 0.055 + 0.10 * math.sin(math.pi * a) + 0.02 * s), (0.04 * (1 if s else -1), -b, 0.075 + 0.10 * math.sin(math.pi * b)), 0.013, T.mat("Wasser_weiss", "#f2fbff"), e, 0)
    return e


def platsch(name):
    """Gischt am Ende des Strahls."""
    e = T.empty(name)
    rnd = random.Random(len(name) * 7 + ord(name[-1]))
    for j in range(9):
        a = j * 0.7
        r = rnd.uniform(0.07, 0.15)
        T.ellipsoid(f"{name}_{j}", (r, r * 0.7, r), T.mat("Wasser_weiss", "#f2fbff") if j % 3 else T.mat("Wasser_hell", "#bfe9ff"),
                    loc=(0.15 * math.cos(a) * rnd.uniform(0.4, 1.2), -0.02, 0.15 * math.sin(a) * rnd.uniform(0.4, 1.2)), parent=e, line=0.004, segs=14, rings=9)
    return e


def schlauch(name):
    """Strahlrohr (Spitze −Y) mit Schlauchstück, das nach hinten zum Boden läuft."""
    e = T.empty(name)
    me, sm = T.mat("Messing", "#d9a93a"), T.mat("Schlauch", "#e9e2cf")
    T.cylinder(f"{name}_rohr", 0.030, 0.30, T.mat("Rohr_rot", "#d8232e"), loc=(0, -0.02, 0), parent=e, axis="Y", line=0.004, segs=16)
    T.cylinder(f"{name}_spitze", 0.024, 0.16, me, loc=(0, -0.24, 0), parent=e, axis="Y", line=0.004, segs=16, r2=0.036)
    T.cylinder(f"{name}_kupplung", 0.042, 0.06, me, loc=(0, 0.15, 0), parent=e, axis="Y", line=0.004, segs=16)
    pts = [(0, 0.17, 0), (0, 0.32, -0.03), (0.01, 0.45, -0.15), (0.03, 0.52, -0.36), (0.05, 0.56, -0.62), (0.07, 0.62, -0.85), (0.10, 0.76, -1.01), (0.18, 0.98, -1.06),
           (0.38, 1.18, -1.06), (0.64, 1.20, -1.06), (0.86, 1.05, -1.06), (1.08, 0.98, -1.06), (1.36, 1.10, -1.06)]
    for k, (a, b) in enumerate(zip(pts, pts[1:])):
        P._stab(f"{name}_s{k}", a, b, 0.037, sm, e, 0.004)
        T.ellipsoid(f"{name}_g{k}", (0.076, 0.076, 0.076), sm, loc=b, parent=e, line=0.003, segs=12, rings=9)
    return e


def scheibe(name="scheibe"):
    fx0, fx1, fz0, fz1 = FENSTER
    e = T.empty(name, ((fx0 + fx1) / 2, -0.06, (fz0 + fz1) / 2))
    T.box(f"{name}_m", (0.05, 0.05, fz1 - fz0), T.mat("W_rahmen", "#fdfbf4"), parent=e, line=0.005)
    T.box(f"{name}_q", (fx1 - fx0, 0.05, 0.05), T.mat("W_rahmen", "#fdfbf4"), loc=(0, 0, 0.12), parent=e, line=0.005)
    return e


def feuerwehrauto(name="auto"):
    """Löschfahrzeug (Fahrtrichtung −X, Seite nach +Y): rot, weißer Streifen, Leiter, Blaulicht (beweglich: auto_blau_0/1)."""
    e = T.empty(name)
    r, w, g, s = T.mat("FW_rot", "#d62624"), T.mat("FW_weiss", "#ffffff"), T.mat("FW_glas", "#3d5570"), T.mat("Reifen", "#23252b")
    T.box(f"{name}_aufbau", (4.3, 2.0, 2.0), r, loc=(0.9, 0, 1.55), parent=e, line=0.016, bevel=0.08)
    T.box(f"{name}_kabine", (1.9, 2.0, 1.75), r, loc=(-2.3, 0, 1.42), parent=e, line=0.016, bevel=0.14)
    T.box(f"{name}_streifen", (6.2, 2.04, 0.24), w, loc=(-0.1, 0, 1.0), parent=e, line=0.006)
    T.box(f"{name}_fenster", (1.1, 2.04, 0.72), g, loc=(-2.45, 0, 1.78), parent=e, line=0.01)
    T.box(f"{name}_scheibe", (0.06, 1.7, 0.74), g, loc=(-3.26, 0, 1.78), parent=e, line=0.01)
    KU.bild(f"{name}_schrift", "auto_schrift", (2.9, 0.54), (0.95, 1.012, 1.85), rot=(90, 0, 180), parent=e)
    for k in range(3):
        T.box(f"{name}_klappe_{k}", (1.2, 2.03, 0.55), T.mat("FW_grau", "#c9d0d8"), loc=(-0.5 + 1.35 * k, 0, 0.62 + 0.0), parent=e, line=0.008)
    for x in (-2.2, 0.2, 2.1):
        T.cylinder(f"{name}_rad_{x}", 0.48, 2.1, s, loc=(x, 0, 0.48), parent=e, axis="Y", line=0.014, segs=26)
        T.cylinder(f"{name}_felge_{x}", 0.22, 2.14, T.mat("FW_grau", "#c9d0d8"), loc=(x, 0, 0.48), parent=e, axis="Y", line=0.008, segs=18)
    for dy in (-0.25, 0.25):
        T.box(f"{name}_leiter_{dy}", (4.6, 0.07, 0.09), T.mat("FW_leiter", "#e6e9ee"), loc=(0.6, dy, 2.78), parent=e, line=0.006)
    for k in range(9):
        T.box(f"{name}_sprosse_{k}", (0.06, 0.5, 0.06), T.mat("FW_leiter", "#e6e9ee"), loc=(-1.5 + 0.52 * k, 0, 2.78), parent=e, line=0.004)
    for k, x in enumerate((-2.75, -1.85)):
        b = T.empty(f"{name}_blau_{k}", (x, 0, 2.42), e)
        T.ellipsoid(f"{name}_blau_{k}_k", (0.5, 0.7, 0.42), T.mat("L_blaulicht", "#3d8bff"), parent=b, line=0.01)
        T.ellipsoid(f"{name}_blau_{k}_h", (0.2, 0.3, 0.2), T.mat("L_blaulicht_h", "#cfe6ff"), loc=(0, 0.25, 0.05), parent=b, line=0)
    return e


def helm(nm, R, weiss=False):
    """Feuerwehrhelm (leuchtgelb, Chef weiß) mit Nackenschutz, Reflexstreifen an Jacke, Ärmeln und Hose, Aufschrift auf dem Rücken."""
    kopf, torso = R["kopf"], R["torso"]
    hm = T.mat("Helm_weiss" if weiss else "Helm_gelb", "#fdfdf8" if weiss else "#e3f23c")
    hd = T.mat("Helm_d_w" if weiss else "Helm_d_g", "#d8232e" if weiss else "#b8c820")
    T.ellipsoid(f"{nm}_helm", (0.42, 0.46, 0.40), hm, loc=(0, 0.01, 0.27), parent=kopf, line=0.008, segs=32, rings=18, cut=lambda v: v.z < -0.005)
    T.torus(f"{nm}_helmrand", 0.215, 0.024, hm, loc=(0, 0.0, 0.265), parent=kopf, axis="Z", segs=32, rsegs=8, line=0.006)
    T.box(f"{nm}_helmkamm", (0.035, 0.34, 0.05), hd, loc=(0, 0.02, 0.475), parent=kopf, line=0.005, bevel=0.015)
    o = T.box(f"{nm}_helmschirm", (0.30, 0.13, 0.02), hm, loc=(0, -0.245, 0.272), parent=kopf, line=0.006, bevel=0.01)
    o.rotation_euler[0] = math.radians(-16)
    T.box(f"{nm}_helmschild", (0.10, 0.02, 0.075), hd, loc=(0, -0.215, 0.345), parent=kopf, line=0.004, bevel=0.008)
    T.box(f"{nm}_nacken", (0.30, 0.03, 0.17), T.mat("Nackenleder", "#26324e"), loc=(0, 0.215, 0.18), parent=kopf, line=0.005, bevel=0.01)
    for n in [o.name for o in kopf.children_recursive if o.name.startswith((f"{nm}_pony", f"{nm}_haar"))]:      # Haare stecken sonst durch den Helm
        bpy.data.objects.remove(bpy.data.objects[n], do_unlink=True)
    gelb = T.mat("Reflexgelb", "#f2e94e")
    for k, z in enumerate((0.10, 0.24)):
        T.cylinder(f"{nm}_fwreflex_{k}", 0.252, 0.045, gelb, loc=(0, 0, z), parent=torso, line=0.004, segs=32).scale = (1, 0.66, 1)
    KU.bild(f"{nm}_fwruecken", "feuerwehr", (0.34, 0.072), (0, 0.138, 0.44), rot=(90, 0, 180), parent=torso)
    for s in ("l", "r"):
        T.cylinder(f"{nm}_fwarm_{s}", 0.062, 0.035, gelb, loc=(0, 0, -0.13), parent=R[f"ellbogen_{s}"], line=0.003, segs=20)
        T.cylinder(f"{nm}_fwbein_{s}", 0.082, 0.045, gelb, loc=(0, 0, -0.15), parent=R[f"knie_{s}"], line=0.003, segs=22)
