"""Ganze Comic-Figuren: Rumpf, Kleidung, Arme und Beine mit Ellbogen und Knien, Hände mit fünf Fingern. Der Kopf kommt aus kopf.py.
pose() stellt alles für ein Bild ein. Handziele sind Weltpunkte (Handgelenk) mit Richtung der Finger und Richtung der Handfläche."""
import math

import bpy
import numpy as np
from mathutils import Euler, Matrix, Vector

import bau as B
import kopf as P
from bau import F, ell, kap, kas, knete, mat, nur, rgb, ring, weg, zus


# ------------------------------------------------------------------ gemusterte Stoffe
_S = {}


def streif(f1, f2, n, art="x", teil=.5, rau=.85, beule=.25, f3=None):
    """Streifen: art x/z = je Meter n Streifen, winkel = n Streifen rund um den Körper, karo = Karomuster"""
    key = (f1, f2, n, art, teil, f3)
    if key in _S: return _S[key]
    m = bpy.data.materials.new(f"streif_{f1}_{art}"); m.use_nodes = True; N, L = m.node_tree.nodes, m.node_tree.links; b = N["Principled BSDF"]; b.inputs["Roughness"].default_value = rau; c = N.new("ShaderNodeTexCoord"); s = N.new("ShaderNodeSeparateXYZ"); L.new(c.outputs["Object"], s.inputs[0])
    def ma(op, a, b_=None):
        q = N.new("ShaderNodeMath"); q.operation = op
        for i, v in enumerate((a, b_)):
            if v is None: continue
            if isinstance(v, (int, float)): q.inputs[i].default_value = v
            else: L.new(v, q.inputs[i])
        return q.outputs[0]
    def band(w): return ma("LESS_THAN", ma("FRACT", ma("ADD", ma("MULTIPLY", w, float(n)), 100.25)), teil)
    X = s.outputs["X"]; Z = s.outputs["Z"]; W = ma("DIVIDE", ma("ARCTAN2", X, ma("MULTIPLY", s.outputs["Y"], -1.)), 2 * math.pi); mx = N.new("ShaderNodeMix"); mx.data_type = "RGBA"; mx.inputs[6].default_value = (*rgb(f1), 1); mx.inputs[7].default_value = (*rgb(f2), 1)
    if art == "karo":
        a, z = band(W), ma("LESS_THAN", ma("FRACT", ma("ADD", ma("MULTIPLY", Z, n / 1.05), 100.)), teil); L.new(ma("MULTIPLY", ma("ADD", a, z), .5), mx.inputs[0])
    else: L.new(band({"x": X, "z": Z, "winkel": W}[art]), mx.inputs[0])
    L.new(mx.outputs[2], b.inputs["Base Color"])
    if beule: no = N.new("ShaderNodeTexNoise"); no.inputs["Scale"].default_value = 26.; no.inputs["Detail"].default_value = 1.; L.new(c.outputs["Object"], no.inputs["Vector"]); bp = N.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = beule; bp.inputs["Distance"].default_value = .02; L.new(no.outputs["Fac"], bp.inputs["Height"]); L.new(bp.outputs["Normal"], b.inputs["Normal"])
    _S[key] = m; return m


def stoff(f, falten=.35, fein=16., strick=0.):
    return mat(f, .85, falten, fein, strick=strick)


# ------------------------------------------------------------------ Hände
POSEN = dict(ruhe=dict(k=(16, 26, 16), sp=2., d=(26, 18, .5)), greif=dict(k=(50, 62, 38), sp=0., d=(52, 36, 1.)), faust=dict(k=(82, 96, 58), sp=0., d=(66, 58, 1.25)), offen=dict(k=(2, 8, 6), sp=8., d=(12, 6, 0.)), kralle=dict(k=(-12, 56, 48), sp=9., d=(20, 42, .35)),
             zeig=dict(k=(80, 96, 58), sp=0., d=(64, 58, 1.2), i=(2, 5, 4)), zart=dict(k=(34, 40, 24), sp=1., d=(48, 26, .95), i=(44, 46, 26)), leg=dict(k=(10, 14, 8), sp=4., d=(20, 10, .3)))


