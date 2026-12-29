"""Comic-Köpfe mit echten Gesichtszügen: Schädel, Kiefer, Augenhöhlen, Nase und Ohren aus verschmolzenen Formen, Falten und Bartschatten als gezeichnete
Tuschestriche auf der Haut, Haare und Bärte aus einzelnen Strähnen, bewegliche Augen, Lider, Brauen und ein aufgelegter Mund mit Lippen.
Gesicht nach −y, x nach rechts, z nach oben, Maße in Metern (Kopf rund 30 cm hoch)."""
import math
import os

import bpy
import numpy as np
import skia
from mathutils import Euler, Matrix, Vector
from mathutils.bvhtree import BVHTree

import bau as B
from bau import ell, kap, kas, knete, licht_mat, mat, nur, weg, zus

TEX = os.path.dirname(os.path.abspath(__file__)) + "/build/tex/"
GR = dict(haut="#e8a877", rot="#d8604a", tief="#8a4a52", voll=0., alt=0., nase=1., ohr=1., kinn=1., lippe="#b9584e", iris="#4f7f9c", lid=None, haar="#e9e6df", haarart="zurueck", braue="#e9e6df", brauedick=1., schnurr=None, stoppeln=None,
          auge=.0255, falten=1., ringe=.5, hoehle=1., breit=1., lang=1., adern=0., name="kopf")
TB, TH, Z0, ZH, Y0 = 4096, 2048, -.27, .45, .012


def rgb8(h, a=255): h = h.lstrip("#"); return skia.Color(int(h[:2], 16), int(h[2:4], 16), int(h[4:6], 16), a)


def kurve(P, n=48, zu=False):
    """weiche Kurve durch die Punkte (Catmull-Rom)"""
    P = np.asarray(P, float)
    if len(P) == 2: return P[0] + (P[1] - P[0]) * np.linspace(0, 1, n)[:, None]
    Q = np.concatenate([P[-1:], P, P[:2]]) if zu else np.concatenate([[2 * P[0] - P[1]], P, [2 * P[-1] - P[-2]]]); m = len(P) if zu else len(P) - 1; t = np.linspace(0, m, n, endpoint=not zu); i = np.minimum(t.astype(int), m - 1); u = (t - i)[:, None]
    a, b, c, d = Q[i], Q[i + 1], Q[i + 2], Q[i + 3]; return .5 * (2 * b + (c - a) * u + (2 * a - 5 * b + 4 * c - d) * u ** 2 + (3 * b - a - 3 * c + d) * u ** 3)


class Haut:
    """zeichnet auf die abgewickelte Kopfhaut: Angaben in Metern (x, z) von vorn oder (Winkel in Grad, z) seitlich"""
    def __init__(s, bvh, grund):
        s.bvh = bvh; s.dick = 1.45; s.f = skia.Surface(TB, TH); s.c = s.f.getCanvas(); s.c.clear(rgb8(grund))
    def px(s, w, z): return (.5 + math.radians(w) / (2 * math.pi)) * TB, (1 - (z - Z0) / ZH) * TH
    def vorn(s, x, z):
        h = s.bvh.ray_cast(Vector((x, -1, z)), Vector((0, 1, 0))); y = h[0].y if h[0] is not None else -.05; return math.degrees(math.atan2(x, -(y - Y0)))
    def fleck(s, x, z, r, farbe, a, weich=.6, winkel=False, zz=1.):
        w = x if winkel else s.vorn(x, z); u, v = s.px(w, z); q = r / ZH * TH; p = skia.Paint(AntiAlias=True, Color=rgb8(farbe, int(255 * a)), MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, q * weich * .5)); s.c.save(); s.c.translate(u, v); s.c.scale(1.35, zz); s.c.drawCircle(0, 0, q, p); s.c.restore()
    def strich(s, P, d=1.6, farbe="#1a0d16", a=1., spitz=.7, winkel=False, n=44, vorne=0.):
        """d = Dicke in mm in der Mitte, läuft an beiden Enden spitz zu; vorne > 0: Anfang bleibt dick"""
        Q = kurve(P, n); q = np.array([s.px(w if winkel else s.vorn(w, z), z) for w, z in Q]); T = np.gradient(q, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True) + 1e-9; N = np.stack([-T[:, 1], T[:, 0]], 1); t = np.linspace(0, 1, n)
        b = np.sin(np.pi * np.clip(vorne * .5 + t * (1 - vorne * .5), 0, 1)) ** spitz * d * s.dick / 1000 / ZH * TH / 2; o = np.concatenate([q + N * b[:, None], (q - N * b[:, None])[::-1]]); pf = skia.Path(); pf.addPoly([skia.Point(float(x), float(y)) for x, y in o], True); s.c.drawPath(pf, skia.Paint(AntiAlias=True, Color=rgb8(farbe, int(255 * a))))
    def schraff(s, x0, z0, x1, z1, lang, n, d=1.1, neig=-.55, a=.8, seed=1):
        """kurze gleichlaufende Striche von (x0, z0) nach (x1, z1)"""
        r = np.random.default_rng(seed)
        for i in range(n):
            t = (i + .5) / n; x, z = x0 + (x1 - x0) * t, z0 + (z1 - z0) * t; l = lang * r.uniform(.6, 1.1) * (.55 + .45 * math.sin(math.pi * t)); s.strich([(x, z), (x + l * .45 + r.normal(0, .0005), z + l * neig * .5), (x + l * .9, z + l * neig)], d * r.uniform(.7, 1.1), a=a)
    def speichern(s, name): os.makedirs(TEX, exist_ok=True); p = TEX + name + ".png"; s.f.makeImageSnapshot().save(p, skia.kPNG); return p


