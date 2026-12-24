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
ZWEI = set("stadt strasse kreuzung zimmer markt klinik karte bruecke bruecke_herbst block laeden".split())      # Szenen mit zwei Zuständen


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
    for j, y_ in enumerate((7.6, 26, 45, 66, 88)):
        if laternen: gaslaterne(-4.15, y_, licht=190 if j < 4 else 0)
    for j, y_ in enumerate((14.5, 35, 56, 77)):
        if laternen: gaslaterne(4.15, y_, licht=190 if j < 3 else 0)
    for j, (x, y_) in enumerate([(4.3, 11.8), (-4.4, 21), (4.4, 27.5), (-4.4, 36), (4.4, 41), (-4.4, 52), (4.4, 60), (-8.2, 12), (8.4, 17), (-8, 30), (8.3, 38)]):
        T.baum(x, y_, r.uniform(7.5, 10.5), j)
    PUNKTE.update(laterne=(-4.15, 7.6, 4.4), haus=(-10.2, 14, 4), ende=(0, 90, 2))


def strasse():
    """Wohnstraße im Schnee, kurz nach sechs: Laternen und Fenster leuchten, dann nichts mehr."""
    B.leer(); nacht(90, .045, .22, .8, 5.2, .13); strassenzug()
    B.kamera((-.9, -4.4, 1.35), (-.55, 20, 4.3), 28)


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
        k.l.new(k.grau(k.re("MULTIPLY", k.bereich(n1, .3, .7, .5, 1.4), k.bereich(n2, .35, .65, .05, .34))), k.b.inputs["Base Color"]); k.setze("Roughness", .85); k.beule(n2, 1.0, .09); ms = k.m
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
    feuerlicht([(-.6, 9.6, .4), (-.2, 11.4, .8), (-1.4, 8.2, 1.4)], [5200, 3200, 2600])
    PUNKTE.update(feuer=(-.55, 9.4, -.6), feuer2=(-.10, 11.6, -.9), oben=(-.5, 9.4, 4.5), wasser=(2, 18, -1.5), bruecke=(1.6, 22, 2.6))
    B.kamera((-7.4, -1.2, 1.35), (1.4, 15, 1.75), 27)


# ================================================================== 5. Wohnzimmer: Lampe aus, nur Kerzen
def zimmer():
    """Wohnzimmer am Abend. Mit Strom: Stehlampe, Fernseher, Lichter gegenüber. Ohne: drei Kerzen, Wolldecke, Eis am Fenster."""
    B.leer(); nacht(90, .06, .3, .8, 7.7, .9, 78, 27); ms = T.schnee()
    wa = T.raufaser("tapete", .30, 55); we = B.mat("weiss", .60, .45)
    B.netz("boden", [(-3.4, -1, 0), (3.4, -1, 0), (3.4, 5, 0), (-3.4, 5, 0)], [(0, 1, 2, 3)], T.dielen("dielen", .15, .16))
    F = [K_(-2.45, 5.1, 1.35, 1.9, .2, 2.7), K_(2.35, 5.1, 1.35, 2.1, .2, 2.7), K_(-.10, 5.1, .42, 2.8, .2, .84), K_(-.10, 5.1, 2.55, 2.8, .2, .30), K_(-3.45, 2, 1.35, .1, 6.2, 2.7), K_(3.45, 2, 1.35, .1, 6.2, 2.7)]
    kisten("wand", F, wa); B.netz("decke", [(-3.4, -1, 2.7), (3.4, -1, 2.7), (3.4, 5, 2.7), (-3.4, 5, 2.7)], [(3, 2, 1, 0)], B.mat("zimmerdecke", .5, .9))
    kisten("leiste", [K_(0, 4.985, .05, 6.8, .03, .10), K_(-3.385, 2, .05, .03, 6, .10), K_(3.385, 2, .05, .03, 6, .10)], we)
    x0, x1, z0, z1 = -1.5, 1.3, .84, 2.40                                               # Fenster mit Rahmen, Sprossen, Frost
    kisten("rahmen", [K_((x0 + x1) / 2, 5.04, z, x1 - x0, .09, .075) for z in (z0 + .03, z1 - .03)] + [K_(x, 5.04, (z0 + z1) / 2, .075, .09, z1 - z0) for x in (x0 + .03, x1 - .03, -.10)] + [K_((x0 + x1) / 2, 5.04, 1.92, x1 - x0, .07, .05)], we, fase=.01)
    kisten("scheibe", [K_((x0 - .10) / 2, 5.05, (z0 + z1) / 2, 1.36, .01, z1 - z0), K_((x1 - .10) / 2, 5.05, (z0 + z1) / 2, 1.36, .01, z1 - z0)], T.frost("frost", .05))
    kisten("fensterbank", K_(-.1, 4.92, .80, 2.95, .32, .045), we, fase=.01); T.haube(-1.5, 1.3, 5.16, 5.36, .84, .10, ms)
    H = T.Fassaden(12); hw = T.putz("hauswand", .30, .8)                                    # Häuser gegenüber
    for (a, b, y, e, n) in ((-13, -3.5, 21, 4, 5), (-1.5, 9.5, 23, 4, 6)):
        z = H.wand((a, y), (b, y), -4.2, e, 3.1, n); H.dach(a, b, y, y + 9, z, 3.6, quer=True)
    H.bauen(hw, 2.6, .8, .10); T.gelaende(-40, 40, 6, 40, ms, .3, 60, 3, z=-4.2); T.baum(2.2, 12, 10, 1, z=-4.2); T.baum(-5.4, 13, 9, 2, z=-4.2)
    vs = T.stoff("vorhang", .26, 90); T.vorhang(-2.25, -1.35, 4.86, .06, 2.5, vs, 8, .05, 1); T.vorhang(1.15, 2.1, 4.86, .06, 2.5, vs, 8, .05, 2)
    staebe("stange", [(-2.4, 4.86, 2.53)], [(2.25, 4.86, 2.53)], .016, B.mat("messing", .35, .3, .8))
    # Heizkörper unter dem Fenster
    kisten("heizung", [K_(np.arange(-1.15, .96, .062), 4.88, .44, .050, .09, .54), K_(-.1, 4.88, .72, 2.16, .10, .03), K_(-.1, 4.88, .16, 2.16, .10, .03)], we, fase=.008)
    # Sofa links, schräg zum Tisch, mit Decke und Kissen
    so = T.stoff("sofa", .17, 160)
    kisten("sofa", [K_(-2.35, 2.75, .25, .95, 2.1, .26), K_(-2.30, 2.25, .46, .88, .98, .18), K_(-2.30, 3.27, .46, .88, .98, .18), K_(-2.80, 2.75, .62, .24, 2.1, .60), K_(-2.38, 1.62, .42, .98, .22, .56), K_(-2.38, 3.88, .42, .98, .22, .56)], so, fase=.055)
    T.decke(-2.75, -1.80, 2.0, 3.1, .54, T.stoff("wolldecke", .40, 60), lambda u, v: .10 * np.exp(-((v - .5) / .35) ** 2) - .42 * np.clip((u - .84) / .16, 0, 1) ** 1.6, 4)
    ki = T.stoff("kissen", .46, 130)
    for (x, y, z, w) in ((-2.55, 2.05, .74, .3), (-2.52, 3.55, .74, -.35)):
        o = kisten("kissen", K_(0, 0, 0, .14, .46, .44), ki, fase=.06); o.location, o.rotation_euler = (x, y, z), (0, .32, w)
    # Couchtisch mit Kerzen, Tasse, Handy, Streichhölzern
    ho = T.holz("tisch", .20, (1, 7, 7))
    kisten("tisch", [K_(-.25, 2.05, .435, 1.35, .75, .045)] + [K_(x, y, .21, .055, .055, .42) for x in (-.86, .36) for y in (1.74, 2.36)] + [K_(-.25, 2.05, .16, 1.22, .62, .025)], ho, fase=.008)
    for x, y, h, r, w, g in ((-.45, 2.10, .16, .036, 15, False), (-.24, 2.22, .10, .040, 13, True), (-.62, 2.26, .08, .040, 11, True), (.02, 1.95, .055, .030, 6.0, False)): T.kerze(x, y, .458, h, r, w, g)
    te = B.mat("tasse", .62, .25); T.drehkoerper("tasse", .14, 2.20, [(0, .030), (.004, .036), (.09, .041), (.092, .038), (.012, .033)], te, 30, 40, (True, True), .458); T.schlauch("henkel", [(.178, 2.20, .53), (.215, 2.20, .525), (.212, 2.20, .485), (.176, 2.20, .478)], .0065, te, 24, 8)
    kisten("buecher", [K_(.24, 1.90, .472, .24, .17, .028, .3), K_(.235, 1.905, .497, .22, .155, .022, .15)], T.putz("umschlag", .22, .3), fase=.002)
    schwarz = B.mat("schwarz", .012, .10, spiegel=.7); T.platte("handy", .072, .150, .012, .008, schwarz, Matrix.Translation((-.10, 1.84, .458)) @ Matrix.Rotation(.5, 4, "Z"), .001)
    # Stehlampe rechts, Fernseher auf der Kommode, Regal, Bilder, Teppich
    me = B.mat("lampenfuss", .05, .35, .6); T.drehkoerper("fuss", 2.55, 4.25, [(0, .15), (.02, .15), (.03, .014), (1.42, .012)], me)
    sc = T.leucht("schirm", 3.2, h=.7); T.drehkoerper("schirm", 2.55, 4.25, [(1.38, .23), (1.70, .16)], sc, 40, 40, (False, False)); T.schalte(B.lampe((2.55, 4.25, 1.52), None, 85, .10, art="POINT"), 85, 0); T.schalte(B.lampe((0, 1.4, 2.62), (0, 1.8, 0), 60, .5), 60, 0)
    kisten("kommode", [K_(2.78, 2.55, .26, .50, 1.7, .44)], T.holz("kommode", .10), fase=.01); kisten("griffe", K_(2.52, np.array([2.0, 2.55, 3.1]), .30, .02, .16, .015), me)
    kisten("fernseher", [K_(2.86, 2.55, .92, .035, 1.25, .72)], schwarz, fase=.006); kisten("fernsehfuss", K_(2.84, 2.55, .52, .16, .40, .07), schwarz)
    tv = B.Knoten("tvbild", .4); ne = T.wert(tv); T.schalte(ne, 1.0, 0.0); n = tv.rauschen(1.7, 3, lokal=False); tv.b.inputs["Base Color"].default_value = (.006, .006, .006, 1); tv.b.inputs["Emission Color"].default_value = (1, 1, 1, 1); tv.setze("Roughness", .08); tv.setze("Emission Strength", tv.re("MULTIPLY", ne, tv.bereich(n, .35, .65, .25, 2.6)))
    kisten("bildflaeche", K_(2.840, 2.55, .93, .006, 1.20, .66), tv.m); T.schalte(B.lampe((2.78, 2.55, .92), (0, 2.4, .5), 14, 1.1, .6), 14, 0)
    r = np.random.default_rng(3); L, h = [], []                                             # Bücherregal links hinten
    kisten("regal", [K_(-3.22, 4.30, 1.0, .32, .04, 2.0), K_(-3.22, 4.92, 1.0, .32, .04, 2.0)] + [K_(-3.22, 4.61, z, .32, .62, .03) for z in (.05, .42, .79, 1.16, 1.53, 1.98)], ho)
    for z in (.065, .435, .805, 1.175, 1.545):
        y = 4.34
        while y < 4.86: b_ = r.uniform(.018, .045); hh = r.uniform(.20, .31); L.append(K_(-3.19, y + b_ / 2, z + hh / 2, .20, b_ * .93, hh)); y += b_
    kisten("buecherreihe", L, T.putz("ruecken", .24, .2))
    kisten("bilder", [K_(-3.385, 2.1, 1.62, .03, .55, .42), K_(-3.385, 2.95, 1.66, .03, .40, .52), K_(3.385, 1.35, 1.6, .03, .5, .65)], me); kisten("motive", [K_(-3.366, 2.1, 1.62, .006, .46, .33), K_(-3.366, 2.95, 1.66, .006, .31, .43), K_(3.366, 1.35, 1.6, .006, .41, .56)], T.putz("motiv", .5, 2.0))
    tep = T.stoff("teppich", .22, 70); u, v = np.meshgrid(np.linspace(-1.5, 1.35, 50), np.linspace(1.0, 3.2, 50)); T.tuch("teppich", u, v, .014 + .006 * T.rausch2(50, 50, 9, 2), tep)
    bl = T.leucht("lichterkette", 9)                                                         # Lichterkette am Fenster geht mit aus
    kt = [(x0 + (x1 - x0) * q, 4.98, z1 - .06 - .13 * abs(math.sin(q * 3 * math.pi))) for q in np.linspace(0, 1, 34)]; kugeln("kette", kt, .013, bl, stufen=(8, 5)); T.schlauch("kettenkabel", kt[::3] + [kt[-1]], .003, schwarz, 90, 5)
    PUNKTE.update(kerze=(-.45, 2.10, .66), lampe=(2.55, 4.25, 1.55), fenster=(-.1, 5, 1.6), tv=(2.8, 2.55, .92), tisch=(-.25, 2.05, .46))
    B.kamera((.30, .42, 1.02), (-.20, 4, 1.02), 24)


