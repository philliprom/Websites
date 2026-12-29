"""Kulissen für WO WIRST DU GEBOREN: Hof mit Wäscheleine, Bauernstube, Schreibtisch mit Globus und Buch, Himmel über dem Dorf, Wohnung von heute.
x nach rechts, −y zum Zuschauer, z nach oben, Maße in Metern."""
import math

import bpy
import numpy as np
from mathutils import Euler, Matrix, Vector
from mathutils.bvhtree import BVHTree

import bau as B
import figuren as FG
import malen
import mensch as M
import skelett as SK
from bau import bogen, dreh, ell, kap, kas, kasten, knete, kugel, licht_mat, mat, nur, ring, rohr, weg, zus, zyl
from bauteile import T, Welt, fenster, flackern, holz, kerze, stuhl, tafel, teller, topf, tx, uvplan, vorhang, zeig

HIMMEL = 298; ROT = "#c81a16"; V = Vector
def rot(*g): return Euler([math.radians(a) for a in g]).to_matrix().to_4x4()
def schneemat(): return mat("#e9ecf2", .9, .25, 9)


# ------------------------------------------------------------------ Wäsche
def stoffmat(farbe="#f3f1ec", durch=.45):
    """weißes Leinen: lässt Licht von hinten durch, so fallen Schatten von der anderen Seite darauf"""
    k = f"leinen_{farbe}_{durch}"; m = bpy.data.materials.get(k)
    if m: return m
    m = bpy.data.materials.new(k); m.use_nodes = True; N, L = m.node_tree.nodes, m.node_tree.links; N.clear(); o = N.new("ShaderNodeOutputMaterial"); d = N.new("ShaderNodeBsdfDiffuse"); t = N.new("ShaderNodeBsdfTranslucent"); x = N.new("ShaderNodeMixShader"); x.inputs[0].default_value = durch
    for q in (d, t): q.inputs["Color"].default_value = (*B.rgb(farbe), 1)
    L.new(d.outputs[0], x.inputs[1]); L.new(t.outputs[0], x.inputs[2]); L.new(x.outputs[0], o.inputs["Surface"]); return m


def fleckmat():
    """wie Leinen, aber mit gemalten dunklen Stellen aus dem Farbkanal „farbe“"""
    m = stoffmat("#f3f1eb", .25); N, L = m.node_tree.nodes, m.node_tree.links; a = N.new("ShaderNodeAttribute"); a.attribute_name = "farbe"
    for q in N:
        if q.bl_idname in ("ShaderNodeBsdfDiffuse", "ShaderNodeBsdfTranslucent"): L.new(a.outputs["Color"], q.inputs["Color"])
    return m


class Laken:
    """Tuch an zwei Klammern: wellt sich im Wind, hängt starr und gebügelt oder spannt sich über einen Gegenstand dahinter"""
    def __init__(s, name, b, h, nx=72, ny=64, m=None, nr=60):
        s.b, s.h, s.nx, s.ny = b, h, nx, ny; s.u, s.v = np.meshgrid(np.linspace(0, 1, nx), np.linspace(0, 1, ny)); Q = [(j * nx + i, (j + 1) * nx + i, (j + 1) * nx + i + 1, j * nx + i + 1) for j in range(ny - 1) for i in range(nx - 1)]; s.o = B.objekt(name, np.zeros((nx * ny, 3)), Q, m or stoffmat()); s.o.pass_index = nr
        d = s.o.modifiers.new("saum", "SOLIDIFY"); d.thickness = .004; s.druck = None
    def setze(s, X, Y, Z): s.o.data.vertices.foreach_set("co", np.stack([X, Y, Z], -1).astype(np.float32).ravel()); s.o.data.update()
    def haengt(s, ort, T, wind=1., sack=.12, falten=1., gebuegelt=0., dreh=0.):
        """ort = Mitte der Oberkante"""
        u, v = s.u, s.v; x0, y0, z0 = ort; q = 2 * u - 1; a = (.012 + .105 * v ** 1.25) * wind; y = a * (np.sin(6.28 * (1.05 * u - .85 * v) - 3.3 * T) + .55 * np.sin(6.28 * (2.2 * u + 1.35 * v) - 5.1 * T + 1)) - .05 * wind * v; y += falten * .017 * np.sin(6.28 * 6.5 * u + 1.6 * np.sin(3 * v + T * .8 * min(1, wind))) * (1 - .55 * v) * (1 - np.abs(q) ** 6)
        x = x0 + q * s.b / 2 + .03 * wind * v * np.sin(2.2 * T + 5 * v) - .018 * falten * q * v; z = z0 - s.h * v - sack * (1 - q ** 2) * (1 - .25 * v) + .02 * wind * v * np.sin(6.28 * u - 3.3 * T)
        if gebuegelt:                                                            # scharfe Bügelfalten: Raster aus vier mal drei Feldern
            for k in (.25, .5, .75): y -= gebuegelt * .011 * np.exp(-np.abs(u - k) / .010) * (1 if k == .5 else -1)
            for k in (1 / 3, 2 / 3): y -= gebuegelt * .011 * np.exp(-np.abs(v - k) / .009) * (1 if k < .5 else -1)
        c, d = math.cos(math.radians(dreh)), math.sin(math.radians(dreh)); X, Y = x - x0, y; s.setze(x0 + X * c - Y * d, y0 + X * d + Y * c, z)
    def spannt(s, ort, hinter, T, wind=.3, n=170, falten=.8):
        """zieht das Tuch über eine Höhenkarte (y-Werte der Vorderseite relativ zur Ebene, nach −y gewölbt)"""
        x0, y0, z0 = ort; u, v = s.u, s.v; Y0 = (.008 + .03 * v) * wind * np.sin(6.28 * (1.05 * u - .85 * v) - 3.3 * T) + falten * .010 * np.sin(6.28 * 7 * u + 1.6 * np.sin(3 * v)) * (1 - .5 * v); Y = np.minimum(Y0, hinter)
        for _ in range(n): Z = Y.copy(); Z[1:-1, 1:-1] = .25 * (Y[:-2, 1:-1] + Y[2:, 1:-1] + Y[1:-1, :-2] + Y[1:-1, 2:]); Z[:, 0], Z[:, -1], Z[-1] = Z[:, 1], Z[:, -2], Z[-2]; Z[0] = Y0[0]; Y = np.minimum(Z * .985 + .015 * Y0, hinter)
        s.setze(x0 + (2 * u - 1) * s.b / 2, y0 + Y, z0 - s.h * v - .10 * (1 - (2 * u - 1) ** 2) * (1 - v)); return Y


def klammer(name, eltern=None, gr=1.35):
    """rote Holzklammer: Maul an der Leine, Schenkel nach oben gespreizt, Drahtfeder in der Mitte; Ursprung an der Leine"""
    g = B.leer(name, (0, 0, 0), eltern); r = mat(ROT, .55, .2, 40)
    for x in (-1, 1):
        f = weg(.0015, zus(.003, kas((x * .0085, 0, -.006), (.0060, .0085, .020), .003, (0, x * 3, 0)), kas((x * .0125, 0, .036), (.0058, .0085, .030), .003, (0, x * 13, 0))), kap((x * .001, -.03, -.004), (x * .001, .03, -.004), .0050), kap((x * .0205, -.03, .018), (x * .0205, .03, .018), .0050)); knete(f"{name}_{x}", f, r, .0016, g).pass_index = 70 + (x > 0)
    dr = mat("#8a8a90", .4, 0); [setattr(rohr(f"{name}_feder{i}", [(-.017, -.0100, .016 + .004 * i), (0, -.0125, .019 + .002 * i), (.017, -.0100, .016 + .004 * i)], .0017, dr, g, 6), "pass_index", 72) for i in range(2)]; dreh(name + "_ring", [(.0045 + .0018 * math.cos(w), .0018 * math.sin(w)) for w in np.linspace(0, 2 * math.pi, 9)], dr, (0, -.0112, .020), g, (90, 0, 0), 18, False).pass_index = 72; g.scale = (gr,) * 3; return g


# ------------------------------------------------------------------ der Anführer der Wilden Jagd
def jaeger(name, eltern=None, ort=(0, 0, 0), arme=False, nr=240, dick=1.):
    """Schädel unter der Kapuze, Hirschgeweih, weiter Umhang; mit arme=True erhobene Krallenhände (für Schatten). Ursprung = Mitte des Schädels"""
    a = B.leer(name, ort, eltern); s, k, li = SK.schaedel(name + "_s", a, SK.bein("#d8d2bc"), "#ff1a08", nr); ka = mat("#1c1b20", .95, .6, 10); hu = zus(.05, ell((0, .055, .040), (.178, .175, .205)), ell((0, .06, -.20), (.20, .15, .14))); of = zus(.03, ell((0, -.12, .0), (.118, .20, .150)), ell((0, -.13, -.10), (.100, .20, .10))); knete(name + "_kap", weg(.012, hu, of), ka, .0065, a).pass_index = nr + 6; knete(name + "_kr", nur(weg(.004, B.F(lambda p: hu.f(p) - .010, hu.lo - .01, hu.hi + .01), of), B.F(lambda p: of.f(p) - .020, of.lo - .02, of.hi + .02)), mat("#3a383e", .95, .5, 10), .005, a).pass_index = nr + 7; knete(name + "_um", zus(.08, ell((0, .10, -.42), (.36, .20, .20)), kap((-.30, .10, -.45), (-.55, .16, -.95), .16, .26), kap((.30, .10, -.45), (.55, .16, -.95), .16, .26), ell((0, .08, -.85), (.45, .24, .45))), ka, .016, a).pass_index = nr + 8
    ge = mat("#b8ac90", .7, .4, 30); T_ = []
    for x in (-1, 1): St = [(x * .085, .04, .19), (x * .17, .08, .31), (x * .24, .10, .46), (x * .22, .08, .62), (x * .15, .05, .74)]; o = knete(f"{name}_g{x}", zus(.012, *[kap(p, q, r1, r2) for p, q, r1, r2 in zip(St, St[1:], *(np.array(r_) * dick for r_ in ((.022, .020, .017, .013), (.020, .017, .013, .006))))], kap(St[1], (x * .33, .0, .39), .014 * dick, .005 * dick), kap(St[2], (x * .41, .06, .60), .014 * dick, .005 * dick), kap(St[3], (x * .36, .03, .80), .011 * dick, .004 * dick), kap(St[1], (x * .09, -.05, .44), .012 * dick, .005 * dick)), ge, .0055, a); o.pass_index = nr + 9
    if arme:
        for x in (-1, 1): knete(f"{name}_arm{x}", zus(.05, kap((x * .24, .06, -.38), (x * .52, .02, -.22), .10, .05), kap((x * .52, .02, -.22), (x * .60, .0, -.02), .045, .026)), ka, .012, a); [rohr(f"{name}_f{x}{i}", bogen((x * .60, 0, -.03), (x * (.66 + .035 * i), 0, .14 + .02 * i), (x * (.56 + .085 * i), 0, .30 - .035 * abs(i - 1)), 9), [.020, .017, .016, .015, .013, .011, .009, .007, .003], ka, a, 8) for i in range(4)]
    a["kiefer"] = k.name; return a, k, li


