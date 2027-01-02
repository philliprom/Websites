"""Bühnenbilder „Papa aus dem Fenster geworfen“.

Wohnung: Zimmer x −2,6…2,6, y 0…4,6, Boden z = 0, Fensterwand bei y = 0 (draußen = −Y: Dächer und Himmel).
Strasse: Fassade bei y = 0 (schaut nach −Y), Gehweg y −4,6…0, Fahrbahn y −10…−4,6, gegenüber Häuser bei y = −20.
         Dritter Stock: Boden FZ, das offene Fenster hat dieselben Maße wie in der Wohnung, dahinter steht das Zimmer als Kulisse.
"""
import math
import random

import bpy

import kulissen as KU
import props as P
import toon as T
from set_strasse import laterne, tonne

FX, FU, FO = 0.92, 0.50, 2.34           # Fenster: halbe Breite, Unter- und Oberkante über dem Zimmerboden
FZ = 9.0                                # Boden des dritten Stocks
H = 2.75
HAUFEN = (0.15, -2.75)                  # Mitte des Baumstapels auf dem Gehweg
N_NADEL, N_STAUB, N_SCHNEE = 44, 9, 22
GRUEN_ALT = ("#5f7a3e", "#6f8a48")      # der eigene Baum: schon ganz schön trocken
GRUENE = (("#2f6b43", "#3a7d50"), ("#3f7440", "#4c874d"), ("#2c5f4a", "#37735a"), ("#557a3c", "#648c48"))


def _stern(name, parent, ra, ri, dicke, loc=(0, 0, 0), n=5, farbe="#f7c93e"):
    pts = []
    for k in range(2 * n):
        r, a = (ra if k % 2 == 0 else ri), math.radians(90 + 180 * k / n)
        pts.append((r * math.cos(a), r * math.sin(a)))
    return P._prisma(name, pts, dicke, T.mat(f"Stern_{farbe}", farbe), parent, loc, 0.006)


def tannenbaum(name, h=1.9, r=0.50, farben=GRUEN_ALT, n=5, deko=True, parent=None, loc=(0, 0, 0), rot=(0, 0, 0), line=0.008, segs=18, spitze=True):
    """Baum entlang +Z (Ursprung = Stammfuß). deko: ein paar vergessene Kugeln, Lametta und der Stern."""
    e = T.empty(name, loc, parent, rot=rot)
    T.cylinder(f"{name}_stamm", 0.055, 0.5, T.mat("Stamm_b", "#7a5236"), loc=(0, 0, 0.25), parent=e, line=line * 0.6, segs=10)
    T.cylinder(f"{name}_schnitt", 0.048, 0.01, T.mat("Schnitt_b", "#e6c79c"), loc=(0, 0, -0.002), parent=e, line=0, segs=10)
    z0, l = 0.34, h - 0.34
    hk = l / n * 1.85
    for k in range(n):
        f = k / n
        rk, zb = r * (1 - f * 0.84), z0 + (l - hk * 0.60) * f
        T.cylinder(f"{name}_e{k}", rk, hk, T.mat(f"Tanne_{farben[k % 2]}", farben[k % 2]), loc=(0, 0, zb + hk / 2), parent=e, line=line, segs=segs, r2=rk * 0.12)
    if deko:
        for k, (u, a, f) in enumerate(((0.12, 20, "#e23b4a"), (0.30, 150, "#3f8fe0"), (0.44, 265, "#f7c93e"), (0.62, 60, "#e23b4a"), (0.20, 300, "#f2f2f2"))):
            rr = r * (1 - u * 0.84) * 0.90
            T.ellipsoid(f"{name}_k{k}", (0.11, 0.11, 0.11), T.mat(f"Kugel_{f}", f), loc=(rr * math.cos(math.radians(a)), rr * math.sin(math.radians(a)), z0 + l * u + 0.02), parent=e, line=0.004, segs=14, rings=10)
    if spitze:
        _stern(f"{name}_st", e, 0.15, 0.065, 0.04, (0, 0, h + 0.09))
    return e


def stapel_baeume(name, parent, orte, seed=3, klein=1.0):
    """Liegende Bäume: orte = ((x, y, z, Richtung, Neigung), …); Richtung 0 = Spitze nach −Y."""
    rnd = random.Random(seed)
    for k, (x, y, z, a, nk) in enumerate(orte):
        f = GRUENE[k % 4]
        h, r = klein * rnd.uniform(1.55, 1.95), klein * rnd.uniform(0.36, 0.46)
        d = T.empty(f"{name}_d{k}", (x, y, z), parent, rot=(0, 0, a))
        tannenbaum(f"{name}_b{k}", h, r, f, 4, deko=(k % 7 == 3), parent=d, loc=(0, h * 0.45, 0), rot=(90 - nk, 0, 0), line=0.009, segs=14, spitze=False)


