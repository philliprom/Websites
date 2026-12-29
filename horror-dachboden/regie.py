"""Regie: für jede Einstellung Kamera, Licht, Haltung und Mienen. Aufruf je Bild: sNN(W, t, u, T) mit t = Sekunden seit Schnitt, u = 0…1, T = Zeit im Video.
Rückgabe: Comic-Einstellungen für dieses Bild (siehe comic.LOOK)."""
import json
import math
import os

import bpy
import numpy as np
from mathutils import Euler, Matrix, Vector

import bau as B
import haus as H
from einstellungen import PLAN
from haus import DACH, KELL, SPALT, WELTEN, YH, YV, flackern, zeig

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
def sprich(T, gross=.030, b=.027, zahn=True): a = laut(T); return dict(o=.003 + gross * a, b=b - .004 * a, zahn=zahn and a > .12, zunge=a > .3)
def blinzel(t, *zeiten): return max([0.] + [math.exp(-((t - z) / .055) ** 2) for z in zeiten])
def liegend(x, y, z): return Matrix(((0, 0, -1, x), (-1, 0, 0, y), (0, 1, 0, z), (0, 0, 0, 1)))                              # Bauchlage: Scheitel nach −x, Gesicht nach unten
def ruecken(x, y, z): return Matrix(((1, 0, 0, x), (0, 0, 1, y), (0, -1, 0, z), (0, 0, 0, 1)))                              # Rückenlage: Scheitel nach +y, Gesicht nach oben
def auf_hand(o, hd, M=None): o.matrix_world = Matrix.Translation(hd.matrix_world.translation) @ hd.matrix_world.to_3x3().normalized().to_4x4() @ (M or Matrix())
def hand(f, x): return next(h for q, _, _, h, _ in f.arme if q == x)
def rot(*g): return Euler([math.radians(a) for a in g]).to_matrix().to_4x4()


WARM = dict(schatten=(.30, .09, .20), ton=(1.03, 1., .95)); NACHT = dict(schatten=(.09, .12, .42), ton=(.98, 1.01, 1.08), hell=(.30, .62, .92, 1.16)); ROT = dict(schatten=(.22, .03, .16), ton=(1.06, .97, .95)); LILA = dict(schatten=(.19, .08, .38)); MORGEN = dict(schatten=(.30, .22, .42), ton=(1.03, 1.01, .96)); GRUEN = dict(schatten=(.03, .15, .13), ton=(.98, 1.04, .94))


def fuell(W, ort, ziel, watt, farbe="#ffd8b8", gr=.45):
    """zusätzliches Licht nur für diese Einstellung"""
    if "fuell" not in W.R: W.R["fuell"] = [B.lampe(f"fuell{i}", "AREA", (0, 0, 0), 1, "#ffffff", .5) for i in range(2)]; [setattr(o, "hide_render", True) for o in W.R["fuell"]]
    o = next(o for o in W.R["fuell"] if o.hide_render); o.hide_render = False; o.data.energy = watt; o.data.color = B.rgb(farbe); o.data.size = gr; o.location = ort; o.rotation_euler = (V(ziel) - V(ort)).to_track_quat("-Z", "Y").to_euler()


def grund(W):
    W.nur_figuren(); R = W.R; c = bpy.context.scene.camera
    if c: c.data.shift_y = 0.
    for o in R.get("fuell", ()): o.hide_render = True
    if W.fig["dick"].K.hautmat.node_tree.nodes.get("bleich"): bleich(W.fig["dick"], 0.)
    if W.name == "haus":
        zeig(False, R["h_suppe"], R["h_kloss"], R["h_torte"], *R["h_kruemel"], R["h_stelle"], R["t_torte"], R["kelle"], R["schluessel"], R["gabel"], R["messer"], R["loeffel"], R["zeitung"], R["gegenwand"], R["spirale"], R["seil"], R["rucksack"], R["schild"], R["ordentlich"], *R["schatten_tuer"], *R["blasen"], R["besen"], R["biegt"], *R["staub"], R["letzter"], R["ganztorte"], R["kirsche"], *R["mehr"], *R["gummi"]); zeig(True, bpy.data.objects["k_stuhl"], R["brotkasten"], *R["sprossen"], R["t_teller"], R["t_suppe"], R["t_brot"]); R["frau"].pose(); R["kellertuer"].rotation_euler.z = 0; R["kellertuer"].location = (-1.88, YH - .055, 0)
        R["h_stelle"].rotation_euler = (0, 0, 0); R["h_stelle"].location = (-1.02, -1.22, 0); la = R["laib"]; R.setdefault("laib0", la.matrix_basis.copy()); la.parent = R["brotkasten"]; la.matrix_parent_inverse = Matrix(); la.matrix_basis = R["laib0"]
        for o, m in R.pop("farb0", ()): o.data.materials[0] = m
        for o, h in R.pop("tisch_weg", ()): o.hide_render = h
        for s in R["riegel"]: s.location.x = 0
        for z, w in zip(R["zeiger"], (-80, 18)): z.rotation_euler.y = math.radians(w)
        R["himmel"].data.materials[0] = H.tx("himmel_nacht", leucht=1.); R["hoerer"].location = (0, .020, .140); R["hoerer"].rotation_euler = (0, 0, 0); flackern(R["u_kerze"], W.T); R["brotdeckel"].rotation_euler.x = math.radians(78); R["h_teller"].scale = (1, 1, 1); zeig(True, *[bpy.data.objects[n] for n in ("d_kissen", "d_decke")])
    if W.name == "schlaf" and "foto0" in R and R["foto"].parent is None: R["foto"].parent = bpy.data.objects["s_nacht"]; R["foto"].matrix_parent_inverse = Matrix(); R["foto"].matrix_basis = R["foto0"]
    if W.name == "schlaf": zeig(False, R["taschenlampe"], R["gegenwand"]); zeig(True, R["wecker"]); flackern(R["kerze"], W.T); zeig(True, R["deckel"]); zeig(False, R["decksitz"])
    if W.name == "treppe": zeig(False, R["schluessel"], R["gabel"], R["messer"], R["loeffel"], R["kelle"]); R["frau"].pose(); R["t_tuer"].rotation_euler.z = math.radians(100); R["t_tuer"].location.z = R["oben"][2]


# ------------------------------------------------------------------ Bausteine
def opa_tisch(W, t, T, essen=1., f="opa", **k):
    """Opa sitzt am Tisch und löffelt"""
    F = W.fig[f]; F.zeig(True); R = W.R; a = (t * .9) % 1.; h = st(a, .10, .42) * (1 - st(a, .62, .95)) * essen; mund_ = F.weltkopf(0, -.155, -.105) if hasattr(F, "KM") else V((.12, .1, 1.1)); zi = V((.05, -.42, .92)).lerp(V((-.02, .02, 1.03)), h)
    q = dict(ort=(.12, .40, 0), hueft=.50, lehn=8, fuss_l=(.24, -.05, 0), fuss_r=(0., -.05, 0), hand_r=(zi, (.55, -.45, -.25 + .6 * h), (.2, .4, -1), "greif"), hand_l=((.42, -.16, .785), (-.4, -1, -.05), (0, 0, -1), "leg")); q.update(k); F.pose(**q)
    if essen: zeig(True, R["loeffel"]); hd = hand(F, -1); p = hd.matrix_world.translation + hd.matrix_world.to_3x3() @ V((.010, -.030, -.085)); z = V((.12, -.45, .80)).lerp(F.weltkopf(0, -.16, -.10), h); d = (z - p).normalized(); y = V((0, 0, 1)); y = (y - d * y.dot(d)).normalized(); x = y.cross(-d); R["loeffel"].matrix_world = Matrix.Translation(p + d * .03) @ Matrix((x, y, -d)).transposed().to_4x4()
    return F, h


def spaeher(W, T, f="duenn", schau=None, hand_=True, **g):
    """Der Fremde liegt bäuchlings über der Ritze, ein Auge genau darüber"""
    F = W.fig[f]; F.zeig(True); h = F.h; cx, cy = SPALT; z = DACH + .034 + .1045 * h; M_ = liegend(cx + 1.62 * h - .012, cy + .0395 * h, z)
    F.pose(M=M_, schau=schau, gesicht=g.get("gesicht"), hand_l=(V((cx + .082, cy - .142, DACH + .030)), (-.08, 1, .0), (0, .10, -1), "kralle") if hand_ else None, hand_r=(V((cx - .06, cy + .36, DACH + .045)), (-.6, -1, 0), (0, 0, -1), "ruhe"), ellbogen=(1., -.2, .5)); return F


def im_bett(W, sitz=False, **k):
    F = W.fig["nacht"]; F.zeig(True, ohne=("_schuerze",)); R = W.R; zeig(not sitz, R["deckel"]); zeig(sitz, R["decksitz"])
    if sitz: q = dict(ort=(0, 1.02, .50), hueft=.03, lehn=-7, beinlos=True, hand_l=((.24, .66, .80), (-.5, -1, -.1), (0, 0, -1), "leg"), hand_r=((-.24, .66, .80), (.5, -1, -.1), (0, 0, -1), "leg"))
    else: q = dict(M=ruecken(0, -.29, .57), kopf_ort=(0, -.125, 0), beinlos=True, hand_l=((.20, .85, .745), (-.7, -.6, 0), (0, 0, -1), "leg"), hand_r=((-.20, .83, .745), (.7, -.6, 0), (0, 0, -1), "leg"), kopf=(-14, 0, 0))
    q.update(k); F.pose(**q); return F


def besucher(W, T, ort=(.86, .12, 0), dreh=220, lampe=True, kinn=True, **k):
    """Der Fremde am Bett, Taschenlampe unter dem Kinn"""
    F = W.fig["dick"]; F.zeig(True); W_ = Matrix.Translation(ort) @ Matrix.Rotation(math.radians(dreh), 4, "Z"); w = lambda x, y, z: W_ @ V((x, y, z)); r = W_.to_3x3(); z = zitter(T, .006)
    q = dict(ort=ort, dreh=dreh, lehn=16, hand_r=(w(-.05, -.40, 1.19) + z, r @ V((.6, -.3, .75)), r @ V((.3, 1, 0)), "greif"), hand_l=(w(.25, -.50, 1.10) + z * .6, r @ V((-.2, -.9, .35)), r @ V((-.3, 0, -1)), "offen")); q.update(k); F.pose(**q)
    if lampe: zeig(True, W.R["taschenlampe"]); hd = hand(F, -1); p = hd.matrix_world @ V((.012, -.036, -.080)); W.R["taschenlampe"].matrix_world = Matrix.Translation(p) @ (V(F.weltkopf(0, -.10, -.04)) - p).to_track_quat("Z", "Y").to_matrix().to_4x4()
    return F