def straehnen(name, W, R, m, eltern, seiten=7, nummer=0):
    """viele spitz zulaufende Strähnen als ein Netz: W = Liste von Punktfolgen, R = größte Dicke je Strähne"""
    V, Q, n0 = [], [], 0
    for P, r in zip(W, R):
        P = np.asarray(P, float); t = np.linspace(0, 1, len(P)); v, q = B.rohr_netz(P, r * np.maximum(.06, np.sin(np.pi * np.clip(.16 + .84 * t, 0, 1)) ** .75), seiten); V.append(v); Q.append(q + n0); n0 += len(v)
    V, Q = np.concatenate(V), np.concatenate(Q); me = bpy.data.meshes.new(name); me.from_pydata(V.tolist(), [], [tuple(dict.fromkeys(q)) for q in Q.tolist()]); me.polygons.foreach_set("use_smooth", np.ones(len(me.polygons), bool)); me.update(); o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o)
    for x in (m if isinstance(m, (list, tuple)) else [m]): me.materials.append(x)
    if isinstance(m, (list, tuple)):
        je = [len(B.rohr_netz(P, r, seiten)[1]) for P, r in zip(W, R)]; idx = np.concatenate([np.full(k, i % len(m)) for i, k in enumerate(je)]); me.polygons.foreach_set("material_index", idx.astype(np.int32)[:len(me.polygons)])
    o.parent = eltern; o.pass_index = nummer; return o


