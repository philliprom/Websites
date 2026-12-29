"""Regie: für jede Einstellung Kamera, Licht, Haltung und Mienen. Aufruf je Bild: name(W, t, u, T) mit t = Sekunden seit Schnitt, u = 0…1, T = Zeit im Video.
Rückgabe: Angaben für den Holzstich-Look (siehe comic.LOOK)."""
import json
import math
import os

import bpy
import cv2
import numpy as np
from mathutils import Euler, Matrix, Vector

import bau as B
import kulissen as H
import mensch as M
import skelett as SK
from bau import ell, kap, zus
from comic import KERZE, MORGEN, NACHT, NEBEL
from einstellungen import PLAN
from kulissen import WELTEN, flackern, lauf, leine_z, ortvektor, rot, zeig

HIER = os.path.dirname(os.path.abspath(__file__)); _p = HIER + "/build/laut.npy"; LAUT = np.load(_p) if os.path.exists(_p) else None
V = Vector; _t = HIER + "/timeline.json"; ZEIT = json.load(open(_t))["zeilen"] if os.path.exists(_t) else {}


def wt(z, k=0, ende=False):
    """Zeit im Video, zu der Wort Nummer k der Zeile z beginnt (oder endet): so sitzen Bewegungen auf dem Wort, egal wie schnell gesprochen wird"""
    return ZEIT[z]["woerter"][k][2 if ende else 1]


def st(x, a=0., b=1.): x = min(1., max(0., (x - a) / (b - a))) if b != a else float(x >= a); return x * x * (3 - 2 * x)
def mi(a, b, u): return a + (b - a) * u if not isinstance(a, (tuple, list)) else tuple(p + (q - p) * u for p, q in zip(a, b))
def ruck(x, a=0., d=.16): x = (x - a) / d; return 0. if x <= 0 else 1. if x >= 1 else 1 - (1 - x) ** 3                       # schnelle Bewegung mit weichem Ende
def zitter(T, a=.004, f=1.): return V((math.sin(T * 61 * f) + math.sin(T * 97 * f + 1), math.sin(T * 73 * f + 2) + math.sin(T * 113 * f), math.sin(T * 83 * f + 4) + math.sin(T * 59 * f + 2))) * a / 2
def laut(T):
    if LAUT is None: return .5 + .5 * math.sin(T * 19)
    return float(LAUT[min(len(LAUT) - 1, max(0, int(T * 60)))])
def sprich(T, gross=.028, b=.027, zahn=True): a = laut(T); return dict(o=.003 + gross * a, b=b - .004 * a, zahn=zahn and a > .12, zunge=a > .3)
def blinzel(t, *zeiten): return max([0.] + [math.exp(-((t - z) / .055) ** 2) for z in zeiten])
def hand(f, x): return next(h for q, _, _, h, _ in f.arme if q == x)


def fuell(W, ort, ziel, watt, gr=.45, farbe="#ffffff"):
    """zusätzliches Licht nur für diese Einstellung (höchstens drei)"""
    if "fuell" not in W.R: W.R["fuell"] = [B.lampe(f"fuell{i}", "AREA", (0, 0, 0), 1, "#ffffff", .5) for i in range(3)]; [setattr(o, "hide_render", True) for o in W.R["fuell"]]
    o = next(o for o in W.R["fuell"] if o.hide_render); o.hide_render = False; o.data.energy = watt; o.data.color = B.rgb(farbe); o.data.size = gr; o.location = ort; o.rotation_euler = (V(ziel) - V(ort)).to_track_quat("-Z", "Y").to_euler()


def TANNEN(): return [bpy.data.objects[f"ta{i}"] for i in range(6)]


def grund(W):
    W.nur_figuren(); R = W.R; c = bpy.context.scene.camera
    if c: c.data.shift_y = c.data.shift_x = 0.
    for o in R.get("fuell", ()): o.hide_render = True
    if "reiter" in R:
        for g in R["reiter"] + R["hunde"]: lauf(g, 0, False)
    if W.name == "hof":
        so = bpy.data.objects["ta"]; so.data.angle, so.rotation_euler = W.__dict__.setdefault("sonne", (so.data.angle, so.rotation_euler.copy())); [setattr(o, "visible_camera", True) for o in R["gestalt"].children_recursive]
        zeig(False, R["mond"], R["laken"].o, R["klein"].o, R["buegel"].o, R["druck"].o, R["gestalt"], R["korb"], R["tag"], *R["blaetter"], *R["blattk"], *R["handk"]); zeig(True, R["nacht"], *R["klammern"], *R["pfosten"], R["leine"], *TANNEN()); W.fig["kind"].zeig(False)
        for i, o in enumerate(R["rauch"]): p = (W.T * .16 + i / 8) % 1; x = -2.9 + 1.25; o.location = (x + 1.5 * p ** 1.4 + .16 * math.sin(p * 9 + i), 10.4, 6.5 + 2.7 * p); o.scale = ((.7 + 2.4 * p) * (1 - .25 * p),) * 3; o.hide_render = False
        klammern(W); bpy.data.objects["leinef-1"].hide_render = bpy.data.objects["leinef1"].hide_render = False; R["nacht"].location = (0, 24, 13.6); R["nacht"].scale = (1, 1, 1)
    if W.name == "stube":
        if "n3_dunkel" not in R: R["n3_dunkel"] = B.kasten("n3_dunkel", (1.8, .02, 1.22), B.mat("#050404", 1, 0), (0, -.10, .61))      # hinter den drei Schatten: kein Licht zwischen den Kleidern
        zeig(False, R["n3_dunkel"]); zeig(True, R["tisch"], *R["stuehle"], *R["teller"], *R["loeffel"], R["becher"], R["brot"], R["kerze"], R["lampe"], R["tuer"], R["kalender"]); zeig(False, *R["flug"], R["klein"].o, R["ueber"].o, R["bahre"], R["kammer"], R["gegenwand"], R["draussen"], *[g for g, _ in R["scherben"]], *R["stapel"]); flackern(R["kerze"], W.T); R["arm"].zeig(False); R["pendel"].rotation_euler.y = math.radians(9 * math.sin(W.T * 4.2))
        for z, w in zip(R["zeiger"], (22, 200)): z.rotation_euler.y = math.radians(w)
        for g, o in zip(R["teller"], TELLER): g.location = o; g.rotation_euler = (0, 0, 0)
        for g, (o, w) in zip(R["loeffel"], LOEFFEL): g.location = o; g.rotation_euler = (0, 0, math.radians(w))
        R["becher"].location = (.21, -.62, .765)
    if W.name == "tisch": zeig(False, R["globus"], R["gestell"], R["nadel"], R["buch"], R["handy"], R["finger"], R["halte"], R["aermel"]); R["knochen"].zeig(False); flackern(R["kerze"], W.T)
    if W.name == "heute": zeig(False, R["laken"].o, R["laken2"].o, R["gestalt"], R["aermel"], R["schild"]); R["knochen"].zeig(False)
    if W.name == "himmel": zeig(False, R["anf"]); zeig(True, *R["dorf"])


# ------------------------------------------------------------------ Bausteine
TELLER = ((0, -.06, .765), (-.50, -.38, .765), (.50, -.38, .765), (.0, -.66, .765))
LOEFFEL = (((.19, -.05, .770), 0), ((-.48, -.56, .770), 90), ((.48, -.19, .770), -90), ((-.19, -.68, .770), 180))
OBEN = ((0, -.03, .765), (-.32, -.37, .765), (.32, -.37, .765), (.0, -.71, .765)); OBEN_L = (((.175, -.02, .770), 0), ((-.32, -.545, .770), 90), ((.32, -.195, .770), -90), ((-.175, -.72, .770), 180))      # enger gedeckt für den Blick von oben


def klammern(W, x=(-.90, .90), T=None, wind=.0, dz=0., gr=1.45):
    for g, a in zip(W.R["klammern"], x): g.scale = (gr,) * 3; g.location = (a, 0, leine_z(a) + dz); g.rotation_euler = (math.radians(16 * wind * math.sin((T or 0) * 5 + a * 3)), 0, math.radians(8 * wind * math.sin((T or 0) * 3.7 + a)))


def waesche(W, T, wind=1., was="laken", y=0., **k):
    L = W.R[was]; zeig(True, L.o); b = L.b * .46; z = leine_z(b) - .004; L.haengt((0, y, z + .02), T, wind, **k); klammern(W, (-b, b), T, .35 * wind); return L


def knochenarm(W, ort, ri, fa, form, ellbogen, gr=1.6):
    """Knochenhand mit dunklem Ärmel"""
    K = W.R["knochen"]; K.pose(ort, ri, fa, form, ellbogen, gr); E, O = V(ellbogen), V(ort); d = (E - O).normalized(); a = np.linspace(0, 1, 9); P = np.array([tuple(E - d * .10 * gr + d * .75 * x) for x in a]); B.rohr_neu(W.R["aermel"], P, gr * np.interp(a, (0, .06, .3, 1), (.052, .060, .070, .115)), 24); zeig(True, W.R["aermel"])


