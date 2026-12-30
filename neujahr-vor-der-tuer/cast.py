"""Besetzung: alle Figuren als Knetfiguren (eigene Entwürfe). Jedes Jahr trägt eine Schärpe mit seiner Zahl."""
import math

import numpy as np
from mathutils import Matrix, Vector

import bau as B
import figur as K
from bau import beulig, ell, kap, kas, knete, licht_mat, mat, nur, ring, weg, zus
from figur import eben, kette, krawatte, rock

ANTON = __file__.rsplit("/", 1)[0] + "/assets/fonts/Anton-Regular.ttf"


# ------------------------------------------------------------------ Zubehör
def _rumpf(s, dazu):
    """Körperform der Figur, rundum um dazu dicker"""
    q = s.sp; br, ti, ba = q["breite"], q["tiefe"], q["bauch"]; k = [ell((0, 0, .18), (br + dazu, ti + dazu, .235 + dazu)), kap((-br * .72, 0, .385), (br * .72, 0, .385), .078 + dazu)]
    if ba: k.append(ell((0, -ba * .55, .15), (br + ba * .35 + dazu, ti + ba * .62 + dazu, .185 + dazu)))
    return zus(.07, *k)


def schaerpe(text, farbe="#c2272d", schrift="#fff3d6", hoehe=.040, kante="#e9c46a", ende=False, gr=.088, w=38., mitte=.245, schub=0.):
    """breites Band von der rechten Schulter zur linken Hüfte, jede Ziffer sitzt einzeln auf der Rundung"""
    def f(s):
        M = np.array((0, 0, mitte)); n = s.name; t = _rumpf(s, .013); innen = _rumpf(s, .002); m = mat(farbe, .55, .12, 70, glanz=.25)
        knete(n + "_band", weg(.0, nur(t, kas(M, (.8, .8, hoehe), .010, (0, w, 0)), .004), innen), m, .0062, s.rumpf)
        if kante: [knete(f"{n}_bk{k}", weg(.0, nur(_rumpf(s, .016), kas(M + (np.array((math.sin(math.radians(w)), 0, math.cos(math.radians(w)))) * k * (hoehe - .004)), (.8, .8, .0045), .002, (0, w, 0)), .001), innen), mat(kante, .35, 0, glanz=.5), .0046, s.rumpf) for k in (-1, 1)]
        g = _rumpf(s, .0165); c, q = math.cos(math.radians(w)), math.sin(math.radians(w)); L = schub + np.linspace(-.5, .5, len(text)) * gr * .56 * (len(text) - 1)
        for i, (z, l) in enumerate(zip(text, L)):
            x, h = l * c, M[2] - l * q - .004; Y = np.linspace(-.6, 0, 1200); P = np.stack([np.full(1200, x), Y, np.full(1200, h)], 1); y = Y[int(np.argmax(g.f(P) < 0))]; e = 1e-3; p = np.array((x, y, h)); G = np.array([(g.f((p + d)[None]) - g.f((p - d)[None]))[0] for d in np.eye(3) * e]); G /= np.linalg.norm(G)
            za = Vector(G); xa = Vector((c, 0, -q)); xa = (xa - za * xa.dot(za)).normalized(); ya = za.cross(xa); o = B.schrift(f"{n}_zahl{i}", z, mat(schrift, .5, 0), gr, (0, 0, 0), (0, 0, 0), s.rumpf, .004, ANTON); o.matrix_local = Matrix.Translation(p) @ Matrix((xa, ya, za)).transposed().to_4x4()
        if ende:                                                                 # loses Stück Klopapier, das an der Hüfte hängt
            br, ti = s.sp["breite"], s.sp["tiefe"]; P = [(br * .86, -ti * .62, .06), (br * .98, -ti * .80, -.02), (br * .92, -ti * .84, -.12), (br * 1.02, -ti * .86, -.22), (br * .94, -ti * .88, -.30)]
            V = [(x + d * .042, y - .002, z) for x, y, z in P for d in (-1, 1)]; o = B.objekt(n + "_zipfel", V, [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(len(P) - 1)], mat("#fbf8f0", .95, .2, 60), s.rumpf)
    return f


