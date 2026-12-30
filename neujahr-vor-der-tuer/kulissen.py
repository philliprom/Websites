"""Alle Schauplätze. Jede Funktion baut den Raum und gibt ein Wörterbuch mit den beweglichen Teilen zurück. Blickrichtung der Kamera: +y."""
import math

import bpy
import numpy as np
from mathutils import Vector

import bau as B
import dinge as D
from bau import beulig, ell, kap, kas, knete, licht_mat, mat, nur, ring, weg, zus

T = __file__.rsplit("/", 1)[0] + "/build/tex/"


def flaeche(name, P, m, uv=1., eltern=None):
    """ebenes Viereck aus vier Ecken, Muster in Metern (uv = Kacheln je Meter)"""
    P = [Vector(p) for p in P]; o = B.objekt(name, np.array(P), np.array([[0, 1, 2, 3]]), m, eltern, weich=False); u = (P[1] - P[0]).normalized(); n = u.cross(P[3] - P[0]).normalized(); v = n.cross(u); L = o.data.uv_layers.new(name="UVMap")
    for i, p in enumerate(P): L.data[i].uv = (p.dot(u) * uv, p.dot(v) * uv)
    return o


def wand(name, x0, x1, z0, z1, y, m, uv=1., loch=None):
    """Rückwand bei y (Blick nach −y), loch = (x0, x1, z0, z1)"""
    if not loch: return [flaeche(name, [(x0, y, z0), (x1, y, z0), (x1, y, z1), (x0, y, z1)], m, uv)]
    a, b, c, d = loch; R = [(x0, a, z0, z1), (b, x1, z0, z1), (a, b, z0, c), (a, b, d, z1)]
    return [flaeche(f"{name}{i}", [(p, y, r), (q, y, r), (q, y, s), (p, y, s)], m, uv) for i, (p, q, r, s) in enumerate(R)]


def seite(name, x, y0, y1, z0, z1, m, uv=1.):
    P = [(x, y1, z0), (x, y0, z0), (x, y0, z1), (x, y1, z1)] if x > 0 else [(x, y0, z0), (x, y1, z0), (x, y1, z1), (x, y0, z1)]; return flaeche(name, P, m, uv)


def boden(name, x0, x1, y0, y1, m, uv=1., z=0.): return flaeche(name, [(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)], m, uv)


def lichterkette(name, a, b, hang=.18, n=14, farben=("#ffd27a",), kraft=7., r=.018, eltern=None):
    a, b = np.array(a, float), np.array(b, float); t = np.linspace(0, 1, max(12, n * 2)); P = a + (b - a) * t[:, None]; P[:, 2] -= hang * 4 * t * (1 - t); B.rohr(name + "_k", P, .0045, mat("#2b3a2e", .6, 0), eltern, 6); L = []
    for i in range(n):
        u = (i + .5) / n; p = a + (b - a) * u; p[2] -= hang * 4 * u * (1 - u) + .028; L.append(B.kugel(f"{name}_{i}", r, licht_mat(farben[i % len(farben)], kraft), p, eltern, 12, (1, 1, 1.35)))
    return L


def schnee(name, n=220, x=(-2, 2), y=(-1.5, 2.5), z=(0, 3), r=.011, s=1, eltern=None, rund=False):
    """fallender Schnee als ein Netz; mit schneit(o, t) je Bild verschieben"""
    q = np.random.default_rng(s); P = np.stack([q.uniform(*x, n), q.uniform(*y, n), q.uniform(*z, n)], 1); G = q.uniform(.6, 1.5, n) * r; g = (1 + 5 ** .5) / 2; O = np.array([(-1, g, 0), (1, g, 0), (-1, -g, 0), (1, -g, 0), (0, -1, g), (0, 1, g), (0, -1, -g), (0, 1, -g), (g, 0, -1), (g, 0, 1), (-g, 0, -1), (-g, 0, 1)]) / 1.9
    D8 = np.array([(0, 11, 5), (0, 5, 1), (0, 1, 7), (0, 7, 10), (0, 10, 11), (1, 5, 9), (5, 11, 4), (11, 10, 2), (10, 7, 6), (7, 1, 8), (3, 9, 4), (3, 4, 2), (3, 2, 6), (3, 6, 8), (3, 8, 9), (4, 9, 5), (2, 4, 11), (6, 2, 10), (8, 6, 7), (9, 8, 1)])
    if rund:                                                                     # einmal feiner geteilt: aus der Nähe rund statt sechseckig
        O = [tuple(v) for v in O]; M_ = {}; m = lambda a, b: M_.setdefault((min(a, b), max(a, b)), len(M_)); D9 = []
        for a, b, c in D8.tolist(): ab, bc, ca = 12 + m(a, b), 12 + m(b, c), 12 + m(c, a); D9 += [(a, ab, ca), (b, bc, ab), (c, ca, bc), (ab, bc, ca)]
        O += [None] * len(M_)
        for (a, b), i in M_.items(): v = np.array(O[a]) + np.array(O[b]); O[12 + i] = tuple(v / np.linalg.norm(v))
        O = np.array(O); D8 = np.array(D9)
    V = (P[:, None] + O[None] * G[:, None, None]).reshape(-1, 3); Q = (D8[None] + len(O) * np.arange(n)[:, None, None]).reshape(-1, 3); o = B.objekt(name, V, Q, licht_mat("#eef4ff", 1.1), eltern); return dict(o=o, P=P, G=G, O=O, z=z, v=q.uniform(.55, 1., n), w=q.uniform(0, 6.28, n))


def schneit(S, t, tempo=.75, wind=.12, linse=None):
    """linse = Ort der Kamera: Flocken direkt davor bleiben weg, sonst sind sie groß und eckig"""
    P = S["P"].copy(); z0, z1 = S["z"]; P[:, 2] = z0 + (P[:, 2] - z0 - t * tempo * S["v"]) % (z1 - z0); P[:, 0] += np.sin(t * 1.3 + S["w"]) * .05 + wind * np.sin(t * .4 + S["w"] * .3); S["o"].data.vertices.foreach_set("co", (P[:, None] + S["O"][None] * (S["G"] * (1 if linse is None else np.clip((np.linalg.norm(P - np.array(linse), axis=1) - .9) / .5, 0, 1)))[:, None, None]).astype(np.float32).ravel()); S["o"].data.update()


def baum(name, ort, h=1.55, farben=("#e2a21f", "#c23a2e", "#d65b8d", "#f3ead7"), eltern=None):
    g = B.leer(name, ort, eltern); gr = mat("#2f6b45", .8, .6, 45); B.zyl(name + "_st", .05, .22, mat("#6b4527", .8, .4), (0, 0, 0), g); n = 5
    for i in range(n):
        z = .16 + (h - .30) * i / n; r = .46 * (1 - i / n * .80) * h / 1.55; hh = h * .34; W = np.linspace(0, 2 * np.pi, 40, endpoint=False); B.dreh(f"{name}_l{i}", [(0, 0.02), (r * .82, -.015), (r, .012), (r * .93, .05), (r * .5, hh * .52), (.012, hh)], gr, (0, 0, z), g, n=28)
        for k in range(max(3, 8 - i)): a = k * 2.39996 + i * .9; B.kugel(f"{name}_k{i}{k}", .030, mat(farben[(k + i) % len(farben)], .16, 0, glanz=1.), (math.cos(a) * r * .93, math.sin(a) * r * .93, z + .018), g, 16)
        for k in range(max(3, 9 - i)): a = k * 2.1 + i * .5; B.kugel(f"{name}_b{i}{k}", .013, licht_mat("#ffd98a", 9.), (math.cos(a) * r * .80, math.sin(a) * r * .80, z + .085), g, 10)
    S = [kap((0, 0, 0), (math.sin(a) * .085, 0, math.cos(a) * .085), .026, .010) for a in np.arange(5) * 2 * np.pi / 5]; knete(name + "_stern", zus(.012, *S), licht_mat("#ffdf6e", 3.), .005, g, (0, 0, h + .10)); return g


