"""Regie: für jede Einstellung Kamera, Licht, Haltung und Mienen. Aufruf je Bild: xNN(W, t, u, T) mit t = Sekunden seit Schnitt, u = 0…1, T = Zeit im Video.
Rückgabe: Comic-Einstellungen für dieses Bild (siehe comic.LOOK). Fahrtrichtung ist −y, gelaufen wird also immer nach −y."""
import json
import math
import os

import bpy
import numpy as np
from mathutils import Euler, Matrix, Vector

import bau as B
import zug as Z
from einstellungen import PLAN
from zug import LW, UE, WELTEN, bild_neu, zeig

HIER = os.path.dirname(os.path.abspath(__file__)); _p = HIER + "/build/laut.npy"; LAUT = np.load(_p) if os.path.exists(_p) else None
V = Vector; _t = HIER + "/timeline.json"; ZEIT = json.load(open(_t))["zeilen"] if os.path.exists(_t) else {}


def wt(z, k=0, ende=False, sonst=0.):
    """Zeit im Video, zu der Wort Nummer k der Zeile z beginnt (oder endet)"""
    return ZEIT[z]["woerter"][k][2 if ende else 1] if z in ZEIT else sonst


def st(x, a=0., b=1.): x = min(1., max(0., (x - a) / (b - a))) if b != a else float(x >= a); return x * x * (3 - 2 * x)
def mi(a, b, u): return a + (b - a) * u if not isinstance(a, (tuple, list)) else tuple(p + (q - p) * u for p, q in zip(a, b))
def ruck(x, a=0., d=.16): x = (x - a) / d; return 0. if x <= 0 else 1. if x >= 1 else 1 - (1 - x) ** 3
def zitter(T, a=.004, f=1.): return V((math.sin(T * 61 * f) + math.sin(T * 97 * f + 1), math.sin(T * 73 * f + 2) + math.sin(T * 113 * f), math.sin(T * 83 * f + 4) + math.sin(T * 59 * f + 2))) * a / 2
def laut(T): return .5 + .5 * math.sin(T * 19) if LAUT is None else float(LAUT[min(len(LAUT) - 1, max(0, int(T * 60)))])
def sprich(T, gross=.030, b=.027, zahn=True, **k): a = laut(T); return dict(o=.003 + gross * a, b=b - .004 * a, zahn=zahn and a > .12, zunge=a > .3, **k)
def blinzel(t, *zeiten): return max([0.] + [math.exp(-((t - z) / .055) ** 2) for z in zeiten])
def hand(f, x): return next(h for q, _, _, h, _ in f.arme if q == x)
def rot(*g): return Euler([math.radians(a) for a in g]).to_matrix().to_4x4()
def an_hand(F, x, off=(.010, -.036, -.080)): return hand(F, x).matrix_world @ V(off)


AERMEL = .085      # so weit hängt der Ärmel über die Hand; wo es auf die Hand ankommt, ist er zurückgerutscht
WARM = dict(schatten=(.30, .09, .20), ton=(1.03, 1., .95)); NACHT = dict(schatten=(.09, .12, .42), ton=(.98, 1.01, 1.08)); ROT = dict(schatten=(.24, .03, .17), ton=(1.06, .96, .95)); LILA = dict(schatten=(.19, .08, .38)); BLAU = dict(schatten=(.06, .14, .38), ton=(.97, 1.02, 1.07)); TUNNEL = dict(schatten=(.13, .05, .30), ton=(1.03, .98, 1.02), vig=.72)
ANGST = dict(lid=.0, lid_u=.0, braue=1., wut=-.9, pupille=.62); WUT = dict(lid=.10, lid_u=.10, braue=.1, wut=.95); KALT = dict(lid=.34, lid_u=.34, braue=-.10, wut=.25)


def fuell(W, ort, ziel, watt, farbe="#ffd8b8", gr=.45):
    """zusätzliches Licht nur für diese Einstellung (bis zu drei)"""
    o = next(o for o in W.R["fuell"] if o.hide_render); o.hide_render = False; o.data.energy = watt; o.data.color = B.rgb(farbe); o.data.size = gr; o.location = ort; o.rotation_euler = (V(ziel) - V(ort)).to_track_quat("-Z", "Y").to_euler()


def leuchten(W, f):
    for m in W.R.get("leuchte", ()): m.node_tree.nodes["hell"].inputs["Strength"].default_value = 2.6 * f


def grund(W):
    """Ausgangslage vor jedem Bild"""
    W.nur_figuren(); R = W.R; c = bpy.context.scene.camera
    if c: c.data.shift_y = c.data.shift_x = 0.
    if "fuell" not in R: R["fuell"] = [B.lampe(f"fuell{i}", "AREA", (0, 0, 0), 1, "#ffffff", .5) for i in range(3)]
    for o in R["fuell"]: o.hide_render = True
    B.welt("#8a86c0", .0 if W.name == "aussen" else .42); leuchten(W, 1.)
    if W.name == "aussen": zeig(False, R["portal"], R["kurve"]); zeig(True, R["zug"], R["strecke"]); R["portal"].location.y = 0
    if W.name == "bistro": zeig(False, R["becher"], *R["spritzer"], R["welle"], R["pfuetze"], *R["strahl"]); zeig(True, R["telefon"], R["schnur"]); R["hoerer"].matrix_basis = Matrix.Translation((-.07, -.045, 0)); schnur(W); R["tuer_v"].location.x = 0; Z.welt_an(W, W.T)
    if W.name == "wagen":
        zeig(False, R["getraenke"], *R["koffer"], R["tasche"], *R["papier"], *R["dosen"]); R["griff"].rotation_euler = (0, 0, 0); R["griff"].hide_render = False
        for n in ("tuer_v", "tuer_h"): R[n].matrix_world = Matrix.Translation((.80, 0. if n == "tuer_v" else LW, 0))
        R["getraenke"].matrix_world = Matrix.Translation((0, 4.0, 0)); R["getraenke"].children[-1].rotation_euler = (0, 0, 0)
        for i, p in enumerate(R["platten"]): p.location.x = 0
    if W.name == "kabine":
        zeig(False, R["bund"]); R["tuer"].rotation_euler = (0, 0, 0); R["riegel"].rotation_euler = (0, 0, 0); R["bolzen"].location.x = -.735; R["klinke"].rotation_euler = (0, 0, 0); R["schloss"].rotation_euler = (0, 0, 0); R["sitz"].rotation_euler = (0, 0, 0); R["sitz"].location = (0, -1.22, 0); R["buegel"].rotation_euler = (0, math.radians(5 * math.sin(W.T * 3.1)), 0); Z.fahrt(W, W.T); zeig(True, R["sitz"]); zeig(False, bpy.data.objects["s_himmelh"], R["fscheibe"])
        a = bpy.data.objects["kk__a"]; a.rotation_euler = (0, 0, 0); a.location = (0, -.004, -.014)


def schnur(W):
    """Spiralkabel vom Telefon zum Hörer"""
    R = W.R; bpy.context.view_layer.update(); a = R["telefon"].matrix_world @ V((-.07, -.02, -.17)); b = R["hoerer"].matrix_world @ V((0, .012, -.135)); n = 90; m = (a + b) / 2 - V((0, 0, .16 + .2 * max(0, .5 - (a - b).length))); P_ = np.array(B.bogen(a, m, b, n)); w = np.linspace(0, 26 * 2 * math.pi, n); q = .013 * np.minimum(1, np.minimum(np.arange(n), n - 1 - np.arange(n)) / 6)
    P_[:, 0] += q * np.cos(w); P_[:, 1] += q * np.sin(w); B.rohr_neu(R["schnur"], P_, np.full(n, .0045), 6)


# ------------------------------------------------------------------ Bausteine
_PH = np.array([(-.08, .42, .14), (0, .34, .02), (.15, .02, .0), (.32, -.38, .04), (.45, -.55, .28), (.60, -.30, .48), (.78, .12, .36), (.92, .42, .14), (1., .34, .02), (1.15, .02, .0)])


def _fuss(p): p %= 1.; return np.interp(p, _PH[:, 0], _PH[:, 1]), np.interp(p, _PH[:, 0], _PH[:, 2])


def rennt(F, ort, T_, takt=1.9, dreh=0., lehn=17., weit=1., arme=1., **k):
    """Laufzyklus an der Stelle ort; takt = Doppelschritte je Sekunde, dreh = Laufrichtung (0 = nach −y)"""
    p = T_ * takt; W_ = Matrix.Translation(ort) @ Matrix.Rotation(math.radians(dreh), 4, "Z"); w = lambda x, y, z: W_ @ V((x, y, z)); r = W_.to_3x3(); (fl, zl), (fr, zr) = _fuss(p), _fuss(p + .5); sl = math.sin(2 * math.pi * p); auf = .035 * abs(math.sin(2 * math.pi * p + .6)); s = weit
    q = dict(ort=tuple(ort), dreh=dreh, hueft=.865 + auf, lehn=lehn, drall=9 * sl, seit=2.5 * sl, fuss_l=w(.085, -fl * s, zl * s), fuss_r=w(-.085, -fr * s, zr * s), kopf=(-9, -5 * sl, 0))
    if arme:
        for n, x, a in (("hand_l", 1, -sl), ("hand_r", -1, sl)): q[n] = (w(x * (.215 - .05 * max(0, a)), -.16 - .30 * a - .04 * lehn / 17, 1.10 + .20 * a), r @ V((-x * .35, -.8, .25 + .5 * a)), r @ V((-x * 1., .1, 0)), "faust")
        q["ellbogen"] = (.45, .95, -.35)
    q.update(k); F.zeig(True); F.pose(**q); return F


def kam_beben(o, T_, a=.014): return V(o) + V((math.sin(T_ * 21) * a, 0, abs(math.sin(T_ * 12)) * a * 1.6))


def tunnellicht(W, T_, seite=1.15, rot_=.75, kraft=1.):
    """Tunnellampen wischen durch die Fenster, dazu rotes Notlicht"""
    y0 = W.fig["er"].W.translation.y if W.fig["er"].sicht else 5.
    for o, s in W.R["wisch"]: o.location.y = y0 + 5.5 - (-(T_ * 24. + (3.2 if s > 0 else 0.)) % 11.)
    W.licht(wisch=seite * kraft, mond=.10, **{"not": rot_ + .25 * math.sin(T_ * 9)})


def flug(o, a, v, t, dreh=(0, 0, 0), g=5.5, boden=None):
    """wirft o vom Punkt a mit Geschwindigkeit v; dreh = Drehung in Grad je Sekunde"""
    p = V(a) + V(v) * t - V((0, 0, g * t * t / 2))
    if boden is not None and p.z < boden: p.z = boden
    zeig(True, o); o.matrix_world = Matrix.Translation(p) @ rot(*(d * t for d in dreh)); return p


# ------------------------------------------------------------------ Außenbilder
def _aussen(W, T, tempo=46., **k): Z.fahrt(W, T, tempo); return dict(sturm=Z.stuermt(W.R["sturm"], T, tempo * .75), **k)