def kopfhoerer(farbe="#23242c", licht="#3dff8a"):
    """Headset über den Locken, Mikro mit grünem Licht"""
    def f(s):
        n = s.name; m = mat(farbe, .35, .04, glanz=.5); W = np.radians(np.linspace(4, 176, 26)); B.rohr(n + "_hb", [(math.cos(w) * .262, .018, -.005 + math.sin(w) * .335) for w in W], .017, m, s.kopf, 12)
        for x in (-1, 1): knete(f"{n}_hm{x}", zus(.01, ell((x * .238, .012, -.008), (.034, .066, .076)), ell((x * .258, .012, -.008), (.022, .050, .058))), m, .006, s.kopf); B.kugel(f"{n}_hl{x}", .016, licht_mat(licht, 3.), (x * .281, .0, -.004), s.kopf, 14, (.5, 1, 1))
        B.rohr(n + "_ha", B.bogen((.245, -.02, -.05), (.225, -.17, -.125), (.105, -.225, -.135), 12), .0075, m, s.kopf, 8); B.kugel(n + "_hk", .021, licht_mat(licht, 2.2), (.098, -.228, -.135), s.kopf, 16)
    return f


def kapuze(farbe, band="#f3ead7"):
    """Kapuze im Nacken, zwei Bänder, Bauchtasche"""
    def f(s):
        n, t = s.name, s.sp["tiefe"]; m = mat(farbe, .85, 0, strick=95.); knete(n + "_kap", zus(.03, ring((0, .030, .452), .118, .040, (-12, 0, 0)), ell((0, .135, .405), (.125, .055, .085))), m, .009, s.rumpf)
        for x in (-1, 1): B.rohr(f"{n}_kb{x}", [(x * .045, -.110, .420), (x * .050, -t * 1.05, .370), (x * .046, -t * 1.13, .300), (x * .052, -t * 1.10, .245)], .0072, mat(band, .7, 0), s.rumpf, 8); B.kugel(f"{n}_ke{x}", .0115, mat(band, .7, 0), (x * .052, -t * 1.10, .240), s.rumpf, 12)
        knete(n + "_tasche", nur(_rumpf(s, .012), weg(.02, kas((0, -t, .085), (.115, .12, .062), .03), ell((-.135, -t, .10), (.045, .2, .045)), ell((.135, -t, .10), (.045, .2, .045))), .004), m, .0065, s.rumpf)
    return f


def bademantel(farbe="#7d3b46", kragen="#a9616b"):
    """Schalkragen, Gürtel mit Schleife, langer Rock"""
    def f(s):
        n, t, ba = s.name, s.sp["tiefe"], s.sp["bauch"]; m, k = mat(farbe, .95, .4, 90), mat(kragen, .95, .4, 90); knete(n + "_rock", weg(.02, zus(.06, ell((0, 0, .05), (.205, .165, .10)), *[kap((x * .03, 0, .02), (x * .07, 0, -.30), .140, .165) for x in (-1, 1)]), kas((0, 0, -.42), (.6, .6, .11), .01)), m, .011, s.rumpf)
        for x in (-1, 1): knete(f"{n}_re{x}", nur(_rumpf(s, .020), zus(.02, kap((x * .105, -.10, .47), (x * -.010, -.30, .15), .036, .030)), .008), k, .0068, s.rumpf)
        g = mat(kragen, .9, .3, 90); knete(n + "_guert", nur(_rumpf(s, .022), kas((0, 0, .075), (.5, .5, .022), .01), .006), g, .0068, s.rumpf); y = -(t + ba * 1.1) - .022; knete(n + "_schl", zus(.012, ell((0, y, .075), (.026, .022, .026)), *[ell((x * .046, y - .004, .082), (.036, .016, .024), (0, x * 18, 0)) for x in (-1, 1)], *[kap((x * .010, y, .06), (x * .032, y - .006, -.06), .014, .011) for x in (-1, 1)]), g, .0056, s.rumpf)
    return f