def globus(W, dreh_, kipp=20., neig=-10.):
    R = W.R; zeig(True, R["globus"], R["gestell"]); m = rot(kipp, 0, 0) @ rot(0, neig, 0) @ rot(0, 0, dreh_); R["achse"].matrix_basis = m; return R["globus"].location, m


# ------------------------------------------------------------------ Schreibtisch
def g01(W, t, u, T):
    """Hook: die Knochenhand packt den rasenden Globus und hält ihn an"""
    W.licht(kerze=1., haupt=1., kante=1.); t0 = .62; q = t - t0; s = -10.4 - 430 * max(0, -q) + (8 * math.exp(-6 * q) * math.sin(30 * q) if q > 0 else 0); C, m = globus(W, s); a = ruck(t, t0 - .20, .20); n = V((.30, -.42, .86)).normalized(); r_ = V((-.62, -.55, -.10)); r_ = (r_ - n * r_.dot(n)).normalized(); z = C + n * (.33 + .052 + .17 * (1 - a)) - r_ * .13 + V((.05, .02, .03)) * (1 - a) + zitter(T, .004 * (1 - a) + .010 * math.exp(-8 * max(0, q)) * (q > 0))
    knochenarm(W, z, r_ - n * (.30 - .10 * a), -n - r_ * .15, "kralle", z - r_ * .34 + n * .20 + V((.10, .06, .10)), 1.55); B.kamera((-.04, -1.52, .84), (.035, .10, .50), 45); fuell(W, (.9, -1.0, 1.7), (.1, -.1, .8), 26, .3); return dict(palette=KERZE, unscharf=.25, scharf=1.35, kraft=1.5)


def g02(W, t, u, T):
    """die rote Nadel schlägt in Deutschland ein"""
    W.licht(kerze=.8, haupt=1.1, kante=.8); C, m = globus(W, -10.4 + 1.2 * math.exp(-t * 5) * math.sin(t * 40) * (t > .12)); d = (m @ ortvektor(10.3, 51.1)).normalized(); p = C + d * .331; a = ruck(t, .0, .13); N = W.R["nadel"]; zeig(True, N); k = (d + V((.34, 0, .30))).normalized(); w = 9 * math.exp(-t * 6) * math.sin(t * 46) * (t > .13); N.matrix_world = Matrix.Translation(p + k * (.30 * (1 - a) - .012)) @ k.to_track_quat("Z", "Y").to_matrix().to_4x4() @ rot(w, w * .6, 0)
    c = p + d * .50 + V((-.10, -.02, .02)); B.kamera(c, p + V((.012, 0, .030)), 47); return dict(palette=KERZE, unscharf=.3, scharf=.50, kraft=1.5)


def m01(W, t, u, T):
    """das alte Buch: links der Titel „Die Zwölf Nächte“, dann der Stich mit der Wilden Jagd"""
    W.licht(kerze=.9, oben=1., kante=.6); zeig(True, W.R["buch"]); a = st(T, wt("l18", 7) - .10, wt("l18", 8) + .12); v, w = st(t, 0, .6), st(T, wt("l18", 8), wt("l18", 9, True)); c = V(mi((-.38, -.93, .67), (-.33, -.86, .64), v)).lerp(V(mi((.28, -.62, .50), (.265, -.50, .41), w)), a); z = V((-.286, -.178, .08)).lerp(V((.262, -.185, .09)), a)
    B.kamera(c, z, 43, mi(3, -1, a)); return dict(palette=KERZE, unscharf=.35, scharf=mi(.72, .52, a), kraft=1.35)


def p01(W, t, u, T):
    """jemand tippt „rauhnächte wäsche“ in die Suche"""
    W.licht(kerze=.4, haupt=.35, kante=.9); R = W.R; h = R["handy"]; zeig(True, h, R["halte"]); h.rotation_euler = (math.radians(-8), 0, math.radians(3 + .6 * math.sin(T * 1.7))); h.location = (0, -.2, .60 + .001 * math.sin(T * 2.3)); n = max(0, min(17, int(17 * (T - wt("l22", 6)) / (wt("l22", 10, True) - .10 - wt("l22", 6)) + .5)))
    for i, o in enumerate(R["tipp"]): zeig(i == n, o)
    M_ = h.matrix_basis; ha = R["halte"]; ha.matrix_world = M_ @ Matrix.Translation((.062, .034, -.128)) @ rot(178, 6, 4) @ Matrix.Diagonal((-1, 1, 1, 1)); B.kamera(mi((-.012, -.60, .668), (.0, -.51, .660), st(u)), mi((.0, -.2, .612), (.0, -.2, .622), u), 62, -2); return dict(palette=NACHT, unscharf=.4, scharf=.40, kraft=1.3, schraff=.55)


# ------------------------------------------------------------------ Hof
def h01(W, t, u, T):
    """der Hof am Waldrand; vorn leuchtet das Laken, daneben klein Mutter und Kind"""
    W.licht(mond=1., fenster=1., vorn=.5); R = W.R; zeig(True, R["korb"]); waesche(W, T, .9); K, A = W.fig["kind"], W.fig["mama"]; K.zeig(True); A.zeig(True); A.pose(ort=(-.55, -.40, 0), dreh=172, lehn=24, hand_l=((-.10, -.36, .52), None, None, "greif"), hand_r=((-.28, -.34, .55), None, None, "greif")); K.pose(ort=(.72, -.45, 0), dreh=200); R["korb"].location = (-.18, -.05, 0); B.kamera(mi((1.5, -7.6, 1.55), (1.1, -6.4, 1.60), st(u)), mi((-.35, 2.0, 1.95), (-.45, 2.0, 1.95), u), 33); return dict(palette=NACHT, vig=.5, linie=.95)


def h02(W, t, u, T):
    """du, acht Jahre alt, rote Mütze, schaust hoch"""
    W.licht(mond=.9, vorn=1., fenster=.6); K = W.fig["kind"]; K.zeig(True); c = V((.42, -2.35, 1.62)); a = ruck(t, .05, .28); K.pose(ort=(.55, -1.05, 0), dreh=mi(-24, -6, a), kopf=(mi(6, -13, a), 0, 4 * a), schau=c if a > .35 else (.2, -2, .6), gesicht=dict(lid=.02 + .9 * blinzel(t, .55), braue=.35 * a, mund=dict(o=.004 * a, b=.020))); B.kamera(c, (.55, -1.05, 1.03), 52); return dict(palette=NACHT, unscharf=.8, scharf=1.42, kraft=1.5)


def h03(W, t, u, T):
    """die Mutter klammert das Laken fest; dahinter richtet sich ein Schatten mit Geweih und Krallen auf"""
    W.licht(hinten=1.15, vorn=.46, fenster=.5, mond=.35); R = W.R; waesche(W, T, .50); a = mi(.30, 1., st(T, .05, wt("l01", 5) + .15)); g = R["gestalt"]; zeig(True, g); g.location = (.17, 1.25 - .55 * a, mi(.0, 1.17, a)); g.rotation_euler = (0, math.radians(2.5 * math.sin(T * 2.1)), math.radians(7 * math.sin(T * 1.3))); g.scale = (.92,) * 3; A, K = W.fig["mama"], W.fig["kind"]; A.zeig(True); K.zeig(True); zeig(True, R["korb"]); R["korb"].location = (-.52, -.95, 0); z = .012 * math.sin(T * 9)
    A.pose(ort=(-.74, -.42, 0), dreh=166, lehn=-2, hand_l=((-.64, -.07, 1.86 + z), (.1, .5, 1), (0, 1, 0), "zart"), hand_r=((-.82, -.07, 1.85 + z), (0, .5, 1), (0, 1, 0), "zart"), kopf=(-16, 4, 0)); K.pose(ort=(.62, -.95, 0), dreh=172 + 6 * math.sin(T), kopf=(-12, 0, 0)); B.kamera(mi((.0, -4.60, 1.12), (.0, -4.25, 1.12), st(u)), (.0, .0, 1.04), 41); return dict(palette=NACHT, kraft=1.5, vig=.6)


def h17(W, t, u, T):
    """„Todesurteil“: näher dran, der Schatten schießt hoch, Geweih und Krallen ragen über die Leine"""
    r = h03(W, t, u, T); a = ruck(T, wt("l01", 5) - .06, .35); g = W.R["gestalt"]; g.location = (.10 + .03 * math.sin(T * 2.3), .70 - .14 * u, mi(1.17, 1.40, a) + .04 * u); g.rotation_euler = (math.radians(5 * u), math.radians(3 * math.sin(T * 2.1)), math.radians(9 * math.sin(T * 1.7))); g.scale = (.96,) * 3; W.fig["kind"].pose(ort=(.42, -.95, 0), dreh=176, kopf=(-22, 0, 0)); B.kamera(mi((.10, -2.72, 1.20), (.10, -2.45, 1.23), st(u)), (.06, 0, 1.36), 41, -4); return r