# ------------------------------------------------------------------ Gebäude, Hof
def bauernhaus(name, ort, b=5.2, t=5., wand=2.5, first=5.5, licht=True, dreh_=0.):
    """Fachwerkhaus, Giebel zum Zuschauer, Schnee auf dem Dach"""
    g = B.leer(name, ort, rot=(0, 0, dreh_)); pu = mat("#b9b6ae", .9, .35, 8); ba = holz("#2a2220", .35); V_ = [(-b / 2, 0, 0), (b / 2, 0, 0), (b / 2, 0, wand), (0, 0, first - .25), (-b / 2, 0, wand)]; me = B.objekt(name + "_giebel", V_ + [(x, t, z) for x, _, z in V_], [(0, 1, 2, 4), (5, 9, 7, 6), (0, 4, 9, 5), (1, 6, 7, 2)], pu, g, (0, 0, 0), False); gi = B.objekt(name + "_giebel2", [V_[4], V_[2], V_[3]], [(0, 1, 2)], pu, g, (0, 0, 0), False); W_ = lambda n, a, c, d=.17: _balken(f"{name}_{n}", a, c, d, ba, g)
    for i, x in enumerate(np.linspace(-b / 2 + .09, b / 2 - .09, 6)): W_(f"st{i}", (x, -.03, 0), (x, -.03, wand))
    for i, z in enumerate((.09, 1.25, wand)): W_(f"q{i}", (-b / 2, -.035, z), (b / 2, -.035, z), .19)
    s = (first - wand) / (b / 2)
    for x in (-1, 1): W_(f"sp{x}", (x * b / 2, -.03, wand), (0, -.03, first - .12), .20); W_(f"dg{x}", (x * (b / 2 - .15), -.03, .15), (x * (b / 2 - 1.0), -.03, 1.2), .13); W_(f"dh{x}", (x * (b / 2 - 1.05), -.03, 1.3), (x * (b / 2 - .2), -.03, wand - .05), .13); W_(f"gs{x}", (x * b * .22, -.03, wand), (x * b * .22, -.03, wand + s * b * .28), .14)
    W_("gm", (0, -.03, wand), (0, -.03, first - .2), .15); W_("gq", (-b * .25, -.035, wand + s * b * .25), (b * .25, -.035, wand + s * b * .25), .15)
    dl = math.hypot(b / 2 + .5, (b / 2 + .5) * s); a = math.degrees(math.atan(s)); [(kasten(f"{name}_dach{x}", (dl, t + 1.1, .10), tx("schindel", .45), (x * (b / 2 + .5) / 2, t / 2 - .05, first - (b / 2 + .5) * s / 2), .01, g, (0, x * a, 0), uv=True), kasten(f"{name}_orth{x}", (dl, .10, .20), ba, (x * (b / 2 + .5) / 2, -.62, first - (b / 2 + .5) * s / 2 - .02), .015, g, (0, x * a, 0))) for x in (-1, 1)]
    r = np.random.default_rng(4)
    for x in (-1, 1): N_ = 9; P_ = [(x * (b / 2 + .5) * k / N_, first - (b / 2 + .5) * s * k / N_ + .13) for k in range(N_ + 1)]; knete(f"{name}_sch{x}", zus(.12, *[kap((p[0], yy, p[1]), (q[0], yy, q[1]), .15 + .03 * r.random()) for p, q in zip(P_, P_[1:]) for yy in (-.52, .4, 1.5, 2.7, 3.9, t + .3)], *[kap((P_[k][0], -.55, P_[k][1] - .03), (P_[k][0], t + .35, P_[k][1] - .03), .14 + .03 * r.random()) for k in range(N_ + 1)]), schneemat(), .055, g).pass_index = 300 + (x > 0)
    F_ = []
    for i, (x, z, w, h) in enumerate(((-b * .25, 1.86, .78, .86), (b * .25, 1.86, .78, .86), (0, wand + .85, .62, .70))):
        li = tafel(f"{name}_gl{i}", w, h, licht_mat("#ffd890", 1.6) if licht else mat("#1a1c26", .3, 0), (x, -.05, z), eltern=g); li.pass_index = 310 + i; F_.append(li); [kasten(f"{name}_fr{i}{k}", m_, mat("#d8d4c8", .7, .1), (x + dx, -.075, z + dz), .008, g) for k, (m_, dx, dz) in enumerate((((w + .12, .05, .07), 0, h / 2 + .03), ((w + .2, .12, .06), 0, -h / 2 - .03), ((.07, .05, h), -w / 2 - .03, 0), ((.07, .05, h), w / 2 + .03, 0), ((.035, .04, h), 0, 0), ((w, .04, .035), 0, .06)))]
        if i < 2: [kasten(f"{name}_ld{i}{k}", (w * .52, .045, h + .06), holz("#55505a", .3), (x + k * (w * .80), -.07, z), .008, g) for k in (-1, 1)]
        knete(f"{name}_ss{i}", zus(.04, *[ell((x - w / 2 + w * (k + .5) / 4, -.10, z - h / 2 + .03), (w * .17, .07, .045)) for k in range(4)]), schneemat(), .02, g)
    kasten(name + "_tuer", (.92, .06, 1.98), holz("#3a302c", .35), (0, -.04, 1.0), .01, g); [kasten(f"{name}_tb{i}", (.92, .03, .09), holz("#241c1a", .3), (0, -.085, z), .008, g) for i, z in enumerate((.35, 1.0, 1.65))]; kugel(name + "_kn", .035, mat("#c0a060", .3, .1, glanz=.4), (.34, -.11, 1.0), g, 14)
    ka = kasten(name + "_kamin", (.55, .55, 1.3), tx("kacheln", .9), (b * .24, t * .45, first - .55), .02, g, uv=True); knete(name + "_ksch", ell((b * .24, t * .45, first + .13), (.34, .34, .12)), schneemat(), .03, g); g["fenster"] = [o.name for o in F_]; g["b"], g["first"], g["s"] = b, first, s; return g


def _balken(name, a, b, d, m, eltern):
    a, b = V(a), V(b); L = (b - a).length; o = kasten(name, (d, .09, L + d * .6), m, (a + b) / 2, .014, eltern); o.rotation_euler = (b - a).to_track_quat("Z", "Y").to_euler(); return o


def tanne3d(name, ort, h, s=1):
    g = B.leer(name, ort); r = np.random.default_rng(s); zyl(name + "_st", h * .035, h * .3, holz("#2c211d", .3), (0, 0, 0), g, n=12); n = 7
    for i in range(n):
        u = i / (n - 1); R = h * (.24 - .19 * u) * r.uniform(.92, 1.08); z = h * (.14 + .74 * u); k = 15; Vv, Q = [], []
        for j in range(k * 2): a = j * math.pi / k; q = R * (1. if j % 2 == 0 else .74) * r.uniform(.94, 1.06); Vv += [(q * math.cos(a), q * math.sin(a), z - h * .035 * (j % 2 == 0)), (q * .16 * math.cos(a), q * .16 * math.sin(a), z + h * .19)]
        Q = [(2 * j, 2 * ((j + 1) % (2 * k)), 2 * ((j + 1) % (2 * k)) + 1, 2 * j + 1) for j in range(2 * k)]; o = B.objekt(f"{name}_{i}", Vv, Q, mat("#2a322e", .95, .5, 9), g, (0, 0, 0), False); o.pass_index = 330 + i % 2
        so = B.objekt(f"{name}_s{i}", [(x * .74, y * .74, zz + h * .016 + (.0 if q % 2 else h * .035)) for q, (x, y, zz) in enumerate(Vv)], Q, schneemat(), g, (0, 0, 0), True); so.pass_index = 334
    return g


def hofhund(name, ort, eltern=None):
    """verängstigter Hofhund: Kopf mit Schlappohren, große Augen, Vorderpfoten"""
    g = B.leer(name, ort, eltern); fe = mat("#6a625a", .95, .8, 40); he = mat("#c8c2b6", .95, .7, 40); du = mat("#1a1618", .3, .1, glanz=.4); k = B.leer(name + "_k", (0, 0, .36), g); knete(name + "_kopf", zus(.03, ell((0, .02, .03), (.115, .115, .105)), kap((0, -.08, -.015), (0, -.185, -.035), .062, .046)), fe, .005, k).pass_index = 340; knete(name + "_schn", zus(.02, ell((0, -.165, -.050), (.050, .055, .034)), ell((0, -.05, .075), (.022, .06, .055))), he, .0045, k).pass_index = 341; knete(name + "_nase", ell((0, -.228, -.018), (.026, .020, .019)), du, .003, k).pass_index = 342; s = {}
    for x in (-1, 1):
        e = B.leer(f"{name}_a{x}", (x * .052, -.088, .052), k); kugel(f"{name}_w{x}", .034, mat("#f2efe6", .2, 0), (0, 0, 0), e, 28).pass_index = 343; p = B.leer(f"{name}_p{x}", (0, 0, 0), e); dreh(f"{name}_pu{x}", [(max(0, .0346 * math.sin(a)), .0346 * math.cos(a)) for a in np.linspace(0, .40, 8)], du, eltern=p, rot=(90, 0, 0), n=26, zu=False).pass_index = 343; kugel(f"{name}_gl{x}", .005, licht_mat("#ffffff", 3.), (-.008, -.0335, .010), p, 10).pass_index = 343; s[x] = p
        o = B.leer(f"{name}_o{x}", (x * .092, .025, .085), k); knete(f"{name}_ohr{x}", zus(.02, ell((x * .028, .0, -.018), (.030, .026, .034)), ell((x * .050, -.006, -.085), (.022, .044, .075), (0, -x * 10, 0))), mat("#463e3a", .95, .7, 40), .005, o).pass_index = 344; s[f"ohr{x}"] = o; knete(f"{name}_br{x}", kap((x * .026, -.104, .118), (x * .080, -.092, .086), .011, .007), mat("#463e3a", .95, .5, 40), .003, k).pass_index = 345
        knete(f"{name}_pf{x}", zus(.02, kap((x * .085, .06, .10), (x * .085, -.13, .035), .040, .036), ell((x * .085, -.185, .034), (.046, .060, .034)), *[kap((x * .085 + q * .024, -.215, .030), (x * .085 + q * .026, -.240, .024), .014) for q in (-1, 0, 1)]), fe, .005, g).pass_index = 346
    rohr(name + "_maul", bogen((-.040, -.196, -.094), (0, -.250, -.050), (.040, -.196, -.094), 11), [.0012, .003, .0038, .0042, .0044, .0044, .0044, .0042, .0038, .003, .0012], du, k, 8).pass_index = 342; knete(name + "_rumpf", zus(.05, ell((0, .20, .20), (.17, .24, .17)), kap((0, .06, .22), (0, .02, .33), .10, .085)), fe, .009, g).pass_index = 347; s["kopf"] = k; return g, s