def maske(farbe="#8ec5ea"):
    """OP-Maske, wie sie viele getragen haben: die Nase guckt oben raus. Eigene Gruppe, damit sie sich beim Reden bewegt (s.maske)"""
    def f(s):
        n = s.name; k, j, b = s.sp["kopf"], s.sp["kinn"], s.sp["backen"]; c = np.array((0, -.15, -.13)); g = B.leer(n + "_maske", c, s.kopf); s.maske = g; sh = lambda d: zus(.045, ell((0, 0, .02), np.array(k) + d), ell((0, -.02, -.10), np.array(j) + d), *[ell((x * .098, -.105, -.065), (b + d, b * .8 + d, b * .85 + d)) for x in (-1, 1)], ell((0, -.165, -.130), (.075 + d, .055 + d, .055 + d)))
        z = lambda F, m, v: knete(n + "_mk" + str(len(g.children)), B.F(lambda p, F=F: F.f(p + c), F.lo - c, F.hi - c), m, v, g); z(weg(.0, nur(sh(.013), kas((0, -.17, -.137), (.150, .150, .074), .022), .004), sh(.004)), mat(farbe, .85, .12, 90), .0058)
        for h in (-.100, -.130, -.160): z(nur(sh(.0165), kas((0, -.17, h), (.132, .150, .0032), .002), .001), mat("#74aed6", .85, 0), .0042)
        z(nur(sh(.0165), kas((0, -.17, -.066), (.148, .150, .0052), .002), .001), mat("#f4f8fb", .8, 0), .0046)
        for x in (-1, 1): [B.rohr(f"{n}_mb{x}{i}", B.bogen((x * .142, -.115, h), (x * .205, -.060, h * .9 + .01), (x * .200, .022, -.004 - .03 * i), 10), .0040, mat("#f4f8fb", .8, 0), s.kopf, 6) for i, h in enumerate((-.078, -.185))]
    return f


def traeger(farbe="#c23a2e"):
    """Hosenträger über dem Unterhemd"""
    def f(s):
        n = s.name; m = mat(farbe, .6, .1, 70)
        for x in (-1, 1): knete(f"{n}_ht{x}", weg(.0, nur(_rumpf(s, .012), kas((x * .098, 0, .22), (.019, .5, .30), .006, (0, x * -5, 0)), .003), _rumpf(s, .001)), m, .006, s.rumpf)
    return f


def kappe_hinten(farbe="#d8322b"):
    """Baseballkappe, Schirm nach hinten"""
    def f(s):
        n = s.name; m = mat(farbe, .8, .2, 90); knete(n + "_bk", nur(ell((0, .015, .045), (.222, .220, .232)), eben((0, -.30, -1), -.070), .012), m, .007, s.kopf); knete(n + "_bs", nur(ell((0, .20, .060), (.150, .150, .020), (-14, 0, 0)), eben((0, -1, 0), -.16), .01), m, .006, s.kopf); knete(n + "_bo", nur(ell((0, .015, .045), (.226, .224, .236)), kas((0, -.21, .135), (.075, .06, .040), .03), .004), s.haut, .0055, s.kopf); B.kugel(n + "_bb", .016, m, (0, .015, .277), s.kopf, 14)
    return f


def strampler(farbe, knopf="#fff3d6"):
    def f(s):
        n, t, ba = s.name, s.sp["tiefe"], s.sp["bauch"]; [B.kugel(f"{n}_kn{i}", .014, mat(knopf, .3, 0, glanz=.6), (.0, -(t + ba * 1.05) * (1.0 - .0 * i) - .006, .10 - .055 * i), s.rumpf, 14, (1, .5, 1)) for i in range(2)]
    return f