def n1(W, t, u, T):
    """du reichst der Mutter strahlend die roten Klammern hoch; auf dem Laken über dir senkt sich die Krallenhand"""
    W.licht(hinten=1.1, vorn=.70, fenster=.5, mond=.4); R = W.R; waesche(W, T, .45); A, K = W.fig["mama"], W.fig["kind"]; A.zeig(True); K.zeig(True); g = R["gestalt"]; zeig(True, g); e = st(u, .0, .85); g.location = (.62 - .10 * e, .95 - .30 * e, mi(1.36, 1.10, e)); g.rotation_euler = (0, math.radians(3 * math.sin(T * 2.3)), math.radians(-12 + 6 * math.sin(T * 1.6))); g.scale = (.95,) * 3; h = ruck(t, .10, .45); w = .010 * math.sin(T * 11)
    z = V((.17, -.62, .95)).lerp(V((.02, -.60, 1.36)), h) + V((0, 0, w)); K.pose(ort=(.34, -.80, 0), dreh=-118, kopf=(-20, 6, 4), schau=(-.35, -.42, 1.62), gesicht=dict(lid=.05 + .9 * blinzel(t, .8), lid_u=.35, braue=.55, mund=dict(o=.012, b=.034, k=.016, zahn=True)), hand_r=(z, (-.35, .10, 1), (0, 1, .1), "greif") if "greif" in K.formen else (z, (-.35, .10, 1), (0, 1, .1), K.formen[0]), hand_l=None)
    A.pose(ort=(-.62, -.46, 0), dreh=128, lehn=12, hand_r=((-.52, -.10, 1.80), (0, .5, 1), (0, 1, 0), "zart"), hand_l=((-.16, -.55, mi(1.80, 1.57, h) + w), (.55, -.10, -.80), (.2, .9, -.2), "zart"), kopf=(12, 8, 0)); hd = hand(K, -1)
    for i, q in enumerate(R["handk"][:2]): zeig(True, q); q.matrix_world = Matrix.Translation(hd.matrix_world @ V((.012 + .020 * (i - .5), -.034, -.092 - .010 * i))) @ rot(178, 20 * (i - .5), -30 + 36 * i) @ Matrix.Scale(1.7, 4)
    B.kamera(mi((.42, -2.45, 1.08), (.36, -2.25, 1.08), st(u)), (.14, -.60, 1.06), 36); return dict(palette=NACHT, kraft=1.5, vig=.6, unscharf=.25, scharf=1.8)


def h04(W, t, u, T):
    """nur ein Laken im Wind, daneben der Mond"""
    W.licht(hinten=.5, vorn=.55, mond=1.); waesche(W, T, 1.25); B.kamera((1.62, -2.45, .62), (1.20, 0, 1.30), 31, 3); return dict(palette=NACHT, kraft=1.4, unscharf=.1, scharf=2.6)


def h05(W, t, u, T):
    """Nacht: das Haus schläft, das Laken weht allein"""
    W.licht(mond=1., vorn=.85, fenster=.6, hinten=.25); R = W.R; waesche(W, T, 1.1); zeig(False, *R["pfosten"][::2]); B.kamera(mi((-1.0, -5.5, .92), (-1.02, -5.2, .92), u), (-.50, 3.2, 2.02), 30); return dict(palette=NACHT, vig=.7, kraft=1.3)


def h06(W, t, u, T):
    """der Hofhund ist still: Er zittert und schaut nach oben"""
    W.licht(huette=1.25, mond=.5); R = W.R; D = R["hundteile"]; z = zitter(T, .004); k = D["kopf"]; a = ruck(t, .22, .25); k.location = V((0, .02, .36)) + z; k.rotation_euler = (math.radians(mi(4, -20, a)), 0, math.radians(3 * math.sin(T * 2)))
    for x in (-1, 1): D[x].rotation_euler = (math.radians(mi(6, -24, a)), 0, math.radians(8 * math.sin(T * 3) * (1 - a))); D[f"ohr{x}"].rotation_euler = (math.radians(-14 * a), math.radians(x * (12 * a + 2 * math.sin(T * 40))), 0)
    fuell(W, (1.9, 2.0, 1.1), (2.7, 4.0, .4), 11, .3); B.kamera(mi((2.46, 2.28, .58), (2.50, 2.42, .57), u), (2.73, 4.0, .50), 54); bpy.context.scene.camera.data.shift_y = -.09; return dict(palette=NACHT, kraft=1.7, unscharf=.25, scharf=1.62, linie=1.05)


def h07(W, t, u, T):
    """Geisterhunde springen über den Dachfirst, schwarz vor dem riesigen Mond"""
    W.licht(mond=1., fenster=.8, vorn=.3); R = W.R; zeig(False, *R["rauch"], *R["klammern"], *R["pfosten"], R["leine"], bpy.data.objects["leinef-1"], bpy.data.objects["leinef1"]); zeig(True, R["mond"]); R["mond"].scale = (4.7,) * 3; R["mond"].location = (-5.35, 21.5, 14.6); k = 1.65; R["nacht"].scale = (k, k, 1); R["nacht"].location = (-4.9 - 1.8 * k, 24, 16.6 + 2.55 * k)
    for i, g in enumerate(R["hunde"][:5]): p = t * .72 + .40 - .27 * i; lauf(g, T * 2.6 + i * .37, -.25 < p < 1.35); g.location = (-10.2 + 14. * p, 12 + .25 * i, 9.2 - 3.0 * p + 1.6 * math.sin(math.pi * min(1, max(0, p))) + .60 * (i % 2)); g.scale = (2.9 - .20 * i,) * 3; g.rotation_euler = (0, math.radians(15 - 13 * math.sin(math.pi * min(1, max(0, p)) + .9)), 0)
    B.kamera((-.75, -1.1, .72), (-1.95, 8.2, 5.05), 27, -4); return dict(palette=NACHT, vig=.6, kraft=1.25)


def h08(W, t, u, T):
    """Morgen: Das Laken ist weg"""
    W.licht(tag=1.); R = W.R; zeig(True, R["tag"]); zeig(False, R["nacht"]); K = W.fig["kind"]; K.zeig(True); K.pose(ort=(.02, -1.55, 0), dreh=180, kopf=(-10, 9 * math.sin(T * 1.6), 0)); klammern(W, (-.90, .90), T, .6); B.kamera(mi((.40, -4.0, 1.42), (.30, -3.7, 1.40), u), (.02, 0, 1.22), 38); return dict(palette=MORGEN, kraft=1.1, vig=.5)


def h09(W, t, u, T):
    """zwei rote Klammern an der leeren Leine"""
    W.licht(tag=1.); R = W.R; zeig(True, R["tag"]); zeig(False, R["nacht"]); klammern(W, (-.085, .080), T, 1.4, gr=1.75); B.kamera(mi((.03, -.92, 1.80), (.02, -.80, 1.80), st(u)), (.0, 0, 1.838), 50, -3); return dict(palette=MORGEN, unscharf=1.1, scharf=.88, kraft=1.2, linie=1.15)


def h10(W, t, u, T):
    """unberührter Schnee von oben; mit „keine einzige Spur“ kriecht ein Schatten mit Geweih und Krallen herein, die Gestalt selbst sieht man nicht"""
    W.licht(tag=.9); R = W.R; zeig(True, R["tag"]); zeig(False, R["nacht"]); klammern(W, (-.90, .90), T, .6); a = st(u); fuell(W, (-5., 1.5, 1.6), (0, .5, 0), 110, .6)
    so = bpy.data.objects["ta"]; so.data.angle = math.radians(.3); so.rotation_euler = V((.13, 1, -.47)).to_track_quat("-Z", "Y").to_euler()          # tiefe, scharfe Sonne im Rücken
    g = R["gestalt"]; s = st(u, .20, .68); zeig(True, g); [setattr(o, "visible_camera", False) for o in g.children_recursive]; g.location = (-.55 + .05 * math.sin(T * 2.1), mi(-9.6, -4.45, s) + .55 * max(0., u - .45), 1.90); g.rotation_euler = (0, math.radians(2.5 * math.sin(T * 2.3)), math.radians(-7 + 5 * math.sin(T * 1.7))); g.scale = (1.25,) * 3
    B.kamera(mi((.15, -5.3, 3.35), (.05, -4.7, 3.05), a), mi((0, .9, .2), (0, 1.0, .2), a), 31); return dict(palette=MORGEN, kraft=1.3, vig=.5)


def h11(W, t, u, T):
    """6. Januar: Es hängt wieder da und bewegt sich nicht"""
    W.licht(tag=.55, vorn=.35); R = W.R; zeig(True, R["tag"]); zeig(False, R["nacht"]); waesche(W, 0., 0., "buegel", sack=.0, falten=0., gebuegelt=1.); fuell(W, (-2.6, -1.3, 1.9), (0, 0, 1.2), 40, .35); K = W.fig["kind"]; K.zeig(True); K.pose(ort=(-.34, -1.25, 0), dreh=174, kopf=(-10, 0, 0)); B.kamera(mi((.18, -4.3, 1.28), (.12, -3.5, 1.28), st(u)), (.04, 0, 1.18), 41); return dict(palette=NEBEL, kraft=1.15, vig=.6)


