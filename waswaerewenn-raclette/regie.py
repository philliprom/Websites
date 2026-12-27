"""Regie: Welten (Kulisse + Figuren + Requisiten) und alle Einstellungen. Jede Einstellung ist eine Funktion f(W, t, u, T):
t = Sekunden seit Beginn der Einstellung, u = 0…1, T = Zeit im Video (für Mundbewegung nach Lautstärke)."""
import math
import os

import bpy
import numpy as np
from mathutils import Matrix, Vector

import bau as B
import cast as C
import dinge as D
import kulissen as Q
from bau import mat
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
HUB = {"cover": (-235, -235), "e07": (-170, -170), "e09": (70, 70), "e11": (130, 140), "e12": (40, 40), "e13": (80, 80), "e14": (90, 90), "v01": (100, 100), "v02": (190, 190), "v03": (200, 200), "v04": (230, 230), "v05": (200, 200), "v06": (440, 440), "v07": (260, 260), "v08": (180, 180), "s01": (125, 125), "s03": (470, 470),
       "g01": (200, 130), "g02": (120, 110), "j04": (100, 100), "z03": (230, 230), "z06": (70, 70), "z07": (110, 110), "t04": (330, 330), "t05": (60, 250), "t06": (120, 130), "f06": (70, 70), "f07": (190, 190), "f08": (60, 60), "f09": (150, 150)}


# ================================================================== Welten
PLATZ = dict(du=((0, 1.38, 0), 0), oma=((-.66, 1.24, 0), 20), bernd=((.72, 1.24, 0), -22), gabi=((.96, .46, 0), -62))


def w_esszimmer():
    W = Welt("esszimmer"); W.R = Q.esszimmer("2027")
    for k in ("du", "oma", "bernd", "gabi"): W.f[k] = C.figur(k, sitz=True); Q.stuhl("st_" + k, V(*PLATZ[k][0]) + V(0, 0, 0), PLATZ[k][1])
    W.f["sek1"], W.f["sek2"] = C.figur("sek1", "sek"), C.figur("sek2", "sek")
    W.d["pf"] = D.pfaennchen("x_pf", "#c8322b", "ananas", None, None, fahne="BERND"); W.d["pfr"] = D.pfaennchen("x_pfr", "#c8322b", "rest", None, None, fahne="BERND"); W.d["pfb"] = D.pfaennchen("x_pfb", "#c8322b", "rest", "BERND", None, lang=.19)
    W.d["faden"] = D.kaesefaden("x_fa"); W.d["gabel_o"] = D.gabel("x_go"); W.d["gabel_d"] = D.gabel("x_gd"); W.d["gabel_b"] = D.gabel("x_gb"); W.d["tel"] = D.telefon("x_tel"); W.d["mais"] = B.kugel("x_mais", .012, mat(D.MAIS, .3, .05, glanz=.7), n=14, mass=(1, 1.25, .85))
    W.d["tuete1"] = D.tuete("x_t1", None, .30, .44, .10, "BEWEIS 1"); W.d["tuete2"] = D.sack("x_t2"); W.d["la1"], W.d["la2"] = D.taschenlampe("x_l1"), D.taschenlampe("x_l2")
    q = np.random.default_rng(4); W.scherben = []
    for i in range(46):                                                                                # Fensterscherben
        a = q.uniform(.03, .10); w = np.sort(q.uniform(0, 2 * PI, 3 + i % 2)); P = np.stack([np.cos(w) * a, np.zeros(len(w)), np.sin(w) * a], 1); o = B.objekt(f"x_sch{i}", P, np.arange(len(w))[None], mat("#cfe8f6", .08, 0, glanz=1., leucht=.25), weich=False); W.scherben.append((o, V(q.uniform(-.55, .55), 2.05, q.uniform(1.2, 2.1)), V(q.uniform(-1.1, 1.1), q.uniform(-3.4, -1.2), q.uniform(-.2, 2.0)), q.uniform(-9, 9, 3)))
    W.d["scherben"] = [x[0] for x in W.scherben]; W.d["seile"] = [B.rohr(f"x_seil{i}", [(x, 2.2, 1.6), (x, 2.4, 2.4), (x, 2.6, 3.4)], .013, mat("#2b2f34", .8, 0), n=8) for i, x in enumerate((-.34, .34))]
    W.sp1 = B.lampe("x_sp1", "SPOT", (-.4, 1.5, 1.4), 0, "#fff3d0", .03, (0, 1.2, 1.), winkel=38); W.sp2 = B.lampe("x_sp2", "SPOT", (.4, 1.5, 1.4), 0, "#fff3d0", .03, (0, 1.2, 1.), winkel=38); W.spot = B.lampe("x_spot", "SPOT", (0, .2, 2.6), 0, "#fff0d0", .10, (0, 1.3, .9), winkel=30); W.warm = B.lampe("x_warm", "POINT", (0, .58, .80), 0, "#ff8a3c", .08)
    return W


def w_verhoer():
    W = Welt("verhoer"); W.R = Q.verhoer(); W.f["du"] = C.figur("du", sitz=True); W.f["kom"] = C.figur("kommissar", nase=(.036, .06)); W.d["beutel"] = W.R["tuete"]; W.d["schweiss"] = [B.kugel(f"x_sw{i}", .012, mat("#bfe6ff", .08, 0, glanz=1., klar=.35), n=14, mass=(1, .7, 1.4)) for i in range(4)]; return W


def w_strasse():
    W = Welt("strasse"); W.R = Q.strasse(); W.f["du"] = C.figur("du"); W.f["sek1"], W.f["sek2"] = C.figur("sek1", "sek"), C.figur("sek2", "sek"); W.f["kom"] = C.figur("kommissar"); W.d["papier"] = D.papiertuete("x_pa"); W.d["tuete1"] = D.tuete("x_t1", None, .30, .44, .10, "BEWEIS 1"); W.d["pfb"] = D.pfaennchen("x_pfb", "#c8322b", "ananas", "BERND", None, lang=.19)
    W.d["hauch"] = [B.kugel(f"x_ha{i}", .05, B.dunst("#ffffff", .4), n=16) for i in range(5)]; return W


DEMO_G = ("KEINE|ANANAS!", "KÄSE JA,|OBST NEIN", "NIE WIEDER|TOAST HAWAII", "OBST RAUS|AUS MEINEM|PFÄNNCHEN"); DEMO_F = ("TEAM|ANANAS", "FREIHEIT|FÜR ANANAS", "OBST IST KEIN|VERBRECHEN", "ANANAS|FÜR ALLE")


def w_gericht():
    W = Welt("gericht"); W.R = Q.gericht(); q = np.random.default_rng(11); H, HC, P = ("#e6a47c", "#efb795", "#c98660", "#a9714c", "#d79a78", "#8a5a3c"), ("#4a2c1a", "#2a1a12", "#b3542a", "#d9b25a", "#7a7672", "#1d1512"), ("#2f6f9f", "#4a9b57", "#c23a2e", "#8a5fb0", "#e2a21f", "#3f8f86", "#d65b8d", "#5a6a78")
    A = ("kurz", "bob", "strubbel", "zoepfe", "locken", "dutt", "kranz", "kurz", "bob", "zoepfe"); W.leute = []
    for i in range(10):
        n = f"d{i}"; W.f[n] = C.figur(n, "du", haut=H[(i * 5 + 1) % 6], haare=A[i], haar=HC[(i * 3 + 2) % 6], brauen=HC[(i * 3 + 2) % 6], pulli=P[(i * 3) % 8], kragen=P[(i * 3 + 4) % 8], hose=("#2f3f5e", "#3a3a40", "#5a4a3a")[i % 3], breite=.18 + .012 * (i % 4), hoch=.94 + .05 * (i % 4), nase=(.032 + .005 * (i % 3), .05), bart="schnurr" if i in (0, 7) else None, hut="muetze" if i in (2, 4, 8) else None, hutfarbe=P[(i * 5 + 2) % 8], auge=.058 + .004 * (i % 2))
    for i, z in enumerate(DEMO_G + DEMO_F): W.d[f"s{i}"] = D.schild(f"x_s{i}", z, ("#fff7e2", "#ffe9a8", "#ffffff", "#ffd9d2")[i % 4] if i < 4 else ("#ffd23a", "#fff7e2", "#ffe066", "#dff3c8")[i % 4], "#c2281f" if i < 4 else "#1f6b3a", .52, .36, None, .86)
    return W


def w_saal():
    W = Welt("saal"); W.R = Q.saal(); W.f["du"] = C.figur("du", sitz=True); W.f["oma"] = C.figur("oma", sitz=True); W.f["ri"] = C.figur("richterin", sitz=True); W.f["gabi"] = C.figur("gabi", sitz=True); W.f["bernd"] = C.figur("bernd", sitz=True); W.f["sek1"] = C.figur("sek1", "sek", sitz=True); W.d["faden"] = D.kaesefaden("x_fa")
    W.d["taschentuch"] = B.kasten("x_tt", (.09, .004, .09), mat("#ffffff", .9, .2), rund=.002); return W


def w_zelle():
    W = Welt("zelle"); W.R = Q.zelle(12); W.f["du"] = C.figur("du", pulli="#e07a2c", kragen="#e07a2c", hose="#e07a2c"); W.f["alt"] = C.figur("alt", "du_alt", hut="party", hutfarbe="#3f8fbf"); W.f["kn"] = C.figur("kn", "knacki"); W.d["karte"] = D.karte("x_k", None, "WARUM?", .30, .21, "#fbf3df"); W.d["umschlag"] = B.kasten("x_um", (.27, .012, .18), mat("#d9c39a", .85, .15, 50), rund=.004)
    B.kasten("x_um2", (.05, .004, .055), mat("#3f8fbf", .8, 0), (.095, -.008, .045), .001, W.d["umschlag"]); [B.kasten(f"x_um3{i}", (l, .003, .007), mat("#4a4038", .8, 0), (-.03, -.0075, .0 - .025 * i), .0005, W.d["umschlag"]) for i, l in enumerate((.11, .09, .06))]; W.d["karten"] = [x for o in W.R["karten"] for x in [o] + list(o.children_recursive)]; W.d["glanz"] = [B.kugel(f"x_tr{i}", .011, mat("#bfe6ff", .08, 0, glanz=1., klar=.35), n=14, mass=(1, .7, 1.4)) for i in range(3)]; return W


def w_tor():
    W = Welt("tor"); W.R = Q.tor(); W.f["alt"] = C.figur("alt", "du_alt", pulli="#e2a21f", kragen="#c98a14", hose="#35507a"); W.f["be"] = C.figur("be", "bernd_alt"); W.d["pfs"] = D.pfaennchen("x_pfs", "#c8322b", "schwarz", None, None, fahne="FÜR DICH"); W.d["tisch"] = W.R["tisch"]
    W.d["traene"] = [B.kugel(f"x_tr{i}", .012, mat("#bfe6ff", .08, 0, glanz=1., klar=.35), n=14, mass=(1, .7, 1.4)) for i in range(4)]; W.d["rauch"] = [B.kugel(f"x_ra{i}", .040, B.dunst("#e6e3df", .22), n=20) for i in range(9)]; W.d["sack"] = Q.beulig and B.knete("x_sack", B.beulig(B.zus(.04, B.ell((0, 0, 0), (.12, .10, .13)), B.kap((0, 0, .10), (0, 0, .17), .035, .05)), .008, .06, 2), mat("#8a7a5c", .9, .5, 45), .008)
    W.hauben = []
    for k, r in (("alt", (.17, .16, .07)), ("be", (.19, .18, .07))): W.hauben.append(B.knete(f"x_haube_{k}", B.beulig(B.ell((0, 0, 0), r), .010, .09, 3), mat("#f2f6ff", .7, .35, 50), .009, W.f[k].kopf, (0, .02, .22 if k == "alt" else .27)))
    W.d["brotkrumen"] = [B.kugel(f"x_kr{i}", .006 + .003 * (i % 3), mat("#171415", .8, .4), n=8) for i in range(14)]; return W