def gang(pos, s, seit=.075, hub=.16):
    """Gehen: pos(a) = (Ort, Richtung) nach a Schritten. Liefert Körpermitte, Richtung, linken und rechten Fuß und den Anteil des Schritts"""
    k = math.floor(s); e = st(s - k, .05, .95); A = []
    for j, x in ((0, 1), (1, -1)):
        steht = (k + j) % 2 == 0; p, d = pos(k if steht else k - 1 + 2 * e); A.append(p + V((-d.y, d.x, 0)) * x * seit + V((0, 0, 0 if steht else hub * math.sin(math.pi * e))))
    p, d = pos(k - .5 + e); return p, d, A[0], A[1], e


def richtung(d): return math.degrees(math.atan2(d.x, -d.y))


def klettert(F, s, hueft=.86, lehn=8, dicker=0.):
    """rückwärts die Leiter hinunter; s = Sprosse als Kommazahl"""
    sp = lambda i: V((0, -1.02 + .267 * (.24 + .285 * i) - .03, .9636 * (.24 + .285 * i) + .018)); k = int(math.floor(s)); f = s - k
    def fuss(seite):                                                              # abwechselnd zwei Sprossen tiefer
        los = (k + seite) % 2; i = k + 2 if los else k + 1; z = i - 2 * st(f, .15, .95) if los else i; a, b = sp(math.floor(z)), sp(math.floor(z) + 1); q = a.lerp(b, z - math.floor(z)); return q + V((-1.66 + (.11 if seite else -.11), -.10 * math.sin(math.pi * st(f, .15, .95)) if los else 0, 0))
    y = sp(s).y - .16 - dicker; z = sp(s).z; F.pose(ort=(-1.66, y, z), dreh=180, hueft=hueft, lehn=lehn, fuss_l=fuss(0), fuss_r=fuss(1), hand_l=((-1.92, y + .30 + dicker, z + 1.45), (0, .6, 1), (1, 0, 0), "greif"), hand_r=((-1.40, y + .30 + dicker, z + 1.30), (0, .6, 1), (-1, 0, 0), "greif"), knie=(0, -1, .5)); return y, z


# ------------------------------------------------------------------ Einstellungen
def s01(W, t, u, T):
    """Hook: ein aufgerissenes, rotes Auge in der Ritze der Zimmerdecke"""
    t = u * 1.02; cx, cy = SPALT; W.licht(ritze=1.25); c = V((cx + .035, cy - .035, 2.17)); irr = [(.0, (0, 0)), (.34, (-.9, .3)), (.55, (.8, -.4)), (.78, (0, 0))]; b = [w for z, w in irr if t >= z][-1]
    F = spaeher(W, T, gesicht=dict(blick=b, lid=max(.0, blinzel(t, .30)), lid_u=.02, pupille=1.5 - .95 * ruck(t, .80, .12)), schau=c if t < .30 or t > .78 else None); B.kamera(c, (cx + .012, cy - .004, DACH), 47, 90 + 7); return dict(LILA, unscharf=.0, vig=.85, kraft=1.5, linie=1.15)


def s02(W, t, u, T):
    """vom Dachboden zurück bis das ganze Haus zu sehen ist: oben er, in der Mitte Opa, unten zwei Augen"""
    W.licht(abend=1., dach=1., keller=.85, aussen=1.); spaeher(W, T, gesicht=dict(lid=.1)); opa_tisch(W, t, T); a = st(u, .02, .80); W.R["frau"].pose(Matrix.Translation((.26, .75, KELL + 1.24)) @ Matrix.Scale(2.5, 4), auf=1 - blinzel(u, .74), blick=(-.2, .9), dunkel=False)
    c = B.kamera(mi((.35, -4.6, 3.25), (0, -10.7, 2.85), a), mi((.35, 0, 3.12), (0, 0, 2.85), a), 35); c.data.shift_y = mi(0., -.175, a); return dict(LILA, vig=.5, linie=.9, innen=.7)


def s03(W, t, u, T):
    """Opa löffelt Suppe; bei „weiß“ gehen die Augen nach oben, dann das Lächeln"""
    W.licht(abend=1.); a = ruck(T, wt("l02", 7) - .06, .20); F, h = opa_tisch(W, t + .25 if a < .5 else .02, T, 1.); g = dict(blick=mi((0, -.55), (.05, 1.), a), lid=mi(.42, .06, a) + .5 * blinzel(t, .25), braue=mi(0, .85, a), mund=dict(k=.004 + .016 * a, b=.030 + .014 * a, o=.001, z=-.083 - .006 * a)); opa_tisch(W, t + .25 if a < .5 else .02, T, 1., kopf=(mi(9, -3, a), 0, mi(0, 5, a)), gesicht=g)
    B.kamera((-.10, -1.42, 1.33), (.11, .30, 1.19), 52); return dict(WARM, unscharf=.9, scharf=1.62)


def s04(W, t, u, T):
    """Füße in Socken auf der Leiter"""
    W.licht(nacht=1., dach=.7); F = W.fig["duenn"]; F.zeig(True); sp = lambda i: V((0, -1.02 + .267 * (.24 + .285 * i) - .03, .9636 * (.24 + .285 * i) + .018)); s = 5.3 - 2.5 * u; k = int(math.floor(s)); f = s - k; lo, hi = (k, k + 1)
    def fuss(seite):                                                              # abwechselnd zwei Sprossen tiefer
        i = k + (k + seite) % 2 + 1 if False else (k + 2 if (k + seite) % 2 else k + 1); z = i - 2 * st(f, .15, .95) if (k + seite) % 2 else i; a, b = sp(math.floor(z)), sp(math.floor(z) + 1); q = a.lerp(b, z - math.floor(z)); return q + V((-1.66 + (.11 if seite else -.11), -.10 * math.sin(math.pi * st(f, .15, .95)) if (k + seite) % 2 else 0, 0))
    y = sp(s).y - .16; z = sp(s).z; F.pose(ort=(-1.66, y, z), dreh=180, hueft=.86, lehn=8, fuss_l=fuss(0), fuss_r=fuss(1), hand_l=((-1.92, y + .30, z + 1.45), (0, .6, 1), (1, 0, 0), "greif"), hand_r=((-1.40, y + .30, z + 1.30), (0, .6, 1), (-1, 0, 0), "greif"), knie=(0, -1, .5))
    fuell(W, (-.5, -2.0, 1.9), (-1.6, -.8, 1.3), 26, "#8aa0ff"); B.kamera((-.62, -1.92, .62), (-1.64, -.84, 1.42 - .36 * u), 31); return dict(NACHT, unscharf=.35, scharf=1.5, kraft=1.9)


def s05(W, t, u, T):
    """er schlingt das Brot; dann hält er inne: hinter ihm huscht etwas unter der Kellertür vorbei"""
    W.licht(nacht=1.); R = W.R; F = W.fig["duenn"]; F.zeig(True); d = ruck(T, wt("l03", 11), .18); k_ = dict(ort=(-.62, .60, 0), dreh=62, lehn=mi(12, 6, d)); beiss = (1 - d) * (.5 + .5 * math.sin(T * 13)); ko = (mi(10 + 7 * beiss, 3, d), -56 * d + 6 * (1 - d), 5 * d); F.pose(**k_, kopf=(10, 6, 0)); vo = V((math.sin(math.radians(62)), -math.cos(math.radians(62)), 0)); m = F.weltkopf(0, -.13, -.085)
    br = (m + vo * (.13 - .035 * beiss) + V((0, 0, -.02 - .015 * beiss))).lerp(V((-.27, .40, 1.17)), d); b_ = R["laib"]; b_.parent = None; b_.matrix_world = Matrix.Translation(br) @ rot(0, 0, -28) @ Matrix.Translation((-.02, .01, -.085)); s_ = V((vo.y * -1, vo.x, 0))
    F.pose(**k_, hand_l=(br + s_ * .115 + V((0, 0, -.055)) - vo * .02, (vo.x * .8 - s_.x * .5, vo.y * .8 - s_.y * .5, .35), (-s_.x, -s_.y, .7), "greif"), hand_r=(br - s_ * .115 + V((0, 0, -.055)) - vo * .02, (vo.x * .8 + s_.x * .5, vo.y * .8 + s_.y * .5, .35), (s_.x, s_.y, .7), "greif"), kopf=ko, gesicht=dict(lid=.0 if d > .3 else .55, blick=(-.62 * d, -.05 - .3 * (1 - d)), braue=.8 * d, wut=-.3 * d, mund=dict(o=.010 * d + .020 * beiss, b=.026 - .004 * d, zahn=beiss > .5)))
    x = -1.80 + .75 * st(T, wt("l03", 10), wt("l03", 13, True) + .1); zeig(True, *R["schatten_tuer"]); [setattr(o.location, "x", x + .16 * i) for i, o in enumerate(R["schatten_tuer"])]; R["brotdeckel"].rotation_euler.x = math.radians(20); fuell(W, (.6, -.9, 1.9), (-.6, .6, 1.3), 34, "#9ab0ff"); B.kamera((.34, -1.22, 1.44), (-.80, .95, 1.22), 35); return dict(NACHT, unscharf=.25, scharf=2.2, kraft=1.8)


def s06(W, t, u, T):
    """Opa liegt wach und zählt mit"""
    W.licht(mond=1.); k = int(t / .42); im_bett(W, kopf=(30, 6 * math.sin(k * 2.1), 3), gesicht=dict(lid=.0 + .8 * blinzel(t, .95), blick=((-.75, .15, .7, -.2, .5)[k % 5], .35), braue=.35 + .35 * ruck(t % .42, 0, .12), mund=dict(k=.012, b=.034))); fuell(W, (-.9, .5, 1.9), (0, 1.2, .8), 15, "#9ab4ff"); B.kamera((.20, .66, 1.98), (.0, 1.19, .74), 50, -8); return dict(NACHT, kraft=1.7, vig=.7)


