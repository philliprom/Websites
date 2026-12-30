"""Schauplätze und Requisiten: Haustür von außen, Stube mit Couch und Haustür von innen, Straße mit Menge, Backofen von innen.
Wände, Böden, Schnee und Lichterketten kommen aus kulissen.py, Couch, Menge und Platz aus orte.py. Blickrichtung der Kamera: +y."""
import math
import os

import bpy
import numpy as np
from mathutils import Matrix, Vector

import bau as B
import dinge as D
import kulissen as Q
import orte as O
from bau import beulig, ell, kap, kas, knete, licht_mat, mat, nur, ring, weg, zus
from kulissen import T, boden, flaeche, lichterkette, schnee, seite, vorhang, wand

HIER = os.path.dirname(os.path.abspath(__file__)); ANTON, NUNITO, HAND = (HIER + "/assets/fonts/" + n for n in ("Anton-Regular.ttf", "Nunito-Black.ttf", "Caveat.ttf"))
FARBEN = ("#e2a21f", "#c23a2e", "#3f8fbf", "#d65b8d", "#4a9b57", "#f3ead7")


def V(*a): return Vector(a)


def kopie(o, ort=(0, 0, 0), rot=(0, 0, 0), eltern=None, g=1.):
    """zweites Exemplar mit demselben Netz"""
    k = bpy.data.objects.new(o.name + "_k", o.data); bpy.context.scene.collection.objects.link(k); k.location = ort; k.rotation_euler = [math.radians(a) for a in rot]; k.scale = (g,) * 3; k.parent = eltern; return k


def bildflaeche(name, b, h, datei, eltern=None, ort=(0, 0, 0), rot=(0, 0, 0), leucht=0., rau=.7):
    """Bild auf einer Tafel, Blick nach −y, Mitte im Ursprung"""
    g = B.leer(name, ort, eltern, rot); o = flaeche(name + "_b", [(-b / 2, 0, -h / 2), (b / 2, 0, -h / 2), (b / 2, 0, h / 2), (-b / 2, 0, h / 2)], mat("#ffffff", rau, 0, bild=datei, leucht=leucht), 1., g)
    for i, u in enumerate(((0, 0), (1, 0), (1, 1), (0, 1))): o.data.uv_layers[0].data[i].uv = u
    return g


# ================================================================== Requisiten
def kiste(name, zeilen, farbe="#c9995c", b=.56, t=.46, h=.42, loch=False, kreuz=False):
    """Umzugskarton mit zwei Klappen; Ursprung unten in der Mitte. Rückgabe (Gruppe, (linke Klappe, rechte Klappe))"""
    o = B.leer(name); m, dk = mat(farbe, .85, .22, 34), mat("#a87c45", .9, .2, 34); w = .018
    for i, (mm, c) in enumerate((((b, t, w), (0, 0, w / 2)), ((w, t, h), (-b / 2 + w / 2, 0, h / 2)), ((w, t, h), (b / 2 - w / 2, 0, h / 2)), ((b, w, h), (0, t / 2 - w / 2, h / 2)))): B.kasten(f"{name}_w{i}", mm, m, c, .005, o)
    if loch:                                                                     # Griffloch: dahinter ist es dunkel
        z, lb, lh = h * .70, .27, .092
        for i, (mm, c) in enumerate((((b, w, z - lh / 2), (0, -t / 2 + w / 2, (z - lh / 2) / 2)), ((b, w, h - z - lh / 2), (0, -t / 2 + w / 2, (h + z + lh / 2) / 2)), (((b - lb) / 2, w, lh), (-(b + lb) / 4, -t / 2 + w / 2, z)), (((b - lb) / 2, w, lh), ((b + lb) / 4, -t / 2 + w / 2, z)))): B.kasten(f"{name}_v{i}", mm, m, c, .002, o)
        knete(name + "_lr", nur(weg(.0, kas((0, -t / 2, z), (lb / 2 + .016, .006, lh / 2 + .016), .005), kas((0, -t / 2, z), (lb / 2 - .004, .05, lh / 2 - .004), .02)), kas((0, -t / 2 - .001, z), (1, .014, 1), 0)), dk, .005, o)
    else: B.kasten(name + "_v", (b, w, h), m, (0, -t / 2 + w / 2, h / 2), .005, o)
    B.kasten(name + "_kl", (.075, .004, h * .985), mat("#e6cf9c", .35, 0, glanz=.5), (0 if not loch else b * .40, -t / 2 - .001, h / 2), .001, o); D_ = []
    for s in (-1, 1):
        d = B.leer(f"{name}_d{s}", (s * (b / 2 - .002), 0, h), o); B.kasten(f"{name}_dk{s}", (b / 2 - .004, t, w * .8), m, (-s * (b / 4 - .001), 0, w * .4), .005, d); B.kasten(f"{name}_dl{s}", (b / 2 - .01, .072, .003), mat("#e6cf9c", .35, 0, glanz=.5), (-s * (b / 4), 0, w * .8 + .002), .001, d); D_.append(d)
    y = -t / 2 - .004; hoch = [(.60, .5)] if len(zeilen) == 1 else [(.66, .5), (.33, .5)]
    for i, (z, (p, _)) in enumerate(zip(zeilen, hoch)): B.schrift(f"{name}_s{i}", z, mat("#3a2614", .8, 0), h * (.30 if i == 0 else .22), (0, y, h * (p if not loch else .30 - .0 * i)), (90, 0, 0), o, .0015, ANTON, breit=b * .84)
    if kreuz: [B.kasten(f"{name}_kr{s}", (.30, .004, .05), mat("#c23a2e", .6, .1), (0, y - .002, h * .5), .002, o, (0, s * 40, 0)) for s in (-1, 1)]
    return o, D_


def klappen(D_, a):
    """a = 0 zu … 1 offen (nach außen umgeschlagen)"""
    for s, d in zip((-1, 1), D_): d.rotation_euler = (0, s * -math.radians(128 * a), 0)


def karre(name):
    """Sackkarre: Ladefläche nach −y, Griffe oben nach +y; Ursprung am Boden unter der Achse"""
    o = B.leer(name); ro, sw, me = mat("#d8322b", .35, .04, glanz=.5), mat("#23262c", .55, .1), mat("#8f98a2", .3, 0, glanz=.6); B.kasten(name + "_pl", (.50, .46, .022), me, (0, -.30, .055), .008, o)
    for s in (-1, 1): B.rohr(f"{name}_h{s}", [(s * .19, -.045, .06), (s * .19, -.04, .60), (s * .19, -.035, 1.12), (s * .19, -.01, 1.26), (s * .18, .09, 1.33)], .017, ro, o, 12); B.rohr(f"{name}_g{s}", [(s * .18, .075, 1.325), (s * .178, .13, 1.345), (s * .176, .19, 1.352)], .026, sw, o, 12); B.zyl(f"{name}_r{s}", .105, .055, sw, (s * .235 + .0275, .02, .105), o, (0, -90, 0), .02, 30); B.zyl(f"{name}_n{s}", .045, .062, ro, (s * .235 + .031, .02, .105), o, (0, -90, 0), .01, 20)
    [B.rohr(f"{name}_q{i}", [(-.19, -.042, z), (0, -.050, z), (.19, -.042, z)], .013, ro, o, 10) for i, z in enumerate((.32, .62, .92))]; return o


