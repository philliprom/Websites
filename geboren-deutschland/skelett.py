"""Gerippe aus einzelnen Knochen: Schädel mit beweglichem Kiefer, Brustkorb, Becken, Arme, Beine und Knochenhände mit allen Fingergliedern.
Maße passen zu den Comic-Figuren aus mensch.py (Kopf rund 30 cm hoch, Gesicht nach −y)."""
import math

import numpy as np
from mathutils import Matrix, Vector

import bau as B
from bau import ell, kap, kas, knete, kugel, licht_mat, mat, rohr, weg, zus

AUGENKRAFT = 1.1                                                                # dunkel genug, dass die Augen im Holzstich wirklich rot bleiben
from mensch import POSEN


def bein(f="#e6dcc0"): return mat(f, .6, .22, 26)
def dunkel(): return mat("#0b080d", 1., 0)


def schaedel(name, eltern=None, m=None, augen=None, nr=230, v=.0034):
    """gibt (Wurzel, Kiefer, Augenlichter) zurück; Kiefer.rotation_euler.x > 0 öffnet den Mund"""
    m = m or bein(); w = B.leer(name, (0, 0, 0), eltern); w.rotation_mode = "YXZ"
    f = zus(.028, ell((0, .032, .056), (.098, .118, .100)), ell((0, -.040, -.020), (.066, .062, .062)), *[ell((x * .057, -.058, -.020), (.026, .032, .017)) for x in (-1, 1)]); f = zus(.014, f, kap((-.056, -.078, .040), (-.010, -.092, .032), .013), kap((.010, -.092, .032), (.056, -.078, .040), .013), kas((0, -.068, -.074), (.035, .030, .020), .013), kap((0, -.098, .024), (0, -.112, .000), .008, .006))
    f = weg(.008, f, *[ell((x * .037, -.108, .006), (.0275, .046, .0245), (0, x * 8, 0)) for x in (-1, 1)], kap((0, -.118, -.030), (0, -.112, -.048), .0065, .0125), *[ell((x * .082, -.030, -.062), (.022, .040, .030)) for x in (-1, 1)]); o = knete(name + "_kopf", f, m, v, w); o.pass_index = nr
    for x in (-1, 1): kugel(f"{name}_hoehle{x}", .026, dunkel(), (x * .037, -.066, .006), w, 24).pass_index = nr + 1
    kugel(name + "_nase", .014, dunkel(), (0, -.090, -.040), w, 16, (1, 1, 1.3)).pass_index = nr + 1
    # Naht und Risse
    for i, P in enumerate(([(-.004, -.080, .112), (.010, -.066, .128), (.002, -.040, .143), (.016, -.010, .152)], [(.062, -.060, .080), (.074, -.040, .074), (.072, -.020, .090), (.086, .000, .086)])): rohr(f"{name}_riss{i}", [_auf(f, p) for p in P], [.0006, .0016, .0014, .0004], dunkel(), w, 6).pass_index = nr + 1
    zahn = mat("#d8caa0", .4, .1, 40)
    def zaehne(z0, z1, el, r, y0):
        for i in range(8): x = (i - 3.5) * .0082; y = y0 + 3.2 * x * x * 3.2; q = knete(f"{el.name}_z{z0:.3f}_{i}", kap((x, y, z0), (x * .97, y + .001, z1), r, r * .86), zahn, .0016, el); q.pass_index = nr + 3 + i % 2
    zaehne(-.086, -.1035, w, .0044, -.0985)
    k = B.leer(name + "_kiefer", (0, .004, -.040), w); P = [np.array(p) for p in ((-.066, -.004, -.012), (-.060, -.024, -.082), (-.030, -.078, -.098), (.030, -.078, -.098), (.060, -.024, -.082), (.066, -.004, -.012))]; g = zus(.016, *[kap(a, b, .0125 if 0 < i < 4 else .0105) for i, (a, b) in enumerate(zip(P, P[1:]))], kas((0, -.084, -.093), (.026, .012, .014), .010)); knete(name + "_kief", g, m, v, k).pass_index = nr + 2; zaehne(-.0705, -.0860, k, .0040, -.1000); L = []
    if augen: L = [kugel(f"{name}_licht{x}", .0095, licht_mat(augen, AUGENKRAFT), (x * .037, -.086, .008), w, 16) for x in (-1, 1)]; [setattr(o, "pass_index", nr + 5) for o in L]
    return w, k, L