def hand_form(pose, lang=1., dick=1., naegel=False):
    """rechte Hand: Handgelenk im Ursprung, Finger nach −z, Handfläche nach −y, Daumen nach +x"""
    q = POSEN[pose]; G = [kas((0, .001, -.044), (.036 * dick, .0135 * dick, .044), .012), ell((.024, -.008, -.030), (.017 * dick, .014 * dick, .028)), kap((0, .002, .02), (0, .001, -.02), .0235 * dick, .025 * dick)]; Fi, N = [], []
    for j, (x, l) in enumerate(zip((.029, .0098, -.0098, -.0285), (.070, .078, .072, .056))):
        k = q.get("i", q["k"]) if j == 0 else q["k"]; p = np.array((x * dick, .002, -.083 + .004 * abs(j - 1.2))); sp = math.radians((1.4 - j) * q["sp"]); a = 0.; r = .0098 * dick * (.92 if j == 3 else 1)
        for i, (w, t) in enumerate(zip(k, (.46, .30, .26))):
            a += math.radians(w); d = np.array((math.sin(sp) * math.cos(a), -math.sin(a), -math.cos(a) * math.cos(sp))); e = p + d * l * t * lang; Fi.append(kap(p, e, r * (1 - .10 * i), r * (.92 - .10 * i))); 
            if i == 2: N.append((e, d, np.array((0, math.cos(a), -math.sin(a))), r * .8))
            p = e
    a1, a2, u = q["d"]; p = np.array((.026 * dick, -.004, -.020)); d = np.array((math.cos(math.radians(a1)) * .80, -.35 - .55 * u, -.62 - .2 * u)); d /= np.linalg.norm(d); e = p + d * .044 * lang ** .5; Fi.append(kap(p, e, .0125 * dick, .0112 * dick)); d2 = d * math.cos(math.radians(a2)) + np.array((-.75, -.45, -.45)) * math.sin(math.radians(a2)); d2 /= np.linalg.norm(d2); e2 = e + d2 * .032 * lang ** .7; Fi.append(kap(e, e2, .0110 * dick, .0088 * dick))
    N.append((e2, d2, np.array((.5, .6, 0)), .0085 * dick)); return zus(.006, zus(.012, *G), *Fi) if pose != "faust" else zus(.004, zus(.010, *G), *Fi), N


# weiter Ärmel: außen vor, an der Kante umgeschlagen und innen zurück (Abstand zur Kante in m, Radius als Anteil der Armdicke)
MANSCHETTE = ((-.052, .88), (-.044, 1.00), (-.008, 1.04), (.006, 1.03), (.012, .97), (.007, .90), (-.010, .86), (-.030, .84), (-.032, .80))


def manschette(o, Z, D, w, h):
    """offenes Ärmelende um den Punkt Z in Richtung D"""
    u = np.cross(D, (0, 0, 1.)); u = np.cross(D, (0, 1., 0)) if np.linalg.norm(u) < 1e-3 else u; u /= np.linalg.norm(u); b = np.cross(D, u); c = np.arange(16) * 2 * np.pi / 16; ring_ = np.outer(np.cos(c), u) + np.outer(np.sin(c), b)
    V = np.concatenate([Z + D * z * h + w * r * ring_ for z, r in MANSCHETTE] + [[Z + D * MANSCHETTE[0][0] * h], [Z + D * MANSCHETTE[-1][0] * h]]); o.data.vertices.foreach_set("co", V.astype(np.float32).ravel()); o.data.update()