def montagswecker(name, farbe="#c23a2e"):
    """Wecker, auf dem nur MO steht; Zifferblatt nach −y, Mitte im Ursprung. Rückgabe (Gruppe, Klöppel)"""
    o = B.leer(name); r = .078; m, d = mat(farbe, .3, .05, glanz=.7), mat("#23262c", .5, 0); B.zyl(name + "_g", r, .058, m, (0, .029, 0), o, (90, 0, 0), .012, 40); B.zyl(name + "_z", r * .87, .004, mat("#fdf8ea", .5, 0, leucht=.12), (0, -.028, 0), o, (90, 0, 0), .001, 40); B.schrift(name + "_t", "MO", d, .078, (0, -.034, -.003), (90, 0, 0), o, .0015, ANTON)
    [B.kugel(f"{name}_b{s}", .031, mat("#e8b53a", .2, 0, glanz=.9), (s * .044, 0, r + .010), o, 20, (1, 1, .75)) for s in (-1, 1)]; [B.rohr(f"{name}_f{s}", [(s * .042, 0, -r * .75), (s * .058, 0, -r * 1.14)], .008, m, o, 10) for s in (-1, 1)]; k = B.leer(name + "_kl", (0, 0, r), o); B.rohr(name + "_ks", [(0, 0, 0), (0, 0, .034)], .004, d, k, 8); B.kugel(name + "_kk", .011, d, (0, 0, .036), k, 12); return o, k


def funke(name, g=1.):
    """Glitzerstern, leuchtet"""
    o = B.leer(name); knete(name + "_f", zus(.004, *[kap((-math.cos(a) * .058, 0, -math.sin(a) * .058), (math.cos(a) * .058, 0, math.sin(a) * .058), .0036) for a in np.arange(4) * math.pi / 4], ell((0, 0, 0), (.017, .012, .017))), licht_mat("#fff0a8", 16.), .0035, o); o.scale = (g,) * 3; return o


def boeller(name):
    """dicker Böller, die Lunte ist fast weg; Achse z, Ursprung in der Mitte. Rückgabe (Gruppe, Funke)"""
    o = B.leer(name); r, h = .043, .21; B.zyl(name + "_k", r, h, mat("#d8322b", .5, .12, 60), (0, 0, -h / 2), o, (0, 0, 0), .010, 36)
    for i, z in enumerate((-.078, .062)): B.zyl(f"{name}_b{i}", r + .0015, .020, mat("#f6c53a", .4, .05), (0, 0, z), o, (0, 0, 0), .003, 36)
    B.zyl(name + "_d", r * .80, .006, mat("#8a5632", .9, .3), (0, 0, h / 2 - .002), o, n=24); B.rohr(name + "_l", [(0, 0, h / 2), (.002, 0, h / 2 + .014), (.007, 0, h / 2 + .027)], .0055, mat("#efe7d6", .9, .3), o, 8); f = funke(name + "_fu", 1.); f.parent = o; f.location = (.009, -.004, h / 2 + .034)
    t = B.schrift(name + "_t", "BUMM", mat("#fff3d6", .6, 0), .050, (0, -r - .0015, .008), (90, -90, 0), o, .001, ANTON); return o, f


def rolle(name):
    """Klopapierrolle, liegt mit dem Loch nach ±y; Mitte im Ursprung"""
    P = [(.021, -.050), (.055, -.050), (.060, -.046), (.061, 0), (.060, .046), (.055, .050), (.021, .050), (.021, -.050)]; o = B.dreh(name, P, mat("#fdfbf5", .95, .35, 46), n=34, zu=False); o.data.materials.append(mat("#b98a55", .9, .1)); n = 34
    for i, p in enumerate(o.data.polygons): p.material_index = 1 if i // n == len(P) - 2 else 0
    o.data.transform(Matrix.Rotation(math.radians(90), 4, "X")); return o


def klowagen(name):
    """Bollerwagen, turmhoch mit Klopapier beladen; Ursprung am Boden"""
    o = B.leer(name); ro, ho, sw = mat("#c23a2e", .45, .08, glanz=.4), mat("#b98a55", .6, .2, 50), mat("#23262c", .55, .1); B.kasten(name + "_bo", (.86, .48, .03), ho, (0, 0, .20), .008, o)
    for i, (m, c) in enumerate((((.86, .028, .15), (0, -.236, .28)), ((.86, .028, .15), (0, .236, .28)), ((.028, .48, .15), (-.42, 0, .28)), ((.028, .48, .15), (.42, 0, .28)))): B.kasten(f"{name}_w{i}", m, ro, c, .008, o)
    for x in (-.30, .30):
        for y in (-.26, .22): B.zyl(f"{name}_r{x}{y}", .095, .04, sw, (x, y + .02, .095), o, (90, 0, 0), .015, 26); B.zyl(f"{name}_n{x}{y}", .042, .046, ro, (x, y + .018, .095), o, (90, 0, 0), .008, 18)
    r = rolle(name + "_ro"); r.hide_render = True; r.location = (0, 0, -9); z, d = .275, .118; R_ = []
    for k, n in enumerate((6, 5, 6, 5, 4, 5, 4, 3, 2, 1)):
        for j in range(3 if k < 8 else 2):
            for i in range(n): c = kopie(r, ((i - (n - 1) / 2) * d + .006 * math.sin(k * 3 + i), (j - (1 if k < 8 else .5)) * .108, z + k * .104), (0, (i * 47 + k * 31) % 360, 0), o); R_.append(c)
    return o, R_


def schnuller(name):
    """Schild außen am Mund, Ring nach vorn (−y); Ursprung an den Lippen"""
    o = B.leer(name); m = mat("#3f8fbf", .25, 0, glanz=.8); knete(name + "_s", beulig(ell((0, -.010, 0), (.056, .013, .038)), .001, .05), m, .004, o); B.kugel(name + "_k", .018, mat("#f6c53a", .25, 0, glanz=.8), (0, -.022, 0), o, 20, (1, .8, 1)); knete(name + "_r", ring((0, -.040, -.020), .030, .0055, (72, 0, 0)), mat("#f3ead7", .25, 0, glanz=.8), .0035, o); return o