# ================================================================== 6. Heizung, eiskalt
def heizkoerper():
    """Kalter Heizkörper unter einem vereisten Fenster, Thermostat im Vordergrund. Licht: Taschenlampe und Mond."""
    B.leer(); nacht(90, .10, .25, .8, 2.7, .5, 70, 26); ms = T.schnee()
    wa = T.raufaser("tapete", .34, 62); we = B.Knoten("lack", .5); n = we.rauschen(3, 8, lokal=False); we.l.new(we.grau(we.bereich(n, .3, .7, .50, .66)), we.b.inputs["Base Color"]); we.setze("Roughness", .26); we.beule(we.rauschen(40, 4, lokal=False), .05, .002)
    kisten("wand", [K_(0, .16, .55, 5, .2, 1.1), K_(-1.75, .16, 1.75, 1.5, .2, 1.3), K_(1.95, .16, 1.75, 1.5, .2, 1.3)], wa)
    kisten("bank", K_(.1, -.02, 1.115, 2.5, .34, .045), we.m, fase=.012)
    x0, x1, z0, z1 = -1.0, 1.2, 1.14, 2.4
    kisten("rahmen", [K_(.1, .13, z, 2.2, .09, .08) for z in (z0 + .04, z1)] + [K_(x, .122, 1.77, .08, .09, 1.3) for x in (x0 + .04, .1, x1 - .04)], we.m, fase=.01)
    kisten("scheibe", [K_(-.45, .14, 1.77, 1.06, .01, 1.22), K_(.65, .14, 1.77, 1.06, .01, 1.22)], T.frost("frost", .22)); T.haube(x0, x1, .24, .42, 1.12, .16, ms)
    B.netz("draussen", [(-6, 4, -1), (6, 4, -1), (6, 4, 6), (-6, 4, 6)], [(0, 1, 2, 3)], T.leucht("draussen", .055, am_netz=False)); T.baum(-.9, 2.6, 4.6, 1, z=-.8); T.baum(1.4, 3.0, 5.2, 2, z=-1)
    kisten("koerper", [K_(np.arange(-.98, .80, .0405), -.075, .57, .034, .018, .60), K_(-.10, -.055, .57, 1.80, .02, .62), K_(-.10, .02, .57, 1.80, .02, .62)], we.m, fase=.007)
    kisten("gitter", [K_(np.arange(-.97, .80, .024), -.018, .888, .010, .078, .012), K_(-.10, -.062, .886, 1.80, .012, .026), K_(-.10, .026, .886, 1.80, .012, .026), K_(-1.0, -.018, .57, .012, .10, .64), K_(.80, -.018, .57, .012, .10, .64)], we.m, fase=.003)
    ch = B.mat("chrom", .55, .16, .95); staebe("rohre", [(.90, -.02, 0), (.90, -.02, .34), (.90, -.02, .82), (.86, -.02, .82)], [(.90, -.02, .30), (.80, -.02, .34), (.80, -.02, .82), (.95, -.02, .82)], .011, ch, 14); kugeln('bogen', [(.90, -.02, .34), (.90, -.02, .30), (.90, -.02, .82)], .0125, ch); kisten('verschraubung', [K_(.885, -.02, .34, .03, .034, .034), K_(.90, -.02, .285, .032, .032, .03), K_(.835, -.02, .82, .028, .034, .034)], ch, fase=.004)
    drehk = lambda prof, m, k=48, w=35: B.ringe("ventil", [np.c_[np.full(k, .93 + a), -.02 + r * np.cos(q := np.linspace(0, 2 * np.pi, k, endpoint=False)), .82 + r * np.sin(q)] for a, r in prof], m, winkel=w)
    drehk([(-.02, .017), (.012, .017), (.014, .022), (.034, .022), (.036, .018)], ch)
    kn = B.mat("griff", .58, .38); drehk([(.036, .0235), (.050, .0265), (.052, .0265)], kn); drehk([(.108, .0265), (.118, .025), (.124, .019), (.125, .001)], kn)
    q = np.linspace(0, 2 * np.pi, 97); r_ = .0262 + .0010 * (np.cos(q * 24) > 0)              # geriffelter Griff
    B.ringe("rillen", [np.c_[np.full(96, .93 + a), -.02 + (r_ * f_)[:-1] * np.cos(q[:-1]), .82 + (r_ * f_)[:-1] * np.sin(q[:-1])] for a, f_ in ((.074, 1.0), (.076, 1.03), (.106, 1.03), (.108, 1.0))], kn, winkel=20)
    sk = T.bildmat("skala", TAFEL + "/thermostat.png", rauh=.4)
    uu, vv = np.meshgrid(np.linspace(0, 1, 65), [0, 1]); a = uu * 2 * np.pi - .32; P_ = np.stack([.93 + .052 + .022 * vv, -.02 - .0268 * np.cos(a), .82 + .0268 * np.sin(a)], -1)
    i = np.arange(130).reshape(2, 65); f = np.stack([i[0, :-1], i[0, 1:], i[1, 1:], i[1, :-1]], -1); o = B.netz("skala", P_.reshape(-1, 3), f, sk, True); uv = o.data.uv_layers.new(name="uv"); w = np.stack([1 - vv * 0 - uu, vv], -1).reshape(-1, 2)[f.reshape(-1)]; uv.data.foreach_set("uv", w.astype(np.float32).ravel())
    # auf der Bank: Kerze, Tasse, Handschuhe; am Heizkörper hängt ein Handtuch
    T.kerze(.44, -.05, 1.138, .11, .034, 5.0, True); te = B.mat("tasse", .62, .25); T.drehkoerper("tasse", .64, -.06, [(0, .030), (.004, .036), (.09, .041), (.092, .038), (.012, .033)], te, 30, 40, (True, True), 1.138); T.schlauch("henkel", [(.678, -.06, 1.21), (.715, -.06, 1.205), (.712, -.06, 1.165), (.676, -.06, 1.158)], .0065, te, 24, 8)
    tu = T.stoff("handtuch", .34, 330); u, v = np.meshgrid(np.linspace(-.74, -.36, 60), np.linspace(0, 1, 70)); fa = .008 * np.sin((u + .74) / .38 * 21 + 2 * v)
    T.tuch("handtuch", u, np.where(v < .12, .02 - .115 * (v / .12), -.098) + fa * np.clip(v * 3, 0, 1), np.where(v < .12, .906 + .006 * np.sin(v / .12 * np.pi), .906 - (v - .12) / .88 * .47) , tu)
    T.dielen(); B.netz("boden", [(-4, -4, 0), (4, -4, 0), (4, .1, 0), (-4, .1, 0)], [(0, 1, 2, 3)], T.dielen("dielen2", .14, .15, "x")); kisten("sockel", K_(0, .05, .06, 5, .02, .12), we.m)
    B.lampe((1.9, -2.3, 1.75), (.80, 0, .80), 46, .035, art="SPOT", winkel=30, weich=.55); B.lampe((-1.6, -1.8, 1.9), (-.2, 0, .8), 5, 1.2)
    PUNKTE.update(knopf=(1.0, -.05, .82), kerze=(.44, -.05, 1.3))
    B.kamera((1.36, -.80, 1.13), (.84, .02, .90), 37)


# ================================================================== 7. Handy, 20 Prozent (1 Einheit = 10 cm)
def handy():
    """Handy auf dem Holztisch, kein Netz, 20 Prozent; Kerze daneben, Ladekabel ohne Strom."""
    B.leer(); himmel(90, 20, .012, 0, .02, scheibe=0)
    B.netz("tisch", [(-14, -10, 0), (14, -10, 0), (14, 18, 0), (-14, 18, 0)], [(0, 1, 2, 3)], T.dielen("tischplatte", .11, 1.7, "x"))
    geh = B.mat("gehaeuse", .03, .28, .5, spiegel=.6); M = Matrix.Translation((0, 0, .02)) @ Matrix.Rotation(-.14, 4, "Z")
    T.platte("handy", .78, 1.62, .115, .085, geh, M, .012)
    bi = T.bildmat("schirm", TAFEL + "/telefon.png", 1.9, .06, am_netz=False)
    P_ = T.rund_rechteck(.735, 1.575, .095, 48); o = B.netz("schirm", [M @ Vector((x, y, .0865)) for x, y in P_], [tuple(range(48))], bi); uv = o.data.uv_layers.new(name="uv")
    for l in o.data.loops: uv.data[l.index].uv = (P_[l.vertex_index][0] / .735 + .5, P_[l.vertex_index][1] / 1.575 + .5)
    kisten("tasten", [K_(.394, .30, .05, .012, .20, .03), K_(-.394, .38, .05, .012, .12, .03), K_(-.394, .20, .05, .012, .12, .03)], geh).matrix_world = M
    T.kerze(-1.18, 1.35, 0, 1.0, .33, 190, False, 10); T.kerze(1.55, 2.6, 0, .55, .36, 150, True, 10); T.drehkoerper("teller", -1.18, 1.35, [(0, .42), (.02, .56), (.06, .60), (.05, .55), (.02, .40)], B.mat("teller", .5, .3), 48)
    ka = B.mat("kabel", .50, .5); T.schlauch("ladekabel", [(.30, -1.42, .05), (.42, -1.9, .05), (1.25, -1.75, .05), (1.62, -.75, .05), (1.30, .25, .05), (1.75, 1.15, .05), (2.6, 1.7, .05)], .030, ka, 120, 10)
    kisten("stecker", K_(.255, -1.27, .06, .12, .26, .07, .28), ka, fase=.02); kisten("kontakt", K_(.215, -1.115, .06, .085, .09, .03, .28), B.mat("kontakt", .5, .25, .9), fase=.008)
    st = T.holz("streichholz", .5, (9, 1, 9)); r = np.random.default_rng(2)
    for j in range(5):
        x, y, w = -1.05 + r.uniform(-.25, .25), -.75 + r.uniform(-.3, .3), r.uniform(-.7, .7); kisten("holz", K_(x, y, .022, .045, .46, .04, w), st); kugeln("kopf", [(x - .235 * math.sin(w), y + .235 * math.cos(w), .03)], .035, B.mat("zuendkopf", .05, .8))
    kisten("schachtel", K_(-1.42, -.05, .08, .38, .56, .15, .35), T.putz("schachtel", .30, .4), fase=.01)
    te = B.mat("tasse", .55, .22); T.drehkoerper("tasse", 1.38, .95, [(0, .30), (.04, .36), (.90, .41), (.92, .38), (.12, .33)], te, 48, 40)
    B.lampe((-3.5, -2.5, 4.5), (0, 0, 0), 60, 2.5); B.lampe((0, 0, 2.2), (0, 1.6, 0), 10, .7)
    PUNKTE.update(schirm=(0, .1, .1), oben=(.1, .75, .1), akku=(-.05, -.12, .1))
    B.kamera((.10, -2.62, 3.05), (.06, .10, .02), 38, blende=None)


