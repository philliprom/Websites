"""Requisiten aus Knete: Raclettegrill, Pfännchen, Beläge, Geschirr, Tüten, Schilder, Karten, Telefon."""
import math

import bpy
import numpy as np
from mathutils import Matrix, Vector

import bau as B
from bau import beulig, ell, kap, kas, knete, licht_mat, mat, nur, ring, weg, zus

KAESE, KRUSTE, MAIS, ANANAS = "#f7b92e", "#a9561c", "#ffd23a", "#ffe066"
ANTON = __file__.rsplit("/", 1)[0] + "/assets/fonts/Anton-Regular.ttf"


# ------------------------------------------------------------------ Pfännchen: Ursprung = Mitte der Schale, Stiel nach −y, Schale .13 breit
def pfaennchen(name, stiel="#c8322b", belag="ananas", etikett=None, eltern=None, ort=(0, 0, 0), rot=(0, 0, 0), voll=1., fahne=None, lang=.250):
    o = B.leer(name, ort, eltern, rot); s = mat("#26262a", .35, .06, 60, glanz=.4)
    knete(name + "_schale", weg(.004, kas((0, 0, 0), (.066, .060, .014), .012), kas((0, 0, .010), (.058, .052, .016), .010)), s, .0035, o)
    knete(name + "_hals", kap((0, -.058, .002), (0, -.088, .010), .008, .007), s, .003, o); knete(name + "_stiel", zus(.006, kap((0, -.09, .011), (0, -lang, .011 + (lang - .09) * .07), .0115, .0135)), mat(stiel, .45, .12, 60, glanz=.3), .0032, o)
    if etikett: B.kasten(name + "_zettel", (.135, .050, .0035), mat("#fbf6e6", .8, 0), (0, -.124, .0330), .001, o, (6, 0, 0)); B.schrift(name + "_name", etikett, mat("#c2281f", .7, 0), .046, (0, -.124, .0364), (6, 0, 0), o, .0006, ANTON, breit=.120)
    if fahne: B.kasten(name + "_fzettel", (.0035, .118, .052), mat("#fbf6e6", .8, 0), (.016, -.123, -.008), .001, o); B.schrift(name + "_fname", fahne, mat("#c2281f", .7, 0), .046, (.0188, -.123, -.008), (90, 0, 90), o, .0006, ANTON, breit=.106)
    if belag: belegt(name + "_belag", belag, o, voll)
    return o


def belegt(name, art, eltern, voll=1.):
    """geschmolzener Käse mit Blasen, Kruste, Mais und Ananas; „schwarz“ = zwölf Jahre warm gehalten; „rest“ = fast leer"""
    r = np.random.default_rng(7); g = B.leer(name, (0, 0, 0), eltern)
    if art == "rest":
        knete(name + "_k", beulig(zus(.006, ell((-.03, .02, -.002), (.026, .024, .004)), ell((.028, -.012, -.002), (.02, .028, .004)), ell((.0, .03, -.002), (.016, .012, .004))), .001, .02, 2), mat(KAESE, .35, .1, 60, glanz=.5), .0028, g); return g
    if art == "schwarz":
        knete(name + "_k", beulig(zus(.006, kas((0, 0, .006), (.056, .050, .012), .010), *[ell((r.uniform(-.04, .04), r.uniform(-.036, .036), .016), r.uniform(.009, .016)) for _ in range(12)]), .0025, .018, 3), mat("#121011", .8, .9, 120), .0026, g)
        for i in range(9): B.kugel(f"{name}_glut{i}", .0022, licht_mat("#ff5a1c", 5.), (r.uniform(-.045, .045), r.uniform(-.04, .04), .023), g, 8)
        return g
    B_ = [ell((r.uniform(-.045, .045), r.uniform(-.040, .040), .012), r.uniform(.006, .012)) for _ in range(14)]
    knete(name + "_k", beulig(zus(.007, kas((0, 0, .005), (.0575, .0515, .010), .009), *B_), .0012, .025, 1), mat(KAESE, .3, .08, 70, glanz=.6), .0026, g)
    for i in range(7): B.kugel(f"{name}_br{i}", r.uniform(.006, .011), mat(KRUSTE, .5, .5, 90), (r.uniform(-.045, .045), r.uniform(-.038, .038), .0135), g, 14, (1, 1, .32))
    for i in range(11): B.kugel(f"{name}_mais{i}", .0062, mat(MAIS, .3, .05, glanz=.7), (r.uniform(-.045, .045), r.uniform(-.04, .04), .0185), g, 12, (1, 1.25, .8), (0, 0, r.uniform(0, 180)))
    if art == "ananas":
        for i, (x, y, w) in enumerate([(-.026, .018, 20), (.024, .022, 130), (.004, -.024, 250), (-.034, -.026, 80)]): ananasstueck(f"{name}_an{i}", g, (x, y, .021), w, .9)
    return g