def huette(name, ort, dreh_=0.):
    g = B.leer(name, ort, rot=(0, 0, dreh_)); h = tx("wandholz", 1.2); b, t, w, f = 1.0, 1.1, .78, 1.22; V_ = [(-b / 2, 0, 0), (b / 2, 0, 0), (b / 2, 0, w), (0, 0, f), (-b / 2, 0, w)]
    # Vorderwand mit rundem Loch als Balkenkranz
    vo = weg(.004, nur(kas((0, .03, .61), (b / 2, .03, .61), .004), B.F(lambda p: np.maximum(p[:, 2] - f + np.abs(p[:, 0]) * (f - w) / (b / 2), -1.), (-b / 2, -.1, 0), (b / 2, .2, f))), kap((0, -.2, .32), (0, .3, .32), .295), kas((0, 0, .14), (.295, .3, .20), .002)); o = knete(name + "_vorn", vo, holz("#5a4a40", .4), .011, g); o.pass_index = 350; uvplan(o, 0, 2); [kasten(f"{name}_se{x}", (.05, t, w), holz("#4a3c34", .4), (x * b / 2, t / 2, w / 2), .006, g) for x in (-1, 1)]; kasten(name + "_h", (b, .05, w), holz("#2a201c", .4), (0, t, w / 2), .006, g); s = (f - w) / (b / 2); l = math.hypot(b / 2 + .14, (b / 2 + .14) * s); [kasten(f"{name}_da{x}", (l, t + .28, .05), holz("#3a2e2a", .4), (x * (b / 2 + .14) / 2, t / 2 - .06, f - (b / 2 + .14) * s / 2 + .02), .008, g, (0, x * math.degrees(math.atan(s)), 0)) for x in (-1, 1)]
    knete(name + "_schnee", zus(.06, *[kap((x * (b / 2 + .12) * k / 5, yy, f + .10 - (b / 2 + .12) * s * k / 5), (x * (b / 2 + .12) * (k + 1) / 5, yy, f + .10 - (b / 2 + .12) * s * (k + 1) / 5), .075) for x in (-1, 1) for k in range(5) for yy in (-.14, .2, .55, .9, 1.15)]), schneemat(), .022, g).pass_index = 351; kasten(name + "_boden", (b, t, .03), holz("#2a201c", .3), (0, t / 2, .015), .004, g); return g


def sprites(name, bild, n, b, h, nr=290):
    """acht Bilder eines Laufs als Flächen mit durchsichtigem Grund; zurück kommt der Halter"""
    g = B.leer(name)
    for i in range(n):
        k = f"sp_{bild}_{i}"; m = bpy.data.materials.get(k)
        if not m:
            m = bpy.data.materials.new(k); m.use_nodes = True; N, L = m.node_tree.nodes, m.node_tree.links; N.clear(); o = N.new("ShaderNodeOutputMaterial"); t = N.new("ShaderNodeTexImage"); t.image = bpy.data.images.load(f"{T}{bild}_{i}.png", check_existing=True); t.extension = "CLIP"; em = N.new("ShaderNodeEmission"); tr = N.new("ShaderNodeBsdfTransparent"); x = N.new("ShaderNodeMixShader"); L.new(t.outputs["Color"], em.inputs["Color"]); L.new(t.outputs["Alpha"], x.inputs[0]); L.new(tr.outputs[0], x.inputs[1]); L.new(em.outputs[0], x.inputs[2]); L.new(x.outputs[0], o.inputs["Surface"])
        tafel(f"{name}_{i}", b, h, m, (0, 0, 0), eltern=g).pass_index = nr
    g["n"] = n; return g


def lauf(g, ph, an=True):
    """zeigt das passende Bild des Laufs"""
    k = int(ph * g["n"]) % g["n"]
    for i, o in enumerate(sorted(g.children, key=lambda o: o.name)): o.hide_render = not (an and i == k)


def schar(W, art="jagd"):
    """Reiter und Hunde als bewegliche Flächen: Liste (Halter, Art, Versatz)"""
    A = [(f"r{i}", f"reiter{a}", 1240 / 1240, 3.0) for i, a in enumerate((2, 0, 1, 0, 1))] + [(f"h{i}", "hund", 900 / 560, 1.9) for i in range(7)]; W.R["reiter"] = [sprites("sp_" + n, b, 8, br, br / q, 290 + i % 5) for i, (n, b, q, br) in enumerate(A[:5])]; W.R["hunde"] = [sprites("sp_" + n, b, 8, br, br / q, 284 + i % 5) for i, (n, b, q, br) in enumerate(A[5:])]


def hof():
    W = Welt("hof"); R = W.R; r = np.random.default_rng(3)
    # Schnee: sanfte Buckel, zum Haus hin ansteigend
    n = 150; X, Y = np.meshgrid(np.linspace(-15, 15, n), np.linspace(-6, 26, n)); Z = .05 * np.sin(X * .9 + .7 * np.sin(Y * .6)) * np.cos(Y * .7) + .02 * np.sin(X * 2.7 + 1) * np.sin(Y * 2.3) + .012 * np.clip(Y - 3, 0, 9); Z *= np.clip((np.abs(X) + np.abs(Y)) / 2.2, .25, 1); o = B.objekt("schnee", np.stack([X, Y, Z], -1).reshape(-1, 3), [(j * n + i, j * n + i + 1, (j + 1) * n + i + 1, (j + 1) * n + i) for j in range(n - 1) for i in range(n - 1)], schneemat()); o.pass_index = 355
    R["nacht"] = tafel("hintergrund", 30, 30, tx("wald", leucht=1.), (0, 24, 13.6)); R["tag"] = tafel("hintergrund_t", 30, 30, tx("wald_tag", leucht=1.), (0, 24, 13.6)); [setattr(o, "pass_index", HIMMEL) for o in (R["nacht"], R["tag"])]
    R["haus"] = bauernhaus("haus", (-2.9, 8.2, .06), dreh_=6); R["scheune"] = bauernhaus("scheune", (6.4, 12.5, .1), 4.6, 5., 1.9, 4.3, False, -14)
    [tanne3d(f"ta{i}", (x, y, 0), h, i) for i, (x, y, h) in enumerate(((2.6, 13.5, 5.2), (1.2, 16.5, 6.), (-7.6, 11, 5.6), (4.4, 17.5, 6.4), (-9.4, 15, 6.5), (9.8, 10.5, 4.8)))]
    # Zaun, Holzstapel, Brunnen
    z = holz("#3f3632", .4); [(kasten(f"zp{i}", (.11, .11, 1.05), z, (-6.6 + 1.35 * i, 6.2 + .04 * i, .5), .012, rot=(0, r.uniform(-4, 4), 0)), knete(f"zs{i}", ell((-6.6 + 1.35 * i, 6.2 + .04 * i, 1.06), (.10, .10, .07)), schneemat(), .02)) for i in range(11) if not 2 <= i <= 4]; [(kasten(f"zq{i}", (1.36, .05, .10), z, (-5.9 + 1.35 * i, 6.14 + .04 * i, h), .01, rot=(0, r.uniform(-1.5, 1.5), 0)), kasten(f"zqs{i}{h}", (1.34, .09, .035), schneemat(), (-5.9 + 1.35 * i, 6.14 + .04 * i, h + .065), .015)) for i in range(10) if not 1 <= i <= 4 for h in (.42, .82)]
    [zyl(f"sch{j}{i}", .10, .62, holz("#5a4a3e", .35), (2.6 + .205 * i + .1 * (j % 2), 7.9, .10 + .178 * j), None, (90, 0, 0), .008, 16) for j in range(5) for i in range(7 - j % 2)]; knete("schs", zus(.08, *[ell((2.62 + .2 * i, 7.62, 1.0), (.17, .34, .09)) for i in range(7)]), schneemat(), .03)
    # Wäscheleine
    ho = holz("#6a5a4c", .4); R["pfosten"] = [kasten(f"lp{x}", (.10, .10, 2.16), ho, (x * 1.62, 0, 1.08), .012) for x in (-1, 1)] + [kasten(f"lq{x}", (.42, .07, .07), ho, (x * 1.62, 0, 1.98), .012) for x in (-1, 1)] + [knete(f"ls{x}", zus(.03, ell((x * 1.62, 0, 2.17), (.075, .075, .05)), ell((x * 1.62 - .12, 0, 2.03), (.09, .05, .035)), ell((x * 1.62 + .12, 0, 2.03), (.09, .05, .035))), schneemat(), .012) for x in (-1, 1)]; R["leine"] = rohr("leine", np.linspace((-1.62, 0, 1.9), (1.62, 0, 1.9), 41), .0075, mat("#d8d2c4", .8, .2, 60), None, 8); R["leine"].pass_index = 357
    [rohr(f"leinef{x}", np.linspace((x * 1.62, 0, 1.95), (x * 6., 1.5, 2.3), 12), .006, mat("#d8d2c4", .8, 0), None, 6) for x in (-1, 1)]; R["klammern"] = [klammer(f"kl{x}") for x in (-1, 1)]; R["handk"] = [klammer(f"hk{i}") for i in range(3)]; R["laken"] = Laken("laken", 1.86, 1.50); R["klein"] = Laken("klein", .72, 1.16, 60, 80, nr=61); R["buegel"] = Laken("buegel", 1.30, 1.42, 170, 150, nr=62); R["druck"] = Laken("druck", 1.50, 1.62, 280, 300, fleckmat(), nr=63); R["druck"].o.data.color_attributes.new(name="farbe", type="FLOAT_COLOR", domain="POINT")
    ko = R["korb"] = B.leer("korb", (.05, -.38, 0)); dreh("korb_k", [(0, .02), (.22, .02), (.27, .10), (.31, .30), (.335, .31), (.335, .335), (.30, .335), (.26, .12), (0, .05)], mat("#8a7354", .9, 0, 20, strick=30.), eltern=ko, n=40, zu=False); knete("korb_w", zus(.05, *[ell((.12 * math.cos(q), .12 * math.sin(q), .30 + .03 * (i % 2)), (.14, .11, .075)) for i, q in enumerate(np.linspace(0, 5.2, 6))]), mat("#e8e6e0", .9, .6, 16), .010, ko)
    # der Anführer hinter dem Laken: nur sein Schatten ist zu sehen
    R["gestalt"], _, _ = jaeger("gest", None, (0, .9, 1.3), True, dick=1.8)
    # Hundehütte
    R["huette"] = huette("huette", (2.75, 4.0, .02), -12); R["hund"], R["hundteile"] = hofhund("bello", (0, .16, .03), R["huette"]); na = B.leer("schild", (0, -.035, .72), R["huette"]); kasten("schild_b", (.36, .02, .12), holz("#8a7a64", .3), (0, 0, 0), .006, na); B.schrift("schild_t", "BELLO", mat("#1a1412", .8, 0), .085, (0, -.013, 0), eltern=na, datei=malen.FO + "Fell-SC.ttf", breit=.32); knete("napf", weg(.004, zyl_form(.15, .09), kap((0, 0, .09), (0, 0, .14), .115)), mat("#8a8a90", .4, .1), .006, R["huette"], (-.62, -.32, .0))
    # Rauch
    R["rauch"] = [kugel(f"rauch{i}", .2, licht_mat("#5c6478", .32), (0, 0, 0), None, 20) for i in range(8)]; [setattr(o, "pass_index", 359) for o in R["rauch"]]; schar(W)
    for o in [R["leine"], bpy.data.objects["leinef-1"], bpy.data.objects["leinef1"], *[c for k in R["klammern"] for c in k.children]]: o.visible_shadow = False
    [setattr(o, "visible_shadow", False) for o in R["pfosten"]]; mo = R["mond"] = B.leer("mond", (0, 21.5, 14)); dreh("mond_k", [(0, 0), (1, 0)], licht_mat("#dfe8f8", 1.1), (0, 0, 0), mo, (90, 0, 0), 72, False).pass_index = 371; [setattr(dreh(f"mond_f{i}", [(0, 0), (r_, 0)], licht_mat("#aebcd8", .62), (x_, -.05, z_), mo, (90, 0, 0), 30, False), "pass_index", 371) for i, (x_, z_, r_) in enumerate(((-.38, .30, .20), (.22, .46, .11), (.36, -.08, .24), (-.20, -.36, .15), (.10, .08, .07), (-.62, -.10, .10), (.16, -.62, .12)))]
    # Kalenderblätter auf der Leine
    R["blaetter"] = [tafel(f"blatt{i}", .232, .309, tx(f"kal_{i:02d}"), (0, 0, 0)) for i in range(13)]; R["blattk"] = [klammer(f"blk{i}", gr=1.15) for i in range(13)]; [setattr(o, "pass_index", 361 + i % 3) for i, o in enumerate(R["blaetter"])]
    W.fig = FG.familie("kind", "mama"); L = B.lampe
    W.lampen("mond", L("mo", "SUN", (5, 14, 12), 3.0, "#cfe0ff", 1.2, (0, 0, 0)), L("mo2", "AREA", (3.5, -4.5, 5.), 230, "#8fb0ff", 2.5, (0, 1, .8))); W.lampen("hinten", L("hi", "AREA", (.9, 4.6, 2.9), 420, "#d8e6ff", .16, (0, 0, 1.1))); W.lampen("vorn", L("vo", "AREA", (-2.2, -3.6, 2.6), 160, "#c8d8ff", 1.4, (0, 0, 1.1))); W.lampen("fenster", L("fe", "AREA", (-2.6, 7.3, 1.7), 60, "#ffc878", .9, (-2.2, 3.5, 0)))
    W.lampen("tag", L("ta", "SUN", (-6, -8, 7), 2.6, "#ffffff", 3., (0, 0, 0)), L("ta2", "AREA", (3, -5, 5), 200, "#e8f0ff", 4., (0, 1, 1.))); W.lampen("huette", L("hu", "AREA", (1.7, 1.9, 1.7), 34, "#c8d8ff", .5, (2.75, 3.9, .45))); W.nummern(); return W


