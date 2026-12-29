"""Kulissen für DER MANN AUF DEM DACHBODEN: das aufgeschnittene Haus (Dachboden, Küche, Keller übereinander), Kellertreppe und Schlafzimmer.
x nach rechts, −y zum Zuschauer (offene Seite), z nach oben. Küchenboden z = 0, Dachboden z = 2.54, Kellerboden z = −2.6."""
import math

import bpy
import numpy as np
from mathutils import Euler, Matrix, Vector

import bau as B
import bilder
import kopf as P
import mensch as M
import skelett as SK
from bau import F, bogen, dreh, dunst, ell, kap, kas, kasten, knete, kugel, licht_mat, mat, nur, ring, rohr, weg, zus, zyl

SCHRIFTD = bilder.HIER + "/assets/fonts/Anton-Regular.ttf"; T = bilder.T; X0, X1, YV, YH = -2.2, 2.2, -1.7, 1.5; DACH, KELL = 2.54, -2.6
SPALT = (.12, -.05)                                                              # Ritze in der Decke über dem Küchentisch


def tx(n, sx=1., sy=None, rau=.85, beule=.05, leucht=0.): return mat("#ffffff", rau, beule, 40, bild=T + n + ".png", wieder=(sx, sy or sx), leucht=leucht, name="t_" + n)
def holz(f="#7a4a2c", b=.22): return mat(f, .75, b, 22)


def uvplan(o, i=0, j=1, v=(0., 0.)):
    """ebene Bildkoordinaten in Metern entlang der Achsen i und j"""
    me = o.data; li = np.empty(len(me.loops), np.int32); me.loops.foreach_get("vertex_index", li); co = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get("co", co); co = co.reshape(-1, 3); L = me.uv_layers.get("UVMap") or me.uv_layers.new(name="UVMap"); L.data.foreach_set("uv", (co[li][:, (i, j)] + np.array(v)).astype(np.float32).ravel()); return o


def tafel(name, b, h, m, ort, rot=(90, 0, 0), eltern=None):
    """Rechteck mit ganzem Bild darauf (steht, zeigt nach −y)"""
    o = B.objekt(name, [(-b / 2, -h / 2, 0), (b / 2, -h / 2, 0), (b / 2, h / 2, 0), (-b / 2, h / 2, 0)], [(0, 1, 2, 3)], m, eltern, ort, False); L = o.data.uv_layers.new(name="UVMap"); L.data.foreach_set("uv", [0, 0, 1, 0, 1, 1, 0, 1]); o.rotation_euler = [math.radians(a) for a in rot]; return o


def vorhang(name, x0, x1, z0, z1, y, m, n=7, a=.022, raffen=0.):
    X = np.linspace(0, 1, n * 8); Z = np.linspace(0, 1, 12); V = []
    for z in Z:
        e = 1 - raffen * math.sin(math.pi * min(1, (1 - z) * 1.3)) ** 2
        for x in X: V.append((x0 + (x1 - x0) * x * e, y + a * math.sin(x * n * 2 * math.pi) * (.5 + .5 * (1 - z)), z0 + (z1 - z0) * z))
    k = len(X); o = B.objekt(name, V, [(j * k + i, j * k + i + 1, (j + 1) * k + i + 1, (j + 1) * k + i) for j in range(11) for i in range(k - 1)], m); return uvplan(o, 0, 2)


def fenster(name, ort, b, h, bild, W=None):
    x, y, z = ort; r = holz("#d8cfb8", .1); tafel(name + "_himmel", b, h, tx(bild, leucht=1.), (x, y - .012, z)).pass_index = 298; [kasten(f"{name}_r{i}", g, r, (x + dx, y - .04, z + dz), .008) for i, (g, dx, dz) in enumerate((((b + .14, .07, .07), 0, h / 2 + .03), ((b + .22, .14, .05), 0, -h / 2 - .03), ((.07, .07, h + .08), -b / 2 - .03, 0), ((.07, .07, h + .08), b / 2 + .03, 0), ((.032, .04, h), 0, 0), ((b, .04, .032), 0, h * .16)))]
    knete(name + "_schnee", zus(.03, *[ell((x - b / 2 + b * (i + .5) / 6, y - .03, z - h / 2 + .005), (.10, .025, .028 + .010 * (i % 3))) for i in range(6)]), mat("#e8eeff", .9, .2), .008)


def flocken(name, n, lo, hi, r=.012, seed=1):
    """Schneeflocken als ein Netz; schneit() setzt sie je Bild neu"""
    g = np.random.default_rng(seed); o = B.objekt(name, np.zeros((n * 6, 3)), np.concatenate([np.array([(0, 2, 4), (2, 1, 4), (1, 3, 4), (3, 0, 4), (2, 0, 5), (1, 2, 5), (3, 1, 5), (0, 3, 5)]) + 6 * i for i in range(n)]), licht_mat("#e8eeff", .9)); o["fl"] = 1; o.pass_index = 299; return dict(o=o, p=g.random((n, 3)), v=g.uniform(.7, 1.3, n), w=g.uniform(0, 6.28, n), r=g.uniform(.5, 1.2, n) * r, lo=np.array(lo, float), hi=np.array(hi, float))


def schneit(f, t, wind=.12, tempo=.55):
    s = f["hi"] - f["lo"]; p = f["p"] * s; p[:, 2] = (p[:, 2] - t * tempo * f["v"]) % s[2]; p[:, 0] = (p[:, 0] + t * wind + .06 * np.sin(t * 1.7 + f["w"])) % s[0]; p += f["lo"]; e = np.array([(1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1)], float); V = (p[:, None] + e[None] * f["r"][:, None, None]).reshape(-1, 3); f["o"].data.vertices.foreach_set("co", V.astype(np.float32).ravel()); f["o"].data.update()


def topf(name, r, h, f, ort, eltern=None, deckel=False):
    m = mat(f, .3, .04, glanz=.4); g = B.leer(name, ort, eltern); dreh(name + "_k", [(0, 0), (r * .92, 0), (r, .02), (r, h), (r * 1.04, h + .006), (r * 1.0, h + .012), (r * .95, h), (r * .95, .02), (0, .02)], m, eltern=g, n=44, zu=False)
    for x in (-1, 1): rohr(f"{name}_h{x}", bogen((x * r, -.05, h * .78), (x * (r + .075), 0, h * .80), (x * r, .05, h * .78), 9), .011, mat("#2a2024", .4, .05), g, 8)
    return g


def teller(name, ort, r=.15, eltern=None, f="#efe9da"):
    g = B.leer(name, ort, eltern); dreh(name + "_k", [(0, .004), (r * .55, .004), (r * .66, .010), (r, .030), (r * 1.01, .034), (r * .98, .036), (r * .66, .018), (r * .55, .012), (0, .012)], mat(f, .28, .02, glanz=.4), eltern=g, n=48, zu=False); B.dreh(name + "_rand", [(r * .90, .0312), (r * .95, .0345), (r * .955, .0352), (r * .895, .0318)], mat("#3f6a9a", .3, 0), eltern=g, n=48, zu=False); return g


def suppe(name, ort, r=.095, eltern=None):
    g = B.leer(name, ort, eltern); dreh(name + "_s", [(0, .026), (r * 1.15, .026), (r * 1.18, .022)], mat("#c8431f", .15, .10, 30, glanz=.6), eltern=g, n=40, zu=False); q = np.random.default_rng(3)
    for i in range(9): a, d = q.uniform(0, 6.28), r * math.sqrt(q.uniform(.02, .8)); (knete(f"{name}_e{i}", kas((d * math.cos(a), d * math.sin(a), .029), (.011, .010, .008), .004, (0, 0, q.uniform(0, 90))), mat(("#e8a83a", "#d8c07a", "#5f8f3a")[i % 3], .5, .1), .003, g))
    return g


def kloesse(name, ort, eltern=None):
    """drei Klöße mit Soße, daneben ein Haufen Rotkohl"""
    g = B.leer(name, ort, eltern, (0, 0, 0)); m = mat("#e8d29a", .6, .5, 38); K_ = ((.018, -.066, .054), (.088, .016, .054), (-.004, .046, .056)); [knete(f"{name}_k{i}", ell(o, (.054, .052, .046)), m, .005, g) for i, o in enumerate(K_)]; q = np.random.default_rng(4); so = [ell((.012, 0, .018), (.128, .122, .012))]
    for x, y, z in K_:
        so.append(ell((x, y, z + .031), (.043, .041, .019)))
        for j in range(6): w = j * math.pi / 3 + q.uniform(-.3, .3); c, s_ = math.cos(w), math.sin(w); so.append(kap((x + .034 * c, y + .033 * s_, z + .030), (x + .054 * c, y + .052 * s_, z + .012 - .034 * q.uniform(.1, 1.)), .011, .0085))
    knete(name + "_sosse", zus(.010, *so), mat("#6a3318", .2, .1, glanz=.7), .0035, g)
    for f in (0, 1):                                                              # Rotkohl: lose Streifen
        S_ = []
        for i in range(26): d, w, r = .058 * math.sqrt(q.uniform(0, 1)), q.uniform(0, 6.28), q.uniform(0, 6.28); x, y = -.098 + d * math.cos(w), -.012 + 1.25 * d * math.sin(w); z = .024 + .046 * (1 - (d / .062) ** 2) + q.uniform(0, .008); k = np.array((math.cos(r), math.sin(r), 0)) * .017; o = np.array((x, y, z)); S_ += [kap(o - k - (0, 0, .006), o, .0050, .0056), kap(o, o + k * .8 + np.array((-k[1], k[0], 0)) * .5 - (0, 0, .005), .0056, .0046)]
        knete(f"{name}_kohl{f}", zus(.0015, *S_), mat(("#7a2468", "#a03c88")[f], .35, .15, glanz=.4), .0026, g)
    [knete(f"{name}_p{i}", ell((K_[2][0] + x, K_[2][1] + y, K_[2][2] + .054), (.012, .007, .004), (0, 0, i * 50)), mat("#4f8a35", .6, .2), .003, g) for i, (x, y) in enumerate(((0, 0), (.016, .010), (-.014, .012)))]; return g


def torte(name, ort, eltern=None, m_=1.):
    """riesiges Stück Kirschtorte: Keil, Spitze zum Zuschauer"""
    g = B.leer(name, ort, eltern); g.scale = (m_,) * 3; w = math.radians(24); R_ = .26
    def keil(z0, z1, r=R_, k=.004):
        n1, n2 = np.array((math.cos(w), math.sin(w))), np.array((-math.cos(w), math.sin(w)))
        return F(lambda p: np.maximum.reduce([p[:, 0] * n1[0] - (p[:, 1] + .12) * n1[1], p[:, 0] * n2[0] - (p[:, 1] + .12) * n2[1], np.hypot(p[:, 0], p[:, 1] + .12) - r, z0 - p[:, 2], p[:, 2] - z1]) - k, (-.2, -.16, z0 - .01), (.2, .18, z1 + .01))
    br, cr, ki = mat("#4a2414", .9, .7, 60), mat("#fbf3e2", .5, .15, 30), mat("#a8141c", .2, .3, 50, glanz=.7); z = .016
    for i, (d, m) in enumerate(((.030, br), (.022, cr), (.030, br), (.012, ki), (.020, cr), (.030, br), (.026, cr))): knete(f"{name}_l{i}", keil(z, z + d - .003, R_ + (.004 if m is cr else 0)), m, .004, g); z += d
    knete(name + "_haube", zus(.012, *[ell((.030 * math.cos(a) * (1 - .18 * j), .085 + .030 * math.sin(a) * (1 - .18 * j), z + .010 + .015 * j), (.018, .018, .014)) for j in range(3) for a in np.linspace(0, 6.28, 8)[:7]], ell((0, .085, z + .012), (.03, .03, .022))), cr, .004, g); kugel(name + "_kirsche", .026, ki, (0, .085, z + .068), g, 26); rohr(name + "_stiel", bogen((0, .085, z + .090), (.01, .09, z + .125), (.040, .10, z + .145), 9), .0024, mat("#4a6a2a", .6, .1), g, 6); kugel(name + "_glanz", .005, licht_mat("#ffffff", 3.), (-.009, .064, z + .080), g, 10)
    q = np.random.default_rng(2); [knete(f"{name}_r{i}", kas((q.uniform(-.06, .06), q.uniform(-.02, .12), z + .004), (.012, .003, .003), .001, (q.uniform(-20, 20), 0, q.uniform(0, 180))), mat("#3a1a10", .5, .1), .002, g) for i in range(16)]; return g