def ballon18(name):
    """goldene Folienzahl an einer Schnur; Ursprung an der Hand"""
    o = B.leer(name); g = mat("#f0b93a", .14, .05, 20, glanz=1.); k = B.leer(name + "_z", (0, 0, .95), o)
    for x, c in ((-.115, "1"), (.115, "8")):
        t = B.schrift(name + "_" + c, c, g, .50, (x, 0, 0), (90, 0, 0), k, .040, NUNITO); t.data.bevel_depth = .034; t.data.bevel_resolution = 4; t.data.offset = -.012
    B.rohr(name + "_sn", [(0, 0, 0), (.02, 0, .30), (-.01, 0, .55), (0, 0, .76)], .0035, mat("#f3ead7", .7, 0), o, 6); return o, k


def schein(name):
    """Geldschein mit Schwung (Fantasieschein)"""
    n = 9; u = np.linspace(-.5, .5, n); Y = .014 * np.sin(u * 5.5); P = [(x * .17, y, z) for x, y in zip(u, Y) for z in (-.042, .042)]; o = B.objekt(name, P, [(2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1) for i in range(n - 1)], mat("#58b86a", .7, 0, leucht=.10)); i = B.objekt(name + "_i", [(x * .60, y - .0012, z * .60) for x, y, z in P], [(2 * k, 2 * k + 2, 2 * k + 3, 2 * k + 1) for k in range(n - 1)], mat("#d9f2c8", .7, 0, leucht=.10), o); return o


def umzugsauto(name):
    """kleiner offener Laster in Babygröße, fährt nach −x; Ursprung am Boden in der Mitte. Rückgabe (Gruppe, Räder, Lenkrad)"""
    o = B.leer(name); ge, bl, sw, we = mat("#f6c53a", .28, .03, glanz=.8), mat("#3f8fbf", .3, .03, glanz=.7), mat("#23262c", .55, .1), mat("#efe7d6", .4, 0, glanz=.4); knete(name + "_f", beulig(weg(.02, zus(.05, kas((-.52, 0, .30), (.30, .27, .15), .08), kas((-.78, 0, .24), (.14, .26, .10), .07), kas((-.05, 0, .20), (.85, .24, .05), .04)), kas((-.42, 0, .50), (.17, .20, .22), .05)), .002, .3, 1), ge, .012, o)
    B.kasten(name + "_p", (.86, .56, .05), bl, (.36, 0, .27), .015, o); [B.kasten(f"{name}_pw{i}", m, bl, c, .01, o) for i, (m, c) in enumerate((((.86, .035, .17), (.36, -.265, .36)), ((.86, .035, .17), (.36, .265, .36)), ((.035, .56, .30), (-.06, 0, .42))))]; R_ = []
    for x in (-.62, .52):
        for y in (-.27, .27): g = B.leer(f"{name}_ra{x}{y}", (x, y, .13), o); B.zyl(f"{name}_r{x}{y}", .13, .08, sw, (0, .04, 0), g, (90, 0, 0), .025, 30); [B.kugel(f"{name}_n{x}{y}{i}", .022, we, (math.cos(a) * .062, -.036, math.sin(a) * .062), g, 12, (1, .6, 1)) for i, a in enumerate(np.arange(4) * math.pi / 2)]; R_.append(g)
    for y in (-.15, .15): B.kugel(f"{name}_l{y}", .045, licht_mat("#fff2cc", 6.), (-.915, y, .28), o, 18, (.5, 1, 1))
    l = B.leer(name + "_lr", (-.66, 0, .50), o, (0, -58, 0)); knete(name + "_lk", zus(.006, ring((0, 0, 0), .085, .013), *[kap((0, 0, 0), (math.cos(a) * .085, math.sin(a) * .085, 0), .008) for a in (0, 2.1, 4.2)]), sw, .005, l); B.schrift(name + "_t", "2027", mat("#c23a2e", .5, 0), .125, (.36, -.285, .365), (90, 0, 0), o, .002, ANTON); return o, R_, l


def koffer(name, farbe="#8a5632"):
    """alter Koffer, Griff oben im Ursprung"""
    o = B.leer(name); m, k = mat(farbe, .5, .2, 40, glanz=.2), mat("#e2c48a", .5, .1); B.kasten(name + "_k", (.44, .15, .30), m, (0, 0, -.20), .03, o); [B.kasten(f"{name}_b{x}", (.035, .156, .306), k, (x, 0, -.20), .012, o) for x in (-.13, .13)]; B.rohr(name + "_g", [(-.06, 0, -.045), (-.05, 0, -.012), (0, 0, 0), (.05, 0, -.012), (.06, 0, -.045)], .011, mat("#23262c", .5, .1), o, 10); knete(name + "_h", beulig(zus(.02, kap((.17, -.02, -.06), (.26, -.05, -.17), .035, .025)), .004, .05), mat("#9db4cc", .9, .3, 80), .006, o); return o


def dosen(name, orte, namen=("WACH", "ZACK")):
    """leere Energydosen einer erfundenen Marke"""
    G = []
    for i, (x, y, z, rx, rz) in enumerate(orte): o = B.leer(f"{name}{i}", (x, y, z), None, (rx, 0, rz)); f = ("#5b2fc0", "#2fae6a")[i % 2]; B.zyl(f"{name}{i}_k", .030, .115, mat(f, .25, .02, glanz=.9), (0, 0, 0), o, n=26); B.zyl(f"{name}{i}_o", .026, .006, mat("#cfd3d8", .2, 0, glanz=.9), (0, 0, .114), o, n=22); B.schrift(f"{name}{i}_t", namen[i % 2], mat("#fff3d6", .4, 0), .034, (0, -.0315, .058), (90, 0, 0), o, .0005, ANTON); G.append(o)
    return G