def ananasstueck(name, eltern, ort, w=0, g=1.):
    a = [kap((math.cos(t) * .017 * g, math.sin(t) * .017 * g, 0), (math.cos(t + .4) * .017 * g, math.sin(t + .4) * .017 * g, 0), .0075 * g) for t in (0, .4, .8)]; o = knete(name, beulig(zus(.003, *a), .0008, .008, 4), mat(ANANAS, .35, .2, 120, glanz=.5), .0024, eltern, ort); o.rotation_euler = (.1, .12, math.radians(w)); return o


def kaesefaden(name):
    """Käsefaden als biegsamer Schlauch; mit faden(o, a, b, durchhang) je Bild spannen"""
    return [B.rohr(f"{name}{i}", np.linspace((0, 0, 0), (0, 0, -.1), 18), .004, mat(KAESE, .3, 0, glanz=.6), n=10) for i in range(3)]


def faden(F, a, b, hang=.04, dick=.0065, an=True):
    a, b = np.array(a, float), np.array(b, float)
    for i, o in enumerate(F):
        o.hide_render = not an
        if not an: continue
        t = np.linspace(0, 1, 18); q = np.array([(i - 1) * .008, 0, 0]); P = a + (b - a) * t[:, None] + q * np.sin(np.pi * t)[:, None] * 1.6; P[:, 2] -= hang * (1 + .35 * i) * 4 * t * (1 - t); R = dick * (1 - .22 * i) * (.42 + 1.5 * (2 * t - 1) ** 4 + .25 * (np.abs(2 * t - 1))); B.rohr_neu(o, P, R, 10)


# ------------------------------------------------------------------ Raclettegrill: Ursprung = Mitte der Standfläche; 8 Pfännchen, je 4 pro Längsseite (Stiele nach ±x)
PLATZ = [(sx, y) for sx in (-1, 1) for y in (-.225, -.075, .075, .225)]


def grill(name="grill", ort=(0, 0, 0), rot=(0, 0, 0), ohne=(), belaege=None, kabel=True, glut=6., eltern=None):
    """ohne = leere Plätze (Index in PLATZ)"""
    g = B.leer(name, ort, eltern, rot); rt = mat("#c2352b", .3, .06, 60, glanz=.7); sw = mat("#2a2a2e", .4, .08, 60, glanz=.3)
    B.kasten(name + "_boden", (.36, .68, .022), sw, (0, 0, .024), .010, g)
    for x in (-1, 1):
        for y in (-1, 1): B.zyl(f"{name}_fuss{x}{y}", .018, .02, sw, (x * .14, y * .29, 0), g, n=16)
    for y in (-1, 1): knete(f"{name}_seite{y}", zus(.02, kas((0, y * .325, .085), (.155, .020, .075), .018)), rt, .006, g); B.zyl(f"{name}_griff{y}", .013, .16, sw, (-.08, y * .365, .125), g, (0, 90, 0), .006, 16)
    B.kasten(name + "_platte", (.33, .68, .03), sw, (0, 0, .175), .012, g); B.kasten(name + "_rand", (.35, .70, .014), rt, (0, 0, .158), .006, g)
    P = [(x, y, .130) for x, y in ((-.10, -.29), (-.10, .29), (-.05, .29), (-.05, -.29), (.0, -.29), (.0, .29), (.05, .29), (.05, -.29), (.10, -.29), (.10, .29))]; B.rohr(name + "_heiz", P, .0055, licht_mat("#ff5418", glut), g, 8)
    B.zyl(name + "_dreh", .02, .014, mat("#eee6d6", .4, .05), (.0, -.347, .085), g, (90, 0, 0), n=20)
    T = [(-1, "#e2a21f"), (1, "#c23a2e")]; F = ["#e2a21f", "#3f7fbf", "#4a9b57", "#8a5fb0", "#c8322b", "#e77e2c", "#d65b8d", "#2a9a93"]; g_p = {}
    for i, (sx, y) in enumerate(PLATZ):
        if i in ohne: continue
        g_p[i] = pfaennchen(f"{name}_pf{i}", F[i], (belaege or {}).get(i, "ananas" if i % 3 == 0 else "mais"), None, g, (sx * .085, y, .052), (0, 0, 90 * sx))
    r = np.random.default_rng(3)                                                 # oben auf der Platte: Kartoffeln, Paprika, Zucchini, Würstchen
    for i in range(7): knete(f"{name}_ka{i}", beulig(ell((0, 0, 0), (.026, .034, .020)), .002, .03, i), mat("#e7bf6c", .5, .25, 60, glanz=.2), .005, g, (r.uniform(-.11, .11), -.27 + i * .09 + r.uniform(-.01, .01), .207)).rotation_euler = (0, 0, r.uniform(0, 3))
    for i in range(6): knete(f"{name}_pa{i}", beulig(kap((-.018, 0, 0), (.018, .006, .004), .009), .001, .02, i), mat(("#d8322b", "#f0a81e", "#5aa844")[i % 3], .35, .1, glanz=.4), .004, g, (r.uniform(-.12, .12), r.uniform(-.28, .28), .200)).rotation_euler = (0, 0, r.uniform(0, 3))
    for i in range(4): knete(f"{name}_wu{i}", zus(.004, kap((-.03, 0, 0), (.03, .008, 0), .0125)), mat("#b5502f", .35, .15, glanz=.5), .004, g, (r.uniform(-.09, .09), r.uniform(-.25, .25), .205)).rotation_euler = (0, 0, r.uniform(0, 3))
    if kabel: B.rohr(name + "_kabel", B.bogen((.0, .37, .06), (.05, .55, .01), (.35, .75, .012), 14), .007, sw, g, 8)
    return g, g_p


