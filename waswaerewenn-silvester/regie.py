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
import orte as O
from bau import beulig, ell, kap, kas, knete, licht_mat, mat, ring, weg, zus
from einstellungen import PLAN  # noqa: F401

HIER = os.path.dirname(os.path.abspath(__file__)); S = math.sin; PI = math.pi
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


# Bild so weit anheben (Bildpunkte bei 1920 Höhe, am Anfang / am Ende), dass Münder und Requisiten frei über den Untertiteln stehen
HUB = {"o07": (150, 150), "o08": (150, 150), "p01": (130, 150), "p03": (120, 130), "p04": (190, 210), "p06": (20, 200), "w01": (230, 230), "b01": (-140, 0), "b03": (90, 10), "b05": (-140, 0), "m01": (150, 170), "w02": (250, 250), "x02": (190, 190), "x01": (40, 40), "n02": (220, 240), "b09": (110, 110), "b12": (60, 60), "q04": (-150, -30)}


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


def helmhut(f, k, farben=("#e2a21f", "#d65b8d")):
    """Partyhut oben auf dem Einsatzhelm"""
    g = B.leer(k + "_ph", (.02, 0, .262), f.kopf, (-6, 8, 0)); [B.dreh(f"{k}_ph{i}", [(.085 * (1 - i / 5), .19 * i / 5), (.085 * (1 - (i + 1) / 5) + 1e-4, .19 * (i + 1) / 5)], mat(farben[i % 2], .5, .1), eltern=g, n=30, zu=False) for i in range(5)]; B.kugel(k + "_phb", .026, mat("#fff3d6", .9, .8, 60), (0, 0, .195), g); f.alle += [o for o in bpy.data.objects if o.name.startswith(k + "_ph")]


def konfetti(W, K, t, an=True, boden=0.):
    for o, p, r, v in K: o.hide_render = not an; o.location = V(p.x + .06 * S(t * 2 + p.y * 9), p.y, boden + (p.z - boden - t * v) % (3.3 - boden)); o.rotation_euler = tuple(r * t)


def handy(W, f, k="tel"):
    """Handy am rechten Ohr: Rückgabe (Ort der Hand, Richtung der Finger)"""
    M = f.K @ Matrix.Translation((-.292, -.115, -.015)) @ Matrix.Rotation(math.radians(-38), 4, "Z") @ Matrix.Rotation(math.radians(13), 4, "Y") @ Matrix.Scale(1.65, 4); W.d[k].matrix_world = M; return M @ V(-.010, .012, -.052), M.to_3x3() @ V(0, 0, 1)


def tasse(W, k, H, dreh=180, kipp=0.):
    """Becher so stellen, dass der Henkel bei H liegt; dreh 180 = Henkel links im Bild (rechte Hand der Figur)"""
    s = -1 if abs(dreh) > 90 else 1; return setz(W.d[k], V(*H) + V(-s * .082, 0, -.055), dreh, kipp)


# ================================================================== Welten
def w_buero():
    W = Welt("buero"); W.R = O.buero(); W.f["du"] = C.figur("du", sitz=True)
    for k in ("jens", "chefin", "koll1", "koll2", "koll3", "koll4", "arzt"): W.f[k] = C.figur(k)
    W.d["becher"] = O.becher("x_be"); br = mat("#3a2012", .1, 0, glanz=1.); W.d["spritz"] = [B.kugel(f"x_sp{i}", .010 + .010 * ((i * 7) % 5) / 5, br, n=12) for i in range(34)]; W.d["lache"] = [knete("x_la", beulig(ell((0, 0, 0), (.30, .20, .016)), .012, .16, 3), br, .009)]; W.d["fleck"] = [knete("x_fl", beulig(ell((0, 0, 0), (.055, .02, .075)), .01, .05, 5), br, .006)]
    W.d["kerze"], W.flamme, W.klicht = O.kerze("x_ke", .16); W.d["foto"] = O.foto("x_fo"); W.d["blumen"] = O.blumen("x_bl", ("#f3ead7", "#f3ead7", "#f3ead7", "#f3ead7", "#f3ead7", "#f3ead7")); W.d["traene"] = tropfen(); W.d["dose"] = B.kasten("x_do", (.20, .14, .08), mat("#4a9b57", .4, .05, glanz=.4), rund=.02)
    du = W.f["du"]; go = mat("#f0c23a", .22, .9, 34, glanz=.9); W.d["gold"] = [knete("x_go", beulig(weg(.02, ell((0, .012, .20), (.275, .218, .36)), kas((0, -.27, .20), (.075, .20, .5), .03), kas((0, 0, .62), (.4, .4, .115), .02)), .010, .07, 6), go, .010, du.rumpf)]
    sw = mat("#23262c", .4, .03, glanz=.4); W.d["steth"] = [B.rohr(f"x_st{i}", np.linspace((0, 0, 0), (0, 0, 1), 12), .0075, sw, n=8) for i in range(3)] + [B.zyl("x_sk", .032, .016, mat("#cfd3d8", .2, 0, glanz=.9), n=24)]; W.d["tuch"] = O.tuch_knuell("x_tu", (0, 0, 0), 1.3, 4); W.baum = lambda an: [setattr(o, "hide_render", not an) for o in bpy.data.objects["b_baum"].children_recursive]; return W


def w_kueche():
    W = Welt("kueche"); W.R = O.kueche(); W.f["mutter"] = C.figur("mutter"); W.d["tel"] = D.telefon("x_tel"); W.d["traene"] = tropfen(); W.d["tuch"] = O.tuch_knuell("x_tu", (0, 0, 0), 1.35, 4); return W


def w_wohn():
    W = Welt("wohn"); W.R = O.wohnzimmer(); W.f["du"] = C.figur("du", "du_pj", schuhe="#d9763a", hut="party", hutfarbe="#3f8fbf")
    for k in ("sek1", "sek2"): W.f[k] = C.figur(k, "sek", hut=["helm"]); helmhut(W.f[k], k, ("#e2a21f", "#d65b8d") if k == "sek1" else ("#3f8fbf", "#f6c53a"))
    W.d["sofa"] = W.R["sofa"]; W.d["kissen"] = W.R["kissen"]; W.d["decke"] = O.decke_sitz("x_de"); W.d["decke_f"] = knete("x_df", beulig(zus(.02, kas((0, 0, .045), (.20, .14, .035), .03), kas((0, .005, .105), (.19, .13, .035), .03)), .006, .08, 2), mat("#3f7fa8", .95, 0, strick=58.), .010); W.d["wecker"] = W.R["wecker"]; W.d["tel"] = D.telefon("x_tel"); W.d["troete"] = D.partytroete("x_tro")
    W.d["glitz"] = [B.leer(f"x_gz{i}") for i in range(9)]
    for i, g in enumerate(W.d["glitz"]): knete(f"x_gz{i}k", zus(.004, kap((0, 0, -.055), (0, 0, .055), .003), kap((-.035, 0, 0), (.035, 0, 0), .003), ell((0, 0, 0), (.012, .008, .012))), licht_mat("#fff0b0", 14.), .003, g)
    W.d["glitz"] = W.d["glitz"] + [c for g in W.d["glitz"] for c in g.children]; q = np.random.default_rng(4); W.scherben = []
    for i in range(46):
        a = q.uniform(.03, .10); w = np.sort(q.uniform(0, 2 * PI, 3 + i % 2)); P = np.stack([np.cos(w) * a, np.zeros(len(w)), np.sin(w) * a], 1); o = B.objekt(f"x_sch{i}", P, np.arange(len(w))[None], mat("#cfe8f6", .08, 0, glanz=1., leucht=.25), weich=False); W.scherben.append((o, V(q.uniform(-.55, .55), 2.05, q.uniform(1.2, 2.1)), V(q.uniform(-1.1, 1.1), q.uniform(-3.4, -1.2), q.uniform(-.2, 2.0)), q.uniform(-9, 9, 3)))
    W.d["scherben"] = [x[0] for x in W.scherben]; W.ballons = [D.ballon(f"x_ba{i}", (0, 0, 0), f, None, .7) for i, f in enumerate(("#e2434a", "#f6c53a", "#3f8fbf"))]; W.d["ballon"] = [c for b in W.ballons for c in b.children_recursive]; W.spot = B.lampe("x_spot", "SPOT", (0, -.2, 2.6), 0, "#ffe2a0", .10, (0, 1.4, .6), winkel=46); W.tv = B.lampe("x_tv", "AREA", (0, -1.0, .95), 0, "#8fb8ff", .8, (0, 1.4, 1.)); return W


def w_studio():
    W = Welt("studio"); W.R = O.studio(); W.f["anker"] = C.figur("anker", sitz=True); W.d["traene"] = tropfen(); W.d["tuch"] = O.tuch_knuell("x_tu", (0, 0, 0), 1.3, 4); return W


def w_haustuer():
    W = Welt("haustuer"); W.R = O.haustuer(); W.f["nachbar"] = C.figur("nachbar"); W.f["rep"] = C.figur("rep", "koll2", hut="muetze", hutfarbe="#3f8fbf", pulli="#c23a2e", kragen="#f3ead7"); W.d["mikro"] = O.mikro("x_mi", "#c23a2e"); W.d["traene"] = tropfen(); W.d["hauch"] = [B.kugel(f"x_ha{i}", .05, B.dunst("#ffffff", .35), n=16) for i in range(4)]; return W


def w_bundestag():
    W = Welt("bundestag"); W.R = O.bundestag(); W.d["leute"] = [m[0] for m in W.R["leute"]]; W.d["baenke"] = [o for o in bpy.data.objects if o.name.startswith(("u_sl", "u_ti", "u_tv"))]
    for k in ("abg1", "abg2", "abg3"): W.f[k] = C.figur(k)
    h = B.leer("x_hut"); [B.dreh(f"x_hu{k}", [(.115 * (1 - k / 5), .25 * k / 5), (.115 * (1 - (k + 1) / 5) + 1e-4, .25 * (k + 1) / 5)], mat("#e23b3b" if k % 2 else "#f7d04a", .5, .1), eltern=h, n=28, zu=False) for k in range(5)]; B.kugel("x_hub", .034, mat("#fff3d6", .9, .8, 60), (0, 0, .255), h); W.d["hut"] = h; return W


def w_gala():
    W = Welt("gala"); W.R = O.gala()
    for k in ("moderator", "kind1", "kind2"): W.f[k] = C.figur(k)
    for k in ("tisch", "schwein", "hammer", "stand", "sockel"): W.d[k] = W.R[k]
    W.d["muenzen"] = [m[0] for m in W.R["muenzen"]]; W.d["scherben"] = [m[0] for m in W.R["scherben"]]; W.d["konf"] = [m[0] for m in W.R["konf"]]; W.d["mikro"] = O.mikro("x_mi", "#e2a21f"); W.d["traene"] = tropfen(); return W


HELDEN = dict(jens="#e2a21f", chefin="#8a5fb0", mutter="#3f8fbf", nachbar="#d65b8d")


def w_platz():
    W = Welt("platz"); W.R = O.volk(O.platz()); W.f["du"] = C.figur("du", "du_pj", sitz=True, hut="party", hutfarbe="#3f8fbf")
    for k, h in HELDEN.items(): W.f[k] = C.figur(k, hut="party", hutfarbe=h)
    W.f["schaffner"] = C.figur("schaffner")
    for i in range(1, 5): k = f"sek{i}"; W.f[k] = C.figur(k, "sek", hut=["helm"]); helmhut(W.f[k], k, (("#e2a21f", "#d65b8d"), ("#3f8fbf", "#f6c53a"), ("#4a9b57", "#f3ead7"), ("#e23b3b", "#f6c53a"))[i - 1])
    for k in ("sofa", "tafel", "uhr", "mond", "leiter", "schnur", "knauf"): W.d[k] = W.R[k]
    W.d["decke"] = O.decke_sitz("x_de"); W.d["teppich"] = [bpy.data.objects[n] for n in ("o_tp", "o_tk-1", "o_tk1")]; W.d["volk"] = [m[0] for m in W.R["volk"]]; W.d["leise"] = [m[0] for m in W.R["leise"]]; W.d["feuer"] = [c for g in W.R["feuer"] for c in g.children]; W.d["traene"] = tropfen(); W.d["blase"] = B.kugel("x_bla", .06, mat("#dff2ff", .05, 0, glanz=1., klar=.22), n=30)
    W.d["schuhe"] = [knete(f"x_su{i}", weg(.01, zus(.02, ell((0, -.05, .045), (.062, .112, .052)), ell((0, .02, .06), (.056, .065, .06))), ell((0, .035, .115), (.036, .046, .055))), mat(f, .4, .12, 60, glanz=.3), .007) for i, f in enumerate(("#5b3a26", "#5b3a26", "#8a2f52", "#14161a"))]; q = np.random.default_rng(6); W.konf = []
    for i in range(130): o = B.objekt(f"x_ko{i}", [(-.012, 0, -.009), (.012, 0, -.009), (.012, 0, .009), (-.012, 0, .009)], [(0, 1, 2, 3)], mat(("#e2a21f", "#c23a2e", "#f3ead7", "#d65b8d", "#3f8fbf", "#4a9b57")[i % 6], .5, 0), weich=False); W.konf.append((o, V(q.uniform(-1.6, 1.6), q.uniform(-1.0, 3.0), q.uniform(.2, 3.2)), q.uniform(-7, 7, 3), q.uniform(.35, .75)))
    W.d["konf"] = [x[0] for x in W.konf]; W.mondl = B.lampe("x_ml", "POINT", (0, 0, 3), 0, "#fff0bf", .30); W.socke = mat("#f3ead7", .95, .3, 120); W.schuhm = {k: [u.children[0].data.materials[0] for _, _, u in W.f[k].beine] for k in W.f if W.f[k].beine}; return W