def _auf(f, p):
    """Punkt auf die Oberfläche des Abstandsfelds schieben"""
    p = np.array(p, float); e = 1e-4
    for _ in range(12): d = f.f(p[None])[0]; g = np.array([f.f((p + e * a)[None])[0] - d for a in np.eye(3)]) / e; p = p - g / (np.linalg.norm(g) + 1e-9) * d
    return tuple(p)


def glied(a, b, r, k=1.45):
    """ein Knochen: schlanker Schaft, dicke Enden"""
    a, b = np.asarray(a, float), np.asarray(b, float); m = (a + b) / 2; return zus(r * .9, kap(a, m, r, r * .82), kap(m, b, r * .82, r), ell(a, r * k), ell(b, r * k))


def hand_form(pose, lang=1.12, dick=1.):
    """rechte Knochenhand wie mensch.hand_form: Handgelenk im Ursprung, Finger nach −z, Handfläche nach −y, Daumen nach +x"""
    q = POSEN[pose]; r0 = .0056 * dick; G = [ell((x, .001, z), (.0088, .0078, .0088)) for x, z in ((-.015, -.010), (0, -.006), (.015, -.010), (-.009, -.024), (.009, -.024))]; T = []
    for j, (x, l) in enumerate(zip((.029, .0098, -.0098, -.0285), (.070, .078, .072, .056))):
        k = q.get("i", q["k"]) if j == 0 else q["k"]; p = np.array((x, .002, -.083 + .004 * abs(j - 1.2))); T.append(glied((x * .42, .001, -.026), p, r0, 1.35)); sp = math.radians((1.4 - j) * q["sp"]); a = 0.
        for i, (w, t) in enumerate(zip(k, (.46, .30, .26))): a += math.radians(w); d = np.array((math.sin(sp) * math.cos(a), -math.sin(a), -math.cos(a) * math.cos(sp))); e = p + d * l * t * lang; T.append(glied(p + d * .0045, e - d * .0045, r0 * (.86 - .12 * i), 1.42) if i < 2 else zus(.003, kap(p + d * .004, e, r0 * .66, r0 * .26), ell(p + d * .0045, r0 * .92))); p = e
    a1, a2, u = q["d"]; p = np.array((.018, -.004, -.018)); d = np.array((math.cos(math.radians(a1)) * .80, -.35 - .55 * u, -.62 - .2 * u)); d /= np.linalg.norm(d); e = p + d * .046; T.append(glied(p, e, r0 * .95)); d2 = d * math.cos(math.radians(a2)) + np.array((-.75, -.45, -.45)) * math.sin(math.radians(a2)); d2 /= np.linalg.norm(d2); e2 = e + d2 * .036; T.append(zus(.003, kap(e + d2 * .005, e2, r0 * .8, r0 * .30), ell(e + d2 * .005, r0 * 1.05))); return zus(.0012, zus(.005, *G), *T)


class Hand:
    """Knochenhand mit Unterarm (Elle und Speiche)"""
    def __init__(s, name, x=1, posen=("kralle", "zeig"), m=None, v=.0021, nr=240, lang=1.12, dick=1.):
        s.x, s.n = x, name; m = m or bein(); s.w = B.leer(name); s.D = {}
        for p in posen: o = knete(f"{name}_{p}", hand_form(p, lang, dick), m, v, s.w); o.scale.x = -x; o.pass_index = nr; s.D[p] = o
        s.arm = [rohr(f"{name}_arm{i}", np.linspace((0, 0, 0), (0, 0, .4), 12), .01, m, None, 12) for i in range(2)]; [setattr(o, "pass_index", nr + 1 + i) for i, o in enumerate(s.arm)]; s.alle = [*s.D.values(), *s.arm]
    def zeig(s, an=True):
        for o in s.alle: o.hide_render = not an
    def pose(s, ort, ri, fa, form, ellbogen=None, gr=1.):
        ri, fa = Vector(ri).normalized(), Vector(fa); fa = (fa - ri * fa.dot(ri)).normalized(); xa = (-fa).cross(-ri); s.w.matrix_world = Matrix.Translation(ort) @ Matrix((xa, -fa, -ri)).transposed().to_4x4() @ Matrix.Scale(gr, 4)
        for p, o in s.D.items(): o.hide_render = p != form
        for i, o in enumerate(s.arm):
            o.hide_render = ellbogen is None
            if ellbogen is None: continue
            q = np.array(xa) * (.012 if i else -.012) * gr; Z, E = np.array(ort, float) + q - np.array(ri) * .004 * gr, np.array(ellbogen, float) + q * .9; t = np.linspace(0, 1, 12); B.rohr_neu(o, Z + (E - Z) * t[:, None] + np.outer(np.sin(np.pi * t), q) * .5, gr * np.interp(t, (0, .08, .5, .92, 1), (.0115, .0088, .0068, .0098, .0135)), 12)