def ganztorte(name, ort, eltern=None, m_=1.):
    """runde Kirschtorte auf einer Platte; in der Mitte ist noch Platz für die letzte Kirsche (Höhe steht in g["oben"])"""
    g = B.leer(name, ort, eltern); g.scale = (m_,) * 3; br, cr, ki = mat("#4a2414", .9, .7, 60), mat("#fbf3e2", .5, .15, 30), mat("#a8141c", .2, .3, 50, glanz=.7); dreh(name + "_pl", [(0, 0), (.17, 0), (.235, .012), (.242, .020), (.17, .012), (0, .012)], mat("#efe9da", .28, .02, glanz=.4), eltern=g, n=52, zu=False); z = .013
    for i, (d, m, r) in enumerate(((.036, br, .188), (.018, cr, .194), (.036, br, .188), (.018, cr, .194), (.036, br, .188), (.030, cr, .197))): dreh(f"{name}_l{i}", [(0, z), (r - .007, z), (r, z + .006), (r, z + d - .006), (r - .007, z + d), (0, z + d)], m, eltern=g, n=60, zu=False); z += d
    def tupf(n, x, y, r, stufen=3): return knete(n, zus(.010, *[ell((x + r * (1 - .24 * j) * math.cos(b), y + r * (1 - .24 * j) * math.sin(b), z + .008 + .62 * r * j), (r * .68, r * .68, r * .55)) for j in range(stufen) for b in np.linspace(0, 6.28, 8)[:7]], ell((x, y, z + .010), (r * 1.05, r * 1.05, r * .8))), cr, .0045, g)
    for i in range(10): a = i * 2 * math.pi / 10 + .3; x, y = .148 * math.cos(a), .148 * math.sin(a); tupf(f"{name}_s{i}", x, y, .021); kugel(f"{name}_k{i}", .0185, ki, (x, y, z + .050), g, 20); kugel(f"{name}_g{i}", .0036, licht_mat("#ffffff", 3.), (x - .007, y - .0155, z + .058), g, 8)
    tupf(name + "_mitte", 0, 0, .040); q = np.random.default_rng(2); [knete(f"{name}_r{i}", kas((d * math.cos(a), d * math.sin(a), z + .003), (.012, .003, .003), .001, (q.uniform(-20, 20), 0, q.uniform(0, 180))), mat("#3a1a10", .5, .1), .002, g) for i, (d, a) in enumerate(zip(q.uniform(.070, .115, 22), q.uniform(0, 6.28, 22)))]; g["oben"] = z + .072; return g


def kirsche(name, eltern=None):
    g = B.leer(name, (0, 0, 0), eltern); ki = mat("#a8141c", .2, .3, 50, glanz=.7); kugel(name + "_k", .026, ki, (0, 0, 0), g, 26); rohr(name + "_s", bogen((0, 0, .022), (.008, .004, .058), (.030, .012, .085), 9), .0024, mat("#4a6a2a", .6, .1), g, 6); kugel(name + "_g", .005, licht_mat("#ffffff", 3.), (-.009, -.021, .012), g, 10); return g


def pfannkuchen(name, ort, eltern=None, n=8):
    """schiefer Turm aus Pfannkuchen, oben läuft Kirschsoße herunter"""
    g = B.leer(name, ort, eltern); q = np.random.default_rng(7); z = .012
    for i in range(n): r = .105 + q.uniform(-.006, .006); dreh(f"{name}_p{i}", [(0, 0), (r - .012, 0), (r, .008), (r - .010, .018), (0, .018)], mat(("#d8a050", "#c88a3a")[i % 2], .7, .35, 22), (q.uniform(-.010, .010), q.uniform(-.010, .010), z), g, (q.uniform(-2, 2), q.uniform(-2, 2), 0), 40, False); z += .018
    knete(name + "_so", zus(.012, ell((0, 0, z + .002), (.074, .070, .012)), *[kap((.062 * math.cos(a), .062 * math.sin(a), z), (.112 * math.cos(a), .112 * math.sin(a), z - l), .014, .010) for a, l in ((-2.2, .070), (-1.5, .115), (-.8, .055), (.3, .06), (2.6, .05))]), mat("#8a1420", .15, .1, glanz=.8), .004, g); return g


def stuhl(name, ort, f="#6a3a22", dreh_=0.):
    g = B.leer(name, ort, rot=(0, 0, dreh_)); m = holz(f); [kasten(f"{name}_b{i}", (.045, .045, .46 if y < 0 else 1.02), m, (x * .19, y * .19, .23 if y < 0 else .51), .01, g) for i, (x, y) in enumerate(((-1, -1), (1, -1), (-1, 1), (1, 1)))]; kasten(name + "_sitz", (.45, .44, .04), m, (0, 0, .46), .015, g); [kasten(f"{name}_l{i}", (.36, .025, .07), m, (0, .19, z), .01, g) for i, z in enumerate((.66, .80, .95))]; return g


def riegel(name, ort, eltern=None, l=.34):
    """schwerer Eisenriegel; zurück kommt die Stange, die geschoben wird (x)"""
    g = B.leer(name, ort, eltern); e, d = mat("#5c5f68", .4, .35, 40), mat("#3a3c44", .45, .3, 40); kasten(name + "_platte", (l * .82, .014, .115), d, (-.05, 0, 0), .006, g); [kasten(f"{name}_b{i}", (.042, .060, .088), e, (x, -.030, 0), .010, g) for i, x in enumerate((-l * .36, .02))]; [kugel(f"{name}_n{i}", .009, e, (x, -.010, z), g, 10) for i, (x, z) in enumerate((x, z) for x in (-l * .43, .07) for z in (-.042, .042))]
    kasten(name + "_fang", (.055, .070, .100), e, (l * .62, -.030, 0), .010, g); s = B.leer(name + "_stange", (0, 0, 0), g); st = zyl(name + "_st", .019, l * 1.12, mat("#8a8f9a", .3, .15, 30, glanz=.3), (-l * .46, -.036, 0), s, (0, 90, 0), .005, 20); zyl(name + "_griff", .012, .075, mat("#8a8f9a", .3, .15, 30, glanz=.3), (-l * .16, -.045, 0), s, (90, 0, 0), .005, 14); kugel(name + "_knauf", .022, mat("#c23a2e", .3, .1, glanz=.5), (-l * .16, -.128, 0), s, 18); return s


class Welt:
    def __init__(s, name): s.name, s.L, s.fig, s.R, s.T = name, {}, {}, {}, 0.
    def lampen(s, gruppe, *L): s.L.setdefault(gruppe, []).extend((o, o.data.energy) for o in L)
    def licht(s, **g):
        for k, L in s.L.items():
            f = g.get(k, 0.)
            for o, e in L: o.hide_render = f <= 0; o.data.energy = e * f
    def nummern(s):
        n = 300
        for o in bpy.data.objects:
            if o.type in ("MESH", "FONT") and not o.pass_index: o.pass_index = n; n += 1
    def nur_figuren(s, *an):
        for k, f in s.fig.items(): f.zeig(k in an)


def zeig(an, *O):
    for o in O:
        if isinstance(o, (list, tuple)): zeig(an, *o); continue
        o.hide_render = not an
        for c in o.children_recursive: c.hide_render = not an


