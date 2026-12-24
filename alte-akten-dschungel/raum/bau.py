"""Bauteile für Fall 06 (Blender 5.3, Cycles auf der CPU): allgemeine Helfer, zuerst für Fall 04 geschrieben.
Alles aus Zahlen gebaut, keine fremden Modelle, keine Beschriftung, keine Marke."""
import math
import os

import bpy
import numpy as np
from mathutils import Matrix, Vector

HERE = os.path.dirname(os.path.abspath(__file__))


def leer(himmel=None, staerke=1.0):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    import addon_utils
    addon_utils.enable("cycles")
    sc.render.engine = "CYCLES"
    sc.cycles.device = "CPU"
    sc.cycles.use_denoising = True
    sc.cycles.max_bounces = 5
    sc.cycles.diffuse_bounces = 2
    sc.cycles.glossy_bounces = 3
    sc.cycles.transmission_bounces = 3
    sc.cycles.transparent_max_bounces = 12
    sc.cycles.caustics_reflective = sc.cycles.caustics_refractive = False
    sc.view_settings.view_transform = "Standard"
    w = sc.world = bpy.data.worlds.new("welt")
    w.color = (0, 0, 0)
    if himmel:                                               # Verlauf vom Horizont (unten) zum Zenit (oben)
        w.use_nodes = True
        n, l = w.node_tree.nodes, w.node_tree.links
        bg = n["Background"]
        bg.inputs["Strength"].default_value = staerke
        co = n.new("ShaderNodeTexCoord")
        sx = n.new("ShaderNodeSeparateXYZ")
        ra = n.new("ShaderNodeValToRGB")
        l.new(co.outputs["Generated"], sx.inputs["Vector"])
        l.new(sx.outputs["Z"], ra.inputs["Fac"])
        el = ra.color_ramp.elements
        while len(el) > 1:
            el.remove(el[0])
        for k, (p, h) in enumerate(himmel):
            e = el[0] if k == 0 else el.new(p)
            e.position = p
            e.color = (h, h, h, 1)
        l.new(ra.outputs["Color"], bg.inputs["Color"])
    return sc


class Knoten:
    """Kleine Rechenhilfe für Materialknoten."""

    def __init__(self, name, spiegel=.5):
        self.m = bpy.data.materials.new(name)
        self.m.use_nodes = True
        self.n, self.l = self.m.node_tree.nodes, self.m.node_tree.links
        self.b = self.n["Principled BSDF"]
        self.b.inputs["Specular IOR Level"].default_value = spiegel
        self._geo = None

    def ort(self, lokal=True):
        if self._geo is None:
            self._geo = self.n.new("ShaderNodeTexCoord").outputs["Object"] if lokal else self.n.new("ShaderNodeNewGeometry").outputs["Position"]
        return self._geo

    def xyz(self, lokal=True):
        s = self.n.new("ShaderNodeSeparateXYZ")
        self.l.new(self.ort(lokal), s.inputs["Vector"])
        return s.outputs["X"], s.outputs["Y"], s.outputs["Z"]

    def re(self, art, a, b=None, c=None):
        q = self.n.new("ShaderNodeMath")
        q.operation = art
        for k, v in enumerate((a, b, c)):
            if v is None:
                continue
            if isinstance(v, (int, float)):
                q.inputs[k].default_value = v
            else:
                self.l.new(v, q.inputs[k])
        return q.outputs[0]

    def bereich(self, x, a, e, u, o):
        r = self.n.new("ShaderNodeMapRange")
        r.clamp = True
        for k, v in zip(("From Min", "From Max", "To Min", "To Max"), (a, e, u, o)):
            r.inputs[k].default_value = v
        self.l.new(x, r.inputs["Value"])
        return r.outputs["Result"]

    def rauschen(self, skala, detail=6, streck=(1, 1, 1), lokal=True):
        mp = self.n.new("ShaderNodeMapping")
        mp.inputs["Scale"].default_value = streck
        self.l.new(self.ort(lokal), mp.inputs["Vector"])
        t = self.n.new("ShaderNodeTexNoise")
        t.inputs["Scale"].default_value, t.inputs["Detail"].default_value = skala, detail
        self.l.new(mp.outputs["Vector"], t.inputs["Vector"])
        return t.outputs["Fac"]

    def grau(self, x):
        c = self.n.new("ShaderNodeCombineColor")
        for k in range(3):
            if isinstance(x, (int, float)):
                c.inputs[k].default_value = x
            else:
                self.l.new(x, c.inputs[k])
        return c.outputs["Color"]

    def setze(self, eingang, x):
        if isinstance(x, (int, float)):
            self.b.inputs[eingang].default_value = x
        else:
            self.l.new(x, self.b.inputs[eingang])

    def beule(self, h, staerke=.5, weg=.01):
        bu = self.n.new("ShaderNodeBump")
        bu.inputs["Strength"].default_value, bu.inputs["Distance"].default_value = staerke, weg
        self.l.new(h, bu.inputs["Height"])
        self.l.new(bu.outputs["Normal"], self.b.inputs["Normal"])


