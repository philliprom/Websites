"""Regie: Welten (Kulisse + Figuren + Requisiten) und alle Einstellungen. Jede Einstellung ist eine Funktion f(W, t, u, T):
t = Sekunden seit Beginn der Einstellung, u = 0…1, T = Zeit im Video (für Mundbewegung nach Lautstärke)."""
import json
import math
import os

import bpy
import numpy as np
from mathutils import Matrix, Vector

import bau as B
import cast as C
import dinge as D
import kulissen as Q
import haus as H
import orte as O
from bau import beulig, ell, kap, kas, knete, licht_mat, mat, ring, weg, zus
from einstellungen import PLAN  # noqa: F401
from haus import ANTON, HAND, NUNITO  # noqa: F401

HIER = os.path.dirname(os.path.abspath(__file__)); S = math.sin; PI = math.pi; O.HAUT = ("#e6a47c", "#efb795", "#c98660", "#d79a78", "#e2a07c", "#b98058")
_l = HIER + "/build/laut.npy"; LAUT_ = np.load(_l) if os.path.exists(_l) else None                     # Lautstärke der Stimme je 1/60 s, 0…1


def laut(T):
    if LAUT_ is None: return .5 + .5 * S(T * 26) * S(T * 3.1)
    i = int(T * 60); return float(LAUT_[min(max(i, 0), len(LAUT_) - 1)])


# ------------------------------------------------------------------ Rechnen
def V(*a): return Vector(a)
def mix(a, b, u): return a + (b - a) * u
def mixv(a, b, u): return Vector(a) + (Vector(b) - Vector(a)) * u
def weich(u): u = min(1., max(0., u)); return u * u * (3 - 2 * u)
def aus(u, p=3): u = min(1., max(0., u)); return 1 - (1 - u) ** p
def ein(u, p=3): u = min(1., max(0., u)); return u ** p
def von(t, a, b): return min(1., max(0., (t - a) / max(b - a, 1e-6)))
def feder(u, w=2.2, d=5.): return 1 - math.exp(-d * u) * math.cos(w * 2 * PI * u) if u > 0 else 0.


def setz(o, ort, rz=0., rx=0., ry=0., g=1.):
    M = Matrix.Translation(ort) @ Matrix.Rotation(math.radians(rx), 4, "X") @ Matrix.Rotation(math.radians(ry), 4, "Y") @ Matrix.Rotation(math.radians(rz), 4, "Z"); o["_"] = 1; o.matrix_world = M @ Matrix.Scale(g, 4); return M


def griff(M, p=(0, -.247, .022)): return M @ Vector(p), M.to_3x3() @ Vector((0, 1, 0))


# ------------------------------------------------------------------ Zeiten aus Zeitleiste und Schnittplan
_t, _p = HIER + "/timeline.json", HIER + "/build/plan.json"; _TL = json.load(open(_t))["zeilen"] if os.path.exists(_t) else {}; _PL = json.load(open(_p)) if os.path.exists(_p) else {}
def TW(z, k): return _TL[z]["woerter"][k][1] if z in _TL else TA(z) + .28 * k                          # Beginn eines Wortes im Video
def TA(sid): return _PL.get("start", {}).get(sid, 0.)                                                  # Beginn einer Einstellung
def TD(sid): return _PL.get("dauer", {}).get(sid, 1.3)                                                 # Dauer einer Einstellung


# ------------------------------------------------------------------ Mimik
def kau(t, s=1., tempo=2.5, stark=1.):
    p = t * tempo * 2 * PI; return dict(mund=dict(b=.036 + .007 * S(p), o=.004 + .005 * max(0, S(p)) * stark, k=-.004, x=.011 * S(p * .5) * stark, z=-.117), backe=s * (.92 + .10 * S(p)))


def red(T, b=.056, o=.055, k=.0, zahn=True, fest=None):
    a = laut(T) if fest is None else fest; return dict(b=b * (1 - .12 * a), o=.006 + o * a, k=k, zahn=zahn, zunge=True)


def lid(t, grund=.16, s=0.):
    """Blinzeln"""
    x = (t * .37 + s * .29) % 1.; return grund + (1 - grund) * max(0., 1 - abs(x - .5) / .035)


def atem(t, s=0.): return 1 + .007 * S(t * 2.4 + s)


OFFEN = dict(b=.036, o=.050, k=0, zahn=False, zunge=False)                                             # Schreck
STRICH = dict(b=.036, o=.0, k=-.002)
SCHMOLL = dict(b=.042, o=.0, k=-.018)
LACH = dict(b=.066, o=.045, k=.024, zahn=True, zunge=True, z=-.110)
LAECHELN = dict(b=.058, o=.0, k=.024, z=-.113)
WEIN = dict(b=.050, o=.016, k=-.022, zahn=True)


class Welt:
    def __init__(s, name):
        s.name, s.f, s.d, s._k, s.sicht = name, {}, {}, {}, None

    def kinder(s, o):
        if o.name not in s._k: s._k[o.name] = [o] + list(o.children_recursive)
        return s._k[o.name]

    def da(s, *namen):
        """genau diese Figuren und losen Requisiten zeigen"""
        if s.sicht == namen: return
        s.sicht = namen
        for k, f in s.f.items(): f.zeig(k in namen)
        for k, o in s.d.items():
            for x in (o if isinstance(o, list) else s.kinder(o)): x.hide_render = k not in namen

    def neu(s): s.sicht = None

    def schild(s, k, an):
        """Namensschild am Stiel zeigen oder verstecken"""
        for x in s.kinder(s.d[k]):
            if "_fzettel" in x.name or "_fname" in x.name: x.hide_render = not an


HUB = {}                                                                                               # {Bild: (Anfang, Ende)} Bild um so viele Punkte (bei 1920 Höhe) anheben; unten je Welt eingetragen


# ================================================================== Hilfen
def tropfen(name="x_tr", n=8, r=.0125):
    """Tränen in Tropfenform: unten rund, oben spitz, kräftig hellblau (durchsichtige Kugeln wirken wie Seifenblasen)"""
    P = [(max(0., a * r), b * r) for a, b in ((0, -1), (.38, -.92), (.71, -.71), (.92, -.38), (1, 0), (.93, .42), (.74, .86), (.50, 1.28), (.26, 1.66), (.08, 1.95), (0, 2.05))]
    return [B.dreh(f"{name}{i}", P, mat("#6fc4ff", .06, 0, glanz=1., leucht=.25), n=24, zu=False) for i in range(n)]


def weint(W, f, t, n=4, spritz=0, k="traene", x=.085):
    """Tränen: n laufen über die Backen, spritz fliegen im Bogen zur Seite weg"""
    for i, o in enumerate(W.d[k]):
        s = -1 if i % 2 else 1
        if i < n: p = (t * .75 + i * .27) % 1.; o.location = f.mundpunkt(s * (x + .012 * S(i)), -.030 - .135 * p, .007); o.scale = (1.1, .75, 1.15)
        elif i < n + spritz: p = (t * 1.9 + i * .31) % 1.; o.location = f.kopfpunkt(s * (.13 + .22 * p), -.13 - .05 * p, .06 + .22 * p - .52 * p * p); o.scale = (1.1, 1.1, 1.1)
        else: o.scale = (.01,) * 3


def steht(W, k, t, **w): w.setdefault("stauch", atem(t, len(k))); f = W.f[k]; f.pose(**w); return f


def gehen(f, x, y, t, dreh=0, tempo=1.7, z=0., **w):
    p = t * tempo * 2 * PI; c, s = math.cos(math.radians(dreh)), S(math.radians(dreh)); fu = []
    for dx, ph in ((-.10, 0), (.10, PI)): v = .14 * S(p + ph); fu.append(V(x + dx * c + v * s, y + dx * s - v * c, z + .05 * max(0, math.cos(p + ph))))
    f.pose(ort=(x, y, z + .015 * abs(S(p))), dreh=dreh, fuesse=fu, **w)