def stuhl(name, ort, dreh, farbe="#7a4a2a", eltern=None):
    g = B.leer(name, ort, eltern, (0, 0, dreh)); m = mat(farbe, .5, .2, 50, glanz=.2); B.kasten(name + "_s", (.42, .40, .05), m, (0, 0, .40), .02, g)
    for x in (-.17, .17):
        B.rohr(f"{name}_l{x}", [(x, .17, 0), (x, .185, .4), (x, .215, .95)], .021, m, g, 10); B.rohr(f"{name}_v{x}", [(x, -.16, 0), (x, -.16, .2), (x, -.16, .39)], .021, m, g, 10)
    for z in (.62, .78, .93): B.rohr(f"{name}_q{z}", B.bogen((-.17, .19 + z * .02, z), (0, .235 + z * .02, z + .02), (.17, .19 + z * .02, z), 8), .019, m, g, 10)
    return g


def rahmen(name, ort, b, h, bild=None, farbe="#d9a441", rot=(0, 0, 0), grund="#e9dfc8"):
    g = B.leer(name, ort, None, rot); m = mat(farbe, .35, .1, glanz=.4)
    for i, (w, hh, x, z) in enumerate(((b + .04, .026, 0, h / 2), (b + .04, .026, 0, -h / 2), (.026, h, -b / 2, 0), (.026, h, b / 2, 0))): B.kasten(f"{name}_{i}", (w, .028, hh), m, (x, 0, z), .008, g)
    o = flaeche(name + "_b", [(-b / 2, .002, -h / 2), (b / 2, .002, -h / 2), (b / 2, .002, h / 2), (-b / 2, .002, h / 2)], mat("#ffffff", .7, 0, bild=bild) if bild else mat(grund, .8, .1), 1., g)
    if bild:
        for i, u in enumerate(((0, 0), (1, 0), (1, 1), (0, 1))): o.data.uv_layers[0].data[i].uv = u
    return g


def vorhang(name, x0, x1, y, z0, z1, farbe, n=5):
    X = np.linspace(x0, x1, 40); Z = np.linspace(z0, z1, 6); V = [(x, y - .035 * math.sin((x - x0) / (x1 - x0) * n * 2 * math.pi) * (1.15 - .3 * (z - z0) / (z1 - z0)), z) for z in Z for x in X]; Q = [(j * 40 + i, j * 40 + i + 1, (j + 1) * 40 + i + 1, (j + 1) * 40 + i) for j in range(5) for i in range(39)]; return B.objekt(name, V, Q, mat(farbe, .85, .25, 120))


def feuerwerk(name, y, orte, farben):
    """Raketen am Himmel: je Ort ein Strahlenkranz; funkt(F, i, p) stellt den Fortschritt 0…1 (None = aus)"""
    F = []
    for i, ((x, z, r), f) in enumerate(zip(orte, farben)):
        g = B.leer(f"{name}{i}", (x, y, z)); m = licht_mat(f, 9.)
        for k in range(26): a = k * 2.39996; q = math.sqrt((k + .5) / 26); B.kugel(f"{name}{i}_{k}", .021 * r / .4, m, (math.cos(a) * q * r, 0, math.sin(a) * q * r), g, 8)
        for k in range(10): a = k * math.pi / 5; B.rohr(f"{name}{i}_s{k}", np.linspace((math.cos(a) * r * .35, .01, math.sin(a) * r * .35), (math.cos(a) * r * .86, .01, math.sin(a) * r * .86), 4), .0065 * r / .4, m, g, 6)
        F.append(g)
    return F


def funkt(F, i, p): F[i].scale = (1e-4,) * 3 if p is None else (min(1., .15 + 1.1 * math.sqrt(max(p, 0))) * (1 if p < .75 else max(1e-3, (1 - p) / .25)),) * 3


