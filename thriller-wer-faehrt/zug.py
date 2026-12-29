"""Kulissen für WER FÄHRT?: Großraumwagen mit Übergang, Bordbistro, Führerstand mit Vorraum, der Zug von außen.
Fahrtrichtung ist überall −y, x zeigt nach rechts, z nach oben. Der Zug steht still, die Welt draußen läuft nach +y vorbei (lauf(), W.R["welt"])."""
import math

import bpy
import numpy as np
from mathutils import Euler, Matrix, Vector

import bau as B
import bilder
import kopf as P
import leute as LE
import mensch as M
from bau import F, bogen, dreh, ell, kap, kas, kasten, knete, kugel, licht_mat, mat, nur, ring, rohr, weg, zus, zyl

SCHRIFTD = bilder.HIER + "/assets/fonts/Anton-Regular.ttf"; T = bilder.T; V = Vector


def tx(n, sx=1., sy=None, rau=.85, beule=.05, leucht=0.): return mat("#ffffff", rau, beule, 40, bild=T + n + ".png", wieder=(sx, sy or sx), leucht=leucht, name="t_" + n)


def uvplan(o, i=0, j=1, v=(0., 0.)):
    """ebene Bildkoordinaten in Metern entlang der Achsen i und j"""
    me = o.data; li = np.empty(len(me.loops), np.int32); me.loops.foreach_get("vertex_index", li); co = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get("co", co); co = co.reshape(-1, 3); L = me.uv_layers.get("UVMap") or me.uv_layers.new(name="UVMap"); L.data.foreach_set("uv", (co[li][:, (i, j)] + np.array(v)).astype(np.float32).ravel()); return o


def tafel(name, b, h, m, ort, rot=(90, 0, 0), eltern=None):
    """Rechteck mit ganzem Bild darauf (steht, zeigt nach −y)"""
    o = B.objekt(name, [(-b / 2, -h / 2, 0), (b / 2, -h / 2, 0), (b / 2, h / 2, 0), (-b / 2, h / 2, 0)], [(0, 1, 2, 3)], m, eltern, ort, False); L = o.data.uv_layers.new(name="UVMap"); L.data.foreach_set("uv", [0, 0, 1, 0, 1, 1, 0, 1]); o.rotation_euler = [math.radians(a) for a in rot]; return o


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



# ------------------------------------------------------------------ laufende Bilder, Hilfsformen
_LM = {}


def lauf_mat(bild, hell=1., klar=False, sx=1., sy=1.):
    """leuchtende Fläche, deren Bild weiterwandern kann (lauf); klar = Durchsichtigkeit aus dem Bild"""
    key = (bild, hell, klar, sx, sy)
    if key in _LM and _LM[key].name in bpy.data.materials: return _LM[key]
    m = bpy.data.materials.new("lauf_" + bild); m.use_nodes = True; N, L = m.node_tree.nodes, m.node_tree.links; t = N.new("ShaderNodeTexImage"); t.image = bpy.data.images.load(T + bild + ".png", check_existing=True); t.extension = "REPEAT"; c = N.new("ShaderNodeTexCoord"); mp = N.new("ShaderNodeMapping"); mp.name = "lauf"; mp.inputs["Scale"].default_value = (sx, sy, 1)
    e = N.new("ShaderNodeEmission"); e.name = "hell"; e.inputs["Strength"].default_value = hell; L.new(c.outputs["UV"], mp.inputs["Vector"]); L.new(mp.outputs["Vector"], t.inputs["Vector"]); L.new(t.outputs["Color"], e.inputs["Color"]); aus = e.outputs[0]
    if klar: tr = N.new("ShaderNodeBsdfTransparent"); mx = N.new("ShaderNodeMixShader"); L.new(t.outputs["Alpha"], mx.inputs["Fac"]); L.new(tr.outputs[0], mx.inputs[1]); L.new(aus, mx.inputs[2]); aus = mx.outputs[0]
    L.new(aus, N["Material Output"].inputs["Surface"]); _LM[key] = m; return m


def lauf(o, u=0., v=0., hell=None):
    n = o.data.materials[0].node_tree.nodes; n["lauf"].inputs["Location"].default_value = (u % 1., v % 1., 0)
    if hell is not None: n["hell"].inputs["Strength"].default_value = hell


def bild_neu(o, name): next(n for n in o.data.materials[0].node_tree.nodes if n.type == "TEX_IMAGE").image = bpy.data.images.load(T + name + ".png", check_existing=True)


def flaeche(name, E, m, eltern=None, uv=((0, 0), (1, 0), (1, 1), (0, 1))):
    """Viereck aus vier Ecken mit ganzem Bild darauf"""
    o = B.objekt(name, E, [(0, 1, 2, 3)], m, eltern, (0, 0, 0), False); L = o.data.uv_layers.new(name="UVMap"); L.data.foreach_set("uv", np.array(uv, np.float32).ravel()); return o


def strang(name, P_, y0, y1, m, eltern=None, teile=1, mu=1.):
    """Profil P_ = [(x, z), …] entlang y gezogen; Bildkoordinaten in Metern: u = y, v = Bogenlänge"""
    P_ = np.asarray(P_, float); n = len(P_); Y = np.linspace(y0, y1, teile + 1); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P_, axis=0), axis=1))]; V_ = np.array([(x, y, z) for y in Y for x, z in P_]); Q = np.array([(j * n + i, j * n + i + 1, (j + 1) * n + i + 1, (j + 1) * n + i) for j in range(teile) for i in range(n - 1)])
    o = B.objekt(name, V_, Q, m, eltern); li = Q.ravel(); L = o.data.uv_layers.new(name="UVMap"); L.data.foreach_set("uv", np.stack([(V_[li, 1] - y0) * mu, s[li % n] * mu], 1).astype(np.float32).ravel()); hasattr(o.data, "shade_smooth_by_angle") and o.data.shade_smooth_by_angle(angle=math.radians(35)); return o


def kopie(o, name, ort=(0, 0, 0), rot=(0, 0, 0), eltern=None, mass=(1, 1, 1)):
    """dasselbe Netz an anderer Stelle (Kinder kommen mit)"""
    q = bpy.data.objects.new(name, o.data); bpy.context.scene.collection.objects.link(q); q.location = ort; q.rotation_euler = [math.radians(a) for a in rot]; q.scale = mass; q.parent = eltern
    for i, c in enumerate(o.children): k = kopie(c, f"{name}_{i}", tuple(c.location), eltern=q); k.rotation_euler = c.rotation_euler; k.scale = c.scale
    return q


def lichtband(name, ort, watt, farbe, lx, ly, ziel):
    """rechteckige Leuchtfläche"""
    o = B.lampe(name, "AREA", ort, watt, farbe, lx, ziel); o.data.shape = "RECTANGLE"; o.data.size_y = ly; return o


# ------------------------------------------------------------------ Wagenkasten: Wände, Fenster, Decke, Boden (gemeinsam für Wagen und Bistro)
X_ = 1.54; Z0_, Z1_ = .80, 1.62; ABT = 1.04
UNTEN = [(1.44, .0), (1.51, .06), (1.54, .20), (1.54, .80)]; OBEN = [(1.54, 1.62), (1.525, 1.80), (1.45, 2.00), (1.27, 2.16), (.96, 2.26), (.52, 2.31), (.0, 2.32)]


def kasten_zug(n, y0, y1, fenster, boden="teppich", wand="#c9c3d2", unten="#7f88b0", decke="#dcd6e2"):
    """n = Namensanfang; fenster = Liste der Fenstermitten (y)"""
    wm, um, dm = mat(wand, .6, .05, 30), mat(unten, .7, .10, 24), mat(decke, .6, .04, 30); G = []
    for s in (-1, 1):
        G += [strang(f"{n}_unten{s}", [(s * x, z) for x, z in UNTEN], y0, y1, um), strang(f"{n}_oben{s}", [(s * x, z) for x, z in OBEN], y0, y1, dm), kasten(f"{n}_leiste{s}", (.05, y1 - y0, .035), mat("#e08a3a", .5, .05), (s * 1.525, (y0 + y1) / 2, .785), .008)]
        K = [y0] + [q for f in fenster for q in (f - .80, f + .80)] + [y1]
        for i in range(0, len(K), 2): b = K[i + 1] - K[i]; G.append(kasten(f"{n}_pf{s}{i}", (.05, b, Z1_ - Z0_), wm, (s * 1.555, (K[i] + K[i + 1]) / 2, (Z0_ + Z1_) / 2), .006))
    r = knete(n + "_rahmen", weg(.004, kas((0, 0, 0), (.034, .855, .465), .085), kas((0, 0, 0), (.2, .775, .385), .075)), mat("#4a4a66", .45, .05, glanz=.2), .0095); erst = True
    for s in (-1, 1):
        for i, f in enumerate(fenster):
            if erst: r.location = (s * 1.535, f, (Z0_ + Z1_) / 2); erst = False; G.append(r)
            else: G.append(kopie(r, f"{n}_rahmen{s}{i}", (s * 1.535, f, (Z0_ + Z1_) / 2)))
    G.append(kasten(n + "_boden", (3.0, y1 - y0, .05), tx(boden, .62, rau=.95), (0, (y0 + y1) / 2, -.025), 0, uv=True)); le = licht_mat("#fff1d6", 2.6); lm = bpy.data.materials.new(n + "_leuchte"); lm.use_nodes = True; N, L = lm.node_tree.nodes, lm.node_tree.links; e = N.new("ShaderNodeEmission"); e.name = "hell"; e.inputs["Color"].default_value = (*B.rgb("#fff1d6"), 1); e.inputs["Strength"].default_value = 2.6; L.new(e.outputs[0], N["Material Output"].inputs["Surface"])
    for s in (-1, 1): G += [kasten(f"{n}_licht{s}", (.13, y1 - y0 - .5, .018), lm, (s * .52, (y0 + y1) / 2, 2.297), .006, rot=(0, s * 5, 0)), kasten(f"{n}_lichtr{s}", (.19, y1 - y0 - .4, .014), mat("#8a86a0", .4, .04), (s * .52, (y0 + y1) / 2, 2.305), .005, rot=(0, s * 5, 0))]
    return G, lm