def zyl_form(r, h): return B.F(lambda p: np.maximum(np.hypot(p[:, 0], p[:, 1]) - r, np.abs(p[:, 2] - h / 2) - h / 2), (-r, -r, 0), (r, r, h))


def leine_z(x, s=.055): return 1.9 - s * (1 - (x / 1.62) ** 2)


# ------------------------------------------------------------------ Bauernstube
def stube():
    W = Welt("stube"); R = W.R; X0, X1, Y0, Y1, H = -2.3, 2.3, -2.6, 1.9, 2.45; wh = tx("wandholz", .8); kasten("boden", (4.7, 4.7, .06), tx("dielen", .55), (0, -.35, -.03), 0, uv=True); kasten("decke", (4.7, 4.7, .06), tx("dielen", .5), (0, -.35, H + .03), 0, uv=True); [kasten(f"db{i}", (.17, 4.6, .18), holz("#2a201c", .4), (x, -.35, H - .08), .015) for i, x in enumerate((-1.75, -.6, .55, 1.7))]
    kasten("wand_h", (4.7, .06, H), tx("tapete", .9), (0, Y1 + .03, H / 2), 0, uv=True); [kasten(f"wand_s{x}", (.06, 4.7, H), tx("tapete", .9), (x * 2.33, -.35, H / 2), 0, uv=True) for x in (-1, 1)]; [kasten(f"pan{i}", m_, wh, o, .004, uv=True) for i, (m_, o) in enumerate((((4.7, .05, .95), (0, Y1 - .02, .475)), ((.05, 4.7, .95), (-2.28, -.35, .475)), ((.05, 4.7, .95), (2.28, -.35, .475))))]; [kasten(f"lei{i}", m_, holz("#3a2c24", .3), o, .01) for i, (m_, o) in enumerate((((4.7, .08, .07), (0, Y1 - .04, .97)), ((.08, 4.7, .07), (-2.26, -.35, .97)), ((.08, 4.7, .07), (2.26, -.35, .97))))]
    fenster("fe", (-.55, Y1 - .03, 1.55), .98, 1.02, "wald"); ST = mat("#cfcabd", .95, .25, 14); vorhang("vl", -1.18, -.80, .98, 2.14, Y1 - .13, ST, 4, .022, .30); vorhang("vr", .08, -.30, .98, 2.14, Y1 - .13, ST, 4, .022, .30); kasten("vst", (1.55, .03, .03), holz("#2a201c"), (-.55, Y1 - .14, 2.16), .01)
    # Kachelofen mit Bank
    k = tx("kacheln", 1.6); kasten("of1", (.98, .86, 1.0), k, (1.62, 1.42, .62), .015, uv=True); kasten("of2", (.80, .70, .85), k, (1.68, 1.50, 1.56), .015, uv=True); [kasten(f"ofs{i}", m_, mat("#3a3836", .6, .2), (1.62 + dx, 1.42 + dx, z), .015) for i, (m_, z, dx) in enumerate((((1.06, .94, .08), 1.14, 0), ((.88, .78, .08), 2.0, .06), ((1.06, .94, .12), .08, 0)))]; kasten("oft", (.34, .04, .30), mat("#1c1a1c", .4, .2), (1.45, .975, .50), .02); R["glut"] = tafel("glut", .22, .16, licht_mat("#ff5a1a", 2.2), (1.45, .950, .50)); [kasten(f"ofg{i}", (.012, .02, .17), mat("#1c1a1c", .4, .1), (1.37 + .04 * i, .945, .50), .003) for i in range(5)]; topf("ofto", .12, .15, "#4a4a50", (1.44, 1.25, 1.18))
    # Bord mit Tellern, Uhr, Kalender
    br = holz("#4a3a30", .3); kasten("bord", (1.0, .18, .035), br, (.62, Y1 - .12, 1.60), .008); kasten("bord2", (1.0, .18, .035), br, (.62, Y1 - .12, 2.0), .008); [dreh(f"bt{i}", [(0, 0), (.09, 0), (.125, .018), (.128, .024), (.09, .010), (0, .010)], mat("#d8d4c8", .4, .05, glanz=.3), (.28 + .27 * i, Y1 - .09, 1.745), None, (78, 0, 0), 34) for i in range(3)]; [topf(f"bk{i}", .055, .085, ("#8a8a90", "#6a625a", "#a8a29a")[i], (.26 + .24 * i, Y1 - .13, 2.02)) for i in range(3)]
    u = R["uhr"] = B.leer("uhr", (-1.95, Y1 - .06, 1.72)); kasten("uhrk", (.34, .14, .62), br, (0, 0, 0), .02, u); dreh("uhrz", [(0, 0), (.13, 0), (.13, .012), (0, .012)], mat("#e8e2d2", .6, .02), (0, -.075, .10), u, (90, 0, 0), 40); [kasten(f"uhrs{i}", (.008, .008, .028), mat("#1a1412", .6, 0), (.105 * math.sin(a), -.092, .10 + .105 * math.cos(a)), .002, u, (0, math.degrees(a), 0)) for i, a in enumerate(np.linspace(0, 2 * math.pi, 13)[:-1])]; R["zeiger"] = [B.leer(f"uhrl{i}", (0, -.094 - .004 * i, .10), u) for i in range(2)]; [kasten(f"uhrzz{i}", (.012, .005, l), mat("#1a1412", .6, 0), (0, 0, l * .42), .002, g) for i, (g, l) in enumerate(zip(R["zeiger"], (.070, .100)))]; R["pendel"] = B.leer("uhrp", (0, -.05, -.08), u); rohr("uhrps", [(0, 0, 0), (0, 0, -.30)], .004, mat("#a08a50", .3, 0), R["pendel"], 8); dreh("uhrpl", [(0, 0), (.040, 0), (.040, .010), (0, .010)], mat("#b89a58", .3, .05, glanz=.5), (0, 0, -.32), R["pendel"], (90, 0, 0), 26)
    kg = R["kalender"] = B.leer("kalender", (-1.46, Y1 - .05, 1.62)); kasten("kal_r", (.34, .02, .50), holz("#2a201c", .3), (0, 0, 0), .01, kg); R["kal"] = [tafel(f"kalb{i}", .30, .40, tx(f"kal_{i:02d}"), (0, -.016 - .0015 * (12 - i), -.02), eltern=kg) for i in range(13)]; [setattr(o, "pass_index", 361 + i % 3) for i, o in enumerate(R["kal"])]; R["flug"] = [tafel(f"kalf{i}", .30, .40, tx(f"kal_{i:02d}"), (0, 0, 0)) for i in range(13)]; [setattr(o, "pass_index", 364 + i % 3) for i, o in enumerate(R["flug"])]
    # Tisch, Stühle, Lampe
    R["tisch"] = B.leer("tisch", (0, -.35, 0)); hz = holz("#5a4434", .35); kasten("ti_p", (1.50, .98, .045), hz, (0, 0, .735), .015, R["tisch"]); [kasten(f"ti_b{i}", (.08, .08, .72), hz, (x * .66, y * .40, .36), .012, R["tisch"]) for i, (x, y) in enumerate(((-1, -1), (1, -1), (-1, 1), (1, 1)))]; t = _tischtuch("ti_t", 1.58, 1.06, .762, R["tisch"]); R["stuehle"] = [stuhl(f"stu{i}", o, "#4a382c", d) for i, (o, d) in enumerate((((0, .45, 0), 0), ((-1.02, -.35, 0), 90), ((1.02, -.35, 0), -90), ((0, -1.15, 0), 180)))]
    R["teller"] = [teller(f"tel{i}", o, .13) for i, o in enumerate(((0, -.06, .765), (-.50, -.38, .765), (.50, -.38, .765), (.0, -.66, .765)))]; R["becher"] = _becher(); R["loeffel"] = [_loeffel(f"loe{i}", o, w) for i, (o, w) in enumerate((((.19, -.05, .770), 0), ((-.48, -.56, .770), 90), ((.48, -.19, .770), -90), ((-.19, -.68, .770), 180)))]; R["kerze"] = kerze("kz", (.02, -.36, .765)); R["brot"] = B.leer("brot", (-.27, -.12, .765)); knete("brot_l", B.beulig(ell((0, 0, .055), (.13, .085, .062)), .006, .05, 3), mat("#8a6a48", .8, .4, 30), .006, R["brot"])
    la = R["lampe"] = B.leer("lampe", (0, -.36, H)); rohr("la_k", [(0, 0, 0), (0, 0, -.62)], .006, mat("#1c1a1c", .5, 0), la, 8); dreh("la_s", [(.02, -.60), (.20, -.74), (.215, -.75), (.20, -.752), (.02, -.625)], mat("#3a4038", .4, .05, glanz=.4), eltern=la, n=40, zu=False); kugel("la_b", .034, licht_mat("#ffd890", 9.), (0, 0, -.72), la, 16)
    # Tür mit Stiefeln
    tu = R["tuer"] = B.leer("tuer", (-2.24, -.75, 0), rot=(0, 0, 90)); kasten("tu_b", (.92, .05, 2.0), tx("wandholz", 1.1), (0, 0, 1.0), .01, tu, uv=True); [kasten(f"tu_r{i}", m_, br, o, .012, tu) for i, (m_, o) in enumerate((((.10, .09, 2.1), (-.51, 0, 1.05)), ((.10, .09, 2.1), (.51, 0, 1.05)), ((1.12, .09, .10), (0, 0, 2.08))))]; [kasten(f"tu_q{i}", (.86, .03, .10), br, (0, -.035, z), .008, tu) for i, z in enumerate((.35, 1.65))]
    R["stiefel"] = _stiefelreihe(); R["mama_korb"] = B.leer("korb2", (.72, .55, 0)); R["scherben"] = [_scherben(f"sb{i}", .13) for i in range(4)]
    ge = R["gegenwand"] = B.leer("gegenwand", (0, 0, 0)); kasten("gw_w", (4.7, .06, H), tx("tapete", .9), (0, -2.66, H / 2), 0, ge, uv=True); kasten("gw_p", (4.7, .05, .95), wh, (0, -2.62, .475), .004, ge, uv=True); kasten("gw_l", (4.7, .08, .07), holz("#3a2c24", .3), (0, -2.60, .97), .01, ge); kasten("gw_t", (.95, .06, 2.0), tx("wandholz", 1.1), (1.0, -2.60, 1.0), .01, ge, uv=True); [kasten(f"gw_r{i}", m_, br, o, .012, ge) for i, (m_, o) in enumerate((((.10, .09, 2.1), (.48, -2.58, 1.05)), ((.10, .09, 2.1), (1.52, -2.58, 1.05)), ((1.14, .09, .10), (1.0, -2.58, 2.08))))]; [topf(f"gw_k{i}", .07, .10, "#6a625a", (-.9 + .3 * i, -2.52, 1.60)) for i in range(3)]; kasten("gw_b", (1.2, .20, .035), br, (-.6, -2.52, 1.58), .008, ge)
    for i in range(3): bpy.data.objects[f"gw_k{i}"].parent = ge
    R["stapel"] = [teller(f"stp{i}", (0, 0, 0), .13) for i in range(4)]; R["arm"] = Fleischarm("omaarm", "#dcb69c", mat("#2c2a32", .9, .5, 12)); R["draussen"] = B.leer("draussen")
    # Tuch, Totenbett
    R["klein"] = Laken("klein", .72, 1.16, 60, 80, nr=61); R["ueber"] = Laken("ueber", 1.70, 2.10, 70, 86, nr=62); R["ueber"].o.modifiers.clear(); R["bahre"] = _bahre(); R["kammer"] = _kammer(W); W.fig = FG.familie("kind", "mama", "oma", "papa"); L = B.lampe
    W.lampen("abend", L("ab", "POINT", (0, -.36, 1.62), 34, "#ffc070", .05), L("ab2", "AREA", (-1.3, -3.2, 2.1), 60, "#ffb880", 1.2, (0, .1, 1.1))); W.lampen("kerze", L("ke", "POINT", (.02, -.38, 1.00), 11, "#ff9a48", .02)); W.lampen("nacht", L("na", "AREA", (-.55, 1.5, 1.6), 30, "#90b0ff", .8, (0, -.6, .8)), L("na2", "AREA", (1.6, -3.0, 2.0), 22, "#7090d8", 1.5, (0, 0, 1.))); W.lampen("morgen", L("mg", "AREA", (-.55, 1.45, 1.75), 90, "#f0f4ff", .9, (.1, -.9, .6)), L("mg2", "AREA", (.6, -3.6, 2.2), 95, "#e8ecf8", 2., (0, 0, 1.))); W.lampen("ofen", L("ofl", "POINT", (1.45, .78, .50), 9, "#ff6a28", .06)); W.nummern(); return W