def stapel(name="stapel"):
    """Zwanzig Bäume kreuz und quer, oben eine weiche Mulde."""
    e = T.empty(name)
    rnd = random.Random(11)
    orte = []
    for k in range(9):
        a = 40 * k
        orte.append((0.78 * math.sin(math.radians(a)), -0.62 * math.cos(math.radians(a)), 0.34, a + rnd.uniform(-22, 22), rnd.uniform(-4, 6)))
    for k in range(7):
        a = 51 * k + 20
        orte.append((0.52 * math.sin(math.radians(a)), -0.44 * math.cos(math.radians(a)), 0.78, a + rnd.uniform(-30, 30), rnd.uniform(-6, 8)))
    for k in range(4):
        a = 90 * k + 38
        orte.append((0.34 * math.sin(math.radians(a)), -0.30 * math.cos(math.radians(a)), 1.14, a + rnd.uniform(-20, 20), rnd.uniform(-10, 4)))
    stapel_baeume(name, e, orte, 3)
    return e


def muellwagen(name="wagen"):
    """Pritschenwagen der Müllabfuhr (Fahrtrichtung −X, offene Ladefläche, keine Presse). Ursprung Mitte Ladefläche am Boden."""
    e = T.empty(name)
    o, w, g, s, gr = T.mat("MW_orange", "#ff7a1a"), T.mat("MW_weiss", "#fbfaf5"), T.mat("MW_glas", "#3d5570"), T.mat("Reifen", "#23252b"), T.mat("MW_grau", "#8f98a3")
    T.box(f"{name}_rahmen", (5.9, 1.3, 0.20), T.mat("MW_dunkel", "#3a3f4b"), loc=(-0.55, 0, 0.72), parent=e, line=0.010)
    T.box(f"{name}_boden", (3.9, 2.1, 0.12), gr, loc=(0.35, 0, 0.90), parent=e, line=0.010)
    for s_ in (-1, 1):                                       # Bordwände
        T.box(f"{name}_bord{s_}", (3.9, 0.07, 0.62), o, loc=(0.35, s_ * 1.05, 1.24), parent=e, line=0.010, bevel=0.01)
        T.box(f"{name}_str{s_}", (3.9, 0.08, 0.07), w, loc=(0.35, s_ * 1.055, 0.99), parent=e, line=0.004)
        KU.bild(f"{name}_t{s_}", "muellabfuhr", (2.45, 0.42), (0.35, s_ * 1.098, 1.28), rot=(90, 0, 180 if s_ > 0 else 0), parent=e)
    for x in (-1.58, 2.28):
        T.box(f"{name}_stirn{x}", (0.07, 2.17, 0.62 if x > 0 else 1.10), o, loc=(x, 0, 1.24 if x > 0 else 1.48), parent=e, line=0.010, bevel=0.01)
    T.box(f"{name}_kabine", (1.55, 2.05, 1.62), o, loc=(-2.50, 0, 1.58), parent=e, line=0.014, bevel=0.14)
    T.box(f"{name}_kab_s", (0.95, 2.09, 0.66), g, loc=(-2.58, 0, 1.86), parent=e, line=0.008)
    T.box(f"{name}_scheibe", (0.06, 1.74, 0.72), g, loc=(-3.27, 0, 1.84), parent=e, line=0.008)
    T.box(f"{name}_streifen", (1.57, 2.08, 0.14), w, loc=(-2.50, 0, 1.22), parent=e, line=0.004)
    T.box(f"{name}_stoss", (0.16, 2.1, 0.24), T.mat("MW_dunkel", "#3a3f4b"), loc=(-3.28, 0, 0.72), parent=e, line=0.008, bevel=0.02)
    for s_ in (-1, 1):
        T.ellipsoid(f"{name}_licht{s_}", (0.10, 0.34, 0.26), T.mat("L_scheinwerfer", "#fff2b8"), loc=(-3.29, s_ * 0.72, 1.06), parent=e, line=0.006)
        T.box(f"{name}_spiegel{s_}", (0.06, 0.16, 0.30), T.mat("MW_dunkel", "#3a3f4b"), loc=(-3.12, s_ * 1.20, 1.90), parent=e, line=0.006)
        for x in (-2.35, 1.35):
            T.cylinder(f"{name}_rad{x}{s_}", 0.46, 0.34, s, loc=(x, s_ * 0.88, 0.46), parent=e, axis="Y", line=0.012, segs=26)
            T.cylinder(f"{name}_felge{x}{s_}", 0.20, 0.37, gr, loc=(x, s_ * 0.88, 0.46), parent=e, axis="Y", line=0.006, segs=16)
    for k, y in enumerate((-0.62, 0.62)):                    # Rundumleuchten
        b = T.empty(f"{name}_l{k}", (-2.45, y, 2.46), e)
        T.cylinder(f"{name}_l{k}_s", 0.13, 0.08, T.mat("MW_dunkel", "#3a3f4b"), loc=(0, 0, -0.03), parent=b, line=0.005, segs=16)
        T.ellipsoid(f"{name}_l{k}_k", (0.26, 0.26, 0.34), T.mat("L_gelblicht", "#ffb52e"), loc=(0, 0, 0.07), parent=b, line=0.006, segs=16, rings=10)
    return e


