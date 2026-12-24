"""3D-Einstellungen Fall 05: szenen3d.py <name>[,<name>…] [breite höhe proben] [ordner]
Schreibt <name>.png (Strom an), bei Szenen mit zwei Zuständen auch <name>_aus.png (Strom aus), dazu <name>.npy (Tiefe in Metern),
<name>_ort.npy (Weltort je Bildpunkt: daraus rechnet video.py, wann wo das Licht ausgeht) und <name>.json (Bildpunkte wichtiger Orte)."""
import json, math, os, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
import numpy as np
from mathutils import Matrix, Vector
import bau as B
import teile as T
from teile import K_, attr, kisten, kugeln, masse, schalte, staebe, zufall
from teile import himmel, nacht, sonne

PUNKTE = {}
TAFEL = os.path.join(B.HERE, "tafel")
ZWEI = set("stadt strasse kreuzung zimmer markt klinik karte bruecke bruecke_herbst".split())      # Szenen mit zwei Zuständen


def bild_aus(feld, name):
    """numpy-Feld (h,b[,4]) 0…1 als Blender-Bild (Zeile 0 = unten)."""
    h, b = feld.shape[:2]
    q = np.ones((h, b, 4), np.float32)
    q[..., :3] = feld[..., None] if feld.ndim == 2 else feld[..., :3]
    im = bpy.data.images.new(name, b, h, float_buffer=True)
    im.colorspace_settings.name = "Non-Color"
    im.pixels.foreach_set(q.ravel())
    im.pack()
    return im


def ebene_bild(k, im, x0, x1, y0, y1):
    """Bild von oben auf die Welt legen; gibt R, G, B zurück."""
    x, y, z = k.xyz(False)
    c = k.n.new("ShaderNodeCombineXYZ")
    k.l.new(k.bereich(x, x0, x1, 0, 1), c.inputs[0]); k.l.new(k.bereich(y, y0, y1, 0, 1), c.inputs[1])
    t = k.n.new("ShaderNodeTexImage"); t.image, t.interpolation = im, "Cubic"
    k.l.new(c.outputs[0], t.inputs["Vector"])
    s = k.n.new("ShaderNodeSeparateColor"); k.l.new(t.outputs["Color"], s.inputs[0])
    return s.outputs[0], s.outputs[1], s.outputs[2]


# ================================================================== 1. die Stadt von oben
GRENZE, TURM = 1230.0, (62.0, 1660.0)


def hausmat():
    """Fassaden mit Fensterraster: Attribut wand = (Meter entlang der Wand, Höhe, Hausnummer)."""
    k = B.Knoten("haus", .3)
    u, v, nr = attr(k, "wand", True)
    _, y, _ = k.xyz(False)
    netz_ = T.wert(k); schalte(netz_, 1.0, 0.0)
    f = k.re("MAXIMUM", netz_, k.bereich(y, GRENZE - 1, GRENZE + 1, 0, 1))
    zh = zufall(k, k.re("MULTIPLY", nr, 1.37), k.re("MULTIPLY", nr, .71))
    br = k.re("ADD", 2.35, k.re("MULTIPLY", zh, .7))
    qu, qv = k.re("DIVIDE", u, br), k.re("DIVIDE", k.re("SUBTRACT", v, 4.0), 3.15)
    fu, fv = k.re("SUBTRACT", k.re("FRACT", qu), .5), k.re("FRACT", qv)
    z1 = zufall(k, k.re("ADD", k.re("FLOOR", qu), k.re("MULTIPLY", nr, 13.7)), k.re("ADD", k.re("FLOOR", qv), k.re("MULTIPLY", nr, 3.1)))
    au = k.re("ABSOLUTE", fu)
    fe = k.re("MULTIPLY", k.bereich(au, .245, .262, 1, 0), k.re("MULTIPLY", k.bereich(fv, .24, .26, 0, 1), k.bereich(fv, .80, .82, 1, 0)))
    fe = k.re("MULTIPLY", fe, k.bereich(v, 4.0, 4.05, 0, 1))
    kreuz = k.re("MULTIPLY", k.bereich(au, .012, .024, 0, 1), k.bereich(k.re("ABSOLUTE", k.re("SUBTRACT", fv, .62)), .012, .022, 0, 1))
    an = k.re("MULTIPLY", k.bereich(z1, .36, .37, 0, 1), k.bereich(z1, .37, 1, .30, 1.75))
    vor = k.re("MULTIPLY", k.bereich(au, .09, .24, 1, .42), k.bereich(fv, .25, .8, .62, 1.12))
    e1 = k.re("MULTIPLY", k.re("MULTIPLY", fe, kreuz), k.re("MULTIPLY", an, vor))
    laden_ = k.re("MULTIPLY", k.bereich(zh, .56, .57, 0, 1), k.re("MULTIPLY", k.bereich(v, .7, .8, 0, 1), k.bereich(v, 3.0, 3.1, 1, 0)))
    ls = k.re("ABSOLUTE", k.re("SUBTRACT", k.re("FRACT", k.re("DIVIDE", u, 3.6)), .5))
    laden_ = k.re("MULTIPLY", laden_, k.bereich(ls, .44, .455, 1, 0))
    ton = k.re("MULTIPLY", k.bereich(zh, 0, 1, .16, .46), k.bereich(k.rauschen(.35, 6, lokal=False), .3, .7, .8, 1.1))
    sims = k.bereich(k.re("ABSOLUTE", k.re("SUBTRACT", fv, .06)), .02, .035, 1.35, 1)
    stufe = k.re("MULTIPLY", k.re("EXPONENT", k.re("MULTIPLY", v, -.19)), .52)
    e = k.re("ADD", k.re("ADD", k.re("MULTIPLY", e1, 2.1), k.re("MULTIPLY", laden_, 2.6)), k.re("MULTIPLY", k.re("MULTIPLY", stufe, ton), k.bereich(k.re("MAXIMUM", fe, laden_), 0, 1, 1, .3)))
    k.l.new(k.grau(k.re("MULTIPLY", k.re("MULTIPLY", ton, sims), k.bereich(k.re("MAXIMUM", fe, laden_), 0, 1, 1, .06))), k.b.inputs["Base Color"])
    k.b.inputs["Emission Color"].default_value = (1, 1, 1, 1)
    k.setze("Emission Strength", k.re("MULTIPLY", e, f))
    k.setze("Roughness", k.bereich(fe, 0, 1, .85, .12))
    return k.m