class Fleischarm:
    """einzelner Arm mit Hand, für Bilder ohne die ganze Figur"""
    def __init__(s, name, haut, aermel, posen=("greif", "leg"), x=1):
        H_ = mat(haut, .55, .14, 60); s.w = B.leer(name); s.D = {}
        for p in posen: f, _ = M.hand_form(p, 1.05, .92); o = knete(f"{name}_{p}", f, H_, .0032, s.w); o.scale.x = -x; o.pass_index = 400; s.D[p] = o
        s.arm = rohr(name + "_arm", np.linspace((0, 0, 0), (0, 0, .4), 14), .04, aermel, None, 20); s.arm.pass_index = 401; s.zeig(False)
    def zeig(s, an=True):
        for o in (*s.D.values(), s.arm): o.hide_render = not an
    def pose(s, ort, ri, fa, form, ellbogen):
        ri, fa = V(ri).normalized(), V(fa); fa = (fa - ri * fa.dot(ri)).normalized(); xa = (-fa).cross(-ri); s.w.matrix_world = Matrix.Translation(ort) @ Matrix((xa, -fa, -ri)).transposed().to_4x4()
        for p, o in s.D.items(): o.hide_render = p != form
        s.arm.hide_render = False; a = np.linspace(0, 1, 14)[:, None]; O, E = np.array(ort, float), np.array(ellbogen, float); B.rohr_neu(s.arm, O + (E - O) * a - np.array(ri) * .0, np.interp(a[:, 0], (0, .10, .5, 1), (.030, .040, .050, .060)), 20)


def _tischtuch(name, b, t, z, eltern):
    n = 96; m = tx("tischtuch", 2.6); L = 2 * (b + t); Vv, uv = [], []
    for q in np.linspace(0, 1, 5):
        for a in np.linspace(0, L, n, endpoint=False):
            x, y, nx, ny = (a - b / 2, -t / 2, 0, -1) if a < b else (b / 2, a - b - t / 2, 1, 0) if a < b + t else (b / 2 - (a - b - t), t / 2, 0, 1) if a < 2 * b + t else (-b / 2, t / 2 - (a - 2 * b - t), -1, 0); w = .004 + (.010 + .020 * math.sin(a * 15)) * q; Vv.append((x + nx * w, y + ny * w, z - (.24 + .02 * math.sin(a * 8)) * q)); uv.append((x + nx * q * .24, y + ny * q * .24))
    o = B.objekt(name, Vv, [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(4) for i in range(n)], m, eltern); me = o.data; li = np.empty(len(me.loops), np.int32); me.loops.foreach_get("vertex_index", li); me.uv_layers.new(name="UVMap").data.foreach_set("uv", np.array(uv)[li].astype(np.float32).ravel()); o.pass_index = 370; p = B.objekt(name + "_o", [(-b / 2, -t / 2, z), (b / 2, -t / 2, z), (b / 2, t / 2, z), (-b / 2, t / 2, z)], [(0, 1, 2, 3)], m, eltern, (0, 0, 0), False); uvplan(p); p.pass_index = 370; return o


def _loeffel(name, ort, w): g = B.leer(name, ort, rot=(0, 0, w)); knete(name + "_l", zus(.004, ell((0, .075, .004), (.020, .030, .006)), kap((0, .045, .004), (0, -.075, .005), .0045, .0065)), mat("#b8b8bc", .25, 0, glanz=.4), .0028, g); return g


