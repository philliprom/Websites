"""Schauplätze und Requisiten des Silvester-Videos. Wände, Böden, Schnee und Lichterketten kommen aus kulissen.py. Blickrichtung der Kamera: +y."""
import math
import re

import bpy
import numpy as np
from mathutils import Matrix, Vector

import bau as B
import dinge as D
import kulissen as Q
from bau import beulig, ell, kap, kas, knete, licht_mat, mat, nur, ring, weg, zus
from kulissen import T, boden, flaeche, lichterkette, schnee, seite, vorhang, wand

WEISS = "#f3ead7"


# ================================================================== Requisiten
def grossfeuerwerk(name, y, raketen, kraft):
    """Feuerwerk über dem Platz. Je Rakete zwei Netze: außen ein doppelter Kranz mit Schweifen und Kugeln, innen ein Stern in einer zweiten Farbe.
    raketen: (x, z, Radius, Farbe außen, Farbe innen). Jede Rakete hat eigene Leuchtmaterialien, damit sie einzeln verglühen kann (siehe funkeln)."""
    ico = np.array([(0, 0, 1), (1, 0, 0), (0, 1, 0), (-1, 0, 0), (0, -1, 0), (0, 0, -1)], float); T3 = [(0, 1, 2), (0, 2, 3), (0, 3, 4), (0, 4, 1), (5, 2, 1), (5, 3, 2), (5, 4, 3), (5, 1, 4)]
    V2, T2 = list(ico), []
    for a, b, c in T3:                                   # einmal verfeinert: runde Köpfe
        m = [(ico[i] + ico[j]) / np.linalg.norm(ico[i] + ico[j]) for i, j in ((a, b), (b, c), (c, a))]; n = len(V2); V2 += m; T2 += [(a, n, n + 2), (n, b, n + 1), (n + 2, n + 1, c), (n, n + 1, n + 2)]
    V2 = np.array(V2); G = []

    def netz(strahlen, koepfe):
        V, F = [], []
        for w, r0, r1, d in strahlen:                    # Schweif: innen spitz, außen dick
            c, q = np.array((math.cos(w), 0, math.sin(w))), np.array((-math.sin(w), 0, math.cos(w))); n = len(V); V += [c * r0, c * r1 + q * d, c * r1 - q * d, c * r1 + np.array((0, -d, 0))]; F += [(n, n + 1, n + 3), (n, n + 3, n + 2), (n, n + 2, n + 1)]
        for w, r, d in koepfe: n = len(V); V += list(V2 * d + np.array((math.cos(w) * r, 0, math.sin(w) * r))); F += [(a + n, b + n, c + n) for a, b, c in T2]
        return V, F
    for i, (x, z, r, f1, f2) in enumerate(raketen):
        g = B.leer(f"{name}{i}", (x, y, z)); w0 = i * .7; zz = np.random.default_rng(40 + i); aussen, kopf, stern, skopf = [], [], [], []
        for k in range(26): w = w0 + k * 2 * math.pi / 26; rr = r * (1. if k % 2 == 0 else .76) * zz.uniform(.95, 1.03); aussen.append((w, rr * .42, rr * .95, .013 * r)); kopf.append((w, rr, (.026 if k % 2 == 0 else .019) * r))
        for k in range(12): w = w0 + .13 + k * 2 * math.pi / 12; rr = r * .46 * zz.uniform(.92, 1.08); stern.append((w, rr * .25, rr * .92, .011 * r)); skopf.append((w, rr, .018 * r))
        teile = []
        for t, (a, b, f) in enumerate(((aussen, kopf, f1), (stern, skopf, f2))):
            m = B.licht_mat(f, kraft + .001 * i + .0001 * t); teile.append((B.objekt(f"{name}{i}_{t}", *netz(a, b), m, g), m))
        g["kraft"] = kraft; G.append(g)
    return G


def funkeln(G, i, p):
    """Rakete i beim Fortschritt p (0…1, None = aus): platzt auf, sinkt ein wenig und verglüht"""
    g = G[i]; g.scale = (1e-4,) * 3 if p is None else ((.12 + .94 * (1 - (1 - min(1., p * 1.7)) ** 3)),) * 3
    if p is None: return
    if "z0" not in g: g["z0"] = g.location.z
    g.location.z = g["z0"] - 1.3 * p * p; k = g["kraft"] * (1 + 1.2 * math.exp(-p / .06)) * (1. if p < .45 else max(.02, 1 - (p - .45) / .55) ** 1.4)
    for c in g.children: next(n for n in c.data.materials[0].node_tree.nodes if n.type == "EMISSION").inputs["Strength"].default_value = k


def becher(name, farbe="#f3ead7", kaffee=True, g=1.):
    """Kaffeebecher: Ursprung unten in der Mitte, Henkel nach +x"""
    o = B.leer(name); m = mat(farbe, .3, .05, glanz=.6); B.dreh(name + "_b", [(0, .004), (.030, .004), (.037, .012), (.041, .10), (.044, .104), (.037, .104), (.034, .02), (0, .014)], m, eltern=o, n=32, zu=False); knete(name + "_h", ring((.052, 0, .055), .027, .008, (90, 0, 0)), m, .0035, o)
    if kaffee: B.zyl(name + "_k", .0355, .004, mat("#3a2012", .1, 0, glanz=1.), (0, 0, .086), o, n=26)
    return o


def foto(name, b=.30, h=.38, flor=True, rahmen="#20202a"):
    """gerahmtes Foto von dir, Ursprung unten, Blick nach −y; mit schwarzem Band über der Ecke"""
    o = B.leer(name); B.kasten(name + "_r", (b, .024, h), mat(rahmen, .35, .05, glanz=.6), (0, 0, h / 2), .009, o); p = flaeche(name + "_p", [(-b * .43, -.0135, h * .065), (b * .43, -.0135, h * .065), (b * .43, -.0135, h * .935), (-b * .43, -.0135, h * .935)], mat("#9ec4e0", .5, 0, bild=T + "foto.png"), 1., o)
    for i, u in enumerate(((0, 0), (1, 0), (1, 1), (0, 1))): p.data.uv_layers[0].data[i].uv = u
    if flor: B.kasten(name + "_f", (b * .74, .006, .040), mat("#0c0c10", .6, .12, 60), (b * .27, -.0185, h * .83), .002, o, (0, 45, 0))
    B.kasten(name + "_s", (.03, .16, .012), mat(rahmen, .5, 0), (0, .085, .10), .003, o, (52, 0, 0)); return o


def kerze(name, h=.17):
    o = B.leer(name); wa = mat("#f6efe0", .4, .15); knete(name + "_k", beulig(zus(.008, kas((0, 0, h / 2), (.036, .036, h / 2), .035), kap((.030, -.010, h * .92), (.034, -.012, h * .55), .009, .006), kap((-.020, -.028, h * .95), (-.022, -.032, h * .68), .009, .007)), .001, .04, 2), wa, .0045, o)
    B.rohr(name + "_d", [(0, 0, h - .004), (.002, 0, h + .010), (.004, 0, h + .022)], .0025, mat("#1c1512", .8, 0), o, 6); f = B.kugel(name + "_f", .0135, licht_mat("#ff7208", 1.7), (.002, 0, h + .044), o, 14, (.8, .8, 2.)); B.kugel(name + "_fk", .0085, licht_mat("#ffc23c", 3.4), (0, -.0072, -.0030), f, 12); B.dreh(name + "_t", [(0, .004), (.055, .006), (.066, .016), (.062, .018), (.050, .010), (0, .010)], mat("#d9a441", .3, 0, glanz=.6), eltern=o, n=30, zu=False)
    return o, f, B.lampe(name + "_l", "POINT", (0, -.03, h + .07), 2.4, "#ffb35a", .02, eltern=o)


def blumen(name, farben=("#f3ead7", "#d65b8d", "#f3ead7", "#e2a21f", "#f3ead7", "#d65b8d", "#f3ead7"), g=1.):
    """Strauß in einer Vase"""
    o = B.leer(name); B.dreh(name + "_v", [(0, .003), (.035, .003), (.046, .04), (.030, .10), (.038, .125), (.033, .125), (.026, .10), (0, .02)], mat("#4c8fb8", .25, .05, glanz=.7), eltern=o, n=28, zu=False); r = np.random.default_rng(3)
    for i, f in enumerate(farben):
        a = i * 2.39996; q = .030 + .075 * math.sqrt(i / len(farben)); x, y, z = math.cos(a) * q, math.sin(a) * q * .8, .25 - .06 * (q / .105) ** 2 + r.uniform(-.01, .01); B.rohr(f"{name}_s{i}", B.bogen((0, 0, .10), (x * .3, y * .3, .18), (x, y, z), 6), .003, mat("#3f8f4c", .6, 0), o, 6)
        [B.kugel(f"{name}_b{i}{k}", .017, mat(f, .6, .2), (x + math.cos(k * 1.257) * .019, y + math.sin(k * 1.257) * .019, z), o, 12, (1, 1, .55)) for k in range(5)]; B.kugel(f"{name}_m{i}", .012, mat("#f0b93a", .6, .3), (x, y, z + .006), o, 10)
    for i in range(6): a = i * 1.05; B.rohr(f"{name}_l{i}", B.bogen((0, 0, .11), (math.cos(a) * .05, math.sin(a) * .05, .20), (math.cos(a) * .11, math.sin(a) * .09, .17), 6), np.array([.004, .010, .014, .013, .008, .002]), mat("#3f8f4c", .6, .2), o, 8)
    return o


def drucker(name, ort):
    """Bürodrucker; Rückgabe: Gruppe, bewegliches Blatt, Lampe (grün, rot)"""
    o = B.leer(name, ort); h, d = mat("#dfe0da", .45, .05, glanz=.25), mat("#3a4148", .45, .05, glanz=.3); knete(name + "_g", weg(.006, kas((0, 0, .17), (.29, .23, .17), .035), kas((0, -.21, .20), (.21, .10, .045), .01)), h, .010, o); B.kasten(name + "_dk", (.54, .42, .045), d, (0, .01, .355), .016, o); B.kasten(name + "_ab", (.40, .16, .012), d, (0, -.27, .155), .004, o, (8, 0, 0)); B.kasten(name + "_f1", (.46, .012, .07), mat("#c9ccc6", .5, .05), (0, -.232, .070), .006, o); B.kasten(name + "_f2", (.10, .01, .014), d, (0, -.241, .078), .004, o)
    B.kasten(name + "_a", (.115, .012, .055), mat("#1d2731", .2, 0, glanz=.8), (.185, -.229, .295), .005, o); bl = B.leer(name + "_blatt", (0, -.20, .185), o); w = mat("#ffffff", .8, 0); B.kasten(name + "_b", (.34, .30, .003), w, (0, -.06, 0), .001, bl); [B.kasten(f"{name}_z{i}", (.24 - .05 * (i % 3), .010, .0006), mat("#8a8f94", .8, 0), (-.01, -.03 - .034 * i, .0021), 0, bl) for i in range(5)]
    L = [B.kugel(f"{name}_l{i}", .014, licht_mat(f, 9.), (-.215, -.232, .295), o, 12, (1, .5, 1)) for i, f in enumerate(("#56e07a", "#ff3a30"))]; return o, bl, L