def h12(W, t, u, T):
    """messerscharfe Bügelfalten, oben links die rote Klammer"""
    W.licht(tag=.50, vorn=.30); R = W.R; zeig(True, R["tag"]); zeig(False, R["nacht"]); waesche(W, 0., 0., "buegel", sack=.0, falten=0., gebuegelt=1.25); fuell(W, (-1.9, -.42, 2.0), (-.15, 0, 1.5), 26, .12); B.kamera(mi((-.40, -1.22, 1.52), (-.26, -1.10, 1.50), st(u)), mi((-.34, 0, 1.585), (-.24, 0, 1.56), st(u)), 38, 4); return dict(palette=NEBEL, kraft=1.15, unscharf=.2, scharf=1.2, innen=1.2)


def h13(W, t, u, T):
    """zurück: Zwischen den Pfosten hängt nur noch ein kleines Tuch"""
    W.licht(tag=.6, vorn=.3); R = W.R; zeig(True, R["tag"]); zeig(False, R["nacht"]); waesche(W, 0., 0., "klein", sack=.0, falten=0., gebuegelt=.8); fuell(W, (-2.6, -1.3, 1.9), (0, 0, 1.2), 40, .35); a = st(T, wt("l15", 1), wt("l15", 6)); K = W.fig["kind"]; K.zeig(True); K.pose(ort=(.63, -.28, 0), dreh=188, kopf=(-15, 12, 0)); B.kamera(mi((.0, -2.1, 1.38), (.10, -4.7, 1.22), a), mi((0, 0, 1.36), (.12, 0, 1.06), a), 40); return dict(palette=NEBEL, kraft=1.15, vig=.6)


def m02(W, t, u, T):
    """die Kalenderblätter vom 25. Dezember bis 6. Januar hängen wie Wäsche an der Leine"""
    W.licht(tag=.75, vorn=.4); R = W.R; zeig(True, R["tag"], *R["blaetter"], *R["blattk"]); zeig(False, R["nacht"], *R["klammern"], *R["pfosten"], R["leine"]); zeig(True, R["leine"]); zeig(False, *TANNEN()); a = st(u, .02, .90)
    for i, (o, k) in enumerate(zip(R["blaetter"], R["blattk"])): x = -1.50 + .25 * i; w = math.radians(5 * math.sin(T * 2.6 + i * .8)); z = leine_z(max(-1.6, min(1.6, x))); o.rotation_euler = (math.radians(90) + w, 0, math.radians(3 * math.sin(T * 1.9 + i))); o.location = (x, .17 * math.sin(w), z - .158); k.scale = (1.15,) * 3; k.location = (x, -.004, z); k.rotation_euler = (w, 0, 0)
    x = mi(-1.32, 1.34, a); B.kamera((x - .14, -1.12, 1.66), (x, 0, 1.690), 39, -2); return dict(palette=NEBEL, kraft=1.15, unscharf=.7, scharf=1.13)


def _druck(L, a, m, T):
    """Gesicht und zwei Hände drücken sich von hinten in das Tuch: (y nach vorn negativ, gemalte Schatten 0…1); a = Druck 0…1, m = Mund auf 0…1"""
    X, Z = (2 * L.u - 1) * L.b / 2, -L.h * L.v; cz = -.62 + .006 * math.sin(T * 5); g = lambda x, z, rx, rz, p=1.: np.exp(-(((X - x) / rx) ** 2 + ((Z - z) / rz) ** 2) ** p); m2 = .035 * m
    def finger(x0, z0, x1, z1, r): dx, dz = x1 - x0, z1 - z0; u = np.clip(((X - x0) * dx + (Z - z0) * dz) / (dx * dx + dz * dz), 0, 1); return np.exp(-(((X - x0 - u * dx) ** 2 + (Z - z0 - u * dz) ** 2) / r ** 2) ** 1.4)
    auge = g(-.064, cz + .026, .040, .031, 1.7) + g(.064, cz + .026, .040, .031, 1.7); mund = g(0, cz - .122 - .6 * m2, .040 + .006 * m, .013 + .046 * m, 2.); hohl = g(-.098, cz - .110, .030, .060) + g(.098, cz - .110, .030, .060); nl = g(-.013, cz - .066, .009, .008) + g(.013, cz - .066, .009, .008)
    Y = .105 * g(0, cz - .005 - .3 * m2, .168, .225 + .5 * m2, 2.2) + .020 * g(0, cz + .072, .110, .024) + .034 * g(0, cz - .004, .021, .058) + .016 * g(0, cz - .048, .030, .019) + .018 * (g(-.082, cz - .034, .036, .028) + g(.082, cz - .034, .036, .028)) + .020 * g(0, cz - .196 - m2, .048, .026) - .046 * auge - (.012 + .040 * m) * mund - .016 * hohl; D_ = .92 * auge + .95 * mund + .30 * hohl + .7 * nl
    for x in (-1, 1):
        hx, hz = x * .345, cz - .175 + .010 * math.sin(T * 4 + x); H_ = .070 * g(hx, hz, .062, .066, 2.)
        for w, l, r in ((-27, .165, .0175), (-9, .200, .0185), (8, .195, .0185), (25, .155, .0165)): b = math.radians(w * x + 2 * math.sin(T * 7 + w)); H_ = np.maximum(H_, .066 * finger(hx + .04 * math.sin(b), hz + .04 * math.cos(b), hx + l * math.sin(b), hz + l * math.cos(b), r))
        b = math.radians(-62 * x); H_ = np.maximum(H_, .060 * finger(hx, hz - .015, hx + .135 * math.sin(b), hz + .115 * math.cos(b), .0195)); Y = Y + H_; D_ = D_ + .42 * np.clip(g(hx, hz + .055, .115, .150, 2.) - H_ / .060, 0, 1) * .55
    for x0, z0, x1, z1 in ((-.36, cz - .26, -.44, -1.35), (.36, cz - .26, .42, -1.35), (-.07, cz - .28, -.13, -1.40), (.07, cz - .28, .10, -1.40)): Y = Y + .010 * finger(x0, z0, x1, z1, .024)
    wind = (.008 + .022 * L.v) * .5 * np.sin(6.28 * (1.05 * L.u - .85 * L.v) - 3.3 * T); return wind * (1 - .7 * a) - a * Y, np.clip(D_, 0, 1) * a


def h14(W, t, u, T):
    """ein Gesicht und zwei Hände drücken sich durch das Laken"""
    W.licht(vorn=.10, hinten=.05, mond=.25, fenster=.4); L = W.R["druck"]; zeig(True, L.o); a = st(T, wt("l21", 2), wt("l21", 6)); m = st(T, wt("l21", 8), wt("l21", 10) + .15); z = leine_z(.72); Y, D_ = _druck(L, a, m, T); L.setze((2 * L.u - 1) * L.b / 2, Y, z - L.h * L.v - .08 * (1 - (2 * L.u - 1) ** 2) * (1 - L.v)); f = np.ones((D_.size, 4), np.float32); f[:, :3] = (.90 * (1 - .93 * D_.ravel()))[:, None]; L.o.data.color_attributes["farbe"].data.foreach_set("color", f.ravel()); klammern(W, (-.70, .70), T, .2)
    fuell(W, (-.95, -1.75, 2.45), (0, 0, 1.22), 36, .75); fuell(W, (1.7, -1.3, .5), (0, 0, 1.2), 4.0, .6); B.kamera(mi((.0, -2.50, 1.20), (.0, -1.85, 1.20), st(u)), (0, 0, 1.17), 45); bpy.context.scene.camera.data.shift_y = -.13; return dict(palette=NACHT, kraft=1.35, vig=.9, innen=.35)


def h15(W, t, u, T):
    """dasselbe Gesicht im Stoff, ganz nah und schräg: Man sieht, wie weit es schon herausragt"""
    r = h14(W, t, u, T); B.kamera(mi((-.62, -1.60, 1.04), (-.52, -1.34, 1.06), st(u)), (.03, -.06, 1.20), 45, -4); bpy.context.scene.camera.data.shift_y = 0; return r


# ------------------------------------------------------------------ Stube
def ohne_tisch(W): R = W.R; zeig(False, R["tisch"], *R["stuehle"], *R["teller"], *R["loeffel"], R["becher"], R["brot"], R["kerze"])