def _stiefelreihe():
    """vier Paar Stiefel, groß bis klein, darüber Haken mit Mützen"""
    g = B.leer("stiefel", (-1.95, 1.05, 0)); kasten("sti_brett", (1.7, .36, .03), holz("#4a3a30", .3), (0, 0, .015), .006, g)
    for i, (x, s) in enumerate(((-.62, 1.12), (-.20, .95), (.18, .84), (.50, .60))):
        for q in (-1, 1): knete(f"sti{i}{q}", weg(.006, zus(.02, ell((x + q * .075 * s, -.045 * s, .045 * s), (.050 * s, .115 * s, .048 * s)), kap((x + q * .075 * s, .045 * s, .05 * s), (x + q * .075 * s, .045 * s, .30 * s), .054 * s, .062 * s)), kap((x + q * .075 * s, .045 * s, .20 * s), (x + q * .075 * s, .045 * s, .42 * s), .045 * s), kas((x, 0, -.10), (.4, .4, .10), .001)), mat(("#2a211c", "#3a302a", "#1c1a1c", "#4a4a50")[i], .5, .3, 24, glanz=.25), .006, g, (0, 0, .032)).pass_index = 372 + i
    h_ = B.leer("sti_oben", (0, 0, -.50), g); kasten("sti_haken", (1.7, .04, .12), holz("#3a2c24", .3), (0, .16, 1.42), .01, h_); [rohr(f"sti_h{i}", bogen((x, .13, 1.42), (x, .03, 1.40), (x, .05, 1.47), 7), .008, mat("#1c1a1c", .4, 0), h_, 8) for i, x in enumerate((-.62, -.20, .18, .50))]; r = mat(ROT, .9, 0, 20, strick=26.); knete("sti_m", weg(.01, zus(.02, ell((.50, .02, 1.40), (.115, .115, .13)), ell((.50, .02, 1.31), (.13, .13, .035))), ell((.50, .02, 1.26), (.105, .105, .09))), r, .006, h_).pass_index = 378; knete("sti_mb", B.beulig(ell((.50, .02, 1.555), .042), .006, .025, 2), r, .005, h_).pass_index = 379
    knete("sti_k", zus(.02, ell((-.62, .02, 1.36), (.145, .155, .040), (8, 0, 0)), ell((-.62, -.10, 1.335), (.09, .07, .011), (12, 0, 0))), mat("#3a3630", .9, .5, 26), .006, h_).pass_index = 380; mt = mat("#2f2a38", .85, .45, 14); knete("sti_t", weg(.006, zus(.03, kas((-.20, .04, 1.17), (.105, .035, .19), .03), kas((-.20, .04, 1.03), (.135, .040, .07), .03), kap((-.29, .03, 1.31), (-.37, .02, 1.05), .040, .036), kap((-.11, .03, 1.31), (-.03, .02, 1.05), .040, .036), ell((-.20, .035, 1.36), (.075, .045, .035))), kas((-.20, -.02, 1.16), (.004, .03, .26), .001)), mt, .006, h_).pass_index = 381; [kugel(f"sti_kn{i}", .011, mat("#a89878", .4, .1), (-.180, -.006, 1.27 - .085 * i), h_, 12) for i in range(3)]
    sch = mat("#9a968c", .95, 0, strick=22.); [setattr(kasten(f"sti_s{i}", (.085, .022, l), sch, (.175 + dx, .015 - .012 * i, 1.43 - l / 2), .008, h_, (0, w, 0)), "pass_index", 382 + i) for i, (dx, l, w) in enumerate(((-.018, .50, 3), (.030, .36, -5)))]; [rohr(f"sti_fr{i}{k}", [(.175 + dx - .032 + .016 * k, .015 - .012 * i, 1.43 - l), (.175 + dx - .034 + .017 * k + .003 * math.sin(k * 5), .012 - .012 * i, 1.43 - l - .045)], .004, sch, h_, 6) for i, (dx, l) in enumerate(((-.034, .50), (.046, .36))) for k in range(5)]; g.rotation_euler.z = math.radians(90); return g


def _becher():
    """roter Kinderbecher aus Emaille: weißer Rand, Henkel"""
    g = B.leer("becher", (.21, -.62, .765)); r = mat(ROT, .4, .05, glanz=.3); dreh("bech_k", [(0, .0), (.036, .0), (.041, .006), (.043, .086), (.038, .086), (.036, .010), (0, .010)], r, eltern=g, n=40).pass_index = 386; w = np.linspace(0, 2 * math.pi, 41); rohr("bech_r", [(.0405 * math.cos(a), .0405 * math.sin(a), .087) for a in w], .0034, mat("#f0ece0", .4, .05), g, 8).pass_index = 387; rohr("bech_h", bogen((.041, 0, .070), (.092, 0, .046), (.041, 0, .018), 13), .0055, r, g, 10).pass_index = 386; return g


def _scherben(name, r, n=9):
    """ein Teller aus Tortenstücken: liegt zusammen, bis er zerspringt"""
    m = mat("#efe9da", .28, .02, glanz=.4); q = np.random.default_rng(hash(name) % 97); W = np.sort(q.uniform(0, 2 * math.pi, n)); W = np.linspace(0, 2 * math.pi, n, endpoint=False) + q.uniform(-.2, .2, n); pr = [(.0, .012), (r * .55, .012), (r * .66, .018), (r * .98, .036), (r * 1.01, .034), (r, .030), (r * .66, .010), (r * .55, .004), (.0, .004)]; T_ = []; g = B.leer(name)
    for i in range(n):
        a0, a1 = W[i], W[(i + 1) % n] + (2 * math.pi if i == n - 1 else 0); A = np.linspace(a0, a1, 7); am = (a0 + a1) / 2; c = np.array((r * .55 * math.cos(am), r * .55 * math.sin(am), .015)); Vv = [(rr * math.cos(a) - c[0], rr * math.sin(a) - c[1], z - c[2]) for a in A for rr, z in pr]; k = len(pr); Q = [(j * k + l, (j + 1) * k + l, (j + 1) * k + l + 1, j * k + l + 1) for j in range(6) for l in range(k - 1)] + [(j * k + k - 1, (j + 1) * k + k - 1, (j + 1) * k, j * k) for j in range(6)]; o = B.objekt(f"{name}_{i}", Vv, Q, m, g, tuple(c), False); o.pass_index = 384 + i % 3; T_.append((o, c, am, q.uniform(.6, 1.4), q.normal(0, 1, 3)))
    return g, T_


def _bahre():
    """zugedeckte Gestalt zwischen vier Kerzen, Kopf bei −x, Gesicht nach oben"""
    g = B.leer("bahre", (0, 40, 0)); kasten("ba_t", (2.3, .9, .10), holz("#2a201c", .4), (0, 0, .70), .02, g); [kasten(f"ba_b{i}", (.10, .10, .68), holz("#2a201c", .4), (x, y, .34), .01, g) for i, (x, y) in enumerate(((-1.0, -.35), (1.0, -.35), (-1., .35), (1., .35)))]
    kopf = zus(.010, ell((-.80, 0, .885), (.128, .090, .118)), ell((-.735, 0, .905), (.080, .066, .088)), kap((-.835, -.030, .988), (-.835, .030, .988), .016), kap((-.812, 0, .985), (-.758, 0, 1.030), .009, .014), ell((-.750, 0, 1.018), (.014, .019, .016)), ell((-.708, 0, .976), (.014, .028, .010)), ell((-.662, 0, .956), (.024, .028, .022))); f = zus(.05, ell((-.34, 0, .84), (.30, .215, .115)), kap((-.1, .08, .82), (.62, .07, .80), .085, .070), kap((-.1, -.08, .82), (.62, -.07, .80), .085, .070), ell((.72, .07, .88), (.045, .045, .105)), ell((.72, -.07, .88), (.045, .045, .105)), ell((-.20, 0, .955), (.075, .095, .030))); f = zus(.012, f, kopf); nx, ny = 330, 150; X, Y = np.meshgrid(np.linspace(-1.12, 1.12, nx), np.linspace(-.62, .62, ny)); VV, QQ = B.netz(f, .008); bv = BVHTree.FromPolygons([tuple(v) for v in VV.tolist()], [tuple(p) for p in QQ.tolist()]); O = np.full(X.shape, .752)
    for j in range(ny):
        if abs(Y[j, 0]) > .30: continue
        for i in range(nx): h = bv.ray_cast(V((X[j, i], Y[j, i], 2.)), V((0, 0, -1))); O[j, i] = max(.752, h[0].z + .006) if h[0] is not None else .752
    fest = np.abs(Y) > .45; Z = np.where(fest, .752 - np.clip((np.abs(Y) - .45) * 3.2, 0, .5), O); Z0 = Z.copy()
    for _ in range(420): Q_ = Z.copy(); Q_[1:-1, 1:-1] = .25 * (Z[:-2, 1:-1] + Z[2:, 1:-1] + Z[1:-1, :-2] + Z[1:-1, 2:]); Z = np.where(fest, Z0, np.maximum(Q_ - .00022, O))
    q = np.random.default_rng(2)                                                  # Falten, die vom Gesicht und von den Händen zum Rand laufen
    for x0, y0, x1, y1 in ((-.70, .07, -.62, .44), (-.70, -.07, -.60, -.44), (-.55, .16, -.40, .44), (-.55, -.16, -.44, -.44), (-.10, .17, .02, .44), (-.10, -.17, -.02, -.44), (.45, .15, .52, .44), (.45, -.15, .56, -.44), (-.64, 0, -.45, .02)): dx, dy = x1 - x0, y1 - y0; l = math.hypot(dx, dy); u = np.clip(((X - x0) * dx + (Y - y0) * dy) / l ** 2, 0, 1); d = np.hypot(X - x0 - u * dx, Y - y0 - u * dy); Z += np.where(fest, 0, .013 * np.sin(np.pi * np.clip(u * .9 + .08, 0, 1)) * np.exp(-(d / .016) ** 2))
    Yb = np.where(fest, np.sign(Y) * (.470 + (np.abs(Y) - .45) * .22 + .014 * np.sin(X * 23)), Y); o = B.objekt("ba_tuch", np.stack([X, Yb, Z], -1).reshape(-1, 3), [(j * nx + i, j * nx + i + 1, (j + 1) * nx + i + 1, (j + 1) * nx + i) for j in range(ny - 1) for i in range(nx - 1)], stoffmat(durch=.1), g); o.pass_index = 388; d = o.modifiers.new("d", "SOLIDIFY"); d.thickness = .006
    g["k"] = [kerze(f"bak{i}", o_, g).name for i, o_ in enumerate(((-1.04, -.33, .75), (-1.04, .33, .75), (1.02, -.30, .75), (1.02, .30, .75)))]; kasten("ba_wand", (7, .1, 4), tx("wandholz", .6), (0, 1.8, 1.6), 0, g, uv=True); kasten("ba_boden", (7, 6, .1), tx("dielen", .5), (0, 0, -.05), 0, g, uv=True); return g