class Mensch:
    def __init__(s, name, kopf, kleid, nr=20, hoch=1., bauch=0., haende=None, haut=None, posen=("ruhe", "greif", "offen", "faust"), beine=True, breit=1., muetze=None):
        s.n, s.h, s.ba, s.kl, s.nr = name, hoch, bauch, kleid, nr; s.wurzel = B.leer(name); s.rumpf = B.leer(name + "_rumpf", (0, 0, 0)); s.kopfhalter = B.leer(name + "_kh", (0, 0, .69), s.rumpf); s.kopfhalter.rotation_mode = "YXZ"; b = bauch; br = breit
        s.K = P.Kopf(name + "_k", kopf, s.kopfhalter, nr); q = s.K.q; H = mat(haut or q["haut"], .55, .10, 90)
        kern = zus(.07, ell((0, .005, .315), (.168 * br, .118, .200)), kap((-.135 * br, .012, .450), (.135 * br, .012, .450), .058), ell((0, .0, .02), (.150 * br, .112, .110)))
        if b: kern = zus(.06, kern, ell((0, -.045 - .055 * b, .110), (.150 * br + .045 * b, .100 + .070 * b, .140 + .025 * b)))
        s.kern = kern; s.kleidung = {}; vorher = set(bpy.data.objects); kleid(s); neu = [o for o in bpy.data.objects if o not in vorher and o.type == "MESH"]
        for o in neu:
            if not o.pass_index: o.pass_index = nr + 9
        s.schulter = [(x, Vector((x * .176 * br, .012, .432))) for x in (-1, 1)]; s.arme = []; am = s.aermel; ab = s.bund; HF = haende or {}; s.formen = posen
        for x, _ in s.schulter:
            t = B.rohr(f"{name}_arm{x}", np.linspace((0, 0, 0), (0, 0, -.5), 22), .05, am, n=16); t.pass_index = nr + 9; s.kurz_an(t, H); m = B.rohr(f"{name}_bund{x}", np.linspace((0, 0, 0), (0, 0, -.04), len(MANSCHETTE) if getattr(s, "aermel_lang", 0) else 5), .04, ab, n=16); m.pass_index = nr + 12; s.innen_dunkel(m); h = B.leer(f"{name}_hand{x}"); D = {}
            for p in posen:
                f, N = hand_form(p, HF.get("lang", 1.), HF.get("dick", 1.)); o = knete(f"{name}_h{x}{p}", f, H, .0036, h); o.scale.x = -x; o.pass_index = nr + 13; D[p] = [o]
                if HF.get("naegel"):
                    for i, (e, d, u, r) in enumerate(N): y = knete(f"{name}_ng{x}{p}{i}", kap(e - d * .006 + u * r * .35, e + d * HF["naegel"], r * .55, r * .10), mat(HF.get("nagelfarbe", "#2a2024"), .3, 0), .002, h); y.scale.x = -x; y.pass_index = nr + 14; D[p].append(y)
            s.arme.append((x, t, m, h, D))
        s.beine = []
        if beine:
            for x in (-1, 1): t = B.rohr(f"{name}_bein{x}", np.linspace((0, 0, 0), (0, 0, -.8), 20), .07, s.hose, n=16); t.pass_index = nr + 15; u = B.leer(f"{name}_fuss{x}"); s.schuh(s, x, u); s.beine.append((x, t, u))
        s.alle = [o for o in bpy.data.objects if o.name == name or o.name.startswith(name + "_")]; s.sicht = True; s.pose()

    def innen_dunkel(s, m):
        """weiter Ärmel: die Innenseite der Manschette ist fast schwarz, damit man die Öffnung sieht"""
        if not getattr(s, "aermel_lang", 0): return
        m.data.materials.append(mat("#0a0f1e", .9, .1)); n = len(m.data.polygons); k = len(MANSCHETTE); i = np.arange(n); r = i // 16; m.data.polygons.foreach_set("material_index", (((r >= 5) & (r < k - 1)) | (i >= n - 16)).astype(np.int32)); m.data.update()

    def kurz_an(s, t, haut):
        k = getattr(s, "kurz", None)
        if k is None: return
        t.data.materials.append(haut); n = len(t.data.polygons); i = np.arange(n) // 16; t.data.polygons.foreach_set("material_index", ((i >= k * 21) & (i < 21)).astype(np.int32)); t.data.update()

    def shell(s, d): k = s.kern; return F(lambda p: k.f(p) - d, k.lo - d, k.hi + d)

    def zeig(s, an=True, ohne=()):
        s.sicht = an
        for o in s.alle: o.hide_render = not an or any(z in o.name for z in ohne)

    def weltkopf(s, x=0., y=0., z=0.): return s.KM @ Vector((x, y, z))

    def pose(s, ort=(0, 0, 0), dreh=0., M=None, hueft=.93, lehn=0., seit=0., drall=0., kopf=(0, 0, 0), kopf_zu=None, schau=None, gesicht=None, hand_l=None, hand_r=None, fuss_l=None, fuss_r=None, knie=(0, -1, .1), ellbogen=(1., .35, -.7), atem=0., beinlos=False, kopf_ort=(0, 0, 0)):
        """hand = (Punkt, Fingerrichtung, Handflächenrichtung, Form), jeweils weglassbar; M = freie Lage statt ort/dreh"""
        W = M if M is not None else Matrix.Translation(ort) @ Matrix.Rotation(math.radians(dreh), 4, "Z"); s.W = W; s.wurzel.matrix_world = W; h = s.h; R = W @ Matrix.Translation((0, 0, hueft * h)) @ Euler((math.radians(lehn), math.radians(seit), math.radians(drall))).to_matrix().to_4x4() @ Matrix.Diagonal((h, h * (1 + atem), h, 1)); s.R = R; s.rumpf.matrix_world = R
        if kopf_zu is not None:
            v = R.inverted() @ Vector(kopf_zu[:3]) - Vector((0, 0, .69)); a = kopf_zu[3] if len(kopf_zu) > 3 else .8; g = math.degrees(math.atan2(v.x, -v.y)) * a; n = math.degrees(math.atan2(v.z, math.hypot(v.x, v.y))) * a; kopf = (kopf[0] - max(-40, min(40, n)), kopf[1] + max(-78, min(78, g)), kopf[2])
        s.kopfhalter.location = (kopf_ort[0], kopf_ort[1], .69 + kopf_ort[2]); s.kopfhalter.rotation_euler = Euler((math.radians(kopf[0]), math.radians(kopf[2]), math.radians(kopf[1])), "YXZ"); s.KM = R @ Matrix.Translation(s.kopfhalter.location) @ s.kopfhalter.rotation_euler.to_matrix().to_4x4()
        g = dict(gesicht or {}); 
        if schau is not None: g.update(schau=schau, M=s.KM)
        s.K.pose(**g)
        for t in ("zahn", "zunge"): s.K.mund[t].hide_render |= not s.sicht
        for (x, S), (_, t, bu, hd, D) in zip(s.schulter, s.arme):
            zi = hand_l if x > 0 else hand_r; zi = (tuple(zi) if isinstance(zi, (tuple, list)) and not isinstance(zi[0], (int, float)) else (zi,)) if zi is not None else (); zi = zi + (None,) * (4 - len(zi)); A = np.array(R @ S); Z = np.array(zi[0] if zi[0] is not None else R @ Vector((x * (.235 + .05 * s.ba), -.05, -.05))); L1, L2 = .285 * h, .255 * h
            d = Z - A; dl = np.linalg.norm(d) + 1e-9; dl2 = min(dl, (L1 + L2) * .995); 
            if dl > dl2: Z = A + d / dl * dl2; d = Z - A
            u = d / (np.linalg.norm(d) + 1e-9); c = (L1 ** 2 + dl2 ** 2 - L2 ** 2) / (2 * dl2); hh = math.sqrt(max(0., L1 ** 2 - c * c)); aus = np.array(R.to_3x3() @ Vector((x * ellbogen[0], ellbogen[1], ellbogen[2]))); aus -= u * (aus @ u); aus /= np.linalg.norm(aus) + 1e-9; E = A + u * c + aus * hh
            al = getattr(s, "aermel_lang", 0.) * (.45 if zi[3] in ("offen", "zeig", "kralle") else 1.) * h; ae = al - .036 * h if al else 0.; T0 = (Z - E) / (np.linalg.norm(Z - E) + 1e-9); D0 = T0 if zi[1] is None or not al else (lambda q: q / np.linalg.norm(q))(T0 * .7 + np.array(Vector(zi[1]).normalized())); Zs = Z + D0 * al; a = np.linspace(0, 1, 11)[:, None]; pf = np.concatenate([A + (E - A) * a, E + (Z - E) * a[1:]]); pf[-3:] += D0 * ae * np.array([[.15], [.5], [1.]]); pf2 = pf.copy()
            for _i in range(2): pf2[1:-1] = (pf2[:-2] + 2 * pf2[1:-1] + pf2[2:]) / 4
            pf = np.concatenate([pf2, pf2[-1:] + D0 * .004]); w = s.armdick * h; r = np.interp(np.linspace(0, 1, len(pf)), (0, .12, .45, .52, .62, .95, 1.), (1.12, 1.1, .92, .96, .92, .72, .72) if not al else (1.10, 1.1, 1.02, 1.08, 1.0, .92, .90)) * w; ku = getattr(s, "kurz", None); r = r if ku is None else np.where(np.arange(len(r)) >= ku * 21, r * np.interp(np.arange(len(r)), (ku * 21, 21), (.80, .86)), r * 1.06); B.rohr_neu(t, pf, r, 16)
            if al: t.data.vertices[-1].co = pf[-1]                      # flaches Ende, verdeckt von der Manschette
            T = Z - E; T /= np.linalg.norm(T); (manschette(bu, Zs, D0, w, h) if al else B.rohr_neu(bu, np.linspace(Z - T * .030 * h, Z + T * .012 * h, 5), w * np.array([.72, .80, .82, .80, .70]), 16) if ku is None else B.rohr_neu(bu, pf[int(ku * 21) - 1:int(ku * 21) + 4][:5], w * np.array([.92, 1.10, 1.14, 1.10, .92]), 16)); ri = Vector(zi[1]).normalized() if zi[1] is not None else Vector(T); fa = Vector(zi[2]) if zi[2] is not None else R.to_3x3() @ Vector((-x * .8, -.2, 0)); fa = fa - ri * fa.dot(ri); fa = fa.normalized() if fa.length > 1e-4 else ri.orthogonal().normalized(); ya, za = -fa, -ri; xa = ya.cross(za)
            hd.matrix_world = Matrix.Translation(Z) @ Matrix((xa, ya, za)).transposed().to_4x4() @ Matrix.Diagonal((h, h, h, 1)); fo = zi[3] or s.formen[0]
            for p, O in D.items():
                for o in O: o.hide_render = p != fo or not s.sicht
        for x, t, u in s.beine:
            A = np.array(R @ Vector((x * .085, 0, -.01))); f = fuss_l if x > 0 else fuss_r; Z = np.array(f if f is not None else W @ Vector((x * .11, 0, 0))) + np.array((0, 0, .085 * h)); L = .445 * h; d = Z - A; dl = np.linalg.norm(d) + 1e-9; dl2 = min(dl, 2 * L * .998); hh = math.sqrt(max(0, L * L - dl2 * dl2 / 4)); k = np.array(W.to_3x3() @ Vector(knie)); e = d / dl; k -= e * (k @ e); k /= np.linalg.norm(k) + 1e-9; Kn = (A + Z) / 2 + k * hh
            a = np.linspace(0, 1, 10)[:, None]; pf = np.concatenate([A + (Kn - A) * a, Kn + (Z - Kn) * a[1:]]); 
            for _i in range(2): pf[1:-1] = (pf[:-2] + 2 * pf[1:-1] + pf[2:]) / 4
            pf = np.concatenate([pf, pf[-1:] + (0, 0, -.001)]); B.rohr_neu(t, pf, np.interp(np.linspace(0, 1, len(pf)), (0, .5, 1), (.098, .074, .064)) * h, 16); u.matrix_world = Matrix.Translation(Z - np.array((0, 0, .085 * h))) @ W.to_3x3().to_4x4() @ Matrix.Diagonal((h, h, h, 1))
            if s.sicht:
                for o in [t] + list(u.children): o.hide_render = beinlos