def s07(W, t, u, T):
    """Opa hat den roten Hörer schon am Ohr, lauscht noch einmal nach oben, nimmt ihn wieder weg und schmunzelt in die Kamera"""
    W.licht(abend=1.05, kocht=.35); R = W.R; F = W.fig["opa"]; F.zeig(True); zeig(True, R["spirale"]); K = V((-.10, -.95, 1.50)); hoch = st(T, wt("l07", 2), wt("l07", 3)); weg_ = ruck(T, wt("l07", 6) - .04, .30); b = st(T, wt("l07", 6) + .10, wt("l07", 6) + .34); ge = dict(lid=mi(.06, .40, b), lid_u=.42 * b, braue=mi(.75, .70, b), mund=dict(k=mi(-.002, .020, b), b=mi(.022, .050, b), o=.003))
    lage = dict(ort=(.20, .12, 0), dreh=-6, lehn=5, kopf=(mi(2, -7, hoch) + 9 * b, mi(0, 5, hoch) * (1 - b), mi(-6, 5, b)), schau=V((-.9, -.9, 1.62)).lerp(V((.62, -1.1, 2.06)), hoch).lerp(K, b), gesicht=ge); F.pose(hand_l=None, hand_r=None, **lage)
    o = F.weltkopf(0, 0, 0); ex, ey, ez = (F.weltkopf(*q) - o for q in ((1, 0, 0), (0, 1, 0), (0, 0, 1))); [q.normalize() for q in (ex, ey, ez)]; m = F.weltkopf(.112, -.045, -.045) + V((.13, -.10, -.62)) * weg_; lang = (ez * -1 + ey * -.55).normalized().lerp(V((.10, -.35, -.93)).normalized(), weg_).normalized(); aus = ex.lerp(V((1., -.3, 0)), weg_); aus = (aus - lang * aus.dot(lang)).normalized(); quer = aus.cross(lang)
    M_ = Matrix((lang, quer, aus)).transposed().to_4x4(); M_.translation = m; R["hoerer"].matrix_world = M_; g = m + aus * .030 + zitter(T, .001)
    F.pose(hand_l=(g + V((.055, .020, -.075)), (-.45, -.25, .85), -aus, "greif"), hand_r=None, **lage); B.kamera(K + V((0, -.05 * st(u), 0)), (.21, .05, 1.47), 47, -3); return dict(WARM, unscharf=.35, scharf=.98)


def s08(W, t, u, T):
    """Blick vom Herd: Opa rührt, von unten beleuchtet, und strahlt"""
    W.licht(kocht=1.25, abend=.45); R = W.R; zeig(True, R["gegenwand"], R["kelle"]); F = W.fig["opa"]; F.zeig(True); w = T * 5.2; c = V((1.15, 1.15, 1.40)); k = c + V((.07 * math.cos(w), .06 * math.sin(w) - .02, .02)); g = ruck(u, .25, .25)
    F.pose(ort=(1.16, .42, 0), dreh=180, lehn=17, hand_r=(k + V((.30, -.20, .10)), (-.75, .5, .10), (-.3, -.3, -1), "greif"), hand_l=((.72, .86, 1.03), (.3, 1, -.2), (0, 0, -1), "leg"), kopf=(8, 0, 5 * math.sin(T * 4)), schau=mi((1.15, 1.15, 1.1), (1.12, 1.44, 1.36), g), gesicht=dict(lid=mi(.35, .18, g), braue=.6 * g, mund=dict(k=.015, b=.040, o=.012 * g, zahn=True)))
    R["kelle"].matrix_world = Matrix.Translation(k + V((.05, -.03, -.05))) @ rot(28 + 7 * math.sin(w), 56 - 7 * math.cos(w), 0); fuell(W, (1.15, 1.25, 1.24), (1.15, .5, 1.55), 9, "#ff9a4a", .3); zeig(True, *R["blasen"])
    for i, b in enumerate(R["blasen"]): p = (T * 1.6 + i * .31) % 1; a = i * 2.4; b.location = (.13 * math.cos(a) * (1 + .1 * (i % 3)), .13 * math.sin(a), .245); b.scale = (.3 + p,) * 3 if p < .85 else (.01,) * 3
    fl = R["flamme"]; fl.scale = (1, 1, 1 + .25 * math.sin(T * 31) + .12 * math.sin(T * 47)); B.kamera((1.10, 1.47, 1.40), (1.155, .40, 1.50), 21); return dict(WARM, kraft=1.5, unscharf=.35, scharf=.95)


def ablage(W, was, t, n=0):
    """Teller auf dem Boden vor der Leiter; er fällt mit einem kleinen Hüpfer ins Bild"""
    R = W.R; zeig(True, R["h_teller"], bpy.data.objects["k_loe"]); s = {"suppe": R["h_suppe"], "kloss": R["h_kloss"], "torte": R["h_torte"]}.get(was)
    if s: zeig(True, s)
    if was == "leer": zeig(True, *R["h_kruemel"])
    p = min(1., t / .17); R["h_stelle"].location.z = .11 * (1 - p) ** 2 + .016 * math.sin(math.pi * min(1, max(0, (t - .13) / .13))) if was != "leer" else 0


def s09(W, t, u, T):
    """Opa bückt sich und schiebt den Teller an die Leiter"""
    W.licht(abend=1.); R = W.R; ablage(W, "suppe", 9.); a = st(u, .0, .62); x = mi(.20, 0, a); R["h_stelle"].location = (-1.02 + x, -1.22 - .02 * x, .0); F = W.fig["opa"]; F.zeig(True)
    F.pose(ort=(-.40 + x * .6, -1.05, 0), dreh=-84, hueft=.47, lehn=62, hand_r=((-.80 + x, -1.10, .085), (-1, .1, -.12), (0, 0, -1), "leg"), hand_l=((-.80 + x, -1.40, .085), (-1, .3, -.12), (0, 0, -1), "leg"), kopf=(-38 - 16 * st(u, .6, .9), 0, 0), fuss_l=(-.22 + x * .6, -1.20, 0), fuss_r=(-.10 + x * .6, -.86, 0), knie=(0, -1, .2), schau=mi((-1.0, -1.2, .1), (-1.5, -.4, 2.6), st(u, .60, .85)), gesicht=dict(lid=.18, braue=.5 * st(u, .6, .85), mund=dict(k=.012, b=.034))); B.kamera((-1.55, -2.75, .62), (-.78, -1.05, .60), 31); return dict(WARM, unscharf=.3, scharf=1.9)


def s10(W, t, u, T): W.licht(abend=1.); ablage(W, "suppe", t); B.kamera((-1.02, -1.80, .60), (-1.01, -1.20, .045), 41); return dict(WARM, unscharf=.4, scharf=.78)
def s11(W, t, u, T): W.licht(abend=1.); ablage(W, "kloss", t); B.kamera((-1.12, -1.80, .50), (-1.01, -1.20, .070), 41, -4); return dict(GRUEN, unscharf=.4, scharf=.76)
def s12(W, t, u, T): W.licht(abend=1.1); ablage(W, "torte", t); B.kamera((-1.10, -1.93, .20), (-1.01, -1.20, .155), 38, 4); return dict(ROT, unscharf=.45, scharf=.74)


def s13(W, t, u, T):
    """gleiches Bild, Morgenlicht: blank geleckt, der Teller wackelt noch nach"""
    W.licht(morgen=1.); R = W.R; ablage(W, "leer", 9.); a = 7.5 * math.exp(-t * 2.3); w = t * 15; R["h_stelle"].rotation_euler = (math.radians(a * math.sin(w)), math.radians(a * math.cos(w)), 0); R["h_stelle"].location.z = .185 * math.sin(math.radians(a)); B.kamera((-1.02, -1.80, .60), (-1.01, -1.20, .045), 41); return dict(MORGEN, unscharf=.4, scharf=.78)


def s14(W, t, u, T):
    """Gürtel: zwei selbst gebohrte Löcher, darüber spannt das Hemd"""
    W.licht(bauch=1., dach=.35); R = W.R; F = W.fig["dick"]; F.zeig(True); zeig(True, R["gabel"]); at = .5 + .5 * math.sin(T * 5.2); z = DACH + .93 * 1.03; o = R["dick_loch"][4]; F.pose(ort=(0, .05, DACH), atem=.045 * at, kopf=(24, 0, 0)); p = o.matrix_world.translation if False else F.R @ o.location; s = .012 * math.sin(T * 17) * (1 - st(u, .55, .8)) + .07 * st(u, .65, .95)
    h = p + V((.085, -.135 - s, -.030)); F.pose(ort=(0, .05, DACH), atem=.045 * at, kopf=(24, 0, 0), hand_l=(h, (-.45, .75, .20), (-.5, -.3, .5), "greif"), hand_r=(p + V((-.26, -.055, -.045)), (.5, .75, .15), (.8, .6, .2), "greif")); d = (p - (h + V((-.03, .055, .012)))).normalized(); R["gabel"].matrix_world = Matrix.Translation(p + V((0, -.004 - s, 0)) - d * .145) @ d.to_track_quat("Z", "X").to_matrix().to_4x4()
    fuell(W, (.5, -1.2, z + .1), (.1, -.2, z), 9, "#ffd8a8", .3); B.kamera((.13, -1.00, z + .17), (.060, -.22, z + .090), 62); return dict(LILA, unscharf=.3, scharf=.76, ton=(1.04, 1., .96))


def s15(W, t, u, T):
    """Opa steht am Morgen in der Küche und sucht die Zeitung ab"""
    r = n08(W, t, u, T); W.fig["opa"].zeig(True); B.kamera(mi((1.04, -2.60, 1.82), (.94, -2.42, 1.79), st(u)), (.16, -.95, 1.36), 34); return dict(r, scharf=1.9)


def n08(W, t, u, T):
    """Blick in die Zeitung: im Kasten VERMISST steht niemand"""
    W.licht(morgen=1., abend=.5); R = W.R; F = W.fig["opa"]; F.zeig(True, ohne=("opa_k",)); z = .006 * math.sin(T * 2.2); m = Matrix.Translation((.12, -.52, 1.33 + z)) @ rot(-16, 0, 2 * math.sin(T * 1.4)); R["zeitung"].matrix_world = m; zeig(True, R["zeitung"]); R["zeitblatt"].data.materials[0] = H.tx("zeitung")
    F.pose(ort=(.12, -1.28, 0), dreh=180, lehn=4, hand_l=(m @ V((-.20, -.035, -.27)), (.12, .25, 1), (.9, .5, 0), "greif"), hand_r=(m @ V((.20, -.035, -.27)), (-.12, .25, 1), (-.9, .5, 0), "greif"), ellbogen=(1., .3, -.9)); B.kamera((.12, -1.24, 1.57), (.12, -.52, 1.345), 34); return dict(MORGEN, unscharf=.5, scharf=.76)


def s16(W, t, u, T):
    """über dem Zeitungsrand: zufriedene Augen, ein Blick zur Decke"""
    W.licht(morgen=1., abend=.8); R = W.R; a = ruck(T, wt("l11", 5) - .05, .20); m = Matrix.Translation((.12, -.10, .905 - .03 * a)) @ rot(9, 0, 0); R["zeitung"].matrix_world = m; zeig(True, R["zeitung"]); R["zeitblatt"].data.materials[0] = H.tx("zeitung2"); F = W.fig["opa"]; F.zeig(True)
    F.pose(ort=(.12, .40, 0), hueft=.50, lehn=3, fuss_l=(.24, -.05, 0), fuss_r=(0, -.05, 0), hand_l=(m @ V((.225, .035, -.05)), (-.25, .1, 1), (-.8, -1, 0), "greif"), hand_r=(m @ V((-.225, .035, -.05)), (.25, .1, 1), (.8, -1, 0), "greif"), kopf=(4 - 5 * a, 0, 4 * a), gesicht=dict(lid=mi(.35, .30, a), lid_u=.62 * a, blick=mi((0, -.5), (.1, 1.), a), braue=mi(.0, .7, a), mund=dict(k=.014, b=.036))); B.kamera((.0, -1.45, 1.26), (.12, .15, 1.13), 50); return dict(WARM, unscharf=.7, scharf=1.62)


