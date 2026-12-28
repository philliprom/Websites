"""Werkzeugkasten für den Knet-Look: weich verschmolzene Formen (Abstandsfelder → Netz), Materialien, Grundkörper, Licht, Kamera, Rendern.

Eine Form ist ein Objekt F(f, lo, hi): f(p) gibt für Punkte den Abstand zur Oberfläche (innen negativ), lo/hi ist der Kasten darum.
"""
import math
import os

import bpy
import numpy as np
from mathutils import Euler, Matrix, Vector

SCHRIFT = {}


# ------------------------------------------------------------------ Knete: Abstandsfelder
class F:
    def __init__(s, f, lo, hi):
        s.f, s.lo, s.hi = f, np.asarray(lo, float), np.asarray(hi, float)


def _rot(r):
    return np.array(Euler([math.radians(a) for a in r]).to_matrix()) if r else None


def ell(c, r, rot=None):
    """Ellipsoid: Mitte, Halbachsen, Drehung in Grad"""
    c = np.asarray(c, float); r = np.broadcast_to(np.asarray(r, float), 3).copy(); R = _rot(rot); m = r.max() if R is not None else r

    def f(p):
        q = p - c
        if R is not None: q = q @ R
        k0 = np.linalg.norm(q / r, axis=-1); k1 = np.linalg.norm(q / (r * r), axis=-1)
        return k0 * (k0 - 1) / np.maximum(k1, 1e-6)
    return F(f, c - m, c + m)


def kap(a, b, r1, r2=None):
    """Kapsel von a nach b, Radius r1 → r2"""
    a, b = np.asarray(a, float), np.asarray(b, float); r2 = r1 if r2 is None else r2; ab = b - a; L = max(ab @ ab, 1e-12)

    def f(p):
        t = np.clip((p - a) @ ab / L, 0, 1)
        return np.linalg.norm(p - a - t[:, None] * ab, axis=-1) - (r1 + (r2 - r1) * t)
    m = max(r1, r2); return F(f, np.minimum(a, b) - m, np.maximum(a, b) + m)


def kas(c, h, r=.01, rot=None):
    """Kasten mit runden Kanten: Mitte, halbe Maße, Kantenradius"""
    c, h = np.asarray(c, float), np.asarray(h, float); R = _rot(rot); m = np.linalg.norm(h) if R is not None else h

    def f(p):
        q = p - c
        if R is not None: q = q @ R
        q = np.abs(q) - (h - r); return np.linalg.norm(np.maximum(q, 0), axis=-1) + np.minimum(q.max(-1), 0) - r
    return F(f, c - m, c + m)


def ring(c, R0, r, rot=None):
    """Ring in der xy-Ebene (Drehung in Grad)"""
    c = np.asarray(c, float); M = _rot(rot); m = R0 + r

    def f(p):
        q = p - c
        if M is not None: q = q @ M
        return np.hypot(np.hypot(q[:, 0], q[:, 1]) - R0, q[:, 2]) - r
    return F(f, c - m, c + m)


def _smin(a, b, k):
    if k <= 0: return np.minimum(a, b)
    h = np.clip(.5 + .5 * (b - a) / k, 0, 1); return b * (1 - h) + a * h - k * h * (1 - h)


def zus(k, *G):
    """weich verschmolzen (k = Breite der Naht in m)"""
    def f(p):
        d = G[0].f(p)
        for g in G[1:]: d = _smin(d, g.f(p), k)
        return d
    return F(f, np.min([g.lo for g in G], 0), np.max([g.hi for g in G], 0))


def weg(k, a, *G):
    """aus a herausgeschnitten"""
    def f(p):
        d = a.f(p)
        for g in G: d = -_smin(-d, g.f(p), k)
        return d
    return F(f, a.lo, a.hi)


def nur(a, b, k=0.):
    """Schnittmenge"""
    return F(lambda p: -_smin(-a.f(p), -b.f(p), k), np.maximum(a.lo, b.lo), np.minimum(a.hi, b.hi))