class Haeuser:
    """Sammelt Häuser: Wände mit Fensterkoordinaten, Dachflächen mit Schnee, Schornsteine."""

    def __init__(self):
        self.v, self.w, self.d, self.g, self.s, self.n = [], [], [], [], [], 0

    def haus(self, x, y, b, t, h, w=0.0, dach=4.0, flach=False):
        """Mitte x,y; Breite b, Tiefe t (gedreht um w), Traufhöhe h."""
        self.n += 1
        c, s = math.cos(w), math.sin(w)
        P = [(x + p * c - q * s, y + p * s + q * c) for p, q in ((-b / 2, -t / 2), (b / 2, -t / 2), (b / 2, t / 2), (-b / 2, t / 2))]
        for i in range(4):
            (x0, y0), (x1, y1) = P[i], P[(i + 1) % 4]
            l_, o = math.hypot(x1 - x0, y1 - y0), self.n * 7.0
            self.v += [(x0, y0, 0), (x1, y1, 0), (x1, y1, h), (x0, y0, h)]
            self.w += [(0, 0, o), (l_, 0, o), (l_, h, o), (0, h, o)]
        if flach:
            self.d += [(*P[0], h + .3), (*P[1], h + .3), (*P[2], h + .3), (*P[3], h + .3)]
            return
        k = lambda p, q, z: (x + p * c - q * s, y + p * s + q * c, z)
        u = .5
        self.d += [k(-b / 2 - .1, -t / 2 - u, h - .2), k(b / 2 + .1, -t / 2 - u, h - .2), k(b / 2 + .1, 0, h + dach), k(-b / 2 - .1, 0, h + dach)]
        self.d += [k(b / 2 + .1, t / 2 + u, h - .2), k(-b / 2 - .1, t / 2 + u, h - .2), k(-b / 2 - .1, 0, h + dach), k(b / 2 + .1, 0, h + dach)]
        self.g += [k(-b / 2, -t / 2, h), k(-b / 2, 0, h + dach - .1), k(-b / 2, t / 2, h), k(b / 2, -t / 2, h), k(b / 2, t / 2, h), k(b / 2, 0, h + dach - .1)]
        r = (self.n * 37) % 100 / 100
        self.s.append(K_(*k((r - .5) * b * .7, .8, h + dach + .2)[:2], h + dach + .3, 1.5, .8, 2.4, w))

    def bauen(self, wand, dach, giebel, schorn):
        q = lambda n, k: np.arange(n).reshape(-1, k)
        masse("waende", self.v, q(len(self.v), 4), wand, attribute=dict(wand=np.array(self.w)))
        masse("daecher", self.d, q(len(self.d), 4), dach)
        if self.g:
            masse("giebel", self.g, q(len(self.g), 3), giebel, attribute=dict(hell=np.full(len(self.g), .5)))
            kisten("schornsteine", self.s, schorn)


def fernsehturm(x, y, s=1.0):
    """Betonschaft, facettierte Kugel mit leuchtendem Fensterband, rot-weißer Mast, Warnlichter."""
    be = T.putz("turmbeton", .42, .1)
    z = np.array([0, 6, 16, 32, 60, 120, 200]) * s; r = np.array([16, 12.5, 9.6, 8.0, 6.8, 5.6, 4.6]) * s
    B.ringe("schaft", [np.c_[x + q * np.cos(a := np.linspace(0, 2 * np.pi, 36, endpoint=False)), y + q * np.sin(a), np.full(36, h)] for h, q in zip(z, r)], be)
    st = B.mat("turmkugel", .62, .22, .75)
    k = np.linspace(-.5 * np.pi, .5 * np.pi, 19); R = 16.5 * s; zm = 214 * s
    B.ringe("kugel", [np.c_[x + R * max(.02, math.cos(b)) * np.cos(a := np.linspace(0, 2 * np.pi, 28, endpoint=False)), y + R * max(.02, math.cos(b)) * np.sin(a), np.full(28, zm + R * math.sin(b))] for b in k], st, glatt=False)
    li = T.leucht("turmlicht", 5.0, am_netz=False)
    for h0, h1, f in ((-3.5, -.6, 1.012), (1.6, 4.0, 1.012)):
        B.ringe("band", [np.c_[x + math.sqrt(R * R - (h * s) ** 2) * f * np.cos(a := np.linspace(0, 2 * np.pi, 56, endpoint=False)), y + math.sqrt(R * R - (h * s) ** 2) * f * np.sin(a), np.full(56, zm + h * s)] for h in (h0, (h0 + h1) / 2, h1)], li, (False, False))
    he, du = B.mat("mast_hell", .75, .5), B.mat("mast_dunkel", .10, .5)
    hs = np.r_[230, 246, np.linspace(250, 368, 10)] * s; rs = np.r_[5.2, 4.4, np.linspace(2.6, .7, 10)] * s
    for i in range(len(hs) - 1):
        staebe("mast", [(x, y, hs[i])], [(x, y, hs[i + 1])], rs[i], du if i % 2 else he, 14)
    kugeln("warnlicht", [(x, y - 4 * s, 300 * s), (x, y - 1 * s, 369 * s), (x, y - 6 * s, 246 * s)], [2.0 * s, 2.4 * s, 2.0 * s], T.leucht("warn", 30, am_netz=False))
    PUNKTE["turm"] = (x, y, 369 * s); PUNKTE["kugel"] = (x, y, zm)


