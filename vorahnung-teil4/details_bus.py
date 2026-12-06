"""Mehr Details für DIE VORAHNUNG (Rückmeldung „sieht billo aus“, v. a. die ersten Sekunden):
Schrägseil-Pylone, Leitplanke + dichteres Geländer in Abschnitten (bricht beim Aufprall auf), Schaum/Wellen/Kielwasser,
Wolken, Hügel, Stadt am Ufer; Bus außen (Spiegel, Klima, Wischer, Schriftzug) und innen (Ablagen, Taschen, Licht,
Monitor, Sonnenblenden, Armaturen, Nothammer, Teppich); Funken, Glassplitter, Geländerteile für den Crash."""
import math
import random

import bpy
from mathutils import Vector

import toon as T

WEG = (0.0, -3000.0, -800.0)
SEG = 6.0                      # Länge eines Geländer-Abschnitts (m)
Y0, Y1 = -60.0, 420.0


def schrift(name, text, size, mat, loc, rot_deg, parent, extrude=0.012):
    cu = bpy.data.curves.new(name + "_kurve", "FONT")
    cu.body, cu.size, cu.extrude = text, size, extrude
    cu.align_x, cu.align_y = "CENTER", "CENTER"
    tmp = bpy.data.objects.new(name + "_tmp", cu)
    bpy.context.scene.collection.objects.link(tmp)
    bpy.context.view_layer.update()
    me = bpy.data.meshes.new_from_object(tmp.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    bpy.data.objects.remove(tmp)
    me.materials.append(mat)
    o = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(o)
    o.location, o.rotation_euler = loc, [math.radians(a) for a in rot_deg]
    o.parent = parent
    return o


def stab(name, p0, p1, r, mat, parent, segs=6, line=0.0):
    """Zylinder von p0 nach p1 (Seile, schräge Teile)."""
    p0, p1 = Vector(p0), Vector(p1)
    o = T.cylinder(name, r, (p1 - p0).length, mat, loc=tuple((p0 + p1) / 2), parent=parent, line=line, segs=segs)
    o.rotation_mode = "QUATERNION"
    o.rotation_quaternion = Vector((0, 0, 1)).rotation_difference((p1 - p0).normalized())
    return o


# ------------------------------------------------------------------------------------------------ Bus
def bus_details(piv, m, W, L0, L1, H, boden):
    dunkel, lack, licht = m["dunkel"], m["lack"], m["licht"]
    grau = T.mat("BusGrau", "#3b3f46")
    # außen: Rückspiegel („Hasenohren“), Klimaanlage, Wischer, Zielanzeige, Schriftzug
    for sx in (-1, 1):
        T.box(f"bx_spiegelarm_h{sx}", (0.34, 0.05, 0.05), dunkel, loc=(sx * (W + 0.15), L1 + 0.08, H - 0.32), parent=piv, line=0.003)
        T.box(f"bx_spiegelarm_v{sx}", (0.05, 0.05, 0.5), dunkel, loc=(sx * (W + 0.32), L1 + 0.18, H - 0.55), parent=piv, line=0.003)
        T.box(f"bx_spiegel{sx}", (0.09, 0.2, 0.46), dunkel, loc=(sx * (W + 0.32), L1 + 0.26, H - 1.0), parent=piv, line=0.004)
        w = T.box(f"bx_wischer{sx}", (0.95, 0.035, 0.035), dunkel, loc=(sx * 0.5, L1 + 0.05, 1.47), parent=piv, line=0.002)
        w.rotation_euler = (0, sx * 0.28, 0)
    T.box("bx_klima", (1.7, 3.2, 0.26), lack, loc=(0, -1.6, H + 0.2), parent=piv, line=0.008)
    for k in range(3):
        T.box(f"bx_klima_gitter{k}", (1.4, 0.08, 0.02), dunkel, loc=(0, -2.6 + k * 1.0, H + 0.34), parent=piv, line=0)
    T.box("bx_ziel", (1.7, 0.05, 0.24), dunkel, loc=(0, L1 + 0.07, H - 0.2), parent=piv, line=0.004)
    orange = T.mat("Zielschrift", "#ff9e1b")
    schrift("bx_ziel_text", "KLASSENFAHRT", 0.15, orange, (0, L1 + 0.1, H - 0.2), (90, 0, 180), piv, extrude=0.004)
    rot = T.mat("BusSchrift", "#c8102e")
    schrift("bx_seite_text", "KLASSENFAHRT", 0.42, rot, (W + 0.05, -2.0, 0.78), (90, 0, 90), piv)
    schrift("bx_seite_text2", "Reisen Brandt", 0.26, T.mat("BusSchrift2", "#23272e"), (W + 0.05, -2.0, 2.98), (90, 0, 90), piv)
    for sx in (-1, 1):                     # Rücklichter, Blinker
        T.box(f"bx_blinker{sx}", (0.18, 0.06, 0.1), T.mat("Blinker", "#ffa21a"), loc=(sx * 1.05, L1 + 0.06, 0.88), parent=piv, line=0.003)
        T.box(f"bx_ruecklicht{sx}", (0.25, 0.06, 0.45), T.mat("Ruecklicht", "#e0201c"), loc=(sx * 1.0, L0 - 0.06, 1.0), parent=piv, line=0.003)
    # innen: Ablagen mit Taschen, Lichtleisten, Monitor, Innenspiegel, Sonnenblenden, Armaturen, Nothammer, Teppich
    r = random.Random(11)
    taschen = [T.mat(f"Tasche{k}", c) for k, c in enumerate(("#2d6a4f", "#9b2226", "#264653", "#e9c46a", "#6d597a", "#e76f51"))]
    for sx in (-1, 1):
        T.box(f"bx_ablage{sx}", (0.42, L1 - L0 - 1.6, 0.04), grau, loc=(sx * (W - 0.27), -0.6, 2.98), parent=piv, line=0.003)
        T.box(f"bx_ablage_rand{sx}", (0.03, L1 - L0 - 1.6, 0.1), grau, loc=(sx * (W - 0.47), -0.6, 3.02), parent=piv, line=0.002)
        T.box(f"bx_licht{sx}", (0.07, L1 - L0 - 1.6, 0.02), licht, loc=(sx * 0.32, -0.6, H - 0.1), parent=piv, line=0)
        y = L0 + 0.8
        while y < L1 - 2.2:
            if r.random() < 0.55:
                s = (0.3 + 0.1 * r.random(), 0.35 + 0.25 * r.random(), 0.16 + 0.12 * r.random())
                T.box(f"bx_tasche{sx}_{y:.1f}", s, taschen[r.randrange(len(taschen))],
                      loc=(sx * (W - 0.27), y, 3.0 + s[2] / 2), parent=piv, line=0.004)
            y += 0.7
        y = L0 + 0.1
        while y < L1 - 0.4:                 # Nothammer an den Fensterpfosten
            if not (sx > 0 and 4.2 < y < 5.8):
                T.box(f"bx_hammer{sx}_{y:.1f}", (0.04, 0.07, 0.14), T.mat("Nothammer", "#d62828"),
                      loc=(sx * (W - 0.09), y, 2.45), parent=piv, line=0.002)
            y += 2.86
    T.box("bx_monitor", (0.56, 0.05, 0.34), dunkel, loc=(0, 4.62, 2.92), parent=piv, line=0.004)
    T.box("bx_monitor_bild", (0.48, 0.01, 0.26), T.mat("Monitorbild", "#3a6ea5"), loc=(0, 4.59, 2.92), parent=piv, line=0)
    T.box("bx_monitor_halter", (0.05, 0.05, 0.3), dunkel, loc=(0, 4.64, 3.2), parent=piv, line=0)
    T.box("bx_innenspiegel", (0.36, 0.04, 0.12), dunkel, loc=(0.05, L1 - 0.2, 3.0), parent=piv, line=0.003)
    for x in (-0.62, 0.55):
        v = T.box(f"bx_blende{x}", (0.72, 0.32, 0.03), grau, loc=(x, L1 - 0.28, 3.12), parent=piv, line=0.003)
        v.rotation_euler = (0.3, 0, 0)
    weiss = T.mat("Anzeige", "#f4f4f0")
    for k, x in enumerate((-1.0, -0.78, -0.56)):
        T.cylinder(f"bx_anzeige{k}", 0.075, 0.02, weiss, loc=(x, L1 - 0.53, 1.47), axis="Y", parent=piv, line=0.004, segs=20)
        n = T.box(f"bx_nadel{k}", (0.008, 0.01, 0.06), T.mat("Nadel", "#d62828"), loc=(x, L1 - 0.545, 1.49), parent=piv, line=0)
        n.rotation_euler = (0, 0.6 - 0.5 * k, 0)
    T.box("bx_notausgang", (0.02, 0.34, 0.12), T.mat("Notausgang", "#1f9d55"), loc=(W - 0.1, 5.0, 3.08), parent=piv, line=0.002)
    T.box("bx_teppich", (0.46, L1 - L0 - 1.0, 0.008), T.mat("Teppich", "#7a2e3a"), loc=(0, -0.5, boden + 0.035), parent=piv, line=0)


# ------------------------------------------------------------------------------------------------ Brücke
def bruecke_details(piv):
    r = random.Random(5)
    beton, seil = T.mat("Pylon", "#c9c4ba"), T.mat("Seil", "#e9ecef")
    # Schrägseil-Pylone (H-Form) mit Seilfächern; Abstand zu den Absturzstellen (Welt-y 5–45 und 175–225)
    for p, yp in enumerate((118.0, 330.0)):
        for xl in (5.1, -9.9):
            T.box(f"py_bein{p}{xl}", (1.5, 2.2, 94.0), beton, loc=(xl, yp, -3.0), parent=piv, line=0.03)
        T.box(f"py_quer_o{p}", (16.5, 2.0, 2.2), beton, loc=(-2.4, yp, 41.0), parent=piv, line=0.03)
        T.box(f"py_quer_m{p}", (16.5, 1.8, 1.6), beton, loc=(-2.4, yp, 24.0), parent=piv, line=0.03)
        T.box(f"py_quer_u{p}", (16.5, 2.2, 1.6), beton, loc=(-2.4, yp, -1.7), parent=piv, line=0.03)
        for xl, xd in ((5.1, 3.55), (-9.9, -8.35)):
            for i in range(6):
                for sy in (-1, 1):
                    stab(f"py_seil{p}{xl}{i}{sy}", (xl, yp + sy * 0.6, 38.5 - 1.6 * i), (xd, yp + sy * (12 + 8 * i), 0.5),
                         0.055, seil, piv)
        T.cylinder(f"py_schaum{p}", 4.0, 0.06, T.mat("Schaum", "#e8f6f8"), loc=(-2.4, yp, -49.93), parent=piv, line=0, segs=24)
    # Schaumkränze an den Pfeilern, Wellenstreifen, Kielwasser
    schaum, hell, tief = T.mat("Schaum", "#e8f6f8"), T.mat("WelleHell", "#7fb6c4"), T.mat("WelleTief", "#2f6577")
    y = Y0 + 25
    while y < Y1:
        T.cylinder(f"pf_schaum{y:.0f}", 2.6, 0.06, schaum, loc=(-2.4, y, -49.93), parent=piv, line=0, segs=20)
        T.cylinder(f"pf_ring{y:.0f}", 3.6, 0.05, hell, loc=(-2.4, y, -49.95), parent=piv, line=0, segs=20)
        y += 45.0
    for k in range(320):
        mat = (schaum, hell, tief)[k % 3]
        x, yy = r.uniform(-90, 90), r.uniform(Y0, Y1 + 200)
        T.box(f"welle{k}", (r.uniform(0.15, 0.35), r.uniform(2.0, 7.0), 0.02), mat, loc=(x, yy, -49.94), parent=piv, line=0)
    for k, (bx, by) in enumerate(((45.0, 70.0), (85.0, 150.0), (60.0, 240.0), (120.0, 320.0), (-60.0, 110.0), (35.0, 380.0))):
        for sx in (-1, 1):
            w = T.box(f"kiel{k}{sx}", (0.5, 22.0, 0.03), schaum, loc=(bx + sx * 2.6, by - 15.0, -49.92), parent=piv, line=0)
            w.rotation_euler = (0, 0, sx * 0.16)
    # Hügel (Dunst: weiter weg blasser), Stadt am rechten Ufer
    for k, (hx, hy, sx_, sy_, sz, col) in enumerate((
            (700, 500, 420, 380, 140, "#86a58a"), (-760, 650, 480, 420, 170, "#86a58a"), (520, 1150, 700, 420, 220, "#9db3b8"),
            (-480, 1250, 800, 460, 260, "#a8bcc2"), (1100, 900, 600, 500, 200, "#9db3b8"), (-1150, 300, 500, 600, 160, "#9db3b8"))):
        T.ellipsoid(f"huegel{k}", (sx_, sy_, sz), T.mat(f"Huegel{col}", col), loc=(hx, hy, -60.0), parent=piv, line=0,
                    segs=24, rings=12)
    wand = [T.mat(f"Haus{k}", c) for k, c in enumerate(("#ece2cf", "#e0c9a6", "#d6d9dc", "#f2e8d5"))]
    dach = [T.mat(f"Dach{k}", c) for k, c in enumerate(("#b5473a", "#8a3b31", "#5d6470"))]
    for k in range(22):
        hx, hy = r.uniform(285, 380), r.uniform(-40, 520)
        b, t, h = r.uniform(10, 16), r.uniform(9, 14), r.uniform(7, 20)
        T.box(f"haus{k}", (b, t, h), wand[k % 4], loc=(hx, hy, -32.0 + h / 2), parent=piv, line=0.04)
        T.box(f"hausdach{k}", (b + 0.8, t + 0.8, 1.2), dach[k % 3], loc=(hx, hy, -32.0 + h + 0.6), parent=piv, line=0.04)
        for j in range(int(h // 4)):
            T.box(f"hausfenster{k}_{j}", (0.2, t * 0.7, 0.9), T.mat("Hausfenster", "#4f6d8a"),
                  loc=(hx - b / 2 - 0.05, hy, -32.0 + 2.5 + j * 3.6), parent=piv, line=0)
    T.box("kirche", (10, 18, 16), wand[0], loc=(300, 470, -24.0), parent=piv, line=0.04)
    T.box("kirchturm", (6, 6, 38), wand[0], loc=(300, 456, -13.0), parent=piv, line=0.04)
    T.cylinder("kirchturm_dach", 4.4, 10.0, dach[2], loc=(300, 456, 11.0), parent=piv, line=0.04, segs=4, r2=0.2)


def gelaender_rechts(piv):
    """Rechtes Geländer + Leitplanke in Abschnitten (je eigenes Objekt), damit die Absturzstelle aufbrechen kann."""
    gel, planke = T.mat("Gelaender", "#b8bec7"), T.mat("Leitplanke", "#9ea4ab")
    segs = []
    k = 0
    y = Y0
    while y < Y1:
        s = T.empty(f"gel_seg_{k}", (0, 0, 0), parent=piv)
        ym = y + SEG / 2
        p = y
        while p < y + SEG - 0.01:
            T.cylinder(f"gs_pfosten{k}_{p:.2f}", 0.045, 1.1, gel, loc=(3.3, p, 0.55), parent=s, line=0.003, segs=8)
            p += 1.2
        for z, d in ((0.62, 0.07), (0.85, 0.04), (1.08, 0.08)):
            T.box(f"gs_holm{k}_{z}", (d, SEG, d), gel, loc=(3.3, ym, z), parent=s, line=0.004)
        T.box(f"gs_planke{k}", (0.07, SEG, 0.34), planke, loc=(2.86, ym, 0.6), parent=s, line=0.004)
        for p in (y + 1.0, y + 3.0, y + 5.0):
            T.box(f"gs_plankpf{k}_{p:.1f}", (0.1, 0.09, 0.7), planke, loc=(2.95, p, 0.35), parent=s, line=0.003)
        T.merge_children(s, recursive=True)
        segs.append(s)
        k += 1
        y += SEG
    return segs


def wolken(parent):
    piv = T.empty("wolken", (0, 0, 0), parent=parent)
    r = random.Random(3)
    weiss = T.mat("Wolke", "#ffffff")
    for k, (cx, cy, cz) in enumerate(((-520, 620, 170), (-220, 860, 230), (120, 940, 200), (-760, 300, 150),
                                      (380, 760, 160), (-60, 1300, 280), (700, 420, 190), (-1000, 900, 260),
                                      (900, 1100, 240), (-380, 420, 120))):
        for j in range(5):
            sx = r.uniform(50, 95)
            T.ellipsoid(f"wolke{k}_{j}", (sx, sx * r.uniform(0.6, 0.9), sx * r.uniform(0.35, 0.5)), weiss,
                        loc=(cx + r.uniform(-70, 70), cy + r.uniform(-40, 40), cz + r.uniform(-8, 14)), parent=piv,
                        line=0, segs=16, rings=10)
    T.merge_children(piv, recursive=True)
    return piv


# ------------------------------------------------------------------------------------------------ Crash-Teilchen
def partikel():
    gel, planke = T.mat("Gelaender", "#b8bec7"), T.mat("Leitplanke", "#9ea4ab")
    for k in range(12):
        T.box(f"splitter_{k + 1}", (0.07, 0.07, 0.8 + 0.15 * (k % 6)), (gel, planke)[k % 2], loc=WEG, line=0.003)
    funken = (T.mat("Funke", "#ffd84a"), T.mat("Funke2", "#ff9a2e"), T.mat("Funke3", "#fff3b0"))
    for k in range(28):
        T.box(f"funke_{k + 1}", (0.04, 0.04, 0.34), funken[k % 3], loc=WEG, line=0.0)
    glas = T.mat("Glassplitter", "#d6eef7")
    for k in range(18):
        T.box(f"scherbe_{k + 1}", (0.14 - 0.004 * k, 0.012, 0.1), glas, loc=WEG, line=0.002)
