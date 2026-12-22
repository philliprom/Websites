"""3D-Einstellungen Fall 04: szenen3d.py <name>[,<name>…] [breite höhe proben] [ordner]
Schreibt <ordner>/<name>.png, <name>.npy (Tiefe in Metern) und <name>.json (Bildpunkte wichtiger Orte).
Welt: das Flugzeug schaut nach +x, Hauptfahrwerk bei (0,0); Nase bei x = +27,2, Heck bei x = −19,5."""
import json, math, os, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
import numpy as np
from mathutils import Matrix, Vector
import bau as B

PUNKTE = {}                                    # Name -> Weltpunkt, landet als Bildpunkt in der json


# ------------------------------------------------------------------ Himmel und Umgebung
def himmel(az=180.0, hoch=2.5, hell=.30, wolken=.85, glut=1.0, seed=0.0, streck=1.0):
    """Abendhimmel in Grau: heller Horizont, tiefe Sonne in Richtung az (Grad, 0 = +x), von unten beleuchtete Wolken."""
    w = bpy.context.scene.world
    w.use_nodes = True
    n, l = w.node_tree.nodes, w.node_tree.links
    bg = n["Background"]

    def re(art, a, b=None, c=None):
        q = n.new("ShaderNodeMath")
        q.operation = art
        for k, v in enumerate((a, b, c)):
            if isinstance(v, (int, float)):
                q.inputs[k].default_value = v
            elif v is not None:
                l.new(v, q.inputs[k])
        return q.outputs[0]

    def be(x, a, e, u, o):
        r = n.new("ShaderNodeMapRange")
        r.interpolation_type = "SMOOTHSTEP"
        for k, v in zip(("From Min", "From Max", "To Min", "To Max"), (a, e, u, o)):
            r.inputs[k].default_value = v
        l.new(x, r.inputs["Value"])
        return r.outputs["Result"]
    d = n.new("ShaderNodeTexCoord").outputs["Generated"]
    s = n.new("ShaderNodeSeparateXYZ")
    l.new(d, s.inputs["Vector"])
    z = re("MAXIMUM", s.outputs["Z"], 0.0)
    a, h = math.radians(az), math.radians(hoch)
    dp = n.new("ShaderNodeVectorMath")
    dp.operation = "DOT_PRODUCT"
    dp.inputs[1].default_value = (math.cos(a) * math.cos(h), math.sin(a) * math.cos(h), math.sin(h))
    l.new(d, dp.inputs[0])
    c = re("MAXIMUM", dp.outputs["Value"], 0.0)
    schein = re("ADD", re("MULTIPLY", re("POWER", c, 7.0), .30 * glut), re("ADD", re("MULTIPLY", re("POWER", c, 90.0), .45 * glut), re("MULTIPLY", re("POWER", c, 2600.0), 3.5 * glut)))
    grund = re("ADD", re("MULTIPLY", re("EXPONENT", re("MULTIPLY", z, -6.5)), hell), .010)
    basis = re("ADD", grund, re("MULTIPLY", schein, re("EXPONENT", re("MULTIPLY", z, -2.2))))
    # Wolken auf einer Ebene über dem Betrachter
    f = re("DIVIDE", 1.0, re("ADD", z, .085))
    cb = n.new("ShaderNodeCombineXYZ")
    l.new(re("MULTIPLY", s.outputs["X"], f), cb.inputs[0])
    l.new(re("MULTIPLY", re("MULTIPLY", s.outputs["Y"], f), streck), cb.inputs[1])
    cb.inputs[2].default_value = seed
    t = n.new("ShaderNodeTexNoise")
    t.inputs["Scale"].default_value, t.inputs["Detail"].default_value, t.inputs["Distortion"].default_value = .62, 9, .35
    l.new(cb.outputs[0], t.inputs["Vector"])
    dichte = re("MULTIPLY", be(t.outputs["Fac"], .44, .66, 0, 1), be(z, .004, .06, .25, 1))
    rand = re("SUBTRACT", 1.0, be(t.outputs["Fac"], .46, .74, 0, 1))
    farbe = re("ADD", re("MULTIPLY", re("ADD", re("MULTIPLY", schein, 1.7), re("MULTIPLY", grund, 1.1)), re("ADD", re("MULTIPLY", rand, .95), .10)), .004)
    k = re("MULTIPLY", dichte, wolken)
    ges = re("ADD", re("MULTIPLY", basis, re("SUBTRACT", 1.0, k)), re("MULTIPLY", farbe, k))
    co = n.new("ShaderNodeCombineColor")
    for q in range(3):
        l.new(ges, co.inputs[q])
    l.new(co.outputs["Color"], bg.inputs["Color"])
    bg.inputs["Strength"].default_value = 1.0


def sonne(az, hoch, watt=2.2, weich=1.0):
    a, h = math.radians(az), math.radians(hoch)
    v = Vector((math.cos(a) * math.cos(h), math.sin(a) * math.cos(h), math.sin(h)))
    return B.lampe(v * 100, (0, 0, 0), watt, weich, art="SUN")


def boden(gross=1500, material=None):
    m = material or B.beton()
    B.netz("boden", [(-gross, -gross, 0), (gross, -gross, 0), (gross, gross, 0), (-gross, gross, 0)], [(0, 1, 2, 3)], m)


def verteilt(name, v, f, M, material):
    v, f, M = np.asarray(v, float), np.asarray(f), np.asarray(M, float)
    N, K = len(M), len(v)
    q = np.einsum("nij,kj->nki", M, np.c_[v, np.ones(K)])[..., :3].reshape(-1, 3)
    F = (f[None] + (np.arange(N) * K)[:, None, None]).reshape(-1, f.shape[1])
    me = bpy.data.meshes.new(name)
    me.vertices.add(len(q)); me.vertices.foreach_set("co", q.astype(np.float32).ravel())
    me.loops.add(F.size); me.loops.foreach_set("vertex_index", F.astype(np.int32).ravel())
    me.polygons.add(len(F)); me.polygons.foreach_set("loop_start", np.arange(0, F.size, F.shape[1], dtype=np.int32))
    me.materials.append(material); me.update(calc_edges=True); me.validate()
    o = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(o)
    return o


def stellen(x, y, z, w, s=1.0):
    n = len(x)
    M = np.zeros((n, 4, 4)); c, q = np.cos(w), np.sin(w)
    s = np.broadcast_to(s, n)
    M[:, 0, 0], M[:, 0, 1], M[:, 1, 0], M[:, 1, 1], M[:, 2, 2], M[:, 3, 3] = c * s, -q * s, q * s, c * s, s, 1
    M[:, 0, 3], M[:, 1, 3], M[:, 2, 3] = x, y, z
    return M