FPL = dict(du=((0, 1.38, 0), 0), ri=((-.66, 1.24, 0), 20), be=((.72, 1.24, 0), -22), kn=((-1.10, .42, 0), 64), oma=((1.02, .42, 0), -66))


def w_finale():
    W = Welt("finale"); W.R = Q.esszimmer("2039"); W.f["du"] = C.figur("du", sitz=True, hut="party", hutfarbe="#3f8fbf"); W.f["ri"] = C.figur("ri", "richterin", sitz=True, hut="party", hutfarbe="#8a5fb0"); W.f["be"] = C.figur("be", "bernd_alt", sitz=True); W.f["kn"] = C.figur("kn", "knacki", sitz=True, hut="party", hutfarbe="#d65b8d"); W.f["oma"] = C.figur("oma", sitz=True, hut="party", hutfarbe="#3f8f86"); W.f["gabi"] = C.figur("gabi", sitz=True, hut="party", hutfarbe="#e2a21f")
    for i in (1, 2): W.f[f"sek{i}"] = C.figur(f"sek{i}", "sek", hut=["helm"], hutfarbe="#c23a2e")
    for k in ("sek1", "sek2"):                                                                          # Partyhut oben auf dem Helm
        f = W.f[k]; g = B.leer(k + "_ph", (.02, 0, .262), f.kopf, (-6, 8, 0)); [B.dreh(f"{k}_ph{i}", [(.085 * (1 - i / 5), .19 * i / 5), (.085 * (1 - (i + 1) / 5) + 1e-4, .19 * (i + 1) / 5)], mat("#e2a21f" if i % 2 else "#d65b8d", .5, .1), eltern=g, n=30, zu=False) for i in range(5)]; B.kugel(k + "_phb", .026, mat("#fff3d6", .9, .8, 60), (0, 0, .195), g); f.alle += [o for o in bpy.data.objects if o.name.startswith(k + "_ph")]
    for k in FPL: Q.stuhl("st_" + k, FPL[k][0], FPL[k][1])
    W.d["pf"] = D.pfaennchen("x_pf", "#8a5fb0", "ananas", None, None, fahne="RICHTERIN"); W.d["pf2"] = D.pfaennchen("x_pf2", "#8a5fb0", "ananas", None, None); W.d["faden"] = D.kaesefaden("x_fa"); W.d["gabel_o"] = D.gabel("x_go"); W.d["troete"] = D.partytroete("x_tro"); W.d["wk1"], W.d["wk2"] = D.wunderkerze("x_wk1"), D.wunderkerze("x_wk2"); W.d["pfk"] = D.pfaennchen("x_pfk", "#e77e2c", "mais", None, None)
    q = np.random.default_rng(6); W.konf = []
    for i in range(150): o = B.objekt(f"x_ko{i}", [(-.011, 0, -.008), (.011, 0, -.008), (.011, 0, .008), (-.011, 0, .008)], [(0, 1, 2, 3)], mat(("#e2a21f", "#c23a2e", "#f3ead7", "#d65b8d", "#3f8fbf", "#4a9b57")[i % 6], .6, 0), weich=False); W.konf.append((o, V(q.uniform(-1.0, 1.0), q.uniform(-.2, 1.7), q.uniform(1.7, 2.7)), q.uniform(-7, 7, 3), q.uniform(.35, .75)))
    W.d["konf"] = [x[0] for x in W.konf]; W.spot = B.lampe("x_spot", "SPOT", (0, .2, 2.6), 0, "#fff0d0", .10, (0, 1.3, .9), winkel=30); return W


WELTEN = dict(esszimmer=w_esszimmer, verhoer=w_verhoer, strasse=w_strasse, gericht=w_gericht, saal=w_saal, zelle=w_zelle, tor=w_tor, finale=w_finale)


def grund(W):
    """vor jedem Bild: alles Besondere zurücksetzen"""
    for n in ("sp1", "sp2", "warm"):
        if hasattr(W, n): getattr(W, n).data.energy = 0
    if "blau" in W.R: W.R["blau"].data.energy = 0
    if "kreuz" in W.R:
        for o in W.R["kreuz"]: o.hide_render = False
    if "feuer" in W.R:
        for i in range(5): Q.funkt(W.R["feuer"], i, None)
    if W.name in ("esszimmer", "finale"): Q.schneit(W.R["schnee"], getattr(W, "T", 0) * 1.)


# ================================================================== Hilfen im Esszimmer
def sitzt(W, k, t, P=PLATZ, **w):
    (o, d) = P[k]; o = w.pop("ort", o); d = w.pop("dreh", d); w.setdefault("stauch", atem(t, len(k))); f = W.f[k]; r = f.sp["breite"]
    if "hand_l" not in w or "hand_r" not in w:                                                          # Hände ruhen am Tellerrand
        R = Matrix.Rotation(math.radians(d), 4, "Z"); w.setdefault("hand_l", Vector(o) + R @ V(.17, -.33, .665)); w.setdefault("hand_r", Vector(o) + R @ V(-.17, -.33, .665))
    f.pose(ort=o, dreh=d, **w); return f


def dimm(W, a, spot=0.):
    """Raumlicht a = 1 normal, spot = Lichtkegel auf dich"""
    R = W.R
    for k, e in (("lampe", 44), ("haupt", 62)): R[k].data.energy = e * a
    for n, e in (("e_L3", 20), ("e_L5", 4)): bpy.data.objects[n].data.energy = e * a
    W.spot.data.energy = spot


def blau(W, t, an=1., f=3.2):
    """Blaulicht von draußen"""
    p = (t * f) % 1.; W.R["blau"].data.energy = an * (95 if p < .22 or .36 < p < .52 else 0)


def essen(W, t, ort=(-.02, .99, .865), kippen=26, mund=0., faden=True, pf="pf", hang=.035, f="du"):
    """Pfännchen in der rechten Hand, Käsefaden vom Mund"""
    M = setz(W.d[pf], ort, -90, kippen, 4); h, r = griff(M)
    return M, dict(hand_r=h, form_r="faust", richt_r=r, flaeche_r=(0, 0, 1))


SCHAU = lambda W, k: W.f[k].kopfpunkt(0, -.1, .04)


# ================================================================== Einstellungen: Esszimmer
def e01(W, t, u, T):
    """Haken: ganz nah am kauenden Mund, dann reißt das Bild auf – alle starren dich an"""
    W.da("du", "oma", "bernd", "gabi", "pf", "faden", "gabel_o"); z = aus(von(t, .12, .62), 3); schreck = von(t, .30, .42)
    M, h = essen(W, t, (-.03 - .03 * z, 1.00, .875)); du = sitzt(W, "du", t, mund=dict(b=.034, o=.012 + .004 * S(t * 9), k=-.004, z=-.117), backe=.95, lid=.0 if schreck > .5 else .20, braue=.2 + .9 * schreck, blick=(0, 0) if t < .75 else (.95 * S((t - .75) * 9), .05), kopf=(4 - 3 * schreck, 0, 0), **h)
    D.faden(W.d["faden"], du.mundpunkt(), M @ V(.0, .01, .015), .030, .0075); K = du.kopfpunkt(0, -.17, .03); n = aus(von(t, .22, .50))
    sitzt(W, "oma", t, blick=(.74 * n, .05), kopf_zu=(*K, .1 + .38 * n), lid=.14, braue=.3, mund=STRICH, wut=.6, lehn=9 * n, ort=(-.50, 1.22, .06)); sitzt(W, "bernd", t, blick=(-.74 * n, -.08), kopf_zu=(*K, .1 + .40 * n), lid=.20, wut=1.1, mund=dict(b=.058, o=.0, k=-.026), lehn=9 * n, ort=(.58, 1.24, 0)); sitzt(W, "gabi", t, schau=K, kopf_zu=(*K, .9), lid=.12, mund=OFFEN, braue=.8)
    setz(W.d["gabel_o"], (-.44, .92, .640), 20); dimm(W, 1 - .55 * schreck, 150 * schreck)
    B.kamera(mixv((0, .50, 1.045), (0, -.50, 1.20), z) + V(0, .10 * u, 0), mixv((0, 1.2, 1.02), (.02, 1.25, 1.07), z), mix(52, 31, z), .8 * S(t * 2))


def cover(W, t, u, T):
    """Titelbild: du mit vollem Mund, Bernd und Oma rücken dir auf die Pelle (steht nicht im Schnittplan)"""
    W.da("du", "oma", "bernd", "gabi", "pf", "faden"); M, h = essen(W, 0, (-.05, .90, .880)); du = sitzt(W, "du", 0, ort=(0, 1.22, 0), mund=dict(b=.036, o=.014, k=-.004, z=-.117), backe=1., lid=.0, braue=1.1, blick=(.95, -.05), kopf=(2, 0, -4), pupille=.9, **h); D.faden(W.d["faden"], du.mundpunkt(), M @ V(.0, .01, .015), .030, .0085); K = du.kopfpunkt(.02, -.19, -.02)
    sitzt(W, "bernd", 0, ort=(.45, 1.08, .02), blick=(-.72, -.10), kopf_zu=(*K, .50), lid=.20, wut=1.1, braue=-.1, mund=dict(b=.062, o=.030, k=-.030, zahn=True), lehn=8); sitzt(W, "oma", 0, ort=(-.43, 1.10, .13), blick=(.72, .05), kopf_zu=(*K, .45), lid=.12, wut=.7, mund=STRICH, lehn=8); sitzt(W, "gabi", 0, ort=(.92, 1.40, .10), schau=K, kopf_zu=(*K, .7), lid=.05, braue=.8, mund=OFFEN)
    dimm(W, .85, 60); B.kamera((0, -.62, 1.14), (.01, 1.2, 1.0), 42)


def e02(W, t, u, T):
    """Totale: alles eingefroren, nur ein Maiskorn fällt"""
    W.da("du", "oma", "bernd", "gabi", "pf", "faden", "gabel_o", "mais"); M, h = essen(W, 0); du = sitzt(W, "du", 0, mund=dict(b=.036, o=.010, k=-.004, z=-.117), backe=.95, lid=.02, braue=.9, blick=(.9 * (1 if (t * 1.6) % 1 < .5 else -1), 0), **h); D.faden(W.d["faden"], du.mundpunkt(), M @ V(.0, .01, .015), .035); K = du.kopfpunkt(0, -.17, .03)
    H = V(-.36, 1.00, .86); sitzt(W, "oma", 0, schau=K, kopf_zu=(*K, .8), lid=.10, braue=.4, mund=OFFEN, hand_l=H, form_l="faust", richt_l=(.4, -.6, 0)); setz(W.d["gabel_o"], H + V(.03, -.07, .03), 205, 30); sitzt(W, "bernd", 0, blick=(-.74, -.05), kopf_zu=(*K, .45), lid=.20, wut=1.1, mund=STRICH); sitzt(W, "gabi", 0, blick=(-.6, 0), kopf_zu=(*K, .55), lid=.04, braue=.9, mund=OFFEN)
    y = von(t, .25, .60); W.d["mais"].location = V(-.30, .88, max(.634, .84 - 1.1 * (y * .35) ** 2 * 1.6 * 2)) + V(0, -.10 * von(t, .55, 1.1), .02 * abs(S(von(t, .55, 1.) * PI))); dimm(W, 1.)
    B.kamera(mixv((0, -2.45, 1.62), (0, -2.15, 1.52), u), (0, .85, .98), 30)