# ------------------------------------------------------------------ Haus: drei Stockwerke
def kueche(W):
    R = W.R; kasten("k_boden", (4.4, 3.2, .05), tx("dielen_q", .62), (0, -.1, -.025), 0, uv=True); wa = kasten("k_wand", (4.4, .05, 2.5), tx("tapete_kueche", .80), (0, YH + .025, 1.25), 0, uv=True); [kasten(f"k_seite{x}", (.05, 3.2, 2.5), tx("tapete_kueche", .80), (x * 2.225, -.1, 1.25), 0, uv=True) for x in (-1, 1)]
    kasten("k_sockel", (4.4, .03, .14), holz("#5a3020"), (0, YH - .012, .07), .008); [kasten(f"k_sockel{x}", (.03, 3.2, .14), holz("#5a3020"), (x * 2.19, -.1, .07), .008) for x in (-1, 1)]; kasten("k_kacheln", (1.75, .016, .78), tx("kacheln", 1.25), (1.31, YH - .008, 1.22), 0, uv=True); kasten("k_kachell", (1.79, .03, .03), holz("#8a4a2a"), (1.31, YH - .012, 1.625), .008)
    # Kellertür mit drei Riegeln
    g = R["kellertuer"] = B.leer("k_tuer", (-1.88, YH - .055, 0)); kasten("k_tuerblatt", (.86, .05, 1.962), tx("tuer_keller", 1 / .86, .5), (.43, 0, 1.019), .006, g, uv=True); [kasten(f"k_band{i}", (.80, .012, .085), mat("#3a3c44", .45, .3, 40), (.42, -.030, z), .004, g) for i, z in enumerate((.28, 1.78))]; [kugel(f"k_niet{i}{j}", .010, mat("#5c5f68", .4, .2), (.08 + .11 * j, -.037, z), g, 10) for i, z in enumerate((.28, 1.78)) for j in range(7)]
    kasten("k_dunkel", (.84, .01, 2.0), mat("#050308", 1, 0), (-1.45, YH - .008, 1.0), 0); R["schein"] = kasten("k_schein", (.80, .012, .030), licht_mat("#ff3a1c", 2.2), (-1.45, YH - .040, .016), 0); R["schatten_tuer"] = [kasten(f"k_schatt{i}", (.10, .02, .034), mat("#050308", 1, 0), (-1.45, YH - .062, .014), .004) for i in range(2)]
    ra = holz("#4a241c"); [kasten(f"k_tr{i}", m, ra, o, .01) for i, (m, o) in enumerate((((.11, .09, 2.12), (-1.945, YH - .035, 1.06)), ((.11, .09, 2.12), (-.955, YH - .035, 1.06)), ((1.12, .10, .13), (-1.45, YH - .035, 2.10))))]; R["riegel"] = [riegel(f"k_riegel{i}", (-1.135, YH - .092, z)) for i, z in enumerate((1.52, 1.06, .60))]
    q = np.random.default_rng(6); [rohr(f"k_kratz{i}", bogen((-1.62 + .035 * i, YH - .082, .30 + q.uniform(0, .05)), (-1.60 + .035 * i, YH - .083, .20), (-1.63 + .035 * i + q.uniform(-.02, .02), YH - .082, .10), 7), [.001, .003, .0035, .0035, .003, .002, .001], mat("#e0a888", .9, 0), None, 5) for i in range(5)]
    # Herd mit großem Topf
    h = B.leer("k_herd", (1.32, 1.17, 0)); em, du = mat("#e4dcc0", .3, .06, glanz=.4), mat("#26222a", .4, .1); kasten("k_herdk", (.78, .60, .84), em, (0, 0, .46), .03, h); kasten("k_herdp", (.82, .63, .035), du, (0, 0, .895), .01, h); kasten("k_ofen", (.60, .02, .42), em, (0, -.305, .40), .02, h); R["ofenlicht"] = kasten("k_ofenf", (.42, .012, .20), licht_mat("#ff8a2c", 1.5), (0, -.318, .40), .02, h); rohr("k_griff", [(-.24, -.35, .575), (.24, -.35, .575)], .014, mat("#b8b8b0", .25, .05, glanz=.5), h, 10); [zyl(f"k_knopf{i}", .028, .03, mat("#a8322e", .35, .05, glanz=.4), (-.27 + .135 * i, -.300, .755), h, (90, 0, 0), .006, 18) for i in range(5)]
    fl = [(ell((.105 * math.cos(a), .105 * math.sin(a), .035), (.018, .018, .035))) for a in np.linspace(0, 6.28, 12)[:11]]; R["flamme"] = knete("k_flamme", zus(.012, *fl), licht_mat("#5a9aff", 1.7), .006, h, (-.17, -.02, .915)); [kasten(f"k_rost{i}", (.40, .016, .016), du, (-.17, -.02, .968), .004, h, (0, 0, i * 60)) for i in range(3)]; t = R["topf"] = topf("k_topf", .215, .30, "#3f7f96", (-.17, -.02, .975), h); R["topfsuppe"] = zyl("k_topfs", .200, .02, mat("#c8431f", .15, .35, 14, glanz=.7), (0, 0, .235), t, (0, 0, 0), .004, 40); R["blasen"] = [kugel(f"k_blase{i}", .024, mat("#d8562c", .15, .05, glanz=.7), (0, 0, .25), t, 16) for i in range(7)]; topf("k_topf2", .11, .13, "#c23a2e", (.21, .06, .92), h); rohr("k_rohr", [(.30, .20, .9), (.30, .24, 1.6), (.30, .26, 2.45)], .062, mat("#5c5f68", .5, .3, 20), h, 18)
    # Anrichte mit Brotkasten, Telefon, Radio
    a = B.leer("k_anrichte", (.02, 1.23, 0)); g2 = holz("#4f7f72", .12); kasten("k_ank", (1.30, .50, .82), g2, (0, 0, .44), .015, a); kasten("k_anp", (1.36, .54, .045), holz("#8a5230"), (0, 0, .872), .012, a); [kasten(f"k_ant{i}", (.38, .02, .56), mat("#5f9284", .5, .08), (-.42 + .42 * i, -.255, .42), .015, a) for i in range(3)]; [kugel(f"k_ang{i}", .020, mat("#d8b04a", .25, .05, glanz=.5), (-.27 + .42 * i, -.285, .50), a, 14) for i in range(3)]
    b = R["brotkasten"] = B.leer("k_brot", (-.36, 0, .895), a); bk = mat("#d8a24a", .5, .15, 20); knete("k_brotk", weg(.006, zus(.0, kas((0, 0, .105), (.215, .135, .105), .05)), kas((0, -.10, .12), (.195, .16, .080), .03)), bk, .006, b); R["brotdeckel"] = kasten("k_brotd", (.40, .012, .17), bk, (0, .02, .215), .006, b, (78, 0, 0)); kr = mat("#b8702c", .8, .5, 26); R["laib"] = knete("k_laib", zus(.02, ell((.02, -.01, .085), (.135, .075, .068)), *[kap((-.05 + .055 * i, -.045, .140), (-.03 + .055 * i, .040, .140), .010) for i in range(3)]), kr, .005, b); B.schrift("k_brots", "BROT", mat("#5a2a18", .6, 0), .055, (0, -.137, .040), eltern=b)
    f = R["telefon"] = B.leer("k_tel", (.30, -.02, .895), a, (0, 0, -32)); ro = mat("#b3262a", .25, .04, glanz=.6); knete("k_telk", zus(.03, kas((0, 0, .035), (.105, .085, .034), .02), kas((0, .020, .085), (.070, .045, .035), .02)), ro, .005, f); W_ = B.leer("k_telw", (0, -.056, .092), f, (42, 0, 0)); zyl("k_wahl", .056, .012, mat("#e8dcc0", .3, .03), (0, 0, 0), W_, (0, 0, 0), .004, 36); R["waehl"] = B.leer("k_waehl", (0, 0, .010), W_); [zyl(f"k_loch{i}", .0085, .006, mat("#1c1418", .5, 0), (.039 * math.cos(math.radians(40 + 30 * i)), .039 * math.sin(math.radians(40 + 30 * i)), .002), R["waehl"], (0, 0, 0), .001, 14) for i in range(10)]; zyl("k_wmitte", .018, .008, ro, (0, 0, .010), W_, (0, 0, 0), .002, 24)
    hoer = R["hoerer"] = B.leer("k_hoer", (0, .020, .140), f); R["spirale"] = rohr("k_spirale", [(.112 + .42 * u, .02 * math.sin(3 * u) + .011 * math.sin(u * 190), -.02 - .03 * u + .011 * math.cos(u * 190)) for u in np.linspace(0, 1, 420)], .0034, mat("#1c1418", .5, 0), hoer, 6); knete("k_hoerk", zus(.018, kap((-.075, 0, .012), (.075, 0, .012), .016), ell((-.095, 0, -.004), (.033, .033, .026)), ell((.095, 0, -.004), (.033, .033, .026))), ro, .004, hoer); rohr("k_kabel", [(-.10 - .02 * math.cos(q_ * 9), .02 + .012 * math.sin(q_ * 9), .02 + .0 * q_) for q_ in np.linspace(0, 6.28, 90)][:1] + [(-.11 - .07 * u + .014 * math.cos(u * 70), .03 + .014 * math.sin(u * 70), .035 - .02 * u) for u in np.linspace(0, 1, 80)], .004, mat("#1c1418", .5, 0), f, 6)
    r = B.leer("k_radio", (.53, .08, .895), a); kasten("k_radk", (.20, .13, .16), holz("#7a4326"), (0, 0, .08), .03, r); [zyl(f"k_radl{i}", .036, .01, mat("#d8c59a", .6, .3, 90), (-.035 + .075 * i, -.066, .10 if not i else .06), r, (90, 0, 0), .003, 26) for i in range(1)]; [zyl(f"k_radk{i}", .012, .016, mat("#d8b04a", .3, 0), (.030 + .035 * i, -.066, .055), r, (90, 0, 0), .003, 16) for i in range(2)]; kasten("k_radsk", (.075, .006, .030), licht_mat("#ffd070", 1.1), (.045, -.067, .110), .003, r)
    # Fenster, Regal, Uhr, Kalender, Kleinkram
    fenster("k_fen", (.02, YH - .002, 1.72), .84, .92, "himmel_nacht"); R["himmel"] = bpy.data.objects["k_fen_himmel"]; m = tx("karo_rot", 3.2); vorhang("k_vor1", -.52, -.12, 1.22, 2.26, YH - .105, m, 5, .020, .45); vorhang("k_vor2", .56, .16, 1.22, 2.26, YH - .105, m, 5, .020, .45); vorhang("k_vor3", -.56, .60, 2.08, 2.30, YH - .125, m, 11, .016); rohr("k_stange", [(-.62, YH - .11, 2.29), (.66, YH - .11, 2.29)], .014, holz("#5a3020"), None, 10)
    rg = B.leer("k_regal", (1.42, YH - .10, 1.90)); kasten("k_reg", (1.30, .20, .035), holz("#7a4326"), (0, 0, 0), .008, rg); [zyl(f"k_dose{i}", .055, .13, mat(f_, .5, .1), (-.56 + .135 * i, 0, .018), rg, (0, 0, 0), .012, 26) for i, f_ in enumerate(("#c23a2e", "#e4dcc0", "#3f7f96", "#d8a24a"))]; [dreh(f"k_steh{i}", [(0, 0), (.095, .0), (.13, .02), (.128, .026), (.09, .010), (0, .010)], mat("#efe9da", .28, .02, glanz=.4), (.10 + .165 * i, .055, .135), rg, (76, 0, 0), 36, False) for i in range(3)]
    st = mat("#5c5f68", .35, .15, glanz=.3)
    for i, (l, r_) in enumerate(((.20, .10), (.17, .078), (.24, .052))): g3 = B.leer(f"k_pf{i}", (.86 + .27 * i, YH - .035, 1.56)); rohr(f"k_pfs{i}", [(0, 0, .03), (0, 0, -l)], .010, mat("#2a2024", .5, .1), g3, 8); zyl(f"k_pfk{i}", r_, .035, st, (0, .012, -l - r_), g3, (90, 0, 0), .008, 34)
    u = B.leer("k_uhr", (-.62, YH - .02, 2.02)); zyl("k_uhrk", .165, .045, holz("#7a4326"), (0, 0, 0), u, (90, 0, 0), .012, 44); tafel("k_uhrz", .26, .26, tx("uhr", 1.), (0, -.047, 0), eltern=u); R["zeiger"] = [kasten(f"k_z{i}", (.010 - .003 * i, .004, .075 + .03 * i), mat("#1c1418", .5, 0), (0, -.052 - .004 * i, 0), .001, u) for i in range(2)]; [setattr(z, "location", (0, z.location.y, 0)) for z in R["zeiger"]]
    for i, z in enumerate(R["zeiger"]): z.data.transform(Matrix.Translation((0, 0, .030 + .012 * i)))
    tafel("k_kal", .30, .40, tx("kalender", 1.), (2.196, .62, 1.62), (90, 0, -90)); [knete(f"k_knob{i}", zus(.01, ell((-.68 + .02 * math.sin(i * 2.4), YH - .07 + .015 * math.cos(i * 2.4), 1.66 - .055 * i), (.028, .028, .030))), mat("#efe6d8", .7, .2, 40), .006) for i in range(6)]; rohr("k_knobs", [(-.68, YH - .06, 1.85), (-.68, YH - .06, 1.34)], .008, mat("#b8a070", .9, .3), None, 6)
    # Haustür rechts, mit Kette und Schloss
    h2 = B.leer("k_haust", (2.165, -.62, 0), rot=(0, 0, -90)); kasten("k_htb", (.88, .05, 2.02), tx("tuer_haus", 1 / .88, .5), (0, 0, 1.01), .006, h2, uv=True); [kasten(f"k_htr{i}", m_, holz("#4a3020"), o, .01, h2) for i, (m_, o) in enumerate((((.11, .10, 2.14), (-.50, 0, 1.07)), ((.11, .10, 2.14), (.50, 0, 1.07)), ((1.12, .11, .13), (0, 0, 2.13))))]; tafel("k_htf", .34, .30, tx("himmel_nacht", 1., leucht=.8), (0, -.031, 1.62), eltern=h2); [kasten(f"k_htq{i}", m_, holz("#4a3020"), o, .006, h2) for i, (m_, o) in enumerate((((.40, .03, .035), (0, -.035, 1.785)), ((.40, .03, .035), (0, -.035, 1.455)), ((.035, .03, .36), (-.185, -.035, 1.62)), ((.035, .03, .36), (.185, -.035, 1.62)), ((.02, .02, .30), (0, -.036, 1.62))))]
    ei = mat("#8a8f9a", .3, .15, glanz=.3); K = [(-.43 + .078 * i, -.055 - .012 * (i % 2), 1.10 + .10 * abs(i - 5.5) / 5.5 - .06) for i in range(12)]
    for i, k in enumerate(K): dreh(f"k_ket{i}", [(.034 + .0085 * math.cos(w), .0085 * math.sin(w)) for w in np.linspace(0, 6.28, 11)], ei, k, h2, (90 if i % 2 else 20, 0, 0), 22, False).scale = (1.45, 1, 1)
    s = R["schloss"] = B.leer("k_schl", (0, -.10, .93), h2); knete("k_schlk", kas((0, 0, 0), (.082, .034, .070), .020), mat("#d8a83a", .28, .1, 30, glanz=.5), .005, s); rohr("k_schlb", bogen((-.050, 0, .06), (-.055, 0, .125), (0, 0, .135), 10).tolist() + bogen((0, 0, .135), (.055, 0, .125), (.050, 0, .06), 10)[1:].tolist(), .013, ei, s, 12); zyl("k_schll", .014, .004, mat("#1c1418", .6, 0), (0, -.0335, .006), s, (90, 0, 0), .001, 18); kasten("k_schll2", (.010, .004, .032), mat("#1c1418", .6, 0), (0, -.0355, -.016), .001, s); kugel("k_htk", .034, mat("#d8b04a", .25, .05, glanz=.5), (.36, -.075, 1.02), h2, 22)
    # Tisch in der Mitte, Lampe darüber
    t = B.leer("k_tisch", (.12, -.32, 0)); [kasten(f"k_tb{i}", (.06, .06, .72), holz(), (x * .52, y * .30, .36), .01, t) for i, (x, y) in enumerate(((-1, -1), (1, -1), (-1, 1), (1, 1)))]; tu = tx("karo_blau", 3.0); kasten("k_tpl", (1.24, .80, .02), tu, (0, 0, .742), .008, t, uv=True); n = 160; um = np.linspace(0, 1, n, endpoint=False); L = 2 * (1.24 + .80); V = []
    for z in np.linspace(0, 1, 6):
        for a_ in um * L:
            x, y, nx, ny = (a_ - .62, -.40, 0, -1) if a_ < 1.24 else (.62, a_ - 1.64, 1, 0) if a_ < 2.04 else (.62 - (a_ - 2.04), .40, 0, 1) if a_ < 3.28 else (-.62, .40 - (a_ - 3.28), -1, 0); w = .006 + (.012 + .020 * math.sin(a_ * 21)) * z; V.append((x + nx * w, y + ny * w, .750 - .26 * z))
    o = B.objekt("k_tuch", V, [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(5) for i in range(n)], tu, t); L_ = o.data.uv_layers.new(name="UVMap"); uv = [(((i + d) / n * L), -.26 * (j + e) / 5) for j in range(5) for i in range(n) for d, e in ((0, 0), (1, 0), (1, 1), (0, 1))]; L_.data.foreach_set("uv", np.array(uv, np.float32).ravel()); R["tisch"] = t
    R["t_teller"] = teller("k_ttel", (0, -.13, .752), .165, t); R["t_suppe"] = suppe("k_tsup", (0, -.13, .752), .108, t); R["t_torte"] = torte("k_ttor", (0, -.10, .765), t, .95); R["t_brot"] = knete("k_tbrot", zus(.01, *[ell((-.33 + .05 * i, .02 + .015 * i, .775 + .012 * i), (.050, .042, .012), (0, 8, 20 * i)) for i in range(3)]), kr, .005, t); zyl("k_glas", .034, .10, mat("#cfe6ee", .1, 0, klar=.35), (.30, .02, .752), t, (0, 0, 0), .004, 26, .040); zyl("k_saft", .030, .066, mat("#e8902a", .2, 0), (.30, .02, .756), t, (0, 0, 0), .003, 24, .036); stuhl("k_stuhl", (.12, .36, 0))
    l = R["haenge"] = B.leer("k_lampe", (.40, -.30, 2.5)); rohr("k_lk", [(0, 0, 0), (0, 0, -.52)], .006, mat("#1c1418", .6, 0), l, 6); dreh("k_ls", [(.035, 0), (.06, -.02), (.185, -.15), (.19, -.16), (.178, -.152), (.055, -.03), (.03, -.012)], mat("#d8562c", .4, .05, glanz=.3), (0, 0, -.50), l, n=44, zu=False); kugel("k_lb", .045, licht_mat("#ffe2a0", 4.5), (0, 0, -.62), l, 20)
    # Leiter zum Dachboden; davor steht abends der Teller
    le = R["leiter"] = B.leer("k_leiter", (-1.66, -1.02, 0), rot=(-15.5, 0, 0)); lh = holz("#9a6238", .3); [kasten(f"k_lh{x}", (.055, .085, 2.70), lh, (x * .25, 0, 1.35), .012, le) for x in (-1, 1)]; R["sprossen"] = [kasten(f"k_sp{i}", (.50, .095, .034), lh, (0, 0, .24 + .285 * i), .010, le) for i in range(9)]
    s = B.leer("k_stelle", (-1.02, -1.22, 0)); R["h_stelle"] = s; R["h_teller"] = teller("k_htel", (0, 0, .002), .185, s); R["h_suppe"] = suppe("k_hsup", (0, 0, .002), .122, s); R["h_kloss"] = kloesse("k_hklo", (0, 0, .012), s); R["h_torte"] = torte("k_htor", (0, .01, .014), s, 1.18); lo = B.leer("k_loe", (.24, -.02, .008), s, (0, 0, 12)); knete("k_loef", zus(.008, ell((0, .10, .006), (.024, .034, .007)), kap((0, .07, .006), (0, -.10, .010), .0055, .0085)), mat("#b8bcc4", .2, .03, glanz=.5), .003, lo); q = np.random.default_rng(9); R["h_kruemel"] = [knete(f"k_kru{i}", ell((0, 0, 0), (.006, .005, .004)), kr, .002, s, (.13 * q.uniform(-1, 1), .13 * q.uniform(-1, 1), .018)) for i in range(16)]
    R["zeitung"] = B.leer("k_zeit", (0, 0, 0)); zb = tx("zeitung", 1.); zz = [tafel("k_zv", .42, .57, zb, (0, 0, 0), eltern=R["zeitung"])]; R["zeitblatt"] = zz[0]
    gw = R["gegenwand"] = B.leer("k_gegen", (0, YV - .10, 0)); kasten("k_gw", (4.4, .04, 2.5), tx("tapete_kueche", .80), (0, 0, 1.25), 0, gw, uv=True); kasten("k_gwr", (1.5, .20, .04), holz("#7a4326"), (.9, .12, 1.92), .008, gw); [zyl(f"k_gwd{i}", .06, .14, mat(f_, .5, .1), (.35 + .17 * i, .12, 1.94), gw, (0, 0, 0), .012, 26) for i, f_ in enumerate(("#3f7f96", "#d8a24a", "#c23a2e", "#e4dcc0", "#5f9284", "#d8562c", "#3f7f96"))]; tafel("k_gwb", .5, .66, tx("hochzeit", 1.), (-.35, .03, 1.75), (90, 0, 180), gw); [kasten(f"k_gwq{i}", m_, mat("#d8a83a", .28, .25, 40, glanz=.4), o, .008, gw) for i, (m_, o) in enumerate((((.58, .03, .04), (-.35, .03, 2.09)), ((.58, .03, .04), (-.35, .03, 1.41)), ((.04, .03, .70), (-.62, .03, 1.75)), ((.04, .03, .70), (-.08, .03, 1.75))))]
    # Schnitt durch das Haus: Kanten der Böden und Wände, Balken unter der Decke
    k = holz("#3a2220", .3); [kasten(f"k_kante{i}", m_, k, o, .012) for i, (m_, o) in enumerate((((4.75, .10, .15), (0, YV - .03, -.10)), ((4.75, .10, .17), (0, YV - .03, 2.47)), ((.16, .10, 2.6), (-2.29, YV - .03, 1.2)), ((.16, .10, 2.6), (2.29, YV - .03, 1.2))))]; [kasten(f"k_balken{i}", (.11, 3.1, .10), holz("#5a3626", .3), (x, -.1, 2.45), .012) for i, x in enumerate((-1.02, -.50, .92, 1.60))]
    L = B.lampe; W.lampen("abend", L("la1", "POINT", (.40, -.42, 1.74), 62, "#ffb060", .07), L("la2", "AREA", (.2, -3.3, 1.9), 95, "#ffc890", 1.6, (0, .6, 1.)), L("la3", "AREA", (.02, 1.30, 1.75), 9, "#6a6cff", .7, (.1, -1.2, 1.0))); W.lampen("nacht", L("ln1", "AREA", (-.05, 1.25, 1.95), 60, "#5a78ff", .5, (-.6, -1.4, .2)), L("ln2", "AREA", (1.6, -2.6, 2.2), 30, "#4a5cff", 1.2, (-.6, .8, .9)), L("ln3", "AREA", (-1.45, 1.36, .05), 5., "#ff3a1c", .5, (-1.4, -.6, .1))); W.lampen("morgen", L("lm1", "AREA", (.02, 1.25, 1.9), 85, "#ffd890", .7, (-.9, -1.4, .0)), L("lm2", "AREA", (.6, -3.0, 1.8), 60, "#a8c8ff", 1.6, (-.6, .4, .6))); W.lampen("kocht", L("lk1", "AREA", (1.15, .55, .75), 16, "#ff8a3c", .25, (1.0, .5, 1.8)), L("lk2", "AREA", (.2, -.9, 2.1), 60, "#ffd0a0", .6, (1.1, .9, 1.3)), L("lk3", "AREA", (2.0, .9, 2.0), 32, "#5fd0a0", .4, (1.0, .7, 1.5)))