# ------------------------------------------------------------------ Geschirr
def teller(name, ort, eltern=None, r=.105, farbe="#f6f2e8", rand="#c9483c"):
    o = B.dreh(name, [(0, .004), (r * .62, .004), (r * .72, .010), (r, .020), (r, .025), (r * .72, .016), (r * .6, .010), (0, .010)][::-1], mat(farbe, .25, .04, glanz=.6), ort, eltern, n=40, zu=False); B.dreh(name + "_r", [(r * .93, .0245), (r * .975, .0262), (r * .985, .0262)], mat(rand, .3, 0, glanz=.6), ort, eltern, n=40, zu=False); return o


def glas(name, ort, inhalt="#f2a02c", eltern=None, h=.10, r=.032):
    B.dreh(name, [(r * .82, .002), (r, h), (r * .93, h), (r * .76, .008), (0, .008)], mat("#e8f4fa", .1, 0, glanz=1., klar=.35), ort, eltern, n=28, zu=False); B.zyl(name + "_saft", r * .78, h * .68, mat(inhalt, .15, 0, glanz=.8), (ort[0], ort[1], ort[2] + .009), eltern, n=24, r2=r * .9)


def gabel(name, eltern=None, ort=(0, 0, 0), rot=(0, 0, 0), g=1.):
    """liegt entlang y, Zinken nach +y"""
    o = B.leer(name, ort, eltern, rot); m = mat("#cfd3d8", .22, .03, glanz=.8); G = [kap((0, -.10 * g, 0), (0, .02 * g, .002), .0075 * g, .005 * g), kap((-.014 * g, .035 * g, .003), (.014 * g, .035 * g, .003), .007 * g)] + [kap((x * g, .035 * g, .003), (x * g, .082 * g, .006), .0042 * g, .0032 * g) for x in (-.017, -.0058, .0058, .017)]
    knete(name + "_g", zus(.006 * g, *G), m, .0027 * g, o); return o


def messer(name, eltern=None, ort=(0, 0, 0), rot=(0, 0, 0)):
    o = B.leer(name, ort, eltern, rot); knete(name + "_m", zus(.004, kap((0, -.10, 0), (0, -.01, 0), .0075, .0065), ell((0, .045, .001), (.0105, .06, .003))), mat("#cfd3d8", .22, .03, glanz=.8), .0028, o); return o