def bildschirm(name, ort, dreh, hell="#bfe0ff", kante="#2a2f36"):
    """Bildschirm, Bild nach −y"""
    o = B.leer(name, ort, None, (0, 0, dreh)); m = mat(kante, .4, .04, glanz=.4); B.kasten(name + "_g", (.50, .035, .32), m, (0, 0, .30), .014, o); B.kasten(name + "_b", (.46, .004, .28), licht_mat(hell, 1.3), (0, -.0185, .30), .002, o); B.kasten(name + "_s", (.05, .03, .14), m, (0, .02, .08), .008, o); B.kasten(name + "_f", (.22, .15, .014), m, (0, .01, .008), .005, o); return o


def sofa(name, farbe="#c8553d", eltern=None):
    """Breite ±.86, Sitz bei z = .47, Lehne nach +y; Ursprung unten in der Mitte"""
    o = B.leer(name, (0, 0, 0), eltern); m, m2 = mat(farbe, .85, .35, 60), mat("#b5452f" if farbe == "#c8553d" else farbe, .85, .35, 60); knete(name + "_u", beulig(kas((0, .0, .25), (.74, .36, .13), .05), .004, .3, 1), m2, .014, o)
    for i, x in enumerate((-.33, .33)): knete(f"{name}_p{i}", beulig(kas((x, -.06, .405), (.322, .325, .075), .055), .006, .25, i + 2), m, .012, o); knete(f"{name}_l{i}", beulig(kas((x, .27, .70), (.325, .115, .27), .085, (-9, 0, 0)), .007, .25, i + 5), m, .013, o)
    for s in (-1, 1): knete(f"{name}_a{s}", beulig(zus(.05, kas((s * .765, .0, .33), (.095, .37, .22), .06), kap((s * .765, -.30, .575), (s * .765, .30, .575), .115)), .005, .3, s + 9), m2, .013, o); [B.zyl(f"{name}_b{s}{y}", .030, .13, mat("#5b3a26", .5, .1), (s * .68, y * .28, 0), o, n=16, r2=.036) for y in (-1, 1)]
    return o


def kissen(name, farbe="#e2a21f", eltern=None, r=(.19, .07, .14)):
    o = B.leer(name, (0, 0, 0), eltern); knete(name + "_k", beulig(nur(ell((0, 0, 0), (r[0] * 1.12, r[1] * 1.1, r[2] * 1.12)), kas((0, 0, 0), r, .05), .03), .005, .12, 4), mat(farbe, .9, .3, 90), .008, o); return o


def decke_sitz(name, farbe="#3f7fa8", eltern=None):
    """Strickdecke über Bauch, Schoß und Beinen eines Sitzenden (Figur bei 0, 0), bis zum Boden; Zipfel unter dem Kinn"""
    o = B.leer(name, (0, 0, 0), eltern); m = mat(farbe, .95, 0, strick=58.); f = beulig(zus(.09, ell((0, -.05, .70), (.31, .245, .235)), ell((0, -.27, .60), (.36, .30, .115)), kas((0, -.525, .34), (.33, .045, .25), .045)), .014, .16, 5); knete(name + "_d", f, m, .011, o)
    knete(name + "_r", beulig(kap((-.32, -.545, .085), (.32, -.545, .085), .040), .010, .10, 7), mat("#f3ead7", .95, 0, strick=58.), .010, o); knete(name + "_r2", beulig(ring((0, -.045, .885), .195, .030, (7, 0, 0)), .007, .10, 3), mat("#f3ead7", .95, 0, strick=58.), .010, o); return o


def decke_lieg(name, farbe="#3f7fa8", eltern=None):
    """Strickdecke über einem Liegenden (Kopf bei +x)"""
    o = B.leer(name, (0, 0, 0), eltern); m = mat(farbe, .95, 0, strick=58.); f = beulig(zus(.10, ell((-.02, -.02, .625), (.33, .30, .185)), ell((-.44, -.02, .595), (.30, .28, .150)), kas((-.26, -.345, .40), (.46, .035, .20), .035)), .015, .17, 8); knete(name + "_d", f, m, .011, o)
    knete(name + "_r", beulig(kap((-.72, -.362, .225), (.20, -.362, .225), .036), .010, .10, 7), mat("#f3ead7", .95, 0, strick=58.), .010, o); return o


def mikro(name, farbe="#c23a2e", eltern=None):
    """Handmikrofon: Kopf oben, Griff nach −z, Ursprung am Kopf"""
    o = B.leer(name, (0, 0, 0), eltern); knete(name + "_k", beulig(ell((0, 0, 0), (.040, .040, .045)), .0012, .012, 1), mat("#2a2d33", .8, .6, 160), .005, o); B.zyl(name + "_g", .017, .17, mat("#1b1e23", .35, .03, glanz=.5), (0, 0, -.20), o, n=18, r2=.022); B.kasten(name + "_w", (.062, .062, .042), mat(farbe, .5, .05), (0, 0, -.060), .006, o); return o


def sparschwein(name, farbe="#ee9aa8"):
    o = B.leer(name); m = mat(farbe, .3, .08, 60, glanz=.6); knete(name + "_s", beulig(zus(.018, ell((0, 0, .135), (.105, .14, .100)), ell((0, -.125, .150), (.066, .060, .064)), kap((0, -.175, .142), (0, -.196, .142), .030), *[kap((x * .058, y, .07), (x * .062, y, .018), .024, .022) for x in (-1, 1) for y in (-.075, .075)], *[kap((x * .040, -.125, .205), (x * .062, -.140, .245), .022, .006) for x in (-1, 1)]), .001, .06, 1), m, .006, o)
    [B.kugel(f"{name}_a{x}", .0115, mat("#1c1512", .15, 0, glanz=1.), (x * .034, -.178, .172), o, 12) for x in (-1, 1)]; [B.kugel(f"{name}_n{x}", .0065, mat("#b8566a", .5, 0), (x * .011, -.226, .142), o, 10) for x in (-1, 1)]; B.kasten(name + "_z", (.012, .060, .006), mat("#5b2a35", .6, 0), (0, .02, .234), .002, o); B.rohr(name + "_r", [(.012 * math.cos(k * .8), .138 + .006 * k, .165 + .012 * math.sin(k * .8)) for k in range(12)], .005, m, o, 8); return o


def hammer(name):
    """Holzhammer: Stiel nach −z, Ursprung in der Griffmitte unten"""
    o = B.leer(name); ho = mat("#c08a52", .55, .2, 60); B.zyl(name + "_s", .012, .26, ho, (0, 0, -.04), o, n=14); knete(name + "_k", kas((0, 0, .245), (.075, .042, .042), .014), mat("#8a5632", .55, .2, 60), .005, o); return o


def leiter(name, h=2.6, b=.40):
    o = B.leer(name); m = mat("#b98a55", .6, .25, 60); [B.kasten(f"{name}_h{s}", (.040, .040, h), m, (s * b / 2, 0, h / 2), .008, o) for s in (-1, 1)]; [B.kasten(f"{name}_s{i}", (b, .030, .034), m, (0, 0, .24 + .27 * i), .008, o) for i in range(int((h - .3) / .27) + 1)]; return o


def lampe_steh(name, ort, farbe="#e2a21f"):
    """Stehlampe mit Stoffschirm"""
    o = B.leer(name, ort); B.zyl(name + "_f", .12, .02, mat("#2a2f36", .4, 0, glanz=.4), eltern=o, n=30); B.zyl(name + "_s", .011, 1.42, mat("#2a2f36", .4, 0, glanz=.4), eltern=o, n=12); B.dreh(name + "_k", [(.21, 1.34), (.135, 1.66), (.130, 1.66), (.205, 1.34)], mat(farbe, .9, .2, 90, leucht=.55), eltern=o, n=36, zu=False); return o, B.lampe(name + "_l", "POINT", (0, 0, 1.46), 16, "#ffc070", .10, eltern=o)


def wecker(name, std=22, mi=0):
    """runder Wecker, Zifferblatt nach −y, Ursprung unten"""
    o = B.leer(name); r = .085; m = mat("#c23a2e", .3, .05, glanz=.7); B.zyl(name + "_g", r, .06, m, (0, .03, r + .02), o, (90, 0, 0), .012, 96); B.zyl(name + "_z", r * .88, .004, mat("#fdf8ea", .5, 0), (0, -.028, r + .02), o, (90, 0, 0), .001, 96); [B.kugel(f"{name}_b{s}", .034, m, (s * .048, 0, 2 * r + .028), o, 48, (1, 1, .75)) for s in (-1, 1)]; [B.rohr(f"{name}_f{s}", [(s * .045, 0, .04), (s * .062, 0, .0)], .009, m, o, 18) for s in (-1, 1)]
    for i in range(12): a = math.radians(i * 30); B.kasten(f"{name}_t{i}", (.004, .002, .014 if i % 3 else .020), mat("#23262c", .6, 0), (math.sin(a) * r * .72, -.0335, r + .02 + math.cos(a) * r * .72), 0, o, (0, math.degrees(a), 0))
    for l, w, d in ((.040, (std % 12 + mi / 60) * 30, .0045), (.060, mi * 6, .003)): g = B.leer(f"{name}_h{l}", (0, -.036, r + .02), o, (0, w, 0)); B.kasten(f"{name}_hh{l}", (d * 2, .003, l), mat("#23262c", .5, 0), (0, 0, l / 2), .001, g)
    return o


def verbund(name, teile):
    """ein einziges Netz aus [(Form, Raster, Material), …] – für Menschenmengen, die als Kopien stehen"""
    VV, QQ, MM, mats, n = [], [], [], [], 0
    for form, v, m in teile:
        V, Qd = B.netz(form, v); VV.append(V); QQ.append(Qd + n); n += len(V)
        if m not in mats: mats.append(m)
        MM.append(np.full(len(Qd), mats.index(m), np.int32))
    o = B.objekt(name, np.concatenate(VV), np.concatenate(QQ)); [o.data.materials.append(m) for m in mats]; o.data.polygons.foreach_set("material_index", np.concatenate(MM)); o.data.update(); return o


def geneigt(G, grad, um):
    """Form um die Querachse durch den Punkt um gedreht (positiv = nach vorn, also nach −y)"""
    w = math.radians(grad); c, q = math.cos(w), math.sin(w); u = np.asarray(um, float); R = np.array([(1, 0, 0), (0, c, -q), (0, q, c)]); E = np.array([(x, y, z) for x in (G.lo[0], G.hi[0]) for y in (G.lo[1], G.hi[1]) for z in (G.lo[2], G.hi[2])]); E = (E - u) @ R.T + u
    return B.F(lambda p: G.f((np.asarray(p) - u) @ R + u), E.min(0), E.max(0))