def stirnwand(n, y, nach, led="led_7", tuer=True):
    """Wand am Wagenende mit Glastür und Anzeige; nach = +1: Anzeige zeigt nach +y, −1: nach −y. Zurück: (Teile, Türgruppe, Anzeige)"""
    m = mat("#b4aec4", .6, .05, 30); G = []
    for s in (-1, 1): G.append(kasten(f"{n}_w{s}", (1.10, .06, 2.32), m, (s * (.45 + .55), y, 1.16), .01)); G.append(kasten(f"{n}_zarge{s}", (.05, .10, 2.02), mat("#e08a3a", .5, .06), (s * .455, y, 1.01), .01))
    G.append(kasten(n + "_wo", (.92, .06, .32), m, (0, y, 2.17), .01)); G.append(kasten(n + "_zo", (.96, .10, .05), mat("#e08a3a", .5, .06), (0, y, 2.02), .01)); G.append(kasten(n + "_ledk", (.80, .05, .215), mat("#15121c", .4, .04), (0, y + nach * .052, 2.155), .012)); an = tafel(n + "_led", .74, .173, lauf_mat(led, 1.5), (0, y + nach * .079, 2.155), (90, 0, 180 if nach > 0 else 0)); G.append(an)
    t = B.leer(n + "_tuer", (0, y, 0))
    if tuer:
        al = mat("#8a90a8", .35, .05, glanz=.4)
        for s in (-1, 1): kasten(f"{n}_tl{s}", (.055, .036, 1.98), al, (s * .395, 0, .99), .012, t)
        for z, h_ in ((.05, .10), (1.95, .06), (.92, .05)): kasten(f"{n}_tq{int(z * 100)}", (.80, .034, h_), al, (0, 0, z), .010, t)
        zyl(n + "_griff", .014, .36, mat("#e0b850", .3, .05, glanz=.5), (.33, nach * .045, .98), t); zyl(n + "_griff2", .014, .36, mat("#e0b850", .3, .05, glanz=.5), (.33, -nach * .045, .98), t)
        kasten(n + "_streif", (.76, .010, .07), mat("#ffd23a", .5, .04), (0, 0, 1.16), 0, t)
        for i, (x, h_) in enumerate(((-.20, .52), (-.13, .34))): kasten(f"{n}_glanz{i}", (.008 if i else .013, .004, h_), licht_mat("#cfdcff", .35), (x, -nach * .012, 1.62), 0, t).rotation_euler = (0, math.radians(28), 0)
    return G, t, an


def sitz(n):
    """ein Sitz, Blick nach −y, Mitte bei x = y = 0; Stoff gestreift, Kopfteil mit weißem Schoner"""
    st = M.streif("#2f6f9a", "#4a94b8", 11, "x", .5); g = knete(n, zus(.02, kas((0, -.02, .425), (.225, .235, .065), .05), kas((0, .235, .80), (.225, .055, .40), .05, (-7, 0, 0)), *[kas((s * .205, .185, 1.00), (.030, .060, .185), .028, (-7, 0, 0)) for s in (-1, 1)]), st, .013)
    knete(n + "_kopf", kas((0, .245, 1.165), (.165, .050, .085), .035, (-7, 0, 0)), mat("#1f3450", .7, .15, 20), .010, g); knete(n + "_schoner", kas((0, .190, 1.175), (.140, .008, .070), .006, (-7, 0, 0)), mat("#f0ece0", .85, .1), .006, g); kasten(n + "_fuss", (.36, .34, .34), mat("#2a2838", .6, .1), (0, .02, .18), .03, g); kasten(n + "_ruecken", (.40, .02, .52), mat("#3a3850", .5, .08), (0, .305, .80), .02, g, (-7, 0, 0))
    for s in (-1, 1): kasten(f"{n}_lehne{s}", (.045, .34, .045), mat("#24222e", .45, .08), (s * .245, -.01, .66), .018, g)
    kasten(n + "_netz", (.34, .015, .20), mat("#24222e", .8, .3, 50), (0, .325, .56), .006, g); return g


def koffer(n, mass, farbe, ort=(0, 0, 0), rot=(0, 0, 0), eltern=None, art=0):
    """Rollkoffer (Mitte im Ursprung) mit Rippen, Griff, Rollen und Aufkleber"""
    x, y, z = mass; g = B.leer(n, ort, eltern, rot); m = mat(farbe, .45, .06, 30, glanz=.25); kasten(n + "_k", mass, m, (0, 0, 0), min(mass) * .22, g, seg=4)
    if art == 0: [kasten(f"{n}_r{i}", (.016, y * 1.03, z * .86), m, (x * (i - 1.5) * .22, 0, 0), .006, g) for i in range(4)]
    if art == 1: [kasten(f"{n}_b{i}", (.05, y * 1.05, z * 1.02), mat("#4a2a18", .5, .1), (x * s, 0, 0), .008, g) for i, s in enumerate((-.28, .28))]
    d = mat("#1c1a24", .4, .05); rohr(n + "_g", [(-.07, 0, z / 2), (-.07, 0, z / 2 + .045), (0, 0, z / 2 + .055), (.07, 0, z / 2 + .045), (.07, 0, z / 2)], .010, d, g, 8); [kugel(f"{n}_o{i}", .026, d, (x * a * .38, y * b * .30, -z / 2 - .012), g, 12) for i, (a, b) in enumerate(((-1, -1), (1, -1), (-1, 1), (1, 1)))]
    zyl(n + "_auf", .045, .004, mat("#ffd23a", .5, .03), (x * .12, -y / 2 - .002, z * .12), g, (90, 0, 0), .001, 18); return g


FARBEN = ("#c8362e", "#2f8f8a", "#e0a030", "#5a4aa0", "#3a6ab8", "#d86a9a", "#4a8a3a", "#8a5a3a", "#d8d0c0", "#e07030")


