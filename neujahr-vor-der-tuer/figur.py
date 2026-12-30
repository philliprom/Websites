"""Knetfiguren: Kopf, Haare und Körper aus verschmolzenen Formen, Augen mit Lidern, Mund als aufgelegte Knetform, biegsame Arme und Beine.

Figur(name, spec) baut die Figur mit Blick nach −y. pose(**werte) stellt sie für ein Bild ein; alles, was nicht genannt wird, steht auf Ruhe.
Handziele sind Weltkoordinaten (oder relativ zur Figur mit fig.bei(rechts, vor, hoch)).
"""
import math

import bpy
import numpy as np
from mathutils import Euler, Matrix, Vector
from mathutils.bvhtree import BVHTree

import bau as B
from bau import F, beulig, ell, kap, kas, knete, mat, nur, ring, weg, zus

GRUND = dict(haut="#e6a47c", kopf=(.19, .185, .215), kinn=(.165, .155, .12), backen=.06, nase=(.034, .05), ohr=1., hals=.075, hals_l=.27, haare=None, haar="#4a2c1a", brauen=None, braue_d=.0165,
             bart=None, bartfarbe=None, brille=None, auge=.062, auge_x=.072, auge_z=.042, iris="#1c1512", lidfarbe=None, breite=.20, tiefe=.15, bauch=0., hoch=1., pulli="#d79a1e", strick=95., pullibild=None, wieder=(3, 1),
             kragen=None, hose="#2f3f5e", schuhe="#5b3a26", hand=None, arm=.052, armfarbe=None, manschette=None, hut=None, hutfarbe="#d8322b", zusatz=(), sitz=False, hueft=.46, lippen=None, wimpern=False, nase_rot=False, kopfgross=1., weiss="#f7f4ec", ringe=None)


def eben(n, d):
    """Halbraum: innen dort, wo p·n < d"""
    n = np.asarray(n, float); n /= np.linalg.norm(n); return F(lambda p: p @ n - d, (-9, -9, -9), (9, 9, 9))