def e03(W, t, u, T):
    """Oma legt die Gabel hin"""
    W.da("du", "oma", "gabel_o"); sitzt(W, "du", t, lid=.05, braue=.8, **kau(t)); K = V(.35, .10, 1.10); a = weich(von(t, .10, .72)); H = mixv((-.50, .92, .86), (-.50, .90, .690), a)
    sitzt(W, "oma", t, schau=K, kopf_zu=(*K, .75), kopf=(6, 0, 0), lid=.30, wut=.55, mund=STRICH, hand_l=H, form_l="faust", richt_l=(.1, -1, -.15), lehn=3); setz(W.d["gabel_o"], H + V(.012, -.075, -.018 + .012 * (1 - a)), 180, 26 * (1 - a)); dimm(W, 1.); B.kamera(mixv((-.30, -.16, 1.08), (-.34, -.02, 1.06), u), (-.60, 1.05, .93), 41)


def e04(W, t, u, T):
    """Reißzoom aufs Namensschild am Stiel"""
    W.da("du", "oma", "bernd", "pf", "faden"); M, h = essen(W, t, (-.03, .98, .87)); du = sitzt(W, "du", t, lid=.0, braue=1., mund=dict(b=.034, o=.012, k=-.004, z=-.117), backe=.95, schau=M @ V(0, -.13, 0), kopf_zu=(*(M @ V(0, -.13, 0)), .5), **h); D.faden(W.d["faden"], du.mundpunkt(), M @ V(.0, .01, .015), .030); K = du.kopfpunkt(0, -.17, .03); sitzt(W, "oma", t, schau=K, kopf_zu=(*K, .8), wut=.4, mund=STRICH); sitzt(W, "bernd", t, schau=K, kopf_zu=(*K, .8), wut=.9, mund=STRICH, lid=.25); z = aus(von(t, 0, .30), 3); P = M @ V(.02, -.105, -.004); dimm(W, 1.); B.kamera(mixv((0, -.50, 1.10), P + V(.01, -.50, .06), z), mixv((0, 1.2, 1.0), P + V(.0, 0, .010), z), mix(34, 54, z), -2 * z)


def e05(W, t, u, T):
    """Onkel Bernd sagt gar nichts – das Lid zuckt"""
    W.da("bernd", "gabi"); K = V(.12, .20, 1.13); z = 1 if (t % .62) < .09 else 0; sitzt(W, "gabi", t, schau=(.7, 1.2, 1.1), kopf_zu=(.7, 1.2, 1.1, .7), mund=OFFEN); sitzt(W, "bernd", t, schau=K, kopf_zu=(*K, .92), lid=.34, lid_r=.34 + .40 * z, wut=1., mund=dict(b=.03, o=0, k=-.010 - .004 * z), kopf=(3, 0, .6 * z)); dimm(W, .9); B.kamera(mixv((.30, -.06, 1.14), (.38, .22, 1.15), weich(u)), (.68, 1.10, 1.13), 45)


def e06(W, t, u, T):
    """er guckt nur auf deinen Mund"""
    W.da("du", "pf", "faden"); M, h = essen(W, t, (.0, 1.0, .85)); du = sitzt(W, "du", t, lid=.08, braue=.6, schau=(.6, .3, 1.2), **kau(t, tempo=2.2, stark=1.5), **h); D.faden(W.d["faden"], du.mundpunkt(W.f["du"].sp["kopf"][0] * 0), M @ V(.0, .01, .015), .024 + .010 * S(t * 7), .008); P = du.mundpunkt(); dimm(W, 1.); B.kamera(P + V(.03, mix(-.66, -.50, weich(u)), .03), P + V(.004, 0, .012), 50, 2)


def e07(W, t, u, T):
    """Rückblende: elf Minuten verliebt vor dem Grill"""
    W.da("bernd"); y = .20; f = W.f["bernd"]; w = S(t * 2.2) * 3; f.pose(ort=(0, .98, .02), dreh=0, lehn=9, kopf=(6, w, w * 1.6), schau=(0, .40, .72), lid=.30, braue=.7, mund=dict(b=.060, o=.0, k=.026, z=-.112), hand_l=V(.115, .72, .865), hand_r=V(-.115, .72, .865), form_l="faust", form_r="faust", richt_l=(-.1, -.1, 1), richt_r=(.1, -.1, 1), stauch=1 + .012 * S(t * 3)); dimm(W, .30); W.R["blau"].data.energy = 0; B.kamera(mixv((.06, -.42, .90), (-.04, -.30, .92), u), (0, .95, .98), 33); W.warm.data.energy = 7.5 + 1.2 * S(t * 11)


def e08(W, t, u, T):
    """aus deinen Augen: du schiebst es unauffällig zurück – Bernds Hand ist schneller"""
    W.da("du", "bernd", "pfr"); a = weich(von(t, .10, .80)); b = aus(von(t, .78, .92), 2); M = setz(W.d["pfr"], mixv((-.02, .92, .74), (-.075, .66, .685), a) + V(0, .03 * b, 0), 180, -6 * (1 - a)); h, r = griff(M); du = W.f["du"]; du.pose(ort=(0, 1.44, -.02), hand_r=h, form_r="faust", richt_r=(0, -1, -.1), hand_l=V(.26, 1.02, .665), stauch=atem(t))
    H = mixv((.62, .95, 1.05), (.07, .56, .735), b); W.f["bernd"].pose(ort=(.62, 1.20, .0), dreh=-24, hand_r=H, form_r="offen", richt_r=(-.9, -.45, -.12), flaeche_r=(0, 0, -1), hand_l=V(.98, .9, .665)); dimm(W, 1.); B.kamera(mixv((.02, 1.20, 1.36), (.0, 1.14, 1.32), u), mixv((-.02, .62, .70), (-.02, .55, .70), u), 27, 1.5 * S(t * 40) * math.exp(-9 * max(0, t - .92)) if t > .92 else 0)


def e09(W, t, u, T):
    """aber du kaust schon"""
    W.da("du", "oma", "bernd"); K = V(0, 1.2, 1.1); du = sitzt(W, "du", t, lid=.0, braue=1. + .1 * S(t * 20), kopf=(0, 0, 3 * S(t * 8)), schau=(0, -.5, 1.15), **kau(t, tempo=3.2, stark=1.6)); n = aus(von(t, .05, .30)); sitzt(W, "oma", t, schau=K, kopf_zu=(*K, .9 * n), wut=.5, mund=STRICH, lehn=8 * n, ort=(-.44, 1.34, 0)); sitzt(W, "bernd", t, schau=K, kopf_zu=(*K, .9 * n), wut=1., mund=STRICH, lid=.24, lehn=8 * n, ort=(.52, 1.36, 0)); dimm(W, 1.); B.kamera(mixv((0, -.02, 1.12), (0, .16, 1.12), aus(u)), (0, 1.25, 1.08), 40)


def e10(W, t, u, T):
    """Tante Gabi hat die Polizei dran"""
    W.da("gabi", "bernd", "tel"); G = W.f["gabi"]; K = V(.05, .9, 1.1); sitzt(W, "bernd", t, schau=K, kopf_zu=(*K, .7), wut=.8, mund=STRICH); H = V(.80, .20, .985); z = von(t, 0, 99)
    q = dict(ort=PLATZ["gabi"][0], dreh=-30, schau=(.10, -.35, 1.12), kopf=(2, 0, -9), lid=lid(t, .10), braue=.35 + .3 * S(t * 3), mund=red(T, .046, .040), form_r="faust", hand_l=V(1.13, .10, .70), stauch=atem(t)); G.pose(**q, hand_r=H, richt_r=(.2, .2, 1))
    M = G.K @ Matrix.Translation((-.292, -.115, -.015)) @ Matrix.Rotation(math.radians(-38), 4, "Z") @ Matrix.Rotation(math.radians(13), 4, "Y") @ Matrix.Scale(1.65, 4); W.d["tel"].matrix_world = M; G.pose(**q, hand_r=M @ V(-.010, .012, -.052), richt_r=M.to_3x3() @ V(0, 0, 1)); dimm(W, 1.); B.kamera(mixv((.32, -.76, 1.10), (.37, -.66, 1.09), u), (.85, .44, .99), 39)


def e11(W, t, u, T):
    """„Ja, er kaut noch.“"""
    e10(W, t + 1.6, u, T); G = W.f["gabi"]; B.kamera(mixv((.46, -.42, 1.08), (.50, -.33, 1.08), u), (.87, .42, 1.04), 44, -3)


def e12(W, t, u, T):
    """zwei Minuten später: Blaulicht im Fenster, alle sitzen noch genauso da"""
    W.da("du", "oma", "bernd", "gabi", "pfr"); K = V(0, 1.2, 1.1); setz(W.d["pfr"], (-.02, .80, .640), 0); du = sitzt(W, "du", t, lid=.0, braue=.9, blick=(.8 * S(t * 7), .2), **kau(t)); sitzt(W, "oma", 0, schau=K, kopf_zu=(*K, .8), wut=.5, mund=STRICH, lid=.24); sitzt(W, "bernd", 0, schau=K, kopf_zu=(*K, .8), wut=1., mund=STRICH, lid=.28); sitzt(W, "gabi", 0, schau=K, kopf_zu=(*K, .8), mund=STRICH); dimm(W, .62); blau(W, t); B.kamera(mixv((0, -1.30, 1.36), (0, -1.05, 1.34), u), (0, 1.2, 1.22), 31)


def sekflug(W, k, x, a, t):
    f = W.f[k]; y = mix(3.1, 1.80, a); z = mix(.95, .42, a) + .10 * S(a * PI); f.pose(ort=(x * mix(.75, 1., a), y, z), dreh=0, lehn=mix(-42, 4, a), schau=(0, 1.1, 1.0), wut=.8, lid=.1, mund=dict(b=.05, o=.05, zahn=True), hand_l=V(x * mix(.75, 1., a) + .07, y - .16, z + 1.36) if a < .8 else None, hand_r=V(x * mix(.75, 1., a) - .07, y - .16, z + 1.36) if a < .8 else None, form_l="faust", form_r="faust", fuesse=[V(x * mix(.75, 1., a) + dx, y - mix(.60, .0, a), z + mix(.42, .0, a)) for dx in (-.11, .11)], hut="helm"); return f