HAUT = ("#e6a47c", "#efb795", "#c98660", "#a9714c", "#d79a78", "#8a5a3c"); HAAR = ("#5a3620", "#7a4a26", "#b3542a", "#d9b25a", "#a5a19d", "#4a3020"); STOFF = ("#2f6f9f", "#4a9b57", "#c23a2e", "#8a5fb0", "#e2a21f", "#3f8f86", "#d65b8d", "#5a6a78", "#d9763a", "#6b8f3f"); HUETE = ("#e23b3b", "#f6c53a", "#3f8fbf", "#d65b8d", "#4a9b57")


def mensch(name, i, art="jubel"):
    """einfacher Mensch für die Menge: jubel (Arme hoch, Hut), leise (Schuhe in der Hand, Hut), ernst (Arme unten, dunkler Anzug)"""
    h, a, s = mat(HAUT[i % 6], .55, .1, 60), mat(HAAR[(i * 5 + 1) % 6], .6, .3, 40), mat(("#2b3240", "#3a3a44", "#23303f", "#43392f")[i % 4] if art == "ernst" else STOFF[(i * 3) % 10], .85, .3, 60); we, sw = mat("#f7f4ec", .2, 0, glanz=.6), mat("#1c1512", .15, 0, glanz=1.); k = 1.15
    P = [(zus(.05, ell((0, 0, .72), (.205, .155, .27)), kap((-.10, 0, .92), (.10, 0, .92), .10)), .030, s), (zus(.02, *[kap((x * .09, 0, .50), (x * .10, 0, .07), .075, .06) for x in (-1, 1)]), .030, mat("#2f3f5e" if i % 2 else "#3a3a40", .85, .2, 60)), (zus(.03, ell((0, 0, k), (.185, .18, .205)), ell((0, -.18, k - .02), (.034, .045, .032)), *[ell((x * .19, .01, k - .01), (.026, .04, .052)) for x in (-1, 1)]), .024, h), (nur(beulig(ell((0, .022, k + .02), (.200, .200, .207)), .014, .050, i), B.F(lambda p: (np.asarray(p) - (0, 0, k)) @ np.array((0, -.55, -1.)) / 1.14 + .035, np.array((-1, -1, 0)), np.array((1, 1, 3))), .01), .026, a)]
    for x in (-1, 1): P += [(ell((x * .068, -.145, k + .035), (.052, .046, .054)), .016, we), (ell((x * .066, -.186, k + .032), (.024, .012, .026)), .009, sw), (ell((x * .10, -.05, .04), (.058, .10, .045)), .024, mat("#f3ead7" if art == "leise" else "#4a3526", .7, .1))]
    if art in ("wut", "steht"):                                                  # wut: eine Faust oben, zornige Brauen; steht: Arme hängen, schaut nur
        hoch = {1: .30 if i % 2 else -.34, -1: -.34 if i % 2 else .30} if art == "wut" else {1: -.36, -1: -.36}
        P += [(kap((x * .21, 0, .90), (x * (.27 if hoch[x] > 0 else .25), -.10 if hoch[x] > 0 else -.03, .90 + hoch[x] * 1.05), .052, .044), .026, s) for x in (-1, 1)] + [(ell((x * (.275 if hoch[x] > 0 else .25), -.11 if hoch[x] > 0 else -.04, .90 + hoch[x] * 1.05 + (.07 if hoch[x] > 0 else -.06)), (.052, .050, .052)), .022, h) for x in (-1, 1)]
        P += [(kap((x * .024, -.172, k + (.078 if art == "wut" else .108)), (x * .105, -.158, k + (.118 if art == "wut" else .104)), .0135, .012), .010, a) for x in (-1, 1)] + [(ell((0, -.176, k - .095), (.050, .020, .022) if art == "wut" else (.030, .018, .010)), .010, mat("#3a0f10", .4, 0))]
    elif art == "jubel": P += [(kap((x * .21, 0, .90), (x * (.31 + .04 * ((i + x) % 3)), -.06, 1.26 + .05 * ((i * 2 + x) % 3)), .052, .044), .026, s) for x in (-1, 1)] + [(ell((x * (.32 + .04 * ((i + x) % 3)), -.065, 1.33 + .05 * ((i * 2 + x) % 3)), (.050, .045, .055)), .022, h) for x in (-1, 1)] + [(ell((0, -.172, k - .095), (.052, .022, .032)), .011, mat("#3a0f10", .4, 0))]
    elif art == "leise": P += [(zus(.02, kap((x * .21, 0, .90), (x * .25, -.08, .72), .050, .046), kap((x * .25, -.08, .72), (x * .15, -.26, .74), .046, .042)), .026, s) for x in (-1, 1)] + [(ell((x * .14, -.29, .74), (.045, .045, .045)), .022, h) for x in (-1, 1)] + [(ell((x * .14, -.31, .67), (.045, .085, .040)), .020, mat("#5b3a26", .5, .1)) for x in (-1, 1)]
    else: P += [(kap((x * .21, 0, .90), (x * .12, -.20, .60), .050, .044), .026, s) for x in (-1, 1)] + [(ell((0, -.23, .585), (.075, .045, .045)), .022, h), (nur(ell((0, -.02, .86), (.075, .152, .13)), kas((0, -.2, .86), (.2, .2, .2), .01)), .018, mat("#e9e6df", .7, .1)), (kap((0, -.155, .90), (0, -.168, .74), .014, .024), .014, mat(STOFF[(i * 7 + 2) % 10], .5, .1))]
    if art != "ernst": f = HUETE[(i * 2 + 1) % 5]; P += [(kap((.02, 0, k + .19), (.055, 0, k + .43), .100, .010), .020, mat(f, .5, .1)), (ell((.057, 0, k + .45), (.030, .030, .030)), .015, mat("#fff3d6", .9, .5, 60))]
    if art == "ernst": P = [(geneigt(f, 26, (0, .02, .98)) if (2 <= n <= 3 or 4 <= n <= 9 and (n - 4) % 3 != 2) else f, v, m) for n, (f, v, m) in enumerate(P)]
    o = verbund(name, P); o.hide_render = True; return o


def menge(name, arten, orte, blick=0., s=1, streu=10.):
    """stellt Kopien der Menschen auf: orte = [(x, y), …]; Rückgabe [(Objekt, x, y, Phase)]"""
    r = np.random.default_rng(s); M = []
    for k, (x, y) in enumerate(orte):
        v = arten[int(r.integers(len(arten)))]; o = bpy.data.objects.new(f"{name}{k}", v.data); bpy.context.scene.collection.objects.link(o); g = r.uniform(.90, 1.10) if r.random() > .10 else r.uniform(.60, .72); o.location = (x, y, 0); o.scale = (g,) * 3; o.rotation_euler = (0, 0, math.radians(blick + r.uniform(-streu, streu))); M.append((o, x, y, r.uniform(0, 6.28)))
    return M