class Kopf:
    def __init__(s, name, spec, eltern, nr=10, fein=.0032):
        s.n, s.q = name, {**GR, **spec}; q = s.q; s.nr = nr; s.wurzel = B.leer(name, (0, 0, 0), eltern); s.wurzel.rotation_mode = "YXZ"; al, vo, br = q["alt"], q["voll"], q["breit"]; k = q["kinn"]; r = q["auge"]; s.ax, s.ay, s.az = .0395 * br, -.0745, .012
        G = [ell((0, .030, .052), (.100 * br, .120, .106)), ell((0, -.012, -.030), (.084 * br + .004 * vo, .096, .118)), ell((0, -.030, -.094), ((.070 + .016 * vo) * br, .074, .054))]
        for x in (-1, 1): G += [ell((x * (.055 + .006 * vo) * br, -.074, -.022), (.033 + .006 * vo, .031 + .004 * vo, .026 + .006 * vo)), ell((x * (.054 + .010 * vo) * br, -.048, -.082 - .006 * al), (.030 + .014 * vo + .006 * al, .036 + .006 * vo, .036 + .008 * vo + .008 * al))]
        f = zus(.030, *G); f = zus(.016, f, ell((0, -.094, -.128), (.032 * k, .025 * k, .022 * k)), ell((0, -.086, -.078), (.046, .031, .034)), kap((-.064 * br, -.082, .040), (-.010, -.101, .034), .015, .0145), kap((.010, -.101, .034), (.064 * br, -.082, .040), .0145, .015))
        if vo > .4: f = zus(.022, f, ell((0, -.030, -.150), (.072, .070, .030 + .012 * vo)))                                     # Doppelkinn
        h = q["hoehle"]; f = weg(.012, f, *[ell((x * s.ax, -.113, .010), (.0325 * br, .0275 * h, .0225)) for x in (-1, 1)]); n = q["nase"]
        N = zus(.011, kap((0, -.104, .026), (0, -.136 - .010 * (n - 1), -.030), .0105, .0145 * n), ell((0, -.143 - .014 * (n - 1), -.037), (.0205 * n, .0190 * n, .0175 * n)), *[ell((x * .0195 * n, -.125, -.042), (.0128 * n, .0150, .0115 * n)) for x in (-1, 1)]); N = weg(.003, N, *[ell((x * .0098 * n, -.139 - .010 * (n - 1), -.0555 - .003 * (n - 1)), (.0056, .0085, .0062)) for x in (-1, 1)]); f = zus(.010, f, N)
        o = q["ohr"]
        for x in (-1, 1):
            c = np.array((x * .104 * br, .016, -.004)); W = [(0, -.012, -.040), (.012, .010, -.034), (.018, .022, -.008), (.018, .022, .020), (.012, .008, .040), (.006, -.012, .036), (.002, -.018, .016)]; W = [c + np.array((x * a * o, b * o, d * o)) for a, b, d in W]
            f = zus(.006, f, ell(c + (x * .006, .004, 0), (.007, .023 * o, .037 * o), (0, 0, -x * 24)), *[kap(W[i], W[i + 1], .0062 * o) for i in range(6)], ell(c + (x * .004, -.008, -.044 * o), (.008, .012, .012 * o)))
        f = zus(.018, f, kap((0, .030, -.10), (0, .046, -.27), .050 + .012 * vo, .056 + .012 * vo)); s.form = f
        s.haut = knete(name + "_haut", f, None, fein, s.wurzel); s.haut.pass_index = nr; me = s.haut.data; co = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get("co", co); s.V0 = co.reshape(-1, 3).copy()
        V, Q = B.netz(f, .007); s.bvh = BVHTree.FromPolygons([tuple(v) for v in V.tolist()], [tuple(p) for p in Q.tolist()])
        li = np.empty(len(me.loops), np.int32); me.loops.foreach_get("vertex_index", li); w = np.arctan2(s.V0[:, 0], -(s.V0[:, 1] - Y0)) / (2 * np.pi) + .5; u = w[li].reshape(-1, 4); u = np.where((u.max(1, keepdims=True) - u.min(1, keepdims=True) > .5) & (u < .5), u + 1, u); v = (s.V0[li, 2] - Z0) / ZH
        L = me.uv_layers.new(name="UVMap"); L.data.foreach_set("uv", np.stack([u.ravel(), v], 1).astype(np.float32).ravel()); me.materials.append(mat("#ffffff", .55, .10, 90, bild=s.malen(), name=name + "_hautm")); s.hautmat = me.materials[0]
        s.augen_bauen(r); s.haare(); s.brauen_bauen(); s.mund_bauen(); s.alle = [o for o in bpy.data.objects if o.name.startswith(name)]; s.pose()

    # ---------------------------------------------------------------- Haut
    def malen(s):
        q = s.q; H = Haut(s.bvh, q["haut"]); s.H = H; f, al = q["falten"], q["alt"]; st, fl = H.strich, H.fleck; ax, az = s.ax, s.az; ro, ti = q["rot"], q["tief"]
        for x in (-1, 1):
            fl(x * .060, -.030, .034, ro, .42, .9); fl(x * 90, -.004, .050, ro, .40, .7, True); fl(x * ax, az - .004, .030, ti, .30 + .4 * q["ringe"], .8, zz=.85); fl(x * .072, -.062, .030, ti, .22, 1.)
        fl(0, -.040, .021 * q["nase"], ro, .55, .7); fl(0, -.095, .020, ti, .25, .8, zz=.6); fl(0, -.20, .06, ti, .45, 1., True, 1.); fl(-60, -.20, .07, ti, .4, 1., True); fl(60, -.20, .07, ti, .4, 1., True)
        if q["stoppeln"]:
            r = np.random.default_rng(5); fl(0, -.110, .045, q["stoppeln"], .30, .9, zz=.8)
            for x in (-1, 1): fl(x * 48, -.090, .045, q["stoppeln"], .30, .9, True); fl(x * 74, -.045, .028, q["stoppeln"], .26, .9, True)
            for i in range(1500):
                w = r.uniform(-88, 88); z = r.uniform(-.165, -.052 + .0003 * abs(w)); 
                if abs(w) < 24 and -.094 < z < -.070: continue
                if abs(w) < 30 and z > -.062: continue
                l = r.uniform(.0014, .0032); st([(w, z), (w + r.normal(0, .8), z - l)], r.uniform(.5, .9), q["stoppeln"], .75, .4, True, 6)
        for x in (-1, 1):                                                        # Augen, Nase, Mund: Grundlinien
            st([(x * (ax - .030), az + .004), (x * (ax - .012), az + .0235), (x * (ax + .010), az + .0245), (x * (ax + .030), az + .008)], 1.7)                       # Lidfalte
            st([(x * (ax - .026), az - .010), (x * (ax - .010), az - .0245), (x * (ax + .012), az - .0255), (x * (ax + .030), az - .010)], 1.4, a=.9)                 # Unterlid
            if q["ringe"] > .2: st([(x * (ax - .030), az - .014), (x * (ax - .010), az - .034), (x * (ax + .016), az - .036), (x * (ax + .034), az - .020)], 1.5 * q["ringe"] + .5, a=.85); st([(x * (ax - .020), az - .036), (x * (ax + .002), az - .044), (x * (ax + .024), az - .038)], 1.1 * q["ringe"] + .3, a=.6)
            n = q["nase"]; st([(x * .0135 * n, -.028), (x * .0265 * n, -.034), (x * .0330 * n, -.045), (x * .0240 * n, -.055)], 2.0); st([(x * .004, -.056 - .003 * (n - 1)), (x * .012 * n, -.0595), (x * .020 * n, -.0545)], 2.2)
            st([(x * .013, .034), (x * .010, .014), (x * .0135, -.012)], 1.0, a=.55)                                                                                    # Nasenrücken
            if f > .3: st([(x * .034 * n, -.040), (x * .050, -.060), (x * .058, -.084), (x * .056, -.106)], 2.0 * f, vorne=.5); st([(x * .046, -.078), (x * .052, -.092), (x * .049, -.108)], 1.2 * f, a=.7)
            H.schraff(x * .060 if x > 0 else -.082, -.058, x * .078 if x > 0 else -.064, -.090, .013, 7, 1.0, -.6, .55, 3 + x)
            st([(x * 84, .032), (x * 94, .034), (x * 100, .010), (x * 95, -.018), (x * 90, -.030)], 1.6, winkel=True); st([(x * 89, .016), (x * 94, .004), (x * 90, -.014)], 1.3, winkel=True, a=.8)
        st([(-.016, -.109), (0, -.112), (.016, -.109)], 1.7); st([(-.010, -.128), (0, -.1245), (.010, -.128)], 1.0, a=.6); st([(-.0035, -.060), (-.0042, -.068)], .9, a=.5); st([(.0035, -.060), (.0042, -.068)], .9, a=.5)
        if al > .3:                                                              # Alter: Stirnfalten, Krähenfüße, Zornesfalte, Hals, Flecken
            r = np.random.default_rng(3)
            for i, z in enumerate((.066, .080, .094, .107)): b = .058 - .007 * i; st([(-b, z - .006 + r.normal(0, .001)), (-b * .5, z + .0025), (0, z - .0015), (b * .5, z + .0025), (b, z - .006 + r.normal(0, .001))], (1.7 - .22 * i) * al, a=.85)
            for x in (-1, 1):
                st([(x * .0065, .030), (x * .0085, .046), (x * .007, .058)], 1.5 * al); 
                for j, (dz, l) in enumerate(((.010, .020), (.001, .024), (-.009, .021), (-.017, .016))): st([(x * (ax + .031), az + dz * .55), (x * (ax + .031 + l * .5), az + dz * 1.0), (x * (ax + .031 + l), az + dz * 1.7)], 1.3 * al, a=.85, vorne=.4)
                st([(x * .060, -.018), (x * .072, -.034), (x * .078, -.054)], 1.2 * al, a=.6); st([(x * .034, -.118), (x * .046, -.108), (x * .060, -.112)], 1.5 * al, a=.75)
                st([(x * 14, -.150), (x * 17, -.180), (x * 14, -.220)], 1.8 * al, winkel=True, a=.7); st([(x * 30, -.146), (x * 36, -.170), (x * 34, -.200)], 1.5 * al, winkel=True, a=.6)
            for i in range(9): fl(r.uniform(-70, 70), r.uniform(.070, .140), r.uniform(.002, .0055), "#a8663f", .55, .3, True)
        if q["adern"]:
            for x in (-1, 1): st([(x * 58, .040), (x * 62, .056), (x * 56, .070), (x * 60, .088)], 1.3, "#7a4a6a", .5 * q["adern"], winkel=True)
        for w in np.linspace(-150, 150, 15): st([(w, -.172), (w + 4, -.200), (w + 2, -.235)], 1.0, winkel=True, a=.35)
        return H.speichern(s.n)

    # ---------------------------------------------------------------- Augen
    def augen_bauen(s, r):
        q = s.q; n = s.n; we, sw = mat(q.get("weiss", "#f6f1e2"), .22, 0), mat("#0c0a10", .2, 0); ir, rd = mat(q["iris"], .3, 0), mat("#161018", .3, 0); ld = mat(q["lid"] or q["haut"], .55, .06, 90); wk = np.linspace(0, np.pi / 2, 14); s.augen = []; s.r = r
        for x in (-1, 1):
            e = B.leer(f"{n}_auge{x}", (x * s.ax, s.ay, s.az), s.wurzel); a = B.kugel(f"{n}_weiss{x}", r, we, eltern=e, n=48); a.pass_index = s.nr + 2; p = B.leer(f"{n}_blick{x}", (0, 0, 0), e)
            def kappe(nm, w0, h, m, pi): o = B.dreh(f"{n}_{nm}{x}", [(max(0, r * h * math.sin(a)), r * h * math.cos(a)) for a in np.linspace(0, w0, 12)], m, eltern=p, rot=(90, 0, 0), n=56, zu=False); o.pass_index = pi; return o
            kappe("rand", .475, 1.006, rd, s.nr + 2); kappe("iris", .415, 1.014, ir, s.nr + 2); pu = B.leer(f"{n}_pu{x}", (0, 0, 0), p); o = kappe("pupille", .19, 1.022, sw, s.nr + 2); o.parent = pu
            if q.get("blut"):
                g_ = np.random.default_rng(4 + x); av = mat("#c8382e", .4, 0)
                for j in range(int(q["blut"])):
                    w0 = j * 2 * np.pi / q["blut"] + g_.uniform(-.2, .2); P_ = []
                    for l in np.linspace(1.25, .56 + g_.uniform(0, .22), 9): w0 += g_.normal(0, .07); P_.append((r * 1.004 * math.sin(l) * math.cos(w0), -r * 1.004 * math.cos(l), r * 1.004 * math.sin(l) * math.sin(w0)))
                    o = B.rohr(f"{n}_ader{x}{j}", P_, np.linspace(.00105, .0003, 9), av, e, 5); o.pass_index = s.nr + 2
            gl = B.kugel(f"{n}_licht{x}", r * .115, licht_mat("#ffffff", 3.), (-r * .20, -r * .97, r * .24), p, 12); gl.pass_index = s.nr + 2; L = []
            for ob in (1, -1):
                d = B.leer(f"{n}_lid{x}{ob}", (0, 0, 0), e); P = [(r * 1.10 * math.cos(a), ob * r * 1.10 * math.sin(a)) for a in wk]; P = [(r * 1.0, 0)] + P[:-1] + [(0, ob * r * 1.10)]; o = B.dreh(f"{n}_lidform{x}{ob}", P, ld, eltern=d, n=36, zu=False); o.pass_index = s.nr + 1; L.append(d)
            s.augen.append((x, e, p, pu, L, gl))

    # ---------------------------------------------------------------- Haare, Brauen, Bart
    def _auf(s, p, hoch=0.):
        h = s.bvh.find_nearest(Vector(p)); return np.array(h[0]) + np.array(h[1]) * hoch, np.array(h[1])

    def _fluss(s, start, feld, schritte, lang, hoch, r=None, streu=0.):
        """Strähne, die der Kopfform folgt: feld(p) = gewünschte Richtung, hoch = Abstand von der Haut (Anfang → Ende)"""
        P = []; p, n = s._auf(start); v = None
        for i in range(schritte):
            u = i / (schritte - 1); q, n = s._auf(p); P.append(q + n * (hoch[0] + (hoch[1] - hoch[0]) * u)); d = np.array(feld(q), float); d -= n * (d @ n); d /= np.linalg.norm(d) + 1e-9
            if r is not None and streu: d += r.normal(0, streu, 3)
            v = d if v is None else .55 * v + .45 * d; p = q + v / (np.linalg.norm(v) + 1e-9) * lang / schritte
        return np.array(P)

    def haare(s):
        q = s.q; art = q["haarart"]; r = np.random.default_rng(11); h = q["haar"]; g = s.wurzel; ab = lambda f: "#" + "".join(f"{max(0, min(255, int(int(h.lstrip('#')[i:i + 2], 16) * f))):02x}" for i in (0, 2, 4)); M = [mat(ab(f), .6, 0) for f in (1., .86, .94)]; W, R = [], []
        if art == "zurueck":                                                     # alter Mann: Geheimratsecken, nach hinten gekämmt, voll an den Seiten
            haube = knete(s.n + "_haube", nur(F_schale(s.form, .004), zus(.03, ell((0, .062, .062), (.112 * q["breit"], .108, .108)), ell((0, .060, -.02), (.118 * q["breit"], .070, .060)))), M[1], .005, g); haube.pass_index = s.nr + 4
            for i in range(230):
                w = r.uniform(-1, 1); seite = i % 2 != 0
                if seite: x = 1 if i % 4 == 1 else -1; st = (x * .11, r.uniform(-.022, .080), r.uniform(-.010, .092)); fe = lambda p, x=x: (0, 1., -.30 - 5. * max(0, p[1] - .02))
                else: st = (w * .072, -.060 + .035 * abs(w) + r.uniform(-.008, .05), .150); fe = lambda p, w=w: (w * .25, 1., .2 - 3. * max(0, p[1] - .06))
                W.append(s._fluss(st, fe, 11, r.uniform(.085, .145), (.000, .008 + .012 * r.random()), r, .05)); R.append(r.uniform(.0045, .0085))
        elif art == "wirr":                                                      # ungekämmter Mann
            haube = knete(s.n + "_haube", nur(F_schale(s.form, .006), zus(.02, ell((0, .040, .092), (.115, .125, .088)), ell((0, .075, .010), (.115, .075, .085)))), M[1], .005, g); haube.pass_index = s.nr + 4
            for i in range(300):
                a = r.uniform(0, 2 * np.pi); z = r.uniform(.045, .150) if math.sin(a) < -.2 else r.uniform(-.030, .150); rr = math.sqrt(max(.02, 1 - ((z - .05) / .108) ** 2)); st = (math.cos(a) * .10 * rr, .03 + math.sin(a) * .12 * rr, z)
                if st[1] < -.045 and z < .098: st = (st[0], st[1], .098 + r.uniform(0, .02))
                dr = r.normal(0, .55, 3); fe = lambda p, d=dr: (d[0] + .5 * p[0] / .1, d[1] + (-.75 if p[1] < 0 else .8), -.55 + d[2]); W.append(s._fluss(st, fe, 9, r.uniform(.055, .105), (.002, .012 + .024 * r.random()), r, .08)); R.append(r.uniform(.0040, .0070))
        elif art in ("glatt", "dutt"):                                           # voller Haaransatz, streng nach hinten gekämmt; dutt: mit Knoten am Hinterkopf
            br = q["breit"]; haube = knete(s.n + "_haube", nur(F_schale(s.form, .006), zus(.03, ell((0, .050, .078), (.112 * br, .122, .098)), ell((0, .070, -.01), (.116 * br, .068, .066)))), M[1], .005, g); haube.pass_index = s.nr + 4
            for i in range(230):
                w = r.uniform(-1, 1)
                if i % 3 == 0: x = 1 if i % 2 else -1; y_ = r.uniform(-.034, .095); st = (x * .11, y_, r.uniform(.056, .095) if y_ < .058 else r.uniform(-.034, .090)); fe = lambda p: (0, 1., -.12 - 2.5 * max(0, p[1] - .06))
                else: st = (w * .084, -.074 + .030 * w * w + r.uniform(-.006, .06), .128 - .02 * w * w); fe = lambda p, w=w: (w * .15, 1., .3 - 3. * max(0, p[1] - .05))
                W.append(s._fluss(st, fe, 11, r.uniform(.05, .08) if i % 3 == 0 else r.uniform(.10, .17), (.001, .007 + .006 * r.random()), r, .02)); R.append(r.uniform(.0045, .0075))
            if art == "dutt": o = knete(s.n + "_dutt", zus(.012, *[ell((.030 * math.cos(a), .135 + .018 * math.sin(a * 2), .150 + .030 * math.sin(a)), (.026, .034, .024), (0, 0, math.degrees(a))) for a in np.linspace(0, 6.28, 7)[:6]], ell((0, .145, .150), (.040, .038, .040))), mat(h, .7, .5, 60), .005, g); o.pass_index = s.nr + 4
        elif art in ("kranz", "kurz"):                                           # nur Seiten und Hinterkopf (Halbglatze oder unter einer Mütze)
            hoch = .048 if art == "kranz" else .072; vorn = .0 if art == "kranz" else -.034; br = q["breit"]; haube = knete(s.n + "_haube", nur(F_schale(s.form, .004), ell((0, .078, .004), (.120 * br, .064 - vorn, .056 + hoch * .3))), M[1], .005, g); haube.pass_index = s.nr + 4
            for i in range(190): x = 1 if i % 2 else -1; y_ = r.uniform(vorn, .11); kot = art == "kurz" and i % 9 == 0; st = (x * .108, r.uniform(-.036, -.024), r.uniform(.020, .062)) if kot else (x * .11, y_, r.uniform(.050, hoch + .012) if y_ < .058 else r.uniform(-.036, hoch)); fe = (lambda p: (0, .15, -1.)) if kot else (lambda p: (0, 1., -.35 - 2.5 * max(0, p[1] - .06))); W.append(s._fluss(st, fe, 9, r.uniform(.018, .028) if kot else r.uniform(.035, .062), (.000, .005 + .006 * r.random()), r, .05)); R.append(r.uniform(.0040, .0070))
        elif art == "bob":                                                       # kinnlanges Haar mit Pony
            haube = knete(s.n + "_haube", nur(F_schale(s.form, .012), zus(.03, ell((0, .042, .084), (.118, .128, .098)), ell((0, .078, .0), (.122, .070, .110)))), M[1], .005, g); haube.pass_index = s.nr + 4
            for i in range(250):
                x = 1 if i % 2 else -1; th = math.radians(r.uniform(-34, 92)); c, sn = math.cos(th), math.sin(th); k_ = r.uniform(.94, 1.06)
                a = np.array((x * r.uniform(.004, .030), -.050 + .17 * r.random() * (.4 + .6 * (sn > 0)), .160 - .012 * r.random())); m = np.array((x * (.158 * c + .012) * k_, .022 + .158 * sn * k_, .115)); e = np.array((x * (.124 * c + .010) * k_, .012 + .134 * sn * k_, -.120 - .024 * r.random() + .012 * c)); W.append(B.bogen(a, m, e, 11)); R.append(r.uniform(.0058, .0095))
            for i in range(46): w = r.uniform(-1, 1); W.append(B.bogen((w * .040, -.018, .166), (w * .078, -.128, .150), (w * .078, -.112 + .022 * w * w, .052 + .010 * r.random()), 9)); R.append(r.uniform(.0050, .0080))
        if W: s.haar = straehnen(s.n + "_haare", W, R, M, g, 7, s.nr + 4)
        if q["schnurr"]:                                                         # Walrossbart: aus der Mitte unter der Nase nach außen und unten
            W, R = [], []; m = q["schnurr"]
            for i in range(96):
                x = 1 if i % 2 else -1; u = r.random() ** 1.15; a = np.array((x * (.000 + .026 * u), -.121 + .012 * u, -.0595 - .003 * r.random())); e = np.array((x * (.0095 + .054 * u + .006 * r.random()), -.114 + .032 * u, -.0735 - .013 * math.sin(math.pi * min(1, u * 1.25)) - .010 * u - .005 * r.random())); mi = (a + e) / 2 + (x * .006, -.014 - .006 * r.random(), .008); P = B.bogen(a, mi, e, 9)
                for j in range(9): c, nn = s._auf(P[j], .0055); P[j] = c if P[j][1] > c[1] else P[j]
                W.append(P); R.append(r.uniform(.0030, .0054) * m)
            s.bart = straehnen(s.n + "_bart", W, R, M, g, 7, s.nr + 5)

    def brauen_bauen(s):
        q = s.q; s.brauen = []; r = np.random.default_rng(8); m = mat(q["braue"], .6, 0); d = q["brauedick"]
        for x in (-1, 1):
            g = B.leer(f"{s.n}_braue{x}", (0, 0, 0), s.wurzel); W, R = [], []
            for i in range(15): t = i / 14; X = x * (-.024 + .050 * t); a = np.array((X, -.002 - .004 * math.sin(math.pi * t), -.004 + .007 * math.sin(math.pi * t * .8))); e = a + (x * (.010 + .006 * t), -.004 - .004 * r.random(), .009 * (1 - t * 1.1) + .002 * r.normal()); W.append(B.bogen(a, (a + e) / 2 + (0, -.003, .003), e, 6)); R.append(r.uniform(.0028, .0042) * d)
            o = straehnen(f"{s.n}_brauform{x}", W, R, m, g, 6, s.nr + 6); s.brauen.append((x, g))

    # ---------------------------------------------------------------- Mund
    def mund_bauen(s):
        s.mund = {}; g = s.wurzel; s.NX, s.NZ = 25, 7
        for t, f in (("mund", "#2a0a14"), ("zahn", "#efe4c4"), ("zunge", "#b8434c")):
            i, l = np.meshgrid(np.arange(s.NX - 1), np.arange(s.NZ - 1), indexing="ij"); a = (i * s.NZ + l).ravel(); o = B.objekt(f"{s.n}_{t}", np.zeros((s.NX * s.NZ, 3)), np.stack([a, a + s.NZ, a + s.NZ + 1, a + 1], 1), mat(f, .4, 0), g); o.pass_index = s.nr + (7 if t != "zahn" else 8); s.mund[t] = o
        for t in ("ol", "ul"): o = B.rohr(f"{s.n}_{t}", np.linspace((-.03, -.1, -.08), (.03, -.1, -.08), 25), .004, mat(s.q["lippe"], .45, 0), g, 8); o.pass_index = s.nr + 3; s.mund[t] = o

    def _y(s, x, z):
        h = s.bvh.ray_cast(Vector((x, -1, z)), Vector((0, 1, 0))); return h[0].y if h[0] is not None else -.09

    def pose(s, blick=(0, 0), lid=.2, lid_u=None, wut=0., braue=0., mund=None, schau=None, pupille=1., M=None, zucken=0.):
        """blick −1…1, lid 0 offen … 1 zu, wut −1 traurig … 1 zornig, braue Höhe; mund = dict(b Breite, o offen, k Mundwinkel hoch, z Höhe, x Versatz, zahn, zunge); schau = Weltpunkt (braucht M = Weltmatrix des Kopfes)"""
        if schau is not None and M is not None: v = M.inverted() @ Vector(schau) - Vector((0, s.ay, s.az)); blick = (max(-1., min(1., math.degrees(math.atan2(v.x, -v.y)) / 34)), max(-1., min(1., math.degrees(math.atan2(v.z, math.hypot(v.x, v.y))) / 28)))
        for x, e, p, pu, (ob, un), gl in s.augen:
            p.rotation_euler = (math.radians(-blick[1] * 28), 0, math.radians(blick[0] * 34)); pu.scale = (pupille, 1, pupille); l = lid[0 if x < 0 else 1] if isinstance(lid, (tuple, list)) else lid; u = .25 * l + .12 if lid_u is None else lid_u
            ob.rotation_euler = (math.radians(-66 + 78 * l + min(0, blick[1]) * -14), math.radians(x * wut * -14), 0); un.rotation_euler = (math.radians(62 - 58 * u), math.radians(x * 4), 0); gl.scale = (1 if l < .85 else .01,) * 3
        for x, g in s.brauen:
            X = x * (s.ax + .002 - max(0, wut) * .006); z = s.az + .036 + braue * .016 - max(0, wut) * .010; g.location = (X, s._y(X, z) - .003, z); g.rotation_euler = (0, math.radians(x * wut * 22 - x * 3), math.radians(x * 16))
        m = dict(b=.031, o=0., k=.0, z=-.083, x=0., zahn=False, zunge=False, schief=0., dick=1.); m.update(mund or {}); b, o, k, z0, x0, sc = m["b"], m["o"], m["k"], m["z"], m["x"], m["schief"]; f = lambda a: math.sqrt(max(0., 1 - abs(a) ** 2.3)); mi = lambda a: z0 + k * a * a - k * .35 + sc * a
        auf = lambda a: mi(a) + o * .30 * f(a) + .0008 * f(a); zu = lambda a: mi(a) - o * .70 * f(a) - .0008 * f(a); kiefer = o * .62
        d = np.clip((-s.V0[:, 2] - .080) / .030, 0, 1) * np.clip((-s.V0[:, 1] + .01) / .07, 0, 1) * np.clip((s.V0[:, 2] + .175) / .03, 0, 1)
        co = s.V0.copy(); co[:, 2] -= d * kiefer; co[:, 1] += d * kiefer * .25; s.haut.data.vertices.foreach_set("co", co.astype(np.float32).ravel()); s.haut.data.update()
        T = np.linspace(-1, 1, s.NX)
        def flaeche(ob, u, v, hub, bb):
            V = np.zeros((s.NX, s.NZ, 3))
            for i, a in enumerate(T):
                x = x0 + a * bb; Y = s._y(x, mi(a))
                for l in range(s.NZ): z = u(a) + (v(a) - u(a)) * l / (s.NZ - 1); V[i, l] = (x, max(Y, s._y(x, z)) - hub if o < .004 else min(Y, s._y(x, z)) - hub, z)
            ob.data.vertices.foreach_set("co", V.astype(np.float32).ravel()); ob.data.update()
        flaeche(s.mund["mund"], zu, auf, .0016, b)
        for t, an in (("zahn", m["zahn"] and o > .005), ("zunge", m["zunge"] and o > .012)): s.mund[t].hide_render = not an
        if m["zahn"] and o > .005: flaeche(s.mund["zahn"], lambda a: auf(a) - min(.0085, o * .42) * (.35 + .65 * f(a)), auf, .0026, b * .90)
        if m["zunge"] and o > .012: flaeche(s.mund["zunge"], lambda a: zu(a * .7) + .0004, lambda a: zu(a * .7) + o * .34 * f(a), .0024, b * .62)
        for t, kv, vz in (("ol", auf, 1), ("ul", zu, -1)):
            P = [(x0 + a * b, s._y(x0 + a * b, kv(a)) - .0012, kv(a) + vz * .0022 * f(a)) for a in T]; B.rohr_neu(s.mund[t], P, [max(.0006, (.0024 if vz > 0 else .0033) * m["dick"] * f(a) ** .8) for a in T], 8)


def F_schale(form, d): return B.F(lambda p: form.f(p) - d, form.lo - d, form.hi + d)


OPA = dict(haut="#e6b595", rot="#d4655a", tief="#8d5058", alt=1., voll=.55, nase=1.28, ohr=1.22, haar="#efece4", braue="#f3f0e8", brauedick=1.35, schnurr=1.1, iris="#6fa3b8", ringe=.75, falten=1., adern=1., lippe="#b8604f", auge=.0245)
FREMDER = dict(haut="#d8ad92", rot="#bd6055", tief="#5c4668", alt=.0, voll=-.25, nase=1.02, ohr=1.02, haar="#33241f", haarart="wirr", braue="#2b1d1a", brauedick=1.0, stoppeln="#3a2a2e", iris="#7a5a34", blut=17, weiss="#f6e6dc", ringe=1., falten=.55, lippe="#a35a50", auge=.0270, breit=.95, kinn=1.05)
DICK = {**FREMDER, "voll": 1.05, "breit": 1.03, "falten": .4}