# ================================================================== 8. Steckdose (1 Einheit = 10 cm)
def dose(x, z, m, dunkel, metall, k=48):
    """Eine Schutzkontakt-Steckdose: Topf mit zwei Löchern und Schutzklammern, davor der Rahmen mit rundem Ausschnitt."""
    a = np.linspace(0, 2 * np.pi, k, endpoint=False); ring = lambda r, y: np.c_[x + r * np.cos(a), np.full(k, y), z + r * np.sin(a)]
    P_ = T.rund_rechteck(.78, .78, .06, k); P_ = np.roll(P_, 0, 0)
    B.ringe("rahmen", [np.c_[x + P_[:, 0], np.full(k, 0.0), z + P_[:, 1]], np.c_[x + P_[:, 0], np.full(k, -.155), z + P_[:, 1]], np.c_[x + P_[:, 0] * .965, np.full(k, -.175), z + P_[:, 1] * .965], ring(.232, -.175), ring(.222, -.165), ring(.215, -.012), ring(.001, -.010)][::-1], m, (False, False), winkel=28)
    for s in (-1, 1):
        B.ringe("loch", [np.c_[x + s * .095 + r * np.cos(a[::2]), np.full(k // 2, y), z + r * np.sin(a[::2])] for r, y in ((.032, -.0155), (.001, -.016))][::-1], dunkel, (False, False))
        kisten("klammer", [K_(x, -.075, z + s * .203, .075, .11, .012)], metall, fase=.004)


def steckdose():
    """Dreifachdose auf Raufaser, unten steckt das Ladegerät. Alles tot, nur eine Taschenlampe."""
    B.leer(); himmel(90, 20, .010, 0, .02, scheibe=0)
    B.netz("wand", [(-14, 0, -4), (14, 0, -4), (14, 0, 14), (-14, 0, 14)], [(0, 1, 2, 3)], T.raufaser("tapete", .36, 7.0))
    pl = B.mat("kunststoff", .66, .30); du = B.mat("loch", .004, .9); me = B.mat("klammer", .55, .22, .95)
    for z in (1.0, 1.80, 2.60): dose(0, z, pl, du, me)
    kisten("fussleiste", K_(0, -.07, -2.4, 28, .14, .9), B.mat("leiste", .50, .4), fase=.03); B.netz("boden", [(-14, -14, -2.85), (14, -14, -2.85), (14, 0, -2.85), (-14, 0, -2.85)], [(0, 1, 2, 3)], T.dielen("dielen", .14, 1.5, "x"))
    lg = B.mat("ladegeraet", .045, .32); kisten("netzteil", K_(0, -.44, 1.02, .46, .50, .56), lg, fase=.06); kisten("sockel", K_(0, -.185, 1.0, .40, .05, .40), lg, fase=.02); kisten("buchse", K_(0, -.44, .735, .13, .07, .02), me)
    ka = B.mat("kabel", .06, .45); T.schlauch("kabel", [(0, -.44, .74), (.02, -.45, .45), (.25, -.45, -.2), (.95, -.55, -.95), (1.6, -.9, -2.0), (1.9, -1.9, -2.78), (.9, -2.9, -2.80), (-.8, -2.8, -2.80), (-2.0, -3.6, -2.80)], .034, ka, 140, 10)
    # Mehrfachsteckdose am Boden, Lichtschalter weiter oben, tote Kontrollleuchte
    kisten("leiste", K_(-1.55, -1.25, -2.62, 2.7, .58, .42, .08), pl, fase=.05)
    for j in range(3): T.drehkoerper("topf", -2.35 + .62 * j, -1.31 + .05 * j, [(0, .235), (.012, .235), (.013, .215), (-.10, .205), (-.101, .001)], du if j == 9 else B.mat("topf", .30, .4), 32, 30, (False, False), -2.405)
    kisten("wippe", K_(-.52, -1.17, -2.40, .26, .34, .05, .08), B.mat("wippe", .05, .3), fase=.01)
    kisten("schalter", [K_(0, -.05, 6.0, .78, .10, .78), K_(0, -.11, 6.0, .58, .04, .58)], pl, fase=.02)
    B.lampe((-3.6, -6.0, 3.8), (.05, 0, 1.62), 3400, .16, art="SPOT", winkel=27, weich=.6); B.lampe((3, -5, 3), (0, 0, 1), 26, 3)
    PUNKTE.update(dose=(0, 0, 1.8), stecker=(0, -.4, 1.0))
    B.kamera((1.75, -5.2, 2.75), (.02, 0, 1.52), 52)


# ================================================================== 9. Supermarkt
def leuchtreihe(x, ys, z, b, l_, staerke, name, an_auch_ohne=(), not_wert=.25, watt=0):
    """Deckenleuchten; mit Strom alle an, ohne Strom nur die Nummern in an_auch_ohne (Notlicht)."""
    for j, y in enumerate(ys):
        m = B.mat(f"{name}{j}", .8, .5, leuchten=staerke); e = m.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"]
        no = staerke * not_wert if j in an_auch_ohne else 0.0
        schalte(e, staerke, no); kisten("leuchte", K_(x, y, z, b, l_, .05), m)
        kisten("blende", [K_(x, y, z + .035, b + .08, l_ + .08, .04)], bpy.data.materials.get("blende") or B.mat("blende", .35, .5))
        if watt: schalte(B.lampe((x, y, z - .06), (x, y, 0), watt, b, l_), watt, watt * not_wert if j in an_auch_ohne else 0.0)


def markt():
    """Gang im Supermarkt: volle Regale, Einkaufswagen, Lichtreihen, die nacheinander ausgehen; das Notschild bleibt an."""
    B.leer(); bpy.context.scene.world.color = (0, 0, 0); r = np.random.default_rng(11); Y1 = 27.0
    B.netz("boden", [(-6, -4, 0), (6, -4, 0), (6, Y1, 0), (-6, Y1, 0)], [(0, 1, 2, 3)], T.fliesen("fliesen", .40, .6, .10))
    B.netz("decke", [(-6, -4, 3.6), (6, -4, 3.6), (6, Y1, 3.6), (-6, Y1, 3.6)], [(3, 2, 1, 0)], B.mat("decke", .16, .9))
    ra = B.mat("regal", .42, .4, .3); du = B.mat("rueckwand", .10, .7); L, H_, D = [], [], []
    boeden = (.16, .56, .96, 1.36, 1.76)
    for s in (-1, 1):
        kisten("rueck", K_(s * 1.98, Y1 / 2 - 1, 1.12, .03, Y1 + 2, 2.24), du)
        kisten("boeden", [K_(s * 1.72, Y1 / 2 - 1, z - .02, .50, Y1 + 2, .03) for z in boeden] + [K_(s * 1.72, y, 1.10, .50, .035, 2.2) for y in np.arange(-1.5, Y1, 1.33)] + [K_(s * 1.75, Y1 / 2 - 1, 2.24, .46, Y1 + 2, .04)], ra)
        pr = T.bildmat("preise", TAFEL + "/preise.png", rauh=.4)
        for z in boeden:
            for y in np.arange(-2, Y1, 4.0):
                e = [(s * 1.462, y, z - .06), (s * 1.462, y + 4, z - .06), (s * 1.462, y + 4, z + .005), (s * 1.462, y, z + .005)]
                T.tafel("preisleiste", e if s < 0 else [e[1], e[0], e[3], e[2]], pr)
        for z in boeden:
            y = -1.4
            while y < Y1 - .2:                                                              # Fächer: gleiche Ware nebeneinander
                art, b, h, n = r.choice(["kiste", "kiste", "dose", "flasche", "beutel"]), r.uniform(.07, .19), r.uniform(.14, .31), int(r.integers(3, 8)); hell = r.uniform(.05, .95)
                for j in range(n):
                    yy = y + b * (j + .5)
                    if r.random() < .10: continue
                    for t_ in range(2 if yy < 9 else 1):
                        x = s * (1.545 + .17 * t_ + r.uniform(-.008, .008))
                        if art in ("kiste", "beutel"): L.append(K_(x, yy, z + h / 2 * (.96 + .05 * r.random()), .15, b * .93, h, r.normal(0, .02 if art == "kiste" else .07))); H_.append(np.clip(hell + r.normal(0, .02), 0, 1))
                        else: D.append((x, yy, z, b * .46, h, art, hell))
                y += b * n + .012
    pk = B.Knoten("packung", .5); a = attr(pk, "hell"); lx, ly, lz = attr(pk, "lok", True); q = pk.re("FRACT", pk.re("MULTIPLY", a, 9.7))           # Verpackung: Streifen, Feld, Bild
    feld = pk.re("MULTIPLY", pk.bereich(pk.re("ABSOLUTE", pk.re("SUBTRACT", lz, .08)), .20, .21, 1, 0), pk.bereich(pk.re("ABSOLUTE", ly), .36, .37, 1, 0)); kreis = pk.bereich(pk.re("ADD", pk.re("POWER", ly, 2.0), pk.re("POWER", pk.re("ADD", lz, .30), 2.0)), .016, .018, 1, 0)
    g = pk.re("ADD", .10, pk.re("MULTIPLY", a, .55)); g = pk.re("ADD", pk.re("MULTIPLY", g, pk.re("SUBTRACT", 1.0, feld)), pk.re("MULTIPLY", feld, pk.bereich(q, 0, 1, .72, .10))); g = pk.re("ADD", pk.re("MULTIPLY", g, pk.re("SUBTRACT", 1.0, kreis)), pk.re("MULTIPLY", kreis, pk.bereich(q, 0, 1, .06, .75)))
    pk.l.new(pk.grau(g), pk.b.inputs["Base Color"]); pk.setze("Roughness", .35); kisten("ware", L, pk.m, np.array(H_), fase=0)
    D_ = np.array([(x, y, z, q_, h, hell) for x, y, z, q_, h, _, hell in D]); fl = np.array([w[5] == "flasche" for w in D])
    dm = B.Knoten("dose", .6); dm.l.new(dm.grau(dm.re("ADD", .06, dm.re("MULTIPLY", attr(dm, "hell"), .6))), dm.b.inputs["Base Color"]); dm.setze("Roughness", .22); dm.setze("Metallic", .3)
    c = D_[~fl]; staebe("dosen", c[:, :3], c[:, :3] + np.c_[0 * c[:, 0], 0 * c[:, 0], np.minimum(c[:, 4], .17)], c[:, 3], dm.m, 12)
    c = D_[fl]; staebe("flaschen", c[:, :3], c[:, :3] + np.c_[0 * c[:, 0], 0 * c[:, 0], c[:, 4] * .72], c[:, 3], dm.m, 12); staebe("hals", c[:, :3] + np.c_[0 * c[:, 0], 0 * c[:, 0], c[:, 4] * .72], c[:, :3] + np.c_[0 * c[:, 0], 0 * c[:, 0], c[:, 4]], c[:, 3], dm.m, 10, c[:, 3] * .35)
    # Kühlregal am Ende, Notausgang, Aktionsschilder ohne Marke
    k = T.leucht("kuehl", 2.2); kisten("kuehlregal", [K_(0, Y1 - .2, 1.2, 3.2, .3, 2.4)], du); kisten("kuehltuer", [K_(x, Y1 - .37, 1.25, .92, .03, 2.0) for x in (-1.02, 0, 1.02)], k); kisten("kuehlrahmen", [K_(x, Y1 - .40, 1.25, .07, .05, 2.1) for x in (-1.52, -.51, .51, 1.52)] + [K_(0, Y1 - .40, z, 3.1, .05, .06) for z in (.3, .75, 1.2, 1.65, 2.25)], ra)
    nb = T.bildmat("notschild", TAFEL + "/notausgang.png", 1.6, am_netz=False); T.tafel("notausgang", [(-.55, 9.0, 2.62), (.55, 9.0, 2.62), (.55, 9.0, 2.98), (-.55, 9.0, 2.98)], nb); kisten("notkasten", K_(0, 9.05, 2.80, 1.16, .08, .42), ra); staebe("kette", [(-.45, 9.05, 3.0), (.45, 9.05, 3.0)], [(-.45, 9.05, 3.6), (.45, 9.05, 3.6)], .008, ra)
    B.lampe((0, 8.8, 2.75), (0, 3, .2), 26, 1.0, .35)
    ys = np.arange(1.2, Y1 - 1, 2.35)
    for x in (-.95, .95): leuchtreihe(x, ys, 3.42, .22, 1.5, 9.0, f"roehre{x:.0f}", watt=17 if x < 0 else 17)
    # Einkaufswagen, quer stehen gelassen
    st = B.mat("draht", .60, .20, .95); a, b = [], []
    X = lambda u, v, w: ((-.30 + .06 * w) * (1 - 2 * u), .95 * v - .08 * w * (1 - v), .45 + .47 * w)                      # u quer, v längs, w hoch
    for q in np.linspace(0, 1, 13):
        for v in (0, 1): a.append(X(q, v, 0)); b.append(X(q, v, 1))
        a.append(X(q, 0, 0)); b.append(X(q, 1, 0))
    for q in np.linspace(0, 1, 19):
        for u in (0, 1): a.append(X(u, q, 0)); b.append(X(u, q, 1))
        a.append(X(0, q, 0)); b.append(X(1, q, 0))
    for q in np.linspace(0, 1, 6):
        for (u0, v0, u1, v1) in ((0, 0, 1, 0), (1, 0, 1, 1), (1, 1, 0, 1), (0, 1, 0, 0)): a.append(X(u0, v0, q)); b.append(X(u1, v1, q))
    o = [staebe("korb", a, b, .0034, st, 5), staebe("gestell", [(-.25, .0, .16), (.25, .0, .16), (-.25, .9, .16), (-.25, 0, .16), (.25, 0, .16), (-.27, .0, .16), (.27, 0, .16), (-.30, -.10, 1.0), (.30, -.10, 1.0)], [(-.25, .9, .16), (.25, .9, .16), (.25, .9, .16), (-.28, .06, .46), (.28, .06, .46), (-.36, -.10, 1.0), (.36, -.10, 1.0), (-.28, 0, .92), (.28, 0, .92)], .011, st, 8), staebe("griff", [(-.37, -.12, 1.0)], [(.37, -.12, 1.0)], .017, B.mat("griff", .05, .4), 12), kugeln("rollen", [(x, y, .062) for x in (-.24, .24) for y in (.04, .86)], .062, B.mat("rolle", .03, .5))]
    o.append(kisten("einkauf", [K_(-.10, .60, .56, .17, .12, .20, .3), K_(.09, .66, .54, .13, .19, .16, -.2), K_(.02, .36, .53, .20, .14, .13, .1), K_(-.12, .30, .60, .10, .10, .28, .4)], pk.m, np.array([.2, .8, .55, .9])))
    e = bpy.data.objects.new("wagen", None); bpy.context.scene.collection.objects.link(e)
    for q in o: q.parent = e
    e.location, e.rotation_euler = (.38, 2.55, 0), (0, 0, .42)
    PUNKTE.update(schild=(0, 9, 2.8), wagen=(.3, 3, .8), ende=(0, Y1, 1.5))
    B.kamera((-.22, -.55, 1.45), (.06, 10, 1.62), 24)


# ================================================================== 10. Krankenhausflur auf Notstrom
def krankenbett(x, y, w=0.0, seed=0, belegt=False):
    """Bett mit Rollen, Gittern, Matratze, Kissen und Decke."""
    e = bpy.data.objects.new("bett", None); bpy.context.scene.collection.objects.link(e); r = np.random.default_rng(seed)
    st, we = bpy.data.materials.get("chrom") or B.mat("chrom", .55, .18, .95), bpy.data.materials.get("bettlack") or B.mat("bettlack", .62, .35)
    o = [kisten("rahmen", [K_(0, 0, .40, .90, 2.0, .07), K_(0, -1.05, .72, .92, .045, .55), K_(0, 1.05, .64, .92, .045, .42), K_(0, 0, .26, .5, 1.2, .10)], we, fase=.02)]
    a, b = [], []
    for s in (-1, 1):
        for z in (.62, .74, .86): a.append((s * .47, -.75, z)); b.append((s * .47, .55, z))
        for y_ in (-.75, -.1, .55): a.append((s * .47, y_, .42)); b.append((s * .47, y_, .87))
        for y_ in (-.8, .8): a.append((s * .34, y_, .07)); b.append((s * .34, y_, .38))
    o.append(staebe("gitter", a, b, .013, st, 8)); w_ = np.linspace(0, 2 * np.pi, 20, endpoint=False)
    for sx in (-.34, .34):
        for y_ in (-.8, .8): o.append(staebe("rolle", [(sx - .025, y_, .07)], [(sx + .025, y_, .07)], .07, bpy.data.materials.get("gummi") or B.mat("gummi", .02, .7), 18))
    ma = T.stoff("matratze", .60, 260) if not bpy.data.materials.get("matratze") else bpy.data.materials["matratze"]
    o.append(kisten("matratze", K_(0, 0, .52, .86, 1.96, .15), ma, fase=.04)); o.append(kisten("kissen", K_(0, -.72, .65, .62, .40, .13), ma, fase=.06))
    o.append(T.decke(-.48, .48, -.42, .98, .60, ma, lambda u, v: .05 * np.exp(-((u - .5) / .3) ** 2) - .20 * np.clip((np.abs(u - .5) - .42) / .08, 0, 1) ** 1.5 + (.15 * np.exp(-((u - .5) / .22) ** 2) if belegt else 0), 3 + seed, 50, .03))
    for q in o: q.parent = e
    e.location, e.rotation_euler = (x, y, 0), (0, 0, w)
    return e


def klinik():
    """Krankenhausflur: mit Strom alle Lichtfelder an, auf Notstrom nur noch zwei schwache Leuchten und das Fluchtschild."""
    B.leer(); bpy.context.scene.world.color = (0, 0, 0); Y1 = 30.0; b = 1.45; h = 2.75
    k = B.Knoten("linoleum", .5); n = k.rauschen(2.0, 9, lokal=False); k.l.new(k.grau(k.re("MULTIPLY", k.bereich(n, .3, .7, .30, .40), k.bereich(k.rauschen(60, 3, lokal=False), .35, .65, .86, 1.1))), k.b.inputs["Base Color"]); k.setze("Roughness", k.bereich(k.rauschen(1.2, 8, lokal=False), .3, .7, .07, .20))
    B.netz("boden", [(-b, -3, 0), (b, -3, 0), (b, Y1, 0), (-b, Y1, 0)], [(0, 1, 2, 3)], k.m)
    wa, un = T.putz("wand", .50, .15), T.putz("wand_unten", .26, .15); de = B.mat("deckenplatte", .42, .9); tu = T.holz("tuer", .30, (9, 9, 1)); za = B.mat("zarge", .40, .35, .4); st = B.mat("chrom", .55, .18, .95)
    kisten("wand", [K_(s * (b + .1), Y1 / 2 - 1.5, 1.95, .2, Y1 + 3, 1.75) for s in (-1, 1)] + [K_(0, Y1 + .1, h / 2, 3.2, .2, h)], wa); kisten("wandu", [K_(s * (b + .095), Y1 / 2 - 1.5, .54, .2, Y1 + 3, 1.08) for s in (-1, 1)], un)
    kisten("handlauf", [K_(s * (b - .045), Y1 / 2 - 1.5, 1.0, .05, Y1 + 3, .14) for s in (-1, 1)], T.holz("handlauf", .20, (9, 1, 9)), fase=.02); kisten("leiste", [K_(s * (b - .01), Y1 / 2 - 1.5, .06, .025, Y1 + 3, .12) for s in (-1, 1)], za)
    T.fliesen(); B.netz("decke", [(-b, -3, h), (b, -3, h), (b, Y1, h), (-b, Y1, h)], [(3, 2, 1, 0)], T.fliesen("deckenraster", .40, .625, .8, .02))
    for j, y in enumerate(np.arange(1.9, Y1 - 1, 3.6)):                                      # Türen links und rechts versetzt
        for s in (-1, 1):
            yy = y + (0 if s < 0 else 1.5)
            kisten("tuer", K_(s * (b - .005), yy, 1.05, .05, 1.10, 2.10), tu); kisten("zarge", [K_(s * (b - .02), yy - .60, 1.08, .08, .08, 2.16), K_(s * (b - .02), yy + .60, 1.08, .08, .08, 2.16), K_(s * (b - .02), yy, 2.14, .08, 1.28, .08)], za, fase=.01)
            staebe("klinke", [(s * (b - .045), yy - .44, 1.05), (s * (b - .09), yy - .44, 1.05)], [(s * (b - .09), yy - .44, 1.05), (s * (b - .09), yy - .30, 1.05)], .010, st, 8); kisten("nummer", K_(s * (b - .012), yy - .80, 1.60, .02, .20, .20), B.mat("nummer", .6, .4))
    krankenbett(-.86, 3.0, .03, 1, True); krankenbett(.90, 8.4, -.02, 2); krankenbett(-.90, 13.6, .0, 3)
    # Infusionsständer mit Beutel und Schlauch, Rollstuhl
    staebe("staender", [(-.18, 3.55, .08), (-.32, 3.55, 1.96)], [(-.18, 3.55, 1.98), (-.04, 3.55, 1.96)], [.012, .007], st, 10); w = np.linspace(0, 2 * np.pi, 5, endpoint=False); staebe("fuesse", [(-.18, 3.55, .10)] * 5, np.c_[-.18 + .28 * np.cos(w), 3.55 + .28 * np.sin(w), np.full(5, .05)], .012, st, 8)
    gl = B.mat("beutel", .75, .15); gl.node_tree.nodes["Principled BSDF"].inputs["Transmission Weight"].default_value = .5; kisten("beutel", [K_(-.32, 3.55, 1.80, .13, .045, .22), K_(-.04, 3.55, 1.82, .11, .04, .18)], gl, fase=.02); T.schlauch("schlauch", [(-.32, 3.55, 1.68), (-.30, 3.50, 1.35), (-.42, 3.3, 1.05), (-.62, 3.0, .78)], .004, gl, 40, 6)
    kisten("pumpe", K_(-.18, 3.50, 1.28, .14, .10, .20), B.mat("pumpe", .5, .4), fase=.015); kisten("anzeige", K_(-.18, 3.447, 1.31, .09, .004, .06), T.leucht("anzeige", 5, am_netz=False)); kugeln("led", [(-.14, 3.445, 1.23)], .006, T.leucht("led", 30, am_netz=False))
    si = T.stoff("sitz", .08, 200); a = np.linspace(0, 2 * np.pi, 40, endpoint=False); gu = bpy.data.materials.get("gummi") or B.mat("gummi", .02, .7)
    for x in (.55, 1.13):
        P_ = np.c_[np.full(40, x), 5.35 + .30 * np.cos(a), .31 + .30 * np.sin(a)]; staebe("reifen", P_, np.roll(P_, -1, 0), .018, gu, 8); staebe("speichen", np.repeat([(x, 5.35, .31)], 14, 0), P_[::3][:14], .003, st, 4)
    kisten("rollsitz", [K_(.84, 5.35, .50, .50, .46, .05), K_(.84, 5.62, .80, .50, .05, .55), K_(.57, 5.32, .70, .05, .38, .03), K_(1.11, 5.32, .70, .05, .38, .03), K_(.72, 4.86, .12, .15, .20, .02), K_(.96, 4.86, .12, .15, .20, .02)], si, fase=.012); staebe("rollrahmen", [(.59, 5.62, .3), (1.09, 5.62, .3), (.59, 5.62, 1.02), (1.09, 5.62, 1.02), (.62, 5.10, .50), (1.06, 5.10, .50)], [(.59, 5.62, 1.02), (1.09, 5.62, 1.02), (.59, 5.76, 1.02), (1.09, 5.76, 1.02), (.70, 4.88, .13), (.98, 4.88, .13)], .012, st, 8)
    leuchtreihe(0, np.arange(1.2, Y1 - 1, 2.5), h - .015, .60, 1.2, 6.0, "feld", (2, 6), .30, 34)
    nb = T.bildmat("notschild", TAFEL + "/notausgang.png", 1.5, am_netz=False); T.tafel("notausgang", [(-.42, 10.4, 2.36), (.42, 10.4, 2.36), (.42, 10.4, 2.64), (-.42, 10.4, 2.64)], nb); kisten("notkasten", K_(0, 10.45, 2.5, .90, .08, .32), za); B.lampe((0, 10.2, 2.4), (0, 4, 0), 9, .8, .28)
    kisten("endtuer", [K_(-.62, Y1 - .02, 1.1, 1.18, .06, 2.2), K_(.62, Y1 - .02, 1.1, 1.18, .06, 2.2)], tu)
    PUNKTE.update(licht3=(0, 8.7, h), schild=(0, 10.4, 2.5), bett=(-.86, 3.0, .7))
    B.kamera((.30, -1.35, 1.52), (-.10, 9, 1.28), 23)


# ================================================================== 11. Turnhalle voller Feldbetten
def turnhalle():
    """Notunterkunft: Reihen von Feldbetten mit Schlafenden, Sprossenwand, Korb, drei Baustrahler."""
    B.leer(); bpy.context.scene.world.color = (0, 0, 0); r = np.random.default_rng(21); X, Y1, h = 9.5, 32.0, 7.2
    k = B.Knoten("parkett", .5); x, y, z = k.xyz(False); a = k.re("DIVIDE", x, .085); nr = k.re("FLOOR", a); l_ = k.re("ADD", k.re("DIVIDE", y, 1.1), k.re("MULTIPLY", zufall(k, nr, nr), 5.0)); g = k.re("MULTIPLY", k.bereich(zufall(k, nr, k.re("FLOOR", l_)), 0, 1, .80, 1.12), .27); g = k.re("MULTIPLY", g, k.bereich(k.re("ABSOLUTE", k.re("SUBTRACT", k.re("FRACT", a), .5)), .46, .495, 1, .55))
    li = lambda q, m, b_=.03: k.bereich(k.re("ABSOLUTE", k.re("SUBTRACT", q, m)), b_, b_ + .006, 1, 0)                           # Spielfeldlinien
    ln = k.re("MAXIMUM", k.re("MAXIMUM", li(x, -6.6), li(x, 6.6)), k.re("MAXIMUM", li(y, 14.0), k.re("MAXIMUM", li(x, 3.2, .022), li(k.re("SQRT", k.re("ADD", k.re("POWER", x, 2.0), k.re("POWER", k.re("SUBTRACT", y, 14.0), 2.0))), 1.8))))
    k.l.new(k.grau(k.re("ADD", k.re("MULTIPLY", g, k.re("SUBTRACT", 1.0, ln)), k.re("MULTIPLY", ln, .70))), k.b.inputs["Base Color"]); k.setze("Roughness", k.bereich(k.rauschen(1.6, 8, lokal=False), .3, .7, .14, .30)); B.netz("boden", [(-X, -4, 0), (X, -4, 0), (X, Y1, 0), (-X, Y1, 0)], [(0, 1, 2, 3)], k.m)
    wa, ho = T.putz("hallenwand", .34, .3), T.holz("sprossen", .32, (9, 1, 9)); st = B.mat("stahl", .30, .4, .7)
    kisten("wand", [K_(s * (X + .15), 14, h / 2, .3, 37, h) for s in (-1, 1)] + [K_(0, Y1 + .15, h / 2, 2 * X, .3, h)], wa); B.netz("dachhaut", [(-X, -4, h), (X, -4, h), (X, Y1, h), (-X, Y1, h)], [(3, 2, 1, 0)], B.mat("dachhaut", .12, .9))
    kisten("prallschutz", [K_(s * (X - .03), 14, 1.1, .06, 37, 2.2) for s in (-1, 1)] + [K_(0, Y1 - .03, 1.1, 2 * X, .06, 2.2)], T.holz("prallschutz", .16, (1, 1, 9)))
    a_, b_ = [], []                                                                          # Dachbinder
    for y_ in np.arange(1, Y1, 5.2):
        a_ += [(-X, y_, h - .2), (-X, y_, h - 1.1)]; b_ += [(X, y_, h - .2), (X, y_, h - 1.1)]
        for j in range(12): x_ = -X + 2 * X * j / 12; a_.append((x_, y_, h - .2 if j % 2 else h - 1.1)); b_.append((x_ + 2 * X / 12, y_, h - 1.1 if j % 2 else h - .2))
    staebe("binder", a_, b_, .055, st, 6, glatt=False)
    kisten("fensterband", [K_(s * (X - .01), y_, 5.6, .04, 2.6, 1.3) for s in (-1, 1) for y_ in np.arange(1, Y1, 3.0)], T.leucht("nachtfenster", .10, am_netz=False)); a_, b_ = [], []
    for f in range(6):                                                                      # Sprossenwand links
        y0 = 3.2 + 2.7 * f
        for q in range(4): a_.append((-X + .16, y0 + q * .85, .1)); b_.append((-X + .16, y0 + q * .85, 2.7))
        for z_ in np.arange(.25, 2.7, .17): a_.append((-X + .20, y0, z_)); b_.append((-X + .20, y0 + 2.55, z_))
    staebe("sprossenwand", a_, b_, .021, ho, 8)
    kisten("brett", K_(0, Y1 - 1.45, 3.45, 1.8, .05, 1.05), B.mat("korbbrett", .66, .3)); kisten("brettfeld", [K_(0, Y1 - 1.48, 3.62, .62, .01, .04), K_(0, Y1 - 1.48, 3.18, .62, .01, .04), K_(-.29, Y1 - 1.48, 3.40, .04, .01, .46), K_(.29, Y1 - 1.48, 3.40, .04, .01, .46)], B.mat("brettlinie", .04, .5)); a = np.linspace(0, 2 * np.pi, 25); q = np.c_[.23 * np.cos(a), Y1 - 1.78 + .23 * np.sin(a), np.full(25, 3.05)]; staebe("korbring", q[:-1], q[1:], .013, st, 6); staebe("netz", np.r_[q[:-1], q[:-1]], np.r_[np.roll(q[:-1] * [.7, 1, 1] + [0, 0, -.4], 1, 0), np.roll(q[:-1] * [.7, 1, 1] + [0, 0, -.4], -1, 0)], .004, B.mat("korbnetz", .6, .8), 4); staebe("ausleger", [(-.5, Y1, 3.9), (.5, Y1, 3.9), (-.5, Y1, 3.1), (.5, Y1, 3.1)], [(-.4, Y1 - 1.45, 3.8), (.4, Y1 - 1.45, 3.8), (-.4, Y1 - 1.45, 3.1), (.4, Y1 - 1.45, 3.1)], .03, st)
    # Feldbetten: vier Vorlagen, viele Kopien
    lw = T.stoff("leinen", .15, 300); wo = [T.stoff(f"woll{j}", q_, 140) for j, q_ in enumerate((.42, .16, .60, .27))]; ha = [B.mat("haar1", .02, .8), B.mat("haar2", .07, .8), T.stoff("muetze", .4, 200)]; haut = B.mat("haut", .40, .55); V_ = []
    for v in range(5):
        o = [kisten("tuch", K_(0, 0, .42, .68, 1.92, .025), lw, fase=.01), staebe("gestell", [(-.34, -.96, .42), (.34, -.96, .42)] + [(-.36, y_, 0) for y_ in (-.8, 0, .8)] + [(.36, y_, 0) for y_ in (-.8, 0, .8)], [(-.34, .96, .42), (.34, .96, .42)] + [(.33, y_ + .02, .42) for y_ in (-.8, 0, .8)] + [(-.33, y_ + .02, .42) for y_ in (-.8, 0, .8)], .014, st, 8)]
        if v < 4:                                                                          # jemand schläft: Kopf mit Mütze oder Haar, Körper unter der Decke
            seite = (-1) ** v * .05
            f = lambda u, w, s=seite: (.21 * np.exp(-((u - .5 - s) / .24) ** 2) * (.62 + .38 * np.exp(-((w - .22) / .22) ** 2) + .16 * np.exp(-((w - .60) / .16) ** 2)) + .05 * np.exp(-((u - .5) / .2) ** 2 - ((w - .95) / .05) ** 2)) * np.clip((1.0 - w) / .03, 0, 1) - .16 * np.clip((np.abs(u - .5) - .40) / .10, 0, 1) ** 1.4
            o += [T.decke(-.45, .45, -.60, .93, .45, wo[v], f, 5 + v, 46, .022), kisten("kopfkissen", K_(0, -.76, .49, .56, .34, .12), wo[2], fase=.05), kugeln("kopf", [(seite, -.74, .60)], .098, haut, stufen=(18, 12)), kugeln("haube", [(seite, -.775, .615)], .108, ha[v % 3], stufen=(18, 12))]
        else: o += [kisten("zusammengelegt", [K_(0, .5, .50, .50, .36, .10), K_(.02, .5, .58, .46, .33, .06)], wo[0], fase=.03), kisten("kopfkissen", K_(0, -.72, .49, .56, .36, .11), wo[2], fase=.05)]
        V_.append([q.data for q in o])
        for q in o: 
            if q.modifiers:                                                             # Fasen in das Netz übernehmen, damit Kopien sie haben
                me = bpy.data.meshes.new_from_object(q.evaluated_get(bpy.context.evaluated_depsgraph_get())); V_[-1][o.index(q)] = me
        for q in o: bpy.data.objects.remove(q)
    ta = [B.mat(f"tasche{j}", q_, .7) for j, q_ in enumerate((.05, .16, .34))]; T_ = [[], [], []]
    for i, y_ in enumerate(np.arange(1.2, Y1 - 3, 2.65)):
        for j, x_ in enumerate((-7.2, -5.3, -3.4, -1.75, 1.75, 3.4, 5.3, 7.2)):
            for me in V_[4 if r.random() < .12 else int(r.integers(0, 4))]:
                o = bpy.data.objects.new("bett", me); o.location, o.rotation_euler = (x_ + r.normal(0, .05), y_ + r.normal(0, .08), 0), (0, 0, r.normal(0, .035)); bpy.context.scene.collection.objects.link(o)
            if r.random() < .8: T_[int(r.integers(3))].append(K_(x_ + .62, y_ - .5 + r.normal(0, .3), .15, r.uniform(.22, .34), r.uniform(.35, .55), .30, r.normal(0, .3)))
    for j in range(3): kisten("taschen", T_[j], ta[j], fase=.05)
    # Baustrahler auf Stativen
    le = T.leucht("strahler", 60, am_netz=False)
    for (x_, y_, zx, zy, w) in ((-8.3, 9.5, 0, 14, 1500), (8.4, 18.5, 0, 14, 1500), (-6.5, Y1 - 1.6, 0, 18, 1100), (8.2, 3.2, -1, 9, 700)):
        w_ = np.linspace(0, 2 * np.pi, 3, endpoint=False); staebe("stativ", [(x_, y_, .9)] * 3 + [(x_, y_, .8)], list(np.c_[x_ + .5 * np.cos(w_), y_ + .5 * np.sin(w_), np.full(3, 0)]) + [(x_, y_, 2.7)], .018, st, 8); kisten("strahlerkopf", K_(x_, y_, 2.78, .42, .10, .30, math.atan2(zy - y_, zx - x_) - math.pi / 2), st, fase=.02); d = np.array([zx - x_, zy - y_]); d /= np.linalg.norm(d); kisten("glas", K_(x_ + d[0] * .06, y_ + d[1] * .06, 2.78, .36, .012, .24, math.atan2(d[1], d[0]) - math.pi / 2), le); B.lampe((x_ + d[0] * .12, y_ + d[1] * .12, 2.78), (zx, zy, .2), w, .4, .26)
    B.lampe((0, 14, h - .4), (0, 14, 0), 160, 14, 26)
    PUNKTE.update(korb=(0, Y1 - 1.5, 3.4), mitte=(0, 14, .4)); B.kamera((-.55, -3.2, 3.25), (.10, 9.0, .95), 26)


# ================================================================== 12. Hochhausfront und Ladenzeile
def block():
    """Wohnblock von vorn: hundert Fenster, eins nach dem anderen wird dunkel."""
    B.leer(); nacht(90, .05, .25, .8, 9.1, .30, -100, 30); ms = T.schnee(); F = T.Fassaden(31); r = np.random.default_rng(4)
    F.wand((-15.6, 16), (15.6, 16), 0, 11, 2.95, 13, 1.45, 1.45, .92, .30)
    F.wand((-52, 34), (-20, 34), 0, 9, 2.95, 13, 1.45, 1.45); F.wand((21, 40), (54, 40), 0, 12, 2.95, 13, 1.45, 1.45)
    F.bauen(T.putz("hauswand", .40, .5), 2.5, .80, .07)
    k = T.putz("koerper", .20); kisten("koerper", [K_(0, 22, 16.4, 31, 11.2, 32.8), K_(-36, 39, 13.3, 32, 9, 26.6), K_(37.5, 45, 17.8, 33, 9, 35.4)], k); kisten("attika", K_(0, 15.9, 32.9, 31.8, .5, .7), k); kisten("dachschnee", K_(0, 15.9, 33.35, 31.8, .6, .22), ms)
    st = B.mat("balkon", .14, .5, .4); pl = T.putz("balkonplatte", .30, .5); L, S_, P0, P1, Q = [], [], [], [], []           # Balkone in jeder dritten Achse
    for e in range(1, 11):
        for a in (1, 4, 8, 11):
            x, z = -15.6 + 31.2 * (a + .5) / 13, e * 2.95
            L.append(K_(x, 15.25, z + .06, 2.3, 1.5, .14)); S_.append(K_(x, 15.2, z + .16, 2.1, 1.2, .07)); S_.append(K_(x, 14.51, z + 1.13, 2.3, .07, .05)); Q.append(K_(x, 14.53, z + .62, 2.26, .04, .84)); P0 += [(x - 1.13, 14.52, z + 1.08), (x - 1.13, 14.52, z + 1.08), (x + 1.13, 14.52, z + 1.08)]; P1 += [(x + 1.13, 14.52, z + 1.08), (x - 1.13, 16, z + 1.08), (x + 1.13, 16, z + 1.08)]
            if r.random() < .5: L.append(K_(x + r.uniform(-.6, .6), 15.1, z + .35, .36, .36, .46))
    kisten("balkone", L, pl); kisten("balkonschnee", S_, ms); kisten("bruestung", Q, T.putz("bruestung", .24, .4)); staebe("gelaender", P0, P1, .025, st, 6)
    T.gelaende(-70, 70, -20, 15.7, ms, .30, 120, 3); T.gelaende(-70, 70, 15.7, 80, ms, .2, 30, 4)
    for j, (x, y, h) in enumerate([(-9.5, 7.5, 9), (8.6, 6.5, 10), (-4.2, 10.6, 7.5), (13.4, 10.5, 9)]): T.baum(x, y, h, j)
    lm = B.mat("mast2", .10, .5, .5); bi = T.leucht("birne2", 26)
    for x, y in ((-6.6, 8.6), (6.4, 9.2)): T.laterne(x, y, 4.2, 0, lm, bi); T.schalte(B.lampe((x, y, 4.0), None, 260, .2, art="POINT"), 260, 0)
    for j, (x, y) in enumerate([(-7.6, 4.2), (-3.0, 4.0), (3.4, 4.3), (8.4, 4.1)]): T.auto(x, y, 90 if j % 2 else -90, 20 + j, haube_=.22, kombi=j == 2)
    PUNKTE.update(mitte=(0, 16, 16)); B.kamera((-1.6, -13.5, 5.6), (.4, 16, 15.2), 25)


def laeden():
    """Ladenzeile am Abend: Schaufenster und Schilder leuchten, dann ist alles dunkel."""
    B.leer(); nacht(90, .05, .25, .8, 6.3, .22, -100, 34); ms = T.schnee(); r = np.random.default_rng(8)
    wa = T.putz("hauswand", .30, .7); du = B.mat("fassadenrahmen", .07, .35, .4); F = T.Fassaden(17); y0 = 6.0
    NA = ["APOTHEKE", "BÄCKEREI", "FRISEUR", "BLUMEN", "BÜCHER", "CAFÉ", "OPTIKER"]; x = -7.5
    F.wand((x - .2, y0), (x + 7 * 4.3 + .2, y0), 3.75, 3, 3.2, 14, 1.2, 1.65); z = 3.75 + 9.6
    pk = B.mat("auslage", .4, .5); innen = B.mat("innen", .42, .8)
    for j, n in enumerate(NA):
        a, b = x + j * 4.3, x + (j + 1) * 4.3; m = (a + b) / 2
        kisten("pfeiler", [K_(a, y0 + .2, 1.9, .42, .7, 3.8), K_(b, y0 + .2, 1.9, .42, .7, 3.8)], wa); kisten("sturz", K_(m, y0 + .15, 3.42, 4.3, .5, .66), wa); kisten("sockel", K_(m - .5, y0 + .15, .22, 2.9, .35, .44), wa)
        kisten("schaufenster", [K_(m - .5, y0 + .05, .47, 2.95, .08, .07), K_(m - .5, y0 + .05, 3.05, 2.95, .08, .07), K_(m - 1.93, y0 + .05, 1.75, .07, .08, 2.6), K_(m + .95, y0 + .05, 1.55, .07, .08, 3.1), K_(m + 1.86, y0 + .05, 1.55, .07, .08, 3.1), K_(m + 1.40, y0 + .05, 2.25, .9, .08, .07), K_(m + 1.40, y0 + .05, .06, .9, .08, .12)], du, fase=.01)
        kisten("raum", [K_(m, y0 + 4.2, 1.6, 4.2, .1, 3.2), K_(a + .1, y0 + 2.2, 1.6, .1, 4.0, 3.2), K_(b - .1, y0 + 2.2, 1.6, .1, 4.0, 3.2), K_(m, y0 + 2.2, 3.15, 4.2, 4.0, .08), K_(m, y0 + 2.2, .02, 4.2, 4.0, .05)], innen)
        L = [K_(m - .5, y0 + .75, .62, 2.8, .9, .10)]                                          # Auslage und Regale
        for q in range(16): h = r.uniform(.12, .55); L.append(K_(m - 1.75 + .165 * q, y0 + .62 + r.uniform(-.12, .3), .68 + h / 2, r.uniform(.09, .16), .14, h))
        for zz in (.9, 1.45, 2.0, 2.55):
            L.append(K_(m, y0 + 3.95, zz, 3.8, .35, .04))
            for q in range(22): h = r.uniform(.12, .40); L.append(K_(m - 1.8 + .165 * q, y0 + 3.92, zz + .02 + h / 2, .13, .22, h))
        L.append(K_(m + .3, y0 + 2.6, .55, 1.9, .6, 1.1)); kisten("ware", L, T.putz(f"ware{j}", .50, .3), fase=0)
        for q in (-1, 0, 1): kisten("deckenlicht", K_(m + q * 1.2, y0 + 1.6, 3.05, .5, .5, .04), T.leucht(f"laden{j}{q}", 7))
        T.schalte(B.lampe((m, y0 + 1.6, 3.0), (m, y0 + 1.2, 0), 210, 2.6, 1.2), 210, 0)
        le = T.leucht(f"schild{j}", 1.9, h=.55); kisten("schildkasten", K_(m, y0 - .14, 3.42, 3.7, .10, .62), du, fase=.02); T.schrift(n, (m, y0 - .20, 3.42 - .17), .46, le, dick=.02)
        kisten("markise", K_(m, y0 - .10, 3.80, 4.0, .25, .10), ms, fase=.03)
        if j % 3 == 0: kisten("ausleger", K_(a + .25, y0 - .55, 2.75, .05, .7, .7), le, fase=.02)
    F.bauen(wa, 2.3, .6); F.dach(x - .2, x + 30.3, y0, y0 + 11, z, 4, quer=True)
    fahrbahn(2.6, 6, -30, 60, ((-1.3, .7), (1.2, .7)))
    o = bpy.data.objects["strasse"]; o.rotation_euler = (0, 0, math.pi / 2); o.location = (20, -2.4, 0); T.gelaende(-40, 60, 1.6, y0 + .3, ms, .10, 120, 5, z=.10)
    for j, (x_, y_) in enumerate([(6.6, .1), (12.0, .2)]): T.auto(x_, y_, 90, 40 + j, haube_=.2, kombi=j == 1)
    fr = B.mat("rad_", .05, .4, .5); P0, P1 = [], []                                         # Fahrrad im Schnee
    for cx in (-1.05, 0.0): a = np.linspace(0, 2 * np.pi, 33); q = np.c_[5.0 + cx + .34 * np.cos(a), np.full(33, y0 - .95), .42 + .34 * np.sin(a)]; staebe("reif", q[:-1], q[1:], .016, fr, 6); staebe("speiche", np.repeat([(5.0 + cx, y0 - .95, .42)], 16, 0), q[::2][:16], .002, fr, 4)
    staebe("fahrrad", [(3.95, y0 - .95, .42), (4.42, y0 - .95, .38), (4.30, y0 - .95, .90), (4.42, y0 - .95, .38), (4.88, y0 - .95, .98), (3.95, y0 - .95, .42), (4.88, y0 - 1.2, 1.02)], [(4.30, y0 - .95, .90), (4.88, y0 - .95, .92), (4.88, y0 - .95, .92), (4.28, y0 - .95, 1.0), (5.0, y0 - .95, .42), (4.42, y0 - .95, .38), (4.88, y0 - .7, 1.02)], .017, fr, 8); T.haube(4.14, 4.42, y0 - 1.04, y0 - .86, 1.0, .07, ms, 3, 12)
    kisten("aufsteller", [K_(1.2, y0 - 1.1, .62, .62, .05, 1.05, .2), K_(1.24, y0 - .85, .62, .62, .05, 1.05, .2)], B.mat("aufsteller", .10, .5), fase=.01)
    lm = B.mat("mast2", .10, .5, .5); T.laterne(-1.0, y0 - 2.6, 5.4, .9, lm, T.leucht("birne3", 24)); T.schalte(B.lampe((-.1, y0 - 2.6, 5.1), None, 420, .2, art="POINT"), 420, 0)
    T.baum(6.2, y0 - 2.4, 7, 1); PUNKTE.update(schild=(m, y0, 3.4)); B.kamera((-5.6, -1.9, 1.62), (1.0, 7.0, 2.62), 26)


# ================================================================== 13. Berlin-Karte: Lichter der Stadt, der Südwesten geht aus
def karte():
    """Bezirke als Reliefplatten (1 Einheit = 1 km), darauf Zehntausende Lichtpunkte in Straßenmustern. Gebiet stark vereinfacht."""
    D = json.load(open(os.path.join(B.HERE, "berlin.json"), encoding="utf8")); B.leer(); himmel(90, 30, .05, 0, .02, scheibe=0); r = np.random.default_rng(6)
    k = B.Knoten("grund", .5); k.setze("Roughness", k.bereich(k.rauschen(.3, 6, lokal=False), .4, .6, .22, .45)); k.b.inputs["Base Color"].default_value = (.012, .012, .012, 1); k.beule(k.rauschen(.8, 6, lokal=False), .2, .05); B.netz("grund", [(-160, -120, 0), (160, -120, 0), (160, 160, 0), (-160, 160, 0)], [(0, 1, 2, 3)], k.m)
    la = B.Knoten("land", .3); n = la.rauschen(.45, 12, lokal=False); la.l.new(la.grau(la.re("MULTIPLY", la.bereich(n, .3, .7, .7, 1.3), .115)), la.b.inputs["Base Color"]); la.setze("Roughness", .8); la.beule(n, .8, .25)
    from mathutils.geometry import delaunay_2d_cdt

    def scheibe_(ring, h0, h1, m, spalt=.10):
        p = np.array(ring, float); p = p[:-1] if np.allclose(p[0], p[-1]) else p
        fl = .5 * np.sum(p[:, 0] * np.roll(p[:, 1], -1) - np.roll(p[:, 0], -1) * p[:, 1]); t = np.roll(p, -1, 0) - np.roll(p, 1, 0); t /= np.maximum(np.hypot(*t.T), 1e-6)[:, None]
        p = p + np.c_[-t[:, 1], t[:, 0]] * (spalt if fl > 0 else -spalt); n = len(p); vo, _, fo, *_r = delaunay_2d_cdt([Vector(q) for q in p.tolist()], [(i, (i + 1) % n) for i in range(n)], [], 1, 1e-5); o = len(vo)
        v = [(q[0], q[1], h1) for q in vo] + [(*q, h0) for q in p.tolist()] + [(*q, h1) for q in p.tolist()]; f = []
        for q in fo: a, b, e = (vo[i] for i in q[:3]); f.append(tuple(q) if (b[0] - a[0]) * (e[1] - a[1]) - (b[1] - a[1]) * (e[0] - a[0]) > 0 else tuple(q)[::-1])
        for i in range(n): j = (i + 1) % n; f.append((o + i, o + j, o + n + j, o + n + i) if fl > 0 else (o + j, o + i, o + n + i, o + n + j))
        B.netz("platte", v, f, m)
    for q in D["bezirke"]:
        for g in q["ringe"]:
            if len(g) > 8: scheibe_(g, 0, 1.0, la.m)

    def drin(P, ring):
        g = np.array(ring); x, y = P[:, 0], P[:, 1]; a, b = g, np.roll(g, -1, 0); q = (a[:, 1][None] > y[:, None]) != (b[:, 1][None] > y[:, None]); xs = (b[:, 0] - a[:, 0])[None] * (y[:, None] - a[:, 1][None]) / np.where(b[:, 1] == a[:, 1], 1e-9, b[:, 1] - a[:, 1])[None] + a[:, 0][None]; return ((q & (x[:, None] < xs)).sum(1) % 2) == 1
    ll = lambda la_, lo: ((lo - 13.4094) * 111.32 * math.cos(math.radians(52.5208)), (la_ - 52.5208) * 111.19)
    wald = [(*ll(52.478, 13.232), 2.3, 4.2), (*ll(52.425, 13.66), 5.0, 4.2), (*ll(52.602, 13.24), 3.0, 3.2), (*ll(52.59, 13.165), 2.4, 3.0), (*ll(52.473, 13.402), 1.0, .9), (*ll(52.40, 13.155), 2.4, 1.6), (*ll(52.445, 13.165), 1.0, 2.6), (*ll(52.514, 13.355), 1.4, .55)]
    SW, an, aus = set(D["suedwest"]["plz"]), [], []
    for q in D["plz"]:
        g = np.array(max(q["ringe"], key=len)); lo, hi = g.min(0), g.max(0); m = (lo + hi) / 2; w = r.uniform(0, math.pi / 2); R_ = np.linalg.norm(hi - lo) / 2 + .3; c, s = math.cos(w), math.sin(w); P_ = []
        for ab in (0, 1):
            for t in np.arange(-R_, R_, .40 + .10 * r.random()):
                u = np.arange(-R_, R_, .10) + r.normal(0, .02, len(np.arange(-R_, R_, .10))); v = np.full(len(u), t) + .05 * np.sin(u * 2 + t); a, b = (u, v) if ab else (v, u); P_.append(np.c_[m[0] + a * c - b * s, m[1] + a * s + b * c])
        P_ = np.concatenate(P_); P_ = P_[drin(P_, g)]; d = np.hypot(P_[:, 0], P_[:, 1]); dichte = .16 + .62 * np.exp(-(d / 8.5) ** 2) + .10 * T.rausch2(64, 64, 14, 5)[((P_[:, 1] + 24) / 48 * 63).astype(int).clip(0, 63), ((P_[:, 0] + 27) / 54 * 63).astype(int).clip(0, 63)]
        if q["name"] in SW: dichte = np.maximum(dichte, .42)
        for (x, y, a, b) in wald: dichte = np.where(((P_[:, 0] - x) / a) ** 2 + ((P_[:, 1] - y) / b) ** 2 < 1, dichte * .03, dichte)
        P_ = P_[r.random(len(P_)) < dichte]; (aus if q["name"] in SW else an).append(P_)
    for j in range(15):                                                                      # Ausfallstraßen und Ring, dichter besetzt
        a = 2 * math.pi * j / 15 + .1; t = np.arange(1.5, 26, .075); P_ = np.c_[t * np.cos(a + .10 * np.sin(t / 5 + j)), t * np.sin(a + .10 * np.sin(t / 5 + j))]; ok = np.zeros(len(P_), bool); sw = drin(P_, D["suedwest"]["ring"])
        for q in D["bezirke"]:
            for g in q["ringe"]: ok |= drin(P_, g)
        an.append(P_[ok & ~sw]); aus.append(P_[ok & sw])
    a = np.linspace(0, 2 * np.pi, 620); an.append(np.c_[6.6 * np.cos(a) - .6, 4.6 * np.sin(a) - .3])

    def punkte(name, P_, m, rad=.042):
        n = len(P_); w = np.linspace(0, 2 * np.pi, 6, endpoint=False); h = r.random(n); q = rad * (.6 + .9 * h ** 3); v = np.stack([P_[:, 0:1] + q[:, None] * np.cos(w), P_[:, 1:2] + q[:, None] * np.sin(w), np.full((n, 6), 1.035)], -1); masse(name, v.reshape(-1, 3), np.arange(n * 6).reshape(n, 6), m, attribute=dict(hell=np.repeat(h, 6)))
    def pm(name, netz_an):
        k = B.Knoten(name, .2); e = k.re("ADD", 1.6, k.re("MULTIPLY", k.re("POWER", attr(k, "hell"), 3.0), 13.0)); k.b.inputs["Emission Color"].default_value = (1, 1, 1, 1); ne = T.wert(k)
        if netz_an: T.schalte(ne, 1.0, 0.0)
        k.setze("Emission Strength", k.re("MULTIPLY", e, ne)); return k.m
    punkte("lichter", np.concatenate(an), pm("licht_an", False)); punkte("lichter_sw", np.concatenate(aus), pm("licht_sw", True))
    g = np.array(D["suedwest"]["ring"]); g = np.vstack([g, g[:1]]); li = B.mat("umriss", 1, .5, leuchten=0.0); schalte(li.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"], .0, 7.0); staebe("umriss", np.c_[g[:-1], np.full(len(g) - 1, 1.06)], np.c_[g[1:], np.full(len(g) - 1, 1.06)], .055, li, 6); kugeln("ecken", np.c_[g[:-1], np.full(len(g) - 1, 1.06)], .055, li, stufen=(8, 5))
    fernsehturm(0, 0, .010); staebe("nadel", [(0, 0, 1)], [(0, 0, 4.2)], .05, B.mat("nadel", .7, .3), 8); kugeln("nadelkopf", [(0, 0, 3.2)], .17, T.leucht("nadelkopf", 6, am_netz=False))
    B.lampe((-40, 34, 30), (0, 0, 0), 26000, 10).visible_glossy = False; B.lampe((30, -40, 30), (0, 0, 0), 5000, 20).visible_glossy = False
    f = ll(52.4335, 13.315); c = g.mean(0); PUNKTE.update(feuer=(*f, 1.2), mitte=(c[0], c[1], 1.1), turm=(0, 0, 4.0), wannsee=(*ll(52.421, 13.155), 1.1), zehlendorf=(*ll(52.434, 13.259), 1.1), nikolassee=(*ll(52.432, 13.202), 1.1), lichterfelde=(*ll(52.436, 13.31), 1.1), marzahn=(*ll(52.545, 13.565), 1.1))
    B.kamera((.8, -52, 62), (.9, -5.2, 0), 31)


# ================================================================== 14. Litfaßsäule mit Belohnungsplakat
def litfass():
    """Säule im Schnee, darauf das eigene Plakat „1.000.000 Euro Belohnung“."""
    B.leer(); nacht(90, .05, .28, .8, 4.4, .22, -100, 34); ms = T.schnee(); X, Y, R_ = .12, 4.3, .66
    T.gelaende(-60, 60, -10, 60, ms, .22, 160, 9); sa = T.putz("saeule", .30, .5); a = np.linspace(0, 2 * np.pi, 72, endpoint=False); ring = lambda r_, z: np.c_[X + r_ * np.cos(a), Y + r_ * np.sin(a), np.full(72, z)]
    B.ringe("fuss", [ring(q, z) for z, q in ((0, .80), (.30, .80), (.36, .72), (.40, .68))], sa, winkel=30); B.ringe("saeule", [ring(R_ - .008, z) for z in (.36, 3.15)], sa); B.ringe("kranz", [ring(q, z) for z, q in ((3.10, .68), (3.16, .80), (3.30, .82), (3.34, .74), (3.42, .70), (3.62, .45), (3.74, .16), (3.76, .01))], B.mat("kranz", .05, .4, .5), winkel=30)
    B.ringe("schneehut", [ring(q, z) for z, q in ((3.31, .80), (3.44, .80), (3.62, .60), (3.80, .28), (3.86, .01))], ms)

    def kleben(bild, mitte, breite, z0, z1, d=.0):
        w = lambda u, v, p: np.stack([X + (R_ + d) * np.sin(mitte + (u - .5) * breite), Y - (R_ + d) * np.cos(mitte + (u - .5) * breite), z0 + (z1 - z0) * v], -1); T.tafel("plakat", [(0, 0, 0)] * 4, T.bildmat("plakat" + bild + str(mitte), TAFEL + "/" + bild + ".png", rauh=.55), 24, w)
    kleben("plakat", -.10, 1.86, .52, 3.02, .006); kleben("plakat2", 1.62, 1.42, .55, 2.95); kleben("plakat3", -1.80, 1.46, .60, 2.9); kleben("plakat3", 3.14, 1.4, .60, 2.9)
    F = T.Fassaden(23); wa = T.putz("hauswand", .30, .8)
    for (x0, x1, y, e, n) in ((-26, -8, 26, 4, 7), (-6, 12, 27, 5, 7), (14, 34, 25, 4, 8)): z = F.wand((x0, y), (x1, y), 0, e, 3.2, n, tuer=2); F.dach(x0, x1, y, y + 10, z, 4, quer=True)
    F.bauen(wa, 2.4, .55); la = B.mat("mast2", .10, .5, .5); T.schnee()
    gaslaterne(-1.75, 6.4, 4.4, 9, 330); gaslaterne(6.0, 12, 4.4, 9, 200); gaslaterne(-6.5, 13, 4.4, 9, 200)
    for j, (x, y, h) in enumerate([(-3.6, 9.5, 9), (3.4, 10.5, 10), (7.5, 17, 9), (-8.5, 18, 10), (1.0, 19, 9)]): T.baum(x, y, h, j)
    for j, (x, y) in enumerate([(-6.0, 21), (-.4, 21.3), (5.2, 21), (10.5, 21.2)]): T.auto(x, y, 90, 60 + j, haube_=.2)
    B.lampe((-1.5, -1.6, 3.4), (.05, 4.0, 1.9), 420, .5, art="SPOT", winkel=30, weich=.7)
    PUNKTE.update(plakat=(X - .06, Y - R_, 1.8)); B.kamera((-.62, -.62, 1.50), (.14, 4.2, 1.92), 30)


# ================================================================== 15. Briefe, Kalender, Akte (1 Einheit = 10 cm)
def schreibtisch(hell=.10):
    B.netz("tisch", [(-30, -20, 0), (30, -20, 0), (30, 40, 0), (-30, 40, 0)], [(0, 1, 2, 3)], T.dielen("tischplatte", hell, 2.6, "x"))


def blatt(bild, x, y, w, z=.012, b=2.1, h=2.97, seed=0, wellig=.05):
    r = T.rausch2(26, 26, 12, seed + 1); c, s = math.cos(w), math.sin(w)

    def f(u, v, p):
        X, Y = (u - .5) * b, (v - .5) * h; return np.stack([x + X * c - Y * s, y + X * s + Y * c, z + wellig * r * np.clip(4 * np.abs(u - .5) * np.abs(v - .5) + .2, 0, 1) + .05 * np.exp(-((v - .333) / .02) ** 2) * .3], -1)
    return T.tafel("blatt", [(0, 0, 0)] * 4, T.bildmat("blatt" + bild + str(seed), TAFEL + "/" + bild + ".png", rauh=.75, spiegel=.15), 25, f)


def lupe(x, y, w=.6, r_=.62):
    a = np.linspace(0, 2 * np.pi, 48, endpoint=False); me = B.mat("lupenring", .55, .2, .95); B.ringe("ring", [np.c_[x + q * np.cos(a), y + q * np.sin(a), np.full(48, z)] for q, z in ((r_, .10), (r_ + .05, .10), (r_ + .05, .20), (r_, .20), (r_, .10))], me, (False, False), winkel=30)
    gl = B.mat("linse_", .95, .0); g = gl.node_tree.nodes["Principled BSDF"].inputs; g["Transmission Weight"].default_value = 1.0; g["IOR"].default_value = 1.18; B.ringe("glas", [np.c_[x + q * np.cos(a), y + q * np.sin(a), np.full(48, z)] for q, z in ((.01, .245), (r_ * .5, .225), (r_, .16), (r_ * .5, .115), (.01, .105))], gl, (True, True))
    staebe("griff", [(x + (r_ + .05) * math.cos(w), y + (r_ + .05) * math.sin(w), .15)], [(x + (r_ + .30) * math.cos(w), y + (r_ + .30) * math.sin(w), .14)], .055, me, 16); staebe("griff2", [(x + (r_ + .28) * math.cos(w), y + (r_ + .28) * math.sin(w), .14)], [(x + (r_ + 1.6) * math.cos(w), y + (r_ + 1.6) * math.sin(w), .12)], .10, T.holz("lupengriff", .10), 18, .13)


def briefe(zweites=True):
    """Zwei Schreiben im Lampenlicht: das Bekennerschreiben und das zweite, das alles bestreitet (geschwärzt)."""
    B.leer(); himmel(90, 20, .012, 0, .02, scheibe=0); schreibtisch(.085)
    blatt("brief1", -.52, .55, .13, .015, seed=3)
    if zweites: blatt("brief2", .62, -1.05, -.10, .065, seed=8, wellig=.07)
    kisten("umschlag", K_(-1.95, -1.75, .012, 2.2, 1.1, .02, .9), T.putz("umschlagpapier", .42, .25)); lupe(1.35, 1.30, .75)
    st = B.mat("kuli", .04, .25, .3); staebe("kuli", [(-1.9, -.35, .07), (-1.25, .85, .07)], [(-1.25, .85, .07), (-1.18, .98, .05)], [.062, .055], st, 16, [.055, .008]); kl = B.mat("klammer", .6, .2, .95)
    T.schlauch("bueroklammer", [(-1.45, 2.25, .10), (-1.45, 1.92, .10), (-1.36, 1.82, .10), (-1.27, 1.92, .10), (-1.27, 2.35, .10), (-1.39, 2.45, .10), (-1.51, 2.35, .10), (-1.51, 1.88, .10)], .012, kl, 70, 8)
    te = B.mat("tasse", .10, .2); T.drehkoerper("tasse", -1.85, 2.75, [(0, .30), (.04, .36), (.90, .41), (.92, .38), (.12, .33)], te, 48, 40); B.lampe((-3.2, 3.9, 5.2), (.1, -.1, 0), 1100, .5, art="SPOT", winkel=52, weich=.8); B.lampe((3.5, -3, 4), (0, 0, 0), 30, 3)
    PUNKTE.update(b1=(-.52, .9, .1), b2=(.62, -.6, .1)); B.kamera((.25, -4.0, 4.7), (.02, .12, .02), 37)


def brief():
    """Nur das erste Schreiben: Das zweite darf man erst sehen, wenn davon erzählt wird."""
    briefe(False)


def kalender():
    """Abreißkalender an der Wand: 3. Januar, ein Jahr später."""
    B.leer(); himmel(90, 20, .012, 0, .02, scheibe=0); B.netz("wand", [(-14, 0, -10), (14, 0, -10), (14, 0, 14), (-14, 0, 14)], [(0, 1, 2, 3)], T.raufaser("tapete", .30, 7.0))
    pa = B.mat("papier", .62, .8); L = [K_(.004 * math.sin(j * 9), -.06 - .010 * j, 0, 2.7, .006, 3.0, 0) for j in range(26)]; kisten("block", L, pa); kisten("ruecken", K_(0, -.03, .05, 2.9, .05, 3.4), B.mat("pappe", .10, .7), fase=.02); kisten("leiste", K_(0, -.19, 1.62, 2.8, .30, .22), B.mat("blech_", .35, .3, .9), fase=.03)
    T.tafel("blatt", [(-1.35, -.325, -1.5), (1.35, -.325, -1.5), (1.35, -.325, 1.5), (-1.35, -.325, 1.5)], T.bildmat("kal", TAFEL + "/kalender.png", rauh=.75, spiegel=.15), 22, lambda u, v, p: np.stack([p[..., 0], -.325 - .34 * np.clip((.42 - v) / .42, 0, 1) ** 2.1 * (.35 + .65 * u) , p[..., 2] + .10 * np.clip((.42 - v) / .42, 0, 1) ** 2 * u], -1))
    r = np.random.default_rng(3); T.tafel("abgerissen", [(-2.5, -1.2, -3.9)] * 4, T.bildmat("kal26", TAFEL + "/kalender26.png", rauh=.75, spiegel=.15), 20, lambda u, v, p: np.stack([1.05 + (u - .5) * 2.2 * math.cos(.5) - (v - .5) * 2.4 * math.sin(.5), -.9 - .35 * np.sin(u * 3) - .3 * v, -3.15 + (u - .5) * 2.2 * math.sin(.5) + (v - .5) * 2.4 * math.cos(.5)], -1))
    staebe("nagel", [(0, .1, 1.95)], [(0, -.22, 1.97)], .05, B.mat("nagel", .5, .3, .9), 12); B.lampe((-4.2, -6.4, 4.4), (0, 0, .1), 2600, .22, art="SPOT", winkel=34, weich=.7); B.lampe((4, -5, -2), (0, 0, 0), 40, 3)
    PUNKTE.update(blatt=(0, -.3, 0)); B.kamera((1.55, -7.4, -.10), (.05, 0, -.05), 46)


def akte(deckel="deckel"):
    """Die Fallakte auf dem Schreibtisch, Beweisfotos (eigene 3D-Bilder) unter der Büroklammer, daneben eine Kerze."""
    B.leer(); himmel(90, 20, .010, 0, .02, scheibe=0); schreibtisch(.075); w = .10; M = Matrix.Translation((0, 0, .02)) @ Matrix.Rotation(w, 4, "Z")
    for j in range(7): o = kisten("seiten", K_(.05 + .02 * j, .02 * math.sin(j * 5), .03 + .016 * j, 2.42, 3.2, .006, .006 * math.sin(j * 3)), B.mat("seite", .66, .8)); o.matrix_world = M
    T.platte("ruecken", 2.55, 3.45, .06, .02, T.putz("pappe", .30, .4), M); de = T.tafel("deckel", [(-1.27, -1.73, .16), (1.27, -1.73, .165), (1.27, 1.73, .165), (-1.27, 1.73, .16)], T.bildmat("deckel", TAFEL + "/" + deckel + ".png", rauh=.7, spiegel=.2), 12, lambda u, v, p: p + np.stack([0 * u, 0 * u, .03 * np.sin(u * 3.1) + .02 * u * v], -1)); de.matrix_world = M
    fo = os.path.join(B.HERE, "bild")
    for j, (n, x, y, q) in enumerate((("stadt_aus", 1.40, 1.55, -.30), ("bruecke", 1.62, .30, -.10))):                         # Fotos schauen heraus
        d = os.path.join(fo, n + ".png"); d = d if os.path.exists(d) else os.path.join(os.environ.get("PROBE", fo), n + ".png")
        if os.path.exists(d): kisten("fotorand", K_(x, y, .215 + .02 * j, .98, 1.42, .008, q), B.mat("fotorand", .72, .3)); c, s = math.cos(q), math.sin(q); T.tafel("foto", [(x + a * c - b * s, y + a * s + b * c, .2215 + .02 * j) for a, b in ((-.44, -.66), (.44, -.66), (.44, .66), (-.44, .66))], T.bildmat("foto" + n, d, rauh=.15, spiegel=.6))
    T.schlauch("klammer", [(1.42, 2.42, .27), (1.42, 2.00, .27), (1.52, 1.88, .27), (1.62, 2.00, .27), (1.62, 2.50, .27), (1.48, 2.62, .24), (1.34, 2.50, .24), (1.34, 1.95, .24)], .014, B.mat("klammer", .6, .2, .95), 70, 8); T.kerze(-1.75, 1.75, 0, .95, .34, 210, False, 10); T.drehkoerper("teller", -1.75, 1.75, [(0, .42), (.02, .56), (.06, .60), (.05, .55), (.02, .40)], B.mat("teller", .45, .3), 48); lupe(-1.5, -1.55, 3.9, .5)
    B.lampe((3.4, 4.2, 5.6), (0, 0, 0), 900, .5, art="SPOT", winkel=46, weich=.8); B.lampe((-2, -4, 4), (0, 0, 0), 30, 3); PUNKTE.update(etikett=(0, .6, .2), stempel=(0, -.7, .2)); B.kamera((.30, -4.2, 4.9), (.0, .14, .05), 37)


def akte2():
    """Dieselbe Akte mit aufgedrücktem Stempel (Schlussbild)."""
    akte("deckel2")


ALLE = "stadt strasse kreuzung bruecke bruecke_herbst zimmer heizkoerper handy steckdose markt klinik turnhalle block laeden karte litfass brief briefe kalender akte akte2".split()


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