def ladung(name="ladung"):
    """Die Bäume auf der Ladefläche (gleicher Ursprung wie der Wagen)."""
    e = T.empty(name)
    rnd = random.Random(21)
    orte = []
    for k in range(6):
        orte.append((-0.95 + 0.52 * k, rnd.uniform(-0.2, 0.2), 1.28, (k % 2) * 180 + rnd.uniform(-24, 24), rnd.uniform(-3, 5)))
    for k in range(5):
        orte.append((-0.75 + 0.55 * k, rnd.uniform(-0.15, 0.15), 1.66, 90 + (k % 2) * 180 + rnd.uniform(-38, 38), rnd.uniform(-4, 6)))
    for k in range(3):
        orte.append((-0.35 + 0.72 * k, 0.05, 1.98, (k % 2) * 180 + 40 + rnd.uniform(-20, 20), rnd.uniform(-4, 10)))
    stapel_baeume(name, e, orte, 8, 0.94)
    return e


def _teile(out, teppich=False):
    """Kleinteile für beide Bühnen: Nadeln, Staub, Kugeln."""
    rnd = random.Random(5)
    for k in range(N_NADEL):
        e = T.empty(f"nadel_{k}")
        f = ("#6f8a48", "#8a8a3e", "#5f7a3e")[k % 3]
        T.box(f"nadel_{k}_b", (0.012, 0.012, rnd.uniform(0.07, 0.12)), T.mat(f"Nadel_{f}", f), parent=e, line=0.0025)
        out.append(e)
    for k in range(3):
        e = T.empty(f"kugel_{k}")
        f = ("#e23b4a", "#3f8fe0", "#f7c93e")[k]
        T.ellipsoid(f"kugel_{k}_b", (0.11, 0.11, 0.11), T.mat(f"Kugel_{f}", f), parent=e, line=0.004, segs=14, rings=10)
        T.cylinder(f"kugel_{k}_o", 0.018, 0.03, T.mat("Kugelkappe", "#d9dde3"), loc=(0, 0, 0.062), parent=e, line=0.002, segs=8)
        out.append(e)


def _schmuck():
    """Stern für Papas Kopf, Aufkleber, Klemmbrett."""
    st = T.empty("stern")
    _stern("stern_s", st, 0.17, 0.075, 0.045, (0, 0, 0.15))
    T.cylinder("stern_h", 0.035, 0.10, T.mat("Stern_#f7c93e", "#f7c93e"), loc=(0, 0, 0.03), parent=st, line=0.004, segs=12, r2=0.02)
    ak = T.empty("aufkleber")
    KU.bild("aufkleber_b", "aufkleber", (0.27, 0.193), (0, 0, 0), parent=ak)
    kb = T.empty("klemmbrett")
    T.box("klemmbrett_r", (0.34, 0.014, 0.46), T.mat("Klemm", "#7a4a2c"), loc=(0, 0.014, 0), parent=kb, line=0.005, bevel=0.01)
    KU.bild("klemmbrett_b", "klemmbrett", (0.305, 0.41), (0, 0.001, -0.012), parent=kb)
    T.box("klemmbrett_k", (0.12, 0.03, 0.05), T.mat("Kugelkappe", "#d9dde3"), loc=(0, 0.0, 0.215), parent=kb, line=0.004)
    return [st, ak, kb]