def stadt_bau():
    B.leer(); himmel(90, 1.0, .075, .85, .34, seed=3.1, streck=1.4, scheibe=0)
    bpy.context.scene.cycles.sample_clamp_indirect = 3
    sonne(-125, 38, .15, 1.5)
    r = np.random.default_rng(7)
    X0, X1, Y0, Y1 = -900, 900, -80, 2200
    H = Haeuser()
    # Spalten und Reihen: Allee in der Mitte, links und rechts Blöcke
    xs, x = [], 23.0
    while x < X1 - 60:
        b = r.uniform(74, 108); xs.append((x, x + b)); x += b + 17
    xl, x = [], -23.0
    while x > X0 + 60:
        b = r.uniform(74, 108); xl.append((x - b, x)); x -= b + 17
    ys, y = [], 26.0
    while y < Y1 - 60:
        b = r.uniform(62, 88); ys.append((y, y + b)); y += b + 15
    baeume, hof = [], []
    for (a, e) in xs + xl:
        for (u, o) in ys:
            if abs((a + e) / 2) > 130 + (o + 60) * .50:                     # außerhalb des Bildes
                continue
            q = r.random()
            if abs((a + e) / 2 - TURM[0]) < 75 and u - 70 < TURM[1] < o + 70:
                continue
            if q < .06 and u > 150:                                         # Park
                baeume += [(r.uniform(a, e), r.uniform(u, o)) for _ in range(26)]
                continue
            if q < .16 and u > 330:                                         # Plattenbau-Scheiben
                for j in range(2):
                    yy = u + (o - u) * (.28 + .44 * j); hh = r.choice([24, 33, 36, 52])
                    H.haus((a + e) / 2, yy, (e - a) * .86, 12, hh, 0, flach=True)
                hof.append((a, e, u, o)); continue
            t = 12.0
            basis = r.uniform(17, 22)
            for lang, fest, w in ((e - a, u + t / 2, 0), (e - a, o - t / 2, 0), (o - u - 2 * t, a + t / 2, 1), (o - u - 2 * t, e - t / 2, 1)):      # vier Seiten
                n = max(2, int(round(lang / r.uniform(15, 21)))); s_ = np.sort(r.uniform(.8, 1.2, n)); s_ = r.permutation(s_ / s_.sum()) * lang; p = 0
                for b in s_:
                    h = basis + r.choice([-3.2, 0, 0, 0, .6, 3.2])
                    m = p + b / 2; p += b
                    if w == 0: H.haus(a + m, fest, b, t, h, 0, r.uniform(3.2, 5.4))
                    else: H.haus(fest, u + t + m, b, t, h, math.pi / 2, r.uniform(3.2, 5.4))
            if e - a > 88:                                                  # Seitenflügel im Hof
                H.haus((a + e) / 2, (u + o) / 2, 10, o - u - 2 * t, basis - 1, 0, 2.5)
            hof.append((a, e, u, o))
    # Kirche rechts der Allee
    bk = T.putz("stein", .30, .2)
    for (kx, ky, kh) in ((-118, 560, 62), (205, 860, 70)):
        kisten("kirche", np.r_[K_(kx, ky, kh / 2, 11, 11, kh), K_(kx, ky + 22, 11, 17, 36, 22)], bk)
        B.ringe("spitze", [np.c_[kx + q * np.array([-1, 1, 1, -1]), ky + q * np.array([-1, -1, 1, 1]), np.full(4, z)] for q, z in ((6.6, kh), (.1, kh + 34))], bk, glatt=False)
    dk = B.Knoten("dach", .3)                                               # Schnee mit freigewehten Stellen
    n_ = dk.rauschen(.11, 7, lokal=False); fl = dk.bereich(n_, .36, .47, 0, 1)
    dk.l.new(dk.grau(dk.re("MULTIPLY", dk.bereich(fl, 0, 1, .10, .74), dk.bereich(dk.rauschen(1.3, 6, lokal=False), .3, .7, .82, 1.08))), dk.b.inputs["Base Color"]); dk.setze("Roughness", .8)
    H.bauen(hausmat(), dk.m, T.putz("giebel", .30, .3), B.mat("schorn", .12, .9))
    # Lichtkarte: Laternen (R), Autoscheinwerfer (G), Schnee statt Asphalt (B); 1 Bildpunkt = 1 m
    h_, b_ = Y1 - Y0, X1 - X0
    L, A, S_ = np.zeros((h_, b_)), np.zeros((h_, b_)), np.zeros((h_, b_))
    for (a, e, u, o) in hof:
        S_[int(u - Y0):int(o - Y0), int(a - X0):int(e - X0)] = 1
    S_[:, int(-6 - X0):int(6 - X0)] = 1                                     # Mittelstreifen
    la = []
    kanten_x = sorted([a - 3 for a, _ in xs + xl] + [e + 3 for _, e in xs + xl])
    for x in kanten_x:
        for y in np.arange(Y0 + 6, Y1, 27.0 if abs(x) > 30 else 21.0):
            la.append((x, y))
    for u, o in ys:
        for y in (u - 2.6, o + 2.6):
            for x in np.arange(X0 + 5, X1, 27.0):
                if abs(x) > 25: la.append((x, y))
    for sx in (-5, 5):
        la += [(sx, y) for y in np.arange(Y0 + 16, Y1, 21.0)]
    la = np.array([q for q in la if abs(q[0]) < 150 + (q[1] + 80) * .5])
    np.add.at(L, ((la[:, 1] - Y0).astype(int).clip(0, h_ - 1), (la[:, 0] - X0).astype(int).clip(0, b_ - 1)), 1.0)
    from scipy.ndimage import gaussian_filter
    L = gaussian_filter(L, 4.0) * 100 * 1.0 + gaussian_filter(L, 10) * 628 * .16
    autos = []
    for x, d in ((-10, 1), (-14, 1), (10, 0), (14, 0)):                     # Gegenverkehr links, Rücklichter rechts
        y = 10.0
        while y < 1500:
            autos.append((x, y, d)); y += r.uniform(16, 90)
    for x, y, d in autos:
        if d and y - 9 - Y0 > 3: A[int(y - 9 - Y0), int(x - X0)] += 1.0
        else: A[int(y + 9 - Y0), int(x - X0)] += .55
    A = gaussian_filter(A, (5.5, 2.2)) * 75
    im = bild_aus(np.stack([L, A, gaussian_filter(S_, .7)], -1) / 4.0, "lichtkarte")
    k = B.Knoten("grund", .3)
    cr, cg, cb = ebene_bild(k, im, X0, X1, Y0, Y1)
    x, y, z = k.xyz(False)
    ne = T.wert(k); schalte(ne, 1.0, 0.0)
    f = k.re("MAXIMUM", ne, k.bereich(y, GRENZE - 1, GRENZE + 1, 0, 1))
    # Fahrbahn: Schnee zwischen den Fahrspuren, nasser Asphalt in den Spuren
    q_ = k.re("ABSOLUTE", k.re("SUBTRACT", k.re("FRACT", k.re("DIVIDE", k.re("ADD", x, .2), 2.0)), .5))
    spur = k.re("ADD", .42, k.re("MULTIPLY", k.bereich(q_, .10, .34, 1, 0), .58))
    sn = k.re("MINIMUM", 1.0, k.re("ADD", k.re("MULTIPLY", cb, 4.0), k.re("MULTIPLY", spur, k.bereich(k.rauschen(.5, 8, (1, .10, 1), lokal=False), .30, .62, .10, .80))))
    al = k.re("MULTIPLY", k.bereich(sn, 0, 1, .055, .66), k.bereich(k.rauschen(.8, 7, lokal=False), .3, .7, .8, 1.1))
    k.l.new(k.grau(al), k.b.inputs["Base Color"]); k.setze("Roughness", k.bereich(sn, 0, 1, .32, .8))
    k.b.inputs["Emission Color"].default_value = (1, 1, 1, 1)
    k.setze("Emission Strength", k.re("MULTIPLY", al, k.re("ADD", k.re("MULTIPLY", k.re("MULTIPLY", cr, 4.0 * .72), f), k.re("MULTIPLY", cg, 4.0 * 2.4))))
    B.netz("grund", [(X0 * 3, Y0 - 200, 0), (X1 * 3, Y0 - 200, 0), (X1 * 3, Y1 * 2, 0), (X0 * 3, Y1 * 2, 0)], [(0, 1, 2, 3)], k.m)
    # Laternen als Lichtpunkte, nahe mit Mast
    nah, fern = la[la[:, 1] < GRENZE], la[la[:, 1] >= GRENZE]
    kugeln("birnen", np.c_[nah, np.full(len(nah), 7.0)], np.clip(.30 + nah[:, 1] / 2600, .30, .62), T.leucht("birne", 16), stufen=(8, 5))
    kugeln("birnen_fern", np.c_[fern, np.full(len(fern), 7.0)], .8, T.leucht("birne_fern", 14, am_netz=False), stufen=(6, 4))
    q = la[la[:, 1] < 420]
    staebe("masten", np.c_[q, np.zeros(len(q))], np.c_[q, np.full(len(q), 6.9)], .09, B.mat("mast", .05, .6), 6)
    au = np.array([(x, y) for x, y, d in autos])
    kisten("autos", K_(au[:, 0], au[:, 1], .75, 1.8, 4.2, 1.3), B.mat("lack", .05, .3), fase=0)
    vo = np.array([(x + s, y - 2.15, .7) for x, y, d in autos if d for s in (-.6, .6)]); hi = np.array([(x + s, y - 2.15, .8) for x, y, d in autos if not d for s in (-.6, .6)])
    kugeln("scheinwerfer", vo, np.clip(.16 + vo[:, 1] / 1800, .16, .6), T.leucht("scheinwerfer", 40, am_netz=False), stufen=(8, 5))
    kugeln("ruecklichter", hi, np.clip(.12 + hi[:, 1] / 2200, .12, .5), T.leucht("rueck", 5, am_netz=False), stufen=(8, 5))
    for i, (x, y) in enumerate([(s * 19.5, y) for y in np.arange(4, 640, 15.0) for s in (-1, 1)] + baeume):
        T.baum(x, y, r.uniform(8, 12), i)
    fernsehturm(*TURM, 1.18)
    # Hochhäuser und Schornsteine am Horizont, dort brennt weiter Licht
    F = Haeuser(); F.n = 9000
    for _ in range(46):
        x = r.uniform(-880, 880)
        if abs(x - TURM[0]) < 60: continue
        F.haus(x, r.uniform(1750, 2150), r.uniform(18, 46), 16, r.uniform(38, 105), 0, flach=True)
    F.bauen(bpy.data.materials["haus"], dk.m, None, None)
    PUNKTE["allee"] = (0, 700, 0); PUNKTE["block"] = (-70, 260, 20)