def _haare(art):
    if art == "strubbel":                                                        # zerzauster junger Mann
        k = nur(ell((0, .022, .035), (.205, .205, .212)), eben((0, -.55, -1), -.045), .02); r = np.random.default_rng(4); T = []
        for x, y, z, dx, dy, dz in [(-.12, -.10, .17, -.06, -.07, .05), (-.05, -.13, .20, -.03, -.09, .06), (.03, -.13, .205, .03, -.09, .075), (.10, -.11, .18, .07, -.06, .05), (-.15, .0, .16, -.08, .0, .06), (.15, .0, .16, .08, .01, .05),
                                    (0, -.02, .235, .01, -.03, .09), (-.08, .03, .22, -.05, .03, .08), (.08, .04, .22, .05, .04, .075), (0, .12, .2, 0, .07, .07), (-.17, .06, .06, -.05, .04, .0), (.17, .06, .06, .05, .04, .0)]:
            T.append(kap((x, y, z), (x + dx, y + dy, z + dz), .052, .016))
        return zus(.022, k, *T)
    if art == "locken":                                                          # Omas Dauerwelle
        r = np.random.default_rng(2); K = []
        for i in range(46):
            h = 1 - i / 45 * 1.35; w = i * 2.39996; q = math.sqrt(max(0, 1 - h * h)); d = np.array([q * math.cos(w), q * math.sin(w), h])
            if d[1] < -.45 and d[2] < .62 or d[1] < -.2 and d[2] < .1: continue
            c = d * (.205, .2, .225) + (0, .015, .02); K.append(ell(c, r.uniform(.046, .058)))
        return zus(.012, nur(ell((0, .03, .03), (.2, .2, .215)), eben((0, -.7, -1), -.06), .02), *K)
    if art == "wuschel":                                                         # du: dichte braune Locken, vorn fallen sie in die Stirn
        r = np.random.default_rng(6); K = []
        for i in range(66):
            h = 1 - i / 65 * 1.04; w = i * 2.39996; q = math.sqrt(max(0, 1 - h * h)); d = np.array([q * math.cos(w), q * math.sin(w), h])
            if d[1] < -.42 and d[2] < .60 or d[1] < -.12 and d[2] < .14: continue
            K.append(ell(d * (.202, .197, .226) + (0, .015, .030), r.uniform(.045, .061)))
        S_ = [ell((x, -.150 - .012 * math.cos(x * 9), .166 + .014 * math.sin(x * 40)), (.040, .036, .040)) for x in (-.125, -.075, -.025, .030, .080, .125)] + [ell((x, -.03 + .05 * (i % 2), .268 + .02 * math.cos(i * 2.)), .050) for i, x in enumerate((-.09, -.03, .03, .09))]
        return zus(.010, nur(ell((0, .03, .03), (.2, .2, .215)), eben((0, -.7, -1), -.06), .02), *K, *S_)
    if art == "kappe":                                                           # nur das, was unter einer Kappe hervorschaut
        W = np.radians(np.linspace(-24, 204, 14)); return zus(.02, *[ell((math.cos(w) * .188, math.sin(w) * .180 + .016, -.004 + .010 * math.sin(i * 2.3)), (.030, .030, .058)) for i, w in enumerate(W)], *[kap((x, -.178, .128), (x + .030, -.190, .098), .020, .010) for x in (-.050, -.020, .012, .040)])
    if art == "flaum":                                                           # Baby: eine einzige Tolle
        return zus(.010, kap((.0, -.10, .222), (.018, -.15, .268), .026, .018), kap((.018, -.15, .268), (.050, -.135, .285), .018, .008), kap((.0, -.10, .222), (-.030, -.13, .262), .022, .008))
    if art == "zottel":                                                          # 2020: ein Jahr nicht beim Friseur gewesen
        r = np.random.default_rng(8); k = nur(ell((0, .022, .035), (.212, .212, .220)), eben((0, -.50, -1), -.030), .02); T = [kap((math.cos(w) * .16, math.sin(w) * .16 + .02, .12), (math.cos(w) * .250 + r.uniform(-.02, .02), math.sin(w) * .235 + .02, -.17 + r.uniform(-.05, .03)), .058, .022) for w in np.radians(np.linspace(-32, 212, 15))]
        P = [kap((x, -.05, .215), (x * 1.5 + r.uniform(-.03, .03), -.185, .088 + r.uniform(-.01, .02)), .036, .013) for x in (-.11, -.06, -.01, .04, .09)] + [kap((x, .02, .23), (x * 1.6, .03 + r.uniform(-.05, .05), .315), .040, .012) for x in (-.09, -.02, .06)]
        return zus(.016, k, *T, *P)
    if art == "lang":                                                            # lange glatte Haare bis auf die Schultern, Pony
        a = weg(.03, zus(.05, ell((0, .02, .0), (.232, .222, .258)), kas((0, .10, -.20), (.215, .105, .22), .07)), kas((0, -.24, -.12), (.140, .20, .225), .06)); return zus(.02, a, kap((-.13, -.165, .125), (.06, -.195, .155), .044, .034), kap((.03, -.195, .160), (.15, -.14, .10), .04, .03))
    if art == "kranz":                                                           # Bernd: Haarkranz von Ohr zu Ohr, drei quer gelegte Strähnen
        W = np.radians(np.linspace(-38, 218, 15)); K = [ell((math.cos(w) * .200, math.sin(w) * .192 + .014, .045 + .018 * math.sin(i * 2.1)), (.040, .040, .062)) for i, w in enumerate(W)]
        U = [ell((math.cos(w) * .188, math.sin(w) * .182 + .012, -.035), (.036, .036, .055)) for w in W[3:-3]]
        return zus(.022, *K, *U, *[kap((-.186, y, .10), (-.02, y - .02, .2475), .012, .013) for y in (-.05, .0, .05)], *[kap((-.02, y - .02, .2475), (.15, y - .012, .165), .013, .006) for y in (-.05, .0, .05)])
    if art == "bob":                                                             # Gabi
        a = weg(.03, ell((0, .02, .0), (.235, .225, .262)), kas((0, -.24, -.10), (.135, .19, .20), .06), kas((0, 0, -.30), (.4, .4, .10), .02)); return zus(.02, a, kap((-.13, -.165, .13), (.05, -.19, .16), .045, .035), kap((.02, -.19, .165), (.15, -.14, .10), .04, .03))
    if art == "dutt":                                                            # Richterin
        return zus(.015, nur(ell((0, .02, .035), (.2, .2, .212)), eben((0, -.62, -1), -.06), .02), ell((0, .06, .27), (.088, .085, .075)), ring((0, .06, .225), .06, .02))
    if art == "kurz":                                                            # Kommissar, Seitenscheitel
        return zus(.02, nur(ell((0, .025, .035), (.203, .203, .212)), eben((0, -.55, -1), -.05), .015), kap((-.09, -.12, .185), (.13, -.10, .175), .038, .03), kap((-.07, -.03, .225), (.12, -.02, .205), .035, .03))
    if art == "zoepfe":
        a = nur(ell((0, .02, .035), (.203, .203, .214)), eben((0, -.62, -1), -.055), .015); return zus(.012, a, *[q for s in (-1, 1) for q in (ell((s * .235, .04, .05), .06), kap((s * .26, .04, .02), (s * .30, .03, -.10), .05, .02))])
    raise KeyError(art)


def _bart(art):
    if art == "schnurr": return zus(.012, *[kap((s * .012, -.218, -.062), (s * .085, -.185, -.09), .03, .014) for s in (-1, 1)], *[kap((s * .085, -.185, -.09), (s * .125, -.15, -.075), .014, .007) for s in (-1, 1)])
    if art == "voll":
        a = weg(.02, ell((0, -.025, -.125), (.19, .178, .15)), kas((0, 0, .11), (.4, .4, .165), .01)); return beulig(zus(.02, a, kap((-.07, -.2, -.065), (.07, -.2, -.065), .026)), .006, .07, 1)
    if art == "lang":                                                            # 2026: weißer Bart bis auf den Bauch
        a = weg(.02, ell((0, -.025, -.125), (.192, .180, .150)), kas((0, 0, .11), (.4, .4, .165), .01)); T = [kap((x * .8, -.150, -.20), (x * 1.0, -.218 - .012 * math.cos(x * 22), -.405 + abs(x) * .9), .062, .020) for x in (-.115, -.070, -.024, .024, .070, .115)]
        return beulig(zus(.022, a, *T, kap((-.075, -.202, -.062), (.0, -.214, -.052), .020, .026), kap((.0, -.214, -.052), (.075, -.202, -.062), .026, .020)), .006, .06, 1)
    if art == "kinnbart": return zus(.018, ell((0, -.150, -.163), (.040, .024, .026)), ell((0, -.143, -.196), (.024, .026, .036)))
    raise KeyError(art)