def spaltbrett(seite):
    """halbes Brett mit ausgebrochener Kante; dazwischen bleibt die Ritze frei"""
    q = np.random.default_rng(5); xs = np.linspace(-.32, .32, 34); za = q.uniform(-1, 1, 34); cx, cy = SPALT
    def g(x): u = np.clip(1 - ((x - cx) / .26) ** 2, 0, None) ** .5; return u * (.031 + .010 * np.interp(x - cx, xs, za * (1 if seite > 0 else -1) * .8 + .2))
    def f(p):
        k = np.maximum(np.maximum(np.abs(p[:, 0] - cx) - .43, np.abs(p[:, 2] - (DACH - .02)) - .02), np.abs(p[:, 1] - cy - seite * .06) - .06); return np.maximum(k, (g(p[:, 0]) + .0012 - seite * (p[:, 1] - cy)) * .8)
    return F(f, (cx - .44, cy - .125, DACH - .045), (cx + .44, cy + .125, DACH + .005))


def dachboden(W):
    R = W.R; cx, cy = SPALT; bt = tx("decke", .66); lo, hi = cy - .12, cy + .12
    for i, (x0, x1, y0, y1) in enumerate(((-2.2, 2.2, -1.7, -1.02), (-2.2, -1.96, -1.02, -.16), (-1.36, 2.2, -1.02, lo), (-2.2, cx - .43, -.16 if False else lo, hi), (cx + .43, 2.2, lo, hi), (-2.2, 2.2, hi, 1.5))):
        if i == 3: x0 = -1.36
        kasten(f"d_boden{i}", (x1 - x0, y1 - y0, .04), bt, ((x0 + x1) / 2, (y0 + y1) / 2, DACH - .02), .002, uv=True)
    kasten("d_boden6", (.84, hi + .02, .04), bt, (-1.78, hi / 2 + .0, DACH - .0205), .002, uv=True); [uvplan(knete(f"d_spalt{s}", spaltbrett(s), bt, .0035), 0, 1, (.3, .2)) for s in (-1, 1)]
    dt = tx("dach", .75); kasten("d_giebel", (4.6, .05, 2.4), dt, (0, YH + .025, DACH + 1.2), 0, uv=True); H, kn = 2.05, .42                                    # Giebelwand
    for x in (-1, 1):
        l = math.hypot(2.25, H - kn); w = math.degrees(math.atan2(H - kn, 2.25)); g = B.leer(f"d_schr{x}", (x * 1.125, -.1, DACH + (H + kn) / 2 + .03), rot=(0, x * w, 0)); kasten(f"d_dach{x}", (l + .1, 3.2, .04), dt, (0, 0, .02), 0, g, uv=True); [kasten(f"d_sparren{x}{i}", (l, .09, .11), holz("#4a3440", .3), (0, -1.2 + .82 * i, -.05), .01, g) for i in range(4)]; kasten(f"d_dachk{x}", (l + .26, .12, .20), holz("#3a2220", .3), (x * .05, -1.62, .02), .012, g)
        [kasten(f"d_ziegel{x}{i}", (.26, .16, .05), mat("#7a3a34", .8, .3), (-l / 2 + .15 + i * .27, -1.64, .14), .012, g, (0, -x * 4, 0)) for i in range(10)]; knete(f"d_schnee{x}", zus(.05, *[ell((-l / 2 + l * (i + .5) / 9, -1.62, .19), (.19, .11, .045 + .015 * (i % 3))) for i in range(9)]), mat("#e8eeff", .9, .2), .014, g); kasten(f"d_knie{x}", (.05, 3.2, kn), dt, (x * 2.225, -.1, DACH + kn / 2), 0, uv=True)
    kasten("d_first", (.12, 3.2, .16), holz("#4a3440", .3), (0, -.1, DACH + H - .10), .01)
    # rundes Fenster mit Mond, Kram
    o = dreh("d_rund", [(.33, 0), (.33, .06), (.40, .06), (.40, 0)], holz("#4a3440"), (.62, YH - .0, DACH + 1.18), None, (90, 0, 0), 48, False); zi = R["rundhimmel"] = B.dreh("d_rundh", [(0, 0), (.33, 0)], tx("himmel_nacht", 1., leucht=1.), (.62, YH - .006, DACH + 1.18), None, (90, 0, 0), 48, False); zi.pass_index = 298; me = zi.data; L_ = me.uv_layers.new(name="UVMap"); co = np.array([v.co[:] for v in me.vertices]); li = [l.vertex_index for l in me.loops]; L_.data.foreach_set("uv", (co[li][:, :2] / 1.0 * np.array((.78, .62)) + np.array((.31, .70))).astype(np.float32).ravel()); [kasten(f"d_kr{i}", m_, holz("#4a3440"), (.62, YH - .04, DACH + 1.18), .005) for i, m_ in enumerate(((.66, .03, .03), (.03, .03, .66)))]
    ma = B.leer("d_matr", (.98, .62, DACH)); knete("d_mat", zus(.03, kas((0, 0, .07), (.86, .36, .062), .05)), M.streif("#b8b4c8", "#7a7098", 7, "x", .5), .012, ma); knete("d_kissen", ell((-.66, .02, .165), (.20, .27, .075)), mat("#c8c4d8", .9, .5, 14), .009, ma); de = knete("d_decke", zus(.05, ell((.22, .10, .15), (.42, .30, .07)), ell((.48, -.12, .15), (.30, .24, .08)), kap((-.10, -.10, .16), (.6, .05, .19), .08)), tx("flicken", 1.3), .010, ma); uvplan(de, 0, 1)
    def kiste(n, b, t_, h, ort, d=0., f="#a8763f", txt=None): g = B.leer(n, ort, rot=(0, 0, d)); kasten(n + "_k", (b, t_, h), mat(f, .9, .15, 20), (0, 0, h / 2), .008, g); [kasten(f"{n}_l{i}", (b / 2 + .012, t_ * .98, .012), mat(f, .9, .15, 20), (s_ * (b / 2 + b * .20), 0, h + .035), .004, g, (0, -s_ * 24, 0)) for i, s_ in enumerate((-1, 1))]; kasten(n + "_b", (.05, t_ + .004, h + .004), mat("#d8b878", .5, 0), (0, 0, h / 2), .002, g); txt and B.schrift(n + "_s", txt, mat("#2a1a18", .9, 0), h * .22, (0, -t_ / 2 - .006, h * .45), eltern=g, breit=b * .84); return g
    kiste("d_k1", .56, .42, .40, (-.72, 1.18, DACH), 6, txt="WEIHNACHTEN"); kiste("d_k2", .48, .40, .34, (-.70, 1.20, DACH + .42), -9, "#94663a", "OMAS SACHEN"); kiste("d_k3", .50, .42, .44, (-1.38, 1.10, DACH), -14, "#9c6c3c"); [kugel(f"d_ku{i}", .055, mat(f_, .15, .02, glanz=.8), (-.92 + .11 * i, 1.08 + .05 * (i % 2), DACH + .43), None, 22) for i, f_ in enumerate(("#c23a2e", "#d8b04a", "#3f7f96"))]
    ko = B.leer("d_koffer", (1.66, 1.16, DACH), rot=(0, 0, -20)); kasten("d_kofk", (.52, .18, .38), mat("#6a3a2a", .6, .2, 24), (0, 0, .19), .04, ko); [kasten(f"d_kofb{i}", (.045, .19, .39), mat("#3a1f18", .6, .1), (x, 0, .19), .02, ko) for i, x in enumerate((-.15, .15))]; rohr("d_kofg", bogen((-.06, 0, .38), (0, 0, .45), (.06, 0, .38), 9), .012, mat("#3a1f18", .6, .1), ko, 8)
    la = R["laterne"] = B.leer("d_lat", (-.42, -.62, DACH)); ei = mat("#2f3038", .4, .2); zyl("d_latb", .075, .035, ei, (0, 0, 0), la, n=26); kugel("d_latl", .040, licht_mat("#ffb050", 6.), (0, 0, .095), la, 18, (1, 1, 1.35)); dreh("d_latg", [(.055, .03), (.068, .09), (.050, .165)], mat("#ffe0a0", .1, 0, klar=.25), eltern=la, n=30, zu=False); dreh("d_latd", [(.062, .165), (.066, .175), (.030, .215), (0, .22)], ei, eltern=la, n=26, zu=False); rohr("d_latg2", bogen((-.075, 0, .02), (0, 0, .42), (.075, 0, .02), 15), .005, ei, la, 6)
    ts = B.leer("d_stapel", (-.98, -.18, DACH)); R["stapel"] = [teller(f"d_st{i}", (.008 * math.sin(i * 2.1), .008 * math.cos(i * 1.7), .030 * i), .125, ts) for i in range(8)]
    for i, (a, b_) in enumerate((((-1.95, 1.45, DACH + .55), (-1.20, 1.46, DACH + 1.25)), ((1.85, 1.45, DACH + .60), (1.25, 1.46, DACH + 1.15)))):                # Spinnweben in den Ecken
        A, C = np.array(a), np.array(b_); E = np.array((a[0], 1.46, DACH + 1.02 if i == 0 else DACH + 1.0)); w_ = mat("#b8b4d0", .9, 0); [rohr(f"d_web{i}{j}", bogen(A + (C - A) * u, (A + C + E) / 3 + (0, 0, -.05), E + (C - E) * u, 9), .0022, w_, None, 4) for j, u in enumerate((.12, .30, .5, .72))]
    seil = R["seil"] = B.leer("d_seil", (0, 0, 0)); Pk = bogen((-1.02, -.35, DACH + 1.02), (-.35, .75, DACH + .20), (.62, 1.42, DACH + 1.04), 6); sm = [mat(f_, .9, .5, 14) for f_ in ("#d8d4e4", "#c2534a", "#d8d4e4", "#4f7fae", "#e6e2f0")]; [knete(f"d_seil{i}", zus(.02, kap(a + (c - a) * .06, (a + c) / 2 + (0, 0, -.02), .030, .046), kap((a + c) / 2 + (0, 0, -.02), a + (c - a) * .94, .046, .030)), sm[i], .008, seil) for i, (a, c) in enumerate(zip(Pk, Pk[1:]))]; [knete(f"d_knot{i}", zus(.012, ell(k_, (.050, .050, .046)), kap(k_, k_ + (.03, -.03, -.13), .024, .034), kap(k_, k_ + (-.05, -.02, -.10), .022, .030)), sm[i % 5], .007, seil) for i, k_ in enumerate(Pk)]; kasten("d_pfosten", (.13, .13, 1.75), holz("#4a3440", .3), (-1.02, -.35, DACH + .88), .015); ru = R["rucksack"] = B.leer("d_ruck", (.02, .78, DACH), rot=(0, 0, 14)); knete("d_ruckk", zus(.03, kas((0, 0, .20), (.15, .09, .19), .06), kas((0, -.09, .13), (.10, .035, .09), .03), ell((0, 0, .40), (.13, .08, .05))), mat("#8a4a2a", .85, .4, 16), .008, ru); [kasten(f"d_ruckr{i}", (.022, .008, .20), mat("#3a1f18", .6, .1), (x, -.128, .20), .003, ru) for i, x in enumerate((-.06, .06))]
    sc = R["schild"] = B.leer("d_schild", (.62, .16, DACH + .165), rot=(-20, 0, 4)); kasten("d_sch", (.74, .035, .40), holz("#c89a5a", .3), (0, 0, .20), .014, sc); [B.schrift(f"d_scht{i}", tt, mat("#7a1f1c", .8, 0), .275, (0, -.021, z), eltern=sc, breit=.66, datei=SCHRIFTD) for i, (tt, z) in enumerate((("ZIMMER", .290), ("FREI", .108)))]; [kugel(f"d_schn{i}", .010, mat("#3a3c44", .4, .1), (x, -.018, z), sc, 10) for i, (x, z) in enumerate(((-.345, .37), (.345, .37), (-.345, .03), (.345, .03)))]
    fd = R["ordentlich"] = B.leer("d_ordn", (.98, .62, DACH)); uvplan(knete("d_ordd", zus(.02, kas((.20, 0, .165), (.60, .345, .035), .03), kas((-.36, 0, .195), (.10, .345, .022), .02)), tx("flicken", 1.3), .010, fd), 0, 1); L = B.lampe; W.lampen("dach", L("ld1", "POINT", (-.42, -.66, DACH + .14), 16, "#ff9a3c", .05), L("ld2", "AREA", (.62, 1.25, DACH + 1.35), 60, "#8a7cff", .5, (.4, -1.0, DACH)), L("ld3", "AREA", (-.4, -3.0, DACH + 1.4), 80, "#7a5cff", 1.4, (.3, .6, DACH + .4))); W.lampen("bauch", L("lb1", "AREA", (-.6, -1.5, DACH + 1.5), 26, "#ffc080", .35, (.3, -.2, DACH + 1.0)), L("lb2", "AREA", (1.3, .7, DACH + 1.3), 30, "#7a6cff", .4, (.3, -.2, DACH + 1.0)))
    # Licht für die Ritze von unten
    W.lampen("ritze", L("lr1", "SPOT", (cx - .05, cy + .16, 2.10), 7., "#ffc890", .02, (cx + .005, cy - .01, DACH), winkel=24, weich=.9), L("lr2", "AREA", (cx + .42, cy + .10, 2.05), 2.2, "#6a5cff", .16, (cx, cy, DACH)), L("lr3", "POINT", (cx - .05, cy, DACH + .28), .9, "#ff7a30", .05))


