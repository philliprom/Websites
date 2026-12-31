"""Set „neujahr“: dieselbe Wohnstraße wie in den anderen Folgen (Koordinaten siehe set_strasse.py), aber am Morgen des
1. Januar: Böllerpapier überall, abgebrannte Batterien und Raketen, Luftschlangen, goldene Ballons „2027“, Wimpelkette
„FROHES NEUES JAHR“ quer über die Straße, Schneemann mit Partyhut, Krähe, der Kiosk dunkel und mit Rollläden zu.
Gegenüber fünf Häuser mit Haustüren, die wirklich aufgehen (dahinter warm beleuchtete Flure: hier kommen die Nachbarn
raus). Rechts neben dem letzten Haus die Sackgasse mit dem Müllmann. Weit weg vom Rest: der Gully (Blick von unten).

Straße entlang X, Gehweg y −2,6…0 (z = 0), Fahrbahn y −9,7…−2,7 (z = RZ), Fassaden gegenüber y = −12,3.
Den Qualm (Dunst nach Tiefe) legt render_shot.py darüber, die Rauchballen rauch_* bewegen die Einstellungen.
"""
import math
import os
import random

import bmesh
import bpy
from mathutils import Vector

import props as P
import set_strasse as S
import toon as T
from set_strasse import GEGEN, GEGEN_Y, KIOSK_TUER, TUER_B, TUER_H, dach, fenster, laterne, tanne, tonne

S.TAG, S.STADT, S.MARKT = True, False, False
HERE = os.path.dirname(os.path.abspath(__file__))
A = os.path.join(HERE, "assets")
FONT = os.path.join(A, "fonts", "Nunito-Black.ttf")
RZ = -0.12                          # Oberkante Fahrbahn
LATERNE_HUND = (3.2, -10.0)         # hier ist der Dackel angebunden
DACKEL = (2.35, -9.35)              # Platz des Dackels (auf der Straße vor dem Bordstein)
OMA_TUER = 2                        # Omas Haustür: das Haus direkt gegenüber (GEGEN[2])
TUER_G = [((a + b) / 2, GEGEN_Y) for a, b, *_ in GEGEN]
PLAKAT = (6.35, -0.10, 1.62)        # GUTEN RUTSCH! am Rollladen des Kiosks
ZETTEL = (9.2, -0.10, 1.52)         # 1. JANUAR GESCHLOSSEN an der Kiosktür
GASSE = (19.1, 22.9, 0.0, 8.6)      # Sackgasse x0, x1, y0, y1
GASSE_Z = 0.0
HAUFEN = (20.75, 4.55)              # der zusammengefegte Haufen Böllerpapier
GULLY = (60.0, 40.0)                # Mini-Kulisse: Gully von unten
N_RAUCH = 14
BATTERIEN = [(3.3, -4.3, 15, 5, 4, "#2f62c9"), (5.9, -7.3, -20, 6, 5, "#c22a8a"), (-2.6, -7.0, 40, 4, 4, "#e07a1f"),
             (11.6, -4.4, 8, 5, 5, "#3a9a4a"), (-6.5, -4.0, -12, 6, 4, "#8a35c4"), (15.6, -7.4, 25, 5, 4, "#d9a21c")]