def k01(W, t, u, T):
    """Oma am Fenster, einen Stapel Teller in den Händen; die Augen werden riesig"""
    W.licht(abend=.35, nacht=.5); R = W.R; ohne_tisch(W); zeig(True, R["gegenwand"], *R["stapel"]); zeig(False, R["lampe"]); O = W.fig["oma"]; O.zeig(True); a = ruck(T, wt("l05", 4), .16); c = V((-.50, 1.66, 1.40)); s = R["stapel"]; zi = st(T, wt("l05", 5), wt("l05", 9)); z = zitter(T, .005 * a + .012 * zi); m = V((-.55, .98, 1.035)) + z
    for i, g in enumerate(s): g.location = m + V((.004 * (i % 2) + .010 * zi * math.sin(T * 47 + i * 1.9), 0, .026 * i)); g.rotation_euler = (math.radians(3 * zi * math.sin(T * 51 + i)), math.radians(5 * zi * math.sin(T * 43 + 2 * i)), 0)
    O.pose(ort=(-.55, .70, 0), dreh=180, lehn=4, hand_l=(m + V((-.135, -.02, -.02)), (.2, .9, .1), (.75, 0, .8), "greif"), hand_r=(m + V((.135, -.02, -.02)), (-.2, .9, .1), (-.75, 0, .8), "greif"), kopf=(2 - 3 * a, 0, 0), schau=(-.55, 3.2, 1.35), gesicht=dict(lid=mi(.30, -.10, a), lid_u=mi(.2, -.05, a), braue=mi(0, 1.1, a), wut=-.6 * a, pupille=mi(1., .55, a), mund=dict(o=.002 + .016 * a + .010 * zi, b=.024))); fuell(W, (-.9, 1.75, 1.85), (-.55, .8, 1.35), 11, .3); B.kamera(c, (-.55, .72, 1.335), 35); return dict(palette=NACHT, unscharf=.7, scharf=.98, kraft=1.6)


def k02(W, t, u, T):
    """die Teller zerspringen auf den Dielen"""
    W.licht(abend=1.2, ofen=.5); R = W.R; ohne_tisch(W); O = W.fig["oma"]; O.zeig(True); O.pose(ort=(.02, .34, 0), dreh=4, hand_l=((.30, .0, .92), (0, -.3, -1), (-1, 0, 0), "offen"), hand_r=((-.26, .0, .92), (0, -.3, -1), (1, 0, 0), "offen"))
    for i, (g, S) in enumerate(R["scherben"]):
        zeig(True, g); x0, y0 = (-.10, .16, -.02, .05)[i], (-.40, -.52, -.66, -.34)[i]; h0 = .30 + .17 * i; tf = math.sqrt(2 * h0 / 11.); fall = min(t, tf); z = h0 - 5.5 * fall * fall; nah = min(1., max(0., z / .25)); g.location = (x0, y0, max(.004, z) + .10 * nah * (z > .01)); g.rotation_euler = (math.radians((62 - 14 * i) * nah), math.radians(18 * (i % 2 * 2 - 1) * nah), i); q = max(0., t - tf)
        for o, c, am, v, w in S:
            if q <= 0: o.location = tuple(c); o.rotation_euler = (0, 0, 0); continue
            r = .30 * v * (1 - math.exp(-3.4 * q)); hz = c[2] + (1.15 * v + .15) * q - 4.6 * q * q; liegt = hz < c[2]; o.location = (c[0] + math.cos(am) * r, c[1] + math.sin(am) * r, max(c[2], hz)); k_ = min(q, (1.15 * v + .15) / 4.6); o.rotation_euler = (float(w[0]) * .22 if liegt else float(w[0]) * 6 * k_, float(w[1]) * .16 if liegt else float(w[1]) * 6 * k_, float(w[2]) * 5 * k_)
    fuell(W, (-1.0, -1.5, 1.1), (0, -.45, .05), 22, .25); B.kamera((.14, -1.78, .66), (.02, -.42, .19), 33, 3); return dict(palette=KERZE, unscharf=.12, scharf=1.45, kraft=1.5)


def k03(W, t, u, T):
    """ganz nah: Finger vor den Lippen"""
    W.licht(kerze=.0, nacht=.35, abend=.18); R = W.R; ohne_tisch(W); zeig(True, R["gegenwand"]); O = W.fig["oma"]; O.zeig(True); r = u < .72; z = zitter(T, .0025); k_ = dict(ort=(0, .1, 0), dreh=0, lehn=7, kopf=(2, 5 * math.sin(T * 1.7), -5)); O.pose(**k_, hand_r=None, hand_l=((.1, -.3, 1.), None, None, "zeig")); d = V((-.14, .10, 1)).normalized(); s = O.weltkopf(.004, -.160, -.022) + z; O.pose(**k_, hand_r=None, hand_l=(s - d * .172, d, (0, 1, 0), "zeig"), schau=(.0, -1.4, 1.36) if r else (-1.6, -.4, 1.4), gesicht=dict(lid=-.02 + .9 * blinzel(t, .95), lid_u=.0, braue=.7, wut=-.3, pupille=.65, mund=sprich(T, .010, .019))); k = O.weltkopf(0, -.06, .0); fuell(W, k + V((.22, -.55, -.42)), k, 6.5, .16, "#ffb070"); B.kamera(k + V((-.06, -.86, .02)), k + V((.0, 0, -.030)), 62, 3); return dict(palette=KERZE, kraft=1.6, unscharf=.3, scharf=.78, linie=1.05)


def k04(W, t, u, T):
    """Mama lacht das weg"""
    W.licht(abend=1.1, ofen=.8); R = W.R; ohne_tisch(W); A = W.fig["mama"]; A.zeig(True); l = T < wt("l07", 5) - .04; h = abs(math.sin(T * 15)) * (1 if l else .15); sp = sprich(T, .024, .031); A.pose(ort=(.55, .35, 0), dreh=-8, lehn=-3 - 3 * h, kopf=(-10 * l - 4 * h, 6, 8 if l else -5), hand_l=((.93, .02, 1.22 + .03 * math.sin(T * 7)), (.3, -.6, .9), (-.3, -.6, .5), "leg"), hand_r=((.30, .10, .98), (.5, -.3, -.3), (1, .4, 0), "leg"), gesicht=dict(lid=.55 if l else .15, lid_u=.5 if l else .2, braue=.6, mund=dict(o=.020 + .012 * h, b=.036, k=.016, zahn=True, zunge=True) if l else {**sp, "k": .013})); fuell(W, (.1, -1.2, 1.9), (.55, .3, 1.35), 14, .3, "#ffc890"); B.kamera(mi((.24, -1.25, 1.42), (.27, -1.13, 1.42), st(u)), (.57, .35, 1.33), 45); return dict(palette=KERZE, unscharf=.55, scharf=1.55, kraft=1.45)


def _gedeck(W):
    R = W.R; zeig(False, R["brot"]); R["becher"].location = (.185, -.60, .765); B.kamera((.0, -.52, 2.32), (.0, -.44, .76), 28); bpy.context.scene.camera.data.shift_y = -.165
    for g, (o, w) in zip(R["loeffel"], OBEN_L): g.location = o; g.rotation_euler = (0, 0, math.radians(w))


def k05(W, t, u, T):
    """von oben: ein Teller nach dem anderen"""
    W.licht(abend=1.15, kerze=.6); R = W.R; zeig(False, R["lampe"], *R["loeffel"], R["becher"]); A = R["arm"]
    for i, g in enumerate(R["teller"]):
        a = ruck(u, (.06, .24, .44, .62)[i], .13); zeig(a > .0, g); g.location = V(OBEN[i]) + V((0, 0, .16 * (1 - a) ** 2)); zeig(a > .6, R["loeffel"][i]); i == 3 and zeig(a > .6, R["becher"])
    k = 3 if u > .60 else 2 if u > .42 else 1 if u > .22 else 0; v = (u - (.04, .22, .42, .60)[k]) / .18; q = V(OBEN[k]); e = V((q.x * .9 + .06, .95, 1.25)); a = math.sin(math.pi * min(1., max(0., v * .92 + .04))) ** .55; h = e.lerp(q + V((.02, .175, .050)), a); A.zeig(True); A.pose(h, (q - h + V((0, 0, .03))), (0, -.1, -1), "greif", e + V((.05, .42, .2))); fuell(W, (-.9, .3, 1.9), (0, -.4, .8), 8, .3); _gedeck(W); return dict(palette=KERZE, kraft=1.0, vig=.7)


def k06(W, t, u, T):
    """ausgerechnet der Teller mit dem roten Becher verschwindet"""
    W.licht(abend=1.1, kerze=.6); R = W.R; zeig(False, R["lampe"]); los = wt("l11", 8); a = st(T, los, wt("l11", 12) + .15); [setattr(g_, "location", o_) for g_, o_ in zip(R["teller"], OBEN)]; g = R["teller"][3]; q = V(OBEN[3]) + V((-.75 * a, -.12 * a, .055 * math.sin(math.pi * min(1, a * 1.6)))); g.location = q; A = R["arm"]; A.zeig(True); n = ruck(T, los - .42, .36); h = V((-.95, -.98, .98)).lerp(V(OBEN[3]) + V((-.165, -.02, .045)), n) if T < los else q + V((-.165, -.02, .045)); A.pose(h, (1, .12, -.10), (0, 0, -1), "greif", h + V((-.42, -.22, .16))); fuell(W, (-.9, .3, 1.9), (0, -.4, .8), 8, .3); _gedeck(W); return dict(palette=KERZE, kraft=1.0, vig=.75)