def a01(W, t, u, T):
    """Der Zug rast frontal auf die Kamera zu, das Licht füllt am Ende das Bild"""
    W.licht(mond=1, vorn=1.15); e = u ** 1.5; w = V((.012 * math.sin(T * 47), 0, .016 * math.sin(T * 39))); B.kamera(V(mi((1.55, -9.4, .62), (.62, -2.9, .82), e)) + w, V(mi((.15, 2.0, 2.05), (.05, 2.0, 1.55), e)), mi(25, 23, u), mi(7, -3, e)); r = _aussen(W, T, 52.); r["schein"] = [Z.hof(p, a * mi(1.0, 1.35, e), kraft=mi(.95, 1.25, e)) for p, a in W.R["lichter"]]; return dict(r, **NACHT, kraft=1.5)


def a02(W, t, u, T):
    """Flug an den hellen Fenstern entlang"""
    W.licht(mond=1, seite=1.1); y = mi(5.5, 27., st(u) * .5 + u * .5); B.kamera((4.5, y, 2.15 + .05 * math.sin(T * 6)), (1.0, y + 7.2, 2.15), 25, -5); r = _aussen(W, T, 46.); return dict(r, **NACHT, kraft=1.45)


def a03(W, t, u, T):
    """die dunkle Frontscheibe: Wer genau hinsieht, erkennt ein weißes Hemd"""
    W.licht(mond=1, vorn=.75); e = st(u); B.kamera(V(mi((1.15, -4.6, 3.3), (.42, -1.35, 3.12), e)) + zitter(T, .012), mi((0, 2.4, 2.45), (0, 2.4, 2.72), e), 30, mi(-5, 2, e)); r = _aussen(W, T, 46.); r["schein"] = [Z.hof(p, a, kraft=.75) for p, a in W.R["lichter"]]; return dict(r, **NACHT, kraft=1.35)


def a04(W, t, u, T):
    """Flug über das Gleis auf die scharfe Kurve zu, rote Warnlichter blinken"""
    W.licht(mond=1, kurve=1.1); R = W.R; zeig(False, R["zug"], R["strecke"], R["portal"]); zeig(True, R["kurve"], *R["himmel"]); e = u ** 1.25; y = mi(20, -12.0, e); B.kamera(V((.0, y, mi(2.9, 2.2, e))) + zitter(T, .02), (mi(.3, 3.0, e), y - 24, mi(.9, .5, e)), 23, mi(0, -7, st(u, .5, 1)))
    k = .5 + .5 * math.copysign(1, math.sin(T * 17)); return dict(NACHT, kraft=1.45, sturm=Z.stuermt(R["sturm"], T, 40.), schein=[Z.hof(o.location, 1.9, "#ff4a30", .35 + .9 * (k if i % 2 else 1 - k)) for i, o in enumerate(R["warn"])])


def a05(W, t, u, T):
    """Der Tunnel verschluckt den Zug"""
    R = W.R; zeig(False, R["zug"], R["kurve"]); zeig(True, R["portal"], R["strecke"]); e = u ** 1.7; y = mi(-46, 4., e); R["portal"].location.y = y; W.licht(mond=1, portal=1.5)
    for o, _ in W.L["portal"]: o.location.y = y + 9
    B.kamera(V((0, 2.2, 2.7)) + zitter(T, .02), (0, -20, 3.0), 23, 3 * math.sin(T * 5)); r = _aussen(W, T, 46.); s = r["sturm"]; r["sturm"] = s[s[:, 6] < 2.2 - y]; return dict(r, **NACHT, kraft=1.5)     # im Tunnel schneit es nicht


# ------------------------------------------------------------------ Bordbistro
ER_B, ICH_B = V((.40, 1.72, 0)), V((-.12, 2.50, 0))


def b01(W, t, u, T):
    """Der „Lokführer“ am Kaffeeautomaten, gleich mit Gesicht: Er lächelt fast in die Kamera und schielt bei „neben mir“ zum Schaffner"""
    W.licht(an=1, mond=1); F, I = W.fig["er"], W.fig["ich"]; F.zeig(True); I.zeig(True); zeig(True, W.R["becher"]); wi = .012 * math.sin(T * 5); ic = V((.00, 2.44, 0))
    a = W.R["auslauf"]; b = st(T, wt("l02", 4) + .02, wt("l02", 4) + .16); F.pose(ort=ER_B, dreh=20, lehn=4, kopf_zu=(-.86, .92, 1.60, .85), kopf=(0, 0, -7 * st(u, .10, .80)), gesicht=dict(KALT, blick=(.80 * b, -.15 * b), lid=.24 + .7 * blinzel(t, .52), mund=dict(k=.012 + .004 * st(u, .2, .7), b=.030)), hand_l=((a.x - .02, a.y - .055, a.z - .115), (.9, .5, .1), (0, 1, 0), "greif"), hand_r=((ER_B.x - .27, 1.66, .93), (0, -.2, -1), (1, 0, 0), "ruhe"))
    W.R["becher"].matrix_world = Matrix.Translation((a.x, a.y, a.z - .085)); zeig(True, *W.R["strahl"])
    I.pose(ort=ic, dreh=10, lehn=1, seit=wi * 60, kopf_zu=(*F.weltkopf(0, -.1, 0), .85), gesicht=dict(lid=.12 + .8 * blinzel(t, .9), braue=.4, mund=dict(o=.002, b=.028, k=.004)), hand_l=((ic.x + .20, 2.18, 1.06), (-.3, -.9, .2), (-1, 0, 0), "greif"), hand_r=((ic.x - .25, 2.36, .92), (0, -.2, -1), (1, 0, 0), "ruhe"))
    B.kamera(V(mi((-.64, .66, 1.55), (-.52, .82, 1.54), u)), (.24, 2.01, 1.445), 24, -2); fuell(W, (-.3, .9, 1.9), (.4, 1.7, 1.6), 5, "#ffe0b0", .4); return dict(WARM, unscharf=.22, scharf=1.4, kraft=1.5)


def _becher_hand(F, x=1): p = an_hand(F, x, (.006, -.040, -.072)); return p


def b02(W, t, u, T):
    """Nahaufnahme am Automaten: Der Becher läuft voll, der Ärmel um seine Hand ist viel zu weit"""
    W.licht(an=1, mond=.8); F = W.fig["er"]; F.zeig(True); R = W.R; a = R["auslauf"]; c = V((a.x, a.y, a.z - .085)); F.aermel_lang = .004; F.pose(ort=(.36, 1.62, 0), dreh=100, lehn=16, kopf=(10, 6, 0), kopf_ort=(0, -.030, -.006), gesicht=dict(KALT, blick=(0, -.5), lid=.35, mund=dict(k=.010, b=.030)), hand_r=((c.x - .062, c.y - .052, c.z - .032), (.75, .65, .10), (.6, -.7, 0), "greif"), hand_l=((.34, 2.02, .92), (0, .1, -1), (1, 0, 0), "ruhe")); F.aermel_lang = AERMEL
    zeig(True, R["becher"], *R["strahl"]); R["becher"].matrix_world = Matrix.Translation(c); k = bpy.data.objects["be_kaffee"]; k.location.z = mi(-.03, .036, u); k.scale = (mi(.80, 1., u),) * 2 + (1,)
    B.kamera(V(mi((.67, 2.08, 1.435), (.69, 2.00, 1.415), u)), (.815, 1.70, 1.178), 24, -5); fuell(W, (.50, 2.4, 1.75), (.8, 1.7, 1.25), 3.6, "#ffe0b0", .35); return dict(WARM, unscharf=.22, scharf=.50, kraft=1.5)


def b03(W, t, u, T):
    """Der Schaffner fragt; hinter ihm hängt das Fahndungsbild"""
    W.licht(an=1, mond=1); I = W.fig["ich"]; I.zeig(True); a = st(t, .0, .25); I.pose(ort=(-.10, 2.45, 0), dreh=18, lehn=5 + 3 * a, kopf=(-2, 6, 7 * a), schau=(.55, 1.2, 1.62), gesicht=dict(lid=.02 + .8 * blinzel(t, .95), lid_u=.05, braue=.75, wut=-.25, mund=sprich(T, .026, .026)), hand_l=((.26, 2.12, 1.16 + .03 * math.sin(T * 9)), (.35, -.6, .7), (-.2, -.5, .6), "offen"), hand_r=((-.36, 2.30, .95), (0, -.3, -1), (1, 0, 0), "ruhe"))
    F = W.fig["er"]; F.zeig(True); F.pose(ort=(.72, 1.42, 0), dreh=196, lehn=2, kopf=(0, 0, 0)); B.kamera(V(mi((.42, 1.02, 1.62), (.34, 1.12, 1.60), u)), (-.20, 2.62, 1.46), 31); fuell(W, (.6, 1.4, 1.9), (-.1, 2.4, 1.5), 10, "#ffe0b8", .5); return dict(WARM, unscharf=.40, scharf=1.45, kraft=1.5)


def b04(W, t, u, T):
    """vorn der Schlüsselbund am Gürtel, dahinter sein Blick, der kurz darauf fällt"""
    W.licht(an=1, mond=1); F = W.fig["er"]; F.zeig(True); a = ruck(t, .14, .14); I = W.fig["ich"]; I.zeig(True); I.pose(ort=(-.36, 1.46, 0), dreh=84, lehn=0, hand_r=((-.52, 1.20, .84), (0, -.1, -1), (1, 0, 0), "ruhe"), hand_l=((-.10, 1.72, 1.12), (.5, .1, .6), (0, .2, 1), "offen"))
    F.pose(ort=(.08, 2.06, 0), dreh=-34, lehn=5, kopf=(10 * a, -4 * a, 0), schau=(mi(-.35, -.22, a), mi(1.5, 1.33, a), mi(1.62, .88, a)), gesicht=dict(lid=mi(.14, .24, a), lid_u=.2, braue=.15, wut=.15, mund=dict(o=.003, b=.026)), hand_l=((.24, 1.72, 1.14), (-.5, -.7, .35), (-.6, .6, 0), "greif"), hand_r=((-.16, 2.0, .92), (0, -.3, -1), (1, 0, 0), "ruhe")); zeig(True, W.R["becher"]); p = _becher_hand(F); W.R["becher"].matrix_world = Matrix.Translation(p)
    B.kamera(V(mi((.02, .74, 1.02), (.0, .80, 1.00), u)), (-.10, 1.56, mi(1.17, 1.13, a)), 22, 4); fuell(W, (.1, .7, 1.2), (-.2, 1.35, .9), 6, "#ffe8c0", .3); fuell(W, (.6, 1.1, 1.8), (.05, 2.0, 1.55), 13, "#ffe0b8", .4); return dict(WARM, unscharf=.12, scharf=.9, kraft=1.5)