# ------------------------------------------------------------------ Bausteine
def fetzen(name, x0, x1, y0, y1, z, n, seed, gross=1.0, farben=("#d8343f", "#d8343f", "#b3232f", "#e8606a", "#efe4d6")):
    """Böllerpapier: viele kleine, leicht gewellte Schnipsel als eine Mesh je Farbe."""
    rnd = random.Random(seed)
    for k, f in enumerate(farben):
        bm = bmesh.new()
        for _ in range(n // len(farben)):
            x, y = rnd.uniform(x0, x1), rnd.uniform(y0, y1)
            a, b = rnd.uniform(0.018, 0.055) * gross, rnd.uniform(0.012, 0.04) * gross
            w = rnd.uniform(0, math.tau)
            ca, sa = math.cos(w), math.sin(w)
            vs = []
            for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
                px, py = sx * a * rnd.uniform(0.7, 1.1), sy * b * rnd.uniform(0.7, 1.1)
                vs.append(bm.verts.new((x + px * ca - py * sa, y + px * sa + py * ca, z + 0.004 + rnd.random() ** 3 * 0.03 * gross)))
            bm.faces.new(vs)
        bm.normal_update()
        T._obj(f"{name}_{k}", bm, T.mat(f"Fetzen_{f}", f), None, line=0)


def haufen(name, x, y, z, r, h, n, seed, parent=None):
    """Zusammengefegter Haufen aus Böllerpapier (Kegel mit Schnipseln drauf)."""
    rnd = random.Random(seed)
    T.cylinder(f"{name}_kern", r, h, T.mat("Haufen", "#a82531"), loc=(x, y, z + h / 2), parent=parent, line=0.008, segs=22,
               r2=r * 0.25)
    for k, f in enumerate(("#d8343f", "#e8606a", "#efe4d6", "#b3232f", "#ffd23f", "#49c7e8")):
        bm = bmesh.new()
        for _ in range(n // 6):
            u, w = rnd.random() ** 0.6, rnd.uniform(0, math.tau)
            rr = r * (0.25 + 0.80 * u)
            zz = h * (1 - u) + 0.012
            a, b = rnd.uniform(0.03, 0.07), rnd.uniform(0.02, 0.05)
            w2 = rnd.uniform(0, math.tau)
            vs = []
            for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
                px, py = sx * a * math.cos(w2) - sy * b * math.sin(w2), sx * a * math.sin(w2) + sy * b * math.cos(w2)
                vs.append(bm.verts.new((x + rr * math.cos(w) + px, y + rr * math.sin(w) + py, z + zz + rnd.uniform(0, 0.035))))
            bm.faces.new(vs)
        bm.normal_update()
        T._obj(f"{name}_{k}", bm, T.mat(f"Fetzen_{f}", f), parent, line=0)


def rakete(name, loc, rot, farbe, parent=None, s=1.0):
    """Abgebrannte Rakete: Holzstab, verkohlte Hülse, Spitze."""
    e = T.empty(name, loc, parent, rot=rot)
    T.box(f"{name}_stab", (0.012 * s, 0.012 * s, 0.62 * s), T.mat("Raketenstab", "#d8b27a"), loc=(0, 0, 0), parent=e, line=0.002)
    T.cylinder(f"{name}_huelse", 0.024 * s, 0.17 * s, T.mat(f"Rakete_{farbe}", farbe), loc=(0.026 * s, 0, 0.25 * s), parent=e,
               line=0.003, segs=14)
    T.cylinder(f"{name}_russ", 0.0245 * s, 0.05 * s, T.mat("Russ", "#2b2624"), loc=(0.026 * s, 0, 0.175 * s), parent=e, line=0, segs=14)
    T.cylinder(f"{name}_spitze", 0.03 * s, 0.06 * s, T.mat("Raketenspitze", "#f2c230"), loc=(0.026 * s, 0, 0.365 * s), parent=e,
               line=0.003, segs=14, r2=0.002)
    return e


def batterie(name, x, y, z, rot, nx, ny, farbe):
    """Abgebrannte Feuerwerksbatterie: bunter Karton, oben schwarze Rohre, verkohlter Rand, Papierreste."""
    e = T.empty(name, (x, y, z), rot=(0, 0, rot))
    d = 0.078
    w, t, h = nx * d + 0.03, ny * d + 0.03, 0.27
    T.box(f"{name}_karton", (w, t, h), T.mat(f"Batterie_{farbe}", farbe), loc=(0, 0, h / 2), parent=e, line=0.005)
    T.box(f"{name}_russ", (w + 0.004, t + 0.004, 0.05), T.mat("Russ", "#2b2624"), loc=(0, 0, h - 0.02), parent=e, line=0)
    gelb = T.mat("Batterie_stern", "#ffd23f")
    for sy in (-1, 1):                              # Zackenstern und Streifen auf den Seiten
        for j in range(4):
            o = T.box(f"{name}_stern_{sy}_{j}", (0.15, 0.006, 0.045), gelb, loc=(-w * 0.18, sy * (t / 2 + 0.002), h * 0.46),
                      parent=e, line=0)
            o.rotation_euler[1] = math.radians(45 * j)
        T.box(f"{name}_streif_{sy}", (w * 0.36, 0.006, 0.03), T.mat("Batterie_weiss", "#f6f2ea"),
              loc=(w * 0.24, sy * (t / 2 + 0.002), h * 0.52), parent=e, line=0)
        T.box(f"{name}_streifb_{sy}", (w * 0.26, 0.006, 0.02), T.mat("Batterie_weiss", "#f6f2ea"),
              loc=(w * 0.24, sy * (t / 2 + 0.002), h * 0.36), parent=e, line=0)
    rohr, loch = T.mat("Batterie_rohr", "#8a7a68"), T.mat("Batterie_loch", "#0f0d0d")
    for i in range(nx):
        for j in range(ny):
            px, py = (i - (nx - 1) / 2) * d, (j - (ny - 1) / 2) * d
            T.cylinder(f"{name}_rohr_{i}_{j}", 0.033, 0.03, rohr, loc=(px, py, h + 0.012), parent=e, line=0, segs=12)
            T.cylinder(f"{name}_loch_{i}_{j}", 0.026, 0.032, loch, loc=(px, py, h + 0.013), parent=e, line=0, segs=12)
    rnd = random.Random(int(x * 10 + y * 7))
    for j in range(7):                              # hochstehende Papierfetzen
        o = T.box(f"{name}_papier_{j}", (0.05, 0.004, 0.07), T.mat("Fetzen_#d8343f", "#d8343f"),
                  loc=(rnd.uniform(-w / 2, w / 2), rnd.uniform(-t / 2, t / 2), h + 0.045), parent=e, line=0.002)
        o.rotation_euler = (rnd.uniform(-0.8, 0.8), rnd.uniform(-0.6, 0.6), rnd.uniform(0, 3))
    return e


def text3d(name, s, loc, rot, h, material, extrude=0.01, bevel=0.0, line=0.0, parent=None):
    """Buchstaben als Mesh (steht aufrecht, Vorderseite −Y), Höhe h, unten mittig verankert."""
    cu = bpy.data.curves.new(name, "FONT")
    cu.body = s
    cu.font = bpy.data.fonts.load(FONT, check_existing=True)
    cu.size = h / 0.705
    cu.extrude, cu.bevel_depth, cu.bevel_resolution = extrude, bevel, 3
    cu.align_x = "CENTER"
    tmp = bpy.data.objects.new(name + "_kurve", cu)
    bpy.context.scene.collection.objects.link(tmp)
    bpy.context.view_layer.update()
    me = bpy.data.meshes.new_from_object(tmp.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    bpy.data.objects.remove(tmp, do_unlink=True)
    while me.uv_layers:
        me.uv_layers.remove(me.uv_layers[0])
    me.materials.clear()
    me.materials.append(material)
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    e = T.empty(name + "_e", loc, parent, rot=rot)
    ob.parent = e
    ob.rotation_euler = (math.radians(90), 0, 0)
    if line:
        T.outline(ob, line)
    return e


def luftschlange(name, p0, p1, farbe, tief=0.3, r=0.05, n=60, windungen=9):
    """Papierschlange zwischen zwei Punkten (Spirale mit Durchhang)."""
    m = T.mat(f"Luftschlange_{farbe}", farbe)
    p0, p1 = Vector(p0), Vector(p1)
    ax = (p1 - p0).normalized()
    q1 = ax.cross(Vector((0, 0, 1)))
    q1 = q1.normalized() if q1.length > 0.05 else Vector((1, 0, 0))
    q2 = ax.cross(q1).normalized()
    pts = []
    for k in range(n + 1):
        u = k / n
        a = math.tau * windungen * u
        pts.append(p0.lerp(p1, u) + Vector((0, 0, -tief * math.sin(math.pi * u))) + (q1 * math.cos(a) + q2 * math.sin(a)) * r)
    for k in range(n):
        P._stab(f"{name}_{k}", pts[k], pts[k + 1], 0.009, m, None, 0)


def wimpel(name, text, p0, p1, farben, tief=0.5, gr=0.62):
    """Wimpelkette quer über die Straße: je Buchstabe ein Wimpel (Vorderseite quer zur Kette, Blick −X)."""
    p0, p1 = Vector(p0), Vector(p1)
    n = len(text)
    pts = [p0.lerp(p1, (k + 0.5) / n) + Vector((0, 0, -tief * math.sin(math.pi * (k + 0.5) / n))) for k in range(n)]
    seil = T.mat("Wimpelseil", "#e9e6df")
    for a, b in zip([p0] + pts, pts + [p1]):
        P._stab(f"{name}_seil_{a.y:.2f}", a, b, 0.012, seil, None, 0)
    weiss = T.mat("Wimpel_schrift", "#fbfaf4")
    for k, (z, q) in enumerate(zip(text, pts)):
        if z == " ":
            continue
        f = farben[k % len(farben)]
        T.box(f"{name}_tuch_{k}", (0.02, gr * 0.86, gr * 1.12), T.mat(f"Wimpel_{f}", f), loc=(q.x, q.y, q.z - gr * 0.56),
              line=0.01)
        text3d(f"{name}_b_{k}", z, (q.x - 0.016, q.y, q.z - gr * 0.92), (0, 0, -90), gr * 0.7, weiss, extrude=0.004)


def kraehe(name, loc, rot=0.0):
    """Krähe (Blick −Y): Körper, Kopf (Drehpunkt), Flügel (Drehpunkte)."""
    sw, gr = T.mat("Kraehe", "#23242c"), T.mat("Kraehe_schnabel", "#4a4a52")
    root = T.empty(name, loc, rot=(0, 0, rot))
    o = T.ellipsoid(f"{name}_koerper", (0.15, 0.3, 0.16), sw, loc=(0, 0.02, 0.16), parent=root, line=0.004)
    o.rotation_euler[0] = math.radians(-18)
    T.box(f"{name}_schwanz", (0.09, 0.2, 0.02), sw, loc=(0, 0.22, 0.13), parent=root, line=0.004)
    kopf = T.empty(f"{name}_kopf", (0, -0.12, 0.25), root)
    T.ellipsoid(f"{name}_schaedel", (0.12, 0.13, 0.12), sw, parent=kopf, line=0.004)
    T.cylinder(f"{name}_schnabel", 0.024, 0.1, gr, loc=(0, -0.1, -0.005), parent=kopf, line=0.003, axis="Y", segs=10, r2=0.004)
    for sx in (-1, 1):
        T.ellipsoid(f"{name}_auge_{sx}", (0.012, 0.024, 0.024), T.mat("Kraehe_auge", "#f4f1e6"), loc=(sx * 0.055, -0.03, 0.02),
                    parent=kopf, line=0)
        T.box(f"{name}_bein_{sx}", (0.012, 0.012, 0.1), gr, loc=(sx * 0.035, 0.0, 0.05), parent=root, line=0)
        fl = T.empty(f"{name}_fluegel_{'r' if sx < 0 else 'l'}", (sx * 0.065, 0.02, 0.2), root)
        T.box(f"{name}_fluegel_{sx}_f", (0.3, 0.17, 0.018), sw, loc=(sx * 0.15, 0.03, 0), parent=fl, line=0.004)
        fl.scale = (0.12, 1, 1)
    return root


def schneemann(x, y, z):
    """Schneemann, schon etwas angetaut: Partyhut, Luftschlange, eine Rakete als Arm, rußige Knöpfe."""
    w = T.mat("H_schnee", "#eef3fa")
    for k, (r, zz) in enumerate(((0.44, 0.34), (0.32, 0.88), (0.22, 1.29))):
        T.ellipsoid(f"nj_schneemann_{k}", (2 * r, 2 * r, 1.85 * r), w, loc=(x + 0.02 * k, y, z + zz), line=0.009)
    ko = T.mat("Kohle", "#23211f")
    for k, zz in enumerate((0.75, 0.9, 1.04)):
        T.ellipsoid(f"nj_schneemann_knopf_{k}", (0.05, 0.05, 0.05), ko, loc=(x + 0.02, y - 0.31 + 0.02 * abs(k - 1), z + zz), line=0)
    for sx in (-1, 1):
        T.ellipsoid(f"nj_schneemann_auge_{sx}", (0.045, 0.04, 0.045), ko, loc=(x + 0.04 + sx * 0.08, y - 0.195, z + 1.34), line=0)
    T.cylinder("nj_schneemann_nase", 0.032, 0.2, T.mat("Moehre", "#f08a24"), loc=(x + 0.04, y - 0.29, z + 1.28), line=0.004,
               axis="Y", segs=12, r2=0.003)
    e = T.empty("nj_schneemann_hut", (x + 0.05, y, z + 1.44), rot=(0, 14, 0))
    T.cylinder("nj_schneemann_hut_k", 0.12, 0.28, T.mat("Partyhut_#ff8ad0", "#ff8ad0"), loc=(0, 0, 0.14), parent=e, line=0.006,
               segs=18, r2=0.005)
    for j in range(2):
        T.cylinder(f"nj_schneemann_hut_{j}", 0.105 - 0.045 * j, 0.03, T.mat("Partyhut_#49c7e8", "#49c7e8"), loc=(0, 0, 0.06 + 0.1 * j),
                   parent=e, line=0, segs=18)
    rakete("nj_schneemann_arm_l", (x + 0.42, y - 0.02, z + 1.02), (0, 58, 0), "#2f62c9", s=0.9)
    rakete("nj_schneemann_arm_r", (x - 0.38, y - 0.02, z + 1.02), (0, -62, 0), "#d8343f", s=0.9)


def rauchmat(name, farbe, alpha):
    m = T.mat(name, farbe)
    m.diffuse_color = (*m.diffuse_color[:3], alpha)
    return m


def kiste(name, x, y, z, s, rot, offen=True):
    """Pappkarton vom Feuerwerk (leer, Deckel offen)."""
    e = T.empty(name, (x, y, z), rot=(0, 0, rot))
    k = T.mat("Karton", "#c49a62")
    T.box(f"{name}_k", (s, s * 0.7, s * 0.55), k, loc=(0, 0, s * 0.275), parent=e, line=0.005)
    if offen:
        T.box(f"{name}_innen", (s * 0.94, s * 0.64, 0.01), T.mat("Karton_innen", "#6e5232"), loc=(0, 0, s * 0.55 + 0.004), parent=e, line=0)
        for sy in (-1, 1):
            o = T.box(f"{name}_klappe_{sy}", (s, s * 0.34, 0.012), k, loc=(0, sy * s * 0.5, s * 0.6), parent=e, line=0.004)
            o.rotation_euler[0] = math.radians(sy * 32)


# ------------------------------------------------------------------ Häuser
def haus_offen(k, x0, x1, hh, farbe, tiefe=8.0):
    """Haus gegenüber mit echter Türöffnung und warm beleuchtetem Flur (Fassade nach +Y). Türblatt: beweglich()."""
    y, name = GEGEN_Y, f"nj_geg_{k}"
    m = T.mat(f"S_fassade_{farbe}", farbe)
    xm = (x0 + x1) / 2
    for nm, a, b, z0, z1 in (("l", x0, xm - 0.55, 0, hh), ("r", xm + 0.55, x1, 0, hh), ("o", xm - 0.55, xm + 0.55, 2.15, hh)):
        T.box(f"{name}_{nm}", (b - a, 0.3, z1 - z0), m, loc=((a + b) / 2, y - 0.15, (z0 + z1) / 2), line=0)
    T.box(f"{name}_hinten", (x1 - x0, tiefe - 2.3, hh), m, loc=(xm, y - 2.3 - (tiefe - 2.3) / 2, hh / 2), line=0.012)
    for sx, x in ((-1, x0), (1, x1)):
        T.box(f"{name}_seite_{sx}", (0.1, 2.3, hh), m, loc=(x - sx * 0.05, y - 1.15, hh / 2), line=0)
    warm, warm2 = T.mat("F_flurwand", "#ffcf87"), T.mat("F_flurseite", "#e8a860")
    T.box(f"{name}_flur_h", (1.3, 0.06, 2.2), warm, loc=(xm, y - 2.2, 1.1), line=0)
    T.box(f"{name}_flur_b", (1.1, 2.2, 0.04), T.mat("F_flurboden2", "#9a6a42"), loc=(xm, y - 1.1, 0.0), line=0)
    T.box(f"{name}_flur_d", (1.3, 2.2, 0.06), warm2, loc=(xm, y - 1.1, 2.18), line=0)
    for sx in (-1, 1):
        T.box(f"{name}_flur_s{sx}", (0.06, 2.0, 2.2), warm2, loc=(xm + sx * 0.6, y - 1.25, 1.1), line=0)
    T.box(f"{name}_sockel", (x1 - x0 + 0.02, 0.06, 0.5), T.mat("S_sockel", "#8d8a84"), loc=(xm, y + 0.0, 0.25), line=0) if False else None
    n = 0
    for j in (1, 2, 3):
        fx = x0 + (x1 - x0) * j / 4
        for z in (hh * 0.68, 1.75):
            if z == 1.75 and j == 2:
                continue
            fenster(f"{name}_f_{n}", fx, y, z, 1.1, 1.3, front=1)
            n += 1
    zarge = T.mat("S_zarge", "#f4f2ec")
    T.box(f"{name}_zarge_o", (1.34, 0.1, 0.12), zarge, loc=(xm, y + 0.03, 2.2), line=0.006)
    for sx in (-1, 1):
        T.box(f"{name}_zarge_{sx}", (0.12, 0.1, 2.15), zarge, loc=(xm + sx * 0.6, y + 0.03, 1.075), line=0.006)
    T.box(f"{name}_vordach", (1.7, 0.8, 0.08), T.mat("S_vordach", "#5a5f6e"), loc=(xm, y + 0.4, 2.55), line=0.008)
    T.box(f"{name}_vordachschnee", (1.66, 0.76, 0.06), T.mat("H_schnee", "#eef3fa"), loc=(xm, y + 0.4, 2.62), line=0.006)
    T.box(f"{name}_lampe", (0.15, 0.1, 0.2), T.mat("L_lampe", "#fff2c4"), loc=(xm + 0.85, y + 0.07, 2.2), line=0.005)
    T.box(f"{name}_matte", (0.9, 0.55, 0.02), T.mat("S_matte", "#7a5c3e"), loc=(xm, y + 0.38, 0.01), line=0.004)
    dach(name, x0, x1, y, y - tiefe, hh, front=1)


TUER_FARBEN = ("#6b3b2a", "#2f4f6b", "#7a2a2a", "#3d5a3a", "#4a3b5e")


def ladenhaus():
    """Kiosk: Rollläden zu, Schild aus, Plakat GUTEN RUTSCH!, Zettel an der Tür, Automat mit aufgesprungener Klappe."""
    kf = T.mat("S_kioskhaus", "#f2d2a0")
    T.box("nj_kiosk_koerper", (6.9, 8.0, 7.0), kf, loc=(7.55, 4.0, 3.5), line=0.012)
    for k, fx in enumerate((5.6, 7.6, 9.6)):
        fenster(f"nj_kiosk_f2_{k}", fx, 0.0, 4.8, 1.1, 1.3)
    dach("nj_kiosk", 4.1, 11.0, 0.0, 8.0, 7.0)
    T.plane("nj_kiosk_schild", (4.2, 1.02), T.mat("S_kioskschild", "#ffffff", tex=os.path.join(A, "kiosk_schild_aus.png")),
            loc=(7.1, -0.07, 3.50))                  # über der Markise, unter den Fenstern: ganz lesbar
    rm = T.mat("S_kioskrahmen", "#2b2d33")
    T.box("nj_kiosk_fensterrahmen", (3.3, 0.06, 2.4), rm, loc=(6.35, -0.01, 1.35), line=0.008)
    T.box("nj_kiosk_tuerrahmen", (1.24, 0.06, 2.34), rm, loc=(9.2, -0.01, 1.17), line=0.008)
    lam, fu = T.mat("Rollo", "#9ea6b2"), T.mat("Rollo_fuge", "#6d7582")
    for nm, xm, w, z0, z1 in (("f", 6.35, 3.1, 0.25, 2.45), ("t", 9.2, 1.02, 0.03, 2.2)):
        T.box(f"nj_rollo_{nm}", (w, 0.05, z1 - z0), lam, loc=(xm, -0.045, (z0 + z1) / 2), line=0.004)
        for j in range(int((z1 - z0) / 0.11)):
            T.box(f"nj_rollo_{nm}_{j}", (w, 0.052, 0.014), fu, loc=(xm, -0.0455, z0 + 0.11 * (j + 1)), line=0)
        T.box(f"nj_rollo_{nm}_griff", (0.2, 0.04, 0.04), T.mat("Rollo_griff", "#4c525d"), loc=(xm, -0.09, z0 + 0.09), line=0.003)
    px, py, pz = PLAKAT
    T.box("nj_plakat_rand", (1.16, 0.012, 1.5), T.mat("Papier_rand", "#e8e4d8"), loc=(px, py + 0.012, pz), line=0.005)
    T.plane("nj_plakat", (1.12, 1.46), T.mat("Plakat_rutsch", "#ffffff", tex=os.path.join(A, "guten_rutsch.png")), loc=(px, py, pz))
    for sx in (-1, 1):
        o = T.box(f"nj_plakat_klebe_{sx}", (0.2, 0.008, 0.06), T.mat("Klebestreifen", "#e8d9a0"), loc=(px + sx * 0.54, py - 0.006, pz + 0.72), line=0)
        o.rotation_euler[1] = math.radians(sx * 38)
    zx, zy, zz = ZETTEL
    T.box("nj_zettel_rand", (0.8, 0.014, 0.62), T.mat("Karton", "#c49a62"), loc=(zx, zy + 0.012, zz), line=0.005)
    T.plane("nj_zettel", (0.78, 0.6), T.mat("Zettel_zu", "#ffffff", tex=os.path.join(A, "geschlossen.png")), loc=(zx, zy, zz))
    rot, weiss = T.mat("S_markise_rot", "#d8343f"), T.mat("S_markise_weiss", "#f6f2ea")
    for k in range(12):
        o = T.box(f"nj_markise_{k}", (0.42, 1.3, 0.05), rot if k % 2 == 0 else weiss, line=0.004, loc=(4.9 + k * 0.42, -0.6, 2.65))
        o.rotation_euler[0] = math.radians(22)       # fällt nach außen ab
        T.box(f"nj_markise_kante_{k}", (0.42, 0.03, 0.22), rot if k % 2 == 0 else weiss, line=0.004, bevel=0.012, loc=(4.9 + k * 0.42, -1.215, 2.30))
    # Kaugummiautomat zwischen Fenster und Tür: Klappe aufgesprungen, Kugeln auf dem Gehweg
    ax = 8.28
    T.box("nj_automat", (0.42, 0.2, 0.62), T.mat("Automat", "#c22a34"), loc=(ax, -0.12, 1.25), line=0.006, bevel=0.02)
    T.box("nj_automat_innen", (0.34, 0.02, 0.3), T.mat("Automat_innen", "#3a1a1c"), loc=(ax, -0.225, 1.33), line=0)
    o = T.box("nj_automat_klappe", (0.36, 0.02, 0.32), T.mat("Automat_klappe", "#e0e4ea"), loc=(ax + 0.24, -0.34, 1.2), line=0.005)
    o.rotation_euler = (0.2, 0.5, 1.1)
    rnd = random.Random(8)
    for k in range(46):
        f = ("#e8483f", "#ffd23f", "#49b06a", "#4f7fd9", "#ff8ad0", "#f6f2ea")[k % 6]
        T.ellipsoid(f"nj_kaugummi_{k}", (0.045, 0.045, 0.045), T.mat(f"Kaugummi_{f}", f), line=0.002, segs=8, rings=6,
                    loc=(ax + rnd.gauss(0, 0.45), -0.55 + rnd.gauss(-0.3, 0.35), 0.022))


def gasse():
    """Sackgasse zwischen den Häusern: Backsteinmauern, Schild, Tonnen, Kehrwagen, der Haufen Böllerpapier."""
    x0, x1, y0, y1 = GASSE
    zie, fug = T.mat("Ziegel", "#b5654a"), T.mat("Ziegel_fuge", "#8d4a36")
    T.box("nj_gasse_boden", (x1 - x0 + 0.2, y1 + 0.4, 0.1), T.mat("Gasse_boden", "#a7a9ae"), loc=((x0 + x1) / 2, y1 / 2, -0.054), line=0)      # knapp unter dem Gehweg, sonst flimmert die Überlappung
    for k in range(9):
        T.box(f"nj_gasse_fuge_{k}", (x1 - x0, 0.03, 0.004), T.mat("Gasse_fuge", "#8b8e95"), loc=((x0 + x1) / 2, 0.9 * k + 0.5, 0.001), line=0)
    T.box("nj_mauer_h", (x1 - x0 + 0.6, 0.3, 3.3), zie, loc=((x0 + x1) / 2, y1 + 0.15, 1.65), line=0.012)
    T.box("nj_mauer_r", (0.3, y1 + 0.3, 3.3), zie, loc=(x1 + 0.15, y1 / 2, 1.65), line=0.012)
    for j in range(11):                                # Fugen
        z = 0.3 * j + 0.15
        T.box(f"nj_mauer_h_l{j}", (x1 - x0, 0.31, 0.022), fug, loc=((x0 + x1) / 2, y1 + 0.146, z), line=0)
        T.box(f"nj_mauer_r_l{j}", (0.31, y1, 0.022), fug, loc=(x1 + 0.146, y1 / 2, z), line=0)
        for i in range(7):
            T.box(f"nj_mauer_h_s{j}_{i}", (0.022, 0.312, 0.29), fug, loc=(x0 + 0.3 + 0.6 * i + 0.3 * (j % 2), y1 + 0.145, z + 0.15), line=0)
        for i in range(14):
            T.box(f"nj_mauer_r_s{j}_{i}", (0.312, 0.022, 0.29), fug, loc=(x1 + 0.145, 0.3 + 0.6 * i + 0.3 * (j % 2), z + 0.15), line=0)
    for nm, sz, lc in (("h", (x1 - x0 + 0.7, 0.42, 0.12), ((x0 + x1) / 2, y1 + 0.15, 3.36)), ("r", (0.42, y1 + 0.4, 0.12), (x1 + 0.15, y1 / 2, 3.36))):
        T.box(f"nj_mauer_abdeck_{nm}", sz, T.mat("Mauer_abdeck", "#c9c5bc"), loc=lc, line=0.008)
        T.box(f"nj_mauer_schnee_{nm}", (sz[0] - 0.04, sz[1] - 0.04, 0.07), T.mat("H_schnee", "#eef3fa"), loc=(lc[0], lc[1], 3.45), line=0.006)
    # Schild „Sackgasse“ (Verkehrszeichen) an der Rückwand, an der Hauswand links Fallrohr und Lampe
    T.box("nj_sackschild_rand", (1.20, 0.03, 1.20), T.mat("Schild_weiss", "#f6f6f2"), loc=(21.75, y1 - 0.04, 2.45), line=0.008, bevel=0.03)
    T.plane("nj_sackschild", (1.15, 1.15), T.mat("Sackgasse_schild", "#ffffff", tex=os.path.join(A, "sackgasse.png")), loc=(21.75, y1 - 0.06, 2.45))
    T.cylinder("nj_fallrohr", 0.06, 6.8, T.mat("Fallrohr", "#8f98a4"), loc=(x0 + 0.02, 3.2, 3.4), line=0.006)
    T.box("nj_gassenlampe", (0.16, 0.2, 0.26), T.mat("L_lampe", "#fff2c4"), loc=(x0 + 0.02, 5.6, 2.5), line=0.006)
    for k, (x, y, c, r) in enumerate(((19.75, 7.75, "#4a4f57", 6), (20.55, 7.8, "#2c5aa8", -4), (21.35, 7.8, "#8a5a2c", 3))):
        tonne(f"nj_gtonne_{k}", x, y, c).rotation_euler[2] = math.radians(180 + r)
    kiste("nj_gkiste_0", 22.35, 7.9, 0, 0.62, 12)
    kiste("nj_gkiste_1", 22.4, 7.05, 0, 0.5, -20)
    kiste("nj_gkiste_2", 19.6, 6.7, 0, 0.42, 30)
    # Kehrwagen des Müllmanns (orange, zwei Räder, Schaufel)
    w = T.empty("nj_kehrwagen", (22.2, 5.2, 0), rot=(0, 0, -28))
    ora = T.mat("Kehrwagen", "#ff7a1a")
    T.cylinder("nj_kehrwagen_t", 0.27, 0.78, ora, loc=(0, 0, 0.55), parent=w, line=0.008, r2=0.32)
    T.cylinder("nj_kehrwagen_rand", 0.335, 0.05, T.mat("Kehrwagen_rand", "#c95a0c"), loc=(0, 0, 0.95), parent=w, line=0.005)
    T.box("nj_kehrwagen_streif", (0.5, 0.02, 0.07), T.mat("Warnstreif", "#f4f4ee"), loc=(0, -0.3, 0.62), parent=w, line=0)
    P._stab("nj_kehrwagen_griff_l", (-0.25, 0.25, 0.5), (-0.25, 0.55, 1.12), 0.02, T.mat("Rohr_grau", "#7a828d"), w, 0.004)
    P._stab("nj_kehrwagen_griff_r", (0.25, 0.25, 0.5), (0.25, 0.55, 1.12), 0.02, T.mat("Rohr_grau", "#7a828d"), w, 0.004)
    P._stab("nj_kehrwagen_griff_q", (-0.25, 0.55, 1.12), (0.25, 0.55, 1.12), 0.024, T.mat("Griff_schwarz", "#22242a"), w, 0.004)
    for sx in (-1, 1):
        T.cylinder(f"nj_kehrwagen_rad_{sx}", 0.17, 0.06, T.mat("S_rad", "#1b1b1e"), loc=(sx * 0.33, 0.05, 0.17), parent=w, line=0.005, axis="X", segs=20)
        T.cylinder(f"nj_kehrwagen_nabe_{sx}", 0.06, 0.07, T.mat("Rohr_grau", "#7a828d"), loc=(sx * 0.33, 0.05, 0.17), parent=w, line=0, axis="X", segs=12)
    for k in range(7):                                 # Raketenstäbe schauen aus der Tonne
        a = k * 0.9
        rakete(f"nj_kehrwagen_rakete_{k}", (22.2 + 0.12 * math.cos(a), 5.2 + 0.12 * math.sin(a), 1.12), (14 * math.sin(a), 14 * math.cos(a), 0),
               ("#2f62c9", "#d8343f", "#3a9a4a")[k % 3])
    haufen("nj_haufen", HAUFEN[0], HAUFEN[1], 0.0, 0.62, 0.42, 420, 5)
    fetzen("nj_gasse_fetzen", x0 + 0.1, x1 - 0.1, 0.0, 4.4, 0.0, 420, 21)
    fetzen("nj_gasse_fetzen2", x0 + 0.1, x1 - 0.1, 5.6, 8.3, 0.0, 60, 22)


def gully():
    """Mini-Kulisse: Schacht mit Gitter, Blick von unten nach oben (die Kamera steht im Schacht)."""
    gx, gy = GULLY
    be = T.mat("Schacht", "#5d5a58")
    b = 0.62
    for nm, sz, lc in (("l", (0.5, 2.2, 1.6), (gx - b / 2 - 0.25, gy, -0.8)), ("r", (0.5, 2.2, 1.6), (gx + b / 2 + 0.25, gy, -0.8)),
                       ("v", (b, 0.5, 1.6), (gx, gy - 0.31 - 0.25, -0.8)), ("h", (b, 0.5, 1.6), (gx, gy + 0.31 + 0.25, -0.8))):
        T.box(f"nj_schacht_{nm}", sz, be, loc=lc, line=0.004)
    for j in range(5):
        T.box(f"nj_schacht_ring_{j}", (b + 0.004, 0.62 + 0.004, 0.02), T.mat("Schacht_ring", "#4a4745"), loc=(gx, gy, -0.25 - 0.28 * j), line=0) if False else None
    ei = T.mat("Gitter", "#33363d")
    for k in range(5):
        T.box(f"nj_gitter_{k}", (0.026, 0.62, 0.05), ei, loc=(gx - 0.28 + 0.14 * k, gy, -0.03), line=0.004)
    for sy in (-1, 1):
        T.box(f"nj_gitter_q{sy}", (0.62, 0.03, 0.05), ei, loc=(gx, gy + sy * 0.21, -0.035), line=0.004)
    rnd = random.Random(3)
    for k in range(12):                                 # Papierfetzen hängen im Gitter
        o = T.box(f"nj_gitter_fetzen_{k}", (0.05, 0.03, 0.003), T.mat("Fetzen_#d8343f", "#d8343f"),
                  loc=(gx + rnd.choice((-1, 1)) * rnd.uniform(0.17, 0.28), gy + rnd.uniform(-0.28, 0.28), 0.0), line=0.002)
        o.rotation_euler = (rnd.uniform(-0.5, 0.5), rnd.uniform(-0.5, 0.5), rnd.uniform(0, 3))
    # Häuserkanten ringsum, damit der Himmel nicht leer ist
    T.box("nj_schacht_haus_l", (4.0, 14.0, 7.0), T.mat("S_kioskhaus", "#f2d2a0"), loc=(gx - 6.0, gy + 2.0, 3.5), line=0.02)
    T.box("nj_schacht_haus_r", (4.0, 14.0, 8.0), T.mat("S_fassade_rechts", "#d9c9e6"), loc=(gx + 6.4, gy + 1.0, 4.0), line=0.02)


def bauen():
    geh, fuge = T.mat("H_gehweg", "#b8bec8"), T.mat("H_fuge", "#9aa1ac")
    for nm, y in (("a", -1.3), ("g", -11.0)):
        T.box(f"nj_gehweg_{nm}", (70, 2.6, 0.12), geh, loc=(0, y, -0.06), line=0)
        for k in range(-34, 35):
            T.box(f"nj_fuge_{nm}_{k}", (0.03, 2.6, 0.005), fuge, loc=(k * 1.0, y, 0.0), line=0)
    bord = T.mat("S_bord", "#e0ddd6")
    T.box("nj_bord", (70, 0.16, 0.18), bord, loc=(0, -2.66, -0.05), line=0.006)
    T.box("nj_bord_g", (70, 0.16, 0.18), bord, loc=(0, -9.74, -0.05), line=0.006)
    T.box("nj_fahrbahn", (70, 7.2, 0.1), T.mat("S_asphalt", "#5a5d64"), loc=(0, -6.2, RZ - 0.05), line=0)
    schnee = T.mat("H_schnee", "#eef3fa")
    rnd = random.Random(12)
    for k in range(26):                                 # Schneereste am Rand (flache Hügel)
        y = -2.98 if k % 2 else -9.42
        T.ellipsoid(f"nj_schneerest_{k}", (rnd.uniform(0.9, 2.4), rnd.uniform(0.35, 0.6), rnd.uniform(0.12, 0.3)), schnee,
                    loc=(rnd.uniform(-22, 30), y, RZ), line=0.006, segs=18, rings=8)
    weiss = T.mat("S_linie", "#e6e6e0")
    for k in range(-11, 12):
        T.box(f"nj_linie_{k}", (1.6, 0.13, 0.006), weiss, loc=(k * 3.0, -6.2, RZ + 0.002), line=0)
    for k, (x, y, r) in enumerate(((1.2, -5.6, 0.5), (4.1, -6.5, 0.7), (-1.4, -4.6, 0.45), (8.4, -5.3, 0.65), (13.1, -6.1, 0.6), (-4.6, -6.3, 0.6))):
        T.cylinder(f"nj_brandfleck_{k}", r, 0.004, T.mat("Brandfleck", "#43454b"), loc=(x, y, RZ + 0.008), line=0, segs=20)
        T.cylinder(f"nj_brandfleck2_{k}", r * 0.55, 0.005, T.mat("Brandfleck2", "#2f3036"), loc=(x + 0.08, y, RZ + 0.0095), line=0, segs=18)
    # sein Haus (Haustür beweglich)
    farbe = T.mat("S_haus", "#efe1c6")
    x0, x1, hh, tb, th = -4.0, 4.0, 7.2, TUER_B, TUER_H
    T.box("nj_haus_l", (-tb / 2 - x0, 0.3, hh), farbe, loc=((x0 - tb / 2) / 2, 0.15, hh / 2), line=0)
    T.box("nj_haus_r", (x1 - tb / 2, 0.3, hh), farbe, loc=((x1 + tb / 2) / 2, 0.15, hh / 2), line=0)
    T.box("nj_haus_o", (tb, 0.3, hh - th), farbe, loc=(0, 0.15, (hh + th) / 2), line=0)
    T.box("nj_haus_koerper", (x1 - x0, 5.3, hh), farbe, loc=(0, 5.35, hh / 2), line=0.012)
    T.box("nj_flur_boden", (tb, 2.2, 0.05), T.mat("F_flurboden", "#7a5a40"), loc=(0, 1.2, 0.0), line=0)
    T.box("nj_flur_hinten", (2.0, 0.1, th), T.mat("F_flur", "#6e5a48"), loc=(0, 2.3, th / 2), line=0)
    for sx in (-1, 1):
        T.box(f"nj_flur_seite_{sx}", (0.1, 2.2, th), T.mat("F_flur", "#6e5a48"), loc=(sx * (tb / 2 + 0.05), 1.2, th / 2), line=0)
        T.box(f"nj_zarge_{sx}", (0.12, 0.1, th), T.mat("S_zarge", "#f4f2ec"), loc=(sx * (tb / 2 + 0.06), -0.03, th / 2), line=0.006)
    T.box("nj_zarge_o", (tb + 0.24, 0.1, 0.12), T.mat("S_zarge", "#f4f2ec"), loc=(0, -0.03, th + 0.06), line=0.006)
    T.box("nj_vordach", (1.8, 0.9, 0.08), T.mat("S_vordach", "#5a5f6e"), loc=(0, -0.45, th + 0.45), line=0.008)
    T.box("nj_vordachschnee", (1.76, 0.86, 0.07), schnee, loc=(0, -0.45, th + 0.52), line=0.006)
    T.box("nj_fussmatte", (0.9, 0.55, 0.02), T.mat("S_matte", "#7a5c3e"), loc=(0, -0.45, 0.01), line=0.004)
    fenster("nj_haus_f1_0", -2.4, 0.0, 1.75, 1.1, 1.3)
    fenster("nj_haus_f1_1", 2.4, 0.0, 1.75, 1.1, 1.3)
    for k, fx in enumerate((-2.4, 0.0, 2.4)):
        fenster(f"nj_haus_f2_{k}", fx, 0.0, 4.9, 1.1, 1.3)
    dach("nj_haus", x0, x1, 0.0, 8.0, hh)
    for nm, a, b, hh2, col, xs in (("nachbar", -12.0, -4.05, 7.6, "#cddbe6", (-10.0, -8.0, -6.0)),
                                   ("rechts", 11.05, 19.0, 7.4, "#d9c9e6", (13.0, 15.0, 17.0)),
                                   ("aussen", 23.2, 31.0, 7.8, "#e6c3b0", (25.0, 27.0, 29.0)),
                                   ("ganzlinks", -21.0, -12.1, 7.2, "#e9dcb4", (-19.0, -16.5, -14.0))):
        T.box(f"nj_{nm}_koerper", (b - a, 8.0, hh2), T.mat(f"S_fass_{nm}", col), loc=((a + b) / 2, 4.0, hh2 / 2), line=0.012)
        for k, fx in enumerate(xs):
            fenster(f"nj_{nm}_f2_{k}", fx, 0.0, hh2 * 0.68, 1.1, 1.3)
            fenster(f"nj_{nm}_f1_{k}", fx, 0.0, 1.75, 1.1, 1.3)
        dach(f"nj_{nm}", a, b, 0.0, 8.0, hh2)
    ladenhaus()
    gasse()
    gully()
    for k, (xa, xb, hh2, col, _d) in enumerate(GEGEN):
        haus_offen(k, xa, xb, hh2, col)
    T.box("nj_geg_ende", (9.0, 8.0, 7.6), T.mat("S_fass_ende", "#c9d6b4"), loc=(26.6, GEGEN_Y - 4.0, 3.8), line=0.012)
    dach("nj_geg_ende", 22.1, 31.1, GEGEN_Y, GEGEN_Y - 8.0, 7.6, front=1)
    for k, (xa, ya, sd) in enumerate(S.LATERNEN + [(20.5, -10.0, -1)]):
        laterne(f"nj_laterne_{k}", xa, ya, sd)
    tanne("nj_tanne_1", -6.6, -1.9, 3.6)
    tanne("nj_tanne_2", 17.6, -1.6, 3.0)
    tanne("nj_tanne_3", -2.6, -11.2, 3.0)
    for k, (x, y, c) in enumerate(((12.4, -0.85, "#4a4f57"), (13.15, -0.85, "#2c5aa8"), (13.9, -0.85, "#8a5a2c"))):
        tonne(f"nj_tonne_{k}", x, y, c)
    kiste("nj_kiste_0", 14.7, -0.9, 0, 0.55, 15)
    kiste("nj_kiste_1", 3.6, -1.0, 0, 0.5, -25)
    kiste("nj_kiste_2", -2.9, -3.6, RZ, 0.6, 35)
    kiste("nj_kiste_3", 7.6, -8.8, RZ, 0.55, -10)
    # Böllerreste
    for k, (x, y, r, nx, ny, f) in enumerate(BATTERIEN):
        batterie(f"nj_batterie_{k}", x, y, RZ, r, nx, ny, f)
    fetzen("nj_fetzen_strasse", -12, 22, -9.4, -3.0, RZ, 2600, 1)
    fetzen("nj_fetzen_geh", -8, 19, -2.5, -0.3, 0.0, 700, 2)
    fetzen("nj_fetzen_geh_g", -10, 20, -12.0, -9.9, 0.0, 500, 3)
    for k, (x, y, r, n) in enumerate(((3.3, -4.3, 1.0, 260), (5.9, -7.3, 1.1, 260), (-2.6, -7.0, 0.9, 180), (11.6, -4.4, 1.0, 220), (0.4, -5.2, 1.2, 220),
                                      (8.6, -3.8, 0.9, 200))):
        fetzen(f"nj_fetzen_dicht_{k}", x - r, x + r, y - r * 0.8, y + r * 0.8, RZ, n, 30 + k, gross=1.25)
    rnd = random.Random(77)
    for k in range(34):                                  # Raketenstäbe auf Straße und Gehweg
        x, y = rnd.uniform(-9, 19), rnd.uniform(-9.2, -0.6)
        z = (RZ if -9.7 < y < -2.7 else 0.0) + 0.02
        rakete(f"nj_rakete_{k}", (x, y, z), (90, 0, rnd.uniform(0, 360)), ("#2f62c9", "#d8343f", "#3a9a4a", "#c22a8a", "#e07a1f")[k % 5])
    for k, (x, y, z, rx, ry) in enumerate(((-6.55, -2.35, 1.9, 20, 25), (17.3, -2.1, 1.7, -15, -20), (-2.2, -10.7, 1.6, 25, -10),
                                           (4.7, -3.05, 0.2, 8, 12), (-0.9, -3.0, 0.2, -10, 8), (10.6, -9.5, 0.2, 6, -14), (6.1, -0.9, 2.95, 30, 30))):
        rakete(f"nj_rakete_steckt_{k}", (x, y, z), (rx, ry, 40 * k), ("#d8343f", "#2f62c9", "#3a9a4a")[k % 3])
    # Luftschlangen, Ballons, Wimpelkette, Schneemann
    for k, (a, b, f) in enumerate((((-6.2, -2.35, 4.7), (-4.0, -0.2, 2.6), "#ff5da2"), ((12.5, -2.35, 4.7), (11.0, -0.2, 3.0), "#49c7e8"),
                                   ((3.2, -10.0, 4.8), (4.9, -12.1, 3.0), "#ffd23f"), ((4.95, -1.31, 2.45), (7.2, -1.31, 2.4), "#49c7e8"),
                                   ((7.2, -1.31, 2.4), (9.5, -1.31, 2.45), "#ff5da2"), ((-15.0, -10.0, 4.7), (-13.0, -12.1, 3.2), "#49b06a"))):
        luftschlange(f"nj_ls_{k}", a, b, f)
    gold = T.mat("Ballon_gold", "#f0b93a")
    for k, (z_, dx, rz, ry) in enumerate((("2", -0.95, 0, 4), ("0", -0.32, 0, -3), ("2", 0.32, 0, 5), ("7", 0.98, 0, 34))):
        e = text3d(f"nj_ballon_{k}", z_, (14.6 + dx, -9.95, 1.35 if k < 3 else 0.75), (0, ry, 180), 0.85, gold, extrude=0.035, bevel=0.06, line=0.012)
        P._stab(f"nj_ballon_schnur_{k}", (14.6 - dx, -9.95, 1.4 if k < 3 else 0.8), (14.6 - dx * 0.4, -9.9, 0.05), 0.006, T.mat("Wimpelseil", "#e9e6df"), None, 0)
    wimpel("nj_wimpel", "FROHES NEUES JAHR", (12.8, -0.3, 6.0), (12.8, -12.2, 6.0), ("#e8483f", "#ffd23f", "#3aa0e0", "#49b06a", "#ff5da2"), tief=0.75, gr=0.66)
    schneemann(1.75, -1.2, 0.0)
    for k, (x, y, f) in enumerate(((0.9, -4.1, "#ff8ad0"), (7.4, -5.9, "#49b06a"), (-3.4, -5.4, "#3aa0e0"), (10.2, -7.9, "#ffd23f"), (16.4, -5.0, "#e8483f"))):
        e = T.empty(f"nj_hut_{k}", (x, y, RZ + 0.07), rot=(0, 90, 50 * k))   # verlorene Partyhüte
        T.cylinder(f"nj_hut_{k}_k", 0.08, 0.2, T.mat(f"Partyhut_{f}", f), parent=e, line=0.004, segs=16, r2=0.004)


def beweglich():
    out = []
    # eigene Haustür
    tuer = T.empty("haustuer", (-TUER_B / 2 + 0.02, 0.06, 0.0))
    T.box("haustuer_blatt", (TUER_B - 0.04, 0.07, TUER_H - 0.02), T.mat("S_haustuer", "#2f5e8c"), loc=(TUER_B / 2 - 0.02, 0, TUER_H / 2),
          parent=tuer, line=0.008, bevel=0.01)
    for k, z in enumerate((0.55, 1.45)):
        T.box(f"haustuer_kassette_{k}", (0.7, 0.02, 0.62), T.mat("S_haustuer_k", "#285178"), loc=(TUER_B / 2 - 0.02, -0.04, z), parent=tuer, line=0.004)
    T.ellipsoid("haustuer_knauf", (0.08, 0.06, 0.08), T.mat("S_knauf", "#d9b44a"), loc=(TUER_B - 0.18, -0.07, 1.05), parent=tuer, line=0.004)
    out.append(tuer)
    # Haustüren gegenüber (Scharnier links von vorn gesehen, öffnen nach innen): tuer_g0…4
    for k, (xm, y) in enumerate(TUER_G):
        piv = T.empty(f"tuer_g{k}", (xm - 0.53, y + 0.0, 0.0))
        m, m2 = T.mat(f"S_tuer_{k}", TUER_FARBEN[k]), T.mat(f"S_tuerk_{k}", S.TONNEN[0][2])
        T.box(f"tuer_g{k}_blatt", (1.06, 0.07, 2.12), m, loc=(0.53, 0, 1.07), parent=piv, line=0.008, bevel=0.01)
        for j, z in enumerate((0.55, 1.45)):
            T.box(f"tuer_g{k}_kass_{j}", (0.7, 0.02, 0.6), T.mat(f"S_tuerd_{k}", _dunkler(TUER_FARBEN[k])), loc=(0.53, 0.035, z), parent=piv, line=0.004)
        T.ellipsoid(f"tuer_g{k}_knauf", (0.08, 0.06, 0.08), T.mat("S_knauf", "#d9b44a"), loc=(0.93, 0.07, 1.05), parent=piv, line=0.004)
        out.append(piv)
    # Rauchwolken im Comic-Stil (deckend, aus Kugeln), Position und Größe je Einstellung
    rm = T.mat("Rauch", "#e6d3bb")
    rnd = random.Random(4)
    for k in range(N_RAUCH):
        piv = T.empty(f"rauch_{k}", (0, -70, -30))
        T.ellipsoid(f"rauch_{k}_m", (0.95, 0.85, 0.80), rm, parent=piv, line=0, segs=22, rings=14)
        for j in range(7):
            a, h = math.tau * j / 7 + rnd.uniform(-0.3, 0.3), rnd.uniform(-0.28, 0.34)
            r = rnd.uniform(0.40, 0.62)
            T.ellipsoid(f"rauch_{k}_{j}", (r, r, r * 0.94), rm, loc=(0.44 * math.cos(a), 0.38 * math.sin(a), h), parent=piv,
                        line=0, segs=18, rings=12)
        out.append(piv)
    # Dackel (angebunden), Leine (Einheitslänge entlang +X), Leinenrest am Halsband, Krähe
    out.append(P.dackel("dackel", loc=(DACKEL[0], DACKEL[1], RZ), rot=-70))
    le = T.empty("leine", (0, -70, -30))
    T.cylinder("leine_s", 0.012, 1.0, T.mat("Leine", "#c4232e"), loc=(0.5, 0, 0), parent=le, line=0.003, axis="X", segs=8)
    out.append(le)
    lr = T.empty("leinenrest", (0, -70, -30))
    P._stab("leinenrest_a", (0, 0, 0), (0.02, 0.03, -0.16), 0.012, T.mat("Leine", "#c4232e"), lr, 0.003)
    P._stab("leinenrest_b", (0.02, 0.03, -0.16), (0.06, 0.02, -0.3), 0.012, T.mat("Leine", "#c4232e"), lr, 0.003)
    for j in range(3):
        P._stab(f"leinenrest_f{j}", (0.06, 0.02, -0.3), (0.05 + 0.02 * j, 0.02, -0.35), 0.004, T.mat("Leine_f", "#e88a92"), lr, 0)
    out.append(lr)
    kr = kraehe("kraehe", (0, -70, -30))
    out += [kr] + [o for o in kr.children_recursive if o.type == "EMPTY"]
    tr = T.empty("tropfen", (0, -70, -30))               # der letzte Tropfen aus der Dose
    T.ellipsoid("tropfen_k", (0.03, 0.03, 0.036), T.mat("Tropfen", "#b6f56a"), parent=tr, line=0.002, segs=14, rings=10)
    T.cylinder("tropfen_s", 0.012, 0.03, T.mat("Tropfen", "#b6f56a"), loc=(0, 0, 0.022), parent=tr, line=0, segs=12, r2=0.001)
    out.append(tr)
    # fliegende Papierfetzen (Verfolgung) und fallende im Gully
    for k in range(10):
        piv = T.empty(f"flug_{k}", (0, -70, -30))
        f = ("#d8343f", "#e8606a", "#ffd23f", "#49c7e8", "#efe4d6")[k % 5]
        T.box(f"flug_{k}_p", (0.09, 0.06, 0.004), T.mat(f"Fetzen_{f}", f), parent=piv, line=0.003)
        out.append(piv)
    return out


def _dunkler(h, k=0.82):
    c = h.lstrip("#")
    return "#%02x%02x%02x" % tuple(int(int(c[i:i + 2], 16) * k) for i in (0, 2, 4))


class MamaZimmer:
    """Kleine Kulisse für den Videoanruf: Mamas Wohnzimmerwand mit Regal, Bildern, Fenster, Pflanze, Luftschlangen."""

    @staticmethod
    def bauen():
        T.box("m_wand", (6.0, 0.1, 3.0), T.mat("M_wand", "#f3d9b8"), loc=(0, 1.6, 1.5), line=0)
        T.box("m_wand_r", (0.1, 4.0, 3.0), T.mat("M_wand_r", "#e6c79f"), loc=(2.1, 0.0, 1.5), line=0)
        T.box("m_leiste", (6.0, 0.13, 0.12), T.mat("M_leiste", "#fbf6ea"), loc=(0, 1.56, 0.06), line=0.004)
        T.box("m_boden", (6.0, 5.0, 0.1), T.mat("M_boden", "#b98a5a"), loc=(0, 0, -0.05), line=0)
        # Fenster mit Morgenlicht, Vorhänge
        T.box("m_fenster_r", (1.2, 0.08, 1.4), T.mat("M_fensterrahmen", "#fbfaf6"), loc=(-1.02, 1.54, 1.75), line=0.008)
        T.box("m_fenster_g", (1.04, 0.09, 1.24), T.mat("L_himmel_m", "#d6e6f2"), loc=(-1.02, 1.53, 1.75), line=0)
        T.box("m_fenster_s", (0.05, 0.1, 1.24), T.mat("M_fensterrahmen", "#fbfaf6"), loc=(-1.02, 1.52, 1.75), line=0)
        for sx in (-1, 1):
            for j in range(4):
                T.cylinder(f"m_vorhang_{sx}_{j}", 0.075, 1.75, T.mat("M_vorhang", "#e58a8a"), loc=(-1.02 + sx * (0.62 + 0.1 * j), 1.45, 1.65), line=0.005, segs=12)
        T.cylinder("m_stange", 0.02, 2.3, T.mat("M_stange", "#a87a4c"), loc=(-1.02, 1.45, 2.54), line=0.004, axis="X")
        # Regal mit Büchern, Vase, Uhr; Bilder
        T.box("m_regal", (1.3, 0.24, 0.05), T.mat("M_holz", "#a8754a"), loc=(1.05, 1.44, 1.42), line=0.006)
        for j, (w, h, f) in enumerate(((0.07, 0.26, "#c4423a"), (0.05, 0.3, "#3a6fb0"), (0.08, 0.24, "#4a9a5a"), (0.06, 0.28, "#e0b13a"), (0.07, 0.25, "#8a4fb0"))):
            T.box(f"m_buch_{j}", (w, 0.17, h), T.mat(f"M_buch_{f}", f), loc=(0.55 + 0.085 * j, 1.44, 1.445 + h / 2), line=0.004)
        T.ellipsoid("m_vase", (0.16, 0.16, 0.24), T.mat("M_vase", "#4fb0b0"), loc=(1.25, 1.44, 1.56), line=0.005)
        for j in range(6):
            a = j * 1.05
            P._stab(f"m_blume_{j}", (1.25, 1.44, 1.64), (1.25 + 0.13 * math.cos(a), 1.42 + 0.05 * math.sin(a), 1.9 + 0.03 * (j % 3)), 0.007, T.mat("M_stiel", "#3f8a4a"), None, 0)
            T.ellipsoid(f"m_bluete_{j}", (0.08, 0.06, 0.08), T.mat("M_bluete", "#ff8ab0"), loc=(1.25 + 0.13 * math.cos(a), 1.41 + 0.05 * math.sin(a), 1.92 + 0.03 * (j % 3)), line=0.003)
        for j, (x, z, w, h, f) in enumerate(((0.62, 2.1, 0.42, 0.52, "#8fc0e8"), (1.2, 2.2, 0.36, 0.36, "#f0c96a"))):
            T.box(f"m_bild_{j}", (w, 0.04, h), T.mat("M_rahmen", "#7a5232"), loc=(x, 1.53, z), line=0.006)
            T.box(f"m_bild_{j}_f", (w - 0.08, 0.045, h - 0.08), T.mat(f"M_bild_{f}", f), loc=(x, 1.525, z), line=0)
        # im großen Bild: du als Kind mit Lockenkopf (Kreise)
        T.ellipsoid("m_bild_kopf", (0.16, 0.02, 0.17), T.mat("Gamer_haut_b", "#f0c6a6"), loc=(0.62, 1.5, 2.07), line=0.003)
        for j in range(5):
            T.ellipsoid(f"m_bild_haar_{j}", (0.08, 0.02, 0.07), T.mat("M_haar", "#3b2a20"), loc=(0.55 + 0.035 * j, 1.495, 2.15 + 0.012 * (2 - abs(j - 2))), line=0.002)
        T.box("m_bild_hoodie", (0.24, 0.02, 0.1), T.mat("M_hoodie", "#6a45c2"), loc=(0.62, 1.5, 1.93), line=0.003)
        for k, (a, b, f) in enumerate((((-2.2, 1.35, 2.85), (0.0, 1.3, 2.75), "#ff5da2"), ((0.0, 1.3, 2.75), (2.0, 1.3, 2.8), "#49c7e8"), ((-0.4, 1.32, 2.8), (1.6, 1.32, 2.55), "#ffd23f"))):
            luftschlange(f"m_ls_{k}", a, b, f, tief=0.22, r=0.04)

    @staticmethod
    def beweglich():
        return []