def gerippe(name, ort=(0, 0, 0), m=None, nr=236):
    """Rumpf ohne Arme und Beine: Becken im Ursprung, Halsansatz bei z = .47"""
    m = m or bein(); w = B.leer(name, ort); z = np.linspace(.02, .47, 13); zus_ = [zus(.006, ell((0, .045 - .030 * math.sin(math.pi * i / 12), a), (.020, .017, .0135)), ell((0, .066 - .030 * math.sin(math.pi * i / 12), a - .006), (.006, .016, .007))) for i, a in enumerate(z)]; knete(name + "_wirbel", zus(.004, *zus_), m, .0034, w).pass_index = nr
    for i in range(7):
        a = .425 - .043 * i; b = (.078, .108, .124, .132, .134, .128, .112)[i]; tief = (.060, .082, .094, .100, .100, .094, .080)[i]
        for x in (-1, 1): t = np.linspace(0, 1, 16); W = np.pi * (.5 - t * (1.0 if i < 5 else .80)); P = np.stack([x * b * np.cos(W) ** .82, .035 + (tief * np.sin(W)) * np.where(W > 0, .30, 1.) - .012, a - .052 * t ** 1.4 + (.020 if i < 5 else 0) * t ** 5], 1); rohr(f"{name}_rippe{i}{x}", P, np.interp(t, (0, .15, .8, 1), (.0085, .0072, .0066, .0050)), m, w, 10).pass_index = nr + 1 + i % 2
    knete(name + "_brustbein", zus(.01, kas((0, -.076, .345), (.014, .006, .070), .005), ell((0, -.066, .425), (.024, .009, .018))), m, .0036, w).pass_index = nr
    for x in (-1, 1): knete(f"{name}_schl{x}", zus(.004, kap((x * .012, -.064, .436), (x * .085, -.040, .452), .0072), kap((x * .085, -.040, .452), (x * .158, .012, .446), .0072, .0095)), m, .0034, w).pass_index = nr; knete(f"{name}_blatt{x}", weg(.004, ell((x * .104, .074, .385), (.036, .009, .056), (0, x * 16, 0)), ell((x * .104, .060, .39), (.024, .008, .034), (0, x * 16, 0))), m, .0036, w).pass_index = nr
    be = zus(.010, ell((0, .048, .0), (.030, .016, .050)), *[kap((x * .026, .044, .030), (x * .128, .012, .062), .010, .012) for x in (-1, 1)], *[kap((x * .128, .012, .062), (x * .112, -.040, .020), .012, .009) for x in (-1, 1)], *[kap((x * .112, -.040, .020), (x * .078, -.016, -.040), .009, .017) for x in (-1, 1)], *[kap((x * .078, -.016, -.040), (0, -.048, -.062), .012, .009) for x in (-1, 1)], *[kap((x * .078, -.010, -.040), (x * .024, .044, -.020), .012, .010) for x in (-1, 1)], *[weg(.004, ell((x * .080, .020, .026), (.052, .022, .044), (0, x * 28, 0)), ell((x * .078, -.004, .032), (.044, .020, .036), (0, x * 28, 0))) for x in (-1, 1)]); knete(name + "_becken", be, m, .0036, w).pass_index = nr + 1; return w


def knochen(name, a, b, r, m=None, eltern=None, nr=233, v=.0036): o = knete(name, glied(a, b, r), m or bein(), v, eltern); o.pass_index = nr; return o