HAND = {
    "offen": zus(.016, ell((0, 0, -.045), (.044, .026, .05)), *[kap((x, 0, -.075), (x * 1.55, -.004, -.142 + abs(x) * .35), .0185, .0165) for x in (-.03, 0, .03)], kap((.03, -.006, -.03), (.072, -.02, -.075), .019, .016)),
    "faust": zus(.012, ell((0, -.002, -.047), (.046, .036, .046)), *[ell((x, -.03, -.055), (.0165, .02, .024)) for x in (-.03, 0, .03)], kap((.036, -.02, -.03), (.012, -.05, -.05), .0165, .015)),
    "zeigen": zus(.012, ell((0, -.002, -.045), (.045, .034, .043)), *[ell((x, -.028, -.055), (.0165, .02, .023)) for x in (0, .03)], kap((-.026, -.004, -.07), (-.03, -.004, -.165), .0195, .0165), kap((.036, -.02, -.03), (.012, -.046, -.05), .0165, .015)),
}


class Figur:
    def __init__(s, name, spec=None, fein=.0068):
        s.name, s.sp = name, {**GRUND, **(spec or {})}; q = s.sp; s.teile = []; H = mat(q["haut"], .5, .1, 60); s.haut = H; hc = q["haar"]
        s.wurzel = B.leer(name); s.rumpf = B.leer(name + "_rumpf", (0, 0, q["hueft"]), s.wurzel); s.kopf = B.leer(name + "_kopf", (0, 0, 0), s.rumpf); s.kopf.rotation_mode = "YXZ"
        # ---- Kopf
        k, j = q["kopf"], q["kinn"]; n, nl = q["nase"]; o = q["ohr"]; b = q["backen"]
        G = [ell((0, 0, .02), k), ell((0, -.02, -.10), j), *[ell((x * .098, -.105, -.065), (b, b * .8, b * .85)) for x in (-1, 1)]]
        kopf = zus(.045, *G); kopf = zus(.016, kopf, *[ell((x * (k[0] + .004), .012, -.005), (.026 * o, .042 * o, .056 * o)) for x in (-1, 1)], kap((0, .012, -.14), (0, .012, -q["hals_l"]), q["hals"], q["hals"] * (.80 if q["kragen"] else 1.08)))
        kopf = beulig(kopf, .0022, .12, 3); s.kopfnetz = knete(name + "_haut", kopf, H, fein, s.kopf); s.weich = [s.kopfnetz]; V, Q = B.netz(kopf, .012); flaechen = [V, Q]
        nase = B.knete(name + "_nase", ell((0, 0, 0), (n, nl * .8, n * .92)), mat("#d9604f" if q["nase_rot"] else q["haut"], .42, .08, 60), fein * .8, s.kopf, (0, -k[1] - nl * .28, -.022))
        if q["haare"]: knete(name + "_haare", beulig(_haare(q["haare"]), .003, .05, 5), mat(hc, .5, .35, 38), fein, s.kopf)
        if q["bart"]:
            f = beulig(_bart(q["bart"]), .002, .04, 6); s.weich.append(knete(name + "_bart", f, mat(q["bartfarbe"] or hc, .55, .35, 38), fein * .85, s.kopf))
            if q["bart"] in ("voll", "lang"): V2, Q2 = B.netz(f, .012); flaechen = [np.concatenate([V, V2]), np.concatenate([Q, Q2 + len(V)])]
        s.bvh = BVHTree.FromPolygons([tuple(v) for v in flaechen[0].tolist()], [tuple(p) for p in flaechen[1].tolist()])
        # ---- Augen: Kugel, Pupille (Kappe), Ober- und Unterlid (halbe Schalen)
        s.augen = []; r = q["auge"]; weiss, schwarz = mat(q["weiss"], .18, 0, glanz=.6), mat(q["iris"], .12, 0, glanz=1.); ld = mat(q["lidfarbe"] or q["haut"], .5, .08, 60); wk = np.linspace(0, np.pi / 2, 12)
        for x in (-1, 1):
            e = B.leer(f"{name}_auge{x}", (x * q["auge_x"], -k[1] * .80, q["auge_z"]), s.kopf); B.kugel(f"{name}_weiss{x}", r, weiss, eltern=e, n=56)
            p = B.leer(f"{name}_blick{x}", (0, 0, 0), e); w = np.linspace(0, .50, 13); B.dreh(f"{name}_pupille{x}", [(max(0, r * 1.012 * math.sin(a)), r * 1.012 * math.cos(a)) for a in w], schwarz, eltern=p, rot=(90, 0, 0), n=72, zu=False)     # rund, auch wenn die Kamera ganz nah ist
            L = []
            for ob in (1, -1):                                                   # halbe Schale, Drehachse x durch die Augenmitte
                d = B.leer(f"{name}_lid{x}{ob}", (0, 0, 0), e); P = [(r * 1.09 * math.cos(a), ob * r * 1.09 * math.sin(a)) for a in wk] ; P = [(r * 1.0, 0)] + P[:-1] + [(0, ob * r * 1.09)]
                B.dreh(f"{name}_lidform{x}{ob}", P, ld, eltern=d, n=32, zu=False); L.append(d)
            s.augen.append((x, e, p, L))
        if q["ringe"]:                                                          # Augenringe
            for x in (-1, 1): knete(f"{name}_ring{x}", zus(.012, *[kap((x * q["auge_x"] + a, -.2, q["auge_z"] - r * .80 - .006 * math.cos(a * 30)), (x * q["auge_x"] + a, -.1, q["auge_z"] - r * .80 - .006 * math.cos(a * 30)), .0115) for a in np.linspace(-.036, .036, 5)]) if False else nur(beulig(zus(.045, ell((0, 0, .02), np.array(k) + .0035), ell((0, -.02, -.10), np.array(j) + .0035), *[ell((y * .098, -.105, -.065), (b + .0035, b * .8 + .0035, b * .85 + .0035)) for y in (-1, 1)]), .0022, .12, 3), ell((x * q["auge_x"], -.17, q["auge_z"] - r * .92), (.050, .10, .020), (0, x * 8, 0)), .004), mat(q["ringe"], .5, .08, 60), .0042, s.kopf)
        # ---- Brauen
        s.brauen = []; bf = mat(q["brauen"] or hc, .6, .35, 38); bd = q["braue_d"]
        for x in (-1, 1):
            d = B.leer(f"{name}_braue{x}", (0, 0, 0), s.kopf); knete(f"{name}_brauform{x}", zus(.01, kap((-.042, 0, -.006), (0, -.006, .006), bd * .8, bd), kap((0, -.006, .006), (.042, 0, -.006), bd, bd * .8)), bf, .005, d); s.brauen.append((x, d))
        # ---- Mund: Fläche, Zähne, Zunge (Netze mit fester Form, je Bild neu gesetzt)
        s.mund = {}
        for t, f, gl in (("mund", "#3a0f10", .3), ("zahn", "#f4eede", .5), ("zunge", "#c9484a", .5)):
            nx, nz = 21, 7; i, l = np.meshgrid(np.arange(nx - 1), np.arange(nz - 1), indexing="ij"); a = (i * nz + l).ravel(); s.mund[t] = B.objekt(f"{name}_{t}", np.zeros((nx * nz, 3)), np.stack([a, a + nz, a + nz + 1, a + 1], 1), mat(f, .35, 0, glanz=gl), s.kopf)
        for i, o in enumerate(s.weich):                                          # Haut und Bart lassen sich ausbeulen (volle Backe, Schlucken)
            n = len(o.data.vertices); a, c = np.empty(n * 3, np.float32), np.empty(n * 3, np.float32); o.data.vertices.foreach_get("co", a); o.data.vertices.foreach_get("normal", c); s.weich[i] = (o, a.reshape(-1, 3), c.reshape(-1, 3))
        s._alt = None
        # ---- Körper
        br, ti, ba = q["breite"], q["tiefe"], q["bauch"]; S = mat(q["pulli"], .85, 0, strick=q["strick"]) if not q["pullibild"] else mat(q["pulli"], .85, .3, 120, bild=q["pullibild"], wieder=q["wieder"]); s.stoff = S
        k = [ell((0, 0, .18), (br, ti, .235)), kap((-br * .72, 0, .385), (br * .72, 0, .385), .078)]
        if ba: k.append(ell((0, -ba * .55, .15), (br + ba * .35, ti + ba * .62, .185)))
        lang = any(z.__name__ in ("robe",) for z in q["zusatz"])                   # Saum gerade abgeschnitten, darunter die Hose
        s.leib = knete(name + "_leib", zus(.07, *k) if lang else zus(.012, nur(zus(.07, *k, ell((0, 0, .03), (br * .97, ti * .97, .13))), eben((0, 0, -1), .022), .02), nur(ell((0, 0, .03), (br * 1.0 + .012, ti * 1.0 + .012, .14)), kas((0, 0, .0), (.5, .5, .030), .012), .012)), S, .009, s.rumpf)
        if not q["sitz"] and not lang: knete(name + "_hosenbund", zus(.03, ell((0, 0, .0), (br * .93, ti * .92, .11)), *[kap((x * .092, 0, .0), (x * .095, 0, -.09), .088, .084) for x in (-1, 1)]), mat(q["hose"], .85, .25, 110), .010, s.rumpf)
        if q["pullibild"]:
            u = s.leib.data.uv_layers.new(name="UVMap"); co = np.empty(len(s.leib.data.vertices) * 3, np.float32); s.leib.data.vertices.foreach_get("co", co); co = co.reshape(-1, 3); li = np.empty(len(s.leib.data.loops), np.int32); s.leib.data.loops.foreach_get("vertex_index", li)
            w = np.arctan2(co[li, 0], -co[li, 1]) / (2 * np.pi) + .5; u.data.foreach_set("uv", np.stack([w, co[li, 2] / .55], 1).astype(np.float32).ravel())
        if q["kragen"]: knete(name + "_kragen", zus(.010, ring((0, .008, .462), q["hals"] + .018, .026), kap((0, .003, .395), (0, .007, .452), q["hals"] * 1.08 + .014)), mat(q["kragen"], .8, 0, strick=q["strick"]), .006, s.rumpf)
        s.schulter = [(x, Vector((x * (br * .72 + .045), 0, .392))) for x in (-1, 1)]; ar = q["arm"]; A = mat(q["armfarbe"], .8, 0, strick=q["strick"]) if q["armfarbe"] else (S if not q["pullibild"] else mat(q["pulli"], .85, 0, strick=95.)); s.arme = []; HM = mat(q["hand"], .55, .1, 60) if q["hand"] else H
        for x, _ in s.schulter:
            t = B.rohr(f"{name}_arm{x}", np.linspace((0, 0, 0), (0, 0, -.4), 16), np.linspace(ar * 1.18, ar * .92, 16), A, n=18); man = B.rohr(f"{name}_bund{x}", np.linspace((0, 0, 0), (0, 0, -.03), 4), ar, mat(q["manschette"], .8, 0, strick=140.) if q["manschette"] else A, n=18)
            h = B.leer(f"{name}_hand{x}"); F_ = {a: knete(f"{name}_h{x}{a}", HAND[a], HM, .0052, h) for a in HAND}
            for o in F_.values(): o.scale.x = -x if x > 0 else 1                 # Daumen innen
            s.arme.append((x, t, man, h, F_))
        s.beine = []
        if not q["sitz"]:
            HO = mat(q["hose"], .85, .25, 110)
            for x in (-1, 1):
                t = B.rohr(f"{name}_bein{x}", np.linspace((0, 0, 0), (0, 0, -.4), 14), np.linspace(.082, .066, 14), HO, n=18); u = B.leer(f"{name}_fuss{x}"); knete(f"{name}_schuh{x}", weg(.01, zus(.02, ell((0, -.05, .045), (.062, .112, .052)), ell((0, .02, .06), (.056, .065, .06))), eben((0, 0, 1), 0)), mat(q["schuhe"], .4, .12, 60, glanz=.3), .007, u); s.beine.append((x, t, u))
        for z in q["zusatz"]: z(s)
        s.huete = {}
        for h in ([q["hut"]] if isinstance(q["hut"], str) else (q["hut"] or [])): s.huete[h] = _hut(s, h, q["hutfarbe"])
        s.alle = [o for o in bpy.data.objects if o.name == name or o.name.startswith(name + "_")]; s.pose()

    # ---------------------------------------------------------------- Rechnen
    def _m(s, ort, dreh, lehn, seit, stauch):
        W = Matrix.Translation(ort) @ Euler((0, 0, math.radians(dreh))).to_matrix().to_4x4(); h = s.sp["hoch"]
        R = W @ Matrix.Translation((0, 0, s.sp["hueft"] * h)) @ Euler((math.radians(lehn), math.radians(seit), 0)).to_matrix().to_4x4() @ Matrix.Diagonal((h / math.sqrt(stauch), h / math.sqrt(stauch), h * stauch, 1)); return W, R

    def bei(s, rechts, vor, hoch):
        """Punkt neben der Figur (aus ihrer Sicht rechts/vorn, Höhe über Boden)"""
        return s.W @ Vector((-rechts, -vor, hoch))

    def _beule(s, p, backe, kloss):
        """wie weit die Haut an den Punkten p (n, 3) nach außen gedrückt wird"""
        d = np.zeros(len(p))
        if backe: x = 1 if backe > 0 else -1; d += abs(backe) * (.060 * np.exp(-((p - (x * .108, -.118, -.086)) ** 2 * (1, 1, 1.15)).sum(-1) / (2 * .050 ** 2)) + .022 * np.exp(-((p - (-x * .108, -.118, -.086)) ** 2).sum(-1) / (2 * .045 ** 2)))
        if kloss: d += kloss[1] * .046 * np.exp(-(p[:, 0] ** 2 + (p[:, 2] - kloss[0]) ** 2 * 1.3) / (2 * .036 ** 2)) * np.clip(-p[:, 1] / .05, 0, 1)
        return d

    def _netzmund(s, o, zu, zo, b, x0, hub):
        nx, nz = 21, 7; t = np.linspace(-1, 1, nx); V = np.zeros((nx, nz, 3))
        for i, a in enumerate(t):
            x = x0 + a * b; u, v = zu(a), zo(a)
            for l in range(nz):
                z = u + (v - u) * l / (nz - 1); h = s.bvh.ray_cast(Vector((x, -1, z)), Vector((0, 1, 0))); y = h[0].y if h[0] is not None else -.1; V[i, l] = (x, y - hub, z)
                if s._jetzt[0] and h[0] is not None: V[i, l] += np.array(h[1]) * s._beule(np.array([h[0]]), *s._jetzt)[0]
        o.data.vertices.foreach_set("co", V.astype(np.float32).ravel()); o.data.update()

    def mundpunkt(s, x=0., z=-.118, vor=.004):
        """Punkt auf den Lippen in Weltkoordinaten (nach pose aufrufen)"""
        h = s.bvh.ray_cast(Vector((x, -1, z)), Vector((0, 1, 0))); y = h[0].y if h[0] is not None else -.15; return s.K @ (Vector((x, y - vor, z)) + (h[1] * float(s._beule(np.array([h[0]]), *s._jetzt)[0]) if h[0] is not None and s._jetzt[0] else Vector()))

    def kopfpunkt(s, x=0., y=0., z=.02): return s.K @ Vector((x, y, z))

    def zeig(s, an=True):
        for o in s.alle: o.hide_render = not an
        s.sichtbar = an

    # ---------------------------------------------------------------- Pose
    def pose(s, ort=(0, 0, 0), dreh=0., lehn=0., seit=0., stauch=1., kopf=(0, 0, 0), kopf_ort=(0, 0, 0), blick=(0, 0), lid=.22, lid_r=None, wut=0., braue=0., mund=None, backe=None, hand_l=None, hand_r=None, form_l="offen", form_r="offen",
             richt_l=None, richt_r=None, flaeche_l=None, flaeche_r=None, ellbogen=(1., .35, -.8), fuesse=None, hut=None, pupille=1., schau=None, kopf_zu=None, kloss=None, knie=None, ueber=0.):
        q = s.sp; s.wurzel.location = ort; s.wurzel.rotation_euler = (0, 0, math.radians(dreh)); s.W, s.R = s._m(ort, dreh, lehn, seit, stauch); h = q["hoch"]
        s.rumpf.location = (0, 0, q["hueft"] * h); s.rumpf.rotation_euler = (math.radians(lehn), math.radians(seit), 0); s.rumpf.scale = (h / math.sqrt(stauch), h / math.sqrt(stauch), h * stauch)
        if kopf_zu is not None:                                                  # Kopf dreht sich zum Punkt (Anteil kopf_zu[3], Vorgabe .8), kopf = Zugabe
            v = s.R.inverted() @ Vector(kopf_zu[:3]) - Vector((0, 0, .73)); a = kopf_zu[3] if len(kopf_zu) > 3 else .8; g_ = math.degrees(math.atan2(v.x, -v.y)) * a; n_ = math.degrees(math.atan2(v.z, math.hypot(v.x, v.y))) * a
            kopf = (kopf[0] - max(-35, min(35, n_)), kopf[1] + max(-75, min(75, g_)), kopf[2])
        g = q["kopfgross"]; s.kopf.scale = (g,) * 3; s.kopf.location = (kopf_ort[0], kopf_ort[1], .69 + .20 * (g - 1) + kopf_ort[2]); s.kopf.rotation_euler = Euler((math.radians(kopf[0]), math.radians(kopf[2]), math.radians(kopf[1])), "YXZ"); s.K = s.R @ Matrix.Translation(s.kopf.location) @ s.kopf.rotation_euler.to_matrix().to_4x4() @ Matrix.Scale(g, 4)
        if schau is not None:
            v = s.K.inverted() @ Vector(schau) - Vector((0, -q["kopf"][1] * .8, q["auge_z"])); blick = (max(-.86, min(.86, math.degrees(math.atan2(v.x, -v.y)) / 34)), max(-.70, min(.62, math.degrees(math.atan2(v.z, math.hypot(v.x, v.y))) / 32)))
        for x, e, p, (ob, un) in s.augen:
            p.rotation_euler = (math.radians(-blick[1] * 32), 0, math.radians(blick[0] * 34)); p.scale = (pupille, 1 + max(0, 1 - pupille) * .17, pupille); l = lid_r if (x < 0 and lid_r is not None) else lid
            ob.rotation_euler = (math.radians(-78 + 100 * l), math.radians(x * wut * -22), 0); un.rotation_euler = (math.radians(74 - 52 * l), 0, 0)
        for x, d in s.brauen:
            z = q["auge_z"] + q["auge"] + .026 + braue * .035 - max(0, wut) * .02; X = x * (q["auge_x"] + .004 - max(0, wut) * .008); hit = s.bvh.ray_cast(Vector((X, -1, z)), Vector((0, 1, 0))); y = (hit[0].y if hit[0] is not None else -.14) - .012
            d.location = (X, min(y, -.13), z); d.rotation_euler = (math.radians(-8), math.radians(x * wut * -26), math.radians(x * 20))
        m = dict(b=.055, o=0., k=.008, z=-.118, x=0., zahn=False, zunge=False, spitz=1.); m.update(mund or {}); b, o, k = m["b"], m["o"], m["k"]; z0 = m["z"]; f = lambda a: math.sqrt(max(0., 1 - abs(a) ** (2.2 * m["spitz"]))); dick = .0062
        mitte = lambda a: z0 + k * (a * a) * 1.6 - k * .5; s._jetzt = (backe or 0, kloss)
        if s._jetzt != s._alt:
            for ob_, V0, N0 in s.weich: ob_.data.vertices.foreach_set("co", (V0 + N0 * s._beule(V0, *s._jetzt)[:, None]).astype(np.float32).ravel()); ob_.data.update()
            s._alt = s._jetzt
        s._netzmund(s.mund["mund"], lambda a: mitte(a) - o * .62 * f(a) - dick * (.35 + .65 * f(a)), lambda a: mitte(a) + o * .38 * f(a) + dick * (.35 + .65 * f(a)), b, m["x"], .0035)
        for t, an in (("zahn", m["zahn"] and o > .012), ("zunge", m["zunge"] and o > .02)):
            s.mund[t].hide_render = not (an and getattr(s, "sichtbar", True))
            if an and t == "zahn": s._netzmund(s.mund[t], lambda a: mitte(a * .9) + o * .38 * f(a * .9) - min(.02, o * .3) * (.4 + .6 * f(a)), lambda a: mitte(a * .9) + o * .38 * f(a * .9) + .002, b * .9, m["x"], .0062)
            if an and t == "zunge": s._netzmund(s.mund[t], lambda a: mitte(a * .6) - o * .60 * f(a * .6), lambda a: mitte(a * .6) - o * .60 * f(a * .6) + o * .34 * f(a), b * .6, m["x"], .0055)
        for (x, S), (_, t, man, hd, F_) in zip(s.schulter, s.arme):
            zi, fo, ri, fl = (hand_l, form_l, richt_l, flaeche_l) if x > 0 else (hand_r, form_r, richt_r, flaeche_r); A = np.array(s.R @ S); Z = np.array(zi if zi is not None else s.R @ Vector((x * (q["breite"] + .10), -.03, .02))); L = .235 * h
            d = Z - A; D = np.linalg.norm(d) + 1e-9; D2 = min(D, 2 * L * .999); hh = math.sqrt(max(0., L * L - D2 * D2 / 4)); aus = np.array(s.W.to_3x3() @ Vector((x * ellbogen[0], ellbogen[1], ellbogen[2]))); aus -= d / D * (aus @ d / D); aus /= np.linalg.norm(aus) + 1e-9
            E = (A + Z) / 2 + aus * hh * 1.5 + np.array((0, 0, ueber)); P = B.bogen(A, E, Z, 16); ar = q["arm"] * h; B.rohr_neu(t, P, np.linspace(ar * 1.18, ar * .92, 16), 18); T = P[-1] - P[-3]; T /= np.linalg.norm(T); B.rohr_neu(man, np.linspace(Z - T * .012, Z + T * .016, 4), ar * np.array([.94, 1.06, 1.06, .94]), 18)
            r = Vector(ri).normalized() if ri is not None else Vector(T); fa = Vector(fl) if fl is not None else s.W.to_3x3() @ Vector((-x * .8, -.3, -.2)); fa = (fa - r * fa.dot(r)); fa = fa.normalized() if fa.length > 1e-4 else Vector((0, -1, 0)).cross(r).normalized(); ya, za = -fa, -r; xa = ya.cross(za)
            hd.matrix_world = Matrix.Translation(Z) @ Matrix((xa, ya, za)).transposed().to_4x4() @ Matrix.Diagonal((h, h, h, 1))
            for a, ob in F_.items(): ob.hide_render = a != fo or not getattr(s, "sichtbar", True)
        kl = min(1., h * 1.06)                                                   # Kinder haben schmalere Beine, sonst steht die Hose über den Pullisaum
        for x, t, u in s.beine:
            A = np.array(s.R @ Vector((x * .092, 0, .03))); Z = np.array((fuesse[0 if x < 0 else 1]) if fuesse else s.W @ Vector((x * .10 * kl, 0, 0))); K = (A + Z) / 2 + np.array(s.W.to_3x3() @ Vector((0, -1, 0))) * max(0., .235 * h * (q["hueft"] + .03) / .49 - np.linalg.norm(A - Z) * .5) * 1.6
            
            if knie: Kn = np.array(knie[0 if x < 0 else 1]); P = np.concatenate([np.linspace(A, Kn, 8), np.linspace(Kn, Z + (0, 0, .07 * kl), 7)[1:]]); P[1:-1] = (P[:-2] + 2 * P[1:-1] + P[2:]) / 4; P[1:-1] = (P[:-2] + 2 * P[1:-1] + P[2:]) / 4     # Sitzen: Oberschenkel bis zum Knie, dann hinunter zum Fuß
            else: P = B.bogen(A, K, Z + (0, 0, .07 * kl), 14)
            B.rohr_neu(t, P, np.linspace(.084, .066, 14) * kl, 18); u.matrix_world = Matrix.Translation(Z) @ s.W.to_3x3().to_4x4() @ Matrix.Diagonal(((1 + kl) / 2,) * 3 + (1,))
        for a, ob in s.huete.items():
            for o in ob: o.hide_render = not (getattr(s, "sichtbar", True) and (hut == a or hut is True))