# ================================================================== 1. Büro
def buero():
    R = {}; wa, u = mat("#d9cda6", .85, .12, 40), mat("#6f9a96", .7, .1, 40); Y = 3.0; boden("b_boden", -2.7, 2.7, -3.2, Y, mat("#5a6f7c", .97, .45, 160)); FE = (-1.62, -.42, 1.12, 2.18); wand("b_w", -2.7, 2.7, .0, 2.8, Y, wa, 1., FE); seite("b_li", -2.4, -3.2, Y, 0, 2.8, wa); seite("b_re", 2.4, -3.2, Y, 0, 2.8, wa); boden("b_decke", -2.7, 2.7, -3.2, Y, mat("#efeadc", .9, .1), 1., 2.8)
    B.kasten("b_streif", (5.4, .02, .10), u, (0, Y - .01, 1.02), .003); [B.kasten(f"b_streif{s}", (.02, 6.2, .10), u, (s * 2.39, -.1, 1.02), .003) for s in (-1, 1)]; [B.kasten(f"b_rast{i}", (.015, 6.2, .02), mat("#cfc9b8", .8, 0), (-2.0 + i * .8, -.1, 2.79), .003) for i in range(6)]
    for i, (x, y) in enumerate(((-1.0, .5), (1.0, .5), (0, 2.2))): B.kasten(f"b_dl{i}", (.80, .34, .03), licht_mat("#fff6e2", 5.), (x, y, 2.785), .006); B.kasten(f"b_dr{i}", (.88, .42, .025), mat("#f3f0e6", .6, 0), (x, y, 2.792), .006)
    # Fenster mit Wintertag
    h = flaeche("b_tag", [(-3.2, 5.2, .5), (1.4, 5.2, .5), (1.4, 5.2, 3.6), (-3.2, 5.2, 3.6)], mat("#a9c6e8", .9, 0, leucht=1.25, bild=T + "tag.png")); [setattr(h.data.uv_layers[0].data[i], "uv", q) for i, q in enumerate(((0, 0), (1, 0), (1, .72), (0, .72)))]; we = mat("#efe9da", .5, .06, glanz=.15); x0, x1, z0, z1 = FE; mi = (x0 + x1) / 2
    for i, (b, hh, x, z) in enumerate(((1.34, .075, mi, z1 + .03), (1.44, .06, mi, z0 - .03), (.075, 1.12, x0 - .03, 1.65), (.075, 1.12, x1 + .03, 1.65), (.045, 1.06, mi, 1.65))): B.kasten(f"b_fr{i}", (b, .12 - .004 * i, hh), we, (x, Y - .02, z), .014)     # ungleich tief: gleich tiefe Leisten geben an den Ecken schwarze Striche
    [B.kasten(f"b_jal{i}", (1.20, .05, .006), mat("#e9e6da", .5, 0), (mi, Y - .06, z1 - .03 - .055 * i), .001, None, (28, 0, 0)) for i in range(6)]; R["schnee"] = schnee("b_fl", 90, (-2.0, .1), (3.2, 4.8), (.9, 2.6), .013)
    # Tafel mit fallender Kurve, Plakat, Uhr
    B.kasten("b_ta", (1.16, .03, .84), mat("#b9bdb8", .4, 0, glanz=.4), (.62, Y - .02, 1.68), .010); B.kasten("b_tw", (1.08, .01, .76), mat("#fbfbf6", .3, 0, glanz=.4), (.62, Y - .04, 1.68), .004); B.schrift("b_tt", "PLAN 2027", mat("#2f4f8a", .6, 0), .15, (.62, Y - .048, 1.95), (90, 0, 0), None, .001, D.ANTON); B.rohr("b_tk", [(.18, Y - .05, 1.78), (.34, Y - .05, 1.70), (.44, Y - .05, 1.76), (.62, Y - .05, 1.58), (.74, Y - .05, 1.62), (.98, Y - .05, 1.38)], .010, mat("#c8322b", .6, 0), n=8); B.rohr("b_tkp", [(.90, Y - .05, 1.395), (.985, Y - .05, 1.375), (.965, Y - .05, 1.465)], .010, mat("#c8322b", .6, 0), n=8); [B.rohr(f"b_tx{i}", p, .005, mat("#30343a", .6, 0), n=6) for i, p in enumerate(([(.16, Y - .05, 1.84), (.16, Y - .05, 1.33)], [(.16, Y - .05, 1.33), (1.08, Y - .05, 1.33)]))]
    B.kasten("b_pl", (.52, .012, .70), mat("#e2a21f", .8, .05), (1.72, Y - .015, 1.70), .003); B.schrift("b_pt", "TEAM", mat("#fff6df", .7, 0), .20, (1.72, Y - .024, 1.92), (90, 0, 0), None, .001, D.ANTON); B.schrift("b_pt2", "WIR SIND", mat("#7a3b1e", .7, 0), .085, (1.72, Y - .024, 1.56), (90, 0, 0), None, .001, D.ANTON); B.schrift("b_pt3", "FÜR DICH DA", mat("#7a3b1e", .7, 0), .085, (1.72, Y - .024, 1.46), (90, 0, 0), None, .001, D.ANTON)
    B.zyl("b_uhr", .17, .03, mat("#fdfaf0", .5, 0), (-.10, Y - .01, 2.42), None, (90, 0, 0)); knete("b_uhrr", ring((-.10, Y - .035, 2.42), .17, .017, (90, 0, 0)), mat("#2a2f36", .4, 0, glanz=.4), .006)
    for l, w, d in ((.085, 345, .008), (.13, 180, .005)): g = B.leer(f"b_z{l}", (-.10, Y - .05, 2.42), None, (0, w, 0)); B.kasten(f"b_zz{l}", (d * 2, .006, l), mat("#23262c", .5, 0), (0, 0, l / 2), .002, g)
    # Regal mit Ordnern links hinten
    ho = mat("#b98a55", .55, .2, 50, glanz=.15); r = np.random.default_rng(5)
    for i, z in enumerate((.42, .84, 1.26, 1.68, 2.10)): B.kasten(f"b_rb{i}", (.66, .34, .03), ho, (-2.04, Y - .20, z), .005)
    [B.kasten(f"b_rs{s}", (.03, .34, 2.12), ho, (-2.04 + s * .34, Y - .20, 1.06), .005) for s in (-1, 1)]
    for i, z in enumerate((.435, .855, 1.275, 1.695)):
        for k in range(8):
            if (i * 3 + k) % 7 == 5: continue
            f = ("#c23a2e", "#2f6f9f", "#e2a21f", "#4a9b57", "#5a6a78", "#8a5fb0")[int(r.integers(6))]; B.kasten(f"b_or{i}{k}", (.066, .25, .31), mat(f, .5, .08), (-2.31 + .078 * k, Y - .20, z + .165), .005, None, (0, 0, 0)); B.kasten(f"b_oz{i}{k}", (.040, .003, .10), mat("#fdfaf0", .8, 0), (-2.31 + .078 * k, Y - .327, z + .21), 0)
    # Trennwände, dahinter Platz für neugierige Köpfe
    tw = mat("#7d93a3", .95, .4, 130)
    for i, (a, b) in enumerate(((-2.3, -.80), (.80, 2.3))): B.kasten(f"b_tr{i}", (b - a, .05, 1.10), tw, ((a + b) / 2, 1.98, .55), .012); B.kasten(f"b_tl{i}", (b - a + .03, .07, .035), mat("#c9ccc6", .4, 0, glanz=.3), ((a + b) / 2, 1.98, 1.11), .010)
    for i, (x, z, f, w) in enumerate(((-1.92, .84, "#fff2a8", 4), (-1.70, .88, "#ffb9c6", -6), (-1.76, .68, "#c8f0c0", 3), (1.18, .86, "#fff2a8", -4), (1.40, .78, "#bfe4ff", 5))): B.kasten(f"b_n{i}", (.13, .004, .13), mat(f, .9, 0), (x, 1.950, z), 0, None, (0, w, 0))
    lichterkette("b_lk1", (-2.3, 1.95, 1.16), (-.80, 1.95, 1.16), .05, 12, ("#ffd27a", "#ff7a6a", "#7ac8ff", "#9dff9a"), 6., .017); lichterkette("b_lk2", (.80, 1.95, 1.16), (2.3, 1.95, 1.16), .05, 12, ("#ffd27a", "#ff7a6a", "#7ac8ff", "#9dff9a"), 6., .017); lichterkette("b_lk3", (-2.38, Y - .05, 2.55), (2.38, Y - .05, 2.55), .12, 22, ("#ffd27a",), 6., .020)
    # Schreibtisch
    t = .62; tp = mat("#c79a63", .45, .15, 50, glanz=.25); B.kasten("b_ti", (1.72, .78, .05), tp, (0, .72, t - .025), .014); [B.kasten(f"b_tb{x}{y}", (.05, .05, t - .05), mat("#5b656c", .4, 0, glanz=.4), (x * .80, .72 + y * .32, (t - .05) / 2), .008) for x in (-1, 1) for y in (-1, 1)]; B.kasten("b_tv", (1.5, .02, .30), tp, (0, .42, t - .22), .006)
    R["schirm"] = bildschirm("b_bi", (-.56, .84, t), 150); R["tast"] = B.kasten("b_ta1", (.42, .15, .022), mat("#e6e3d8", .5, .05), (0, .98, t + .011), .006); [B.kasten(f"b_ts{i}{k}", (.026, .022, .008), mat("#fdfaf0", .5, 0), (-.18 + .033 * k, .935 + .030 * i, t + .025), .003) for i in range(4) for k in range(12)]; B.kugel("b_maus", .032, mat("#e6e3d8", .4, 0, glanz=.4), (.29, .97, t + .012), None, 18, (.8, 1.2, .55))
    for i in range(5): B.kasten(f"b_pa{i}", (.21, .29, .007), mat("#ffffff" if i % 2 else "#f3f0e6", .85, 0), (.64, .60, t + .005 + .008 * i), .001, None, (0, 0, (-4, 5, -2, 8, 3)[i]))
    B.zyl("b_st", .040, .10, mat("#c23a2e", .4, .05, glanz=.4), (.66, .92, t), n=26); [B.rohr(f"b_sf{i}", [(.66 + x * .3, .92 + y * .3, t + .03), (.66 + x, .92 + y, t + .17)], .006, mat(f, .5, 0), n=8) for i, (x, y, f) in enumerate(((.02, .01, "#e2a21f"), (-.02, .012, "#2f6f9f"), (.006, -.02, "#4a9b57")))]
    bm = Q.baum("b_baum", (.42, 1.0, t), 1.55); bm.scale = (.24,) * 3; D.teller("b_tel", (-.20, .52, t), None, .085); [B.kugel(f"b_kek{i}", .022, mat("#c98a4a", .8, .4, 60), (-.20 + x, .52 + y, t + .022), None, 14, (1, 1, .45)) for i, (x, y) in enumerate(((-.03, .01), (.028, .02), (.0, -.03)))]
    # Drucker auf Schränkchen, Pflanze, Wasserspender
    B.kasten("b_sch", (.66, .52, .66), mat("#e9e4d4", .5, .08), (1.92, 1.40, .33), .014); B.kasten("b_scht", (.58, .01, .56), mat("#dcd6c4", .5, .05), (1.92, 1.138, .33), .008); R["drucker"], R["blatt"], R["led"] = drucker("b_dru", (1.92, 1.42, .66))
    B.zyl("b_topf", .15, .28, mat("#c9713a", .6, .15), (-1.98, 1.62, 0), n=30, r2=.19); knete("b_pfl", zus(.01, *[kap((-1.98, 1.62, .28), (-1.98 + math.cos(a) * .27, 1.62 + math.sin(a) * .20, .62 + .16 * (i % 3)), .030, .012) for i, a in enumerate(np.arange(11) * .6)]), mat("#3f8f4c", .6, .3), .010)
    R["l1"] = B.lampe("b_L1", "AREA", (0, .4, 2.70), 52, "#fff3dd", 1.6, (0, .6, 0)); R["l2"] = B.lampe("b_L2", "AREA", (-1.6, -2.2, 2.3), 66, "#ffeacb", 1.3, (0, 1.0, .9)); R["l3"] = B.lampe("b_L3", "AREA", (1.7, -1.6, 1.7), 22, "#ffd2ac", 1.2, (0, 1.0, .9)); R["l4"] = B.lampe("b_L4", "AREA", (-1.0, 2.85, 1.7), 24, "#cfe0ff", 1.1, (0, .8, 1.)); B.welt("#e9eef2", .30); return R


# ================================================================== 2. Dein Wohnzimmer (Zimmer aus dem Raclette-Video, neu tapeziert, mit Couch)
def wohnzimmer():
    R = Q.esszimmer("2027"); weg_ = re.compile(r"^e_(tisch|tb|grill|te\d|gl\d|ga\d|me\d|s\d|kf|ls|brett|wim|wb|wschnur|jahr|bal)")
    for o in [o for o in bpy.data.objects if weg_.match(o.name)]: bpy.data.objects.remove(o)
    for m in bpy.data.materials:
        for n in (m.node_tree.nodes if m.node_tree else ()):
            if n.type == "TEX_IMAGE" and n.image and "tapete.png" in n.image.filepath: n.image = bpy.data.images.load(T + "tapete2.png", check_existing=True)
    R["sofa"] = sofa("w_sofa"); R["sofa"].location = (0, 1.42, 0); R["kissen"] = kissen("w_kis", "#e2a21f"); R["kissen"].location = (.56, 1.52, .66); R["kissen"].rotation_euler = (math.radians(-14), math.radians(12), 0); R["steh"], R["stehl"] = lampe_steh("w_steh", (-1.16, 1.52, 0))
    ho = mat("#8a5632", .45, .15, 50, glanz=.3); B.kasten("w_ti", (.86, .46, .04), ho, (0, .36, .36), .014); [B.zyl(f"w_tb{x}{y}", .020, .34, ho, (x * .37, .36 + y * .17, 0), n=14) for x in (-1, 1) for y in (-1, 1)]; R["wecker"] = wecker("w_we"); R["wecker"].location = (-.22, .40, .38); R["tasse"] = becher("w_ta", "#4c8fb8"); R["tasse"].location = (.12, .34, .38); D.schuessel("w_ch", (.30, .42, .38), "kaese", None, .075, "#c23a2e"); B.kasten("w_fb", (.045, .15, .018), mat("#23262c", .4, 0, glanz=.4), (-.02, .27, .39), .006, None, (0, 0, 24))
    # Hausschuhe, Bücherstapel, Bilderrahmen
    [knete(f"w_hs{x}", weg(.01, zus(.02, ell((0, -.05, .045), (.060, .115, .050)), ell((0, .04, .03), (.052, .08, .028))), ell((0, .035, .085), (.040, .075, .050))), mat("#d9763a", .95, .5, 60), .006, None, (.42 + x * .075, .78, 0)).rotation_euler.__setitem__(2, x * .12) for x in (-1, 1)]; [B.kasten(f"w_bu{i}", (.24 - .02 * i, .17, .045), mat(f, .6, .05), (1.16, 1.30, .025 + .047 * i), .005, None, (0, 0, w)) for i, (f, w) in enumerate((("#2f6f9f", 5), ("#c23a2e", -7), ("#e2a21f", 12)))]
    Q.rahmen("w_ra1", (-1.72, 2.07, 1.72), .34, .42, T + "zettel_kaese.png", "#d9a441"); R["warm"] = B.lampe("w_warm", "AREA", (.2, -1.2, 2.2), 0, "#ffc57a", 1.2, (0, 1.3, .8)); return R


