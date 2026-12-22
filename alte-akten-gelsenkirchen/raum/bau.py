"""Bauteile für den Tresorraum (Blender 5.3, Cycles auf der CPU). Alles aus Zahlen gebaut, keine fremden Modelle.

3.256 Schließfächer = 22 Reihen × 148 Spalten: links 38, rechts 38, hinten 16, Mittelregal 2 × 28.
Koordinaten: x quer, y in die Tiefe, z hoch (Meter). Der Tresorraum beginnt bei y = 0, davor liegt die Betonwand
(y −0,5 … 0) und davor der Archivraum (y < −0,5).
"""
import math
import os

import bpy
import numpy as np
from mathutils import Matrix, Vector

HERE = os.path.dirname(os.path.abspath(__file__))
B, T, H = 5.4, 12.0, 2.62          # Tresorraum: Breite, Tiefe, Höhe
REIHEN, TEIL_B, TEIL_H, Z0 = 22, 0.305, 0.108, 0.13
TB, TH = 0.292, 0.098              # Türblatt
RX = 0.36                          # halbe Tiefe des Mittelregals
LOCH = (1.52, 1.02, 0.21)          # Loch in der Wand: x, z, Radius
WAND = 0.5
ANZAHL = 3256


def leer():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    import addon_utils
    addon_utils.enable("cycles")
    sc.render.engine = "CYCLES"
    sc.cycles.device = "CPU"
    sc.cycles.use_denoising = True
    sc.cycles.max_bounces = 4
    sc.cycles.diffuse_bounces = 2
    sc.cycles.glossy_bounces = 2
    sc.cycles.transmission_bounces = 2
    sc.cycles.caustics_reflective = sc.cycles.caustics_refractive = False
    sc.view_settings.view_transform = "Standard"
    sc.world = bpy.data.worlds.new("welt")
    sc.world.color = (0, 0, 0)
    return sc