# ------------------------------------------------------------------ Hüte und Zubehör
def _hut(s, art, farbe):
    n = s.name; vorher = set(bpy.data.objects)
    if art == "party":                                                           # Spitzhut mit Streifen und Bommel
        d = B.leer(n + "_hut", (.03, 0, .205), s.kopf, (-6, 10, 0)); W = [(.0, "#e23b3b"), (.33, "#f6c53a"), (.66, "#e23b3b")]
        for i in range(6): a, b = i / 6, (i + 1) / 6; B.dreh(f"{n}_hut{i}", [(.115 * (1 - a), .25 * a), (.115 * (1 - b) + 1e-4, .25 * b)], mat(farbe if i % 2 == 0 else "#f7d04a", .5, .1), eltern=d, n=36, zu=False)
        B.kugel(n + "_hutb", .034, mat("#fff3d6", .9, .8, 60), (0, 0, .255), d); B.dreh(n + "_hutr", [(.119, 0), (.123, .008), (.119, .016)], mat("#fff3d6", .7), eltern=d, n=36, zu=False)
    if art == "helm":                                                            # Einsatzhelm mit Visier
        knete(n + "_helm", weg(.02, ell((0, .015, .045), (.232, .232, .235)), kas((0, -.26, -.07), (.17, .2, .185), .05), kas((0, 0, -.27), (.4, .4, .16), .02)), mat("#23282f", .35, .08, glanz=.5), .007, s.kopf)
        knete(n + "_helmr", weg(.0, nur(ell((0, .015, .045), (.246, .25, .246)), kas((0, -.17, .125), (.25, .12, .034), .015), .0), ell((0, .015, .045), (.225, .23, .225))), mat("#12151a", .3, 0, glanz=.8), .006, s.kopf)
    if art == "muetze":                                                          # Strickmütze mit Bommel
        knete(n + "_muetze", nur(ell((0, .015, .05), (.215, .213, .225)), eben((0, -.25, -1), -.085), .01), mat(farbe, .9, 0, strick=110.), .007, s.kopf); knete(n + "_muetzr", ring((0, .012, .105), .197, .03, (-14, 0, 0)), mat(farbe, .9, 0, strick=150.), .007, s.kopf); B.kugel(n + "_muetzb", .05, mat("#f2ead8", .95, 1., 45), (0, .03, .29), s.kopf)
    if art == "kappe":                                                           # Schaffnermütze mit Schirm
        knete(n + "_kappe", zus(.02, ell((0, .01, .20), (.225, .225, .055)), nur(ell((0, .015, .05), (.206, .206, .215)), kas((0, 0, .15), (.3, .3, .05), .01), .01)), mat(farbe, .8, .2, 90), .007, s.kopf); knete(n + "_kapper", ring((0, .012, .125), .200, .017), mat("#c23a2e", .5, .1), .006, s.kopf); knete(n + "_kappes", nur(ell((0, -.13, .095), (.155, .135, .022), (14, 0, 0)), eben((0, 1, 0), -.10), .01), mat("#14161a", .25, 0, glanz=.8), .006, s.kopf)
    return [o for o in bpy.data.objects if o not in vorher and o.type == "MESH"]