# ================================================================== 3. Mutters Küche
def radio(name):
    """altes Küchenradio, Blick nach −y"""
    o = B.leer(name); ho = mat("#8a5632", .4, .15, 50, glanz=.4); gold = mat("#d9a441", .3, 0, glanz=.6); knete(name + "_g", kas((0, 0, .145), (.215, .085, .125), .045), ho, .006, o); B.kasten(name + "_fr", (.375, .012, .195), mat("#f0e2c0", .6, .1), (0, -.082, .147), .018, o)
    knete(name + "_lr", ring((-.085, -.090, .147), .080, .009, (90, 0, 0)), gold, .004, o); B.zyl(name + "_l", .076, .006, mat("#5a4632", .95, .6, 220), (-.085, -.086, .147), o, (90, 0, 0), .002, 30); [B.kasten(f"{name}_ls{i}", (2 * math.sqrt(max(0, .072 ** 2 - (.024 * (i - 2)) ** 2)), .006, .007), gold, (-.085, -.094, .147 + .024 * (i - 2)), .002, o) for i in range(5)]
    B.kasten(name + "_sk", (.145, .008, .052), licht_mat("#ffdf9a", 3.2), (.090, -.088, .190), .008, o); [B.kasten(f"{name}_sz{i}", (.003, .003, .016 if i % 2 else .026), mat("#5a4632", .6, 0), (.036 + .018 * i, -.0935, .190), 0, o) for i in range(7)]; B.kasten(name + "_z", (.005, .004, .044), mat("#c23a2e", .5, 0), (.104, -.0945, .190), 0, o)
    [B.zyl(f"{name}_k{i}", .021, .020, gold, (.052 + .076 * i, -.084, .108), o, (90, 0, 0), .005, 22) for i in (0, 1)]; B.rohr(name + "_a", [(.17, .03, .26), (.20, .04, .42), (.23, .05, .58)], .0038, mat("#cfd3d8", .2, 0, glanz=.8), o, 8); B.kugel(name + "_ak", .008, gold, (.23, .05, .585), o, 12); return o


def tuch_knuell(name, ort, g=1., s=0, eltern=None): return knete(name, beulig(zus(.012 * g, ell((0, 0, .022 * g), (.034 * g, .030 * g, .024 * g)), ell((.018 * g, .006 * g, .040 * g), (.018 * g, .014 * g, .020 * g)), ell((-.016 * g, -.010 * g, .034 * g), (.016 * g, .018 * g, .016 * g))), .005 * g, .026 * g, s), mat("#ffffff", .9, .5, 90), .005 * g, eltern, ort)


def kueche():
    R = {}; Y = 1.75; wa = mat("#e8c98a", .85, .12, 40); fl = mat("#7fb0a0", .3, .05, 40, glanz=.5); boden("k_boden", -2.4, 2.4, -2.6, Y, mat("#c9b493", .5, .1), 1.); wand("k_w", -2.4, 2.4, 0, 2.8, Y, wa, 1., (.55, 1.45, 1.15, 2.05)); [B.kasten(f"k_fl{i}{j}", (.150, .012, .150), fl if (i + j) % 2 else mat("#f3ead7", .3, .05, 40, glanz=.5), (-2.1 + .156 * i, Y - .006, .86 + .156 * j), .005) for i in range(28) for j in range(2) if not (.45 < -2.1 + .156 * i < 1.55 and j > 1)]
    seite("k_l", -2.0, -2.6, Y, 0, 2.8, wa); seite("k_r", 2.0, -2.6, Y, 0, 2.8, wa); h = flaeche("k_tag", [(-1.2, 3.6, .5), (3.2, 3.6, .5), (3.2, 3.6, 3.2), (-1.2, 3.6, 3.2)], mat("#8ea2d8", .9, 0, leucht=1.1, bild=T + "tag.png")); [setattr(h.data.uv_layers[0].data[i], "uv", q) for i, q in enumerate(((0, 0), (1, 0), (1, .6), (0, .6)))]
    we = mat("#f6efe0", .5, .06, glanz=.15); [B.kasten(f"k_fr{i}", m, we, o, .012) for i, (m, o) in enumerate((((1.02, .10, .07), (1.0, Y - .02, 2.07)), ((1.10, .16, .05), (1.0, Y - .05, 1.13)), ((.07, .094, .96), (.53, Y - .02, 1.60)), ((.07, .094, .96), (1.47, Y - .02, 1.60)), ((.04, .08, .92), (1.0, Y - .02, 1.60)), ((.92, .074, .04), (1.0, Y - .02, 1.66))))]
    vorhang("k_v1", .44, .70, Y - .11, 1.18, 2.16, "#c23a2e", 3); vorhang("k_v2", 1.30, 1.58, Y - .11, 1.18, 2.16, "#c23a2e", 3); B.rohr("k_vs", [(.36, Y - .11, 2.17), (1.0, Y - .11, 2.17), (1.66, Y - .11, 2.17)], .013, mat("#d9a441", .3, 0, glanz=.6)); R["schnee"] = schnee("k_fl", 60, (.0, 2.0), (2.0, 3.4), (.9, 2.4), .013)
    # Fotowand: überall du
    for i, (x, z, b, hh, f) in enumerate(((-1.42, 1.86, .30, .37, "#d9a441"), (-1.00, 2.02, .24, .30, "#8a5632"), (-.98, 1.56, .27, .33, "#c23a2e"), (-.58, 1.90, .28, .35, "#3f7f8f"), (-1.45, 1.40, .22, .27, "#f3ead7"), (-.55, 1.45, .22, .27, "#d9a441"), (-.16, 2.02, .24, .30, "#8a5632"), (-.14, 1.62, .27, .34, "#4a9b57"))):
        g = foto(f"k_f{i}", b, hh, False, f); g.location = (x, Y - .03, z - hh / 2); g.rotation_euler = (0, math.radians((-3, 4, -2, 3, 5, -4, -3, 2)[i]), 0); [setattr(o, "hide_render", True) for o in g.children if o.name.endswith("_s")]
    # Hängelampe, Arbeitsplatte im Vordergrund
    B.dreh("k_la", [(.030, .20), (.05, .19), (.17, .02), (.18, .0), (.165, .0), (.045, .17), (0, .18)], mat("#c23a2e", .3, .05, glanz=.6), (-.10, .75, 2.12), n=36, zu=False); B.kugel("k_lb", .045, licht_mat("#ffe2ae", 9.), (-.10, .75, 2.15), n=18); B.rohr("k_ls", [(-.10, .75, 2.3), (-.10, .75, 2.6), (-.10, .75, 2.8)], .006, mat("#2a2f36", .6, 0), n=8)
    tp = mat("#b98a55", .45, .15, 50, glanz=.25); B.kasten("k_tp", (3.4, .70, .05), tp, (0, .12, .775), .014); B.kasten("k_tu", (3.3, .60, .75), mat("#6f9a96", .5, .08), (0, .14, .375), .012); R["radio"] = radio("k_ra"); R["radio"].location = (.50, .12, .80); R["radio"].rotation_euler = (0, 0, math.radians(-16)); R["kante"] = .80
    B.kasten("k_box", (.22, .12, .085), mat("#3f8fbf", .6, .05), (-.62, .06, .843), .008, None, (0, 0, 12)); knete("k_boxt", beulig(kap((-.62, .06, .87), (-.60, .06, .96), .034, .012), .006, .03, 1), mat("#ffffff", .9, .4, 80), .005); R["knuell"] = [tuch_knuell(f"k_kn{i}", (x, y, .80 + z), 1.15, i) for i, (x, y, z) in enumerate(((-.34, -.08, 0), (-.24, -.02, 0), (-.30, .03, .0), (-.29, -.03, .055), (-.44, -.12, 0), (.05, -.12, 0), (.16, -.06, 0), (-.40, .02, 0), (.12, -.14, 0), (-.13, -.13, 0)))]
    t = becher("k_tas", "#d65b8d"); t.location = (.92, .02, .80); D.teller("k_tel", (1.16, .16, .80)); [B.kugel(f"k_kek{i}", .026, mat("#c98a4a", .8, .4, 60), (1.16 + x, .16 + y, .826), None, 14, (1, 1, .45)) for i, (x, y) in enumerate(((-.035, .01), (.030, .02), (.0, -.035)))]; lichterkette("k_lk", (-1.9, Y - .05, 2.48), (1.9, Y - .05, 2.48), .10, 18, ("#ffd27a", "#ff7a6a", "#7ac8ff", "#9dff9a"), 6., .019)
    B.lampe("k_L1", "AREA", (-1.4, -1.8, 2.3), 62, "#ffdfb4", 1.3, (0, .5, 1.1)); B.lampe("k_L2", "AREA", (1.6, -1.2, 1.7), 24, "#ffd0a0", 1., (0, .5, 1.1)); B.lampe("k_L3", "POINT", (-.10, .75, 2.02), 14, "#ffcf8a", .10); B.lampe("k_L4", "AREA", (1.0, 1.55, 1.7), 14, "#cfe0ff", .8, (0, .3, 1.)); B.welt("#ffe9cf", .26); return R


# ================================================================== 4. Nachrichtenstudio
def studio():
    R = {}; Y = 2.4; flaeche("n_boden", [(-3, -3, 0), (3, -3, 0), (3, Y, 0), (-3, Y, 0)], mat("#1a2550", .15, 0, glanz=.6)); wand("n_w", -3, 3, 0, 3.4, Y, mat("#1b2c66", .6, .05), 1.)
    for i in range(13): x = -2.4 + .4 * i; B.kasten(f"n_st{i}", (.045, .05, 3.2), licht_mat("#3f86ff" if i % 2 else "#6fb2ff", 2.6 if i % 2 else 1.2), (x, Y - .03, 1.6), .012); B.kasten(f"n_pa{i}", (.30, .05, 3.1), mat("#223a86", .45, .05, glanz=.3), (x + .2, Y - .03, 1.6), .02)
    # große Bildwand mit deinem Foto
    B.kasten("n_bw", (1.10, .06, 1.30), mat("#0e1530", .3, 0, glanz=.5), (.62, Y - .16, 1.56), .025); p = flaeche("n_bb", [(.13, Y - .195, .96), (1.11, Y - .195, .96), (1.11, Y - .195, 2.16), (.13, Y - .195, 2.16)], mat("#ffffff", .5, 0, leucht=1.15, bild=T + "foto.png")); [setattr(p.data.uv_layers[0].data[i], "uv", u) for i, u in enumerate(((0, 0), (1, 0), (1, 1), (0, 1)))]; B.kasten("n_flor", (.78, .012, .115), mat("#08080c", .6, .1, 60), (.90, Y - .208, 1.94), .003, None, (0, 45, 0))
    # Pult
    bl, gl = mat("#24408f", .3, .04, glanz=.6), licht_mat("#ffd25a", 3.4); knete("n_pu", weg(.01, kas((0, .55, .40), (1.05, .34, .40), .06), kas((0, .95, .30), (.9, .3, .42), .02)), bl, .014); B.kasten("n_pp", (2.24, .80, .045), mat("#e9eef6", .2, 0, glanz=.7), (0, .54, .815), .016); B.kasten("n_pl", (1.9, .012, .030), gl, (0, .205, .70), .004); B.kasten("n_pl2", (1.9, .012, .030), gl, (0, .205, .12), .004); B.schrift("n_pt", "GLOTZE 24", mat("#ffffff", .5, 0, leucht=.6), .30, (0, .205, .41), (90, 0, 0), None, .010, D.ANTON, breit=1.6)
    R["blatt"] = B.leer("n_bl", (-.02, .36, .842)); [B.kasten(f"n_bl{i}", (.21, .29, .004), mat("#ffffff", .85, 0), (0, 0, .004 * i), .001, R["blatt"], (0, 0, (3, -4, 1)[i])) for i in range(3)]; t = becher("n_ta", "#3f86ff"); t.location = (.44, .38, .838)
    B.lampe("n_L1", "AREA", (-1.4, -1.6, 2.6), 70, "#fff1e0", 1.2, (0, .8, 1.1)); B.lampe("n_L2", "AREA", (1.6, -1.4, 2.0), 30, "#dfe9ff", 1.2, (0, .8, 1.1)); R["l3"] = B.lampe("n_L3", "AREA", (0, 1.9, 2.9), 34, "#8fb6ff", 1.4, (0, .7, 1.1)); B.welt("#33498f", .45); return R