def k07(W, t, u, T):
    """Oma am Tisch, die Kerze flackert"""
    W.licht(kerze=1.25, nacht=.55, ofen=.4); R = W.R; O = W.fig["oma"]; O.zeig(True); zeig(False, R["lampe"], R["teller"][3], R["stuehle"][3]); O.pose(ort=(.0, .52, 0), hueft=.66, lehn=17, hand_l=((.26, -.02, .795), (-.7, -.7, 0), (0, 0, -1), "leg"), hand_r=((-.24, -.02, .795), (.7, -.7, 0), (0, 0, -1), "leg"), kopf=(4, -6 + 3 * math.sin(T * 1.4), -4), schau=(.10, -1.6, 1.12), gesicht=dict(lid=.10 + .85 * blinzel(t, .7), lid_u=.05, braue=.35, wut=.15, pupille=.8, mund=sprich(T, .022, .024))); fuell(W, (-.7, -1.1, 1.5), (0, .4, 1.25), 6, .25, "#ffb878"); B.kamera((.10, -1.30, 1.17), (.0, .3, 1.11), 48); return dict(palette=KERZE, unscharf=.6, scharf=1.66, kraft=1.75, vig=.8)


def x01(W, t, u, T):
    """eine zugedeckte Gestalt zwischen Kerzen: vorn der Kopf, hinten die Füße"""
    R = W.R; W.licht(); g = R["bahre"]; zeig(True, g); [flackern(bpy.data.objects[n], T, i * 1.7) for i, n in enumerate(g["k"])]; fuell(W, (.2, 38.3, 2.1), (-.4, 40, .9), 40, .12, "#ffc080"); fuell(W, (-.9, 41.2, 1.6), (-.4, 40, .95), 12, .10, "#ffc080"); fuell(W, (.6, 40.9, 1.9), (.7, 41.8, 1.4), 9, .4, "#ffb070"); B.kamera(mi((-1.95, 38.75, 1.56), (-1.75, 38.90, 1.48), u), (-.26, 40.0, .98), 32); return dict(palette=KERZE, kraft=1.45, vig=.8, unscharf=.10, scharf=1.9)


def k08(W, t, u, T):
    """vier Paar Stiefel, von groß bis klein"""
    W.licht(abend=1.2, nacht=.8); a = st(u, .10, .80); fuell(W, (-.5, .5, 1.7), (-1.95, 1.05, .45), 60, .3); fuell(W, (-.6, 1.7, .5), (-1.95, 1.3, .3), 16, .3); B.kamera(mi((-.56, .50, .62), (-.80, 1.32, .60), a), mi((-1.95, .62, .53), (-1.95, 1.44, .56), a), 30); return dict(palette=KERZE, unscharf=.2, scharf=1.35, kraft=1.7)


def k09(W, t, u, T):
    """Papa hustet in die Faust"""
    W.licht(abend=1., kerze=.9, ofen=.4); R = W.R; P = W.fig["papa"]; P.zeig(True); zeig(False, R["stuehle"][3], R["lampe"]); s = max(math.exp(-((t - .16) / .09) ** 2), math.exp(-((t - .44) / .09) ** 2), .8 * math.exp(-((t - .74) / .09) ** 2)); P.pose(ort=(0, .52, 0), hueft=.50, lehn=8 + 15 * s, fuss_l=(.15, .1, 0), fuss_r=(-.15, .1, 0), hand_r=None, kopf=(4 + 14 * s, 0, -4), gesicht=dict(lid=.35 + .65 * s, lid_u=.2 + .5 * s, braue=-.2 * s, wut=.5 * s, mund=dict(o=.004 + .020 * s, b=.022)), hand_l=((.30, .0, .80), None, None, "leg")); k = P.weltkopf(-.012, -.215, -.115); P.pose(ort=(0, .52, 0), hueft=.50, lehn=8 + 15 * s, fuss_l=(.15, .1, 0), fuss_r=(-.15, .1, 0), hand_r=(k + V((-.055, -.03, -.035)), (.75, .15, .55), (.1, 1, 0), "faust"), kopf=(4 + 14 * s, 0, -4), gesicht=dict(lid=.35 + .65 * s, lid_u=.2 + .5 * s, braue=-.2 * s, wut=.5 * s, mund=dict(o=.004 + .020 * s, b=.022)), hand_l=((.30, .0, .80), (-.3, -1, 0), (0, 0, -1), "leg")); B.kamera((.16, -1.38, 1.24), (.0, .45, 1.17), 46); return dict(palette=KERZE, unscharf=.6, scharf=1.75, kraft=1.4)


def k10(W, t, u, T):
    """aus Papas Augen: alle starren ihn an"""
    W.licht(kerze=1.1, abend=.45, nacht=.5); R = W.R; zeig(True, R["gegenwand"]); zeig(False, R["lampe"], *R["stuehle"]); c = V((.0, .52, 1.34)); O, A, K = W.fig["oma"], W.fig["mama"], W.fig["kind"]; [f.zeig(True) for f in (O, A, K)]; g = dict(lid=-.02, lid_u=.0, braue=.35, pupille=.7, mund=dict(b=.022, k=-.005)); q = lambda a: ruck(t, a, .16)
    A.pose(ort=(-.50, -.98, 0), dreh=mi(120, 158, q(.02)), hueft=.66, hand_l=None, hand_r=None, kopf=(-1, mi(-58, 0, q(.02)), 0), schau=c if q(.02) > .5 else None, gesicht=g); O.pose(ort=(.50, -.96, 0), dreh=mi(-110, -156, q(.10)), hueft=.70, hand_l=None, hand_r=None, kopf=(0, mi(50, 0, q(.10)), 0), schau=c if q(.10) > .5 else None, gesicht=g); K.pose(ort=(.02, -1.28, 0), dreh=180, hueft=.98, hand_l=None, hand_r=None, kopf=(mi(16, -3, q(.18)), 0, 0), schau=c if q(.18) > .4 else None, gesicht=g); fuell(W, (0, -.35, 1.05), (0, -1.1, 1.25), 7, .2, "#ffb070"); B.kamera(c, (.0, -1.05, 1.13), 23); return dict(palette=KERZE, kraft=1.75, unscharf=.15, scharf=1.6, vig=.7)


def c01(W, t, u, T):
    """elf Kalenderblätter fliegen davon, dann steht da die rote 6"""
    W.licht(abend=.9, nacht=.3); R = W.R; k = R["kalender"]; n = min(12, 1 + int(11 * st(u, .02, .80) + .02)); [zeig(i >= n, o) for i, o in enumerate(R["kal"])]; Z = [next((x / 200 for x in range(201) if 1 + int(11 * st(x / 200, .02, .80) + .02) > i), 1.) for i in range(12)]; d = t / max(u, 1e-3) if u > 0 else 1.5
    for i, o in enumerate(R["flug"]):
        q = (u - Z[i]) * d if 0 < i < 12 else -1; zeig(0 < q < .55, o)
        if 0 < q < .55: s = 1 if i % 2 else -1; o.location = (-1.46 + s * (.25 * q + 1.6 * q * q), 1.83 - 1.9 * q, 1.60 + .9 * q - 2.6 * q * q); o.rotation_euler = (math.radians(90 + 160 * q), math.radians(s * 210 * q), math.radians(s * 60 * q))
    k.rotation_euler.y = math.radians(2.2 * math.sin(T * 40) * (1 - st(u, .75, .9))); fuell(W, (-.8, .5, 2.1), (-1.46, 1.85, 1.6), 13, .25); B.kamera((-1.42, .84, 1.64), (-1.46, 1.86, 1.585), 40); return dict(palette=KERZE, unscharf=.3, scharf=1.0, kraft=1.35)


def _anhalten(W, wer, T, t, u, x=-.16, h=1.63):
    """Oma hält das kleine Tuch vor jemanden; oben schauen die Augen drüber, unten bleiben die Beine frei"""
    R = W.R; ohne_tisch(W); zeig(False, R["lampe"]); O, F = W.fig["oma"], W.fig[wer]; O.zeig(True); F.zeig(True); a = ruck(t, .02, .26); L = R["klein"]; zeig(True, L.o); oben = mi(.70, h, a) + .004 * math.sin(T * 6); b = L.b * .46; yy = -.26; L.haengt((x, yy, oben), T, .18, sack=.03, falten=.35, gebuegelt=.6); s = ruck(T, wt("l16", 5 if wer == "papa" else 9), .16)
    F.pose(ort=(x, .10, 0), dreh=4, hand_l=None, hand_r=None, kopf=(6, 0, 3), schau=(x + .1, -1.6, .75), gesicht=dict(lid=.12, braue=.4 + .3 * s, wut=-.5, pupille=.8, mund=dict(o=.004))); O.pose(ort=(x + .60, -.04, 0), dreh=-42, lehn=6, hand_r=((x - b + .02, yy + .02, oben - .02), (-.6, -.3, .3), (0, 1, 0), "greif") if False else ((x + b - .02, yy - .01, oben - .03), (-1, -.1, .2), (0, 1, 0), "greif"), hand_l=((x + b + .02, yy - .03, oben - .52), (-1, .1, 0), (0, 1, 0), "greif"), kopf=(mi(4, 20, s), -14, 4), schau=(x, -.2, .45) if s > .4 else (x, .0, 1.6), gesicht=dict(lid=.10, braue=.3 - .4 * s, mund=dict(b=.022, k=-.006 * s)))