def stadt():
    """Blick über die Allee auf den Fernsehturm. Vorn geht das Licht aus, am Horizont brennt es weiter."""
    stadt_bau(); B.kamera((-9, -58, 74), (16, 900, 14), 25)


# ================================================================== 2. Wohnstraße im Südwesten
def fahrbahn(b=3.4, geh=2.6, y0=-30, y1=220, spuren=((-1.75, .75), (1.75, .75)), hoch=.0):
    """Straße unter Schnee: zwei Fahrspurpaare aus nassem Asphalt, Schneewälle am Rand, Gehwege mit Trampelpfad."""
    k = B.Knoten("strasse", .4)
    x, y, z = k.xyz(False)
    w = k.re("MULTIPLY", k.re("SUBTRACT", k.rauschen(.18, 4, lokal=False), .5), .7)
    xx = k.re("ADD", x, w)
    s = None
    for m, a in spuren:
        for q in (-a, a):
            d = k.bereich(k.re("ABSOLUTE", k.re("SUBTRACT", xx, m + q)), .12, .30, 1, 0)
            s = d if s is None else k.re("MAXIMUM", s, d)
    s = k.re("MULTIPLY", s, k.bereich(k.rauschen(1.1, 8, (1, .22, 1), lokal=False), .34, .56, .25, 1))
    n = k.bereich(k.rauschen(2.4, 8, lokal=False), .3, .7, .84, 1.05)
    k.l.new(k.grau(k.re("MULTIPLY", n, k.bereich(s, 0, 1, .74, .075))), k.b.inputs["Base Color"])
    k.setze("Roughness", k.bereich(s, 0, 1, .7, .22))
    k.beule(k.re("ADD", k.re("MULTIPLY", s, -.8), k.re("MULTIPLY", k.rauschen(14, 6, lokal=False), .35)), .6, .05)
    n_ = 90; m_ = 260
    u, v = np.meshgrid(np.linspace(-b - geh, b + geh, n_), np.linspace(y0, y1, m_))
    a = np.abs(u)
    r1, r2 = T.rausch2(m_, n_, 9, 3), T.rausch2(m_, n_, 22, 5)
    Z = .15 / (1 + np.exp(-(a - b) / .05)) + (.16 + .34 * r1) * np.exp(-((a - b + .1) / .26) ** 2) + .035 * r2 - .02 * np.exp(-((a - b - geh * .55) / .30) ** 2)
    T.tuch("strasse", u, v, Z + hoch, k.m)


def gaslaterne(x, y, h=4.6, an=9.0, licht=150):
    """Alte Berliner Laterne: gusseiserner Mast, Glaskörper mit Hut, Schneehaube."""
    m = bpy.data.materials.get("guss") or B.mat("guss", .035, .45, .5)
    r = [(0, .16), (.35, .15), (.40, .11), (.9, .085), (1.0, .10), (1.08, .075), (h - .9, .05), (h - .82, .085), (h - .74, .045), (h - .5, .045), (h - .42, .12)]
    a = np.linspace(0, 2 * np.pi, 20, endpoint=False)
    B.ringe("mast", [np.c_[x + q * np.cos(a), y + q * np.sin(a), np.full(20, z)] for z, q in r], m, winkel=40)
    staebe("quer", [(x - .34, y, h - .95)], [(x + .34, y, h - .95)], .018, m)
    B.ringe("glas", [np.c_[x + q * np.cos(a), y + q * np.sin(a), np.full(20, z)] for z, q in ((h - .42, .13), (h - .30, .20), (h - .02, .235))], T.leucht("laternenglas", an))
    B.ringe("hut", [np.c_[x + q * np.cos(a), y + q * np.sin(a), np.full(20, z)] for z, q in ((h - .02, .245), (h + .02, .40), (h + .12, .28), (h + .24, .10), (h + .34, .05))], m, winkel=40)
    B.ringe("hutschnee", [np.c_[x + q * np.cos(a), y + q * np.sin(a), np.full(20, z)] for z, q in ((h + .03, .39), (h + .10, .37), (h + .22, .24), (h + .33, .09))], bpy.data.materials["schnee"])
    if licht:
        T.schalte(B.lampe((x, y, h - .5), None, licht, .16, art="POINT"), licht, 0)