# ================================================================== 5. Vor deiner Haustür
def haustuer():
    R = Q.strasse(); g = bpy.data.objects["s_auto"]; [bpy.data.objects.remove(o) for o in list(g.children_recursive) + [g]]; [bpy.data.objects.remove(o) for o in [o for o in bpy.data.objects if o.name.startswith("s_pf")]]; R["blaulicht"] = []
    R["foto"] = foto("a_foto", .34, .43); R["foto"].location = (.10, 1.30, .07); R["kerzen"] = []
    for i, (x, y, h) in enumerate(((-.30, 1.22, .15), (-.14, 1.12, .11), (.40, 1.18, .14), (.52, 1.02, .10), (-.46, 1.04, .12), (.27, 1.02, .09), (-.02, 1.02, .08))): k, f, l = kerze(f"a_k{i}", h); k.location = (x, y, .04); l.data.energy = 1.1; R["kerzen"].append((f, l, i))
    for i, (x, y) in enumerate(((-.62, 1.24), (.70, 1.26))): b = blumen(f"a_b{i}", ("#f3ead7", "#d65b8d", "#f3ead7", "#c23a2e", "#f3ead7", "#e2a21f") if i else ("#f3ead7",) * 6); b.location = (x, y, .05); b.scale = (1.25,) * 3
    bk = mat("#e2a21f", .4, .05, glanz=.4); B.kasten("a_br", (.24, .16, .30), bk, (-.86, 1.60, 1.10), .03); B.kasten("a_brs", (.17, .01, .02), mat("#2a2f36", .5, 0), (-.86, 1.515, 1.17), .004); return R


# ================================================================== 6. Bundestag
def bundestag():
    R = {}; Y = 5.2; wa = mat("#c7c9cc", .8, .12, 30); boden("u_boden", -5, 5, -3, Y, mat("#6d7480", .9, .3, 120)); wand("u_w", -5, 5, 0, 5., Y, wa, 1.); [B.kasten(f"u_r{i}", (.05, .10, 5.), mat("#aeb1b6", .7, .08), (-4.4 + .8 * i, Y - .04, 2.5), .015) for i in range(12)]
    B.kasten("u_bw", (2.05, .08, 1.62), mat("#14161c", .3, 0, glanz=.5), (0, Y - .20, 2.62), .03); p = flaeche("u_bb", [(-.96, Y - .245, 1.86), (.20, Y - .245, 1.86), (.20, Y - .245, 3.38), (-.96, Y - .245, 3.38)], mat("#ffffff", .5, 0, leucht=1.0, bild=T + "foto.png")); [setattr(p.data.uv_layers[0].data[i], "uv", u) for i, u in enumerate(((0, .02), (1, .02), (1, 1), (0, 1)))]; B.kasten("u_fl", (.80, .012, .13), mat("#08080c", .6, .1, 60), (-.05, Y - .26, 3.10), .003, None, (0, 45, 0))
    B.kasten("u_ts", (.70, .012, 1.52), licht_mat("#22283a", 1.), (.58, Y - .243, 2.62), .003); [B.schrift(f"u_t{i}", z, mat("#ffffff", .5, 0, leucht=1.), h, (.58, Y - .255, zz), (90, 0, 0), None, .001, D.ANTON, breit=.60) for i, (z, h, zz) in enumerate((("ER WILL", .20, 3.02), ("NUR AUF", .20, 2.76), ("DIE COUCH", .20, 2.50), ("SCHWEIGEMINUTE", .14, 2.12)))]
    # Fahnen, Rednerpult
    for s, F in ((-1, ("#17171a", "#c8202a", "#f2c230")), (1, ("#2247a5",) * 3)):
        B.zyl(f"u_fs{s}", .022, 3.1, mat("#d9b25a", .3, 0, glanz=.6), (s * 1.62, Y - .5, 0), n=14)
        for k, f in enumerate(F): V_ = [(s * 1.62 + (.02 + .60 * i / 11) * 1, Y - .52 - .06 * math.sin(i * .9), 2.98 - .30 * (k + j) - .012 * i) for j in (0, 1) for i in range(12)]; B.objekt(f"u_f{s}{k}", V_, [(i, i + 1, 13 + i, 12 + i) for i in range(11)], mat(f, .85, .15, 120))
    for i in range(12): a = i * math.pi / 6; B.kugel(f"u_st{i}", .024, mat("#f2c230", .4, 0), (1.62 + .32 + math.cos(a) * .17, Y - .62, 2.53 + math.sin(a) * .17), None, 10, (1, .3, 1))
    pu = mat("#8f959e", .5, .06, glanz=.2); B.kasten("u_pu", (1.3, .5, 1.0), pu, (0, 4.2, .5), .04); B.kasten("u_pp", (1.42, .60, .05), mat("#5b616b", .4, .05, glanz=.3), (0, 4.2, 1.02), .02); B.schrift("u_pt", "BUNDESTAG", mat("#ffffff", .6, 0), .20, (0, 3.94, .66), (90, 0, 0), None, .006, D.ANTON, breit=1.05); [B.rohr(f"u_m{s}", B.bogen((s * .12, 4.05, 1.04), (s * .10, 3.98, 1.22), (s * .04, 4.05, 1.28), 8), .008, mat("#22252b", .4, 0), n=8) for s in (-1, 1)]
    # Reihen mit stillen Abgeordneten, vor jedem ein Pult
    ar = [mensch(f"u_v{i}", i, "ernst") for i in range(8)]; ti = mat("#a98a62", .45, .12, 50, glanz=.2); st = mat("#5a55a8", .8, .2, 90); R["leute"] = []
    for r_, (y, n) in enumerate(((2.9, 9), (2.05, 8), (1.2, 6))):
        X = [(k - (n - 1) / 2) * .66 for k in range(n)]; R["leute"] += menge(f"u_a{r_}", ar, [(x, y) for x in X], 180, 5 + r_, 6); [B.kasten(f"u_sl{r_}{k}", (.44, .09, .46), st, (x, y - .30, .62), .04) for k, x in enumerate(X)]
    for r_, (y, n) in enumerate(((2.9, 9), (2.05, 8), (1.2, 6))): B.kasten(f"u_ti{r_}", (n * .66, .26, .05), ti, (0, y + .42, .66), .015); B.kasten(f"u_tv{r_}", (n * .66, .03, .62), ti, (0, y + .52, .33), .01)
    B.lampe("u_L1", "AREA", (0, 1.6, 4.6), 260, "#fff3e2", 3., (0, 2.6, .8)); B.lampe("u_L2", "AREA", (-2.4, -1.6, 2.8), 90, "#ffe6cc", 1.4, (0, 1.6, 1.1)); B.lampe("u_L3", "AREA", (2.6, -1.2, 2.2), 50, "#dfe8ff", 1.4, (0, 1.6, 1.1)); B.welt("#e6ebf5", .35); return R


# ================================================================== 7. Spendengala
def buchstaben(name, text, ort, h, farbe="#c23a2e", breit=1.9, kraft=1.6, eltern=None):
    """große Showbuchstaben: vorn leuchtende Farbe, hinten goldene Kante"""
    g = B.leer(name, ort, eltern); B.schrift(name + "_h", text, mat("#ffb52e", .35, 0, glanz=.6, leucht=.35), h, (0, .030, 0), (90, 0, 0), g, .020, D.ANTON, breit=breit * 1.0); o = B.schrift(name + "_v", text, licht_mat(farbe, kraft), h, (0, 0, 0), (90, 0, 0), g, .022, D.ANTON, breit=breit); bpy.data.objects[name + "_h"].data.bevel_depth = .016; bpy.data.objects[name + "_h"].data.bevel_resolution = 2; return g