def k11(W, t, u, T):
    """zu kurz für Papa"""
    W.licht(abend=1.15, ofen=.6); _anhalten(W, "papa", T, t, u, -.16, 1.62); fuell(W, (-1.3, -1.9, .7), (-.1, 0, .35), 46, .4); fuell(W, (.9, -1.9, 1.9), (.3, 0, 1.5), 20, .3, "#ffc890"); B.kamera(mi((.10, -2.95, 1.00), (.10, -2.70, .98), st(u)), (.10, .0, .93), 40); return dict(palette=KERZE, unscharf=.12, scharf=2.7, kraft=1.35)


def k12(W, t, u, T):
    """zu kurz für Mama"""
    W.licht(abend=1.1, nacht=.5); _anhalten(W, "mama", T, t, u, -.12, 1.50); fuell(W, (-1.3, -1.9, .7), (-.1, 0, .35), 46, .4); fuell(W, (.9, -1.9, 1.9), (.3, 0, 1.4), 20, .3, "#ffc890"); B.kamera(mi((-.05, -2.70, .92), (-.05, -2.50, .90), st(u)), (.12, .0, .86), 40, -2); return dict(palette=KERZE, unscharf=.12, scharf=2.5, kraft=1.35)


def k13(W, t, u, T):
    """alle drei drehen sich zu dir um; Oma hält dir das Tuch entgegen"""
    W.licht(abend=.55, nacht=.45, ofen=.4); R = W.R; ohne_tisch(W); zeig(False, R["lampe"]); O, A, P = W.fig["oma"], W.fig["mama"], W.fig["papa"]; [f.zeig(True) for f in (O, A, P)]; c = V((.0, -1.55, .86)); q = lambda a: st(T, wt("l17", 2) + a, wt("l17", 7) + a); g = lambda a: dict(lid=mi(.25, -.04, a), lid_u=mi(.2, 0, a), braue=.35 * a, pupille=mi(1., .6, a), mund=dict(b=.022, k=-.005)); a, b, d = q(.10), q(.22), q(.0); ka, kb, kd = (st(x, 0, .72) for x in (a, b, d))
    P.pose(ort=(-.44, .30, 0), dreh=mi(62, 12, a), hand_l=None, hand_r=None, kopf=(mi(4, 15, ka), mi(30, 0, a) - 34 * (ka - a), 0), schau=c if ka > .8 else None, gesicht=g(ka)); A.pose(ort=(.46, .34, 0), dreh=mi(-66, -14, b), hand_l=None, hand_r=None, kopf=(mi(4, 14, kb), mi(-30, 0, b) + 34 * (kb - b), 0), schau=c if kb > .8 else None, gesicht=g(kb)); L = R["klein"]; zeig(True, L.o); e = st(T, wt("l17", 5), wt("l17", 9)); yy, oben = mi(-.42, -.62, e), mi(1.02, 1.05, e); L.haengt((0, yy, oben), T, .25, sack=.05, falten=.6, gebuegelt=.6); hb = L.b * .46
    O.pose(ort=(.0, -.02, 0), dreh=mi(30, 0, d), lehn=mi(4, 13, e), hand_l=((hb, yy - .005, oben - .015), (-.2, -.7, .4), (-.2, -.4, -1), "greif"), hand_r=((-hb, yy - .005, oben - .015), (.2, -.7, .4), (.2, -.4, -1), "greif"), kopf=(mi(2, 9, kd), -26 * (kd - d), 0), schau=c if kd > .8 else None, gesicht=g(kd)); fuell(W, (.1, -1.5, .55), (0, 0, 1.4), 19, .2, "#ffb880"); fuell(W, (.0, 1.5, 2.2), (0, 0, 1.4), 26, .6); fuell(W, (-.9, -1.0, 1.7), (0, .1, 1.5), 9, .3, "#ffc890"); B.kamera(c + V((0, .10 * st(u), 0)), (.0, .0, 1.245), 26); return dict(palette=KERZE, kraft=1.5, vig=.8, unscharf=.12, scharf=1.5)


def n2(W, t, u, T):
    """deine Kammer: Decke bis zur Nase, im Mondfleck an der Wand laufen die Schatten der Hunde vorbei"""
    W.licht(); R = W.R; o = V((0, 60, 0)); g = R["kammer"]; zeig(True, g); K = W.fig["kind"]; K.zeig(True); zi = zitter(T, .004)
    for i, h in enumerate(R["km_hunde"]): p = t * .95 + .30 - .34 * i; an = -.05 < p < 1.1; lauf(h, T * 2.3 + i * .37, an); h.location = (mi(1.15, -1.15, p), 1.278 - .003 * i, (2.02, 1.72, 2.16, 1.60)[i] + .05 * math.sin(T * 9 + i)); h.scale = ((1., .86, .92, 1.)[i],) * 3; h.rotation_euler = (0, 0, math.radians(180))
    x = max(-1., min(1., math.sin(t * 3.1 + .6))); K.pose(ort=o + V((0, .78, .50)) + zi, dreh=0, hueft=.03, lehn=-8, beinlos=True, kopf=(-2, 10 * x, 2 * math.sin(T * 3)), hand_l=(o + V((.17, .36, 1.005)) + zi, (-.25, -.45, -.85), (0, .9, -.3), "greif"), hand_r=(o + V((-.17, .36, 1.005)) + zi, (.25, -.45, -.85), (0, .9, -.3), "greif"), gesicht=dict(lid=-.03 + .95 * blinzel(t, 1.25), lid_u=0., blick=(.85 * x, .45), braue=.9, wut=-.8, pupille=.62, mund=dict(o=.004, b=.02)))
    fuell(W, o + V((-1.1, -1.3, 2.3)), o + V((0, .7, 1.0)), 34, .5, "#c8d8ff"); fuell(W, o + V((1.2, -.9, 1.2)), o + V((0, .7, 1.0)), 7, .5, "#9ab4ff"); B.kamera(o + V(mi((.08, -1.45, 1.36), (.05, -1.15, 1.36), st(u))), o + V((0, .9, 1.20)), 33); return dict(palette=NACHT, kraft=1.5, vig=.6)


def n3(W, t, u, T):
    """unter dem Leichentuch: Das Tuch senkt sich über deine Augen, dahinter beugen sich drei Schatten über dich"""
    W.licht(abend=.10); R = W.R; ohne_tisch(W); zeig(False, R["lampe"]); O, A, P = W.fig["oma"], W.fig["mama"], W.fig["papa"]; [f.zeig(True) for f in (O, A, P)]; L = R["ueber"]; zeig(True, L.o, R["n3_dunkel"]); e = st(u, 0, 1.); y = mi(-1.05, -1.30, e); L.haengt((0, y, 2.02), T, .30, sack=.02, falten=.9); v = .05 * math.sin(T * 1.7)
    P.pose(ort=(-.31, -.24 - .18 * e, 0), dreh=14, lehn=mi(14, 26, e), hand_l=None, hand_r=None, kopf=(4, 4 * math.sin(T * 1.3), -6)); A.pose(ort=(.27, -.24 - .18 * e, 0), dreh=-14, lehn=mi(12, 24, e), hand_l=None, hand_r=None, kopf=(4, -5 * math.sin(T * 1.1), 8)); O.pose(ort=(0, -.42 - .20 * e, 0), dreh=0, lehn=mi(16, 26, e), hand_l=((.22 + v, y + .10, 1.12), (.25, .1, 1), (0, -1, 0), "offen"), hand_r=((-.22 + v, y + .10, 1.15), (-.25, .1, 1), (0, -1, 0), "offen"), kopf=(6, 3 * math.sin(T * 1.6), 3))
    fuell(W, (.0, 1.78, 2.05), (0, -1.1, 1.05), 300, .08, "#fff0d8"); B.kamera((0, -2.45, 1.10), (0, -1.1, 1.24), 24); return dict(palette=KERZE, kraft=2.2, vig=.8, innen=.6)


# ------------------------------------------------------------------ Himmel
def _bild(W, y, k, mx=0., mz=5.2):
    """Himmelsbild so stellen, dass der Mond (Mitte, 40 % von oben) am gewünschten Ort steht"""
    o = W.R["bild"]; o.scale = (k,) * 3; o.location = (mx, y, mz - 3.2 * k)


