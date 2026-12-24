"""Bauteile für Fall 04 (Blender 5.3, Cycles auf der CPU): dreistrahliges Passagierflugzeug, Flughafen, Tanks.

Alles aus Zahlen gebaut, keine fremden Modelle, keine Beschriftung, keine Marke. Maße nach öffentlichen Typdaten:
Länge 46,7 m, Spannweite 32,9 m, Höhe 10,4 m, Rumpfdurchmesser 3,76 m.
Koordinaten Flugzeug: x von der Nase (0) nach hinten (46,7), y nach links/rechts, z hoch (Boden = 0), Meter.
"""
import math
import os

import bpy
import numpy as np
from mathutils import Matrix, Vector

HERE = os.path.dirname(os.path.abspath(__file__))
L, R, ZM = 46.7, 1.88, 3.55                # Länge, Rumpfradius, Höhe der Rumpfachse


def leer(himmel=None, staerke=1.0):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    import addon_utils
    addon_utils.enable("cycles")
    sc.render.engine = "CYCLES"
    sc.cycles.device = "CPU"
    sc.cycles.use_denoising = True
    sc.cycles.max_bounces = 5
    sc.cycles.diffuse_bounces = 2
    sc.cycles.glossy_bounces = 3
    sc.cycles.transmission_bounces = 3
    sc.cycles.transparent_max_bounces = 12
    sc.cycles.caustics_reflective = sc.cycles.caustics_refractive = False
    sc.view_settings.view_transform = "Standard"
    w = sc.world = bpy.data.worlds.new("welt")
    w.color = (0, 0, 0)
    if himmel:                                               # Verlauf vom Horizont (unten) zum Zenit (oben)
        w.use_nodes = True
        n, l = w.node_tree.nodes, w.node_tree.links
        bg = n["Background"]
        bg.inputs["Strength"].default_value = staerke
        co = n.new("ShaderNodeTexCoord")
        sx = n.new("ShaderNodeSeparateXYZ")
        ra = n.new("ShaderNodeValToRGB")
        l.new(co.outputs["Generated"], sx.inputs["Vector"])
        l.new(sx.outputs["Z"], ra.inputs["Fac"])
        el = ra.color_ramp.elements
        while len(el) > 1:
            el.remove(el[0])
        for k, (p, h) in enumerate(himmel):
            e = el[0] if k == 0 else el.new(p)
            e.position = p
            e.color = (h, h, h, 1)
        l.new(ra.outputs["Color"], bg.inputs["Color"])
    return sc


# ------------------------------------------------------------------ Materialien
class Knoten:
    """Kleine Rechenhilfe für Materialknoten."""

    def __init__(self, name, spiegel=.5):
        self.m = bpy.data.materials.new(name)
        self.m.use_nodes = True
        self.n, self.l = self.m.node_tree.nodes, self.m.node_tree.links
        self.b = self.n["Principled BSDF"]
        self.b.inputs["Specular IOR Level"].default_value = spiegel
        self._geo = None

    def ort(self, lokal=True):
        if self._geo is None:
            self._geo = self.n.new("ShaderNodeTexCoord").outputs["Object"] if lokal else self.n.new("ShaderNodeNewGeometry").outputs["Position"]
        return self._geo

    def xyz(self, lokal=True):
        s = self.n.new("ShaderNodeSeparateXYZ")
        self.l.new(self.ort(lokal), s.inputs["Vector"])
        return s.outputs["X"], s.outputs["Y"], s.outputs["Z"]

    def re(self, art, a, b=None, c=None):
        q = self.n.new("ShaderNodeMath")
        q.operation = art
        for k, v in enumerate((a, b, c)):
            if v is None:
                continue
            if isinstance(v, (int, float)):
                q.inputs[k].default_value = v
            else:
                self.l.new(v, q.inputs[k])
        return q.outputs[0]

    def bereich(self, x, a, e, u, o):
        r = self.n.new("ShaderNodeMapRange")
        r.clamp = True
        for k, v in zip(("From Min", "From Max", "To Min", "To Max"), (a, e, u, o)):
            r.inputs[k].default_value = v
        self.l.new(x, r.inputs["Value"])
        return r.outputs["Result"]

    def rauschen(self, skala, detail=6, streck=(1, 1, 1), lokal=True):
        mp = self.n.new("ShaderNodeMapping")
        mp.inputs["Scale"].default_value = streck
        self.l.new(self.ort(lokal), mp.inputs["Vector"])
        t = self.n.new("ShaderNodeTexNoise")
        t.inputs["Scale"].default_value, t.inputs["Detail"].default_value = skala, detail
        self.l.new(mp.outputs["Vector"], t.inputs["Vector"])
        return t.outputs["Fac"]

    def grau(self, x):
        c = self.n.new("ShaderNodeCombineColor")
        for k in range(3):
            if isinstance(x, (int, float)):
                c.inputs[k].default_value = x
            else:
                self.l.new(x, c.inputs[k])
        return c.outputs["Color"]

    def setze(self, eingang, x):
        if isinstance(x, (int, float)):
            self.b.inputs[eingang].default_value = x
        else:
            self.l.new(x, self.b.inputs[eingang])

    def beule(self, h, staerke=.5, weg=.01):
        bu = self.n.new("ShaderNodeBump")
        bu.inputs["Strength"].default_value, bu.inputs["Distance"].default_value = staerke, weg
        self.l.new(h, bu.inputs["Height"])
        self.l.new(bu.outputs["Normal"], self.b.inputs["Normal"])