def gala():
    R = {}; Y = 2.6; flaeche("l_boden", [(-3.4, -3, 0), (3.4, -3, 0), (3.4, Y, 0), (-3.4, Y, 0)], mat("#6a2a55", .12, 0, glanz=.7)); vorhang("l_vh", -3.2, 3.2, Y, 0, 4.4, "#a3203a", 16); R["birnen"] = []
    B.kasten("l_bg", (2.60, .10, 1.30), mat("#2b1238", .4, .03, glanz=.4), (0, Y - .24, 2.38), .05); buchstaben("l_t1", "RETTET", (0, Y - .33, 2.605), .80, "#ff2d2d", 1.55, 1.15); buchstaben("l_t2", "SILVESTER", (0, Y - .33, 2.035), .80, "#ffeec2", 2.05, 1.5)
    P = [(-1.24 + .155 * i, 3.00) for i in range(17)] + [(1.24, 3.00 - .155 * i) for i in range(1, 9)] + [(1.24 - .155 * i, 1.76) for i in range(17)] + [(-1.24, 1.76 + .155 * i) for i in range(1, 8)]
    for i, (x, z) in enumerate(P): R["birnen"].append(B.kugel(f"l_bi{i}", .026, licht_mat("#ffd98a", 12. if i % 2 else 3.), (x, Y - .32, z), n=12))
    # Bühnenkante, Podeste
    B.kasten("l_pod", (3.4, 1.3, .14), mat("#3a1a4a", .3, .03, glanz=.5), (0, 1.75, .07), .03); [B.kugel(f"l_pk{i}", .022, licht_mat("#ffd98a", 9.), (-1.6 + .2 * i, 1.09, .10), n=10) for i in range(17)]
    # Spendenstand
    g = B.leer("l_stand", (0, 1.62, .14)); B.kasten("l_sb", (1.96, .10, .62), mat("#15101f", .3, 0, glanz=.6), (0, 0, 1.02), .035, g); B.kasten("l_sr", (2.06, .06, .72), licht_mat("#ffcf5a", 3.), (0, .03, 1.02), .04, g); [B.kasten(f"l_sf{s}", (.07, .07, .74), mat("#2b2f36", .4, 0, glanz=.5), (s * .8, .02, .37), .01, g) for s in (-1, 1)]
    R["zahl"] = B.schrift("l_sz", "4.000.000 €", licht_mat("#ffe27a", 4.), .37, (0, -.058, .99), (90, 0, 0), g, .004, D.ANTON); R["zahl"].scale = (.92,) * 3; R["stand"] = g
    # Tisch mit Sparschwein
    ti = B.leer("l_tisch"); m = mat("#f3ead7", .9, .2, 90); B.zyl("l_tt", .34, .035, mat("#8a5632", .4, .1, 50, glanz=.3), (0, 0, .50), ti, n=40); B.dreh("l_td", [(.355, .04), (.36, .30), (.345, .52), (.33, .542), (0, .543)], mat("#3f7fa8", .9, .2, 90), eltern=ti, n=44, zu=False); R["tisch"] = ti; R["schwein"] = sparschwein("l_sw"); R["hammer"] = hammer("l_ha")
    q = np.random.default_rng(8); R["muenzen"], R["scherben"] = [], []
    for i in range(70): o = B.zyl(f"l_mu{i}", .021 if i % 3 else .026, .006, mat("#f0c23a" if i % 4 else "#d98a4a", .2, 0, glanz=.9), n=18, rund=.002); R["muenzen"].append((o, Vector((q.uniform(-1.5, 1.5), q.uniform(-1.5, .7), q.uniform(1.2, 3.4))), q.uniform(-14, 14, 3)))
    for i in range(26): o = knete(f"l_ss{i}", nur(ell((0, 0, 0), (.10, .10, .10)), weg(0, kas((.085, 0, 0), (.03, q.uniform(.015, .035), q.uniform(.015, .04)), .003), ell((0, 0, 0), (.088, .088, .088)))), mat("#ee9aa8", .3, .05, glanz=.6), .005); R["scherben"].append((o, Vector((q.uniform(-1.9, 1.9), q.uniform(-1.8, .8), q.uniform(.6, 2.6))), q.uniform(-10, 10, 3)))
    # Grill auf dem Samtsockel
    so = B.leer("l_sockel"); B.dreh("l_so", [(.40, 0), (.40, .05), (.33, .09), (.30, .60), (.36, .66), (.36, .70), (0, .70)], mat("#e9e2d2", .5, .08, glanz=.2), eltern=so, n=44, zu=False); knete("l_ki", beulig(nur(ell((0, 0, .745), (.42, .50, .12)), kas((0, 0, .745), (.34, .42, .055), .04), .03), .006, .15, 2), mat("#8a1f3a", .9, .4, 70), .010, so); [knete(f"l_qu{i}", zus(.01, ell((x * .292, y * .360, .742), (.030, .030, .030)), kap((x * .296, y * .366, .725), (x * .312, y * .388, .630), .012, .024)), mat("#d9a441", .4, .2, glanz=.4), .005, so) for i, (x, y) in enumerate(((-1, -1), (1, -1), (-1, 1), (1, 1)))]
    gr, _ = D.grill("l_grill", (0, 0, .80), (0, 0, 90), kabel=False, eltern=so); gr.scale = (1.22,) * 3; knete("l_sl", zus(.010, *[ring((s * .078, 0, 1.152), .050, .017, (90, 0, 0)) for s in (-1, 1)], *[kap((0, 0, 1.112), (s * .045, 0, 1.122), .017) for s in (-1, 1)], ell((0, -.012, 1.112), (.030, .028, .028)), *[kap((s * .02, -.01, 1.100), (s * .150, -.025, 1.062), .012, .017) for s in (-1, 1)]), mat("#f2c230", .35, .05, glanz=.7), .005, so); R["sockel"] = so    # goldene Schleife mit offenen Schlaufen
    # Telefontische mit Helferinnen im Hintergrund: Köpfe hinter einer Theke
    for s in (-1, 1): B.kasten(f"l_th{s}", (1.05, .34, .80), mat("#e2a21f", .4, .04, glanz=.4), (s * 1.78, 1.05, .40), .03); B.schrift(f"l_tht{s}", "0800-RUHE", mat("#4a1a2a", .5, 0), .15, (s * 1.78, .872, .52), (90, 0, 0), None, .002, D.ANTON, breit=.86); [knete(f"l_te{s}{k}", zus(.01, kas((s * 1.78 + x, 1.00, .835), (.075, .065, .030), .02), kap((s * 1.78 + x - .07, 1.0, .885), (s * 1.78 + x + .07, 1.0, .885), .020)), mat("#c23a2e", .3, .04, glanz=.6), .006) for k, x in enumerate((-.26, .26))]
    q = np.random.default_rng(6); R["konf"] = []
    for i in range(120): o = B.objekt(f"l_ko{i}", [(-.012, 0, -.009), (.012, 0, -.009), (.012, 0, .009), (-.012, 0, .009)], [(0, 1, 2, 3)], mat(("#e2a21f", "#c23a2e", "#f3ead7", "#d65b8d", "#3f8fbf", "#ffd25a")[i % 6], .4, 0), weich=False); R["konf"].append((o, Vector((q.uniform(-1.4, 1.4), q.uniform(-1.0, 1.6), q.uniform(1.8, 3.2))), q.uniform(-7, 7, 3), q.uniform(.35, .75)))
    R["l1"] = B.lampe("l_L1", "AREA", (-1.6, -2.0, 2.9), 105, "#ffe2bc", 1.3, (0, .8, .9)); B.lampe("l_L2", "AREA", (1.9, -1.4, 2.1), 42, "#ffb9d8", 1.1, (0, .8, .9)); B.lampe("l_L3", "AREA", (0, 2.0, 3.8), 55, "#ffd08a", 1.6, (0, .7, .8)); R["spot"] = B.lampe("l_sp", "SPOT", (0, -.4, 3.4), 0, "#fff3d8", .12, (0, 1.0, .8), winkel=26); B.welt("#7a3a66", .40); return R


# ================================================================== 8. Der Platz mit 80 Millionen Menschen
def himmel(unten, mitte, oben, staerke, pm=.22, po=.75):
    """Himmel als Verlauf nach Blickrichtung"""
    s = bpy.context.scene; w = s.world = s.world or bpy.data.worlds.new("Welt"); w.use_nodes = True; N, L = w.node_tree.nodes, w.node_tree.links; b = N["Background"]; c = N.new("ShaderNodeTexCoord"); x = N.new("ShaderNodeSeparateXYZ"); r = N.new("ShaderNodeValToRGB"); L.new(c.outputs["Generated"], x.inputs[0]); L.new(x.outputs["Z"], r.inputs[0]); e = r.color_ramp.elements; e[0].position, e[1].position = .0, po; e[0].color = (*B.rgb(unten), 1); e[1].color = (*B.rgb(oben), 1); q = e.new(pm); q.color = (*B.rgb(mitte), 1); L.new(r.outputs[0], b.inputs[0]); b.inputs[1].default_value = staerke; return b


def sterne(name, n, r, m, s=3):
    """Sterne auf einer Halbkugel, ein Netz"""
    q = np.random.default_rng(s); a = q.uniform(0, 2 * np.pi, n); h = q.uniform(.10, 1., n); k = np.sqrt(1 - h * h); P = np.stack([np.cos(a) * k, np.sin(a) * k, h], 1) * r; G = q.choice((.05, .07, .07, .10, .15) if n < 1000 else (.05, .06, .07, .09, .12, .20), n) * r / 45; O = np.array([(1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1)], float); F_ = np.array([(0, 2, 4), (2, 1, 4), (1, 3, 4), (3, 0, 4), (2, 0, 5), (1, 2, 5), (3, 1, 5), (0, 3, 5)])
    return B.objekt(name, (P[:, None] + O[None] * G[:, None, None]).reshape(-1, 3), (F_[None] + 6 * np.arange(n)[:, None, None]).reshape(-1, 3), m)


def skyline(name, y, x0, x1, wand_, dach, fenster, s=4, an=.6):
    """Häuserreihe mit Schneedächern und erleuchteten Fenstern, drei Netze"""
    q = np.random.default_rng(s); W_, D_, F_ = [], [], []; x = x0
    while x < x1:
        b, h = q.uniform(2.0, 4.2), q.uniform(3.2, 8.5); W_ += [[(x, y, 0), (x + b, y, 0), (x + b, y, h), (x, y, h)]]; g = q.uniform(.9, 1.9)
        if q.random() < .78: D_ += [[(x - .2, y - .1, h), (x + b + .2, y - .1, h), (x + b / 2 + .15, y, h + g), (x + b / 2 - .15, y, h + g)]]
        else: D_ += [[(x - .1, y - .1, h), (x + b + .1, y - .1, h), (x + b + .1, y - .1, h + .28), (x - .1, y - .1, h + .28)]]
        nx, nz = int(b / .72), int((h - .6) / .95); [F_.append([(x + (b - nx * .72) / 2 + .16 + i * .72, y - .05, .7 + j * .95), (x + (b - nx * .72) / 2 + .56 + i * .72, y - .05, .7 + j * .95), (x + (b - nx * .72) / 2 + .56 + i * .72, y - .05, 1.24 + j * .95), (x + (b - nx * .72) / 2 + .16 + i * .72, y - .05, 1.24 + j * .95)]) for i in range(nx) for j in range(nz) if q.random() < an]; x += b + q.uniform(0, .25)
    return [B.objekt(f"{name}{i}", np.array(P).reshape(-1, 3), np.arange(len(P) * 4).reshape(-1, 4), m, weich=False) for i, (P, m) in enumerate(((W_, wand_), (D_, dach), (F_, fenster)))]


def mond(name, r=.55):
    """Mond mit Kratern an einer Zugschnur; Rückgabe (Gruppe, Körper, Schnur, Knauf)"""
    o = B.leer(name); f = ell((0, 0, 0), (r, r, r)); K = []                       # Krater nur auf der Scheibe, am Rand würden sie den Umriss anschneiden
    for x, z, g in ((-.40, .27, .26), (.27, .42, .17), (.06, -.03, .12), (.45, -.10, .22), (-.16, -.48, .20), (-.60, -.15, .12), (.24, -.54, .13), (-.06, .62, .11)): c = np.array((x, -math.sqrt(1 - x * x - z * z), z)); g *= r; K.append(ell(c * (r + g * .45), (g,) * 3))
    k = knete(name + "_k", weg(.03 * r, f, *K), mat("#ffe39a", .85, .30, 12, leucht=.62), .028 * r, o); return o, k