def _zimmer(z, tiefe, voll):
    """Wände, Boden und Möbel des Wohnzimmers über dem Boden z; voll=False: nur, was man von draußen durchs Fenster sieht."""
    wand, leiste, holz = T.mat("Wo_wand", "#f4c98a"), T.mat("Wo_leiste", "#fbf6ea"), T.mat("Wo_holz", "#9a6238")
    KU.wand("wand_w", "y", -2.6, 0.0, tiefe, H, mat=wand, z0=z)
    KU.wand("wand_o", "y", 2.6, 0.0, tiefe, H, mat=wand, z0=z)
    KU.wand("wand_n", "x", tiefe, -2.6, 2.6, H, mat=T.mat("Wo_wand_n", "#eebd7a"), z0=z)
    T.box("decke", (5.2, tiefe + 0.1, 0.10), T.mat("Decke", (1.42, 1.34, 1.18)), loc=(0, tiefe / 2, z + H + 0.05), line=0)
    T.box("boden", (5.2, tiefe, 0.05), T.mat("Wo_boden", "#b9773f"), loc=(0, tiefe / 2, z - 0.026), line=0)
    for k in range(int(tiefe / 0.36)):
        T.box(f"diele_{k}", (5.2, 0.014, 0.006), T.mat("Wo_fuge", "#96592b"), loc=(0, 0.36 * k + 0.18, z + 0.001), line=0)
    for nm, sz, lc in (("n", (5.1, 0.03, 0.10), (0, tiefe - 0.07, z + 0.05)), ("w", (0.03, tiefe, 0.10), (-2.53, tiefe / 2, z + 0.05)), ("o", (0.03, tiefe, 0.10), (2.53, tiefe / 2, z + 0.05))):
        T.box(f"leiste_{nm}", sz, leiste, loc=lc, line=0.003)
    KU.deckenlampe("lampe", 0.1, tiefe * 0.62, z + H, b=0.5, t=0.5)
    # Regal mit Büchern an der Rückwand, Familienfoto
    yr = tiefe - 0.22
    T.box("regal", (1.30, 0.34, 1.9), holz, loc=(-1.55, yr, z + 0.95), line=0.008)
    farben = ("#c8463e", "#3f7ac8", "#e8c04a", "#4a9a5a", "#8a5ac8", "#e07a3a")
    for r in range(4):
        T.box(f"fach_{r}", (1.18, 0.03, 0.38), T.mat("Wo_fach", "#6a4024"), loc=(-1.55, yr - 0.18, z + 0.30 + 0.46 * r), line=0)
        for k in range(9):
            f = farben[(2 * r + k) % 6]
            hb = 0.33 - 0.045 * ((k + r) % 3)
            T.box(f"buch_{r}_{k}", (0.10, 0.16, hb), T.mat(f"Buch_{f}", f), loc=(-2.05 + 0.123 * k, yr - 0.24, z + 0.12 + 0.46 * r + hb / 2), line=0.003)
    KU.bild("foto", "foto", (0.72, 0.57), (0.35, tiefe - 0.075, z + 1.62))
    for k in range(5):                                       # Weihnachtskarten an der Leine
        f = ("#e23b4a", "#2f8a58", "#f2e6c8", "#3f8fe0", "#f7c93e")[k]
        T.box(f"karte_{k}", (0.17, 0.012, 0.22), T.mat(f"Karte_{f}", f), loc=(1.12 + 0.27 * k, tiefe - 0.085, z + 1.92 - 0.05 * math.sin(math.pi * (k + 0.5) / 5)), line=0.004).rotation_euler[1] = math.radians(6 * (-1) ** k)
    P._stab("leine", (0.95, tiefe - 0.08, z + 2.06), (2.45, tiefe - 0.08, z + 2.06), 0.006, T.mat("Schnur", "#8a5a34"), None, 0)
    if not voll:
        return
    # Sofa an der Ostwand, Teppich, Kiste, Zimmerpflanze
    e = T.empty("sofa", (2.05, 2.75, z), rot=(0, 0, -90))
    sm, sd = T.mat("Wo_sofa", "#2f8f8a"), T.mat("Wo_sofa_d", "#247370")
    T.box("sofa_s", (1.9, 0.80, 0.26), sm, loc=(0, 0, 0.34), parent=e, line=0.008, bevel=0.05)
    T.box("sofa_b", (2.0, 0.82, 0.2), sd, loc=(0, 0, 0.13), parent=e, line=0.008, bevel=0.03)
    T.box("sofa_l", (2.0, 0.24, 0.62), sm, loc=(0, 0.38, 0.62), parent=e, line=0.008, bevel=0.08)
    for s in (-1, 1):
        T.box(f"sofa_a{s}", (0.22, 0.84, 0.5), sm, loc=(s * 1.02, 0, 0.42), parent=e, line=0.008, bevel=0.08)
        T.ellipsoid(f"sofa_k{s}", (0.42, 0.18, 0.40), T.mat(f"Kissen_{s}", ("#f0c64a", "#e2604a")[s > 0]), loc=(s * 0.62, 0.16, 0.66), parent=e, line=0.006)
    T.box("teppich", (2.5, 1.9, 0.012), T.mat("Teppich", "#c8574a"), loc=(-0.1, 2.35, z + 0.006), line=0.004)
    T.box("teppich_i", (2.2, 1.6, 0.012), T.mat("Teppich_i", "#e9a24a"), loc=(-0.1, 2.35, z + 0.011), line=0)
    T.box("teppich_m", (1.9, 1.3, 0.012), T.mat("Teppich", "#c8574a"), loc=(-0.1, 2.35, z + 0.016), line=0)