def s17(W, t, u, T):
    """Opa schläft; ein Schatten schiebt sich über das Bett"""
    W.licht(mond=.75, flur=.2); at = math.sin(T * 2.6); F = W.fig["dick"]; F.zeig(True); x = mi(1.95, 1.02, st(u, .0, .95)); fuell(W, (1.95, -2.35, 1.62), (.1, 1.1, .85), 95, "#ffb46a", .09); F.pose(ort=(x, -.75, 0), dreh=222, lehn=8, hand_l=None, hand_r=None, gesicht=dict(lid=.0)); im_bett(W, kopf=(24, -34, -4), atem=.02 * at, gesicht=dict(lid=1., lid_u=.1, braue=-.1, mund=dict(o=.006 + .004 * at, b=.020))); fuell(W, (-1.0, .4, 1.6), (0, 1.2, .75), 12, "#9ab4ff"); B.kamera((-.98, .16, 1.24), (.10, 1.16, .80), 40); return dict(NACHT, unscharf=.3, scharf=1.45, kraft=1.7)


def s18(W, t, u, T, f="dick"):
    """aus dem Kissen gesehen: der dunkle Umriss über dem Bett, nur das Weiß der Augen; er packt uns und rüttelt"""
    r = (1. if f == "dick" else 0.) * (1 - .4 * st(u, .7, 1.)); w, w2 = r * math.sin(T * 33), r * math.sin(T * 27 + 1)
    W.licht(mond=.45, flur=1.); zeig(True, W.R["gegenwand"]); fuell(W, (1.2, -2.6, 1.9), (.8, -.2, 1.5), 60, "#ff9a4a", .8); F = W.fig[f]; F.zeig(True); a = ruck(t, .0, .5) if f == "dick" else st(u, .0, .95); F.pose(ort=(.66, -.12, 0), dreh=208, lehn=mi(6, 20 if f == "dick" else 30, a) + 4 * w, kopf=(8, 0, 4 * math.sin(T * 3)), schau=(.02, 1.02, .90), gesicht=dict(lid=.0, lid_u=0., pupille=.8, mund=dict(o=.008, b=.022)), **(dict(hand_l=((.38 + .02 * w, .42 + .03 * w, 1.06), (-.5, .8, -.15), (0, .1, -1), "offen"), hand_r=((.74 + .02 * w, .46 + .03 * w, 1.00), (-.55, .8, -.1), (0, .1, -1), "offen")) if f == "dick" else dict(hand_l=((.42, .22, 1.18), (-.5, .7, .3), (0, 0, -1), "offen"), hand_r=((.80, .24, 1.10), (-.2, .8, .3), (0, 0, -1), "offen")))); fuell(W, (-.25, .95, .95), (.62, .10, 1.58), 17, "#c9ccff", .30); B.kamera((-.02 + .02 * w2, 1.12, .84 + .025 * w), (.58, -.10 + .05 * w2, 1.52 + .05 * w), 23, 5 + 5 * w2); return dict(LILA, kraft=1.35, vig=.6, schatten=(.12, .06, .30))


def s19(W, t, u, T):
    """Gesicht dicht vor uns, Taschenlampe von unten; beim Wort „kreidebleich“ weicht die Farbe aus seinem Gesicht"""
    W.licht(mond=.5, flur=.6, lampe=1.); z = zitter(T, .005); zeig(True, W.R["gegenwand"]); F = besucher(W, T, ort=(.56, .10, 0), dreh=212, schau=(.03, 1.05, 1.02), kopf=(6 + 3 * math.sin(T * 13), 4 * math.sin(T * 9), 3 * math.sin(T * 7)), gesicht=dict(lid=0., lid_u=.0, braue=.9, wut=-.8, pupille=.62, mund=sprich(T, .036, .027))); k = F.weltkopf(0, -.05, -.02); taschenlicht(W, F); bleich(F, .84 * st(T, wt("l12", 12) + .04, wt("l12", 12) + .34)); fuell(W, (.02, .80, 1.02), k, 6, "#e4ebff", .20); B.kamera((.06, .98, 1.26), k, 38, -5); return dict(NACHT, kraft=1.35, unscharf=.5, scharf=.80, schatten=(.06, .06, .30))


def bleich(F, wie=1.):
    """die ganze Haut des Kopfs entfärben und aufhellen („kreidebleich“); 0 = wieder normal"""
    m = F.K.hautmat; N, L = m.node_tree.nodes, m.node_tree.links; h = N.get("bleich")
    if not h: b = N["Principled BSDF"].inputs["Base Color"]; q = b.links[0].from_socket; h = N.new("ShaderNodeHueSaturation"); h.name = "bleich"; L.new(q, h.inputs["Color"]); L.new(h.outputs["Color"], b)
    h.inputs["Saturation"].default_value = 1 - .72 * wie; h.inputs["Value"].default_value = 1 + .45 * wie


def taschenlicht(W, F):
    """Lampe unter dem Kinn: das Licht sitzt am Kopf der Taschenlampe"""
    if "tl" not in W.R: o = B.lampe("tl", "SPOT", (0, 0, 0), 26, "#ffe8b0", .02, winkel=110, weich=.6); W.R["tl"] = o; W.lampen("lampe", o); W.licht_neu = True
    o = W.R["tl"]; o.hide_render = False; o.data.energy = 26; m = W.R["taschenlampe"].matrix_world; p = m @ V((0, 0, .115)); d = F.weltkopf(0, -.06, .02) - p; o.location = p; o.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()


def s20(W, t, u, T):
    """er flüstert und zeigt nach unten; Opa sitzt daneben und hört zu"""
    W.licht(mond=.7, flur=.8); a = ruck(t, .15, .25); F = besucher(W, T, ort=(.86, .30, 0), dreh=262, lehn=14, kopf=(8, 22, 0), schau=mi((.0, .95, 1.2), (.4, -.6, .2), a * (1 - ruck(u, .75, .2))), gesicht=dict(lid=.0, lid_u=0, braue=.8, wut=-.7, mund=sprich(T, .028, .025)), hand_l=((.60, -.10, 1.02), (-.15, -.25, -1), (0, -1, 0), "leg")); taschenlicht(W, F); bleich(F, .7); im_bett(W, True, kopf=(2, 34, 0), schau=(.72, .35, 1.5), gesicht=dict(lid=.18, braue=.35, mund=dict(o=.002, k=.002))); fuell(W, (-.8, -1.0, 1.9), (.3, .7, 1.2), 26, "#9ab4ff"); B.kamera((.10, -1.30, 1.42), (.42, .72, 1.26), 38); return dict(NACHT, kraft=1.6, unscharf=.2, scharf=2.0)


def s21(W, t, u, T):
    """die Kellertür bebt; unter ihr kommen Finger hervor"""
    W.licht(nacht=.8, keller=.0); R = W.R; b = max(0., math.sin(T * 9)) ** 3; r = zitter(T, .012 * b, 1.3); R["kellertuer"].location = (-1.88 + r.x, YH - .055 + r.y * .6, abs(r.z) * .4); R["kellertuer"].rotation_euler.z = math.radians(-1.2 * b); a = ruck(T, wt("l14", 5) - .12, .28)
    k = [.5 + .5 * math.sin(T * 13 + i) for i in range(2)]; y = 1.52 - .11 * a; R["frau"].pose(None, haende=((V((-1.57, y + .012 * k[0], .030)), (.12, -1, .03), (0, 0, -1), "kralle"), (V((-1.31, y + .012 * k[1], .030)), (-.10, -1, .03), (0, 0, -1), "kralle"))); fuell(W, (-.9, .5, .5), (-1.45, 1.4, .05), 7, "#ffb08a", .3); B.kamera((-1.26, .66, .20), (-1.44, 1.42, .22), 25, 3); return dict(ROT, kraft=2., unscharf=.25, scharf=.8)


def s22(W, t, u, T):
    """„tut er mir fast ein bisschen leid“: ein Häufchen Elend, Hände und Taschenlampe zittern, der Blick bettelt"""
    W.licht(mond=.8, flur=.7); zeig(True, W.R["gegenwand"]); z = zitter(T, .014); a = st(u, .1, .7); F = besucher(W, T, ort=(.70, .05, 0), dreh=200, lehn=7, hand_l=(V((.44, .36, 1.16)) + zitter(T + .3, .016), (-.15, .25, 1), (.2, 1, -.2), "offen"), hand_r=(V((.86, .36, 1.06)) + z, (-.45, .35, .5), (-.6, .8, 0), "greif"), kopf=(6 + 4 * a, 2 * math.sin(T * 9), 7 * a), schau=(.10, 1.35, 1.22), gesicht=dict(lid=.02, lid_u=0., braue=1.05, wut=-1., pupille=1.25, mund=dict(o=.003 + .002 * math.sin(T * 31), k=-.009, b=.022))); taschenlicht(W, F); bleich(F, .45)
    k = F.weltkopf(0, -.05, -.02); fuell(W, (.05, 1.00, 1.20), k, 9, "#dfe4ff", .28); B.kamera(mi((.19, 1.52, 1.365), (.25, 1.34, 1.385), st(u)), (.66, .20, 1.36), 41); return dict(NACHT, kraft=1.5, unscharf=.45, scharf=1.25)


def s23(W, t, u, T):
    """das Dachfenster, das geknotete Laken, der gepackte Rucksack: er hätte gehen können"""
    W.licht(dach=1.1); zeig(True, W.R["seil"], W.R["rucksack"]); W.R["seil"].rotation_euler.y = math.radians(1.6 * math.sin(T * 2.4)); B.kamera(mi((-.42, -1.30, DACH + .72), (-.10, -1.05, DACH + .86), u), (.42, 1.2, DACH + .66), 28); return dict(LILA, unscharf=.25, scharf=2.4)


def s24(W, t, u, T):
    """seine Hand auf Opas Arm"""
    W.licht(mond=.75, kerze=1.); z = zitter(T, .003); im_bett(W, True, kopf=(4, 30, -6), schau=(.62, .55, 1.32), gesicht=dict(lid=.22, braue=.45, wut=-.55, mund=dict(k=.004, b=.030))); F = besucher(W, T, ort=(.76, .46, 0), dreh=246, lehn=30, lampe=False, hand_r=(V((.33, .84, 1.06)) + z, (-.95, .25, -.25), (-.2, -.2, -1), "leg"), hand_l=((.55, .18, .92), (-.9, .3, -.1), (0, 0, -1), "leg"), kopf_zu=(.0, 1.0, 1.25, .7), schau=(.0, .92, 1.27), gesicht=dict(lid=.08, braue=.7, wut=-.95, mund=dict(o=.004, k=-.007, b=.026))); fuell(W, (-.3, .3, 1.1), (.7, .45, 1.45), 5, "#ffb070", .3); B.kamera((-.62, 1.14, 1.44), (.56, .55, 1.30), 31); return dict(WARM, unscharf=.3, scharf=1.3, schatten=(.16, .07, .30))