def mat(name, h=.5, rauh=.5, metall=0.0, leuchten=0.0, spiegel=.5):
    k = Knoten(name, spiegel)
    k.b.inputs["Base Color"].default_value = (h, h, h, 1)
    k.b.inputs["Roughness"].default_value = rauh
    k.b.inputs["Metallic"].default_value = metall
    if leuchten:
        k.b.inputs["Emission Color"].default_value = (1, 1, 1, 1)
        k.b.inputs["Emission Strength"].default_value = leuchten
    return k.m


def blech(name="blech", hell=.62, fenster=True, laengs="X"):
    """Blankes Aluminium: Blechfelder mit eigener Helligkeit, Fugen, Nietenreihen, Schmutzfahnen, Fensterreihe, Türen."""
    k = Knoten(name, .5)
    x, y, z = k.xyz()
    # Felder 1,9 m lang, am Umfang alle 24 Grad
    w = k.re("DIVIDE", k.re("ARCTAN2", y, k.re("SUBTRACT", z, ZM)), math.radians(24)) if fenster else k.re("DIVIDE", y, 1.1)
    fx = k.re("DIVIDE", x, 1.9 if fenster else 1.3)
    cb = k.n.new("ShaderNodeCombineXYZ")
    k.l.new(k.re("FLOOR", fx), cb.inputs[0])
    k.l.new(k.re("FLOOR", w), cb.inputs[1])
    wn = k.n.new("ShaderNodeTexWhiteNoise")
    wn.noise_dimensions = "2D"
    k.l.new(cb.outputs[0], wn.inputs["Vector"])
    feld = k.bereich(wn.outputs["Value"], 0, 1, .74, 1.12)
    rx, rw = k.re("ABSOLUTE", k.re("SUBTRACT", k.re("FRACT", fx), .5)), k.re("ABSOLUTE", k.re("SUBTRACT", k.re("FRACT", w), .5))
    fuge = k.re("MINIMUM", k.bereich(rx, .4935, .4975, 1, 0), k.bereich(rw, .484, .493, 1, 0))
    niet = k.re("MULTIPLY", k.bereich(rx, .470, .474, 0, 1), k.bereich(rx, .480, .484, 1, 0))
    niet = k.re("MULTIPLY", niet, k.bereich(k.re("ABSOLUTE", k.re("SUBTRACT", k.re("FRACT", k.re("MULTIPLY", w, 11)), .5)), .18, .30, 1, 0))
    schmutz = k.bereich(k.rauschen(.75, 9, (.35, 1, 1.6)), .36, .66, .52, 1.08)
    fahne = k.bereich(k.rauschen(2.4, 7, (.16, 2.2, 2.2)), .40, .64, .72, 1.05)
    h = k.re("MULTIPLY", k.re("MULTIPLY", feld, schmutz), k.re("MULTIPLY", fahne, hell))
    h = k.re("MULTIPLY", h, k.bereich(fuge, 0, 1, .26, 1))
    h = k.re("MULTIPLY", h, k.bereich(niet, 0, 1, 1, .60))
    rauh = k.bereich(k.rauschen(3.2, 6), .3, .7, .24, .50)
    if fenster:                                                              # Fensterreihe und Türen
        px = k.re("SUBTRACT", k.re("FRACT", k.re("DIVIDE", x, .508)), .5)
        dx = k.re("DIVIDE", k.re("MULTIPLY", px, .508), .125)
        dz = k.re("DIVIDE", k.re("SUBTRACT", z, ZM + .58), .185)
        oval = k.re("ADD", k.re("POWER", k.re("ABSOLUTE", dx), 3.2), k.re("POWER", k.re("ABSOLUTE", dz), 3.2))
        da = k.re("MULTIPLY", k.bereich(x, 6.3, 6.32, 0, 1), k.bereich(x, 32.6, 32.62, 1, 0))
        fe = k.re("MULTIPLY", k.bereich(oval, .92, 1.08, 1, 0), da)
        rahmen = k.re("MULTIPLY", k.bereich(oval, 1.9, 2.3, 1, 0), da)
        h = k.re("MULTIPLY", h, k.bereich(rahmen, 0, 1, 1, .72))
        h = k.re("MULTIPLY", h, k.bereich(fe, 0, 1, 1, .035))
        rauh = k.re("MULTIPLY", rauh, k.bereich(fe, 0, 1, 1, .20))
        for a, e, u, o in ((4.55, 5.42, ZM - .78, ZM + 1.10), (18.2, 18.85, ZM - .2, ZM + .95), (20.0, 20.65, ZM - .2, ZM + .95)):   # Tür vorn, Notausgänge
            innen = k.re("MINIMUM", k.re("MINIMUM", k.re("SUBTRACT", x, a), k.re("SUBTRACT", e, x)), k.re("MINIMUM", k.re("SUBTRACT", z, u), k.re("SUBTRACT", o, z)))
            naht = k.re("MULTIPLY", k.bereich(innen, -.028, -.006, 0, 1), k.bereich(innen, .006, .028, 1, 0))
            h = k.re("MULTIPLY", h, k.bereich(naht, 0, 1, 1, .22))
        k.setze("Metallic", k.bereich(fe, 0, 1, .82, 0))
    else:
        k.setze("Metallic", .82)
    k.l.new(k.grau(h), k.b.inputs["Base Color"])
    k.setze("Roughness", rauh)
    k.beule(k.re("ADD", fuge, k.re("MULTIPLY", niet, .5)), .35, .006)
    return k.m