def w_morgen():
    W = Welt("morgen"); W.R = O.platz(True); W.f["du"] = C.figur("du", "du_pj", sitz=True, hut="party", hutfarbe="#3f8fbf"); W.f["jens"] = C.figur("jens", sitz=True, hut="party", hutfarbe="#e2a21f"); W.d["sofa"] = W.R["sofa"]; W.d["decke"] = O.decke_sitz("x_de"); W.d["decke2"] = O.decke_sitz("x_d2", "#c98a14"); W.d["becher"] = O.becher("x_be"); W.d["becher2"] = O.becher("x_b2", "#3f8fbf"); W.d["dampf"] = [B.kugel(f"x_da{i}", .030, B.dunst("#ffffff", .30), n=18) for i in range(6)]; return W


WELTEN = dict(buero=w_buero, kueche=w_kueche, wohn=w_wohn, studio=w_studio, haustuer=w_haustuer, bundestag=w_bundestag, gala=w_gala, platz=w_platz, morgen=w_morgen)


def grund(W):
    """vor jedem Bild: alles Besondere zurücksetzen"""
    T = getattr(W, "T", 0); R = W.R
    if W.name == "wohn":
        W.spot.data.energy = W.tv.data.energy = R["warm"].data.energy = R["blau"].data.energy = 0; Q.schneit(R["schnee"], T); R["sofa"].location = (0, 1.42, 0); R["sofa"].rotation_euler = (0, 0, 0); R["kissen"].location = (.56, 1.52, .66)
        for o in R["kreuz"]: o.hide_render = False
        for i in range(5): Q.funkt(R["feuer"], i, None)
    if W.name in ("buero", "kueche", "haustuer", "platz"): Q.schneit(R["schnee"], T + 2)
    if W.name == "platz": platz_grund(W, T)


# ================================================================== Büro
BP = V(0, 1.42, 0)                                                                                     # dein Platz hinter dem Schreibtisch


def du_sitzt(W, t, **w):
    o = w.pop("ort", BP); w.setdefault("hand_l", V(o[0] + .18, o[1] - .36, .665)); w.setdefault("hand_r", V(o[0] - .18, o[1] - .36, .665)); return steht(W, "du", t, ort=o, **w)


def kollegen(W, t, hoch=1., K=(0, 1.3, 1.1), mund=None, **w):
    """vier Köpfe schießen hinter den Trennwänden hoch"""
    for i, (k, x) in enumerate((("koll1", -1.90), ("koll2", -1.20), ("koll4", 1.22), ("koll3", 1.92))):
        a = feder(max(0., t - .06 - .11 * i), 2., 6) if hoch is None else hoch; z = mix(-.62, .03, a); hy = mix(2.30, 2.02, weich((z + .07) / .09)); W.f[k].pose(ort=(x, 2.30, z), schau=K, kopf_zu=(*K, .85), lid=.03, braue=.8, mund=mund or OFFEN, hand_l=V(x + .17, hy, max(.7, 1.10 + min(z, .03))), hand_r=V(x - .17, hy, max(.7, 1.10 + min(z, .03))), richt_l=(0, -1, .1), richt_r=(0, -1, .1), flaeche_l=(0, 0, -1), flaeche_r=(0, 0, -1), ellbogen=(.1, .5, -1.4), **w)


def jens_nah(W, t, T, a, y0=.70, y1=.02, x=0., mug="becher", **w):
    """Jens beugt sich in die Linse und fragt"""
    y = mix(y0, y1, a); j = W.f["jens"]; q = dict(lid=.05, lid_r=.05 + .8 * max(0, 1 - abs(t - .95) / .10), braue=.55 + .45 * S(t * 7.5), blick=(0, -.05), mund=red(T, .068, .050, .016)); q.update(w); H = V(x - .30, y - .40, .955 + .012 * S(t * 6))
    j.pose(ort=(x, y, 0), lehn=mix(3, 17, a), kopf=(-9 * a + 2 * S(t * 5), 5 * S(t * 2.7), 6 * S(t * 3.1)), hand_r=H, form_r="faust", richt_r=(.3, -.7, .5), stauch=atem(t), **q); tasse(W, mug, H + V(.0, -.035, .0), 180); return j


def b01(W, t, u, T):
    """Haken: Jens klatscht mit dem Gesicht fast an die Linse"""
    W.da("jens", "becher", "koll2", "koll4"); a = aus(von(t, -.02, .20), 3); jens_nah(W, t, T, a, y0=.17); kollegen(W, t, 1., (0, -2, 1.1), LAECHELN); B.kamera(mixv((0, -.88, 1.13), (0, -.80, 1.13), u) - V(0, .46 * (1 - a), -.02 * (1 - a)), (0, .1, 1.145), 25, 2.2 * S(t * 2.3))     # Jens steht vor dem Tisch, den Satz nach vorn macht die Kamera


def b02(W, t, u, T):
    """„Nichts.“"""
    W.da("du", "jens", "becher"); s = feder(von(t, .50, 1.5), 1.6, 6); K = V(-.42, -.25, 1.2); du_sitzt(W, t, schau=K, kopf_zu=(*K, .35), kopf=(0, 0, 9 * s), lid=.24, braue=.55 * s, mund=red(T, .046, .034, -.006), stauch=1 + .05 * s, hand_l=mixv((.18, 1.06, .665), (.37, 1.12, .93), s), hand_r=mixv((-.18, 1.06, .665), (-.37, 1.12, .93), s), richt_l=(.75, -.45, .25), richt_r=(-.75, -.45, .25), flaeche_l=(0, -.2, 1), flaeche_r=(0, -.2, 1))
    H = V(-.12, -.02, .90); W.f["jens"].pose(ort=(-.50, -.10, 0), dreh=158, kopf=(0, 0, 3 * S(t * 3)), hand_r=H, form_r="faust", richt_r=(.2, .8, .4)); tasse(W, "becher", H + V(0, .035, 0), 180); B.kamera(mixv((.20, -.70, 1.23), (.16, -.52, 1.21), u), (.0, 1.3, 1.02), 36)


def b03(W, t, u, T):
    """Jens aus der Buchhaltung: das Grinsen fällt aus dem Gesicht"""
    W.da("jens", "becher", "koll2"); a = von(t, .16, .30); H = V(-.28, -.36, .95 + .006 * S(t * 40) * a); kollegen(W, t, 1., (0, 0, 1.1), STRICH); m = LAECHELN if a < .5 else dict(b=.030, o=.040, k=0, z=-.125); W.f["jens"].pose(ort=(0, .06, 0), lehn=mix(6, -5, a), kopf=(mix(4, -5, a), 0, mix(6, 0, a)), lid=mix(.16, .0, a), braue=mix(.3, 1.15, a), pupille=mix(1, .60, a), blick=(0, 0), mund=m, hand_r=H, form_r="faust", richt_r=(.3, -.7, .5)); tasse(W, "becher", H + V(0, -.035, 0), 180); B.kamera(mixv((.05, -1.12, 1.20), (.02, -.92, 1.19), aus(u)), (-.02, .05, 1.12), 36, -2)


def b04(W, t, u, T):
    """der Kaffeebecher fällt"""
    W.da("jens", "becher", "spritz", "lache"); f = .40; q = von(t, .0, f); z = mix(.92, .0, q ** 1.7); d = max(0., t - f); W.f["jens"].pose(ort=(0, .46, 0), lid=0, braue=1.2, mund=OFFEN, hand_r=V(-.30, .06, .95), form_r="offen", richt_r=(.3, -.9, .1), hand_l=V(.30, .06, .95), form_l="offen", richt_l=(-.3, -.9, .1))
    if d <= 0: W.d["becher"].matrix_world = Matrix.Translation((-.03, -.06, z + .02)) @ Matrix.Rotation(-1.7 * q, 4, "Y") @ Matrix.Rotation(1.1 * q, 4, "X") @ Matrix.Rotation(PI, 4, "Z")
    else: h = max(0, .30 * d - 1.15 * d * d) * 1.6; W.d["becher"].matrix_world = Matrix.Translation((-.03 + .32 * d, -.06 - .10 * d, .045 + h)) @ Matrix.Rotation(1.5 + 2.2 * min(d, .28), 4, "Y") @ Matrix.Rotation(PI, 4, "Z")
    r = np.random.default_rng(5)
    for i, o in enumerate(W.d["spritz"]):
        a = r.uniform(0, 2 * PI); v, w, k = r.uniform(.5, 1.5), r.uniform(1.2, 2.9), r.uniform(.0, .10)
        if d <= 0: s = i / 34; p = V(-.03 + .05 * S(i * 2.4) * q, -.06 + .04 * math.cos(i * 1.7) * q, z + .10 + (.10 + .34 * s) * q); o.location = p; o.scale = (1, 1, 1.5)
        else: o.location = V(-.03 + math.cos(a) * v * (d + .04), -.06 + S(a) * v * (d + .04), max(.012, .03 + w * d - 4.9 * d * d)); o.scale = (1, 1, 1) if o.location.z > .02 else (1.6, 1.6, .4)
    g = max(.02, aus(d / .5, 2)); W.d["lache"][0].location = (-.02, -.06, .008 if d > 0 else -.6); W.d["lache"][0].scale = (g, g, 1.); B.kamera(mixv((.10, -1.30, .30), (.04, -1.12, .30), u), mixv((-.02, .1, .62), (0, .1, .22), weich(von(t, .05, f))), 32, 1.4 * S(t * 34) * math.exp(-7 * d) if d > 0 else 0)


def b05(W, t, u, T):
    """„Nichts? Gar nichts?“"""
    W.da("jens", "fleck"); z = aus(von(t, .52, .74)); f = W.f["jens"]; f.pose(ort=(0, .10, 0), lehn=3 + 5 * z, kopf=(-2, 0, 3 * S(t * 26) * .5), lid=.0, braue=1.15, wut=-.8, pupille=.62, blick=(0, 0), mund=red(T, .040, .040, -.010), hand_l=V(.23, -.20, .92), hand_r=V(-.23, -.20, .92), form_l="offen", form_r="offen", richt_l=(-.3, -.2, .9), richt_r=(.3, -.2, .9), flaeche_l=(0, -1, 0), flaeche_r=(0, -1, 0)); M = f.R @ V(.05, -.150, .13); W.d["fleck"][0].location = M; B.kamera(mixv((-.03, -.88, 1.17), (0, -.60, 1.17), z) + V(0, .06 * u, 0), (0, .1, 1.13), 40, 3 - 4 * z)


def b06(W, t, u, T):
    """im Büro wird es still: alle tauchen auf"""
    W.da("du", "koll1", "koll2", "koll3", "koll4", "jens"); kollegen(W, t, None); du = du_sitzt(W, t, blick=(.95 * S(t * 5.5), .1), lid=.02, braue=.7, mund=STRICH, kopf=(0, 14 * S(t * 5.5), 0)); K = V(0, 1.3, 1.1); W.f["jens"].pose(ort=(.92, .52, 0), dreh=48, schau=K, kopf_zu=(*K, .6), lid=.02, braue=1., mund=OFFEN); [setattr(o, "energy", e) for o, e in ((W.R["l1"].data, 52 - 22 * u), (W.R["l2"].data, 66 - 20 * u))]; B.kamera(mixv((0, -1.75, 1.46), (0, -1.42, 1.42), u), (0, 1.4, 1.02), 29)


def drucken(W, t, an):
    R = W.R; p = (t * 1.6) % 1.; R["blatt"].location.y = -.20 - (.13 * min(1, p * 1.5) if an else .08); R["drucker"].location = V(1.92, 1.42, .66) + (V(.004 * S(t * 70), 0, .003 * S(t * 83)) if an else V(0, 0, 0)); R["led"][0].scale, R["led"][1].scale = ((1, .5, 1) if an else (.01,) * 3), ((.01,) * 3 if an else ((1.5, .75, 1.5) if (t * 3) % 1 < .6 else (1, .5, 1)))


def b07(W, t, u, T):
    """sogar der Drucker hört auf"""
    W.da("koll4"); w = TW("l05", 8); drucken(W, t, T < w); K = V(1.9, 1.3, .95); W.f["koll4"].pose(ort=(1.22, 2.36, .10), schau=K, kopf_zu=(*K, .8), lid=.02, braue=.9, mund=OFFEN); B.kamera(mixv((1.52, -.02, 1.24), (1.66, .20, 1.16), u), mixv((1.86, 1.4, .90), (1.90, 1.4, .88), u), 36, 2)


def licht_buero(W, a=1.):
    for k, e in (("l1", 52), ("l2", 66), ("l3", 22), ("l4", 24)): W.R[k].data.energy = e * a