def _kammer(W, oy=60.):
    """deine Schlafkammer unterm Dach: Holzbett, dicke Decke, an der Wand ein Fleck Mondlicht, durch den Schatten laufen"""
    g = B.leer("kammer", (0, oy, 0)); wh = tx("wandholz", .8); kasten("km_boden", (4., 4., .06), tx("dielen", .55), (0, -.6, -.03), 0, g, uv=True); kasten("km_wand", (4., .06, 3.), tx("tapete", .9), (0, 1.33, 1.5), 0, g, uv=True); [kasten(f"km_seite{x}", (.06, 4., 3.), wh, (x * 1.62, -.6, 1.5), 0, g, uv=True) for x in (-1, 1)]; [kasten(f"km_balken{i}", (3.3, .15, .17), holz("#2a201c", .4), (0, .95 - .75 * i, 2.58), .015, g) for i in range(3)]; kasten("km_decke", (4., 4., .06), tx("dielen", .5), (0, -.6, 2.70), 0, g, uv=True)
    bh = holz("#4a382c", .35); kasten("km_kopf", (1.22, .07, .74), bh, (0, 1.23, .62), .03, g); knete("km_kopfb", zus(.03, kap((-.58, 1.23, .99), (0, 1.23, 1.10), .042), kap((0, 1.23, 1.10), (.58, 1.23, .99), .042)), bh, .010, g); [zyl(f"km_pf{x}", .042, 1.06, bh, (x * .60, 1.23, 0), g, n=18) for x in (-1, 1)]; [kugel(f"km_kn{x}", .058, bh, (x * .60, 1.23, 1.10), g, 20) for x in (-1, 1)]; [kasten(f"km_st{x}", (.05, 1.9, .20), bh, (x * .58, .30, .34), .02, g) for x in (-1, 1)]
    we = mat("#dcd8cc", .95, .35, 12); knete("km_matr", kas((0, .28, .44), (.55, .94, .10), .06), we, .014, g); knete("km_kissen", zus(.04, ell((0, .93, .70), (.43, .15, .23)), kas((0, .95, .66), (.36, .09, .18), .06)), mat("#eceae4", .95, .5, 13), .010, g).pass_index = 402
    r = np.random.default_rng(5); fa = [kap((x, -.62 + .06 * i, .64), (x * .75 + r.uniform(-.06, .06), .50, .92), .032, .020) for i, x in enumerate((-.42, -.24, -.06, .13, .30, .46))]
    d = B.leer("km_deckeg", (0, 0, 0), g); de = knete("km_dk", zus(.06, kas((0, -.10, .56), (.60, .62, .09), .07), ell((0, .42, .66), (.40, .30, .34)), ell((-.14, -.10, .64), (.15, .52, .17)), ell((.14, -.10, .64), (.15, .52, .17)), *fa), tx("tischtuch", 1.5), .012, d); uvplan(de, 0, 1, (.2, .3)); de.pass_index = 403; W.R["km_decke"] = d
    # Fleck Mondlicht mit Fensterkreuz und davor laufende Schatten der Hunde
    W.R["km_licht"] = [tafel(f"km_l{i}", .50, .66, licht_mat("#cfdcf4", .80), (x, 1.292, z), eltern=g) for i, (x, z) in enumerate(((-.27, 2.10), (.27, 2.10), (-.27, 1.40), (.27, 1.40)))]; [setattr(o, "pass_index", 404) for o in W.R["km_licht"]]; W.R["km_hunde"] = [schatten(f"km_h{i}", "hund", 8, 1.05, 1.05 * 560 / 900, g) for i in range(4)]; return g


def schatten(name, bild, n, b, h, eltern=None, nr=405):
    """wie sprites(), aber nur als schwarzer Schatten"""
    g = B.leer(name, (0, 0, 0), eltern)
    for i in range(n):
        k = f"sw_{bild}_{i}"; m = bpy.data.materials.get(k)
        if not m:
            m = bpy.data.materials.new(k); m.use_nodes = True; N, L = m.node_tree.nodes, m.node_tree.links; N.clear(); o = N.new("ShaderNodeOutputMaterial"); t = N.new("ShaderNodeTexImage"); t.image = bpy.data.images.load(f"{T}{bild}_{i}.png", check_existing=True); t.extension = "CLIP"; em = N.new("ShaderNodeEmission"); em.inputs["Color"].default_value = (.012, .014, .022, 1); tr = N.new("ShaderNodeBsdfTransparent"); x = N.new("ShaderNodeMixShader"); L.new(t.outputs["Alpha"], x.inputs[0]); L.new(tr.outputs[0], x.inputs[1]); L.new(em.outputs[0], x.inputs[2]); L.new(x.outputs[0], o.inputs["Surface"])
        tafel(f"{name}_{i}", b, h, m, (0, 0, 0), eltern=g).pass_index = nr
    g["n"] = n; return g


# ------------------------------------------------------------------ Schreibtisch: Globus, Buch, Kalender, Handy
def kugelkarte(name, r, bild, eltern):
    n, m = 128, 64; lo, la = np.linspace(-math.pi, math.pi, n + 1), np.linspace(-math.pi / 2, math.pi / 2, m + 1); LO, LA = np.meshgrid(lo, la); P = np.stack([r * np.cos(LA) * np.sin(LO), -r * np.cos(LA) * np.cos(LO), r * np.sin(LA)], -1).reshape(-1, 3); Q = [(j * (n + 1) + i, j * (n + 1) + i + 1, (j + 1) * (n + 1) + i + 1, (j + 1) * (n + 1) + i) for j in range(m) for i in range(n)]; o = B.objekt(name, P, Q, mat("#ffffff", .45, .03, 30, glanz=.2, bild=T + bild + ".png", name="t_" + bild), eltern); me = o.data; li = np.empty(len(me.loops), np.int32); me.loops.foreach_get("vertex_index", li); uv = np.stack([(LO.ravel() + math.pi) / (2 * math.pi), LA.ravel() / math.pi + .5], 1); me.uv_layers.new(name="UVMap").data.foreach_set("uv", uv[li].astype(np.float32).ravel()); return o


def ortvektor(lo, la, r=1.): lo, la = math.radians(lo), math.radians(la); return V((r * math.cos(la) * math.sin(lo), -r * math.cos(la) * math.cos(lo), r * math.sin(la)))


def tisch():
    W = Welt("tisch"); R = W.R; kasten("platte", (3.4, 2.2, .08), tx("dielen", .9), (0, .2, -.04), .02, uv=True); kasten("wand", (6, .1, 4), tx("tapete", .7), (0, 1.9, 1.2), 0, uv=True); bo = holz("#2a201c", .4); [kasten(f"reg{i}", (3.4, .30, .05), bo, (0, 1.68, z), .01) for i, z in enumerate((.62, 1.18))]; r = np.random.default_rng(7); x = -1.6
    while x < 1.6: b, h, z = r.uniform(.05, .11), r.uniform(.30, .46), r.choice((.645, 1.205)); kasten(f"bu{x:.2f}", (b, .22, h), mat(r.choice(("#4a4038", "#5a5650", "#33302e", "#6a5a48")), .8, .2), (x, 1.66, z + h / 2), .008, rot=(0, r.uniform(-3, 3), 0)); x += b * .62
    # Globus
    g = R["globus"] = B.leer("globus", (0, .10, .50)); R["achse"] = B.leer("achse", (0, 0, 0), g); R["kugel"] = kugelkarte("kugel", .33, "globus", R["achse"]); R["kugel"].pass_index = 390; ms = mat("#a08a50", .3, .1, glanz=.5); s = R["gestell"] = B.leer("gestell", (0, .10, .50)); w = np.linspace(math.radians(-90), math.radians(90), 40); rohr("meridian", [(.375 * math.cos(a), 0, .375 * math.sin(a)) for a in w], .014, ms, s, 10).rotation_euler = (0, math.radians(23), 0); dreh("fuss", [(0, -.50), (.21, -.50), (.215, -.475), (.12, -.455), (.045, -.43), (.030, -.40), (.030, -.37), (0, -.37)], holz("#4a342a", .2), eltern=s, n=44)
    na = R["nadel"] = B.leer("nadel"); kugel("nadel_k", .026, mat(ROT, .25, .02, glanz=.6), (0, 0, .125), na, 24).pass_index = 392; zyl("nadel_s", .0042, .115, mat("#d8d8dc", .25, 0), (0, 0, 0), na, n=12).pass_index = 393; R["knochen"] = SK.Hand("kh", -1, ("kralle", "zeig"), None, .0021, 240, 1.14); R["aermel"] = rohr("aermel", np.linspace((0, 0, 0), (0, 0, .4), 9), .07, mat("#17161a", .95, .5, 12), None, 24); R["aermel"].pass_index = 246
    R["kerze"] = kerze("tk", (-.62, .42, 0)); [kasten(f"stapel{i}", (.42 - .03 * i, .30, .055), mat(("#4a4038", "#6a5a48", "#33302e")[i], .8, .2), (.86, .38, .03 + .058 * i), .008, rot=(0, 0, 8 - 9 * i)) for i in range(3)]
    # Buch
    b = R["buch"] = B.leer("buch", (0, -.25, .0)); kasten("buch_d", (1.12, .78, .025), mat("#3a2a24", .6, .3, 20), (0, 0, .014), .01, b); ka = mat("#d8d0bc", .9, .1); [kasten(f"buch_b{x}", (.50, .72, .05), ka, (x * .262, 0, .050), .012, b) for x in (-1, 1)]; R["seiten"] = []
    for x, n_ in ((-1, "buch_l"), (1, "buch_r")):
        k = 14; Vv, uv = [], []
        for u in np.linspace(0, 1, k):
            for v_ in (0, 1): X_ = x * (.006 + .500 * (u if x > 0 else 1 - u)); q = abs(X_) / .5; Vv.append((X_, -.355 + .71 * v_, .078 + .030 * math.sin(math.pi * min(1, q * 1.15)) * (1 - q * .55) - .010 * (1 - min(1, q * 6)))); uv.append((u, v_))
        o = B.objekt(f"seite{x}", Vv, [(2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1) for i in range(k - 1)], tx(n_, rau=.9, beule=.02), b); me = o.data; li = np.empty(len(me.loops), np.int32); me.loops.foreach_get("vertex_index", li); me.uv_layers.new(name="UVMap").data.foreach_set("uv", np.array(uv)[li].astype(np.float32).ravel()); o.pass_index = 394 + (x > 0); R["seiten"].append(o)
    # Handy in der Hand
    h = R["handy"] = B.leer("handy", (0, -.2, .6)); kasten("ha_k", (.092, .010, .188), mat("#17161a", .3, .02, glanz=.5), (0, 0, 0), .006, h, seg=5).pass_index = 396; tafel("ha_s", .084, .177, tx("handy", leucht=1.), (0, -.0062, 0), eltern=h).pass_index = 397; R["tipp"] = [tafel(f"ha_t{i:02d}", .058, .0112, tx(f"tipp_{i:02d}", leucht=1.), (.0065, -.0068, .0655), eltern=h) for i in range(18)]; [setattr(o, "pass_index", 397) for o in R["tipp"]]
    W.fig = {}; H_ = mat("#d8b49a", .55, .10, 90); R["finger"] = B.leer("finger"); f, _ = M.hand_form("zeig"); o = knete("finger_h", f, H_, .0030, R["finger"]); o.pass_index = 398; rohr("finger_a", [(0, .002, .012), (0, .004, .10), (0, .01, .30)], [.026, .034, .042], mat("#4a4e5a", .85, .35, 16), R["finger"], 18).pass_index = 399; R["halte"] = B.leer("halte"); f, _ = M.hand_form("greif"); o = knete("halte_h", f, H_, .0030, R["halte"]); o.pass_index = 398; rohr("halte_a", [(0, .002, .012), (0, .004, .10), (0, .01, .30)], [.026, .034, .042], mat("#4a4e5a", .85, .35, 16), R["halte"], 18).pass_index = 399
    L = B.lampe; W.lampen("kerze", L("tk1", "POINT", (-.62, .34, .24), 7, "#ffa050", .02)); W.lampen("haupt", L("th", "AREA", (-1.2, -1.3, 1.9), 52, "#ffffff", .5, (0, .1, .4))); W.lampen("kante", L("tk2", "AREA", (1.4, .9, 1.4), 30, "#ffffff", .5, (0, .1, .5))); W.lampen("oben", L("to", "AREA", (.2, -.6, 1.8), 40, "#ffffff", .6, (0, -.2, 0))); W.nummern(); return W