def s25(W, t, u, T):
    """„Ach, Junge“: das wärmste Lächeln der Welt"""
    W.licht(mond=.45, kerze=1.2); a = st(u, .0, .4); im_bett(W, True, kopf=(4, 10 + 6 * math.sin(T * 1.8), 9 * a), schau=(.42, -.4, 1.32), gesicht=dict(lid=.28 + .7 * blinzel(t, .55), lid_u=.55, braue=.55, wut=-.35, mund={**sprich(T, .020, .036), "k": .015}), hand_l=((.33, .62, 1.10 + .03 * math.sin(T * 4)), (-.1, -.5, 1), (.1, -1, 0), "ruhe")); B.kamera((.34, -.45, 1.23), (.03, .92, 1.20), 52); return dict(WARM, unscharf=.8, scharf=1.38)


def s26(W, t, u, T):
    """das Hochzeitsfoto"""
    W.licht(mond=.35, kerze=1.35); zeig(False, W.R["wecker"]); a = st(u, .0, 1.); B.kamera(mi((.82, .42, 1.00), (.99, .84, .92), a), mi((1.05, 1.36, .84), (1.092, 1.39, .87), a), 50, -3); return dict(ROT, unscharf=.25, scharf=mi(.98, .60, a), kraft=1.6)


def s27(W, t, u, T):
    """im Keller ist für eine Person gedeckt; dahinter gehen zwei Augen auf"""
    W.licht(kellerweit=1.); a = ruck(T, wt("l18", 10) - .04, .14); W.R["frau"].pose(Matrix.Translation((.27, .92 - .20 * u, KELL + 1.30)), auf=a, blick=(0, -.4 * (1 - st(u, .75, .95)))); B.kamera(mi((.10, -2.35, KELL + 1.30), (.18, -1.75, KELL + 1.18), st(u)), (.25, .30, KELL + 1.02), 32); return dict(GRUEN, unscharf=.15, scharf=2.2, kraft=1.5, vig=.8)


def s28(W, t, u, T):
    """Messer und Gabel knallen aufrecht auf den Tisch, ein Ehering"""
    W.licht(keller=1.25, kellerweit=.35); R = W.R; s = ruck(t, .0, .14); z = KELL + .845 + .16 * (1 - s) + .010 * max(0, math.sin(T * 24)) * (t > .3); fr = R["frau"]; hl, hr = V((.25 + .235, -.30, z)), V((.25 - .235, -.30, z))
    fr.pose(Matrix.Translation((.25, .26, KELL + 1.33)), auf=1 - blinzel(t, .62), blick=(0, -.15), haende=((hr, (.92, -.30, .10), (-.25, -1, 0), "faust", (-.28, .40, KELL + .98)), (hl, (-.92, -.30, .10), (.25, -1, 0), "faust", (.78, .40, KELL + .98)))); zeig(True, R["gabel"], R["messer"])
    for o, x, p in ((R["gabel"], -1, hr), (R["messer"], 1, hl)): o.matrix_world = Matrix.Translation(p + V((-x * .085, -.030, .015))) @ rot(0, x * 5, 0)
    B.kamera((.25, -1.42, KELL + 1.10), (.25, .0, KELL + 1.06), 33); return dict(GRUEN, unscharf=.3, scharf=1.15, kraft=1.5, vig=.8)


def s29(W, t, u, T):
    """über seine Schulter zur Haustür"""
    W.licht(nacht=.55, abend=.75); F = W.fig["dick"]; F.zeig(True); a = ruck(t, .05, .28); F.pose(ort=(.52, -.98, 0), dreh=mi(20, 84, a), lehn=5, kopf=(0, 12 * a, 0), gesicht=dict(lid=0., blick=(.6, 0), mund=dict(o=.008, b=.022))); B.kamera((-.42, -1.52, 1.72), mi((.8, -.4, 1.3), (2.05, -.60, 1.26), a), 27); return dict(LILA, unscharf=.45, scharf=2.6)


def s30(W, t, u, T):
    """Kette, Schloss, und der Schlüssel baumelt an Opas Finger"""
    W.licht(nacht=.4, abend=.85); R = W.R; F = W.fig["nacht"]; F.zeig(True); a = ruck(t, .12, .22); p = V((1.36, -.95, 1.02 + .16 * a)); F.pose(ort=(1.05, -1.62, 0), dreh=120, lehn=2, hand_r=None, hand_l=(p, (.55, .75, .25), (-.2, -.2, -1), "greif"), ellbogen=(1., .3, -.9)); zeig(True, R["schluessel"]); hd = hand(F, 1); q = hd.matrix_world @ V((.012, -.050, -.125)); w = 26 * math.exp(-t * 1.1) * math.sin(t * 9.5 + .6); R["schluessel"].matrix_world = Matrix.Translation(q) @ rot(w * .4, w, 55); B.kamera((.92, -1.22, 1.13), (2.02, -.62, 1.03), 38); return dict(LILA, unscharf=.35, scharf=.72 if False else 1.15)


def s31(W, t, u, T):
    """er sieht ganz langsam an sich hinunter: vorn der Bauch, das Hemd spannt"""
    W.licht(abend=1., nacht=.3); F = W.fig["dick"]; F.zeig(True); o = V((-.30, -.20, 0)); a = st(T, wt("l21", 1), wt("l21", 7)); b = st(T, wt("l21", 6), wt("l21", 8, True)); at = .05 + .025 * math.sin(T * 6.3); z = zitter(T, .006)
    F.pose(ort=o, dreh=8, atem=at, lehn=-3, kopf=(mi(-6, 30, a), mi(-14, 0, a), 0), hand_l=(o + V((.34, -.20, 1.03)) + z, (-.55, -.75, -.1), (-.8, .4, 0), "offen"), hand_r=(o + V((-.34, -.20, 1.03)) - z, (.55, -.75, -.1), (.8, .4, 0), "offen"), gesicht=dict(lid=mi(.05, .22, a) * (1 - b), lid_u=mi(.2, 0, b), blick=(mi(.5, 0, a), mi(.1, -1., a)), braue=mi(.5, 1., b), wut=-.6, pupille=mi(1., .7, b), mund=dict(o=mi(.004, .016, b), b=.022, k=-.004))); B.kamera(mi((-.16, -1.56, 1.02), (-.18, -1.36, .84), st(u)), mi((-.29, -.25, 1.46), (-.29, -.25, 1.30), st(u)), 28, -4); return dict(ROT, unscharf=.2, scharf=1.1, schatten=(.26, .06, .22))


def n09(W, t, u, T):
    """von der Seite: Er hält sich den Bauch, die Füße sieht er längst nicht mehr, und der mittlere Knopf schießt davon"""
    W.licht(abend=1., nacht=.35); F = W.fig["dick"]; F.zeig(True, ohne=("dick_guertel", "dick_sn", "dick_loch")); zeig(False, W.R["tisch"], bpy.data.objects["k_stuhl"]); o = V((-.30, -.20, 0)); q = max(0., T - wt("l21", 12) + .02); r = ruck(q, 0, .14); at = .06 + .035 * math.sin(T * 7) + .03 * r; z = zitter(T, .006); k = bpy.data.objects["dick_knopf2"]; k0 = V(W.R.setdefault("k0", tuple(k.location)))
    F.pose(ort=o, dreh=4, atem=at, lehn=-4, kopf=(mi(30, 36, u), 0, 0), hand_l=(o + V((.335 + .03 * r, -.12, 1.03 + .02 * r)) + z, (-.10, -.78, .60), (-1, -.05, .05), "offen"), hand_r=(o + V((-.335 - .03 * r, -.12, 1.03 + .02 * r)) - z, (.10, -.78, .60), (1, -.05, .05), "offen"), gesicht=dict(lid=.12, lid_u=.1, blick=(0, -1.), braue=1., wut=-.6, pupille=.7, mund=dict(o=.010 + .010 * r, b=.022, k=-.004)))
    k.location = k0 + V((.04 * q, -1.7 * q, .75 * q - 1.6 * q * q)); k.rotation_euler = (math.radians(90) + 13 * q, 8 * q, 0); B.kamera(mi((1.16, -.62, 1.24), (1.06, -.58, 1.22), st(u)), (-.28, -.37, 1.21), 41, 3); return dict(ROT, unscharf=.25, scharf=1.38, schatten=(.26, .06, .22), kraft=1.45)


def s31_zurueck(W): k = bpy.data.objects.get("dick_knopf2"); k and "k0" in W.R and (setattr(k, "location", W.R["k0"]), setattr(k, "rotation_euler", (math.radians(90), 0, 0)))


def s32(W, t, u, T):
    """die Augen: In beiden Pupillen steht eine Torte"""
    W.licht(mond=.6, kerze=.9, flur=.4); F = W.fig["dick"]; F.zeig(True); a, a2 = ruck(T, wt("l22", 3), .18), ruck(T, wt("l22", 6), .20); F.pose(ort=(.0, -.60, 0), dreh=0, lehn=0, gesicht=dict(blick=(0, 0), lid=mi(.18, -.06, a), lid_u=mi(.2, -.02, a), braue=mi(.2, 1.1, a), wut=-.5 * a, pupille=1 + .55 * a, mund=dict(o=.006 + .022 * a, b=.022))); k = F.weltkopf(0, -.09, .012); T_ = W.R.get("spiegel") or spiegel(W)
    for x, o in zip((-1, 1), T_): p = F.weltkopf(x * F.K.ax, F.K.ay - F.K.r * 1.03, F.K.az); o.matrix_world = Matrix.Translation(p + V((0, -.0015, -.0068 * a2))) @ Matrix.Diagonal((1, .16, 1, 1)) @ rot(24, 0, -52) @ Matrix.Scale(max(.001, .052 * a2), 4); zeig(a2 > .02, o)
    B.kamera(k + V((0, -.52, .0)), k + V((0, 0, -.004)), 74); return dict(ROT, unscharf=.0, kraft=1.5, schatten=(.18, .04, .24))


def spiegel(W):
    """zwei kleine leuchtende Tortenstücke für die Pupillen, von der Seite gesehen"""
    W.R["spiegel"] = [H.torte(f"sp{x}", (0, 0, 0)) for x in (-1, 1)]; br, cr, ro = H.licht_mat("#9a5228", .8), H.licht_mat("#fff0d2", 1.1), H.licht_mat("#ff2418", 1.1); art = dict(l0=br, l1=cr, l2=br, l3=ro, l4=cr, l5=br, l6=cr, haube=cr, kirsche=ro)
    for g in W.R["spiegel"]:
        for o in g.children_recursive:
            o.pass_index = 290; m = art.get(o.name.split("_")[-1])
            if m and o.type == "MESH": o.data.materials.clear(); o.data.materials.append(m)
    return W.R["spiegel"]