def zehen(f, grad=34):
    """nach pose(): Füße auf die Spitzen stellen"""
    for _, t, u in f.beine:
        alt = u.matrix_world @ Vector((0, 0, .07)); u.matrix_world = u.matrix_world @ Matrix.Translation((0, -.10, .02)) @ Matrix.Rotation(math.radians(grad), 4, "X") @ Matrix.Translation((0, .10, -.02))
        weg_ = np.array(u.matrix_world @ Vector((0, .012, .066)) - alt); V_ = np.empty(len(t.data.vertices) * 3, np.float32); t.data.vertices.foreach_get("co", V_); V_ = V_.reshape(-1, 3)     # das Hosenbein folgt dem Knöchel
        w = np.minimum(np.arange(len(V_)) // 18, 13) / 13.; t.data.vertices.foreach_set("co", (V_ + weg_[None] * (w ** 2)[:, None]).astype(np.float32).ravel()); t.data.update()


def ferse(f, seite, grad):
    """nach pose(): ein Fuß dreht um die Ferse, + = Zehen nach unten, Sohle nach hinten (Tritt nach hinten); seite 1 = die von hand_l"""
    for x, t, u in f.beine:
        if x * seite < 0: continue
        alt = u.matrix_world @ Vector((0, 0, .07)); u.matrix_world = u.matrix_world @ Matrix.Rotation(math.radians(grad), 4, "X")
        weg_ = np.array(u.matrix_world @ Vector((0, 0, .07)) - alt); V_ = np.empty(len(t.data.vertices) * 3, np.float32); t.data.vertices.foreach_get("co", V_); V_ = V_.reshape(-1, 3)
        w = np.minimum(np.arange(len(V_)) // 18, 13) / 13.; t.data.vertices.foreach_set("co", (V_ + weg_[None] * (w ** 1.5)[:, None]).astype(np.float32).ravel()); t.data.update()


def konfetti(W, K, t, an=True, boden=0.):
    for o, p, r, v in K: o.hide_render = not an; o.location = V(p.x + .06 * S(t * 2 + p.y * 9), p.y, boden + (p.z - boden - t * v) % (3.3 - boden)); o.rotation_euler = tuple(r * t)


# ================================================================== Lage und Haltung
def rel(ort, dreh, rechts, vor, hoch):
    """Punkt neben einer Figur bei ort, die um dreh gedreht steht (rechts, vorn aus ihrer Sicht, Höhe über ihrem Boden)"""
    w = math.radians(dreh); c, s = math.cos(w), S(w); return V(ort[0] - rechts * c + vor * s, ort[1] - rechts * s - vor * c, ort[2] + hoch)


def nah(ort, dreh, seite, vor, hoch):
    """wie rel, aber seite zählt wie bei den Armen: + ist die Seite von hand_l, − die von hand_r. Für Hände immer nah nehmen, sonst läuft der Arm quer durch den Körper"""
    return rel(ort, dreh, -seite, vor, hoch)


def lage(o, ort, rz=0., rx=0., ry=0., g=1.):
    M = Matrix.Translation(ort) @ Matrix.Rotation(math.radians(rz), 4, "Z") @ Matrix.Rotation(math.radians(rx), 4, "X") @ Matrix.Rotation(math.radians(ry), 4, "Y") @ Matrix.Scale(g, 4); o.matrix_world = M; return M


def im_mund(W, f, k="schnuller", g=1.25):
    """Schnuller zwischen die Lippen"""
    p = f.mundpunkt(0, -.118, .004); W.d[k].matrix_world = Matrix.Translation(p) @ f.K.to_3x3().normalized().to_4x4() @ Matrix.Scale(g, 4)


def verschraenkt(f, ort, dreh):
    """Arme vor der Brust verschränkt"""
    h = f.sp["hoch"]; b, t = f.sp["breite"], f.sp["tiefe"] + f.sp["bauch"] * .8; z = (f.sp["hueft"] + .235) * h; return dict(hand_l=rel(ort, dreh, b * .62 * h, (t + .085) * h, z + .020), hand_r=rel(ort, dreh, -b * .62 * h, (t + .060) * h, z - .030), richt_l=rel((0, 0, 0), dreh, 1, .15, .12), richt_r=rel((0, 0, 0), dreh, -1, .15, .02), flaeche_l=rel((0, 0, 0), dreh, 0, -1, 0), flaeche_r=rel((0, 0, 0), dreh, 0, -1, 0), ellbogen=(1.1, -.25, -.55))


def stapel(W, M, welche=("k1", "k2", "k3"), dreh=(0, 0, 0), wackel=0., t=0.):
    """Kartons auf der Sackkarre; dreh = Drehung jedes Kartons gegen die Karre"""
    for i, k in enumerate(welche): z = .068 + .432 * i; W.d[k].matrix_world = M @ Matrix.Translation((wackel * .030 * i * S(t * 9), -.30 + wackel * .018 * i * S(t * 7 + 1), z)) @ Matrix.Rotation(math.radians(dreh[i] + (3, -4, 5)[i]), 4, "Z") @ Matrix.Rotation(wackel * .035 * i * S(t * 9 + .4), 4, "Y"); H.klappen(W.d_klappen[k], 0.)


def kartons(W, art=("k1", "k2", "k3")):
    W.d_klappen = {}
    for k, z, w in (("k1", ("MONTAGE",), {}), ("k2", ("NEBEN-", "KOSTEN"), {}), ("k3", ("NICHT", "ÖFFNEN"), dict(loch=True))):
        if k in art: W.d[k], W.d_klappen[k] = H.kiste("x_" + k, z if k != "k3" else ("BLOSS NICHT ÖFFNEN",), ("#c9995c", "#bd8a4e", "#cfa269")[int(k[1]) - 1], **w)


def leute(name, art, orte, blick, n=8, s=5, streu=12.):
    M = O.menge(name, [O.mensch(f"{name}_a{i}", i, art) for i in range(n)], orte, blick, s, streu); [setattr(o, "hide_render", True) for o, *_ in M]; return M


def haufen(x0, x1, y0, y1, d=.60, s=4):
    """gestaffelte Plätze für eine Menge"""
    q = np.random.default_rng(s); L = []; y, k = y0, 0
    while y <= y1:
        x = x0 + (.5 * d if k % 2 else 0)
        while x <= x1: L.append((x + q.uniform(-.08, .08), y + q.uniform(-.08, .08))); x += d
        y += d * .82; k += 1
    return L


def toben(M, t, hoch=.06, tempo=1.5):
    for o, x, y, p in M: o.location = (x, y, hoch * abs(S(t * tempo * PI + p)))


# ================================================================== Haustür von außen
KN = V(.735, 1.664, 1.225)                                                                             # Klingelknopf


def w_tuer():
    W = Welt("tuer"); W.R = R = H.vordertuer(); W.f["neu"] = C.figur("neu"); W.f["du"] = C.figur("du"); W.f["zz"] = C.figur("zz"); W.d["karre"] = H.karre("x_ka"); kartons(W); W.d["schnuller"] = H.schnuller("x_sn"); W.d["zettel"] = H.bildflaeche("x_ze", .36, .448, Q.T + "zettel.png", rau=.85); W.d["klebe"] = B.kasten("x_kb", (.13, .004, .035), mat("#dfe7ee", .3, 0, glanz=.5), rund=.001)
    sn = mat("#f2f6ff", .75, .35, 40); q = np.random.default_rng(3); W.brocken = [(knete(f"x_br{i}", beulig(ell((0, 0, 0), q.uniform(.025, .075)), .008, .05, i), sn, .009), q.uniform(-.42, .42), q.uniform(0, .10), q.uniform(-.5, .5), q.uniform(0, .12)) for i in range(22)]; W.d["brocken"] = [b[0] for b in W.brocken]
    W.d["haube"] = knete("x_hb", beulig(ell((0, 0, 0), (.115, .115, .050)), .010, .08, 2), sn, .009); dk = mat("#aebadb", .95, 0); sp = []
    for i in range(9):                                                                                 # Reifenspur und kleine Füße, die von der Tür wegführen
        for s in (-1, 1): sp.append(B.kasten(f"x_rs{i}{s}", (.052, .30, .004), dk, (.30 + s * .235 + .060 * i, .62 - .27 * i, .0255), .001, None, (0, 0, 12))); a = B.zyl(f"x_fs{i}{s}", .034, .003, dk, (.26 + s * .055 + .060 * i, .62 - .27 * i + s * .06, .0255), n=16); a.scale = (.8, 1.45, 1); sp.append(a)
    for o in sp: o.visible_shadow = False
    W.d["spur"] = sp; W.menge = leute("x_le", "wut", haufen(-2.3, 2.3, -3.1, .75, .62), 180); W.d["leute"] = [m[0] for m in W.menge]; W.licht = B.lampe("x_ml", "AREA", (.6, -5.2, 3.6), 0, "#ffd9a6", 1.6, (0, .4, .8)); W.tafeln = []
    for i, (z, x, y, f, tx) in enumerate(((("AUFMACHEN!",), -.62, -.55, "#fff6e2", "#c23a2e"), (("GEBT UNS", "2027!"), .60, -1.10, "#f6c53a", "#23262c"), (("MEINE PIZZA", "IST KALT!"), -.30, .42, "#fff6e2", "#23262c"), (("ICH HAB", "URLAUB!"), .95, .30, "#8ec5ea", "#23262c"))):
        s = B.leer(f"x_ta{i}", (x, y, 0)); B.kasten(f"x_tb{i}", (.62, .02, .40), mat(f, .8, .05), (0, 0, 1.86), .008, s); B.zyl(f"x_ts{i}", .014, 1.7, mat("#b98a55", .7, .2), (0, .012, .2), s, n=10); [B.schrift(f"x_tt{i}{k}", w, mat(tx, .7, 0), .15 if len(z) == 2 else .19, (0, -.012, 1.86 + (.085 - .17 * k if len(z) == 2 else 0)), (90, 0, 0), s, .001, ANTON, breit=.54) for k, w in enumerate(z)]; W.tafeln.append((s, x, y, i * 1.3)); W.d[f"tafel{i}"] = s
    return W


def tuer(W, grad): W.R["tuer"].rotation_euler = (0, 0, math.radians(grad)); W.R["flurlicht"].data.energy = 16 if abs(grad) > 4 else 0


def a01(W, t, u, T):
    """Haken: ein Baby mit Schärpe 2027 springt nach der Klingel und kommt nicht ran"""
    W.da("neu", "karre", "k1", "k2", "k3", "schnuller"); tuer(W, 0); M = lage(W.d["karre"], (-.36, 1.02, 0), -18); stapel(W, M, dreh=(24, 10, 34)); p = (t * 1.95 + .22) % 1.; h = .30 * 4 * p * (1 - p); sq = max(0., 1 - min(p, 1 - p) / .10) * .13; f = W.f["neu"]; o = V(.44, 1.24, h)
    f.pose(ort=o, dreh=16, seit=-7, stauch=1 - sq + .10 * (h > .05), blick=(.70, .42), kopf_zu=(*KN, .20), kopf=(-8, 0, -9), hut="party", lid=.02, wut=.55, braue=.35, mund=dict(b=.040, o=.0, k=-.006), hand_l=V(.655, 1.50, h + .735), richt_l=(.25, .35, 1), form_l="offen", flaeche_l=(0, 1, 0), hand_r=V(.13, 1.16, h + .30), richt_r=(-.8, 0, .3), fuesse=[o + V(-.05, .02, 0), o + V(.075, .03, .10 * (h > .05))])
    im_mund(W, f); B.kamera(mixv((.80, -.92, .62), (.80, -.66, .64), u), mixv((.35, 1.40, .86), (.41, 1.40, .88), u), 33, 2)


def a02(W, t, u, T):
    """von oben, aus Sicht der Klingel: die Finger zappeln eine Handbreit darunter"""
    W.da("neu", "schnuller"); tuer(W, 0); f = W.f["neu"]; w = S(t * 21) * .014; o = V(.62, 1.30, .05 + .012 * S(t * 13)); f.pose(ort=o, dreh=52, lehn=0, schau=(1.0, .72, 1.75), kopf_zu=(1.0, .72, 1.75, .95), kopf=(-14, 0, 4 * S(t * 9)), hut="party", lid=.0, lid_r=.30, wut=1., braue=.2, mund=dict(b=.036, o=0, k=-.010), hand_l=V(.745 + w, 1.50, .865 + .02 * S(t * 11)), richt_l=(.12, .15, 1), form_l="offen", flaeche_l=(0, 1, 0), hand_r=V(.42, 1.08, .36), richt_r=(-.7, -.3, .4), fuesse=[o + V(-.05, .02, -.02), o + V(.06, .03, -.02)])
    zehen(f, 30); im_mund(W, f); B.kamera(mixv((1.10, .62, 1.62), (1.05, .72, 1.58), u), mixv((.66, 1.42, .80), (.66, 1.42, .83), u), 26, -4)


def a03(W, t, u, T):
    """also tritt es dagegen: Es schlägt nach hinten aus wie ein Esel, die Tür bebt, der Schnee vom Vordach landet auf ihm"""
    W.da("neu", "schnuller", "brocken", "haube"); k = .26; a = ein(von(t, .06, k), 2); r = weich(von(t, k + .06, k + .36)); f = W.f["neu"]; D = 30; o = V(-.02, 1.36, .05); b = math.exp(-7 * max(0, t - k)) * (t > k); tuer(W, 2.2 * S((t - k) * 46) * b)
    s_ = a * (1 - r); steh = nah(o, D, .062, 0, 0); fuss = mixv(mixv(nah(o, D, .062, .15, .09), V(.06, 1.675, .27), a), steh, r)
    getroffen = t > k + .40; f.pose(ort=o, dreh=D, lehn=mix(mix(-7, 20, a), 4, r), stauch=1 - .16 * math.exp(-9 * max(0, t - k - .40)) * getroffen, schau=(.30, -.30, 1.10) if getroffen else (.70, -.60, .62), kopf_zu=(.60, -.30, .74, .85), kopf=(-5 if getroffen else 0, 0, 0), hut="party", lid=.42 if getroffen else .04, wut=.55 if getroffen else 1., braue=.1, mund=STRICH, hand_l=nah(o, D, .27, .10 + .06 * s_, .40 + .08 * s_), hand_r=nah(o, D, -.27, .10 + .06 * s_, .40 + .08 * s_), richt_l=(.8, -.2, .6), richt_r=(-.8, -.6, .5), form_l="faust", form_r="faust", fuesse=[nah(o, D, -.062, 0, 0), fuss]); ferse(f, 1, 88 * s_); im_mund(W, f)
    for i, (x, bx, by, d, dt) in enumerate(W.brocken):
        z = 1.97 - 4.9 * max(0., t - k - dt) ** 2 * 1.2; x.hide_render = t < k + dt; x.location = (bx * .9, 1.15 + by * .9 + d * .12, max(z, .04 + .02 * (i % 3))); x.rotation_euler = (t * 5 * d, t * 7 * d, 0)
    W.d["haube"].hide_render = not getroffen
    if getroffen:                                                                # Schnee bleibt auf Kopf, Hutspitze, Schultern und Schnuller liegen
        W.d["haube"].matrix_world = Matrix.Translation(f.K @ V(-.085, -.055, .150)) @ f.K.to_3x3().normalized().to_4x4() @ Matrix.Rotation(math.radians(-24), 4, "Y") @ Matrix.Diagonal((1.05, 1.05, 1.5, 1))
        for (x, *_), (p, g) in zip(W.brocken[-5:], ((f.K @ V(.10, -.06, .165), 1.0), (nah(o, D, .125, .0, .395), 1.1), (nah(o, D, -.125, .0, .395), 1.0), (f.mundpunkt(0, -.16, .035), .55), (f.K @ V(.03, .0, .44), .95))):
            x.hide_render = False; x.location = p; x.scale = (g * .06 / max(.02, max(x.dimensions) / 2 / max(x.scale)),) * 3
    else:
        for x, *_ in W.brocken[-5:]: x.scale = (1, 1, 1)
    W.R["dachschnee"].hide_render = t > k + .10; B.kamera(mixv((.78, -.34, .74), (.70, -.22, .76), u), (.02, 1.36, .56), 31, 1.8 * S(t * 40) * b)


def g08(W, t, u, T):
    """es sitzt draußen auf seinen Kisten und zuckt mit den Schultern"""
    W.da("neu", "karre", "k1", "k3", "schnuller"); tuer(W, 0); lage(W.d["k1"], (.0, .98, .02), 5); H.klappen(W.d_klappen["k1"], 0); M = lage(W.d["karre"], (-.86, 1.12, 0), -20); stapel(W, M, ("k3",), (20,)); f = W.f["neu"]; q = S(PI * von(t, .55, 1.15)); o = V(0, .92, .325); f.pose(ort=o, dreh=0, lehn=-3, seit=2 * S(t * 2), kopf=(0, 0, 12 * q), blick=(.0, .1), lid=.46, wut=.35, braue=.1 + .7 * q, mund=STRICH, hut="party", fuesse=[V(-.115, .595, .455 + .022 * S(t * 7)), V(.115, .595, .455 - .022 * S(t * 7))], **{**verschraenkt(f, o + V(0, 0, .02 * q), 0)}); [ferse(f, x, -68) for x in (-1, 1)]; im_mund(W, f)
    B.kamera(mixv((.10, -1.02, .92), (.06, -.78, .90), u), (-.02, 1.0, .72), 33)


def i01(W, t, u, T):
    """halb Deutschland steht vor deiner Tür"""
    W.da("leute", "tafel0", "tafel1", "tafel2", "tafel3"); tuer(W, .5 * S(t * 31)); toben(W.menge, t, .07, 2.6); W.licht.data.energy = 150
    for s, x, y, p in W.tafeln: s.matrix_world = Matrix.Translation((x, y, .05 * abs(S(t * 7 + p)))) @ Matrix.Rotation(math.radians(7 * S(t * 6 + p)), 4, "Y")
    B.kamera(mixv((.25, -4.9, 2.75), (.10, -4.0, 2.55), aus(u, 2)), mixv((0, 1.0, 1.10), (0, 1.6, 1.15), u), 31, 1.2 * S(t * 9))


def j02(W, t, u, T):
    """weg: nur der Schnuller und die Spur im Schnee"""
    W.da("schnuller", "spur"); tuer(W, 0); lage(W.d["schnuller"], (.07, 1.02, .085), 28, -74, 0, 1.55); B.kamera(mixv((.72, -1.05, 1.18), (.55, -.70, 1.02), u), mixv((.24, .62, .02), (.16, .86, .02), u), 33, 3)


def j03(W, t, u, T):
    """du schaust um die Tür: da klebt ein Zettel"""
    W.da("du", "zettel", "klebe"); tuer(W, 34); w = math.radians(34); P = V(-.43, 1.74, 0) + V(math.cos(w), S(w), 0) * .43 + V(S(w), -math.cos(w), 0) * .062; W.d["zettel"].matrix_world = Matrix.Translation(P + V(0, 0, .85)) @ Matrix.Rotation(w, 4, "Z") @ Matrix.Rotation(math.radians(-4 + 1.5 * S(t * 3)), 4, "Y"); W.d["klebe"].matrix_world = W.d["zettel"].matrix_world @ Matrix.Translation((0, -.004, .222)); a = weich(von(t, .10, .40)); f = W.f["du"]; K = P + V(0, 0, .90); o = V(mix(.27, .35, a), mix(1.93, 1.96, a), 0)
    # steht beim Schnitt schon in der Tür, dreht den Kopf zum Zettel und lehnt sich an: Seitlich hereinrutschen ginge mitten durch den Pfosten, darum auch der linke Arm erst hinter dem Rücken
    f.pose(ort=o, dreh=-14, lehn=mix(19, 15, a), seit=mix(6, 9, a), stauch=atem(t), blick=(mix(.55, -.80, a), mix(-.10, -.42, a)), kopf_zu=(*K, .30 * a), kopf=(mix(-2, 6, a), 0, mix(2, 12, a)), lid=mix(.04, .26, a), braue=mix(1., .6, a), mund=dict(b=.036, o=.012, k=-.006), hand_l=nah(o, -14, mix(.04, .20, a), mix(-.16, .02, a), mix(.46, .50, a)), form_l="faust", richt_l=(0, -.2, -1), ellbogen=(mix(.3, 1., a), mix(1., .35, a), mix(-.6, -.8, a))); B.kamera(mixv((-.56, -.62, 1.16), (-.48, -.44, 1.14), u), mixv((.10, 1.75, .96), (.08, 1.80, .97), u), 34)


def j04(W, t, u, T):
    """der Zettel, groß"""
    W.da("zettel", "klebe"); tuer(W, 0); W.d["zettel"].matrix_world = Matrix.Translation((0, 1.690, .85)) @ Matrix.Rotation(math.radians(-3), 4, "Y"); W.d["klebe"].matrix_world = W.d["zettel"].matrix_world @ Matrix.Translation((0, -.004, .222)); B.kamera(mixv((.05, .84, .86), (.03, .98, .86), aus(u)), (.0, 1.7, .825), 34, -2)


def k07(W, t, u, T):
    """du im Türspalt, 2020 steht davor"""
    W.da("du", "zz"); tuer(W, 82); f = W.f["du"]; K = V(-.52, .55, 1.30); steht(W, "du", t, ort=(.10, 1.86, 0), dreh=-10, lehn=-4, schau=K, kopf_zu=(*K, .5), kopf=(-3, 0, 3 * S(t * 4)), lid=.06, braue=1.05, wut=-.7, mund=red(T, .046, .040, -.006), hand_l=V(.42, 1.60, .98), form_l="faust", richt_l=(.2, -.3, 1), hand_r=V(-.12, 1.60, .90 + .01 * S(t * 20)), form_r="offen", richt_r=(.3, -.5, .8))
    W.f["zz"].pose(ort=(-.40, .62, 0), dreh=166, kopf=(0, 0, 3 * S(t * 3)), schau=(0, 1.8, 1.2), hand_r=V(.02, .84, .80), richt_r=(.3, 1, 0)); B.kamera(mixv((.30, -.98, 1.34), (.22, -.76, 1.33), u), mixv((-.02, 1.7, 1.06), (.02, 1.8, 1.08), u), 34)


def cover(W, t, u, T):
    """Titelbild: 2027 steht breitbeinig vor deiner Tür, hinter ihm die Sackkarre mit den Kisten"""
    W.da("neu", "karre", "k1", "k2", "k3", "schnuller"); tuer(W, 0); W.R["schnee"]["o"].hide_render = True; M = lage(W.d["karre"], (-.31, 1.30, 0), -4); stapel(W, M, dreh=(6, 7, 9)); f = W.f["neu"]; o = V(.20, .42, 0); d = -6
    f.pose(ort=o, dreh=d, kopf=(1, 0, -5), blick=(-.04, .02), lid=.36, wut=.9, braue=.1, mund=STRICH, hut="party", hand_l=nah(o, d, .165, .075, .30), form_l="faust", richt_l=nah((0, 0, 0), d, -.8, .2, -.3), hand_r=nah(o, d, -.165, .075, .30), form_r="faust", richt_r=nah((0, 0, 0), d, .8, .2, -.3), ellbogen=(1.9, .5, .2), fuesse=[o + V(-.10, 0, 0), o + V(.10, 0, 0)]); im_mund(W, f); B.kamera(V(.05, -1.16, .60), V(.02, .9, .93), 36, -2)


HUB.update(a01=(0, 0), a02=(190, 190), a03=(60, 60), g08=(120, 120), j04=(240, 240), k07=(60, 80), j03=(80, 80))


def g_tuer(W): tuer(W, 0); W.R["dachschnee"].hide_render = False; W.licht.data.energy = 0


# ================================================================== Stube
TX_, TB_, YT = H.TX, H.TB, 2.02                                                                         # Türmitte, Türbreite, Schwelle
ANGEL = V(TX_ + TB_ / 2 - .01, 2.12, 0); LO = V(H.LOCH[0], H.LOCH[1], 0); CX, CY = -.95, 1.42            # Türangel, Loch, Couch


def w_wohn():
    W = Welt("wohn"); W.R = R = H.stube()
    for k in ("du", "neu", "alt", "ex", "zz", "uwe"): W.f[k] = C.figur(k)
    W.d["karre"] = H.karre("x_ka"); kartons(W); W.d["schnuller"] = H.schnuller("x_sn"); W.d["deckel"], W.d["loch"] = R["deckel"], R["loch"]; F_ = ("#c23a2e", "#3f8fbf", "#e2a21f", "#4a9b57", "#d65b8d")
    W.uhren = [H.montagswecker(f"x_mo{i}", F_[i % 5]) for i in range(10)]; W.d["uhren"] = [c for g, _ in W.uhren for c in g.children_recursive]
    W.d["decke"] = O.decke_lieg("x_de"); B.schrift("x_dej", "2026", mat("#f3ead7", .95, 0), .185, (-.045, -.392, .415), (90, 0, 0), W.d["decke"], .006, ANTON); W.d["kissen"] = R["kissen"]; W.d["blase"] = B.kugel("x_bla", .06, mat("#dff2ff", .05, 0, glanz=1., klar=.22), n=30); W.d["traene"] = tropfen(); kr = mat("#e8b04a", .8, .3, 60); q = np.random.default_rng(8)
    W.d["kruemel"] = [B.kugel(f"x_kr{i}", q.uniform(.006, .013), kr, (0, 0, 0), n=8) for i in range(16)]; W.kruemel = [(q.uniform(-.16, .10), q.uniform(-.12, .12)) for _ in range(16)]
    W.d["splitter"] = [B.kasten(f"x_sp{i}", (q.uniform(.03, .07), q.uniform(.10, .26), .020), mat(("#c98f55", "#8a5a30", "#a8703e")[i % 3], .75, .3, 40), rund=.003) for i in range(26)]; W.splitter = [(V(q.uniform(-.34, .34), q.uniform(-.28, .28), .03), V(q.uniform(-1.3, 1.3), q.uniform(-1.6, .9), q.uniform(2.6, 4.6)), q.uniform(-11, 11, 3)) for _ in range(26)]
    # Rechnung: Papierbahn aus der Kiste, über die Kante bis vor die Kamera; Unterkante des Blatts (NACHZAHLUNG) liegt vorn
    n = 40; W.bahn = B.objekt("x_re", np.zeros((2 * n, 3)), [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(n - 1)], mat("#ffffff", .8, 0, bild=Q.T + "rechnung.png", leucht=.12)); uv = W.bahn.data.uv_layers.new(name="UVMap") if not W.bahn.data.uv_layers else W.bahn.data.uv_layers[0]; W.d["rechnung"] = W.bahn
    P = [(2.6 * math.cos(a) * .078, 2.6 * S(a) * .062, .0) for a in ()]; k = 13; a = np.linspace(0, k * 2 * PI, k * 14); W.feder = B.leer("x_fe"); B.rohr("x_fek", np.stack([np.cos(a) * .115, S_(a) * .115, a / a[-1]], 1), .011, mat("#aeb5bd", .25, 0, glanz=.8), W.feder, 8); W.d["feder"] = W.feder
    W.d["koffer"] = H.koffer("x_ko"); W.d["wagen"], _ = H.klowagen("x_wa"); W.kohle = mat("#1d1b1c", .95, .5, 60); qm = mat("#cfd5de", .95, .5, 26, leucht=.10); W.d["qualm"] = [knete(f"x_qm{i}", beulig(zus(.03, ell((0, 0, 0), (.075, .05, .050)), ell((.070, 0, .008), (.050, .04, .040)), ell((-.066, 0, -.004), (.046, .04, .036)), ell((.012 - .03 * i, 0, .042), (.052, .04, .044))), .006, .05, i), qm, .008) for i in range(3)]; W.d["fernb"] = B.kasten("x_fb", (.045, .15, .018), mat("#23262c", .4, 0, glanz=.4), rund=.006); r = H.rolle("x_rl"); W.d["rollen"] = [r] + [H.kopie(r) for _ in range(9)]; W.d["brocken"] = [knete(f"x_br{i}", beulig(ell((0, 0, 0), q.uniform(.012, .030)), .003, .02, i), mat("#26201e", .95, .3, 60), .005) for i in range(10)]
    W.menge = leute("x_le", "wut", haufen(-1.6, 2.6, 2.75, 5.6, .56), 0); W.d["leute"] = [m[0] for m in W.menge]; W.still = leute("x_ls", "steht", haufen(-1.9, 2.9, 2.72, 5.8, .54, 7), 0, streu=7.); W.d["still"] = [m[0] for m in W.still]
    W.kreuz_licht = B.lampe("x_kl", "POINT", (0, 0, 1.5), 0, "#ffe2b0", .10); W.blitz = B.lampe("x_bl", "AREA", (-.95, 2.6, 1.9), 0, "#ffffff", 1.1, (-.95, 1.2, .9)); return W


def S_(a): return np.sin(a)
def mix_mund(a, b, s): return {**{k: v for k, v in b.items() if not isinstance(v, (int, float)) or isinstance(v, bool)}, **{k: mix(a.get(k, d), b.get(k, d), s) for k, d in (("b", .05), ("o", 0.), ("k", 0.), ("z", -.118))}}


def innen(W, grad):
    """Haustür von innen: 0 = zu, positiv = geht in die Stube auf"""
    W.R["tuer"].rotation_euler = (0, 0, math.radians(grad))


def schloss(W, n):
    """von fünf Schlössern sind n zu (Bruchteil = gerade in Bewegung)"""
    for i, (o, auf, zu) in enumerate(W.R["riegel"]): a = weich(min(1., max(0., n - i))); o.location = mixv(auf, zu, a); o.rotation_euler = (0, 0, 0) if i != 2 else (0, math.radians(-8 * (1 - a)), 0)
    [setattr(c, "hide_render", n <= 4) for c in W.kinder(W.R["riegel"][4][0])]; W.R["riegel"][0][0].rotation_euler = (math.radians(70 * (1 - min(1, n))), 0, 0)


def bahn(W, l, x=LO.x, y=LO.y - .23, h=.42, b=.150, sack=0., weh=0.):
    """Papierbahn: l Meter hängen aus der Kiste"""
    n = 40; ganz = 1.044; s = np.linspace(0, max(l, .01), n); P = []                                   # s = 0 an der Kiste, s = l vorn
    for v in s:
        if v < .05: p = (0, -v + .03, .012 + .02 * S(v / .05 * PI / 2))
        elif v < .05 + h - .02: p = (0, -.035 - .02 * S((v - .05) / h * PI), .03 - (v - .05))
        else: w = v - .05 - h + .02; p = (0, -.05 - w, -h + .022 + .012 * S(w * 22 + weh))
        P.append((x + .012 * S(v * 5 + weh), y + p[1], max(.016 + .006 * S(v * 22 + weh), h + p[2] - sack)))
    P = np.array(P); V_ = np.empty((2 * n, 3)); V_[0::2] = P - (b, 0, 0); V_[1::2] = P + (b, 0, 0); W.bahn.data.vertices.foreach_set("co", V_.astype(np.float32).ravel()); uv = W.bahn.data.uv_layers[0].data; sv = np.minimum(1, (s[-1] - s) / ganz)
    for i in range(n - 1):
        for j, (kante, u) in enumerate(((i, 0), (i, 1), (i + 1, 1), (i + 1, 0))): uv[4 * i + j].uv = (u, float(sv[kante]))
    W.bahn.data.update()


def auf_boden(W, *namen, k3=(1.00, .46, 0), dreh=(7, -4, -9)):
    """Kartons in der Stube abgestellt"""
    for k, o, d in (("k1", V(-.26, .40, 0), dreh[0]), ("k2", LO, dreh[1]), ("k3", V(*k3), dreh[2])):
        if k in namen: lage(W.d[k], o, d); H.klappen(W.d_klappen[k], 0.)


def baby(W, t, ort, dreh, mund=True, **w):
    """2027 steht; mit Schnuller im Mund, wenn mund"""
    w.setdefault("hut", "party"); w.setdefault("lid", .10); w.setdefault("wut", .45); w.setdefault("braue", .25); w.setdefault("mund", STRICH); f = steht(W, "neu", t, ort=ort, dreh=dreh, **w)
    if mund: im_mund(W, f)
    return f


def jonas(W, t, ort, dreh, **w):
    w.setdefault("lid", .10); w.setdefault("braue", .7); return steht(W, "du", t, ort=ort, dreh=dreh, **w)


SACK = dict(form_l="faust", form_r="faust")


def b01(W, t, u, T):
    """die Tür fliegt auf: Moin! (und raus mit dem Schnuller)"""
    W.da("neu", "schnuller", "deckel", "karre", "k1", "k2", "k3"); innen(W, 56 + 50 * feder(von(t, 0, .42), .9, 4.6)); M = lage(W.d["karre"], (1.02, 3.05, 0), 12); stapel(W, M, dreh=(-10, -14, -6)); o = V(.84, 1.90, 0); d = -16; a = aus(von(t, .10, .34), 2); f = W.f["neu"]; H0 = nah(o, d, -.05, .22, .47); H1 = nah(o, d, -.31, .16, .42)
    f.pose(ort=o, dreh=d, stauch=atem(t) + .05 * math.exp(-6 * t), kopf=(-7, 0, 7 * a), schau=(.4, -.3, 1.15), hut="party", lid=.12, wut=.25, braue=.9 * a + .2, mund=mix_mund(STRICH, red(T, .056, .060, .012), a), hand_r=mixv(H0, H1, a), form_r="faust", richt_r=(-.3, -.6, .6), hand_l=nah(o, d, .25, .05, .33), form_l="faust")
    if a < .05: im_mund(W, f)
    else: W.d["schnuller"].matrix_world = Matrix.Translation(mixv(H0, H1, a) + V(-.01, -.07, .035)) @ Matrix.Rotation(math.radians(-25), 4, "X") @ Matrix.Scale(1.2, 4)
    W.R["l3"].data.energy = 34; B.kamera(mixv((.40, -.10, .74), (.46, .06, .74), u), mixv((.84, 1.9, .66), (.84, 1.9, .64), u), 31, -2)


def b02(W, t, u, T):
    """Ich bin der Neue: Daumen auf die Schärpe"""
    W.da("neu", "deckel", "schnuller"); innen(W, 106); o = V(.84, 1.88, 0); d = -10; q = weich(von(t, .05, .25)); f = W.f["neu"]
    f.pose(ort=o, dreh=d, stauch=atem(t), kopf=(-9 + 3 * S(t * 9), 0, -7 + 4 * S(t * 5)), schau=(.62, .8, .8), hut="party", lid=.20, lid_r=.30, wut=.4, braue=.55, mund=red(T, .058, .062, .010), hand_l=mixv(nah(o, d, .30, .10, .30), nah(o, d, .050, .160, .395), q), form_l="daumen" if "daumen" in f.arme[0][4] else "faust", richt_l=(-.6, .3, .6), hand_r=nah(o, d, -.24, .10, .34), form_r="faust")
    W.d["schnuller"].matrix_world = Matrix.Translation(nah(o, d, -.24, .17, .37)) @ Matrix.Scale(1.2, 4); B.kamera(mixv((.70, .92, .70), (.71, 1.02, .70), aus(u)), mixv((.84, 1.9, .64), (.84, 1.9, .65), u), 26, 3)


def b03(W, t, u, T):
    """Wo ist mein Zimmer? Er stapft an dir vorbei, du kriegst den Mund nicht zu"""
    W.da("neu", "du", "deckel"); innen(W, 106); a = weich(u); o = mixv((.66, 1.26, 0), (.36, .78, 0), a); d = -32; f = W.f["neu"]; gehen(f, o.x, o.y, t, d, 2.3, kopf=(-3, 0, 5 * S(t * 12)), kopf_zu=(.0, 1.0, 1.0, .55), schau=(.0, .95, 1.22), hut="party", lid=.16, wut=.3, braue=.7, mund=red(T, .056, .060, .008), hand_l=nah(o, d, .30, .02 + .10 * S(t * 14), .36), hand_r=nah(o, d, -.34, .16, .60), richt_r=(-.4, -.4, .8), form_l="faust")
    jo = V(-.06, 1.02, 0); jonas(W, t, jo, 40, kopf_zu=(*(o + V(0, 0, .7)), .8), schau=o + V(0, 0, .72), lid=.0, braue=1.15, pupille=.80, mund=mix_mund(STRICH, OFFEN, aus(von(t, .05, .3))), hand_l=nah(jo, 40, .30, .16, .78), hand_r=nah(jo, 40, -.30, .14, .76), richt_l=(.5, -.4, .5), richt_r=(-.5, -.2, .5))
    B.kamera(mixv((.46, -1.25, 1.02), (.34, -1.10, 1.00), u), mixv((.24, 1.0, .80), (.16, 1.0, .80), u), 31)


# ------------------------------------------------------------------ der Alte liegt auf der Couch (Kopf rechts, bei +x)
def liegt(W, t, zu=0., **w):
    """2026 auf dem Rücken; zu = 0…1 zieht die Decke übers Gesicht"""
    f = W.f["alt"]; o = V(CX - .16, CY - .04, .150); g = dict(ort=o, dreh=-90, lehn=-77, seit=0, stauch=1 + .022 * S(t * 2.6), kopf=(4, 58, 0), lid=1., mund=dict(b=.036, o=.022 + .018 * S(t * 2.6), k=0, zahn=False), fuesse=[V(-1.86, 1.52, .72), V(-1.84, 1.28, .70)], knie=[V(-1.45, 1.50, .86), V(-1.45, 1.27, .84)], hand_l=V(-.92, .98, .30), richt_l=(.1, -.1, -1), hand_r=V(-.86, 1.46, .88), richt_r=(-1, -.2, .1)); g.update(w); f.pose(**g)
    W.d["decke"].matrix_world = Matrix.Translation((mix(-1.13, -.62, zu), CY - .035, .02 + .17 * zu)) @ Matrix.Diagonal((1.06, 1., 1 + .10 * zu + .03 * S(t * 2.6), 1)); W.d["kissen"].matrix_world = Matrix.Translation((-.27, CY + .02, .60)) @ Matrix.Rotation(math.radians(-62), 4, "Y") @ Matrix.Rotation(math.radians(8), 4, "Z"); R_ = f.R
    for c, (a, b) in zip(W.d["kruemel"], W.kruemel): c.location = R_ @ V(a * .9, -.205 - .02 * abs(b), .37 + b)
    return f


def c01(W, t, u, T):
    """auf der Couch liegt der Alte: Bademantel, Bart, Chipskrümel"""
    W.da("alt", "decke", "kissen", "kruemel", "deckel", "blase"); f = liegt(W, t); blase(W, f, t); B.kamera(mixv((-.60, -1.10, 1.46), (-.66, -.86, 1.40), aus(u, 2)), mixv((-.82, 1.40, .58), (-.79, 1.40, .60), u), 31)


def blase(W, f, t):
    """Schlafblase an der Nase, wächst und schrumpft mit dem Schnarchen"""
    a = .5 + .5 * S(t * 2.6 - .6); g = .35 + 1.15 * a; W.d["blase"].location = f.kopfpunkt(.050 + .03 * g, -.255 - .03 * g, -.055); W.d["blase"].scale = (g,) * 3


def c02(W, t, u, T):
    """der Alte, groß: 2026 schnarcht"""
    W.da("alt", "decke", "kissen", "kruemel", "deckel", "blase"); f = liegt(W, t); blase(W, f, t + .8); B.kamera(mixv((-.62, .34, 1.62), (-.58, .46, 1.56), u), mixv((-.56, 1.36, .80), (-.52, 1.36, .82), u), 34, -5)


def c03(W, t, u, T):
    """Noch fünf Minuten: Decke übers Gesicht, die Uhr zeigt fünf vor zwölf"""
    W.da("alt", "decke", "kissen", "deckel"); z = weich(von(t, .55, .95)); f = liegt(W, t, zu=z, lid=mix(.62, 1., von(t, .3, .6)), wut=.5, braue=-.3, blick=(0, -.3), kopf=(4, 58 + 8 * z, 5 * S(t * 8) * (1 - z)), mund=red(T, .046, .040, -.004), hand_l=mixv((-.72, 1.06, .74), (-.44, 1.12, .90), z), form_l="faust", richt_l=(.8, -.2, .4))
    B.kamera(mixv((-.40, -1.06, .92), (-.36, -.86, .92), aus(u)), mixv((-.16, 1.6, .84), (-.16, 1.6, .84), u), 31)


# ------------------------------------------------------------------ die Kisten
def d01(W, t, u, T):
    """der Neue schiebt eine Karre, dreimal so groß wie er selbst"""
    W.da("neu", "karre", "k1", "k2", "k3", "schnuller", "deckel"); innen(W, 106); w = -62.; a = u; o = mixv((.86, 1.42, 0), (.30, .86, 0), a); M = lage(W.d["karre"], o, w, -5 + 1.5 * S(t * 11)); stapel(W, M, dreh=(-w - 4, -w + 6, -w - 9), wackel=.8, t=t); d = w - 6; b = o + V(S(math.radians(-w)) * .52, math.cos(math.radians(w)) * .52, 0) ; G = [M @ V(s * .176, .19, 1.352) for s in (1, -1)]; ziel = [o + V(S(math.radians(-w)) * .20 - s * .02, math.cos(math.radians(w)) * .20 - s * .12, .60) for s in (1, -1)]
    f = W.f["neu"]; gehen(f, b.x, b.y, t, d, 3.4, lehn=24, kopf=(-22, 30, 4 * S(t * 20)), blick=(.5, .1), hut="party", lid=.30, wut=1., braue=-.1, mund=STRICH, hand_l=ziel[0], hand_r=ziel[1], richt_l=(-1, -.4, .4), richt_r=(-1, -.4, .4)); im_mund(W, f); B.kamera(mixv((.20, -1.70, .92), (.12, -1.50, .92), u), mixv((.44, 1.2, .72), (.24, 1.0, .72), u), 30, 1.2 * S(t * 11))


def d02(W, t, u, T):
    """Was ist da drin?"""
    W.da("neu", "du", "k1", "k2", "k3", "schnuller", "deckel"); innen(W, 0); auf_boden(W, "k1", "k2", "k3"); jo = V(-.42, 1.02, 0); q = .02 * S(t * 16); jonas(W, t, jo, 14, lehn=9, kopf_zu=(.35, .9, .7, .55), schau=(.55, .9, .7), wut=.35, mund=red(T), hand_l=V(-.24 + q, .60, .74 + q), form_l="zeigen", richt_l=(.35, -.45, -.8), hand_r=nah(jo, 14, -.27, .02, .62), form_r="faust")
    baby(W, t, V(.18, .86, 0), -22, schau=(-.3, .9, 1.2), kopf_zu=(-.3, .9, 1.2, .6), braue=.8); B.kamera(mixv((-.02, -1.52, 1.10), (-.04, -1.34, 1.08), u), mixv((-.10, .8, .78), (-.10, .8, .78), u), 31)


def klingeln(W, t, mitte, start=0., wurf=1., frei=0.):
    """die Montagswecker rappeln und hüpfen aus der Kiste"""
    for o in W.d["uhren"]: o.hide_render = start > 0 and t <= start              # solange die Kiste zu ist, stecken sie sonst mit den Rändern im Karton
    for i, (g, k) in enumerate(W.uhren):
        ph = i * .137; p = ((t - start) * 1.5 + ph) % 1. if t > start else 0; s = -1 if i % 2 else 1; hoch = 4 * p * (1 - p) * wurf; r = .07 + .035 * (i % 4) + (.15 + .05 * (i % 3)) * p * wurf + frei * min(1, hoch * 1.6); z = .30 + (.52 + .12 * (i % 4)) * hoch; g.matrix_world = Matrix.Translation(mitte + V(s * r, .13 * S(i * 2.4) - .05, z)) @ Matrix.Rotation(math.radians(12 * S(t * 23 + i * 2)), 4, "Y") @ Matrix.Rotation(math.radians(-14), 4, "X") @ Matrix.Scale(1.22, 4); k.rotation_euler = (0, math.radians(30 * S(t * 40 + i)), 0)


def d03(W, t, u, T):
    """52 Mal Montag: lauter Wecker, auf denen nur MO steht"""
    W.da("neu", "k1", "uhren", "deckel"); auf_boden(W, "k1", dreh=(3, 0, 0)); lage(W.d["k1"], V(-.10, .30, 0), 3 + 1.2 * S(t * 30)); H.klappen(W.d_klappen["k1"], aus(von(t, 0, .14))); klingeln(W, t, V(-.10, .30, 0), .06, frei=.17); o = V(-.10, .86, 0); f = W.f["neu"]
    f.pose(ort=o + V(0, 0, .02), dreh=0, stauch=atem(t), kopf=(-6, 0, 6 * S(t * 6)), schau=(-.1, -.8, 1.0), hut="party", lid=.14, wut=.15, braue=1., mund=red(T, .060, .066, .014), hand_l=o + V(.33, -.10, .52), hand_r=o + V(-.33, -.10, .52), richt_l=(.8, -.3, .5), richt_r=(-.8, -.3, .5), flaeche_l=(0, -.6, .8), flaeche_r=(0, -.6, .8)); B.kamera(mixv((-.06, -1.05, 1.12), (-.08, -.86, 1.06), aus(u, 2)), mixv((-.10, .45, .60), (-.10, .45, .62), u), 32, 2 * S(t * 3))


def d05(W, t, u, T):
    """Und da? Du ahnst nichts Gutes"""
    W.da("du", "deckel", "uhren", "k1"); auf_boden(W, "k1"); H.klappen(W.d_klappen["k1"], 1.); klingeln(W, t, V(-.26, .40, 0), 0, .5); jo = V(-.22, 1.06, 0); jonas(W, t, jo, 18, kopf=(4, 0, -6), blick=(.75, -.45), lid=.0, lid_r=.12, braue=1.1, wut=-.8, mund=red(T, .040, .036, -.010), hand_l=V(.10, .74, .98), form_l="zeigen", richt_l=(.7, -.5, -.25), hand_r=nah(jo, 18, -.12, .20, 1.02), form_r="faust", richt_r=(.2, 0, 1)); B.kamera(mixv((-.06, -.42, 1.24), (-.08, -.26, 1.24), aus(u)), (-.12, 1.0, 1.08), 34, 2)


def d06(W, t, u, T):
    """deine Nebenkostenabrechnung: die Bahn hört nicht auf, die Dielen biegen sich"""
    W.da("neu", "du", "k2", "rechnung", "deckel"); s = .020 + .030 * weich(u) + .004 * S(t * 34); auf_boden(W, "k2"); W.d["k2"].location.z = -s; W.R["deckel"].location.z = -s * .92; H.klappen(W.d_klappen["k2"], aus(von(t, 0, .16))); bahn(W, .46 + .56 * aus(von(t, .06, .60), 2), sack=s, weh=t * 5); W.bahn.hide_render = t < .05     # erst Klappen auf, dann rollt das Papier heraus
    o = V(.84, .46, 0); f = W.f["neu"]; f.pose(ort=o, dreh=-30, stauch=atem(t), kopf=(-5, 0, 6), schau=(.0, .4, 1.1), hut="party", lid=.18, wut=.25, braue=.9, mund=red(T, .058, .058, .014), hand_r=V(.66, .22, .47), richt_r=(-.6, -.5, 0), hand_l=nah(o, -30, .27, .12, .52), richt_l=(.5, -.3, .7))
    jo = V(.06, .84, 0); jonas(W, t, jo, 22, lehn=36, kopf=(-6, 0, 3 * S(t * 15)), kopf_zu=(.42, -.7, .3, .5), schau=(.42, -.45, .15), lid=.0, braue=1.2, wut=-.5, pupille=.74, mund=dict(OFFEN, o=.060), hand_l=V(.46, .32, 1.02), hand_r=V(.02, .36, 1.00), richt_l=(-.35, .1, 1), richt_r=(.35, .1, 1)); B.kamera(mixv((.44, -1.72, 1.20), (.44, -1.52, 1.18), aus(u, 2)), mixv((.42, .2, .42), (.42, .2, .42), u), 31, 1.2 * S(t * 34) * u)


def d07(W, t, u, T):
    """Krach: die Kiste schlägt durch"""
    W.da("neu", "du", "k2", "loch", "splitter", "rechnung", "schnuller"); W.d["schnuller"].matrix_world = Matrix.Translation((0, 0, -5)); auf_boden(W, "k2"); z = -.05 - 4.6 * max(0, t - .04) ** 2; W.d["k2"].location.z = z; W.d["k2"].rotation_euler = (math.radians(-22 * u), math.radians(14 * u), 0); H.klappen(W.d_klappen["k2"], 1.); l = 1.0; bahn(W, 1.0, sack=0); W.bahn.location = (0, .22 * min(1, u * 1.4), min(0, z)) ; hu = .20 * 4 * min(1, t / .40) * (1 - min(1, t / .40))
    for o, (p, v, r) in zip(W.d["splitter"], W.splitter): q = p + LO + v * t * .62 + V(0, 0, -4.9 * t * t); o.location = V(q.x, q.y, q.z if q.z > .02 or (abs(q.x - LO.x) < .33 and abs(q.y) < .30) else .02); k = min(t, .8) * (1 if q.z > .02 else .4); o.rotation_euler = tuple(r * k)
    o = V(.92, .62, hu); f = W.f["neu"]; f.pose(ort=o, dreh=-20, stauch=1.06, kopf_zu=(.42, 0, 0, .8), schau=(.42, 0, -.2), hut="party", lid=.0, wut=0, braue=1.2, mund=OFFEN, hand_l=o + V(.32, -.06, .66), hand_r=o + V(-.30, -.10, .64), richt_l=(.5, 0, .8), richt_r=(-.5, 0, .8), fuesse=[o + V(-.08, -.05, .05), o + V(.10, .03, .08)])
    j = V(-.10, .90, hu * .8); jonas(W, t, j, 20, stauch=1.05, lehn=-8, kopf_zu=(.42, 0, 0, .8), schau=(.42, 0, -.2), lid=.0, braue=1.3, pupille=.7, mund=dict(OFFEN, o=.066), hand_l=j + V(.36, -.12, 1.10), hand_r=j + V(-.34, -.10, 1.12), richt_l=(.5, 0, .8), richt_r=(-.5, 0, .8), fuesse=[j + V(-.13, -.05, .05), j + V(.13, .05, .04)]); st = math.exp(-7 * t); B.kamera(V(.40, -2.05, 1.98) + V(.03 * S(t * 47), 0, .04 * S(t * 53)) * st, mixv((.40, .02, .02), (.42, .02, .0), aus(u)), mix(21.5, 22.5, u), 3 * S(t * 44) * st)


def d08(W, t, u, T):
    """Blick aus dem Keller nach oben: zwei Köpfe schauen durchs Loch"""
    W.da("neu", "du", "loch", "schnuller"); W.d["schnuller"].matrix_world = Matrix.Translation((0, 0, -5)); W.R["loch_l"].data.energy = 16; W.R["loch_l"].location = (LO.x - .05, LO.y - .16, -.62); q = weich(von(t, .10, .30)); jo = V(.24, .66, 0); w = 12.
    f = W.f["du"]; f.pose(ort=jo, dreh=w, lehn=mix(18, 50, q), kopf=(20, 0, 5), schau=(.42, 0, -1.2), lid=.0, braue=1.1, wut=-.6, pupille=.8, mund=dict(b=.036, o=.016, k=-.010), hand_l=V(.62, .33, .10), hand_r=V(.02, .33, .10), richt_l=(0, -.9, -.3), richt_r=(0, -.9, -.3))
    g = W.f["neu"]; o = V(.80, .50, 0); g.pose(ort=o, dreh=-34, lehn=mix(10, 40, q), kopf=(18, 0, -6), schau=(.42, 0, -1.2), hut=None, lid=.10, wut=.1, braue=1., mund=dict(b=.046, o=.010, k=.012), hand_l=V(.74, .30, .06), hand_r=V(.60, .30, .06), richt_l=(0, -.9, -.3), richt_r=(0, -.9, -.3)); B.kamera(mixv((LO.x - .02, LO.y - .10, -.62), (LO.x, LO.y - .08, -.96), aus(u, 2)), (LO.x + .0, LO.y + .10, .6), 28, 4)


def e01(W, t, u, T):
    """die dritte Kiste klopft von innen: du legst das Ohr dran"""
    W.da("neu", "du", "k3", "loch", "schnuller"); p = (t * 3.6 + .55) % 1.; st = max(0, S(p * PI * 2)) ** 2 if p < .5 else 0.; auf_boden(W, "k3"); lage(W.d["k3"], V(.98 + .012 * S(t * 44) * (st > 0), .30, .060 * st), -9 + 3 * S(t * 27) * st, 0, 3.4 * st); W.d_klappen["k3"][0].rotation_euler = (0, math.radians(24 * st), 0); W.d_klappen["k3"][1].rotation_euler = (0, math.radians(-16 * st), 0)
    baby(W, t, V(1.42, .74, 0), -34, schau=(.98, .3, .4), kopf_zu=(.98, .3, .3, .6), braue=.9, wut=.1, lid=.0, hand_r=V(1.18, .52, .50), richt_r=(-.7, -.5, 0)); jo = V(.44, .92, 0); w = 10 * st; jonas(W, t, jo, 52, lehn=44 - w, kopf=(2, -18, -26 + w), blick=(-.5, .1), lid=.0, braue=1.2, wut=-.5, pupille=.78, mund=dict(b=.036, o=.012 + .034 * st, k=-.008), hand_l=V(.92, .56, .66 + .05 * st), hand_r=V(.62, .28, .50), richt_l=(.4, -.6, -.4), richt_r=(.6, -.5, -.3)); B.kamera(mixv((.80, -1.62, 1.02), (.84, -1.32, .92), aus(u, 2)), mixv((.94, .5, .48), (.94, .5, .42), u), 31)


def im_karton(W, t, tief=.520, **w):
    """die Ex sitzt geduckt im Karton: nur die Augen am Griffloch (Figur auf 70 % geschrumpft, sonst passt sie nicht hinein)"""
    P = W.d["k3"].matrix_world.translation; f = W.f["ex"]; f.pose(ort=(P.x, P.y - .015, P.z - tief), **w); f.wurzel.scale = (.70,) * 3; return f


def nur_kopf(W, f, arm=None):
    """Arme verstecken (bis auf arm = 1 links, -1 rechts)"""
    for x, r, m, h, F_ in f.arme:
        if x != arm: [setattr(o, "hide_render", True) for o in (r, m, *F_.values())]
    W.sicht = None


def e02(W, t, u, T):
    """im Griffloch: zwei Augen"""
    W.da("ex", "k3", "loch"); auf_boden(W, "k3", k3=(.98, .30, 0), dreh=(0, 0, 0)); f = im_karton(W, t, dreh=0, kopf=(0, 0, 0), blick=((-.8, -.1) if t < .34 else (.75, -.05) if t < .62 else (0, .10)), lid=lid(t + .4, .06), wut=.75, braue=0, mund=STRICH, hut=None); nur_kopf(W, f); W.kreuz_licht.location = (.98, -.25, .52); W.kreuz_licht.data.energy = 1.8; B.kamera(mixv((.98, -1.12, .42), (.98, -.90, .36), aus(u, 2)), mixv((.98, .1, .20), (.98, .1, .22), u), 34, 2)


def e03(W, t, u, T):
    """Wir müssen reden! Springt raus wie ein Schachtelteufel (erst fliegen die Klappen auf, dann kommt sie: sonst steckt sie ein Bild lang im Deckel)"""
    W.da("ex", "du", "k3", "loch", "feder"); auf_boden(W, "k3", k3=(.98, .34, 0), dreh=(0, 0, -6)); H.klappen(W.d_klappen["k3"], aus(von(t, -.05, .09))); h = .56 * feder(von(t, .02, .75), 1.7, 4.2); wi = 5 * S(t * 15) * math.exp(-1.6 * t); f = W.f["ex"]; o = V(.98, .36, -.20 + h); f.zeig(t >= .05); [setattr(x, "hide_render", t < .05) for x in W.kinder(W.d["feder"])]; f.pose(ort=o, dreh=-26, seit=wi, lehn=6, stauch=1 + .12 * math.exp(-5 * t), kopf_zu=(.1, .9, 1.2, .35), kopf=(-2, 0, -4 + wi), schau=(.1, .9, 1.25), lid=.0, wut=1., braue=.1, mund=red(T, .062, .074, -.004), hand_r=V(.58, .16, .84 + .06 * S(t * 14)), form_r="zeigen", richt_r=(-.8, -.1, .25), hand_l=o + V(.36, -.06, .62), form_l="faust", richt_l=(-.3, -.2, .3))
    b = o.z + .335; W.feder.matrix_world = Matrix.Translation((.98, .36, .03)) @ Matrix.Rotation(math.radians(wi * .6), 4, "Y") @ Matrix.Diagonal((1, 1, max(.05, b - .03), 1)); jo = V(.10, 1.04, 0); jonas(W, t, jo, 40, lehn=-14 * aus(von(t, .05, .2)), kopf_zu=(.98, .36, 1.2, .8), schau=(.98, .36, 1.25), lid=.0, braue=1.3, pupille=.70, mund=dict(OFFEN, o=.060), hand_l=jo + V(.24, -.20, 1.02), hand_r=jo + V(-.20, -.22, 1.04), richt_l=(.2, -.1, 1), richt_r=(0, -.1, 1)); st = math.exp(-8 * t); B.kamera(mixv((.60, -1.72, 1.10), (.62, -1.46, 1.12), aus(u, 2)), mixv((.62, .6, .84), (.64, .6, .90), u), 31, -3 + 3 * S(t * 40) * st)


def e04(W, t, u, T):
    """der Neue setzt sich auf den Deckel und drückt sie wieder rein"""
    W.da("neu", "ex", "k3", "loch", "schnuller", "du"); p = abs(S(t * 8.5)); auf_boden(W, "k3", k3=(.90, .34, 0), dreh=(0, 0, -5)); wk = 2.4 * S(t * 17); lage(W.d["k3"], V(.90, .34, 0), -5 + .6 * wk, 0, .5 * wk); W.d_klappen["k3"][0].rotation_euler = (0, math.radians(6 + 15 * p), 0); W.d_klappen["k3"][1].rotation_euler = (0, math.radians(-3), 0); o = V(.99, .30, .270 + .040 * p); f = W.f["neu"]
    f.pose(ort=o, dreh=-12, stauch=1 - .05 * p, kopf=(-4, 0, 5 * S(t * 4)), schau=(.2, .2, 1.3), hut="party", lid=.24, wut=.2, braue=.85, mund=red(T, .056, .058, .012), fuesse=[o + V(-.125, -.315, .135 + .025 * S(t * 9)), o + V(.075, -.335, .135 - .025 * S(t * 9))], hand_l=o + V(.25, -.02, .22), hand_r=o + V(-.30, -.16, .56 + .02 * S(t * 9)), richt_l=(.3, 0, -1), richt_r=(-.6, -.4, .6), form_l="faust"); [ferse(f, x, -68) for x in (-1, 1)]; W.d["schnuller"].matrix_world = Matrix.Translation((0, 0, -5))
    e_ = im_karton(W, t, tief=.555, dreh=-5, kopf=(0, 0, 0), blick=(.3 * S(t * 9), .1), lid=.10, wut=1., braue=-.1, mund=STRICH, hut=None, hand_r=V(.55 + .03 * S(t * 19), .24, .64 + .03 * S(t * 23)), form_r="offen", richt_r=(-.2 + .5 * S(t * 19), -.1, 1), flaeche_r=(0, -1, 0)); nur_kopf(W, e_, -1); [setattr(bpy.data.objects["ex_" + n], "hide_render", True) for n in ("haare", "haut", "nase")]; jo = V(.24, 1.10, 0); jonas(W, t, jo, 34, kopf_zu=(.9, .3, .7, .7), schau=(.9, .3, .75), lid=.0, braue=1.1, wut=-.8, mund=dict(b=.040, o=.012, k=-.016), hand_l=jo + V(.13, -.20, 1.06), hand_r=jo + V(-.13, -.20, 1.06), richt_l=(-.5, 0, 1), richt_r=(.5, 0, 1)); B.kamera(mixv((.56, -1.42, .98), (.60, -1.18, .96), aus(u, 2)), mixv((.72, .5, .74), (.76, .5, .74), u), 31, 2)


# ------------------------------------------------------------------ raus damit
def f01(W, t, u, T):
    """du schiebst das ganze Scheißjahr samt Karre wieder raus"""
    W.da("du", "neu", "karre", "k1", "k3", "loch", "schnuller"); innen(W, 106); a = u * u * .35 + u * .65; o = V(.86, mix(1.02, 1.92, a), 0); M = lage(W.d["karre"], o, 180, 7 + 1.5 * S(t * 13)); stapel(W, M, ("k1", "k3"), (176, 184), .7, t); s = o + V(0, .30, .068 + .432 * 2 - .155); f = W.f["neu"]; f.pose(ort=s, dreh=0, seit=3 * S(t * 11), kopf=(6, 0, 5 * S(t * 11)), schau=(.4, -.6, 1.3), hut="party", lid=.34, wut=1., braue=-.1, mund=SCHMOLL, knie=[s + V(-.09, -.21, .21), s + V(.09, -.21, .21)], fuesse=[s + V(-.10, -.24, -.05), s + V(.10, -.24, -.05)], **verschraenkt(f, s, 0)); im_mund(W, f)
    d = 180; j = V(.86, o.y - .62, 0); J = W.f["du"]; gehen(J, j.x, j.y, t, d, 2.6, lehn=20, kopf=(-14, -34, 0), blick=(-.4, 0), lid=.10, wut=.9, braue=.1, mund=dict(b=.044, o=.022, k=-.004, zahn=True), hand_l=M @ V(.19, .035, 1.02), hand_r=M @ V(-.19, .035, 1.02), form_l="faust", form_r="faust", richt_l=(0, 1, .1), richt_r=(0, 1, .1)); B.kamera(mixv((-.42, -.62, 1.36), (-.30, -.30, 1.34), u), mixv((.70, 1.5, .84), (.82, 1.9, .86), u), 31)


def f02(W, t, u, T):
    """und schließt ab: fünf Schlösser"""
    W.da("loch", "du"); d = max(.35, TD("f02")); n = 5.4 * min(1., t / (d * .82)); schloss(W, n); innen(W, 0); bpy.context.view_layer.update(); k = min(4, int(n)); o, a, z = W.R["riegel"][k]; P = W.R["tuer"].matrix_world @ (mixv(a, z, weich(n - k)) + V(-.27 if k == 4 else 0, 0, .05 if k == 4 else 0)); f = W.f["du"]; H_ = P + V(-.03, -.07, -.02); jo = V(.02, 1.62, 0); f.pose(ort=jo, dreh=72, lehn=7, kopf_zu=(*P, .55), schau=P, lid=.05, wut=.7, braue=.3, mund=dict(b=.040, o=.020, k=-.004, zahn=True), hand_l=H_ if k % 2 == 0 else V(.50, 1.86, .95), hand_r=H_ if k % 2 else V(.50, 1.80, .90), form_l="faust", form_r="faust", richt_l=(.4, 1, 0), richt_r=(.4, 1, 0)); st = .5 * abs(S(n * PI)); B.kamera(V(mix(.52, .56, u), mix(-.06, .10, u), 1.24), V(.36, 2.0, 1.02), 32, .8 * st)


def f03(W, t, u, T):
    """Rücken an die Tür, Arme breit: Der Alte bleibt!"""
    W.da("loch", "du"); schloss(W, 5); innen(W, .8 * S(t * 40) * math.exp(-4 * t)); a = aus(von(t, 0, .12)); jo = V(.88, 1.80, 0); f = W.f["du"]; f.pose(ort=jo, dreh=-4, lehn=-4, stauch=atem(t) - .05 * math.exp(-9 * t), kopf=(-4, 0, 3 * S(t * 12)), schau=(.5, -.6, 1.2), lid=.0, wut=.75, braue=.4, pupille=.85, mund=red(T, .060, .070, -.004), hand_l=mixv((1.10, 1.70, .9), (1.33, 1.92, 1.30), a), hand_r=mixv((.62, 1.70, .9), (.42, 1.92, 1.28), a), richt_l=(.5, .2, .9), richt_r=(-.5, .2, .9), flaeche_l=(0, 1, 0), flaeche_r=(0, 1, 0), fuesse=[jo + V(-.20, -.10, 0), jo + V(.20, -.10, 0)]); B.kamera(mixv((.66, -.42, 1.16), (.70, -.20, 1.16), aus(u, 2)), mixv((.86, 1.8, 1.06), (.86, 1.8, 1.08), u), 32, -2)


def sitzt(W, k, t, x, huepf=0., **w):
    """auf der Couch sitzen, Füße am Boden"""
    o = V(x, 1.35, .06 + huepf); w.setdefault("hut", None) if k == "du" else None; w.setdefault("stauch", atem(t, x)); w.setdefault("fuesse", [V(x + s * .11, .83, .02) for s in (-1, 1)]); f = W.f[k]; f.pose(ort=o, **w); return f


def f04(W, t, u, T):
    """Das hat noch nie einer gesagt: 2026 weint vor Rührung"""
    W.da("alt", "loch", "traene"); schloss(W, 5); o = V(-.92, 1.33, .06); f = sitzt(W, "alt", t, -.92, dreh=14, lehn=4, kopf=(-6, 6, 9 + 3 * S(t * 5)), schau=(.3, -.2, 1.3), lid=.12, wut=-1., braue=1., pupille=1.12, mund=red(T, .050, .040, -.010), hand_l=o + V(.07, -.27, .84), hand_r=o + V(-.05, -.28, .80), richt_l=(-1, 0, .25), richt_r=(1, 0, .25), flaeche_l=(0, 1, 0), flaeche_r=(0, 1, 0)); weint(W, f, t + .3, 5, 3, x=.080); B.kamera(mixv((-.60, -.46, 1.26), (-.66, -.26, 1.24), aus(u, 2)), mixv((-.90, 1.35, 1.02), (-.90, 1.35, 1.06), u), 33, -2)


# ------------------------------------------------------------------ nie wieder Montag
def h01(W, t, u, T):
    """ihr tanzt auf der Couch"""
    W.da("du", "alt", "loch", "kissen"); schloss(W, 5); H.zeiger(W.R, 23, 59.9); p = abs(S(t * 7.2)); q = abs(S(t * 7.2 + .9)); w = 9 * S(t * 7.2); a = V(-1.28, 1.34, .47 + .20 * p); b = V(-.60, 1.34, .47 + .20 * q); W.R["sofa"].scale = (1, 1, 1 - .05 * (1 - max(p, q))); W.d["kissen"].matrix_world = Matrix.Translation((-.30 + .5 * u, 1.10, .7 + 1.4 * u * (1 - u) * 1.8)) @ Matrix.Rotation(t * 5, 4, "Y")
    W.f["du"].pose(ort=a, dreh=8, seit=w, stauch=.96 + .08 * p, kopf=(-6, 0, -w), schau=(-.9, -1.4, 1.4), lid=.02, braue=1., mund=LACH, hand_l=a + V(.26, -.10, 1.26 + .10 * S(t * 14)), hand_r=a + V(-.34, -.10, 1.18 - .10 * S(t * 14)), richt_l=(.2, 0, 1), richt_r=(-.3, 0, 1), form_l="faust", form_r="faust", fuesse=[a + V(-.13, -.03, .04 * p), a + V(.13, .02, .02)])
    W.f["alt"].pose(ort=b, dreh=-10, seit=-w, stauch=.96 + .08 * q, kopf=(-4, 0, w), schau=(-.9, -1.4, 1.4), lid=.10, braue=1., mund=LACH, hand_l=b + V(.36, -.10, 1.14 + .10 * S(t * 14 + 1)), hand_r=b + V(-.24, -.12, 1.26 - .08 * S(t * 14)), richt_l=(.3, 0, 1), richt_r=(-.2, 0, 1), form_l="faust", form_r="faust", fuesse=[b + V(-.12, .02, .02), b + V(.13, -.03, .05 * q)]); B.kamera(mixv((-.80, -1.52, 1.36), (-.88, -1.24, 1.36), u), mixv((-.94, 1.4, 1.12), (-.94, 1.4, 1.14), u), 31, 3 * S(t * 3.6))


def h02(W, t, u, T):
    """Nie wieder Montag! Der Wecker fliegt ins Loch"""
    W.da("du", "alt", "loch", "uhren", "k1"); schloss(W, 5); H.zeiger(W.R, 23, 59.9); lage(W.d["k1"], V(-.52, .62, 0), 12); H.klappen(W.d_klappen["k1"], 1.); jo = V(.02, .98, 0); a = von(t, .16, .60); s0 = V(.20, .60, 1.05); ziel = LO + V(0, .02, -.5)
    for i, (g, k) in enumerate(W.uhren):
        if i == 0: P = mixv(s0, ziel, a) + V(0, -.10 * S(PI * a), .62 * 4 * a * (1 - a)) if a > 0 else rel(jo, 24, .10, .30, .98); g.matrix_world = Matrix.Translation(P) @ Matrix.Rotation(-t * 9 * (a > 0), 4, "Y") @ Matrix.Scale(1.7, 4)
        else: w = i * 2.4; r = .06 + .04 * (i % 4); g.matrix_world = Matrix.Translation(V(-.52 + math.cos(w) * r, .62 + S(w) * r, .30 + .05 * (i % 3) + .012 * abs(S(t * 20 + i)))) @ Matrix.Rotation(math.radians(20 * S(i * 3) + 5 * S(t * 30 + i)), 4, "Y") @ Matrix.Scale(1.2, 4)
        k.rotation_euler = (0, math.radians(26 * S(t * 38 + i)), 0)
    r = aus(von(t, .10, .24)); jonas(W, t, jo, 20, lehn=mix(-10, 16, r), kopf_zu=(.42, 0, .3, .16), schau=(.42, 0, .2), lid=.02, braue=.9, wut=.2, mund=LACH, hand_l=mixv(jo + V(.20, .10, 1.36), jo + V(.34, -.38, .84), r), richt_l=mixv((.2, .3, 1), (.3, -.8, -.3), r), hand_r=jo + V(-.32, -.10, 1.16), form_r="faust", richt_r=(-.2, 0, 1)); al = V(-1.10, 1.20, 0); W.f["alt"].pose(ort=al, dreh=20, kopf=(-4, 0, 6 * S(t * 9)), schau=(.3, .2, .5), lid=.10, braue=1., mund=LACH, hand_l=al + V(.15 + .05 * S(t * 24), -.26, .98), hand_r=al + V(-.03 - .05 * S(t * 24), -.26, .98), richt_l=(-.2, 0, 1), richt_r=(.2, 0, 1), flaeche_l=(-1, 0, 0), flaeche_r=(1, 0, 0))
    B.kamera(mixv((.10, -2.00, 1.86), (.14, -1.86, 1.86), u), mixv((.24, .02, .02), (.30, .02, .0), u), mix(22, 23, u))


def i02(W, t, u, T):
    """die Tür beult sich, ihr stemmt euch dagegen"""
    W.da("du", "alt", "loch", "leute"); H.zeiger(W.R, 23, 59.9); schloss(W, 5); s = abs(S(t * 9.5)) ** 3; innen(W, 5.5 * s); toben(W.menge, t, .10, 3.); a = V(.62, 1.66 - .05 * s, 0); b = V(1.06, 1.60 - .06 * s, 0)
    W.f["du"].pose(ort=a, dreh=8, lehn=-14, stauch=1 - .04 * s, kopf=(4, 0, 4 * S(t * 19)), schau=(.2, -.8, 1.2), lid=.05, wut=.2, braue=1., mund=dict(b=.056, o=.034, k=-.010, zahn=True), hand_l=V(.86, 1.86 - .06 * s, 1.24), hand_r=V(.40, 1.86 - .05 * s, 1.18), richt_l=(0, .3, 1), richt_r=(-.2, .3, 1), flaeche_l=(0, 1, 0), flaeche_r=(0, 1, 0), fuesse=[V(.48, 1.26, 0), V(.72, 1.18, 0)])
    W.f["alt"].pose(ort=b, dreh=-10, lehn=-12, stauch=1 - .05 * s, kopf=(6, 0, -5 * S(t * 17)), schau=(.3, -.8, 1.2), lid=.05, wut=-.4, braue=1., mund=dict(b=.054, o=.030, k=-.012, zahn=True), hand_l=V(1.32, 1.84 - .05 * s, 1.18), hand_r=V(1.0, 1.84 - .06 * s, 1.42), richt_l=(.2, .3, 1), richt_r=(0, .3, 1), flaeche_l=(0, 1, 0), flaeche_r=(0, 1, 0), fuesse=[V(.96, 1.14, 0), V(1.26, 1.20, 0)]); W.R["aussen"].data.energy = 60; B.kamera(V(.40, mix(-.72, -.46, aus(u)), 1.20) + V(.012 * S(t * 41), 0, .014 * S(t * 37)) * s, V(.84, 1.8, 1.02), 32, 1.6 * S(t * 19) * s)


def j01(W, t, u, T):
    """du machst trotzdem auf: sie schauen dich nur an (die Hand stößt die Tür an und bleibt als verlegenes „Hallo“ in der Luft)"""
    W.da("du", "loch", "still"); H.zeiger(W.R, 23, 59.9); schloss(W, 0); innen(W, 108 * aus(von(t, .02, .42), 3)); W.R["aussen"].data.energy = 95; jo = V(.22, 1.36, 0); jonas(W, t, jo, 122, lehn=-3, kopf=(0, -30, 0), schau=(.75, 2.6, 1.2), lid=.0, braue=1.1, mund=dict(b=.036, o=.0, k=-.012), hand_l=mixv(mixv((.52, 1.86, .92), (1.02, 1.42, .92), aus(von(t, .02, .42), 3)), nah(jo, 122, .30, .20, 1.00 + .012 * S(t * 9)), weich(von(t, .06, .30))), form_l="faust" if t < .10 else "offen", richt_l=(.8, .5, 0) if t < .10 else (.15, .1, 1), hand_r=nah(jo, 122, -.26, .04, .62)); B.kamera(mixv((.44, -.70, 1.40), (.52, -.44, 1.40), aus(u, 2)), mixv((.80, 2.0, 1.08), (.84, 2.2, 1.10), u), 31)


# ------------------------------------------------------------------ 2020
def rueber(f, t, T):
    """die Maske wackelt beim Reden"""
    if hasattr(f, "maske"): f.maske.location = (0, -.15, -.13 - .020 * laut(T)); f.maske.rotation_euler = (math.radians(5 * laut(T)), 0, math.radians(2 * S(t * 9)))


def k05(W, t, u, T):
    """Moin. Ich spring ein: 2020 hält dir den Ellbogen hin"""
    W.da("zz", "loch", "wagen"); H.zeiger(W.R, 23, 59.9); innen(W, 108); W.R["aussen"].data.energy = 70; lage(W.d["wagen"], (1.02, 2.95, 0), 18); a = aus(von(t, .30, .52), 2); o = V(.80, 1.86, 0); f = W.f["zz"]; f.pose(ort=o, dreh=-14, seit=-5 * a, stauch=atem(t), kopf=(-3, 0, 7 * a), schau=(.3, -.5, 1.3), lid=.26, wut=-.5, braue=.8 + .3 * S(t * 7), mund=red(T, .050, .040, .008), hand_r=mixv(nah(o, -14, -.27, .02, .55), nah(o, -14, -.02, .24, .86), a), form_r="faust", richt_r=(.9, -.1, .3), ellbogen=(1.35, -.75 * a + .35, -.25), hand_l=nah(o, -14, .30, .06, .66), form_l="daumen" if "daumen" in f.arme[0][4] else "faust", richt_l=(.2, -.6, .6)); rueber(f, t, T); B.kamera(mixv((.40, -.30, 1.30), (.44, -.12, 1.30), aus(u, 2)), mixv((.82, 1.9, 1.10), (.82, 1.9, 1.12), u), 32, -2)


def k06(W, t, u, T):
    """sogar der Alte haut freiwillig ab: im Bademantel zum Fenster raus"""
    W.da("alt", "loch", "koffer"); H.zeiger(W.R, 23, 59.9); innen(W, 108); x = mix(-1.25, .80, u ** 1.1); y = mix(.70, 1.34, u); d = 70.; f = W.f["alt"]; hu = .10 * abs(S(t * 13)); gehen(f, x, y, t, d, 3.6, hu, lehn=16, kopf=(-6, -48, 4 * S(t * 13)), blick=(-.3, 0), lid=.0, braue=1.1, wut=-.5, mund=OFFEN, hand_l=nah((x, y, hu), d, .30, .10 + .12 * S(t * 13), .74), form_l="faust", hand_r=nah((x, y, hu), d, -.30, .02 - .10 * S(t * 13), .58), form_r="faust")
    P = nah((x, y, hu), d, -.30, .02 - .10 * S(t * 13), .56); W.d["koffer"].matrix_world = Matrix.Translation(P) @ Matrix.Rotation(math.radians(d - 90), 4, "Z") @ Matrix.Rotation(math.radians(24 * S(t * 13)), 4, "Y"); B.kamera(mixv((-.30, -1.66, 1.20), (.20, -1.50, 1.20), u), mixv((-.55, 1.0, .90), (.62, 1.4, .92), u), 31, -2)


def k08(W, t, u, T):
    """Ach."""
    W.da("zz", "loch"); H.zeiger(W.R, 23, 59.9); innen(W, 108); W.R["aussen"].data.energy = 70; o = V(.82, 1.80, 0); f = W.f["zz"]; f.pose(ort=o, dreh=-10, stauch=atem(t), kopf=(-5, 0, 8), schau=(.55, .5, 1.3), lid=.34, wut=-.7, braue=.9, mund=red(T, .050, .040, .014), hand_l=nah(o, -10, .20, .22, .94), richt_l=(.3, -.2, 1), hand_r=nah(o, -10, -.26, .02, .56)); rueber(f, t, T); B.kamera(mixv((.60, .46, 1.32), (.62, .60, 1.31), u), (.82, 1.8, 1.17), 34, 3)


def k09(W, t, u, T):
    """Nur zwei Wochen: 2020 wohnt jetzt auf deiner Couch, draußen schlägt es zwölf, und Uwe hat den Böller vergessen"""
    W.da("zz", "du", "loch", "rollen", "fernb", "uwe", "brocken", "qualm"); W.R["aussen"].data.energy = 40; m = max(.45, .42 * TD("k09")); nach = t - m; H.zeiger(W.R, 23, 59.9) if nach < 0 else H.zeiger(W.R, 0, 0); f = sitzt(W, "zz", t, -1.24, dreh=8, lehn=-9, kopf=(-3, 12, 7 + 3 * S(t * 4)), schau=(-.3, -.8, 1.2), lid=.30, wut=-.6, braue=.9, mund=red(T, .050, .042, .014), hand_l=V(-.42, 1.18, 1.00), richt_l=(.7, -.5, -.2), hand_r=V(-1.60, 1.02, .78), form_r="faust", richt_r=(.2, -.9, .3)); rueber(f, t, T)
    W.d["fernb"].matrix_world = Matrix.Translation((-1.60, .96, .80)) @ Matrix.Rotation(math.radians(24), 4, "X"); j = sitzt(W, "du", t, -.62, dreh=-4, kopf=(2, 0, -5), schau=(-.55, -1.4, 1.2), lid=.0, lid_r=.18, braue=.9, wut=-.8, pupille=.70, mund=dict(b=.044, o=.0, k=-.020), hand_l=V(-.42, 1.02, .66), hand_r=V(-.78, 1.02, .66), richt_l=(0, -1, 0), richt_r=(0, -1, 0), form_l="faust", form_r="faust")
    for i, r in enumerate(W.d["rollen"]): z, k = ((0, i) if i < 4 else (1, i - 4) if i < 7 else (2, i - 7) if i < 9 else (3, 0)); r.location = (-1.27 + (k - (3 - z) / 2) * .118 + .02, .36, .44 + z * .104); r.rotation_euler = (0, i * .8, 0); r.hide_render = False
    ru = nach > .10; o = V(-1.04, 2.66, .48 - 1.2 * (1 - aus(von(nach, .10, .34), 2))); W.f["uwe"].zeig(ru)
    if ru: W.f["uwe"].pose(ort=o, dreh=0, kopf=(0, 0, 6 * S(t * 3)), blick=(0, 0), lid=lid(t * 2.2, .0), braue=1.2, wut=-.5, mund=dict(b=.030, o=.012, k=0), hut="party", hand_l=o + V(.30, -.06, .5), hand_r=o + V(-.30, -.06, .5))
    verpufft(W, ru, nach); feuer(W, nach); [setattr(b, "hide_render", True) for b in W.d["brocken"]]; W.sicht = None; B.kamera(mixv((-.66, -1.62, 1.36), (-.76, -1.10, 1.30), weich(u)), mixv((-.80, 1.5, 1.14), (-.86, 1.5, 1.18), u), 31)


STILL = (.24, .32, .28, .22, .30, .34, .26)                                                              # so hängen die Raketen ab „Eins?“ am Himmel


def verpufft(W, an, t):
    """Uwes Böller ist losgegangen: Vom Partyhut steht nur noch ein verkohlter Stumpf, und der qualmt (das Gesicht bleibt, wie es ist)"""
    f = W.f["uwe"]; bpy.context.view_layer.update(); oben = f.kopf.matrix_world @ V(.03, -.02, .30)
    for o in f.huete["party"]:
        e = o.name.rsplit("_hut", 1)[-1]
        if e in ("3", "4", "5", "b"): o.hide_render = True
        if e == "2": o.data.materials[0] = W.kohle
    for i, o in enumerate(W.d["qualm"]):                                         # Wölkchen ziehen nach beiden Seiten weg: Nach oben verschwänden sie sofort hinter der Wand
        p = max(0., t - .14 - .20 * i) / .9; s = (1, -1, 1)[i]; o.location = oben + V(s * (.02 + .30 * aus(min(1., p), 2)), -.12, .05 + (.13, .16, .05)[i] * aus(min(1., p), 2)); o.scale = (.30 + (1.0, .85, .6)[i] * aus(min(1., p), 2),) * 3; o.rotation_euler = (0, .25 * s * p, 0); o.hide_render = not an or p <= 0


def feuer(W, t):
    """um Mitternacht geht draußen alles auf einmal los"""
    for i in range(7): a = (0, .12, .05, .20, .30, .10, .24)[i]; p = (t - a) / 1.4; O.funkeln(W.R["feuer"], i, STILL[i] if t < 0 else (STILL[i] + (1 - STILL[i]) * t / .4 if t < .4 else ((t - .4 - a) / 1.4) % 1.) if i % 2 else ((t - a) / 1.4) % 1. if t >= a else STILL[i])
    if t > 0: W.blitz.data.energy = 26 * (.65 + .35 * S(t * 12)); W.blitz.data.color = B.rgb(("#ffd9a0", "#a0c8ff", "#ffb0c0")[int(t * 2.4) % 3])[:3] if hasattr(B, "rgb") else (1, .85, .7)


def g_wohn(W):
    R = W.R; innen(W, 0); schloss(W, 0); H.zeiger(R, 23, 55); R["deckel"].location = (0, 0, 0); R["sofa"].scale = (1, 1, 1); W.bahn.location = (0, 0, 0); W.d["k2"].rotation_euler = (0, 0, 0)
    for k, e in (("l1", 44), ("l2", 66), ("l3", 24), ("aussen", 30), ("aussen2", 34), ("loch_l", 0)): R[k].data.energy = e
    W.kreuz_licht.data.energy = W.blitz.data.energy = 0; [O.funkeln(R["feuer"], i, STILL[i] if getattr(W, "T", 0) > (TA("g05") or 1e9) else None) for i in range(7)]; W.f["zz"].maske.location = (0, -.15, -.13); W.f["zz"].maske.rotation_euler = (0, 0, 0)


HUB.update(b02=(170, 170), c01=(110, 110), c02=(230, 230), c03=(150, 150), d08=(150, 150))


# ================================================================== Straße: Menge, Uhr, Himmel, Türspion
def w_platz():
    W = Welt("platz"); W.R = R = H.strasse_nacht()
    for k in ("uwe", "teen", "frau", "koll", "oma", "neu", "zz"): W.f[k] = C.figur(k)
    W.d["uhr"] = R["uhr"]; W.d["volk"] = [m[0] for m in R["volk"]]; W.d["leise"] = [m[0] for m in R["leise"]]; W.d["feuer"] = [c for g in R["feuer"] for c in g.children]; W.d["boeller"], W.funke = H.boeller("x_bo"); W.d["ballon"], W.zahl = H.ballon18("x_ba"); W.d["rakete"] = H.rakete("x_ra"); W.d["rakete2"] = H.rakete("x_ra2", "#3f8fbf"); W.d["rakete3"] = H.rakete("x_rak3", "#d65b8d")
    W.d["auto"], W.raeder, W.lenk = H.umzugsauto("x_au"); W.d["schnuller"] = H.schnuller("x_sn"); W.d["lotto"], W.lk = H.kiste("x_lo", ("LOTTOGEWINN",), "#c9995c", .56, .44, .40); W.scheine = [H.schein(f"x_sc{i}") for i in range(18)]; W.d["scheine"] = [x for s in W.scheine for x in (s, *s.children)]; W.d["wagen"], W.rollen = H.klowagen("x_wa"); W.d["schweiss"] = tropfen("x_sw", 8, .0135)
    W.wut = leute("x_le", "wut", haufen(-2.3, 2.3, 1.05, 6.4, .56), 0); W.d["wut"] = [m[0] for m in W.wut]; W.d["hauch"] = [knete(f"x_ha{i}", beulig(zus(.05, ell((0, 0, 0), (.15, .10, .12)), ell((.15, 0, -.02), (.11, .08, .09)), ell((-.15, 0, -.01), (.10, .08, .085)), ell((.06, 0, .10), (.11, .08, .09)), ell((-.07, 0, .09), (.09, .08, .08))), .010, .07, i), mat("#e4ecf8", .95, .5, 26, leucht=.10), .012) for i in range(3)]
    # Abstand: ein Raster, dazwischen das Maßband
    G = [(x * 1.5, 1.2 + y * 1.5) for y in range(-2, 4) for x in range(-2, 3)]; W.raster = leute("x_ab", "steht", G, 0, streu=170.); W.d["raster"] = [m[0] for m in W.raster]; b = B.leer("x_mb"); ge, sw = mat("#f6c53a", .5, .03), mat("#23262c", .6, 0); B.kasten("x_mbb", (1.5, .085, .006), ge, (.75, 0, 0), .001, b)
    [B.kasten(f"x_mbs{i}", (.010, .046 if i % 5 == 0 else .026, .003), sw, (i * .05, -.042 + (.023 if i % 5 == 0 else .013), .0045), 0, b) for i in range(1, 30)]; B.kasten("x_mbg", (.13, .13, .09), mat("#c23a2e", .4, .05, glanz=.5), (-.03, 0, .04), .02, b); W.d["band"] = b; W.gegen = B.lampe("x_gl", "AREA", (0, 7.5, 2.6), 0, "#ffe2b0", 1.6, (0, 2.4, 1.0)); W.spion = B.lampe("x_sl", "POINT", (.15, -.75, 1.75), 0, "#ffd9a6", .15); return W


GEFROREN = (.24, .30, .20, .34, .27, .22, .36, .30, .26, .32)                                          # Raketen bleiben so stehen


def himmel_(W, t, laeuft):
    """laeuft: normales Feuerwerk, sonst hängt alles still am Himmel"""
    for i in range(10): p = (t * .8 + i * .37) % 1.35; O.funkeln(W.R["feuer"], i, (p if p < 1 else None) if laeuft else GEFROREN[i])


def ruft(W, k, t, x, y, T, h=1., **w):
    """in der ersten Reihe: Arme hoch, hüpfen, rufen"""
    q = abs(S(t * 5.2 + ord(k[0]))) * h; o = V(x, y, .08 * q); r = W.f[k].sp["hoch"]; g = dict(hut="party" if "party" in W.f[k].huete else None, mund=red(T, .062, .072, .004), lid=.02, braue=.9, schau=(0, -2.4, 1.5), kopf=(-6, 0, 5 * S(t * 7 + x * 5)), hand_l=o + V(.28, -.12, (1.24 + .10 * q) * r), hand_r=o + V(-.28, -.12, (1.24 + .10 * q) * r), richt_l=(.1, -.1, 1), richt_r=(-.1, -.1, 1), fuesse=[o + V(-.10, 0, 0), o + V(.10, 0, 0)]); g.update(w); return steht(W, k, t, ort=o, **g)


def in_hand(W, P, dreh=0., kipp=0., g=1.):
    """Böller in der Faust bei P"""
    W.d["boeller"].matrix_world = Matrix.Translation(P) @ Matrix.Rotation(math.radians(dreh), 4, "Z") @ Matrix.Rotation(math.radians(kipp), 4, "Y") @ Matrix.Scale(g, 4)


def zeit(W, s): W.R["zeit"].data.body = s


def g01(W, t, u, T):
    """draußen zählen alle runter"""
    W.da("volk", "uhr", "feuer", "koll", "oma", "uwe"); himmel_(W, t, True); toben(W.R["volk"], t, .12, 1.7); d = max(.6, TD("g01")); zeit(W, f"23:59:{54 + min(2, int(3 * t / d)):02d}"); ruft(W, "koll", t, -.42, 1.25, T, mund=dict(b=.060, o=.05 + .02 * S(t * 9), k=.006, zahn=True, zunge=True)); ruft(W, "oma", t, .46, 1.35, T, mund=dict(b=.058, o=.045, k=.01, zahn=True, zunge=True)); ruft(W, "uwe", t, .04, 1.95, T, mund=dict(b=.060, o=.05, k=.006, zahn=True, zunge=True)); B.kamera(mixv((0, -1.20, 1.50), (0, -.80, 1.56), u), mixv((0, 4.4, 1.18), (0, 4.4, 1.42), u), 30, 2 * S(t * 2))


def ziffer(W, t, T, k, x, y, z, cam, ziel, mm, roll, **w):
    W.da("volk", "uhr", "feuer", k, *({"uwe": ("boeller",), "teen": ("ballon",)}.get(k, ()))); himmel_(W, T, True); toben(W.R["volk"], t, .12, 1.7); zeit(W, z); f = ruft(W, k, t, x, y, T, .7, **w); B.kamera(cam, ziel, mm, roll); return f


def g02(W, t, u, T): ziffer(W, t, T, "uwe", -.05, .55, "23:59:57", mixv((.12, -.82, 1.02), (.10, -.64, 1.04), aus(u)), (-.02, .55, 1.30), 32, 5, hand_l=V(.235, .30, 1.20), form_l="faust", richt_l=(0, 0, 1)); in_hand(W, V(.230, .24, 1.30), 0, 6)
def g03(W, t, u, T): ziffer(W, t, T, "teen", .06, .55, "23:59:58", mixv((-.12, -.78, .98), (-.10, -.62, 1.0), aus(u)), (.02, .55, 1.22), 32, -5, hand_l=V(.33, .52, .92), form_l="faust"); ball(W, V(.345, .95, .72), t, .82)
def g04(W, t, u, T): ziffer(W, t, T, "frau", -.02, .60, "23:59:59", mixv((.10, -.80, .94), (.08, -.64, .96), aus(u)), (0, .6, 1.10), 32, 4, hand_l=V(.08, .27, .74), richt_l=(-1, -.1, .1), flaeche_l=(0, 1, 0))


def ball(W, P, t, g=.80):
    W.d["ballon"].matrix_world = Matrix.Translation(P) @ Matrix.Rotation(math.radians(5 * S(t * 2.3)), 4, "Y") @ Matrix.Scale(g, 4)


def g05(W, t, u, T):
    """Eins? Die Uhr springt nicht um, alle schauen hoch"""
    W.da("leise", "uhr", "feuer", "teen", "frau", "uwe", "ballon", "boeller"); himmel_(W, t, False); zeit(W, "23:59:59"); hoch = dict(h=0., hand_r=None, richt_r=None, lid=.04, braue=1.1)
    ruft(W, "teen", t, .02, .62, T, **{**hoch, "mund": red(T, .040, .040, -.004), "hand_l": V(.33, .56, .92), "form_l": "faust", "kopf": (-4, 0, 14), "schau": (.5, -1.2, 1.7), "hand_r": V(-.20, .46, 1.02), "richt_r": (-.6, -.2, .8)}); ball(W, V(.36, 1.02, .78), t, .82)
    ruft(W, "frau", t, -.56, 1.05, T, **{**hoch, "mund": OFFEN, "kopf": (-10, 24, 0), "schau": (.2, -.6, 1.9), "hand_l": V(-.44, .74, .70), "hand_r": V(-.72, .76, .70)}); ruft(W, "uwe", t, .58, 1.10, T, **{**hoch, "mund": dict(b=.034, o=.012, k=-.010), "kopf": (-6, -20, 0), "schau": (-.1, -.4, 1.6), "hand_l": V(.86, .86, .96), "form_l": "faust"}); in_hand(W, V(.86, .80, 1.04), 0, 6); B.kamera(mixv((.0, -1.02, 1.02), (.0, -.84, 1.04), aus(u)), mixv((0, 2.2, 1.70), (0, 2.2, 1.74), u), 30, -2)


def g06(W, t, u, T):
    """die Uhr zittert, springt aber nicht um"""
    W.da("volk", "uhr", "feuer"); himmel_(W, t, False); toben(W.R["volk"], t, .05, 2.4); r = S(t * 43); zeit(W, "23:59:59"); W.R["uhr"].rotation_euler = (0, math.radians(.9 * r), 0); W.R["uhr"].location = (.020 * S(t * 51), 6.4, .020 * abs(S(t * 37))); W.R["zeit"].scale = (.93 + .03 * abs(r),) * 3; B.kamera(mixv((-.30, 1.2, 2.10), (-.24, 1.7, 2.24), aus(u)), mixv((0, 6.4, 3.36), (0, 6.4, 3.40), u), 33, -4 + 1.0 * r)


def g07(W, t, u, T):
    """die Raketen bleiben am Himmel hängen, auch die, die gerade erst losfliegt: Uwe rüttelt am Stab, nichts passiert"""
    W.da("leise", "feuer", "uwe", "rakete", "rakete2", "rakete3", "teen"); himmel_(W, t, False); a = weich(von(t, .55, .85)); w = 6 * S((t - .80) * 13) * math.exp(-1.1 * max(0, t - .80)) * (t > .80); W.d["rakete"].matrix_world = Matrix.Translation((.22, .60, 1.56)) @ Matrix.Rotation(math.radians(7 + w), 4, "Y") @ Matrix.Scale(1.95, 4); W.d["rakete2"].matrix_world = Matrix.Translation((-.95, 2.3, 2.75)) @ Matrix.Rotation(math.radians(-11), 4, "Y") @ Matrix.Scale(1.4, 4); W.d["rakete3"].matrix_world = Matrix.Translation((.98, 3.2, 3.30)) @ Matrix.Rotation(math.radians(9), 4, "Y") @ Matrix.Scale(1.5, 4)
    steht(W, "uwe", t, ort=(-.30, .80, 0), dreh=6, hut="party", kopf=(-10, 0, 8), kopf_zu=(.17, .40, 1.55, .45), schau=(.17, .30, 1.60), lid=.0, braue=1.2, pupille=.85, mund=OFFEN, hand_l=mixv((-.02, .44, .98), W.d["rakete"].matrix_world @ V(.034, -.016, -.215), a), form_l="faust" if a > .6 else "offen", richt_l=mixv((.3, -.2, .9), (.75, .45, .35), a), flaeche_l=(.2, 1, .1), hand_r=V(-.62, .62, .62)); steht(W, "teen", t, ort=(.66, 1.35, 0), dreh=-20, kopf=(-16, 0, -6), schau=(-.2, .4, 2.6), lid=.0, braue=1.2, mund=OFFEN); B.kamera(mixv((-.02, -1.34, .98), (.02, -1.10, 1.02), u), mixv((-.02, 1.2, 1.70), (-.02, 1.2, 1.86), u), 29, 2)


# ------------------------------------------------------------------ durch den Türspion
def spion(W, t, k, *mehr):
    W.da("wut", k, *mehr); himmel_(W, t, False); toben(W.wut, t, .07, 2.3); W.spion.data.energy = 9


def i03(W, t, u, T):
    """Ich werd morgen achtzehn, du Arsch!"""
    spion(W, t, "teen", "ballon", "feuer"); q = .03 * S(t * 15); o = V(-.05, .22, .02 * abs(S(t * 9))); steht(W, "teen", t, ort=o, dreh=4, lehn=15, kopf=(-10, 0, 6 * S(t * 7)), schau=(0, -.75, 1.2), lid=.04, wut=1., braue=-.1, mund=red(T, .062, .078, -.004), hand_r=V(-.20, -.24 + q, 1.02), form_r="zeigen", richt_r=(.15, -1, .1), hand_l=V(.34, .22, .88), form_l="faust", richt_l=(0, 0, 1)); ball(W, V(.42, .72, .74), t, .86); B.kamera(mixv((0, -.92, 1.22), (0, -.80, 1.22), aus(u)), (.02, .6, 1.24), 21)


def i04(W, t, u, T):
    """Und ich hab morgen Termin!"""
    spion(W, t, "frau", "feuer"); q = abs(S(t * 8)); o = V(-.04, .24, 0); steht(W, "frau", t, ort=o, dreh=44, lehn=-9, kopf=(6, -34, 5 * S(t * 6)), schau=(0, -.75, 1.2), lid=.02, wut=.55, braue=.7, mund=red(T, .060, .076, -.002), hand_r=V(-.06, -.12 - .03 * q, .92), form_r="zeigen", richt_r=(.62, .1, -.75), hand_l=V(.40 + .02 * q, .30, .94), form_l="zeigen", richt_l=(-.6, -.35, -.7)); B.kamera(mixv((0, -.98, 1.10), (0, -.84, 1.10), aus(u)), (.02, .6, 1.02), 21)


def schwitzt(W, f, t, n=6):
    for i, o in enumerate(W.d["schweiss"]):
        p = (t * .9 + i * .23) % 1.; s = -1 if i % 2 else 1
        if i < n: o.location = f.kopfpunkt(s * (.135 + .05 * (i % 3) * .5), -.150 + .02 * (i % 3), .150 - .30 * p); o.scale = (1.1, .8, 1.2)
        else: o.scale = (.01,) * 3


def i05(W, t, u, T):
    """nur dein Nachbar Uwe will, dass du zulässt"""
    W.da("wut", "uwe", "schweiss", "feuer"); himmel_(W, t, False); toben(W.wut, t, .07, 2.3); w = S(t * 13); f = steht(W, "uwe", t, ort=(0, .48, 0), dreh=0, lehn=6, hut="party", kopf=(-2, 20 * S(t * 9), 0), schau=(0, -1.2, 1.2), lid=.0, wut=-1., braue=1.2, pupille=.72, mund=dict(b=.056, o=.022, k=-.012, zahn=True), hand_l=V(.335 + .045 * w, .14, 1.13), richt_l=(.16 + .30 * w, -.10, 1), flaeche_l=(0, -1, 0), hand_r=V(-.27, .62, .66), form_r="faust", richt_r=(.5, .8, 0)); schwitzt(W, f, t); B.kamera(mixv((.13, -1.36, 1.28), (.09, -1.04, 1.28), aus(u, 2)), mixv((.045, .6, 1.12), (.045, .6, 1.16), u), 31, -2)


def i06(W, t, u, T):
    """Lass zu! Lass bloß zu!"""
    spion(W, t, "uwe", "schweiss", "feuer"); f = steht(W, "uwe", t, ort=(.0, .20, 0), dreh=0, lehn=17, hut="party", kopf=(-12, 0, 6 * S(t * 11)), schau=(0, -.75, 1.24), lid=.0, wut=-.9, braue=1.3, pupille=.62, mund=red(T, .062, .078, -.010), hand_l=V(.30, -.22, 1.14 + .02 * S(t * 16)), richt_l=(.1, -.2, 1), flaeche_l=(0, -1, 0), hand_r=V(-.29, .38, .66), form_r="faust", richt_r=(.5, .8, 0)); schwitzt(W, f, t + .4, 8); B.kamera(mixv((0, -.86, 1.24), (0, -.74, 1.25), aus(u)), (0, .6, 1.27), 21, 3 * S(t * 5))


def i07(W, t, u, T):
    """der Böller in Uwes Hand: die Lunte ist weg, der Funke hängt still in der Luft"""
    W.da("wut", "uwe", "schweiss", "boeller", "feuer"); himmel_(W, t, False); toben(W.wut, t, .03, 1.6); z = .004 * S(t * 31); P = V(.10 + z, -.02, 1.13); f = steht(W, "uwe", t, ort=(-.14, .46, 0), dreh=14, lehn=2, hut="party", kopf=(6, 0, -6), kopf_zu=(*P, .75), schau=P + V(0, 0, .10), lid=.0, wut=-1., braue=1.3, pupille=.60, mund=dict(b=.050, o=.016, k=-.016, zahn=True), hand_l=P + V(.008, .012, -.115), form_l="faust", richt_l=(-.1, -.1, 1), hand_r=V(-.42, .24, .98), richt_r=(-.2, -.2, 1)); schwitzt(W, f, t, 6); in_hand(W, P, 0, 4, 1.05); W.funke.scale = (1.15 + .10 * S(t * 7),) * 3; B.kamera(mixv((.12, -1.02, 1.24), (.10, -.72, 1.22), aus(u, 2)), mixv((.02, .3, 1.20), (.04, .2, 1.20), u), 30, 3)


# ------------------------------------------------------------------ weg ist er
def j05(W, t, u, T):
    """der Neue fährt davon, hinten fliegen die Scheine raus"""
    W.da("neu", "auto", "schnuller", "lotto", "scheine", "feuer"); himmel_(W, t, False); x = mix(.62, -.62, u); y = mix(1.05, 1.45, u); hu = .018 * abs(S(t * 17)); M = Matrix.Translation((x, y, hu)) @ Matrix.Rotation(math.radians(-14 + 2 * S(t * 9)), 4, "Z") @ Matrix.Rotation(math.radians(1.6 * S(t * 17)), 4, "Y"); W.d["auto"].matrix_world = M; [setattr(r, "rotation_euler", (0, -t * 11, 0)) for r in W.raeder]; W.lenk.rotation_euler = (0, math.radians(-58), 0)
    W.d["lotto"].matrix_world = M @ Matrix.Translation((.36, 0, .330)) @ Matrix.Rotation(math.radians(4 * S(t * 15)), 4, "Y"); H.klappen(W.lk, .7 + .25 * S(t * 15)); s = M @ V(-.42, 0, .13); d = -104; P = M @ V(-.66, 0, .50); f = W.f["neu"]; f.pose(ort=s, dreh=d, stauch=1 + .02 * S(t * 17), kopf=(-4, 46, 4 * S(t * 9)), schau=(.2, -1.6, .95), hut="party", lid=.34, wut=.35, braue=.6, mund=LAECHELN, knie=[M @ V(-.60, .09, .36), M @ V(-.60, -.09, .36)], fuesse=[M @ V(-.68, .10, .20), M @ V(-.68, -.10, .20)], hand_r=P + V(.02, .05, .06), form_r="faust", hand_l=s + V(.10, -.34, .72 + .03 * S(t * 12)), richt_l=(.35 * S(t * 12), -.2, 1), flaeche_l=(0, -1, 0)); im_mund(W, f)
    for i, o in enumerate(W.scheine):
        p = (t * .95 + i * .0555) % 1.; q = M @ V(.40, 0, .70); w = i * 2.4; o.location = V(q.x + .95 * p + .16 * math.cos(w) + .5 * p * p, q.y - .55 * p * abs(S(w)) + .22 * S(w), q.z + .85 * p - 1.05 * p * p + .10 * S(w * 1.7)); o.rotation_euler = (t * 3 + w, .6 * S(t * 4 + w), t * 2.2 + w); o.scale = (1.15 * min(1, p * 8),) * 3
    B.kamera(mixv((.14, -1.16, .98), (-.08, -.98, .98), u), mixv((.24, 1.2, .46), (-.08, 1.3, .48), u), 30, -2)


def g_leute(W, t, wende, wohin):
    """alle drehen sich um: wende(i) = Beginn, wohin = Drehung in Grad"""
    for i, (o, x, y, p) in enumerate(W.R["leise"]):
        if "blick0" not in o: o["blick0"] = o.rotation_euler[2]
        a = weich(von(t, wende(p), wende(p) + .22)); o.rotation_euler = (0, 0, o["blick0"] + math.radians(wohin) * a * (1 if x > 0 else -1)); o.location = (x, y, .05 * 4 * a * (1 - a))


def k01(W, t, u, T):
    """da hustet hinten einer: alle drehen sich um"""
    W.da("leise", "feuer", "teen", "frau", "uwe", "hauch"); himmel_(W, t, False); g_leute(W, t, lambda p: .34 + .05 * p, 176); a = weich(von(t, .42, .66))
    for k, x, y, s in (("teen", -.40, .95, 1), ("uwe", .06, .80, -1), ("frau", .52, 1.05, 1)): steht(W, k, t, ort=(x, y, .05 * 4 * a * (1 - a)), dreh=150 * s * a, hut="party" if k == "uwe" else None, kopf=(0, 26 * s * a, 0), lid=.0, braue=1.2, wut=-.4, pupille=.8, mund=mix_mund(STRICH, OFFEN, a), blick=(.6 * s * a, 0))
    for i, (o, t0, x, g) in enumerate(zip(W.d["hauch"], (.10, .36, .62), (-.02, .34, .10), (1.15, 1.35, 1.6))):       # dreimal Husten: Jede Wolke ploppt heraus, steigt und zieht zur Seite weg
        p = von(t, t0, t0 + .14); q = von(t, t0, t0 + .95); o.location = V(x + (-.42, .46, .06)[i] * aus(q), 4.5 - .10 * i, 1.52 + .34 * aus(p) + .34 * q); o.scale = (g * (aus(p) + .16 * S(PI * p) - .30 * q) * (p > 0) + .001,) * 3; o.rotation_euler = (0, math.radians((-1, 1, -1)[i] * 16 * q), 0)
    B.kamera(mixv((0, -1.42, 1.62), (0, -1.10, 1.66), u), mixv((0, 2.4, 1.22), (0, 2.4, 1.24), u), 31, 1)


def gasse(x, y, breite=.95): return (1 if x >= 0 else -1) * (abs(x) * .55 + breite + .04 * y)


def k02(W, t, u, T):
    """halb Deutschland springt zur Seite"""
    W.da("leise", "feuer", "teen", "frau", "uwe"); himmel_(W, t, False); W.gegen.data.energy = 260 * weich(von(t, .10, .5))
    for i, (o, x, y, p) in enumerate(W.R["leise"]):
        if "blick0" not in o: o["blick0"] = o.rotation_euler[2]
        a = weich(von(t, .02 + .020 * p, .34 + .020 * p)); s = 1 if x >= 0 else -1; o.location = (mix(x, gasse(x, y), a), y, .34 * 4 * a * (1 - a)); o.rotation_euler = (0, math.radians(18 * s * 4 * a * (1 - a)), o["blick0"] + math.radians(176 * (1 - a) + 62 * a) * s)
    for k, x, y, s, zx in (("teen", -.40, .95, -1, -.98), ("uwe", .06, .80, 1, .86), ("frau", .52, 1.55, 1, 1.12)): a = weich(von(t, .02, .32)); h = .30 * 4 * a * (1 - a); o = V(mix(x, zx, a), y, h); steht(W, k, t, ort=o, dreh=-s * 38, seit=-14 * s * 4 * a * (1 - a), hut="party" if k == "uwe" else None, lid=.0, braue=1.3, wut=-.6, pupille=.75, mund=OFFEN, kopf_zu=(0, 3.0, 1.3, .6), schau=(0, 3.0, 1.3), hand_l=o + V(.32, -.12, 1.10), hand_r=o + V(-.32, -.12, 1.10), richt_l=(.4, -.2, 1), richt_r=(-.4, -.2, 1), fuesse=[o + V(-.12, 0, .04), o + V(.12, 0, 0)])
    B.kamera(mixv((0, -1.72, 1.70), (0, -1.36, 1.62), u), mixv((0, 2.6, 1.02), (0, 2.6, 1.06), u), 30)


def k02b(W, t, u, T):
    """genau eins fünfzig: von oben, mit Maßband"""
    W.da("raster", "band", "uwe"); W.R["sonne"].data.energy = 1.8; a = aus(von(t, .10, .42), 3); W.d["band"].matrix_world = Matrix.Translation((-.75, 1.02, .035)) @ Matrix.Diagonal((max(.06, a), 1.4, 1, 1))
    for i, (o, x, y, p) in enumerate(W.raster): b = von(t, .0, .16 + .02 * p); o.location = (x - .75, y, .22 * 4 * b * (1 - b)); o.hide_render = abs(y - 1.2) < .1 and abs(x - .0) < .1
    o = V(-.75, 1.2, 0); steht(W, "uwe", t, ort=o, dreh=64, lehn=34, hut="party", kopf=(-18, 0, 0), schau=(.75, .9, 1.4), lid=.0, braue=1., mund=LAECHELN, hand_l=V(-.42, 1.06, .34), hand_r=V(-.52, .92, .40), form_l="faust", form_r="faust"); B.kamera(mixv((-.02, -.30, 4.6), (.04, -.10, 4.2), aus(u, 2)), mixv((0, 1.05, 0), (0, 1.05, 0), u), 30, -7); return dict(mass=V(0, 1.02, .05))


def k03(W, t, u, T):
    """und da steht 2020: erst nur ein Umriss im Gegenlicht"""
    W.da("leise", "feuer", "zz", "wagen"); himmel_(W, t, False); a = weich(von(t, .30, .75)); W.gegen.data.energy = mix(620, 150, a); W.R["l1"].data.energy = mix(10, 84, a); W.R["l2"].data.energy = mix(6, 44, a); W.R["sonne"].data.energy = mix(.35, 1.25, a)
    for i, (o, x, y, p) in enumerate(W.R["leise"]):
        if "blick0" not in o: o["blick0"] = o.rotation_euler[2]
        o.location = (gasse(x, y, 1.12), y, 0); o.rotation_euler = (0, 0, o["blick0"] + math.radians(58) * (1 if x >= 0 else -1))
    o = V(0, mix(2.7, 2.2, u), 0); f = W.f["zz"]; gehen(f, o.x, o.y, t, 0, 1.1, kopf=(-4, 0, 3), schau=(0, -1.6, 1.0), lid=.24, wut=.1, braue=.6, mund=dict(b=.050, o=.0, k=.018), hand_l=o + V(.33, -.02, .62), hand_r=o + V(-.36, .20, .60), form_r="faust"); W.d["wagen"].matrix_world = Matrix.Translation(o + V(-.62, .98, 0)) @ Matrix.Rotation(math.radians(76), 4, "Z"); B.kamera(mixv((.16, -.72, .56), (.12, -.52, .60), aus(u, 2)), mixv((-.06, 2.4, 1.02), (-.06, 2.4, 1.02), u), 31, -2)


def k04(W, t, u, T):
    """mit Klopapier: der Turm wackelt"""
    W.da("leise", "feuer", "zz", "wagen"); himmel_(W, t, False); W.gegen.data.energy = 150
    for i, (o, x, y, p) in enumerate(W.R["leise"]):
        if "blick0" not in o: o["blick0"] = o.rotation_euler[2]
        o.location = (gasse(x, y, 1.30), y, 0); o.rotation_euler = (0, 0, o["blick0"] + math.radians(58) * (1 if x >= 0 else -1))
    w = 1.6 * S(t * 6.5); W.d["wagen"].matrix_world = Matrix.Translation((-.34, 1.66, 0)) @ Matrix.Rotation(math.radians(-10), 4, "Z") @ Matrix.Rotation(math.radians(w), 4, "Y"); z = V(.46, 1.42, 0); steht(W, "zz", t, ort=z, dreh=-18, seit=-7, kopf=(-4, 0, 7), schau=(0, -1.4, 1.3), lid=.26, wut=-.3, braue=.9, mund=dict(b=.054, o=.0, k=.022), hand_r=V(.08, 1.42, 1.12), richt_r=(-1, 0, .3), flaeche_r=(-1, .3, 0), hand_l=nah(z, -18, .24, .06, .60), form_l="faust"); B.kamera(mixv((.06, -1.05, .94), (.04, -.85, 1.02), aus(u, 2)), mixv((.0, 1.6, .86), (.0, 1.6, 1.02), aus(u, 2)), 30, 2)


def g_platz(W):
    R = W.R; zeit(W, "23:59:59"); R["uhr"].location = (0, 6.4, 0); R["uhr"].rotation_euler = (0, 0, 0); R["zeit"].scale = (.93,) * 3; W.funke.scale = (1,) * 3
    for k, e in (("l1", 88), ("l2", 44), ("l3", 60), ("sonne", 1.25)): R[k].data.energy = e
    W.gegen.data.energy = W.spion.data.energy = 0
    for o, x, y, p in R["leise"]:
        o.location = (x, y, 0)
        if "blick0" in o: o.rotation_euler = (0, 0, o["blick0"])


HUB.update(k01=(200, 200), g01=(120, 120), g02=(180, 180), g03=(180, 180), g04=(180, 180), g05=(380, 380), g07=(230, 230), i03=(290, 270), i04=(60, 60), i06=(390, 370), i07=(190, 190), j05=(170, 170))


# ================================================================== Backofen von innen
def w_ofen():
    W = Welt("ofen"); W.R = H.ofen()
    for k in ("du", "alt"): W.f[k] = C.figur(k)
    W.d["uhr"], W.anzeige = H.kurzzeit("x_kw"); return W


def ofen(W, t, u, T, naeher):
    """zwei Gesichter vor der offenen Ofenklappe"""
    glut = 1 + .08 * S(t * 3); W.R["glut"].data.energy = 9 * glut; W.R["pizza"].rotation_euler = (0, 0, 0)
    W.f["du"].pose(ort=(-.24, 1.02, -.42), dreh=6, lehn=24, stauch=atem(t), kopf=(2, 0, -5), kopf_zu=(.0, -.2, .64, .3), schau=(-.02, -.24, .66), lid=.10 if not naeher else lid(t, .30), braue=.8 if not naeher else .3, wut=-.5, mund=dict(b=.050, o=.020, k=.012, zunge=True) if not naeher else dict(b=.044, o=.0, k=-.018), hand_l=V(-.06, .62, .47), hand_r=V(-.42, .66, .47), richt_l=(0, -.9, .2), richt_r=(0, -.9, .2))


def h03(W, t, u, T):
    """nur deine Pizza braucht noch zwei Minuten"""
    W.da("du", "alt", "uhr"); ofen(W, t, u, T, False); W.anzeige.data.body = "02:00"; W.f["alt"].pose(ort=(.30, 1.10, -.50), dreh=-8, lehn=20, kopf=(4, 0, 6), kopf_zu=(.0, -.2, .64, .3), schau=(.0, -.24, .66), lid=.16, braue=.7, mund=dict(b=.050, o=.016, k=.010, zunge=True), hand_l=V(.46, .66, .47), hand_r=V(.14, .62, .47), richt_l=(0, -.9, .2), richt_r=(0, -.9, .2)); W.d["uhr"].matrix_world = Matrix.Translation((0, -1.0, -9)); B.kamera(mixv((.0, -.86, .80), (.0, -.78, .81), u), mixv((.0, .6, .52), (.0, .6, .54), u), 24, 1)


def h04(W, t, u, T):
    """für immer: der Küchenwecker bleibt auf 02:00 stehen"""
    W.da("du", "alt", "uhr"); ofen(W, t, u, T, True); W.anzeige.data.body = "02:00" if (t * 2.2) % 1 < .72 else "02 00"; h = aus(von(t, 0, .16)); P = V(.17, .30, mix(.60, .86, h) + .006 * S(t * 23)); W.d["uhr"].matrix_world = Matrix.Translation(P) @ Matrix.Rotation(math.radians(5 + 3 * S(t * 21)), 4, "Y") @ Matrix.Scale(1.25, 4)
    W.f["alt"].pose(ort=(.36, 1.10, -.50), dreh=-14, lehn=18, kopf=(2, 0, 9), schau=P, kopf_zu=(*P, .4), lid=.0, braue=1.2, wut=-.8, pupille=.8, mund=OFFEN, hand_l=V(.60, .62, .60), hand_r=P + V(.02, .055, -.070), form_r="faust", richt_r=(-.2, -.2, 1), richt_l=(0, -.6, .8)); B.kamera(mixv((.02, -.76, .82), (.04, -.66, .83), aus(u)), mixv((.02, .6, .62), (.03, .6, .63), u), 24, -2)


def g_ofen(W): pass


# ================================================================== Verzeichnis und Grundstellung
WELTEN = {k[2:]: v for k, v in list(globals().items()) if k.startswith("w_") and callable(v)}


def schneezeit(T):
    """zwischen „Eins?“ und Mitternacht steht die Zeit: auch die Flocken hängen in der Luft"""
    a, b = TA("g05") or 1e9, TA("k09") or 1e9; return T if T < a else a if T < b else a + T - b


def grund(W):
    """vor jedem Bild: alles Besondere zurücksetzen"""
    g = globals().get("g_" + W.name); g and g(W)