def b08(W, t, u, T):
    """deine Chefin nimmt dich in den Arm"""
    W.da("du", "chefin", "koll1", "koll3", "koll4"); licht_buero(W); a = aus(von(t, .06, .50), 3); dr = aus(von(t, .38, .60)); kollegen(W, t, 1., (0, 1.3, 1.1), OFFEN); x = mix(-1.25, -.33, a); q = .012 * S(t * 11) * dr; f = W.f["chefin"]
    f.pose(ort=(x, 1.50, .02), dreh=58, lehn=4 + 10 * dr, kopf=(2, 0, -14 * dr), lid=mix(.1, .92, dr), braue=.7, wut=-.7, mund=LAECHELN if dr > .5 else OFFEN, hand_l=mixv((x + .55, 1.66, 1.14), (.17, 1.60, .97), dr), hand_r=mixv((x + .42, 1.02, 1.10), (.16 + q, 1.16, .90), dr), richt_l=(1, 0, 0), richt_r=(1, .2, 0), flaeche_l=(0, -1, 0), flaeche_r=(0, 1, 0)); du_sitzt(W, t, ort=(.02 + .05 * dr, 1.42, 0), seit=7 * dr, kopf=(0, 0, 12 * dr), lid=.0, braue=.9, blick=(-.9 + .9 * dr, .1), mund=OFFEN if dr < .5 else dict(b=.030, o=.012, k=-.004), backe=.55 * dr, stauch=1 - .05 * dr); B.kamera(mixv((.10, -.72, 1.26), (.02, -.44, 1.22), u), (-.06, 1.4, 1.08), 36)


def b09(W, t, u, T):
    """und das hat sie noch nie gemacht: Wange an Wange, sie heult, drückt dich, du schaust in die Kamera"""
    W.da("du", "chefin", "koll1", "koll3", "koll4", "traene"); licht_buero(W); kollegen(W, t, 1., (0, 1.3, 1.1), WEIN); p = abs(S(t * 7)); q_ = S(t * 13); f = W.f["chefin"]
    f.pose(ort=(-.30, 1.56, .03), dreh=34, lehn=13, kopf=(2 + 2 * q_, -26, -17), lid=.78, braue=.8, wut=-1.2, mund=dict(b=.054, o=.030 + .012 * q_, k=-.028, zahn=True, zunge=True), hand_l=V(.25, 1.20, .90 + .010 * p), richt_l=(.8, .1, .25), flaeche_l=(0, 1, 0), hand_r=V(-.02, 1.74, .96), richt_r=(1, .2, 0), stauch=1 + .012 * q_)
    weint(W, f, t, 3, 4); du_sitzt(W, t, ort=(.06, 1.42, -.012 * p), seit=5, kopf=(-2, 0, 10), lid=.0 + .22 * (p < .12), braue=1.1, pupille=.8, blick=(.35 * S(t * 3), 0), mund=dict(b=.036, o=.0, k=-.012), backe=.6); B.kamera(mixv((.02, -.02, 1.23), (.01, .14, 1.22), u), (-.02, 1.35, 1.11), 38, -2)


def gedenken(W, foto=(-.20, .60, 8), kerze=(.16, .56), blumen=(-.50, .74)):
    t = .62; W.d["foto"].location = (foto[0], foto[1], t); W.d["foto"].rotation_euler = (math.radians(-7), 0, math.radians(foto[2])); W.d["kerze"].location = (*kerze, t); W.d["blumen"].location = (*blumen, t); W.d["blumen"].scale = (1.15,) * 3; T = getattr(W, "T", 0); g = 1 + .10 * S(T * 23) + .07 * S(T * 37); W.flamme.scale = (.8 * g, .8 * g, 2. * (2 - g)); W.klicht.data.energy = 2.6 * g


def b10(W, t, u, T):
    """nach der Mittagspause: auf deinem Platz steht etwas"""
    W.da("du", "kerze", "dose", "koll1", "koll2"); licht_buero(W, .62); gedenken(W); kollegen(W, t, 1., (0, 1.2, .8), WEIN); a = weich(von(t, .0, .85)); x = mix(1.10, .10, a); P = V(-.05, .6, .82); n = von(t, .75, 1.); du = du_sitzt(W, t, ort=(x, mix(1.95, 1.44, a), .012 * abs(S(t * 11)) * (1 - a)), dreh=-40 * (1 - a), schau=P, kopf_zu=(*P, .5 * a), lid=.10 - .1 * n, braue=.1 + .8 * n, mund=LAECHELN if n < .3 else STRICH, hand_l=V(x + .10, mix(1.95, 1.44, a) - .30, .84), hand_r=V(x - .10, mix(1.95, 1.44, a) - .30, .84), richt_l=(-1, -.3, 0), richt_r=(1, -.3, 0)); W.d["dose"].location = (x, mix(1.95, 1.44, a) - .33, .86); B.kamera(mixv((.42, -.62, 1.02), (.30, -.50, 1.00), u), (.04, 1.1, .93), 33)


def b11(W, t, u, T):
    """eine Kerze"""
    W.da("du", "kerze"); licht_buero(W, .55); gedenken(W); P = V(.16, .56, .82); du_sitzt(W, t, ort=(.24, 1.40, -.05), lehn=9, schau=P, kopf_zu=(*P, .5), lid=.0, braue=.9, mund=dict(b=.03, o=.010, k=-.004), hand_l=V(.31, 1.10, .86), richt_l=V(-1, -.1, .35)); B.kamera(mixv((.10, -.10, .92), (.11, .0, .90), u), (.16, .60, .82), 42, 2)


def fotohalter(W, t, s, a=1.):
    """du hältst dein eigenes Foto mit Trauerflor neben dein Gesicht: gleicher Kopf, andere Laune"""
    P = mixv((-.20, .92, .66), (-.20, .98, .985), a); W.d["foto"].location = P; W.d["foto"].rotation_euler = (math.radians(-4), 0, math.radians(5)); K = P + V(.06, .0, .22); L = V(.06, -.8, 1.12)
    return du_sitzt(W, t, ort=(.18, 1.36, -.02), lehn=5, seit=3, dreh=-4, schau=K if s < .5 else L, kopf_zu=(*mixv(K, L, s), .55), lid=.0, braue=1., pupille=.85, mund=mix_mund(STRICH, dict(b=.036, o=.026, k=-.004, zahn=False, zunge=False), s), hand_l=mixv(V(.42, 1.02, .68), V(.47, .98, .92), s), richt_l=(.35, -.55, .75) if s > .1 else (0, -1, 0), flaeche_l=(0, -.5, .85) if s > .1 else None, hand_r=P + V(-.08, .030, .025), form_r="faust", richt_r=(.2, -.5, .8))


def b12(W, t, u, T):
    """und ein Foto von dir"""
    W.da("du", "foto", "blumen", "kerze"); licht_buero(W, .74); gedenken(W, (-.17, .60, 6), (.34, .52), (-.50, .72)); fotohalter(W, t, weich(von(t, .50, .68)), aus(von(t, -.10, .26))); B.kamera(mixv((-.03, -.38, 1.21), (-.02, -.26, 1.20), u), (-.03, 1.1, 1.10), 36.5)


def cover(W, t, u, T):
    """Titelbild: du mit deinem eigenen Foto samt Trauerflor, davor die Kerze"""
    for o in bpy.data.objects:                                                    # Tafel leer: die Schrift käme sonst hinter dem Titelschild hervor
        if o.name.startswith(("b_tt", "b_tk", "b_tx", "b_tp", "b_ac")): o.hide_render = True
    W.T = .2; W.da("du", "foto", "blumen", "kerze", "koll1", "koll3"); licht_buero(W, .84); gedenken(W, (-.20, .62, 7), (.09, .56), (-.40, .60)); kollegen(W, 0, 1., (0, 1.2, .8), WEIN); fotohalter(W, 0, 1.); B.kamera((.0, -.34, 1.14), (.0, 1.1, 1.00), 37)


def mix_mund(a, b, s): return {**{k: v for k, v in b.items() if not isinstance(v, (int, float)) or isinstance(v, bool)}, **{k: mix(a.get(k, d), b.get(k, d), s) for k, d in (("b", .05), ("o", 0.), ("k", 0.), ("z", -.118))}}


def steth(W, arzt, Z):
    """Stethoskop: von beiden Ohren zusammen vor die Brust, dann ein Schlauch zum Bruststück bei Z"""
    K = arzt.K; m = arzt.R @ V(0, -.215, .30); L = W.d["steth"]
    for o, s in zip(L, (1, -1)): B.rohr_neu(o, B.bogen(K @ V(s * .195, -.01, -.02), K @ V(s * .16, -.22, -.28), m, 12), .0075, 8)
    B.rohr_neu(L[2], B.bogen(m, (V(*m) + V(*Z)) / 2 + V(0, -.06, -.16), Z, 12), .0085, 8); L[3].location = Z


def n01(W, t, u, T):
    """der Notarzt hört dich ab, du sagst: wirklich nur auf die Couch"""
    W.da("du", "arzt", "gold", "steth", "koll1", "koll2", "chefin"); licht_buero(W); W.baum(False); K = V(.5, 1.0, 1.2); du = du_sitzt(W, t, schau=(.3, .0, 1.15), kopf_zu=(.3, .0, 1.15, .4), kopf=(0, 0, 3 * S(t * 4)), lid=.12, braue=.5 + .3 * S(t * 6), mund=red(T, .050, .044), hand_l=V(.20, 1.10, .90 + .03 * S(t * 7)), hand_r=V(-.22, 1.10, .92 + .03 * S(t * 7 + 1)), richt_l=(.3, -.8, .5), richt_r=(-.3, -.8, .5), flaeche_l=(0, -.2, 1), flaeche_r=(0, -.2, 1)); kollegen(W, t, 1., (0, 1.3, 1.1), WEIN); Z = du.R @ V(.05, -.170, .27); a = W.f["arzt"]; a.pose(ort=(.55, 1.22, 0), dreh=-52, lehn=10, schau=du.kopfpunkt(0, -.1, 0), kopf_zu=(*du.kopfpunkt(0, 0, 0), .5), lid=.18, wut=-.7, braue=.4, mund=SCHMOLL, hand_l=Z + V(.065, -.035, .0), form_l="zeigen", richt_l=(-1, .3, 0), flaeche_l=(0, 1, 0), ellbogen=(.5, -.2, -1.), hand_r=V(.26, 1.62, .80)); steth(W, a, Z); K = V(0, 1.3, 1.1); W.f["chefin"].pose(ort=(-.62, 1.55, 0), dreh=30, schau=K, kopf_zu=(*K, .6), lid=.2, wut=-1., braue=.6, mund=WEIN, hand_l=V(-.42, 1.25, 1.0), hand_r=V(-.60, 1.22, 1.0)); B.kamera(mixv((.10, -.74, 1.25), (.10, -.52, 1.22), u), (.12, 1.35, 1.03), 35)


def n02(W, t, u, T):
    """da weint auch der Notarzt"""
    W.da("du", "arzt", "gold", "steth", "traene", "tuch"); licht_buero(W); p = S(t * 15); W.baum(False); du_sitzt(W, t, ort=(-.10, 1.42, 0), schau=(.5, 1.1, 1.25), kopf_zu=(.5, 1.1, 1.25, .5), lid=.42, braue=.0, mund=STRICH); a = W.f["arzt"]; q = dict(ort=(.46, 1.08, 0), dreh=-14, lehn=3 + 1.5 * p, kopf=(-1.5 + 3 * p, 0, 6), lid=.72, braue=.7, wut=-1.2, mund=dict(b=.056, o=.034 + .012 * p, k=-.030, zahn=True, zunge=True), stauch=1 + .022 * p); a.pose(**q); E = a.kopfpunkt(.115, -.245, .015); a.pose(**q, hand_l=E + V(.01, -.02, -.03), form_l="faust", richt_l=(-.2, .6, .8), hand_r=V(.12, .86, .82)); W.d["tuch"].location = E + V(-.02, -.035, -.005); weint(W, a, t, 3, 5); steth(W, a, V(.40, .86, .84)); B.kamera(mixv((.24, -.10, 1.25), (.27, .06, 1.25), u), (.36, 1.08, 1.19), 42, 3)


# ================================================================== Mutters Küche
def m01(W, t, u, T):
    """deine Mutter ruft an und weint"""
    W.da("mutter", "tel", "traene", "tuch"); p = S(t * 14); f = W.f["mutter"]; q = dict(ort=(-.10, .74, .10), dreh=6, lehn=3 + 1.6 * p, kopf=(-3 + 2.5 * p, 6, -7), schau=(-.1, -.9, 1.2), lid=.40 + .3 * max(0, p), braue=.9, wut=-1.2, mund=dict(b=.054, o=.036 + .014 * p, k=-.030, zahn=True, zunge=True), stauch=1 + .025 * p); f.pose(**q); h, r = handy(W, f); E = f.kopfpunkt(.110, -.235, .010); f.pose(**q, hand_r=h, form_r="faust", richt_r=r, hand_l=E + V(.02, -.02, -.05), form_l="faust", richt_l=(-.3, .5, .8)); W.d["tuch"].location = E + V(-.015, -.035, -.02); weint(W, f, t, 3, 5); B.kamera(mixv((.02, -.92, 1.40), (-.02, -.70, 1.36), u), (-.06, .72, 1.17), 36, -2)