def brille(farbe="#2a2320", r=.068, dick=.0065):
    def f(s):
        q = s.sp; y = -q["kopf"][1] * .80 - q["auge"] * .98; m = mat(farbe, .3, 0, glanz=.6)
        for x in (-1, 1): knete(f"{s.name}_glas{x}", ring((x * q["auge_x"], y, q["auge_z"] - .004), r, dick, (90, 0, 0)), m, .0032, s.kopf); B.rohr(f"{s.name}_buegel{x}", B.bogen((x * (q["auge_x"] + r), y + .004, q["auge_z"]), (x * .2, y + .06, q["auge_z"]), (x * .195, .02, .03), 8), dick * .8, m, s.kopf, 8)
        if q["auge_x"] - r < .006: knete(f"{s.name}_steg", kap((-.013, y - .002, q["auge_z"] + .026), (.013, y - .002, q["auge_z"] + .026), dick), m, .0026, s.kopf)     # Gläser berühren sich: kurzer glatter Steg darüber
        else: B.rohr(f"{s.name}_steg", B.bogen((-(q["auge_x"] - r) - .002, y, q["auge_z"] + .012), (0, y - .012, q["auge_z"] + .03), (q["auge_x"] - r + .002, y, q["auge_z"] + .012), 8), dick * .85, m, s.kopf, 8)
    return f