def _fensterrahmen(y, z):
    """Zarge, Bank und Gardinen (Zimmerseite)."""
    we = T.mat("Fe_weiss", "#fbf8f0")
    KU.rahmen("fe", "x", y, -FX, FX, z + FU, z + FO, we, tiefe=0.30, br=0.09)
    T.box("fe_bank_i", (2 * FX + 0.30, 0.26, 0.05), we, loc=(0, y + 0.24, z + FU - 0.065), line=0.006)
    st = T.mat("Vorhang", "#d9574a")
    P._stab("stange", (-1.62, y + 0.24, z + FO + 0.14), (1.62, y + 0.24, z + FO + 0.14), 0.022, T.mat("Messing", "#d9a93a"), None, 0.004)
    for s in (-1, 1):
        T.ellipsoid(f"stange_{s}", (0.09, 0.09, 0.09), T.mat("Messing", "#d9a93a"), loc=(s * 1.64, y + 0.24, z + FO + 0.14), line=0.004)
        for k in range(4):
            T.capsule(f"vorh_{s}_{k}", 0.062, FO - 0.22, st, loc=(s * (1.13 + 0.11 * k), y + 0.24, z + 0.16 + (FO - 0.22) / 2), line=0.006)


def _fassade_fenster(z, name="wand_fo", fluegel=True):
    """Außenseite des Fensters im dritten Stock: Bank mit Schnee, Läden; fluegel: die offenen Flügel gleich mit."""
    we, sn = T.mat("Fe_weiss", "#fbf8f0"), T.mat("Schneeboden", "#eaf1fb")
    KU.rahmen(f"{name}", "x", -0.14, -FX, FX, z + FU, z + FO, we, tiefe=0.24, br=0.10)
    T.box(f"{name}_b", (2 * FX + 0.34, 0.26, 0.06), we, loc=(0, -0.32, z + FU - 0.07), line=0.005)
    T.box(f"{name}_s", (2 * FX + 0.24, 0.20, 0.06), sn, loc=(0, -0.33, z + FU - 0.015), line=0.004, bevel=0.02)
    for s in (-1, 1):
        T.box(f"{name}_l{s}", (0.52, 0.05, FO - FU + 0.10), T.mat("Laden", "#2f7f6a"), loc=(s * (FX + 0.36), -0.235, z + (FU + FO) / 2), line=0.006, bevel=0.01)
        for k in range(7):
            T.box(f"{name}_la{s}{k}", (0.42, 0.02, 0.05), T.mat("Laden_d", "#256656"), loc=(s * (FX + 0.36), -0.266, z + FU + 0.16 + 0.25 * k), line=0.003)
        if not fluegel:
            continue
        e = T.empty(f"{name}_f{s}", (s * (FX - 0.06), 0.06, z + FU + 0.05), rot=(0, 0, s * -96))      # offene Flügel, nach innen geklappt
        for nm, sz, lc in (("u", (0.82, 0.05, 0.08), (0.41, 0, 0.04)), ("o", (0.82, 0.05, 0.08), (0.41, 0, 1.70)), ("a", (0.08, 0.05, 1.74), (0.04, 0, 0.87)), ("i", (0.08, 0.05, 1.74), (0.78, 0, 0.87))):
            T.box(f"{name}_f{s}_{nm}", sz, we, loc=(-s * lc[0], lc[1], lc[2]), parent=e, line=0.004)