def zaun(x, y0, y1, m, ms, pf=.13, h=1.15):
    ys = np.arange(y0, y1, .16)
    kisten("zaun", np.r_[K_(x, ys, h * .52, .025, .07, h * .9), K_(x, (y0 + y1) / 2, .35, .04, y1 - y0, .07), K_(x, (y0 + y1) / 2, .92, .04, y1 - y0, .07)], m)
    yp = np.arange(y0, y1 + .1, 3.2)
    kisten("pfeiler", K_(x, yp, .7, .34, .34, 1.4), bpy.data.materials.get("pfeiler") or T.putz("pfeiler", .26), fase=.02)
    for y in yp[yp < 40]:
        T.haube(x - .21, x + .21, y - .21, y + .21, 1.40, .20, ms, int(y * 7) % 99, 10)
    kisten("zaunschnee", K_(x, (y0 + y1) / 2, .975, .06, y1 - y0, .05), ms)


def strassenzug(seed=3, haeuser=7, autos=True, laternen=True):
    r = np.random.default_rng(seed)
    ms = T.schnee(); fahrbahn()
    T.gelaende(6.0, 60, -30, 220, ms, .30, 120, 2); T.gelaende(-60, -6.0, -30, 220, ms, .30, 120, 4)
    F = T.Fassaden(seed)
    wa = T.putz("hauswand", .34, .8)
    y = {-1: -8.0, 1: -3.0}
    for i in range(haeuser):
        for s in (-1, 1):
            b, t, e = r.uniform(10.5, 13.5), 9.5, int(r.choice([2, 2, 3]))
            a = y[s] + b / 2
            x0 = s * 8.6; x1 = s * (8.6 + t)
            lo, hi = min(x0, x1), max(x0, x1)
            # Straßenseite, dann Giebelseite zum Betrachter
            p, q = ((x0, a - b / 2), (x0, a + b / 2)) if s < 0 else ((x0, a + b / 2), (x0, a - b / 2))
            z = F.wand(p, q, 0, e, 3.1, 4, tuer=int(r.integers(0, 4)))
            F.wand((lo, a - b / 2), (hi, a - b / 2), 0, e, 3.1, 3)
            F.dach(lo, hi, a - b / 2, a + b / 2, z, r.uniform(3.4, 4.6), quer=False)
            y[s] += b + r.uniform(4.5, 7.5)
    F.bauen(wa)
    me = B.mat("zaun", .05, .5)
    zaun(-6.0, -8, 90, me, ms); zaun(6.0, -8, 90, me, ms)
    if autos:
        for j, (x, y_) in enumerate([(-3.0, 9.5), (-3.05, 15.3), (3.0, 6.6), (3.05, 19.6), (-3.0, 28), (3.0, 31), (3.0, 37), (-3.0, 41), (-3.1, 47), (3.0, 52), (-3.0, 60), (3.0, 66)]):
            T.auto(x, y_, 180 * (j % 2), j, kombi=j % 3 == 0, haube_=.20)
    for j, y_ in enumerate((5.4, 25, 45, 66, 88)):
        if laternen: gaslaterne(-4.15, y_, licht=190 if j < 4 else 0)
    for j, y_ in enumerate((14.5, 35, 56, 77)):
        if laternen: gaslaterne(4.15, y_, licht=190 if j < 3 else 0)
    for j, (x, y_) in enumerate([(4.3, 11.8), (-4.4, 21), (4.4, 27.5), (-4.4, 36), (4.4, 41), (-4.4, 52), (4.4, 60), (-8.2, 12), (8.4, 17), (-8, 30), (8.3, 38)]):
        T.baum(x, y_, r.uniform(7.5, 10.5), j)
    PUNKTE.update(laterne=(-4.15, 5.4, 4.4), haus=(-10.2, 14, 4), ende=(0, 90, 2))


def strasse():
    """Wohnstraße im Schnee, kurz nach sechs: Laternen und Fenster leuchten, dann nichts mehr."""
    B.leer(); nacht(90, .045, .22, .8, 5.2, .13); strassenzug()
    B.kamera((-3.0, -4.6, 1.55), (-1.1, 20, 4.9), 23)


# ================================================================== 3. Kreuzung mit Ampel
def ampel(x, y, dreh=180.0, z0=2.35, an="rot", mast=True, s=1.0):
    """Ampel mit drei Linsen, Schuten, Mast. dreh in Grad: Richtung, in die sie leuchtet (180 = zum Betrachter bei −y)."""
    g = bpy.data.materials.get("ampelgehaeuse") or B.mat("ampelgehaeuse", .030, .42, .1)
    e = bpy.data.objects.new("ampel", None); bpy.context.scene.collection.objects.link(e)
    o = [kisten("kasten", K_(0, .08, .48 * s, .33 * s, .22 * s, .98 * s), g, fase=.045)]
    if mast:
        o.append(staebe("mast", [(0, .24, -z0)], [(0, .24, 1.35 * s)], .055, B.mat("ampelmast", .30, .4, .6), 14))
        o.append(staebe("halter", [(0, .05, .12), (0, .05, .86 * s)], [(0, .24, .12), (0, .24, .86 * s)], .022, g))
    a = np.linspace(0, 2 * np.pi, 28, endpoint=False)
    for j, (n, z) in enumerate((("gruen", .17), ("gelb", .48), ("rot", .79))):
        z *= s; r = .118 * s
        le = T.leucht(f"linse_{n}{x:.0f}{y:.0f}", 26.0 if n == an else .0, h=.10) if n == an else (bpy.data.materials.get("linse") or B.mat("linse", .055, .12, spiegel=.8))
        qs = [np.c_[q * r * np.cos(a), np.full(28, -.035 - .035 * (1 - q * q)), z + q * r * np.sin(a)] for q in (1.0, .8, .5, .2, .02)]
        o.append(B.ringe("linse", qs, le, (False, True)))
        b = np.linspace(math.radians(-25), math.radians(205), 22)                      # Schute über der Linse
        o.append(B.ringe("schute", [np.c_[1.12 * r * np.cos(b), np.full(22, y_), z + 1.12 * r * np.sin(b)] for y_ in (-.03, -.24)], g, (False, False), offen=(21, 22)))
        o[-1].modifiers.new("d", "SOLIDIFY").thickness = .012
    o.append(T.haube(-.17 * s, .17 * s, -.03, .19 * s, .975 * s, .13, bpy.data.materials["schnee"], 3, 14))
    for q in o: q.parent = e
    e.location, e.rotation_euler = (x, y, z0), (0, 0, math.radians(dreh - 180))
    return e