# ------------------------------------------------------------------ Kleidung
def keil(b0, b1, z0, z1, tief=.5):
    """nach oben breiter werdender Ausschnitt vorn (halbe Breite b0 bei z0, b1 bei z1)"""
    n = (z1 - z0); return F(lambda p: np.maximum(np.maximum(np.abs(p[:, 0]) - (b0 + (b1 - b0) * np.clip((p[:, 2] - z0) / n, 0, 1.6)), p[:, 1] + .02), z0 - p[:, 2]), (-.3, -tief, z0), (.3, 0, z1 + .3))


def knoepfe(s, zz, farbe, x=0., d=.004, r=.0085):
    for i, z in enumerate(zz):
        V = s.kern; y = -.05
        for y in np.linspace(-.40, 0, 200):
            if V.f(np.array([[x, y, z]]))[0] < d: break
        B.zyl(f"{s.n}_knopf{i}", r, .006, mat(farbe, .35, 0), (x, y - .003, z), s.rumpf, (90, 0, 0), .002, 16).pass_index = s.nr + 16


def pantoffel(farbe, sohle="#3a2a22", bommel=None):
    def f(s, x, u): m = mat(farbe, .85, .3, 30); knete(f"{s.n}_schuh{x}", weg(.004, zus(.02, ell((0, -.060, .040), (.050, .105, .044)), ell((0, .045, .034), (.043, .060, .036))), kas((0, 0, -.06), (.2, .3, .06), .001)), m, .006, u).pass_index = s.nr + 17; B.kasten(f"{s.n}_sohle{x}", (.090, .240, .014), mat(sohle, .8, .1), (0, -.025, .006), .006, u).pass_index = s.nr + 18
    return f