# ================================================================== 1. Esszimmer an Silvester
def esszimmer(jahr="2027", gaeste=4, licht=1.):
    R = {}; tap = mat("#2d6a70", .85, 0, bild=T + "tapete.png"); boden("e_boden", -2.6, 2.6, -3.2, 2.1, mat("#a8703e", .45, 0, bild=T + "dielen.png"), .55); flaeche("e_tepp", [(-1.5, -1.7, .006), (1.5, -1.7, .006), (1.5, 1.8, .006), (-1.5, 1.8, .006)], mat("#8d2f3b", .95, 0, bild=T + "teppich.png"), .333)
    FE = (-.60, .60, 1.16, 2.16); wand("e_wand", -2.6, 2.6, .78, 2.75, 2.1, tap, .95, FE); seite("e_li", -2.3, -3.2, 2.1, .78, 2.75, tap, .95); seite("e_re", 2.3, -3.2, 2.1, .78, 2.75, tap, .95); boden("e_decke", -2.6, 2.6, -3.2, 2.1, mat("#efe6d4", .9, .1), 1., 2.75)
    we = mat("#efe7d6", .5, .08, 40, glanz=.15); B.kasten("e_sockel", (5.2, .04, .80), we, (0, 2.09, .40), .004); B.kasten("e_leiste", (5.2, .07, .05), we, (0, 2.075, .80), .015)
    for i in range(9): B.kasten(f"e_feld{i}", (.44, .03, .52), we, (-2.2 + i * .55, 2.066, .40), .012)
    for s in (-1, 1): B.kasten(f"e_so{s}", (.04, 5.3, .80), we, (s * 2.29, -.55, .40), .004); B.kasten(f"e_sl{s}", (.07, 5.3, .05), we, (s * 2.275, -.55, .80), .015)
    # Fenster
    R["himmel"] = flaeche("e_nacht", [(-1.9, 4.4, .55), (1.9, 4.4, .55), (1.9, 4.4, 3.4), (-1.9, 4.4, 3.4)], mat("#18204a", .9, 0, leucht=1.15, bild=T + "nacht.png"), .30)
    for li, u in zip(range(4), ((0, 0), (1, 0), (1, .75), (0, .75))): R["himmel"].data.uv_layers[0].data[li].uv = u
    x0, x1, z0, z1 = FE; fr = []
    for i, (w, h, x, z) in enumerate(((1.32, .075, 0, z1 + .03), (1.42, .06, 0, z0 - .03), (.075, 1.06, x0 - .03, 1.66), (.075, 1.06, x1 + .03, 1.66))): B.kasten(f"e_fr{i}", (w, .12, h), we, (x, 2.08, z), .015)
    for i, (w, h, x, z) in enumerate(((.045, 1.0, 0, 1.66), (1.2, .045, 0, 1.74))): fr.append(B.kasten(f"e_kreuz{i}", (w, .05 - .006 * i, h), we, (x, 2.09, z), .012))     # ungleich tief, sonst schwarzer Punkt am Kreuz
    knete("e_fschnee", beulig(kap((-.58, 2.2, 1.175), (.58, 2.2, 1.175), .045), .012, .2, 2), mat("#f2f6ff", .7, .3, 50), .012); R["kreuz"] = fr
    vorhang("e_vl", -.98, -.60, 2.0, .86, 2.34, "#b0392f"); vorhang("e_vr", .60, .98, 2.0, .86, 2.34, "#b0392f"); B.rohr("e_stange", [(-1.1, 2.0, 2.36), (0, 2.0, 2.36), (1.1, 2.0, 2.36)], .016, mat("#d9a441", .3, 0, glanz=.6), n=10)
    R["schnee"] = schnee("e_flocken", 130, (-1.1, 1.1), (2.35, 3.8), (.9, 2.6), .013); R["feuer"] = feuerwerk("e_feuer", 4.2, ((-.62, 2.32, .40), (.60, 2.45, .44), (.02, 2.62, .36), (.9, 2.0, .3), (-.98, 1.95, .28)), ("#ff5a6e", "#ffd23a", "#6fe0ff", "#b18cff", "#7dff9a"))
    for i in range(5): funkt(R["feuer"], i, None)
    # Wimpel GUTEN RUTSCH, Jahreszahl, Lichterketten, Ballons
    W = "GUTEN RUTSCH"; F = ("#e2a21f", "#c23a2e", "#f3ead7", "#d65b8d", "#3f8fbf"); B.rohr("e_wschnur", [(-1.02 + 2.04 * t, 1.985, 2.62 - .07 * 4 * t * (1 - t)) for t in np.linspace(0, 1, 20)], .004, mat("#f3ead7", .8, 0), n=6)
    for i, c in enumerate(W):
        t = (i + .5) / len(W); x = -1.02 + 2.04 * t; z = 2.62 - .07 * 4 * t * (1 - t)
        if c != " ": B.objekt(f"e_wim{i}", [(x - .075, 1.98, z), (x + .075, 1.98, z), (x + .05, 1.978, z - .15), (x - .05, 1.978, z - .15)], [(0, 1, 2, 3)], mat(F[i % 5], .8, .1), weich=False); B.schrift(f"e_wb{i}", c, mat("#26262a" if i % 5 in (0, 2) else "#fff7e8", .7, 0), .115, (x, 1.970, z - .074), (90, 0, 0), None, .001, D.ANTON)
    lichterkette("e_lk1", (-2.25, 2.02, 2.60), (-1.05, 1.95, 2.66), .16, 9); lichterkette("e_lk2", (1.05, 1.95, 2.66), (2.25, 2.02, 2.60), .16, 9); lichterkette("e_lk3", (-2.25, 1.9, 2.62), (-2.25, -1.6, 2.62), .22, 16); lichterkette("e_lk4", (2.25, 1.9, 2.62), (2.25, -1.6, 2.62), .22, 16)
    for i, c in enumerate(jahr): B.schrift(f"e_jahr{i}", c, mat("#f0b93a", .15, 0, glanz=1.), .32, (1.065 + (i % 2) * .165, 1.93, 2.19 - (i // 2) * .31), (90, 0, (i % 2) * -4 + 2), None, .035, D.ANTON)
    for i, (x, y, z, f) in enumerate(((-1.18, 1.85, 2.28, "#d65b8d"), (-1.42, 1.88, 2.08, "#e2a21f"), (-1.12, 1.88, 1.98, "#3f8fbf"), (2.05, 1.5, 2.2, "#c23a2e"), (-2.05, .4, 2.2, "#e2a21f"), (2.1, -.2, 2.25, "#3f8fbf"))): D.ballon(f"e_bal{i}", (x, y, z), f, None, .6)
    baum("e_baum", (-1.78, 1.55, 0)); 
    for i, (x, y, b, h, f, f2) in enumerate(((-1.45, 1.20, .24, .18, "#c23a2e", "#f3ead7"), (-1.95, 1.05, .30, .22, "#3f8fbf", "#e2a21f"), (-1.62, .95, .18, .14, "#e2a21f", "#c23a2e"))): B.kasten(f"e_ges{i}", (b, b * .8, h), mat(f, .5, .1), (x, y, h / 2), .012); B.kasten(f"e_gb{i}", (b * 1.02, .035, h * 1.02), mat(f2, .4, 0), (x, y, h / 2), .004)
    # Anrichte mit Radio, Uhr (23:49: noch elf Minuten), Bilder
    ho = mat("#6e4226", .45, .15, 50, glanz=.25); B.kasten("e_anr", (.86, .42, .72), ho, (1.62, 1.82, .42), .02)
    for x in (1.42, 1.82): B.kasten(f"e_tuer{x}", (.36, .02, .54), mat("#8a5632", .45, .15, 50), (x, 1.602, .42), .01); B.kugel(f"e_kn{x}", .018, mat("#d9a441", .3, 0, glanz=.6), (x + (.12 if x < 1.6 else -.12), 1.585, .46))
    B.kasten("e_radio", (.34, .16, .20), mat("#c9713a", .4, .1, glanz=.3), (1.45, 1.80, .885), .03); B.kasten("e_rad2", (.16, .01, .13), mat("#efe1c0", .8, .3, 200), (1.39, 1.717, .885), .01); B.zyl("e_radk", .022, .015, mat("#efe1c0", .4, 0), (1.56, 1.722, .91), None, (90, 0, 0)); knete("e_pflanze", zus(.01, *[kap((1.86, 1.8, .84), (1.86 + math.cos(a) * .13, 1.8 + math.sin(a) * .10, 1.02 + .05 * (i % 3)), .018, .008) for i, a in enumerate(np.arange(9) * .7)]), mat("#3f8f4c", .6, .3), .006); B.zyl("e_topf", .06, .1, mat("#d65b8d", .5, .1), (1.86, 1.8, .78), r2=.075)
    B.zyl("e_uhr", .15, .03, mat("#f6f0e0", .5, 0), (-1.30, 2.085, 1.56), None, (90, 0, 0)); knete("e_uhrr", ring((-1.30, 2.06, 1.56), .15, .016, (90, 0, 0)), mat("#d9a441", .3, 0, glanz=.6), .006)
    R["zeiger"] = []
    for l, w, d in ((.075, -(23 + 49 / 60) / 12 * 360, .009), (.115, -49 / 60 * 360, .006)): g = B.leer(f"e_z{l}", (-1.30, 2.045, 1.56), None, (0, -w, 0)); B.kasten(f"e_zz{l}", (d * 2, .006, l), mat("#23262c", .5, 0), (0, 0, l / 2), .002, g); R["zeiger"].append(g)
    for i, (x, y, z, r, f) in enumerate(((-2.27, .9, 1.62, 90, "#d9a441"), (-2.27, .3, 1.72, 90, "#6e4226"), (2.27, .9, 1.62, -90, "#d9a441"), (2.27, .35, 1.74, -90, "#6e4226"))): rahmen(f"e_bild{i}", (x, y, z), .34, .42, T + ("zettel_kaese.png" if i % 2 else "zettel_ananas.png"), f, (0, 0, r))
    # Tisch
    B.kasten("e_tisch", (1.46, 1.96, .17), mat("#f7f0e2", .85, 0, bild=T + "karo.png", wieder=(1.15, 1.15)), (0, .10, .535), .028, uv=True)
    for x in (-1, 1):
        for y in (-1, 1): B.zyl(f"e_tb{x}{y}", .04, .46, ho, (x * .58, .10 + y * .82, 0))
    t = .62; R["t"] = t; R["grill"], R["pf"] = D.grill("e_grill", (0, .33, t), (0, 0, 90), ohne=(1,)); r = np.random.default_rng(8)
    B.zyl("e_brett", .02, .001, None or ho, (0, 0, t))
    for i, (x, y) in enumerate(((-.50, .60), (.50, .60), (0, .80), (-.50, -.10), (.50, -.10), (0, -.60))):
        D.teller(f"e_te{i}", (x, y, t)); q = Vector((x, y)) - Vector((0, .33)); D.glas(f"e_gl{i}", (x * .74 + (.21 if i == 2 else 0) + (.2 if i == 5 else 0), y + (.17 if y < .7 else .02), t), ("#f2a02c", "#d8463c", "#f2a02c", "#e8c24a", "#d8463c", "#f2a02c")[i])
        if x: D.gabel(f"e_ga{i}", None, (x + .02, y - math.copysign(.135, x) , t + .01), (0, 0, -90 if x < 0 else 90)); D.messer(f"e_me{i}", None, (x + .02, y + math.copysign(.135, x), t + .01), (0, 0, -90 if x < 0 else 90))
    for i, (a, x, y, f) in enumerate((("mais", -.26, .03, "#4c8fb8"), ("ananas", .24, .02, "#efe7d6"), ("gurke", -.02, -.10, "#c23a2e"), ("kartoffel", -.27, -.26, "#e2a21f"), ("zwiebel", .26, -.27, "#3f8f86"), ("pilz", .02, -.33, "#d65b8d"), ("kaese", -.03, -.86, "#efe7d6"))): D.schuessel(f"e_s{i}_{a}", (x, y, t), a, None, .088, f)
    for i in range(46): x, y = r.uniform(-.68, .68), r.uniform(-.82, 1.0); B.zyl(f"e_kf{i}", .008, .002, mat(F[i % 5], .6, 0), (x, y, t + .0005), n=8)
    for i, (x, y, f, w) in enumerate(((-.62, .25, "#d65b8d", 20), (.62, .22, "#3f8fbf", -30), (.14, -.76, "#e2a21f", 60), (-.34, -.62, "#4a9b57", 100))): B.rohr(f"e_ls{i}", [(x + math.cos(w) * k * .008 + .020 * math.cos(k * .9), y + math.sin(w) * k * .008 + .020 * math.sin(k * .9), t + .014 + .012 * math.sin(k * .5)) for k in range(30)], .0045, mat(f, .7, 0), n=6)
    # Licht: Hängelampe, Hauptlicht vorn links, blauer Schein vom Fenster
    B.dreh("e_lampe", [(.05, .20), (.10, .17), (.22, .02), (.23, 0), (.215, .004), (.09, .155), (0, .17)], mat("#c9713a", .5, .1, glanz=.3), (0, .10, 2.50)); B.kugel("e_birne", .055, licht_mat("#ffdf9e", 14.), (0, .10, 2.53), n=16); B.rohr("e_lk", [(0, .10, 2.68), (0, .10, 2.71), (0, .10, 2.75)], .008, mat("#2a2a2e", .5, 0), n=8)
    R["lampe"] = B.lampe("e_L1", "POINT", (0, .30, 2.36), 44 * licht, "#ffd596", .12); R["haupt"] = B.lampe("e_L2", "AREA", (-1.5, -1.9, 2.35), 62 * licht, "#ffe6c4", 1.2, (0, .9, .9)); B.lampe("e_L3", "AREA", (1.7, -1.4, 1.7), 20 * licht, "#ffc7a0", 1.2, (0, .9, .9)); R["fenster"] = B.lampe("e_L4", "AREA", (0, 2.02, 1.7), 11, "#8fa8ff", 1.0, (0, 0, 1.)); B.lampe("e_L5", "POINT", (-1.45, 1.15, 1.0), 4, "#ffcf80", .15); B.welt("#ffe9d2", .16)
    R["blau"] = B.lampe("e_blau", "AREA", (0, 2.35, 1.8), 0, "#3f6bff", 1.0, (0, 0, .9)); return R


# ================================================================== 2. Verhörraum
def verhoer():
    R = {}; b = mat("#8fa09c", .9, 0, bild=T + "beton.png"); boden("v_boden", -1.8, 1.8, -2.2, 2.0, mat("#7b858a", .5, 0, bild=T + "beton.png"), .5); wand("v_w", -1.8, 1.8, 0, 2.6, 1.75, b, .5); flaeche("v_w2", [(1.8, -2.1, 0), (-1.8, -2.1, 0), (-1.8, -2.1, 2.6), (1.8, -2.1, 2.6)], b, .5); seite("v_l", -1.5, -2.2, 2.0, 0, 2.6, b, .5); seite("v_r", 1.5, -2.2, 2.0, 0, 2.6, b, .5)
    for i, (y, z) in enumerate(((1.735, .95),)): B.kasten(f"v_str{i}", (3.4, .02, .09), mat("#3f6f73", .6, .05), (0, y, z), .004)
    # Spiegelscheibe hinter dem Verdächtigen, dahinter schemenhaft Zuschauer
    B.kasten("v_spr", (1.55, .06, .82), mat("#2a2e33", .4, 0, glanz=.4), (0, 1.74, 1.62), .02); B.kasten("v_sp", (1.42, .02, .69), mat("#31474f", .08, 0, glanz=1.), (0, 1.705, 1.62), .006)
    # Tisch mit Tonband, Lampe
    m = mat("#9aa3a8", .35, .08, glanz=.4); B.kasten("v_tisch", (1.25, .66, .045), m, (0, .30, .60), .014)
    for x in (-1, 1):
        for y in (-1, 1): B.zyl(f"v_tb{x}{y}", .022, .58, mat("#4b5257", .4, 0), (x * .55, .30 + y * .26, 0), n=14)
    B.kasten("v_ton", (.26, .16, .06), mat("#2b2f34", .4, .05, glanz=.3), (-.44, .30, .655), .012); R["spulen"] = []
    for x in (-.50, -.38):
        g = B.leer(f"v_sp{x}", (x, .30, .69)); B.zyl(f"v_spu{x}", .042, .010, mat("#e8e2d2", .5, 0), (0, 0, 0), g, n=24); [B.kasten(f"v_spl{x}{a}", (.010, .03, .003), mat("#2b2f34", .5, 0), (math.sin(a) * .02, math.cos(a) * .02, .0105), .001, g, (0, 0, -math.degrees(a))) for a in (0, 2.09, 4.19)]; R["spulen"].append(g)
    B.kugel("v_rec", .009, licht_mat("#ff2a1a", 8.), (-.33, .235, .69), n=10); B.zyl("v_becher", .035, .085, mat("#efe7d6", .5, .05), (.46, .40, .622), r2=.042); B.zyl("v_kaffee", .036, .004, mat("#3a2114", .2, 0, glanz=.8), (.46, .40, .698)); B.kasten("v_akte", (.24, .32, .02), mat("#d9b26a", .7, .1), (.30, .20, .634), .004, None, (0, 0, 14)); B.kasten("v_blatt", (.20, .28, .004), mat("#f7f2e4", .8, 0), (.30, .20, .647), .001, None, (0, 0, 9))
    R["tuete"] = D.tuete("v_tuete", None, .27, .43, .075, "BEWEIS 1", (.02, .34, .622)); p = D.pfaennchen("v_pf", "#c8322b", "rest", "BERND", R["tuete"], (0, .004, .195), (84, 0, 0)); R["pf"] = p
    g = B.leer("v_lampe", (0, .30, 2.6)); B.rohr("v_lk", [(0, 0, 0), (0, 0, -.35), (0, 0, -.62)], .007, mat("#22262a", .5, 0), g, 8); B.dreh("v_ls", [(.03, .16), (.06, .14), (.19, .0), (.2, -.012), (.18, .0), (.05, .125), (0, .13)], mat("#2f6f5f", .35, .05, glanz=.5), (0, 0, -.78), g); B.kugel("v_bi", .042, licht_mat("#fff0c8", 22.), (0, 0, -.74), g, 14); R["lampe"] = g
    s = B.lampe("v_L1", "SPOT", (0, 0, -.80), 88, "#ffe9bf", .06, None, g, 118, .6); R["spot"] = s
    # Pinnwand gegenüber (hinter dem Kommissar)
    B.kasten("v_pin", (1.9, .04, 1.12), mat("#b98a55", .95, .7, 160), (0, -2.06, 1.55), .01); B.kasten("v_pinr", (1.98, .03, 1.20), mat("#6e4226", .5, .1), (0, -2.075, 1.55), .01); O = {}
    for i, (a, x, z, w) in enumerate((("pfanne", 0, 1.62, 3), ("kaese", .62, 1.83, -7), ("mais", .66, 1.30, 5), ("ananas", -.62, 1.80, 6), ("frage", -.66, 1.28, -5))):
        o = flaeche(f"v_z{a}", [(x + .15, -2.032 + .001 * i, z - .19), (x - .15, -2.032 + .001 * i, z - .19), (x - .15, -2.032 + .001 * i, z + .19), (x + .15, -2.032 + .001 * i, z + .19)], mat("#ffffff", .85, 0, bild=T + f"zettel_{a}.png"), 1.); o.location = (0, 0, 0); O[a] = (x, z + .15); [setattr(o.data.uv_layers[0].data[k], "uv", u) for k, u in enumerate(((0, 0), (1, 0), (1, 1), (0, 1)))]; B.kugel(f"v_n{a}", .016, mat("#d8322b", .3, 0, glanz=.7), (x, -2.02, z + .16), n=12)
    for i, a in enumerate(("kaese", "mais", "ananas", "frage")): B.rohr(f"v_faden{i}", [(O["pfanne"][0], -2.015, O["pfanne"][1]), ((O["pfanne"][0] + O[a][0]) / 2, -2.01, (O["pfanne"][1] + O[a][1]) / 2 - .02), (O[a][0], -2.015, O[a][1])], .0045, mat("#d8322b", .7, 0), n=6)
    B.kasten("v_tuer", (.74, .05, 1.75), mat("#4c6a70", .5, .06), (-1.05, -2.07, .875), .012); stuhl("v_st1", (0, 1.02, 0), 0, "#4b5257"); stuhl("v_st2", (.62, -.95, 0), 200, "#4b5257")
    B.lampe("v_L2", "AREA", (-1.1, -1.4, 2.3), 13, "#cfe4ff", .9, (0, .9, 1.)); B.lampe("v_L3", "AREA", (1.1, 1.3, 2.3), 13, "#cfe4ff", .9, (0, -1., 1.)); B.lampe("v_L4", "AREA", (0, -.2, .75), 3.2, "#ffe0ac", .5, (0, .9, 1.2)); R["gegen"] = B.lampe("v_L5", "AREA", (0, .75, .85), 7, "#ffe0ac", .5, (0, -.8, 1.3)); B.welt("#bfd4e0", .10); return R


# ================================================================== 3. Straße vor dem Haus, nachts, Blaulicht
def strasse():
    R = {}; z = mat("#a4553f", .9, 0, bild=T + "ziegel.png"); sn = mat("#eaf1ff", .7, .35, 30); knete("s_schnee", beulig(kas((0, .1, -.06), (3.4, 2.6, .08), .03), .022, .7, 4), sn, .05); wand("s_haus", -3.2, 3.2, 0, 3.4, 1.7, z, .75, (-.46, .46, 0, 1.78))
    B.kasten("s_tuer", (.86, .06, 1.72), mat("#2f6f5f", .45, .1, glanz=.3), (0, 1.74, .87), .02); [B.kasten(f"s_tf{i}", (.30, .02, .46), mat("#28594d", .45, .1), (x, 1.705, h), .012) for i, (x, h) in enumerate(((-.2, .48), (.2, .48), (-.2, 1.18), (.2, 1.18)))]; B.kugel("s_kn", .026, mat("#d9a441", .3, 0, glanz=.7), (.34, 1.69, .84)); knete("s_kranz", beulig(ring((0, 1.68, 1.30), .15, .045, (90, 0, 0)), .008, .03, 2), mat("#2f6b45", .8, .6, 45), .008); [B.kugel(f"s_kr{i}", .02, mat("#c23a2e", .2, 0, glanz=1.), (math.cos(a) * .15, 1.632, 1.30 + math.sin(a) * .15), n=12) for i, a in enumerate(np.arange(6) * 1.047)]
    we = mat("#efe7d6", .6, .08); [B.kasten(f"s_ra{i}", m, we, o, .015) for i, (m, o) in enumerate((((1.06, .112, .09), (0, 1.69, 1.80)), ((.09, .1, 1.80), (-.49, 1.69, .9)), ((.09, .1, 1.80), (.49, 1.69, .9)), ((1.2, .5, .1), (0, 1.5, .02))))]
    for i, x in enumerate((-1.25, 1.25)):
        B.kasten(f"s_fe{i}", (.80, .04, .86), licht_mat("#ffcf7a", 2.6), (x, 1.68, 1.36), .01); [B.kasten(f"s_fr{i}{k}", m, we, (x + o[0], 1.65, 1.36 + o[1]), .012) for k, (m, o) in enumerate((((.90, .080, .07), (0, .44)), ((.96, .11, .07), (0, -.45)), ((.07, .07, .9), (-.42, 0)), ((.07, .07, .9), (.42, 0)), ((.04, .05, .86), (0, 0)), ((.8, .042, .04), (0, .08))))]; knete(f"s_fs{i}", beulig(kap((x - .42, 1.60, .955), (x + .42, 1.60, .955), .045), .01, .2, i), sn, .012)
    lichterkette("s_lk", (-2.4, 1.62, 2.25), (2.4, 1.62, 2.25), .22, 22, ("#ffd27a", "#ff7a6a", "#7ac8ff", "#9dff9a"), 7., .022)
    # Streifenwagen
    g = B.leer("s_auto", (1.62, .55, 0), None, (0, 0, 24)); si, bl, gl = mat("#d9dee3", .3, .03, glanz=.8), mat("#2458b8", .35, .03, glanz=.8), mat("#1d2731", .1, 0, glanz=1.); knete("s_a1", beulig(zus(.05, kas((0, 0, .36), (.92, .42, .19), .10), kas((-.05, 0, .66), (.50, .365, .20), .13)), .004, .4, 1), si, .018, g); B.kasten("s_a2", (1.80, .862, .13), bl, (0, 0, .36), .03, g); B.kasten("s_a3", (.80, .75, .22), gl, (-.05, 0, .70), .05, g)
    B.schrift("s_a4", "POLIZEI", mat("#ffffff", .6, 0), .13, (0, -.4345, .36), (90, 0, 0), g, .001, D.ANTON); [B.zyl(f"s_rad{x}{y}", .165, .10, mat("#22252a", .7, .2), (x, y + .05, .165), g, (90, 0, 0), .02, 26) for x in (-.56, .56) for y in (-.40, .40)]; [B.zyl(f"s_fel{x}", .08, .012, si, (x, -.455, .165), g, (90, 0, 0), .004, 20) for x in (-.56, .56)]; R["blaulicht"] = [B.kugel(f"s_bl{x}", .085, licht_mat(f, 1.), (-.05 + x, 0, .90), g, 18, (1.25, 1., .75)) for x, f in ((-.17, "#2f62ff"), (.17, "#2f63ff"))]
    for x in (-.80, .80): B.kugel(f"s_sch{x}", .05, licht_mat("#fff2cc", 5.), (x * 1.13, -.26, .40), g, 14, (.5, 1, 1))
    R["b1"] = B.lampe("s_B1", "POINT", (1.4, .1, 1.35), 0, "#3a66ff", .12); R["b2"] = B.lampe("s_B2", "POINT", (-1.9, -.7, 1.7), 0, "#3a66ff", .12); R["schnee"] = schnee("s_fl", 260, (-2.2, 2.2), (-2.4, 1.5), (0, 3.2), .012, rund=True)
    # Absperrband
    [B.zyl(f"s_pf{x}", .025, .72, mat("#d8322b", .5, .05), (x, -.62, 0), n=14) for x in (-1.5, 1.5)]
    B.lampe("s_L1", "AREA", (-1.4, -2.6, 2.6), 75, "#cfdcff", 1.2, (0, .4, .9)); B.lampe("s_L2", "POINT", (0, 1.25, 2.1), 18, "#ffd596", .1); B.lampe("s_L3", "AREA", (1.6, -2.2, 1.4), 26, "#ffd9b8", 1., (0, .4, .9)); B.welt("#26356e", .45); return R


# ================================================================== 4. Vor dem Gericht
def gericht():
    R = {}; st = mat("#d8d2c4", .85, .3, 26); sn = mat("#eef3fb", .75, .35, 30); knete("g_boden", beulig(kas((0, -.6, -.06), (3.6, 2.4, .08), .03), .016, .8, 4), sn, .05)
    for i in range(5): B.kasten(f"g_stufe{i}", (4.6 - i * .1, 2.2 - i * .30, .13), st, (0, 1.9 + .15 * i, .065 + .13 * i), .02)
    wand("g_wand", -3.4, 3.4, 0, 4.6, 2.75, mat("#c9c1b0", .9, 0, bild=T + "sandstein.png"), .4); B.kasten("g_tuer", (1.0, .1, 1.75), mat("#6e4226", .5, .15, 50), (0, 2.72, 1.52), .02); [B.kasten(f"g_tf{x}{z}", (.36, .03, .62), mat("#5e371e", .5, .15, 50), (x, 2.655, z), .015) for x in (-.23, .23) for z in (1.10, 1.90)]
    for i, x in enumerate((-1.75, -.92, .92, 1.75)): B.dreh(f"g_s{i}", [(.21, 0), (.21, .08), (.165, .12), (.150, .9), (.135, 1.95), (.18, 2.0), (.20, 2.08)], st, (x, 2.28, .65), n=30); B.kasten(f"g_sk{i}", (.46, .46, .07), st, (x, 2.28, 2.76), .012)
    B.kasten("g_balken", (4.6, .62, .40), st, (0, 2.32, 2.98), .02); B.schrift("g_name", "LANDGERICHT", mat("#33241a", .5, 0), .29, (0, 2.0, 2.98), (90, 0, 0), None, .010, D.ANTON, weit=1.16); V = [(-2.4, 2.02, 3.18), (2.4, 2.02, 3.18), (0, 2.02, 3.95), (-2.4, 2.6, 3.18), (2.4, 2.6, 3.18), (0, 2.6, 3.95)]; B.objekt("g_giebel", V, [(0, 1, 2, 2), (0, 2, 5, 3), (1, 4, 5, 2)], st, weich=False); knete("g_gs", beulig(kap((-2.35, 2.2, 3.24), (0, 2.2, 4.0), .06), .012, .3, 1), sn, .02); knete("g_gs2", beulig(kap((2.35, 2.2, 3.24), (0, 2.2, 4.0), .06), .012, .3, 2), sn, .02)
    # Absperrgitter in der Mitte
    me = mat("#aab2b8", .3, .03, glanz=.6)
    R["schnee"] = schnee("g_fl", 200, (-2.2, 2.2), (-2.2, 1.8), (0, 3.4), .012); B.lampe("g_L1", "SUN", (-2, -4, 5), 2.6, "#fff1dc", 6, (0, 1, .6)); B.lampe("g_L2", "AREA", (2.4, -2.6, 2.4), 60, "#cfe0ff", 1.6, (0, .6, 1.)); B.welt("#b9cbe6", .75); return R


# ================================================================== 5. Gerichtssaal
def saal():
    R = {}; pa = mat("#7a4a2a", .45, 0, bild=T + "panel.png", glanz=.2); boden("j_boden", -3, 3, -3, 2.4, mat("#8f5c34", .4, 0, bild=T + "parkett.png"), .5); wand("j_w", -3, 3, 0, 4., 2.35, pa, .5); seite("j_l", -2.4, -3, 2.4, 0, 4., pa, .5); seite("j_r", 2.4, -3, 2.4, 0, 4., pa, .5); boden("j_decke", -3, 3, -3, 2.4, mat("#e9dfc8", .9, .1), 1., 4.); flaeche("j_w2", [(3, -2.8, 0), (-3, -2.8, 0), (-3, -2.8, 3.2), (3, -2.8, 3.2)], pa, .5); ho = mat("#6e4226", .4, .12, 50, glanz=.3); hd = mat("#54301a", .4, .12, 50, glanz=.3)
    # Richtertisch erhöht
    B.kasten("j_pod", (2.6, 1.2, .24), hd, (0, 1.7, .12), .015); B.kasten("j_rt", (2.1, .16, .86), ho, (0, 1.20, .62), .02); [B.kasten(f"j_rf{i}", (.56, .03, .56), hd, (-.65 + .65 * i, 1.115, .62), .015) for i in range(3)]; B.kasten("j_rp", (2.24, .50, .05), hd, (0, 1.34, 1.07), .018); g = mat("#d9a441", .25, 0, glanz=.8)
    # Waage der Gerechtigkeit an der Wand
    knete("j_wa", zus(.012, kap((0, 2.29, 1.95), (0, 2.29, 2.62), .018), kap((-.30, 2.29, 2.52), (.30, 2.29, 2.52), .014), kap((-.10, 2.29, 1.93), (.10, 2.29, 1.93), .022), ell((0, 2.29, 2.65), .034)), g, .007); R["schalen"] = []
    for s in (-1, 1): h = B.leer(f"j_ws{s}", (s * .29, 2.28, 2.52)); [B.rohr(f"j_wk{s}{x}", np.linspace((0, 0, 0), (x, 0, -.26), 4), .004, g, h, 6) for x in (-.085, .085)]; B.dreh(f"j_wt{s}", [(0, -.30), (.06, -.295), (.105, -.26), (.10, -.258), (.055, -.285), (0, -.289)], g, (0, 0, 0), h, n=24, zu=False); R["schalen"].append(h)
    [B.kasten(f"j_bu{i}", (.20, .14, .05), mat(f, .6, .1), (-.72, 1.36, 1.12 + i * .05), .008, None, (0, 0, w)) for i, (f, w) in enumerate((("#c23a2e", 4), ("#2f5d62", -6), ("#d9a441", 9)))]; B.kasten("j_akte", (.30, .22, .03), mat("#d9b26a", .7, .1), (.62, 1.33, 1.11), .005, None, (0, 0, -8))
    # Anklagebank links, Zeugenstand rechts, Zuschauer hinten
    for n, x, y in (("ank", -1.12, .05), ("zeu", 1.12, .05)): B.kasten(f"j_{n}", (.98, .08, .60), ho, (x, y - .32, .30), .016); B.kasten(f"j_{n}p", (1.04, .16, .04), hd, (x, y - .32, .62), .014); [B.kasten(f"j_{n}s{s}", (.08, .72, .60), ho, (x + s * .47, y, .30), .016) for s in (-1, 1)]; [B.kasten(f"j_{n}f{k}", (.26, .02, .38), hd, (x - .30 + .30 * k, y - .37, .30), .012) for k in range(3)]
    R["mikro"] = B.rohr("j_mik", B.bogen((1.32, -.30, .64), (1.30, -.34, .82), (1.20, -.20, .86), 10), .008, mat("#2a2a2e", .4, 0), n=8); B.kugel("j_mk", .024, mat("#2a2a2e", .8, .6, 200), (1.195, -.19, .865), n=14)
    for k in range(3): B.kasten(f"j_bank{k}", (4.2, .34, .06), ho, (0, -1.35 - .62 * k, .40), .015); B.kasten(f"j_bl{k}", (4.2, .05, .48), ho, (0, -1.56 - .62 * k, .62), .015)
    for i, x in enumerate((-1.62, 1.62)): B.kasten(f"j_fe{i}", (.66, .03, 1.5), licht_mat("#dfeaff", 2.4), (x, 2.33, 1.95), .01); [B.kasten(f"j_fr{i}{k}", m, hd, (x + o[0], 2.30, 1.95 + o[1]), .012) for k, (m, o) in enumerate((((.78, .06, .07), (0, .77)), ((.78, .08, .07), (0, -.77)), ((.07, .06, 1.6), (-.36, 0)), ((.07, .06, 1.6), (.36, 0)), ((.03, .04, 1.5), (0, 0)), ((.66, .04, .03), (0, .2)), ((.66, .04, .03), (0, -.3))))]
    B.lampe("j_L1", "AREA", (-1.6, -1.6, 2.9), 95, "#ffe6c4", 1.4, (0, .8, .8)); B.lampe("j_L2", "AREA", (1.9, -.9, 2.4), 48, "#ffd9b0", 1.2, (0, .8, .9)); B.lampe("j_L3", "AREA", (0, 2.0, 3.0), 45, "#dfeaff", 1.4, (0, .4, .6)); R["gegen"] = B.lampe("j_L4", "AREA", (0, 1.0, 2.7), 0, "#ffe6c4", 1.2, (0, -1.2, .8)); B.welt("#ffe9d2", .20); return R


# ================================================================== 6. Zelle
def zelle(karten=12):
    R = {}; b = mat("#b9b4a4", .9, 0, bild=T + "beton_zelle.png"); boden("z_boden", -1.5, 1.5, -2.4, 1.6, mat("#8d8a80", .7, 0, bild=T + "beton.png"), .5); wand("z_w", -1.5, 1.5, 0, 3.3, 1.5, b, .6, (.08, .72, 1.62, 2.12)); seite("z_l", -1.35, -2.4, 1.6, 0, 3.3, b, .6); seite("z_r", 1.35, -2.4, 1.6, 0, 3.3, b, .6); boden("z_decke", -1.5, 1.5, -2.4, 1.6, mat("#a39f92", .9, .1), 1., 3.3)
    me = mat("#5b656c", .4, .06, glanz=.4); flaeche("z_nacht", [(-.5, 2.6, 1.2), (1.3, 2.6, 1.2), (1.3, 2.6, 2.9), (-.5, 2.6, 2.9)], mat("#18204a", .9, 0, leucht=1.3, bild=T + "nacht.png"), .6); [B.zyl(f"z_gi{i}", .017, .54, me, (.19 + .14 * i, 1.49, 1.60), n=12) for i in range(4)]; [B.kasten(f"z_fr{i}", m, me, o, .01) for i, (m, o) in enumerate((((.72, .08, .05), (.40, 1.49, 2.14)), ((.72, .10, .05), (.40, 1.48, 1.60)), ((.05, .08, .56), (.06, 1.49, 1.87)), ((.05, .08, .56), (.74, 1.49, 1.87))))]; R["schnee"] = schnee("z_fl", 60, (-.2, 1.), (1.7, 2.4), (1.4, 2.4), .011)
    # Etagenbett links an der Rückwand
    for z, k in ((.40, "u"), (1.42, "o")): B.kasten(f"z_bett{k}", (1.30, .62, .05), me, (-.62, 1.12, z - .05), .014); knete(f"z_mat{k}", beulig(kas((-.62, 1.12, z + .035), (.62, .29, .055), .04), .008, .25, 3), mat("#6f8fa6" if k == "u" else "#8a93a0", .9, .3, 60), .014); knete(f"z_kis{k}", beulig(kas((-1.06, 1.12, z + .115), (.15, .22, .045), .04), .006, .1, 3), mat("#efe9da", .9, .2, 60), .010)
    [B.zyl(f"z_bp{x}{y}", .025, 1.75, me, (-.62 + x * .66, 1.12 + y * .31, 0), n=14) for x in (-1, 1) for y in (-1, 1)]; [B.kasten(f"z_lt{i}", (.24, .025, .025), me, (.04 - .17, .80, .62 + .22 * i), .008) for i in range(4)]
    # Tür rechts, Strichliste, Waschbecken
    B.kasten("z_tuer", (.06, .86, 1.85), mat("#4c6a70", .45, .06, glanz=.3), (1.33, -.15, .93), .02); [B.kasten(f"z_tb{i}", (.03, .80, .06), mat("#3d565b", .45, .06), (1.295, -.15, h), .012) for i, h in enumerate((.25, 1.62))]; B.kasten("z_kl", (.03, .30, .16), mat("#22282c", .4, 0), (1.29, -.15, 1.30), .012); [B.zyl(f"z_kg{i}", .008, .17, me, (1.275, -.25 + .067 * i, 1.215), n=10) for i in range(4)]; B.kugel("z_tk", .03, me, (1.27, -.47, .92)); R["strich"] = []
    kr = mat("#4a4438", .9, 0); n = 0
    for g in range(6):
        for k in range(5): o = B.kasten(f"z_s{g}{k}", (.010, .004, .13) if k < 4 else (.010, .004, .20), kr, (.48 + g % 3 * .20 + (k * .034 if k < 4 else .05), 1.495, 1.32 - (g // 3) * .20), .001, None, (0, 0, 0) if k < 4 else (0, 62, 0)); R["strich"].append(o)
    knete("z_wb", weg(.01, zus(.02, kas((1.06, 1.30, .74), (.20, .17, .055), .04), kap((1.06, 1.36, .70), (1.06, 1.36, .40), .045)), ell((1.06, 1.27, .80), (.15, .115, .07))), mat("#e9ece8", .25, .03, glanz=.7), .009); B.rohr("z_hahn", B.bogen((1.06, 1.46, .86), (1.06, 1.42, .98), (1.06, 1.33, .88), 8), .013, me, n=10)
    # Karten von Bernd auf einer Leine
    R["karten"] = []; q = np.random.default_rng(5)
    for i in range(karten): o = D.karte(f"z_ka{i}", None, str(2028 + i), .27, .185, ("#fbf3df", "#ffe9a8", "#dff0ff", "#ffe0e6")[i % 4]); o.location = (-1.13 + (i % 3) * .34 + q.uniform(-.015, .015), 1.488 - .002 * (i % 3), 2.74 - (i // 3) * .235 + q.uniform(-.012, .012)); o.rotation_euler = (0, math.radians(q.uniform(-7, 7)), 0); R["karten"].append(o)
    R["hocker"] = B.zyl("z_ho", .17, .06, mat("#6e4226", .5, .15), (.55, .62, .36)); [B.zyl(f"z_hb{i}", .018, .37, me, (.55 + math.cos(a) * .12, .62 + math.sin(a) * .12, 0), n=12) for i, a in enumerate((.8, 2.4, 3.9, 5.5))]
    B.lampe("z_L1", "AREA", (.5, -1.5, 2.4), 46, "#fff0d2", .9, (0, .9, .9)); B.lampe("z_L2", "AREA", (.40, 1.44, 1.88), 7, "#8fa8ff", .55, (.2, 0, .7)); B.lampe("z_L3", "AREA", (-1.1, -1.2, 1.3), 13, "#cfe0ff", .9, (0, .9, .9)); R["tag"] = B.lampe("z_L4", "AREA", (0, 0, 2.5), 0, "#ffe6b8", 1., (0, .9, .5)); B.welt("#d9e2ea", .16); return R


# ================================================================== 7. Gefängnistor im Schnee
def tuch(d, t, p, n=9, g=.23):
    """Taschentuch, an einer Ecke gehalten, weht dem winkenden Arm nach"""
    a, b = np.meshgrid(np.linspace(0, 1, n), np.linspace(0, 1, n), indexing="ij"); q = -.35 + .55 * math.cos(t * 9.5 + p * 1.7); w = (a + b) / 2
    x = a * math.cos(q) + b * math.cos(q - 1.45); z = a * math.sin(q) + b * math.sin(q - 1.45); return np.stack([d * (.335 + g * x + .012 * np.sin(6 * b + t * 11)), -.075 + .045 * w * np.sin(7 * a + 5 * b - t * 13 + p), .215 + g * z + .022 * w * np.sin(8 * a - t * 12 + p)], -1).reshape(-1, 3)


def flur():
    """Zellengang hinter dem offenen Tor; aus den Zellen winken Arme mit Taschentüchern. Rückgabe: Drehpunkte der Arme"""
    un, ob, li = mat("#6f9a86", .6, .12, 30), mat("#e8dcbd", .85, .15, 30), mat("#4b6d5f", .5, .05); x, y0, y1, h = 1.02, 1.93, 5.2, 3.1; me = mat("#59646b", .4, .05, glanz=.4); boden("t_fb", -x, x, 1.62, y1, mat("#a9b0a0", .35, 0, bild=T + "beton.png", glanz=.35), .6); boden("t_fd", -x, x, y0, y1, ob, 1., h)
    for s in (-1, 1):
        for i, (a, b) in enumerate(((y0, 2.72), (3.42, 3.92), (4.62, y1))): seite(f"t_fu{s}{i}", s * x, a, b, 0, 1.12, un); seite(f"t_fo{s}{i}", s * x, a, b, 1.12, h, ob)
        for i, y in enumerate((3.07, 4.27)):
            seite(f"t_ft{s}{i}", s * x, y - .35, y + .35, 2.12, h, ob); flaeche(f"t_fz{s}{i}", [(s * (x + .30), y - .5, 0), (s * (x + .30), y + .5, 0), (s * (x + .30), y + .5, 2.3), (s * (x + .30), y - .5, 2.3)], mat("#20262b", .9, 0)); [B.zyl(f"t_fs{s}{i}{k}", .016, 2.12, me, (s * x, y - .30 + .10 * k, 0), n=10) for k in range(7)]; [B.kasten(f"t_fq{s}{i}{k}", (.05, .72, .05), me, (s * x, y, z), .012) for k, z in enumerate((.72, 1.62, 2.12))]
            B.kasten(f"t_fn{s}{i}", (.02, .22, .14), mat("#f3ead2", .5, .05), (s * (x - .012), y - .52, 1.62), .006)
        B.kasten(f"t_fl{s}", (.012, y1 - y0, .035), li, (s * (x - .008), (y0 + y1) / 2, 1.12), .004)
    flaeche("t_fw0", [(-x, y1, 0), (x, y1, 0), (x, y1, 1.12), (-x, y1, 1.12)], un); flaeche("t_fw1", [(-x, y1, 1.12), (x, y1, 1.12), (x, y1, h), (-x, y1, h)], ob); B.kasten("t_fe", (.96, .06, 2.06), mat("#7d5233", .5, .12, 40), (0, y1 - .03, 1.03), .02); B.kasten("t_ff", (.34, .03, .34), licht_mat("#ffe6b0", 2.2), (0, y1 - .065, 1.62), .02); [B.zyl(f"t_fg{k}", .012, .34, me, (-.10 + .10 * k, y1 - .09, 1.45), n=8) for k in range(3)]
    for i, y in enumerate((2.45, 3.25, 4.45)): B.kasten(f"t_fk{i}", (.90, .16, .06), me, (0, y, h - .05), .02); B.kasten(f"t_fr{i}", (.84, .11, .05), licht_mat("#fff3d6", 5.5), (0, y, h - .095), .02)
    # Tafel an Ketten: zwölf Jahre sind 4.383 Tage
    B.kasten("t_ta", (1.34, .05, .60), mat("#1d5a41", .6, .08), (0, 3.62, 2.24), .03); B.kasten("t_tb", (1.26, .02, .30), mat("#efe6cf", .7, .05), (0, 3.585, 2.12), .015); B.schrift("t_tt", "TAGE OHNE ANANAS", mat("#fff6df", .6, 0), .19, (0, 3.588, 2.40), (90, 0, 0), None, .002, D.ANTON, breit=1.20); B.schrift("t_tn", "4383", mat("#a5140d", .7, 0), .34, (0, 3.570, 2.12), (90, 0, 0), None, .002, D.ANTON); [B.rohr(f"t_tk{s}", [(s * .52, 3.62, 2.52), (s * .52, 3.62, h)], .010, me, n=6) for s in (-1, 1)]
    W = []; tu = mat("#fbfaf4", .9, .5, 26)
    for i, (s, y, z, hf, ae) in enumerate(((-1, 2.98, 1.28, "#e8a57c", "#d9772b"), (1, 3.14, 1.40, "#9a6242", "#d9772b"), (-1, 4.18, 1.44, "#c98a62", "#d9772b"), (1, 4.32, 1.22, "#f0b48f", "#d9772b"))):
        e = B.leer(f"t_wi{i}", (s * (x + .04), y, z)); d = -s; B.rohr(f"t_wa{i}", [(0, 0, 0), (d * .14, -.02, .05), (d * .28, -.05, .16)], [.055, .052, .050], mat(ae, .8, .2, 40), e, 12); B.kugel(f"t_wb{i}", .058, mat("#f3ead2", .8, .2, 40), (d * .285, -.05, .165), e, 14, (1, 1, .55)); B.kugel(f"t_wh{i}", .062, mat(hf, .6, .2), (d * .325, -.055, .225), e, 16, (.95, .7, 1.12)); B.kugel(f"t_wd{i}", .024, mat(hf, .6, .2), (d * .285, -.085, .250), e, 10, (1, .9, 1.4))
        n = 9; q = np.arange((n - 1) * n).reshape(n - 1, n)[:, :-1].ravel(); c = B.objekt(f"t_wt{i}", tuch(d, 0, i, n), np.stack([q, q + n, q + n + 1, q + 1], 1), tu, e); W.append((s, e, c))
    B.lampe("t_L8", "AREA", (.25, -.35, 2.0), 0, "#ffe9cc", .7, (0, 1.9, 1.25))      # Licht aufs Gesicht, nur wenn er herauskommt
    B.lampe("t_L6", "AREA", (0, 2.35, h - .16), 42, "#fff0d0", .9, (0, 2.6, 0)); B.lampe("t_L7", "AREA", (0, 4.45, h - .16), 34, "#fff0d0", .8, (0, 4.5, 0)); return W


def tor():
    R = {}; zi = mat("#8d9298", .9, 0, bild=T + "ziegel_grau.png"); sn = mat("#eaf1ff", .7, .35, 30); knete("t_schnee", beulig(kas((0, -.6, -.06), (3.6, 2.9, .08), .03), .022, .7, 4), sn, .05); wand("t_w", -3.4, 3.4, 0, 2.7, 1.8, zi, .6, (-.72, .72, 0, 2.12)); B.kasten("t_kr", (6.8, .34, .14), mat("#6a6f76", .8, .2), (0, 1.9, 2.76), .02); knete("t_ks", beulig(kap((-3.2, 1.86, 2.85), (3.2, 1.86, 2.85), .075), .02, .4, 3), sn, .025)
    me = mat("#4c5a63", .4, .06, glanz=.4)
    for i in range(2): z = 3.02 + .13 * i; B.rohr(f"t_dr{i}", [(-3.2 + .0185 * k + .075 * math.cos(k * .62), 1.9 + .05 * math.sin(k * .62), z + .085 * math.sin(k * .62)) for k in range(346)], .006, mat("#9aa3a8", .3, 0, glanz=.5), n=6)
    [B.kasten(f"t_p{x}", (.20, .29, 2.13), mat("#6a6f76", .8, .2), (x, 1.80, 1.06), .02) for x in (-.82, .82)]; B.kasten("t_st", (1.84, .30, .20), mat("#6a6f76", .8, .2), (0, 1.80, 2.22), .02); B.kasten("t_sch", (.86, .03, .24), mat("#efe7d6", .5, .05), (0, 1.63, 2.42), .012); B.schrift("t_jva", "GEFÄNGNIS", mat("#23262c", .7, 0), .17, (0, 1.61, 2.42), (90, 0, 0), None, .002, D.ANTON, breit=.76); R["tuer"] = []
    for s in (-1, 1):
        h = B.leer(f"t_t{s}", (s * .72, 1.80, 0)); B.kasten(f"t_tb{s}", (.71, .07, 2.08), me, (-s * .36, 0, 1.06), .015, h); [B.kasten(f"t_tr{s}{k}", (.60, .03, .07), mat("#3d4950", .4, .06), (-s * .36, -.045, z), .012, h) for k, z in enumerate((.35, 1.05, 1.75))]; [B.kugel(f"t_ni{s}{k}", .017, mat("#9aa3a8", .3, 0, glanz=.6), (-s * (.12 + .16 * (k % 4)), -.065, (.35, 1.05, 1.75)[k // 4]), h, 10) for k in range(12)]; R["tuer"].append((s, h))
    R["winker"] = flur()
    # Laterne, Klapptisch, Grill, Kabel
    B.zyl("t_lm", .03, 2.0, me, (-1.35, 1.05, 0), n=16); knete("t_lk", zus(.02, kas((-1.35, 1.05, 2.12), (.10, .10, .13), .02)), licht_mat("#ffd98a", 7.), .010); B.kasten("t_ld", (.28, .28, .05), me, (-1.35, 1.05, 2.28), .02); knete("t_ls", beulig(ell((-1.35, 1.05, 2.32), (.15, .15, .05)), .006, .1, 1), sn, .010); B.lampe("t_L0", "POINT", (-1.30, .90, 1.98), 26, "#ffcf80", .12)
    R["tisch"] = B.leer("t_tisch", (0, 0, 0)); ho = mat("#8a5632", .5, .15, 50); B.kasten("t_tp", (.92, .52, .04), ho, (0, 0, .54), .015, R["tisch"]); [B.rohr(f"t_be{x}{y}", [(x * .38, y * .20, 0), (x * .30, y * .20, .27), (x * .22, y * .20, .53)], .018, me, R["tisch"], 8) for x in (-1, 1) for y in (-1, 1)]; R["grill"], R["pf"] = D.grill("t_grill", (0, 0, .56), (0, 0, 90), ohne=(1,), kabel=False, eltern=R["tisch"]); R["kabel"] = B.rohr("t_kab", [(x * 1., math.sin(x * 2.2) * .10, 0) for x in np.linspace(0, 1, 24)], .012, mat("#e77e2c", .5, 0), n=8)
    flaeche("t_himmel", [(4.5, -6.2, 0), (-4.5, -6.2, 0), (-4.5, -6.2, 5.5), (4.5, -6.2, 5.5)], mat("#18204a", .9, 0, leucht=.9, bild=T + "nacht.png"), .20); [setattr(bpy.data.objects["t_himmel"].data.uv_layers[0].data[i], "uv", u) for i, u in enumerate(((0, .02), (1, .02), (1, .82), (0, .82)))]; knete("t_schnee2", beulig(kas((0, -4.9, -.06), (4.4, 1.6, .08), .03), .04, .9, 6), sn, .06)
    for i, (x, y, h) in enumerate(((-1.9, -4.4, 2.0), (1.7, -4.7, 2.3), (-2.9, -5.2, 2.5), (2.8, -5.0, 1.9), (.75, -5.5, 1.7), (-.8, -5.4, 1.9))):
        for k in range(4): z0 = .2 + h * .21 * k; r = h * .24 * (1 - k * .21); B.dreh(f"t_ta{i}{k}", [(0, .01), (r * .85, -.01), (r, .02), (r * .55, h * .16), (.01, h * .34)], mat("#2f5f4a", .85, .6, 40), (x, y, z0), n=22); B.dreh(f"t_ts{i}{k}", [(r * .72, h * .085), (r * .56, h * .168), (.012, h * .352)], sn, (x, y, z0 + .006), n=22, zu=False)
    R["schnee"] = schnee("t_fl", 330, (-2.2, 2.2), (-3.4, 1.7), (0, 3.3), .012); R["gegen"] = B.lampe("t_L4", "AREA", (1.2, 1.2, 2.5), 0, "#ffe2ae", 1.2, (0, -1., .9)); R["gegen2"] = B.lampe("t_L5", "AREA", (-1.6, .9, 1.4), 0, "#cfdcff", 1.2, (0, -1., .9)); B.lampe("t_L1", "AREA", (-1.8, -2.9, 2.7), 80, "#d3deff", 1.4, (0, .6, .9)); B.lampe("t_L2", "AREA", (1.7, -2.2, 1.7), 40, "#ffd2a0", 1., (0, .6, .9)); R["hoflicht"] = B.lampe("t_L3", "AREA", (0, 2.9, 1.5), 40, "#ffe2ae", 1.2, (0, 0, .9)); B.welt("#33447e", .50); return R