def kreuzung():
    """Große Kreuzung im Schnee. Die Ampel vorn leuchtet rot, dann ist sie tot; nur Autos haben noch Licht."""
    B.leer(); nacht(90, .05, .28, .8, 8.4, .15); ms = T.schnee(); r = np.random.default_rng(5)
    k = B.Knoten("kreuzung", .4)
    x, y, z = k.xyz(False)
    ma = lambda c, m, b: k.bereich(k.re("ABSOLUTE", k.re("SUBTRACT", k.re("ADD", c, k.re("MULTIPLY", k.re("SUBTRACT", k.rauschen(.25, 4, lokal=False), .5), .9)), m)), b, b + .18, 1, 0)
    s = None
    for m in (-4.6, -3.1, -1.3, .2, 2.0, 3.5):
        q = k.re("MULTIPLY", ma(x, m, .14), .9); s = q if s is None else k.re("MAXIMUM", s, q)
    for m in (15.2, 16.7, 18.6, 20.1, 22.0, 23.5):
        s = k.re("MAXIMUM", s, k.re("MULTIPLY", ma(y, m, .14), .9))
    s = k.re("MULTIPLY", s, k.bereich(k.rauschen(1.2, 8, lokal=False), .32, .55, .3, 1))
    k.l.new(k.grau(k.re("MULTIPLY", k.bereich(k.rauschen(2.2, 8, lokal=False), .3, .7, .82, 1.05), k.bereich(s, 0, 1, .70, .07))), k.b.inputs["Base Color"])
    k.setze("Roughness", k.bereich(s, 0, 1, .7, .20)); k.beule(k.re("ADD", k.re("MULTIPLY", s, -.8), k.re("MULTIPLY", k.rauschen(12, 6, lokal=False), .4)), .6, .05)
    B.netz("platz", [(-140, -20, 0), (140, -20, 0), (140, 260, 0), (-140, 260, 0)], [(0, 1, 2, 3)], k.m)
    F = T.Fassaden(8); wa = T.putz("hauswand", .33, .8)
    for (x0, x1, y0, y1, e, n) in ((-34, -11, 32, 46, 5, 7), (11, 36, 32, 46, 5, 8), (-30, -11, 52, 74, 4, 6), (11, 34, 52, 76, 5, 7), (-32, -11, 80, 104, 5, 6), (11, 34, 82, 106, 4, 6)):
        F.wand((x0, y0), (x1, y0), 0, e, 3.3, n, 1.25, 1.7)
        if x1 < 0: F.wand((x1, y0), (x1, y1), 0, e, 3.3, 5, 1.25, 1.7)
        else: F.wand((x0, y1), (x0, y0), 0, e, 3.3, 5, 1.25, 1.7)
        F.dach(x0, x1, y0, y1, 3.3 * e, 4.4, quer=True)
    F.bauen(wa, 2.6, .66)
    for x_ in (-1, 1):                                                                  # Bürgersteige hinter der Kreuzung
        T.gelaende(*sorted((x_ * 8.2, x_ * 60)), 27.5, 200, ms, .22, 80, 6, z=.06); T.gelaende(*sorted((x_ * 8.2, x_ * 60)), -20, 10.8, ms, .22, 60, 7, z=.06)
    ampel(.86, 3.9, 180, 2.05); ampel(-7.6, 26.6, 180, 2.4, s=1.2); ampel(7.4, 26.8, 180, 2.4, s=1.2); ampel(-7.9, 10.6, 95, 2.4, "gruen"); ampel(8.6, 11.0, 265, 2.4, "gruen")
    lm = B.mat("mast2", .10, .5, .5); bi = T.leucht("birne2", 22)
    for j, (x_, y_) in enumerate([(-8.6, 13), (8.8, 29), (-8.6, 44), (8.8, 62), (-8.6, 78), (8.8, 96), (-22, 28.5), (24, 13)]):
        T.laterne(x_, y_, 7.6, 1.7 if x_ < 0 else -1.7, lm, bi)
        T.schalte(B.lampe((x_ + (1.7 if x_ < 0 else -1.7), y_, 7.3), None, 900, .2, art="POINT"), 900, 0)
    T.auto(-2.4, 27.6, 180, 3, .55, .12); T.auto(-3.2, 35.5, 180, 5, .45, .12, kombi=True); T.auto(2.7, 38, 0, 6, .5, .12); T.auto(13.5, 17.2, 95, 7, .5, .12); T.auto(-2.6, 60, 180, 8, .45, .1); T.auto(3.0, 74, 0, 9, .4, .1)
    for x_ in (-3.0, -1.8): B.lampe((x_, 25.2, .72), (x_ * 1.1, 6, .1), 900, .1, art="SPOT", winkel=58, weich=.8)
    for j, (x_, y_) in enumerate([(-10, 22 + 12.0), (-9.6, 50), (9.8, 47), (-9.8, 68), (10, 70), (12, 9), (-12.5, 6)]): T.baum(x_, y_, 8.5, j)
    # Schilder am Mast der vorderen Ampel: ein Vorfahrtzeichen, dessen Rand man erkennt
    PUNKTE.update(rot=(.86, 3.85, 2.05 + .79), gelb=(.86, 3.85, 2.05 + .48), gruen=(.86, 3.85, 2.05 + .17), auto=(-2.4, 25.4, .7))
    B.kamera((-.10, -.35, 1.72), (.52, 12, 3.1), 27)


# ================================================================== 4. Kabelbrücke über den Kanal
def kabelbruecke(P0, P1, br=2.5, h=1.9, kabel=(6, 3), feld=2.4, m=None, seed=2, schneeig=True):
    """Fachwerkträger mit dicken Stromkabeln in Lagen. P0, P1 = Mitte der Untergurte."""
    P0, P1 = np.array(P0, float), np.array(P1, float); d = P1 - P0; L_ = np.linalg.norm(d); d /= L_; q = np.array([d[1], -d[0], 0]); u = np.array([0, 0, 1.0])
    st = m or B.mat("traeger", .14, .5, .55); ms = bpy.data.materials["schnee"]; w = math.atan2(d[1], d[0]); n = int(L_ / feld)
    a, b, r_ = [], [], []
    p = lambda i, s, z: P0 + d * (L_ * i / n) + q * s * br / 2 + u * z
    for s in (-1, 1):
        for z in (0, h): a.append(p(0, s, z)); b.append(p(n, s, z)); r_.append(.085)
        for i in range(n + 1): a.append(p(i, s, 0)); b.append(p(i, s, h)); r_.append(.05)
        for i in range(n): a.append(p(i, s, 0 if i % 2 else h)); b.append(p(i + 1, s, h if i % 2 else 0)); r_.append(.042)
    for i in range(n + 1):
        a += [p(i, -1, 0), p(i, -1, h)]; b += [p(i, 1, 0), p(i, 1, h)]; r_ += [.06, .05]
        if i < n: a.append(p(i, -1, h)); b.append(p(i + 1, 1, h)); r_.append(.035)
    staebe("fachwerk", a, b, r_, st, 6, glatt=False)
    # Knotenbleche
    kb = [K_(*p(i, s, z), .34, .03, .30, w) for i in range(n + 1) for s in (-1, 1) for z in (.02, h - .02)]
    kisten("bleche", kb, st)
    if schneeig:
        for s in (-1, 1):
            c = (p(0, s, h) + p(n, s, h)) / 2; kisten("traegerschnee", K_(*(c + u * .12), L_, .19, .10, w), ms, fase=.03)
        c = [K_(*((p(i, -1, h) + p(i, 1, h)) / 2 + u * .075), .11, br, .06, w) for i in range(n + 1)]; kisten("querschnee", c, ms)
    r = np.random.default_rng(seed); ka = [B.mat("kabel1", .022, .45), B.mat("kabel2", .045, .5), B.mat("kabel3", .012, .35)]
    for l_ in range(kabel[1]):
        for j in range(kabel[0]):
            s = (j + .5) / kabel[0] * 2 - 1; ra = r.choice([.075, .09, .105])
            P_ = [P0 - d * 1.2 + q * s * br * .43 + u * (.16 + l_ * .46)] + [P0 + d * (L_ * i / 8) + q * (s * br * .43 + r.normal(0, .02)) + u * (.15 + l_ * .46 + ra - .035 * (i % 2) + r.normal(0, .01)) for i in range(9)] + [P1 + d * 1.2 + q * s * br * .43 + u * (.16 + l_ * .46)]
            T.schlauch("kabel", P_, ra, ka[r.integers(3)], 70, 10)
        for i in range(n + 1): kisten("kabelrost", K_(*((p(i, -1, 0) + p(i, 1, 0)) / 2 + u * (.10 + l_ * .46)), .10, br, .05, w), st)
    return p, n