def keller(W):
    R = W.R; st = tx("stein", .55); kasten("u_boden", (4.4, 3.2, .05), st, (0, -.1, KELL - .025), 0, uv=True); kasten("u_wand", (4.4, .05, 2.52), st, (0, YH + .025, KELL + 1.26), 0, uv=True); [kasten(f"u_seite{x}", (.05, 3.2, 2.52), st, (x * 2.225, -.1, KELL + 1.26), 0, uv=True) for x in (-1, 1)]; [kasten(f"u_balken{i}", (.13, 3.1, .14), holz("#3a2620", .3), (x, -.1, -.24), .012) for i, x in enumerate((-1.4, -.45, .5, 1.45))]; kasten("u_decke", (4.4, 3.2, .04), tx("dach", .6), (0, -.1, -.15), 0, uv=True)
    kn = holz("#3a2220", .3); [kasten(f"u_kante{i}", m_, kn, o, .012) for i, (m_, o) in enumerate((((4.75, .10, .18), (0, YV - .03, KELL - .09)), ((.16, .10, 2.6), (-2.29, YV - .03, KELL + 1.2)), ((.16, .10, 2.6), (2.29, YV - .03, KELL + 1.2))))]
    tr = holz("#5a4030", .3); [kasten(f"u_st{i}", (.80, .27, .045), tr, (-1.50, -.95 + .235 * i, KELL + .24 + .235 * i), .01) for i in range(10)]; [kasten(f"u_wange{x}", (.05, 3.36, .20), tr, (-1.50 + x * .42, .16, KELL + 1.22), .01, None, (45, 0, 0)) for x in (-1, 1)]
    g = B.leer("u_regal", (1.55, 1.30, KELL)); [kasten(f"u_rb{i}", (1.05, .30, .035), tr, (0, 0, .35 + .48 * i), .006, g) for i in range(4)]; [kasten(f"u_rs{x}", (.045, .30, 2.0), tr, (x * .52, 0, 1.0), .006, g) for x in (-1, 1)]; q = np.random.default_rng(8); [(zyl(f"u_gl{j}{i}", .052, .13, mat("#a8d8b8", .1, 0, klar=.45), (-.42 + .14 * i, .0, .37 + .48 * j), g, n=20), zyl(f"u_in{j}{i}", .046, .098, mat(("#8fa83a", "#b8402c", "#d8902c", "#7a3a5a")[q.integers(4)], .4, .2, 40), (-.42 + .14 * i, 0, .375 + .48 * j), g, n=18), zyl(f"u_de{j}{i}", .054, .018, mat("#c8a24a", .3, .05), (-.42 + .14 * i, 0, .500 + .48 * j), g, n=20)) for j in range(3) for i in range(7) if (i * 3 + j) % 5]
    f = B.leer("u_fass", (1.75, .35, KELL)); dreh("u_fassk", [(0, 0), (.24, 0), (.30, .35), (.24, .74), (.21, .74), (.21, .72), (0, .72)], holz("#6a4028", .4), eltern=f, n=30, zu=False); [dreh(f"u_reif{i}", [(r, z - .025), (r + .012, z - .025), (r + .012, z + .025), (r, z + .025)], mat("#3a3c44", .4, .2), eltern=f, n=30, zu=False) for i, (r, z) in enumerate(((.256, .10), (.297, .37), (.254, .64)))]
    # gedeckter Tisch für eine Person
    t = R["u_tisch"] = B.leer("u_tisch", (.25, -.10, KELL)); we = mat("#d8d2c0", .9, .3, 14); kasten("u_tpl", (1.05, .72, .02), we, (0, 0, .742), .008, t); n = 120; V = []; L = 2 * (1.05 + .72)
    for z in np.linspace(0, 1, 6):
        for a_ in np.linspace(0, L, n, endpoint=False):
            x, y, nx, ny = (a_ - .525, -.36, 0, -1) if a_ < 1.05 else (.525, a_ - 1.41, 1, 0) if a_ < 1.77 else (.525 - (a_ - 1.77), .36, 0, 1) if a_ < 2.82 else (-.525, .36 - (a_ - 2.82), -1, 0); w = .006 + (.015 + .024 * math.sin(a_ * 17)) * z; V.append((x + nx * w, y + ny * w, .750 - (.42 + .03 * math.sin(a_ * 9)) * z))
    B.objekt("u_tuch", V, [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(5) for i in range(n)], we, t); R["u_teller"] = teller("u_tel", (0, -.16, .752), .16, t); R["u_kerze"] = kerze("u_ker", (-.33, .06, .752), t); kr = zyl("u_glas", .036, .13, mat("#cfe6ee", .1, 0, klar=.35), (.34, .05, .752), t, n=26)
    R["birne"] = B.leer("u_birne", (.25, -.2, -.28)); rohr("u_birk", [(0, 0, 0), (0, 0, -.36)], .006, mat("#1c1418", .6, 0), R["birne"], 6); R["birnelicht"] = kugel("u_birl", .038, licht_mat("#c8ff70", 2.6), (0, 0, -.40), R["birne"], 18)
    L = B.lampe; W.lampen("keller", L("lu1", "POINT", (-.08, -.12, KELL + .98), 6.5, "#ff7a2c", .03), L("lu2", "AREA", (1.7, -1.5, KELL + 2.0), 22, "#58c86a", .8, (.1, .5, KELL + .7)), L("lu3", "AREA", (-1.4, -2.4, KELL + 1.4), 10, "#3a6a8a", 1.2, (0, .6, KELL + .8))); W.lampen("kellerweit", L("lu4", "AREA", (.6, -3.2, KELL + 1.9), 34, "#4fa870", 1.6, (0, .6, KELL + .7)), L("lu5", "POINT", (-.08, -.12, KELL + .98), 6., "#ff7a2c", .03))
    # Erde und Nacht um das Haus herum
    er = mat("#3a2a26", .95, .9, 5); [kasten(f"u_erde{x}", (1.6, .4, 3.4), er, (x * 3.17, YV + .25, -1.75), .02) for x in (-1, 1)]; kasten("u_erde0", (8, .4, 1.4), er, (0, YV + .25, KELL - .88), .02); q = np.random.default_rng(4); [knete(f"u_stein{i}", ell((x, YV + .04, z), (q.uniform(.04, .12), .04, q.uniform(.03, .08)), (0, q.uniform(-30, 30), 0)), mat("#6a5a54", .9, .4, 12), .012) for i, (x, z) in enumerate((s * q.uniform(2.45, 3.3), q.uniform(-3.2, -.25)) for s in (-1, 1) for _ in range(7))]; [knete(f"u_schnee{x}", zus(.06, *[ell((x * (2.4 + .28 * i), YV + .2, -.04), (.26, .24, .08 + .02 * (i % 3))) for i in range(5)]), mat("#e8eeff", .9, .2), .016) for x in (-1, 1)]; tafel("aussen", 14, 21, tx("aussen", leucht=1.), (0, 6., 3.8)).pass_index = 298; W.lampen("aussen", B.lampe("lau", "AREA", (-3., -7., 6.5), 260, "#6a7cff", 2., (0, 0, 1.4)))