def b4b(W, t, u, T):
    """Er öffnet die Finger, der Becher fällt und zerplatzt auf dem Boden"""
    W.licht(an=1, mond=1); F = W.fig["er"]; F.zeig(True); I = W.fig["ich"]; I.zeig(True); I.pose(ort=(-.55, 1.35, 0), dreh=100, lehn=-3 * st(t, .5, .7), gesicht=dict(ANGST)); los = .16; q = max(0., t - los); fa = min(1., q / .52); R = W.R; h = V((.42, 1.13, 1.10))
    F.pose(ort=(.30, 1.66, 0), dreh=-10, lehn=9, kopf=(12, 0, 0), schau=(.42, 1.05, .3), gesicht=dict(lid=.1, braue=.5), hand_l=(h, (-.35, -.85, .0), (-.5, .2, -1) if t > los else (-.75, .5, 0), "offen" if t > los else "greif")); b = V((h.x - .02, h.y - .07, 1.10)); b.z = max(.055, b.z - 1.05 * fa ** 1.9); zeig(True, R["becher"]); auf = st(q, .50, .56)
    R["becher"].matrix_world = Matrix.Translation(b) @ rot(40 * fa + 60 * auf, 24 * fa, 0) @ Matrix.Diagonal((1 + .25 * auf, 1 + .25 * auf, 1 - .45 * auf, 1)); k = max(0., q - .02)
    if fa < 1.: zeig(True, R["welle"]); R["welle"].matrix_world = Matrix.Translation(b + V((0, .0, .055 + .05 * fa))) @ Matrix.Diagonal((1.0, 1.0, .5 + 1.3 * fa, 1))
    if fa >= 1.:
        k = q - .52; zeig(True, R["pfuetze"]); s = ruck(k, 0, .30); R["pfuetze"].matrix_world = Matrix.Translation((b.x, b.y, .006)) @ Matrix.Diagonal((.4 + 1.25 * s, .4 + 1.25 * s, 1, 1))
        for i, o in enumerate(R["spritzer"]): a = i * 2.4; v = 1.0 + .35 * (i % 4); flug(o, (b.x, b.y, .06), (math.cos(a) * v * .75, math.sin(a) * v * .75, 1.7 + .35 * (i % 3)), k * .62, (400, 200 * i, 0), 5.2, .008)
    B.kamera(V(mi((-.60, .30, .62), (-.44, .34, .34), st(t, .2, .75))), (.26, 1.16, mi(.82, .30, st(t, .18, .62))), 27, 5); return dict(WARM, unscharf=.25, scharf=1.15, kraft=1.5)


def b05(W, t, u, T):
    """Panik: Hände am Kopf"""
    W.licht(an=1, mond=1); F = W.fig["er"]; F.zeig(True); z = zitter(T, .012); k = 9 * math.sin(T * 13); F.pose(ort=(.12, 1.75, 0), dreh=-14, lehn=9, kopf=(-3, k, 0), gesicht=dict(ANGST, mund=sprich(T, .038, .029)), hand_l=(V((.33, 1.48, 1.62)) + z, (-.35, .1, 1), (-1, .1, 0), "offen"), hand_r=(V((-.12, 1.42, 1.60)) - z, (.35, .1, 1), (1, .1, 0), "offen"), ellbogen=(1.2, -.2, -.5))
    B.kamera(V(mi((-.06, .78, 1.50), (-.02, .88, 1.52), u)) + zitter(T, .006), (.11, 1.70, 1.52), 27, 6 * math.sin(t * 5)); fuell(W, (-.6, .9, 1.8), (.1, 1.7, 1.5), 9, "#ffd0a0", .4); fuell(W, (1.0, 2.6, 1.9), (.1, 1.7, 1.5), 8, "#7a8aff", .3); return dict(WARM, unscharf=.40, scharf=.90, kraft=1.55)


def b06(W, t, u, T):
    """Er packt den Schaffner an den Schultern und schüttelt ihn"""
    W.licht(an=1, mond=1); F, I = W.fig["er"], W.fig["ich"]; F.zeig(True); I.zeig(True); r = ruck(t, .0, .14); s = .022 * math.sin(T * 16.5) * r; ic = V((-.30 + s, 1.55, 0)); I.pose(ort=ic, dreh=88, lehn=-7 + 60 * s, kopf=(-6 + 90 * s, -8, 0), gesicht=dict(ANGST, mund=dict(o=.014, b=.022, zahn=True)), hand_l=((ic.x + .10, 1.86, 1.02), (.3, .2, 1), (1, 0, 0), "offen"), hand_r=((ic.x + .12, 1.24, 1.02), (.3, -.2, 1), (1, 0, 0), "offen")); w = I.R; F.aermel_lang = .015
    F.pose(ort=(.36 + s * .5, 1.55, 0), dreh=-90, lehn=14, kopf_zu=(*I.weltkopf(0, -.1, 0), .9), gesicht=dict(ANGST, wut=-.3, mund=sprich(T, .038, .029)), hand_l=(w @ V((.150, -.105, .40)), (-.9, .0, .25), (-.2, .3, -1), "kralle" if "kralle" in F.formen else "greif"), hand_r=(w @ V((-.165, -.120, .435)), (-.9, 0, .10), (-.2, -.3, -1), "kralle" if "kralle" in F.formen else "greif")); F.aermel_lang = AERMEL
    B.kamera(V((mi(-.92, -.82, st(u)), mi(1.06, 1.10, u), 1.62)) + zitter(T, .007), (.24, 1.56, 1.50), 30, 3 * math.sin(T * 7)); fuell(W, (-.5, .7, 1.95), (.3, 1.5, 1.5), 14, "#ffd8a8", .5); fuell(W, (.2, 2.6, 1.9), (0, 1.6, 1.5), 7, "#8a9aff", .4); return dict(WARM, unscharf=.35, scharf=1.2, kraft=1.55)     # über die Schulter: er schreit uns ins Gesicht


TEL = V((-1.44, 1.35, 1.42))


def b07(W, t, u, T):
    """Der Schaffner reißt den roten Hörer von der Wand"""
    W.licht(an=1, mond=1); I = W.fig["ich"]; I.zeig(True); a = ruck(t, .10, .22); b = st(t, .28, .55); h = V((-1.40, 1.42, 1.42)).lerp(V((-1.07, 1.62, 1.55)), b); io = V((-.80, 1.55, 0))
    I.pose(ort=io, dreh=-78, lehn=8, kopf=(0, -14, -6 * b), schau=(-1.45, 1.1, 1.45), gesicht=dict(ANGST, wut=-.5, mund=dict(o=.006 + .006 * laut(T), b=.024)), hand_l=((-1.34, 1.20, 1.40 + .02 * math.sin(T * 30)), (-1, -.1, .1), (0, 0, -1), "zeig" if "zeig" in I.formen else "faust"), hand_r=(V((-.95, 1.75, 1.2)).lerp(h, a), (-.6, .3, .7), (.2, -.9, .3), "greif"))
    if a > .8: p = an_hand(I, -1, (.0, -.030, -.050)); W.R["hoerer"].matrix_world = Matrix.Translation(p) @ rot(12 * b, 18, -60)
    schnur(W); B.kamera(V(mi((-1.30, .48, 1.70), (-1.24, .58, 1.66), u)), (-1.00, 1.52, 1.46), 25, -4); fuell(W, (-.9, .5, 1.95), (-1.0, 1.5, 1.4), 9, "#ffd8a8", .4); return dict(WARM, unscharf=.3, scharf=1.0, kraft=1.5)


def b08(W, t, u, T):
    """Seine Hand schlägt den Hörer zurück auf die Gabel"""
    W.licht(an=1, mond=1); F, I = W.fig["er"], W.fig["ich"]; F.zeig(True); I.zeig(True); a = ruck(t, .16, .10); h = V((-1.12, 1.52, 1.64)).lerp(V((-1.36, 1.41, 1.45)), a); st_ = .02 * math.exp(-max(0, t - .26) / .08) * math.sin(T * 60) * (t > .26)
    I.pose(ort=(-.92, 2.02, 0), dreh=-46, lehn=-2, kopf=(0, -8, 0), schau=(-.75, 1.2, 1.6), gesicht=dict(ANGST, mund=dict(o=.010 * a + .003, b=.022)), hand_r=((-1.18, 1.72, 1.55), (-.3, -.6, .6), (0, -1, 0), "offen"), hand_l=((-.60, 1.80, 1.30), (0, -.3, 1), (0, -1, 0), "offen"))
    F.pose(ort=(-.66, 1.12, 0), dreh=-128 + 12 * a, lehn=12 + 8 * a, kopf_zu=(*I.weltkopf(0, -.1, 0), .85), gesicht=dict(WUT, mund=dict(o=.018, b=.030, zahn=True)), hand_r=(h, (-.95, .1, -.1), (.1, .1, -1), "greif"), hand_l=((-.45, 1.42, 1.18), (-.4, .7, .4), (-1, 0, 0), "faust"))
    p = V((-1.10, 1.52, 1.60)).lerp(V((-1.44 + .0, 1.42, 1.42)), a); W.R["hoerer"].matrix_world = Matrix.Translation(p + V((st_, 0, st_))) @ rot(25 * (1 - a), 25 * (1 - a), 90 - 40 * (1 - a)); schnur(W)
    B.kamera(V((-.10, 1.98, 1.66)) + zitter(T, .012) * a, (-1.12, 1.46, 1.46), 26, -5); fuell(W, (-.2, 1.5, 2.0), (-1.1, 1.4, 1.4), 11, "#ffcf98", .4); return dict(WARM, unscharf=.25, scharf=1.1, kraft=1.55)


def b09(W, t, u, T):
    """Gesicht an Gesicht, er brüllt"""
    W.licht(an=.8, mond=1); F = W.fig["er"]; F.zeig(True); m = ruck(t, wt("l07", 5, sonst=9.) - T + t - .03, .12) if ZEIT else st(u, .7, .8); F.pose(ort=(-.15, 1.70, 0), dreh=0, lehn=20, kopf=(-15 - 5 * m, 5 * math.sin(T * 9), 6 * m), kopf_ort=(.02 * m, .052 + .022 * m, .004), gesicht=dict(WUT, wut=.95 - .5 * m, braue=.1 + .8 * m, lid=.06, mund=sprich(T, .042, .031)), hand_r=((-.46, 1.22, 1.28), (-.1, -.5, .8), (.8, -.3, .2), "zeig"), hand_l=((.22, 1.45, 1.08), (-.3, -.6, .5), (-1, 0, 0), "faust"))
    k = F.weltkopf(0, 0, 0); B.kamera(V((k.x + .10, k.y - mi(.62, .50, u), k.z - .02)) + zitter(T, .007), (k.x - .005, k.y, k.z - .100), 24, 7 * math.sin(t * 4 + 1)); fuell(W, (-.6, .9, 1.35), k, 7, "#ff9a5a", .3); fuell(W, (.6, 1.2, 2.0), k, 7, "#8a9aff", .3); return dict(ROT, unscharf=.5, scharf=.55, kraft=1.55)


def b10(W, t, u, T):
    """Er stürmt los und zerrt den Schaffner mit"""
    W.licht(an=1, mond=1); F, I = W.fig["er"], W.fig["ich"]; y = 1.6 - 4.6 * t; W.R["tuer_v"].location.x = .80 * ruck(t, .05, .2); rennt(F, (0, y, 0), T, 2.0, 0, 20); h = an_hand(F, 1, (0, 0, 0)); rennt(I, (.10, y + .95, 0), T + .2, 2.0, 0, 14, gesicht=dict(ANGST)); Z.bild_neu(W.R["led_v"], "led_8")
    B.kamera(kam_beben((-.32, y + 2.35, 1.62), T, .02), (.05, y - .6, 1.20), 25, -4); return dict(WARM, kraft=1.5, unscharf=.15, scharf=2.6)