# ================================================================== 1. Haustür von außen
def vordertuer():
    """Backsteinhaus mit grüner Tür, Klingelschild JONAS, Fußmatte. Tür an der linken Kante drehbar (R["tuer"], geht nach innen auf)"""
    R = Q.strasse(); weg_ = ("s_auto", "s_pf")
    for o in [o for o in bpy.data.objects if o.name.startswith(weg_)]:
        for c in list(o.children_recursive) + [o]:
            if c.name in bpy.data.objects: bpy.data.objects.remove(c)
    h = B.leer("t_angel", (-.43, 1.74, 0)); bpy.context.view_layer.update()
    for o in [o for o in bpy.data.objects if o.name == "s_tuer" or o.name.startswith(("s_tf", "s_kn", "s_kranz", "s_kr"))]: o.location = o.location - h.location if o.name.startswith(("s_tuer", "s_tf", "s_kn")) else o.location; o.parent = h; o.matrix_parent_inverse = Matrix() if o.name.startswith(("s_tuer", "s_tf", "s_kn")) else Matrix.Translation(-h.location)
    for i, o in enumerate(o for o in bpy.data.objects if o.name.startswith("s_kr") and not o.name.startswith("s_kranz") and o.location.length > 1.2): o.parent = h; o.matrix_parent_inverse = Matrix.Translation(-h.location)
    R["tuer"] = h; we = mat("#efe7d6", .6, .08)
    # Klingel mit Namensschild, rechts neben der Tür
    ms = mat("#d9a441", .25, .03, glanz=.8); B.kasten("t_kl", (.235, .030, .34), ms, (.735, 1.685, 1.285), .018); B.kasten("t_ks", (.195, .012, .080), mat("#fbf6e8", .5, 0, leucht=.35), (.735, 1.668, 1.375), .006); B.schrift("t_kt", "JONAS", mat("#23262c", .6, 0), .070, (.735, 1.660, 1.374), (90, 0, 0), None, .001, ANTON, breit=.175)
    B.zyl("t_kr", .052, .012, mat("#8a6424", .3, 0, glanz=.6), (.735, 1.672, 1.225), None, (90, 0, 0), .004, 36); R["knopf"] = B.zyl("t_kk", .036, .022, mat("#f4f1ea", .25, 0, glanz=.8, leucht=.45), (.735, 1.664, 1.225), None, (90, 0, 0), .008, 36)
    # Vordach mit Schnee, Lampe, Fußmatte, Hausnummer
    B.kasten("t_vd", (1.34, .52, .07), mat("#4a3526", .6, .15, 40), (0, 1.46, 1.99), .02); [B.kasten(f"t_vs{s}", (.05, .42, .05), we, (s * .58, 1.50, 1.88), .01, None, (-34, 0, 0)) for s in (-1, 1)]; R["dachschnee"] = knete("t_vn", beulig(kas((0, 1.45, 2.075), (.68, .27, .060), .05), .014, .22, 3), mat("#f2f6ff", .7, .35, 40), .014)
    B.kasten("t_lh", (.10, .12, .16), mat("#23262c", .4, 0, glanz=.5), (-.735, 1.62, 1.50), .02); B.kugel("t_lk", .060, licht_mat("#ffd98a", 9.), (-.735, 1.56, 1.42), n=24); R["lampe"] = B.lampe("t_L", "POINT", (-.62, 1.30, 1.46), 13, "#ffcf80", .09); B.kasten("t_fm", (.80, .46, .022), mat("#8a5632", .98, .6, 110), (0, 1.03, .045), .008); B.schrift("t_ft", "NICHT VOR 14 UHR", mat("#f3ead7", .9, 0), .10, (0, 1.03, .058), (0, 0, 0), None, .001, ANTON, breit=.70); B.schrift("t_hn", "13", mat("#f3ead7", .5, 0), .15, (-.735, 1.69, 1.75), (90, 0, 0), None, .006, ANTON)
    # Flur hinter der Tür
    R["innen"] = [flaeche("t_iw", [(-1.1, 3.3, 0), (1.1, 3.3, 0), (1.1, 3.3, 2.6), (-1.1, 3.3, 2.6)], mat("#2d6a70", .85, 0, bild=T + "tapete2.png"), .95), boden("t_ib", -1.1, 1.1, 1.72, 3.3, mat("#a8703e", .45, 0, bild=T + "dielen.png"), .55, .012), seite("t_i1", -.95, 1.80, 3.3, 0, 2.6, mat("#b98a55", .9, 0)), seite("t_i2", .95, 1.80, 3.3, 0, 2.6, mat("#b98a55", .9, 0))]; R["flurlicht"] = B.lampe("t_iL", "POINT", (0, 2.55, 1.9), 0, "#ffd596", .15)
    R["l1"], R["l3"] = bpy.data.objects["s_L1"], bpy.data.objects["s_L3"]; return R


# ================================================================== 2. Stube: links die Couch unterm Fenster, rechts die Haustür von innen
TX, TB, TH = .86, .94, 1.82                                                # Tür: Mitte, Breite, Höhe
LOCH = (.42, .0, .35, .31)                                                 # Loch im Boden: Mitte x, y, halbe Maße