def kanal(ms, eis=True, y0=9.0, y1=33.0, seed=4):
    """Kanal quer zum Bild: Uferböschungen mit Steinen, schwarzes Wasser mit Eisschollen."""
    k = B.Knoten("wasser", .6); k.b.inputs["Base Color"].default_value = (.008, .008, .008, 1); k.setze("Roughness", .06)
    k.beule(k.re("ADD", k.rauschen(1.3, 6, (1, 2.4, 1), lokal=False), k.re("MULTIPLY", k.rauschen(6, 4, lokal=False), .25)), .22, .05)
    B.netz("wasser", [(-160, y0 - 6, -1.5), (160, y0 - 6, -1.5), (160, y1 + 6, -1.5), (-160, y1 + 6, -1.5)], [(0, 1, 2, 3)], k.m)
    n = 160
    for a, e, s in ((-40, y0 + 4.5, 1), (y1 - 4.5, 200, -1)):
        u, v = np.meshgrid(np.linspace(-70, 70, n), np.linspace(a, e, n)); r = T.rausch2(n, n, 14, seed + s); kante = y0 if s > 0 else y1
        dd = (v - kante) * s                                                               # über der Kante fällt das Ufer ab
        T.tuch("ufer", u, v, .10 + .35 * r - 2.4 * np.clip(dd / 4.0, 0, 1) ** .8 * (1 + .25 * r), ms)
    rr = np.random.default_rng(seed); st = T.putz("ufersteine", .10)
    C, R_ = [], []
    for kante, s in ((y0 + 2.6, 1), (y1 - 2.6, -1)):
        for x_ in np.arange(-40, 40, .55): C.append((x_ + rr.normal(0, .2), kante + rr.normal(0, .35), -1.35 + rr.normal(0, .12))); R_.append(rr.uniform(.18, .42))
    kugeln("steine", C, R_, st, stufen=(7, 5))
    if eis:
        V, Fa, ko = [], [], 0
        for _ in range(170):
            x_, y_ = rr.uniform(-34, 34), rr.uniform(y0 + 3, y1 - 3); ra = rr.uniform(.25, 1.5); a = np.sort(rr.uniform(0, 2 * np.pi, 8)); q = ra * rr.uniform(.75, 1.1, 8)
            V += [(x_ + q[i] * math.cos(a[i]), y_ + .7 * q[i] * math.sin(a[i]), -1.47) for i in range(8)]; Fa.append(np.arange(8) + ko); ko += 8
        masse("eis", V, Fa, T.schnee("eis", .50))


def heizwerk(x, y, ms, s=1.0):
    """Kraftwerk am anderen Ufer: Blöcke, drei Schornsteine mit Warnlicht (Umriss am Horizont)."""
    be = T.putz("werk", .13, .15)
    kisten("bloecke", np.r_[K_(x, y, 16 * s, 40 * s, 24 * s, 32 * s), K_(x - 34 * s, y, 10 * s, 26 * s, 24 * s, 20 * s), K_(x + 32 * s, y + 4, 12 * s, 22 * s, 20 * s, 24 * s)], be)
    for j, q in enumerate((-22, 0, 22)):
        staebe("schlot", [(x + q * s, y + 8, 0)], [(x + q * s, y + 8, 96 * s)], 4.2 * s, be, 24, 3.0 * s)
        kugeln("schlotlicht", [(x + q * s, y + 8 - 3.2 * s, 95 * s)], .8 * s, T.leucht("schlotlicht", 14, am_netz=False))
    PUNKTE["schlot"] = (x, y + 8, 97 * s)


def bruecke_bau(winter=True):
    B.leer(); nacht(80, .05, .30, .85, 11.3 if winter else 14.9, .15)
    ms = T.schnee() if winter else None
    if not winter:                                                                           # Oktober: nasse Wiese, Laub statt Schnee
        k = B.Knoten("schnee", .35); n1, n2 = k.rauschen(.8, 9, lokal=False), k.rauschen(16, 6, lokal=False)
        k.l.new(k.grau(k.re("MULTIPLY", k.bereich(n1, .3, .7, .5, 1.4), k.bereich(n2, .35, .65, .02, .15))), k.b.inputs["Base Color"]); k.setze("Roughness", .85); k.beule(n2, 1.0, .09); ms = k.m
    kanal(ms, winter)
    be = T.putz("beton", .22, .5)
    kisten("widerlager", np.r_[K_(-1.6, 5.6, .1, 5.2, 3.2, 2.6, -.18), K_(4.6, 37.2, .1, 5.2, 3.2, 2.6, -.18)], be, fase=.04)
    p, n = kabelbruecke((-1.45, 6.4, 1.55), (4.55, 36.6, 1.55), schneeig=winter)
    if winter:
        T.haube(-4.1, 1.0, 4.2, 7.2, 1.38, .16, ms, 4, 26, -.18)
    # Kabel kommen aus dem Boden
    ka = B.mat("kabel_b", .02, .4); r = np.random.default_rng(9)
    for j in range(6):
        s = -1.05 + .42 * j
        T.schlauch("bogen", [(-3.3 + s * 1.5, -7.5, .28), (-3.0 + s * 1.4, -4.2, .30), (-2.75 + s * 1.25, -1.0, .42), (-2.3 + s * 1.1, 2.0, .95), (-1.95 + s, 3.9, 1.62), (-1.62 + s, 5.6, 1.80)], .105, ka, 60, 12)
    # Zaun, Schild, Bäume, Brücke mit Geländer im Hintergrund
    st = B.mat("zaunstahl", .16, .45, .6); xs = np.arange(-9.5, -4.6, .9)
    staebe("zaunpfosten", np.c_[xs, 3.0 + 0 * xs, 0 * xs], np.c_[xs, 3.0 + 0 * xs, 0 * xs + 2.1], .03, st)
    g = []; h_ = []
    for q in np.arange(-9.5, -5.0, .16): g += [(q, 3.0, .15), (q, 3.0, 2.0)]; h_ += [(min(-5.0, q + 1.85), 3.0, .15 + min(1.85, -5.0 - q)), (min(-5.0, q + 1.85), 3.0, 2.0 - min(1.85, -5.0 - q))]
    staebe("maschen", g, h_, .008, st, 4)
    heizwerk(26, 235, ms, 1.0)
    for j, (x_, y_, h) in enumerate([(-8.5, 7.5, 9), (-12, 6, 11), (9, 7, 10), (12.5, 5, 9), (-6, 38, 10), (-12, 40, 12), (-18, 39, 11), (10, 40, 11), (15, 41, 12), (21, 39, 10), (0, 44, 9), (-25, 42, 12), (28, 43, 12), (4.5, 48, 10)]):
        T.baum(x_, y_, h, j)
    la = B.mat("mast3", .08, .5, .5)
    return ms