# ------------------------------------------------------------------ Wagen
def _glanz(W, an): zeig(an, *[o for o in W.R["tuer_v"].children if "_glanz" in o.name])          # Spiegelstriche im Türglas; ganz nah sehen sie wie Stäbe aus


def _wagen(W, T, art="frei", gegen=0, led="led_7"): Z.welt_an(W, T, art, gegen); _glanz(W, True); bild_neu(W.R["led_v"], led); bild_neu(W.R["led_h"], led)


def _tunnel(W, T, led="led_2", seite=1.5, rot_=.9, gegen=0):
    """Fahrt im Tunnel: Wagenlicht aus, Notlicht rot, Lampen wischen vorbei"""
    _wagen(W, T, "tunnel", gegen, led=led); leuchten(W, .012); B.welt("#5a58a8", .42); tunnellicht(W, T, seite, rot_)


def w01(W, t, u, T):
    """Sie rennen der Kamera entgegen"""
    _wagen(W, T, led="led_7"); W.licht(an=1, mond=1, naechster=1); y = 11.6 - 4.8 * t; rennt(W.fig["er"], (-.14, y, 0), T, 1.9, 0, 19, gesicht=dict(WUT, wut=.5, mund=dict(o=.012, b=.027, zahn=True)), schau=(0, y - 3, 1.5)); rennt(W.fig["ich"], (.25, y + .85, 0), T + .23, 1.95, 0, 15, gesicht=dict(ANGST, mund=dict(o=.014, b=.022)), schau=(0, y - 2, 1.5))
    B.kamera(kam_beben((.02, y - 1.95, 1.02), T, .022), (.04, y + .2, 1.20), 25, 4 * math.sin(T * 6)); fuell(W, (.0, y - 1.4, 2.0), (0, y, 1.3), 18, "#ffe0b8", .6); return dict(LILA, kraft=1.5, unscharf=.18, scharf=2.0)


def w02(W, t, u, T):
    """von hinten: LOKFÜHRER auf dem Rücken, Tür um Tür voraus"""
    _wagen(W, T, led="led_6"); W.licht(an=1, mond=1, naechster=1.3, vorraum=1.4); y = 9.2 - 4.8 * t; rennt(W.fig["er"], (-.12, y, 0), T, 1.9, 0, 18); rennt(W.fig["ich"], (.16, y + 1.05, 0), T + .23, 1.95, 0, 15); W.R["tuer_v"].matrix_world = Matrix.Translation((.80, 0, 0))
    B.kamera(kam_beben((-.30, y + 2.5, 1.72), T, .02), (.02, y - 2.4, 1.18), 24, -3 * math.sin(T * 6)); fuell(W, (0, y + 1.6, 2.1), (0, y, 1.2), 13, "#ffe0b8", .6); return dict(LILA, kraft=1.5, unscharf=.10, scharf=2.6)


def w03(W, t, u, T):
    """Koffer fliegen nach links und rechts"""
    _wagen(W, T, led="led_5"); W.licht(an=1, mond=1); R = W.R; v = 3.9; y = 8.6 - v * t; rennt(W.fig["er"], (0, y, 0), T, 1.9, 0, 21, arme=0, gesicht=dict(WUT, mund=dict(o=.018, b=.030, zahn=True)), hand_l=((.42, y - .55, 1.15 + .15 * math.sin(T * 14)), (.5, -.8, .2), (.4, -.8, 0), "offen"), hand_r=((-.42, y - .55, 1.15 - .15 * math.sin(T * 14)), (-.5, -.8, .2), (-.4, -.8, 0), "offen")); rennt(W.fig["ich"], (.20, y + 1.1, 0), T + .23, 1.95, 0, 14, gesicht=dict(ANGST))
    for i, (x, ys, z, vx, dr) in enumerate(((-.16, 7.75, .34, -1.75, (200, 160, 90)), (.17, 7.0, .29, 1.85, (-180, 220, -120)), (-.10, 6.2, .32, -1.6, (260, -140, 160)), (.14, 5.45, .30, 1.7, (-240, 190, 150)), (-.12, 4.7, .26, -1.7, (180, -240, 100)))): q = max(0., t - (8.6 - .45 - ys) / v); flug(R["koffer"][i], (x, ys, z), (vx, -1.7, 3.5) if q else (0, 0, 0), q, dr if q else (0, 0, 0), 6.4 if q else 0, .16)
    flug(R["tasche"], (.35, 8.0, 1.5), (-.7, -2.6, 1.9), t, (200, 300, 0), 5.5, .1); B.kamera(kam_beben((-.06, y - 2.55, .74), T, .018), (.0, y - .2, 1.10), 23, 6); fuell(W, (.0, y - 1.6, 2.0), (0, y - .3, 1.0), 20, "#ffe0b8", .7); return dict(LILA, kraft=1.5, unscharf=.10, scharf=2.4)


def w04(W, t, u, T):
    """Fahrgäste schreien, während die beiden vorbeistürmen"""
    _wagen(W, T, led="led_5"); W.licht(an=1, mond=1); O, A, K = W.fig["oma"], W.fig["anzug"], W.fig["teen"]; y0 = 1.62 + Z.ABT * 4
    for f, x, y, ph, m in ((O, -.735, y0, 0., .031), (K, -.735, y0 + Z.ABT, 2.2, .033), (A, .735, y0 + Z.ABT, 1.3, .034)):
        f.zeig(True); w = math.sin(T * 26 + ph); f.pose(ort=(x, y - .02, 0), hueft=.52, lehn=-7 + 2 * w, dreh=12 if x < 0 else -12, kopf=(-6, 5 * w, 4 * w), schau=(.1, y0 - 1.5, 1.4), gesicht=dict(ANGST, pupille=.5, mund=dict(o=m + .005 * w, b=.027, zahn=True, zunge=True)), hand_l=((x + .25, y - .26, 1.42 + .02 * w), (-.2, -.1, 1), (-.7, -.6, 0), "offen"), hand_r=((x - .23, y - .26, 1.42 - .02 * w), (.2, -.1, 1), (.7, -.6, 0), "offen"))
    for i, o in enumerate(W.R["papier"]): flug(o, (-.5 + .2 * i, y0 + .3 + .35 * (i % 3), 1.1), (.3 * math.sin(i * 2.), -.25 + .2 * (i % 3), 1.7 + .3 * (i % 2)), t * .8 + .1, (160 * (i % 3 + 1), 120, 60 * i), 3.0, .05) if i < 5 else None
    rennt(W.fig["er"], (.12, y0 + 1.5 - 4.4 * t, 0), T, 1.95, 0, 18, gesicht=dict(WUT)); rennt(W.fig["ich"], (.20, y0 + 2.7 - 4.4 * t, 0), T + .2, 1.95, 0, 15, gesicht=dict(ANGST)); B.kamera(kam_beben((mi(.42, .34, u), y0 - 1.62, 1.50), T, .010), (-.32, y0 + .4, 1.24), 24, -5); fuell(W, (.0, y0 - 1.3, 2.0), (-.5, y0, 1.3), 18, "#ffe0b8", .6); return dict(LILA, kraft=1.5, unscharf=.12, scharf=1.8)


def w05(W, t, u, T):
    """im Übergang: Der Boden tanzt, beide taumeln gegen den Faltenbalg"""
    _wagen(W, T, led="led_4"); W.licht(vorraum=2.6, an=1., mond=.5); R = W.R; s = math.sin(t * 5.2 + .4); r = math.sin(T * 31) * .012
    for i, p in enumerate(R["platten"]): p.location.x = (.10 if i else -.10) * s; p.location.z = .01 * math.sin(T * 23 + i)
    y = -.95 - .55 * t; F, I = W.fig["er"], W.fig["ich"]; F.zeig(True); I.zeig(True); x = -.10 + .14 * s; F.pose(ort=(x * .6 - .12, y, 0), dreh=8 * s, lehn=14, seit=10 * s, drall=12 * s, kopf=(-8, 0, -9 * s), gesicht=dict(WUT, wut=.4, mund=dict(o=.014, b=.028, zahn=True)), hand_l=((.52, y - .22, 1.42), (.6, -.2, .7), (1, 0, 0), "offen"), hand_r=((-.66, y - .15, 1.30), (-.6, -.2, .7), (-1, 0, 0), "offen"), fuss_l=(.12, y - .10, 0), fuss_r=(-.30, y + .16, .05 * max(0, s)), ellbogen=(1, .2, -.6))
    I.pose(ort=(.30 - .10 * s, y + .80, 0), dreh=-10 * s, lehn=18, seit=-12 * s, kopf=(-10, 0, 10 * s), gesicht=dict(ANGST, mund=dict(o=.024, b=.024, zahn=True)), hand_l=((.62, y + .40, 1.38), (.6, -.4, .6), (1, 0, 0), "offen"), hand_r=((-.10, y + .42, 1.22), (-.6, -.4, .6), (-1, 0, 0), "offen"), fuss_l=(.42, y + .95, 0), fuss_r=(.10, y + .62, .08))
    B.kamera(V((.05 * s, y - 1.42, 1.22)) + V((0, 0, r)), (.03, y + .3, 1.24), 23, 11 * s); fuell(W, (0, y - 1.0, 2.0), (0, y, 1.3), 16, "#ffe8d0", .5); return dict(LILA, kraft=1.5, unscharf=.12, scharf=1.4)


def w06(W, t, u, T):
    """Der Getränkewagen steht mitten im Gang, sie kommen angerannt"""
    _wagen(W, T, led="led_3"); W.licht(an=1, mond=1); R = W.R; G = R["getraenke"]; zeig(True, G); wa = .012 * math.sin(T * 19); G.matrix_world = Matrix.Translation((-.12 + wa, 3.7, 0)) @ rot(0, 0, 10); y = 9.4 - 2.55 * t; a = st(t, .7, 1.0)
    rennt(W.fig["er"], (-.02, y, 0), T, 1.9, 0, 18, gesicht=dict(lid=0, lid_u=0, braue=.8 * a, wut=.3, mund=dict(o=.012, b=.026)), schau=(0, 3.7, .9)); rennt(W.fig["ich"], (.26, y + .8, 0), T + .23, 1.95, 0, 15, gesicht=dict(ANGST, mund=dict(o=.022, b=.024)), schau=(0, 3.7, .9))
    B.kamera(V(mi((.36, 1.95, 1.42), (.28, 2.25, 1.34), st(u))) + V((0, 0, wa * .5)), (.02, 5.2, 1.12), 27, -4); fuell(W, (.2, 2.6, 2.1), (0, 3.7, .9), 12, "#ffe0b8", .6); fuell(W, (.0, y - 1.3, 2.05), (0, y, 1.4), 20, "#ffe0b8", .6); return dict(LILA, kraft=1.5, unscharf=.10, scharf=2.6)