# ------------------------------------------------------------------ Himmel über dem Dorf
def himmel():
    W = Welt("himmel"); R = W.R; R["bild"] = tafel("him", 24, 32, tx("himmel", leucht=1.), (0, 26, 9.)); R["bild"].pass_index = HIMMEL; schar(W); r = np.random.default_rng(5); R["dorf"] = [bauernhaus(f"dh{i}", (x, y, z), b, 4., 2.0, f, True, d) for i, (x, y, z, b, f, d) in enumerate(((-3.3, 7.6, -2.6, 4.4, 4.5, 12), (2.7, 6.2, -3.1, 4.6, 4.6, -10), (.2, 11.5, -2.4, 4.2, 4.2, 3)))]; kasten("grund", (40, 40, .1), schneemat(), (0, 14, -3.1), 0)
    [tanne3d(f"ht{i}", (x, y, -3.1), h, i + 9) for i, (x, y, h) in enumerate(((-6.2, 12, 6.), (5.8, 11, 5.6), (-1.6, 15, 6.4), (3.4, 14.5, 6.8)))]; tu = B.leer("turm", (-.9, 17, -3.1)); kasten("turm_k", (1.7, 1.7, 7.2), mat("#8a8a88", .9, .4, 6), (0, 0, 3.6), .02, tu); dreh("turm_d", [(0, 11.2), (.12, 10.6), (1.0, 7.9), (1.35, 7.1), (0, 7.1)], tx("schindel", .4), eltern=tu, n=8); [tafel(f"turm_f{i}", .5, .9, mat("#141418", .5, 0), (0, -.87, z), eltern=tu) for i, z in enumerate((4., 6.))]
    R["anf"], R["anfk"], R["anfl"] = jaeger("anf", None, (0, 0, 1.5))
    W.fig = {}; L = B.lampe; W.lampen("mond", L("hm", "SUN", (2, 14, 13), 3.0, "#cfe0ff", 1.5, (0, 0, 0)), L("hm2", "AREA", (-5, -3, 7), 420, "#90b0ff", 3., (0, 8, 0))); W.lampen("nah", L("hn", "AREA", (-.9, -1.3, 2.3), 26, "#dfe8ff", .35, (0, 0, 1.5)), L("hn2", "AREA", (1.2, .7, 2.0), 34, "#ffffff", .4, (0, 0, 1.6)), L("hn3", "AREA", (.2, -1.0, .8), 7, "#ff5030", .4, (0, 0, 1.45))); W.nummern(); return W


# ------------------------------------------------------------------ Wohnung von heute
def heute():
    W = Welt("heute"); R = W.R; kasten("boden", (6, 6, .05), tx("dielen", .45), (0, 0, -.025), 0, uv=True); wa = mat("#8e8c8a", .9, .1, 20); kasten("wand", (6, .06, 2.7), wa, (0, 2.03, 1.35), 0); [kasten(f"wands{x}", (.06, 6, 2.7), wa, (x * 2.6, 0, 1.35), 0) for x in (-1, 1)]; tafel("fensterb", 1.9, 2.15, tx("stadt", leucht=1.), (-.15, 1.985, 1.27)).pass_index = HIMMEL; ra = mat("#d8d6d2", .5, .02); [kasten(f"fr{i}", m_, ra, (-.15 + dx, 1.96, 1.27 + dz), .008) for i, (m_, dx, dz) in enumerate((((2.02, .07, .08), 0, 1.10), ((2.02, .07, .08), 0, -1.10), ((.08, .07, 2.2), -.98, 0), ((.08, .07, 2.2), .98, 0), ((.06, .07, 2.2), .05, 0)))]; vorhang("vor", 1.35, 2.35, .05, 2.45, 1.85, mat("#55535a", .95, .2), 6, .035)
    # Wäscheständer
    s = R["staender"] = B.leer("staender", (.05, .75, 0)); me = mat("#e6e6ea", .3, .02, glanz=.4); ro = lambda n, a, b, q=.0085: rohr(n, [a, b], q, me, s, 10); [ro(f"ws_l{i}", (-.62, y, 1.02), (.62, y, 1.02), .005) for i, y in enumerate(np.linspace(-.27, .27, 9))]; [ro(f"ws_q{x}", (x * .63, -.29, 1.02), (x * .63, .29, 1.02)) for x in (-1, 1)]
    for x in (-1, 1): ro(f"ws_b{x}a", (x * .60, -.29, .02), (x * .60, .27, 1.01)); ro(f"ws_b{x}b", (x * .57, .29, .02), (x * .57, -.27, 1.01)); [ro(f"ws_f{x}{i}", (x * (.66 + .055 * i), -.27, 1.03 + .045 * i), (x * (.66 + .055 * i), .27, 1.03 + .045 * i), .005) for i in range(6)]; [ro(f"ws_g{x}{y}", (x * .63, y, 1.02), (x * .95, y, 1.27)) for y in (-.28, .28)]
    ro("ws_u1", (-.60, -.29, .03), (.60, -.29, .03)); ro("ws_u2", (-.57, .29, .03), (.57, .29, .03)); R["laken"] = Laken("wl", 1.16, .92, 80, 70, nr=60); R["laken2"] = Laken("wl2", 1.16, .92, 80, 40, nr=60)
    # Sofa, Pflanze, Bild
    so = B.leer("sofa", (-1.95, .35, 0), rot=(0, 0, 90)); st = mat("#4a4a52", .95, .4, 24); [knete(f"sofa{i}", f, st, .016, so) for i, f in enumerate((kas((0, 0, .26), (.95, .42, .17), .06), kas((0, .36, .55), (.95, .12, .33), .08), kas((-.92, 0, .42), (.11, .44, .24), .07), kas((.92, 0, .42), (.11, .44, .24), .07)))]; knete("kissen", kas((.45, .12, .58), (.22, .08, .20), .07, (18, 0, 12)), mat("#b8b4ac", .95, .5, 20), .012, so); pf = B.leer("pflanze", (1.75, 1.35, 0)); dreh("pf_t", [(0, 0), (.13, 0), (.17, .30), (.15, .30), (.12, .04), (0, .04)], mat("#c8c4bc", .6, .1), eltern=pf, n=34, zu=False); r = np.random.default_rng(3); [rohr(f"pf_b{i}", bogen((0, 0, .28), (.10 * math.cos(a), .10 * math.sin(a), .75), (q * math.cos(a), q * math.sin(a), 1.0 + .25 * r.random()), 9), [.006, .012, .022, .030, .034, .030, .022, .012, .003], mat("#33403a", .8, .3), pf, 6) for i, (a, q) in enumerate(zip(np.linspace(0, 6, 11), r.uniform(.22, .42, 11)))]
    R["knochen"] = SK.Hand("kh", 1, ("kralle", "zeig"), None, .0021, 240, 1.14); R["aermel"] = rohr("aermel", np.linspace((0, 0, 0), (0, 0, .4), 9), .07, mat("#17161a", .95, .5, 12), None, 24); R["aermel"].pass_index = 246; R["gestalt"], R["gestk"], R["augen"] = jaeger("gest", None, (0, 1.2, 1.3), nr=250)
    sc = R["schild"] = B.leer("schild"); pa = mat("#e6dfd0", .9, .15, 12); kasten("sc_b", (.60, .008, .40), pa, (0, 0, -.20), .004, sc).pass_index = 401; PM = malen.FO + "PermanentMarker.woff"; sw = mat("#141216", .8, 0); [setattr(B.schrift(f"sc_t{i}", tt, mm_, h, (dx, -.0058, z), eltern=sc, datei=PM, tief=.0008, breit=br_), "pass_index", 402) for i, (tt, mm_, h, dx, z, br_) in enumerate((("KEINE WÄSCHE", sw, .080, 0, -.105, .53), ("BIS 6. JANUAR!", mat(ROT, .7, 0), .080, 0, -.215, .53), ("Oma", sw, .060, .17, -.325, None)))]; R["schildk"] = [klammer(f"sck{i}", sc, 1.5) for i in range(2)]; [setattr(k, "location", (x, -.004, .006)) for k, x in zip(R["schildk"], (-.22, .22))]
    W.fig = {}; L = B.lampe; W.lampen("nacht", L("hn", "AREA", (-.2, 1.7, 1.8), 46, "#a8c0ff", 1.2, (0, .2, .6)), L("hn2", "AREA", (1.8, -2.4, 2.3), 16, "#8098e0", 1.5, (0, .6, .9))); W.lampen("hinten", L("hh", "AREA", (.3, 4.6, 2.3), 430, "#dfe8ff", .16, (0, .4, .75))); [setattr(o, "visible_shadow", False) for o in bpy.data.objects if o.name in ("wand", "fensterb", "ws_u2") or o.name.startswith("fr")]; W.lampen("tag", L("ht", "AREA", (-.2, 1.6, 1.9), 60, "#f4f8ff", 1.6, (0, -.4, .5)), L("ht2", "AREA", (1.2, -2.6, 2.5), 90, "#ffffff", 2., (0, .6, .9))); W.nummern(); return W


WELTEN = dict(hof=hof, stube=stube, tisch=tisch, himmel=himmel, heute=heute)