def beulig(a, h, w, s=0):
    """von Hand geknetet: sanfte Beulen (Höhe h, Wellenlänge w)"""
    r = np.random.default_rng(s); K = r.normal(size=(5, 3)); K *= (2 * np.pi / w) / np.linalg.norm(K, axis=1, keepdims=True); P = r.uniform(0, 6.28, 5)
    return F(lambda p: a.f(p) + h * np.sin(p @ K.T + P).mean(-1), a.lo - h, a.hi + h)


_E = [((0, 0, 0), (1, 0, 0)), ((0, 1, 0), (1, 1, 0)), ((0, 0, 1), (1, 0, 1)), ((0, 1, 1), (1, 1, 1)), ((0, 0, 0), (0, 1, 0)), ((1, 0, 0), (1, 1, 0)),
      ((0, 0, 1), (0, 1, 1)), ((1, 0, 1), (1, 1, 1)), ((0, 0, 0), (0, 0, 1)), ((1, 0, 0), (1, 0, 1)), ((0, 1, 0), (0, 1, 1)), ((1, 1, 0), (1, 1, 1))]


def netz(form, v):
    """wie _netz, merkt sich fertige Netze in build/netze (Schlüssel: Werte des Abstandsfelds an 1500 festen Punkten)"""
    import hashlib
    r = np.random.default_rng(1).random((1500, 3)); lo, hi = form.lo, form.hi; k = hashlib.sha1(np.round(np.concatenate([lo, hi, [v], form.f(lo + (hi - lo) * r)]), 7).tobytes()).hexdigest()[:20]; d = os.path.dirname(os.path.abspath(__file__)) + "/build/netze"; p = f"{d}/{k}.npz"
    if os.path.exists(p):
        try: z = np.load(p); return z["V"], z["Q"]
        except Exception: pass
    V, Q = _netz(form, v); os.makedirs(d, exist_ok=True); np.savez(f"{d}/{k}.{os.getpid()}.npz", V=V.astype(np.float32), Q=Q.astype(np.int32)); os.replace(f"{d}/{k}.{os.getpid()}.npz", p); return V, Q