def w07(W, t, u, T):
    """Er springt in Zeitlupe drüber, Flaschen fliegen"""
    _wagen(W, T, led="led_3"); W.licht(an=1, mond=1); R = W.R; G = R["getraenke"]; zeig(True, G); F, I = W.fig["er"], W.fig["ich"]; p = u; y = mi(4.7, 2.35, p); z = .05 + .52 * (1 - (2 * p - 1) ** 2); G.matrix_world = Matrix.Translation((.02 * math.sin(T * 40), 3.55, 0)) @ rot(4 * math.sin(T * 26), 0, 8); o = V((0, y, z))
    F.zeig(True); F.pose(ort=o, hueft=.80, lehn=13, kopf=(10, 0, 0), schau=(-.15, y - 1.6, .8), gesicht=dict(WUT, wut=.6, mund=dict(o=.018, b=.030, zahn=True)), hand_l=(o + V((.55, -.16, 1.30)), (.8, -.3, .3), (0, -.4, -1), "offen"), hand_r=(o + V((-.55, -.04, 1.38)), (-.8, -.2, .4), (0, -.4, -1), "offen"), fuss_l=o + V((.24, -.50, .50)), fuss_r=o + V((-.22, .16, .52)), knie=(.4, -1, .6), ellbogen=(1, .2, -.4))
    rennt(I, (.10, mi(7.4, 5.0, u), 0), T, 1.8, 0, 6, gesicht=dict(ANGST, mund=dict(o=.028, b=.024, zahn=True)))
    for i, q in enumerate(R["dosen"]): flug(q, (-.12 + .06 * i, 3.4 + .08 * i, 1.12), ((i - 2) * .42, -.7 - .2 * (i % 3), 1.5 + .3 * (i % 2)), max(0, u - .30) * 1.15, (300, 200 * i, 0), 4., .05)
    B.kamera((-.24, 1.00, .74), (.02, mi(3.6, 3.0, u), mi(1.32, 1.42, u)), 22, 6); fuell(W, (.0, 1.5, .7), (0, 3.2, 1.6), 20, "#ffd8b0", .6); return dict(LILA, kraft=1.5, unscharf=.10, scharf=2.2)


def w08(W, t, u, T):
    """Der Schaffner ruft im Laufen: Der bremst doch von allein!"""
    _wagen(W, T, led="led_2"); W.licht(an=1, mond=1); y = 11.4 - 4.2 * t; I = rennt(W.fig["ich"], (.0, y, 0), T, 1.95, 0, 13, gesicht=dict(lid=0, lid_u=.05, braue=.8, wut=-.2, mund=sprich(T, .036, .028)), schau=(-.25, y - 1.6, 1.6)); k = I.weltkopf(0, 0, 0)
    B.kamera(V((k.x + .30, k.y - .98, k.z - .06)) + V((0, 0, .02 * math.sin(T * 24))), (k.x - .02, k.y, k.z - .08), 27, 5 * math.sin(T * 6)); fuell(W, (k.x + .3, k.y - .8, 2.1), k, 9, "#ffe0b8", .5); return dict(LILA, kraft=1.5, unscharf=.45, scharf=.98)


def w09(W, t, u, T):
    """Die Anzeige bleibt auf 200: Der Zug bremst nicht"""
    _wagen(W, T, led="led_200"); W.licht(an=1, mond=1, naechster=1.2, vorraum=1.4); y = 1.75 - 3.5 * t; rennt(W.fig["er"], (-.08, y, 0), T, 1.9, 0, 18); rennt(W.fig["ich"], (.12, y + 1.0, 0), T + .23, 1.95, 0, 14); B.kamera(V(mi((.07, 4.35, 1.93), (.04, 3.30, 1.90), st(u))), (0, 0, mi(1.66, 1.84, u)), 29, 3); fuell(W, (0, 1.4, 1.0), (0, 0, 2.0), 7, "#ffb060", .4); return dict(LILA, kraft=1.5, schein=[Z.hof((0, .1, 2.15), .75, "#ffa52e", .30)])


def w10(W, t, u, T):
    """Er dreht sich in der Tür um: Und? Bremst er?"""
    _wagen(W, T, led="led_200"); W.licht(an=.55, mond=1, vorraum=.5); F = W.fig["er"]; F.zeig(True); a = ruck(t, .0, .20); F.pose(ort=(.0, .62, 0), dreh=mi(60, 176, a), lehn=10, kopf=(3, 0, -7), gesicht=dict(KALT, lid=.12, lid_u=.22, wut=.5, blick=(0, .1), mund=sprich(T, .024, .029, k=.004)), hand_l=((-.44, .28, 1.52), (-.2, -.4, .8), (-1, 0, 0), "greif"), hand_r=((.44, .28, 1.44), (.2, -.4, .8), (1, 0, 0), "greif"), ellbogen=(1, .1, -.6)); k = F.weltkopf(0, 0, 0)
    B.kamera(V((.10, mi(1.86, 1.62, u), 1.50)) + zitter(T, .006), (k.x, k.y, k.z - .06), 27, -6); fuell(W, (.7, 1.6, 1.1), k, 6, "#ff9a5a", .3); fuell(W, (-.7, 1.2, 2.0), k, 5, "#7a8aff", .3); return dict(LILA, kraft=1.5, vig=.8, unscharf=.35, scharf=1.1)


def w11(W, t, u, T):
    """Im Tunnel fällt das Licht aus"""
    f = 1. if t < .14 else .0 if t < .24 else .75 if t < .32 else .0 if t < .42 else .35 if t < .46 else 0.; _tunnel(W, T, "led_2", 1.7, .9); leuchten(W, max(.012, f)); y = 9.4 - 3.4 * t; rennt(W.fig["er"], (-.12, y, 0), T, 1.8, 0, 17, gesicht=dict(lid=0, lid_u=.05, wut=.3, braue=.3, mund=dict(o=.010, b=.026)), schau=(.1, y - 2, 1.5)); rennt(W.fig["ich"], (.25, y + .8, 0), T + .23, 1.9, 0, 12, gesicht=dict(ANGST, mund=dict(o=.020, b=.022)), schau=(1.4, y, 1.5))
    if f > .1:
        for o, e in W.L["an"]: o.hide_render = False; o.data.energy = e * f
    s = max(0., math.sin(T * 13.)) ** 2; fuell(W, (1.2, y - .9, 1.9), (0, y, 1.4), 7 + 18 * s, "#ffc27a", .4); B.kamera(kam_beben((.10, y - 1.75, 1.18), T, .02), (.04, y + .3, 1.22), 25, 5 * math.sin(T * 6)); return dict(TUNNEL, kraft=1.6)


BR = V((1.46, .47, 1.46))


def _frau(W, t, T, h, form="kralle", **k):
    F = W.fig["frau"]; F.zeig(True); q = dict(ort=(.95, 1.08, 0), dreh=44, lehn=11, schau=(1.46, .47, 1.44), gesicht=dict(ANGST, mund=dict(o=.012, b=.022)), hand_r=(h, (.70, -.62, .12), (-.1, -.2, -1), form), hand_l=((1.20, .98, 1.12), (.3, -.5, .8), (.6, -.6, 0), "offen")); q.update(k); F.pose(**q); return F


def w12(W, t, u, T):
    """Eine Frau greift nach der Notbremse"""
    _tunnel(W, T); a = st(t, .10, .95); h = V((.92, .72, 1.18)).lerp(BR + V((-.100, .045, .020)), a) + zitter(T, .010); _frau(W, t, T, h)
    B.kamera(V(mi((-.62, .12, 1.58), (-.44, .16, 1.55), u)), (.98, .66, 1.40), 24, -3); fuell(W, (.2, .15, 2.0), (1.2, .7, 1.4), 15, "#ffb080", .4); fuell(W, (.3, 1.9, 1.8), (.95, 1.0, 1.5), 9, "#8a9aff", .4); return dict(TUNNEL, kraft=1.6, unscharf=.15, scharf=1.7)


def w13(W, t, u, T):
    """Nahaufnahme am Griff: sie will ziehen, seine Hand packt ihr Handgelenk und reißt es weg; sie greift noch einmal hin, er zieht sie ganz weg"""
    _tunnel(W, T); z = lambda k: wt("l16", k); a = ruck(T, z(6) - .10, .17); b = ruck(T, z(8) - .02, .17); c = st(T, z(9), z(11) + .06) * (1 - ruck(T, z(12) - .05, .10)); d = ruck(T, z(12) - .05, .15); g = BR + V((-.100, .045, .020))
    h = g.lerp(V((1.20, .735, 1.455)), b).lerp(g, .50 * c).lerp(V((1.13, .765, 1.375)), d) + zitter(T, .004 + .010 * max(a - b, c)); W.R["griff"].rotation_euler = (0, -math.radians(16 * st(t, .0, .16) * (1 - ruck(T, z(8) - .02, .05))), 0)
    _frau(W, t, T, h, "offen" if b > .1 else "kralle", ort=(.93, 1.06, 0), lehn=11 - 4 * b)
    F = W.fig["er"]; F.zeig(True); hg = V((.92, .72, 1.12)).lerp(h + V((-.075, .062, -.045)), a); F.aermel_lang = .012; F.pose(ort=(.72, 1.05, 0), dreh=62, lehn=12, schau=(1.4, .5, 1.5), gesicht=dict(WUT), hand_r=(hg, mi((.7, -.5, .3), (.50, -.45, .74), a), (.72, -.10, -.35), "greif"), hand_l=((.50, 1.42, 1.05), (.6, -.3, .3), (1, 0, 0), "faust")); F.aermel_lang = AERMEL
    B.kamera(V((mi(.52, .57, u), .60, 1.47)) + zitter(T, .012) * max(a - b, c, d * (1 - d) * 4), (1.46, .605, 1.375), 27, 5); fuell(W, (.45, .30, 1.95), (1.3, .60, 1.45), 9, "#ffb080", .3); fuell(W, (.60, 1.0, 1.0), (1.3, .6, 1.4), 3, "#8a9aff", .3); return dict(TUNNEL, kraft=1.55, unscharf=.10, scharf=.85)


def w14(W, t, u, T):
    """sein Gesicht im vorbeiwischenden Tunnellicht"""
    _tunnel(W, T, seite=.5, rot_=.8); F = W.fig["er"]; F.zeig(True); F.pose(ort=(.05, 5.0, 0), dreh=0, lehn=20, kopf=(-15, 4 * math.sin(T * 11), 5), kopf_ort=(.015, .052, .004), gesicht=dict(WUT, lid=.02, mund=sprich(T, .040, .031)), hand_r=((-.34, 4.45, 1.36), (0, -.7, .6), (.3, -.7, 0), "zeig")); k = F.weltkopf(0, 0, 0); s = math.sin(T * 14.)
    B.kamera(V((k.x - .10, k.y - mi(.60, .46, u), k.z - .06)) + zitter(T, .008), (k.x + .005, k.y, k.z - .10), 24, -7); fuell(W, (k.x + .8 * s, k.y - .35, k.z + .25), k, 5 + 4 * abs(s), "#ffc27a", .2); fuell(W, (k.x - .3, k.y - .4, k.z - .7), k, 4, "#ff3a20", .3); return dict(TUNNEL, kraft=1.6, unscharf=.45, scharf=.55, vig=.85)