def m02(W, t, u, T):
    """sie hat es im Radio gehört"""
    W.da("mutter", "traene", "tuch"); L = laut(T); R = W.R["radio"]; R.location = (.42, .02, .80 + .010 * L); R.rotation_euler = (0, math.radians(2.5 * S(t * 31) * L), math.radians(-10)); R.scale = (1 + .03 * L, 1, 1 + .07 * L); p = S(t * 12); K = V(.42, .1, .95); f = W.f["mutter"]; f.pose(ort=(-.18, .86, .10), dreh=18, lehn=6, schau=K, kopf_zu=(*K, .6), kopf=(0, 0, -6 + 2 * p), lid=.20, braue=.8, wut=-1.2, mund=WEIN, hand_l=V(.06, .52, .98), hand_r=V(-.16, .50, .98), form_l="faust", form_r="faust", stauch=1 + .02 * p); W.d["tuch"].location = (-.05, .46, 1.02); weint(W, f, t, 4); B.kamera(mixv((.04, -1.10, 1.27), (.10, -.94, 1.20), aus(u)), (.11, .30, 1.06), 36, 2)


# ================================================================== Dein Wohnzimmer
CP = V(0, 1.36, .06)                                                                                   # dein Platz auf der Couch


def dimm(W, a, spot=0.):
    R = W.R
    for k, e in (("lampe", 44), ("haupt", 62)): R[k].data.energy = e * a
    for n, e in (("e_L3", 20), ("e_L5", 4)): bpy.data.objects[n].data.energy = e * a
    R["stehl"].data.energy = 16 * a; W.spot.data.energy = spot


def glitzer(W, t, mitte, r=(.75, .30, .45)):
    for i, g in enumerate(W.d["glitz"][:9]): p = (t * 1.1 + i * .37) % 1.; q = S(p * PI); g.location = V(*mitte) + V(r[0] * math.cos(i * 2.4), -r[1] - .10 * (i % 3), r[2] * S(i * 1.7) + .10 * p); g.scale = (max(.01, q),) * 3; g.rotation_euler = (0, t * .9 + i, 0)


def raketen(W, t, an=True):
    for i, (a, d) in enumerate(((0., .95), (.22, .9), (.45, 1.), (.62, .85), (.12, .9))): p = (t * 1.05 + a) % 1.25; Q.funkt(W.R["feuer"], i, p / d if an and p < d else None)


def couch(W, t, ort=CP, decke=None, **w):
    """du sitzt auf der Couch; decke = 0…1 (hochgezogen)"""
    o = V(*ort); d = W.f["du"]; w.setdefault("hut", None); w.setdefault("stauch", atem(t)); w.setdefault("fuesse", [o + V(x, -.52, .02 - o.z) for x in (-.10, .10)]); d.pose(ort=o, **w)
    if decke is not None: k = max(.05, decke); W.d["decke"].location = V(o.x, o.y, .02 + (o.z - .06)); W.d["decke"].scale = (1, 1, k)
    return d


def c01(W, t, u, T):
    """Traum: die Couch im goldenen Licht"""
    W.da("sofa", "kissen", "glitz"); dimm(W, .22, 420); glitzer(W, t, (0, 1.30, .85)); B.kamera(mixv((-.55, -.95, 1.12), (.25, -.75, 1.05), weich(u)), (0, 1.40, .66), 34)


def c02(W, t, u, T):
    """Decke drüber"""
    W.da("sofa", "kissen", "du", "decke", "glitz"); dimm(W, .30, 380); glitzer(W, t + .7, (0, 1.15, 1.15), (.80, .30, .40)); a = ein(von(t, .0, .30), 2); f = feder(max(0, t - .30), 2.4, 8) if t > .30 else 0; da = t > .30; sz = mix(.75, 1, a) * (1 - .10 * (1 - f) * da); H = lambda s: V(s * .20, 1.12, .02 + .91 * sz) if da else V(s * .20, 1.02, .68); fo = "faust" if da else "offen"; ri = lambda s: (-.5 * s, .2, .4) if da else None; couch(W, t, lid=mix(.25, .95, weich(von(t, .26, .5))), braue=.5, mund=LAECHELN, kopf=(-3, 0, 5 * S(t * 3)), hand_l=H(1), hand_r=H(-1), form_l=fo, form_r=fo, richt_l=ri(1), richt_r=ri(-1), knie=None if da else [CP + V(x, -.40, .49) for x in (-.11, .11)]); W.d["decke"].location = V(CP.x, CP.y, .02 + .95 * (1 - a)); W.d["decke"].scale = (mix(1.15, 1, a), 1, sz); B.kamera(mixv((.05, -.62, 1.22), (.0, -.48, 1.18), u), (0, 1.3, .95), 36)


def c03(W, t, u, T):
    """um zehn ins Bett"""
    W.da("wecker", "sofa"); dimm(W, .55, 120); w = W.d["wecker"]; w.location = (-.10 + .004 * S(t * 60), .34, .38 + .006 * abs(S(t * 45))); w.rotation_euler = (0, math.radians(3 * S(t * 55)), math.radians(4)); B.kamera(mixv((-.02, -.22, .56), (-.06, -.12, .53), aus(u)), (-.10, .34, .49), 44, -3)


def p05(W, t, u, T):
    """„Ich will doch nur schlafen!“"""
    W.da("sofa", "kissen", "du", "decke", "tel"); dimm(W, .34); W.tv.data.energy = 26 + 12 * S(t * 9) + 8 * S(t * 23); d = W.f["du"]; g = von(t, .55, .75); q = dict(decke=1., schau=(0, -1.2, 1.05), kopf=(-3 - 3 * g, 0, -8 + 3 * S(t * 9) * g), lid=mix(.30, .06, g), braue=.4 + .7 * g, wut=-.7, mund=red(T, .056, .062)); couch(W, t, **q); h, r = handy(W, d); couch(W, t, **q, hand_r=h, form_r="faust", richt_r=r, hand_l=V(.36, .96, mix(.80, 1.10, g) + .03 * S(t * 12)), richt_l=(.2, -.3, 1), flaeche_l=(0, -.6, .6)); B.kamera(mixv((.08, -.52, 1.22), (.04, -.34, 1.19), u), (0, 1.3, 1.06), 38, 2)


def h01(W, t, u, T):
    """Silvester: du vor deiner Couch, die Decke im Arm"""
    W.da("sofa", "kissen", "du", "decke_f"); dimm(W, .72, 0); W.R["warm"].data.energy = 22; raketen(W, t); d = W.f["du"]; y = .84; d.pose(ort=(0, y, .012 * abs(S(t * 5))), fuesse=[V(-.10, y, 0), V(.10, y, 0)], lid=.55, braue=.6, mund=LAECHELN, kopf=(-6, 0, 7 * S(t * 2.6)), hand_l=V(.12, y - .24, .80), hand_r=V(-.12, y - .24, .80), richt_l=(-1, -.3, .1), richt_r=(1, -.3, .1), flaeche_l=(0, 0, 1), flaeche_r=(0, 0, 1), hut=None, stauch=1 + .02 * S(t * 4)); W.d["decke_f"].matrix_world = Matrix.Translation((0, y - .22, .80)) @ Matrix.Rotation(math.radians(-14), 4, "X"); B.kamera(mixv((.0, -1.55, 1.36), (.0, -1.22, 1.28), u), (0, 1.0, .98), 32)


def h02(W, t, u, T):
    """Couch."""
    W.da("sofa", "kissen", "du"); dimm(W, .72); W.R["warm"].data.energy = 22; raketen(W, t + .9); a = ein(von(t, 0, .17), 2); f = feder(max(0, t - .17), 3., 7); y = mix(.95, 1.36, a); q = .06 * (1 - f) * (t > .17); W.R["sofa"].scale = (1 + .3 * q, 1, 1 - q); d = W.f["du"]; d.pose(ort=(0, y, .06 * a - q), lehn=mix(0, -13, a), fuesse=[V(-.13, mix(.74, .76, a), .10 + .26 * S(min(1, t / .34) * PI)), V(.13, mix(.76, .78, a), .10 + .30 * S(min(1, t / .34) * PI))], lid=.55, braue=.9, mund=LACH, hand_l=V(.52, y - .10, 1.18 - .30 * f), hand_r=V(-.52, y - .10, 1.18 - .30 * f), richt_l=(.8, 0, .5), richt_r=(-.8, 0, .5), kopf=(-6, 0, 0), hut=None, knie=[V(x, mix(.80, .98, a), mix(.42, .55, a) + .12 * S(min(1, t / .34) * PI)) for x in (-.12, .12)]); B.kamera(mixv((0, -.92, 1.16), (0, -.80, 1.13), u), (0, 1.2, .90), 33, 2 * S(t * 40) * math.exp(-9 * max(0, t - .17)) if t > .17 else 0)


def h03(W, t, u, T):
    """Decke."""
    W.R["sofa"].scale = (1, 1, 1); W.da("sofa", "kissen", "du", "decke"); dimm(W, .72); W.R["warm"].data.energy = 22; raketen(W, t + .4); a = aus(von(t, 0, .24), 2); H = lambda s: V(s * .20, 1.12, mix(.62, .93, a)); couch(W, t, decke=mix(.62, 1., a), lid=.35, braue=.6, mund=LAECHELN, hand_l=H(1), hand_r=H(-1), form_l="faust", form_r="faust", richt_l=(-.5, .2, .4), richt_r=(.5, .2, .4)); B.kamera(mixv((.02, -.58, 1.20), (.02, -.50, 1.18), u), (0, 1.3, .98), 36)


def h04(W, t, u, T):
    """endlich Ruhe"""
    W.da("sofa", "kissen", "du", "decke"); dimm(W, .55); W.R["warm"].data.energy = 26; raketen(W, t + 1.1); a = weich(von(t, .10, .60)); couch(W, t, decke=1.02 + .012 * S(t * 3), lid=mix(.45, 1., a), braue=.3 + .3 * a, mund=dict(b=.056, o=0, k=mix(.012, .026, a), z=-.114), kopf=(mix(-4, 6, a), 0, mix(0, 13, a)), hand_l=V(.17, 1.13, .90), hand_r=V(-.17, 1.13, .90), form_l="faust", form_r="faust", richt_l=(-.5, .2, .4), richt_r=(.5, .2, .4)); B.kamera(mixv((.04, -.10, 1.18), (.05, .12, 1.15), weich(u)), (.0, 1.3, 1.06), 41)


def sekflug(W, k, x, a, t):
    f = W.f[k]; y = mix(3.1, 1.92, a); z = mix(.95, .34, a) + .10 * S(a * PI); X = x * mix(.70, 1., a); f.pose(ort=(X, y, z), lehn=mix(-42, 6, a), schau=(0, .9, 1.0), braue=.5, lid=.05, mund=dict(b=.066, o=.055, k=.02, zahn=True, zunge=True), hand_l=V(X + .07, y - .16, z + 1.36) if a < .8 else V(X + .16, 1.60, 1.02), hand_r=V(X - .07, y - .16, z + 1.36) if a < .8 else V(X - .16, 1.60, 1.02), form_l="faust", form_r="faust", fuesse=[V(X + dx, y - mix(.60, .0, a), z + mix(.42, .0, a)) for dx in (-.11, .11)], hut="helm"); return f


def h05(W, t, u, T):
    """und durchs Fenster kommt das SEK"""
    W.da("sofa", "kissen", "du", "decke", "sek1", "sek2", "scherben", "ballon"); dimm(W, .72); W.R["warm"].data.energy = 20; k = .20; raketen(W, t + .5, t < k); a = aus(von(t, k, k + .62), 2); g = von(t, k, k + .10); hu = .05 * S(PI * von(t, k, k + .30)); couch(W, t, CP + V(0, -.03 * g, hu), decke=1., lid=mix(1., .0, g), braue=mix(.3, 1.2, g), pupille=mix(1, .62, g), mund=mix_mund(LAECHELN, OFFEN, g), blick=(.5 * S(t * 7) * g, .1), kopf=(mix(6, -4, g), 0, mix(13, 0, g)), hand_l=V(.17, 1.13, .90 + hu), hand_r=V(-.17, 1.13, .90 + hu), form_l="faust", form_r="faust", richt_l=(-.5, .2, .4), richt_r=(.5, .2, .4)); sekflug(W, "sek1", -.52, a, t); sekflug(W, "sek2", .52, a, t)
    for o in W.R["kreuz"]: o.hide_render = t > k
    for o, p, v, r in W.scherben: d = max(0, t - k); o.hide_render = d <= 0; o.location = p + v * d * 1.15 + V(0, 0, -2.6 * d * d); o.rotation_euler = tuple(r * d) if d else (0, 0, 0); o.location.z = max(o.location.z, .50 if o.location.y > .9 else .06)
    for i, o in enumerate(W.ballons): b = aus(von(t, k + .05, k + .95), 2); o.location = (mix((-.2, .05, .25)[i], (-.98, .10, .96)[i], b), mix(2.4, 1.70, b), mix(1.7, (1.92, 2.10, 1.86)[i], b) + .03 * S(t * 4 + i))
    B.kamera(mixv((0, -.98, 1.30), (0, -1.22, 1.36), a), (0, 1.35, 1.22), 30, 1.6 * S(t * 31) * math.exp(-5 * max(0, t - k)) if t > k else 0)


def schweben(W, t):
    """die drei Ballons vom SEK hängen unter der Decke"""
    for i, o in enumerate(W.ballons): o.location = ((-.98, .10, .96)[i] + .02 * S(t * 1.7 + i * 2), 1.70, (1.92, 2.10, 1.86)[i] + .03 * S(t * 2.6 + i))