def stube():
    R = {}; Y = 2.1; tap = mat("#2d6a70", .85, 0, bild=T + "tapete2.png"); di = mat("#a8703e", .45, 0, bild=T + "dielen.png"); lx, ly, lb, lt = LOCH
    for i, (a, b, c, d) in enumerate(((-2.6, 2.6, ly + lt, Y), (-2.6, lx - lb, ly - lt, ly + lt), (lx + lb, 2.6, ly - lt, ly + lt), (-2.6, 2.6, -3.4, ly - lt))): boden(f"w_bo{i}", a, b, c, d, di, .55)
    R["deckel"] = boden("w_heil", lx - lb, lx + lb, ly - lt, ly + lt, di, .55)
    # Loch: ausgefranste Dielen und ein dunkler Schacht
    q = np.random.default_rng(3); ho = mat("#8a5a30", .7, .3, 40); hell = mat("#d9a86a", .8, .3, 40); L = []
    for i in range(26):
        a = i / 26 * 4; s = int(a); u = (a - s) * 2 - 1; x, y = ((u * lb, -lt), (lb, u * lt), (-u * lb, lt), (-lb, -u * lt))[s]; n = V(-x / lb if s % 2 else 0, 0 if s % 2 else -y / lt, 0); l = q.uniform(.03, .13)
        L.append(B.kasten(f"w_sp{i}", (.035 + .03 * q.random(), l * 2, .022), hell if i % 3 else ho, (lx + x + n.x * l * .3, ly + y + n.y * l * .3, -.010 - .02 * q.random()), .003, None, (q.uniform(-32, 6), q.uniform(-14, 14), math.degrees(math.atan2(n.y, n.x)) + 90 + q.uniform(-16, 16))))
    sch = mat("#1a1210", .95, 0)
    for i, (x0, y0, x1, y1) in enumerate(((lx - lb, ly - lt, lx + lb, ly - lt), (lx + lb, ly - lt, lx + lb, ly + lt), (lx + lb, ly + lt, lx - lb, ly + lt), (lx - lb, ly + lt, lx - lb, ly - lt))): L.append(flaeche(f"w_sc{i}", [(x0, y0, -.02), (x1, y1, -.02), (x1, y1, -2.4), (x0, y0, -2.4)], sch))
    L.append(boden("w_sk", lx - lb, lx + lb, ly - lt, ly + lt, mat("#060404", 1., 0), 1., -2.4)); R["loch"] = L
    # Teppich vor der Couch
    flaeche("w_tepp", [(-2.0, -.62, .006), (-.34, -.62, .006), (-.34, 1.75, .006), (-2.0, 1.75, .006)], mat("#8d2f3b", .95, 0, bild=T + "teppich.png"), .40)
    # Rückwand mit Fenster und Türöffnung
    FE = (-1.50, -.40, 1.18, 2.14); t0, t1 = TX - TB / 2, TX + TB / 2
    for i, (a, b, c, d) in enumerate(((-2.6, FE[0], .78, 2.75), (FE[0], FE[1], .78, FE[2]), (FE[0], FE[1], FE[3], 2.75), (FE[1], t0, .78, 2.75), (t0, t1, TH, 2.75), (t1, 2.6, .78, 2.75))): flaeche(f"w_wa{i}", [(a, Y, c), (b, Y, c), (b, Y, d), (a, Y, d)], tap, .95)
    seite("w_li", -2.3, -3.4, Y, .78, 2.75, tap, .95); seite("w_re", 2.3, -3.4, Y, .78, 2.75, tap, .95); boden("w_de", -2.6, 2.6, -3.4, Y, mat("#efe6d4", .9, .1), 1., 2.75)
    we = mat("#efe7d6", .5, .08, 40, glanz=.15)
    for i, (a, b) in enumerate(((-2.6, t0 - .05), (t1 + .05, 2.6))): B.kasten(f"w_so{i}", (b - a, .04, .80), we, ((a + b) / 2, Y - .01, .40), .004); B.kasten(f"w_le{i}", (b - a, .07, .05), we, ((a + b) / 2, Y - .025, .80), .015)
    for s in (-1, 1): B.kasten(f"w_ss{s}", (.04, 5.5, .80), we, (s * 2.29, -.65, .40), .004); B.kasten(f"w_sl{s}", (.07, 5.5, .05), we, (s * 2.275, -.65, .80), .015)
    for i in range(6): B.kasten(f"w_fd{i}", (.40, .03, .52), we, (-2.25 + i * .48, Y - .034, .40), .012)
    B.kasten("w_fd9", (.62, .03, .52), we, (1.86, Y - .034, .40), .012); xm = (FE[0] + FE[1]) / 2; bb = FE[1] - FE[0]
    for i, (w, h, x, z) in enumerate(((bb + .12, .075, xm, FE[3] + .03), (bb + .22, .06, xm, FE[2] - .03), (.075, 1.02, FE[0] - .03, 1.66), (.075, 1.02, FE[1] + .03, 1.66))): B.kasten(f"w_fr{i}", (w, .12, h), we, (x, Y - .02, z), .015)
    R["kreuz"] = [B.kasten("w_kz0", (.045, .05, .96), we, (xm, Y - .01, 1.66), .012), B.kasten("w_kz1", (bb, .044, .045), we, (xm, Y - .01, 1.74), .012)]; knete("w_fs", beulig(kap((FE[0] + .02, Y + .10, 1.19), (FE[1] - .02, Y + .10, 1.19), .045), .012, .2, 2), mat("#f2f6ff", .7, .3, 50), .012)
    vorhang("w_vl", FE[0] - .30, FE[0] + .06, Y - .10, .90, 2.36, "#b0392f", 4); vorhang("w_vr", FE[1] - .06, FE[1] + .28, Y - .10, .90, 2.36, "#b0392f", 4); B.rohr("w_st", [(FE[0] - .38, Y - .10, 2.38), (xm, Y - .10, 2.38), (FE[1] + .36, Y - .10, 2.38)], .016, mat("#d9a441", .3, 0, glanz=.6), n=10)
    # Haustür von innen: Angel rechts, geht in die Stube auf
    [B.kasten(f"w_tr{i}", m, we, o, .015) for i, (m, o) in enumerate((((TB + .20, .13, .10), (TX, Y - .01, TH + .05)), ((.10, .13, TH + .04), (t0 - .05, Y - .01, TH / 2)), ((.10, .13, TH + .04), (t1 + .05, Y - .01, TH / 2)), ((TB, .30, .03), (TX, Y + .10, .005))))]
    h = B.leer("w_angel", (t1 - .01, Y + .02, 0)); gr, g2 = mat("#2f6f5f", .45, .1, glanz=.3), mat("#28594d", .45, .1); B.kasten("w_tb", (TB - .03, .055, TH - .03), gr, (-TB / 2 + .015, 0, TH / 2), .015, h); [B.kasten(f"w_tf{i}", (.32, .02, .52), g2, (-TB / 2 + .015 + x, -.030, z), .012, h) for i, (x, z) in enumerate(((-.2, .48), (.2, .48), (-.2, 1.26), (.2, 1.26)))]
    R["tuer"] = h; me, go = mat("#aeb5bd", .25, 0, glanz=.8), mat("#d9a441", .25, 0, glanz=.8); B.zyl("w_kn", .034, .05, go, (-TB + .10, -.03, .88), h, (90, 0, 0), .012, 24); B.kugel("w_kk", .036, go, (-TB + .10, -.085, .88), h, 22); B.zyl("w_spion", .022, .02, go, (-TB / 2 + .015, -.028, 1.50), h, (90, 0, 0), .006, 20); B.kugel("w_spg", .013, mat("#14161a", .1, 0, glanz=1.), (-TB / 2 + .015, -.048, 1.50), h, 14)
    # fünf Schlösser: Riegel, Riegel, Kette, Vorhängeschloss, Balken (R["riegel"] = [(Objekt, offen, zu)])
    R["riegel"] = []
    for i, z in enumerate((1.68, 1.06)): B.kasten(f"w_rh{i}", (.20, .022, .075), me, (-TB + .16, -.036, z), .008, h); r = B.rohr(f"w_rr{i}", [(-.10, 0, 0), (0, 0, 0), (.10, 0, 0)], .015, go, h, 12); B.kugel(f"w_rk{i}", .020, go, (.05, -.022, 0), r, 14); R["riegel"].append((r, V(-TB + .24, -.056, z), V(-TB + .09, -.056, z)))
    k = B.leer("w_ke", (0, 0, 0), h); [knete(f"w_kg{i}", nur(ring((0, 0, 0), .021, .0062, (90 if i % 2 else 0, 0, 90 if i % 2 else 0)), kas((0, 0, 0), (1, 1, 1), 0)), me, .004, k, (i * .032, 0, -.030 * math.sin(i / 8 * math.pi))) for i in range(9)]; R["riegel"].append((k, V(-TB + .10, -.060, 1.40), V(-TB - .02, -.060, 1.40)))
    vs = B.leer("w_vs", (0, 0, 0), h); B.kasten("w_vk", (.11, .042, .09), go, (0, 0, -.045), .014, vs); B.rohr("w_vb", [(-.032, 0, 0), (-.032, 0, .035), (-.018, 0, .056), (.018, 0, .056), (.032, 0, .035), (.032, 0, 0)], .008, me, vs, 10); B.kasten("w_vh", (.17, .02, .05), me, (-TB + .12, -.034, .70), .006, h); R["riegel"].append((vs, V(-TB + .12, -.070, 1.02), V(-TB + .12, -.070, .67)))
    ba = B.leer("w_ba", (0, 0, 0), h); B.kasten("w_bk", (TB + .24, .055, .115), mat("#b98a55", .6, .25, 40), (0, 0, 0), .012, ba); [B.kasten(f"w_bh{s}", (.05, .11, .15), me, (TX + s * (TB / 2 + .055), Y - .10, .44), .008) for s in (-1, 1)]; R["riegel"].append((ba, V(-TB / 2 + .01, -.12, 1.30), V(-TB / 2 + .01, -.115, .45)))
    # draußen: Schnee, Häuser, Himmel, Vordachlampe
    flaeche("w_sn", [(-30, Y + .06, -.02), (30, Y + .06, -.02), (30, 40, -.02), (-30, 40, -.02)], mat("#dfe8ff", .75, .3, 9)); R["nacht"] = flaeche("w_hi", [(-26, 34, -1), (26, 34, -1), (26, 34, 26), (-26, 34, 26)], mat("#18204a", .9, 0, leucht=1.25, bild=T + "himmel.png"))
    [setattr(R["nacht"].data.uv_layers[0].data[i], "uv", u) for i, u in enumerate(((0, 0), (1, 0), (1, 1), (0, 1)))]; O.skyline("w_sk", 27, -24, 24, mat("#2b2f63", .9, 0, leucht=.16), mat("#c9d5ff", .8, 0, leucht=.20), licht_mat("#ffc76a", 3.0)); R["schnee"] = schnee("w_fl", 260, (-2.6, 2.6), (2.5, 6.5), (0, 3.2), .013, rund=True)
    R["feuer"] = O.grossfeuerwerk("w_fw", 24, ((-5.6, 6.6, 1.9, "#ffc21a", "#ff4d5e"), (-3.0, 7.9, 1.7, "#3fb4ff", "#ffffff"), (-.6, 6.9, 1.8, "#ff3b58", "#ffd23a"), (4.4, 7.4, 2.1, "#5dff6a", "#ffe07a"), (8.6, 6.6, 1.9, "#ff5ae0", "#7ad0ff"), (6.4, 9.6, 1.7, "#ffc21a", "#ffffff"), (1.6, 9.2, 1.7, "#ff8a1f", "#fff0b0")), 2.4); R["aussen"] = B.lampe("w_L7", "AREA", (TX, 3.9, 2.5), 30, "#ffe2b8", 1.0, (TX, 2.9, .9)); R["aussen2"] = B.lampe("w_L8", "AREA", (-1.0, 3.6, 2.7), 34, "#cfdcff", 1.6, (-.6, 5.6, .9))
    # Couch, Kissen, Tisch, Stehlampe
    R["sofa"] = O.sofa("w_sofa"); R["sofa"].location = (-.95, 1.42, 0); R["kissen"] = O.kissen("w_kis"); R["steh"], R["stehl"] = O.lampe_steh("w_steh", (-2.02, 1.62, 0)); hz = mat("#8a5632", .45, .15, 50, glanz=.3); ti = B.leer("w_tisch", (-.95, .42, 0)); B.kasten("w_ti", (.86, .46, .04), hz, (0, 0, .36), .014, ti); [B.zyl(f"w_tz{x}{y}", .020, .34, hz, (x * .37, y * .17, 0), ti, n=14) for x in (-1, 1) for y in (-1, 1)]; R["tisch"] = ti
    B.kasten("w_fb", (.045, .15, .018), mat("#23262c", .4, 0, glanz=.4), (-1.02, .30, .39), .006, None, (0, 0, 24)); R["dosen"] = dosen("w_do", ((-1.27, .36, .38, 0, 14), (-1.20, .47, .38, 0, -20), (-.60, .50, .38, 0, 8), (-1.31, .50, .38, 0, 40), (-.24, .92, .032, 90, 60), (-1.72, -.10, .032, 90, -30), (1.62, 1.70, .02, 0, 10), (1.69, 1.76, .02, 0, 30), (1.655, 1.72, .137, 0, -14), (1.55, 1.80, .02, 0, -8), (1.62, 1.79, .137, 0, 20), (1.63, 1.75, .254, 0, 0)))
    # Pizzakartons
    for i, (w, f) in enumerate(((6, "#e6d2a4"), (-9, "#dcc38e"), (12, "#e6d2a4"))): B.kasten(f"w_pk{i}", (.36, .36, .045), mat(f, .8, .15, 40), (-1.98, .55, .03 + .047 * i), .006, None, (0, 0, w))
    B.schrift("w_pt", "PIZZA", mat("#c23a2e", .7, 0), .11, (-1.98, .55, .152), (0, 0, 12), None, .001, ANTON)
    # Uhr, Kalender, Garderobe, Pflanze, Spielekonsole
    ux, uz = .055, 1.84; B.zyl("w_uh", .165, .03, mat("#f6f0e0", .5, 0, leucht=.10), (ux, Y - .015, uz), None, (90, 0, 0), n=48); knete("w_ur", ring((ux, Y - .04, uz), .165, .017, (90, 0, 0)), mat("#d9a441", .3, 0, glanz=.6), .006); [B.kasten(f"w_us{i}", (.007, .004, .030 if i % 3 == 0 else .018), mat("#23262c", .6, 0), (ux + math.sin(i * math.pi / 6) * .130, Y - .048, uz + math.cos(i * math.pi / 6) * .130), 0, None, (0, i * 30, 0)) for i in range(12)]; R["zeiger"] = []
    for l, d in ((.078, .010), (.118, .007)): g = B.leer(f"w_z{l}", (ux, Y - .052 - .004 * (l > .1), uz)); B.kasten(f"w_zz{l}", (d * 2, .005, l), mat("#23262c", .5, 0), (0, 0, l / 2), .002, g); R["zeiger"].append(g)
    zeiger(R, 23, 55); B.kasten("w_ka", (.23, .012, .30), mat("#fbf6e8", .7, .05), (ux, Y - .012, 1.36), .004); B.kasten("w_kb", (.23, .016, .085), mat("#c23a2e", .6, .05), (ux, Y - .014, 1.468), .004); B.schrift("w_kc", "DEZEMBER", mat("#fff3d6", .6, 0), .055, (ux, Y - .024, 1.468), (90, 0, 0), None, .001, ANTON, breit=.19); B.schrift("w_kd", "31", mat("#23262c", .6, 0), .17, (ux, Y - .022, 1.325), (90, 0, 0), None, .001, ANTON)
    B.kasten("w_ga", (.52, .035, .07), hz, (1.80, Y - .03, 1.62), .01); [B.rohr(f"w_gh{i}", [(x, Y - .045, 1.62), (x, Y - .10, 1.60), (x, Y - .115, 1.64)], .010, go, n=8) for i, x in enumerate((1.62, 1.80, 1.98))]; knete("w_ja", beulig(zus(.06, ell((1.70, Y - .12, 1.30), (.13, .07, .25)), kap((1.62, Y - .12, 1.42), (1.58, Y - .12, 1.12), .05), kap((1.78, Y - .12, 1.42), (1.82, Y - .12, 1.12), .05)), .012, .10, 2), mat("#3f8fbf", .9, .3, 60), .012); knete("w_sl", beulig(kap((1.98, Y - .11, 1.58), (2.0, Y - .11, 1.16), .045, .055), .010, .08, 5), mat("#e2a21f", .95, 0, strick=70.), .010)
    B.zyl("w_top", .10, .20, mat("#d65b8d", .5, .1), (2.02, 1.62, 0), r2=.125); knete("w_pfl", zus(.015, *[kap((2.02, 1.62, .18), (2.02 + math.cos(a) * .20, 1.62 + math.sin(a) * .14, .55 + .16 * math.sin(i * 1.7)), .030, .012) for i, a in enumerate(np.arange(9) * .7)]), mat("#3f8f4c", .6, .3), .009)
    lichterkette("w_lk1", (-2.25, Y - .06, 2.62), (0, Y - .08, 2.60), .10, 15, ("#ffd27a", "#ff7a6a", "#7ac8ff", "#9dff9a"), 6., .019); lichterkette("w_lk2", (0, Y - .08, 2.60), (2.25, Y - .06, 2.62), .10, 15, ("#ffd27a", "#ff7a6a", "#7ac8ff", "#9dff9a"), 6., .019); lichterkette("w_lk3", (-2.25, 1.9, 2.62), (-2.25, -1.8, 2.62), .22, 16); lichterkette("w_lk4", (2.25, 1.9, 2.62), (2.25, -1.8, 2.62), .22, 16)
    for i, (x, y, z, f) in enumerate(((-1.92, 1.72, 2.26, "#d65b8d"), (-2.12, 1.60, 2.04, "#e2a21f"), (.33, 1.98, 2.44, "#3f8fbf"), (2.08, 1.4, 2.25, "#c23a2e"), (1.55, 1.90, 2.42, "#4a9b57"))): D.ballon(f"w_bal{i}", (x, y, z), f, None, .6)
    [Q.rahmen(f"w_bi{i}", (x, y, z), .34, .42, T + d, f, (0, 0, r)) for i, (x, y, z, r, f, d) in enumerate(((-2.27, .9, 1.62, 90, "#d9a441", "zettel_ananas.png"), (-2.27, .2, 1.72, 90, "#6e4226", "zettel_kaese.png"), (2.27, .8, 1.62, -90, "#d9a441", "zettel_kaese.png"), (2.27, .1, 1.74, -90, "#6e4226", "zettel_ananas.png")))]
    # Licht: Hängelampe, Hauptlicht vorn links, Aufheller
    B.dreh("w_lampe", [(.05, .20), (.10, .17), (.22, .02), (.23, 0), (.215, .004), (.09, .155), (0, .17)], mat("#c9713a", .5, .1, glanz=.3), (.12, .30, 2.50)); B.kugel("w_birne", .055, licht_mat("#ffdf9e", 14.), (.12, .30, 2.53), n=16); B.rohr("w_lk", [(.12, .30, 2.68), (.12, .30, 2.71), (.12, .30, 2.75)], .008, mat("#2a2a2e", .5, 0), n=8)
    R["l1"] = B.lampe("w_L1", "POINT", (.12, .30, 2.36), 44, "#ffd596", .12); R["l2"] = B.lampe("w_L2", "AREA", (-1.5, -2.1, 2.35), 66, "#ffe6c4", 1.3, (0, .9, .9)); R["l3"] = B.lampe("w_L3", "AREA", (1.7, -1.6, 1.7), 24, "#ffc7a0", 1.2, (0, .9, .9)); R["loch_l"] = B.lampe("w_L9", "POINT", (lx, ly, -1.6), 0, "#ffb060", .10); B.welt("#ffe9d2", .17); return R


