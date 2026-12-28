"""Bauteile für alle Kulissen: Holz, Vorhänge, Fenster, Teller, Töpfe, Stühle, Kerzen, Lichtgruppen."""
import math

import bpy
import numpy as np

import bau as B
from bau import bogen, dreh, ell, kap, kas, kasten, knete, kugel, licht_mat, mat, nur, ring, rohr, weg, zus, zyl

import malen

T = malen.T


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


def topf(name, r, h, f, ort, eltern=None, deckel=False):
    m = mat(f, .3, .04, glanz=.4); g = B.leer(name, ort, eltern); dreh(name + "_k", [(0, 0), (r * .92, 0), (r, .02), (r, h), (r * 1.04, h + .006), (r * 1.0, h + .012), (r * .95, h), (r * .95, .02), (0, .02)], m, eltern=g, n=44, zu=False)
    for x in (-1, 1): rohr(f"{name}_h{x}", bogen((x * r, -.05, h * .78), (x * (r + .075), 0, h * .80), (x * r, .05, h * .78), 9), .011, mat("#2a2024", .4, .05), g, 8)
    return g


def teller(name, ort, r=.15, eltern=None, f="#efe9da"):
    g = B.leer(name, ort, eltern); dreh(name + "_k", [(0, .004), (r * .55, .004), (r * .66, .010), (r, .030), (r * 1.01, .034), (r * .98, .036), (r * .66, .018), (r * .55, .012), (0, .012)], mat(f, .28, .02, glanz=.4), eltern=g, n=48, zu=False); B.dreh(name + "_rand", [(r * .90, .0312), (r * .95, .0345), (r * .955, .0352), (r * .895, .0318)], mat("#3f6a9a", .3, 0), eltern=g, n=48, zu=False); return g


def stuhl(name, ort, f="#6a3a22", dreh_=0.):
    g = B.leer(name, ort, rot=(0, 0, dreh_)); m = holz(f); [kasten(f"{name}_b{i}", (.045, .045, .46 if y < 0 else 1.02), m, (x * .19, y * .19, .23 if y < 0 else .51), .01, g) for i, (x, y) in enumerate(((-1, -1), (1, -1), (-1, 1), (1, 1)))]; kasten(name + "_sitz", (.45, .44, .04), m, (0, 0, .46), .015, g); [kasten(f"{name}_l{i}", (.36, .025, .07), m, (0, .19, z), .01, g) for i, z in enumerate((.66, .80, .95))]; return g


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


def kerze(name, ort, eltern=None, halter=True):
    g = B.leer(name, ort, eltern); wa = mat("#f0e4c4", .5, .15, 20); knete(name + "_w", zus(.006, kap((0, 0, .02), (0, 0, .135), .019), *[kap((.018 * math.cos(a), .018 * math.sin(a), .13), (.020 * math.cos(a), .020 * math.sin(a), .13 - l), .006, .007) for a, l in ((.4, .05), (2.2, .085), (3.9, .035), (5.2, .065))]), wa, .0035, g); rohr(name + "_d", [(0, 0, .15), (.002, 0, .172)], .0022, mat("#1c1418", .9, 0), g, 6)
    f = knete(name + "_f", zus(.012, ell((0, 0, .022), (.0125, .0125, .020)), kap((0, 0, .03), (0, 0, .058), .009, .0015)), licht_mat("#ffb040", 6.), .003, g, (0, 0, .160)); knete(name + "_f2", ell((0, 0, .016), (.0055, .0055, .012)), licht_mat("#fff0c0", 12.), .002, f, (0, -.010, .002))
    if halter: dreh(name + "_h", [(0, 0), (.055, 0), (.062, .012), (.056, .012), (.050, .006), (.022, .008), (.022, .024), (.0, .024)], mat("#d8a83a", .25, .08, glanz=.5), eltern=g, n=34, zu=False); rohr(name + "_hg", bogen((.058, 0, .008), (.100, 0, .030), (.060, 0, .040), 9), .005, mat("#d8a83a", .25, .08, glanz=.5), g, 8)
    g["flamme"] = f.name; return g


def flackern(g, t, s=0.): f = bpy.data.objects[g["flamme"]]; a = math.sin(t * 23 + s) * .10 + math.sin(t * 37 + 2 * s) * .06; f.scale = (1 - a * .5, 1 - a * .5, 1 + a); f.rotation_euler = (math.radians(5 * math.sin(t * 11 + s)), math.radians(7 * math.sin(t * 9 + 1 + s)), 0); return 1 + a