def prisma(P):
    """senkrecht zur Bildebene unendliches Vieleck (x, z), gegen den Uhrzeigersinn"""
    P = np.array(P, float); e = np.roll(P, -1, 0) - P; n = np.stack([e[:, 1], -e[:, 0]], 1) / np.linalg.norm(e, axis=1, keepdims=True); return F(lambda p: np.max([(p[:, 0] - a[0]) * m[0] + (p[:, 2] - a[1]) * m[1] for a, m in zip(P, n)], 0), (P[:, 0].min(), -.4, P[:, 1].min()), (P[:, 0].max(), .02, P[:, 1].max()))


def kragen(s, d, m, nr, unten=.392):
    """zwei flache Kragenspitzen"""
    for x in (-1, 1): Q = [(.006, .452), (.050, unten), (.098, .452), (.080, .520), (.030, .520)]; Q = Q if x > 0 else [(-a, b) for a, b in Q[::-1]]; o = knete(f"{s.n}_kragen{x}", nur(s.shell(d), prisma(Q), .004), m, .0045, s.rumpf); o.pass_index = nr + (x > 0)


def opa_tag(s):
    """Hemd, Strickjacke, gestreifte Kochschürze"""
    g = s.rumpf; knete(s.n + "_hemd", s.shell(.002), stoff("#efe6d0"), .008, g).pass_index = s.nr + 16; J = stoff("#2f6f6a", .5, 13., strick=0.); knete(s.n + "_jacke", weg(.004, nur(s.shell(.016), kas((0, 0, .23), (.5, .5, .29), .01)), keil(.030, .085, .02, .47), s.shell(.003)), J, .006, g)
    kragen(s, .0205, stoff("#efe6d0", .1), 190, .415)
    A = streif("#e9e2d2", "#38618c", 26, "x", .34); f = nur(s.shell(.025), zus(.0, kas((0, -.25, .10), (.150, .25, .135), .01), kas((0, -.25, .28), (.098, .25, .130), .01))); s.kleidung["schuerze"] = [knete(s.n + "_schuerze", f, A, .006, g)]
    X = np.linspace(-.170, .170, 15); Zz = np.linspace(-.42, .02, 9); y = lambda x, z: -(.152 + .10 * s.ba + .010 * math.sin(x * 60 + z * 3) * (.4 - z)) * math.sqrt(max(.05, 1 - (x / .24) ** 2)) - .012
    V = [(x, y(x, z), z) for z in Zz for x in X]; Q = [(j * 15 + i, j * 15 + i + 1, (j + 1) * 15 + i + 1, (j + 1) * 15 + i) for j in range(8) for i in range(14)]; o = B.objekt(s.n + "_schuerze2", V, Q, A, g); s.kleidung["schuerze"].append(o); so = o.modifiers.new("d", "SOLIDIFY"); so.thickness = .006
    for x in (-1, 1): s.kleidung["schuerze"].append(B.rohr(f"{s.n}_schuerzeb{x}", B.bogen((x * .085, -.128, .405), (x * .095, -.075, .50), (x * .070, .055, .52), 9), .008, mat("#38618c", .8, .1), g, 8))
    s.kleidung["schuerze"].append(knete(s.n + "_schuerzeg", nur(s.shell(.031), kas((0, 0, -.004), (.5, .5, .015), .005)), stoff("#38618c", .1), .005, g))
    for o in s.kleidung["schuerze"]: o.pass_index = s.nr + 18
    s.kleidung["schuerze"][-1].pass_index = s.nr + 14
    s.aermel, s.bund, s.hose, s.schuh, s.armdick = J, stoff("#efe6d0", .1), stoff("#5a4a3c"), pantoffel("#8a3a34"), .056