def h06(W, t, u, T):
    """„Sie haben jetzt was vor!“ – und zack, Hütchen auf"""
    W.da("sofa", "kissen", "du", "decke", "sek1", "sek2", "ballon"); schweben(W, t); dimm(W, .85); W.R["warm"].data.energy = 14; L = laut(T); h = t > .42; hw = .09 * math.exp(-9 * max(0, t - .42)) * h
    for o in W.R["kreuz"]: o.hide_render = True
    du = couch(W, t, CP + V(0, 0, -.02 * L - hw * .4), decke=1., hut="party" if h else None, lid=.0, braue=1.15, pupille=.62, blick=(.8 * S(t * 8), .2), mund=dict(b=.034, o=.010, k=-.010), kopf=(0, 0, 4 * S(t * 19) * L), stauch=1 - hw, hand_l=V(.17, 1.13, .90), hand_r=V(-.17, 1.13, .90), form_l="faust", form_r="faust", richt_l=(-.5, .2, .4), richt_r=(.5, .2, .4)); K = du.kopfpunkt(0, 0, 0); s1, s2 = W.f["sek1"], W.f["sek2"]; q = dict(lid=.05, braue=.6, mund=dict(b=.072, o=.026 + .060 * L, k=.010, zahn=True, zunge=True), hut="helm"); s1.pose(ort=(-.49, 1.95, .24), dreh=12, lehn=10 + 5 * L, schau=K, kopf_zu=(.0, .7, 1.2, .75), hand_l=V(-.08, 1.36, 1.44) if .16 < t < .60 else V(-.26, 1.56, 1.00), form_l="faust", hand_r=V(-.66, 1.56, 1.00), **q); s2.pose(ort=(.49, 1.95, .24), dreh=-12, lehn=10 + 5 * L, schau=K, kopf_zu=(.0, .7, 1.2, .75), hand_r=V(.30, 1.34, 1.13), form_r="zeigen", richt_r=(-1, -.25, -.1), hand_l=V(.66, 1.56, 1.00), **q); B.kamera(mixv((0, -.80, 1.32), (0, -.60, 1.30), aus(u)), (0, 1.3, 1.16), 33, 1.3 * S(t * 23) * math.exp(-4 * t))


def h07(W, t, u, T):
    """sie tragen dich raus: die Couch hebt ab"""
    W.da("sofa", "kissen", "du", "decke", "sek1", "sek2", "ballon"); schweben(W, t + 2); dimm(W, .85); W.R["warm"].data.energy = 14; a = weich(von(t, .10, .55)); z = .40 * a + .012 * S(t * 16) * a; ro = 3.5 * S(t * 6) * a; so = W.R["sofa"]
    for o in W.R["kreuz"]: o.hide_render = True
    so.location = (0, 1.42 - .30 * u, z); so.rotation_euler = (0, math.radians(ro), 0); W.R["kissen"].location = V(.56, 1.52 - .30 * u, .66 + z - .56 * S(math.radians(ro))); couch(W, t, CP + V(0, -.30 * u, z), decke=1., hut="party", seit=ro, lid=.0, braue=1.1, pupille=.7, blick=(.9 * S(t * 7), -.2), mund=OFFEN, hand_l=V(.17, 1.13 - .30 * u, .90 + z), hand_r=V(-.17, 1.13 - .30 * u, .90 + z), form_l="faust", form_r="faust", richt_l=(-.5, .2, .4), richt_r=(.5, .2, .4)); W.d["decke"].location.z = .02 + z
    for k, s in (("sek1", -1), ("sek2", 1)): x = s * 1.16; gehen(W.f[k], x, 1.34 - .30 * u, t, -s * 64, lehn=mix(26, 5, a), schau=(0, -1, 1.1), lid=.10, wut=.6 * (1 - a), braue=.4, mund=dict(b=.06, o=.02, k=.014, zahn=True), hand_l=V(s * .90, 1.34 - .30 * u + s * .16, .26 + z), hand_r=V(s * .90, 1.34 - .30 * u - s * .16, .26 + z), form_l="faust", form_r="faust", richt_l=(-s, 0, 0), richt_r=(-s, 0, 0), hut="helm")
    B.kamera(mixv((0, -1.75, 1.20), (0, -1.90, 1.26), u), (0, 1.3, 1.06), 25.5)


# ================================================================== Nachrichten
def w01(W, t, u, T):
    """abends in den Nachrichten"""
    W.da("anker"); steht(W, "anker", t, ort=(-.32, 1.16, .14), schau=(0, -3, 1.4), kopf=(0, 0, 2 * S(t * 2.4)), lid=.24, wut=-.6, braue=.2, mund=red(T, .046, .032, -.004), hand_l=V(-.14, .62, .875), hand_r=V(-.46, .62, .875), richt_l=(-.9, -.4, 0), richt_r=(.9, -.4, 0), flaeche_l=(0, 0, -1), flaeche_r=(0, 0, -1)); B.kamera(mixv((-.34, -1.85, 1.75), (-.06, -1.42, 1.52), weich(u)), mixv((.02, 1.2, 1.20), (.02, 1.2, 1.24), u), 32)


def w02(W, t, u, T):
    """Mann hat an Silvester nichts vor: die Stimme bricht"""
    W.da("anker", "traene", "tuch"); br = von(t, .75, 1.35); p = S(t * 15) * br; a = W.f["anker"]; q = dict(ort=(-.32, 1.16, .14), lehn=5 * br + p, schau=(0, -3, 1.3) if br < .3 else (-.3, .6, .9), kopf=(9 * br, 0, 5 * br + p), lid=mix(.24, .62, br), wut=-1., braue=.2 + .7 * br, mund=mix_mund(red(T, .044, .030, -.006), dict(b=.050, o=.022, k=-.026), br), stauch=1 + .014 * p); a.pose(**q); E = a.kopfpunkt(-.112, -.225, .010); H = mixv((-.46, .62, .897), E + V(-.01, -.02, -.05), weich(von(t, .72, 1.05))); a.pose(**q, hand_l=V(-.14, .62, .875), hand_r=H, form_r="faust", richt_r=(.3, .5, .8) if br > .1 else (.9, -.4, 0)); W.d["tuch"].location = H + mixv((.060, -.040, .040), (.01, -.03, .035), weich(von(t, .72, .95))); weint(W, a, t, 2 if br > .2 else 0); B.kamera(mixv((-.10, -.52, 1.42), (-.16, -.30, 1.40), u), (-.24, 1.15, 1.22), 37, 1)


# ================================================================== Vor deiner Haustür
def flackern(W, t):
    for f, l, i in W.R["kerzen"]: g = 1 + .10 * S(t * 23 + i * 2) + .07 * S(t * 37 + i); f.scale = (.8 * g, .8 * g, 2. * (2 - g)); l.data.energy = 1.1 * g


def hauch(W, P, t):
    for i, o in enumerate(W.d["hauch"]): p = (t * 1.3 + i * .25) % 1.; o.location = P + V(-.05 * p + .02 * S(i * 2), -.05 - .16 * p, .02 + .12 * p); o.scale = (.3 + 1.3 * p,) * 3


def interview(W, t, T, K, H):
    r = W.f["rep"]; r.pose(ort=(.60, -.42, 0), dreh=140, schau=K, kopf_zu=(*K, .7), lid=.2, hand_r=H, form_r="faust", richt_r=(-.7, .5, .3), hand_l=V(.80, -.20, .72), hut="muetze"); M = Matrix.Translation(H + V(-.02, .03, .13)) @ Matrix.Rotation(math.radians(-26), 4, "X") @ Matrix.Rotation(math.radians(-16), 4, "Y"); W.d["mikro"].matrix_world = M


def x01(W, t, u, T):
    """dein Nachbar ist fassungslos"""
    W.da("nachbar", "rep", "mikro"); flackern(W, T); f = W.f["nachbar"]; f.pose(ort=(-.20, .22, 0), dreh=10, lehn=2, schau=(.6, -.6, 1.2), kopf_zu=(.6, -.6, 1.2, .5), kopf=(0, 14 * S(t * 6), 0), lid=.14, wut=-.8, braue=.7, mund=SCHMOLL, hand_l=V(.10, -.08, .86), hand_r=V(-.36, -.04, .92), richt_r=(.5, -.3, .8), stauch=atem(t)); K = f.kopfpunkt(0, 0, 0); interview(W, t, T, K, V(.24, -.10, .93)); B.kamera(mixv((.14, -1.95, 1.32), (.08, -1.62, 1.28), u), (-.04, .4, 1.03), 33)


def x02(W, t, u, T):
    """„Er hat doch immer so nett gegrüßt!“"""
    W.da("nachbar", "mikro", "rep", "traene"); flackern(W, T); p = S(t * 13); f = W.f["nachbar"]; f.pose(ort=(-.14, .22, 0), dreh=8, lehn=4 + p, schau=(.3, -1.2, 1.2), kopf=(-3 + 2 * p, 0, -6 + 2 * p), lid=.30, wut=-1.2, braue=.9, mund=red(T, .056, .052, -.022), hand_r=V(-.10, -.02, .84), richt_r=(.9, .1, .2), flaeche_r=(0, 1, 0), hand_l=V(.13, .0, .72), stauch=1 + .016 * p); weint(W, f, t, 4, 4); interview(W, t, T, f.kopfpunkt(0, 0, 0), V(.20, -.13, .92)); B.kamera(mixv((.02, -.98, 1.24), (.0, -.80, 1.23), u), (-.08, .2, 1.10), 39, -2)


# ================================================================== Bundestag
def y01(W, t, u, T):
    """Schweigeminute im Bundestag"""
    W.da("leute", "baenke"); B.kamera(mixv((0, -1.75, 2.35), (0, -1.25, 2.05), weich(u)), mixv((0, 3.6, 1.95), (0, 3.4, 1.80), u), 29)


def y02(W, t, u, T):
    """auf der Regierungsbank: gesenkte Köpfe, einer schielt aufs Hütchen in seiner Hand"""
    W.da("abg1", "abg2", "abg3", "hut"); w = weich(von(t, .30, .55))
    for k, x, y in (("abg1", -.52, .52), ("abg3", .52, .50)): W.f[k].pose(ort=(x, y, 0), dreh=-8 * (1 if x > 0 else -1), kopf=(24, 0, 3 * (1 if x < 0 else -1)), lid=1., wut=-.7, braue=.2, mund=SCHMOLL, hand_l=V(x + .06, y - .24, .62), hand_r=V(x - .06, y - .24, .62), richt_l=(-.6, -.2, -.6), richt_r=(.6, -.2, -.6), stauch=atem(t, x))
    f = W.f["abg2"]; f.pose(ort=(0, .60, 0), kopf=(20, 0, 0), lid=1 - .75 * w, lid_r=1 - .75 * w, wut=-.7, braue=.2 + .4 * w, schau=(.0, .0, .7), mund=mix_mund(SCHMOLL, dict(b=.050, o=0, k=.016), w), hand_l=V(.09, .30, .74), hand_r=V(-.09, .30, .74), form_l="faust", form_r="faust", richt_l=(-.5, -.4, .6), richt_r=(.5, -.4, .6), stauch=atem(t)); setz(W.d["hut"], (0, .27, .73), 0, 4 * S(t * 3), 0); B.kamera(mixv((0, -1.32, 1.16), (0, -1.08, 1.13), u), (0, .55, 1.00), 36)


# ================================================================== Spendengala
def g_grund(W, t, blink=True):
    for i, o in enumerate(W.R["birnen"]): o.data.materials[0] = licht_mat("#ffd98a", 14. if (i + int(t * 7)) % 3 == 0 or not blink else 2.5)
    W.R["spot"].data.energy = 0; W.R["l1"].data.energy = 105


def mod_mikro(W, H): W.d["mikro"].matrix_world = Matrix.Translation(H + V(.012, -.02, .125)) @ Matrix.Rotation(math.radians(-24), 4, "X")


def p01(W, t, u, T):
    """es gibt eine Spendengala"""
    W.da("moderator", "konf", "mikro"); g_grund(W, t); konfetti(W, W.R["konf"], t); a = feder(von(t, .0, 1.2), 1.4, 6); f = W.f["moderator"]; H = V(-.16, .22, 1.00); f.pose(ort=(0, .55, 0), lehn=-4, schau=(0, -2, 1.4), kopf=(-4, 0, 5 * S(t * 5)), lid=.08, braue=.8, mund=dict(b=.072, o=.050, k=.020, zahn=True, zunge=True), hand_r=H, form_r="faust", richt_r=(.3, -.2, 1), hand_l=mixv((.24, .40, .70), (.62, .40, 1.24), a), richt_l=(.7, -.2, .7), flaeche_l=(0, -1, 0), stauch=atem(t)); mod_mikro(W, H); B.kamera(mixv((.0, -1.95, 1.05), (0, -1.62, 1.18), aus(u)), mixv((0, 1.0, 1.55), (0, 1.0, 1.50), u), 28, -3 + 3 * u)


