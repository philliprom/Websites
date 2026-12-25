"""Bauteile für Fall 05 (Blender 5.3, Cycles auf der CPU): viele Quader, Stäbe, Kugeln auf einmal, Schnee, Bäume, Autos, Schilder, Stoffe.

Jede Szene kennt zwei Zustände: Strom an und Strom aus. Alles, was am Netz hängt, meldet sich mit schalte() an.
"""
import math
import os

import bpy
import numpy as np
from mathutils import Vector

import bau as B
from bau import Knoten, mat, netz

HERE = os.path.dirname(os.path.abspath(__file__))
SCHRIFT = os.path.join(HERE, "..", "assets", "fonts", "Anton-Regular.ttf")
STROM = []                                                       # [(setzen(wert), an, aus)]


def schalte(ziel, an, aus=0.0):
    """ziel = Knoteneingang oder Lichtobjekt; an/aus = Wert mit und ohne Strom."""
    if hasattr(ziel, "data") and hasattr(ziel.data, "energy"):
        STROM.append((lambda w, d=ziel.data: setattr(d, "energy", w), an, aus))
    else:
        STROM.append((lambda w, e=ziel: setattr(e, "default_value", w), an, aus))
    STROM[-1][0](an)
    return ziel


def zustand(an):
    for f, a, b in STROM:
        f(a if an else b)


# ------------------------------------------------------------------ Knoten
def attr(k, name, vektor=False):
    a = k.n.new("ShaderNodeAttribute")
    a.attribute_name = name
    if not vektor:
        return a.outputs["Fac"]
    s = k.n.new("ShaderNodeSeparateXYZ")
    k.l.new(a.outputs["Vector"], s.inputs["Vector"])
    return s.outputs["X"], s.outputs["Y"], s.outputs["Z"]


def zufall(k, x, y):
    c = k.n.new("ShaderNodeCombineXYZ")
    for i, v in enumerate((x, y)):
        k.l.new(v, c.inputs[i])
    w = k.n.new("ShaderNodeTexWhiteNoise")
    w.noise_dimensions = "2D"
    k.l.new(c.outputs[0], w.inputs["Vector"])
    return w.outputs["Value"]


def wert(k, x=1.0):
    v = k.n.new("ShaderNodeValue")
    v.outputs[0].default_value = x
    return v.outputs[0]