def schuessel(name, ort, art, eltern=None, r=.085, farbe="#4c8fb8"):
    g = B.leer(name, ort, eltern); B.dreh(name + "_s", [(r * .5, 0), (r * .55, .008), (r * .9, .035), (r, .062), (r * .95, .064), (r * .84, .038), (r * .5, .014), (0, .012)], mat(farbe, .3, .06, glanz=.6), (0, 0, 0), g, n=36, zu=False); q = np.random.default_rng(len(name) * 7 + ord(name[-1])); n = {"mais": 90, "ananas": 20, "gurke": 16, "zwiebel": 26, "kaese": 9, "kartoffel": 11, "pilz": 18}[art]
    for i in range(n):
        a = i * 2.39996; d = r * .84 * math.sqrt((i + .5) / n); x, y = math.cos(a) * d, math.sin(a) * d; z = .060 + .028 * (1 - (d / r) ** 2) + q.uniform(-.004, .004); w = q.uniform(0, 360)
        if art == "mais": B.kugel(f"{name}_{i}", .0095, mat(MAIS, .3, .05, glanz=.6), (x, y, z), g, 10, (1, 1.25, .85), (q.uniform(0, 90), 0, w))
        elif art == "ananas": ananasstueck(f"{name}_{i}", g, (x, y, z), w, 1.5)
        elif art == "gurke": knete(f"{name}_{i}", beulig(kap((-.018, 0, 0), (.018, .006, 0), .0105), .0018, .012, i), mat("#6f9a35", .35, .3, 90, glanz=.5), .004, g, (x, y, z)).rotation_euler = (q.uniform(-.4, .4), 0, math.radians(w))
        elif art == "zwiebel": B.kugel(f"{name}_{i}", .0125, mat("#f3eee2", .25, .03, glanz=.8), (x, y, z), g, 14)
        elif art == "kartoffel": knete(f"{name}_{i}", beulig(ell((0, 0, 0), (.022, .029, .020)), .002, .03, i), mat("#d9ab57", .6, .3, 60), .005, g, (x, y, z)).rotation_euler = (0, 0, math.radians(w))
        elif art == "pilz": knete(f"{name}_{i}", zus(.004, nur(ell((0, 0, 0), (.016, .016, .013)), kas((0, 0, .012), (.03, .03, .013), .002)), kap((0, 0, 0), (0, 0, -.012), .006)), mat("#e9dcc4", .6, .2), .003, g, (x, y, z)).rotation_euler = (q.uniform(-.7, .7), q.uniform(-.7, .7), 0)
        elif art == "kaese": B.kasten(f"{name}_{i}", (.062, .062, .007), mat("#ffdc7a", .4, .1, glanz=.3), (x * .5, y * .5, .062 + i * .007), .003, g, (q.uniform(-5, 5), q.uniform(-5, 5), w))
    return g


def telefon(name, eltern=None):
    """Handy, hochkant, Rückseite nach −y"""
    o = B.leer(name, (0, 0, 0), eltern); B.kasten(name + "_g", (.062, .011, .125), mat("#d94f7a", .35, .03, glanz=.5), (0, 0, 0), .005, o); B.kasten(name + "_b", (.054, .002, .112), licht_mat("#bfe0ff", 1.6), (0, .0062, 0), .0008, o); B.kasten(name + "_k", (.022, .006, .024), mat("#22242a", .3, 0, glanz=.6), (-.014, -.007, .044), .003, o); return o


def tuete(name, eltern=None, b=.24, h=.28, t=.07, text="BEWEIS 1", ort=(0, 0, 0)):
    """durchsichtige Beweistüte mit Etikett"""
    o = B.leer(name, ort, eltern); f = zus(.02, kas((0, 0, h * .42), (b / 2, t / 2, h * .42), .028)); knete(name + "_f", beulig(f, .004, .09, 3), mat("#e8f6ff", .1, .25, 28, glanz=1., klar=.10), .0065, o)
    B.kasten(name + "_zip", (b * 1.0, .012, .016), mat("#d8322b", .3, 0, glanz=.5), (0, 0, h * .865), .004, o); B.kasten(name + "_e", (b * .74, .003, h * .19), mat("#fbf6e6", .7, 0), (0, -t / 2 - .006, h * .70), .001, o); B.schrift(name + "_t", text, mat("#c2281f", .6, 0), h * .13, (0, -t / 2 - .0085, h * .70), (90, 0, 0), o, .0006, ANTON, breit=b * .66); return o


def schild(name, text, farbe="#ffffff", schrift="#1a1a1a", b=.46, h=.30, eltern=None, stiel=.55, zeilen=None):
    o = B.leer(name, (0, 0, 0), eltern); B.kasten(name + "_s", (.026, .02, stiel + h * .5), mat("#b98a55", .7, .3, 50), (0, .014, (stiel + h * .5) / 2), .004, o); B.kasten(name + "_p", (b, .014, h), mat(farbe, .8, .1, 40), (0, 0, stiel + h / 2), .006, o); Z = text.split("|"); zh = h * .86 / len(Z)
    for i, z in enumerate(Z): B.schrift(f"{name}_t{i}", z, mat(schrift, .7, 0), min(zh * .92, h * .5), (0, -.0085, stiel + h * .93 - zh * (i + .5)), (90, 0, 0), o, .0008, ANTON, breit=b * .90)
    return o