def zeiger(R, std, mi):
    for g, w in zip(R["zeiger"], ((std % 12 + mi / 60) * 30, mi * 6)): g.rotation_euler = (0, math.radians(w), 0)


# ================================================================== 3. Straße mit Menge, Uhr und Himmel
def strasse_nacht():
    """der Platz aus orte.py ohne Couch, Tafel und Mond; dazu die Menge"""
    R = O.platz(); raus = ("o_sofa", "o_kis", "o_tp", "o_tk", "o_ta", "o_tb", "o_tm", "o_t0", "o_t1", "o_t2", "o_t3", "o_t4", "o_mo", "o_lei", "o_ut")
    for o in [o for o in bpy.data.objects if o.name.startswith(raus)]: bpy.data.objects.remove(o)
    for k in ("sofa", "kissen", "tafel", "mond", "mondk", "schnur", "knauf", "leiter"): R.pop(k, None)
    O.HAUT = ("#e6a47c", "#efb795", "#c98660", "#d79a78", "#e2a07c", "#b98058"); B.schrift("o_ut2", "TSCHÜSS 2026", licht_mat("#ffcf5a", 3.), .27, (0, -.09, 3.02), (90, 0, 0), R["uhr"], .002, ANTON); O.volk(R, 8, .62, 2.6, 26.); return R