def opa_nacht(s):
    """gestreifter Schlafanzug, Zipfelmütze, auf Wunsch die Schürze darüber"""
    g = s.rumpf; m = streif("#dfe6ea", "#5b78a8", 34, "winkel", .36); knete(s.n + "_anzug", s.shell(.012), m, .007, g); knete(s.n + "_leiste", nur(s.shell(.016), kas((0, -.3, .24), (.016, .3, .25), .004)), stoff("#dfe6ea", .1), .004, g).pass_index = s.nr + 16; knoepfe(s, (.40, .30, .20, .10), "#5b78a8", 0., .019)
    kragen(s, .0235, stoff("#eef2f4", .1), 192, .385)
    A = streif("#e9e2d2", "#a8322e", 26, "x", .34); f = nur(s.shell(.026), zus(.0, kas((0, -.25, .10), (.150, .25, .135), .01), kas((0, -.25, .28), (.098, .25, .130), .01))); s.kleidung["schuerze"] = [knete(s.n + "_schuerze", f, A, .006, g)] + [B.rohr(f"{s.n}_schuerzeb{x}", B.bogen((x * .085, -.128, .405), (x * .095, -.075, .50), (x * .070, .055, .52), 9), .008, mat("#a8322e", .8, .1), g, 8) for x in (-1, 1)]
    for o in s.kleidung["schuerze"]: o.pass_index = s.nr + 18
    k = s.K; M = stoff("#c9cfe0", .3, 20.); kr = nur(P.F_schale(k.form, .014), kas((0, .03, .148), (.2, .25, .068), .01)); z = zus(.03, kr, kap((0, .05, .150), (.050, .12, .205), .066, .044), kap((.050, .12, .205), (.115, .165, .165), .044, .026), kap((.115, .165, .165), (.150, .165, .070), .026, .012)); a = [knete(s.n + "_zipfel", z, M, .006, k.wurzel), knete(s.n + "_zipfelr", nur(P.F_schale(k.form, .024), kas((0, .03, .092), (.2, .25, .017), .008)), stoff("#8a94b8", .3, 30.), .005, k.wurzel), B.kugel(s.n + "_zipfelb", .024, stoff("#f2efe6", 1., 60.), (.152, .165, .050), k.wurzel, 20)]
    for o in a: o.pass_index = s.nr + 19
    s.kleidung["muetze"] = a; s.aermel, s.bund, s.hose, s.schuh, s.armdick = streif("#dfe6ea", "#5b78a8", 34, "x", .36), stoff("#5b78a8", .1), streif("#dfe6ea", "#5b78a8", 34, "x", .36), pantoffel("#8a3a34"), .055