def e13(W, t, u, T):
    """das SEK kommt durchs Fenster"""
    W.da("du", "oma", "bernd", "sek1", "sek2", "scherben", "seile"); K = V(0, 2.0, 1.4); a = aus(von(t, .16, .85), 2); du = sitzt(W, "du", t, lid=.0, braue=1., schau=(0, 0, 1.2) if t < .3 else (.5, .9, 1.7), kopf=(-6 * a, 10 * a, 0), **kau(t, tempo=2.8), ort=(0, 1.32 - .05 * a, -.04 * a)); n = aus(von(t, .12, .35)); s = -1
    for k, w, s in (("oma", -1, -1), ("bernd", 1, 1)): sitzt(W, k, t, schau=(s * .3, 1.9, 1.7), kopf_zu=(s * .1, 2.6, 1.9, .55 * n), lid=.0, braue=1., mund=OFFEN, lehn=10 * n, seit=s * 9 * n, hand_l=V(PLATZ[k][0][0] + .24, 1.05, 1.02), hand_r=V(PLATZ[k][0][0] - .24, 1.05, 1.02)) if n > .3 else sitzt(W, k, t, schau=(0, 1, 1.1), mund=STRICH, wut=.5)
    sekflug(W, "sek1", -.40, a, t); sekflug(W, "sek2", .40, a, t); q = von(t, .13, 9)
    for o in W.R["kreuz"]: o.hide_render = t > .13
    for o, p, v, r in W.scherben: d = max(0, t - .13); o.hide_render = d <= 0; o.location = p + v * d * 1.15 + V(0, 0, -2.6 * d * d); o.rotation_euler = tuple(r * d) if d else (0, 0, 0); o.location.z = max(o.location.z, .64)
    for i, (o, x) in enumerate(zip(W.d["seile"], (-.34, .34))): f = W.f[f"sek{i + 1}"]; p = V(-.40 if i == 0 else .40, 0, 0) * mix(.75, 1., a) + V(0, mix(3.1, 1.80, a) - .16, mix(.95, .42, a) + .10 * S(a * PI) + 1.36); B.rohr_neu(o, [p + V(0, 0, -.35), p + V(0, .15, .55), V(x * 1.1, 3.2, 3.8)], .013, 8); o.hide_render = a > .78
    dimm(W, .8); blau(W, t); B.kamera(mixv((0, -.95, 1.30), (0, -1.12, 1.33), a), (0, 1.3, 1.30), 30, 1.6 * S(t * 31) * math.exp(-5 * max(0, t - .13)) if t > .13 else 0)


def e14(W, t, u, T):
    """„Hände weg vom Käse!“ – beide brüllen, beide leuchten dir ins Gesicht"""
    W.da("du", "sek1", "sek2", "pfr")
    for o in W.R["kreuz"]: o.hide_render = True
    setz(W.d["pfr"], (0, .86, .640), 0); g = aus(von(t, .0, .20), 3); L = laut(T); du = sitzt(W, "du", t, lid=.0, braue=1., blick=(S(t * 9) * .9, .15), hand_l=V(.235, 1.06, mix(.80, 1.17, g) + .008 * S(t * 30)), hand_r=V(-.235, 1.06, mix(.80, 1.17, g) + .008 * S(t * 27)), richt_l=(.12, -.05, 1), richt_r=(-.12, -.05, 1), flaeche_l=(0, -1, 0), flaeche_r=(0, -1, 0), **kau(t, tempo=2.8))
    for k, s, l, sp in (("sek1", -1, "la1", W.sp1), ("sek2", 1, "la2", W.sp2)):
        f = W.f[k]; b = .010 * S(t * 11 + s); H = V(s * .40, 1.12, 1.33 + b); Z = V(s * .06, 1.06, 1.08); r = (Z - H).normalized(); arm = {"hand_l": H, "form_l": "zeigen", "richt_l": r, "hand_r": V(-.10, 1.52, 1.02)} if s > 0 else {"hand_r": H, "form_r": "zeigen", "richt_r": r, "hand_l": V(.10, 1.52, 1.02)}
        f.pose(ort=(s * .40, 1.70, .40), dreh=-s * 10, lehn=9 + 5 * L, schau=(0, 1.05, 1.10), kopf_zu=(s * .1, .4, 1.25, .8), wut=1., lid=.06, mund=dict(b=.070, o=.028 + .055 * L, zahn=True, zunge=.4), hut="helm", **arm); sp.location = V(s * .43, 1.02, 1.62); sp.rotation_euler = r.to_track_quat("-Z", "Y").to_euler(); sp.data.energy = 16
    dimm(W, .60); blau(W, t); B.kamera(mixv((0, -.98, 1.30), (0, -.78, 1.29), aus(u)), (0, 1.3, 1.24), 32, 1.4 * S(t * 23) * math.exp(-4 * t))


def e15(W, t, u, T):
    """das Pfännchen kommt in eine Tüte"""
    W.da("sek1", "tuete1", "pfb", "du"); W.sp1.data.energy = W.sp2.data.energy = 0; setz(W.d["tuete1"], (.02, .86, .63), 0, -4 + 2 * S(t * 6)); a = ein(von(t, .30, .62), 2); p = mixv((.02, .87, 1.24), (.02, .865, .862), a); M = setz(W.d["pfb"], p, 0, 84); f = W.f["sek1"]; Hh = V(p.x - .02, p.y + .02, p.z + .10) if t < .34 else V(-.05, .90, 1.34)
    sitzt(W, "du", t, lid=.0, braue=.9, schau=p, **kau(t)); f.pose(ort=(-.62, 1.10, .22), dreh=60, lehn=12, schau=p, kopf_zu=(*p, .6), wut=.5, mund=STRICH, hand_l=V(-.15, .86, 1.035), form_l="faust", richt_l=(1, 0, 0), hand_r=Hh, form_r="faust" if t < .34 else "offen", richt_r=(.4, 0, -1), hut="helm"); dimm(W, .75); blau(W, t); B.kamera(mixv((.10, -.12, 1.02), (.06, .0, 1.0), u), (0, .92, .93), 44)


def e16(W, t, u, T):
    """du auch"""
    W.da("du", "sek1", "sek2", "tuete2"); f = aus(von(t, 0, .28)); du = W.f["du"]; du.pose(ort=(0, 1.16, .10 + .02 * S(t * 5)), lid=.02, braue=.8, blick=(.9 * S(t * 6), 0), hand_l=V(.13, 1.005, .80), hand_r=V(-.13, 1.005, .80), richt_l=(0, -.3, 1), richt_r=(0, -.3, 1), flaeche_l=(0, -1, 0), flaeche_r=(0, -1, 0), **kau(t)); setz(W.d["tuete2"], (0, 1.165, .335 + .02 * S(t * 5) - .25 * (1 - f)), 0)
    for k, x, s in (("sek1", -.56, -1), ("sek2", .56, 1)): W.f[k].pose(ort=(x, 1.34, .16), dreh=-s * 22, schau=(0, .3, 1.1), wut=.3, lid=.2, mund=LAECHELN, hut="helm", **({"hand_l": V(x * .36, 1.10, 1.05), "form_l": "faust", "richt_l": (.6, -.5, 0)} if s < 0 else {"hand_r": V(x * .36, 1.10, 1.05), "form_r": "faust", "richt_r": (-.6, -.5, 0)}))
    dimm(W, .75); blau(W, t); B.kamera(mixv((0, -.58, 1.02), (0, -.46, 1.03), u), (0, 1.1, 1.0), 35)


# ================================================================== Verhör
def v_licht(W, t, a=9., nach=0.):
    g = W.R["lampe"]; g.rotation_euler = (math.radians(a * .4 * S(t * 2.1 + 1)), math.radians(a * S(t * 2.7)), 0); W.R["spot"].data.energy = 88 * (1 - nach)
    for i, s in enumerate(W.R["spulen"]): s.rotation_euler = (0, 0, -t * 2.6)


def kom(W, t, T, ort=(0, -.30, 0), lehn=12, **w):
    f = W.f["kom"]; w.setdefault("mund", red(T, .060, .066)); w.setdefault("schau", (0, .9, 1.1)); f.pose(ort=ort, dreh=180, lehn=lehn, wut=w.pop("wut", .9), lid=w.pop("lid", .16), hand_l=w.pop("hand_l", V(ort[0] - .30, .08, .665)), hand_r=w.pop("hand_r", V(ort[0] + .30, .08, .665)), richt_l=(0, 1, -.1), richt_r=(0, 1, -.1), flaeche_l=(0, 0, -1), flaeche_r=(0, 0, -1), **w); return f


def v01(W, t, u, T):
    """Verhör: Lampe pendelt"""
    W.da("du", "kom", "beutel"); W.R["gegen"].data.energy = 0; v_licht(W, t + .4, 15); f = W.f["du"]; f.pose(ort=(0, .98, 0), lid=.04, braue=.7, schau=(-.6, .2, 1.2), hand_l=V(.24, .62, .66), hand_r=V(-.24, .62, .66), **kau(t)); k = W.f["kom"]; k.pose(ort=(-.74, .34, 0), dreh=84, lehn=14, schau=(0, .9, 1.1), kopf_zu=(0, .95, 1.1, .85), wut=.8, lid=.2, mund=STRICH, hand_l=V(-.46, .50, .665), hand_r=V(-.46, .14, .665), richt_l=(1, .2, 0), richt_r=(1, -.1, 0), flaeche_l=(0, 0, -1), flaeche_r=(0, 0, -1), stauch=atem(t)); B.kamera(mixv((.10, -1.62, 1.30), (.02, -1.40, 1.26), weich(u)), (-.20, .75, 1.02), 30)


def v02(W, t, u, T):
    """„Was war da drauf?“"""
    W.da("kom"); W.R["gegen"].data.energy = 7; v_licht(W, t, 8); h = aus(von(t, 0, .18)); kom(W, t, T, (0, -.36, 0), 6 + 9 * h); B.kamera(mixv((.05, .92, 1.15), (.02, .76, 1.13), aus(u)), (0, -.30, 1.10), 35, 2.5 * S(t * 25) * math.exp(-7 * t))