def mat(name, h=.5, rauh=.5, metall=0.0, leuchten=0.0, spiegel=.5):
    k = Knoten(name, spiegel)
    k.b.inputs["Base Color"].default_value = (h, h, h, 1)
    k.b.inputs["Roughness"].default_value = rauh
    k.b.inputs["Metallic"].default_value = metall
    if leuchten:
        k.b.inputs["Emission Color"].default_value = (1, 1, 1, 1)
        k.b.inputs["Emission Strength"].default_value = leuchten
    return k.m


def netz(name, v, f, material, glatt=False, eltern=None, winkel=None):
    v = np.asarray(v, np.float32).reshape(-1, 3)
    me = bpy.data.meshes.new(name)
    me.from_pydata(v.tolist(), [], [tuple(int(i) for i in q) for q in f])
    for m in material if isinstance(material, (list, tuple)) else [material]:
        me.materials.append(m)
    if glatt:
        me.polygons.foreach_set("use_smooth", np.ones(len(me.polygons), bool))
    me.update(calc_edges=True)
    me.validate()
    o = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(o)
    if winkel:                                               # Kanten schärfer als der Winkel bleiben hart
        with bpy.context.temp_override(object=o, active_object=o, selected_editable_objects=[o], selected_objects=[o]):
            bpy.ops.object.shade_smooth_by_angle(angle=math.radians(winkel))
    if eltern:
        o.parent = eltern
    return o