def p02(W, t, u, T):
    """Kinder schlachten ihr Sparschwein: beide hinter dem Tisch, der Hammer kommt von oben"""
    k = max(.45, min(TW("l14", 7) - TA("p02") + .16, 1.1)); d = max(0., t - k); d_ = d + .055 * (d > 0); W.da("kind1", "kind2", "tisch", "hammer", "schwein" if d <= 0 else "scherben", *(("muenzen",) if d > 0 else ())); g_grund(W, t); W.d["tisch"].location = (0, .10, -.10); W.d["schwein"].location = (.03, .06, .441); W.d["schwein"].scale = (1.20,) * 3; hoch = weich(von(t, 0, k * .62)); hau = ein(von(t, k * .72, k), 2); w = mix(10, -34, hoch) + 112 * hau; H = mixv((-.34, .28, .98), (-.30, .34, 1.22), hoch); H = mixv(H, (-.25, .12, .74), hau)
    f = W.f["kind1"]; f.pose(ort=(-.36, .62, .06), dreh=22, lehn=2 + 16 * hau, schau=(0, .0, .70), lid=.05, wut=.7, braue=.2, mund=dict(b=.060, o=.034, k=.014, zahn=True, zunge=True), hand_r=H + V(-.03, .0, 0), hand_l=H + V(.02, .03, .05), form_l="faust", form_r="faust", hut=None); W.d["hammer"].matrix_world = Matrix.Translation(H) @ Matrix.Rotation(math.radians(w), 4, "Y") @ Matrix.Rotation(math.radians(20), 4, "Z"); g = W.f["kind2"]; j = .10 * abs(S(d * 9)) if d > 0 else 0; g.pose(ort=(.36, .64, .02 + j), dreh=-16, schau=(0, .0, .7) if d <= 0 else (0, -1., 1.3), lid=.02 if d > 0 else .10, braue=1., mund=OFFEN if d <= 0 else LACH, hand_l=V(.56, .46, 1.12 + j) if d > 0 else V(.47, .36, .92), hand_r=V(.20, .44, 1.12 + j) if d > 0 else V(.27, .36, .92), richt_l=(0, -.2, 1), richt_r=(0, -.2, 1), hut=None)
    for o, v, r in W.R["muenzen"]: o.location = V(0, .06, .56) + v * d_ + V(0, 0, -4.4 * d_ * d_); o.rotation_euler = tuple(r * d_); o.hide_render = d <= 0 or o.location.z < .02
    for o, v, r in W.R["scherben"]: o.location = V(0, .06, .54) + v * d_ * .8 + V(0, 0, -4.4 * d_ * d_); o.rotation_euler = tuple(r * d_); o.hide_render = d <= 0 or o.location.z < .02
    B.kamera(mixv((.04, -1.62, 1.12), (.02, -1.40, 1.08), u), (0, .3, .84), 32, 1.8 * S(d * 40) * math.exp(-7 * d) if d > 0 else 0)


def p03(W, t, u, T):
    """am Ende sind es vier Millionen Euro"""
    W.da("stand", "moderator", "kind1", "kind2", "konf", "mikro"); g_grund(W, t); q = aus(von(t, .0, max(.5, TW("l14", 14) - TA("p03") + .1)), 3); n = int(4e6 * q) if q < 1 else 4000000; W.R["zahl"].data.body = f"{n:,} €".replace(",", "."); konfetti(W, W.R["konf"], t); W.d["stand"].location = (0, 1.30, .84 + .02 * S(t * 30) * (q < 1)); h = abs(S(t * 8)); f = W.f["moderator"]; f.pose(ort=(0, .62, .05 * h), schau=(0, 1.0, 2.0) if q < 1 else (0, -2, 1.3), kopf=(-12, 0, 5 * S(t * 6)), lid=.0, braue=1., mund=dict(b=.066, o=.056, k=.012, zahn=True, zunge=True), hand_l=V(.36, .50, 1.20 + .05 * h), hand_r=V(-.36, .50, 1.20 + .05 * h), richt_l=(.3, -.1, 1), richt_r=(-.3, -.1, 1), form_r="faust"); W.d["mikro"].matrix_world = Matrix.Translation((-.36, .47, 1.33 + .05 * h)) @ Matrix.Rotation(math.radians(24), 4, "Y")
    for k, s in (("kind1", -1), ("kind2", 1)): j = abs(S(t * 8 + s)); W.f[k].pose(ort=(s * .53, .40, .09 * j), dreh=-s * 10, schau=(0, 1.0, 1.7), kopf=(-10, 0, 0), lid=.0, braue=1., mund=LACH, hand_l=V(s * .53 + .19, .30, 1.04 + .09 * j), hand_r=V(s * .53 - .19, .30, 1.04 + .09 * j), richt_l=(.2, -.1, 1), richt_r=(-.2, -.1, 1))
    B.kamera(mixv((0, -1.90, 1.22), (0, -1.62, 1.28), aus(u)), (0, 1.0, 1.42), 29, 1.2 * S(t * 3))


def p04(W, t, u, T):
    """und ein Raclettegrill"""
    W.da("sockel", "kind1", "kind2"); g_grund(W, t); W.R["l1"].data.energy = 45; W.R["spot"].data.energy = 520; W.R["spot"].location = (0, -.7, 3.3); W.R["spot"].rotation_euler = (V(0, .25, .9) - V(0, -.7, 3.3)).to_track_quat("-Z", "Y").to_euler(); W.d["sockel"].location = (0, .30, -.22); W.d["sockel"].rotation_euler = (0, 0, math.radians(-16 + 32 * u))
    for k, s in (("kind1", -1), ("kind2", 1)): K = V(0, .3, .85); W.f[k].pose(ort=(s * .36, .86, .16 + .05 * abs(S(t * 7 + s))), dreh=-s * 14, schau=K, kopf_zu=(*K, .45), lid=.0, braue=1., mund=OFFEN, hand_l=V(s * .36 + .20, .62, 1.10), hand_r=V(s * .36 - .20, .62, 1.10), richt_l=(0, -.3, 1), richt_r=(0, -.3, 1))
    B.kamera(mixv((0, -1.75, 1.36), (0, -1.42, 1.26), aus(u)), (0, .3, .90), 32)


def p06(W, t, u, T):
    """der Moderator kann nicht mehr"""
    W.da("moderator", "kind2", "mikro", "traene"); g_grund(W, t); a = ein(von(t, .05, .42), 2); p = S(t * 14); f = W.f["moderator"]; z = -.40 * a + .03 * S(max(0, t - .42) * 16) * math.exp(-6 * max(0, t - .42)); f.pose(ort=(-.10, .42, z), lehn=mix(0, 9, a) + p, schau=(0, -1.4, .9), kopf=(mix(0, -8, a) + 2 * p, 0, 7 * a), lid=mix(.1, .55, a), wut=-1.3, braue=1., mund=mix_mund(dict(b=.05, o=.03, k=-.01), dict(b=.062, o=.050 + .010 * p, k=-.032, zahn=True, zunge=True), a), hand_l=V(.10, .14, .84 + z * .8), hand_r=V(-.32, .14, .84 + z * .8), richt_l=(-.4, -.6, .6), richt_r=(.4, -.6, .6), flaeche_l=(0, 0, 1), flaeche_r=(0, 0, 1), fuesse=[V(-.10 + x, .42 - .40 * a, .0) for x in (-.13, .13)], knie=[V(-.10 + x * (1 + .3 * a), .42 - .25 * a, mix(.24, .27, a)) for x in (-.13, .13)], stauch=1 + .02 * p); weint(W, f, t, 3, 5); W.d["mikro"].matrix_world = Matrix.Translation(mixv((-.32, .10, .95), (-.42, -.14, .05), a)) @ Matrix.Rotation(1.5 * a, 4, "Y"); K = f.kopfpunkt(0, 0, .1); g = W.f["kind2"]; g.pose(ort=(.44, .46, 0), dreh=-52, schau=K, kopf_zu=(*K, .7), lid=.22, wut=-.8, braue=.5, mund=SCHMOLL, hand_r=f.kopfpunkt(.10, .02, .245 + .02 * abs(S(t * 7))) if a > .9 else V(.2, .3, .7), richt_r=(-1, .1, -.2), flaeche_r=(0, 0, -1), hand_l=V(.58, .26, .62)); B.kamera(mixv((.10, -1.30, 1.12), (.08, -1.02, .98), u), mixv((-.02, .4, .98), (.0, .4, .72), a), 34, -2)


# ================================================================== Der Platz
def platz_grund(W, T):
    R = W.R
    for k, e in (("l1", 88), ("l2", 44), ("l3", 60), ("sonne", 1.25), ("nacht", 0)): R[k].data.energy = e
    R["himmel"].inputs[1].default_value = .75; W.mondl.data.energy = 0; R["mondk"].data.materials[0] = mat("#ffe39a", .85, .30, 12, leucht=.62); R["sterne2"].hide_render = True; R["spuren"].hide_render = False
    for i in range(len(R["feuer"])): O.funkeln(R["feuer"], i, None)
    for k, M in W.schuhm.items():
        for (_, _, u), m in zip(W.f[k].beine, M): u.children[0].data.materials[0] = m


def jubel(W, t, k="volk", hoch=.10, tempo=1.35):
    for o, x, y, p in W.R[k]: o.location = (x, y, hoch * abs(S(t * tempo * PI + p)))


def salut(W, t, an=True):
    for i, (a, d) in enumerate(((.0, 1.), (.07, 1.05), (.16, .9), (.22, .9), (.30, 1.), (.36, 1.1), (.12, .9), (.44, 1.), (.40, .8), (.05, .8))): p = (t - a) % 1.5 if t >= a else 9; O.funkeln(W.R["feuer"], i, p / d if an and p < d else None)
    if an: W.R["l3"].data.energy = 60 + 60 * max(0, S(t * 13)); W.R["l1"].data.energy = 88 + 22 * S(t * 17)


def o_couch(W, t, ort=(0, 0, 0), dreh=0., decke=1., **w):
    """Couch samt dir und Decke auf dem Platz"""
    M = Matrix.Translation(ort) @ Matrix.Rotation(math.radians(dreh), 4, "Z"); W.R["sofa"].matrix_world = M; p = M @ V(0, -.06, .06 + w.pop("huepf", 0.)); w.setdefault("hut", "party"); w.setdefault("stauch", atem(t)); d = W.f["du"]
    for k, s in (("hand_l", 1), ("hand_r", -1)): w.setdefault(k, M @ V(s * .17, -.29, .90)); w.setdefault("form" + k[-2:], "faust"); w.setdefault("richt" + k[-2:], M.to_3x3() @ V(-s * .5, .2, .4))
    d.pose(ort=p, dreh=dreh, **w); W.d["decke"].matrix_world = M @ Matrix.Translation((0, -.06, .02)) @ Matrix.Diagonal((1, 1, max(.05, decke), 1)); return d


def held(W, k, t, x, y, h=0., **w):
    """Freunde in der ersten Reihe: Arme hoch, hüpfen"""
    q = abs(S(t * 4.3 + ord(k[0]))) if h else 0; o = V(x, y, .09 * q * h); r = W.f[k].sp["hoch"]; w.setdefault("hut", "helm" if k.startswith("sek") else "party"); w.setdefault("mund", LACH); w.setdefault("lid", .08); w.setdefault("braue", .8); w.setdefault("schau", (0, -3, 1.3))
    if h: w.setdefault("hand_l", o + V(.27, -.12, (1.24 + .10 * q) * r)); w.setdefault("hand_r", o + V(-.27, -.12, (1.24 + .10 * q) * r)); w.setdefault("richt_l", (.1, -.1, 1)); w.setdefault("richt_r", (-.1, -.1, 1)); w.setdefault("fuesse", [o + V(-.10, 0, 0), o + V(.10, 0, 0)])
    return steht(W, k, t, ort=o, **w)


def o01(W, t, u, T):
    """mitsamt der Couch: vier Mann tragen sie schräg auf die Kamera zu"""
    W.da("sofa", "du", "decke", "sek1", "sek2", "sek3", "sek4"); g = 27.; z = .50 + .030 * abs(S(t * 10.7)); M = Matrix.Translation((mix(.22, .0, u), mix(1.05, .25, u), 0)) @ Matrix.Rotation(math.radians(g), 4, "Z"); o_couch(W, t, M @ V(0, 0, z), g, lid=.0, braue=1.1, pupille=.72, blick=(.8 * S(t * 6), -.1), mund=OFFEN, seit=3 * S(t * 5.3), kopf=(0, -12, -4 * S(t * 5.3)))
    for k, sx, dy in (("sek1", -1, -.30), ("sek2", 1, -.30), ("sek3", -1, .46), ("sek4", 1, .46)): P = M @ V(sx * 1.06, dy, 0); H = M @ V(sx * .84, dy, z + .13); a = {"hand_l" if sx < 0 else "hand_r": H, "form_l" if sx < 0 else "form_r": "faust", "richt_l" if sx < 0 else "richt_r": M.to_3x3() @ V(-sx, 0, .1)}; gehen(W.f[k], P.x, P.y, t + (.15 if dy > 0 else 0), g - sx * 4, lid=.10, braue=.5, schau=(0, -3, 1.4), mund=LACH if dy < 0 else dict(b=.05, o=0, k=.016), hut="helm", **a)
    B.kamera(mixv((-.10, -2.75, .60), (.04, -2.95, .70), u), (.02, .5, 1.02), 27, 1.2 * S(t * 5.3))