def antwort(W, t, u, T, mm, k, still=False):
    W.da("du", "schweiss"); W.R["gegen"].data.energy = 0; v_licht(W, t + k, 7, .55 * (1 if still and (t * 9) % 1 < .5 and t < .35 else 0)); f = W.f["du"]; a = laut(T); m = dict(b=.034, o=.004 + .034 * a, k=-.004, z=-.117) if not still else dict(b=.030 + .012 * a, o=.006 + .040 * a, k=-.006, z=-.117)
    f.pose(ort=(0, .98, 0), lid=.05, braue=.6 + .2 * k, wut=-.6, blick=(-.05, -.02), mund=m, backe=.95 - .2 * a, kopf=(3, 0, 2 * S(t * 3 + k)), hand_l=V(.24, .62, .66), hand_r=V(-.24, .62, .66), stauch=1 - .015 * k)
    for i, o in enumerate(W.d["schweiss"]): p = (t * .55 + i * .31 + k * .2) % 1; o.location = f.kopfpunkt((-1) ** i * (.115 + .02 * (i // 2)), -.135 + .02 * (i // 2), .13 - .22 * p); o.scale = (1, .7, 1.4) if k > 0 else (.01,) * 3
    B.kamera((0, mix(-.42, -.32, u), 1.12), (0, .85, 1.10), mm, (-1) ** k * 2)


def und(W, t, u, T, mm, k):
    W.da("kom"); W.R["gegen"].data.energy = 7; v_licht(W, t, 6); h = aus(von(t, 0, .12)); kom(W, t, T, (0, -.30 + .05 * k, 0), 10 + 4 * k + 3 * h, lid=.10 - .03 * k, wut=1., mund=red(T, .056, .07)); B.kamera((0, mix(.80, .70, h), 1.16), (0, -.35, 1.12), mm, (-1) ** k * 4)


v03 = lambda W, t, u, T: antwort(W, t, u, T, 42, 0)
v04 = lambda W, t, u, T: und(W, t, u, T, 34, 0)
v05 = lambda W, t, u, T: antwort(W, t, u, T, 56, 1)
v06 = lambda W, t, u, T: und(W, t, u, T, 42, 1)
v07 = lambda W, t, u, T: antwort(W, t, u, T, 74, 2, True)


def v08(W, t, u, T):
    """der Kommissar begreift"""
    W.da("kom"); W.R["gegen"].data.energy = 7; v_licht(W, t, 5); a = aus(von(t, .06, .30)); w = dict(wut=-.8, braue=1.1 * a, lid=.0, pupille=1 - .45 * a, mund=dict(b=.040, o=.055 * a, k=0)); f = kom(W, t, T, (0, -.36, 0), 6 - 8 * a, **w); M = f.kopfpunkt(-.062, -.232, -.140); w["hand_r"] = mixv((.30, .08, .665), M, aus(von(t, .16, .46)))
    f.pose(ort=(0, -.36, 0), dreh=180, lehn=6 - 8 * a, schau=(0, .9, 1.1), hand_l=V(-.30, .08, .665), richt_l=(0, 1, -.1), form_r="faust" if t > .2 else "offen", richt_r=mixv((0, 1, -.1), (-1, .15, .12), a), flaeche_l=(0, 0, -1), flaeche_r=mixv((0, 0, -1), (0, -1, 0), a), **w); B.kamera(mixv((0, .75, 1.17), (0, .55, 1.17), aus(u)), (0, -.35, 1.13), 48)


# ================================================================== Straße, Nachrichten
def st_blau(W, t, f=2.6):
    p = (t * f) % 1.; a, b = (p < .18 or .28 < p < .44), (.5 < p < .68 or .78 < p < .94); W.R["b1"].data.energy = 85 * a; W.R["b2"].data.energy = 85 * b
    for o, x in zip(W.R["blaulicht"], (a, b)): o.data.materials[0] = B.licht_mat("#3a6cff", 22. if x else .8)
    Q.schneit(W.R["schnee"], t + 3)


def s01(W, t, u, T):
    """der Kommissar an der frischen Luft: atmet in die Papiertüte"""
    W.da("kom", "sek1", "papier"); st_blau(W, t); p = S(t * 5.2); k = W.f["kom"]; k.pose(ort=(-.10, .55, 0), lehn=6 + 3 * p, lid=.30 - .22 * p, braue=.5, wut=-.8, mund=dict(b=.026, o=.018, k=0), hand_l=k.bei(-.07, .36, .98), hand_r=k.bei(.07, .36, .98), form_l="faust", form_r="faust", stauch=1 + .03 * p); M = k.mundpunkt(); g = 1.22 + .30 * (-p); setz(W.d["papier"], M + V(0, -.005, 0), 0, 0); W.d["papier"].scale = (g, g, g); k.pose(ort=(-.10, .55, 0), lehn=6 + 3 * p, lid=.30 - .22 * p, braue=.5, wut=-.8, mund=dict(b=.026, o=.018, k=0), hand_l=M + V(.058, -.040, -.060), hand_r=M + V(-.058, -.040, -.060), form_l="faust", form_r="faust", richt_l=(-.6, -.3, .6), richt_r=(.6, -.3, .6), stauch=1 + .03 * p)
    s = W.f["sek1"]; s.pose(ort=(.52, .72, 0), dreh=-38, kopf=(4, 0, -5), schau=k.kopfpunkt(0, -.1, 0), kopf_zu=(*k.kopfpunkt(), .7), lid=.2, wut=-.7, mund=SCHMOLL, hand_r=V(.17, .56, .93 + .025 * abs(S(t * 6))), richt_r=(-1, -.1, -.35), flaeche_r=(0, 0, -1), hut="helm"); B.kamera(mixv((.16, -1.35, 1.10), (.12, -1.15, 1.08), u), (.10, .6, 1.02), 38)


def gehen(f, x, y, t, dreh=0, tempo=1.7, **w):
    p = t * tempo * 2 * PI; f.pose(ort=(x, y, .015 * abs(S(p))), dreh=dreh, fuesse=[V(x + dx, y - .14 * S(p + ph), .05 * max(0, math.cos(p + ph))) for dx, ph in ((-.10, 0), (.10, PI))], **w)


def s02(W, t, u, T):
    """Nachrichten: du wirst abgeführt (Gesicht wird im Schnitt verpixelt)"""
    W.da("du", "sek1", "sek2"); st_blau(W, t); y = mix(.75, .05, u); d = W.f["du"]; gehen(d, 0, y, t, lid=.05, braue=.6, blick=(S(t * 5) * .8, 0), hand_l=V(.07, y - .24, .74), hand_r=V(-.07, y - .24, .74), form_l="faust", form_r="faust", richt_l=(-.5, -1, 0), richt_r=(.5, -1, 0), **kau(t))
    for k, x, s in (("sek1", -.50, -1), ("sek2", .50, 1)): f = W.f[k]; gehen(f, x, y + .10, t + .3, -s * 6, schau=(0, -2, 1.2), wut=.7, lid=.2, mund=STRICH, hut="helm", **({"hand_l": V(-.22, y - .03, .80), "form_l": "faust", "richt_l": (1, -.2, 0)} if s < 0 else {"hand_r": V(.22, y - .03, .80), "form_r": "faust", "richt_r": (-1, -.2, 0)}))
    B.kamera((.0, -1.95, 1.18), (0, .3, 1.03), 33, .9 * S(t * 5)); return {"kopf": d.kopfpunkt(0, -.05, .0), "rand": d.kopfpunkt(.25, -.05, .0)}


def s03(W, t, u, T):
    """das Pfännchen auch"""
    W.da("sek2", "tuete1", "pfb"); st_blau(W, t + .3); [setattr(o, "hide_render", True) for o in W.d["tuete1"].children_recursive if o.name.endswith(("_e", "_t"))]; f = W.f["sek2"]; p = V(-.05, -.12, .62 + .012 * S(t * 7)); w = 5 * S(t * 4.5); setz(W.d["tuete1"], p, 0, 0, w); M = W.d["tuete1"].matrix_world; P = M @ V(0, .004, .195); setz(W.d["pfb"], P, 0, 84, w); f.pose(ort=(.02, .34, 0), schau=(0, -2, 1.1), wut=.5, lid=.2, mund=STRICH, hand_l=M @ V(.13, .0, .40), hand_r=M @ V(-.13, .0, .40), form_l="faust", form_r="faust", richt_l=(-.3, -1, -.2), richt_r=(.3, -1, -.2), hut="helm"); B.kamera(mixv((.05, -1.35, .95), (.02, -1.15, .92), u), (-.02, .1, .92), 40); return {"kopf": M @ V(0, -.03, .165), "rand": M @ V(.15, -.03, .165)}


# ================================================================== Demo
def demo(W, t, T, wer, schilder, laut_=True):
    Q.schneit(W.R["schnee"], t + 2)
    for i, (n, (x, y, d)) in enumerate(wer):
        f = W.f[n]; p = t * 2.3 + i * .37; h = abs(S(p * PI)); s = schilder[i] if i < len(schilder) else None; o = V(x, y, .035 * h); w = {}
        if s is not None: H = o + V(-.17, -.17, .90 + .07 * h); setz(W.d[s], H + V(0, 0, -.40), 0, 3, 5 * S(p * PI)); w = dict(hand_r=H, hand_l=H + V(.03, .0, -.16), form_l="faust", form_r="faust", richt_r=(.3, -.2, .2), richt_l=(-.8, -.2, .2))
        else: w = dict(hand_r=o + V(-.26, -.12, 1.12 + .16 * h), form_r="faust", richt_r=(0, -.1, 1))
        f.pose(ort=o, dreh=d, wut=.9, lid=.12, mund=red(T + i * .043, .056, .062) if laut_ else LACH, schau=(0, -3, 1.2), stauch=1 - .03 * (1 - h), hut=True, **w)


G1 = [("d0", (-.36, .10, 8)), ("d1", (.34, .18, -6)), ("d2", (-.80, .62, 12)), ("d3", (.02, .72, 0)), ("d4", (.80, .66, -10))]; G2 = [("d5", (.36, .10, -8)), ("d6", (-.34, .18, 6)), ("d7", (.82, .62, -12)), ("d8", (.0, .72, 0)), ("d9", (-.80, .66, 10))]


def g01(W, t, u, T):
    """halb Deutschland gegen Ananas"""
    W.da("d0", "d1", "d2", "d3", "d4", "s0", "s1", "s2", "s3"); demo(W, t, T, G1, ("s0", "s1", "s2", "s3")); z = aus(von(t, 0, .8)); B.kamera(mixv((.0, -3.0, 1.25), (-.06, -2.25, 1.22), z), mixv((0, .9, 1.62), (-.06, .5, 1.27), z), mix(30, 32, z), 1.0 * S(t * 3))


def g02(W, t, u, T):
    """die andere Hälfte dafür"""
    W.da("d5", "d6", "d7", "d8", "d9", "s4", "s5", "s6", "s7"); demo(W, t + .3, T, G2, ("s4", "s5", "s6", "s7")); B.kamera(mixv((.02, -2.35, 1.20), (-.06, -2.12, 1.22), u), (-.04, .5, 1.27), 32, -1.2 * S(t * 3))


# ================================================================== Gerichtssaal
ANK, ZEU = V(-1.12, .12, .12), V(1.12, .12, .14)


def j01(W, t, u, T):
    """Oma zeigt auf dich"""
    W.da("oma", "ri"); a = feder(von(t, .10, 1.4), 2., 6); W.f["ri"].pose(ort=(0, 1.72, .60), dreh=20, schau=(1.1, .1, 1.1), lid=.2, mund=STRICH); f = W.f["oma"]; C_ = V(-.10, -1.25, 1.12); Z_ = V(-.36, -1.25, .92); H = mixv((.92, -.18, .74), (.50, -.60, .955), a); f.pose(ort=ZEU, dreh=-38, lehn=4 + 8 * a, schau=C_, kopf_zu=(*C_, .9), wut=1., lid=.12, mund=red(T, .052, .050), hand_r=H, form_r="zeigen", richt_r=(Z_ - H), flaeche_r=(0, 0, -1), ellbogen=(1., .2, -1.), hand_l=V(1.36, -.20, .78), stauch=atem(t)); W.R["gegen"].data.energy = 0; B.kamera(mixv((-.02, -1.18, 1.10), (.12, -1.02, 1.09), u), (.93, .05, 1.0), 38, 2)


def j02(W, t, u, T):
    """„Der kaut ja immer noch!“"""
    W.da("du", "gabi", "bernd", "sek1", "faden"); a = aus(von(t, 0, .35)); d = W.f["du"]; d.pose(ort=ANK, dreh=26, lid=.0, braue=.9, schau=(0, -1.1, 1.15), hand_l=V(-.90, -.22, .70), hand_r=V(-1.30, -.22, .70), **kau(t, tempo=2.7, stark=1.7)); P = d.mundpunkt(.012); D.faden(W.d["faden"], P, P + V(.012, -.03, -.12 - .02 * S(t * 6)), .004, .0075); K = d.kopfpunkt(0, -.1, 0)
    for k, o, dr in (("gabi", (-1.62, .92, .16), 30), ("bernd", (-.72, .98, .16), 2), ("sek1", (-1.17, 1.32, .30), 14)): W.f[k].pose(ort=o, dreh=dr, schau=K, kopf_zu=(*K, .5), lid=.0, braue=1. * a, mund=OFFEN if a > .4 else STRICH, hand_l=V(o[0] + .10, o[1] - .20, 1.05) if k != "sek1" else None, hand_r=V(o[0] - .10, o[1] - .20, 1.05) if k != "sek1" else None, hut="helm")
    W.R["gegen"].data.energy = 0; B.kamera(mixv((-.42, -1.16, 1.12), (-.52, -.98, 1.12), aus(u)), (-1.09, .25, 1.12), 40, -2)


def j03(W, t, u, T):
    """du schluckst"""
    W.da("du"); d = W.f["du"]; a = weich(von(t, .16, .62)); auf = von(t, .10, .20); d.pose(ort=ANK, dreh=12, lid=.0 + .85 * (S(von(t, .12, .55) * PI)), braue=.8, blick=(0, 0), kopf=(-7 * S(von(t, .1, .6) * PI), 0, 0), mund=dict(b=.030, o=0, k=-.004), backe=.95 * (1 - von(t, .10, .22)), kloss=(mix(-.125, -.200, a), S(von(t, .14, .60) * PI) ** 1.5), hand_l=V(-.90, -.22, .70), hand_r=V(-1.30, -.22, .70)); P = d.kopfpunkt(0, -.16, -.12); B.kamera(P + V(.13, -.86, .03), P + V(0, 0, -.02), 52, 0); W.R["gegen"].data.energy = 0


def j04(W, t, u, T):
    """Zwölf Jahre."""
    W.da("ri"); f = W.f["ri"]; h = 1 - abs(2 * von(t, .0, .26) - 1) if t < .26 else 0; f.pose(ort=(0, 1.70, .60), lehn=9, schau=(-.35, -.9, 1.0), kopf_zu=(-.25, -.9, 1.1, .8), wut=.9, lid=.22, mund=red(T, .056, .056), hand_r=V(-.24, 1.33, 1.17 + .28 * h), form_r="faust", richt_r=(.1, -.6, -.6), hand_l=V(.27, 1.36, 1.125), flaeche_l=(0, 0, -1), richt_l=(-.2, -1, 0)); s = S(t * 30) * math.exp(-6 * max(0, t - .24)) * 1.6 if t > .24 else 0
    for i, o in enumerate(W.R["schalen"]): o.rotation_euler = (0, math.radians(9 * S(t * 7 + i * PI) * math.exp(-1.2 * t)), 0)
    B.kamera(mixv((-.22, .02, 1.22), (-.18, .16, 1.24), aus(u)), (0, 1.62, 1.66), 34, s)


# ================================================================== Zelle
def z_ruhe(W, t, n=0, strich=5):
    Q.schneit(W.R["schnee"], t + 1)
    for i, o in enumerate(W.R["karten"]):
        for x in W.kinder(o): x.hide_render = i >= n
    for i, o in enumerate(W.R["strich"]): o.hide_render = i >= strich
    W.R["tag"].data.energy = 0; bpy.data.objects["z_L1"].data.energy = 46


def z01(W, t, u, T):
    """Zellennachbar: drei Banken"""
    W.da("du", "kn"); z_ruhe(W, t, 0, 1); a = feder(von(t, .12, 1.3), 1.8, 6); k = W.f["kn"]; k.pose(ort=(-.40, .48, 0), dreh=12, schau=W.f["du"].kopfpunkt() if t < .1 else (.2, -1.6, 1.3), lid=.26, braue=.3, mund=red(T, .062, .05, .012), hand_l=mixv((.10, .05, .75), (.04, -.02, 1.22), a), richt_l=(.05, -.05, 1), flaeche_l=(0, -1, 0), hand_r=V(-.92, .20, .62), form_r="faust", stauch=atem(t)); d = W.f["du"]; d.pose(ort=(.42, .36, 0), dreh=-14, schau=k.kopfpunkt(0, -.2, 0), kopf_zu=(*k.kopfpunkt(), .7), lid=.04, braue=.7, mund=SCHMOLL, hand_l=V(.50, .08, .66), hand_r=V(.33, .08, .66), form_l="faust", form_r="faust", richt_l=(-1, 0, 0), richt_r=(1, 0, 0), stauch=.985); B.kamera(mixv((.02, -2.05, 1.22), (.0, -1.85, 1.20), u), (-.03, .45, 1.03), 31)


def z02(W, t, u, T):
    """„Und du?“"""
    W.da("kn"); z_ruhe(W, t, 0, 1); a = aus(von(t, 0, .25)); k = W.f["kn"]; d = W.f["du"]; d.pose(ort=(.52, .40, 0), dreh=-20, schau=k.kopfpunkt(0, -.2, 0), kopf_zu=(*k.kopfpunkt(), .7), lid=.02, braue=.8, mund=STRICH, stauch=.97); k.pose(ort=(-.16, .46, 0), dreh=22, lehn=8 + 8 * a, schau=(.30, -.62, 1.20), kopf_zu=(.30, -.62, 1.22, .92), kopf=(0, 0, 7), lid=.12, braue=.6, mund=red(T, .055, .06), hand_l=V(.27, .02, .92), richt_l=(.2, -1, .15), form_l="zeigen", hand_r=V(-.70, .20, .62), form_r="faust"); B.kamera(mixv((.30, -.80, 1.17), (.27, -.68, 1.17), u), (-.05, .35, 1.17), 37, 2)


def z03(W, t, u, T):
    """„Falsches Pfännchen.“"""
    W.da("du", "kn"); z_ruhe(W, t, 0, 1); d = W.f["du"]; d.pose(ort=(.52, .40, 0), dreh=0, kopf=(9, 0, 4), blick=(-.4 + .3 * S(t * 3), -.75), lid=.24, braue=.9, wut=-1., mund=red(T, .032, .026, -.008, False), hand_l=V(.58, .13, .70), hand_r=V(.46, .13, .70), form_l="zeigen", form_r="zeigen", richt_l=(-1, -.1, .3), richt_r=(1, -.1, .3), stauch=.965); k = W.f["kn"]; e = von(t, .55, 1.); k.pose(ort=(-.24, .72, 0), dreh=24, schau=d.kopfpunkt(0, -.1, .05), kopf_zu=(*d.kopfpunkt(0, 0, .06), .8), lid=.0, braue=1., mund=OFFEN if e > .1 else STRICH, wut=-.5, pupille=1 - .35 * e); B.kamera(mixv((.44, -.82, 1.08), (.44, -.70, 1.08), u), (.40, .40, 1.10), 42)


def z04(W, t, u, T):
    """er will sofort in eine andere Zelle"""
    W.da("du", "kn"); z_ruhe(W, t, 0, 2); p = t * 5.2; a, b = abs(S(p * PI)), abs(S((p + .5) * PI)); k = W.f["kn"]; k.pose(ort=(.62, .06, 0), dreh=66, lehn=7, schau=(.6, -1.4, 1.2) if (t % 1.1) < .55 else (1.3, -.5, 1.4), kopf_zu=(.6, -1.4, 1.2, .62) if (t % 1.1) < .55 else (1.3, -.6, 1.4, .8), lid=.0, braue=1., wut=-.8, mund=red(T, .062, .07), hand_l=V(1.20 - .20 * a, .28, 1.24), hand_r=V(1.20 - .20 * b, -.18, 1.24), form_l="faust", form_r="faust", richt_l=(1, 0, .4), richt_r=(1, 0, .4)); d = W.f["du"]; d.pose(ort=(-.14, .66, 0), dreh=4, blick=(0, .0), lid=lid(t, .16), braue=.4, mund=SCHMOLL, kopf=(0, 0, -5), hand_l=V(-.06, .38, .66), hand_r=V(-.22, .38, .66), form_l="faust", form_r="faust", richt_l=(-1, 0, 0), richt_r=(1, 0, 0)); B.kamera(mixv((.72, -2.02, 1.26), (.78, -1.88, 1.25), u), mixv((.40, .32, 1.06), (.43, .30, 1.06), u), 30, .8 * S(p * 2 * PI) * .5)


def z05(W, t, u, T):
    """zwölf Jahre im Zeitraffer: Karte um Karte, der Bart wächst"""
    n = min(11, int(u * 12.5)); alt = u > .42; W.da("alt" if alt else "du", "karten"); z_ruhe(W, t, n, 2 + int(u * 28)); p = (t * 4.4) % 1.; W.R["tag"].data.energy = 34 * max(0, S(p * 2 * PI)); bpy.data.objects["z_L1"].data.energy = 46 * (.55 + .45 * max(0, S(p * 2 * PI))); f = W.f["alt" if alt else "du"]; f.pose(ort=(-.55, .62, -.05), kopf=(0 + 3 * S(t * 9), 0, 4 * S(t * 7)), blick=(.0, .1), lid=.24 + .1 * S(t * 8), braue=.1, mund=SCHMOLL, stauch=.98 + .02 * S(t * 9)); B.kamera(mixv((-.10, -1.35, 1.58), (-.12, -1.18, 1.62), u), (-.44, 1.0, 1.66), 30)


def z06(W, t, u, T):
    """jedes Silvester eine Karte: Hoffnung mit Partyhut"""
    W.da("alt", "umschlag", "karten"); z_ruhe(W, t, 8, 24); f = W.f["alt"]; H = V(.02, .0, .90 + .015 * S(t * 9)); setz(W.d["umschlag"], H + V(0, -.01, .02), 0, -12, 3 * S(t * 11)); f.pose(ort=(.02, .42, 0), schau=H + V(0, 0, .05), kopf=(10, 0, 3 * S(t * 4)), lid=.0, braue=1., mund=LAECHELN, hand_l=H + V(.125, .02, -.01), hand_r=H + V(-.125, .02, -.01), form_l="faust", form_r="faust", richt_l=(-.4, -1, .2), richt_r=(.4, -1, .2), hut="party", pupille=1.12); B.kamera(mixv((.10, -1.02, 1.20), (.06, -.90, 1.18), u), (.03, .42, 1.12), 38)


def z07(W, t, u, T):
    """er klappt sie auf (Rückseite), das Lächeln fällt"""
    W.da("alt", "karte", "karten"); z_ruhe(W, t, 8, 24); f = W.f["alt"]; a = weich(von(t, .3, 1.0)); H = V(.02, .08, .84); M = setz(W.d["karte"], H + V(0, 0, .03), 180, 14); f.pose(ort=(.02, .42, 0), schau=M @ V(0, 0, 0) + V(.05 * S(t * 9), 0, 0), kopf=(12, 0, 0), lid=.10 + .12 * a, braue=1. - .5 * a, wut=-.9 * a, mund=dict(b=.050 - .012 * a, o=.0, k=.024 - .044 * a, z=-.115), hand_l=H + V(.145, .03, .0), hand_r=H + V(-.145, .03, .0), form_l="faust", form_r="faust", richt_l=(-.4, -1, .2), richt_r=(.4, -1, .2), hut="party"); B.kamera(mixv((-.10, -.92, 1.16), (-.06, -.78, 1.15), u), (.02, .42, 1.09), 40)


def z08(W, t, u, T):
    """WARUM?"""
    W.da("karte", "alt"); z_ruhe(W, t, 8, 24); H = V(.0, .0, 1.05); a = aus(von(t, 0, .22)); setz(W.d["karte"], H, 0, -4, -3 + 1.5 * S(t * 3)); f = W.f["alt"]; f.pose(ort=(.0, -.55, -.13), dreh=180, hand_l=H + V(-.158, -.030, -.182), hand_r=H + V(.158, -.030, -.182), form_l="faust", form_r="faust", richt_l=(.30, .45, 1), richt_r=(-.30, .45, 1), hut="party"); f.zeig(True); f.kopf.location = (0, 0, -9); B.kamera(mixv((0, -1.05, 1.09), (0, -.80, 1.07), a), (0, .0, 1.05), 40, 2)


# ================================================================== Gefängnistor
def t_grund(W, t, gegen=False, auf=1.):
    R = W.R; Q.schneit(R["schnee"], t + 2)
    for s, h in R["tuer"]: h.rotation_euler = (0, 0, s * 1.45 * auf)
    R["hoflicht"].data.energy = 60 * auf; bpy.data.objects["t_L8"].data.energy = 0; R["gegen"].data.energy, R["gegen2"].data.energy = (60, 34) if gegen else (0, 0); bpy.data.objects["t_L1"].data.energy = 22 if gegen else 80; bpy.data.objects["t_L2"].data.energy = 14 if gegen else 40
    for h in W.hauben: h.scale = (.01,) * 3
    for i, (s, h, c) in enumerate(R["winker"]): h.rotation_euler = (0, s * (.30 * S(t * 9.5 + i * 1.7) - .10), .10 * S(t * 4.1 + i)); c.data.vertices.foreach_set("co", Q.tuch(-s, t, i).astype(np.float32).ravel()); c.data.update()      # Arme winken zum Abschied


def rauch(W, P, t, g=1.):
    for i, o in enumerate(W.d["rauch"]): p = (t * .55 + i / 9) % 1.; o.location = Vector(P) + V(.05 * S(i * 2.1 + p * 4), .02 * S(i), .02 + .34 * p); o.scale = (g * (.35 + 1.3 * p) * (1 - ein(p, 4)) + .01,) * 3


def t01(W, t, u, T):
    """das Tor geht auf"""
    W.da("alt", "sack"); a = aus(von(t, .05, .75), 2); t_grund(W, t, auf=a); bpy.data.objects["t_L8"].data.energy = 34 * a; f = W.f["alt"]; y = mix(2.35, 1.55, weich(von(t, .25, 1.6))); H = V(.26, y - .02, .56); gehen(f, 0, y, t, tempo=1.1, schau=(0, -2, 1.2), lid=.5 - .4 * a, braue=.5, mund=STRICH, hand_l=H, form_l="faust", richt_l=(0, 0, -1), hand_r=V(-.12, y - .24, 1.18) if t < 1.0 else None, richt_r=(1, -.2, .3), flaeche_r=(0, -1, 0)); setz(W.d["sack"], H + V(0, 0, -.21)); B.kamera(mixv((0, -1.35, 1.12), (0, -1.05, 1.12), u), (0, 1.7, 1.20), 32)


def bernd_steht(W, t, T, ort=(-.22, -.75, 0), **w):
    f = W.f["be"]; w.setdefault("schau", (0, 1.2, 1.2)); f.pose(ort=ort, dreh=180, hut="muetze", stauch=atem(t), **w); return f


def t02(W, t, u, T):
    """draußen steht Bernd mit dem Grill"""
    W.da("be", "tisch", "rauch"); t_grund(W, t, True); W.d["tisch"].matrix_world = Matrix.Translation((.56, -.80, 0)) @ Matrix.Rotation(PI, 4, "Z"); bernd_steht(W, t, T, (-.16, -.88, 0), lid=lid(t, .2), braue=.4, wut=-.6, mund=dict(b=.05, o=0, k=.016), hand_r=V(.14, -.66, .62), hand_l=V(-.48, -.72, .55)); B.rohr_neu(W.R["kabel"], [(.86 + .9 * q + .05 * S(q * 9), -.95 - 2.6 * q, .035 + .02 * S(q * 14)) for q in np.linspace(0, 1, 24)], .012, 8); rauch(W, (.56, -.80, .80), t, 1.6); B.kamera(mixv((.12, 1.30, 1.22), (.14, 1.0, 1.18), weich(u)), (.17, -.9, .98), 31)


def traenen(W, f, t, n=2, x=.085):
    for i, o in enumerate(W.d["traene"]):
        p = (t * .7 + i * .27) % 1.; s = -1 if i % 2 else 1; o.location = f.kopfpunkt(s * (x + .012 * S(i)), -.168 + .03 * p, .00 - .16 * p); o.scale = (1, .7, 1.4) if i < n else (.01,) * 3


def t03(W, t, u, T):
    """„Ich hab dir eins warm gehalten.“"""
    W.da("be", "pfs", "traene", "rauch", "tisch"); t_grund(W, t, True); W.d["tisch"].matrix_world = Matrix.Translation((.62, -.95, 0)) @ Matrix.Rotation(PI, 4, "Z"); a = aus(von(t, .05, .5)); M = setz(W.d["pfs"], mixv((-.02, -.60, .80), (.02, -.36, .90), a), 90 + 0, 0, 0); M = Matrix.Translation(mixv((-.05, -.62, .80), (-.03, -.36, .885), a)) @ Matrix.Rotation(math.radians(-16), 4, "X") @ Matrix.Rotation(math.radians(90), 4, "Z"); W.d["pfs"].matrix_world = M; h, r = griff(M)
    f = bernd_steht(W, t, T, (-.10, -.88, 0), lid=.16, braue=.8, wut=-1., mund=red(T, .046, .030, -.010), hand_r=h, form_r="faust", richt_r=r, flaeche_r=(0, 0, 1), hand_l=V(-.30, -.55, .74), kopf=(2, 0, 4 + 1.5 * S(t * 21))); traenen(W, f, t, 1); rauch(W, M @ V(0, 0, .02), t, .7); B.kamera(mixv((.03, .72, 1.16), (.02, .56, 1.15), u), (-.05, -.80, 1.06), 41)


def t04(W, t, u, T):
    """„Seit zwölf Jahren.“"""
    W.da("be", "traene"); t_grund(W, t, True); f = bernd_steht(W, t, T, (-.10, -.88, 0), lid=.10, braue=.9, wut=-1., mund=red(T, .042, .026, -.014), kopf=(-2, 0, 3 + 2 * S(t * 24)), pupille=1.15); traenen(W, f, t + .3, 4); B.kamera(mixv((-.02, .16, 1.28), (-.03, .04, 1.27), u), (-.10, -.80, 1.24), 52)


def t05(W, t, u, T):
    """komplett schwarz"""
    W.da("alt", "pfs", "rauch"); t_grund(W, t); M = Matrix.Translation((.0, .20, .92)) @ Matrix.Rotation(math.radians(34), 4, "X") @ Matrix.Rotation(math.radians(-90), 4, "Z"); W.d["pfs"].matrix_world = M; h, r = griff(M); f = W.f["alt"]; P = M @ V(0, 0, .02); f.pose(ort=(0, .72, 0), schau=P, kopf=(9, 0, 0), lid=.02, braue=1., mund=STRICH, hand_r=h, form_r="faust", richt_r=r, flaeche_r=(0, 0, 1), hand_l=V(.17, .24, .88), richt_l=(-1, 0, 0), form_l="faust"); rauch(W, P, t, .8); z = aus(von(t, .0, .55)); B.kamera(mixv((.02, -.62, 1.28), (.02, -.42, 1.24), z), mixv((0, .42, 1.02), (0, .28, .97), z), mix(40, 48, z))


def t06(W, t, u, T):
    """du isst es trotzdem"""
    W.da("alt", "pfs", "traene", "brotkrumen"); t_grund(W, t); a = weich(von(t, 0, .30)); k = t > .42; M = Matrix.Translation(mixv((.0, .30, .90), (.0, .385, .985), a - .55 * von(t, .55, .85))) @ Matrix.Rotation(math.radians(20 + 14 * a), 4, "X") @ Matrix.Rotation(math.radians(-90), 4, "Z"); W.d["pfs"].matrix_world = M; h, r = griff(M); f = W.f["alt"]; w = kau(t, s=.62, tempo=2.6, stark=1.6) if k else dict(mund=dict(b=.05, o=.052 * a, zahn=True, z=-.12)); f.pose(ort=(0, .72, 0), lid=.55 if k else .1, braue=.7, wut=-1., kopf=(4 + 4 * S(t * 9) * k, 0, 0), blick=(0, 0), hand_r=h, form_r="faust", richt_r=r, flaeche_r=(0, 0, 1), hand_l=V(.24, .46, .70), **w); traenen(W, f, t, 4 if k else 0); P = f.mundpunkt(z=-.15)
    for i, o in enumerate(W.d["brotkrumen"]): d = max(0, t - .42 - .02 * (i % 5)); o.location = P + V((-1) ** i * .03 * (1 + i % 3) * (.4 + 3 * d), -.03 - .25 * d * (1 + i % 2), .02 - 2.2 * d * d + .25 * d * (i % 3)); o.hide_render = d <= 0 or d > .55
    B.kamera(mixv((.05, -.46, 1.14), (.04, -.34, 1.13), u), (0, .62, 1.07), 42)


def t07(W, t, u, T):
    """elf Minuten Umarmung: der Schnee türmt sich"""
    W.da("alt", "be", "tisch"); t_grund(W, t * 3.2); W.d["tisch"].matrix_world = Matrix.Translation((.95, .55, 0)); a, b = W.f["alt"], W.f["be"]; w = 2.5 * S(t * 3.2); y = .30
    a.pose(ort=(-.21, y - .05, 0), dreh=66, lehn=9, seit=w, kopf=(4, -46, -13 + w), lid=.88, braue=.6, wut=-.7, mund=dict(b=.05, o=0, k=.018), hand_l=V(.25, y + .20, .90), hand_r=V(.27, y - .20, .78), richt_l=(1, 0, 0), richt_r=(1, .1, .1), flaeche_l=(0, -1, 0), flaeche_r=(0, 1, 0)); b.pose(ort=(.27, y + .05, 0), dreh=-68, lehn=9, seit=-w, kopf=(8, 44, 11 - w), lid=.88, braue=.6, wut=-.7, mund=dict(b=.05, o=0, k=.018), hand_l=V(-.30, y - .19, .82), hand_r=V(-.28, y + .20, .84), richt_l=(-1, .1, 0), richt_r=(-1, 0, 0), flaeche_l=(0, 1, 0), flaeche_r=(0, -1, 0), hut="muetze"); g = von(t, .15, 1.75)
    for h, k in zip(W.hauben, (1., 1.05)): h.scale = (max(.01, k * min(1, .35 + g)) if g > 0 else .01, max(.01, k * min(1, .35 + g)) if g > 0 else .01, max(.01, .25 + 1.9 * g) if g > 0 else .01)
    w = mix(-.30, .30, u); B.kamera((S(w) * 1.75, y - math.cos(w) * 1.75, 1.14), (.03, y, 1.02), 38)


# ================================================================== Finale
def f_sitzt(W, k, t, **w): return sitzt(W, k, t, FPL, **w)


def konfetti(W, t, an=True):
    for o, p, r, v in W.konf: o.hide_render = not an; z = 1.72 + (p.z - 1.72 - t * v) % 1.05 - .75 * 0; o.location = V(p.x + .06 * S(t * 2 + p.y * 9), p.y, p.z - (t * v) % 1.5); o.rotation_euler = tuple(r * t)


def raketen(W, t, an=True):
    for i, (a, d) in enumerate(((0., .95), (.22, .9), (.45, 1.), (.62, .85), (.12, .9))): p = (t * 1.05 + a) % 1.25; Q.funkt(W.R["feuer"], i, p / d if an and p < d else None)
    W.R["fenster"].data.energy = 11 + (30 * max(0, S(t * 13)) if an else 0)


HUT = dict(du="party", ri="party", be="party", kn="party", oma="party", gabi="party", sek1="helm", sek2="helm")


def runde(W, t, T, blick=(0, .3, .85), jubel=0., ohne=(), **alle):
    for k in ("du", "ri", "be", "kn", "oma"):
        if k in ohne: continue
        f_sitzt(W, k, t, schau=blick, kopf_zu=(*blick, .45), lid=lid(t, .14, len(k) + ord(k[0]) % 7), braue=.4, mund=LACH if (ord(k[0]) + int(t * 2)) % 3 else LAECHELN, kopf=(0, 0, 4 * S(t * 4 + ord(k[0]))), hut=HUT[k], **alle)
    for k, x in (("sek1", -.34), ("sek2", .38)):
        if k not in ohne: W.f[k].pose(ort=(x, 1.80, .34), schau=blick, kopf_zu=(*blick, .3), lid=.14, braue=.4, mund=LACH, hut="helm", kopf=(0, 0, 4 * S(t * 4 + x * 9)))


def f01(W, t, u, T):
    """alle wieder an einem Tisch"""
    W.da("du", "ri", "be", "kn", "oma", "sek1", "sek2", "wk1", "wk2", "konf"); dimm(W, 1.); runde(W, t, T, ohne=("kn", "oma")); konfetti(W, t); raketen(W, t, False); a = .03 * S(t * 7)
    for k, l, s in (("kn", "wk1", -1), ("oma", "wk2", 1)): o = V(*FPL[k][0]); H = o + V(-s * .20, -.16, 1.02 + a * s); f_sitzt(W, k, t, schau=(0, -1.5, 1.2), kopf_zu=(0, -1.5, 1.2, .6), lid=.12, mund=LACH, hut="party", **({"hand_l": H, "form_l": "faust", "richt_l": (0, 0, 1)} if s < 0 else {"hand_r": H, "form_r": "faust", "richt_r": (0, 0, 1)})); setz(W.d[l], H + V(0, -.02, .03), t * 200, 0, 8 * S(t * 7))
    B.kamera(mixv((0, -2.35, 1.56), (0, -1.75, 1.42), weich(u)), (0, .95, 1.06), 30)


def f02(W, t, u, T):
    """Oma"""
    W.da("oma", "be", "troete", "konf"); dimm(W, 1.); konfetti(W, t); f_sitzt(W, "be", t, lid=.2, mund=LACH, hut="party"); o = W.f["oma"]; o.pose(ort=FPL["oma"][0], dreh=-34, schau=(.2, -.9, 1.1), lid=.12, braue=.7, mund=dict(b=.022, o=.01), backe=.6, kopf=(-3, -44, 5 * S(t * 8)), hut="party", hand_l=V(1.1, .1, .72)); p = o.mundpunkt(); k = aus(von(t, .05, .22)) * (.75 + .25 * S(t * 26)); q = o.K.to_3x3(); M = Matrix.Translation(p) @ q.normalized().to_4x4(); W.d["troete"].matrix_world = M @ Matrix.Diagonal((1.5, max(.2, 1.8 * k), 1.5, 1)); B.kamera(mixv((.40, -.72, 1.04), (.44, -.62, 1.04), u), (.96, .40, .98), 41, 3)


def f03(W, t, u, T):
    """das SEK"""
    W.da("sek1", "sek2", "konf"); dimm(W, 1.); konfetti(W, t + 1); h = .05 * abs(S(t * 9))
    for k, x, s in (("sek1", -.245, -1), ("sek2", .245, 1)): W.f[k].pose(ort=(x, 1.62, .25), dreh=-s * 10, seit=s * 5 * S(t * 7), schau=(0, 0, 1.4), lid=.12, braue=.6, mund=LACH, kopf=(0, 0, s * 7 * S(t * 7)), hut="helm", **({"hand_r": V(x - .26, 1.36, 1.40 + h), "richt_r": (0, 0, 1), "form_r": "faust", "hand_l": V(x + .14, 1.36, 1.0)} if s < 0 else {"hand_l": V(x + .26, 1.36, 1.40 + h), "richt_l": (0, 0, 1), "form_l": "faust", "hand_r": V(x - .14, 1.36, 1.0)}))
    B.kamera(mixv((0, -.16, 1.38), (0, -.04, 1.38), u), (0, 1.6, 1.40), 34, -3)


def f04(W, t, u, T):
    """der Bankräuber"""
    W.da("kn", "ri", "pfk", "konf"); dimm(W, 1.); konfetti(W, t + 2); f_sitzt(W, "ri", t, lid=.2, mund=LAECHELN, hut="party"); H = V(-.72, .02, .90 + .02 * S(t * 7)); M = setz(W.d["pfk"], H, 60, 18); h, r = griff(M); f = W.f["kn"]; f.pose(ort=FPL["kn"][0], dreh=34, schau=(-.2, -.9, 1.2), lid=.16, braue=.6, mund=LACH, kopf=(2, 0, 5 * S(t * 7)), hut="party", hand_l=h, form_l="faust", richt_l=r, hand_r=V(-1.42, .05, .72)); B.kamera(mixv((-.36, -.92, 1.16), (-.40, -.80, 1.16), u), (-1.03, .42, 1.12), 40, 3)


def f05(W, t, u, T):
    """sogar die Richterin"""
    W.da("ri", "du", "gabel_o", "konf"); dimm(W, 1.); konfetti(W, t + 3); f_sitzt(W, "du", t, lid=.14, mund=LACH, hut="party"); H = V(-.50, .92, .93 + .01 * S(t * 8)); f_sitzt(W, "ri", t, schau=(-.2, -.4, 1.1), kopf_zu=(-.2, -.4, 1.1, .7), lid=.16, braue=.6, mund=LAECHELN, kopf=(0, 0, 4 * S(t * 6)), hut="party", hand_l=H, form_l="faust", richt_l=(.1, -.3, 1)); setz(W.d["gabel_o"], H + V(.0, -.03, .10), 0, 78); B.kamera(mixv((-.26, -.24, 1.12), (-.30, -.14, 1.11), u), (-.60, 1.08, 1.02), 40, -3)


def zaehl(W, t, u, T, wer, cam, ziel, mm, roll, laut_=True):
    W.da(*wer, "konf"); dimm(W, 1.); konfetti(W, t + 4); h = abs(S(t * 8))
    for k in wer:
        if k.startswith("sek"): x = -.34 if k == "sek1" else .38; W.f[k].pose(ort=(x, 1.80, .34 + .03 * h), schau=(0, -1, 1.5), lid=.05, braue=.9, mund=red(T, .062, .066), hut="helm"); continue
        o = V(*FPL[k][0]); f_sitzt(W, k, t, ort=o + V(0, 0, .02 * h), schau=(0, -1.2, 1.5), kopf_zu=(0, -1.2, 1.5, .6), lid=.05, braue=.9, mund=red(T, .062, .066), hut="party", hand_l=o + V(.27 + (.16 if k == "kn" else 0), -.10, 1.24 + .05 * h + (.16 if k == "kn" else 0)), hand_r=o + V(-.27 - (.10 if k == "kn" else 0), -.10, 1.24 + .05 * h + (.16 if k == "kn" else 0)), form_l="faust", form_r="faust", richt_l=(0, 0, 1), richt_r=(0, 0, 1))
    B.kamera(cam, ziel, mm, roll)


def f06(W, t, u, T): raketen(W, t, False); zaehl(W, t, u, T, ("du", "ri", "be", "sek1", "sek2"), mixv((0, -.95, 1.12), (0, -.80, 1.14), u), (0, 1.25, 1.22), 31, 0)
def f07(W, t, u, T): zaehl(W, t, u, T, ("be",), mixv((.40, -.02, 1.16), (.44, .10, 1.17), aus(u)), (.72, 1.15, 1.24), 38, 4)
def f08(W, t, u, T): zaehl(W, t, u, T, ("kn",), mixv((-.42, -.70, 1.20), (-.46, -.60, 1.20), aus(u)), (-1.06, .42, 1.24), 38, -4)
def f09(W, t, u, T): raketen(W, t + .1); zaehl(W, t, u, T, ("du", "ri", "be", "sek1", "sek2"), mixv((0, -1.0, 1.10), (0, -1.15, 1.16), aus(u)), (0, 1.3, 1.36), 31, 0)


def f10(W, t, u, T):
    """du ziehst dein Pfännchen raus"""
    W.da("du", "pf2", "konf"); W.schild("pf", False); dimm(W, 1.); raketen(W, t + .6); konfetti(W, t + 5); a = weich(von(t, .12, .85)); M = setz(W.d["pf2"], mixv((-.075, .43, .675), (-.03, .82, .80), a), 180, -10 * a); h, r = griff(M); K = M @ V(0, 0, .02); f_sitzt(W, "du", t, schau=K, kopf=(12, 0, 0), lehn=8 * (1 - a), lid=.05, braue=.9, mund=LACH, hut="party", hand_r=h, form_r="faust", richt_r=(0, -1, -.1)); B.kamera(mixv((.02, -.42, 1.22), (.02, -.30, 1.24), u), mixv((-.03, .72, .84), (-.02, 1.0, .95), a), 40)


def f11(W, t, u, T):
    """und beißt rein"""
    W.da("du", "pf", "faden", "be"); W.schild("pf", False); dimm(W, 1.); raketen(W, t + 1.2); a = aus(von(t, 0, .26)); M, h = essen(W, t, mixv((-.02, .99, .87), (-.03, 1.08, .965), a - aus(von(t, .34, .60))), 26); f_sitzt(W, "be", t, lid=.2, schau=(0, 1.2, 1.1), mund=LAECHELN, hut="party"); k = t > .36; w = kau(t, tempo=2.4) if k else dict(mund=dict(b=.05, o=.05 * a, zahn=True, z=-.12)); d = f_sitzt(W, "du", t, lid=.55 if k else .10, braue=.6, kopf=(2, 0, 3 * S(t * 5)), hut="party", **w, **h); D.faden(W.d["faden"], d.mundpunkt(), M @ V(0, .01, .015), .02 + .015 * k, .0078, k); B.kamera(mixv((0, -.08, 1.10), (0, .06, 1.10), u), (0, 1.2, 1.05), 42)


def f12(W, t, u, T):
    """die Richterin legt die Gabel hin – wie Oma am Anfang"""
    W.da("du", "ri", "gabel_o"); dimm(W, 1 - .15 * u); raketen(W, t, False); f_sitzt(W, "du", t, lid=.05, braue=.8, hut="party", **kau(t)); K = V(.35, .10, 1.10); a = weich(von(t, .35, 1.05)); H = mixv((-.50, .92, .88), (-.50, .90, .690), a); f_sitzt(W, "ri", t, schau=K, kopf_zu=(*K, .75), kopf=(6, 0, 0), lid=.30, wut=.75 * weich(von(t, .1, .4)), mund=STRICH, hut="party", hand_l=H, form_l="faust", richt_l=(.1, -1, -.15), lehn=3); setz(W.d["gabel_o"], H + V(.012, -.075, -.018 + .012 * (1 - a)), 180, 26 * (1 - a)); B.kamera(mixv((-.28, -.24, 1.11), (-.34, -.02, 1.09), weich(u)), (-.60, 1.05, .98), 41)


def f13(W, t, u, T):
    """Reißzoom aufs Schild: RICHTERIN – und zurück zum Anfang"""
    W.da("du", "ri", "be", "pf", "faden"); W.schild("pf", True); dimm(W, .85); raketen(W, t, False); M, h = essen(W, t, (-.03, .98, .87)); P = M @ V(.02, -.105, -.004); du = f_sitzt(W, "du", t, lid=.0, braue=1., mund=dict(b=.034, o=.012, k=-.004, z=-.117), backe=.95, schau=P, kopf_zu=(*P, .5), hut="party", **h); D.faden(W.d["faden"], du.mundpunkt(), M @ V(.0, .01, .015), .030); K = du.kopfpunkt(0, -.17, .03)
    for k in ("ri", "be"): f_sitzt(W, k, t, schau=K, kopf_zu=(*K, .8), wut=.8, mund=STRICH, lid=.25, hut="party")
    z = aus(von(t, 0, .30), 3); B.kamera(mixv((0, -.50, 1.10), P + V(.01, -.50, .06), z), mixv((0, 1.2, 1.0), P + V(.0, 0, .010), z), mix(34, 54, z), -2 * z)


# ================================================================== Drehplan: (Einstellung, Welt, Zeile, ab Wort, Versatz in s)