def beton(name="vorfeld", hell=.23, platte=7.5, nass=.35):
    """Vorfeld: Betonplatten mit Fugen, Ölflecken, Reifenspuren, nasse Stellen."""
    k = Knoten(name, .45)
    x, y, z = k.xyz(False)
    fx, fy = k.re("DIVIDE", x, platte), k.re("DIVIDE", y, platte)
    rx, ry = k.re("ABSOLUTE", k.re("SUBTRACT", k.re("FRACT", fx), .5)), k.re("ABSOLUTE", k.re("SUBTRACT", k.re("FRACT", fy), .5))
    fuge = k.re("MINIMUM", k.bereich(rx, .4925, .4965, 1, 0), k.bereich(ry, .4925, .4965, 1, 0))
    cb = k.n.new("ShaderNodeCombineXYZ")
    k.l.new(k.re("FLOOR", fx), cb.inputs[0])
    k.l.new(k.re("FLOOR", fy), cb.inputs[1])
    wn = k.n.new("ShaderNodeTexWhiteNoise")
    wn.noise_dimensions = "2D"
    k.l.new(cb.outputs[0], wn.inputs["Vector"])
    fleck = k.bereich(k.rauschen(.16, 9, lokal=False), .34, .66, .55, 1.18)
    korn = k.bereich(k.rauschen(9, 6, lokal=False), .3, .7, .82, 1.14)
    oel = k.bereich(k.rauschen(.42, 4, lokal=False), .60, .70, 1, .42)
    h = k.re("MULTIPLY", k.re("MULTIPLY", fleck, korn), k.re("MULTIPLY", k.bereich(wn.outputs["Value"], 0, 1, .82, 1.10), hell))
    h = k.re("MULTIPLY", k.re("MULTIPLY", h, oel), k.bereich(fuge, 0, 1, .32, 1))
    pf = k.bereich(k.rauschen(.22, 5, lokal=False), .50, .60, 0, 1)
    k.l.new(k.grau(k.re("MULTIPLY", h, k.bereich(pf, 0, 1, 1, .45))), k.b.inputs["Base Color"])
    k.setze("Roughness", k.bereich(pf, 0, 1, .78, max(.06, .78 - 1.9 * nass)))
    k.beule(k.re("ADD", k.rauschen(14, 6, lokal=False), k.re("MULTIPLY", fuge, 2)), .25, .01)
    return k.m


# ------------------------------------------------------------------ Netze aus Zahlen
def netz(name, v, f, material, glatt=False, eltern=None, winkel=None):
    v = np.asarray(v, np.float32).reshape(-1, 3)
    me = bpy.data.meshes.new(name)
    me.from_pydata(v.tolist(), [], [tuple(int(i) for i in q) for q in f])
    for m in material if isinstance(material, (list, tuple)) else [material]:
        me.materials.append(m)
    if glatt:
        me.polygons.foreach_set("use_smooth", np.ones(len(me.polygons), bool))
    me.update(calc_edges=True)
    me.validate()
    o = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(o)
    if winkel:                                               # Kanten schärfer als der Winkel bleiben hart
        with bpy.context.temp_override(object=o, active_object=o, selected_editable_objects=[o], selected_objects=[o]):
            bpy.ops.object.shade_smooth_by_angle(angle=math.radians(winkel))
    if eltern:
        o.parent = eltern
    return o