def o02(W, t, u, T):
    """achtzig Millionen Menschen"""
    W.da("sofa", "du", "volk", "konf", "teppich", "sek1", "sek2"); jubel(W, t); konfetti(W, W.konf, t); a = weich(von(u, .0, .85)); o_couch(W, t, (0, -.70, 0), 180, lid=.0, mund=OFFEN, kopf=(0, 26 * S(t * 2.6), 0))
    for k, s in (("sek1", -1), ("sek2", 1)): W.f[k].pose(ort=(s * 1.12, -.62, 0), dreh=180 + s * 18, hand_l=V(s * 1.12 - .30, -.40, 1.0), hand_r=V(s * 1.12 + .30, -.40, 1.0), richt_l=(-.6, .7, .2), richt_r=(.6, .7, .2), hut="helm")
    B.kamera(mixv((0, -2.15, 1.22), (0, -3.35, 2.75), a), mixv((0, 3., 1.24), (0, 6., 1.05), a), mix(34, 28, a))


def o03(W, t, u, T):
    """alle mit Hütchen"""
    W.da("jens", "chefin", "mutter", "nachbar", "volk", "konf"); jubel(W, t); konfetti(W, W.konf, t + 1)
    for k, x, y in (("jens", -.40, .52), ("mutter", .40, .42), ("chefin", -.02, 1.22), ("nachbar", .80, 1.18)): held(W, k, t, x, y, 1., kopf=(-3, 0, 6 * S(t * 5 + x * 7)))
    B.kamera(mixv((0, -1.95, 1.30), (0, -1.62, 1.28), u), (0, .8, 1.15), 29.5, 2 * S(t * 2.6))


def o04(W, t, u, T):
    """alle nur wegen dir"""
    W.da("sofa", "du", "decke", "volk", "konf", "teppich", "jens", "mutter"); jubel(W, t); konfetti(W, W.konf, t + 2); d = o_couch(W, t, lid=.0, braue=1.2, pupille=.60, blick=(.9 * S(t * 7), .05), kopf=(0, 22 * S(t * 7), 0), mund=dict(b=.034, o=.0, k=-.014)); K = d.kopfpunkt(0, 0, .02)
    for k, s in (("jens", -1), ("mutter", 1)): held(W, k, t, s * .62, .72, 0, schau=K, kopf_zu=(*K, .55), **{"hand_l" if s < 0 else "hand_r": V(s * .27, .34, 1.30), "form_l" if s < 0 else "form_r": "zeigen", "richt_l" if s < 0 else "richt_r": (-s * .9, -.5, -.35)})
    B.kamera(mixv((0, -1.62, 1.32), (0, -1.16, 1.24), aus(u)), (0, .1, 1.09), 34)


def o05(W, t, u, T):
    """sogar die Züge waren pünktlich"""
    W.da("schaffner", "tafel", "traene", "volk", "konf"); jubel(W, t); konfetti(W, W.konf, t + 3); W.d["tafel"].location = (.40, .80, .32); W.d["tafel"].scale = (.70,) * 3; W.d["tafel"].rotation_euler = (0, 0, math.radians(-6)); p = S(t * 12); f = W.f["schaffner"]; f.pose(ort=(-.40, .16, 0), dreh=8, lehn=-3, schau=(0, -2, 1.4), kopf=(-7 + p, 0, 5), lid=.22, wut=-1.1, braue=.9, mund=dict(b=.056, o=.014, k=.010 + .004 * p, zahn=True), hand_l=V(-.03, .10, 1.24), form_l="zeigen", richt_l=(.8, .3, .25), flaeche_l=(0, -.4, 1), hand_r=V(-.46, -.08, .84), richt_r=(.8, 0, .3), flaeche_r=(0, 1, 0), hut="kappe", stauch=1 + .015 * p); weint(W, f, t, 4, 2); B.kamera(mixv((.06, -1.95, 1.42), (.06, -1.72, 1.40), u), (.06, .5, 1.27), 29)


def uhr(W, s): W.R["zeit"].data.body = s


def o06(W, t, u, T):
    """um Mitternacht zählt das ganze Land runter"""
    W.da("uhr", "volk", "konf"); jubel(W, t, hoch=.13, tempo=1.6); konfetti(W, W.konf, t + 1.5); d = max(.6, TD("o06")); uhr(W, f"23:59:{54 + min(2, int(3 * t / d)):02d}"); B.kamera(mixv((0, -.95, 1.45), (0, -.35, 1.62), u), mixv((0, 6.4, 2.45), (0, 6.4, 2.85), u), 33, 1.5 * S(t * 2))


def zaehl(W, t, T, wer, cam, ziel, mm, roll=0., froh=9.):
    """froh: ab dieser Sekunde jubeln alle mit offenem Mund weiter, auch wenn der Erzähler schweigt"""
    jubel(W, t, hoch=.14, tempo=1.7); konfetti(W, W.konf, t + 2); f = weich(von(t, froh, froh + .16))
    for k, x, y in wer: m = red(T, .066, .070, .006); m["o"] = max(m.get("o", 0), f * (.040 + .010 * S(t * 9 + x * 4))); m["k"] = mix(m.get("k", 0), .020, f); held(W, k, t, x, y, 1., schau=(0, -2, 1.7), kopf=(-5, 0, 5 * S(t * 7 + x * 5)), lid=.02, braue=1., mund=m)
    B.kamera(cam, ziel, mm, roll)


def o07(W, t, u, T): W.da("jens", "chefin", "nachbar", "volk", "konf"); zaehl(W, t, T, (("jens", .0, .32), ("chefin", .50, 1.10), ("nachbar", -.54, 1.16)), mixv((-.02, -1.16, 1.16), (-.03, -.96, 1.17), aus(u)), (.0, .4, 1.17), 33, 4)
def o08(W, t, u, T): W.da("sek1", "sek2", "sek3", "volk", "konf"); zaehl(W, t, T, (("sek1", .0, .32), ("sek2", .56, 1.12), ("sek3", -.56, 1.18)), mixv((.02, -1.22, 1.24), (.03, -1.02, 1.25), aus(u)), (0, .4, 1.25), 32, -4)


def o09(W, t, u, T):
    """eins! – Feuerwerk"""
    W.da("volk", "konf", "feuer", "jens", "mutter", "nachbar"); salut(W, t + .12); zaehl(W, t, T, (("jens", -.62, 1.25), ("mutter", .02, 1.05), ("nachbar", .70, 1.30)), mixv((0, -1.5, 1.05), (0, -1.75, 1.15), aus(u)), (0, 4.0, 2.35), 27, 0, .24)


def o10(W, t, u, T):
    """und du? – alle erstarren und schauen zur Couch"""
    W.da("sofa", "du", "decke", "volk", "teppich", "jens", "mutter", "sek1", "sek2", "feuer"); jubel(W, .37); [O.funkeln(W.R["feuer"], i, p) for i, p in enumerate((.42, .34, .50, .30, .46, .38, .54, .28, .36, .48))]; d = o_couch(W, t, **schlaf(t)); K = d.kopfpunkt(0, 0, .05); n = aus(von(t, .10, .32))
    for k, x, y, z in (("jens", -.70, .80, .10), ("mutter", .66, .74, .06), ("sek1", -1.30, .62, .0), ("sek2", 1.32, .60, .08)): r = W.f[k].sp["hoch"]; held(W, k, 0, x, y, 0, schau=K, kopf_zu=(*K, .75 * n), lid=.0, braue=1., mund=OFFEN, hand_l=V(x + .27, y - .10, 1.28 * r), hand_r=V(x - .27, y - .10, 1.28 * r), richt_l=(.1, -.1, 1), richt_r=(-.1, -.1, 1))
    B.kamera(mixv((0, -2.60, 1.62), (0, -1.75, 1.36), weich(u)), mixv((0, .4, 1.20), (0, .1, 1.05), u), 31)


def schlaf(t, tief=0.):
    a = .5 + .5 * S(t * 2.3); return dict(lid=1., braue=.35 + .10 * a, mund=dict(b=.030, o=.020 + .014 * a, k=-.002, zahn=False, zunge=False, z=-.122), kopf=(7, 0, 17), kopf_ort=(0, 0, 0), stauch=1 + .012 * S(t * 2.3), seit=4)


def o11(W, t, u, T):
    """du schläfst"""
    W.da("sofa", "du", "decke", "volk", "blase"); W.R["sofa"].hide_render = False; d = o_couch(W, t, **schlaf(t)); a = .35 + .65 * (.5 - .5 * math.cos(t * 4.2)); P = d.kopfpunkt(.030, -.240, -.050); W.d["blase"].location = P + V(.055 * a, -.045 * a, -.012 * a); W.d["blase"].scale = (a,) * 3; W.R["l1"].data.energy = 60; B.kamera(mixv((.05, -.98, 1.20), (.05, -.80, 1.18), u), (.03, 0, 1.07), 43, 3)


def leise_da(W, an=True, vorn=2.6):
    for o, x, y, p in W.R["leise"]: o.hide_render = not an or y < vorn


def schuh_aus(W, k, i, x, y, t, dreh=0., z0=.0):
    """auf einem Bein: Schuh ausziehen, dann in der Hand halten und Psst machen"""
    f = W.f[k]; r = f.sp["hoch"]; a = aus(von(t, .02, .30)); b = von(t, .40, .56); c = weich(von(t, .56, .92)); R_ = Matrix.Rotation(math.radians(dreh), 4, "Z"); o = V(x, y, 0); fz = .34 * a * (1 - c); F = o + R_ @ V(-.13, -.20 * a * (1 - c), fz); G = o + R_ @ V(.10, 0, 0); H = F + R_ @ V(-.05, -.02, .10) if b < 1 else mixv(F + R_ @ V(-.05, -.02, .16), o + R_ @ V(-.22, -.26, .92 * r), c); H = H + V(0, 0, .06 * b * (1 - c)); K = f.kopfpunkt(0, 0, 0) if hasattr(f, "K") else o + V(0, 0, 1.2); q = dict(ort=o + V(0, 0, .010 * abs(S(t * 13)) * a * (1 - c)), dreh=dreh, lehn=mix(0, 16, a) * (1 - c), seit=-5 * a * (1 - c), schau=mixv(F, (0, -2, 1.2), c), lid=.20, braue=.5, mund=mix_mund(STRICH, dict(b=.020, o=.008, k=0, spitz=.8), c), fuesse=[F, G], hut="helm" if k.startswith("sek") else ("kappe" if k == "schaffner" else "party")); f.pose(**q); L = f.kopfpunkt(.010, -.235, -.125); f.pose(**q, hand_r=H, form_r="faust", richt_r=(0, -.4, -1) if c < .5 else (0, -1, .3), hand_l=mixv(o + R_ @ V(.40, -.10, .95 * r), L + V(.03, -.03, -.10), c), form_l="zeigen" if c > .4 else "offen", richt_l=(.8, -.2, .5) if c < .4 else (-.05, .0, 1), flaeche_l=None if c < .4 else (0, 1, 0)); s = W.d["schuhe"][i]; u = f.beine[0][2] if f.beine[0][0] < 0 else f.beine[1][2]
    if b >= .5: u.children[0].data.materials[0] = W.socke; s.hide_render = False; s.matrix_world = Matrix.Translation(H + V(0, -.05, -.03 - .05 * c)) @ R_ @ Matrix.Rotation(math.radians(mix(0, 62, c)), 4, "X") @ Matrix.Translation((0, 0, -.06))
    else: s.hide_render = True
    return f


def o12(W, t, u, T):
    """da ziehen achtzig Millionen Menschen ihre Schuhe aus"""
    W.da("jens", "chefin", "sek1", "schuhe", "volk"); W.sicht = None; jubel(W, t, hoch=.0); schuh_aus(W, "jens", 0, -.38, .38, t, 6); schuh_aus(W, "chefin", 2, .0, 1.00, t - .08, 0); schuh_aus(W, "sek1", 3, .42, .42, t - .16, -8); W.d["schuhe"][1].hide_render = True; B.kamera(mixv((0, -1.95, 1.10), (0, -1.70, 1.12), u), mixv((0, .5, .76), (0, .5, .90), u), 29)


def spitzen(W, k, x, y, t, dreh, tempo=1.25, ph=0., **w):
    """auf Zehenspitzen in Socken"""
    p = t * tempo * 2 * PI + ph; c, s = math.cos(math.radians(dreh)), S(math.radians(dreh)); fu = []
    for dx, q in ((-.085, 0), (.085, PI)): v = .16 * S(p + q); fu.append(V(x + dx * c + v * s, y + dx * s - v * c, .012 + .10 * max(0, math.cos(p + q))))
    f = W.f[k]; f.pose(ort=(x, y, .062 + .020 * abs(S(p))), dreh=dreh, fuesse=fu, stauch=1.03, **w); zehen(f)
    for _, _, u in f.beine: u.children[0].data.materials[0] = W.socke
    return f