def w15(W, t, u, T):
    """Füße donnern dicht an der Kamera vorbei"""
    _tunnel(W, T, seite=1.8, rot_=1.6); y = 8.5 - 4.2 * t; rennt(W.fig["er"], (-.14, y, 0), T, 1.9, 0, 18, weit=1.1); rennt(W.fig["ich"], (.18, y + .95, 0), T + .23, 1.95, 0, 15, weit=1.1); B.kamera(V((.04, mi(4.9, 4.5, u), .17)) + V((0, 0, .012 * math.sin(T * 24))), (.0, 7.2, .62), 22, -7); fuell(W, (.3, 4.9, .7), (0, 6.2, .4), 14, "#ffb070", .5); fuell(W, (0, y + 1.4, 1.9), (0, y, .6), 12, "#ff4a3a", .5); return dict(TUNNEL, kraft=1.6)


def w16(W, t, u, T):
    """Die Tür klemmt: durch die Scheibe gesehen, beide zerren daran"""
    _tunnel(W, T, "led_1", 1.5, 1.); _glanz(W, False); R = W.R; z = .012 * math.sin(T * 34); R["tuer_v"].matrix_world = Matrix.Translation((z, 0, 0)); F, I = W.fig["er"], W.fig["ich"]; F.zeig(True); I.zeig(True); g = V((.33 + z, .06, .98)); zug = 6 * math.sin(T * 17)
    F.pose(ort=(-.20, .52, 0), dreh=20, lehn=-3 + zug * .5, seit=-3, kopf=(2, 0, 6), gesicht=dict(WUT, wut=.6, mund=dict(o=.018, b=.031, zahn=True)), hand_l=(g + V((-.04, .02, .08)), (.7, -.7, 0), (.2, -.2, -1), "greif"), hand_r=((-.31, .07, 1.62), (.1, -.3, .9), (0, -1, 0), "offen")); s = max(0., math.sin(T * 13)) ** 2
    I.pose(ort=(.27, .80, 0), dreh=-8, lehn=9, kopf=(-2, 0, -5), gesicht=dict(ANGST, mund=dict(o=.022, b=.026, zahn=True)), hand_l=((.34, .075 + .14 * s, 1.72), (0, -.6, .7), (0, -1, 0), "faust"), hand_r=(g + V((.0, .03, -.06)), (.6, -.7, 0), (.2, -.2, -1), "greif"))
    B.kamera(V((-.02, -1.18, 1.52)) + zitter(T, .006), (.01, .4, 1.50), 27, 4 * math.sin(t * 6)); fuell(W, (-.4, -.9, 1.9), (0, .5, 1.5), 12, "#c8d0ff", .4); fuell(W, (.1, .10, 2.05), (.05, .6, 1.5), 10, "#ff8a5a", .3); return dict(TUNNEL, kraft=1.6, unscharf=.10, scharf=1.7)


def w17(W, t, u, T):
    """Er tritt die Tür auf, sie kracht der Kamera entgegen"""
    _tunnel(W, T, "led_1", 1.5, 1.); _glanz(W, False); R = W.R; I, F = W.fig["ich"], W.fig["er"]; F.zeig(True); I.zeig(True); hol = st(t, .02, .22); tr = ruck(t, .26, .10); auf = ruck(t, .32, .22); f = V((-.10, .85, 0)).lerp(V((.0, .78, .55)), hol).lerp(V((.03, -.34, 1.02)), tr)
    R["tuer_v"].matrix_world = Matrix.Translation((.42, 0, 0)) @ Matrix.Rotation(math.radians(100 * auf + 6 * math.sin(T * 30) * math.exp(-max(0, t - .5) / .12) * (t > .5)), 4, "Z") @ Matrix.Translation((-.42, 0, 0))
    I.pose(ort=(.06, .74 - .12 * tr, 0), dreh=0, lehn=-15 * tr - 4, kopf=(12 * tr, 0, 0), gesicht=dict(WUT, wut=.7, mund=dict(o=.028, b=.031, zahn=True, zunge=True)), fuss_r=f, knie=(0, -1, .7), hand_l=((.46, .66, 1.15), (.5, -.3, .5), (0, -1, 0), "faust"), hand_r=((-.42, .60, 1.20), (-.5, -.3, .5), (0, -1, 0), "faust")); F.pose(ort=(-.36, 1.30, 0), dreh=10, lehn=4, gesicht=dict(KALT, lid=.1))
    B.kamera(V((-.22, -1.36, .86)) + zitter(T, .02) * tr, (.03, .45, 1.24), 24, -6); fuell(W, (-.5, -.9, 1.8), (0, .5, 1.2), 24, "#ffe6d0", .4); fuell(W, (0, 1.9, 2.0), (0, .8, 1.3), 12, "#ff6a3a", .4); return dict(TUNNEL, kraft=1.6)


def _blitz(T): return .50 + .85 * (.5 + .5 * math.sin(T * 15.)) ** 1.4                              # Wagen für Wagen zieht das Licht des Gegenzugs vorbei, 2,4 mal je Sekunde: kein Stroboskop


def w18(W, t, u, T):
    """Licht wächst im Fenster, der Schaffner fährt herum"""
    _tunnel(W, T, "led_1", .8, .8); I = W.fig["ich"]; I.zeig(True); a = ruck(t, .22, .22); e = u ** 2; I.pose(ort=(-.10, 3.6, 0), dreh=mi(-12, 40, a), lehn=6, kopf=(0, 12 * a, 0), gesicht=dict(ANGST, lid=.0 + .30 * e, mund=dict(o=.006 + .020 * a, b=.023)), hand_l=((.34, 3.30, 1.34 + .22 * e), (.1, -.2, 1), (.9, -.2, 0), "offen")); k = I.weltkopf(0, 0, 0)
    B.kamera(V((k.x + .34, k.y - .78, k.z - .02)) + zitter(T, .005), (k.x + .05, k.y, k.z - .06), 26, 4); fuell(W, (1.4, k.y - 1.0 + .8 * u, 1.6), k, 9 + 60 * e, "#fff0c0", .5); fuell(W, (k.x - .6, k.y - .7, k.z + .3), k, 4, "#ff6a4a", .3); return dict(TUNNEL, kraft=1.6, unscharf=.35, scharf=.85)


def w19(W, t, u, T):
    """Der Gegenzug donnert vorbei, es wirft beide gegen die Sitze"""
    _tunnel(W, T, "led_1", .3, .6, 1); b = _blitz(T); a = ruck(t, .04, .20); w = zitter(T, .035); F, I = W.fig["er"], W.fig["ich"]; F.zeig(True); I.zeig(True)
    I.pose(ort=(.24 - .12 * a, 4.42, 0), dreh=34, lehn=-3 - 6 * a, seit=-8 * a, kopf=(-6, 12, 6 * a), gesicht=dict(ANGST, lid=.20, mund=dict(o=.032, b=.027, zahn=True, zunge=True)), hand_l=(V((.50, 4.02, 1.50)) + w * .5, (-.3, -.2, 1), (1, -.2, 0), "offen"), hand_r=((-.34, 4.16, 1.10), (-.6, -.4, 0), (0, 0, -1), "greif")); F.pose(ort=(.38 - .12 * a, 5.25, 0), dreh=24, lehn=6, seit=-7 * a, kopf=(-4, 18, 6 * a), gesicht=dict(WUT, wut=.4, lid=.3, mund=dict(o=.012, b=.030, zahn=True)), hand_l=(V((.44, 4.9, 1.58)) + w * .5, (-.3, -.2, 1), (1, -.2, 0), "offen"), hand_r=((-.48, 5.1, 1.1), (-.6, -.4, 0), (0, 0, -1), "greif"))
    o, e = W.L["gegen"][0]; o.hide_render = False; o.data.energy = e * (.35 + .8 * b); [flug(o, (.9, 3.9 + .5 * i, 1.0), (-.8 - .2 * (i % 3), -.4 + .4 * (i % 3), 1.6), t * .8, (200, 140 * i, 90), 3., .05) for i, o in enumerate(W.R["papier"][:4])]
    B.kamera(V((-.52, 2.95, 1.55)) + zitter(T, .018), (.38, 4.62, 1.42), 21, 6 + 3 * math.sin(T * 9)); fuell(W, (1.2, 3.5, 1.7), (0, 4.5, 1.5), 16 + 34 * b, "#fff0c0", .5); fuell(W, (-.4, 3.3, 2.0), (0, 4.6, 1.4), 7, "#8a8aff", .4); return dict(schatten=(.16, .06, .34), kraft=1.5 + .4 * b, glanz=.30, vig=.5)


# ------------------------------------------------------------------ Vorraum und Führerstand
def _bund(W, p, dreh=(0, 0, 0)): zeig(True, W.R["bund"]); W.R["bund"].matrix_world = Matrix.Translation(p) @ rot(*dreh) @ Matrix.Diagonal((1.75, 1.75, 1.75, 1))


def k01(W, t, u, T):
    """Beide kommen vor der Tür zum Führerstand zum Stehen"""
    W.licht(an=.9, **{"not": .8}); F, I = W.fig["er"], W.fig["ich"]; F.zeig(True); I.zeig(True); a = ruck(t, .0, .45); y = mi(2.3, .92, a); at = .012 * math.sin(T * 11)
    if a < .97: rennt(F, (-.42, y, 0), T, 1.9, 0, 10); rennt(I, (.36, y + .30, 0), T + .2, 1.9, 0, 8)
    else: F.pose(ort=(-.42, .92, 0), dreh=-8, lehn=7, atem=at, kopf=(0, 10, 0)); I.pose(ort=(.36, 1.22, 0), dreh=8, lehn=13, atem=at, hand_l=((.42, .98, .72), (0, -.2, -1), (0, -1, 0), "greif"))
    B.kamera(V(mi((.10, 3.15, 1.62), (.05, 2.75, 1.60), st(u))), (-.02, 0, 1.38), 27, -2); fuell(W, (0, 1.6, 2.1), (0, 0, 1.5), 14, "#ffd8a8", .5); return dict(ROT, kraft=1.5, unscharf=.12, scharf=2.4)


def k02(W, t, u, T):
    """Dein Schlüssel! Los, mach auf!"""
    W.licht(an=.8, **{"not": 1.}); F = W.fig["er"]; F.zeig(True); a = ruck(t, .0, .14); s = .02 * math.sin(T * 15); F.pose(ort=(-.16, .62, 0), dreh=176, lehn=13, kopf=(-4, 0, 5), gesicht=dict(WUT, lid=.05, mund=sprich(T, .038, .030)), hand_l=((-.42, 1.12, 1.18), (-.2, .4, .5), (0, .2, 1), "faust"), hand_r=(V((.10, mi(1.0, 1.34, a), 1.28 + s)), (.05, 1, .05), (0, .1, 1), "offen")); k = F.weltkopf(0, 0, 0)
    B.kamera(V((.16, mi(2.02, 1.86, u), 1.58)) + zitter(T, .005), (k.x + .05, k.y, k.z - .10), 25, 5); fuell(W, (.7, 1.8, 1.2), k, 7, "#ff8a4a", .3); fuell(W, (-.8, 1.5, 2.0), k, 7, "#ffe0b8", .3); return dict(ROT, kraft=1.55, unscharf=.25, scharf=1.1)


SCHL = V((-.29, .045, .945))