def quader_vf(x0, x1, y0, y1, z0, z1):
    v = [(x, y, z) for z in (z0, z1) for x, y in ((x0, y0), (x1, y0), (x1, y1), (x0, y1))]
    f = [(3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]
    return np.array(v, float), np.array(f)


def quader(name, x0, x1, y0, y1, z0, z1, material, fase=0.0, eltern=None):
    v, f = quader_vf(x0, x1, y0, y1, z0, z1)
    o = netz(name, v, f, material, eltern=eltern)
    if fase:
        m = o.modifiers.new("fase", "BEVEL")
        m.width, m.segments = fase, 2
    return o


def ringe(name, qs, material, zu=(True, True), glatt=True, eltern=None, winkel=None, offen=None):
    """Haut über Ringe gleicher Punktzahl (N,K,3) spannen; offen=(k0,k1): Umfangsstück k0…k1 weglassen."""
    qs = np.asarray(qs, float)
    N, K = qs.shape[:2]
    f = []
    for i in range(N - 1):
        for j in range(K):
            if offen and offen[0] <= j < offen[1]:
                continue
            a, b = i * K + j, i * K + (j + 1) % K
            f.append((a, b, b + K, a + K))
    if zu[0]:
        f.append(tuple(range(K))[::-1])
    if zu[1]:
        f.append(tuple(range((N - 1) * K, N * K)))
    return netz(name, qs.reshape(-1, 3), f, material, glatt, eltern, winkel)


def kreis(x, y, z, ry, rz, k=48):
    a = np.linspace(0, 2 * np.pi, k, endpoint=False)
    return np.c_[np.full(k, x), y + ry * np.sin(a), z + rz * np.cos(a)]


def rohr(name, x0, x1, y, z, r0, r1, material, k=32, eltern=None, zu=(True, True)):
    return ringe(name, [kreis(x0, y, z, r0, r0, k), kreis(x1, y, z, r1, r1, k)], material, zu, True, eltern, 40)


def rad(x, y, z, r, b, eltern):
    """Reifen mit Felge, Achse quer."""
    gummi, felge = bpy.data.materials.get("gummi") or mat("gummi", .018, .72), bpy.data.materials.get("felge") or mat("felge", .42, .4, .7)
    k = 40
    a = np.linspace(0, 2 * np.pi, k, endpoint=False)
    prof = [(-b / 2, r * .62), (-b / 2, r * .90), (-b * .36, r * .985), (b * .36, r * .985), (b / 2, r * .90), (b / 2, r * .62)]
    ringe("reifen", [np.c_[x + q * np.cos(a), np.full(k, y + u), z + q * np.sin(a)] for u, q in prof], gummi, (False, False), True, eltern, 45)
    pf = [(-b / 2 + .03, 0.02), (-b / 2 + .06, r * .30), (-b / 2 + .01, r * .62), (b / 2 - .01, r * .62), (b / 2 - .06, r * .30), (b / 2 - .03, 0.02)]
    ringe("felge", [np.c_[x + q * np.cos(a), np.full(k, y + u), z + q * np.sin(a)] for u, q in pf], felge, (True, True), True, eltern, 40)


# ------------------------------------------------------------------ Flugzeug
def _profil(n=22, dick=.12, woelb=.012):
    """Tragflächenprofil, einmal rundherum: (t 0…1 von vorn, Höhe)."""
    b = np.linspace(0, np.pi, n)
    t = (1 - np.cos(b)) / 2
    y = 5 * dick * (.2969 * np.sqrt(t) - .126 * t - .3516 * t ** 2 + .2843 * t ** 3 - .1036 * t ** 4)
    m = woelb * 4 * t * (1 - t)
    return np.r_[t[::-1], t[1:-1]], np.r_[(m + y)[::-1], (m - y)[1:-1]]


def flaeche(name, schnitte, material, eltern, senkrecht=False, dick=.11):
    """Tragwerk aus Schnitten (Lage quer, x vorn, Tiefe, Höhe/Versatz)."""
    t, h = _profil(dick=dick)
    q = []
    for s, x, c, v in schnitte:
        q.append(np.c_[x + t * c, v + h * c, np.full(len(t), s)] if senkrecht else np.c_[x + t * c, np.full(len(t), s), v + h * c])
    if schnitte[-1][0] < schnitte[0][0]:
        q = q[::-1]
    return ringe(name, q, material, (True, True), True, eltern, 50)


RUMPF_X = np.array([0, .10, .35, .8, 1.4, 2.1, 2.9, 3.8, 5.0, 6.2, 34.0, 36.0, 38.0, 40.0, 41.6, 43.0, 44.2])
RUMPF_R = np.array([.03, .22, .47, .77, 1.06, 1.31, 1.52, 1.69, 1.83, 1.88, 1.88, 1.86, 1.76, 1.52, 1.24, .98, .82])
RUMPF_Z = np.array([-.42, -.42, -.40, -.36, -.30, -.23, -.15, -.08, -.02, 0, 0, .03, .14, .36, .60, .82, .95])


def rumpf_r(x):
    from scipy.interpolate import PchipInterpolator as Q
    return Q(RUMPF_X, RUMPF_R)(x), Q(RUMPF_X, RUMPF_Z)(x) + ZM


def flugzeug(schnitt=None, fahrwerk=True, licht=False, drehen=0.0, hell=.62, klappen=0.0):
    """Baut das Flugzeug, gibt das Leerobjekt zurück, an dem alles hängt (Bezugspunkt = Hauptfahrwerk am Boden bei x 27,2).
    schnitt=(x0,x1): die dem Betrachter zugewandte obere Rumpfhälfte (y < 0) ist dort weggeschnitten."""
    e = bpy.data.objects.new("jet", None)
    bpy.context.scene.collection.objects.link(e)
    al = blech("blech", hell)
    fl = blech("fluegelblech", hell * .92, fenster=False)
    dunkel = mat("dunkel", .02, .35, .4)
    stahl = mat("stahl", .38, .30, .9)
    # Rumpf: Ringe, bei schnitt wird dort ein Stück des Umfangs weggelassen
    xs = np.unique(np.r_[np.linspace(0, 1, 9) ** 2 * 6.2, np.linspace(6.2, 34, 57), np.linspace(34, 44.2, 22)] if not schnitt else
                   np.r_[np.linspace(0, 1, 9) ** 2 * 6.2, np.linspace(6.2, 34, 57), np.linspace(34, 44.2, 22), schnitt])
    r, z = rumpf_r(xs)
    K = 72
    q = np.stack([kreis(x, 0, zz, rr, rr * (1.06 if 2 < x < 40 else 1.0), K) for x, rr, zz in zip(xs, r, z)])
    if schnitt:
        a0, a1 = 42, 67                                     # Umfangspunkte: y < 0, vom Boden der Kabine bis über den Scheitel
        for lo, hi, off in ((0, schnitt[0], None), (schnitt[0], schnitt[1], (a0, a1)), (schnitt[1], 99, None)):
            w = (xs >= lo - 1e-6) & (xs <= hi + 1e-6)
            ringe("rumpf", q[w], al, (lo == 0, hi == 99), True, e, 50, off)
        dicke = mat("schnittkante", .75, .5, .0, leuchten=.55)
        for x in schnitt:                                   # helle Schnittkanten
            rr, zz = rumpf_r(x)
            a = 2 * np.pi * np.arange(a0, a1 + 1) / K
            for k in range(len(a) - 1):
                p = [(x, rr * m * np.sin(b), zz + rr * 1.06 * m * np.cos(b)) for m in (1.012, .955) for b in (a[k], a[k + 1])]
                netz("kante", p + [(px + (.05 if x == schnitt[0] else -.05), py, pz) for px, py, pz in p], [(0, 1, 3, 2), (4, 6, 7, 5), (0, 2, 6, 4), (1, 5, 7, 3), (2, 3, 7, 6), (0, 4, 5, 1)], dicke, eltern=e)
        for k in (a0, a1):
            b = 2 * np.pi * k / K
            rr, zz = rumpf_r(schnitt[0])
            y0, z0 = rr * np.sin(b), zz + rr * 1.06 * np.cos(b)
            quader("kante", schnitt[0], schnitt[1], y0 - .03, y0 + .03, z0 - .035, z0 + .035, dicke, eltern=e)
    else:
        ringe("rumpf", q, al, (True, True), True, e, 50)
    # Cockpitscheiben: umlaufendes Band aus sechs Scheiben, dem Rumpf genau angepasst, mit dunklem Rahmen
    glas, rahmen = mat("glas", .010, .05, 0, spiegel=.9), mat("rahmen", .07, .4, .4)

    def winkel(x, zz):
        rr, zc = rumpf_r(x)
        return math.acos(max(-1.0, min(1.0, (ZM + zz - zc) / (1.06 * rr))))
    m = math.radians(2.6)
    scheiben = [((1.04, m), (1.54, winkel(1.54, .40)), (1.98, winkel(1.98, .97)), (1.60, m)),
                ((1.63, winkel(1.63, .40)), (2.28, winkel(2.28, .38)), (2.52, winkel(2.52, .97)), (2.06, winkel(2.06, .97))),
                ((2.37, winkel(2.37, .38)), (3.02, winkel(3.02, .38)), (3.02, winkel(3.02, .90)), (2.61, winkel(2.61, .97)))]
    for s in (-1, 1):
        for q in scheiben:
            q = np.array(q)
            for skal, heb, ma in ((1.13, 1.004, rahmen), (1.0, 1.009, glas)):
                c = q.mean(0); p = c + (q - c) * skal
                p[:, 1] = np.maximum(p[:, 1], math.radians(.4))
                u, w = np.meshgrid(np.linspace(0, 1, 8), np.linspace(0, 1, 8))
                g = (1 - w)[..., None] * ((1 - u)[..., None] * p[0] + u[..., None] * p[1]) + w[..., None] * ((1 - u)[..., None] * p[3] + u[..., None] * p[2])
                v = []
                for x, a in g.reshape(-1, 2):
                    rr, zc = rumpf_r(x)
                    v.append((x - (heb - 1) * 1.2, rr * heb * math.sin(a) * s, zc + rr * 1.06 * heb * math.cos(a)))
                i = np.arange(64).reshape(8, 8)
                f = np.stack([i[:-1, :-1], i[:-1, 1:], i[1:, 1:], i[1:, :-1]], -1).reshape(-1, 4)
                netz("scheibe", v, f if s > 0 else f[:, ::-1], ma, True, e)
    # Tragflächen: Pfeilung 32°, Knick bei 6,2 m
    for s in (-1, 1):
        flaeche("fluegel", [(s * 1.2, 16.0, 8.6, ZM - 1.18), (s * 5.9, 19.2, 5.4, ZM - .86), (s * 16.45, 25.9, 2.2, ZM - .05)], fl, e)
        if klappen:                                         # ausgefahrene Klappen für den Start
            for (ya, yb, xa, xb, za, zb) in ((2.0, 5.7, 24.4, 24.5, ZM - 1.22, ZM - .98), (6.4, 11.6, 24.7, 26.4, ZM - .92, ZM - .52)):
                c, d = 1.25, -klappen
                netz("klappe", [(xa, s * ya, za), (xb, s * yb, zb), (xb + c, s * yb, zb + d), (xa + c, s * ya, za + d), (xa, s * ya, za - .1), (xb, s * yb, zb - .1), (xb + c, s * yb, zb + d - .04), (xa + c, s * ya, za + d - .04)],
                     [(0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)], fl, eltern=e)
        for y0 in (4.2, 7.6, 10.8):                         # Klappenschienen
            x0 = np.interp(y0, (1.2, 5.9, 16.45), (22.6, 22.9, 27.0))
            zz = np.interp(y0, (1.2, 5.9, 16.45), (ZM - 1.45, ZM - 1.05, ZM - .2))
            ringe("schiene", [kreis(x0 + u, s * y0, zz - .10, .13 * w, .22 * w, 14) for u, w in ((0, .05), (.5, .7), (1.3, 1), (2.3, .6), (3.0, .05))], fl, eltern=e)
        # Triebwerke seitlich am Heck: Gondel, Einlauf, Schaufeln, Düse
        ye, ze = s * 3.02, ZM + .55
        pr = [(33.2, .60), (33.25, .68), (33.5, .75), (34.6, .80), (36.4, .79), (37.8, .70), (38.7, .58)]
        ringe("gondel", [kreis(x, ye, ze, q, q, 44) for x, q in pr], al if False else fl, (False, False), True, e, 60)
        ringe("einlauf", [kreis(x, ye, ze, q, q, 44)[::-1] for x, q in ((33.2, .60), (33.35, .555), (34.4, .555))], stahl, (False, False), True, e)
        ringe("duese", [kreis(x, ye, ze, q, q, 44)[::-1] for x, q in ((38.7, .58), (38.7, .53), (37.6, .50))], dunkel, (False, False), True, e)
        _schaufeln(34.3, ye, ze, .55, e, stahl, dunkel, drehen * s)
        rohr("kegel", 37.4, 38.9, ye, ze, .34, .05, stahl, 24, e)
        flaeche("traeger", [(s * 1.55, 34.4, 3.6, ZM + .50), (s * 2.45, 34.5, 3.3, ZM + .53)], fl, e, dick=.10)
    # Triebwerk 2: Einlauf über dem Rumpf vor dem Leitwerk, Düse im Heck
    ringe("einlauf2", [kreis(x, 0, zz, q, q * 1.02, 44) for x, zz, q in ((34.6, ZM + 2.42, .70), (34.66, ZM + 2.42, .80), (35.2, ZM + 2.42, .86), (37.0, ZM + 2.30, .86), (39.5, ZM + 1.95, .80), (41.5, ZM + 1.5, .72))], fl, (False, True), True, e, 60)
    ringe("einlauf2i", [kreis(x, 0, zz, q, q, 44)[::-1] for x, zz, q in ((34.6, ZM + 2.42, .70), (34.75, ZM + 2.42, .65), (36.6, ZM + 2.35, .62))], dunkel, (False, True), True, e)
    ringe("duese2", [kreis(x, 0, zz, q, q, 40)[::-1] for x, zz, q in ((44.2, ZM + .95, .82), (44.9, ZM + .95, .74), (44.9, ZM + .95, .66), (43.6, ZM + .95, .60))][::-1], stahl, (False, False), True, e, 60)
    ringe("duese2i", [kreis(43.9, 0, ZM + .95, .64, .64, 32), kreis(43.95, 0, ZM + .95, .02, .02, 32)], dunkel, (False, False), True, e)
    # Seitenleitwerk mit Höhenleitwerk obenauf (T-Leitwerk)
    flaeche("seite", [(ZM + 1.5, 35.6, 8.3, 0), (ZM + 3.1, 37.9, 6.3, 0), (ZM + 6.45, 41.9, 4.0, 0)], fl, e, senkrecht=True, dick=.11)
    ringe("spitze", [kreis(x, 0, ZM + 6.55, q, q * 1.1, 24) for x, q in ((41.0, .02), (41.5, .16), (42.6, .24), (44.8, .22), (46.1, .10), (46.7, .02))], fl, eltern=e)
    for s in (-1, 1):
        flaeche("hoehe", [(s * .05, 42.1, 3.5, ZM + 6.55), (s * 5.4, 45.2, 1.45, ZM + 6.36)], fl, e, dick=.09)
    # Bauchverkleidung
    ringe("bauch", [kreis(x, 0, ZM - 1.05, q * 1.9, q * 1.12, 40) for x, q in ((14.4, .05), (15.6, .62), (17.5, .95), (24.0, 1.0), (27.4, .92), (30.0, .5), (31.4, .05))], fl, eltern=e)
    if fahrwerk:
        gm = mat("bein", .42, .35, .7)
        quader("bein", 7.55, 7.75, -.09, .09, .5, ZM - 1.3, gm, eltern=e)
        rohr("achse", 7.65 - .06, 7.65 + .06, 0, .42, .3, .3, gm, 12, e)
        for y in (-.24, .24):
            rad(7.65, y, .42, .42, .26, e)
        netz("klappe_bug", [(7.0, .34, ZM - 1.75), (8.7, .34, ZM - 1.78), (8.7, .62, ZM - 2.35), (7.0, .62, ZM - 2.32)], [(0, 1, 2, 3)], fl, eltern=e)
        netz("klappe_bug", [(7.0, -.34, ZM - 1.75), (8.7, -.34, ZM - 1.78), (8.7, -.62, ZM - 2.35), (7.0, -.62, ZM - 2.32)], [(3, 2, 1, 0)], fl, eltern=e)
        for s in (-1, 1):
            quader("bein", 27.05, 27.35, s * 2.86 - .13, s * 2.86 + .13, .6, ZM - .95, gm, .03, e)
            netz("strebe", [(26.0, s * 1.6, ZM - 1.35), (26.2, s * 1.6, ZM - 1.35), (27.1, s * 2.8, 1.0), (26.9, s * 2.8, 1.0)], [(0, 1, 2, 3), (3, 2, 1, 0)], gm, eltern=e)
            for y in (-.44, .44):
                rad(27.2, s * 2.86 + y, .62, .62, .40, e)
    if licht:
        for x, y, z in ((26.9, -16.5, ZM), (26.9, 16.5, ZM), (46.6, 0, ZM + 6.5)):
            o = bpy.data.objects.new("pos", bpy.data.lights.new("pos", "POINT"))
            o.data.energy, o.location, o.parent = 60, (x, y, z), e
            bpy.context.scene.collection.objects.link(o)
    return e


def _schaufeln(x, y, z, r, e, stahl, dunkel, drehen=0.0, n=26):
    """Fan mit verdrehten Schaufeln und Nabe."""
    v, f = [], []
    for k in range(n):
        a = 2 * np.pi * k / n + drehen
        for q, w, b in ((.13, .55, .055), (r * .55, .85, .060), (r * .98, 1.15, .058)):
            for s in (-1, 1):
                v.append((x + s * b * math.cos(w), y + q * math.cos(a) - s * b * math.sin(w) * math.sin(a), z + q * math.sin(a) + s * b * math.sin(w) * math.cos(a)))
        o = 6 * k
        f += [(o, o + 1, o + 3, o + 2), (o + 2, o + 3, o + 5, o + 4)]
    netz("fan", v, f, stahl, eltern=e)
    ringe("nabe", [kreis(x + u, y, z, q, q, 24) for u, q in ((-.34, .01), (-.24, .07), (-.10, .125), (.06, .14))], stahl, eltern=e)
    ringe("hinter", [kreis(x + .12, y, z, r, r, 32), kreis(x + .14, y, z, .01, .01, 32)], dunkel, (False, False), eltern=e)


def setzen(e, ort=(0, 0), kurs=0.0, nick=0.0, roll=0.0, hoehe=0.0):
    """Flugzeug mit dem Hauptfahrwerk (x 27,2) auf ort stellen; kurs = Blickrichtung der Nase in Grad (0 = +x), nick = Nase hoch."""
    M = Matrix.Translation((ort[0], ort[1], hoehe)) @ Matrix.Rotation(math.radians(kurs), 4, "Z") @ Matrix.Rotation(math.radians(-nick), 4, "Y") @ Matrix.Rotation(math.radians(roll), 4, "X")
    e.matrix_world = M @ Matrix.Scale(-1, 4, (1, 0, 0)) @ Matrix.Scale(-1, 4, (0, 1, 0)) @ Matrix.Translation((-27.2, 0, 0))


# ------------------------------------------------------------------ Licht, Kamera, Rendern
def lampe(ort, ziel, watt, groesse=.3, hoehe=None, art="AREA", winkel=60, weich=.3, sichtbar=False):
    l = bpy.data.lights.new("licht", art)
    l.energy = watt
    if art == "AREA":
        l.shape = "RECTANGLE"
        l.size, l.size_y = groesse, hoehe or groesse
    elif art == "SPOT":
        l.spot_size, l.spot_blend, l.shadow_soft_size = math.radians(winkel), weich, groesse
    elif art == "SUN":
        l.angle = math.radians(groesse)
    else:
        l.shadow_soft_size = groesse
    o = bpy.data.objects.new("licht", l)
    o.location = ort
    if ziel is not None:
        o.rotation_euler = (Vector(ziel) - Vector(ort)).to_track_quat("-Z", "Y").to_euler()
    o.visible_camera = sichtbar
    bpy.context.scene.collection.objects.link(o)
    return o


def richten(o, ort, ziel, rollen=0.0):
    o.location = ort
    q = (Vector(ziel) - Vector(ort)).to_track_quat("-Z", "Y")
    o.rotation_euler = (q @ Matrix.Rotation(rollen, 3, "Z").to_quaternion()).to_euler()


def kamera(ort, ziel, brennweite=24, rollen=0.0, blende=None, schaerfe=None):
    c = bpy.data.cameras.new("kamera")
    c.lens, c.sensor_fit, c.sensor_height, c.clip_start, c.clip_end = brennweite, "VERTICAL", 36, .05, 6000
    o = bpy.data.objects.new("kamera", c)
    richten(o, ort, ziel, rollen)
    if blende:
        c.dof.use_dof = True
        c.dof.aperture_fstop = blende
        c.dof.focus_distance = schaerfe or (Vector(ziel) - Vector(ort)).length
    bpy.context.scene.collection.objects.link(o)
    bpy.context.scene.camera = o
    return o


def tiefe(pfad, b=540, h=960, fern=400.0):
    """Exakte Tiefe (Meter, entlang der Blickachse) durch Strahlen auf alle Netze; als .npy (h, b)."""
    from mathutils.bvhtree import BVHTree
    dg = bpy.context.evaluated_depsgraph_get()
    V, F, k = [], [], 0
    for o in bpy.context.scene.objects:
        if o.type != "MESH" or o.hide_render:
            continue
        e = o.evaluated_get(dg)
        me = e.to_mesh()
        me.calc_loop_triangles()
        v = np.empty(len(me.vertices) * 3, np.float32)
        me.vertices.foreach_get("co", v)
        v = v.reshape(-1, 3) @ np.array(e.matrix_world.to_3x3()).T + np.array(e.matrix_world.translation)
        t = np.empty(len(me.loop_triangles) * 3, np.int32)
        me.loop_triangles.foreach_get("vertices", t)
        V.append(v)
        F.append(t.reshape(-1, 3) + k)
        k += len(v)
        e.to_mesh_clear()
    bvh = BVHTree.FromPolygons(np.concatenate(V).tolist(), np.concatenate(F).tolist(), all_triangles=True)
    cam = bpy.context.scene.camera
    M, O = np.array(cam.matrix_world.to_3x3()), cam.matrix_world.translation
    s = cam.data.sensor_height / cam.data.lens / 2
    ys = (0.5 - (np.arange(h) + .5) / h) * 2 * s
    xs = ((np.arange(b) + .5) / b - .5) * 2 * s * b / h
    laenge = np.sqrt(xs[None] ** 2 + ys[:, None] ** 2 + 1)
    out = fern * laenge
    for j in range(h):
        D = np.c_[xs, np.full(b, ys[j]), np.full(b, -1.0)] @ M.T
        for i in range(b):
            hit = bvh.ray_cast(O, D[i])
            if hit[0] is not None:
                out[j, i] = hit[3]
    np.save(pfad, (out / laenge).astype(np.float32))


def punkt2d(p, b=1080, h=1920):
    from bpy_extras.object_utils import world_to_camera_view
    bpy.context.view_layer.update()
    c = world_to_camera_view(bpy.context.scene, bpy.context.scene.camera, Vector(p))
    return [round(c.x * b, 1), round((1 - c.y) * h, 1), round(c.z, 3)]


def rendern(pfad, b=1080, h=1920, proben=24, faden=0):
    sc = bpy.context.scene
    sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = b, h, 100
    sc.cycles.samples = proben
    if faden:
        sc.render.threads_mode = "FIXED"
        sc.render.threads = faden
    sc.render.image_settings.file_format = "PNG"
    sc.render.filepath = pfad
    bpy.context.view_layer.update()
    bpy.ops.render.render(write_still=True)