def gras(x0, x1, y0, y1, n, hoehe=.5, seed=1, frei=()):
    """Halme: gebogene schmale Dreiecke in Büscheln."""
    r = np.random.default_rng(seed)
    nb = max(1, n // 14)
    bx, by = r.uniform(x0, x1, nb), r.uniform(y0, y1, nb)
    k = r.integers(0, nb, n)
    x, y = bx[k] + r.normal(0, .07, n), by[k] + r.normal(0, .07, n)
    ok = np.ones(n, bool)
    for a, b, c, d in frei:
        ok &= ~((x > a) & (x < b) & (y > c) & (y < d))
    x, y = x[ok], y[ok]
    v = [(-.006, 0, 0), (.006, 0, 0), (.020, .02, .5), (.031, .02, .5), (.10, .05, 1.0)]
    v = [(p[0] * 1.0, p[1], p[2]) for p in v]
    f = [(0, 1, 3, 2), (2, 3, 4, 4)]
    q = [(0, 1, 3, 2)]
    m = B.mat("gras", .16, .7)
    M = stellen(x, y, np.zeros(len(x)), r.uniform(0, 6.28, len(x)), 1.0)
    h = r.uniform(.45, 1.0, len(x)) * hoehe
    M[:, 2, 2] = h; M[:, 0, 0] *= h * 2.2; M[:, 1, 0] *= h * 2.2; M[:, 0, 1] *= h * 2.2; M[:, 1, 1] *= h * 2.2
    verteilt("gras", v, q, M, m)
    verteilt("gras", v, [(2, 3, 4)], M, m)


def palme(x, y, h=9.0, seed=0, m=None, g=None, z0=0.0):
    g = g or h / 9                                              # Größe der Wedel; kleine h mit großem g = Farn
    r = np.random.default_rng(seed)
    m = m or B.mat("palme", .030, .8)
    neig, w = r.uniform(.02, .14), r.uniform(0, 6.28)
    zs = np.linspace(0, h, 9)
    ax = x + np.cos(w) * neig * zs ** 1.6 / h ** .6 * 2
    ay = y + np.sin(w) * neig * zs ** 1.6 / h ** .6 * 2
    rr = .22 - .10 * zs / h
    a = np.linspace(0, 2 * np.pi, 8, endpoint=False)
    B.ringe("stamm", [np.c_[ax[i] + rr[i] * np.cos(a), ay[i] + rr[i] * np.sin(a), np.full(8, z0 + zs[i])] for i in range(9)], m)
    v, f = [], []
    for k in range(17):                                         # Wedel: gebogene Rippe mit Fiederblättern
        aw, l_, st = k / 17 * 6.283 * 2.4 + r.uniform(-.2, .2), r.uniform(2.4, 3.6) * g, r.uniform(-.1, 1.1)
        u = np.linspace(0, 1, 11)
        px, pz = l_ * u * (1 - .10 * u), l_ * (st * u * .55 - (.55 + .25 * st) * u ** 2)
        for i in range(1, 11):
            c, s = math.cos(aw), math.sin(aw)
            bl = .95 * g * math.sin(math.pi * min(1, .12 + .88 * u[i])) ** .7
            for q in (-1, 1):
                o = len(v)
                p = (px[i], 0, pz[i]); e = (px[i] + bl * .45, q * bl * .85, pz[i] - bl * .42)
                d = .085 * g
                for (gx, gy, gz) in (p, (p[0] + d, 0, p[2] + .01), (e[0] + .01, e[1], e[2])):
                    v.append((ax[-1] + c * gx - s * gy, ay[-1] + s * gx + c * gy, z0 + h + gz))
                f.append((o, o + 1, o + 2))
    B.netz("wedel", v, f, m)


def mast(x, y, h=24, an=True, m=None):
    m = m or B.mat("mast", .06, .5, .5)
    B.rohr("mast", 0, 1, 0, 0, .1, .1, m, 8).matrix_world = Matrix.Translation((x, y, 0)) @ Matrix.Rotation(-math.pi / 2, 4, "Y") @ Matrix.Diagonal((h, 1.6, 1.6, 1))
    B.quader("kopf", x - .4, x + .4, y - 1.6, y + 1.6, h - .3, h + .5, m)
    if an:
        g = B.mat("strahler", 1, .3, leuchten=26)
        for k in range(4):
            B.quader("strahler", x - .46, x + .46, y - 1.4 + k * .8, y - .9 + k * .8, h - .18, h + .38, g)


def tower(x, y, h=26):
    be = B.mat("towerbeton", .20, .8)
    B.quader("schaft", x - 2.6, x + 2.6, y - 2.6, y + 2.6, 0, h - 6, be)
    a = np.linspace(0, 2 * np.pi, 8, endpoint=False) + math.pi / 8
    ring = lambda r, z: np.c_[x + r * np.cos(a), y + r * np.sin(a), np.full(8, z)]
    B.ringe("kragen", [ring(2.9, h - 7), ring(5.4, h - 5.2), ring(5.4, h - 4.3)], be, glatt=False)
    B.ringe("glas", [ring(4.4, h - 4.3), ring(5.3, h - 1.2)], B.mat("towerglas", .02, .08, 0, leuchten=0, spiegel=.9), glatt=False)
    B.ringe("licht", [ring(3.2, h - 4.25), ring(3.2, h - 4.1)], B.mat("towerlicht", 1, .5, leuchten=3.5), glatt=False)
    B.ringe("dach", [ring(5.8, h - 1.2), ring(5.8, h - .7), ring(4.2, h - .1)], be, glatt=False)
    for i in range(3):
        B.quader("antenne", x - .05 + i * 1.2 - 1.2, x + .05 + i * 1.2 - 1.2, y - .05, y + .05, h - .1, h + 3 + 2 * (i == 1), be)
    B.quader("rotlicht", x - .22, x + .22, y - .22, y + .22, h + 5, h + 5.4, B.mat("rotlicht", 1, .5, leuchten=30))


def terminal(x0, x1, y0, y1, h=9, seed=2):
    r = np.random.default_rng(seed)
    w = B.mat("fassade", .13, .7)
    B.quader("bau", x0, x1, y0, y1, 0, h, w)
    B.quader("dach", x0 - 1.5, x1 + 1.5, y0 - 1.5, y1 + 1.5, h, h + .7, w)
    an, aus = B.mat("fenster_an", 1, .4, leuchten=2.6), B.mat("fenster_aus", .02, .1, spiegel=.9)
    lang_x = (x1 - x0) > (y1 - y0)
    n = int((max(x1 - x0, y1 - y0)) / 2.4)
    for e in range(int(h // 3.4)):
        z = 1.0 + e * 3.4
        for k in range(n):
            u = .5 + k * 2.4
            m = an if r.random() < .42 else aus
            for s in (0, 1):
                if lang_x:
                    B.quader("f", x0 + u, x0 + u + 1.7, (y0 - .06, y1)[s], (y0, y1 + .06)[s], z, z + 1.7, m)
                else:
                    B.quader("f", (x0 - .06, x1)[s], (x0, x1 + .06)[s], y0 + u, y0 + u + 1.7, z, z + 1.7, m)


def jet(**k):
    lage = {q: k.pop(q) for q in ("ort", "kurs", "nick", "roll", "hoehe") if q in k}
    e = B.flugzeug(**k)
    B.setzen(e, **lage)
    return e


def kreide(breite=.34, leuchten=1.5):
    """Umriss des Flugzeugs von oben, als Kreidestrich auf dem Boden (Tatort)."""
    halb = [(27.2, .0), (26.6, .75), (25.6, 1.35), (24.0, 1.75), (22.0, 1.95), (12.6, 1.98), (2.0, 15.9), (.3, 16.6), (-1.0, 16.55), (1.5, 6.6), (.1, 2.6), (-5.8, 2.3),
            (-6.0, 3.85), (-11.3, 3.75), (-11.4, 2.3), (-13.2, 1.55), (-14.6, .75), (-17.6, 5.45), (-19.4, 5.5), (-19.2, .55), (-19.5, .0)]
    p = np.array(halb + [(x, -y) for x, y in halb[::-1][1:-1]], float)
    m = B.Knoten("kreide")
    h = m.bereich(m.rauschen(7, 8, lokal=False), .36, .56, .15, 1.0)
    m.l.new(m.grau(h), m.b.inputs["Base Color"]); m.b.inputs["Emission Strength"].default_value = leuchten; m.l.new(m.grau(h), m.b.inputs["Emission Color"])
    m.b.inputs["Roughness"].default_value = .9
    r = np.random.default_rng(4)
    for i in range(len(p)):
        a, b = p[i], p[(i + 1) % len(p)]
        d = b - a; l_ = np.hypot(*d); q = np.array([-d[1], d[0]]) / l_ * breite / 2
        a2, b2 = a - d / l_ * .12, b + d / l_ * .12
        w = 1 + r.uniform(-.15, .15, 2)
        B.netz("kreide", [(*(a2 + q * w[0]), .012), (*(b2 + q * w[1]), .012), (*(b2 - q * w[1]), .012), (*(a2 - q * w[0]), .012)], [(3, 2, 1, 0)], m.m)


def klotz(x, y, m=None):
    m = m or B.mat("keil", .55, .7)
    B.netz("keil", [(x, y - .3, 0), (x + .35, y - .3, 0), (x + .35, y + .3, 0), (x, y + .3, 0), (x + .30, y - .3, .24), (x + .30, y + .3, .24)], [(0, 3, 2, 1), (0, 1, 4), (3, 5, 2), (1, 2, 5, 4), (0, 4, 5, 3)], m)


def vorfeld(mit_jet=True, sonne_az=160):
    """Abgestellte Maschine am Rand des Flughafens, Abendlicht von hinten."""
    B.leer()
    himmel(sonne_az, 3.0, .30, .9, 1.0, seed=2.3)
    sonne(sonne_az, 6, 1.7, 1.2)
    boden()
    if mit_jet:
        jet(hell=.66)
    for x in (.75, -1.1):
        for y in (-2.86, 2.86):
            klotz(x if x > 0 else x - .35 + .35, y)
    terminal(-120, -60, 70, 88, 10); terminal(-150, -110, -120, -100, 7, 5); tower(-88, 58, 30)
    for k, (x, y) in enumerate(((-70, -40), (-46, 52), (-120, 10), (-20, -70))):
        mast(x, y, 22, True)
    r = np.random.default_rng(8)
    for k in range(26):
        palme(r.uniform(-240, -120), r.uniform(-130, 150), r.uniform(9, 15), k)


# ------------------------------------------------------------------ Einstellungen
OBEN_K = ((42.5, -10.5, 14.5), (5.5, .6, -1.2), 23)


def platz_voll():
    vorfeld(True); B.kamera(*OBEN_K)
    B.lampe((60, -38, 16), (10, 0, 3), 12000, 9).visible_glossy = False
    PUNKTE.update(nase=(27.2, 0, 3.1), heck=(-19.5, 0, 10.1), fl=(-1, -16.5, 3.6), fr=(-1, 16.5, 3.6))


def platz_leer():
    vorfeld(False); kreide(); B.kamera(*OBEN_K)
    B.lampe((60, -38, 16), (10, 0, 3), 12000, 9).visible_glossy = False


def nase():
    vorfeld(True, 176); B.kamera((41.5, -4.4, 2.5), (22.0, .35, 5.35), 37)
    B.lampe((50, -24, 6), (20, 0, 4), 7000, 7).visible_glossy = False; B.lampe((40, 14, 1.0), (22, 0, 3), 900, 3).visible_glossy = False


def draufsicht():
    """Senkrecht von oben, Nase oben im Bild: für das Maßband."""
    B.leer(); himmel(200, 8, 1.1, .0, .4); sonne(222, 34, 3.0, .6)
    boden(material=B.beton(hell=.17)); jet(hell=.80)
    m = B.mat("linie", .75, .6)
    for x, y0, y1 in ((-24, -30, 30), (33, -30, 30)):
        B.quader("linie", x - .12, x + .12, y0, y1, .004, .008, m)
    B.quader("linie", -60, 60, -.10 - 19.5, .10 - 19.5, .004, .008, m); B.quader("linie", -60, 60, -.10 + 19.5, .10 + 19.5, .004, .008, m)
    for y in (-2.86, 2.86):
        klotz(.75, y)
    o = B.kamera((3.0, 0, 78), (3.0, 0, 0), 36)
    o.rotation_euler = (0, 0, -math.pi / 2)                       # +x zeigt nach oben
    PUNKTE.update(nase=(27.2, 0, 3.1), heck=(-19.5, 0, 9.9), fl=(-.9, 16.5, 3.5), fr=(-.9, -16.5, 3.5))


def kreide_oben():
    """Dieselbe Draufsicht ohne Flugzeug: nur der Kreideumriss."""
    B.leer(); himmel(200, 8, 1.1, .0, .4); sonne(222, 34, 3.0, .6)
    boden(material=B.beton(hell=.17)); kreide(.42, .9)
    m = B.mat("linie", .75, .6)
    for x in (-24, 33):
        B.quader("linie", x - .12, x + .12, -30, 30, .004, .008, m)
    for y in (-19.5, 19.5):
        B.quader("linie", -60, 60, -.10 + y, .10 + y, .004, .008, m)
    o = B.kamera((3.0, 0, 78), (3.0, 0, 0), 36)
    o.rotation_euler = (0, 0, -math.pi / 2)


def rad():
    """Hauptfahrwerk aus Bodennähe, hohes Gras wächst durch die Fugen."""
    vorfeld(True, 150)
    gras(-5, 6.5, -7.5, .5, 9000, .62, 3, frei=((2.6, 6.5, -6.4, -3.4),)); gras(-14, 3, 1, 16, 8000, .7, 5)
    B.lampe((6, -10, 2.4), (0, -3, .8), 520, 1.2); B.lampe((-3, -8, .6), (0, -3, .8), 90, .5)
    B.kamera((5.6, -5.4, .42), (-.6, -2.4, 1.35), 24, blende=2.8, schaerfe=5.4)


def abend():
    """Tower und Palmen vor der untergehenden Sonne (Sonntag, kurz vor Sonnenuntergang)."""
    vorfeld(False, 152); B.kamera((-37, 21, 1.6), (-88, 57, 17.5), 25)
    r = np.random.default_rng(21)
    for k, (x, y) in enumerate(((-70, 30), (-76, 26), (-92, 82), (-84, 88), (-64, 58))):
        palme(x, y, r.uniform(10, 15), k + 40)


def heck():
    """Heck mit drei Triebwerken gegen den Abendhimmel."""
    vorfeld(True, 20)
    B.lampe((-40, -26, 5), (-12, 0, 5), 4200, 6)
    B.kamera((-33.5, -12.5, 1.3), (-9.5, 0, 6.2), 24)


def triebwerk():
    """Blick genau in den Einlauf: Mittelpunkt und Radius für die Drehung im Schnitt stehen in der json."""
    vorfeld(True, 170)
    x, y, z = -(33.2 - 27.2), -3.02 * -1, B.ZM + .55
    for o in (B.lampe((x + 6, y - 3, z + 2.4), (x, y, z), 210, 1.4), B.lampe((x + 5, y + 3.2, z - 1.8), (x, y, z), 130, 1.4), B.lampe((x + 2.2, y, z + .1), (x - 1, y, z), 26, .5)):
        o.visible_glossy = False
    B.kamera((x + 3.15, y, z), (x, y, z), 32)
    PUNKTE.update(mitte=(x - 1.1, y, z), rand=(x - 1.1, y + .55, z), nabe=(x - 1.1, y + .14, z))


# ---- Kabine
def sitz_vorlage():
    """Dreiersitz: Polster, Lehnen, Kopfstützen, Armlehnen."""
    v, f = [], []

    def q(*a, kipp=0.0):
        w, g = B.quader_vf(*a)
        if kipp:
            w = w.copy(); w[:, 0] -= (w[:, 2] - a[4]) * kipp
        o = sum(len(k) for k in v)
        v.append(w); f.append(g + o)
    for k in range(3):
        y = k * .50
        q(-.02, .44, y + .02, y + .46, .32, .46)
        q(-.14, -.02, y + .02, y + .46, .42, 1.02, kipp=.22)
        q(-.30, -.19, y + .06, y + .42, 1.02, 1.20, kipp=.22)
    for k in range(4):
        q(-.06, .36, k * .5 - .025, k * .5 + .025, .58, .64)
    q(.05, .30, .20, .26, 0, .32); q(.05, .30, 1.20, 1.26, 0, .32)
    return np.concatenate(v), np.concatenate(f)


SITZ_X = np.arange(9.4, 30.2, .84)
TANK_X = (11.6, 15.6, 19.6, 23.6, 27.6)
ZB = B.ZM - .42                                                       # Kabinenboden


def innen(e, sitze=None, tanks=None):
    """Einrichtung im Flugzeugsystem. sitze: je Reihe Anteil 0…1 (1 = da), tanks: je Tank Höhe über dem Boden oder None."""
    bo = B.mat("kabinenboden", .30, .7)
    B.quader("boden", 7.0, 31.6, -1.72, 1.72, ZB - .06, ZB, bo, eltern=e)
    wa = B.mat("wand", .34, .6)
    a = np.linspace(-.18, 2.05, 22)                                   # hintere Innenwand (y > 0) mit Fensterreihe
    B.ringe("innenwand", [np.c_[np.full(22, x), 1.80 * np.cos(a), B.ZM + 1.90 * np.sin(a)] for x in np.arange(7.0, 31.7, .5)], wa, (False, False), False, e, offen=(21, 22))
    fe = B.mat("innenfenster", 1, .4, leuchten=2.4)
    for x in np.arange(7.6, 31.2, .508):
        B.quader("fenster", x - .11, x + .11, 1.665, 1.70, B.ZM + .42, B.ZM + .76, fe, eltern=e)
    if sitze is not None:
        v, f = sitz_vorlage(); M = []
        for x, s in zip(SITZ_X, sitze):
            for y in (-1.66, .16):
                if s > .02:
                    m = np.eye(4); m[0, 0] = m[1, 1] = m[2, 2] = min(1, s * 1.15); m[:3, 3] = (x, y + (1 - min(1, s * 1.15)) * .7, ZB + (1 - s) ** 1.4 * 5.5)
                    M.append(m @ np.diag([-1, 1, 1, 1.0]))
        if M:
            f2 = f[:, ::-1]
            o = verteilt("sitze", v, f2, np.array(M), B.mat("sitz", .30, .75)); o.parent = e
    if tanks is not None:
        ta, ba, me = B.mat("tank", .62, .34, .75), B.mat("band", .05, .6), B.mat("messing", .5, .3, .9)
        for k, z in enumerate(tanks):
            if z is None:
                continue
            x, y = TANK_X[k // 2], (-1.02, 1.02)[k % 2]
            r, l_ = .52, 2.9
            zz = ZB + r + .16 + z
            pr = [(-l_ / 2 - .26, .02), (-l_ / 2 - .22, r * .55), (-l_ / 2 - .10, r * .88), (-l_ / 2, r), (l_ / 2, r), (l_ / 2 + .10, r * .88), (l_ / 2 + .22, r * .55), (l_ / 2 + .26, .02)]
            B.ringe("tank", [B.kreis(x + u, y, zz, q, q, 40) for u, q in pr], ta, eltern=e, winkel=35)
            for u in (-1.0, 0, 1.0):
                B.ringe("band", [B.kreis(x + u - .045, y, zz, r + .012, r + .012, 40), B.kreis(x + u + .045, y, zz, r + .012, r + .012, 40)], ba, (False, False), eltern=e)
            for u in (-1.0, 1.0):
                B.quader("fuss", x + u - .09, x + u + .09, y - .42, y + .42, zz - r - .16, zz - r * .72, ba, eltern=e)
            B.rohr("stutzen", x - .10, x + .10, 0, 0, .12, .12, me, 16, e).matrix_local = Matrix.Translation((x + .5, y, zz + r + .05)) @ Matrix.Rotation(-math.pi / 2, 4, "Y") @ Matrix.Translation((-x, 0, 0))
            if abs(z) < .05 and k >= 2:                                # Schlauch zum vorderen Tank
                u = np.linspace(0, 1, 14); xa, xb = TANK_X[k // 2 - 1] + l_ / 2 + .2, x - l_ / 2 - .2
                B.ringe("schlauch", [B.kreis(xa + (xb - xa) * q, y, zz - .25 - .16 * math.sin(math.pi * q), .05, .05, 10) for q in u], ba, eltern=e)


SCHNITT_K = ((25.0, 11.8, 10.0), (12.2, .0, 4.0), 21.5)


def schnitt_bau(sitze, tanks):
    B.leer(); himmel(205, 3, .20, .9, .7, seed=5.1); sonne(205, 9, .9, 1.0)
    boden(material=B.beton(hell=.16)); e = jet(schnitt=(7.4, 31.2), hell=.60)
    innen(e, sitze, tanks)
    B.lampe((22, 14, 15), (8, 0, 3.6), 5200, 6).visible_glossy = False
    B.lampe((-8, 13, 13), (2, 0, 3.6), 3600, 6).visible_glossy = False
    B.lampe((44, 20, 5), (22, 0, 4), 2600, 5).visible_glossy = False
    return e


def schnitt_sitze():
    schnitt_bau(np.ones(len(SITZ_X)), None); B.kamera(*SCHNITT_K)


def schnitt_tanks():
    schnitt_bau(None, [0.0] * 10); B.kamera(*SCHNITT_K)
    PUNKTE.update({f"tank{k}": (27.2 - TANK_X[k // 2], -(-1.02, 1.02)[k % 2], B.ZM + .3) for k in range(10)})


def kabine():
    """In der Kabine: zehn Tanks, Blick nach hinten."""
    B.leer(); himmel(180, 2, .5, .3, .6)
    e = jet(hell=.6); innen(e, None, [0.0] * 10)
    wa = B.mat("wand2", .34, .6)
    a = np.linspace(math.pi - 2.05, math.pi + .18, 22)
    B.ringe("innenwand", [np.c_[np.full(22, x), 1.80 * np.cos(a), B.ZM + 1.90 * np.sin(a)] for x in np.arange(6.0, 31.7, .5)], wa, (False, False), False, e, offen=(21, 22))
    fe = B.mat("innenfenster2", 1, .4, leuchten=2.4)
    for x in np.arange(7.6, 31.2, .508):
        B.quader("fenster", x - .11, x + .11, -1.70, -1.665, B.ZM + .42, B.ZM + .76, fe, eltern=e)
    B.quader("schott", 31.3, 31.4, -1.8, 1.8, ZB, B.ZM + 1.9, B.mat("schott", .16, .7), eltern=e)
    sp, ka, me = B.mat("spant", .22, .5, .4), B.mat("kabel", .03, .5), B.mat("leitung", .50, .3, .9)
    a = np.linspace(-.18, math.pi + .18, 40)
    for x in np.arange(8.6, 31.2, 1.02):                                 # Spanten: schmale Bögen vor der Haut
        P_ = [np.c_[np.full(40, x + u), (1.80 - d) * np.cos(a), B.ZM + (1.90 - d) * np.sin(a)] for u, d in ((-.045, .0), (-.045, .11), (.045, .11), (.045, .0))]
        B.ringe("spant", P_, sp, (False, False), False, e, offen=(39, 40))
    for w in np.radians((38, 58, 76, 104, 122, 142)):                     # Längsträger an der Decke
        y, z = 1.74 * math.cos(w), B.ZM + 1.84 * math.sin(w)
        B.quader("traeger", 7.0, 31.3, y - .025, y + .025, z - .03, z + .03, sp, eltern=e)
    for k, (y, d) in enumerate(((.34, .12), (.40, .17), (-.36, .14))):     # durchhängende Kabel
        x = np.linspace(7.2, 31.2, 160)
        z = B.ZM + 1.66 - d * np.abs(np.sin(x * math.pi / 2.04 + k))
        B.ringe("kabel", [B.kreis(q, y + .02 * math.sin(q * 2.1 + k), w, .016, .016, 8) for q, w in zip(x, z)], ka, eltern=e)
    B.rohr("leitung", 8.8, 30.6, 0, ZB + .11, .075, .075, me, 20, e)       # Sammelleitung im Gang, je Tank ein Schlauch
    for k in range(10):
        x, y = TANK_X[k // 2] - 1.15, (-1.02, 1.02)[k % 2]
        u = np.linspace(0, 1, 16)
        B.ringe("schlauch2", [B.kreis(x + .10 * math.sin(math.pi * q), y * (1 - q) * .62 + 0, ZB + .10 + .34 * (1 - q) ** 1.6 + .05 * math.sin(math.pi * q), .045, .045, 10) for q in u], ka, eltern=e)
        B.rohr("ventil", x - .10, x + .10, 0, ZB + .11, .11, .11, me, 18, e)
    for y in (-.42, .42):
        B.quader("schiene", 7.0, 31.3, y - .02, y + .02, ZB, ZB + .012, me, eltern=e)
    li = B.mat("birne", 1, .4, leuchten=16)
    for x in (10, 14.6, 19.2, 23.8, 28.4):
        B.quader("leuchte", x - .34, x + .34, -.055, .055, B.ZM + 1.55, B.ZM + 1.59, li, eltern=e)
        B.lampe((27.2 - x, 0, B.ZM + 1.50), (27.2 - x, 0, ZB), 26, .12, .7).visible_glossy = False
    B.kamera((27.2 - 7.3, .42, ZB + 1.52), (27.2 - 19, -.12, ZB + .62), 21)


# ---- Rollen, Start, Flug
def bahn(lichter=True, lang=900, breite=45, mitte=(0, 0), helle=6.0):
    """Startbahn entlang x: Asphalt, Mittelstriche, Randstreifen, Gummispuren, Randfeuer."""
    k = B.Knoten("asphalt", .5)
    x, y, z = k.xyz(False)
    korn = k.bereich(k.rauschen(11, 7, lokal=False), .3, .7, .8, 1.2)
    fl = k.bereich(k.rauschen(.09, 8, (.4, 1, 1), lokal=False), .34, .66, .6, 1.25)
    gummi = k.re("MULTIPLY", k.bereich(k.re("ABSOLUTE", k.re("SUBTRACT", k.re("ABSOLUTE", y), 3.2)), .4, 2.6, .55, 1), k.bereich(k.rauschen(1.1, 5, (.05, 2, 1), lokal=False), .35, .6, .75, 1.05))
    k.l.new(k.grau(k.re("MULTIPLY", k.re("MULTIPLY", korn, fl), k.re("MULTIPLY", gummi, .085))), k.b.inputs["Base Color"])
    k.setze("Roughness", k.bereich(k.rauschen(.3, 6, (.5, 1, 1), lokal=False), .42, .62, .16, .55))
    k.beule(k.rauschen(30, 4, lokal=False), .2, .005)
    mx, my = mitte
    B.quader("bahn", mx - lang / 2, mx + lang / 2, my - breite / 2, my + breite / 2, -.02, .006, k.m)
    w = B.mat("weiss", .62, .6)
    for a in np.arange(mx - lang / 2 + 20, mx + lang / 2 - 20, 50):
        B.quader("strich", a, a + 30, my - .45, my + .45, .008, .010, w)
    for s in (-1, 1):
        B.quader("rand", mx - lang / 2, mx + lang / 2, my + s * (breite / 2 - 1.6) - .45, my + s * (breite / 2 - 1.6) + .45, .008, .010, w)
    if lichter:
        an = B.mat("feuer", 1, .4, leuchten=helle * 4)
        v, f = B.quader_vf(-.16, .16, -.16, .16, .1, .42)
        xs = np.arange(mx - lang / 2, mx + lang / 2, 30.0)
        for s in (-1, 1):
            verteilt("feuer", v, f, stellen(xs, np.full(len(xs), my + s * (breite / 2 + 1.0)), np.zeros(len(xs)), np.zeros(len(xs))), an)


def wiese(n=0):
    k = B.Knoten("wiese", .2)
    h = k.re("MULTIPLY", k.bereich(k.rauschen(.05, 8, lokal=False), .3, .7, .5, 1.3), k.re("MULTIPLY", k.bereich(k.rauschen(2.5, 8, lokal=False), .3, .7, .5, 1.3), .075))
    k.l.new(k.grau(h), k.b.inputs["Base Color"]); k.setze("Roughness", .9)
    k.beule(k.rauschen(5, 8, lokal=False), .8, .08)
    boden(4000, k.m)


def rollen():
    """Die Maschine rollt ohne Licht auf die Kamera zu, Abendhimmel dahinter."""
    B.leer(); himmel(172, 1.8, .34, .9, 1.15, seed=7.7); sonne(172, 5, 1.5, 1.0)
    wiese(); bahn(True, 1200, 45, (0, 0)); jet(ort=(0, -1.5), kurs=-7, hell=.55)
    r = np.random.default_rng(3)
    for k in range(18):
        palme(r.uniform(-330, -160), r.choice([-1, 1]) * r.uniform(45, 150), r.uniform(10, 16), k + 40)
    tower(-190, 82, 30); terminal(-230, -170, 96, 112, 10)
    B.lampe((70, -34, 8), (10, 0, 4), 6000, 8).visible_glossy = False
    B.kamera((47, -8.5, 1.15), (6, -.6, 5.0), 27)


def rollen_nah():
    """Bugrad von schräg vorn, dicht über dem Boden."""
    rollen(); B.kamera((25.5, -5.0, .55), (18.6, -1.6, 1.6), 24)
    B.lampe((30, -10, 2.0), (19, -2, 1.2), 420, 1.0).visible_glossy = False


FLUGHAFEN_WEG = [(-92, -118), (-88, -88), (-70, -66), (-40, -58), (0, -57), (60, -56), (150, -55), (240, -54), (300, -50), (322, -30), (322, -8), (300, 0), (240, 0)]


def maenner_jet():
    """Hintergrund für das Bild der zwei Männer: Maschine von vorn vor der Sonne, Augenhöhe 1,42 m, Horizont bei 45,6 % der Bildhöhe
    (wie im KI-Bild, wird in bilder/fertig.py zusammengesetzt)."""
    B.leer(); himmel(180, 2.6, .30, .75, 1.35, seed=6.2); sonne(180, 5, 1.8, 1.0)
    boden(); jet(hell=.60)
    for y in (-2.86, 2.86):
        klotz(.75, y)
    terminal(-150, -90, 60, 78, 9, 5); tower(-120, -44, 27)
    for k, (x, y) in enumerate(((-60, 26), (-74, -30), (-130, 14))):
        mast(x, y, 20, True)
    r = np.random.default_rng(11)
    for k in range(20):
        palme(r.uniform(-230, -120), r.uniform(-120, 120), r.uniform(9, 15), k + 20)
    B.lampe((58, -20, 9), (22, 0, 4), 9000, 8).visible_glossy = False
    B.kamera((54.0, .35, 1.42), (54.0 - 32.0, .35 - .45, 1.42 - 1.58), 32)


def flughafen():
    """Flughafen von schräg oben: Vorfeld, Rollweg, Startbahn, Meer am Horizont. Der Rollweg steht als Bildpunkte in der json."""
    B.leer(); himmel(8, 2.2, .36, .9, 1.0, seed=1.2); sonne(24, 10, 1.7, .8)
    wiese(); bahn(True, 1500, 45, (0, 0), 9.0)
    t = B.beton("taxi", .17, 9.0, .1)
    B.quader("vorfeld", -170, 60, -190, -84, -.02, .005, t); B.quader("rollweg", -400, 340, -66, -48, -.02, .030, t); B.quader("quer", 312, 332, -66, 24, -.02, .055, t)     # jede Fläche eigene Höhe, sonst schwarze Überlappung
    B.quader("quer", -100, -78, -90, -60, -.02, .055, t); B.quader("quer", 20, 38, -90, -60, -.02, .055, t); B.quader("quer", -160, -142, -66, 0, -.02, .055, t)
    g = B.mat("rollinie", .5, .6)
    B.quader("l", -400, 330, -57.2, -56.8, .060, .066, g)
    jet(ort=(-92, -124), kurs=80, hell=.7)
    for x, y, k in ((-20, -140, 95), (22, -138, 88)):
        jet(ort=(x, y), kurs=k, hell=.4)
    terminal(-150, 40, -222, -202, 13); terminal(80, 130, -170, -150, 8, 4); tower(-176, -206, 38); terminal(70, 120, -120, -104, 7, 9)
    for x in (-160, -110, -60, -10, 50):
        mast(x, -196, 20)
    r = np.random.default_rng(6)
    v, f = B.quader_vf(-.5, .5, -.5, .5, 0, 1)                         # Stadt: Häuser und Lichter
    n = 2600
    x, y = r.uniform(-1500, 1500, n), np.where(r.random(n) < .5, r.uniform(-1500, -270, n), r.uniform(110, 1200, n))
    M = stellen(x, y, np.zeros(n), r.uniform(0, 1.5, n)); M[:, :3, 0] *= r.uniform(8, 26, n)[:, None]; M[:, :3, 1] *= r.uniform(8, 20, n)[:, None]; M[:, 2, 2] = r.uniform(3, 14, n)
    verteilt("stadt", v, f, M, B.mat("haus", .10, .8))
    n = 2200
    x, y = r.uniform(-1500, 1500, n), np.where(r.random(n) < .5, r.uniform(-1500, -270, n), r.uniform(110, 1200, n))
    verteilt("lichter", v, f, stellen(x, y, r.uniform(3, 12, n), np.zeros(n), r.uniform(.7, 1.8, n)), B.mat("licht", 1, .5, leuchten=9))
    B.kamera((-345, -168, 128), (40, -52, 0), 30)
    for i, (px, py) in enumerate(FLUGHAFEN_WEG):
        PUNKTE[f"w{i:02d}"] = (px, py, 1.5)


def meer_netz(gross=1400, n=420, seed=2, rauh=.09, hoehe=1.0):
    """Ozean: Wellen aus Sinussummen, nahe der Mitte fein, außen grob."""
    u = np.linspace(-1, 1, n)
    s = np.sign(u) * (np.abs(u) ** 2.6 * .985 + np.abs(u) * .015) * gross
    X, Y = np.meshgrid(s, s)
    r = np.random.default_rng(seed); Z = np.zeros_like(X)
    for lam in (90, 61, 43, 31, 22, 16, 11, 7.5, 5.2, 3.6):
        for _ in range(3):
            w = r.normal(.5, .5); a = lam * .0085 * hoehe
            zell = np.maximum(np.abs(np.gradient(s))[None, :], np.abs(np.gradient(s))[:, None])
            ph = 2 * np.pi / lam * (X * math.cos(w) + Y * math.sin(w)) + r.uniform(0, 6.28)
            Z += a * (1 - np.abs(np.sin(ph / 2)) * 1.3) * np.clip(1.6 - zell * 3.0 / lam, 0, 1)
    k = B.Knoten("wasser", .6)
    k.b.inputs["Base Color"].default_value = (.006, .006, .006, 1); k.b.inputs["Roughness"].default_value = rauh; k.b.inputs["IOR"].default_value = 1.33
    k.beule(k.re("ADD", k.rauschen(.9, 8, lokal=False), k.re("MULTIPLY", k.rauschen(.16, 6, lokal=False), 3)), .7, .5)
    i = np.arange(n * n).reshape(n, n)
    f = np.stack([i[:-1, :-1], i[:-1, 1:], i[1:, 1:], i[1:, :-1]], -1).reshape(-1, 4)
    o = verteilt("meer", np.c_[X.ravel(), Y.ravel(), Z.ravel()], f, np.eye(4)[None], k.m)
    o.data.polygons.foreach_set("use_smooth", np.ones(len(o.data.polygons), bool))
    return o


def meer(mit_jet=True):
    B.leer(); himmel(0, 2.6, .20, .92, 1.25, seed=3.6); sonne(0, 4.0, 1.0, 1.5)
    meer_netz()
    if mit_jet:
        jet(ort=(52, 3), kurs=4, nick=3.5, roll=-5, hoehe=34, fahrwerk=False, hell=.40)
    B.kamera((-26, -7, 37.5), (60, 3, 33.0), 26)


def meer_jet():
    meer(True)


def meer_leer():
    meer(False)


def meer_oben():
    """Hoch über dem Ozean, die Maschine als kleiner Schatten."""
    B.leer(); himmel(40, 14, .34, .5, 1.1, seed=1.9); sonne(40, 20, 1.6, 1.2)
    meer_netz(1700, 460, 5, .11, .55); jet(ort=(6, -4), kurs=128, roll=8, hoehe=62, fahrwerk=False, hell=.75)
    B.kamera((-46, -52, 168), (22, 24, 0), 30)
    PUNKTE.update(jet=(3.7, -1.0, 66.0))


def wrack3d(mit=True):
    """Theorie eins: dieselbe Maschine auf dem Meeresgrund. Wassertrübung, Lichtstrahlen und Lichtmuster rechnet raum/unterwasser.py dazu."""
    B.leer(); B.bpy.context.scene.world.node_tree.nodes["Background"].inputs[1].default_value = .0
    k = B.Knoten("sand", .3)
    h = k.re("MULTIPLY", k.bereich(k.rauschen(.12, 6, lokal=False), .3, .7, .6, 1.3), k.re("MULTIPLY", k.bereich(k.rauschen(9, 8, lokal=False), .3, .7, .8, 1.2), .105))
    k.l.new(k.grau(h), k.b.inputs["Base Color"]); k.setze("Roughness", .95)
    k.beule(k.rauschen(1.3, 4, (.35, 1.6, 1), lokal=False), .8, .16)
    n = 260; g = 170.0                                                   # leicht welliger Boden, am Rumpf aufgeworfen
    x, y = np.meshgrid(np.linspace(-g, g, n), np.linspace(-g, g, n))
    r = np.random.default_rng(7); hz = np.zeros_like(x)
    for q in range(26):
        w, a, p = r.uniform(.02, .16), r.uniform(0, 6.28), r.uniform(0, 6.28)
        hz += .16 / (w * 14) * np.sin(w * (x * math.cos(a) + y * math.sin(a)) + p)
    hz += (1.0 if mit else .0) * np.exp(-(np.maximum(0, np.abs(x - 3) - 18) / 5) ** 2 - ((np.abs(y) - 3.0) / 2.2) ** 2)
    v = np.c_[x.ravel(), y.ravel(), hz.ravel()]; i = np.arange(n * n).reshape(n, n)
    B.netz("grund", v, np.stack([i[:-1, :-1], i[:-1, 1:], i[1:, 1:], i[1:, :-1]], -1).reshape(-1, 4), k.m, True)
    if mit:
        jet(ort=(0, 0), kurs=6, nick=-2.5, roll=11, hoehe=-1.75, fahrwerk=False, hell=.62)
    tr = B.mat("truemmer", .22, .6, .4)
    for q in range(46 if mit else 0):                                    # Trümmerfeld
        a, d = r.uniform(0, 6.28), r.uniform(8, 34)
        s = r.uniform(.12, .75)
        x0, y0 = 14 + d * math.cos(a), -8 + d * .6 * math.sin(a)
        o = B.quader("teil", -s, s, -s * r.uniform(.4, 1), s * .7, -.05, .05 + .10 * r.random(), tr)
        o.location = (x0, y0, .25 + .2 * r.random()); o.rotation_euler = (r.uniform(-.5, .5), r.uniform(-.5, .5), r.uniform(0, 6.28))
    lichtmuster((10, 8, 62), (10, -1, 0), 190000, 84, 24.0)                     # Sonnenlicht, von den Wellen gebrochen
    B.lampe((8, 10, 60), (6, 0, 0), 26000, 30).visible_glossy = False
    B.lampe((50, -26, 22), (14, 0, 3), 5200, 14).visible_glossy = False
    B.kamera((50.5, -19.5, 5.0), (15.0, -.4, 3.2), 28)


def baum(x, y, h, seed, stamm, laub, n=420, krone=1.0):
    """Urwaldbaum: krummer Stamm, Äste, Laub aus einzelnen Blättern."""
    r = np.random.default_rng(seed)
    zs = np.linspace(-.3, h * .82, 10); w = r.uniform(0, 6.28); nei = r.uniform(.0, .10) * h
    ax = x + math.cos(w) * nei * (zs / h) ** 2 + .15 * np.sin(zs * .5 + w); ay = y + math.sin(w) * nei * (zs / h) ** 2 + .15 * np.cos(zs * .6 + w)
    rr = h * .020 * (1.25 - zs / h) + .25 * np.exp(-np.maximum(zs, 0) / .7) * h / 14
    a = np.linspace(0, 6.283, 9, endpoint=False)
    B.ringe("stamm", [np.c_[ax[i] + rr[i] * np.cos(a), ay[i] + rr[i] * np.sin(a), np.full(9, zs[i])] for i in range(10)], stamm)
    P = []
    for q in range(7):
        i = r.integers(5, 10); aw, l_ = r.uniform(0, 6.28), h * r.uniform(.12, .26) * krone
        s = np.array([ax[i], ay[i], zs[i]]); t = s + np.array([math.cos(aw) * l_, math.sin(aw) * l_, l_ * r.uniform(.3, .9)])
        u = np.linspace(0, 1, 4)[:, None]; m = s + (t - s) * u
        B.ringe("ast", [np.c_[m[j, 0] + rr[i] * .4 * (1 - .7 * u[j]) * np.cos(a), m[j, 1] + rr[i] * .4 * (1 - .7 * u[j]) * np.sin(a), np.full(9, m[j, 2])] for j in range(4)], stamm)
        P.append(t + r.normal(0, 1, (n // 7, 3)) * np.array([1, 1, .55]) * h * .075 * krone)
    P = np.concatenate(P); k = len(P)
    M = stellen(P[:, 0], P[:, 1], P[:, 2], r.uniform(0, 6.28, k), r.uniform(.6, 1.4, k) * h * .030)
    M[:, 0, 2], M[:, 1, 2] = r.normal(0, .5, k) * h * .03, r.normal(0, .5, k) * h * .03
    M[:, 2, 0], M[:, 2, 1] = r.normal(-.35, .4, k) * h * .03, r.normal(0, .4, k) * h * .03
    verteilt("laub", [(0, -.35, 0), (.9, -.28, -.05), (1.5, 0, -.18), (.9, .28, -.05), (0, .35, 0)], [(0, 1, 2, 3, 4)], M, laub)


def dschungel3d():
    """Theorie zwei: dieselbe Maschine nachts auf einer Lichtung, halb unter einem Tarnnetz. Nebel kommt in raum/unterwasser.py dazu."""
    B.leer([(0, .02), (.50, .11), (.55, .16), (.66, .050), (1, .012)], 1.0)
    k = B.Knoten("erde", .5)
    n1 = k.rauschen(.16, 6, lokal=False)
    pf = k.bereich(k.rauschen(.23, 4, lokal=False), .50, .57, 0, 1)
    h = k.re("MULTIPLY", k.bereich(n1, .3, .7, .55, 1.35), k.re("MULTIPLY", k.bereich(k.rauschen(7, 8, lokal=False), .3, .7, .7, 1.3), .11))
    k.l.new(k.grau(k.re("MULTIPLY", h, k.bereich(pf, 0, 1, 1, .4))), k.b.inputs["Base Color"])
    k.setze("Roughness", k.bereich(pf, 0, 1, .85, .06))
    k.beule(k.re("MULTIPLY", k.rauschen(2.2, 7, lokal=False), k.bereich(pf, 0, 1, 1, .02)), .9, .12)
    boden(260, k.m)
    jet(ort=(0, 0), kurs=0, hell=.55)
    # Tarnnetz: Tuch, das über Rumpf und Flügeln durchhängt; die Nase bleibt frei
    nx, ny = 130, 150
    X, Y = np.meshgrid(np.linspace(-26, 15.5, nx), np.linspace(-17.5, 17.5, ny))
    rumpf = np.where(np.abs(Y) < 2.1, 3.9 + np.sqrt(np.maximum(0, 2.0 ** 2 - np.minimum(np.abs(Y), 2.0) ** 2)), 0)
    fl = np.where((X < 8 - .55 * np.abs(Y)) & (X > -2 - .42 * np.abs(Y)) & (np.abs(Y) < 16), 2.7 + .05 * np.abs(Y), 0)
    from scipy.ndimage import gaussian_filter
    H = np.maximum(rumpf, fl) + .05
    for _ in range(26):                                                  # hängt durch, bleibt aber über der Maschine
        H = np.maximum(np.maximum(rumpf, fl) + .12, gaussian_filter(H, 1.6) - .035)
    r = np.random.default_rng(9)
    H += .22 * gaussian_filter(r.normal(0, 1, H.shape), 3) * 6 * (H > .4)
    H = np.maximum(H * np.clip((17.3 - np.abs(Y)) / 2.0, 0, 1) ** .5, .02)
    H[:, -1] -= .5
    i = np.arange(nx * ny).reshape(ny, nx)
    t = B.Knoten("netz", .2)
    t.l.new(t.grau(t.bereich(t.rauschen(.9, 5, lokal=False), .42, .58, .06, .24)), t.b.inputs["Base Color"]); t.setze("Roughness", .9)
    t.l.new(t.bereich(t.rauschen(3.4, 3, lokal=False), .44, .50, .0, 1.0), t.b.inputs["Alpha"])
    B.netz("tarnnetz", np.c_[X.ravel(), Y.ravel(), H.ravel()], np.stack([i[:-1, :-1], i[:-1, 1:], i[1:, 1:], i[1:, :-1]], -1).reshape(-1, 4), t.m, True)
    stamm, laub, fern = B.mat("stamm", .060, .9), B.mat("laub", .075, .5), B.mat("fern", .018, .9)
    for q in range(54):                                                  # Wald dahinter und an den Seiten
        w, d = r.uniform(1.75, 4.55), r.uniform(29, 78)
        baum(-2 + d * math.cos(w), d * .85 * math.sin(w), r.uniform(13, 27), 100 + q, stamm, fern if d > 52 else laub, 980 if d < 52 else 620, 1.25)
    for q, (x, y, hh) in enumerate(((21, -15, 15), (15, 19, 18), (28, -12.5, 12), (25, 17.5, 15), (4, -23, 20), (2, 24, 21), (32, -10, 9))):
        baum(x, y, hh, 40 + q, stamm, laub, 1900, 1.25)
    for q, (x, y, hh, g) in enumerate(((37.4, 4.1, 4.7, .60), (34.6, 9.9, 4.9, .62), (36.4, 11.0, 4.0, .66), (12, 21, 10, 1.1), (8, -21, 11, 1.1), (24, 14.2, 6.5, .8))):
        palme(x, y, hh, 60 + q, fern if x > 32 else laub, g)
    for q in range(70):                                                  # Farne und Stauden am Rand der Lichtung
        x = r.uniform(-4, 37); s = 1 if r.random() < .5 else -1
        y = s * r.uniform(17.5, 24) if x < 19 else s * r.uniform(7.0, 13) + (3.0 if s > 0 else -1.5)
        palme(x, y, .3, 200 + q, laub, r.uniform(.30, .75))
    for q, (x, y, g) in enumerate(((37.2, 5.2, .17), (36.6, 9.4, .20), (35.0, 10.4, .26), (36.4, 3.7, .20))):
        palme(x, y, .12, 300 + q, fern, g)
    B.rohr("pfahl", -.02, .02, 0, 0, .03, .03, stamm).matrix_world = Matrix.Translation((30.4, 5.7, .8)) @ Matrix.Rotation(math.pi / 2, 4, "Y") @ Matrix.Scale(40, 4, (1, 0, 0))
    k = B.ringe("laterne", [B.kreis(q, 0, 0, w_, w_, 16) for q, w_ in ((-.16, .03), (-.12, .10), (.10, .10), (.15, .03))], B.mat("glut", 1, .5, leuchten=26))
    k.matrix_world = Matrix.Translation((30.4, 5.7, 1.75)) @ Matrix.Rotation(math.pi / 2, 4, "Y")
    B.lampe((30.3, 5.5, 1.9), (22, .4, 3.6), 1500, .3, art="POINT").visible_glossy = False
    B.lampe((-34, -34, 40), (6, 0, 4), 90000, 10).visible_glossy = False                 # Mondlicht von hinten
    B.lampe((40, -10, 9), (18, 0, 4), 3600, 7).visible_glossy = False
    B.kamera((41.0, 8.4, 1.6), (12.0, -1.1, 4.3), 26)


def meeresgrund():
    """„Kein Wrack“: derselbe Meeresgrund, leer."""
    wrack3d(False)


def lichtmuster(ort, ziel, watt, winkel, feld=17.0):
    """Lampe mit Netzmuster (Kaustik), wie es bewegtes Wasser auf den Grund wirft."""
    o = B.lampe(ort, ziel, watt, .4, art="SPOT", winkel=winkel, weich=.8); d = o.data; d.use_nodes = True
    n, l = d.node_tree.nodes, d.node_tree.links
    em = next(q for q in n if q.type == "EMISSION")
    tc = n.new("ShaderNodeTexCoord"); mp = n.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (feld, feld, 0)
    l.new(tc.outputs["Normal"], mp.inputs["Vector"])
    ns = n.new("ShaderNodeTexNoise"); ns.inputs["Scale"].default_value = .9; ns.inputs["Detail"].default_value = 3
    l.new(mp.outputs["Vector"], ns.inputs["Vector"])
    ad = n.new("ShaderNodeVectorMath"); ad.operation = "MULTIPLY_ADD"; ad.inputs[1].default_value = (.9, .9, 0)
    l.new(ns.outputs["Color"], ad.inputs[0]); l.new(mp.outputs["Vector"], ad.inputs[2])
    summe = None
    for sk, st in ((1.0, 1.0), (1.9, .55)):
        v = n.new("ShaderNodeTexVoronoi"); v.feature = "DISTANCE_TO_EDGE"; v.inputs["Scale"].default_value = sk
        l.new(ad.outputs["Vector"], v.inputs["Vector"])
        r = n.new("ShaderNodeMapRange"); r.interpolation_type = "SMOOTHERSTEP"
        r.inputs["From Min"].default_value, r.inputs["From Max"].default_value = 0, .20 / sk ** .5
        r.inputs["To Min"].default_value, r.inputs["To Max"].default_value = 3.4 * st, .14
        l.new(v.outputs["Distance"], r.inputs["Value"])
        if summe is None:
            summe = r.outputs[0]
        else:
            q = n.new("ShaderNodeMath"); q.operation = "ADD"; l.new(summe, q.inputs[0]); l.new(r.outputs[0], q.inputs[1]); summe = q.outputs[0]
    l.new(summe, em.inputs["Strength"])
    return o


# ---- Karte
def karte(hell_land=("AGO",), gin=False):
    """Afrika als Reliefplatte im Streiflicht. 1 Einheit = 1 Grad (Länge × cos 5°). Orte und Reichweitenkreis als Bildpunkte in der json."""
    d = json.load(open(os.path.join(B.HERE, "afrika.json"), encoding="utf8"))
    B.leer(); himmel(90, 30, .10, 0, .05)
    k = B.Knoten("see", .5); k.setze("Roughness", k.bereich(k.rauschen(.5, 6, lokal=False), .4, .6, .30, .5))
    k.l.new(k.grau(k.re("MULTIPLY", k.bereich(k.rauschen(.12, 8, lokal=False), .35, .65, .6, 1.4), .020)), k.b.inputs["Base Color"])
    k.beule(k.rauschen(3.0, 8, lokal=False), .3, .05)
    B.netz("see", [(-120, -90, 0), (140, -90, 0), (140, 110, 0), (-120, 110, 0)], [(0, 1, 2, 3)], k.m)
    land = B.Knoten("land", .3)
    berg = land.rauschen(.55, 12, lokal=False)
    land.l.new(land.grau(land.re("MULTIPLY", land.bereich(berg, .3, .7, .55, 1.45), .15)), land.b.inputs["Base Color"]); land.setze("Roughness", .85); land.beule(berg, 1.0, .55)
    hell = B.Knoten("hell", .3)
    hell.l.new(hell.grau(hell.re("MULTIPLY", hell.bereich(hell.rauschen(.55, 12, lokal=False), .3, .7, .7, 1.3), .62)), hell.b.inputs["Base Color"]); hell.setze("Roughness", .8); hell.beule(hell.rauschen(.55, 12, lokal=False), 1.0, .55)
    from mathutils.geometry import delaunay_2d_cdt
    for a3, q in d["land"].items():
        h = .42 if a3 in hell_land else .26
        for r in q["ringe"]:
            if r[0] == r[-1]:
                r = r[:-1]
            if len(r) < 4:
                continue
            p = np.array(r)
            c = p.mean(0)                                                # hauchdünner Spalt zwischen den Ländern = Grenzlinie
            flaeche = .5 * np.sum(p[:, 0] * np.roll(p[:, 1], -1) - np.roll(p[:, 0], -1) * p[:, 1])
            t = np.roll(p, -1, 0) - np.roll(p, 1, 0); t /= np.maximum(np.hypot(*t.T), 1e-6)[:, None]
            nn = np.c_[-t[:, 1], t[:, 0]] * (1 if flaeche > 0 else -1)
            p = p + nn * .055
            n = len(p)
            vo, _, fo, *_r = delaunay_2d_cdt([Vector(q_) for q_ in p.tolist()], [(i, (i + 1) % n) for i in range(n)], [], 1, 1e-5)
            o = len(vo)
            v = [(q_[0], q_[1], h) for q_ in vo] + [(*q_, 0.0) for q_ in p.tolist()] + [(*q_, h) for q_ in p.tolist()]
            f = []
            for q_ in fo:
                a, b_, e_ = (vo[i] for i in q_[:3])
                f.append(tuple(q_) if (b_[0] - a[0]) * (e_[1] - a[1]) - (b_[1] - a[1]) * (e_[0] - a[0]) > 0 else tuple(q_)[::-1])
            for i in range(n):
                j = (i + 1) % n
                f.append((o + i, o + j, o + n + j, o + n + i) if flaeche > 0 else (o + j, o + i, o + n + i, o + n + j))
            B.netz("land", v, f, hell.m if a3 in hell_land else land.m)
    ss = B.mat("binnensee", .02, .2)
    for r in d["seen"]:
        p = np.array(r[:-1]); B.netz("bsee", np.c_[p, np.full(len(p), .275)], [tuple(range(len(p)))], ss)
    B.lampe((-58, 40, 26), (4, 0, 0), 60000, 9).visible_glossy = False
    B.lampe((60, 10, 40), (10, -5, 0), 9000, 30).visible_glossy = False
    # Orte, Kreis 2.400 km um Luanda (Großkreis), Flug nach Südwesten, Strecke nach Conakry
    lu, co = (13.231, -8.858), (-13.612, 9.577)

    def ziel(p, w, km):
        la, lo, d_ = math.radians(p[1]), math.radians(p[0]), km / 6371.0
        l2 = math.asin(math.sin(la) * math.cos(d_) + math.cos(la) * math.sin(d_) * math.cos(w))
        o2 = lo + math.atan2(math.sin(w) * math.sin(d_) * math.cos(la), math.cos(d_) - math.sin(la) * math.sin(l2))
        return math.degrees(o2), math.degrees(l2)
    PUNKTE.update(luanda=(*lu, .45), conakry=(*co, .30), kinshasa=(15.31, -4.32, .3))
    for i in range(73):
        PUNKTE[f"k{i:02d}"] = (*ziel(lu, math.radians(i * 5), 2400), .3)
    for i in range(12):
        PUNKTE[f"f{i:02d}"] = (*ziel(lu, math.radians(228 + i * 2.2), 118 * i), .3)
    for i in range(13):
        PUNKTE[f"c{i:02d}"] = (lu[0] + (co[0] - lu[0]) * i / 12, lu[1] + (co[1] - lu[1]) * i / 12, .3)


def karte_gross():
    """Ganz Afrika, leicht von Süden gekippt."""
    karte(); B.kamera((9.5, -44, 92), (9.5, 3.0, 0), 38)


def karte_nah():
    """Westküste mit Luanda und dem Atlantik."""
    karte(); B.kamera((5.5, -36, 52), (5.5, -5.5, 0), 36)


def karte_guinea():
    karte(("AGO", "GIN")); B.kamera((1.5, -31, 60), (1.5, .8, 0), 38)


ALLE = "platz_voll platz_leer nase draufsicht kreide_oben abend rad heck triebwerk schnitt_sitze schnitt_tanks kabine rollen rollen_nah flughafen meer_jet meer_leer meer_oben karte_gross karte_guinea".split()

if __name__ == "__main__":
    namen = ALLE if sys.argv[1] == "alle" else sys.argv[1].split(",")
    b, h, n = (int(q) for q in sys.argv[2:5]) if len(sys.argv) > 4 else (1080, 1920, 48)
    ordner = sys.argv[5] if len(sys.argv) > 5 else os.path.join(B.HERE, "bild")
    os.makedirs(ordner, exist_ok=True)
    for name in namen:
        t = time.time(); PUNKTE.clear()
        try:
            globals()[name]()
            t1 = time.time()
            r_ = B.bpy.context.scene.render                              # Seitenverhältnis muss vor punkt2d stimmen
            r_.resolution_x, r_.resolution_y, r_.resolution_percentage = b, h, 100
            B.bpy.context.view_layer.update()
            J = {}
            for k, p in PUNKTE.items():                                   # w00, w01 … -> Liste "w"
                if len(k) == 3 and k[1:].isdigit():
                    J.setdefault(k[0], []).append(B.punkt2d(p))
                else:
                    J[k] = B.punkt2d(p)
            json.dump(J, open(f"{ordner}/{name}.json", "w"))
            if os.environ.get("NUR_PUNKTE"):
                print(name, "Punkte", flush=True)
                continue
            B.rendern(f"{ordner}/{name}.png", b, h, n, int(os.environ.get("THREADS", 0)))
            t2 = time.time()
            if not os.environ.get("OHNE_TIEFE"):
                B.tiefe(f"{ordner}/{name}.npy")
            print(name, f"bauen {t1 - t:.1f} s, rechnen {t2 - t1:.1f} s, tiefe {time.time() - t2:.1f} s", flush=True)
        except Exception as e:
            import traceback; traceback.print_exc(); print("FEHLER", name, e, flush=True)