LILA = "#6b38c8"
SPEC = dict(
    du=dict(haut="#f0b896", haare="wuschel", haar="#4a2a17", pulli=LILA, kragen=LILA, hose="#8b9099", schuhe="#f1ece0", breite=.188, tiefe=.142, auge=.067, lidfarbe="#d88a74", ringe="#c98b9c", weiss="#f8ecea", nase=(.034, .048), zusatz=(kapuze(LILA), kopfhoerer())),
    neu=dict(haut="#f4bd98", haare="flaum", haar="#6b4022", brauen="#3b2212", braue_d=.0235, kopfgross=1.60, hals_l=.15, hoch=.58, hueft=.33, breite=.178, tiefe=.165, bauch=.045, pulli="#f2bb3c", kragen="#fff3d6", hose="#f2bb3c", schuhe="#f2bb3c", arm=.056, auge=.062, auge_x=.074, nase=(.030, .038), backen=.072,
             hut="party", hutfarbe="#3f8fbf", zusatz=(strampler("#f2bb3c"), schaerpe("2027", hoehe=.062, gr=.142, mitte=.225))),
    alt=dict(haut="#e2ab88", haare="kranz", haar="#d8d5d0", brauen="#c9c5c0", braue_d=.021, bart="lang", bartfarbe="#e4e1dc", nase=(.042, .062), nase_rot=True, pulli="#7d3b46", kragen="#7d3b46", hose="#9db4cc", schuhe="#d9763a", breite=.190, tiefe=.150, bauch=.045, hoch=1.02, auge=.060, lidfarbe="#d49a7a", ringe="#b98494", strick=0,
             zusatz=(bademantel(), schaerpe("2026", "#5f7f96", "#fff6e2", .046, None, gr=.108, w=30., mitte=.178, schub=.015))),
    zz=dict(haut="#e6ae8a", haare="zottel", haar="#5b3a22", brauen="#4a2c18", braue_d=.019, nase=(.040, .060), pulli="#2b3345", kragen=None, hose="#a2a7af", schuhe="#d9763a", breite=.200, tiefe=.152, hoch=1.05, auge=.063, strick=0,
            zusatz=(krawatte("#b3283a", unten=.335), maske(), schaerpe("2020", "#fbf8f0", "#26262a", .056, None, True, gr=.112, schub=.082))),
    uwe=dict(haut="#e7a07d", haare="kranz", haar="#7a4f2c", kopf=(.200, .190, .222), kinn=(.195, .18, .14), backen=.072, hals_l=.225, nase=(.050, .060), nase_rot=True, bart="schnurr", bartfarbe="#7a4f2c", pulli="#f1ede2", armfarbe="#e7a07d", kragen=None, hose="#3a4a6b", schuhe="#5b3a26", breite=.225, tiefe=.172, bauch=.105, hoch=1.06, arm=.062, auge=.059, strick=140.,
             hut="party", hutfarbe="#4a9b57", zusatz=(traeger(),)),
    teen=dict(haut="#efb48f", haare="kappe", haar="#d9a441", brauen="#a8742a", pulli="#2f7f8a", kragen="#2f7f8a", hose="#2f3a4f", schuhe="#f1ece0", breite=.168, tiefe=.128, hoch=1.0, auge=.066, nase=(.030, .046), zusatz=(kappe_hinten(),)),
    frau=dict(haut="#eeb08c", haare="dutt", haar="#c9803a", pulli="#c9486f", kragen="#c9486f", breite=.182, tiefe=.150, bauch=.150, hoch=.98, auge=.064, nase=(.028, .046), strick=0, zusatz=(kette("#f3ead7", .012, 15), rock("#c9486f"))),
    ex=dict(haut="#efb795", haare="lang", haar="#7a2f1c", brauen="#5a2212", braue_d=.018, pulli="#2f3440", kragen="#2f3440", breite=.172, tiefe=.135, hoch=.98, auge=.067, nase=(.027, .044), sitz=True, strick=95., zusatz=(kette("#e8b53a", .013, 15),)),
    koll=dict(haut="#d79a78", haare="kurz", haar="#33302e", pulli="#d9763a", kragen="#f0e6d2", hose="#35507a", breite=.19, hoch=1.03, nase=(.034, .055), hut="party", hutfarbe="#d65b8d"),
    oma=dict(haut="#efb795", haare="locken", haar="#d9d6d2", pulli="#8a5fb0", kragen="#f3ead7", breite=.17, tiefe=.145, hoch=.88, auge=.057, nase=(.030, .042), hut="party", hutfarbe="#f6c53a", zusatz=(kette(), rock("#6d5a86"))),
)


def figur(name, wer=None, **mehr):
    return K.Figur(name, {**SPEC[wer or name], **mehr})