def _netz(form, v):
    """Oberfläche des Abstandsfelds als Vierecksnetz (naive surface nets), v = Rasterweite"""
    lo, hi = form.lo - 2.5 * v, form.hi + 2.5 * v; n = np.ceil((hi - lo) / v).astype(int) + 1
    P = np.stack(np.meshgrid(*[lo[i] + v * np.arange(n[i]) for i in range(3)], indexing="ij"), -1).reshape(-1, 3)
    D = np.concatenate([form.f(q) for q in np.array_split(P, max(1, len(P) // 400000))]).reshape(n); N = D < 0
    s = np.zeros(n - 1, np.int8)
    for i in (0, 1):
        for j in (0, 1):
            for k in (0, 1): s += N[i:n[0] - 1 + i, j:n[1] - 1 + j, k:n[2] - 1 + k]
    akt = (s > 0) & (s < 8); Z = np.argwhere(akt); idx = np.full(akt.shape, -1); idx[akt] = np.arange(len(Z)); pos = np.zeros((len(Z), 3)); cnt = np.zeros(len(Z))
    for a, b in _E:
        a, b = np.array(a), np.array(b); da, db = D[tuple((Z + a).T)], D[tuple((Z + b).T)]; m = (da < 0) != (db < 0); t = da[m] / (da[m] - db[m])
        pos[m] += a + t[:, None] * (b - a); cnt[m] += 1
    V = lo + v * (Z + pos / cnt[:, None]); Q = []
    for ax in range(3):
        o1, o2 = np.eye(3, dtype=int)[(ax + 1) % 3], np.eye(3, dtype=int)[(ax + 2) % 3]; A = np.moveaxis(N, ax, 0); w = np.argwhere(A[:-1] != A[1:]); inv = [0, 0, 0]
        rest = [q for q in range(3) if q != ax]; e = np.zeros_like(w); e[:, ax] = w[:, 0]; e[:, rest[0]] = w[:, 1]; e[:, rest[1]] = w[:, 2]
        g = np.all([(e[:, q] >= 1) & (e[:, q] <= n[q] - 2) for q in rest], axis=0); e = e[g]; innen = N[tuple(e.T)]
        q = np.stack([idx[tuple((e - o1 - o2).T)], idx[tuple((e - o2).T)], idx[tuple(e.T)], idx[tuple((e - o1).T)]], 1); q[~innen] = q[~innen][:, ::-1]; Q.append(q)
    return V, np.concatenate(Q)


def objekt(name, V, Q, mat=None, eltern=None, ort=(0, 0, 0), weich=True):
    me = bpy.data.meshes.new(name); V = np.asarray(V, np.float32); Q = np.asarray(Q, np.int32); m = Q.shape[1]
    me.vertices.add(len(V)); me.vertices.foreach_set("co", V.ravel()); me.loops.add(Q.size); me.loops.foreach_set("vertex_index", Q.ravel())
    me.polygons.add(len(Q)); me.polygons.foreach_set("loop_start", np.arange(0, Q.size, m, dtype=np.int32))
    if weich: me.polygons.foreach_set("use_smooth", np.ones(len(Q), bool))
    me.update(calc_edges=True); o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o)
    if mat: me.materials.append(mat)
    o.location = ort
    if eltern: o.parent = eltern
    return o


def knete(name, form, mat, v=.007, eltern=None, ort=(0, 0, 0)):
    return objekt(name, *netz(form, v), mat, eltern, ort)


# ------------------------------------------------------------------ Materialien
def rgb(h):
    """#rrggbb → linear"""
    h = h.lstrip("#"); c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]; return tuple(x / 12.92 if x <= .04045 else ((x + .055) / 1.055) ** 2.4 for x in c)


_M = {}


def mat(farbe, rau=.62, beule=.16, fein=70., glanz=0., strick=0., leucht=0., klar=0., bild=None, uv=False, wieder=(1, 1), name=None):
    """Knetmaterial: Farbe, Rauheit, Fingerbeulen; strick = Maschen, leucht = Eigenlicht, klar = durchsichtige Folie, bild = Bilddatei"""
    key = (farbe, rau, beule, fein, glanz, strick, leucht, klar, bild, uv, wieder)
    if key in _M: return _M[key]
    m = bpy.data.materials.new(name or f"m_{farbe}_{len(_M)}"); m.use_nodes = True; N, L = m.node_tree.nodes, m.node_tree.links; b = N["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*rgb(farbe), 1); b.inputs["Roughness"].default_value = rau
    if glanz: b.inputs["Coat Weight"].default_value = glanz; b.inputs["Coat Roughness"].default_value = .12
    if leucht: b.inputs["Emission Color"].default_value = (*rgb(farbe), 1); b.inputs["Emission Strength"].default_value = leucht
    if bild:
        t = N.new("ShaderNodeTexImage"); t.image = bpy.data.images.load(bild, check_existing=True); t.extension = "REPEAT"; c = N.new("ShaderNodeTexCoord"); mp = N.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (*wieder, 1)
        L.new(c.outputs["UV"], mp.inputs["Vector"]); L.new(mp.outputs["Vector"], t.inputs["Vector"]); L.new(t.outputs["Color"], b.inputs["Base Color"])
        if leucht: L.new(t.outputs["Color"], b.inputs["Emission Color"])
    if beule or strick:
        c = N.new("ShaderNodeTexCoord"); bp = N.new("ShaderNodeBump")
        if strick:
            w = N.new("ShaderNodeTexWave"); w.bands_direction = "Z"; w.inputs["Scale"].default_value = strick; w.inputs["Distortion"].default_value = 2.2; w.inputs["Detail"].default_value = 1.; w.inputs["Detail Scale"].default_value = 3.
            L.new(c.outputs["Object"], w.inputs["Vector"]); L.new(w.outputs["Fac"], bp.inputs["Height"]); bp.inputs["Strength"].default_value = .55; bp.inputs["Distance"].default_value = .006
        else:
            a = N.new("ShaderNodeTexNoise"); a.inputs["Scale"].default_value = fein; a.inputs["Detail"].default_value = 1.5
            L.new(c.outputs["Object"], a.inputs["Vector"]); L.new(a.outputs["Fac"], bp.inputs["Height"]); bp.inputs["Strength"].default_value = beule; bp.inputs["Distance"].default_value = .01
        L.new(bp.outputs["Normal"], b.inputs["Normal"])
    if klar:
        tr = N.new("ShaderNodeBsdfTransparent"); mx = N.new("ShaderNodeMixShader"); lw = N.new("ShaderNodeLayerWeight"); lw.inputs["Blend"].default_value = klar; ou = N["Material Output"]
        b.inputs["Roughness"].default_value = .12; L.new(lw.outputs["Facing"], mx.inputs["Fac"]); L.new(tr.outputs[0], mx.inputs[1]); L.new(b.outputs[0], mx.inputs[2]); L.new(mx.outputs[0], ou.inputs["Surface"])
    _M[key] = m; return m


def licht_mat(farbe, staerke):
    """reines Leuchtmaterial (Glühbirnen, Heizstäbe, Fenster)"""
    key = ("L", farbe, staerke)
    if key in _M: return _M[key]
    m = bpy.data.materials.new(f"licht_{farbe}_{staerke}"); m.use_nodes = True; N, L = m.node_tree.nodes, m.node_tree.links; e = N.new("ShaderNodeEmission"); e.inputs["Color"].default_value = (*rgb(farbe), 1); e.inputs["Strength"].default_value = staerke
    L.new(e.outputs[0], N["Material Output"].inputs["Surface"]); _M[key] = m; return m


def dunst(farbe, dichte):
    """weiches Rauchwölkchen: in der Mitte am dichtesten, am Rand durchsichtig"""
    key = ("D", farbe, dichte)
    if key in _M: return _M[key]
    m = bpy.data.materials.new(f"dunst_{farbe}"); m.use_nodes = True; N, L = m.node_tree.nodes, m.node_tree.links; lw = N.new("ShaderNodeLayerWeight"); lw.inputs["Blend"].default_value = .5; i = N.new("ShaderNodeMath"); i.operation = "SUBTRACT"; i.inputs[0].default_value = 1.; L.new(lw.outputs["Facing"], i.inputs[1]); q = N.new("ShaderNodeMath"); q.operation = "POWER"; q.inputs[1].default_value = 2.2; L.new(i.outputs[0], q.inputs[0]); k = N.new("ShaderNodeMath"); k.operation = "MULTIPLY"; k.inputs[1].default_value = dichte; L.new(q.outputs[0], k.inputs[0])
    tr = N.new("ShaderNodeBsdfTransparent"); em = N.new("ShaderNodeEmission"); em.inputs["Color"].default_value = (*rgb(farbe), 1); em.inputs["Strength"].default_value = .55; mx = N.new("ShaderNodeMixShader"); L.new(k.outputs[0], mx.inputs["Fac"]); L.new(tr.outputs[0], mx.inputs[1]); L.new(em.outputs[0], mx.inputs[2]); L.new(mx.outputs[0], N["Material Output"].inputs["Surface"]); _M[key] = m; return m


# ------------------------------------------------------------------ Grundkörper
def leer(name, ort=(0, 0, 0), eltern=None, rot=(0, 0, 0)):
    o = bpy.data.objects.new(name, None); bpy.context.scene.collection.objects.link(o); o.location = ort; o.rotation_euler = [math.radians(a) for a in rot]; o.parent = eltern; return o


def _fertig(o, m, eltern, ort, rot):
    o.location = ort; o.rotation_euler = [math.radians(a) for a in rot]
    if m: o.data.materials.append(m)
    if eltern: o.parent = eltern
    bpy.context.scene.collection.objects.link(o); return o


def kasten(name, mass, m, ort=(0, 0, 0), rund=.012, eltern=None, rot=(0, 0, 0), seg=3, uv=False):
    """Quader mit runden Kanten (volle Maße)"""
    import bmesh
    b = bmesh.new(); bmesh.ops.create_cube(b, size=1., calc_uvs=True); bmesh.ops.scale(b, vec=mass, verts=b.verts)
    r = min(rund, min(mass) * .49)
    if r > 0: bmesh.ops.bevel(b, geom=b.edges[:], offset=r, segments=seg, profile=.5, affect="EDGES", clamp_overlap=True)
    me = bpy.data.meshes.new(name); b.to_mesh(me); b.free()
    for p in me.polygons: p.use_smooth = r > 0
    o = bpy.data.objects.new(name, me)
    if r > 0: me.shade_smooth_by_angle(angle=math.radians(40)) if hasattr(me, "shade_smooth_by_angle") else None
    if uv:                                                                       # planare Koordinaten je Seite in Metern
        u = me.uv_layers.active or me.uv_layers.new()
        for p in me.polygons:
            n = p.normal; ax = max(range(3), key=lambda i: abs(n[i])); i, j = [(1, 2), (0, 2), (0, 1)][ax]
            for li in p.loop_indices:
                c = me.vertices[me.loops[li].vertex_index].co; u.data[li].uv = (c[i] + mass[i] / 2, c[j] + mass[j] / 2)
    return _fertig(o, m, eltern, ort, rot)


def dreh(name, profil, m, ort=(0, 0, 0), eltern=None, rot=(0, 0, 0), n=40, zu=True):
    """Drehkörper um z: profil = [(radius, z), …]"""
    P = np.array(profil, float); w = np.arange(n) * 2 * np.pi / n; k = len(P)
    V = np.stack([np.outer(P[:, 0], np.cos(w)), np.outer(P[:, 0], np.sin(w)), np.repeat(P[:, 1:2], n, 1)], -1).reshape(-1, 3)
    i, j = np.meshgrid(np.arange(k - 1), np.arange(n), indexing="ij"); a = (i * n + j).ravel(); b = (i * n + (j + 1) % n).ravel()
    o = objekt(name, V, np.stack([a, b, b + n, a + n], 1), m, eltern, ort); o.rotation_euler = [math.radians(x) for x in rot]
    if zu:
        import bmesh
        b2 = bmesh.new(); b2.from_mesh(o.data); bmesh.ops.remove_doubles(b2, verts=b2.verts, dist=1e-6); bmesh.ops.holes_fill(b2, edges=[e for e in b2.edges if e.is_boundary]); bmesh.ops.recalc_face_normals(b2, faces=b2.faces); b2.to_mesh(o.data); b2.free()
    if hasattr(o.data, "shade_smooth_by_angle"): o.data.shade_smooth_by_angle(angle=math.radians(45))
    return o


def zyl(name, r, h, m, ort=(0, 0, 0), eltern=None, rot=(0, 0, 0), rund=.006, n=36, r2=None):
    """Zylinder mit gerundeter Kante, steht auf z=0"""
    r2 = r if r2 is None else r2; q = min(rund, r * .45, h * .45); w = np.linspace(0, np.pi / 2, 4)
    P = [(0, 0)] + [(r - q + q * math.sin(a), q - q * math.cos(a)) for a in w] + [(r2 - q + q * math.cos(a), h - q + q * math.sin(a)) for a in w] + [(0, h)]
    return dreh(name, P, m, ort, eltern, rot, n, zu=False)


def kugel(name, r, m, ort=(0, 0, 0), eltern=None, n=32, mass=(1, 1, 1), rot=(0, 0, 0)):
    w = np.linspace(0, np.pi, n // 2 + 1); return _skal(dreh(name, [(max(0., r * math.sin(a)), -r * math.cos(a)) for a in w], m, ort, eltern, rot, n, zu=False), mass)


def _skal(o, s): o.scale = s; return o


def rohr_netz(P, R, n=14, zu=True):
    """Schlauch entlang der Punkte P mit Radien R (gleichbleibende Netzform, kann je Bild neu gesetzt werden)"""
    P = np.asarray(P, float); k = len(P); R = np.broadcast_to(np.asarray(R, float), k); T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True) + 1e-12
    u = np.cross(T[0], [0, 0, 1.]); u = np.cross(T[0], [0, 1., 0]) if np.linalg.norm(u) < 1e-3 else u; u /= np.linalg.norm(u); V = []; w = np.arange(n) * 2 * np.pi / n
    for i in range(k):
        u = u - T[i] * (u @ T[i]); u /= np.linalg.norm(u) + 1e-12; b = np.cross(T[i], u); V.append(P[i] + R[i] * (np.outer(np.cos(w), u) + np.outer(np.sin(w), b)))
    V = np.concatenate(V); i, j = np.meshgrid(np.arange(k - 1), np.arange(n), indexing="ij"); a = (i * n + j).ravel(); c = (i * n + (j + 1) % n).ravel(); Q = np.stack([a, c, c + n, a + n], 1)
    if zu:                                                                       # runde Enden: je ein Mittelpunkt, als entartete Vierecke
        V = np.concatenate([V, [P[0] - T[0] * R[0] * .6], [P[-1] + T[-1] * R[-1] * .6]]); j = np.arange(n); e = (k - 1) * n; c0, c1 = np.full(n, k * n), np.full(n, k * n + 1)
        Q = np.concatenate([Q, np.stack([(j + 1) % n, j, c0, c0], 1), np.stack([e + j, e + (j + 1) % n, c1, c1], 1)])
    return V, Q


def rohr(name, P, R, m, eltern=None, n=14):
    V, Q = rohr_netz(P, R, n); me = bpy.data.meshes.new(name); me.from_pydata(V.tolist(), [], [tuple(dict.fromkeys(q)) for q in Q.tolist()]); me.polygons.foreach_set("use_smooth", np.ones(len(me.polygons), bool)); me.update()
    o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); me.materials.append(m)
    if eltern: o.parent = eltern
    return o


def rohr_neu(o, P, R, n=14):
    V, _ = rohr_netz(P, R, n); o.data.vertices.foreach_set("co", np.asarray(V, np.float32).ravel()); o.data.update()


def bogen(a, m, b, n=14):
    """weiche Kurve a → b, die auf m zuläuft"""
    t = np.linspace(0, 1, n)[:, None]; a, m, b = (np.asarray(x, float) for x in (a, m, b)); return (1 - t) ** 2 * a + 2 * t * (1 - t) * m + t ** 2 * b


def schrift(name, text, m, hoehe, ort=(0, 0, 0), rot=(90, 0, 0), eltern=None, tief=.004, datei=None, mitte=True, breit=None, weit=1.):
    c = bpy.data.curves.new(name, "FONT"); c.space_character = weit; c.body = text; c.size = hoehe; c.extrude = tief; c.bevel_depth = tief * .25; c.bevel_resolution = 1; c.resolution_u = 4
    if datei: c.font = SCHRIFT.setdefault(datei, bpy.data.fonts.load(datei, check_existing=True))
    if mitte: c.align_x = "CENTER"; c.align_y = "CENTER"
    o = bpy.data.objects.new(name, c); bpy.context.scene.collection.objects.link(o); o.location = ort; o.rotation_euler = [math.radians(a) for a in rot]; c.materials.append(m)
    if eltern: o.parent = eltern
    if breit:                                                                    # auf Höchstbreite stauchen
        bpy.context.view_layer.update(); w = o.dimensions.x
        if w > breit: o.scale = (breit / w,) * 3
    return o


# ------------------------------------------------------------------ Licht, Kamera, Rendern
def lampe(name, art, ort, watt, farbe="#ffffff", groesse=.5, ziel=None, eltern=None, winkel=60, weich=.5):
    d = bpy.data.lights.new(name, art); d.energy = watt; d.color = rgb(farbe)
    if art == "AREA": d.size = groesse
    if art == "POINT": d.shadow_soft_size = groesse
    if art == "SPOT": d.spot_size = math.radians(winkel); d.spot_blend = weich; d.shadow_soft_size = groesse
    if art == "SUN": d.angle = math.radians(groesse)
    o = bpy.data.objects.new(name, d); bpy.context.scene.collection.objects.link(o); o.location = ort
    if ziel is not None: o.rotation_euler = (Vector(ziel) - Vector(ort)).to_track_quat("-Z", "Y").to_euler()
    if eltern: o.parent = eltern
    return o


def welt(farbe, staerke):
    s = bpy.context.scene; s.world = s.world or bpy.data.worlds.new("Welt"); s.world.use_nodes = True; b = s.world.node_tree.nodes["Background"]; b.inputs[0].default_value = (*rgb(farbe), 1); b.inputs[1].default_value = staerke


def kamera(ort, ziel, mm=35., dreh_grad=0., blende=None, scharf=None):
    s = bpy.context.scene; c = s.camera
    if c is None: c = bpy.data.objects.new("Kamera", bpy.data.cameras.new("Kamera")); s.collection.objects.link(c); s.camera = c; c.data.sensor_fit = "VERTICAL"; c.data.sensor_height = 36; c.data.clip_start = .02
    q = (Vector(ziel) - Vector(ort)).to_track_quat("-Z", "Y"); c.matrix_world = Matrix.Translation(ort) @ q.to_matrix().to_4x4() @ Matrix.Rotation(math.radians(dreh_grad), 4, "Z"); c.data.lens = mm
    c.data.dof.use_dof = blende is not None
    if blende is not None: c.data.dof.aperture_fstop = blende; c.data.dof.focus_distance = (Vector(scharf if scharf is not None else ziel) - Vector(ort)).length
    return c


def einrichten(breite=720, proben=12, faeden=4, ansicht="AgX"):
    s = bpy.context.scene; r = s.render; r.engine = "CYCLES"; c = s.cycles; c.samples = proben; c.use_adaptive_sampling = True; c.adaptive_threshold = .06; c.use_denoising = True; c.denoiser = "OPENIMAGEDENOISE"
    c.denoising_quality = "BALANCED"; c.denoising_input_passes = "RGB_ALBEDO_NORMAL"; c.denoising_prefilter = "FAST"; c.max_bounces = 4; c.diffuse_bounces = 2; c.glossy_bounces = 2; c.transparent_max_bounces = 8; c.transmission_bounces = 2
    c.caustics_reflective = c.caustics_refractive = False; c.light_sampling_threshold = .02; c.use_light_tree = False; c.use_fast_gi = True; c.sample_clamp_indirect = 4.
    s.world = s.world or bpy.data.worlds.new("Welt"); s.world.light_settings.ao_factor = 1.; s.world.light_settings.distance = 1.2
    r.resolution_x = breite; r.resolution_y = round(breite * 16 / 9); r.resolution_percentage = 100; r.use_persistent_data = True; r.threads_mode = "FIXED"; r.threads = faeden
    r.image_settings.file_format = "JPEG"; r.image_settings.quality = 95; s.view_settings.view_transform = ansicht; s.view_settings.look = "AgX - Medium High Contrast" if ansicht == "AgX" else "None"


def leeren():
    bpy.ops.wm.read_factory_settings(use_empty=True); _M.clear(); SCHRIFT.clear()


def bild(datei):
    bpy.context.scene.render.filepath = datei; bpy.ops.render.render(write_still=True)