def j01(W, t, u, T):
    """über den verschneiten Dächern erscheint die Wilde Jagd"""
    W.licht(mond=1.); R = W.R; _bild(W, 26, 1.68, 1.0, 9.0); D = [(R["reiter"][0], -7.6, 7.4, 1.75, 0.), (R["reiter"][1], -11.4, 9.6, 1.45, .3), (R["reiter"][2], -12.8, 6.2, 1.45, .6), (R["reiter"][3], -15.6, 8.0, 1.35, .1), (R["reiter"][4], -17.0, 10.2, 1.2, .8)] + [(g, -5.2 - 1.9 * i, 5.3 + .7 * math.sin(i * 2.3) + .25 * i, 1.5, i * .29) for i, g in enumerate(R["hunde"])]
    for i, (g, x, z, k, p) in enumerate(D): X = x + 7.0 * t; lauf(g, T * 1.9 + p, X > -14); g.location = (X, 17 + .22 * i, z + .28 * math.sin(T * 5 + i) - .10 * X); g.scale = (k,) * 3; g.rotation_euler = (0, math.radians(6 + 4 * math.sin(T * 5 + i + 1)), 0)
    B.kamera(mi((0, -4.4, 2.6), (.2, -4.0, 2.7), u), (.0, 8., 4.35), 28); return dict(palette=NACHT, vig=.6, kraft=1.2)


def j02(W, t, u, T):
    """mitten in der Schar: Reiter und Hunde jagen am Mond vorbei"""
    W.licht(mond=1.); R = W.R; zeig(False, *R["dorf"]); [zeig(False, o) for o in bpy.data.objects if o.name.startswith(("ht", "turm", "grund")) and o.parent is None]; _bild(W, 26, 1.5, 1.6 - 1.6 * u, 7.4)
    D = [(R["reiter"][0], .1, 2.25, 7.4, 1.30, 0.), (R["reiter"][1], -2.5, 4.5, 12.6, .95, .35), (R["reiter"][2], 2.7, 5.3, 14., .95, .7), (R["reiter"][3], -3.6, .7, 12.0, .85, .15), (R["reiter"][4], 3.4, 1.6, 15.0, .9, .55)] + [(g, (-1.3, 1.5, 2.6, -.3, -2.6, .7, 3.4)[i], (.05, .55, -.35, -.75, -.55, 6.6, 3.7)[i], (8., 8.4, 9.4, 7.4, 9.8, 15., 12.6)[i], (.85, .85, .95, .8, .95, 1., .9)[i], i * .23) for i, g in enumerate(R["hunde"])]
    for i, (g, x, z, y, k, p) in enumerate(D): lauf(g, T * 2.1 + p, True); g.location = (x + (.9 + .16 * (i % 4)) * (t - .8) + .10 * math.sin(T * 7 + i), y, z + .16 * math.sin(T * 13 + i * 1.7)); g.scale = (k,) * 3; g.rotation_euler = (0, math.radians(3 + 5 * math.sin(T * 13 + i * 1.7 + .8)), 0)
    B.kamera((0, 0, 2.3), (.0, 9., 2.55), 30, -4); return dict(palette=NACHT, vig=.6, kraft=1.2, schnee=T * 2.2 + 4)


def j03(W, t, u, T):
    """der Anführer: Schädel, Geweih, glühende Augen"""
    W.licht(nah=1.); R = W.R; zeig(False, *R["dorf"]); [zeig(False, o) for o in bpy.data.objects if o.name.startswith(("ht", "turm", "grund")) and o.parent is None]; zeig(True, R["anf"]); a = R["anf"]; _bild(W, 26, 1.5, 0., 5.0); g = ruck(t, .08, .30); a.location = (.0, .0, 1.5 + .012 * math.sin(T * 9)); a.rotation_euler = (math.radians(mi(20, 2, g) + 1.5 * math.sin(T * 7)), 0, math.radians(mi(30, 4, g))); R["anfk"].rotation_euler.x = math.radians(3 + 17 * st(u, .35, .75))
    for i, h in enumerate(R["reiter"][1:4]): lauf(h, T * 2 + i * .3, True); h.location = ((-3.4, 3.6, 1.2)[i] + .5 * t, 14, (4.6, 3.4, 6.4)[i]); h.scale = (.85,) * 3; h.rotation_euler = (0, 0, 0)
    B.kamera(mi((.10, -1.70, 1.58), (.04, -1.35, 1.52), st(u)), (.0, 0, mi(1.60, 1.56, u)), 40, -2); bpy.context.scene.camera.data.shift_y = -.15; return dict(palette=NACHT, kraft=1.6, unscharf=.45, scharf=1.45, vig=.7)


# ------------------------------------------------------------------ Heute
def m03(W, t, u, T):
    """ein leerer Wäscheständer in einer Wohnung von heute, dran ein Pappschild von Oma"""
    W.licht(tag=.9, nacht=.8); s = W.R["schild"]; zeig(True, s); s.location = (.05, .455, 1.012); s.rotation_euler = (math.radians(2 * math.sin(T * 1.9)), 0, 0); fuell(W, (1.5, -1.6, 2.2), (0, .7, .8), 44, .5); fuell(W, (-1.6, -1.2, 1.5), (0, .5, .9), 14, .4, "#ffd8a0"); B.kamera(mi((.62, -2.15, 1.42), (.36, -1.55, 1.24), st(u)), mi((.04, .6, .98), (.05, .5, .90), st(u)), 34); return dict(palette=NACHT, kraft=1.35, vig=.55, unscharf=.15, scharf=2.3)


def m05(W, t, u, T):
    """ganz nah am Pappschild"""
    r = m03(W, t, u, T); B.kamera(mi((.30, -.74, .99), (.20, -.56, .93), st(u)), (.05, .45, .815), 30, 3); return r


def _balkon(W, T, ende):
    """Auf dem Laken wächst ein Geweihschatten, dahinter hebt sich der Anführer, am Ende packt eine Knochenhand nach dir (ende = wohin)"""
    e_ = wt("l23", 13, True); u = min(1., max(0., (T - wt("l23", 0)) / (e_ - wt("l23", 0)))); a, n = st(T, wt("l23", 0), wt("l23", 9)), st(T, wt("l23", 6), e_); W.licht(nacht=.6, hinten=1.1); R = W.R; L = R["laken"]; zeig(True, L.o, R["gestalt"]); L.haengt((.05, .485, 1.03), T, .22, sack=.0, falten=.6); G = R["gestalt"]; G.scale = (1.12,) * 3; G.location = (.05, 1.24 - .44 * n, mi(-.28, 1.60, a) + .010 * math.sin(T * 6)); G.rotation_euler = (math.radians(mi(12, 9, n)), 0, math.radians(5 * math.sin(T * 1.5))); R["gestk"].rotation_euler.x = math.radians(2 + 20 * st(T, wt("l23", 11), e_)); h = ruck(T, e_ - .05, .45); k = V(G.location); [setattr(o, "scale", (1.7,) * 3) for o in R["augen"]]
    if u > .22: fuell(W, k + V((-.62, -1.05, .62)), k, 20. * st(u, .22, .50), .2, "#dfe8ff"); fuell(W, k + V((.45, -.95, -.75)), k, 3.2 * st(u, .22, .50), .2, "#ff4028")
    if h > 0: z = V((.34, .30, .92)).lerp(V(ende), h) + zitter(T, .006); knochenarm(W, z, (-.10, -1, .22 + .1 * h), (0, .15, -1) if h < .5 else (0, -.55, -.8), "kralle", z + V((.20, .52, -.40)), 1.35); fuell(W, (-.35, -1.75, 1.75), z, 5., .25, "#dfe8ff")
    return a, dict(palette=NACHT, kraft=1.55, vig=.8)


def z01(W, t, u, T):
    """bei dir hängt noch etwas"""
    a, r = _balkon(W, T, (.17, -1.10, 1.22)); B.kamera(mi((.10, -2.40, 1.34), (.08, -2.05, 1.35), st(u)), (.05, .7, mi(.98, 1.36, a)), 34); return r


def z02(W, t, u, T):
    """von schräg unten: Er steht hinter dem Laken, dann die Hand"""
    a, r = _balkon(W, T, (.22, -1.14, 1.03)); B.kamera(mi((.40, -1.95, .80), (.34, -1.85, .82), st(u)), (.05, .6, 1.34), 38, 4); return r


def cover(W, t, u, T):
    """Titelbild: Hinter dem Laken richtet sich der Anführer der Wilden Jagd vor dem Mond auf, davor du mit der roten Mütze"""
    W.licht(mond=.9, hinten=.5, vorn=.55, fenster=.7); R = W.R; zeig(False, *R["rauch"]); waesche(W, .4, .25); g = R["gestalt"]; zeig(True, g, R["mond"]); R["mond"].scale = (4.5,) * 3; R["mond"].location = (.2, 21.5, 11.4); g.location = (.02, .42, 2.36); g.rotation_euler = (math.radians(10), 0, 0); g.scale = (1.22,) * 3
    fuell(W, (-.9, -1.9, 2.7), (.02, .42, 2.36), 60, .3, "#dfe8ff"); fuell(W, (.8, -1.4, 1.5), (.02, .42, 2.3), 9, .2, "#ff4028"); K = W.fig["kind"]; K.zeig(True); K.pose(ort=(.10, -1.35, 0), dreh=178, kopf=(-24, 0, 0)); B.kamera((.0, -5.3, .95), (.0, .0, 2.33), 42); return dict(palette=NACHT, kraft=1.5, vig=.55)