def karte(name, eltern=None, text="WARUM?", b=.17, h=.12, farbe="#fbf3df", jahr=None):
    """Silvesterkarte von Bernd: ein Wort"""
    o = B.leer(name, (0, 0, 0), eltern); B.kasten(name + "_p", (b, .004, h), mat(farbe, .8, .08, 40), (0, 0, 0), .003, o); B.schrift(name + "_t", text, mat("#c2281f", .7, 0), h * .62, (0, -.0032, .0), (90, 0, 0), o, .0005, ANTON, breit=b * .86)
    for i, (x, z, f) in enumerate(((-.42, .40, "#f0a81e"), (.42, .40, "#3f7fbf"), (.42, -.40, "#4a9b57"), (-.42, -.40, "#d65b8d"))): B.kugel(f"{name}_d{i}", .006, mat(f, .4, 0), (x * b, -.004, z * h), o, 10)
    return o


def partyhut_lampe(): pass


def ballon(name, ort, farbe, eltern=None, schnur=.5):
    o = B.leer(name, ort, eltern); knete(name + "_b", zus(.02, ell((0, 0, 0), (.105, .105, .125)), kap((0, 0, -.12), (0, 0, -.135), .012, .018)), mat(farbe, .15, 0, glanz=1.), .010, o); B.rohr(name + "_s", B.bogen((0, 0, -.14), (.03, 0, -.14 - schnur / 2), (0, 0, -.14 - schnur), 10), .0018, mat("#f0ece2", .7, 0), o, 6); return o


def taschenlampe(name):
    """Lichtkegel nach −y, Griff nach +y"""
    o = B.leer(name); B.zyl(name + "_g", .021, .15, mat("#1b1e23", .4, .05, glanz=.4), (0, .15, 0), o, (90, 0, 0), n=18); B.zyl(name + "_k", .024, .05, mat("#2c333d", .35, .05, glanz=.5), (0, .02, 0), o, (90, 0, 0), n=20, r2=.038); B.zyl(name + "_l", .033, .004, licht_mat("#fff6da", 26.), (0, -.030, 0), o, (90, 0, 0), n=20); return o


def papiertuete(name):
    """Atemtüte: Öffnung bei z=0 am Mund, Beutel nach −y; Größe über scale"""
    o = B.leer(name); knete(name + "_p", beulig(zus(.03, ell((0, -.13, -.03), (.082, .080, .098)), kap((0, -.01, 0), (0, -.06, -.008), .030, .036)), .0028, .05, 9), mat("#c79a63", .9, .6, 45), .005, o); return o


def partytroete(name, farbe="#d65b8d"):
    o = B.leer(name); B.zyl(name + "_m", .010, .05, mat("#f3ead7", .4, 0), (0, 0, 0), o, (90, 0, 0), n=14); B.rohr(name + "_r", [(0, -.05 - .022 * k, .002 * k) for k in range(8)], .013, mat(farbe, .5, 0), o, 10); return o


def wunderkerze(name):
    o = B.leer(name); B.rohr(name + "_d", [(0, 0, 0), (0, 0, .09), (0, 0, .18)], .003, mat("#8a8f94", .4, 0), o, 6); B.kugel(name + "_g", .016, licht_mat("#fff1b8", 30.), (0, 0, .18), o, 12)
    r = np.random.default_rng(2)
    for i in range(22): d = r.normal(size=3); d /= np.linalg.norm(d); B.rohr(f"{name}_f{i}", [tuple(np.array((0, 0, .18)) + d * q) for q in (.02, .045, .07)], .0017, licht_mat("#ffd76a", 22.), o, 5)
    return o


def sack(name, text="BEWEIS 2"):
    """große durchsichtige Tüte bis zum Hals, oben roter Verschlussring; Ursprung unten"""
    o = B.leer(name); knete(name + "_f", beulig(zus(.06, ell((0, 0, .32), (.31, .235, .36)), kap((0, 0, .56), (0, 0, .69), .17, .118)), .010, .11, 3), mat("#e8f6ff", .1, .3, 22, glanz=1., klar=.17), .009, o); knete(name + "_r", beulig(ring((0, 0, .70), .118, .017), .003, .05, 2), mat("#d8322b", .3, 0, glanz=.5), .005, o)
    B.kasten(name + "_e", (.32, .004, .105), mat("#fbf6e6", .7, 0), (0, -.232, .47), .001, o, (-9, 0, 0)); B.schrift(name + "_t", text, mat("#c2281f", .6, 0), .078, (0, -.2355, .47), (81, 0, 0), o, .0008, ANTON, breit=.28); return o