def k03(W, t, u, T):
    """Die Hand des Schaffners zittert vor dem Schloss"""
    W.licht(an=1., **{"not": .8}); I = W.fig["ich"]; I.zeig(True); z = zitter(T, .030, .8); h = V((-.24, .235, .985)) + z; I.pose(ort=(-.05, .74, 0), dreh=14, lehn=15, kopf=(20, 10, 0), gesicht=dict(ANGST, blick=(0, -.7)), hand_r=(h, (-.25, -.95, -.12), (.8, 0, -.5), "greif"), hand_l=(h + V((.10, .10, .02)), (-.7, -.5, 0), (-.4, .4, -.8), "greif")); p = an_hand(I, -1, (.012, -.030, -.092)); _bund(W, p + V((0, -.005, 0)), (72 + 200 * z.x, 0, 12 + 300 * z.y))
    B.kamera(V(mi((-.74, .56, 1.12), (-.66, .52, 1.09), u)), (-.25, .10, .965), 34, 4); fuell(W, (-.9, .8, 1.7), (-.2, .1, .95), 7, "#ffd8a8", .3); return dict(ROT, kraft=1.5, unscharf=.45, scharf=.58)


def k04(W, t, u, T):
    """Der Schlüssel fällt, sie starren ihm nach"""
    W.licht(an=1., **{"not": .8}); F, I = W.fig["er"], W.fig["ich"]; F.zeig(True); I.zeig(True); d = wt("l23", 8, sonst=T - t + .9) - (T - t); q = max(0., t - max(.05, d - .28)); f = min(1., q / .62); z0 = 1.0; b = 0. if f < 1 else .10 * abs(math.sin((q - .62) * 11)) * math.exp(-(q - .62) * 5); z = max(.028, z0 - (z0 - .028) * f ** 1.8) + b; ho = V((-.02, .62, 1.02))
    _bund(W, (-.02, .52, z), (260 * f + 18, 150 * f, 200 * f)); s = zitter(T, .012); I.pose(ort=(.16, 1.02, 0), dreh=6, lehn=14, kopf=(24, 0, 0), schau=(0, .5, z), gesicht=dict(ANGST, mund=dict(o=.018, b=.022)), hand_r=(ho + s + V((-.02, .04, .06)), (-.2, -.9, .1), (.2, 0, -1), "offen"), hand_l=(ho + s + V((.15, .08, .10)), (-.3, -.8, .3), (-.2, 0, -1), "offen"))
    F.pose(ort=(-.46, .98, 0), dreh=20, lehn=8, kopf=(20, 14, 0), schau=(0, .5, z), gesicht=dict(KALT, lid=.2)); B.kamera(V((.06, .08, .16)) + V((0, 0, .015 * math.sin(T * 31) * (f >= 1))), (-.06, .86, mi(1.16, -.10, f ** 1.6)), 22, -4); fuell(W, (.3, .3, .3), (0, .9, 1.1), 7, "#ff9a5a", .4); fuell(W, (.35, .10, .55), (0, .55, .05), 5, "#ffd9a0", .3); return dict(ROT, kraft=1.5)


def k05(W, t, u, T):
    """Seine Hand holt den Schlüssel, ganz ohne Eile"""
    W.licht(an=1., **{"not": .8}); F = W.fig["er"]; F.zeig(True); a = st(t, .0, .42); b = st(t, .52, 1.05); p = V((-.05, .64, .030)); h = V((-.10, .80, .30)).lerp(p + V((-.015, .062, .058)), a).lerp(V((-.10, .74, .42)), b); F.aermel_lang = .022; F.pose(ort=(-.22, 1.10, 0), dreh=8, hueft=mi(.40, .50, b), lehn=mi(64, 54, b), kopf=(-28, 0, 0), kopf_ort=(0, .092, -.006), schau=(0, .4, .3), gesicht=dict(KALT, lid=.36, mund=dict(k=.003, b=.029)), hand_l=(h, (-.1, -.75, -.65), (0, .6, -.8), "greif"), hand_r=((-.50, .82, .55), (0, -.5, -.8), (1, 0, 0), "ruhe"), fuss_l=(-.02, .95, 0), fuss_r=(-.44, 1.35, 0)); F.aermel_lang = AERMEL
    q = p if a < .98 and b == 0 else an_hand(F, 1, (-.010, -.030, -.088)); _bund(W, q, (278, 150, 200) if a < .98 and b == 0 else (90 - 80 * b, 0, 65)); B.kamera(V(mi((.46, .20, .20), (.42, .23, .23), st(u))), V(mi((-.06, .66, .050), (-.08, .68, .19), st(t, .50, 1.0))), 24, 4); fuell(W, (.4, .1, .9), (-.1, .8, .5), 7, "#ffb070", .4); fuell(W, (.40, .30, .55), (-.05, .64, .05), 5, "#ffe0a8", .25); return dict(ROT, kraft=1.5, unscharf=.16, scharf=.72)


def k06(W, t, u, T):
    """Seine Hand ist völlig ruhig, dahinter zittert der Schaffner"""
    W.licht(an=1., **{"not": .8}); F, I = W.fig["er"], W.fig["ich"]; F.zeig(True); I.zeig(True); z = zitter(T, .030, .8); I.pose(ort=(.42, .74, 0), dreh=-64, lehn=6, kopf=(8, 0, 0), schau=(-.1, 1.1, 1.3), gesicht=dict(ANGST, mund=dict(o=.006, b=.022)), hand_r=(V((.10, .98, 1.16)) + z, (-.8, .2, .4), (0, .3, 1), "offen"), hand_l=(V((.14, .52, 1.12)) - z, (-.8, .1, .4), (0, .3, 1), "offen"))
    F.aermel_lang = .022; F.pose(ort=(-.60, 1.28, 0), dreh=62, lehn=4, kopf=(0, 0, 0), schau=(.3, .8, 1.5), gesicht=dict(KALT, lid=.34, mund=dict(k=.007, b=.031)), hand_r=((-.20, 1.20, 1.37), (.96, .06, .20), (.20, .12, -1), "greif")); F.aermel_lang = AERMEL; p = an_hand(F, -1, (.004, -.034, -.092)); _bund(W, p + V((0, 0, .0)), (6, 0, 14))
    B.kamera(V(mi((-.30, 1.92, 1.42), (-.22, 1.78, 1.38), st(u))), (-.04, 1.16, 1.365), 34, -3); fuell(W, (-.4, 2.0, 1.9), (-.1, 1.2, 1.3), 8, "#ffe0b8", .3); return dict(ROT, kraft=1.5, unscharf=.40, scharf=.72, vig=.8)


def k07(W, t, u, T):
    """Der Schlüssel dreht sich im Schloss"""
    W.licht(an=1., **{"not": .8}); F = W.fig["er"]; F.zeig(True); a = st(t, .0, .20); d = st(t, .34, .74); W.R["schloss"].rotation_euler.y = math.radians(-92 * d); y = mi(.215, .150, a); w = math.radians(6 * math.sin(T * 9))
    F.aermel_lang = .022; F.pose(ort=(-.60, .52, 0), dreh=30, lehn=6, kopf=(10, 0, 0), gesicht=dict(KALT), hand_l=(V((-.312, y + .118, .950)), (.10, -.98, -.06), (.80 - 1.0 * d, .1, -.50 - .4 * d), "greif")); F.aermel_lang = AERMEL
    zeig(True, W.R["bund"]); W.R["bund"].matrix_world = Matrix.Translation((SCHL.x, y, .930)) @ Matrix.Rotation(w, 4, "Y") @ Matrix.Diagonal((1.75, 1.75, 1.75, 1)); k = bpy.data.objects["kk__a"]; k.rotation_euler = Euler((math.radians(-90), 0, 0)); k.matrix_basis = Matrix.Translation((0, -.002, .0086)) @ Matrix.Rotation(math.radians(92 * d), 4, "Y") @ rot(-90, 0, 0)
    B.kamera(V(mi((-.02, .50, 1.12), (-.07, .44, 1.08), u)), (-.29, .08, .950), 35, -5); fuell(W, (.2, .7, 1.5), (-.3, .1, .95), 5, "#ffd8a8", .3); return dict(ROT, kraft=1.5, unscharf=.40, scharf=.50)


def _drin(W, T, innen=1.): W.licht(innen=innen, mond=1., an=.0)


def _huber(W, T, dreh=0., vor=0., **k):
    F = W.fig["huber"]; F.zeig(True); W.R["sitz"].rotation_euler.z = math.radians(dreh); W.R["sitz"].location.y = -1.22 - vor; W_ = Matrix.Translation((0, -1.22 - vor, 0)) @ Matrix.Rotation(math.radians(dreh), 4, "Z"); w = lambda x, y, z: W_ @ V((x, y, z)); r = W_.to_3x3(); F._w, F._r = w, r
    q = dict(ort=w(0, .02, 0), dreh=dreh, hueft=.55, lehn=-3, fuss_l=w(.15, -.42, .0), fuss_r=w(-.15, -.42, 0), knie=(0, -1, .6), hand_l=(w(.24, -.30, .74), r @ V((-.1, -1, -.1)), V((0, 0, -1)), "leg"), hand_r=(w(-.24, -.30, .74), r @ V((.1, -1, -.1)), V((0, 0, -1)), "leg")); q.update(k); F.pose(**q); return F


def k08(W, t, u, T):
    """von innen: Die Tür geht auf, zwei Köpfe im Licht"""
    a = ruck(t, .04, .45); _drin(W, T); W.licht(innen=.8, mond=1, an=1.3); W.R["tuer"].rotation_euler.z = math.radians(-96 * a); F, I = W.fig["er"], W.fig["ich"]; F.zeig(True); I.zeig(True); g = st(t, .35, .75)
    I.pose(ort=(.12, .44 - .16 * g, 0), dreh=0, lehn=11, kopf=(0, 0, 6 * g), schau=(0, -1.3, 1.2), gesicht=dict(ANGST, pupille=.62 + .2 * g, wut=-.9 + .5 * g, mund=dict(o=.010 + .010 * g, b=.022)), hand_r=((-.30, .10, 1.10), (-.3, -.9, .2), (0, 0, -1), "offen")); F.pose(ort=(-.16, .92, 0), dreh=4, lehn=3, kopf=(0, 0, -3), schau=(0, -1.3, 1.1), gesicht=dict(KALT, lid=.28, mund=dict(k=.004, b=.030)))
    B.kamera(V(mi((.32, -1.62, 1.50), (.26, -1.42, 1.50), u)), (.02, .3, 1.42), 26, 3); fuell(W, (.2, -1.0, 1.8), (0, .4, 1.4), 20, "#e8f0ff", .5); return dict(BLAU, kraft=1.5, unscharf=.15, scharf=1.9)