def kerze(name, ort, eltern=None, halter=True):
    g = B.leer(name, ort, eltern); wa = mat("#f0e4c4", .5, .15, 20); knete(name + "_w", zus(.006, kap((0, 0, .02), (0, 0, .135), .019), *[kap((.018 * math.cos(a), .018 * math.sin(a), .13), (.020 * math.cos(a), .020 * math.sin(a), .13 - l), .006, .007) for a, l in ((.4, .05), (2.2, .085), (3.9, .035), (5.2, .065))]), wa, .0035, g); rohr(name + "_d", [(0, 0, .15), (.002, 0, .172)], .0022, mat("#1c1418", .9, 0), g, 6)
    f = knete(name + "_f", zus(.012, ell((0, 0, .022), (.0125, .0125, .020)), kap((0, 0, .03), (0, 0, .058), .009, .0015)), licht_mat("#ffb040", 6.), .003, g, (0, 0, .160)); knete(name + "_f2", ell((0, 0, .016), (.0055, .0055, .012)), licht_mat("#fff0c0", 12.), .002, f, (0, -.010, .002))
    if halter: dreh(name + "_h", [(0, 0), (.055, 0), (.062, .012), (.056, .012), (.050, .006), (.022, .008), (.022, .024), (.0, .024)], mat("#d8a83a", .25, .08, glanz=.5), eltern=g, n=34, zu=False); rohr(name + "_hg", bogen((.058, 0, .008), (.100, 0, .030), (.060, 0, .040), 9), .005, mat("#d8a83a", .25, .08, glanz=.5), g, 8)
    g["flamme"] = f.name; return g


def flackern(g, t, s=0.): f = bpy.data.objects[g["flamme"]]; a = math.sin(t * 23 + s) * .10 + math.sin(t * 37 + 2 * s) * .06; f.scale = (1 - a * .5, 1 - a * .5, 1 + a); f.rotation_euler = (math.radians(5 * math.sin(t * 11 + s)), math.radians(7 * math.sin(t * 9 + 1 + s)), 0); return 1 + a


# ------------------------------------------------------------------ die Frau im Keller: nur Augen und Finger
class Frau:
    HAUT = "#a9ad93"
    def __init__(s, name, posen=("kralle", "faust"), arme=True, haar=True):
        s.n = name; s.H = []; ha, na = mat(s.HAUT, .6, .35, 45), mat("#2c2620", .3, .05)
        for x in (-1, 1):
            h = B.leer(f"{name}_h{x}"); D = {}
            for p in posen:
                f, N = M.hand_form(p, 1.75, .64); o = knete(f"{name}_h{x}{p}", f, ha, .0034, h); o.scale.x = -x; D[p] = [o]
                for i, (e, d, u, r) in enumerate(N): y = knete(f"{name}_n{x}{p}{i}", kap(e - d * .008 + u * r * .30, e + d * .030 - u * r * .2, r * .62, r * .10), na, .0022, h); y.scale.x = -x; D[p].append(y)
                if x > 0: y = knete(f"{name}_ring{p}", nur(zus(.0, B.kap(np.array((-.0063, .002, -.083)) + _richt(p) * .020, np.array((-.0063, .002, -.083)) + _richt(p) * .027, .0088)), kas((0, 0, -.1), (.2, .2, .2), .001)), mat("#e8b83a", .2, .02, glanz=.6), .0016, h); y.scale.x = -x; D[p].append(y)
            a = rohr(f"{name}_a{x}", np.linspace((0, 0, 0), (0, 0, -.5), 12), .024, ha, None, 14) if arme else None; ae = rohr(f"{name}_ae{x}", np.linspace((0, 0, 0), (0, 0, -.3), 12), .05, mat("#b8b29c", .95, .6, 9), None, 14) if arme else None; s.H.append((x, h, D, a, ae))
        s.kopf = B.leer(name + "_kopf"); au = licht_mat("#fff2b0", 5.); s.A = [(x, kugel(f"{name}_auge{x}", .027, au, (x * .046, -.085, 0), s.kopf, 26), kugel(f"{name}_pu{x}", .0062, mat("#050308", 1, 0), (x * .046, -.1115, 0), s.kopf, 14)) for x in (-1, 1)]; s.dunkel = [kugel(name + "_ges", .1, mat("#17131a", 1, .1), (0, .01, -.02), s.kopf, 30, (.92, .95, 1.35)), knete(name + "_leib", zus(.05, kap((0, .05, -.16), (0, .06, -.30), .045, .06), kap((-.13, .07, -.36), (.13, .07, -.36), .075), kap((0, .07, -.36), (0, .07, -.95), .15, .20)), mat("#1b1720", 1, .3, 8), .012, s.kopf)]
        if haar: r = np.random.default_rng(2); Wg = [bogen((.07 * math.cos(a), .02 + .07 * math.sin(a), .10), (.17 * math.cos(a), .02 + .14 * math.sin(a), .02), (.16 * math.cos(a) + r.normal(0, .02), .03 + .14 * math.sin(a), -.42 + r.normal(0, .06)), 12) for a in r.uniform(-.55, 3.7, 70)]; s.dunkel.append(P.straehnen(name + "_haar", Wg, [.013] * 70, mat("#0e0b12", .6, 0), s.kopf, 6, 0))
        s.alle = [o for o in bpy.data.objects if o.name.startswith(name + "_") and o.type == "MESH"]
    def zeig(s, an=True):
        for o in s.alle: o.hide_render = not an
    def pose(s, kopf=None, blick=(0, 0), haende=(None, None), auf=1., dunkel=True):
        """kopf = Weltmatrix (None = verborgen); haende = je (Punkt, Fingerrichtung, Handfläche, Form, Ellbogenpunkt) links/rechts"""
        for x, a, p in s.A: a.hide_render = p.hide_render = kopf is None; a.scale = (1, 1, max(.02, auf)); p.scale = (1, 1, max(.02, auf)); p.location = (x * .046 + blick[0] * .012, -.1115 + .004 * abs(blick[0]), blick[1] * .012)
        for o in s.dunkel: o.hide_render = kopf is None or not dunkel
        if kopf is not None: s.kopf.matrix_world = kopf
        for (x, h, D, a, ae), z in zip(s.H, haende):
            for p, O in D.items():
                for o in O: o.hide_render = z is None or z[3] != p
            for o in (a, ae):
                if o: o.hide_render = z is None or len(z) < 5
            if z is None: continue
            ri = Vector(z[1]).normalized(); fa = Vector(z[2]); fa = (fa - ri * fa.dot(ri)).normalized(); xa = (-fa).cross(-ri); h.matrix_world = Matrix.Translation(z[0]) @ Matrix((xa, -fa, -ri)).transposed().to_4x4()
            if a and len(z) > 4: Z, E = np.array(z[0], float), np.array(z[4], float); B.rohr_neu(a, np.linspace(Z + (E - Z) * -.02, E, 12), np.linspace(.0165, .026, 12), 14); B.rohr_neu(ae, np.linspace(Z + (E - Z) * .42, E, 12), np.linspace(.050, .062, 12) * (1 + .12 * np.sin(np.arange(12) * 2.1)), 14)


def _richt(p):
    a = math.radians(M.POSEN[p]["k"][0]); sp = math.radians(-.6 * M.POSEN[p]["sp"]); return np.array((math.sin(sp) * math.cos(a), -math.sin(a), -math.cos(a) * math.cos(sp)))


def haus():
    W = Welt("haus"); kueche(W); dachboden(W); keller(W); F_ = W.fig; F_["opa"] = M.Mensch("opa", P.OPA, M.opa_tag, 30, bauch=.55, posen=("ruhe", "greif", "faust", "leg")); F_["nacht"] = M.Mensch("nacht", P.OPA, M.opa_nacht, 50, bauch=.55, posen=("ruhe", "greif", "faust", "zeig")); F_["duenn"] = M.Mensch("duenn", P.FREMDER, M.fremder_kleid, 70, hoch=1.03, bauch=0., posen=("ruhe", "greif", "kralle")); F_["dick"] = M.Mensch("dick", P.DICK, M.fremder_kleid, 90, hoch=1.03, bauch=1.5, breit=1.12, posen=("ruhe", "offen", "kralle", "greif")); W.R["frau"] = Frau("frau")
    kelle(W); guertel(W); zusatz(W); W.nummern(); return W