def s33(W, t, u, T):
    """ein Riegel nach dem anderen"""
    W.licht(nacht=.75, abend=.35); R = W.R; F = W.fig["nacht"]; F.zeig(True); n = min(2, int(u * 3)); v = u * 3 - n
    for i, s in enumerate(R["riegel"]): s.location.x = -.175 * (1. if i < n else ruck(v, .34, .30) if i == n else 0.)
    s = R["riegel"][n]; z = (1.52, 1.06, .60)[n]; z0 = (1.75, 1.52, 1.06)[n]; a = ruck(v, .0, .30); g = V((-1.19 + s.location.x, YH - .225, mi(z0, z, a))); g.y -= .07 * math.sin(math.pi * a); F.pose(ort=(-.70, .90, 0), dreh=238, hueft=.93 - .16 * n * .5, lehn=10 + 8 * n, hand_r=(g + V((.085, -.075, -.01)), (-.72, .62, .05), (-.55, -.2, -.6), "greif"), hand_l=None, kopf_zu=(-1.2, YH, z, .8), gesicht=dict(lid=.25, mund=dict(k=.014, b=.036))); R["frau"].pose(); fuell(W, (-1.9, .0, 1.7), (-1.1, 1.3, z), 18, "#ffb89a"); B.kamera((-1.62, -.02, 1.50 - .20 * n), (-1.10, 1.42, 1.34 - .30 * n), 34); return dict(ROT, unscharf=.2, scharf=1.5, kraft=1.6)


def s34(W, t, u, T):
    """von ganz unten: Opa mit der Kelle, den Arm um ihn gelegt; vorn heben sich zwei lange Hände"""
    W.licht(tr=1.); R = W.R; x, y, z = R["oben"]; A, D = W.fig["nacht"], W.fig["dick"]; A.zeig(True); D.zeig(True); zeig(True, R["kelle"]); s = zitter(T, .004); w = .5 + .5 * math.sin(T * 7)
    D.pose(ort=(x + .20, y - .04, z), dreh=2, lehn=2, hand_l=(V((x + .43, y - .34, z + 1.18)) + s, (-.2, -.5, .9), (0, -1, .2), "offen"), hand_r=(V((x + .02, y - .36, z + 1.10)) + s, (.2, -.6, .8), (0, -1, .2), "offen"), kopf=(18, 4, -5), schau=(0, -.6, 1.2), gesicht=dict(lid=0., lid_u=0., braue=1., wut=-1., pupille=.55, mund=dict(o=.026 + .006 * w, b=.024, zahn=True, zunge=True))); a = .05 * math.sin(T * 9)
    A.pose(ort=(x - .27, y + .06, z), dreh=6, lehn=10, hand_r=((x - .52, y - .26, z + 1.42 + a), (-.05, -.2, 1), (.6, -.6, 0), "greif"), hand_l=((x + .34, y - .13, z + 1.33), (.6, -.6, -.35), (-.5, -.2, -1), "leg"), kopf=(16, 4, 6), schau=(.1, -.8, 1.0), gesicht=dict(lid=.2, lid_u=.45, braue=.7, mund={**sprich(T, .026, .036), "k": .014})); hd = hand(A, -1); R["kelle"].matrix_world = Matrix.Translation(hd.matrix_world @ V((.010, -.030, -.080))) @ rot(180, 0, 12) @ Matrix.Translation((0, 0, -.14))
    c, zi = V((0, .30, 1.72)), V((0, 2.6, 3.36)); f = (zi - c).normalized(); re = f.cross(V((0, 0, 1))).normalized(); ob = re.cross(f); p = lambda a, b, d: c + f * d + re * a + ob * b; e = st(u, .05, .80); g = ruck(u, .84, .16); fz = .010 * math.sin(T * 11)
    haende = [(p(s_ * (.170 - .075 * g), -.36 + .17 * e + .12 * g + s_ * .012 + (fz if s_ > 0 else 0), .46 - .16 * g), ob + f * (.30 - .15 * g) - re * s_ * (.16 + .25 * g), f, "kralle", p(s_ * .30, -.62, .22)) for s_ in (-1, 1)]; R["frau"].pose(None, haende=haende); B.kamera(c, zi, 26, 2); return dict(ROT, kraft=1.5, vig=.6, schatten=(.18, .04, .22))


def s35(W, t, u, T):
    """frisch bezogen, ein Stück Torte auf der Decke, das Schild: ZIMMER FREI"""
    W.licht(dach=1.25); R = W.R; zeig(True, R["schild"], R["ordentlich"], R["h_teller"], R["h_torte"]); zeig(False, bpy.data.objects["d_decke"]); R["h_stelle"].location = (1.18, .38, DACH + .205); R["schild"].rotation_euler.y = math.radians(3 * math.exp(-t * 3) * math.sin(t * 16)); fuell(W, (.1, -1.0, DACH + 1.1), (.7, .4, DACH + .3), 26, "#ffc080"); B.kamera(mi((.30, -1.45, DACH + .98), (.42, -1.20, DACH + .86), u), (.72, .42, DACH + .40), 36); return dict(LILA, unscharf=.2, scharf=1.9)


def s37(W, t, u, T):
    """durch die Ritze nach unten: Opa löffelt, dann wandern seine Augen kurz nach oben und wieder weg"""
    W.licht(abend=1., dach=.15); cx, cy = SPALT; c = V((cx - .02, cy - .010, DACH + .060)); a = ruck(u, .52, .10) * (1 - ruck(u, .84, .10)); F, h = opa_tisch(W, .16 + .12 * u if a > .02 else t * .9 + .1, T, 1., ort=(.12, .44, 0)); opa_tisch(W, .16 + .12 * u if a > .02 else t * .9 + .1, T, 1., ort=(.12, .44, 0), lehn=mi(9, 2, a), kopf=(mi(12, -44, a), 0, 0), schau=c if a > .4 else (.12, -.4, .85), gesicht=dict(lid=mi(.45, .15, a), braue=.8 * a, mund=dict(k=.012 * a, b=.032 + .008 * a, o=.001, z=-.088)))
    B.kamera(c, (cx, .10, 1.15), 26, 0); return dict(WARM, unscharf=.9, scharf=1.5, vig=.6)


def s38(W, t, u, T):
    """„dünn wie ein Besen“: beide stehen stramm an der Wand; ein Blick zur Seite"""
    W.licht(nacht=.7, abend=.55); R = W.R; F = W.fig["duenn"]; F.zeig(True); zeig(True, R["besen"]); a = ruck(u, .42, .10); F.pose(ort=(-.72, 1.16, 0), dreh=0, lehn=0, hand_l=((-.545, 1.12, .80), (0, -.05, -1), (-1, 0, 0), "ruhe"), hand_r=((-.895, 1.12, .80), (0, -.05, -1), (1, 0, 0), "ruhe"), fuss_l=(-.665, 1.16, 0), fuss_r=(-.775, 1.16, 0), kopf=(2, -24 * a, 0), gesicht=dict(lid=.05 + .7 * blinzel(u, .30) * (t > .1), blick=(-.9 * a, .1), braue=.5 * a, wut=-.5, mund=dict(b=.020, o=.002 + .006 * a, k=-.004)))
    fuell(W, (.3, -1.3, 1.9), (-.85, 1.2, 1.2), 46, "#ffd8b0"); B.kamera((-.80, -1.62, 1.08), (-.875, 1.3, .985), 49); return dict(WARM, unscharf=.12, scharf=2.8, kraft=1.5)


def s39(W, t, u, T):
    """die Sprosse biegt sich unter ihm durch, Staub rieselt"""
    W.licht(nacht=1., abend=.35); R = W.R; F = W.fig["dick"]; F.zeig(True); i = 3; sz = .24 + .285 * i; q_ = T - wt("l09", 2); a = ruck(q_, 0, .22); w = math.exp(-max(0, q_) * 3.2) * math.sin(max(0, q_) * 26) * (q_ > 0); d = .085 * a + .030 * w; zeig(False, R["sprossen"][i]); zeig(True, R["biegt"]); x = np.linspace(-.25, .25, 15); B.rohr_neu(R["biegt"], np.stack([x, 0 * x, sz - d * (1 - (x / .25) ** 2)], 1), .024, 14); LM = R["leiter"].matrix_world; sp = lambda z: LM @ V((0, 0, z))
    P0 = sp(sz + .017 - d * .93); P1 = sp(sz + .285 + .017); y = P1.y - .20; h = mi(.16, 0., ruck(q_, -.17, .17)); F.pose(ort=(-1.66, y, P1.z), dreh=180, hueft=.80, lehn=6, fuss_l=(-1.77, P1.y - .06, P1.z), fuss_r=(-1.66, P0.y - .07, P0.z + h), hand_l=((-1.92, y + .30, P1.z + 1.35), (0, .6, 1), (1, 0, 0), "greif"), hand_r=((-1.40, y + .30, P1.z + 1.20), (0, .6, 1), (-1, 0, 0), "greif"), knie=(0, -1, .4)); zeig(q_ > .02, *R["staub"])
    for k, o in enumerate(R["staub"]): q = max(0, q_ - .02); o.location = sp(sz - .05) + V((-.20 + .05 * k + .03 * math.sin(k * 5), .02 * math.cos(k * 3), -.6 * q * (.4 + .12 * (k % 4)) - 1.1 * q * q))
    fuell(W, (-.6, -2.0, 1.5), (-1.6, -.8, 1.0), 26, "#ffc890"); B.kamera((-1.20, -2.02, sz + .08), (-1.65, -.86, sz + .10), 38, -5); return dict(LILA, unscharf=.3, scharf=1.2, kraft=1.7)


def s41(W, t, u, T):
    """die Kellertür mit den drei Riegeln; von innen ruckt etwas daran, unter dem Spalt wandert ein Schatten"""
    W.licht(nacht=.9); R = W.R; p = (t * 2.1) % 1.; b = max(0., 1 - p / .32) * (1 if t > .08 else 0); r = zitter(T, .015 * b, 1.4); R["kellertuer"].location = (-1.88 + r.x, YH - .055 - .016 * b + r.y * .4, 0); R["kellertuer"].rotation_euler.z = math.radians(-1.7 * b)
    for i, s in enumerate(R["riegel"]): s.location.x = -.006 * b * math.sin(T * 90 + i * 2)
    x = -1.92 + .62 * (.5 - .5 * math.cos(t * 2.6)); zeig(True, *R["schatten_tuer"]); [setattr(o.location, "x", x + .16 * i) for i, o in enumerate(R["schatten_tuer"])]; fuell(W, (-.3, -1.0, 1.9), (-1.45, 1.4, 1.0), 20, "#8aa0ff"); B.kamera(mi((-1.02, -1.10, .62), (-1.16, -.72, .72), u), (-1.44, 1.42, 1.02), 30, 3); return dict(ROT, kraft=1.9, unscharf=.15, scharf=2.3)