def wagenteil(n, L):
    """fester Teil des Großraumwagens von y = 0 bis L; zurück: (Leuchtstoff)"""
    fe = [1.55 + 2 * ABT * i for i in range(int((L - 1.2) // (2 * ABT)))]; G, lm = kasten_zug(n, 0, L, fe); r = np.random.default_rng(5); s0 = sitz(n + "_sitz"); erst = True
    for j in range(int((L - 2.0) // ABT)):
        y = 1.62 + j * ABT
        for i, x in enumerate((-1.24, -.735, .735, 1.24)):
            if x > 0 and j == 0: continue                                       # Platz vor der Notbremse
            if erst: s0.location = (x, y, 0); erst = False
            else: kopie(s0, f"{n}_s{j}{i}", (x, y, 0))
    gl, me = mat("#7f8ab8", .3, .03, glanz=.3), mat("#c8ccdc", .3, .04, glanz=.5)
    for s in (-1, 1):
        kasten(f"{n}_ablage{s}", (.44, L - .9, .016), gl, (s * 1.24, L / 2, 1.800), .004); [zyl(f"{n}_stange{s}{i}", .013, L - .9, me, (s * x, L - .45, z), None, (90, 0, 0), .004, 12) for i, (x, z) in enumerate(((1.02, 1.80), (1.02, 1.865)))]
        for j in range(int(L // 2.08)): kasten(f"{n}_halt{s}{j}", (.46, .03, .05), me, (s * 1.25, .6 + 2.08 * j, 1.775), .008)
    k = 0
    for s in (-1, 1):
        y = 1.0
        while y < L - 1.0:
            b = r.uniform(.42, .66); art = k % 3
            if r.random() < .82:
                if art < 2: koffer(f"{n}_kof{k}", (b, .34, .25), FARBEN[k % 10], (s * 1.25, y + b / 2, 1.945), (0, 0, 90 + r.uniform(-9, 9)), None, art)
                else: knete(f"{n}_tasche{k}", zus(.05, ell((0, 0, 0), (.24, .15, .115)), kap((-.12, 0, .06), (.12, 0, .06), .055)), LE.stoff(FARBEN[k % 10], .6, 14.), .011, None, (s * 1.25, y + b / 2, 1.93)).rotation_euler.z = math.radians(90 + r.uniform(-14, 14))
            y += b + r.uniform(.06, .25); k += 1
    return lm


def notbremse(n, ort):
    """roter Kasten mit Griff an der Wand x > 0; zurück: Griffgruppe"""
    x, y, z = ort; kasten(n + "_k", (.05, .24, .32), mat("#e8e2d2", .5, .05), (x - .025, y, z), .02); kasten(n + "_r", (.03, .17, .20), mat("#b81616", .4, .05), (x - .050, y, z + .03), .02); g = B.leer(n + "_griff", (x - .070, y, z + .055)); m = mat("#ff2a1c", .3, .05, glanz=.6, leucht=.25)
    knete(n + "_g", zus(.012, kap((0, 0, 0), (-.050, 0, -.012), .013), kap((-.058, -.066, -.016), (-.058, .066, -.016), .0175)), m, .0045, g); o = tafel(n + "_schild", .272, .085, lauf_mat("schild_not", .85), (x - .012, y, z + .218), (90, 0, -90)); tafel(n + "_hinweis", .200, .0475, lauf_mat("schild_gefahr", .60), (x - .0515, y, z - .112), (90, 0, -90)); return g, o


def getraenkewagen(n):
    """schmaler Servierwagen: Schubladen, Kannen, Becher, Flaschen"""
    g = B.leer(n); si, dk, og = mat("#aeb4cc", .35, .06, 30, glanz=.4), mat("#2a2838", .5, .08), mat("#ff8a2a", .5, .06); kasten(n + "_k", (.40, .66, .84), si, (0, 0, .56), .025, g); [kasten(f"{n}_o{i}", (.415, .675, .035), og, (0, 0, z), .010, g) for i, z in enumerate((.15, .985))]
    for s in (-1, 1): [kasten(f"{n}_s{s}{i}", (.33, .012, .115), mat("#8f96b4", .35, .05, glanz=.4), (0, s * .334, z), .010, g) or kasten(f"{n}_sg{s}{i}", (.12, .016, .018), dk, (0, s * .346, z + .02), .006, g) for i, z in enumerate((.24, .375, .51, .645, .78, .905))]
    [zyl(f"{n}_r{i}", .055, .035, dk, (x, y, .055), g, (0, 90, 0), .008, 18) for i, (x, y) in enumerate(((-.19, -.26), (.155, -.26), (-.19, .26), (.155, .26)))]; rohr(n + "_griff", [(-.16, .35, 1.00), (-.16, .42, 1.06), (.16, .42, 1.06), (.16, .35, 1.00)], .012, dk, g, 8); W = R_ = []
    ob = B.leer(n + "_oben", (0, 0, 1.0), g)
    for i, (x, y) in enumerate(((-.09, -.20), (.09, -.18))): dreh(f"{n}_kanne{i}", [(0, 0), (.062, 0), (.068, .02), (.064, .17), (.040, .215), (.044, .235), (0, .245)], (si, mat("#c8362e", .35, .05, glanz=.4))[i], (x, y, .005), ob, n=26); kap_ = rohr(f"{n}_kg{i}", bogen((x + .062, y, .16), (x + .13, y, .13), (x + .064, y, .05), 7), .009, dk, ob, 8)
    for i in range(3): dreh(f"{n}_becher{i}", [(0, 0), (.026, 0), (.037, .09 + .05 * i), (.033, .088 + .05 * i), (0, .01)], mat("#f4eedd", .7, .05), (-.11 + .11 * i, .04, .005), ob, n=22)
    for i, f in enumerate(("#3a9a4a", "#d8a030", "#c8362e", "#3a6ab8", "#e07030")): x, y = -.14 + .07 * i, .20 + .03 * (i % 2); dreh(f"{n}_fl{i}", [(0, 0), (.026, 0), (.028, .02), (.028, .12), (.012, .165), (.012, .195), (0, .20)], mat(f, .2, .03, glanz=.6), (x, y, .005), ob, n=18)
    return g


def uebergang(n, y0, y1):
    """Vorraum und Faltenbalg zwischen zwei Wagen von y0 bis y1 (y0 < y1)"""
    dk, gr = mat("#2c2a3a", .85, .25, 30), mat("#7c7a92", .6, .06, 30); ym = y0 + 1.15; zic = []; k = 11
    for i in range(2 * k + 1): zic.append(i)
    for s in (-1, 1):                                                            # Balg: gefaltetes Gummi
        V_ = [(s * (.62 if i % 2 else .74), y0 + (ym - y0) * i / (2 * k), z) for i in zic for z in (0, 2.05)]; B.objekt(f"{n}_balg{s}", V_, [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(2 * k)], dk, weich=False); kasten(f"{n}_wand{s}", (.05, y1 - ym, 2.3), gr, (s * .95, (ym + y1) / 2, 1.15), .01); kasten(f"{n}_eck{s}", (.34, .06, 2.3), gr, (s * .80, ym, 1.15), .01); zyl(f"{n}_stange{s}", .016, 1.1, mat("#ffd23a", .3, .05, glanz=.4), (s * .88, (ym + y1) / 2, .55), None)
    V_ = [(x, y0 + (ym - y0) * i / (2 * k), 2.05 if i % 2 else 2.16) for i in zic for x in (-.74, .74)]; B.objekt(n + "_balgo", V_, [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(2 * k)], dk, weich=False); kasten(n + "_decke", (1.95, y1 - ym, .04), gr, (0, (ym + y1) / 2, 2.30), .005)
    p = [kasten(f"{n}_platte{i}", (1.20, .60, .025), tx("riffel", 1.2, rau=.4), (0, y0 + .30 + .57 * i, .002 + .014 * i), .006, uv=True) for i in range(2)]; kasten(n + "_boden", (1.95, y1 - ym, .04), tx("riffel", 1.2, rau=.4), (0, (ym + y1) / 2, -.018), .004, uv=True); return p


def draussen(W, y0, y1, xs=(-1, 1)):
    """Welt vor den Fenstern: ferne Landschaft, naher Wald, Lichtstriche, Tunnelwand, Gegenzug"""
    R = W.R; R["welt"] = []; l = y1 - y0
    def seite(n, x, z0, z1, m, s, wd, v, art):
        o = flaeche(f"{n}{s}", [(s * x, y0, z0), (s * x, y1, z0), (s * x, y1, z1), (s * x, y0, z1)], m, None, ((0, 0), (l / wd, 0), (l / wd, 1), (0, 1))); o.pass_index = 298; R["welt"].append((o, v / wd, art, s)); return o
    for s in xs:
        seite("w_fern", 6.0, -2.4, 6.2, lauf_mat("landschaft", .62 + s * 1e-6), s, 34.4, 5., "frei"); seite("w_nah", 3.4, -1.6, 3.2, lauf_mat("nahe", .55 + s * 1e-6, True), s, 19.2, 26., "frei"); seite("w_strich", 2.7, -.2, 3.0, lauf_mat("wischer", .55 + s * 1e-6, True), s, 6.4, 44., "frei")
        seite("w_tunnel", 2.5, -1., 4., lauf_mat("tunnelwand", .30 + s * 1e-6), s, 10., 34., "tunnel"); seite("w_gegen", 2.1, -.30, 2.70, lauf_mat("gegenzug", 1.5 + s * 1e-6), s, 12., 62., "gegen")
    R["lampen"] = [(kasten(f"w_lampe{s}{i}", (.05, 1.3, .13), licht_mat("#ffd9a0", 5.), (s * 2.3, 0, 1.95), .02), s, i) for s in xs for i in range(3)]; R["w_y"] = (y0, y1)


def welt_an(W, T_, art="frei", gegen=0):
    """bewegt die Welt draußen; art frei/tunnel, gegen = ±1: auf dieser Seite donnert der Gegenzug vorbei"""
    y0, y1 = W.R["w_y"]; l = y1 - y0
    for o, v, a, s in W.R["welt"]: an = (a == art and not (gegen == s and a == "frei" and o.name.startswith("w_strich"))) or (a == "gegen" and gegen == s); o.hide_render = not an; an and lauf(o, -v * T_ + (.37 if s > 0 else 0))
    for o, s, i in W.R["lampen"]: o.hide_render = art != "tunnel"; o.location.y = y0 + (T_ * 26. + i * 11.) % 33. + (3. if s > 0 else 0.)
    for o, s in W.R.get("wisch", ()):                                            # Lichter, die durch die Fenster wandern
        k = (T_ * 26. + (3. if s > 0 else 0.)) % 11. + (0 if l < 12 else 11. * math.floor(l / 22)); o.location.y = y0 + k


# ------------------------------------------------------------------ Kulisse 1: Großraumwagen
LW = 14.6; UE = 2.7                                                             # Länge des Wagens, Länge des Übergangs


def reisetasche(n, farbe):
    """weiche Sporttasche: Rolle mit Gurten, Henkeln, abgesetzten Enden und Reißverschluss"""
    o = knete(n, kap((-.16, 0, 0), (.16, 0, 0), .135), LE.stoff(farbe, .5, 14.), .010); d = LE.stoff("#33203a", .3)
    for i, x in enumerate((-.10, .10)): knete(f"{n}_gurt{i}", B.ring((x, 0, 0), .134, .014, (0, 90, 0)), d, .006, o); knete(f"{n}_naht{i}", B.ring((2.1 * x, 0, 0), .122, .008, (0, 90, 0)), d, .005, o)
    for i, y in enumerate((-.055, .055)): B.rohr(f"{n}_henkel{i}", B.bogen((-.10, y, .118), (0, y * 1.5, .40), (.10, y, .118), 16), .013, d, o, 10)
    kasten(f"{n}_zip", (.30, .016, .010), mat("#f0e8d8", .4, .02), (0, 0, .134), .003, o); return o


def wagen():
    W = Welt("wagen"); R = W.R; alt = set(bpy.data.objects); lm = R["leuchte"] = [wagenteil("g", LW)]; G, t, an = stirnwand("sv", 0, 1); R["tuer_v"], R["led_v"] = t, an; G, t2, an2 = stirnwand("sh", LW, -1); R["tuer_h"], R["led_h"] = t2, an2; bew = set(t.children_recursive) | {t}
    fest = [o for o in bpy.data.objects if o not in alt and o not in bew]; c = bpy.data.collections.new("wagen_fest"); [c.objects.link(o) for o in fest]
    for i, y in enumerate((-LW - UE,)): o = bpy.data.objects.new(f"naechster{i}", None); o.instance_type = "COLLECTION"; o.instance_collection = c; o.location = (0, y, 0); bpy.context.scene.collection.objects.link(o)
    R["platten"] = uebergang("ue", -UE, -.03); draussen(W, -10., 24.)
    R["griff"], R["notschild"] = notbremse("nb", (1.53, .47, 1.42)); R["getraenke"] = getraenkewagen("gw"); R["koffer"] = [koffer(f"fk{i}", ((.44, .24, .64), (.38, .22, .54), (.58, .26, .40), (.34, .20, .48), (.50, .24, .36))[i], FARBEN[(3 * i) % 10], (0, 0, -5), art=(0, 1, 0, 1, 0)[i]) for i in range(5)]
    R["tasche"] = reisetasche("ft", "#c94f86"); R["papier"] = [kasten(f"fp{i}", (.21, .29, .002), mat("#f6f0e0", .8, .02), (0, 0, -5), 0) for i in range(7)]; R["dosen"] = [zyl(f"fd{i}", .030, .11, mat(FARBEN[i], .3, .04, glanz=.6), (0, 0, -5), None, n=18) for i in range(5)]
    for n in ("ich", "er", "frau", "oma", "anzug", "teen"): W.fig[n] = LE.wer(n)
    L = B.lampe; W.lampen("an", *[L(f"l_an{i}", "AREA", (0, y, 2.22), 80, "#ffe3bc", .9, (0, y, 0)) for i, y in enumerate((1.6, 5.2, 8.8, 12.4))]); W.lampen("vorraum", L("l_vor", "AREA", (0, -.8, 2.2), 22, "#cfe0ff", .5, (0, -.8, 0))); W.lampen("naechster", L("l_n", "AREA", (0, -8, 2.2), 60, "#ffe3bc", 1.5, (0, -8, 0)))
    W.lampen("not", *[L(f"l_not{i}", "POINT", (x, y, 2.05), 16, "#ff2414", .06) for i, (x, y) in enumerate(((0, .35), (0, 6.5), (0, 13.6)))]); W.lampen("mond", *[lichtband(f"l_mond{s}", (s * 2.0, 6.5, 1.75), 90, "#5a78ff", 16., 1.1, (0, 6.5, .9)) for s in (-1, 1)])
    a = [L(f"l_w{s}", "AREA", (s * 1.95, 0, 1.75), 120, "#ffc27a", .55, (0, 0, 1.0)) for s in (-1, 1)]; W.lampen("wisch", *a); R["wisch"] = list(zip(a, (-1, 1))); W.lampen("gegen", lichtband("l_geg", (1.9, 4.0, 1.4), 420, "#fff0b8", 9., .9, (0, 4.0, 1.2))); W.nummern(); return W


# ------------------------------------------------------------------ Kulisse 2: Bordbistro
def kaffeemaschine(n):
    g = B.leer(n); ch, dk, og = mat("#c4cadc", .22, .04, glanz=.7), mat("#1f1c28", .45, .06), mat("#ff8a2a", .4, .05, glanz=.4); kasten(n + "_k", (.44, .40, .40), ch, (0, 0, .30), .04, g); kasten(n + "_b", (.48, .46, .07), dk, (0, 0, .035), .02, g); kasten(n + "_haube", (.46, .42, .06), og, (0, 0, .52), .025, g); kasten(n + "_nische", (.012, .30, .20), dk, (-.217, 0, .22), .02, g)
    for s in (-1, 1): zyl(f"{n}_auslauf{s}", .013, .045, dk, (-.265, s * .022, .262), g, n=14)
    kasten(n + "_kopf", (.10, .13, .055), ch, (-.255, 0, .325), .015, g); [zyl(f"{n}_kn{i}", .017, .010, licht_mat(f, 2.2), (-.222, -.12 + .08 * i, .43), g, (0, -90, 0), .003, 16) for i, f in enumerate(("#ff4a2a", "#ffd23a", "#4ae07a", "#ffffff"))]; [zyl(f"{n}_t{i}", .034, .055, mat("#f4eedd", .4, .04, glanz=.3), (-.11 + .10 * (i % 3), -.10 + .10 * (i // 3), .552), g, n=20) for i in range(6)]
    kasten(n + "_gitter", (.13, .28, .012), mat("#6a6e84", .3, .2, 60), (-.27, 0, .078), .004, g); return g


def becher(n):
    """Pappbecher mit Banderole; Ursprung in der Mitte, Kaffee schwappt oben"""
    g = B.leer(n); dreh(n + "_k", [(0, -.052), (.0275, -.052), (.0285, -.050), (.0395, .052), (.0415, .055), (.0395, .057), (.0375, .052), (.0270, -.047), (0, -.047)], mat("#f6f0e2", .6, .05), eltern=g, n=36, zu=False); dreh(n + "_b", [(.0318, -.026), (.0326, -.026), (.0368, .020), (.0360, .020)], mat("#a8632e", .8, .25, 60), eltern=g, n=36, zu=False); zyl(n + "_kaffee", .0365, .004, mat("#3a1c10", .1, .03, glanz=.8), (0, 0, .036), g, n=30); return g


def telefon(n, ort, rot):
    """Bordtelefon an der Wand; zurück: (Gruppe, Hörer)"""
    g = B.leer(n, ort, None, rot); kasten(n + "_platte", (.26, .06, .36), mat("#e8e2d2", .5, .05), (0, .03, 0), .025, g); [kasten(f"{n}_t{i}", (.034, .012, .026), mat("#3a3850", .4, .05), (.045 + .045 * (i % 2) - .02, -.004, .06 - .04 * (i // 2)), .005, g) for i in range(8)]; kasten(n + "_gabel", (.07, .035, .035), mat("#2a2838", .4, .05), (-.07, -.015, .115), .008, g); kugel(n + "_lampe", .014, licht_mat("#ff4a2a", 3.), (.05, -.006, .125), g, 14)
    h = B.leer(n + "_hoerer", (-.07, -.045, 0), g); m = mat("#d8281e", .3, .04, glanz=.6); knete(n + "_h", zus(.014, kap((0, 0, -.075), (0, 0, .075), .0165), ell((0, .012, .105), (.030, .026, .030)), ell((0, .012, -.105), (.030, .026, .030))), m, .0045, h); return g, h


def bistro():
    W = Welt("bistro"); R = W.R; y1 = 5.6; G, lm = kasten_zug("b", -3.0, y1, [-1.8, .3, 2.4, 4.5], "teppich", "#c8bfd0", "#8a5a78"); R["leuchte"] = [lm]; _, R["tuer_v"], R["led_v"] = stirnwand("bv", -3.0, 1, "led_8"); _, R["tuer_h"], R["led_h"] = stirnwand("bh", y1, -1, "led_200", False); draussen(W, -8., 14.)
    th, pl = mat("#a8385a", .5, .08, 24), mat("#efe4d2", .25, .03, glanz=.5); kasten("b_theke", (.72, 3.7, 1.0), th, (1.16, 2.35, .50), .05); kasten("b_platte", (.86, 3.86, .055), pl, (1.13, 2.35, 1.03), .022); [kasten(f"b_rippe{i}", (.022, .05, .86), mat("#ffb03a", .5, .05, leucht=.25), (.792, .75 + .40 * i, .50), .008) for i in range(9)]; kasten("b_fussl", (.05, 3.7, .05), mat("#c8ccdc", .3, .04, glanz=.5), (.755, 2.35, .16), .015)
    R["maschine"] = kaffeemaschine("km_"); R["maschine"].location = (1.12, 1.72, 1.055); R["auslauf"] = V((1.12 - .265, 1.72, 1.055 + .235)); R["strahl"] = [zyl(f"b_strahl{s}", .0045, .15, mat("#573a1c", .1, .02, glanz=.6), (1.12 - .265, 1.72 + s * .022, 1.165), None, n=10, rund=.001) for s in (-1, 1)]
    for i in range(5): dreh(f"b_turm{i}", [(0, 0), (.028, 0), (.040, .10 + .06 * (i % 3)), (.036, .098 + .06 * (i % 3)), (0, .01)], mat("#f6f0e2", .6, .05), (1.32 - .10 * (i % 2), .85 + .10 * i, 1.058), None, n=22)
    for i, f in enumerate(("#d8a030", "#c8362e", "#3a9a4a", "#3a6ab8", "#e07030", "#8a5aa8")): dreh(f"b_fl{i}", [(0, 0), (.032, 0), (.034, .02), (.034, .15), (.014, .20), (.014, .24), (0, .245)], mat(f, .2, .03, glanz=.6), (1.36, 2.30 + .11 * i, 1.058), None, n=20)
    dreh("b_glas", [(0, 0), (.075, 0), (.085, .03), (.085, .18), (.07, .20)], mat("#c8dcff", .1, 0, klar=.10), (1.02, 2.62, 1.058), None, n=30, zu=False); q = np.random.default_rng(3); [knete(f"b_keks{i}", ell((0, 0, 0), (.034, .034, .010)), mat("#c88a4a", .8, .5, 40), .004, None, (1.02 + q.uniform(-.035, .035), 2.62 + q.uniform(-.035, .035), 1.075 + .022 * i)).__setattr__("rotation_euler", (q.uniform(-.3, .3), q.uniform(-.3, .3), 0)) for i in range(6)]
    kasten("b_serv", (.12, .12, .10), mat("#ff8a2a", .5, .05), (.90, 2.95, 1.11), .012); kasten("b_serv2", (.10, .10, .03), mat("#ffffff", .8, .1), (.90, 2.95, 1.165), .006); kasten("b_tafelk", (.05, 1.34, .78), mat("#15121c", .4, .04), (1.24, 2.45, 1.86), .02, rot=(0, 14, 0)); tafel("b_tafel", 1.26, .71, lauf_mat("karte", .95), (1.212, 2.45, 1.856), (90 + 0, 0, -90)).rotation_euler = (math.radians(90), math.radians(0), math.radians(-90))
    kasten("b_tvk", (1.00, .06, .66), mat("#15121c", .4, .04), (-.98, y1 - .09, 1.78), .02); R["tv"] = tafel("b_tv", .92, .575, lauf_mat("gesucht", 1.15), (-.98, y1 - .125, 1.78)); st = mat("#efe4d2", .25, .03, glanz=.5); [(zyl(f"b_st{i}", .025, 1.02, mat("#8a90a8", .3, .05, glanz=.5), (-1.12, y, 0), None), zyl(f"b_stp{i}", .30, .035, st, (-1.12, y, 1.02), None, n=40), zyl(f"b_stf{i}", .20, .025, mat("#3a3850", .4, .05), (-1.12, y, 0), None)) for i, y in enumerate((.35, 3.35))]
    dreh("b_vase", [(0, 0), (.03, 0), (.035, .06), (.018, .10), (.022, .12)], mat("#3a8ab8", .2, .03, glanz=.5), (-1.16, 3.35, 1.055), None, n=22, zu=False); [kugel(f"b_bl{i}", .022, mat("#ff5a7a", .7, .2), (-1.16 + .03 * math.cos(i * 2.1), 3.35 + .03 * math.sin(i * 2.1), 1.20 + .012 * i), None, 14) for i in range(3)]
    R["telefon"], R["hoerer"] = telefon("bt", (-1.50, 1.35, 1.42), (0, 0, 90)); R["schnur"] = rohr("bt_schnur", np.linspace((0, 0, 0), (0, 0, .1), 90), .0045, mat("#8a1410", .5, .05), None, 6); R["becher"] = becher("be"); R["spritzer"] = [knete(f"sp{i}", ell((0, 0, 0), (.011 + .004 * (i % 3), .010, .016 + .006 * (i % 4))), mat("#573a1c", .1, .03, glanz=.8), .0035) for i in range(16)]; R["welle"] = knete("sp_w", zus(.012, ell((0, 0, 0), (.030, .030, .020)), kap((0, 0, .01), (.012, .004, .070), .020, .010), kap((.004, 0, .01), (-.022, -.010, .052), .016, .008), kap((0, 0, 0), (.010, .020, .040), .014, .007)), mat("#573a1c", .1, .03, glanz=.8), .004); R["pfuetze"] = knete("sp_p", zus(.02, *[ell((.12 * math.cos(a) * r, .10 * math.sin(a) * r, 0), (.075, .060, .004)) for a, r in ((0, .2), (1.2, 1.), (2.6, .9), (3.9, 1.1), (5.2, .8))]), mat("#5a3c1c", .1, .03, glanz=.8), .005)
    for n in ("ich", "er"): W.fig[n] = LE.wer(n)
    L = B.lampe; W.lampen("an", *[L(f"l_an{i}", "AREA", (-.15, y, 2.22), 34, "#ffdcae", .8, (0, y, 0)) for i, y in enumerate((-.6, 2.0, 4.4))], L("l_theke", "AREA", (.55, 2.2, 1.75), 12, "#ffb060", .6, (1.1, 2.0, 1.0))); W.lampen("mond", *[lichtband(f"l_mond{s}", (s * 2.0, 1.4, 1.75), 60, "#5a78ff", 8., 1.1, (0, 1.4, .9)) for s in (-1, 1)]); W.lampen("not", L("l_not", "POINT", (0, -1.4, 2.0), 20, "#ff2414", .06)); W.nummern(); return W


# ------------------------------------------------------------------ Strecke: Gleis, Schneefelder, Wald, Himmel, Masten, Schneesturm (für Führerstand und Außenbilder)
def projekt(P_):
    """Punkte (n, 3) → (x, y, Entfernung) in Bildbreiten, y von oben"""
    c = bpy.context.scene.camera; bpy.context.view_layer.update(); q = np.array(c.matrix_world.normalized().inverted()); X = np.asarray(P_, float) @ q[:3, :3].T + q[:3, 3]; z = -X[:, 2]; f = c.data.lens / 36. * 16 / 9; zz = np.maximum(z, 1e-3); return np.stack([.5 + X[:, 0] / zz * f - c.data.shift_x, 8 / 9 - X[:, 1] / zz * f + c.data.shift_y * 16 / 9, z], 1)


def sturm(n, lo, hi, seed=4):
    g = np.random.default_rng(seed); return dict(p=g.random((n, 3)), v=g.uniform(.8, 1.2, n), r=g.uniform(.5, 1.4, n), lo=np.array(lo, float), hi=np.array(hi, float))


def stuermt(f, t, tempo=30., lang=.5, r=.011, deck=.85):
    """Schneestriche für comic.striche; erst nach B.kamera() aufrufen"""
    s = f["hi"] - f["lo"]; p = f["p"] * s; p[:, 1] = (p[:, 1] + t * tempo * f["v"]) % s[1]; p[:, 2] = (p[:, 2] - t * 1.5) % s[2]; p += f["lo"]; q = p - np.array((0, lang, 0)) * f["r"][:, None]; A, E = projekt(p), projekt(q); ok = (A[:, 2] > .35) & (E[:, 2] > .35); fo = bpy.context.scene.camera.data.lens / 36. * 16 / 9; z = np.minimum(A[:, 2], E[:, 2])
    return np.stack([A[:, 0], A[:, 1], E[:, 0], E[:, 1], np.minimum(.012, 2 * r * f["r"] * fo / np.maximum(z, .3)), deck * np.clip(1.25 - z / 40, .25, 1.), z], 1)[ok]


def hof(P_, r, farbe="#fff0c0", kraft=1.):
    """Lichthof für comic.scheine; P_ = Punkt, r in Metern"""
    x, y, z = projekt([P_])[0]
    if z < .3: return (0., 0., .01, (0, 0, 0), 0., 1e9)
    c = [int(farbe[i:i + 2], 16) / 255 for i in (1, 3, 5)]; return (x, y, min(1.6, r * bpy.context.scene.camera.data.lens / 36. * 16 / 9 / z), c, kraft, z)


def mast(n, x=3.3, z0=0., eltern=None):
    g = B.leer(n, (0, 0, 0), eltern); m = mat("#20243e", .7, .1); kasten(n + "_p", (.20, .20, 7.4), m, (x, 0, z0 + 3.7), .02, g); rohr(n + "_a", [(x, 0, z0 + 6.6), (x * .45, 0, z0 + 6.4), (.0, 0, z0 + 5.9)], .035, m, g, 8); rohr(n + "_b", [(x, 0, z0 + 5.6), (x * .35, 0, z0 + 5.75), (0, 0, z0 + 5.62)], .03, m, g, 8); [kugel(f"{n}_i{i}", .075, mat("#b8683a", .3, .03, glanz=.6), (x - .32 - .12 * i, 0, z0 + 6.58 - .01 * i), g, 12) for i in range(3)]; return g


def strecke(W, z0, vorn=-90., hinten=60., auge=1.6, ab=0., seiten=True):
    """Gleis und Landschaft entlang y; z0 = Höhe der Schienenunterkante, ab = von hier an (nach vorn) liegt Gleis"""
    R = W.R; l = hinten - vorn; g = R["strecke"] = B.leer("strecke"); y0, y1 = vorn, hinten
    o = R["gleis"] = flaeche("s_gleis", [(-1.9, y0, z0), (1.9, y0, z0), (1.9, y1, z0), (-1.9, y1, z0)], lauf_mat("gleis_schnell", .62), g, ((0, 0), (1, 0), (1, l / 5.), (0, l / 5.))); fe = []
    for s in (-1, 1): fe.append(flaeche(f"s_feld{s}", [(s * 1.9, y0, z0 - .02), (s * 46, y0, z0 + .5), (s * 46, y1, z0 + .5), (s * 1.9, y1, z0 - .02)], lauf_mat("feld", .60 + s * 1e-6), g, ((0, 0), (5.5, 0), (5.5, l / 16.), (0, l / 16.))))
    R["feld"] = fe; [kasten(f"s_schiene{s}", (.075, l, .17), mat("#8f9ac8", .3, .02, glanz=.6, leucht=.05), (s * .7175, (y0 + y1) / 2, z0 + .10), .01, g) for s in (-1, 1)]; R["wald"] = []
    if seiten:
        for s in (-1, 1):
            for x, h, wd, he in ((9., 6.5, 26., .55), (15., 10., 38., .42)): q = flaeche(f"s_wald{s}{int(x)}", [(s * x, y0, z0 - .3), (s * x, y1, z0 - .3), (s * x, y1, z0 + h), (s * x, y0, z0 + h)], lauf_mat("nahe", he + s * 1e-6 + x * 1e-7, True), g, ((0, 0), (l / wd, 0), (l / wd, 1), (0, 1))); R["wald"].append((q, 1 / wd))
    H_ = 150.; zu, zo = z0 + auge - .24 * H_, z0 + auge + .76 * H_; hm = lauf_mat("himmel_weit", .95); hi = R["himmel"] = []
    for n, E in (("v", [(-91, vorn - 2, zu), (91, vorn - 2, zu), (91, vorn - 2, zo), (-91, vorn - 2, zo)]), ("h", [(91, hinten + 2, zu), (-91, hinten + 2, zu), (-91, hinten + 2, zo), (91, hinten + 2, zo)]), ("l", [(-90, hinten + 2, zu), (-90, vorn - 2, zu), (-90, vorn - 2, zo), (-90, hinten + 2, zo)]), ("r", [(90, vorn - 2, zu), (90, hinten + 2, zu), (90, hinten + 2, zo), (90, vorn - 2, zo)])): q = flaeche("s_himmel" + n, E, hm, g, ((0, 0), (1, 0), (1, 1), (0, 1))); q.pass_index = 298; hi.append(q)
    R["masten"] = [mast(f"s_mast{i}", 3.3, z0, g) for i in range(5)]; [zyl(f"s_draht{i}", .014, l, mat("#14182e", .6, .05), (0, hinten, z0 + z), g, (90, 0, 0), .001, 8) for i, z in enumerate((5.55, 6.35))]; R["s_y"] = (vorn, hinten); return g


def fahrt(W, T_, v=46.):
    """lässt Gleis, Felder, Wald und Masten nach +y vorbeiziehen"""
    R = W.R; lauf(R["gleis"], 0, -v * T_ / 5.); [lauf(o, 0, -v * T_ / 16.) for o in R["feld"]]; [lauf(o, -v * T_ * k) for o, k in R["wald"]]; y0, y1 = R["s_y"]; d = (y1 - y0) / len(R["masten"])
    for i, m in enumerate(R["masten"]): m.location.y = y0 + (i * d + v * T_) % (y1 - y0)


# ------------------------------------------------------------------ Kulisse 3: Vorraum und Führerstand
def fahrersitz(n):
    g = B.leer(n); st = M.streif("#2a4a7a", "#3a62a0", 12, "x", .5); dk = mat("#1c1c28", .45, .08); zyl(n + "_saeule", .05, .42, mat("#8a90a8", .3, .05, glanz=.5), (0, .02, 0), g); zyl(n + "_teller", .26, .035, dk, (0, .02, 0), g); knete(n + "_flaeche", kas((0, .02, .455), (.235, .225, .050), .045), st, .012, g)
    knete(n + "_lehne", zus(.03, kas((0, .255, .76), (.200, .045, .270), .045, (-6, 0, 0)), kas((0, .290, 1.10), (.130, .040, .085), .035, (-6, 0, 0))), st, .012, g); kasten(n + "_schale", (.38, .022, .52), dk, (0, .312, .77), .02, g, (-6, 0, 0))
    for s in (-1, 1): kasten(f"{n}_arm{s}", (.055, .30, .040), dk, (s * .265, -.01, .655), .018, g); kasten(f"{n}_armh{s}", (.030, .04, .26), dk, (s * .265, .12, .54), .008, g)
    return g


def pult(n):
    """Führerpult mit Bildschirmen, Hebeln, Knöpfen und Thermoskanne"""
    g = B.leer(n); m, dk = mat("#3a4668", .5, .08, 24), mat("#15151f", .4, .06); kasten(n + "_tisch", (2.06, .52, .05), m, (0, -1.98, .770), .022, g); kasten(n + "_front", (2.0, .05, .74), mat("#2c3450", .5, .08), (0, -1.80, .38), .02, g); kasten(n + "_buckel", (1.86, .09, .40), m, (0, -2.12, .955), .03, g, (24, 0, 0)); B_ = B.leer(n + "_schirme", (0, -2.078, .974), g, (24, 0, 0)); L = []
    for i, (x, b, h, t, he) in enumerate(((-.56, .44, .34, "strecke", 1.25), (0., .34, .34, "tacho", 1.35), (.55, .46, .108, "led_200", 1.4))): kasten(f"{n}_r{i}", (b + .035, .022, h + .035), dk, (x, .0, .012 + (0 if i < 2 else .08)), .010, B_); L.append(tafel(f"{n}_s{i}", b, h, lauf_mat(t, he), (x, .0135, .012 + (0 if i < 2 else .08)), (90, 0, 180), B_))
    r = np.random.default_rng(4)
    for i in range(16): f = ("#ff4a3a", "#ffd23a", "#4ae07a", "#5ab8ff", "#f4f4f4")[r.integers(0, 5)]; kasten(f"{n}_kn{i}", (.034, .014, .026), licht_mat(f, 1.5) if i % 3 else mat(f, .4, .04), (.36 + .054 * (i % 8), .014, -.060 - .044 * (i // 8)), .006, B_)
    for x, f, a in ((-.42, "#d8362c", 24), (.40, "#ffb03a", -14)): kasten(f"{n}_hs{x}", (.075, .17, .022), dk, (x, -1.90, .805), .008, g); h = B.leer(f"{n}_hebel{x}", (x, -1.90, .80), g, (a, 0, 0)); zyl(f"{n}_hb{x}", .010, .10, mat("#c8ccdc", .25, .04, glanz=.6), (0, 0, 0), h); kugel(f"{n}_hk{x}", .026, mat(f, .3, .04, glanz=.5), (0, 0, .115), h, 18)
    k = B.leer(n + "_kanne", (.72, -1.93, .795), g); si = mat("#c8362e", .35, .05, glanz=.5); dreh(n + "_kk", [(0, 0), (.050, 0), (.052, .01), (.052, .20), (.044, .215), (.044, .23), (0, .232)], si, eltern=k, n=30); dreh(n + "_kd", [(0, .23), (.043, .23), (.043, .285), (.036, .295), (0, .297)], mat("#e8e4dc", .4, .05), eltern=k, n=30); tafel(n + "_ks", .085, .045, tx("name_huber", leucht=.15), (0, .0545, .115), (90, 0, 180), k); return g, L


def kabine():
    W = Welt("kabine"); R = W.R; wa, ro = mat("#8f9ac0", .6, .08, 24), mat("#e08a3a", .5, .06); hl = mat("#c4bed0", .6, .06, 28)
    # Trennwand mit Tür (y = 0): vorn der Vorraum, dahinter der Führerstand
    for s in (-1, 1): kasten(f"k_w{s}", (1.12, .07, 2.32), wa, (s * .95, 0, 1.16), .01); kasten(f"k_z{s}", (.055, .12, 2.02), ro, (s * .405, 0, 1.01), .012)
    kasten("k_wo", (.80, .07, .32), wa, (0, 0, 2.18), .01); kasten("k_zo", (.87, .12, .055), ro, (0, 0, 2.02), .012); t = R["tuer"] = B.leer("k_tuer", (.375, 0, 0)); tb = mat("#e4ddd0", .45, .05, 20); kasten("k_blatt", (.75, .045, 1.99), tb, (-.375, 0, 1.0), .012, t); [kasten(f"k_kante{i}", (.62, .012, .30), mat("#d2c9ba", .5, .05), (-.375, .024, z), .012, t) for i, z in enumerate((.30, .66))]; kasten("k_gelb", (.75, .050, .075), mat("#ffd23a", .5, .04), (-.375, 0, 1.24), .003, t)
    for i in range(8): kasten(f"k_schraeg{i}", (.045, .052, .072), mat("#17121a", .5, .04), (-.72 + .098 * i, 0, 1.24), .001, t, (0, 28, 0))
    R["schild"] = tafel("k_schild", .50, .33, tx("schild_fahrer", leucht=.10), (-.375, .0265, 1.60), (90, 0, 180), t); al = mat("#aeb4cc", .3, .05, glanz=.5); me = mat("#e0b850", .28, .05, glanz=.6)
    kasten("k_beschlag", (.085, .014, .26), al, (-.665, .029, 1.00), .010, t); R["schloss"] = B.leer("k_schloss", (-.665, .0375, .945), t); zyl("k_zyl", .021, .010, me, (0, 0, 0), R["schloss"], (-90, 0, 0), .002, 26); kasten("k_schlitz", (.005, .004, .022), mat("#0c0a10", .8, 0), (0, .0105, 0), 0, R["schloss"]); R["klinke"] = B.leer("k_klinke", (-.665, .040, 1.06), t); zyl("k_kl0", .014, .045, al, (0, 0, 0), R["klinke"], (-90, 0, 0)); kasten("k_kl1", (.13, .020, .024), al, (.055, .046, 0), .009, R["klinke"])
    # Innenseite der Tür: Beschlag, Drehknopf, Klinke
    kasten("k_beschlagi", (.11, .014, .34), al, (-.655, -.029, 1.00), .012, t); R["riegel"] = B.leer("k_riegel", (-.655, -.040, .925), t); zyl("k_rs", .034, .014, me, (0, 0, 0), R["riegel"], (90, 0, 0), .003, 30); kasten("k_rk", (.020, .030, .085), mat("#d8362c", .35, .05, glanz=.4), (0, -.026, 0), .008, R["riegel"]); kasten("k_kli", (.13, .020, .024), al, (-.655 + .055, -.080, 1.09), .009, t); zyl("k_kli0", .014, .045, al, (-.655, -.036, 1.09), t, (90, 0, 0)); R["bolzen"] = kasten("k_bolzen", (.075, .020, .030), me, (-.735, 0, .925), .004, t)
    # Vorraum
    v = R["vorraum"] = []; [v.append(kasten(f"k_vs{s}", (.06, 3.4, 2.32), hl, (s * 1.50, 1.72, 1.16), .01)) for s in (-1, 1)]; v.append(kasten("k_vd", (3.0, 3.4, .05), mat("#dcd6e2", .6, .04), (0, 1.72, 2.33), .01)); v.append(kasten("k_vb", (3.0, 3.4, .05), tx("teppich", .62, rau=.95), (0, 1.72, -.025), 0, uv=True)); v.append(kasten("k_vl", (1.5, .16, .02), licht_mat("#fff1d6", 2.4), (0, 1.3, 2.30), .006)); G, R["tuer_h"], R["led_h"] = stirnwand("kh", 3.42, -1, "led_1")
    for s in (-1, 1): kasten(f"k_atr{s}", (.05, .82, 2.0), mat("#5a6288", .5, .06), (s * 1.475, 1.9, 1.02), .02); kasten(f"k_atg{s}", (.012, .42, .70), lauf_mat("nahe" if 0 else "landschaft", .5), (s * 1.447, 1.9, 1.42), .01); zyl(f"k_stange{s}", .017, 1.2, mat("#ffd23a", .3, .05, glanz=.4), (s * 1.38, 1.36, .60))
    kasten("k_feuerk", (.16, .20, .56), mat("#d8d0dc", .5, .05), (1.40, .55, .95), .02); zyl("k_feuer", .065, .40, mat("#d8281e", .3, .04, glanz=.6), (1.29, .55, .76)); zyl("k_feuerh", .022, .08, mat("#1c1a24", .4, .05), (1.29, .55, 1.16)); tafel("k_pfeil", .34, .42, lauf_mat("schild_not", .8), (-1.10, .040, 1.62), (90, 0, 180))
    # Führerstand
    i_ = R["innen"] = []; [i_.append(kasten(f"k_is{s}", (.06, 1.10, 2.2), mat("#6a78a4", .6, .08, 24), (s * 1.14, -.58, 1.1), .01)) for s in (-1, 1)]; [kasten(f"k_iu{s}", (.06, 1.40, .98), mat("#56648e", .6, .08, 24), (s * 1.14, -1.80, .49), .01) for s in (-1, 1)]; [kasten(f"k_io{s}", (.06, 1.40, .30), mat("#6a78a4", .6, .08, 24), (s * 1.14, -1.80, 2.05), .01) for s in (-1, 1)]; [kasten(f"k_ip{s}", (.09, .10, 1.10), mat("#4a5478", .5, .06), (s * 1.10, -2.44, 1.45), .02, rot=(14, 0, 0)) for s in (-1, 1)]
    kasten("k_idecke", (2.34, 2.5, .05), mat("#7a86b0", .6, .06), (0, -1.25, 2.20), .01); kasten("k_iboden", (2.34, 2.5, .05), tx("riffel", 1.1, rau=.5), (0, -1.25, -.022), 0, uv=True); kasten("k_isturz", (2.34, .10, .26), mat("#4a5478", .5, .06), (0, -2.32, 2.06), .02); kasten("k_iunter", (2.34, .08, .92), mat("#2c3450", .5, .06), (0, -2.52, .46), .02); R["pult"], R["schirme"] = pult("kp"); R["sitz"] = fahrersitz("ks"); R["sitz"].location = (0, -1.22, 0)
    for x in (-.42, .42): rohr(f"k_wischer{x}", [(x, -2.50, .98), (x + .16, -2.42, 1.42), (x + .20, -2.40, 1.52)], .010, mat("#0e0e16", .5, .05), None, 8)
    [kasten(f"k_sonne{x}", (.62, .02, .17), mat("#2a3050", .7, .1), (x, -2.26, 1.86), .01, rot=(12, 0, 0)) for x in (-.55, .55)]; [zyl(f"k_dl{i}", .030, .014, licht_mat(f, 2.2), (-.5 + .16 * i, -2.268, 2.09), None, (90, 0, 0), .003, 18) for i, f in enumerate(("#ff4a3a", "#ffd23a", "#4ae07a", "#5ab8ff", "#ffd23a", "#4ae07a"))]
    # leerer Kleiderbügel am Haken: Hier hing die Jacke
    h = R["buegel"] = B.leer("k_buegel", (.80, -.085, 1.80)); kugel("k_haken", .016, me, (0, .012, 0), h, 14); rohr("k_hb", bogen((0, 0, .0), (.022, 0, .020), (0, 0, -.045), 8), .0045, al, h, 8); rohr("k_hb2", [(0, 0, -.045), (.05, 0, -.075), (.20, 0, -.135), (.19, 0, -.15), (0, 0, -.115), (-.19, 0, -.15), (-.20, 0, -.135), (-.05, 0, -.075), (0, 0, -.045)], .010, mat("#a8632e", .5, .15), h, 8); tafel("k_hschild", .17, .09, tx("name_huber", leucht=.12), (.80, -.042, 1.93), (90, 0, 0)); R["huberschild"] = bpy.data.objects["k_hschild"]
    strecke(W, -1.30, -95., -2.75, 2.9); R["sturm"] = sturm(420, (-7, -44, -1.0), (7, -2.8, 6.0)); R["fscheibe"] = flaeche("k_scheibe", [(-1.10, -2.50, .95), (1.10, -2.50, .95), (1.10, -2.24, 1.96), (-1.10, -2.24, 1.96)], mat("#8fb4ff", .1, 0, klar=.08)); R["bund"] = LE.schluesselbund("kk_", None, 1.75); R["finger"] = None
    for n in ("ich", "er", "huber"): W.fig[n] = LE.wer(n)
    L = B.lampe; W.lampen("an", L("l_vr", "AREA", (0, 1.3, 2.24), 46, "#ffe3bc", .8, (0, 1.2, 0)), L("l_vr2", "AREA", (0, 2.7, 2.2), 20, "#ffe3bc", .6, (0, 2.7, 0))); W.lampen("not", L("l_vrot", "POINT", (.9, .45, 2.05), 26, "#ff2414", .06)); W.lampen("innen", L("l_in", "AREA", (0, -1.05, 2.12), 16, "#cfe0ff", .7, (0, -1.2, 0)), L("l_pult", "AREA", (0, -2.0, 1.25), 14, "#6ad0ff", .8, (0, -1.1, 1.15)), lichtband("l_vorn", (0, -2.62, 1.55), 34, "#7a92ff", 1.9, .8, (0, -1., 1.1))); W.lampen("mond", L("l_mond", "AREA", (0, -1.4, 1.95), 8, "#5a78ff", 1.2, (0, -1.2, 0))); W.nummern(); return W


# ------------------------------------------------------------------ Kulisse 4: der Zug von außen
def haut(n, y0, y1, a0, a1, m, d=0., ny=40, na=28, eltern=None, uv=False):
    """Stück der Zugaußenhaut: y0…y1 (0 = Nasenspitze), Winkel a0…a1 in Grad (0 = rechts außen, 90 = Dach, 180 = links außen)"""
    Y = np.linspace(y0, y1, ny); A = np.radians(np.linspace(a0, a1, na)); V_ = []; e = .50
    for y in Y:
        s = min(1., max(0., (y + .55) / 6.4)); w = 1.46 * (1 - .56 * (1 - s) ** 2.4); zo = .98 + 2.77 * (1 - (1 - s) ** 2.15); zu = .30; k = 1. if y > .10 else math.sqrt(max(0., 1 - ((.10 - y) / .65) ** 2)); w *= k; zm = (zo + zu) / 2 if y > .1 else (.72 * (1 - k) + k * (zo + zu) / 2); h = (zo - zu) / 2 * k; ee = e + .25 * (1 - s)
        for a in A: c, q = math.cos(a), math.sin(a); V_.append(((w + d) * math.copysign(abs(c) ** ee, c), y, zm + (h + d) * math.copysign(abs(q) ** ee, q)))
    o = B.objekt(n, V_, [(j * na + i, j * na + i + 1, (j + 1) * na + i + 1, (j + 1) * na + i)[::-1] for j in range(ny - 1) for i in range(na - 1)], m, eltern)
    if uv: li = np.empty(len(o.data.loops), np.int32); o.data.loops.foreach_get("vertex_index", li); L = o.data.uv_layers.new(name="UVMap"); L.data.foreach_set("uv", np.stack([1 - (li % na) / (na - 1), (li // na) / (ny - 1)], 1).astype(np.float32).ravel())
    return o


def triebkopf(n, eltern):
    te, cr, og, dk = mat("#138a94", .32, .03, 16, glanz=.55), mat("#f4e8ca", .38, .03, 16, glanz=.4), mat("#ff8a2a", .4, .03, glanz=.4), mat("#141626", .5, .05); L = 24.
    for t, a0, a1, m in (("unten", 197, 343, dk), ("creme_r", -17, 9, cr), ("creme_l", 171, 197, cr), ("band_r", 9, 13.5, og), ("band_l", 166.5, 171, og), ("dach", 13.5, 166.5, te)): haut(f"{n}_{t}", -.549, 5.85, a0, a1, m, 0., 56, 36 if t == "dach" else 12, eltern); haut(f"{n}_{t}2", 5.85, L, a0, a1, m, 0., 3, 36 if t == "dach" else 12, eltern)
    haut(n + "_rahmen", 1.32, 3.42, 40, 140, dk, .012, 24, 40, eltern); o = haut(n + "_scheibe", 1.44, 3.30, 44, 136, lauf_mat("scheibe", 1.05), .024, 24, 40, eltern, True); G = []
    for s in (-1, 1): G.append(kugel(f"{n}_licht{s}", .150, licht_mat("#fff6d8", 9.), (s * .66, .02, .98), eltern, 26, (1.55, .55, .46), (0, s * -10, 0))); kugel(f"{n}_ring{s}", .185, dk, (s * .66, .08, .98), eltern, 26, (1.60, .55, .56), (0, s * -10, 0)); kugel(f"{n}_klein{s}", .07, licht_mat("#ffd9a0", 6.), (s * .97, .34, 1.02), eltern, 18, (1.2, .6, .8))
    kugel(n + "_oben", .11, licht_mat("#fff6d8", 9.), (0, 3.62, 3.42), eltern, 22, (1.6, .6, .7)); [rohr(f"{n}_wischer{s}", [(s * .10, 1.50, 1.93), (s * .34, 2.15, 2.52), (s * .38, 2.35, 2.66)], .016, mat("#0a0a12", .5, .05), eltern, 8) for s in (-1, 1)]
    ring_ = [haut(f"{n}_naht{i}", y, y + .03, 13.5, 166.5, dk, .004, 2, 40, eltern) for i, y in enumerate((.42, 4.6))]; kasten(n + "_pflug", (1.5, .5, .20), dk, (0, .10, .30), .08, eltern); return o


def aussen():
    W = Welt("aussen"); R = W.R; strecke(W, -.02, -95., 95., 1.7); z = R["zug"] = B.leer("a_zug"); R["scheibe"] = triebkopf("tk", z); dk = mat("#141626", .5, .05); te, cr, og = mat("#138a94", .32, .03, 16, glanz=.55), mat("#f4e8ca", .38, .03, 16, glanz=.4), mat("#ff8a2a", .4, .03, glanz=.4)
    for w in range(1, 4):
        y0 = 24.6 + (w - 1) * 21.; haut(f"a_balg{w}", y0 - .62, y0 + .02, 0, 360, dk, -.16, 2, 40, z)
        for t, a0, a1, m in (("unten", 197, 343, dk), ("creme_r", -17, 9, cr), ("creme_l", 171, 197, cr), ("band_r", 9, 13.5, og), ("band_l", 166.5, 171, og), ("dach", 13.5, 166.5, te)): haut(f"a_w{w}_{t}", y0, y0 + 20.4, a0, a1, m, 0., 3, 36 if t == "dach" else 12, z)
    fm = lauf_mat("fenster", 1.25); R["fenster"] = []
    for w in range(4):
        y0 = 7.4 if w == 0 else 25.4 + (w - 1) * 21.; l = 15.6 if w == 0 else 18.8
        for s in (-1, 1): E = [(s * 1.475, y0, 2.02), (s * 1.475, y0 + l, 2.02), (s * 1.468, y0 + l, 3.12), (s * 1.468, y0, 3.12)]; k = l / 20.; R["fenster"].append(flaeche(f"a_f{w}{s}", E, fm, z, ((0, 0), (k, 0), (k, 1), (0, 1)) if s > 0 else ((k, 0), (0, 0), (0, 1), (k, 1))))
    for i, y in enumerate((3.2, 21., 28., 42., 49., 63.)): kasten(f"a_dreh{i}", (2.1, 2.6, .55), dk, (0, y, .38), .05, z); [zyl(f"a_rad{i}{s}{q}", .44, .10, mat("#5a5f78", .4, .06, glanz=.3), (s * .78, y + q * .8, .45), z, (0, 90, 0), .02, 30) for s in (-1, 1) for q in (-1, 1)]
    st_ = R["buegel"] = B.leer("a_strom", (0, 13., 3.72), z); [rohr(f"a_st{s}", [(s * .5, 0, 0), (s * .42, -1.0, .80), (s * .52, .1, 1.72)], .030, dk, st_, 8) for s in (-1, 1)]; kasten("a_stw", (1.5, .09, .05), dk, (0, .1, 1.76), .01, st_)
    R["sturm"] = sturm(620, (-9, -24, .05), (9, 34, 8.)); R["lichter"] = [((-.66, -.12, .98), 1.5), ((.66, -.12, .98), 1.5), ((0, 3.5, 3.45), 1.1)]
    # scharfe Kurve am Hang
    k = R["kurve"] = B.leer("a_kurve"); P_ = [(0, y) for y in np.linspace(60, -20, 60)]; r = 15.; P_ += [(r - r * math.cos(a), -20 - r * math.sin(a)) for a in np.linspace(.03, 1.75, 50)]; e = P_[-1]; ri = np.array(P_[-1]) - np.array(P_[-2]); ri /= np.linalg.norm(ri); P_ += [(e[0] + ri[0] * q, e[1] + ri[1] * q) for q in np.linspace(1, 60, 40)]; P_ = np.array(P_); t = np.gradient(P_, axis=0); t /= np.linalg.norm(t, axis=1)[:, None]; no = np.stack([-t[:, 1], t[:, 0]], 1); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P_, axis=0), axis=1))]
    ue = np.clip((-P_[:, 1] - 14) / 12, 0, 1) * .55; li, re = P_ + no * -1.9, P_ + no * 1.9; V_ = [(x, y, -.02 + h) for (x, y), h in zip(li, ue)] + [(x, y, -.02 + h) for (x, y), h in zip(re, ue * 0)]; n = len(P_); Q = [(i, i + 1, n + i + 1, n + i) for i in range(n - 1)]; o = R["kgleis"] = B.objekt("a_kgleis", V_, Q, lauf_mat("gleis", .621), k, weich=False); L_ = np.array(Q).ravel(); u = o.data.uv_layers.new(name="UVMap"); u.data.foreach_set("uv", np.stack([(L_ >= n).astype(float), -s[L_ % n] / 5.], 1).astype(np.float32).ravel())
    for q in (-1, 1): rohr(f"a_kschiene{q}", [(x, y, .13 + h * (.5 - q * .36)) for (x, y), h in zip(P_ + no * q * .7175, ue)], .045, mat("#c8d0ec", .22, .02, glanz=.8, leucht=.18), k, 8)
    flaeche("a_kfeld1", [(-46, 60, -.06), (46, 60, -.06), (46, -41, -.06), (-46, -41, -.06)], lauf_mat("feld", .601), k, ((0, 0), (11, 0), (11, 6.3), (0, 6.3))); flaeche("a_khang", [(-60, -41, -.06), (60, -41, -.06), (70, -62, -34), (-70, -62, -34)], lauf_mat("feld", .34), k, ((0, 0), (11, 0), (11, 3), (0, 3)))
    for i, (x, y, w) in enumerate(((-4.6, -24, 0), (-3.4, -31, 14), (.2, -37.5, 30))): kasten(f"a_kp{i}", (.16, .16, 2.9), mat("#c8ccdc", .4, .05), (x, y, 1.45), .02, k); tafel(f"a_kt{i}", 2.3, 2.3, tx("schild_80" if i == 0 else "pfeil", leucht=.55), (x, y + .12, 3.2), (90, 0, 180 + w), k)
    R["warn"] = [kugel(f"a_kwarn{i}", .26, licht_mat("#ff2a1c", 7.), p, k, 20) for i, p in enumerate(((-4.6, -23.8, 4.75), (-3.4, -30.8, 4.75), (.2, -37.3, 4.75)))]
    # Tunnelportal
    po = R["portal"] = B.leer("a_portal"); A = np.linspace(0, math.pi, 30); I = [(3.0, 0.)] + [(3.0 * math.cos(a), 2.9 + 3.0 * math.sin(a)) for a in A] + [(-3.0, 0.)]; O = []
    for x, z_ in I: a = math.atan2(z_ - 2.2, x); f = min(24 / max(1e-6, abs(math.cos(a))), 12.5 / max(1e-6, abs(math.sin(a)))); O.append((x + f * math.cos(a) if z_ > 0 else math.copysign(26., x), z_ + f * math.sin(a) if z_ > 0 else 0.))
    n = len(I); V_ = [(x, 0, z_ - .1) for x, z_ in I] + [(x, 0, z_ - .1) for x, z_ in O]; o = B.objekt("a_pwand", V_, [(i, i + 1, n + i + 1, n + i) for i in range(n - 1)], tx("stein", .30), po, weich=False); uvplan(o, 0, 2)
    for i in range(21): a = math.pi * i / 20; kasten(f"a_pstein{i}", (.62, .42, .52), mat("#8a8698" if i % 2 else "#a29eb2", .85, .4, 30), (3.28 * math.cos(a), .12, 2.8 + 3.28 * math.sin(a)), .05, po, (0, 90 - math.degrees(a), 0))
    for s in (-1, 1): [kasten(f"a_ppf{s}{i}", (.62, .44, .68), mat("#8a8698" if i % 2 else "#a29eb2", .85, .4, 30), (s * 3.28, .12, .30 + .70 * i), .05, po) for i in range(4)]
    kasten("a_psims", (13., .9, .42), mat("#7a7688", .85, .4, 24), (0, .2, 6.75), .08, po); knete("a_pschnee", zus(.3, *[ell((x, .25, 7.02 + .10 * math.sin(x * 2.2)), (1.1, .62, .26)) for x in np.linspace(-6, 6, 10)]), mat("#e8eeff", .9, .2, 10, leucht=.12), .09, po); [kap_z for kap_z in (knete("a_pzapf", zus(.01, *[kap((x, .55, 6.62), (x, .55, 6.62 - .30 - .35 * abs(math.sin(x * 5))), .055, .008) for x in np.linspace(-5.6, 5.6, 34)]), mat("#cfe0ff", .15, .02, glanz=.6, leucht=.12), .02, po),)]
    ro_ = [(3.0 * math.cos(a), 2.9 + 3.0 * math.sin(a)) for a in np.linspace(math.pi, 0, 26)]; ro_ = [(-3.0, -.05)] + ro_ + [(3.0, -.05)]; strang("a_proehre", ro_, -46, -.02, mat("#1a1a26", .9, .2, 6), po, 2); flaeche("a_pgleis", [(-1.9, -46, -.012), (1.9, -46, -.012), (1.9, -.1, -.012), (-1.9, -.1, -.012)], lauf_mat("gleis_schnell", .16), po, ((0, 0), (1, 0), (1, 9.2), (0, 9.2))); [kasten(f"a_psteg{s}", (1.15, 45.9, .30), mat("#2c2c3a", .9, .2, 6), (s * 2.48, -23.05, .05), .02, po) for s in (-1, 1)]; B.objekt("a_pende", [(-4, -45.9, -1), (4, -45.9, -1), (4, -45.9, 7), (-4, -45.9, 7)], [(0, 1, 2, 3)], licht_mat("#000000", .0), po, weich=False); R["plampen"] = [kasten(f"a_pl{s}{i}", (.10, .85, .16), licht_mat("#ffb45a", 6.), (s * 2.75, -2.5 - 6.2 * i, 3.6), .03, po) for s in (-1, 1) for i in range(7)]
    L = B.lampe; mo = L("l_mond", "SUN", (0, 0, 20), 2.0, "#8fa8ff", .1, None); mo.rotation_euler = Euler([math.radians(a) for a in (52, 18, 40)]); W.lampen("mond", mo); W.lampen("vorn", L("l_vorn", "AREA", (2.5, -9, 5.5), 900, "#a8b8ff", 3., (0, 2, 1.8)), L("l_vorn2", "AREA", (-4.5, -5, 1.2), 420, "#ff9a5a", 2., (0, 2, 1.6))); W.lampen("seite", L("l_seite", "AREA", (9, 18, 6), 1500, "#9fb2ff", 6., (0, 18, 2)), L("l_seite2", "AREA", (4, 18, .4), 300, "#ffb060", 8., (0, 18, 2.0))); W.lampen("portal", L("l_portal", "AREA", (0, 9, 5.5), 1600, "#ffe0b0", 3., (0, 0, 3.4))); W.lampen("kurve", L("l_kurve", "AREA", (0, -6, 9), 2600, "#9fb2ff", 6., (0, -28, 0)), L("l_kurver", "POINT", (-3, -24, 5), 900, "#ff3a24", .4)); W.nummern(); return W


WELTEN = dict(aussen=aussen, bistro=bistro, wagen=wagen, kabine=kabine)