# ------------------------------------------------------------------ Materialien
def mat(name, farbe=(.5, .5, .5), rauh=.5, metall=0.0, leuchten=0.0, rauschen=None, attribut=None, bild=None, beule=0.0,
        skala=40.0, spiegel=.5):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    n, l = m.node_tree.nodes, m.node_tree.links
    b = n["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*farbe, 1)
    b.inputs["Roughness"].default_value = rauh
    b.inputs["Metallic"].default_value = metall
    b.inputs["Specular IOR Level"].default_value = spiegel
    if leuchten:
        b.inputs["Emission Color"].default_value = (*farbe, 1)
        b.inputs["Emission Strength"].default_value = leuchten
    quelle = None
    if bild:
        t = n.new("ShaderNodeTexImage")
        t.image = bpy.data.images.load(bild, check_existing=True)
        quelle = t.outputs["Color"]
    if attribut:
        a = n.new("ShaderNodeAttribute")
        a.attribute_name = attribut
        x = n.new("ShaderNodeMix")
        x.data_type = "RGBA"
        x.blend_type = "MULTIPLY"
        x.inputs["Factor"].default_value = 1
        if quelle:
            l.new(quelle, x.inputs["A"])
        else:
            x.inputs["A"].default_value = (*farbe, 1)
        l.new(a.outputs["Color"], x.inputs["B"])
        quelle = x.outputs["Result"]
    if rauschen:
        gn = n.new("ShaderNodeTexNoise")
        gn.inputs["Scale"].default_value = skala
        gn.inputs["Detail"].default_value = 8
        co = n.new("ShaderNodeNewGeometry")
        mp = n.new("ShaderNodeMapping")
        mp.inputs["Scale"].default_value = rauschen
        l.new(co.outputs["Position"], mp.inputs["Vector"])
        l.new(mp.outputs["Vector"], gn.inputs["Vector"])
        r = n.new("ShaderNodeMapRange")
        r.inputs["To Min"].default_value = max(.02, rauh - .18)
        r.inputs["To Max"].default_value = min(1, rauh + .22)
        l.new(gn.outputs["Fac"], r.inputs["Value"])
        l.new(r.outputs["Result"], b.inputs["Roughness"])
        if beule:
            bu = n.new("ShaderNodeBump")
            bu.inputs["Strength"].default_value = beule
            bu.inputs["Distance"].default_value = .01
            l.new(gn.outputs["Fac"], bu.inputs["Height"])
            l.new(bu.outputs["Normal"], b.inputs["Normal"])
        f = n.new("ShaderNodeMapRange")
        f.inputs["To Min"].default_value = .62
        f.inputs["To Max"].default_value = 1.25
        l.new(gn.outputs["Fac"], f.inputs["Value"])
        x = n.new("ShaderNodeMix")
        x.data_type = "RGBA"
        x.blend_type = "MULTIPLY"
        x.inputs["Factor"].default_value = 1
        if quelle:
            l.new(quelle, x.inputs["A"])
        else:
            x.inputs["A"].default_value = (*farbe, 1)
        l.new(f.outputs["Result"], x.inputs["B"])
        quelle = x.outputs["Result"]
    if quelle:
        l.new(quelle, b.inputs["Base Color"])
    return m


# ------------------------------------------------------------------ Netze aus Zahlen
def netz(name, v, f, material, uv=None, farbe=None, matindex=None, glatt=False):
    """v (N,3), f Liste gleich langer Flächen oder (M,k)-Feld, uv je Ecke (M,k,2), farbe je Fläche."""
    v = np.asarray(v, np.float32).reshape(-1, 3)
    me = bpy.data.meshes.new(name)
    if isinstance(f, np.ndarray):
        k = f.shape[1]
        me.vertices.add(len(v))
        me.vertices.foreach_set("co", v.ravel())
        me.loops.add(f.size)
        me.loops.foreach_set("vertex_index", f.astype(np.int32).ravel())
        me.polygons.add(len(f))
        me.polygons.foreach_set("loop_start", np.arange(0, f.size, k, dtype=np.int32))
    else:
        me.from_pydata(v.tolist(), [], [tuple(int(i) for i in q) for q in f])
    if uv is not None:
        lage = me.uv_layers.new(name="UVMap")
        lage.data.foreach_set("uv", np.asarray(uv, np.float32).ravel())
    if farbe is not None:
        a = me.color_attributes.new(name="ton", type="FLOAT_COLOR", domain="CORNER")
        k = len(me.loops) // len(me.polygons)
        c = np.ones((len(me.loops), 4), np.float32)
        c[:, :3] = np.repeat(np.asarray(farbe, np.float32), k)[:, None]
        a.data.foreach_set("color", c.ravel())
    mats = material if isinstance(material, (list, tuple)) else [material]
    for m in mats:
        me.materials.append(m)
    if matindex is not None:
        me.polygons.foreach_set("material_index", np.asarray(matindex, np.int32))
    if glatt:
        me.polygons.foreach_set("use_smooth", np.ones(len(me.polygons), bool))
    me.update(calc_edges=True)
    me.validate()
    o = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(o)
    return o


def quader_vf(x0, x1, y0, y1, z0, z1):
    v = [(x, y, z) for z in (z0, z1) for x, y in ((x0, y0), (x1, y0), (x1, y1), (x0, y1))]
    f = [(3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]
    return np.array(v, float), np.array(f)


def quader(name, x0, x1, y0, y1, z0, z1, material, fase=0.0):
    v, f = quader_vf(x0, x1, y0, y1, z0, z1)
    o = netz(name, v, f, material)
    if fase:
        m = o.modifiers.new("fase", "BEVEL")
        m.width = fase
        m.segments = 2
    return o


def zylinder(name, r, laenge, material, ort=(0, 0, 0), achse="Z", seiten=48, r2=None, innen=0.0, glatt=True):
    """Zylinder oder Rohr (innen > 0) entlang der Achse, mittig um ort."""
    a = np.linspace(0, 2 * np.pi, seiten, endpoint=False)
    r2 = r if r2 is None else r2
    ringe = [(r, -laenge / 2), (r2, laenge / 2)]
    if innen:
        ringe += [(innen, laenge / 2), (innen, -laenge / 2)]
    v = np.concatenate([np.c_[q * np.cos(a), q * np.sin(a), np.full(seiten, z)] for q, z in ringe])
    f = []
    n = len(ringe)
    for k in range(n if innen else 1):
        p, q = k * seiten, ((k + 1) % n) * seiten
        for i in range(seiten):
            j = (i + 1) % seiten
            f.append((p + i, p + j, q + j, q + i))
    if not innen:
        f += [tuple(range(seiten))[::-1], tuple(range(seiten, 2 * seiten))]
    if achse == "Y":
        v = v[:, [0, 2, 1]] * (1, 1, -1)
    elif achse == "X":
        v = v[:, [2, 1, 0]] * (1, 1, -1)
    o = netz(name, v + np.array(ort), f, material)
    if glatt:
        for p in o.data.polygons:
            p.use_smooth = len(p.vertices) == 4
    return o


def verteilt(name, vorlage_v, vorlage_f, M, material, uv=None, farbe=None):
    """Vorlage (K,3) N-mal mit den 4×4-Matrizen M setzen."""
    N, K = len(M), len(vorlage_v)
    h = np.c_[vorlage_v, np.ones(K)]
    v = np.einsum("nij,kj->nki", M, h)[..., :3].reshape(-1, 3)
    f = (np.asarray(vorlage_f)[None] + (np.arange(N) * K)[:, None, None]).reshape(-1, np.asarray(vorlage_f).shape[1])
    u = None if uv is None else (np.tile(np.asarray(uv)[None], (N, 1, 1, 1)) if np.asarray(uv).ndim == 3 else uv).reshape(-1, 2)
    c = None if farbe is None else np.repeat(farbe, len(vorlage_f))
    return netz(name, v, f, material, uv=u, farbe=c)


# ------------------------------------------------------------------ Schließfächer
def plaetze():
    """Ursprung (linke untere Ecke aus Sicht des Betrachters), Richtung nach rechts, Normale je Fach; Reihenfolge = Nummer."""
    o, r, n = [], [], []

    def wand(spalten, start, rechts, normale):
        for c in range(spalten):
            for z in range(REIHEN):
                o.append(np.array(start) + np.array(rechts) * c * TEIL_B + np.array([0, 0, Z0 + (REIHEN - 1 - z) * TEIL_H]))
                r.append(rechts)
                n.append(normale)
    wand(38, (-B / 2, .22, 0), (0, 1, 0), (1, 0, 0))                          # links
    wand(16, (-8 * TEIL_B, T, 0), (1, 0, 0), (0, -1, 0))                       # hinten
    wand(38, (B / 2, .22 + 38 * TEIL_B, 0), (0, -1, 0), (-1, 0, 0))            # rechts
    wand(28, (-RX, 1.9 + 28 * TEIL_B, 0), (0, -1, 0), (-1, 0, 0))              # Regal, linke Seite
    wand(28, (RX, 1.9, 0), (0, 1, 0), (1, 0, 0))                               # Regal, rechte Seite
    return np.array(o, float), np.array(r, float), np.array(n, float)


def nummern_bild(pfad, spalten=64, zeilen=51, zb=96, zh=36):
    if os.path.exists(pfad):
        return pfad
    from PIL import Image, ImageDraw, ImageFont
    im = Image.new("RGB", (spalten * zb, zeilen * zh), (222, 216, 204))
    d = ImageDraw.Draw(im)
    f = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 27)
    for i in range(ANZAHL):
        x, y = (i % spalten) * zb, (i // spalten) * zh
        d.rectangle([x + 1, y + 1, x + zb - 2, y + zh - 2], outline=(120, 110, 100), width=2)
        d.text((x + zb / 2, y + zh / 2 - 1), f"{i + 1:04d}", font=f, fill=(20, 16, 14), anchor="mm")
    im.save(pfad)
    return pfad


def tuer_vorlage():
    """Türblatt: x 0…TB, z 0…TH, y nach vorn. Flächen als Vierecke (Dreiecke doppelt genutzt vermeiden wir)."""
    d, f_ = .014, .004
    v = [(0, 0, 0), (TB, 0, 0), (TB, 0, TH), (0, 0, TH), (0, d - f_, 0), (TB, d - f_, 0), (TB, d - f_, TH), (0, d - f_, TH),
         (f_, d, f_), (TB - f_, d, f_), (TB - f_, d, TH - f_), (f_, d, TH - f_)]
    f = [(0, 1, 2, 3), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0), (4, 8, 9, 5), (5, 9, 10, 6), (6, 10, 11, 7), (7, 11, 8, 4),
         (8, 11, 10, 9)]
    # zwei Schlösser: Achteck-Zylinder aus Vierecken, Deckel aus drei Vierecken
    for cx in (.33 * TB, .67 * TB):
        k = len(v)
        a = np.arange(8) * np.pi / 4 + np.pi / 8
        for y, r in ((d, .0125), (d + .006, .0105)):
            v += [(cx + r * math.cos(q), y, .36 * TH + r * math.sin(q)) for q in a]
        f += [(k + i, k + 8 + i, k + 8 + (i + 1) % 8, k + (i + 1) % 8) for i in range(8)]
        f += [(k + 8, k + 11, k + 10, k + 9), (k + 8, k + 13, k + 12, k + 11), (k + 8, k + 15, k + 14, k + 13)]
    return np.array(v, float), np.array(f)


def zufall(seed):
    return np.random.default_rng(seed)


def _matrix(o, r, n, extra=None):
    N = len(o)
    M = np.zeros((N, 4, 4))
    M[:, :3, 0], M[:, :3, 1], M[:, :3, 2], M[:, :3, 3], M[:, 3, 3] = r, n, (0, 0, 1), o, 1
    return M if extra is None else M @ extra


def _dreh(achse, w):
    w = np.asarray(w, float)
    c, s = np.cos(w), np.sin(w)
    M = np.tile(np.eye(4), (len(w), 1, 1))
    i, j = {"x": (1, 2), "y": (2, 0), "z": (0, 1)}[achse]
    M[:, i, i], M[:, i, j], M[:, j, i], M[:, j, j] = c, -s, s, c
    return M


def _schieb(t):
    t = np.asarray(t, float)
    M = np.tile(np.eye(4), (len(t), 1, 1))
    M[:, :3, 3] = t
    return M


def faecher(offen, seed=5, seit=None):
    """Alle 3.256 Fächer; offen (N,) = Öffnungsgrad 0…1 im Endzustand. seit (N,) = Sekunden seit dem Aufbrechen
    (negativ: noch zu; None: Endzustand). Gibt die Plätze zurück."""
    rng = zufall(seed)
    o, r, n = plaetze()
    N = len(o)
    assert N == ANZAHL, N
    stahl = mat("stahl", (.62, .62, .62), .34, .88, rauschen=(1, 1, 14), attribut="ton", skala=22)
    innen = mat("innen", (.05, .05, .05), .7, .3)
    rahmen = mat("rahmen", (.34, .34, .34), .42, .8, rauschen=(1, 1, 1), skala=9)
    blech = mat("blech", (.55, .55, .55), .3, .92, rauschen=(6, 6, 6), skala=14)
    messing = mat("messing", (.85, .8, .7), .25, .95)
    schild = mat("schild", (1, 1, 1), .5, 0, bild=nummern_bild(os.path.join(HERE, "nummern.png")))
    ton = rng.uniform(.72, 1.1, N)
    # Rahmenraster: Stege zwischen den Fächern als Fläche knapp hinter den Türen, mit Hohlräumen
    tief = .34
    hv, hf = [(0, 0, 0), (TB, 0, 0), (TB, 0, TH), (0, 0, TH), (0, -tief, 0), (TB, -tief, 0), (TB, -tief, TH), (0, -tief, TH)], \
        [(0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0), (4, 7, 6, 5)]
    verteilt("hohl", np.array(hv, float), np.array(hf), _matrix(o, r, n), innen)
    ax, az = TEIL_B - TB, TEIL_H - TH
    sv = np.array([(TB, .001, -az), (TEIL_B, .001, -az), (TEIL_B, .001, TH), (TB, .001, TH), (0, .001, -az), (TB, .001, -az), (TB, .001, 0),
                   (0, .001, 0)], float)
    verteilt("stege", sv, np.array([(0, 3, 2, 1), (4, 7, 6, 5)]), _matrix(o, r, n), rahmen)
    # Türen: Scharnier abwechselnd links; aufgehebelte Türen hängen verbogen, manche fehlen
    offen = np.asarray(offen, float)
    fehlt = (offen > .55) & (rng.random(N) < .16)
    w = offen * rng.uniform(1.35, 2.75, N)
    bieg = np.where(offen > .2, rng.normal(0, .07, N), 0)
    neig = np.where(offen > .2, rng.normal(0, .05, N), 0)
    s_ = np.full(N, 9.0) if seit is None else np.asarray(seit, float)
    u = np.clip(s_ / .16, 0, 1)
    auf_ = np.where(s_ > 0, 1 + 2.4 * (u - 1) ** 3 + 1.4 * (u - 1) ** 2, 0)          # schnappt auf und federt nach
    w, bieg, neig = w * auf_, bieg * u, neig * u
    D = _dreh("z", w) @ _dreh("x", bieg) @ _dreh("y", neig)
    M = _matrix(o, r, n, D)
    da = ~fehlt | (s_ < .55)
    faellt = fehlt & (s_ > 0) & (s_ < .55)                               # abgerissene Tür: fällt nach vorn und dreht sich
    if faellt.any():
        q_ = s_[faellt]
        M[faellt] = _schieb(np.c_[n[faellt, 0] * q_ * 1.1, n[faellt, 1] * q_ * 1.1, -4.9 * q_ ** 2]) @ M[faellt] @ _dreh("x", -7 * q_) @ _dreh("y", 4 * q_)
    tv, tf = tuer_vorlage()
    q = np.arange(len(tf)) >= 10                                         # Schlösser aus Messing
    N1 = int(da.sum())
    t = verteilt("tueren", tv, tf, M[da], [stahl, messing], farbe=ton[da])
    t.data.polygons.foreach_set("material_index", np.tile(q.astype(np.int32), N1))
    # Nummernschilder
    a, b, c, e = .5 * TB - .031, .5 * TB + .031, .66 * TH, .9 * TH
    pv = np.array([(a, .0152, c), (b, .0152, c), (b, .0152, e), (a, .0152, e)])
    nr = np.arange(N)[da]
    s, z = nr % 64, nr // 64
    u0, u1, v1, v0 = s / 64, (s + 1) / 64, 1 - z / 51, 1 - (z + 1) / 51
    uv = np.stack([np.c_[u0, v0], np.c_[u0, v1], np.c_[u1, v1], np.c_[u1, v0]], 1)       # Ecken 0, 3, 2, 1
    verteilt("schilder", pv, np.array([(0, 3, 2, 1)]), M[da], schild, uv=uv.reshape(-1, 2))
    # Kassetten: bei offenen Fächern halb herausgezogen, schief, oder weg
    auf = offen > .5
    los = rng.random(N)
    drin = auf & (los < .34) & (s_ > .02)
    if drin.any():
        kv, kf = kassette_vorlage()
        raus = rng.uniform(-.28, -.02, N)
        kipp = rng.normal(-.05, .09, N) * u
        raus = -.33 + (raus + .33) * u
        K = _matrix(o, r, n, _schieb(np.c_[np.full(N, .01), raus, np.full(N, .006)]) @ _dreh("x", kipp))
        verteilt("kassetten", kv, kf, K[drin], blech)
    return o, r, n, fehlt


def kassette_vorlage(b=TB - .024, t=.32, h=TH - .02, w=.002):
    """Offener Blechkasten: x 0…b, y 0…t (nach vorn), z 0…h."""
    v, f = [], []
    for x0, x1, y0, y1, z0, z1 in ((0, b, 0, t, 0, w), (0, w, 0, t, 0, h), (b - w, b, 0, t, 0, h), (0, b, 0, w, 0, h), (0, b, t - w, t, 0, h)):
        vv, ff = quader_vf(x0, x1, y0, y1, z0, z1)
        f += (ff + len(v)).tolist()
        v += vv.tolist()
    return np.array(v), np.array(f)


# ------------------------------------------------------------------ Papier, Fotos, Schmuckkästchen auf dem Boden
def papier_bild(pfad):
    """Vier Vorlagen nebeneinander: beschriebenes Blatt, Umschlag, Foto, Vordruck."""
    if os.path.exists(pfad):
        return pfad
    from PIL import Image, ImageDraw, ImageFilter
    im = Image.new("RGB", (1024, 360), (232, 228, 218))
    d = ImageDraw.Draw(im)
    rng = zufall(3)
    for y in range(40, 330, 17):
        d.line([(28, y), (28 + int(rng.integers(120, 200)), y)], fill=(70, 66, 62), width=4)
    d.rectangle([256, 0, 511, 359], fill=(206, 196, 176))
    d.line([(256, 0), (384, 190), (512, 0)], fill=(140, 128, 110), width=5)
    d.rectangle([420, 250, 480, 320], fill=(110, 90, 84))
    d.rectangle([512, 0, 767, 359], fill=(238, 236, 230))
    foto = Image.new("L", (216, 300), 60)
    fd = ImageDraw.Draw(foto)
    fd.rectangle([0, 190, 216, 300], fill=100)
    fd.ellipse([70, 60, 140, 140], fill=190)
    fd.rectangle([48, 140, 164, 300], fill=35)
    fd.ellipse([140, 110, 190, 165], fill=170)
    fd.rectangle([128, 165, 204, 300], fill=215)
    im.paste(foto.filter(ImageFilter.GaussianBlur(5)).convert("RGB"), (532, 28))
    d.rectangle([768, 0, 1023, 359], fill=(220, 216, 208))
    for y in range(30, 340, 34):
        d.rectangle([790, y, 1000, y + 22], outline=(90, 84, 80), width=3)
    im.save(pfad)
    return pfad


def haufen(rng, n, x0, x1, y0, y1, dichte_wand=.35):
    """Verteilung am Boden: gleichmäßig plus Haufen an den Wänden; Höhe wächst mit der Dichte."""
    x = rng.uniform(x0, x1, n)
    an = rng.random(n) < dichte_wand
    seite = rng.random(n) < .5
    x[an] = np.where(seite[an], x0 + np.abs(rng.normal(0, .22, an.sum())), x1 - np.abs(rng.normal(0, .22, an.sum())))
    y = rng.uniform(y0, y1, n)
    k = .5 + .5 * np.sin(x * 5.1 + 1.3) * np.sin(y * 3.7)
    rand = np.exp(-np.minimum(np.abs(x - x0), np.abs(x1 - x)) / .3)
    z = rng.random(n) * (.035 + .10 * k * k + .20 * rand)
    return np.clip(x, x0 + .02, x1 - .02), y, z


def truemmer(n_papier, gaenge, seed=9, kassetten=160, dosen=220, tueren=120, muenzen=900, start=None, jetzt=9.0):
    """Papier, Umschläge, Fotos, Blechkassetten, Schmuckdosen, Türen auf dem Boden der angegebenen Gänge [(x0, x1, y0, y1)].
    start(y) = Zeit, zu der das Fach bei y aufgebrochen wird; dann fliegen die Sachen aus der Wand (jetzt = aktuelle Zeit)."""
    frng = zufall(seed + 100)

    def flug(x, y, z, M):
        """Endlage M -> Lage im Flug; noch nicht gestartete Teile verschwinden unter dem Boden."""
        if start is None:
            return M
        k = len(x)
        gang = [g for g in gaenge]
        xl = np.full(k, gang[0][0])
        xr = np.full(k, gang[0][1])
        for g in gang:
            m = (x >= g[0]) & (x <= g[1]) & (y >= g[2]) & (y <= g[3])
            xl[m], xr[m] = g[0], g[1]
        x0 = np.where(np.abs(x - xl) < np.abs(xr - x), xl + .06, xr - .06)
        z0 = frng.uniform(.3, 2.3, k)
        dauer = .28 + .42 * np.sqrt(z0 / 2.3) + frng.uniform(0, .22, k)
        t0 = start(y) + frng.exponential(.16, k)
        u = (jetzt - t0) / dauer
        v = np.clip(u, 0, 1)
        weg = np.c_[(x0 - x) * (1 - v), frng.normal(0, .12, k) * (1 - v), (z0 - z) * (1 - v ** 2)]
        dreh = frng.normal(0, 5, (k, 2)) * (1 - v)[:, None]
        A = _schieb(np.c_[x, y, z]) @ _dreh("x", dreh[:, 0]) @ _dreh("y", dreh[:, 1]) @ _schieb(-np.c_[x, y, z])
        A = _schieb(weg) @ A @ M
        A[u <= 0] = np.diag([1e-4, 1e-4, 1e-4, 1.0])
        A[u <= 0, 2, 3] = -3
        return A
    rng = zufall(seed)
    pap = mat("papier", (1, 1, 1), .85, 0, bild=papier_bild(os.path.join(HERE, "papier.png")), attribut="ton")
    blech = mat("blech_b", (.55, .55, .55), .3, .92, rauschen=(6, 6, 6), skala=14)
    samt = mat("samt", (.10, .10, .10), .9)
    gold = mat("gold", (1, .9, .7), .18, 1)
    stahl = mat("stahl_b", (.6, .6, .6), .35, .9)
    fl = np.array([(b - a) * (d - c) for a, b, c, d in gaenge])
    anteil = fl / fl.sum()

    def orte(n):
        P = [haufen(rng, int(round(n * a)), *g) for a, g in zip(anteil, gaenge)]
        return [np.concatenate(q) for q in zip(*P)]
    # Papier: leicht gewölbtes 3×2-Raster
    x, y, z = orte(n_papier)
    N = len(x)
    gx, gy = np.meshgrid(np.linspace(-.5, .5, 4), np.linspace(-.5, .5, 3))
    pv = np.c_[gx.ravel(), gy.ravel(), np.zeros(12)]
    pf = np.array([(i + 4 * j, i + 1 + 4 * j, i + 5 + 4 * j, i + 4 + 4 * j) for j in range(2) for i in range(3)])
    art = rng.choice(4, N, p=(.42, .26, .17, .15))
    br = np.array((.21, .22, .10, .21))[art] * rng.uniform(.8, 1.05, N)
    ho = np.array((.297, .11, .148, .297))[art] * rng.uniform(.8, 1.05, N)
    S = np.zeros((N, 4, 4))
    S[:, 0, 0], S[:, 1, 1], S[:, 2, 2], S[:, 3, 3] = br, ho, 1, 1
    M = _schieb(np.c_[x, y, z + .004]) @ _dreh("z", rng.uniform(0, 6.283, N)) @ _dreh("x", rng.normal(0, .16, N)) @ _dreh("y", rng.normal(0, .16, N)) @ S
    M = flug(x, y, z, M)
    h = np.c_[pv, np.ones(12)]
    v = np.einsum("nij,kj->nki", M, h)[..., :3]
    woelb = rng.normal(0, .035, (N, 1)) * (pv[:, 0] ** 2 * 4)[None] + rng.normal(0, .02, (N, 1)) * (pv[:, 1] ** 2 * 4)[None]
    v[..., 2] = np.where(v[..., 2] > -1, np.maximum(v[..., 2] + np.abs(woelb), .002), v[..., 2])
    f = (pf[None] + (np.arange(N) * 12)[:, None, None]).reshape(-1, 4)
    uvk = np.c_[gx.ravel() + .5, gy.ravel() + .5][pf]                                    # (6,4,2)
    uv = np.tile(uvk[None], (N, 1, 1, 1))
    uv[..., 0] = (uv[..., 0] * .98 + .01 + art[:, None, None]) / 4
    netz("papier", v.reshape(-1, 3), f, pap, uv=uv.reshape(-1, 2), farbe=np.repeat(rng.uniform(.6, 1.05, N), 6))

    def streuen(name, vv, ff, n, m, hoch=.0, kipp=.5):
        x, y, z = orte(n)
        k = len(x)
        MM = _schieb(np.c_[x, y, z + hoch]) @ _dreh("z", rng.uniform(0, 6.283, k)) @ _dreh("x", rng.normal(0, kipp, k)) @ _dreh("y", rng.normal(0, kipp, k))
        return verteilt(name, vv, ff, flug(x, y, z, MM), m)
    kv, kf = kassette_vorlage()
    streuen("kassetten_boden", kv, kf, kassetten, blech, .04, .4)
    dv, df = kassette_vorlage(.085, .085, .035, .006)
    streuen("dosen", dv, df, dosen, samt, .02, .45)
    tv, tf = tuer_vorlage()
    streuen("tueren_boden", tv[:12], tf[:10], tueren, stahl, .03, .3)
    # Münzen und Ringe
    a = np.arange(12) * np.pi / 6
    mv = np.r_[np.c_[.013 * np.cos(a), .013 * np.sin(a), np.zeros(12)], np.c_[.013 * np.cos(a), .013 * np.sin(a), np.full(12, .003)]]
    mf = [(i, (i + 1) % 12, 12 + (i + 1) % 12, 12 + i) for i in range(12)] + [(12, 13, 14, 15), (12, 15, 16, 17), (12, 17, 18, 19), (12, 19, 20, 21), (12, 21, 22, 23)]
    streuen("muenzen", mv, np.array(mf), muenzen, gold, .01, .35)


# ------------------------------------------------------------------ Raum, Licht, Kamera
def raum(decke=True, vorn=True):
    beton = mat("beton", (.34, .34, .34), .85, 0, rauschen=(1, 1, 1), skala=3.2, beule=.35)
    boden = mat("boden", (.13, .13, .13), .22, 0, rauschen=(1, 1, 1), skala=2.4)
    quader("boden", -B / 2 - .5, B / 2 + .5, 0, T + .5, -.2, 0, boden)
    if decke:
        quader("decke", -B / 2 - .5, B / 2 + .5, 0, T + .5, H, H + .25, beton)
    rahmen = mat("sockel", (.22, .22, .22), .45, .7)
    # Korpus hinter den Fächern, Sockel und Blende oben
    k = .36
    zo = Z0 + REIHEN * TEIL_H
    for name, x0, x1, y0, y1 in (("l", -B / 2 - k, -B / 2, .2, T), ("r", B / 2, B / 2 + k, .2, T), ("h", -B / 2, B / 2, T, T + k)):
        quader("s" + name, x0, x1 - (.001 if name == "l" else 0), y0, y1, 0, Z0 - .012, rahmen)
        quader("o" + name, x0, x1, y0, y1, zo, H, rahmen)
    quader("sm", -RX, RX, 1.9, 1.9 + 28 * TEIL_B, 0, Z0 - .012, rahmen)
    quader("om", -RX, RX, 1.9, 1.9 + 28 * TEIL_B, zo, zo + .05, rahmen)
    for y in (1.88, 1.9 + 28 * TEIL_B):
        quader("stirn", -RX, RX, y, y + .02, 0, zo + .05, rahmen)
    for x in (-B / 2, B / 2 - .26):
        quader("ecke", x, x + .26, T - .02, T + .02, 0, H, rahmen)
    if vorn:
        wand_mit_loch(sichtbeton())
    return beton, boden


def sichtbeton(name="sichtbeton"):
    """Alter Sichtbeton: Flecken, Körnung, Poren, Schalungsfugen, Ankerlöcher und Wasserspuren unter dem Bohrloch."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    n, l = m.node_tree.nodes, m.node_tree.links
    b = n["Principled BSDF"]
    b.inputs["Specular IOR Level"].default_value = .25
    pos = n.new("ShaderNodeNewGeometry").outputs["Position"]
    xyz = n.new("ShaderNodeSeparateXYZ")
    l.new(pos, xyz.inputs["Vector"])

    def rauschen(skala, detail=8, streck=(1, 1, 1)):
        mp = n.new("ShaderNodeMapping")
        mp.inputs["Scale"].default_value = streck
        l.new(pos, mp.inputs["Vector"])
        t = n.new("ShaderNodeTexNoise")
        t.inputs["Scale"].default_value, t.inputs["Detail"].default_value = skala, detail
        l.new(mp.outputs["Vector"], t.inputs["Vector"])
        return t.outputs["Fac"]

    def re(art, a, b_=None, c=None):
        q = n.new("ShaderNodeMath")
        q.operation = art
        for k, v in enumerate((a, b_, c)):
            if v is None:
                continue
            if isinstance(v, (int, float)):
                q.inputs[k].default_value = v
            else:
                l.new(v, q.inputs[k])
        return q.outputs[0]

    def bereich(x, a, e, u, o):
        r = n.new("ShaderNodeMapRange")
        r.clamp = True
        for k, v in zip(("From Min", "From Max", "To Min", "To Max"), (a, e, u, o)):
            r.inputs[k].default_value = v
        l.new(x, r.inputs["Value"])
        return r.outputs["Result"]
    X, Z = xyz.outputs["X"], xyz.outputs["Z"]
    flecken = bereich(rauschen(1.7, 10), .32, .68, .45, 1.22)
    korn = bereich(rauschen(85, 4), .3, .7, .84, 1.12)
    # Poren: Voronoi-Zellen, nur ein Teil davon wird zum Loch
    poren = None
    for skala, r in ((26, .13), (70, .16)):
        v = n.new("ShaderNodeTexVoronoi")
        v.inputs["Scale"].default_value = skala
        l.new(pos, v.inputs["Vector"])
        zufall_ = n.new("ShaderNodeSeparateColor")
        l.new(v.outputs["Color"], zufall_.inputs["Color"])
        gross = re("MULTIPLY", bereich(zufall_.outputs[0], .45, 1.0, 0, 1), r)
        q = bereich(re("SUBTRACT", v.outputs["Distance"], gross), -.02, .02, 0, 1)
        poren = q if poren is None else re("MINIMUM", poren, q)
    # Schalungstafeln 1,10 × 0,62 m mit Fugen, je zwei Ankerlöcher
    fx, fz = re("FRACT", re("ADD", re("DIVIDE", X, 1.10), .12)), re("FRACT", re("ADD", re("DIVIDE", Z, .62), .03))
    fuge = re("MINIMUM", bereich(re("ABSOLUTE", re("SUBTRACT", fx, .5)), .4945, .4975, 1, 0), bereich(re("ABSOLUTE", re("SUBTRACT", fz, .5)), .4915, .4955, 1, 0))
    dx = re("MULTIPLY", re("SUBTRACT", re("ABSOLUTE", re("SUBTRACT", fx, .5)), .30), 1.10)
    dz = re("MULTIPLY", re("SUBTRACT", fz, .5), .62)
    anker = bereich(re("SQRT", re("ADD", re("MULTIPLY", dx, dx), re("MULTIPLY", dz, dz))), .013, .017, 0, 1)
    tafel = n.new("ShaderNodeTexWhiteNoise")
    tafel.noise_dimensions = "2D"
    cb = n.new("ShaderNodeCombineXYZ")
    l.new(re("FLOOR", re("ADD", re("DIVIDE", X, 1.10), .12)), cb.inputs[0])
    l.new(re("FLOOR", re("ADD", re("DIVIDE", Z, .62), .03)), cb.inputs[1])
    l.new(cb.outputs[0], tafel.inputs["Vector"])
    ton = bereich(tafel.outputs["Value"], 0, 1, .74, 1.12)
    # nasse Spuren vom Bohrwasser: senkrechte Streifen unter dem Loch
    lx, lz, r = LOCH
    seitlich = bereich(re("ABSOLUTE", re("SUBTRACT", X, lx)), r * .55, r * 1.25, 1, 0)
    unter = bereich(Z, lz - r * .6, lz + r * .2, 1, 0)
    nass = re("MULTIPLY", re("MULTIPLY", seitlich, unter), bereich(rauschen(7, 5, (3.2, 3.2, .16)), .42, .56, 0, 1))
    hell = re("MULTIPLY", re("MULTIPLY", flecken, korn), re("MULTIPLY", ton, .50))
    hell = re("MULTIPLY", hell, re("MULTIPLY", bereich(poren, 0, 1, .22, 1), re("MULTIPLY", bereich(fuge, 0, 1, .30, 1), bereich(anker, 0, 1, .06, 1))))
    hell = re("MULTIPLY", hell, bereich(nass, 0, 1, 1, .34))
    farbe = n.new("ShaderNodeCombineColor")
    for k in range(3):
        l.new(hell, farbe.inputs[k])
    l.new(farbe.outputs["Color"], b.inputs["Base Color"])
    l.new(bereich(nass, 0, 1, .82, .22), b.inputs["Roughness"])
    hoehe = re("ADD", re("MULTIPLY", rauschen(24, 8), .35), re("ADD", poren, re("ADD", fuge, re("MULTIPLY", anker, 2))))
    bu = n.new("ShaderNodeBump")
    bu.inputs["Strength"].default_value = .55
    bu.inputs["Distance"].default_value = .006
    l.new(hoehe, bu.inputs["Height"])
    l.new(bu.outputs["Normal"], b.inputs["Normal"])
    return m


def wand_mit_loch(material, x0=-B / 2 - .5, x1=B / 2 + .5, z1=H + .25, seiten=64, zackig=.012):
    """Betonwand y −WAND…0 mit rundem Loch; Lochrand leicht ausgebrochen."""
    lx, lz, r = LOCH
    rng = zufall(2)
    a = np.linspace(0, 2 * np.pi, seiten, endpoint=False)
    # äußerer Ring: Strahl vom Lochmittelpunkt bis zur Rechteckkante
    c, s = np.cos(a), np.sin(a)
    tx = np.where(c > 1e-6, (x1 - lx) / np.maximum(c, 1e-6), np.where(c < -1e-6, (x0 - lx) / np.minimum(c, -1e-6), 1e9))
    tz = np.where(s > 1e-6, (z1 - lz) / np.maximum(s, 1e-6), np.where(s < -1e-6, (-.2 - lz) / np.minimum(s, -1e-6), 1e9))
    t = np.minimum(tx, tz)
    ecken = [(x1, z1), (x0, z1), (x0, -.2), (x1, -.2)]
    aussen = np.c_[lx + t * c, lz + t * s]
    for ex, ez in ecken:                                   # nächsten Strahl auf die Ecke ziehen, damit das Rechteck voll ist
        i = np.argmin(np.hypot(aussen[:, 0] - ex, aussen[:, 1] - ez))
        aussen[i] = (ex, ez)
    bruch = np.abs(rng.normal(0, zackig, seiten))
    mitte = np.c_[lx + 1.6 * r * c, lz + 1.6 * r * s]
    ring_v = np.c_[lx + (r + .014 + bruch) * c, lz + (r + .014 + bruch) * s]
    ring_i = np.c_[lx + r * c, lz + r * s]
    V = []
    for R, y in ((aussen, -WAND), (mitte, -WAND), (ring_v, -WAND), (ring_i, -WAND + .02), (ring_i, -.02), (ring_v, 0), (mitte, 0), (aussen, 0)):
        V.append(np.c_[R[:, 0], np.full(seiten, y), R[:, 1]])
    V = np.concatenate(V)
    f = []
    for k in range(7):
        for i in range(seiten):
            j = (i + 1) % seiten
            f.append((k * seiten + i, k * seiten + j, (k + 1) * seiten + j, (k + 1) * seiten + i))
    kern = mat("bohrwand", (.45, .45, .45), .6, 0, rauschen=(1, 26, 1), skala=6, beule=.5)
    o = netz("wand", V, np.array(f), [material, kern])
    idx = np.zeros(len(f), np.int32)
    idx[3 * seiten:4 * seiten] = 1
    o.data.polygons.foreach_set("material_index", idx)
    return o


def lampe(ort, ziel, watt, groesse=.3, hoehe=None, farbe=(1, 1, 1), art="AREA", winkel=60, weich=.3, sichtbar=False):
    l = bpy.data.lights.new("licht", art)
    l.energy = watt
    l.color = farbe
    if art == "AREA":
        l.shape = "RECTANGLE"
        l.size, l.size_y = groesse, hoehe or groesse
    elif art == "SPOT":
        l.spot_size = math.radians(winkel)
        l.spot_blend = weich
        l.shadow_soft_size = groesse
    else:
        l.shadow_soft_size = groesse
    o = bpy.data.objects.new("licht", l)
    o.location = ort
    if ziel is not None:
        o.rotation_euler = (Vector(ziel) - Vector(ort)).to_track_quat("-Z", "Y").to_euler()
    o.visible_camera = sichtbar
    bpy.context.scene.collection.objects.link(o)
    return o


def leuchte(x, y, z=H, laenge=1.3, watt=45, an=True):
    """Leuchtstoffröhre an der Decke: Gehäuse, Röhre (sichtbar hell), Flächenlicht darunter."""
    g = mat("gehaeuse", (.5, .5, .5), .4, .3)
    quader("geh", x - .08, x + .08, y - laenge / 2, y + laenge / 2, z - .05, z, g)
    r = mat("roehre", (1, 1, 1), .3, 0, leuchten=9 if an else 0)
    zylinder("roehre", .018, laenge - .1, r, (x, y, z - .07), "Y", 12)
    if an:
        lampe((x, y, z - .1), (x, y, 0), watt, .16, laenge)


def kamera(ort, ziel, brennweite=24, rollen=0.0, blende=None, schaerfe=None):
    c = bpy.data.cameras.new("kamera")
    c.lens = brennweite
    c.sensor_fit = "VERTICAL"
    c.sensor_height = 36
    c.clip_start = .01
    o = bpy.data.objects.new("kamera", c)
    o.location = ort
    q = (Vector(ziel) - Vector(ort)).to_track_quat("-Z", "Y")
    o.rotation_euler = (q @ Matrix.Rotation(rollen, 3, "Z").to_quaternion()).to_euler()
    if blende:
        c.dof.use_dof = True
        c.dof.aperture_fstop = blende
        c.dof.focus_distance = schaerfe or (Vector(ziel) - Vector(ort)).length
    bpy.context.scene.collection.objects.link(o)
    bpy.context.scene.camera = o
    return o


def tiefe(pfad, b=540, h=960):
    """Exakte Tiefe (Meter, entlang der Blickachse) durch Strahlen auf alle Netze; als .npy (h, b)."""
    from mathutils.bvhtree import BVHTree
    dg = bpy.context.evaluated_depsgraph_get()
    V, F = [], []
    k = 0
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
    R = np.array(cam.matrix_world.to_3x3())
    O = cam.matrix_world.translation
    s = cam.data.sensor_height / cam.data.lens / 2
    out = np.full((h, b), 60.0, np.float32)
    ys = (0.5 - (np.arange(h) + .5) / h) * 2 * s
    xs = ((np.arange(b) + .5) / b - .5) * 2 * s * b / h
    for j in range(h):
        D = np.c_[xs, np.full(b, ys[j]), np.full(b, -1.0)] @ R.T
        for i in range(b):
            hit = bvh.ray_cast(O, D[i])
            if hit[0] is not None:
                out[j, i] = hit[3]                       # D hat Achsenanteil 1: Treffer-Abstand ist auf Länge normiert
    laenge = np.sqrt(xs[None] ** 2 + ys[:, None] ** 2 + 1)
    np.save(pfad, (out / laenge).astype(np.float32))


def punkt2d(p, b=1080, h=1920):
    """Weltpunkt -> Bildpunkt (x, y) in Pixeln des fertigen Bilds."""
    from bpy_extras.object_utils import world_to_camera_view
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