def rakete(name, farbe="#c23a2e", eltern=None):
    """Silvesterrakete, Spitze nach +z, Ursprung in der Mitte; darunter steht der Funkenschweif still"""
    o = B.leer(name, (0, 0, 0), eltern); B.zyl(name + "_k", .036, .20, mat(farbe, .45, .08, glanz=.3), (0, 0, -.02), o, n=26); B.dreh(name + "_s", [(.046, 0), (.024, .05), (.0, .095)], mat("#f6c53a", .4, .05), (0, 0, .18), o, n=26, zu=False); B.zyl(name + "_b", .0375, .03, mat("#f3ead7", .5, 0), (0, 0, .06), o, n=26); B.rohr(name + "_h", [(.03, 0, .10), (.034, 0, -.20), (.034, 0, -.62)], .0075, mat("#b98a55", .7, .2), o, 8)
    q = np.random.default_rng(len(name)); [B.kugel(f"{name}_f{i}", .010 + .010 * q.random(), licht_mat(("#ffd23a", "#ff8a1f", "#fff0b0")[i % 3], 7.), (q.normal(0, .018 + .0022 * i), q.normal(0, .018 + .0022 * i), -.05 - .020 * i), o, 20) for i in range(26)]; return o


# ================================================================== 4. Backofen von innen
def ofen():
    """Die Kamera steht im Ofen und schaut durch die offene Klappe in die Küche (+y); Pizza auf dem Rost im Vordergrund"""
    R = {}; Y = 1.9; wa = mat("#e8c98a", .85, .12, 40); fl = mat("#7fb0a0", .3, .05, 40, glanz=.5); wand("k_w", -2.4, 2.4, 0, 2.8, Y, wa); boden("k_bo", -2.4, 2.4, -.2, Y, mat("#c9b493", .5, .1)); seite("k_l", -2.0, -.2, Y, 0, 2.8, wa); seite("k_r", 2.0, -.2, Y, 0, 2.8, wa); boden("k_d", -2.4, 2.4, -.2, Y, mat("#efe6d4", .9, .1), 1., 2.8)
    [B.kasten(f"k_f{i}{j}", (.150, .012, .150), fl if (i + j) % 2 else mat("#f3ead7", .3, .05, 40, glanz=.5), (-1.6 + .156 * i, Y - .006, .86 + .156 * j), .005) for i in range(21) for j in range(3)]; sr = mat("#6f9a96", .5, .08); [B.kasten(f"k_s{i}", (.58, .34, .62), sr, (-1.2 + .6 * i, Y - .16, 1.72), .02) for i in range(5)]; [B.kugel(f"k_sk{i}", .020, mat("#d9a441", .3, 0, glanz=.6), (-1.2 + .6 * i + (.20 if i % 2 else -.20), Y - .345, 1.50), n=16) for i in range(5)]; lichterkette("k_lk", (-1.7, Y - .36, 1.40), (1.7, Y - .36, 1.40), .06, 18, ("#ffd27a", "#ff7a6a", "#7ac8ff", "#9dff9a"), 6., .017); D.ballon("k_b1", (-.95, 1.55, 1.28), "#d65b8d", None, .4); D.ballon("k_b2", (1.0, 1.5, 1.22), "#3f8fbf", None, .4)
    # Ofenraum: Emaille, Rostschienen, glühende Heizstäbe; vorn die Öffnung bei y = 0
    em = mat("#262a33", .32, .10, 26, glanz=.7); x, z0, z1, y0 = .36, .50, .95, -.95
    flaeche("k_o1", [(-x, y0, z0), (x, y0, z0), (x, .0, z0), (-x, .0, z0)], em); flaeche("k_o2", [(-x, y0, z1), (-x, .0, z1), (x, .0, z1), (x, y0, z1)], em); seite("k_o3", -x, y0, .0, z0, z1, em); seite("k_o4", x, y0, .0, z0, z1, em)
    rh = mat("#8f98a2", .3, .03, glanz=.7); knete("k_or", weg(.02, kas((0, .02, .725), (.52, .025, .36), .05), kas((0, .02, .725), (x - .012, .2, (z1 - z0) / 2 - .012), .05)), mat("#3a404a", .35, .03, glanz=.6), .010)
    for s in (-1, 1): [B.kasten(f"k_sc{s}{i}", (.014, .86, .012), rh, (s * (x - .008), -.46, z), .004) for i, z in enumerate((.60, .70, .80))]
    R["stab"] = [B.rohr(f"k_h{i}", [(-.30, y, z1 - .035), (-.31, y, z1 - .035), (0, y, z1 - .035), (.31, y, z1 - .035), (.32, y, z1 - .035)], .010, licht_mat("#ff5a1f", 1.7), n=10) for i, y in enumerate((-.06, -.15, -.24))]; [setattr(o, "visible_camera", False) for o in R["stab"]]     # von innen gesehen wäre der vordere Stab nur ein glatter Streifen quer durchs Bild
    for i in range(13): B.rohr(f"k_ro{i}", [(-.33 + .055 * i, -.84, .612), (-.33 + .055 * i, -.42, .612), (-.33 + .055 * i, -.01, .612)], .0055, rh, n=8)
    for i, y in enumerate((-.02, -.42)): B.rohr(f"k_rq{i}", [(-.35, y, .606), (0, y, .606), (.35, y, .606)], .007, rh, n=8)
    # Pizza
    p = B.leer("k_pi", (0, -.235, .622)); knete("k_pt", beulig(zus(.012, ell((0, 0, .006), (.205, .205, .014)), ring((0, 0, .014), .188, .020)), .004, .06, 2), mat("#d99a4a", .7, .4, 50), .006, p); knete("k_pk", beulig(ell((0, 0, .018), (.178, .178, .012)), .006, .05, 4), mat("#f6c544", .35, .5, 40, glanz=.5), .005, p); q = np.random.default_rng(2)
    for i in range(11): a, r = i * 2.4, .150 * math.sqrt((i + .5) / 11); B.zyl(f"k_ps{i}", .030, .007, mat("#c23a2e", .4, .3, 60, glanz=.4), (math.cos(a) * r, math.sin(a) * r, .026), p, (q.uniform(-7, 7), q.uniform(-7, 7), 0), .003, 24)
    for i in range(12): a, r = q.uniform(0, 6.28), .165 * math.sqrt(q.random()); B.kugel(f"k_po{i}", .012, mat(("#3f6b34", "#26262a")[i % 2], .35, .1, glanz=.5), (math.cos(a) * r, math.sin(a) * r, .034), p, 14, (1, 1, .7))
    R["pizza"] = p; R["glut"] = B.lampe("k_G", "AREA", (0, .07, .58), 9, "#ff8a3a", .45, (0, .7, .95)); R["glut"].visible_camera = False; R["glut2"] = B.lampe("k_G2", "POINT", (0, -.45, .84), 1.6, "#ffb060", .06); B.lampe("k_L1", "AREA", (-1.4, .1, 2.4), 34, "#ffe0b8", 1.2, (0, 1.1, 1.)); B.lampe("k_L2", "AREA", (1.5, .3, 1.8), 14, "#ffd0a0", 1., (0, 1.1, 1.)); B.welt("#ffe9cf", .20); return R


def kurzzeit(name):
    """digitaler Küchenwecker, Anzeige nach −y; Mitte im Ursprung"""
    o = B.leer(name); B.kasten(name + "_k", (.21, .050, .135), mat("#f4f1ea", .3, .03, glanz=.6), (0, 0, 0), .022, o); B.kasten(name + "_a", (.172, .006, .076), mat("#120c0c", .2, 0, glanz=.8), (0, -.0255, .016), .004, o); t = B.schrift(name + "_t", "02:00", licht_mat("#ff2a1f", 2.2), .070, (0, -.0305, .016), (90, 0, 0), o, .0008, ANTON); [B.zyl(f"{name}_b{i}", .012, .006, mat(f, .4, 0, glanz=.4), (x, -.026, -.044), o, (90, 0, 0), .002, 16) for i, (x, f) in enumerate(((-.05, "#c23a2e"), (0, "#3f8fbf"), (.05, "#4a9b57")))]; return o, t