def zusatz(W):
    """Besen (Borsten oben, so dünn wie er), eine Sprosse, die sich biegt, und im Keller der Letzte"""
    R = W.R; b = R["besen"] = B.leer("k_besen", (-1.06, 1.27, 0), rot=(-3, 0, 0)); zyl("k_bst", .0135, 1.42, holz("#b8864a", .2), (0, 0, 0), b, n=16); r = np.random.default_rng(6); bm = [mat(f_, .8, .1) for f_ in ("#c9a04c", "#b08838", "#dcb866")]
    W_ = [bogen((.030 * math.cos(q), .018 * math.sin(q), 1.36), (.075 * math.cos(q) * g, .030 * math.sin(q), 1.50), ((.105 + r.normal(0, .012)) * math.cos(q) * g, .045 * math.sin(q), 1.70 + r.normal(0, .020)), 7) for q, g in zip(r.uniform(0, 6.28, 90), r.uniform(.25, 1.1, 90))]; P.straehnen("k_bbo", W_, [.0085] * 90, bm, b, 6, 0); [ring_ for ring_ in [knete(f"k_bri{i}", ring((0, 0, z_), q, .006), mat("#8a2a24", .7, .1), .003, b) for i, (z_, q) in enumerate(((1.385, .034), (1.42, .044)))]]
    R["biegt"] = rohr("k_biegt", np.linspace((-.25, 0, 0), (.25, 0, 0), 15), .024, holz("#9a6238", .3), R["leiter"], 14); R["staub"] = [kugel(f"k_staub{i}", .008 + .006 * (i % 3), mat("#d8b888", 1., .3), (0, 0, 0), None, 10) for i in range(9)]
    R["ganztorte"] = ganztorte("k_gt", (0, -.10, .752), R["tisch"], 1.05); R["kirsche"] = kirsche("r_kir")
    M_ = R["mehr"] = [B.leer(f"k_m{i}", o) for i, o in enumerate(((-.66, -1.34, 0), (-1.28, -.84, 0), (-.90, -.86, 0), (-.62, -.66, 0)))]; teller("k_m0t", (0, 0, .002), .185, M_[0]); kloesse("k_m0k", (0, 0, .012), M_[0]); teller("k_m1t", (0, 0, .002), .165, M_[1]); pfannkuchen("k_m1p", (0, 0, .010), M_[1]); topf("k_m2t", .155, .20, "#c23a2e", (0, 0, .004), M_[2]); dreh("k_m2s", [(0, .176), (.142, .176), (.146, .170)], mat("#c8431f", .15, .10, 30, glanz=.6), eltern=M_[2], n=40, zu=False); ganztorte("k_m3g", (0, 0, .20), M_[3], 1.12); dreh("k_m3f", [(0, 0), (.13, 0), (.12, .018), (.035, .035), (.030, .17), (.10, .195), (.14, .20), (0, .20)], mat("#efe9da", .28, .02, glanz=.4), eltern=M_[3], n=44, zu=False)
    R["gummi"] = [B.leer(f"gummi{i}", (0, 0, 0)) for i in range(2)]; gm = mat("#c8201c", .25, .06, 30, glanz=.6); gd = mat("#3a1412", .7, .1)
    for i, g in enumerate(R["gummi"]): knete(f"gummi_s{i}", weg(.004, zus(.02, ell((0, -.062, .044), (.056, .112, .052)), ell((0, .045, .042), (.050, .062, .046)), kap((0, .030, .05), (0, .022, .30), .058, .074)), kas((0, 0, -.06), (.2, .3, .06), .001), kap((0, .022, .27), (0, .020, .40), .060, .066)), gm, .006, g).pass_index = 291; knete(f"gummi_r{i}", ring((0, .022, .305), .072, .009), gd, .004, g).pass_index = 292; kasten(f"gummi_b{i}", (.104, .262, .024), gd, (0, -.025, .010), .008, g)
    # Der Letzte: ein Vertreter mit Hut, Schlips und Koffer
    g = R["letzter"] = B.leer("u_letzter", (-.74, 1.16, KELL + .115), rot=(0, 0, 4)); m = SK.bein(); ru = B.leer("u_lru", (0, 0, 0), g, (-13, 0, 0)); SK.gerippe("u_lger", (0, 0, 0), m); bpy.data.objects["u_lger"].parent = ru; s, k, _ = SK.schaedel("u_lsch", ru, m); s.location = (0, .012, .655); s.rotation_euler = [math.radians(q) for q in (9, 0, 13)]; R["l_schaedel"], R["l_kiefer"] = s, k
    ho = mat("#4a4450", .9, .4, 14); knete("u_lhose", zus(.05, ell((0, .02, -.005), (.145, .100, .085)), *[kap((x * .085, -.02, -.01), (x * .16, -.40, .245), .072, .060) for x in (-1, 1)], *[kap((x * .16, -.40, .245), (x * .15, -.74, -.030), .058, .062) for x in (-1, 1)]), ho, .010, g); [SK.knochen(f"u_lbe{x}", (x * .15, -.72, .0), (x * .15, -.80, -.055), .012, m, g) for x in (-1, 1)]; [knete(f"u_lsu{x}", weg(.004, zus(.02, ell((x * .16, -.90, -.060), (.048, .105, .044)), ell((x * .16, -.81, -.045), (.040, .050, .050))), kas((0, -.8, -.16), (.5, .4, .06), .001)), mat("#2a2024", .4, .1, glanz=.4), .006, g) for x in (-1, 1)]
    knete("u_lguert", nur(weg(.0, ell((0, .02, .0), (.158, .113, .5)), ell((0, .02, 0), (.148, .103, .49))), kas((0, .02, .052), (.3, .3, .014), .004)), mat("#6a3a20", .5, .15), .005, g); kr = mat("#a8322e", .6, .15, 20); rohr("u_lschl", [(0, -.078, .445), (.004, -.100, .400), (.010, -.112, .32), (.018, -.112, .22), (.020, -.105, .16)], [.016, .014, .024, .030, .010], kr, ru, 10).scale = (1, 1, 1); [rohr(f"u_lkra{x}", bogen((x * .012, -.082, .452), (x * .075, -.030, .470), (x * .060, .050, .462), 8), .015, mat("#e6e0d2", .8, .1), ru, 8) for x in (-1, 1)]
    hu = B.leer("u_lhut", (0, .020, .118), s, (-7, 5, 0)); hm = mat("#5a4634", .85, .4, 22); dreh("u_lhutk", [(0, .110), (.070, .112), (.092, .100), (.104, .050), (.108, .008), (.170, .004), (.176, -.004), (.108, -.010), (.0, -.010)], hm, (0, 0, 0), hu, n=40); knete("u_lhutb", nur(weg(.0, ell((0, 0, .02), (.1105, .1105, .2)), ell((0, 0, .02), (.104, .104, .2))), kas((0, 0, .022), (.2, .2, .013), .003)), mat("#8a2a24", .7, .1), .005, hu)
    for x in (-1, 1): E, Z = (x * .245, -.10, .235), (x * .20, -.30, .275 if x > 0 else .28); SK.knochen(f"u_lo{x}", (x * .165, .02, .43), E, .0125, m, g); SK.knochen(f"u_lu{x}", E, Z, .0105, m, g); h = SK.Hand(f"u_lh{x}", x, ("leg",), m); h.pose((0, 0, 0), (0, -.9, -.35), (0, 0, -1), "leg"); h.w.parent = g; h.w.matrix_basis = Matrix.Translation(Z) @ h.w.matrix_world.to_3x3().to_4x4(); [setattr(o, "hide_render", True) for o in h.arm]
    ko = B.leer("u_lkoffer", (.45, -.26, -.115), g, (0, 0, -9)); kasten("u_lko", (.46, .15, .34), mat("#7a4a2c", .55, .25, 20), (0, 0, .17), .02, ko); [kasten(f"u_lkb{x}", (.03, .156, .345), mat("#4a2c1a", .5, .1), (x * .14, 0, .17), .004, ko) for x in (-1, 1)]; rohr("u_lkg", bogen((-.07, 0, .335), (0, 0, .43), (.07, 0, .335), 10), .010, mat("#2a2024", .4, 0), ko, 8); sc = B.leer("u_lschi", (0, -.088, .170), ko); kasten("u_lsc", (.35, .006, .19), mat("#e6dcc0", .8, 0), (0, 0, 0), .003, sc).pass_index = 291
    for i, (tt, z) in enumerate((("VERTRETER", .042), ("FÜR DIÄTEN", -.042))): o = B.schrift(f"u_lst{i}", tt, mat("#2a1a18", .8, 0), .088, (-.045, -.0045, z), eltern=sc, breit=.31, tief=.001, datei=SCHRIFTD); o.pass_index = 291          # gleiche Nummer = keine Konturen in der Schrift
    zt = teller("u_lteller", (-.40, -.62, -.100), .15, g); R["l_torte"] = torte("u_ltorte", (-.40, -.62, -.085), g); W.R["letzter_alles"] = [o for o in bpy.data.objects if o.name.startswith("u_l") and o.type in ("MESH", "FONT")]


def kelle(W):
    g = W.R["kelle"] = B.leer("r_kelle"); s = mat("#b8bcc4", .2, .05, glanz=.5); rohr("r_kst", [(0, 0, 0), (0, 0, .30), (0, .010, .36)], .0085, holz("#8a5230"), g, 10); rohr("r_kst2", [(0, 0, .02), (0, -.004, -.14), (0, .012, -.19)], .0065, s, g, 10); knete("r_ks", weg(.003, ell((0, .012, -.225), (.062, .062, .046)), ell((0, .012, -.208), (.054, .054, .042)), kas((0, 0, -.14), (.1, .1, .052), .002)), s, .0035, g); W.R["kellesuppe"] = zyl("r_kss", .050, .008, mat("#c8431f", .15, .1, glanz=.7), (0, .012, -.206), g, (0, 0, 0), .003, 30); l = W.R["loeffel"] = B.leer("r_loe"); knete("r_loek", zus(.008, ell((0, 0, -.13), (.021, .010, .030)), kap((0, 0, -.10), (0, 0, .07), .0055, .0075)), s, .003, l); W.R["loeffelsuppe"] = ()
    k = W.R["schluessel"] = B.leer("r_schl"); m = mat("#d8a83a", .25, .08, glanz=.5); dreh("r_sr", [(.030 + .006 * math.cos(w), .006 * math.sin(w)) for w in np.linspace(0, 6.28, 11)], m, (0, 0, -.036), k, (90, 0, 0), 26, False); zyl("r_ss", .0075, .115, m, (0, 0, -.180), k, n=16); [kasten(f"r_sb{i}", (.034 - .010 * i, .008, .012), m, (.018 - .004 * i, 0, -.172 + .020 * i), .002, k) for i in range(2)]; W.R["gabel"] = B.leer("r_gab"); W.R["messer"] = B.leer("r_mes"); knete("r_gabk", zus(.004, kap((0, 0, -.10), (0, 0, .06), .0065, .0045), kas((0, 0, .075), (.018, .003, .014), .003), *[kap((x, 0, .08), (x, -.003, .145), .0032, .0018) for x in (-.0165, -.0055, .0055, .0165)]), s, .0024, W.R["gabel"]); knete("r_mesk", zus(.003, kap((0, 0, -.10), (0, 0, .02), .0085, .0065), nur(kas((.002, 0, .10), (.0115, .0014, .085), .001), ell((-.012, 0, .06), (.028, .02, .130)))), s, .0024, W.R["messer"])


def guertel(W):
    """Schnalle und Löcher am Gürtel des Fremden: drei gestanzte, zwei selbst gebohrte"""
    for k in ("duenn", "dick"):
        f = W.fig[k]; ke = f.kern; g = f.rumpf; z = -.022; m = mat("#d8b04a", .25, .08, glanz=.5); lo = mat("#0c0608", 1, 0)
        def auf(x, d=.0125):
            ys = np.linspace(-.42, .0, 420); v = ke.f(np.stack([np.full(420, x), ys, np.full(420, z)], 1)); return float(ys[np.argmax(v < d)])
        ra = B.leer(f"{k}_schnalle", (-.030, auf(-.030) - .004, z), g); [kasten(f"{k}_sn{i}", ma, m, o, .003, ra) for i, (ma, o) in enumerate((((.052, .008, .008), (0, 0, .024)), ((.052, .008, .008), (0, 0, -.024)), ((.008, .008, .054), (-.024, 0, 0)), ((.008, .008, .054), (.024, 0, 0)), ((.050, .006, .006), (0, -.005, 0))))]; W.R[k + "_loch"] = L = []
        for i in range(5):
            x = .020 + .0245 * i; y = auf(x); neu = i >= 3; o = knete(f"{k}_loch{i}", ell((0, 0, 0), (.0062, .0035, .0058)) if not neu else zus(.002, ell((0, 0, 0), (.0080, .0035, .0074)), *[kap((0, 0, 0), (.0150 * math.cos(a), 0, .0150 * math.sin(a)), .0026, .0006) for a in (.5, 1.9, 2.9, 4.1, 5.4)]), lo, .0016, g, (x, y, z)); L.append(o)
        f.alle += [o for o in bpy.data.objects if o.name.startswith((f"{k}_sn", f"{k}_loch"))]


# ------------------------------------------------------------------ Kellertreppe von unten
def treppe():
    W = Welt("treppe"); R = W.R; st = tx("stein", .75); n = 10; tr = holz("#5a4030", .3)
    for i in range(n): kasten(f"t_s{i}", (1.30, .32, .05), tr, (0, .28 * i, .26 * (i + 1) - .025), .010); kasten(f"t_f{i}", (1.26, .03, .24), mat("#2a1c1c", .9, .3), (0, .28 * i + .13, .26 * i + .13), .004)
    top = .26 * n; ye = .28 * (n - 1) + .16; [kasten(f"t_w{x}", (.06, 6.2, 6.4), st, (x * .72, .6, 2.6), 0, uv=True) for x in (-1, 1)]; kasten("t_pod", (1.4, 1.2, .05), tr, (0, ye + .60, top - .025), .005); ra = holz("#4a241c"); yt = ye + .30
    [kasten(f"t_r{i}", m_, ra, o, .012) for i, (m_, o) in enumerate((((.13, .14, 2.14), (-.52, yt, top + 1.07)), ((.13, .14, 2.14), (.52, yt, top + 1.07)), ((1.44, .14, 1.5), (0, yt + .02, top + 2.80))))]; tafel("t_licht", 1.6, 2.6, licht_mat("#ffb85a", 1.5), (0, yt + 1.6, top + 1.1)); [kasten(f"t_wf{x}", (.24, .10, 5.2), st, (x * .66, yt + .02, top + .6), 0, uv=True) for x in (-1, 1)]; R["t_tuer"] = B.leer("t_tuer", (-.46, yt + .02, top), rot=(0, 0, 100)); kasten("t_tb", (.92, .05, 2.08), tx("tuer_keller", 1 / .92, .5), (.46, 0, 1.04), .006, R["t_tuer"], uv=True); [rohr(f"t_g{x}", [(x * .63, -.6, .75), (x * .63, 2.6, 3.72)], .024, tr, None, 10) for x in (-1, 1)]
    q = np.random.default_rng(12); W_ = [(x0 + .032 * k + q.uniform(-.004, .004), z0 + q.uniform(-.04, .04), l * q.uniform(.75, 1.1), dx) for x0, z0, l, dx in ((.10, 1.36, .30, -.03), (.56, 1.44, .34, .03), (.30, 1.10, .26, .02), (.66, 1.06, .30, -.02), (.18, .84, .34, .02), (.44, .74, .30, -.03), (.62, .60, .30, .02), (.14, .46, .24, -.02)) for k in range(4)]
    [rohr(f"t_kr{i}", bogen((x, -.028, z), (x + dx * .6, -.030, z - l / 2), (x + dx, -.028, z - l), 8), [.0008, .0034, .0044, .0046, .0044, .0036, .0024, .0008], mat("#e8b48a", .9, .2, 40), R["t_tuer"], 6) for i, (x, z, l, dx) in enumerate(W_)]
    q = np.random.default_rng(3); [rohr(f"t_web{i}", bogen((-.69, 1.2 + .1 * i, 4.6 - .1 * i), (0, 1.2, 4.1), (.69, 1.15 + .12 * i, 4.7 - .12 * i), 15), .003, mat("#b8b4c0", .9, 0), None, 4) for i in range(4)]; R["oben"] = (0, ye + .08, top); F_ = W.fig; F_["nacht"] = M.Mensch("nacht", P.OPA, M.opa_nacht, 50, bauch=.55, posen=("ruhe", "greif", "faust")); F_["dick"] = M.Mensch("dick", P.DICK, M.fremder_kleid, 90, hoch=1.03, bauch=1.5, breit=1.12, posen=("ruhe", "offen", "kralle", "greif")); R["frau"] = Frau("frau", ("kralle",)); kelle(W); L = B.lampe
    W.lampen("tr", L("lt1", "AREA", (0, yt + 1.0, top + 1.9), 150, "#ffb050", .9, (0, .6, 1.2)), L("lt2", "AREA", (.40, 1.9, top + .5), 44, "#ff8a4c", .35, (0, ye, top + 1.3)), L("lt3", "AREA", (-.45, .1, 1.1), 7, "#ff7a5a", .4, (0, 2.2, 3.4)), L("lt4", "AREA", (.6, -.1, 2.7), 13, "#a8e0b8", .4, (-.3, 1.2, 1.9))); W.nummern(); return W