def fremder_kleid(s):
    """senfgelbes Hemd (spannt, wenn der Bauch wächst), offener Parka mit Kapuze, Gürtel"""
    g = s.rumpf; b = s.ba; knete(s.n + "_hemd", s.shell(.004), stoff("#d79b2c", .45, 11.), .007, g).pass_index = s.nr + 16; knete(s.n + "_leiste", nur(s.shell(.0075), kas((0, -.3, .24), (.013, .3, .26), .004)), stoff("#c0861f", .1), .004, g).pass_index = s.nr + 17; s.knopfz = (.42, .33, .24, .15, .06); knoepfe(s, s.knopfz, "#4a2f1a", 0., .0095, .0095)
    J = stoff("#4d5a3a", .5, 12.); knete(s.n + "_parka", weg(.004, nur(s.shell(.022), kas((0, 0, .22), (.5, .5, .30), .01)), keil(.070 + .035 * b, .100 + .02 * b, -.10, .47), s.shell(.006)), J, .007, g)
    knete(s.n + "_kapuze", zus(.02, *[kap((math.cos(a) * .105, .030 + math.sin(a) * .105, .475 + .030 * math.sin(a)), (math.cos(a2) * .105, .030 + math.sin(a2) * .105, .475 + .030 * math.sin(a2)), .036) for a, a2 in zip(np.linspace(-.30, math.pi + .30, 11)[:-1], np.linspace(-.30, math.pi + .30, 11)[1:])], ell((0, .150, .420), (.095, .050, .080))), J, .007, g).pass_index = s.nr + 18
    s.kleidung["guertel"] = [knete(s.n + "_guertel", nur(weg(.0, s.shell(.012), s.shell(.0)), kas((0, 0, -.022), (.5, .5, .017), .004)), mat("#4a2a18", .5, .15), .005, g)]; s.kleidung["guertel"][0].pass_index = s.nr + 19
    knete(s.n + "_hosenbund", nur(s.shell(.006), kas((0, 0, -.075), (.5, .5, .060), .01)), stoff("#3b4a63"), .007, g).pass_index = s.nr + 15; s.aermel, s.bund, s.hose, s.schuh, s.armdick = J, stoff("#3a4530", .2), stoff("#3b4a63"), pantoffel("#b8b2a4", "#d8d0bc"), .058 + .006 * b


def frau_kleid(s):
    """nur im Dunkeln zu sehen: verschlissenes weißes Kleid"""
    g = s.rumpf; m = stoff("#c9c4b4", .6, 10.); knete(s.n + "_kleid", s.shell(.010), m, .008, g); s.aermel, s.bund, s.hose, s.schuh, s.armdick = m, m, m, pantoffel("#7a7466"), .040