def leucht(name, staerke, aus=0.0, h=1.0, am_netz=True):
    m = mat(name, h, .5, leuchten=staerke)
    if am_netz:
        schalte(m.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"], staerke, aus)
    return m


def schnee(name="schnee", hell=.80, skala=1.0, beule=.35):
    k = Knoten(name, .3)
    n1, n2 = k.rauschen(1.6 * skala, 8, lokal=False), k.rauschen(22 * skala, 5, lokal=False)
    h = k.re("MULTIPLY", k.bereich(n1, .3, .7, .82, 1.06), hell)
    k.l.new(k.grau(h), k.b.inputs["Base Color"])
    k.setze("Roughness", .62)
    k.beule(k.re("ADD", n1, k.re("MULTIPLY", n2, .22)), beule, .06)
    return k.m


def putz(name="putz", hell=.42, streck=1.0, fleck=.35, lokal=False, beule=.25):
    """Putz oder Beton mit Flecken und Körnung; das Attribut „hell“ macht jeden Quader etwas anders."""
    k = Knoten(name, .3)
    n1, n2 = k.rauschen(.55 * streck, 9, lokal=lokal), k.rauschen(26 * streck, 5, lokal=lokal)
    h = k.re("MULTIPLY", k.bereich(n1, .32, .68, 1 - fleck, 1 + fleck * .4), k.bereich(n2, .3, .7, .92, 1.08))
    a = attr(k, "hell")
    h = k.re("MULTIPLY", k.re("MULTIPLY", h, k.re("ADD", .72, k.re("MULTIPLY", a, .56))), hell)
    k.l.new(k.grau(h), k.b.inputs["Base Color"])
    k.setze("Roughness", .82)
    k.beule(k.re("ADD", n2, k.re("MULTIPLY", n1, .6)), beule, .012)
    return k.m


def stoff(name, hell=.4, web=220, rauh=.9):
    """Gewebe mit Faden-Muster und weichen Flecken."""
    k = Knoten(name, .15)
    x, y, z = k.xyz(False)
    f = k.re("ADD", k.re("SINE", k.re("MULTIPLY", k.re("ADD", x, k.re("MULTIPLY", z, .7)), web)), k.re("SINE", k.re("MULTIPLY", y, web)))
    n = k.bereich(k.rauschen(2.2, 6, lokal=False), .3, .7, .72, 1.12)
    h = k.re("MULTIPLY", k.re("MULTIPLY", n, k.bereich(f, -2, 2, .80, 1.10)), k.re("MULTIPLY", hell, k.re("ADD", .75, k.re("MULTIPLY", attr(k, "hell"), .5))))
    k.l.new(k.grau(h), k.b.inputs["Base Color"])
    k.setze("Roughness", rauh)
    k.b.inputs["Sheen Weight"].default_value = .35
    k.beule(f, .25, .002)
    return k.m


def holz(name="holz", hell=.22, streck=(1, 9, 9)):
    k = Knoten(name, .4)
    n = k.rauschen(2.2, 9, streck)
    r = k.re("SINE", k.re("MULTIPLY", n, 46))
    h = k.re("MULTIPLY", k.re("MULTIPLY", k.bereich(r, -1, 1, .72, 1.12), k.bereich(k.rauschen(.9, 6), .3, .7, .75, 1.1)), hell)
    k.l.new(k.grau(h), k.b.inputs["Base Color"])
    k.setze("Roughness", .48)
    k.beule(r, .10, .002)
    return k.m


# ------------------------------------------------------------------ viele Teile in einem Netz
_W = np.array([(x, y, z) for z in (-.5, .5) for x, y in ((-.5, -.5), (.5, -.5), (.5, .5), (-.5, .5))])
_WF = np.array([(3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)])


def masse(name, v, f, material, glatt=False, attribute=None, winkel=None):
    """Netz aus Feldern (n,3) und (m,k) in einem Rutsch; attribute = {name: (n,) oder (n,3)}."""
    v, f = np.asarray(v, np.float32), np.asarray(f, np.int32)
    me = bpy.data.meshes.new(name)
    me.vertices.add(len(v)); me.vertices.foreach_set("co", v.ravel())
    me.loops.add(f.size); me.loops.foreach_set("vertex_index", f.ravel())
    me.polygons.add(len(f)); me.polygons.foreach_set("loop_start", np.arange(0, f.size, f.shape[1], dtype=np.int32))
    for m in material if isinstance(material, (list, tuple)) else [material]:
        me.materials.append(m)
    for k, a in (attribute or {}).items():
        a = np.asarray(a, np.float32)
        d = me.attributes.new(k, "FLOAT" if a.ndim == 1 else "FLOAT_VECTOR", "POINT")
        d.data.foreach_set("value" if a.ndim == 1 else "vector", a.ravel())
    if glatt:
        me.polygons.foreach_set("use_smooth", np.ones(len(f), bool))
    me.update(calc_edges=True)
    me.validate()
    o = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(o)
    if winkel:
        with bpy.context.temp_override(object=o, active_object=o, selected_editable_objects=[o], selected_objects=[o]):
            bpy.ops.object.shade_smooth_by_angle(angle=math.radians(winkel))
    return o


def K_(cx, cy, cz, sx, sy, sz, w=0.0):
    """Quaderliste: Mitte, Größe, Drehung um z -> (n,7)."""
    return np.stack(np.broadcast_arrays(*[np.asarray(q, float) for q in (cx, cy, cz, sx, sy, sz, w)]), -1).reshape(-1, 7)


def kisten(name, L, material, hell=None, fase=0.0, seed=0):
    """Viele Quader in einem Netz. L = Liste von K_-Feldern; hell je Quader (sonst Zufall). Attribute: hell, lok (Lage im Quader −.5….5), mass (Größe)."""
    L = np.concatenate(L) if isinstance(L, (list, tuple)) else L
    n = len(L)
    if hell is None:
        hell = np.random.default_rng(seed + n).random(n)
    p = _W[None] * L[:, None, 3:6]
    c, s = np.cos(L[:, 6])[:, None], np.sin(L[:, 6])[:, None]
    v = np.stack([p[..., 0] * c - p[..., 1] * s + L[:, None, 0], p[..., 0] * s + p[..., 1] * c + L[:, None, 1], p[..., 2] + L[:, None, 2]], -1)
    f = _WF[None] + (np.arange(n) * 8)[:, None, None]
    o = masse(name, v.reshape(-1, 3), f.reshape(-1, 4), material,
              attribute=dict(hell=np.repeat(hell, 8), lok=np.tile(_W, (n, 1)), mass=np.repeat(L[:, 3:6], 8, 0)))
    if fase:
        m = o.modifiers.new("fase", "BEVEL")
        m.width, m.segments, m.limit_method = fase, 2, "ANGLE"
    return o


def staebe(name, P0, P1, r, material, k=8, r1=None, glatt=True):
    """Viele runde Stäbe zwischen Punktpaaren."""
    P0, P1 = np.asarray(P0, float).reshape(-1, 3), np.asarray(P1, float).reshape(-1, 3)
    n = len(P0)
    r = np.broadcast_to(np.asarray(r, float), n)
    r1 = r if r1 is None else np.broadcast_to(np.asarray(r1, float), n)
    d = P1 - P0
    d /= np.maximum(np.linalg.norm(d, axis=1), 1e-9)[:, None]
    h = np.where(np.abs(d[:, 2:3]) < .9, np.array([[0, 0, 1.0]]), np.array([[1.0, 0, 0]]))
    u = np.cross(d, h); u /= np.linalg.norm(u, axis=1)[:, None]
    w = np.cross(d, u)
    a = np.linspace(0, 2 * np.pi, k, endpoint=False)
    kr = u[:, None] * np.cos(a)[None, :, None] + w[:, None] * np.sin(a)[None, :, None]
    v = np.concatenate([P0[:, None] + kr * r[:, None, None], P1[:, None] + kr * r1[:, None, None]], 1).reshape(-1, 3)
    i = np.arange(k)
    f = np.stack([i, (i + 1) % k, (i + 1) % k + k, i + k], -1)
    f = (f[None] + (np.arange(n) * 2 * k)[:, None, None]).reshape(-1, 4)
    return masse(name, v, f, material, glatt, dict(hell=np.repeat(np.random.default_rng(n).random(n), 2 * k)))


def kugeln(name, C, r, material, hell=None, stufen=(12, 7)):
    C = np.asarray(C, float).reshape(-1, 3)
    n, (a_, b_) = len(C), stufen
    r = np.broadcast_to(np.asarray(r, float), n)
    a, b = np.meshgrid(np.linspace(0, 2 * np.pi, a_, endpoint=False), np.linspace(.02, np.pi - .02, b_))
    q = np.stack([np.sin(b) * np.cos(a), np.sin(b) * np.sin(a), np.cos(b)], -1).reshape(-1, 3)
    v = (C[:, None] + q[None] * r[:, None, None]).reshape(-1, 3)
    i = np.arange(a_ * b_).reshape(b_, a_)
    f = np.stack([i[:-1], i[1:], np.roll(i, -1, 1)[1:], np.roll(i, -1, 1)[:-1]], -1).reshape(-1, 4)
    f = (f[None] + (np.arange(n) * len(q))[:, None, None]).reshape(-1, 4)
    return masse(name, v, f, material, True, dict(hell=np.repeat(np.random.default_rng(n).random(n) if hell is None else hell, len(q))))


def kurve(P, n=60):
    """Weiche Kurve durch die Punkte (Catmull-Rom)."""
    P = np.asarray(P, float)
    Q = np.vstack([2 * P[0] - P[1], P, 2 * P[-1] - P[-2]])
    out = []
    for t in np.linspace(0, len(P) - 1 - 1e-9, n):
        i, u = int(t), t % 1
        a, b, c, d = Q[i:i + 4]
        out.append(.5 * (2 * b + (c - a) * u + (2 * a - 5 * b + 4 * c - d) * u ** 2 + (3 * b - a - 3 * c + d) * u ** 3))
    return np.array(out)


def schlauch(name, P, r, material, n=60, k=14, zu=True):
    """Kabel oder Rohr entlang einer Kurve."""
    C = kurve(P, n) if len(P) > 2 else np.linspace(P[0], P[-1], n)
    T = np.gradient(C, axis=0); T /= np.linalg.norm(T, axis=1)[:, None]
    u = np.cross(T[0], (0, 0, 1.0) if abs(T[0][2]) < .9 else (1.0, 0, 0)); u /= np.linalg.norm(u)
    a, R_ = np.linspace(0, 2 * np.pi, k, endpoint=False), []
    rr = np.broadcast_to(np.asarray(r, float), n)
    for c, t, q in zip(C, T, rr):
        u = u - t * (u @ t); u /= np.linalg.norm(u)
        w = np.cross(t, u)
        R_.append(c + q * (np.cos(a)[:, None] * u + np.sin(a)[:, None] * w))
    return B.ringe(name, R_, material, (zu, zu), True, None, 50)


def tuch(name, X, Y, Z, material, hell=.5):
    """Fläche aus einem Raster (Decken, Schneehauben, Gelände)."""
    h, b = X.shape
    i = np.arange(h * b).reshape(h, b)
    f = np.stack([i[:-1, :-1], i[:-1, 1:], i[1:, 1:], i[1:, :-1]], -1).reshape(-1, 4)
    v = np.stack([X, Y, Z], -1).reshape(-1, 3)
    return masse(name, v, f, material, True, dict(hell=np.full(len(v), hell)))


def rausch2(h, b, zelle, seed=0, okt=4):
    """Wolkiges Rauschen 0…1 (für Gelände, Falten)."""
    r, out, amp = np.random.default_rng(seed), np.zeros((h, b)), 1.0
    from scipy.ndimage import zoom
    for k in range(okt):
        nh, nb = max(2, int(h / zelle * 2 ** k)) + 2, max(2, int(b / zelle * 2 ** k)) + 2
        q = zoom(r.random((nh, nb)), (h / (nh - 1.0) + .02, b / (nb - 1.0) + .02), order=3)[:h, :b]
        out += amp * q; amp *= .5
    return (out - out.min()) / np.ptp(out)


def haube(x0, x1, y0, y1, z, h, material, seed=0, n=26, w=0.0, um=None):
    """Schneehaube auf einer waagerechten Fläche: runde Ränder, leicht wellig."""
    u, v = np.meshgrid(np.linspace(-1, 1, n), np.linspace(-1, 1, n))
    rand = (1 - np.abs(u) ** 5) * (1 - np.abs(v) ** 5)
    Z = z + h * np.clip(rand, 0, 1) ** .45 * (.78 + .40 * rausch2(n, n, 11, seed))
    X, Y = (x0 + x1) / 2 + u * (x1 - x0) / 2, (y0 + y1) / 2 + v * (y1 - y0) / 2
    if w:
        cx, cy = um or ((x0 + x1) / 2, (y0 + y1) / 2)
        c, s = math.cos(w), math.sin(w)
        X, Y = cx + (X - cx) * c - (Y - cy) * s, cy + (X - cx) * s + (Y - cy) * c
    return tuch("haube", X, Y, Z, material)


# ------------------------------------------------------------------ Schilder, Bilder, Schrift
def bildmat(name, pfad, leuchten=0.0, rauh=.6, aus=0.0, am_netz=True, spiegel=.3):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    n, l = m.node_tree.nodes, m.node_tree.links
    b = n["Principled BSDF"]
    t = n.new("ShaderNodeTexImage")
    t.image = bpy.data.images.load(pfad, check_existing=True)
    l.new(t.outputs["Color"], b.inputs["Base Color"])
    b.inputs["Roughness"].default_value, b.inputs["Specular IOR Level"].default_value = rauh, spiegel
    if leuchten:
        l.new(t.outputs["Color"], b.inputs["Emission Color"])
        b.inputs["Emission Strength"].default_value = leuchten
        if am_netz:
            schalte(b.inputs["Emission Strength"], leuchten, aus)
    return m


def tafel(name, ecken, material, n=1, woelb=None):
    """Bildfläche: ecken = links unten, rechts unten, rechts oben, links oben; woelb(u, v) -> Verschiebung (für Plakate auf Säulen)."""
    e = np.asarray(ecken, float)
    u, v = np.meshgrid(np.linspace(0, 1, n + 1), np.linspace(0, 1, n + 1))
    p = (1 - v)[..., None] * ((1 - u)[..., None] * e[0] + u[..., None] * e[1]) + v[..., None] * ((1 - u)[..., None] * e[3] + u[..., None] * e[2])
    if woelb:
        p = woelb(u, v, p)
    i = np.arange((n + 1) ** 2).reshape(n + 1, n + 1)
    f = np.stack([i[:-1, :-1], i[:-1, 1:], i[1:, 1:], i[1:, :-1]], -1).reshape(-1, 4)
    o = netz(name, p.reshape(-1, 3), f, material, n > 1)
    uv = o.data.uv_layers.new(name="uv")
    q = np.stack([u, v], -1).reshape(-1, 2)[f.reshape(-1)]
    uv.data.foreach_set("uv", q.astype(np.float32).ravel())
    return o


def schrift(t, ort, gr, material, dreh=(90, 0, 0), dick=.02, mitte=True):
    """Buchstaben als Körper; dreh in Grad, (90,0,0) = aufrecht, Blick von −y."""
    c = bpy.data.curves.new("schrift", "FONT")
    c.body, c.size, c.extrude = t, gr, dick
    c.font = bpy.data.fonts.load(SCHRIFT, check_existing=True)
    c.align_x = "CENTER" if mitte else "LEFT"
    o = bpy.data.objects.new("schrift", c)
    bpy.context.scene.collection.objects.link(o)
    bpy.context.view_layer.update()
    me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    bpy.data.objects.remove(o)
    me.materials.clear(); me.materials.append(material)
    q = bpy.data.objects.new("schrift", me)
    q.location, q.rotation_euler = ort, [math.radians(w) for w in dreh]
    bpy.context.scene.collection.objects.link(q)
    return q


# ------------------------------------------------------------------ Natur und Straße
def baum_vorlage(seed=0, h=8.0, tiefe_=6, winterlich=True):
    """Kahler Baum als Astliste: (P0, P1, r0, r1)."""
    r, out = np.random.default_rng(seed), []

    def ast(p, d, l, q, k):
        e = p + d * l
        out.append((p, e, q, q * .72))
        if k == 0:
            return
        for _ in range(2 if k > 1 else 3):
            n = r.normal(0, 1, 3); n -= d * (n @ d); n /= np.linalg.norm(n)
            w = r.uniform(.28, .78)
            d2 = d * math.cos(w) + n * math.sin(w) + np.array([0, 0, .10]); d2 /= np.linalg.norm(d2)
            ast(e, d2, l * r.uniform(.62, .86), q * .66, k - 1)
    ast(np.zeros(3), np.array([0, 0, 1.0]), h * .26, h * .021, tiefe_)
    return out


_BAUM = {}


def baum(x, y, h=8.0, seed=0, z=0.0, m=None, ms=None):
    """Kahler Baum mit Schnee auf den Ästen (gleiche Vorlagen werden wiederverwendet)."""
    s = seed % 4
    szene = bpy.context.scene.as_pointer()
    if (szene, s) not in _BAUM:
        A = baum_vorlage(s, 8.0)
        P0, P1, r0, r1 = (np.array([a[k] for a in A]) for k in range(4))
        o = staebe("baum", P0, P1, r0, m or mat("rinde", .035, .9), 6, r1)
        lage = np.abs((P1 - P0)[:, 2]) / np.linalg.norm(P1 - P0, axis=1)
        q = (lage < .80) & (r0 > .008)
        v = np.array([0, 0, 1.0])
        w = staebe("baumschnee", P0[q] + v * r0[q][:, None] * .8, P1[q] + v * r1[q][:, None] * .8, r0[q] * .85 + .006, ms or schnee("baumschnee", .78), 5, r1[q] * .85 + .006)
        _BAUM[(szene, s)] = (o.data, w.data)
        bpy.data.objects.remove(o); bpy.data.objects.remove(w)
    for d in _BAUM[(szene, s)]:
        o = bpy.data.objects.new("baum", d)
        o.location, o.scale, o.rotation_euler = (x, y, z), (h / 8,) * 3, (0, 0, seed * 1.7)
        bpy.context.scene.collection.objects.link(o)


def auto(x, y, kurs=0.0, seed=0, licht=0.0, haube_=.16, hell=None, kombi=False):
    """Pkw ohne Marke: Karosserie aus dem Seitenprofil, Scheiben, Räder, Lampen, Schneehaube. kurs in Grad, 0 = Front nach +y."""
    r = np.random.default_rng(seed)
    e = bpy.data.objects.new("auto", None)
    bpy.context.scene.collection.objects.link(e)
    lack = B.mat(f"lack{seed}", hell if hell is not None else r.choice([.03, .06, .12, .30, .55]), .22, .25, spiegel=.6)
    glas = bpy.data.materials.get("autoglas") or B.mat("autoglas", .012, .06, spiegel=.9)
    # Seitenprofil (y nach vorn, z hoch): unten herum und Dachlinie
    un = np.array([(-2.12, .34), (-2.16, .62), (-2.10, .90), (-1.95, .98), (1.05, .96), (1.95, .80), (2.16, .62), (2.14, .34)])
    da = np.array([(-1.92, .97), (-1.62 if not kombi else -1.88, 1.42), (-.75, 1.47), (.18, 1.43), (.98, .97)])

    def huelle(name, q, b0, b1, m, z0=None):
        n = len(q)
        v = [(s * (b0 if z < .97 else b0 + (b1 - b0) * min(1, (z - .97) / .46)), a, z) for s in (-1, 1) for a, z in q]
        f = [tuple(range(n))[::-1], tuple(range(n, 2 * n))] + [(i, (i + 1) % n, (i + 1) % n + n, i + n) for i in range(n)]
        o = netz(name, v, f, m, eltern=e)
        m_ = o.modifiers.new("fase", "BEVEL"); m_.width, m_.segments, m_.limit_method = .05, 3, "ANGLE"
        return o
    huelle("rumpf", un, .86, .86, lack)
    huelle("kabine", da, .82, .62, glas)
    dach = np.array([(-1.60 if not kombi else -1.86, 1.415), (-.75, 1.475), (.18, 1.435), (.20, 1.40), (-.75, 1.44), (-1.58 if not kombi else -1.84, 1.38)])
    huelle("dach", dach, .66, .645, lack)
    for s in (-1, 1):                                           # Säulen
        for (a0, z0), (a1, z1) in (((-1.92, .97), (-1.60, 1.42)), ((-.55, .97), (-.55, 1.45)), ((.98, .97), (.18, 1.43))):
            o = staebe("saeule", [(s * .825, a0, z0)], [(s * .635, a1, z1)], .035, lack, 6); o.parent = e
        for a in (-1.36, 1.34):
            rad = B.rad(0, 0, 0, .33, .22, e) if False else None
            gu = bpy.data.materials.get("gummi") or B.mat("gummi", .018, .8)
            fe = bpy.data.materials.get("felge") or B.mat("felge", .40, .4, .7)
            o = staebe("reifen", [(s * .70, a, .33)], [(s * .89, a, .33)], .33, gu, 26); o.parent = e
            w = np.linspace(0, 2 * np.pi, 26, endpoint=False)
            o = netz("felge", [(s * .892, a + .21 * math.cos(q), .33 + .21 * math.sin(q)) for q in w], [tuple(range(26))[::s]], fe, eltern=e)
            o = netz("wange", [(s * .890, a + .33 * math.cos(q), .33 + .33 * math.sin(q)) for q in w], [tuple(range(26))[::s]], gu, eltern=e)
    lv = B.mat(f"licht_v{seed}", .8, .1, leuchten=licht * 60) if licht else (bpy.data.materials.get("scheinw") or B.mat("scheinw", .55, .08))
    lh = B.mat(f"licht_h{seed}", .5, .2, leuchten=licht * 12) if licht else (bpy.data.materials.get("ruecklicht") or B.mat("ruecklicht", .12, .2))
    for s in (-1, 1):
        o = kisten("lampe_v", K_(s * .62, 2.06, .68, .34, .16, .14), lv); o.parent = e
        o = kisten("lampe_h", K_(s * .66, -2.12, .78, .30, .10, .16), lh); o.parent = e
        o = kisten("spiegel", K_(s * .96, .72, 1.02, .16, .10, .12), lack, fase=.03); o.parent = e
    o = kisten("stossfaenger", np.r_[K_(0, 2.13, .46, 1.62, .10, .18), K_(0, -2.13, .48, 1.62, .10, .20)], B.mat("plastik", .03, .6), fase=.03); o.parent = e
    if haube_:
        ms = bpy.data.materials.get("schnee") or schnee()
        for x0, x1, y0, y1, z in ((-.63, .63, -1.66, .22, 1.43), (-.80, .80, 1.02, 2.02, .82), (-.74, .74, -2.08, -1.86, .95)):
            o = haube(x0, x1, y0, y1, z, haube_ * (1 if z > 1 else .8), ms, seed); o.parent = e
    e.location, e.rotation_euler = (x, y, 0), (0, 0, math.radians(kurs))
    return e


def laterne(x, y, h=6.0, arm=0.0, m=None, birne=None, kugel=.16):
    """Straßenlaterne (Mast, Ausleger, Kopf)."""
    m = m or bpy.data.materials.get("mast") or B.mat("mast", .06, .5, .5)
    P0, P1, R_ = [(x, y, 0), (x, y, 0)], [(x, y, h), (x, y, .9)], [.055, .10]
    if arm:
        P0.append((x, y, h)); P1.append((x + arm, y, h + .15)); R_.append(.04)
    staebe("laterne", P0, P1, R_, m, 10)
    kisten("kopf", K_(x + arm, y, h + .16, .62, .26, .10), m, fase=.03)
    if birne:
        kisten("birne", K_(x + arm, y, h + .095, .50, .19, .035), birne)


def gelaende(x0, x1, y0, y1, material, hoch=.10, n=140, seed=1, zelle=26, z=0.0, form=None):
    u, v = np.meshgrid(np.linspace(x0, x1, n), np.linspace(y0, y1, n))
    Z = z + hoch * rausch2(n, n, zelle, seed)
    return tuch("gelaende", u, v, form(u, v, Z) if form else Z, material)


# ------------------------------------------------------------------ Himmel
def himmel(az=180.0, hoch=2.5, hell=.30, wolken=.85, glut=1.0, seed=0.0, streck=1.0, scheibe=1.0):
    """Himmel in Grau: heller Horizont, Lichtschein in Richtung az (Grad, 0 = +x), von unten beleuchtete Wolken."""
    w = bpy.context.scene.world
    w.use_nodes = True
    n, l = w.node_tree.nodes, w.node_tree.links
    bg = n["Background"]

    def re(art, a, b=None, c=None):
        q = n.new("ShaderNodeMath")
        q.operation = art
        for k, v in enumerate((a, b, c)):
            if isinstance(v, (int, float)):
                q.inputs[k].default_value = v
            elif v is not None:
                l.new(v, q.inputs[k])
        return q.outputs[0]

    def be(x, a, e, u, o):
        r = n.new("ShaderNodeMapRange")
        r.interpolation_type = "SMOOTHSTEP"
        for k, v in zip(("From Min", "From Max", "To Min", "To Max"), (a, e, u, o)):
            r.inputs[k].default_value = v
        l.new(x, r.inputs["Value"])
        return r.outputs["Result"]
    d = n.new("ShaderNodeTexCoord").outputs["Generated"]
    s = n.new("ShaderNodeSeparateXYZ")
    l.new(d, s.inputs["Vector"])
    z = re("MAXIMUM", s.outputs["Z"], 0.0)
    a, h = math.radians(az), math.radians(hoch)
    dp = n.new("ShaderNodeVectorMath")
    dp.operation = "DOT_PRODUCT"
    dp.inputs[1].default_value = (math.cos(a) * math.cos(h), math.sin(a) * math.cos(h), math.sin(h))
    l.new(d, dp.inputs[0])
    c = re("MAXIMUM", dp.outputs["Value"], 0.0)
    schein = re("ADD", re("MULTIPLY", re("POWER", c, 7.0), .30 * glut), re("ADD", re("MULTIPLY", re("POWER", c, 90.0), .45 * glut), re("MULTIPLY", re("POWER", c, 2600.0), 3.5 * glut * scheibe)))
    grund = re("ADD", re("MULTIPLY", re("EXPONENT", re("MULTIPLY", z, -6.5)), hell), .010)
    basis = re("ADD", grund, re("MULTIPLY", schein, re("EXPONENT", re("MULTIPLY", z, -2.2))))
    # Wolken auf einer Ebene über dem Betrachter
    f = re("DIVIDE", 1.0, re("ADD", z, .085))
    cb = n.new("ShaderNodeCombineXYZ")
    l.new(re("MULTIPLY", s.outputs["X"], f), cb.inputs[0])
    l.new(re("MULTIPLY", re("MULTIPLY", s.outputs["Y"], f), streck), cb.inputs[1])
    cb.inputs[2].default_value = seed
    t = n.new("ShaderNodeTexNoise")
    t.inputs["Scale"].default_value, t.inputs["Detail"].default_value, t.inputs["Distortion"].default_value = .62, 9, .35
    l.new(cb.outputs[0], t.inputs["Vector"])
    dichte = re("MULTIPLY", be(t.outputs["Fac"], .44, .66, 0, 1), be(z, .004, .06, .25, 1))
    rand = re("SUBTRACT", 1.0, be(t.outputs["Fac"], .46, .74, 0, 1))
    farbe = re("ADD", re("MULTIPLY", re("ADD", re("MULTIPLY", schein, 1.7), re("MULTIPLY", grund, 1.1)), re("ADD", re("MULTIPLY", rand, .95), .10)), .004)
    k = re("MULTIPLY", dichte, wolken)
    ges = re("ADD", re("MULTIPLY", basis, re("SUBTRACT", 1.0, k)), re("MULTIPLY", farbe, k))
    co = n.new("ShaderNodeCombineColor")
    for q in range(3):
        l.new(ges, co.inputs[q])
    l.new(co.outputs["Color"], bg.inputs["Color"])
    bg.inputs["Strength"].default_value = 1.0


def sonne(az, hoch, watt=2.2, weich=1.0):
    a, h = math.radians(az), math.radians(hoch)
    v = Vector((math.cos(a) * math.cos(h), math.sin(a) * math.cos(h), math.sin(h)))
    return B.lampe(v * 100, (0, 0, 0), watt, weich, art="SUN")


def nacht(az=90, hell=.06, glut=.35, wolken=.8, seed=2.0, mond=.16, mond_az=-125, mond_hoch=38, streck=1.3):
    """Winternacht: dunkler Himmel, Schein der Stadt am Horizont, schwacher Mond. Gibt den Mond zurück."""
    himmel(az, 1.0, hell, wolken, glut, seed, streck, 0.0)
    return sonne(mond_az, mond_hoch, mond, 1.5)


# ------------------------------------------------------------------ Hausfassaden mit echten Fensterlöchern
class Fassaden:
    """Wände aus Bändern und Pfeilern, dahinter Scheiben, davor Rahmen, Fensterbänke mit Schnee. Am Ende bauen()."""

    def __init__(self, seed=1):
        self.W, self.R, self.G, self.S, self.D, self.r = [], [], [], [], [], np.random.default_rng(seed)

    def _k(self, wo, p0, w, s, q, z, ds, dq, dz):
        ux, uy = math.cos(w), math.sin(w)
        s, q = np.asarray(s, float), np.asarray(q, float)
        getattr(self, wo).append(K_(p0[0] + s * ux + q * uy, p0[1] + s * uy - q * ux, z, ds, dq, dz, w))

    def wand(self, p0, p1, z0, etagen, fh, n, wb=1.15, wh=1.55, bruest=.95, dick=.36, sockel=.6, tuer=None, putzband=True):
        """Wand von p0 nach p1 (außen liegt rechts der Laufrichtung). n Fenster je Etage; tuer = Nummer des Felds im Erdgeschoss."""
        L_, w = math.hypot(p1[0] - p0[0], p1[1] - p0[1]), math.atan2(p1[1] - p0[1], p1[0] - p0[0])
        feld = L_ / n
        k = lambda *a: self._k(a[0], p0, w, *a[1:])
        k("W", L_ / 2, -dick / 2, z0 + sockel / 2, L_ + .1, dick + .1, sockel)
        z = z0 + sockel
        for e in range(etagen):
            u, o = z + bruest - (sockel if e == 0 else 0), z + bruest - (sockel if e == 0 else 0) + wh
            oben = z + fh - (sockel if e == 0 else 0)
            t = tuer if e == 0 else None
            # Brüstung (mit Lücke für die Tür), Sturz, Pfeiler
            for a, b in ([(0, n)] if t is None else [(0, t), (t + 1, n)]):
                if b > a:
                    k("W", (a + b) / 2 * feld, -dick / 2, (z + u) / 2, (b - a) * feld, dick, u - z)
            k("W", L_ / 2, -dick / 2, (o + oben) / 2, L_, dick, oben - o)
            pf = feld - wb
            for i in range(n + 1):
                b_ = pf if 0 < i < n else pf / 2
                s = i * feld if 0 < i < n else (pf / 4 if i == 0 else L_ - pf / 4)
                k("W", s, -dick / 2, (u + o) / 2, b_, dick, o - u)
            for i in range(n):
                s = (i + .5) * feld
                if i == t:
                    k("W", s - wb / 2 - .06, -dick / 2, (z0 + o) / 2, .12, dick, o - z0); k("W", s + wb / 2 + .06, -dick / 2, (z0 + o) / 2, .12, dick, o - z0)
                    for q in (-1, 1): k("W", s + q * (wb / 2 + (feld - wb) / 4), -dick / 2, (z0 + u) / 2, (feld - wb) / 2, dick, u - z0)
                    k("D", s, -dick + .06, (z0 + .3 + o - .5) / 2, wb - .1, .07, o - .5 - z0 - .3); k("G", s, -dick + .08, o - .25, wb - .16, .02, .36)
                    k("R", s, -dick + .10, o - .47, wb, .08, .07); k("W", s, .35, z0 + .15, wb + .6, .9, .30); k("S", s, .35, z0 + .32, wb + .5, .8, .07)
                    continue
                k("G", s, -.22, (u + o) / 2, wb, .02, wh)
                for q, b_, z_, h_ in ((-wb / 2 + .035, .07, (u + o) / 2, wh), (wb / 2 - .035, .07, (u + o) / 2, wh), (0, .055, (u + o) / 2, wh), (0, wb, u + .035, .07), (0, wb, o - .035, .07), (0, wb, u + wh * .70, .05)):
                    k("R", s + q, -.185, z_, b_, .07, h_)
                k("R", s, .05, u - .04, wb + .16, .26, .06); k("S", s, .06, u + .025, wb + .10, .20, .075)
                if putzband:
                    k("R", s, .02, o + .10, wb + .24, .06, .14)
            z = oben
        k("R", L_ / 2, .10, z - .08, L_ + .3, .34, .18)
        return z

    def dach(self, x0, x1, y0, y1, z, h, quer=False, ueber=.55, schnee_=None):
        """Satteldach mit dicker Schneeschicht; quer=True: First läuft in x-Richtung."""
        m = schnee_ or bpy.data.materials.get("schnee") or schnee()
        zi = bpy.data.materials.get("ziegel") or putz("ziegel", .07, .5)
        for dz, mm, u in ((0, zi, ueber), (.16, m, ueber - .10)):
            if quer:
                q = [[(x, y0 - u, z - .25 + dz), (x, (y0 + y1) / 2, z + h + dz), (x, y1 + u, z - .25 + dz), (x, y1 + u, z - .45 + dz), (x, y0 - u, z - .45 + dz)] for x in (x0 - u, x1 + u)]
            else:
                q = [[(x0 - u, y, z - .25 + dz), ((x0 + x1) / 2, y, z + h + dz), (x1 + u, y, z - .25 + dz), (x1 + u, y, z - .45 + dz), (x0 - u, y, z - .45 + dz)] for y in (y0 - u, y1 + u)]
            B.ringe("dach", q, mm, glatt=False)
        gi = bpy.data.materials.get("hauswand")
        v = [(x, y0, z - .3) if quer else (x0, y, z - .3) for x, y in ((x0 + .05, y0 + .05), (x1 - .05, y1 - .05))]
        if gi:
            if quer:
                for x in (x0 + .05, x1 - .05): netz("giebel", [(x, y0, z - .3), (x, y1, z - .3), (x, (y0 + y1) / 2, z + h - .05)], [(0, 1, 2)], gi)
            else:
                for y in (y0 + .05, y1 - .05): netz("giebel", [(x0, y, z - .3), (x1, y, z - .3), ((x0 + x1) / 2, y, z + h - .05)], [(0, 1, 2)], gi)
        kisten("schornstein", K_((x0 + x1) / 2 + .8, (y0 + y1) / 2 + .9, z + h + .1, .7, .7, 1.7), bpy.data.materials.get("stein_dunkel") or putz("stein_dunkel", .10))
        haube((x0 + x1) / 2 + .4, (x0 + x1) / 2 + 1.2, (y0 + y1) / 2 + .5, (y0 + y1) / 2 + 1.3, z + h + .94, .16, m)

    def bauen(self, wand=None, licht=2.4, an=.62, kerze=.07):
        w = wand or putz("hauswand", .36, 1.0)
        w.name = "hauswand"
        kisten("wand", self.W, w); kisten("rahmen", self.R, bpy.data.materials.get("rahmen") or mat("rahmen", .62, .5))
        kisten("fensterschnee", self.S, bpy.data.materials.get("schnee") or schnee(), fase=.02)
        if self.D: kisten("tueren", self.D, holz("haustuer", .12))
        kisten("scheiben", self.G, scheibe("scheibe", licht, an, kerze), seed=self.r.integers(1000))


def scheibe(name="scheibe", licht=2.4, an=.62, kerze=.07):
    """Fensterscheibe: mit Strom scheint warmes Licht durch Vorhänge, ohne Strom bleibt sie dunkel, hinter wenigen flackert eine Kerze."""
    k = Knoten(name, .6)
    h = attr(k, "hell")
    x, y, z = attr(k, "lok", True)
    ne = wert(k); schalte(ne, 1.0, 0.0)
    z2 = k.re("FRACT", k.re("MULTIPLY", h, 7.31))
    a = k.re("MULTIPLY", k.bereich(h, 1 - an, 1 - an + .01, 0, 1), k.bereich(z2, 0, 1, .35, 1.25))
    q = k.re("ABSOLUTE", x)
    vor = k.re("ADD", .42, k.re("MULTIPLY", k.re("SINE", k.re("MULTIPLY", x, 95)), .10))                       # Falten im Vorhang
    vor = k.re("ADD", k.re("MULTIPLY", vor, k.bereich(q, .20, .24, 0, 1)), k.bereich(q, .20, .24, 1.0, 0))
    lampe_ = k.bereich(k.re("ADD", k.re("POWER", k.re("MULTIPLY", x, 1.6), 2.0), k.re("POWER", k.re("SUBTRACT", z, .18), 2.0)), 0, .16, 1.5, .72)
    ke = k.re("MULTIPLY", k.bereich(z2, 1 - kerze, 1 - kerze + .005, 0, 1), k.bereich(k.re("ADD", k.re("POWER", x, 2.0), k.re("POWER", k.re("ADD", z, .28), 2.0)), 0, .10, .55, .04))
    e = k.re("ADD", k.re("MULTIPLY", k.re("MULTIPLY", k.re("MULTIPLY", a, vor), lampe_), k.re("MULTIPLY", ne, licht)), k.re("MULTIPLY", ke, 1.2))
    k.b.inputs["Base Color"].default_value = (.02, .02, .02, 1)
    k.b.inputs["Emission Color"].default_value = (1, 1, 1, 1)
    k.setze("Emission Strength", e)
    k.setze("Roughness", .08)
    return k.m


# ------------------------------------------------------------------ Innenräume
def rund_rechteck(b, h, r, k=40):
    """Umriss eines Rechtecks mit runden Ecken, k Punkte, gegen den Uhrzeigersinn ab der Mitte rechts."""
    P = []
    for cx, cy, a0 in ((b / 2 - r, h / 2 - r, 0), (-b / 2 + r, h / 2 - r, 90), (-b / 2 + r, -h / 2 + r, 180), (b / 2 - r, -h / 2 + r, 270)):
        for a in np.radians(np.linspace(a0, a0 + 90, k // 4)):
            P.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    return np.array(P)


def platte(name, b, h, r, dick, material, M=None, fase=.0):
    """Flacher Körper mit runden Ecken (liegt in x/y, Dicke in z); M = 4×4-Lage."""
    P = rund_rechteck(b, h, r)
    R_ = [np.c_[P * (1 - 2 * fase / b), np.zeros(len(P))], np.c_[P, np.full(len(P), fase)], np.c_[P, np.full(len(P), dick - fase)], np.c_[P * (1 - 2 * fase / b), np.full(len(P), dick)]]
    o = B.ringe(name, R_, material, winkel=35)
    if M is not None: o.matrix_world = M
    return o


def drehkoerper(name, x, y, prof, material, k=36, winkel=40, zu=(True, True), z0=0.0):
    """Profil [(z, r)…] um die senkrechte Achse durch x, y drehen."""
    a = np.linspace(0, 2 * np.pi, k, endpoint=False)
    return B.ringe(name, [np.c_[x + r * np.cos(a), y + r * np.sin(a), np.full(k, z0 + z)] for z, r in prof], material, zu, True, None, winkel)


def kerze(x, y, z, h=.12, r=.035, watt=2.0, glas=False, s=1.0, licht=True):
    """Kerze mit eingeschmolzenem Rand, Docht, Flamme und kleinem Licht (brennt auch ohne Strom)."""
    wa = bpy.data.materials.get("wachs")
    if not wa:
        wa = mat("wachs", .74, .45); b = wa.node_tree.nodes["Principled BSDF"]; b.inputs["Subsurface Weight"].default_value = .35; b.inputs["Subsurface Radius"].default_value = (.05 * s, .05 * s, .05 * s); b.inputs["Subsurface Scale"].default_value = .4
    drehkoerper("kerze", x, y, [(0, r), (h * .96, r * .98), (h, r * .90), (h * .985, r * .72), (h * .93, r * .45), (h * .92, .001)], wa, 30, 30, (True, True), z)
    staebe("docht", [(x, y, z + h * .92)], [(x + .001 * s, y, z + h + .016 * s)], .0016 * s, mat("docht", .01, .9), 6)
    fl = bpy.data.materials.get("flamme") or mat("flamme", 1, .5, leuchten=26)
    zf = z + h + .010 * s
    drehkoerper("flamme", x, y, [(0, .001 * s), (.004 * s, .0048 * s), (.012 * s, .0072 * s), (.022 * s, .0058 * s), (.034 * s, .0028 * s), (.044 * s, .0004 * s)], fl, 14, 60, (True, True), zf)
    if glas:
        g = bpy.data.materials.get("glas")
        if not g:
            g = mat("glas", .9, .02); b = g.node_tree.nodes["Principled BSDF"]; b.inputs["Transmission Weight"].default_value = 1.0; b.inputs["IOR"].default_value = 1.12
        drehkoerper("glas", x, y, [(-.004 * s, r * 1.32), (h * 1.55, r * 1.40)], g, 30, 40, (False, False), z)
    if licht:
        return B.lampe((x, y, zf + .020 * s), None, watt, .010 * s, art="POINT")


def vorhang(x0, x1, y, z0, z1, material, falten=9, tief=.05, seed=0):
    u, v = np.meshgrid(np.linspace(0, 1, 26 * falten // 3), np.linspace(0, 1, 40))
    r = np.random.default_rng(seed); ph = r.uniform(0, 6)
    Y = y + tief * np.sin(u * falten * 2 * np.pi + .5 * np.sin(v * 3 + ph)) * (1 - .35 * v) + .02 * np.sin(v * 5 + u * 9 + ph)
    X = x0 + (x1 - x0) * (u + .015 * np.sin(v * 4 + ph))
    return tuch("vorhang", X, Y, z0 + (z1 - z0) * v, material)


def decke(x0, x1, y0, y1, z, material, hoch, seed=1, n=70, falten=.035, rand=.06):
    """Wolldecke über einer Höhe hoch(u, v): Falten, runde Ränder."""
    u, v = np.meshgrid(np.linspace(0, 1, n), np.linspace(0, 1, n))
    r1, r2 = rausch2(n, n, 16, seed), rausch2(n, n, 6, seed + 1)
    X, Y = x0 + (x1 - x0) * u, y0 + (y1 - y0) * v
    Z = z + hoch(u, v) + falten * (np.abs(np.sin((u * 5 + v * 7 + 2.5 * r1) * np.pi)) ** 1.5) * (.4 + r2) + rand * .3
    return tuch("decke", X + .02 * r2, Y + .02 * r1, Z, material)


def dielen(name="dielen", hell=.13, breite=.14, entlang="y"):
    """Holzboden: Bretter mit eigener Helligkeit, Fugen, Maserung, Glanz."""
    k = Knoten(name, .5)
    x, y, z = k.xyz(False)
    a, b = (x, y) if entlang == "y" else (y, x)
    q = k.re("DIVIDE", a, breite)
    nr = k.re("FLOOR", q)
    l_ = k.re("ADD", k.re("DIVIDE", b, 1.9), k.re("MULTIPLY", zufall(k, nr, k.re("ADD", nr, 3.3)), 7.0))
    h = zufall(k, nr, k.re("FLOOR", l_))
    f = k.re("MINIMUM", k.bereich(k.re("ABSOLUTE", k.re("SUBTRACT", k.re("FRACT", q), .5)), .47, .495, 1, 0), k.bereich(k.re("ABSOLUTE", k.re("SUBTRACT", k.re("FRACT", l_), .5)), .496, .4995, 1, 0))
    m = k.rauschen(2.4, 9, (9, 1, 9) if entlang == "y" else (1, 9, 9), lokal=False)
    ma = k.bereich(k.re("SINE", k.re("MULTIPLY", m, 38)), -1, 1, .78, 1.10)
    g = k.re("MULTIPLY", k.re("MULTIPLY", k.bereich(h, 0, 1, .70, 1.20), ma), k.re("MULTIPLY", k.bereich(f, 0, 1, .22, 1), hell))
    k.l.new(k.grau(g), k.b.inputs["Base Color"])
    k.setze("Roughness", k.bereich(k.rauschen(3, 6, lokal=False), .3, .7, .22, .46))
    k.beule(k.re("ADD", f, k.re("MULTIPLY", ma, .12)), .3, .003)
    return k.m


def fliesen(name="fliesen", hell=.42, gross=.6, glanz=.12, fuge=.012):
    k = Knoten(name, .5)
    x, y, z = k.xyz(False)
    fx, fy = k.re("DIVIDE", x, gross), k.re("DIVIDE", y, gross)
    s = lambda q: k.bereich(k.re("ABSOLUTE", k.re("SUBTRACT", k.re("FRACT", q), .5)), .5 - fuge, .5 - fuge * .5, 1, 0)
    f = k.re("MINIMUM", s(fx), s(fy))
    h = zufall(k, k.re("FLOOR", fx), k.re("FLOOR", fy))
    g = k.re("MULTIPLY", k.re("MULTIPLY", k.bereich(h, 0, 1, .86, 1.08), k.bereich(k.rauschen(1.4, 8, lokal=False), .3, .7, .8, 1.08)), k.re("MULTIPLY", k.bereich(f, 0, 1, .45, 1), hell))
    k.l.new(k.grau(g), k.b.inputs["Base Color"])
    k.setze("Roughness", k.bereich(k.rauschen(4, 8, lokal=False), .35, .65, glanz, glanz + .16))
    k.beule(f, .2, .002)
    return k.m


def raufaser(name="raufaser", hell=.46, korn=70.0):
    """Raufasertapete."""
    k = Knoten(name, .25)
    n = k.rauschen(korn, 4, lokal=False)
    g = k.re("MULTIPLY", k.bereich(k.rauschen(.8, 6, lokal=False), .3, .7, .86, 1.05), hell)
    k.l.new(k.grau(g), k.b.inputs["Base Color"])
    k.setze("Roughness", .85)
    k.beule(k.bereich(n, .50, .68, 0, 1), .5, .10 / korn)
    return k.m


def frost(name="frost", licht=.10):
    """Fensterscheibe mit Eisblumen: am Rand zugefroren, in der Mitte klarer."""
    k = Knoten(name, .7)
    x, y, z = attr(k, "lok", True)
    r = k.re("MAXIMUM", k.re("ABSOLUTE", x), k.re("ABSOLUTE", z))
    n = k.rauschen(9, 12, lokal=False); n.node.inputs["Distortion"].default_value = 2.6
    q = k.bereich(k.re("ADD", r, k.re("MULTIPLY", k.re("SUBTRACT", n, .5), .55)), .22, .46, 0, 1)
    fe = k.re("MULTIPLY", q, k.bereich(n, .3, .7, .35, 1.0))
    k.b.inputs["Base Color"].default_value = (.7, .7, .7, 1)
    k.setze("Alpha", k.bereich(fe, 0, 1, .10, .96))
    k.setze("Roughness", .5)
    k.b.inputs["Emission Color"].default_value = (1, 1, 1, 1)
    k.setze("Emission Strength", k.re("MULTIPLY", fe, licht))
    k.beule(n, .8, .01)
    return k.m