class Wohnung:
    OHNE_SCHATTEN = ("wand_", "decke", "lampe", "himmel", "fern_")

    @staticmethod
    def bauen():
        wand = T.mat("Wo_wand", "#f4c98a")
        KU.wand("wand_s", "x", -0.10, -2.6, 2.6, H, loecher=((-FX, FX, FU, FO),), mat=wand)
        T.box("leiste_s", (5.1, 0.03, 0.10), T.mat("Wo_leiste", "#fbf6ea"), loc=(0, 0.07, 0.05), line=0.003)
        _zimmer(0.0, 4.6, True)
        _fensterrahmen(-0.08, 0.0)
        KU.wand("wand_fas", "x", -0.20, -3.4, 3.4, 4.6, loecher=((-FX, FX, FU, FO),), mat=T.mat("Fa_wand", "#e8846a"), dicke=0.07, z0=-0.9)      # von draußen gesehen
        _fassade_fenster(0.0, fluegel=False)
        for k in range(9):                                   # Heizkörper unter dem Fenster
            T.capsule(f"heiz_{k}", 0.045, 0.30, T.mat("Heizung", "#f4f2ea"), loc=(-0.64 + 0.16 * k, 0.13, 0.22), line=0.005)
        # Baumecke: Ständer, Nadelkreis, Kiste mit Weihnachtskram
        T.cylinder("staender", 0.24, 0.13, T.mat("Staender", "#2f8a58"), loc=(-1.72, 1.15, 0.065), line=0.006, segs=20, r2=0.19)
        rnd = random.Random(2)
        for k in range(150):
            a, r = rnd.uniform(0, 6.283), 0.95 * math.sqrt(rnd.random())
            f = ("#6f8a48", "#8a8a3e", "#5f7a3e")[k % 3]
            o = T.box(f"bodennadel_{k}", (0.012, 0.10, 0.010), T.mat(f"Nadel_{f}", f), loc=(-1.50 + r * math.cos(a), 1.25 + 0.8 * r * math.sin(a), 0.012), line=0)
            o.rotation_euler[2] = rnd.uniform(0, 3.14)
        e = T.empty("kiste", (-2.12, 2.35, 0), rot=(0, 0, 78))
        T.box("kiste_b", (0.66, 0.46, 0.36), T.mat("Karton", "#ce965c"), loc=(0, 0, 0.18), parent=e, line=0.007)
        KU.bild("kiste_t", "kiste", (0.58, 0.277), (0, -0.236, 0.18), parent=e)
        for k, f in enumerate(("#e23b4a", "#f7c93e", "#3f8fe0", "#2f8a58", "#e23b4a")):
            T.ellipsoid(f"kiste_k{k}", (0.15, 0.15, 0.15), T.mat(f"Kugel_{f}", f), loc=(-0.22 + 0.11 * k, 0.04 * (-1) ** k, 0.38), parent=e, line=0.005, segs=14, rings=10)
        # Blick nach draußen: Dächer auf Augenhöhe, Himmel
        for k, (x, f, b, h) in enumerate(((-11.5, "#9fbfd9", 6.4, 7.2), (-4.2, "#e9a24a", 6.0, 8.4), (2.9, "#d98aa8", 6.2, 7.6), (10.4, "#8fc2a0", 6.6, 8.6))):
            KU.haus(f"fern_{k}", x, -17.5, b, h, f, schnee=True, licht=0.25, seed=4 + k, front=1, z=-8.2)
        KU.himmel("himmel", "himmel_tag", 0, -46, 6, b=120, h=67, rot=180)

    @staticmethod
    def beweglich():
        out = [tannenbaum("baum")]
        we = T.mat("Fe_weiss", "#fbf8f0")
        hb, b = FO - FU - 0.10, FX - 0.05
        for s in (-1, 1):                                    # Fensterflügel, gehen nach innen auf
            e = T.empty("fluegel_l" if s < 0 else "fluegel_r", (s * (FX - 0.045), 0.0, FU + 0.05))
            for nm, sz, lc in (("u", (b, 0.05, 0.08), (b / 2, 0, 0.04)), ("o", (b, 0.05, 0.08), (b / 2, 0, hb - 0.04)), ("a", (0.08, 0.05, hb), (0.04, 0, hb / 2)), ("i", (0.08, 0.05, hb), (b - 0.04, 0, hb / 2)), ("m", (b, 0.04, 0.05), (b / 2, 0, hb * 0.62))):
                T.box(f"{e.name}_{nm}", sz, we, loc=(-s * lc[0], lc[1], lc[2]), parent=e, line=0.005)
            for j in range(2):                               # Glanzstreifen statt Scheibe
                o = T.box(f"{e.name}_g{j}", (0.022 + 0.018 * j, 0.006, 0.34), T.mat("L_glanz", "#d6e9f8"), loc=(-s * (b * (0.40 + 0.20 * j)), 0, hb * 0.34), parent=e, line=0)
                o.rotation_euler[1] = math.radians(28)
            T.cylinder(f"{e.name}_gr", 0.016, 0.13, T.mat("Messing", "#d9a93a"), loc=(-s * (b - 0.04), 0.05, hb * 0.46), parent=e, line=0.003)
            out.append(e)
        _teile(out)
        out += _schmuck()
        return out