# ------------------------------------------------------------------ Schlafzimmer
def schlaf():
    W = Welt("schlaf"); R = W.R; kasten("s_boden", (5.2, 4.6, .05), tx("dielen_q", .62), (0, -.6, -.025), 0, uv=True); kasten("s_wand", (5.2, .05, 2.9), tx("tapete_schlaf", .62), (0, 1.725, 1.45), 0, uv=True); [kasten(f"s_seite{x}", (.05, 4.6, 2.9), tx("tapete_schlaf", .62), (x * 2.625, -.6, 1.45), 0, uv=True) for x in (-1, 1)]; kasten("s_decke", (5.2, 4.6, .05), tx("decke_q", .6), (0, -.6, 2.925), 0, uv=True); [kasten(f"s_balken{i}", (.13, 4.6, .15), holz("#4a2f2c", .3), (x, -.6, 2.82), .012) for i, x in enumerate((-1.7, -.6, .6, 1.7))]; kasten("s_sockel", (5.2, .03, .16), holz("#3a2220"), (0, 1.69, .08), .008)
    b = B.leer("s_bett", (0, .72, 0)); h = holz("#7a4028", .2); kasten("s_kopf", (1.34, .08, 1.15), h, (0, .93, .62), .05, b); knete("s_kopfb", zus(.04, kap((-.62, .93, 1.18), (0, .93, 1.36), .045), kap((0, .93, 1.36), (.62, .93, 1.18), .045), ell((0, .92, 1.38), (.09, .06, .09))), h, .010, b); [kugel(f"s_kn{x}", .062, h, (x * .66, .93, 1.24), b, 22) for x in (-1, 1)]; [zyl(f"s_pf{x}{y}", .045, 1.2 if y > 0 else .78, h, (x * .66, y, 0), b, n=20) for x in (-1, 1) for y in (.93, -1.12)]; kasten("s_fuss", (1.30, .06, .42), h, (0, -1.12, .46), .03, b); [kugel(f"s_kf{x}", .058, h, (x * .66, -1.12, .80), b, 20) for x in (-1, 1)]; [kasten(f"s_st{x}", (.05, 2.05, .16), h, (x * .62, -.10, .30), .02, b) for x in (-1, 1)]
    knete("s_matr", kas((0, -.08, .42), (.60, .98, .10), .06), M.streif("#8fa6cc", "#4a6494", 11, "x", .5), .014, b); knete("s_kissen", zus(.04, ell((0, .60, .57), (.44, .27, .105)), kas((0, .60, .56), (.36, .19, .055), .05)), M.streif("#d4def2", "#7f9ccc", 13, "x", .35), .010, b); W_ = R["deckel"] = B.leer("s_dl", (0, 0, 0), b); fl = tx("flicken", 1.05)
    # Decke liegend (über dem Körper) und sitzend (über den Beinen); die Falten sind Wülste
    q = np.random.default_rng(4); fa = [kap((x, -.95 + .1 * i, .60), (x + q.uniform(-.1, .1), .18, .66), .030, .022) for i, x in enumerate((-.42, -.25, -.08, .12, .30, .46))]
    dl = zus(.05, kas((0, -.40, .55), (.64, .70, .07), .06), ell((0, .00, .60), (.36, .42, .27)), ell((-.12, -.75, .60), (.13, .40, .13)), ell((.12, -.75, .60), (.13, .40, .13)), *fa); uvplan(knete("s_dliegt", dl, fl, .011, W_), 0, 1, (.2, .3)); kasten("s_umschl", (1.22, .16, .05), mat("#e4e0ec", .9, .4, 11), (0, .33, .690), .025, W_)
    Ws = R["decksitz"] = B.leer("s_ds", (0, 0, 0), b); ds = zus(.05, kas((0, -.50, .55), (.64, .62, .07), .06), ell((0, -.12, .62), (.31, .30, .15)), ell((-.13, -.62, .62), (.13, .50, .15)), ell((.13, -.62, .62), (.13, .50, .15)), *[kap((x, -1.0 + .08 * i, .60), (x * .8, .04, .68), .028, .024) for i, x in enumerate((-.45, -.27, 0, .27, .45))]); uvplan(knete("s_dsitzt", ds, fl, .011, Ws), 0, 1, (.2, .3))
    # Nachttisch mit Kerze, Wecker und Hochzeitsfoto
    n = B.leer("s_nacht", (1.02, 1.36, 0)); kasten("s_nk", (.52, .42, .58), h, (0, 0, .31), .02, n); kasten("s_np", (.58, .48, .035), h, (0, 0, .615), .010, n); kasten("s_ns", (.42, .02, .18), holz("#8a4a30"), (0, -.215, .46), .01, n); kugel("s_ng", .018, mat("#d8b04a", .25, .05, glanz=.5), (0, -.240, .46), n, 14); R["kerze"] = kerze("s_ker", (-.17, -.10, .633), n); fo = R["foto"] = B.leer("s_foto", (.09, .03, .633), n, (0, 0, -8)); tafel("s_fob", .255, .34, tx("hochzeit", 1., rau=.4), (0, -.012, .205), (80, 0, 0), fo); go = mat("#d8a83a", .28, .25, 40, glanz=.4); g_ = B.leer("s_fora", (0, -.006, .205), fo, (-10, 0, 0)); [kasten(f"s_fr{i}", m_, go, o, .008, g_) for i, (m_, o) in enumerate((((.32, .028, .035), (0, 0, .185)), ((.32, .028, .035), (0, 0, -.185)), ((.035, .024, .334), (-.143, 0, 0)), ((.035, .024, .334), (.143, 0, 0))))]
    w = B.leer("s_weck", (.0, -.14, .633), n, (0, 0, 10)); ro = mat("#3f7f96", .3, .05, glanz=.5); zyl("s_wk", .052, .04, ro, (0, .02, .062), w, (90, 0, 0), .010, 34); tafel("s_wz", .080, .080, tx("uhr", 1.), (0, -.0215, .062), eltern=w); [kasten(f"s_wze{i}", (.004, .002, l), mat("#1c1418", .5, 0), (l / 2 * math.sin(a), -.024, .062 + l / 2 * math.cos(a)), .0005, w, (0, math.degrees(a), 0)) for i, (l, a) in enumerate(((.022, 1.55), (.032, .1)))]; [kugel(f"s_wg{x}", .019, ro, (x * .030, 0, .120), w, 14) for x in (-1, 1)]; [rohr(f"s_wf{x}", [(x * .028, 0, .02), (x * .040, 0, 0)], .005, ro, w, 6) for x in (-1, 1)]; R["wecker"] = w
    fenster("s_fen", (-1.62, 1.70, 1.62), .92, 1.10, "himmel_nacht"); m = mat("#7a3a5a", .9, .25, 12); vorhang("s_v1", -2.42, -1.98, .55, 2.42, 1.60, m, 5, .035, .2); vorhang("s_v2", -.86, -1.26, .55, 2.42, 1.60, m, 5, .035, .2); rohr("s_vs", [(-2.5, 1.58, 2.43), (-.78, 1.58, 2.43)], .018, holz("#3a2220"), None, 10)
    # Schrank, Tür mit Flurlicht, Bilder, Hausschuhe
    s = B.leer("s_schrank", (2.02, 1.32, 0)); kasten("s_sk", (1.05, .62, 2.2), holz("#5a3026", .2), (0, 0, 1.1), .03, s); [kasten(f"s_st{i}", (.47, .02, 1.9), holz("#6f3d2c", .2), (-.25 + .5 * i, -.32, 1.12), .015, s) for i in range(2)]; [kugel(f"s_sg{i}", .022, mat("#d8b04a", .25, .05, glanz=.5), (-.05 + .1 * i, -.345, 1.1), s, 14) for i in range(2)]; kasten("s_skr", (1.16, .70, .10), holz("#5a3026", .2), (0, 0, 2.24), .03, s)
    t = B.leer("s_tuer", (2.585, -.75, 0), rot=(0, 0, -90)); tafel("s_flur", .92, 2.05, licht_mat("#ffb060", .9), (0, -.005, 1.02), eltern=t); [kasten(f"s_tr{i}", m_, holz("#3a2220"), o, .01, t) for i, (m_, o) in enumerate((((.12, .10, 2.16), (-.52, 0, 1.08)), ((.12, .10, 2.16), (.52, 0, 1.08)), ((1.16, .10, .13), (0, 0, 2.14))))]; bl = B.leer("s_tb", (-.46, -.02, 0), t, (0, 0, -78)); kasten("s_tbl", (.92, .05, 2.04), holz("#6f3d2c", .2), (.46, 0, 1.02), .01, bl)
    for i, (x, z, g) in enumerate(((.52, 1.95, .26), (.98, 2.12, .20), (.02, 2.10, .22))): kasten(f"s_bi{i}", (g, .025, g * 1.25), go, (x, 1.690, z), .01); kasten(f"s_bin{i}", (g * .78, .01, g * 1.03), mat(("#3a4a6a", "#6a4a3a", "#4a6a5a")[i], .8, .5, 7), (x, 1.674, z), .002)
    M.pantoffel("#8a3a34"); zi = [knete(f"s_ps{x}", weg(.004, zus(.02, ell((0, -.060, .040), (.050, .105, .044)), ell((0, .045, .034), (.043, .060, .036))), kas((0, 0, -.06), (.2, .3, .06), .001)), mat("#8a3a34", .85, .3, 30), .006, None, (.80 + .06 * x, .30 + .05 * x, 0)) for x in (-1, 1)]; te = dreh("s_teppich", [(0, .012), (.62, .012), (.66, .0)], M.streif("#8a3a4a", "#d8b87a", 9, "winkel", .5), (1.0, -.35, 0), n=48, zu=False); te.scale = (1, 1.25, 1)
    gw = R["gegenwand"] = B.leer("s_gegen", (0, -2.92, 0)); kasten("s_gw", (5.2, .04, 2.9), tx("tapete_schlaf", .62), (0, 0, 1.45), 0, gw, uv=True); tafel("s_gl", .95, 2.08, licht_mat("#ff9a4a", 1.25), (1.22, .03, 1.04), (90, 0, 180), gw); [kasten(f"s_gr{i}", m_, holz("#3a2220"), o, .01, gw) for i, (m_, o) in enumerate((((.12, .10, 2.18), (.70, .05, 1.09)), ((.12, .10, 2.18), (1.74, .05, 1.09)), ((1.16, .10, .13), (1.22, .05, 2.16))))]
    ta = R["taschenlampe"] = B.leer("r_ta"); me = mat("#2a2c34", .35, .1, glanz=.4); al = mat("#a8adb8", .3, .08, glanz=.5); zyl("r_tak", .020, .17, me, (0, 0, -.11), ta, n=24); [zyl(f"r_tar{i}", .0225, .010, al, (0, 0, -.095 + .032 * i), ta, n=24, rund=.002) for i in range(4)]; zyl("r_tak2", .024, .060, al, (0, 0, .050), ta, n=28, r2=.046); zyl("r_tak3", .049, .020, me, (0, 0, .108), ta, n=30); R["talicht"] = zyl("r_tal", .042, .008, licht_mat("#fff4d0", 14.), (0, 0, .124), ta, n=30); kasten("r_tasch", (.012, .010, .030), mat("#c23a2e", .4, 0), (0, -.022, .005), .003, ta)
    L = B.lampe; F_ = W.fig; F_["nacht"] = M.Mensch("nacht", P.OPA, M.opa_nacht, 50, bauch=.55, posen=("ruhe", "leg", "greif")); F_["duenn"] = M.Mensch("duenn", P.FREMDER, M.fremder_kleid, 70, hoch=1.03, bauch=0., posen=("ruhe", "offen", "kralle")); F_["dick"] = M.Mensch("dick", P.DICK, M.fremder_kleid, 90, hoch=1.03, bauch=1.5, breit=1.12, posen=("ruhe", "offen", "greif", "leg"))
    W.lampen("mond", L("lo1", "AREA", (-1.62, 1.45, 1.9), 90, "#5f74ff", .6, (.2, .2, .6)), L("lo2", "AREA", (-1.8, -2.4, 2.4), 60, "#5a50e0", 1.4, (.2, .9, .7))); W.lampen("flur", L("lo3", "AREA", (2.50, -.75, 1.3), 40, "#ffa04a", .7, (.2, .6, .9))); W.lampen("kerze", L("lo4", "POINT", (.83, 1.20, .90), 9., "#ff9a40", .03), L("lo5", "AREA", (.7, -.9, 1.1), 22, "#ffb060", .5, (.0, .9, 1.0))); W.nummern(); return W


WELTEN = dict(haus=haus, treppe=treppe, schlaf=schlaf)