def feuerlicht(orte, watt):
    """Lichter eines Feuers; hängen am „Netz“: Zustand an = Feuer hell, aus = Feuer dunkel (video.py mischt beide zum Flackern)."""
    for (x, y, z), w in zip(orte, watt):
        T.schalte(B.lampe((x, y, z), None, w, .45, art="POINT"), w, w * .16)


def bruecke():
    """Die Kabelbrücke im Schnee, vorn brennt das Kabelbündel (Flammen und Rauch zeichnet video.py)."""
    bruecke_bau(True)
    feuerlicht([(-1.2, 7.6, 2.4), (-.7, 9.6, 2.7), (-1.6, 6.0, 3.6)], [2600, 1700, 1500])
    PUNKTE.update(feuer=(-1.15, 7.8, 1.75), feuer2=(-.70, 10.0, 1.8), oben=(-1.15, 7.8, 5.5), wasser=(2, 18, -1.5), bruecke=(1.6, 22, 2.6))
    B.kamera((-5.9, -2.6, 2.55), (1.2, 17, 2.55), 25)


def bruecke_herbst():
    """Oktober 2026: wieder brennt es unter einer Kabelbrücke, diesmal ohne Schnee."""
    bruecke_bau(False)
    feuerlicht([(-.6, 9.6, .4), (-.2, 11.4, .8), (-1.4, 8.2, 1.4)], [2400, 1500, 900])
    PUNKTE.update(feuer=(-.55, 9.4, -.6), feuer2=(-.10, 11.6, -.9), oben=(-.5, 9.4, 4.5), wasser=(2, 18, -1.5), bruecke=(1.6, 22, 2.6))
    B.kamera((-7.4, -1.2, 1.35), (1.4, 15, 1.75), 27)


ALLE = "stadt strasse kreuzung bruecke bruecke_herbst".split()


def ort_und_tiefe(pfad, b=540, h=960, fern=3000.0):
    """Strahl durch jeden Bildpunkt: Weltort (h,b,3) und Tiefe entlang der Blickachse."""
    from mathutils.bvhtree import BVHTree
    dg = bpy.context.evaluated_depsgraph_get()
    V, F, k = [], [], 0
    for q in dg.object_instances:
        o = q.object
        if o.type != "MESH":
            continue
        me = o.data
        me.calc_loop_triangles()
        v = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get("co", v)
        M = np.array(q.matrix_world)
        v = v.reshape(-1, 3) @ M[:3, :3].T + M[:3, 3]
        t = np.empty(len(me.loop_triangles) * 3, np.int32); me.loop_triangles.foreach_get("vertices", t)
        V.append(v); F.append(t.reshape(-1, 3) + k); k += len(v)
    bvh = BVHTree.FromPolygons(np.concatenate(V).tolist(), np.concatenate(F).tolist(), all_triangles=True)
    cam = bpy.context.scene.camera
    M, O = np.array(cam.matrix_world.to_3x3()), cam.matrix_world.translation
    s = cam.data.sensor_height / cam.data.lens / 2
    ys = (0.5 - (np.arange(h) + .5) / h) * 2 * s
    xs = ((np.arange(b) + .5) / b - .5) * 2 * s * b / h
    laenge = np.sqrt(xs[None] ** 2 + ys[:, None] ** 2 + 1)
    D_ = np.stack([np.broadcast_to(xs[None], (h, b)), np.broadcast_to(ys[:, None], (h, b)), np.full((h, b), -1.0)], -1) @ M.T
    weit = fern * laenge; ort = np.array(O) + D_ * fern
    for j in range(h):
        for i in range(b):
            hit = bvh.ray_cast(O, D_[j, i])
            if hit[0] is not None:
                weit[j, i] = hit[3]; ort[j, i] = hit[0]
    np.save(pfad + ".npy", (weit / laenge).astype(np.float32)); np.save(pfad + "_ort.npy", ort.astype(np.float32))


if __name__ == "__main__":
    namen = ALLE if sys.argv[1] == "alle" else sys.argv[1].split(",")
    b, h, n = (int(q) for q in sys.argv[2:5]) if len(sys.argv) > 4 else (1080, 1920, 24)
    ordner = sys.argv[5] if len(sys.argv) > 5 else os.path.join(B.HERE, "bild")
    os.makedirs(ordner, exist_ok=True)
    for name in namen:
        t = time.time(); PUNKTE.clear(); T.STROM.clear(); T._BAUM.clear()
        try:
            globals()[name]()
            t1 = time.time()
            r_ = bpy.context.scene.render
            r_.resolution_x, r_.resolution_y, r_.resolution_percentage = b, h, 100
            bpy.context.view_layer.update()
            json.dump({k: B.punkt2d(p) for k, p in PUNKTE.items()}, open(f"{ordner}/{name}.json", "w"))
            if os.environ.get("NUR_PUNKTE"):
                print(name, "Punkte", flush=True); continue
            fa = int(os.environ.get("THREADS", 0))
            if os.environ.get("ZUSTAND", "an") != "aus":
                T.zustand(True); B.rendern(f"{ordner}/{name}.png", b, h, n, fa)
            if name in ZWEI and os.environ.get("ZUSTAND") != "nur_an":
                T.zustand(False); B.rendern(f"{ordner}/{name}_aus.png", b, h, n, fa)
            t2 = time.time()
            if not os.environ.get("OHNE_TIEFE"):
                ort_und_tiefe(f"{ordner}/{name}")
            print(name, f"bauen {t1 - t:.1f} s, rechnen {t2 - t1:.1f} s, tiefe {time.time() - t2:.1f} s", flush=True)
        except Exception as e:
            import traceback; traceback.print_exc(); print("FEHLER", name, e, flush=True)