class Strasse:
    OHNE_SCHATTEN = ("himmel", "fern_", "decke")

    @staticmethod
    def bauen():
        fa, we, sn = T.mat("Fa_wand", "#e8846a"), T.mat("Fe_weiss", "#fbf8f0"), T.mat("Schneeboden", "#eaf1fb")
        KU.wand("fassade", "x", -0.10, -6.4, 6.4, 12.3, loecher=((-FX, FX, FZ + FU, FZ + FO),), mat=fa, dicke=0.20, line=0.02)
        for s in (-1, 1):
            T.box(f"seite_{s}", (0.2, 8.0, 12.3), T.mat("Fa_seite", "#c96a54"), loc=(s * 6.35, 4.0, 6.15), line=0.02)
        for k, z in enumerate((3.25, 6.15, 9.0 - 0.06)):     # Gesimse zwischen den Stockwerken
            T.box(f"gesims_{k}", (12.9, 0.12, 0.16), we, loc=(0, -0.25, z), line=0.008)
            T.box(f"gesims_s{k}", (12.9, 0.15, 0.05), sn, loc=(0, -0.26, z + 0.10), line=0.004, bevel=0.015)
        rnd = random.Random(4)
        for j in range(4):                                   # Fenster aller Stockwerke (außer dem offenen)
            for x in (-4.9, -2.55, 0.0, 2.55, 4.9):
                zf = (0.0, 3.25, 6.15, 9.0)[j]
                if x == 0.0 and j in (0, 3):
                    continue
                an = rnd.random() < 0.4
                nm = f"fn_{j}_{x}"
                T.box(f"{nm}_r", (1.42, 0.10, 1.66), we, loc=(x, -0.23, zf + 1.45), line=0.008)
                T.box(f"{nm}_g", (1.20, 0.12, 1.44), T.mat("L_fenster_an" if an else "Fe_dunkel", "#ffd98a" if an else "#5b7ba0"), loc=(x, -0.235, zf + 1.45), line=0.004)
                T.box(f"{nm}_m", (0.07, 0.14, 1.44), we, loc=(x, -0.235, zf + 1.45), line=0.003)
                T.box(f"{nm}_q", (1.20, 0.14, 0.06), we, loc=(x, -0.235, zf + 1.78), line=0.003)
                T.box(f"{nm}_b", (1.60, 0.24, 0.06), we, loc=(x, -0.30, zf + 0.60), line=0.005)
                T.box(f"{nm}_s", (1.52, 0.22, 0.07), sn, loc=(x, -0.30, zf + 0.66), line=0.004, bevel=0.02)
                for s in (-1, 1):
                    T.box(f"{nm}_l{s}", (0.40, 0.05, 1.62), T.mat("Laden", "#2f7f6a"), loc=(x + s * 0.94, -0.225, zf + 1.45), line=0.006, bevel=0.01)
        _fassade_fenster(FZ)                                 # das offene Fenster, dahinter das Zimmer
        _zimmer(FZ, 3.4, False)
        # Dach mit Schnee und Eiszapfen
        T.box("traufe", (13.4, 1.0, 0.18), we, loc=(0, 0.20, 12.38), line=0.012)
        T.box("dach", (13.4, 5.4, 0.24), sn, loc=(0, 2.35, 13.62), line=0.016, bevel=0.06).rotation_euler[0] = math.radians(28)
        for k in range(30):
            l = rnd.uniform(0.14, 0.42)
            T.cylinder(f"zapfen_{k}", 0.035, l, T.mat("Eis", "#cfeaff"), loc=(-6.3 + 0.43 * k, -0.26, 12.28 - l / 2), line=0.003, segs=8, r2=0.004)
        # Haustür mit Vordach
        T.box("tuer_r", (1.36, 0.12, 2.42), we, loc=(0, -0.22, 1.21), line=0.008)
        T.box("tuer", (1.10, 0.14, 2.20), T.mat("Haustuer", "#2b5f8a"), loc=(0, -0.235, 1.12), line=0.008)
        T.box("tuer_g", (0.66, 0.15, 0.72), T.mat("L_fenster_an", "#ffd98a"), loc=(0, -0.24, 1.62), line=0.005)
        T.ellipsoid("tuer_k", (0.09, 0.09, 0.09), T.mat("Messing", "#d9a93a"), loc=(0.42, -0.34, 1.05), line=0.004)
        T.box("vordach", (2.0, 0.80, 0.10), we, loc=(0, -0.60, 2.66), line=0.008)
        T.box("vordach_s", (1.94, 0.76, 0.10), sn, loc=(0, -0.60, 2.75), line=0.005, bevel=0.03)
        # Gehweg, Bordstein, Fahrbahn
        T.box("gehweg", (60, 4.6, 0.10), T.mat("Gehweg", "#c3ccda"), loc=(0, -2.30, -0.05), line=0)
        for k in range(38):
            T.box(f"fuge_{k}", (0.03, 4.6, 0.004), T.mat("Fuge", "#a9b4c6"), loc=(-27.0 + 1.45 * k, -2.30, 0.002), line=0)
        T.box("bordstein", (60, 0.22, 0.16), T.mat("Bordstein", "#eef1f5"), loc=(0, -4.62, -0.02), line=0.006)
        T.box("fahrbahn", (60, 5.4, 0.06), T.mat("Fahrbahn", "#79849a"), loc=(0, -7.40, -0.12), line=0)
        for k, y in enumerate((-5.6, -7.0, -7.9, -9.3)):
            T.box(f"spur_{k}", (60, 0.34, 0.012), T.mat("Spur", "#667188"), loc=(0, y, -0.088), line=0)
        T.box("gehweg_g", (60, 8.0, 0.10), sn, loc=(0, -14.1, -0.05), line=0)
        for k in range(26):                                  # Schneewälle
            x = -26 + 2.1 * k + rnd.uniform(-0.4, 0.4)
            T.ellipsoid(f"wall_{k}", (rnd.uniform(1.6, 2.6), rnd.uniform(0.7, 1.0), rnd.uniform(0.35, 0.6)), sn, loc=(x, -10.5 + rnd.uniform(-0.2, 0.2), 0.0), line=0.008)
            if abs(x - HAUFEN[0]) > 3.4:
                T.ellipsoid(f"wall2_{k}", (rnd.uniform(1.2, 2.0), rnd.uniform(0.5, 0.7), rnd.uniform(0.25, 0.45)), sn, loc=(x, -4.25, 0.0), line=0.008)
        # Abholschild, Laterne, Tonnen, Fahrrad-Ersatz: verschneites Auto
        sx, sy = -2.35, -2.35
        T.cylinder("schild_m", 0.035, 2.0, T.mat("Mast", "#6d7682"), loc=(sx, sy + 0.04, 1.0), line=0.005)
        T.box("schild_r", (0.90, 0.04, 1.02), T.mat("Mast_h", "#9aa4b0"), loc=(sx, sy + 0.012, 1.95), line=0.008)
        KU.bild("schild_b", "abholung", (0.84, 0.96), (sx, sy - 0.022, 1.95))
        laterne("laterne", 5.4, -3.9, -1)
        for k, (x, f) in enumerate(((3.35, "#3f7a4a"), (4.10, "#3c5f9a"))):
            tonne(f"tonne_{k}", x, -0.85, f)
        a = T.empty("auto", (-7.0, -5.6, -0.08))
        T.box("auto_k", (3.9, 1.65, 0.72), T.mat("Auto", "#4f8fc8"), loc=(0, 0, 0.68), parent=a, line=0.012, bevel=0.16)
        T.box("auto_d", (2.1, 1.45, 0.62), T.mat("Fe_dunkel", "#5b7ba0"), loc=(0.15, 0, 1.28), parent=a, line=0.010, bevel=0.20)
        T.box("auto_s", (2.0, 1.42, 0.20), sn, loc=(0.15, 0, 1.66), parent=a, line=0.008, bevel=0.08)
        T.box("auto_h", (1.0, 1.5, 0.12), sn, loc=(-1.42, 0, 1.08), parent=a, line=0.006, bevel=0.05)
        for x in (-1.2, 1.2):
            T.cylinder(f"auto_r{x}", 0.33, 1.72, T.mat("Reifen", "#23252b"), loc=(x, 0, 0.33), parent=a, axis="Y", line=0.010, segs=22)
        # gegenüber: bunte Häuser, Dächer auf Fensterhöhe; rechts und links geht die Straße weiter
        for k, (x, f, b, h) in enumerate(((-21, "#8fc2a0", 7.0, 8.0), (-13.4, "#9fbfd9", 6.6, 9.4), (-6.2, "#e9a24a", 6.4, 8.2), (0.9, "#d98aa8", 6.4, 9.6), (8.0, "#8fb4dc", 6.4, 8.4), (15.2, "#e3c46a", 6.6, 9.2), (22.6, "#c79ad8", 7.0, 8.2))):
            KU.haus(f"fern_{k}", x, -18.2, b, h, f, schnee=True, licht=0.3, seed=4 + k, front=1)
        for k, (x, f, b, h) in enumerate(((-11.6, "#8fb4dc", 8.6, 10.6), (-21.0, "#e3c46a", 8.6, 11.4), (11.6, "#8fc2a0", 8.6, 11.0), (21.0, "#d98aa8", 8.6, 10.4))):
            KU.haus(f"fern_n{k}", x, -0.2, b, h, f, schnee=True, licht=0.35, seed=14 + k, front=-1, tiefe=6.0)
        KU.himmel_rund("himmel", "himmel_tag", mitte=(0, -6), r=62, z0=-8, h=78)

    @staticmethod
    def beweglich():
        out = [tannenbaum("baum"), stapel("stapel"), muellwagen("wagen"), ladung("ladung")]
        out += [bpy.data.objects["wagen_l0"], bpy.data.objects["wagen_l1"]]
        for k in range(3):                                   # fliegen auf die Ladefläche
            out.append(tannenbaum(f"wurf_{k}", 1.5, 0.40, GRUENE[k], 4, deko=False, line=0.008, segs=14, spitze=False))
        _teile(out)
        rnd = random.Random(9)
        for k in range(N_STAUB):                             # Schneewolke bei der Landung
            e = T.empty(f"staub_{k}")
            g = rnd.uniform(0.22, 0.42)
            T.ellipsoid(f"staub_{k}_b", (g, g, g * 0.85), T.mat("Hauch", "#f4f8fd"), parent=e, line=0.006, segs=14, rings=10)
            out.append(e)
        for k in range(N_SCHNEE):
            e = T.empty(f"flocke_{k}")
            T.ellipsoid(f"flocke_{k}_b", (0.05, 0.05, 0.05), T.mat("Flocke", "#ffffff"), parent=e, line=0.003, segs=8, rings=6)
            out.append(e)
        out += _schmuck()
        return out


def anziehen(nm, key, R):
    pass