def s42(W, t, u, T):
    """Opa drückt das Hochzeitsfoto an sich und schwärmt; daneben starrt der Fremde auf das Bild"""
    W.licht(mond=.5, kerze=1.3); fo = W.R["foto"]; a = st(u, 0, .5); w = 3 * math.sin(T * 2.2); m = Matrix.Translation((.0, .665, .735)) @ rot(-9, 0, w * .5); W.R.setdefault("foto0", fo.matrix_basis.copy()); fo.parent = None; fo.matrix_world = m @ Matrix.Translation((0, 0, -.02))
    im_bett(W, True, kopf=(-4, -6 + w, 10), schau=(-.6, -.6, 1.9), gesicht=dict(lid=.62 + .35 * blinzel(t, .7), lid_u=.5, braue=.7, wut=-.7, mund=dict(k=.017, b=.041, o=.001, z=-.090)), hand_l=(m @ V((.190, -.020, .13)), (-.9, -.25, .15), (0, 1, 0), "leg"), hand_r=(m @ V((-.190, -.020, .19)), (.9, -.25, .10), (0, 1, 0), "leg"))
    F = besucher(W, T, ort=(.74, .62, 0), dreh=262, lehn=24, lampe=False, hand_r=((.50, .84, 1.17), (-.15, .15, 1), (-1, 0, .1), "offen"), hand_l=((.50, .36, 1.19 + .008 * math.sin(T * 23)), (-.15, -.2, 1), (-1, .1, .1), "offen"), kopf=(16, 8, 0), schau=m @ V((0, -.02, .2)), gesicht=dict(lid=0., lid_u=0., braue=1., wut=-.8, pupille=.55, mund=dict(o=.012, b=.022))); fuell(W, (-.4, -.6, 1.3), (.3, .7, 1.2), 9, "#ffc080", .3); B.kamera((.22, -.98, 1.27), (.26, .85, 1.19), 41); return dict(WARM, unscharf=.25, scharf=1.6)


def s43(W, t, u, T):
    """„Der Letzte war ihr zu dünn“: ein Vertreter für Diäten, die Torte vor ihm unberührt; beim Wort „dünn“ klappt der Kiefer auf"""
    W.licht(keller=.55, kellerweit=.8); R = W.R; zeig(True, R["letzter"]); q = max(0., T - wt("l19", 14)); R["tisch_weg"] = [(o, o.hide_render) for o in R["u_tisch"].children_recursive if o.type != "LIGHT"]; [setattr(o, "hide_render", True) for o, _ in R["tisch_weg"]]; a = ruck(q, 0, .14); b = .20 * a + .05 * math.exp(-q * 7) * math.sin(q * 48); R["l_kiefer"].rotation_euler.x = b; R["l_schaedel"].rotation_euler.x = math.radians(9 + 7 * a); fuell(W, (-.1, -.5, KELL + 1.6), (-.66, 1.1, KELL + .5), 44, "#d8f0b0", .3); fuell(W, (-1.6, .2, KELL + .4), (-.6, 1.1, KELL + .6), 9, "#ff8a50", .3); c = mi((-.53, -1.10, KELL + .74), (-.54, -.72, KELL + .72), st(u)); B.kamera(c, (-.54, 1.1, KELL + .52), 33, -3); return dict(GRUEN, unscharf=.2, scharf=1.9, kraft=1.5, vig=.75)


def s44(W, t, u, T):
    """„Kluger Junge“: Opa tippt sich an die Schläfe und strahlt, der Fremde ist erstarrt"""
    W.licht(abend=.9, nacht=.45); p = abs(math.sin(t * 10)) * .020 * (t < .95); D, A = W.fig["dick"], W.fig["nacht"]; D.zeig(True); A.zeig(True); D.pose(ort=(-.42, .05, 0), dreh=12, lehn=0, hand_l=None, hand_r=None, kopf=(-2, 6, 0), schau=(.05, -1.6, 1.4), gesicht=dict(lid=-.02, lid_u=0., braue=1., wut=-1., pupille=.5, mund=dict(o=.007, b=.019, k=-.006)))
    H_ = dict(ort=(.23, .05, 0), dreh=-10, lehn=3, seit=-3, hand_l=None, ellbogen=(.35, -1., -.75), kopf=(2, -8, 7), schau=(-.40, -.1, 1.55), gesicht=dict(lid=.34 + .6 * blinzel(t, .42), lid_u=.5, braue=.55, mund=dict(k=.017, b=.042, o=.002, z=-.090))); A.pose(hand_r=None, **H_); k = A.weltkopf(-.140 - p, -.075, .075); A.pose(hand_r=(k + V((-.105, -.055, -.115)), (.66, .30, .74), (.8, .35, -.6), "zeig"), **H_); fuell(W, (.1, -1.3, 1.9), (-.1, 0, 1.45), 14, "#ffc890"); B.kamera((-.09, -1.72, 1.47), (-.10, .0, 1.42), 38); return dict(ROT, unscharf=.5, scharf=1.65)


def n01(W, t, u, T):
    """auf Zehenspitzen im weiten Bogen um die Kellertür, das Brot an die Brust gedrückt; unter der Tür wandert ein Schatten mit"""
    W.licht(nacht=1.); R = W.R; F = W.fig["duenn"]; F.zeig(True); N = 5; c = V((-1.45, 1.40, 0))
    def pos(a): g = math.radians(mi(-24, -60, a / N)); return c + V((math.cos(g), math.sin(g), 0)) * 1.36, V((math.sin(g), -math.cos(g), 0))
    p, d, fl, fr, e = gang(pos, u * N, .06, .24); dr = richtung(d); r = Matrix.Rotation(math.radians(dr), 3, "Z"); hu = .035 * math.sin(math.pi * e); w = lambda x, y, z: p + r @ V((x, y, 0)) + V((0, 0, z + hu)); q = lambda *a: tuple(r @ V(a)); br = w(.03, -.24, 1.10)
    F.pose(ort=p + V((0, 0, hu)), dreh=dr, hueft=.90, lehn=15, seit=5 * math.sin(math.pi * (u * N)), fuss_l=fl + V((0, 0, .05)), fuss_r=fr + V((0, 0, .05)), kopf=(2, -36, 0), schau=(-1.45, 1.38, .6), hand_l=(br + r @ V((.10, -.01, -.05)), q(-.85, -.35, .2), q(-.2, .9, .3), "greif"), hand_r=(w(-.43, -.22, 1.22 + .05 * math.sin(T * 9)), q(-.7, -.4, .45), q(0, -.3, -1), "ruhe"), gesicht=dict(lid=-.02 + .9 * blinzel(t, .9), lid_u=0., braue=1., wut=-1., pupille=.7, mund=dict(o=.003, b=.019, k=-.009)))
    for _, _, sch in F.beine: sch.matrix_world = sch.matrix_world @ Matrix.Translation((0, 0, .085)) @ rot(32, 0, 0) @ Matrix.Translation((0, 0, -.085))
    b_ = R["laib"]; b_.parent = None; b_.matrix_world = Matrix.Translation(br) @ rot(0, 0, dr) @ rot(0, 24, 0) @ Matrix.Translation((-.02, .01, -.085)); x = mi(-1.30, -1.74, u); zeig(True, *R["schatten_tuer"]); [setattr(o.location, "x", x + .16 * i) for i, o in enumerate(R["schatten_tuer"])]
    fuell(W, (.5, -1.4, 2.1), (-.7, .4, 1.1), 32, "#9ab0ff"); fuell(W, (-1.45, 1.2, .10), (-1.1, .6, .1), 5, "#ff5a3a", .3); B.kamera(mi((-.96, -1.62, 1.62), (-1.02, -1.46, 1.56), u), (-.80, 1.0, .92), 26); return dict(NACHT, kraft=1.8)


def n02(W, t, u, T):
    """er steht an meinem Bett und beugt sich ganz langsam über mich"""
    W.licht(mond=1., flur=.8); F = W.fig["duenn"]; F.zeig(True); a = st(u, .0, .95); at = math.sin(T * 2.4); dr = 222; r = Matrix.Rotation(math.radians(dr), 3, "Z"); o = V((.72, .26, 0)); w = lambda x, y, z: o + r @ V((x, y, 0)) + V((0, 0, z)); q = lambda *b: tuple(r @ V(b))
    F.pose(ort=o, dreh=dr, lehn=mi(10, 33, a), kopf=(mi(4, 16, a), 0, 4), schau=(0, 1.08, .86), hand_l=(w(.20, -.32 - .10 * a, mi(1.02, .98, a)), q(-.1, -.6, -.8), q(0, .8, -.6), "kralle"), hand_r=(w(-.20, -.30 - .10 * a, mi(1.06, 1.00, a)), q(.1, -.6, -.8), q(0, .8, -.6), "kralle"), gesicht=dict(lid=.02, lid_u=0., braue=.7, mund=dict(o=.004, b=.021)))
    im_bett(W, kopf=(24, 8, 0), atem=.02 * at, gesicht=dict(lid=1., lid_u=.1, braue=-.1, mund=dict(o=.006 + .004 * at, b=.020))); fuell(W, (-1.3, .2, 2.0), (.5, .4, 1.4), 26, "#9ab4ff"); B.kamera(mi((-1.50, -1.25, 1.44), (-1.36, -1.05, 1.42), u), (.12, .70, .92), 31); return dict(NACHT, kraft=1.75, unscharf=.12, scharf=2.6)


def n12(W, t, u, T): return s18(W, t, u, T, "duenn")


def n03(W, t, u, T):
    """ich „schnarche“ mit offenem Mund, aber ein Auge lugt hellwach zur Seite"""
    W.licht(mond=1.); p = (t * 1.25 + .1) % 1.; s = st(p, 0, .42) * (1 - st(p, .5, .95)); g = ruck(T, wt("l06", 6) + .25, .25)
    im_bett(W, kopf=(27 - 6 * s, -5, 4), atem=.05 * s, gesicht=dict(lid=(1., mi(.14, .02, g) + .9 * blinzel(t, .55)), blick=(mi(.9, .1, g), mi(.15, -.05, g)), braue=.35 + .4 * g, mund=dict(o=.005 + .030 * s * (1 - .8 * g), b=mi(.026 - .006 * s, .036, g), k=.004 + .014 * g, zahn=True, zunge=s > .4 and g < .5)))
    fuell(W, (-.9, .5, 1.9), (0, 1.2, .8), 15, "#9ab4ff"); B.kamera(mi((.16, .62, 1.99), (.12, .72, 1.86), u), (.0, 1.17, .75), 48, 7); return dict(NACHT, kraft=1.7, vig=.7)