def kette(farbe="#f3ead7", r=.0125, n=17):
    def f(s):
        for i in range(n):
            a = math.pi * (i / (n - 1) * 1.16 - .08); x, y = math.cos(a) * .108, -math.sin(a) * .115 - .01; B.kugel(f"{s.name}_perle{i}", r, mat(farbe, .2, 0, glanz=1.), (x, y, .452 - .045 * math.sin(a)), s.rumpf, 14)
    return f


def krawatte(farbe="#7a2430", hemd="#e9e6df", unten=.25):
    def f(s):
        t = s.sp["tiefe"]; knete(s.name + "_hemd", nur(ell((0, -.02, .36), (.085, t * .99, .14)), kas((0, -.2, .36), (.2, .2, .2), .01)), mat(hemd, .7, .1), .006, s.rumpf); knete(s.name + "_krawatte", zus(.01, ell((0, -t * .82, .435), (.024, .02, .022)), kap((0, -t * .99, .40), (.004, -t * (1.12 if unten < .3 else 1.05), unten), .017, .03 if unten < .3 else .026)), mat(farbe, .5, .15), .005, s.rumpf)
        for x in (-1, 1): knete(f"{s.name}_revers{x}", kap((x * .07, -t * .62, .455), (x * .045, -t * 1.10, .27), .03, .018), s.stoff, .006, s.rumpf)
    return f