def k09(W, t, u, T):
    """Da sitzt einer: weißes Hemd, draußen rauschen die Schienen"""
    _drin(W, T); F = _huber(W, T, 0, .16, lehn=4, kopf=(0, 6 * math.sin(T * 1.7), 0), hand_l=((.40, -1.80, .955), (-.1, -1, -.2), (0, 0, -1), "greif"), hand_r=((-.42, -1.80, .955), (.1, -1, -.2), (0, 0, -1), "greif")); B.kamera(V(mi((.40, -.18, 1.68), (.30, -.34, 1.60), st(u))), (-.02, -2.1, 1.18), 23, -2); fuell(W, (-.6, -.3, 2.0), (0, -1.2, 1.3), 9, "#bfe0ff", .5); return dict(BLAU, kraft=1.5, sturm=Z.stuermt(W.R["sturm"], T, 40.), schein=[Z.hof((0, -40, -.6), 5., "#fff0c0", .30)])


def k10(W, t, u, T):
    """Hand am Hebel, Thermoskanne, Tacho auf 200: alles in Ordnung"""
    _drin(W, T); m = .05 * math.sin(T * 2.2); F = _huber(W, T, 0, .18, lehn=6, kopf=(4, -8, 0), hand_l=((.41, -1.795 + m * .3, .955), (-.05, -1, -.25), (0, 0, -1), "greif"), hand_r=((-.42, -1.80, .955), (.1, -1, -.1), (0, 0, -1), "greif")); B.kamera(V(mi((.98, -1.28, 1.42), (.88, -1.34, 1.38), u)), (.24, -2.08, .965), 24, 3); fuell(W, (.9, -1.2, 1.9), (.3, -1.9, .9), 6, "#cfe8ff", .4); return dict(BLAU, kraft=1.5, unscharf=.25, scharf=1.05, sturm=Z.stuermt(W.R["sturm"], T, 40.))


def k11(W, t, u, T):
    """Der Sitz dreht sich langsam zu uns"""
    _drin(W, T); a = st(t, .10, 1.05); d = 180 * a; F = _huber(W, T, d, kopf=(0, 22 * (1 - a) * st(t, 0, .2), 0), gesicht=dict(lid=.22 + .6 * blinzel(t, .8), braue=.4, mund=dict(k=.006, b=.030))); B.kamera(V(mi((.30, -.06, 1.58), (.20, -.16, 1.50), st(u))), (0, -1.45, 1.20), 25, -2); fuell(W, (-.5, -.3, 1.95), (0, -1.2, 1.3), 10, "#dff0ff", .5); return dict(BLAU, kraft=1.5, unscharf=.15, scharf=1.2, sturm=Z.stuermt(W.R["sturm"], T, 40.))


def k12(W, t, u, T):
    """Hat einer von euch meine Jacke gesehen?"""
    _drin(W, T); s = .02 * math.sin(T * 6); F = _huber(W, T, 176, lehn=3, kopf=(-2, 5 * math.sin(T * 2.3), 4 * math.sin(T * 1.9)), gesicht=dict(lid=.12 + .75 * blinzel(t, .7, 1.7), lid_u=.15, braue=.75, wut=-.35, mund=sprich(T, .024, .030)), hand_l=(V((-.36, -.92, 1.02 + s)), (-.4, .6, .5), (0, .2, 1), "offen"), hand_r=(V((.36, -.92, 1.02 - s)), (.4, .6, .5), (0, .2, 1), "offen")); k = F.weltkopf(0, 0, 0)
    B.kamera(V((.10, mi(-.12, -.22, u), 1.46)), (k.x, k.y, k.z - .13), 28, 2); fuell(W, (.6, -.2, 1.95), k, 9, "#fff0dc", .4); return dict(BLAU, schatten=(.14, .14, .36), kraft=1.5, unscharf=.30, scharf=1.05, sturm=Z.stuermt(W.R["sturm"], T, 40.))


def _er_innen(W, T, **k):
    F = W.fig["er"]; F.zeig(True); q = dict(ort=(-.18, -.42, 0), dreh=0, lehn=2, gesicht=dict(KALT, mund=dict(k=.004, b=.030))); q.update(k); F.pose(**q); return F


def k13(W, t, u, T):
    """Der Ärmel hängt über die Finger, am Kragen steht HUBER"""
    _drin(W, T, .8); W.licht(innen=.8, mond=1, an=.4); zeig(False, W.R["sitz"]); F = _er_innen(W, T, hand_l=((.06, -.70, 1.12), (-.5, -.3, .6), (-.5, .7, .2), "ruhe"), hand_r=((-.44, -.60, .98), (0, -.2, -1), (1, 0, 0), "ruhe"), kopf=(6, 0, 0)); B.kamera(V(mi((.26, -1.18, 1.22), (.16, -1.10, 1.34), st(u))), V(mi((-.02, -.62, 1.14), (-.08, -.56, 1.30), st(u))), 34, -4); fuell(W, (.5, -1.3, 1.9), (0, -.6, 1.2), 7, "#fff0dc", .4); return dict(LILA, kraft=1.5, unscharf=.30, scharf=.62)


def k14(W, t, u, T):
    """Drei Nummern zu groß: Dem Schaffner geht ein Licht auf"""
    _drin(W, T, .9); W.licht(innen=.9, mond=1, an=.5); zeig(False, W.R["sitz"]); I = W.fig["ich"]; I.zeig(True); a = ruck(t, .15, .3); F = _er_innen(W, T, ort=(-.40, -.36, 0), dreh=14, kopf=(0, 0, 0), schau=(.1, -1.7, 1.4), gesicht=dict(KALT, lid=.36, mund=dict(k=.004 + .008 * st(u, .5, .9), b=.032)), hand_l=((-.10, -.52, .86), (0, -.2, -1), (-1, 0, 0), "ruhe"), hand_r=((-.70, -.46, .86), (0, -.2, -1), (1, 0, 0), "ruhe"))
    I.pose(ort=(.40, -.40, 0), dreh=mi(-6, -34, a), lehn=-3, kopf=(4 * a, -36 * a, 0), schau=(-.35, -.55, mi(1.6, 1.25, st(u, .2, .7))), gesicht=dict(ANGST, mund=dict(o=.004 + .012 * a, b=.021)), hand_l=((.62, -.62, 1.02), (0, -.2, .9), (0, -1, 0), "offen")); B.kamera(V(mi((.08, -2.02, 1.42), (.04, -1.86, 1.42), u)), (-.03, -.4, 1.28), 24, 2); fuell(W, (.2, -1.6, 1.95), (0, -.4, 1.3), 12, "#e8f0ff", .5); return dict(LILA, kraft=1.5, unscharf=.10, scharf=1.6)


def k15(W, t, u, T):
    """Hinter seinem Rücken dreht seine Hand den Riegel zu"""
    _drin(W, T, .7); W.licht(innen=1.5, mond=1); B.welt("#8a86c0", .60); kl = wt("l30", 3, sonst=T - t + .75) - (T - t); d = ruck(t, max(.15, kl - .02), .14); R = W.R; R["riegel"].rotation_euler.y = math.radians(90 * d); R["bolzen"].location.x = -.735 - .055 * d; W.fig["er"].aermel_lang = .022; F = _er_innen(W, T, ort=(-.10, -.40, 0), dreh=0, hand_r=(V((-.272, -.222, .940)), (-.08, .98, -.05), (.5 - .9 * d, 0, -.6 - .3 * d), "greif"), ellbogen=(1.2, .1, -.5), hand_l=((.16, -.52, .88), (0, -.2, -1), (-1, 0, 0), "ruhe")); F.aermel_lang = AERMEL
    B.kamera(V(mi((-.86, -.62, 1.16), (-.74, -.52, 1.08), st(u))), (-.24, -.12, .96), 30, 5); fuell(W, (-.8, -.9, 1.5), (-.25, -.1, .95), 15, "#ffb088", .3); fuell(W, (.3, -1.2, 1.7), (-.2, -.3, 1.0), 9, "#8a9aff", .4); return dict(ROT, kraft=1.5, unscharf=.40, scharf=.62, vig=.8)


def k16(W, t, u, T):
    """Danke. Ab hier fahre ich."""
    _drin(W, T, .35); W.licht(innen=.30, mond=.8); e = st(u); F = _er_innen(W, T, ort=(-.06, -.52, 0), dreh=0, lehn=mi(3, 9, e), kopf=(mi(6, 10, e), 0, mi(0, 5, e)), schau=(.02, -1.6, 1.52), gesicht=dict(lid=.30 + .6 * blinzel(t, .62), lid_u=.36, braue=-.05, wut=.42, blick=(0, .1), mund=sprich(T, .018, .033, k=mi(.004, .016, st(u, .15, .8)))), hand_l=((.24, -.62, .92), (0, -.2, -1), (-1, 0, 0), "ruhe")); k = F.weltkopf(0, 0, 0)
    B.kamera(V((k.x + .06, k.y - mi(.92, .60, e), k.z - .02)), (k.x, k.y, k.z - mi(.10, .112, e)), 29, mi(-3, 4, e)); fuell(W, (k.x + .35, k.y - .55, k.z - .75), k, 7, "#ff4a2a", .3); fuell(W, (k.x - .75, k.y - .35, k.z + .25), k, 7, "#5a8aff", .25); fuell(W, (k.x + .9, k.y + .25, k.z + .2), k, 5, "#8fb4ff", .2); return dict(ROT, schatten=(.16, .03, .22), kraft=1.55, unscharf=.35, scharf=.8, vig=.95)


def tit(W, t, u, T):
    """nur fürs Titelbild: Er hat den Kaffee in der Hand und sieht dich an, hinter ihm der entsetzte Schaffner und die Anzeige mit 200"""
    W.licht(an=.75, mond=1); F = W.fig["er"]; F.zeig(True); I = W.fig["ich"]; I.zeig(True); F.pose(ort=(.12, 2.30, 0), dreh=2, lehn=6, kopf=(8, 0, 6), schau=(.12, .9, 1.52), gesicht=dict(lid=.16, lid_u=.24, wut=.38, braue=-.05, mund=dict(k=.012, b=.034)), hand_l=((.30, 1.86, 1.40), (-.55, -.45, .60), (-.6, .6, 0), "greif"), hand_r=((-.20, 2.26, .92), (0, -.3, -1), (1, 0, 0), "ruhe"))
    p = _becher_hand(F); zeig(True, W.R["becher"]); W.R["becher"].matrix_world = Matrix.Translation(p); I.pose(ort=(-.42, 3.10, 0), dreh=12, lehn=2, kopf=(0, 0, 8), schau=(.10, 2.2, 1.6), gesicht=dict(ANGST, lid=0, lid_u=0, braue=1., mund=dict(o=.040, b=.024)), hand_l=((-.10, 2.78, 1.30), (.4, -.6, .7), (-.3, -.6, .5), "offen"), hand_r=((-.66, 2.86, 1.62), (.3, .1, 1), (1, 0, 0), "offen"))
    k = F.weltkopf(0, 0, 0); B.kamera(V((k.x + .0, k.y - 1.04, k.z - .10)), (k.x + .02, k.y, k.z - .01), 27, -4); fuell(W, (k.x + .7, k.y - .8, k.z - .5), k, 9, "#ff9a4a", .3); fuell(W, (k.x - .8, k.y - .4, k.z + .3), k, 8, "#7a9aff", .3); fuell(W, (-.4, 2.4, 1.9), (-.42, 3.1, 1.6), 9, "#ffd0a0", .3); return dict(WARM, unscharf=.22, scharf=1.1, kraft=1.6, vig=.85)