def n04(W, t, u, T):
    """statt der Polizei gibt es Torte: Opa setzt die letzte Kirsche auf"""
    W.licht(abend=1.15, kocht=.3); R = W.R; F = W.fig["opa"]; F.zeig(True); zeig(False, bpy.data.objects["k_stuhl"], R["t_teller"], R["t_suppe"], R["t_brot"]); zeig(True, R["ganztorte"], R["kirsche"]); z0 = .752 + 1.05 * R["ganztorte"]["oben"]; los = wt("l07", 13); a = st(T, wt("l07", 9), los + .05); g = ruck(T, los + .12, .30); p = V((.12 + .05 * (1 - a) * math.sin(T * 5), -.42, mi(z0 + .11, z0, a))); R["kirsche"].location = p; h = p + V((.10 * g, .012, .172 + .05 * g))
    F.pose(ort=(.12, .24, 0), dreh=0, lehn=mi(25, 15, g), hand_r=(h, (.10, -.12, -1), (.75, -.6, 0), "greif"), hand_l=((.46, -.36, .790), (-.35, -1, -.05), (0, 0, -1), "leg"), kopf=(mi(6, -10, g), 0, mi(-7, 4, g)), schau=p if g < .3 else (.12, -1.7, 1.3), gesicht=dict(lid=mi(.10, .28, g), lid_u=.35 * g, braue=mi(.5, .75, g), mund=dict(k=.004 + .014 * g, b=mi(.022, .042, g), o=.004 + .010 * g, zahn=True, zunge=False)))
    B.kamera(mi((.12, -1.62, 1.30), (.12, -1.50, 1.28), st(u)), (.12, -.20, 1.08), 31); return dict(WARM, unscharf=.25, scharf=1.3)


def n05(W, t, u, T):
    """jeden Abend ein bisschen mehr: Zu jedem Wort steht ein Gericht mehr vor der Leiter"""
    W.licht(abend=1.05); R = W.R; ablage(W, "suppe", 9.)
    for i, g in enumerate(R["mehr"]): q = T - wt("l08", 4 + i) + .06; g.scale = (max(.001, ruck(q, 0, .15) * (1 + .22 * math.exp(-max(0, q) * 10) * math.sin(max(0, q) * 42))),) * 3; g.location.z = .10 * (1 - ruck(q, 0, .12)); zeig(q > 0, g)
    B.kamera(mi((-.55, -2.45, .78), (-.62, -2.75, .86), st(u)), (-1.00, -1.02, .27), 31); return dict(WARM, unscharf=.2, scharf=1.6)


def n06(W, t, u, T):
    """hinten steigt er schwerfällig herunter, vorn lege ich den Finger auf die Lippen"""
    W.licht(nacht=.9, abend=.55, dach=.5); D, F = W.fig["dick"], W.fig["nacht"]; D.zeig(True); F.zeig(True); klettert(D, 3.6 - 1.5 * u, .80, 6, .06); c = V((.55, -2.25, 1.44)); o = V((-.16, -1.46, 0)); a = ruck(t, .05, .30); dr = richtung((c - o).normalized()); r = Matrix.Rotation(math.radians(dr), 3, "Z"); q = lambda *b: tuple(r @ V(b))
    k_ = dict(ort=o, dreh=dr, lehn=6, kopf=(4, -6 * (1 - a), 6), schau=c); F.pose(**k_); m = F.weltkopf(0, -.158, -.080); h = m + r @ V((.030, -.018, 0)) + V((0, 0, mi(-.40, -.158, a)))
    F.pose(**k_, hand_l=(h, q(-.10, .02, 1), q(-1, .15, 0), "zeig"), hand_r=None, ellbogen=(1., .1, -1.), gesicht=dict(lid=.22 + .7 * blinzel(u, .72), lid_u=.45, braue=.6, mund=dict(k=.012, b=.030))); fuell(W, (.9, -2.0, 1.9), (-.1, -1.45, 1.4), 20, "#ffd0a0"); B.kamera(c, (-.94, -1.04, 1.40), 30); return dict(LILA, unscharf=.15, scharf=1.6, kraft=1.6)


def n07(W, t, u, T):
    """von innen: lange Finger kratzen an der verriegelten Kellertür herunter"""
    W.licht(tr=1.); R = W.R; x, y, z = R["oben"]; d = R["t_tuer"]; d.rotation_euler.z = math.radians(.8 * math.sin(T * 19)); d.location.z = z + .035; H_ = []
    for s_, v in ((-1, .0), (1, .52)):
        p = (t * 1.55 + v) % 1.; h = mi(1.30, .76, st(p, .06, .70)) if p < .76 else mi(.76, 1.30, st(p, .76, 1.)); ab = .09 * math.sin(math.pi * st(p, .72, 1.)); H_.append((V((s_ * .19 + .008 * math.sin(T * 47 + s_), 2.925 - ab, z + h)), (.05 * -s_, .30, 1), (0, 1, -.25), "kralle", V((s_ * .44, 2.20, z + h - .50))))
    R["frau"].pose(None, haende=H_); fuell(W, (-.5, 1.7, z + 1.5), (0, 3., z + 1.), 20, "#a8e0b8", .3); B.kamera(mi((.05, 1.20, z + .40), (.0, 1.36, z + .48), u), (0, 2.98, z + .84), 27, 3); return dict(ROT, kraft=1.6, vig=.8, schatten=(.18, .04, .22))


def n10(W, t, u, T):
    """er rennt zur Haustür und rüttelt daran"""
    W.licht(nacht=.5, abend=.9); F = W.fig["dick"]; F.zeig(True); N = 5; q = min(1., u / .72); an = ruck(u, .70, .10); d = V((1.86, .30, 0)).normalized(); pos = lambda a: (V((-.36, -1.04, 0)).lerp(V((1.50, -.74, 0)), min(1., max(-.12, a / (N - .5)))), d)
    p, _, fl, fr, e = gang(pos, min(N - .001, q * N), .09, .24); dr = richtung(d); r = Matrix.Rotation(math.radians(dr), 3, "Z"); w = lambda x, y, z: p + r @ V((x, y, 0)) + V((0, 0, z)); k = lambda *b: r @ V(b); hu = .05 * math.sin(math.pi * e) * (1 - an); z = zitter(T, .022) * an; s_ = math.sin(q * N * math.pi)
    zl, zr = (w(x * .34, -.34 - .16 * x * s_, 1.30 + .12 * x * s_).lerp(V((2.10, -.70 + x * .17, 1.22 + .06 * x)), an) + z for x in (1, -1)); F.pose(ort=p + V((0, 0, hu)) + z * .5, dreh=dr, lehn=mi(15, 8, an), seit=6 * s_ * (1 - an), fuss_l=fl, fuss_r=fr, hand_l=(zl, k(.2, -.6, 1) if an < .5 else V((.25, 0, 1)), k(0, -1, 0) if an < .5 else V((1, 0, -.2)), "offen"), hand_r=(zr, k(-.2, -.6, 1) if an < .5 else V((.25, 0, 1)), k(0, -1, 0) if an < .5 else V((1, 0, -.2)), "offen"), kopf=(4, 8 * s_, 0))
    B.kamera(mi((-1.30, -1.48, 1.42), (-1.02, -1.40, 1.38), st(u)), (1.75, -.74, 1.08), 28); return dict(LILA, unscharf=.15, scharf=2.4, kraft=1.5)


def n11(W, t, u, T):
    """die Leiter knarrt wieder, aber es sind andere Füße: rote Gummistiefel"""
    W.licht(nacht=1., dach=.7); R = W.R; F = W.fig["duenn"]; F.zeig(True); klettert(F, 5.3 - 2.4 * u); b = R.get("neu") or R.setdefault("neu", stoff_neu()); L = [(bein, b["hose"]) for _, bein, _ in F.beine] + [(bpy.data.objects["duenn_" + n], b["mantel"]) for n in ("parka", "kapuze")] + [(o, b["mantel"]) for _, o, *_ in F.arme]; R["farb0"] = [(o, o.data.materials[0]) for o, _ in L]
    for o, m in L: o.data.materials[0] = m
    for (_, _, sch), g in zip(F.beine, R["gummi"]): g.matrix_world = sch.matrix_world.copy(); zeig(False, *sch.children); zeig(True, g)
    fuell(W, (-.5, -2.0, 1.9), (-1.6, -.8, 1.3), 28, "#8aa0ff"); B.kamera((-.62, -1.92, .62), (-1.64, -.84, 1.42 - .36 * u), 31); return dict(NACHT, unscharf=.35, scharf=1.5, kraft=1.9)


def stoff_neu(): return dict(hose=H.M.streif("#8a8f9c", "#4a4f60", 12, "karo", .5), mantel=H.M.stoff("#2c2838", .5, 12.))


def s36(W, t, u, T):
    """durch die Ritze nach unten: Opa allein am Tisch, eine Torte vor sich; er sieht hoch zu uns"""
    W.licht(abend=1., dach=.15); R = W.R; zeig(False, R["t_suppe"], R["t_brot"]); zeig(True, R["t_torte"], R["gabel"]); R["t_torte"].location.z = .765; a = ruck(T, wt("l26", 3) - .05, .22); cx, cy = SPALT; c = V((cx - .02, cy - .010, DACH + .060)); F = W.fig["opa"]; F.zeig(True)
    F.pose(ort=(.12, .44, 0), hueft=.50, lehn=mi(12, 2, a), fuss_l=(.24, -.05, 0), fuss_r=(0, -.05, 0), hand_r=((-.13, -.12, .93), (.35, -.7, -.1), (.2, .4, -1), "greif"), hand_l=((.42, -.12, .80) if a < .5 else (.44, .02, 1.16 + .02 * math.sin(T * 14)), (-.3, -1, -.05) if a < .5 else (.1, -.2, 1), (0, 0, -1) if a < .5 else (0, -.2, .9), "leg"), kopf=(mi(14, -46, a), 0, 0), schau=c if a > .3 else (.12, -.4, .85), gesicht=dict(lid=mi(.4, .12, a) + .75 * blinzel(T, wt("l26", 6, True) + .35), braue=.8 * a, mund=dict(k=.017, b=.042, o=.001, z=-.090))); hd = hand(F, -1); p = hd.matrix_world @ V((.010, -.030, -.085)); d = (V((.10, -.40, .86)) - p).normalized(); R["gabel"].matrix_world = Matrix.Translation(p) @ d.to_track_quat("Z", "X").to_matrix().to_4x4()
    B.kamera(c, (cx + .0, .10, 1.15), 26, 0); return dict(WARM, unscharf=.9, scharf=1.5, vig=.6)