def o13(W, t, u, T):
    """auf Zehenspitzen nach Hause: alle in Socken, Hände wie beim Anschleichen"""
    W.da("jens", "sek1", "schaffner", "chefin", "nachbar"); W.R["spuren"].hide_render = True
    for k, x, y, ph in (("jens", -.36, .10, 0.), ("sek1", .30, .62, 1.6), ("schaffner", .86, .10, 3.0), ("chefin", -.98, .66, .8), ("nachbar", 1.36, .74, 4.4)): X = x + .50 * (t - .5); q = .05 * S(t * 7.8 + ph); r = W.f[k].sp["hoch"]; spitzen(W, k, X, y, t, 74, ph=ph, lehn=9, lid=.10, braue=.8, schau=(X + 1.2, y - .7, 1.2 * r), mund=dict(b=.022, o=.010, k=0, spitz=.8), hand_l=V(X + .30, y + .12, (.92 + q) * r), hand_r=V(X + .26, y - .20, (.92 - q) * r), richt_l=(.5, 0, -1), richt_r=(.5, 0, -1), hut="helm" if k == "sek1" else "party" if k != "schaffner" else "kappe")
    B.kamera(mixv((.00, -2.30, .34), (.10, -2.10, .36), u), (.06, .4, .60), 30)


def o14(W, t, u, T):
    """alle schleichen nach Hause"""
    W.da("sofa", "du", "decke", "teppich", "leise", "sek1", "jens"); W.sicht = None; o_couch(W, t, **schlaf(t)); h = .055 * abs(S(t * 7.6))
    for o, x, y, p in W.R["leise"]: s = 1 if x > 0 else -1; o.location = (x + s * (.35 + .62 * t), y, h); o.rotation_euler = (0, 0, math.radians(90 * s)); o.hide_render = y > 24
    for k, i, x, y, d in (("sek1", 3, -.84 - .34 * t, .78, -72), ("jens", 0, .86 + .32 * t, .84, 70)):
        r = W.f[k].sp["hoch"]; q = dict(hut="helm" if k == "sek1" else "party", schau=(0, -2, 1.2), lid=.12, braue=.7, mund=dict(b=.020, o=.008, k=0)); f = spitzen(W, k, x, y, t, d * .55, **q); L = f.kopfpunkt(.010, -.235, -.125); spitzen(W, k, x, y, t, d * .55, hand_l=L + V(.03, -.03, -.10), form_l="zeigen", richt_l=(-.05, 0, 1), flaeche_l=(0, 1, 0), hand_r=f.bei(.24, .24, .86 * r), form_r="faust", **q)
    B.kamera(mixv((0, -2.35, 1.95), (0, -2.75, 2.20), u), (0, 1.2, 1.02), 30)


def nacht(W, a):
    """a = 1 Festlicht, 0 = Mond aus, nur ein warmes Nachtlicht"""
    R = W.R
    for k, e in (("l1", 88), ("l2", 44), ("l3", 60), ("sonne", 1.25)): R[k].data.energy = e * mix(.10, 1., a)
    R["himmel"].inputs[1].default_value = mix(.42, .75, a); R["nacht"].data.energy = 9 * (1 - a); R["sterne2"].hide_render = a > .05


def o15(W, t, u, T):
    """deine Mutter deckt dich zu: über die Lehne gebeugt, Kopf neben deinem"""
    W.da("sofa", "du", "decke", "teppich", "mutter"); nacht(W, .72); a = weich(von(t, .08, .62)); h_ = weich(von(t, .03, .15)); q = schlaf(t); q["mund"] = mix_mund(q["mund"], LAECHELN, a); d = o_couch(W, t, decke=mix(.80, 1.02, a), hand_l=V(.17, mix(-.29, -.13, h_), mix(.74, .60, h_)), hand_r=V(-.17, mix(-.29, -.13, h_), mix(.74, .60, h_)), **q); K = d.kopfpunkt(-.02, -.05, .05); m = W.f["mutter"]
    m.pose(ort=(-.52, .66, .24), dreh=16, lehn=mix(12, 19, a), seit=-8, schau=K, kopf=(4, 14, 10), lid=.58, wut=-.8, braue=.6, mund=dict(b=.05, o=0, k=.022), hand_l=V(.24, -.12, mix(.72, .92, a)), hand_r=V(-.30, -.12, mix(.72, .92, a)), form_l="faust", form_r="faust", richt_l=(-.1, -1, -.3), richt_r=(.1, -1, -.3), ueber=mix(.50, .18, a), hut="party", stauch=atem(t)); B.kamera(mixv((-.10, -1.72, 1.32), (-.12, -1.46, 1.26), u), (-.13, .2, 1.045), 36)


MOND = V(-.34, .95, 3.02)


def mond_da(W, t, zieh=0., an=True):
    R = W.R; R["mond"].location = MOND + V(0, 0, -.05 * zieh); R["mond"].rotation_euler = (0, math.radians(3 * S(t * 3)), 0); E = V(.02, .52, 2.16 - .16 * zieh); a = MOND + V(.10, -.30, -.56 - .05 * zieh); B.rohr_neu(R["schnur"], [a, mixv(a, E, .5), E], .010, 8); R["knauf"].location = E; W.mondl.location = MOND + V(.0, -1.0, .1); W.mondl.data.energy = 20 if an else 0; R["mondk"].data.materials[0] = mat("#ffe39a", .85, .30, 12, leucht=.62) if an else mat("#4c5480", .85, .30, 12); return E


def leiter_sek(W, t, E, lid=.12, **w):
    R = W.R; R["leiter"].location = (.50, .74, 0); R["leiter"].rotation_euler = (math.radians(6), 0, 0); f = W.f["sek2"]; q = dict(ort=(.47, .50, .98), dreh=-24, lehn=2, schau=(0, -2.4, 1.6), kopf=(4, -8, 5), lid=lid, braue=.7, mund=dict(b=.018, o=.009, k=0), hut="helm", fuesse=[V(.38, .56, 1.02), V(.58, .58, 1.29)], stauch=atem(t)); q.update(w); f.pose(**q); L = f.kopfpunkt(.012, -.24, -.125); f.pose(**q, hand_r=E + V(.02, -.01, -.03), form_r="faust", richt_r=(0, -.1, 1), hand_l=L + V(.035, -.03, -.10), form_l="zeigen", richt_l=(-.06, .0, 1), flaeche_l=(0, 1, 0))
    for _, _, u in f.beine: u.children[0].data.materials[0] = W.socke
    return f


def o16(W, t, u, T):
    """und das SEK macht ganz leise"""
    W.da("mond", "leiter", "schnur", "knauf", "sek2"); nacht(W, .60); E = mond_da(W, t); leiter_sek(W, t, E); B.kamera(mixv((-.05, -2.65, 1.62), (-.05, -2.25, 1.80), weich(u)), (.02, .6, 2.32), 31)


def o17(W, t, u, T):
    """den Mond aus"""
    k = max(.18, TW("l24", 13) - TA("o17") + .10); W.da("mond", "leiter", "schnur", "knauf", "sek2"); z = weich(von(t, k - .16, k)) * (1 - .8 * weich(von(t, k + .08, k + .35))); an = t < k; nacht(W, .60 if an else .0); W.R["nacht"].data.energy = 0; E = mond_da(W, t, z, an); W.R["l1"].data.energy = 53 if an else 26; leiter_sek(W, t, E, lid=.12 if an else .30); B.kamera(mixv((-.08, -1.95, 1.91), (-.08, -1.75, 1.96), u), (.0, .7, 2.37), 35)


def o18(W, t, u, T):
    """das schönste Silvester deines Lebens: die Couch allein unter den Sternen"""
    W.da("sofa", "du", "decke", "teppich"); nacht(W, 0.); W.R["l1"].data.energy = 22; W.R["nacht"].data.energy = 15; W.R["nacht"].location = (.62, -1.05, 1.75); q = schlaf(t); q["mund"] = LAECHELN; o_couch(W, t, **q); a = weich(von(u, .04, .88)); B.kamera(mixv((.03, -1.45, 1.24), (0, -6.4, .80), a), mixv((.02, 0, 1.08), (0, 4., 3.65), a), mix(40, 25, a))


# ================================================================== Der Morgen danach
def dampf(W, P, t, g=1.):
    for i, o in enumerate(W.d["dampf"]): p = (t * .8 + i / 6) % 1.; o.location = V(*P) + V(.02 * S(t * 3 + i * 2), 0, .02 + .20 * p); o.scale = (g * .62 * (.35 + .9 * p) * (1 - p * .8),) * 3


def m_couch(W, t, jens=True, **w):
    W.R["sofa"].location = (0, 0, 0); d = W.f["du"]; o = V(-.33, -.06, .06); w.setdefault("stauch", atem(t)); w.setdefault("hut", None); d.pose(ort=o, **w); W.d["decke"].location = (-.33, -.06, .02); W.d["decke"].scale = (.90, 1, .96)
    if jens: W.d["decke2"].location = (.36, -.06, .02); W.d["decke2"].scale = (.88, 1, .90)
    return d


def jens_couch(W, t, H, **w):
    j = W.f["jens"]; q = dict(ort=(.36, -.06, .06), hut="party", lid=.04, braue=.7, mund=LAECHELN, stauch=atem(t, 1.)); q.update(w); j.pose(**q, hand_r=H, form_r="faust", richt_r=(.3, -.7, .5), hand_l=V(.54, -.33, .80)); tasse(W, "becher", H + V(0, -.03, 0), 180); dampf(W, W.d["becher"].matrix_world @ V(0, 0, .10), t); return j


def q01(W, t, u, T):
    """am Morgen wachst du auf"""
    W.da("sofa", "du", "decke"); a = weich(von(t, .30, .85)); b = weich(von(t, .15, .60)); m_couch(W, t, False, lid=mix(1., .34, a), braue=.4 + .3 * a, mund=mix_mund(dict(b=.030, o=.020, k=0), dict(b=.054, o=.050, k=.004, zahn=True), S(PI * von(t, .1, 1.1))), kopf=(mix(7, -7, b), 0, mix(15, -4, b)), hand_l=mixv((-.16, -.35, .80), (.12, -.10, 1.52), b), hand_r=mixv((-.50, -.35, .80), (-.80, -.10, 1.50), b), form_l="faust", form_r="faust", richt_l=(-.1, 0, 1), richt_r=(.1, 0, 1)); B.kamera(mixv((-.42, -1.45, 1.36), (-.36, -1.22, 1.30), u), (-.33, 0, 1.12), 36)


def q02(W, t, u, T):
    """neben dir sitzt Jens"""
    W.da("sofa", "du", "decke", "decke2", "jens", "becher", "dampf"); a = weich(von(t, .10, .55)); n = weich(von(t, .42, .72)); j = jens_couch(W, t, V(.14, -.42, .84), schau=(-.33, -.2, 1.15), kopf_zu=(-.33, -.3, 1.15, .75)); K = j.kopfpunkt(0, -.1, .03); m_couch(W, t, True, lid=mix(.40, .0, n), braue=.2 + .9 * n, schau=K if n > .15 else (-.5, -2, 1.2), kopf_zu=(*K, .62 * n), mund=mix_mund(LAECHELN, OFFEN, n), hand_l=V(-.16, -.36, .80), hand_r=V(-.50, -.36, .80)); B.kamera(mixv((-.38, -1.20, 1.28), (.02, -1.58, 1.30), a), mixv((-.33, 0, 1.12), (.02, 0, 1.08), a), mix(36, 28, a))


def q03(W, t, u, T):
    """mit Kaffee"""
    W.da("sofa", "jens", "decke2", "decke", "becher", "dampf"); a = feder(von(t, 0, 1.2), 1.6, 7); H = mixv((.14, -.42, .84), (.20, -.62, 1.00), a); jens_couch(W, t, H, schau=(.2, -1.4, 1.1), kopf=(0, 0, 6)); W.d["decke"].location = (-.33, -.06, .02); B.kamera(mixv((.20, -1.40, 1.16), (.21, -1.24, 1.13), u), (.27, -.2, 1.02), 40, 2)


def q04(W, t, u, T):
    """„Und, was machst du an Ostern?“ – wieder das Gesicht an der Linse"""
    W.da("sofa", "jens", "becher", "dampf"); a = aus(von(t, -.02, .20), 3); j = W.f["jens"]; y = mix(-.06, -.30, a); H = V(.10, y - .40, .95 + .012 * S(t * 6)); j.pose(ort=(.36, y, .06), lehn=mix(3, 17, a), kopf=(-9 * a + 2 * S(t * 5), 5 * S(t * 2.7), 6 * S(t * 3.1)), lid=.05, lid_r=.05 + .8 * max(0, 1 - abs(t - .95) / .10), braue=.55 + .45 * S(t * 7.5), blick=(0, -.05), mund=red(T, .068, .050, .016), hand_r=H, form_r="faust", richt_r=(.3, -.7, .5), hut="party", stauch=atem(t)); tasse(W, "becher", H + V(0, -.035, 0), 180); dampf(W, W.d["becher"].matrix_world @ V(0, 0, .10), t); B.kamera(mixv((.36, -1.20, 1.19), (.36, -1.12, 1.19), u), (.36, -.2, 1.20), 25, 2.2 * S(t * 2.3))


def q05(W, t, u, T):
    """dein Blick – und zurück zum Anfang"""
    W.da("sofa", "du", "decke"); m_couch(W, t, False, lid=0, lid_r=.32 * ((t % .24) < .08), braue=1.2, pupille=.48, blick=(0, 0), mund=dict(b=.030, o=0, k=-.012), kopf=(0, 0, 0), hand_l=V(-.16, -.36, .80), hand_r=V(-.50, -.36, .80)); B.kamera(mixv((-.33, -.92, 1.21), (-.33, -.70, 1.20), aus(u)), (-.33, 0, 1.16), 41)