def quader_vf(x0, x1, y0, y1, z0, z1):
    v = [(x, y, z) for z in (z0, z1) for x, y in ((x0, y0), (x1, y0), (x1, y1), (x0, y1))]
    f = [(3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]
    return np.array(v, float), np.array(f)


def quader(name, x0, x1, y0, y1, z0, z1, material, fase=0.0, eltern=None):
    v, f = quader_vf(x0, x1, y0, y1, z0, z1)
    o = netz(name, v, f, material, eltern=eltern)
    if fase:
        m = o.modifiers.new("fase", "BEVEL")
        m.width, m.segments = fase, 2
    return o


def ringe(name, qs, material, zu=(True, True), glatt=True, eltern=None, winkel=None, offen=None):
    """Haut über Ringe gleicher Punktzahl (N,K,3) spannen; offen=(k0,k1): Umfangsstück k0…k1 weglassen."""
    qs = np.asarray(qs, float)
    N, K = qs.shape[:2]
    f = []
    for i in range(N - 1):
        for j in range(K):
            if offen and offen[0] <= j < offen[1]:
                continue
            a, b = i * K + j, i * K + (j + 1) % K
            f.append((a, b, b + K, a + K))
    if zu[0]:
        f.append(tuple(range(K))[::-1])
    if zu[1]:
        f.append(tuple(range((N - 1) * K, N * K)))
    return netz(name, qs.reshape(-1, 3), f, material, glatt, eltern, winkel)


def kreis(x, y, z, ry, rz, k=48):
    a = np.linspace(0, 2 * np.pi, k, endpoint=False)
    return np.c_[np.full(k, x), y + ry * np.sin(a), z + rz * np.cos(a)]


def rohr(name, x0, x1, y, z, r0, r1, material, k=32, eltern=None, zu=(True, True)):
    return ringe(name, [kreis(x0, y, z, r0, r0, k), kreis(x1, y, z, r1, r1, k)], material, zu, True, eltern, 40)


def _profil(n=22, dick=.12, woelb=.012):
    """Tragflächenprofil, einmal rundherum: (t 0…1 von vorn, Höhe)."""
    b = np.linspace(0, np.pi, n)
    t = (1 - np.cos(b)) / 2
    y = 5 * dick * (.2969 * np.sqrt(t) - .126 * t - .3516 * t ** 2 + .2843 * t ** 3 - .1036 * t ** 4)
    m = woelb * 4 * t * (1 - t)
    return np.r_[t[::-1], t[1:-1]], np.r_[(m + y)[::-1], (m - y)[1:-1]]


def flaeche(name, schnitte, material, eltern, senkrecht=False, dick=.11):
    """Tragwerk aus Schnitten (Lage quer, x vorn, Tiefe, Höhe/Versatz)."""
    t, h = _profil(dick=dick)
    q = []
    for s, x, c, v in schnitte:
        q.append(np.c_[x + t * c, v + h * c, np.full(len(t), s)] if senkrecht else np.c_[x + t * c, np.full(len(t), s), v + h * c])
    if schnitte[-1][0] < schnitte[0][0]:
        q = q[::-1]
    return ringe(name, q, material, (True, True), True, eltern, 50)


def lampe(ort, ziel, watt, groesse=.3, hoehe=None, art="AREA", winkel=60, weich=.3, sichtbar=False):
    l = bpy.data.lights.new("licht", art)
    l.energy = watt
    if art == "AREA":
        l.shape = "RECTANGLE"
        l.size, l.size_y = groesse, hoehe or groesse
    elif art == "SPOT":
        l.spot_size, l.spot_blend, l.shadow_soft_size = math.radians(winkel), weich, groesse
    elif art == "SUN":
        l.angle = math.radians(groesse)
    else:
        l.shadow_soft_size = groesse
    o = bpy.data.objects.new("licht", l)
    o.location = ort
    if ziel is not None:
        o.rotation_euler = (Vector(ziel) - Vector(ort)).to_track_quat("-Z", "Y").to_euler()
    o.visible_camera = sichtbar
    bpy.context.scene.collection.objects.link(o)
    return o


def richten(o, ort, ziel, rollen=0.0):
    o.location = ort
    q = (Vector(ziel) - Vector(ort)).to_track_quat("-Z", "Y")
    o.rotation_euler = (q @ Matrix.Rotation(rollen, 3, "Z").to_quaternion()).to_euler()


def kamera(ort, ziel, brennweite=24, rollen=0.0, blende=None, schaerfe=None):
    c = bpy.data.cameras.new("kamera")
    c.lens, c.sensor_fit, c.sensor_height, c.clip_start, c.clip_end = brennweite, "VERTICAL", 36, .05, 6000
    o = bpy.data.objects.new("kamera", c)
    richten(o, ort, ziel, rollen)
    if blende:
        c.dof.use_dof = True
        c.dof.aperture_fstop = blende
        c.dof.focus_distance = schaerfe or (Vector(ziel) - Vector(ort)).length
    bpy.context.scene.collection.objects.link(o)
    bpy.context.scene.camera = o
    return o


def tiefe(pfad, b=540, h=960, fern=400.0):
    """Exakte Tiefe (Meter, entlang der Blickachse) durch Strahlen auf alle Netze; als .npy (h, b)."""
    from mathutils.bvhtree import BVHTree
    dg = bpy.context.evaluated_depsgraph_get()
    V, F, k = [], [], 0
    for o in bpy.context.scene.objects:
        if o.type != "MESH" or o.hide_render:
            continue
        e = o.evaluated_get(dg)
        me = e.to_mesh()
        me.calc_loop_triangles()
        v = np.empty(len(me.vertices) * 3, np.float32)
        me.vertices.foreach_get("co", v)
        v = v.reshape(-1, 3) @ np.array(e.matrix_world.to_3x3()).T + np.array(e.matrix_world.translation)
        t = np.empty(len(me.loop_triangles) * 3, np.int32)
        me.loop_triangles.foreach_get("vertices", t)
        V.append(v)
        F.append(t.reshape(-1, 3) + k)
        k += len(v)
        e.to_mesh_clear()
    bvh = BVHTree.FromPolygons(np.concatenate(V).tolist(), np.concatenate(F).tolist(), all_triangles=True)
    cam = bpy.context.scene.camera
    M, O = np.array(cam.matrix_world.to_3x3()), cam.matrix_world.translation
    s = cam.data.sensor_height / cam.data.lens / 2
    ys = (0.5 - (np.arange(h) + .5) / h) * 2 * s
    xs = ((np.arange(b) + .5) / b - .5) * 2 * s * b / h
    laenge = np.sqrt(xs[None] ** 2 + ys[:, None] ** 2 + 1)
    out = fern * laenge
    for j in range(h):
        D = np.c_[xs, np.full(b, ys[j]), np.full(b, -1.0)] @ M.T
        for i in range(b):
            hit = bvh.ray_cast(O, D[i])
            if hit[0] is not None:
                out[j, i] = hit[3]
    np.save(pfad, (out / laenge).astype(np.float32))


def punkt2d(p, b=1080, h=1920):
    from bpy_extras.object_utils import world_to_camera_view
    bpy.context.view_layer.update()
    c = world_to_camera_view(bpy.context.scene, bpy.context.scene.camera, Vector(p))
    return [round(c.x * b, 1), round((1 - c.y) * h, 1), round(c.z, 3)]


def rendern(pfad, b=1080, h=1920, proben=24, faden=0):
    sc = bpy.context.scene
    sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = b, h, 100
    sc.cycles.samples = proben
    if faden:
        sc.render.threads_mode = "FIXED"
        sc.render.threads = faden
    sc.render.image_settings.file_format = "PNG"
    sc.render.filepath = pfad
    bpy.context.view_layer.update()
    bpy.ops.render.render(write_still=True)