def platz(morgen=False):
    R = {}; sn = mat("#e9f0ff" if not morgen else "#f6f8ff", .75, .3, 9); flaeche("o_schnee", [(-60, -30, -.012), (60, -30, -.012), (60, 46, -.012), (-60, 46, -.012)], sn); knete("o_boden", beulig(kas((0, .9, -.075), (4.2, 3.0, .08), .03), .018, .8, 4), mat("#e9f0ff" if not morgen else "#f6f8ff", .75, .35, 28), .06)
    if morgen: skyline("o_sk", 40, -46, 46, mat("#c79a86", .9, 0), mat("#ffffff", .8, 0), mat("#5f7896", .3, 0, glanz=.5)); himmel("#ff8f3f", "#ffc985", "#4f9bf0", .95, .10, .42)
    else: skyline("o_sk", 40, -46, 46, mat("#2b2f63", .9, 0, leucht=.10), mat("#c9d5ff", .8, 0, leucht=.12), licht_mat("#ffc76a", 3.2)); R["himmel"] = himmel("#5a5fae", "#2a2f78", "#0d1238", .75); R["sterne"] = sterne("o_st", 420, 45, licht_mat("#fff6df", 5.)); R["sterne2"] = sterne("o_st2", 1100, 45, licht_mat("#eef3ff", 7.), 8)
    # Couch auf rotem Teppich
    R["sofa"] = sofa("o_sofa"); R["kissen"] = kissen("o_kis", "#e2a21f", R["sofa"]); R["kissen"].location = (.54, .08, .66); R["kissen"].rotation_euler = (math.radians(-14), math.radians(12), 0)
    knete("o_tp", beulig(kas((0, -.10, .004), (1.35, .85, .016), .012), .003, .3, 2), mat("#b3283a", .95, .4, 90), .022); [B.kasten(f"o_tk{s}", (2.70, .04, .012), mat("#e9c46a", .8, .1), (0, -.10 + s * .78, .022), .004) for s in (-1, 1)]
    q = np.random.default_rng(9)
    if not morgen:
        R["schnee"] = schnee("o_fl", 420, (-3.4, 3.4), (-2.6, 7.), (0, 4.4), .013, rund=True)
        # Lichterketten über der Menge, an Masten
        ma = mat("#2a2f45", .5, 0, glanz=.4)
        for i, (y, h) in enumerate(((3.6, 3.7), (7.5, 4.3), (13, 5.2))): [B.zyl(f"o_ma{i}{s}", .05, h + .1, ma, (s * (2.9 + y * .42), y, 0), n=12) for s in (-1, 1)]; lichterkette(f"o_lk{i}", (-(2.9 + y * .42), y, h), (2.9 + y * .42, y, h), .55, 22 + 6 * i, ("#ffb53a", "#ff4a48", "#3f9dff", "#4fe070"), 2.0, .040 + .012 * i)
        R["feuer"] = grossfeuerwerk("o_fw", 34, ((-7.2, 17.5, 6.4, "#ffc21a", "#ff4d5e"), (6.6, 20.5, 7.2, "#ff3b58", "#ffd23a"), (-.4, 13.6, 4.4, "#3fb4ff", "#ffffff"), (10.6, 13.4, 4.4, "#5dff6a", "#ffe07a"), (-11.0, 25.5, 5.4, "#ff5ae0", "#7ad0ff"),
                                                (1.6, 28.0, 6.2, "#ff8a1f", "#fff0b0"), (-3.4, 23.6, 4.4, "#9a6bff", "#ff9df0"), (11.6, 27.5, 5.0, "#2fe6d2", "#ffffff"), (-11.4, 12.4, 3.8, "#ff6a3a", "#ffd23a"), (4.8, 12.2, 3.4, "#ffe07a", "#ff6a7c")), 1.6)
        # Uhr auf der Videowand
        u = B.leer("o_uhr", (0, 6.4, 0)); B.kasten("o_uw", (3.5, .16, 1.5), mat("#0c0f1e", .3, 0, glanz=.6), (0, 0, 3.55), .05, u); B.kasten("o_ur", (3.66, .10, 1.66), licht_mat("#ffcf5a", 2.4), (0, .05, 3.55), .06, u); [B.kasten(f"o_um{s}", (.12, .12, 3.0), mat("#2a2f45", .5, 0, glanz=.4), (s * 1.5, .04, 1.5), .02, u) for s in (-1, 1)]; R["zeit"] = B.schrift("o_uz", "23:59:57", licht_mat("#ffffff", 3.4), .86, (0, -.09, 3.66), (90, 0, 0), u, .003, D.ANTON); R["zeit"].scale = (.93,) * 3; B.schrift("o_ut", "NUR FÜR DICH", licht_mat("#ffcf5a", 3.), .27, (0, -.09, 3.02), (90, 0, 0), u, .002, D.ANTON); R["uhr"] = u
        # Anzeigetafel der Bahn
        a = B.leer("o_tafel", (0, 0, 0)); B.kasten("o_ta", (1.46, .10, .92), mat("#16234a", .35, 0, glanz=.5), (0, 0, 1.62), .03, a); B.kasten("o_tb", (1.54, .06, 1.0), mat("#e8ecf4", .4, 0, glanz=.5), (0, .03, 1.62), .035, a); B.zyl("o_tm", .045, 1.2, mat("#8f98a8", .3, 0, glanz=.6), (0, .05, 0), a, n=16)
        [B.schrift(f"o_t{i}{k}", z, licht_mat(f, 2.6), .138, (x, -.056, 1.94 - .165 * i), (90, 0, 0), a, .001, D.ANTON, mitte=False) for i, (l, r_, o_) in enumerate((("ZUG", "ZIEL", "ANKUNFT"), ("107", "DEINE COUCH", "PÜNKTLICH"), ("212", "DEINE COUCH", "PÜNKTLICH"), ("31", "DEINE COUCH", "PÜNKTLICH"), ("8", "DEINE COUCH", "PÜNKTLICH"))) for k, (z, x, f) in enumerate(((l, -.68, "#ffffff"), (r_, -.42, "#ffffff"), (o_, .17, "#ffffff" if i == 0 else "#8dff9a")))]; R["tafel"] = a
        # Mond, Schnur, Leiter
        R["mond"], R["mondk"] = mond("o_mo", .62); R["schnur"] = B.rohr("o_mos", [(0, 0, 0), (0, 0, -.5), (0, 0, -1.)], .009, mat("#f3ead7", .7, .1), n=8); R["knauf"] = knete("o_mok", zus(.01, ell((0, 0, 0), (.035, .035, .045)), kap((0, 0, 0), (0, 0, .06), .014)), mat("#c23a2e", .3, .05, glanz=.6), .005); R["leiter"] = leiter("o_lei", 2.7)
        R["l1"] = B.lampe("o_L1", "AREA", (-1.8, -2.8, 2.9), 88, "#dbe2ff", 1.4, (0, .4, .8)); R["l2"] = B.lampe("o_L2", "AREA", (1.9, -2.2, 1.9), 44, "#ffcf9a", 1.1, (0, .4, .8)); R["l3"] = B.lampe("o_L3", "AREA", (0, 2.4, 3.2), 60, "#ffd89a", 1.8, (0, .3, .6)); R["sonne"] = B.lampe("o_S", "SUN", (0, -6, 9), 1.25, "#c2cdff", 8, (0, 8, 0)); R["nacht"] = B.lampe("o_N", "POINT", (.9, -.5, 1.0), 0, "#ffb866", .12)
    else:
        for i in range(90): B.objekt(f"o_ko{i}", [(-.018, -.012, 0), (.018, -.012, 0), (.018, .012, 0), (-.018, .012, 0)], [(0, 1, 2, 3)], mat(("#e2a21f", "#c23a2e", "#3f8fbf", "#d65b8d", "#4a9b57")[i % 5], .6, 0), None, (q.uniform(-2.6, 2.6), q.uniform(-1.6, 6.), .024), weich=False)
        for i, (x, y, w, f) in enumerate(((-1.5, 1.5, 70, "#e23b3b"), (1.35, 2.1, -80, "#3f8fbf"), (-2.3, 3.2, 95, "#f6c53a"), (2.4, 4.4, 60, "#4a9b57"), (.4, 3.6, -95, "#d65b8d"), (-.9, 5.4, 85, "#3f8fbf"))): g = B.leer(f"o_hu{i}", (x, y, .11), None, (0, w, 20 * i)); [B.dreh(f"o_hu{i}{k}", [(.115 * (1 - k / 5), .25 * k / 5), (.115 * (1 - (k + 1) / 5) + 1e-4, .25 * (k + 1) / 5)], mat(f if k % 2 else "#f7d04a", .5, .1), eltern=g, n=28, zu=False) for k in range(5)]
        R["l1"] = B.lampe("o_L1", "AREA", (-2.2, -2.4, 2.4), 70, "#ffdcb0", 1.4, (0, .4, .8)); R["sonne"] = B.lampe("o_S", "SUN", (8, -5, 5), 3.4, "#ffd7a0", 4, (0, 1, .4)); R["l3"] = B.lampe("o_L3", "AREA", (1.6, 1.8, 2.4), 30, "#fff0d8", 1.4, (0, .2, .7))
    # Fußspuren im Schnee: Sohle und Absatz, flach und ohne eigenen Schatten (sonst wirken sie wie schwebende Scheiben)
    sp = mat("#aab6d8" if not morgen else "#cfd8ee", .95, 0); V_, F_ = [], []; e = np.linspace(0, 2 * np.pi, 20, endpoint=False)
    for i in range(900):
        x, y, w = q.uniform(-9, 9), q.uniform(-3, 16), q.uniform(-.7, .7) + (math.pi if i % 2 else 0); M_ = np.array([(math.cos(w), math.sin(w)), (-math.sin(w), math.cos(w))])
        for a, b, m in ((.044, .072, .046), (.034, .036, -.078)): P = np.stack([np.cos(e) * a * (1 + .14 * np.sin(e)), np.sin(e) * b + m], 1) @ M_; F_.append(np.arange(20) + 20 * len(V_)); V_.append(np.c_[P + (x, y), np.full(20, .0185 if abs(x) < 4.1 and -2. < y < 3.8 else -.009)])
    R["spuren"] = B.objekt("o_spu", np.concatenate(V_), np.array(F_), sp, weich=False); R["spuren"].visible_shadow = False; return R


def volk(R, arten=8, dichte=.62, y0=3.1, y1=31.):
    """die Menge auf dem Platz: Jubel mit Hütchen und (gleich viele) leise Heimgeher, vorn dicht, hinten nur noch Köpfe"""
    q = np.random.default_rng(21); O = []; y = y0; k = 0
    while y < y1:
        b = 1.5 + y * .50; s = dichte * (1 + y * .012); n = int(2 * b / s); O += [(-b + s * (i + .5 * (k % 2)) + q.uniform(-.09, .09), y + q.uniform(-.10, .10)) for i in range(n + 1)]; y += s * .92; k += 1
    j = [mensch(f"v_j{i}", i, "jubel") for i in range(arten)]; l = [mensch(f"v_l{i}", i, "steht") for i in range(arten)]; R["volk"] = menge("v_m", j, O, 0, 3, 9); R["leise"] = menge("v_n", l, O, 0, 3, 9); [setattr(o, "hide_render", True) for o, *_ in R["volk"] + R["leise"]]; return R