def robe(s):
    """schwarze Robe: weiter Rock nach unten, weißes Halstuch"""
    knete(s.name + "_robe", weg(.02, zus(.07, ell((0, 0, .08), (.215, .175, .24)), *[kap((x * .03, 0, .05), (x * .08, 0, -.42), .16, .19) for x in (-1, 1)]), kas((0, 0, -.56), (.7, .7, .13), .01)), s.stoff, .011, s.rumpf); t = s.sp["tiefe"]
    knete(s.name + "_tuch", zus(.012, *[ell((x, -t * .98 - .012 * i, .425 - .045 * i), (.045 - .004 * i, .022, .032)) for i, x in enumerate((0, .012, -.01, .006))]), mat("#f4f1ea", .8, .3, 50), .005, s.rumpf)


def rock(farbe):
    def f(s): knete(s.name + "_rock", weg(.02, zus(.06, ell((0, 0, .05), (.200, .155, .10)), *[kap((x * .03, 0, .02), (x * .07, 0, -.27), .135, .165) for x in (-1, 1)]), kas((0, 0, -.40), (.6, .6, .13), .01)), mat(farbe, .85, .25, 90), .011, s.rumpf)
    return f


def aufschrift(text, farbe="#f2f2f2", z=.27, h=.075, datei=None, hinten=False, breit=.27):
    def f(s): t = s.sp["tiefe"]; B.schrift(f"{s.name}_schrift{hinten}", text, mat(farbe, .6, 0), h, (0, (t if hinten else -t) * 1.08 - (.0 if hinten else .0), z), (90, 0, 180 if hinten else 0), s.rumpf, .006, datei, breit=breit)
    return f


def weste(farbe="#1b1f25"):
    def f(s):
        br, t = s.sp["breite"], s.sp["tiefe"]; m = mat(farbe, .7, .25, 90); knete(s.name + "_weste", nur(zus(.05, ell((0, 0, .2), (br * 1.09, t * 1.16, .25)), kap((-br * .5, 0, .385), (br * .5, 0, .385), .092)), kas((0, 0, .22), (br * 1.1, .4, .19), .05), .02), m, .008, s.rumpf)
        for i, x in enumerate((-.11, 0, .11)): B.kasten(f"{s.name}_tasche{i}", (.085, .045, .10), m, (x, -t * 1.13, .115), .014, s.rumpf)
    return f
