"""DIE VORAHNUNG · Teil 2: Bahnübergang Kreuzbach – zweigleisige Strecke mit Oberleitung, Vollschranken (vier Bäume),
Andreaskreuze mit Blinklicht und Läutewerk, Landstraße mit Baken, Leitpfosten, Feldern, Dorf mit Kirche, Wegkreuz.

Koordinaten: Straße entlang +Y (Mitte x=0, 7 m breit, Oberkante z=0), Felder bei z=FELD_Z. Gleise entlang X: Gleis A
(nah, Süden) bei y=GLEIS_A, Gleis B (fern, Norden) bei y=GLEIS_B, Schienenoberkante z=0. Schranken: Süd bei y=SCHRANKE_S,
Nord bei y=SCHRANKE_N, Drehpunkte bei x=±SCHRANKE_X (je ein Baum pro Fahrspur).
Beweglich (nach T.flatten_static() bauen, siehe bewegliches()): blaues_auto (Wolffs Kombi mit Innenraum, Hintertür
rechts, Handbremse, Duftbaum, Uhr-Display), laster (gelber Kieslaster), transporter (weiß), zug1 (Gleis B, Front +X,
kommt von links), zug2 (Gleis A, Front −X, kommt von rechts), schranke_{s,n}_{r,l} (dreh um Y; rechts +Winkel = offen,
links −Winkel). Blinklichter: Materialien Blink_a/Blink_b, Schrankenlampen: SchrankeLicht, Zuglichter: ZugLicht.
"""
import math
import os
import random

import bmesh
import bpy
from mathutils import Vector

import set_hof as HOF
import toon as T
from details_bus import schrift, stab, wolken

HERE = os.path.dirname(os.path.abspath(__file__))
A = os.path.join(HERE, "assets")

SPUR_X = 1.75                    # rechte Fahrspur (nordwärts)
STR_HALB = 3.5
FELD_Z = -0.35
GLEIS_A, GLEIS_B = 0.0, 4.0
SPUR = 0.7175                    # halbe Spurweite (Schienenmitte)
SCHRANKE_S, SCHRANKE_N = -3.2, 7.0
SCHRANKE_X, SCHRANKE_Z, SCHRANKE_L = 4.45, 0.95, 4.15
OFFEN = 84.0                     # Winkel offener Schranken
VISION_Y = 5.0                   # Vision: Auto steht auf Gleis B, Motorhaube unter der Nordschranke
HALT_Y = SCHRANKE_S - 0.3 - 2.24  # Wirklichkeit: Stoßstange 0,3 m vor der Südschranke
WARTE_Y = HALT_Y - 1.9           # erst hier (an der Haltlinie) stehen bleiben, dann rollt Wolff an
LASTER_HECK = 4.6                # Abstand Laster-Mitte bis Heck
LASTER_Y = SCHRANKE_N + 0.6 + LASTER_HECK   # Heck knapp hinter der Nordschranke
TRANSPORTER_L = 5.4
ZUG_V = 31.0                     # m/s (ca. 110 km/h)
ZUG_WAGEN, ZUG_WAGEN_L = 3, 26.0
ZUG2_WAGEN = 2                   # Teil 3: Zug 2 hat zwei Wagen …
ZUG2_LAENGE = ZUG2_WAGEN * ZUG_WAGEN_L + (ZUG2_WAGEN - 1) * 0.6
ZUG2_SA = -ZUG2_LAENGE + 3.0     # … und den Stromabnehmer am Ende des hinteren Wagens (lokales x, Front bei 0)


def rad_x(wagen=ZUG2_WAGEN):
    """Lokale x aller Radsätze eines Zugs (Front bei 0, Wagen nach −x)."""
    out = []
    L = ZUG_WAGEN_L
    for w in range(wagen):
        x1 = -w * (L + 0.6)
        kx0 = x1 - (1.4 if w == 0 else 0.0)
        kx1 = x1 - L + (1.4 if w == wagen - 1 else 0.0)
        for bx in (kx0 - 2.6, kx1 + 2.6):
            out += [bx - 1.05, bx + 1.05]
    return out


ZUG2_RAEDER = rad_x()
WEG = (0.0, -3000.0, -800.0)


def tex(n):
    return os.path.join(A, n)


def M():
    return dict(
        asphalt=T.mat("Asphalt", "#5b5f66"), markierung=T.mat("Markierung", "#f1f1ec"),
        bankett=T.mat("Bankett", "#7f9f58"), braun=T.mat("FeldBraun", "#8c6c4b"), furche=T.mat("Furche", "#6c5137"),
        gruen=T.mat("FeldGruen", "#86b25e"), gruen2=T.mat("FeldGruen2", "#97bf6a"), schotter=T.mat("Schotter", "#8f877c"),
        rost=T.mat("Rost", "#7a5b45"), schwelle=T.mat("Schwelle", "#b8b3a8"), kopf=T.mat("Schienenkopf", "#d6dbe0"),
        steg=T.mat("Schienensteg", "#6e5444"), platte=T.mat("Gleisplatte", "#a1a4a7"), gummi=T.mat("Gummi", "#2a2b2e"),
        mast=T.mat("Mast", "#a8acaf"), draht=T.mat("Draht", "#2b2d31"), weiss=T.mat("Weiss", "#f4f4f0"),
        rot=T.mat("SignalRot", "#c8161e"), schwarz=T.mat("Schwarz", "#18191c"), grau=T.mat("Kastengrau", "#8e959b"),
        silber=T.mat("Silber", "#c9ced6"), holz=T.mat("Holz", "#6b4a2b"), gelb=T.mat("Gelb", "#f2c200"),
        stamm=T.mat("Stamm", "#6b4a32"), beton=T.mat("Beton", "#c2bfb8"),
        blink_a=T.mat("Blink_a", "#3a0d0d"), blink_b=T.mat("Blink_b", "#3a0d0d"),
        schranke_licht=T.mat("SchrankeLicht", "#3a0d0d"),
    )


def viele(name, size, mat, positions, parent=None, line=0.004):
    """Viele gleiche Quader als EINE Mesh (Schwellen, Leitpfosten, Furchen)."""
    bm = bmesh.new()
    for p in positions:
        res = bmesh.ops.create_cube(bm, size=1.0)
        bmesh.ops.scale(bm, vec=Vector(size), verts=res["verts"])
        bmesh.ops.translate(bm, vec=Vector(p), verts=res["verts"])
    return T._obj(name, bm, mat, parent, False, line, (0, 0, 0))


def prisma(name, laenge, breite, hoehe, mat, loc, rot_z=0.0, parent=None, line=0.02):
    """Satteldach: Dreiecksprisma, First entlang der lokalen X-Achse."""
    bm = bmesh.new()
    hl, hb = laenge / 2, breite / 2
    v = [bm.verts.new(p) for p in ((-hl, -hb, 0), (-hl, hb, 0), (-hl, 0, hoehe), (hl, -hb, 0), (hl, hb, 0), (hl, 0, hoehe))]
    for f in ((0, 1, 2), (5, 4, 3), (0, 3, 4, 1), (1, 4, 5, 2), (2, 5, 3, 0)):
        bm.faces.new([v[i] for i in f])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    o = T._obj(name, bm, mat, parent, False, line, loc)
    o.rotation_euler[2] = math.radians(rot_z)
    return o


def trapez_x(name, x0, x1, profil, mat, line=0.0):
    """Längskörper entlang X mit Querschnitt profil = [(y, z), …] (geschlossen), z. B. Schotterbett."""
    bm = bmesh.new()
    a = [bm.verts.new((x0, y, z)) for y, z in profil]
    b = [bm.verts.new((x1, y, z)) for y, z in profil]
    n = len(profil)
    bm.faces.new(a[::-1])
    bm.faces.new(b)
    for i in range(n):
        j = (i + 1) % n
        bm.faces.new((a[i], a[j], b[j], b[i]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return T._obj(name, bm, mat, None, False, line, (0, 0, 0))


# ---------------------------------------------------------------------------------------------- Boden, Straße
def boden(m):
    T.box("feld_links", (420.0, 900.0, 0.1), m["braun"], loc=(-214.6, -60.0, FELD_Z - 0.05), line=0)
    T.box("feld_rechts", (420.0, 900.0, 0.1), m["gruen"], loc=(214.6, -60.0, FELD_Z - 0.05), line=0)
    # Ackerfurchen links (dunkle Streifen entlang Y), rechts hellere Fahrgassen im Weizen
    viele("furchen", (0.35, 640.0, 0.02), m["furche"], [(-6.0 - 1.3 * k, -90.0, FELD_Z + 0.005) for k in range(70)],
          line=0)
    viele("fahrgassen", (0.5, 640.0, 0.02), m["gruen2"], [(9.0 + 12.0 * k, -90.0, FELD_Z + 0.005) for k in range(14)],
          line=0)
    # Straßendamm (Bankett) und Fahrbahn
    T.box("bankett", (9.4, 700.0, 0.36), m["bankett"], loc=(0, -80.0, -0.2), line=0.01)
    T.box("fahrbahn", (7.0, 700.0, 0.1), m["asphalt"], loc=(0, -80.0, -0.05), line=0.006)
    for sx in (-1, 1):
        T.box(f"randlinie{sx}", (0.15, 700.0, 0.012), m["markierung"], loc=(sx * 3.25, -80.0, 0.003), line=0)
    mitte = [(0.0, y + 1.5, 0.003) for y in range(-420, 270, 9) if not (-14 < y + 1.5 < 18)]
    viele("mittellinie", (0.15, 3.0, 0.012), m["markierung"], mitte, line=0)
    T.box("haltlinie_s", (3.3, 0.5, 0.012), m["markierung"], loc=(1.7, SCHRANKE_S - 2.0, 0.003), line=0)
    T.box("haltlinie_n", (3.3, 0.5, 0.012), m["markierung"], loc=(-1.7, SCHRANKE_N + 2.0, 0.003), line=0)
    # „Bahnübergang“-Markierung auf der Fahrbahn fehlt in DE; dafür Fahrbahnschwellen-Optik: dunkle Flickstellen
    for k, (x, y, w, l) in enumerate(((1.4, -38.0, 1.6, 2.4), (-2.0, -96.0, 1.2, 3.0), (2.3, -152.0, 0.9, 1.7),
                                      (-1.2, 24.0, 1.5, 2.0))):
        T.box(f"flicken{k}", (w, l, 0.012), T.mat("Flicken", "#4c5056"), loc=(x, y, 0.002), line=0)


# ---------------------------------------------------------------------------------------------- Gleise
def gleise(m):
    prof = [(GLEIS_A - 3.3, FELD_Z - 0.02), (GLEIS_A - 2.3, -0.2), (GLEIS_B + 2.3, -0.2), (GLEIS_B + 3.3, FELD_Z - 0.02)]
    for x0, x1, nm in ((-480.0, -4.7, "schotter_w"), (4.7, 480.0, "schotter_o")):
        trapez_x(nm, x0, x1, prof, m["schotter"], line=0.004)
    for g, yc in (("a", GLEIS_A), ("b", GLEIS_B)):
        pos = [(x, yc, -0.27) for x in [k * 0.65 for k in range(-246, 247)] if abs(x) > 5.2]
        viele(f"schwellen_{g}", (0.26, 2.6, 0.2), m["schwelle"], pos, line=0.003)
        viele(f"rost_{g}", (950.0, 1.1, 0.01), m["rost"], [(0.0, yc, -0.19)], line=0)
        for s in (-1, 1):
            y = yc + s * SPUR
            T.box(f"steg_{g}{s}", (960.0, 0.11, 0.15), m["steg"], loc=(0, y, -0.11), line=0.002)
            T.box(f"kopf_{g}{s}", (960.0, 0.075, 0.04), m["kopf"], loc=(0, y, -0.02), line=0.002)
    # Gleiseindeckung im Straßenbereich: Betonplatten bündig mit den Schienen, Gummirillen innen
    T.box("gleisplatten", (9.4, 7.0, 0.3), m["platte"], loc=(0, (GLEIS_A + GLEIS_B) / 2, -0.155), line=0.006)
    for g, yc in (("a", GLEIS_A), ("b", GLEIS_B)):
        for s in (-1, 1):
            T.box(f"rille_{g}{s}", (9.4, 0.07, 0.012), m["gummi"], loc=(0, yc + s * (SPUR - 0.075), 0.001), line=0)
        for k in range(-3, 4):   # Plattenfugen
            T.box(f"fuge_{g}{k}", (0.03, 2.2, 0.012), m["gummi"], loc=(k * 1.35, yc, 0.001), line=0)


# ---------------------------------------------------------------------------------------------- Oberleitung
def oberleitung(m):
    for g, yc, ym in (("a", GLEIS_A, GLEIS_A - 3.0), ("b", GLEIS_B, GLEIS_B + 3.0)):
        sgn = -1 if g == "a" else 1
        for k, x in enumerate([-189.0, -129.0, -69.0, -9.0, 9.0, 69.0, 129.0, 189.0]):
            T.cylinder(f"mast_{g}{k}", 0.16, 8.6, m["mast"], loc=(x, ym, FELD_Z + 4.3), segs=10, line=0.008, r2=0.11)
            T.box(f"mastfuss_{g}{k}", (0.7, 0.7, 0.4), m["beton"], loc=(x, ym, FELD_Z + 0.1), line=0.006)
            stab(f"ausleger_o_{g}{k}", (x, ym, 7.0), (x, yc - sgn * 0.9, 7.0), 0.045, m["mast"], None, segs=8, line=0.004)
            stab(f"ausleger_u_{g}{k}", (x, ym, 5.9), (x, yc - sgn * 0.6, 5.65), 0.04, m["mast"], None, segs=8, line=0.004)
            stab(f"strebe_{g}{k}", (x, ym, 5.9), (x, yc - sgn * 0.2, 7.0), 0.03, m["mast"], None, segs=8, line=0.003)
            for j in range(3):   # Isolatoren (Teller)
                T.cylinder(f"iso_{g}{k}_{j}", 0.09, 0.05, m["weiss"], loc=(x, ym - sgn * (0.35 + 0.07 * j), 7.0),
                           axis="Y", segs=10, line=0.002)
            if abs(x) < 20:   # Hochspannungs-Warnschild zur Straße
                T.plane(f"blitz_{g}{k}", (0.45, 0.45), T.mat("WarnBlitz", "#f2c200", tex=tex("warn_blitz.png")),
                        loc=(x - math.copysign(0.17, x), ym, FELD_Z + 2.6), rot=(90, 0, 90 if x < 0 else -90))
        if g == "a":     # Teil 3: zwischen x = −9 und +9 hängt der bewegliche Draht (bewegliches(), draht.py)
            for sx in (-1, 1):
                T.box(f"fahrdraht_{g}{sx}", (471.0, 0.025, 0.025), m["draht"], loc=(sx * 244.5, yc, 5.5), line=0)
        else:
            T.box(f"fahrdraht_{g}", (960.0, 0.025, 0.025), m["draht"], loc=(0, yc, 5.5), line=0)
        T.box(f"tragseil_{g}", (960.0, 0.03, 0.03), m["draht"], loc=(0, yc, 6.65), line=0)
        for x in [-60 + 7.5 * k for k in range(17)]:   # Hänger zwischen Trag- und Fahrdraht
            if g == "a" and abs(x) < 9:                  # Teil 3: über dem Übergang abgerissen
                T.box(f"haenger_rest_{g}_{x:.0f}", (0.012, 0.012, 0.35), m["draht"], loc=(x, yc, 6.47), line=0)
                continue
            T.box(f"haenger_{g}_{x:.0f}", (0.012, 0.012, 1.15), m["draht"], loc=(x, yc, 6.08), line=0)


# ---------------------------------------------------------------------------------------------- Signale, Schilder
def andreaskreuz(name, x, y, blick, m):
    """Mast mit Andreaskreuz, Blinklicht (zwei rote Lampen, beidseitig) und Läutewerk. blick=-1: Front nach −Y."""
    T.cylinder(f"{name}_mast", 0.07, 3.6, m["weiss"], loc=(x, y, 1.8), segs=12, line=0.004)
    for k, z in enumerate((0.5, 1.1, 1.7)):
        T.cylinder(f"{name}_ring{k}", 0.075, 0.25, m["rot"], loc=(x, y, z), segs=12, line=0)
    for s in (-1, 1):   # Kreuz: rote Latte, weiße Mitte
        o = T.box(f"{name}_latte{s}", (1.25, 0.05, 0.2), m["rot"], loc=(x, y + blick * 0.08, 3.05), line=0.004)
        o.rotation_euler[1] = math.radians(s * 52)
        o = T.box(f"{name}_weiss{s}", (1.15, 0.055, 0.11), m["weiss"], loc=(x, y + blick * 0.085, 3.05), line=0)
        o.rotation_euler[1] = math.radians(s * 52)
    # Blinklicht: Tafel mit zwei Lampen und Blenden, auf beiden Seiten
    T.box(f"{name}_tafel", (1.05, 0.08, 0.42), m["schwarz"], loc=(x, y, 2.25), line=0.004)
    for sy in (-1, 1):
        for k, sx in enumerate((-1, 1)):
            lamp = m["blink_a"] if k == 0 else m["blink_b"]
            T.cylinder(f"{name}_lampe{sy}{sx}", 0.13, 0.06, lamp, loc=(x + sx * 0.27, y + sy * 0.05, 2.25), axis="Y",
                       segs=20, line=0.003)
            T.cylinder(f"{name}_blende{sy}{sx}", 0.16, 0.16, m["schwarz"], loc=(x + sx * 0.27, y + sy * 0.12, 2.33),
                       axis="Y", segs=16, line=0.003, r2=0.17)
    T.ellipsoid(f"{name}_glocke", (0.24, 0.24, 0.18), m["silber"], loc=(x, y, 3.68), segs=14, rings=8, line=0.003)
    T.box(f"{name}_kasten", (0.3, 0.22, 0.4), m["grau"], loc=(x, y, 1.35), line=0.004)


def schranken_antrieb(m):
    for sy, y in (("s", SCHRANKE_S), ("n", SCHRANKE_N)):
        for sx in (-1, 1):
            off = -0.38 if sy == "s" else 0.38
            T.box(f"antrieb_{sy}{sx}", (0.5, 0.5, 1.05), m["grau"], loc=(sx * (SCHRANKE_X + 0.05), y + off, 0.52),
                  line=0.006, bevel=0.03)
            T.box(f"antrieb_deckel_{sy}{sx}", (0.56, 0.56, 0.06), m["schwarz"], loc=(sx * (SCHRANKE_X + 0.05), y + off, 1.07),
                  line=0.003)
            T.cylinder(f"achse_{sy}{sx}", 0.06, 0.4, m["silber"], loc=(sx * SCHRANKE_X, y + off / 2, SCHRANKE_Z), axis="Y",
                       segs=12, line=0.002)
            # Gegenstück: Auflagepfosten in der Fahrbahnmitte, wo die Bäume liegen
        T.box(f"auflage_{sy}", (0.12, 0.12, 0.85), m["weiss"], loc=(0.0, y + (0.25 if sy == "s" else -0.25), 0.42),
              line=0.004)


def schranke_baum(name, x, y, links, m, licht=None):
    """Beweglicher Schrankenbaum: Drehpunkt bei (x, y, SCHRANKE_Z), Baum zur Straßenmitte, rot-weiß, drei Lampen."""
    piv = T.empty(name, (x, y, SCHRANKE_Z))
    d = 1 if links else -1           # Richtung des Baums in lokalem X
    n = 8
    seg = SCHRANKE_L / n
    for k in range(n):
        T.box(f"{name}_seg{k}", (seg, 0.1, 0.12), m["rot"] if k % 2 == 0 else m["weiss"],
              loc=(d * (0.15 + seg * (k + 0.5)), 0, 0), parent=piv, line=0.003)
    T.box(f"{name}_spitze", (0.05, 0.11, 0.13), m["rot"], loc=(d * (0.15 + SCHRANKE_L), 0, 0), parent=piv, line=0.002)
    for k, a in enumerate((1.0, 2.3, 3.6)):
        T.cylinder(f"{name}_lampe{k}", 0.055, 0.07, licht or m["schranke_licht"], loc=(d * a, 0, 0.1), parent=piv,
                   segs=12,
                   line=0.002)
        T.cylinder(f"{name}_sockel{k}", 0.065, 0.03, m["schwarz"], loc=(d * a, 0, 0.065), parent=piv, segs=12, line=0)
    T.box(f"{name}_gewicht", (0.55, 0.16, 0.3), m["schwarz"], loc=(-d * 0.45, 0, 0), parent=piv, line=0.004)
    T.box(f"{name}_nabe", (0.3, 0.14, 0.2), m["grau"], loc=(0, 0, 0), parent=piv, line=0.003)
    return piv


def schilder(m):
    # Andreaskreuze an beiden Seiten der Schranken (vier Masten)
    for k, (x, y, b) in enumerate(((4.95, SCHRANKE_S - 0.9, -1), (-4.95, SCHRANKE_S - 0.9, -1),
                                   (-4.95, SCHRANKE_N + 0.9, 1), (4.95, SCHRANKE_N + 0.9, 1))):
        andreaskreuz(f"ak{k}", x, y, b, m)
    schranken_antrieb(m)
    # Baken (rechts für Nordfahrer, links für Südfahrer) mit Gefahrzeichen und Tempo 70 an der dreistreifigen
    for side, x, ys, rz in ((1, 4.35, (-80.0, -160.0, -240.0), 0), (-1, -4.35, (87.0, 167.0, 247.0), 180)):
        for n, y in zip((1, 2, 3), ys):
            T.box(f"bakenpfahl{side}{n}", (0.08, 0.08, 1.3), m["grau"], loc=(x, y + side * 0.06, 0.4), line=0.003)
            T.plane(f"bake{side}{n}", (0.34, 1.9), T.mat(f"Bake{n}", "#ffffff", tex=tex(f"bake_{n}.png")),
                    loc=(x, y, 1.15), rot=(90, 0, rz))
        y3 = ys[2]
        T.plane(f"zeichen151_{side}", (1.0, 1.0), T.mat("Zeichen151", "#ffffff", tex=tex("schild_bue.png")),
                loc=(x, y3, 2.55), rot=(90, 0, rz))
        T.plane(f"tempo70_{side}", (0.75, 0.75), T.mat("Tempo70", "#ffffff", tex=tex("tempo70.png")),
                loc=(x, y3 - side * 12.0, 2.1), rot=(90, 0, rz))
        T.box(f"tempomast{side}", (0.07, 0.07, 2.2), m["grau"], loc=(x, y3 - side * 12.0 + side * 0.05, 1.0), line=0.003)
    # Ortsschild Kreuzbach nach dem Übergang (zwei gelbe Pfosten)
    T.plane("ortsschild", (1.6, 0.74), T.mat("Ortsschild", "#ffcc00", tex=tex("ortsschild.png")), loc=(4.7, 16.0, 1.85))
    for s in (-1, 1):
        T.box(f"ortsschild_pfosten{s}", (0.07, 0.07, 2.2), m["grau"], loc=(4.7 + s * 0.6, 16.05, 1.0), line=0.003)
    # Leitpfosten alle 50 m (weiß, schwarze Banderole, Rückstrahler: rechts orange, links weiß)
    ys = [y for y in range(-400, 260, 50) if not (-25 < y < 30)]
    for side, x in ((1, 4.25), (-1, -4.25)):
        viele(f"leitpfosten{side}", (0.12, 0.12, 1.0), m["weiss"], [(x, y, 0.5) for y in ys], line=0.003)
        viele(f"banderole{side}", (0.125, 0.125, 0.25), m["schwarz"], [(x, y, 0.85) for y in ys], line=0)
        viele(f"strahler{side}", (0.06, 0.02, 0.12), T.mat("Strahler" if side > 0 else "StrahlerW",
                                                           "#ff8a00" if side > 0 else "#ffffff"),
              [(x, y - side * 0.07, 0.85) for y in ys], line=0)
    # Schaltkasten, Relaishaus (Beton), Wegkreuz
    T.box("schaltkasten", (1.0, 0.6, 1.5), m["grau"], loc=(6.4, SCHRANKE_S - 2.6, 0.5), line=0.006, bevel=0.02)
    T.box("schaltkasten_fuge", (0.02, 0.62, 1.3), m["schwarz"], loc=(6.4, SCHRANKE_S - 2.6, 0.5), line=0)
    T.plane("schaltkasten_warn", (0.22, 0.22), T.mat("WarnBlitz", "#f2c200", tex=tex("warn_blitz.png")),
            loc=(6.4, SCHRANKE_S - 2.91, 0.95))
    T.box("relaishaus", (3.2, 2.6, 2.7), m["beton"], loc=(10.2, SCHRANKE_S - 6.5, FELD_Z + 1.35), line=0.012)
    T.box("relaishaus_dach", (3.5, 2.9, 0.18), m["grau"], loc=(10.2, SCHRANKE_S - 6.5, FELD_Z + 2.78), line=0.008)
    T.box("relaishaus_tuer", (0.95, 0.05, 2.0), m["grau"], loc=(9.6, SCHRANKE_S - 7.82, FELD_Z + 1.0), line=0.004)
    T.box("wegkreuz_pfahl", (0.16, 0.16, 2.9), m["holz"], loc=(-7.2, -10.5, FELD_Z + 1.45), line=0.006)
    T.box("wegkreuz_balken", (1.1, 0.16, 0.16), m["holz"], loc=(-7.2, -10.5, FELD_Z + 2.35), line=0.006)
    for s in (-1, 1):
        o = T.box(f"wegkreuz_dach{s}", (0.05, 0.45, 0.5), m["holz"], loc=(-7.2 + s * 0.16, -10.5, FELD_Z + 2.98), line=0.004)
        o.rotation_euler[1] = math.radians(s * 40)
    T.box("wegkreuz_sockel", (0.6, 0.6, 0.3), m["beton"], loc=(-7.2, -10.5, FELD_Z + 0.15), line=0.005)


# ---------------------------------------------------------------------------------------------- Umgebung
def baum(name, x, y, s, r):
    stamm = T.mat("Stamm", "#6b4a32")
    farbe = T.mat(f"Krone{r % 3}", ("#4f8a3e", "#5c9a47", "#3f7434")[r % 3])
    T.cylinder(f"{name}_stamm", 0.2 * s, 3.0 * s, stamm, loc=(x, y, FELD_Z + 1.5 * s), line=0.01, segs=10)
    T.ellipsoid(f"{name}_krone", (3.4 * s, 3.4 * s, 3.8 * s), farbe, loc=(x, y, FELD_Z + 4.4 * s), line=0.02, segs=14,
                rings=9)
    T.ellipsoid(f"{name}_krone2", (2.4 * s, 2.4 * s, 2.6 * s), farbe, loc=(x + 0.9 * s, y - 0.5 * s, FELD_Z + 5.5 * s),
                line=0.015, segs=12, rings=8)


def haus(name, x, y, b, t, h, wand, dach, rz=0.0):
    """Einfamilienhaus mit Satteldach (First entlang der Breite b), Fenstern und Tür; Front nach −Y vor der Drehung."""
    piv = T.empty(name, (x, y, FELD_Z))
    piv.rotation_euler[2] = math.radians(rz)
    T.box(f"{name}_wand", (b, t, h), T.mat(f"Wand_{wand}", wand), loc=(0, 0, h / 2), parent=piv, line=0.02)
    prisma(f"{name}_dach", b + 0.7, t + 0.9, 0.55 * t, T.mat(f"Dach_{dach}", dach), (0, 0, h), parent=piv, line=0.02)
    glas, rahmen = T.mat("HausFenster", "#8fb4cf"), T.mat("HausRahmen", "#f4f4f0")
    for e in range(int(h / 2.8)):
        for k in range(int(b / 2.6)):
            xx = -b / 2 + 1.6 + k * 2.6
            if xx > b / 2 - 1.0:
                continue
            T.box(f"{name}_rahmen_{e}_{k}", (1.2, 0.08, 1.3), rahmen, loc=(xx, -t / 2 - 0.03, 1.5 + e * 2.8), parent=piv,
                  line=0.008)
            T.box(f"{name}_glas_{e}_{k}", (1.0, 0.09, 1.1), glas, loc=(xx, -t / 2 - 0.05, 1.5 + e * 2.8), parent=piv, line=0)
    T.box(f"{name}_tuer", (1.1, 0.08, 2.1), T.mat("Haustuer", "#7a4b2e"), loc=(b / 2 - 1.2, -t / 2 - 0.03, 1.05),
          parent=piv, line=0.008)


def umgebung(m):
    r = random.Random(11)
    # Bäume nahe am Übergang und als Allee-Reste entlang der Straße
    for k, (x, y, s) in enumerate(((-13.0, -22.0, 1.2), (14.0, 26.0, 1.1), (-19.0, 33.0, 1.3), (17.0, -42.0, 1.0),
                                   (-11.0, -70.0, 1.15), (12.0, -118.0, 1.2), (-12.5, -175.0, 1.1), (13.0, -230.0, 1.25),
                                   (-14.0, -290.0, 1.2), (24.0, 48.0, 1.0), (-30.0, 14.0, 1.4), (35.0, -12.0, 1.3))):
        baum(f"baum{k}", x, y, s, k)
    # Hecke rechts am Feldrand, Silageballen
    for k in range(26):
        hx, hh = 42.0 + r.uniform(-0.6, 0.6), 2.2 + 0.6 * r.random()
        if abs(-150.0 + 7.0 * k - (GLEIS_A + GLEIS_B) / 2) < 9.0:     # nicht auf den Gleisen
            continue
        T.ellipsoid(f"hecke{k}", (3.2, 3.0, hh), T.mat("Hecke", "#4a7d3a"),
                    loc=(hx, -150.0 + 7.0 * k, FELD_Z + 0.8), line=0.012, segs=12, rings=8)
    for k, (x, y) in enumerate(((22.0, -60.0), (23.6, -60.6), (22.8, -58.6), (30.0, -95.0), (31.5, -95.4))):
        T.cylinder(f"ballen{k}", 0.7, 1.2, T.mat("Silageballen", "#eef0ee"), loc=(x, y, FELD_Z + 0.7), axis="X", segs=18,
                   line=0.008)
    # Waldrand im Hintergrund (Norden und Westen)
    for k in range(70):
        x = -260.0 + 8.0 * k + r.uniform(-3, 3)
        y = 230.0 + r.uniform(-6, 10)
        s = r.uniform(1.6, 2.4)
        T.ellipsoid(f"wald_n{k}", (9 * s, 8 * s, 12 * s), T.mat(f"Wald{k % 3}", ("#2f5a2c", "#386633", "#2a5228")[k % 3]),
                    loc=(x, y, FELD_Z + 5.5 * s), line=0.03, segs=12, rings=8)
    for k in range(50):
        y = -360.0 + 11.0 * k + r.uniform(-3, 3)
        s = r.uniform(1.6, 2.6)
        T.ellipsoid(f"wald_w{k}", (8 * s, 9 * s, 12 * s), T.mat(f"Wald{k % 3}", "#2f5a2c"),
                    loc=(-170.0 + r.uniform(-8, 8), y, FELD_Z + 5.5 * s), line=0.03, segs=12, rings=8)
    # Hügel am Horizont
    for k, (x, y, sx, sz) in enumerate(((-600, 900, 900, 140), (300, 1100, 1200, 180), (1100, 500, 900, 150),
                                        (-1200, 200, 1000, 160), (900, -700, 1000, 120), (-900, -900, 1100, 140))):
        T.ellipsoid(f"huegel{k}", (sx, sx * 0.7, sz), T.mat("Huegel", "#7d9a86"), loc=(x, y, FELD_Z - sz * 0.15), line=0,
                    segs=20, rings=10)
    # Dorf Kreuzbach jenseits der Gleise
    hauser = ((-14.0, 30.0, 9.0, 8.0, 5.6, "#e9dcc2", "#a8432f", 0), (-28.0, 44.0, 10.0, 9.0, 6.0, "#d8c7a8", "#8a3a2a", 10),
              (14.5, 36.0, 8.5, 8.0, 5.4, "#f0e6d2", "#9b3d2c", -5), (27.0, 52.0, 11.0, 9.0, 6.2, "#cbb8a0", "#7c3426", 8),
              (-44.0, 60.0, 9.0, 8.0, 5.6, "#e5d5b8", "#a8432f", -12), (40.0, 70.0, 9.5, 8.5, 5.8, "#d9cbb5", "#8a3a2a", 4),
              (-12.0, 74.0, 10.0, 9.0, 6.0, "#efe2c9", "#9b3d2c", 3), (12.0, 88.0, 9.0, 8.0, 5.6, "#d2c2a6", "#a8432f", -6))
    for k, (x, y, b, t, h, wand, dach, rz) in enumerate(hauser):
        haus(f"haus{k}", x, y, b, t, h, wand, dach, rz)
    # Kirche mit spitzem Turm
    kw = T.mat("Kirche", "#efe9dc")
    T.box("kirche_schiff", (9.0, 18.0, 8.0), kw, loc=(-30.0, 100.0, FELD_Z + 4.0), line=0.03)
    prisma("kirche_dach", 19.0, 10.4, 5.0, T.mat("Kirchdach", "#6e2f24"), (-30.0, 100.0, FELD_Z + 8.0), rot_z=90)
    T.box("kirche_turm", (5.0, 5.0, 17.0), kw, loc=(-30.0, 88.5, FELD_Z + 8.5), line=0.03)
    T.cylinder("kirche_spitze", 3.6, 10.0, T.mat("Turmdach", "#3f4a52"), loc=(-30.0, 88.5, FELD_Z + 22.0), segs=4, r2=0.0,
               line=0.03)
    T.box("kirche_uhr", (1.6, 0.1, 1.6), T.mat("Kirchuhr", "#f4f1e8"), loc=(-30.0, 85.95, FELD_Z + 13.5), line=0.01)
    # Stromleitung (Holzmasten) links der Straße
    pole = []
    for y in range(-400, 250, 45):
        if -14 < y < 18:
            continue
        T.cylinder(f"strommast{y}", 0.13, 8.5, m["holz"], loc=(-8.0, y, FELD_Z + 4.25), segs=8, line=0.008)
        T.box(f"traverse{y}", (1.8, 0.12, 0.12), m["holz"], loc=(-8.0, y, FELD_Z + 8.0), line=0.005)
        for j, dx in enumerate((-0.75, 0.0, 0.75)):
            T.cylinder(f"strom_iso{y}_{j}", 0.05, 0.16, m["weiss"], loc=(-8.0 + dx, y, FELD_Z + 8.14), segs=8, line=0)
        pole.append(y)
    for a, b in zip(pole, pole[1:]):
        if b - a > 50:
            continue
        for dx in (-0.75, 0.0, 0.75):
            stab(f"stromdraht{a}_{dx}", (-8.0 + dx, a, FELD_Z + 8.22), (-8.0 + dx, b, FELD_Z + 8.22), 0.012, m["draht"],
                 None, segs=5)
    wolken(None)


# ---------------------------------------------------------------------------------------------- Fahrzeuge
def laster(name="laster", loc=(0.0, 0.0, 0.0)):
    gelb, mulde = T.mat("LasterGelb", "#f0b419"), T.mat("LasterMulde", "#e3a01a")
    dunkel, glas = T.mat("LasterDunkel", "#26282c"), T.mat("LasterGlas", "#2c3e50")
    reifen, chrom = T.mat("Reifen", "#18181b"), T.mat("AutoChrom", "#c9ced6")
    piv = T.empty(name, loc)
    T.box(f"{name}_rahmen", (1.0, 9.0, 0.32), dunkel, loc=(0, 0, 0.95), parent=piv, line=0.008)
    T.box(f"{name}_kabine", (2.45, 1.95, 2.25), gelb, loc=(0, 3.62, 2.08), parent=piv, line=0.012, bevel=0.06)
    T.box(f"{name}_front", (2.1, 0.05, 0.9), glas, loc=(0, 4.61, 2.6), parent=piv, line=0.004)
    for sx in (-1, 1):
        T.box(f"{name}_seitenfenster{sx}", (0.05, 0.95, 0.8), glas, loc=(sx * 1.235, 3.95, 2.58), parent=piv, line=0.003)
        T.box(f"{name}_spiegelarm{sx}", (0.35, 0.05, 0.05), dunkel, loc=(sx * 1.38, 4.3, 2.75), parent=piv, line=0.002)
        T.box(f"{name}_spiegel{sx}", (0.08, 0.18, 0.42), dunkel, loc=(sx * 1.56, 4.3, 2.55), parent=piv, line=0.003)
        T.box(f"{name}_licht{sx}", (0.36, 0.06, 0.2), T.mat("Scheinwerfer", "#fff6c9"), loc=(sx * 0.86, 4.63, 1.28),
              parent=piv, line=0.003)
        T.box(f"{name}_ruecklicht{sx}", (0.32, 0.05, 0.16), T.mat("Ruecklicht", "#d8262e"), loc=(sx * 1.0, -4.62, 1.12),
              parent=piv, line=0.003)
        T.box(f"{name}_tritt{sx}", (0.12, 0.5, 0.06), dunkel, loc=(sx * 1.2, 3.5, 0.75), parent=piv, line=0.002)
        T.cylinder(f"{name}_tank{sx}", 0.3, 1.3, chrom, loc=(sx * 0.9, 1.6, 0.95), axis="Y", parent=piv, segs=14, line=0.004)
        T.box(f"{name}_lappen{sx}", (0.5, 0.03, 0.55), dunkel, loc=(sx * 1.05, -4.5, 0.55), parent=piv, line=0.002)
    T.box(f"{name}_grill", (1.6, 0.06, 0.62), dunkel, loc=(0, 4.62, 1.48), parent=piv, line=0.003)
    T.box(f"{name}_stoss", (2.5, 0.28, 0.3), dunkel, loc=(0, 4.72, 0.98), parent=piv, line=0.004)
    T.cylinder(f"{name}_rundum", 0.13, 0.2, T.mat("Rundumleuchte", "#ff9a1a"), loc=(0, 3.3, 3.32), parent=piv, segs=12,
               line=0.003)
    T.box(f"{name}_mulde", (2.5, 6.6, 1.3), mulde, loc=(0, -1.3, 1.86), parent=piv, line=0.012)
    T.box(f"{name}_muldenrand", (2.56, 6.66, 0.1), T.mat("LasterRand", "#b97f10"), loc=(0, -1.3, 2.52), parent=piv,
          line=0.005)
    for k in range(7):
        for sx in (-1, 1):
            T.box(f"{name}_rippe{k}{sx}", (0.06, 0.12, 1.3), T.mat("LasterRand", "#b97f10"),
                  loc=(sx * 1.27, -4.3 + 1.0 * k, 1.86), parent=piv, line=0.002)
    T.ellipsoid(f"{name}_kies", (2.3, 6.2, 0.9), T.mat("Kies", "#a39582"), loc=(0, -1.3, 2.52), parent=piv, line=0.006,
                segs=16, rings=8)
    T.box(f"{name}_unterfahr", (2.2, 0.12, 0.15), T.mat("SignalRot", "#c8161e"), loc=(0, -4.75, 0.62), parent=piv,
          line=0.003)
    for k in range(4):
        T.box(f"{name}_unterfahr_w{k}", (0.24, 0.125, 0.155), T.mat("Weiss", "#f4f4f0"), loc=(-0.85 + 0.56 * k, -4.75, 0.62),
              parent=piv, line=0)
    for y in (3.6, -2.6, -3.9):
        for sx in (-1, 1):
            T.cylinder(f"{name}_rad{sx}{y}", 0.52, 0.42 if y > 0 else 0.62, reifen, loc=(sx * 1.08, y, 0.52), axis="X",
                       parent=piv, line=0.008, segs=20)
            T.cylinder(f"{name}_nabe{sx}{y}", 0.22, 0.44 if y > 0 else 0.64, chrom, loc=(sx * 1.08, y, 0.52), axis="X",
                       parent=piv, line=0.003, segs=12)
    heck = T.plane(f"{name}_heckschild", (2.2, 0.74), T.mat("LasterHeck", "#f0b419", tex=tex("laster_heck.png")),
                   loc=(0, -4.63, 1.9), parent=piv)
    kz = T.plane(f"{name}_kennzeichen", (0.52, 0.12), T.mat("Kennzeichen", "#ffffff", tex=tex("kennzeichen.png")),
                 loc=(0, -4.83, 0.9), parent=piv)
    return piv, [heck, kz]


def transporter(name="transporter", loc=(0.0, 0.0, 0.0)):
    weiss, glas = T.mat("VanWeiss", "#efefeb"), T.mat("VanGlas", "#27384a")
    dunkel, reifen, chrom = T.mat("VanDunkel", "#2a2c30"), T.mat("Reifen", "#18181b"), T.mat("AutoChrom", "#c9ced6")
    piv = T.empty(name, loc)
    T.box(f"{name}_koerper", (2.0, 4.1, 2.05), weiss, loc=(0, -0.55, 1.47), parent=piv, line=0.012, bevel=0.08)
    T.box(f"{name}_haube", (1.96, 1.1, 0.8), weiss, loc=(0, 2.05, 0.87), parent=piv, line=0.01, bevel=0.1)
    o = T.box(f"{name}_front", (1.86, 0.06, 1.05), glas, loc=(0, 1.62, 1.85), parent=piv, line=0.004)
    o.rotation_euler[0] = math.radians(-28)
    for sx in (-1, 1):
        T.box(f"{name}_seite{sx}", (0.04, 0.9, 0.62), glas, loc=(sx * 1.005, 1.0, 1.85), parent=piv, line=0.003)
        T.box(f"{name}_spiegel{sx}", (0.1, 0.12, 0.28), dunkel, loc=(sx * 1.12, 1.45, 1.6), parent=piv, line=0.003)
        T.box(f"{name}_licht{sx}", (0.34, 0.05, 0.16), T.mat("Scheinwerfer", "#fff6c9"), loc=(sx * 0.68, 2.61, 1.02),
              parent=piv, line=0.003)
        T.box(f"{name}_rueck{sx}", (0.1, 0.05, 0.5), T.mat("Ruecklicht", "#d8262e"), loc=(sx * 0.9, -2.62, 1.2),
              parent=piv, line=0.003)
        for sy, y in ((1, 1.75), (-1, -1.85)):
            T.cylinder(f"{name}_rad{sx}{sy}", 0.36, 0.26, reifen, loc=(sx * 0.9, y, 0.36), axis="X", parent=piv, segs=20,
                       line=0.006)
            T.cylinder(f"{name}_felge{sx}{sy}", 0.2, 0.28, chrom, loc=(sx * 0.9, y, 0.36), axis="X", parent=piv, segs=14,
                       line=0.002)
    T.box(f"{name}_grill", (1.2, 0.05, 0.3), dunkel, loc=(0, 2.61, 0.95), parent=piv, line=0.003)
    T.box(f"{name}_stoss", (2.0, 0.18, 0.26), dunkel, loc=(0, 2.66, 0.58), parent=piv, line=0.004)
    for sx in (-0.7, 0.7):   # Dachträger mit Leiter
        T.box(f"{name}_traeger{sx}", (0.06, 3.6, 0.06), chrom, loc=(sx, -0.6, 2.55), parent=piv, line=0.002)
    for k in range(9):
        T.box(f"{name}_sprosse{k}", (1.2, 0.05, 0.04), chrom, loc=(0, -2.2 + 0.4 * k, 2.6), parent=piv, line=0.002)
    kz = T.plane(f"{name}_kennzeichen", (0.52, 0.12), T.mat("Kennzeichen", "#ffffff", tex=tex("kennzeichen.png")),
                 loc=(0, 2.76, 0.6), rot=(90, 0, 180), parent=piv)
    return piv, [kz]


def zug(name, loc, rot_z, wagen=ZUG_WAGEN, sa_x=None):
    """Regionalzug aus `wagen` Wagen; Front bei lokalem x=0, Wagen nach −x. Rad-Unterkante auf Schienenoberkante (z=0).
    sa_x: lokales x des Stromabnehmers (Standard: mittlerer Wagen)."""
    weiss, rot = T.mat("ZugWeiss", "#f2f2ee"), T.mat("ZugRot", "#c8102e")
    grau, fenster = T.mat("ZugGrau", "#5d6168"), T.mat("ZugFenster", "#1b2836")
    tuer, dunkel = T.mat("ZugTuer", "#d5d8db"), T.mat("ZugDunkel", "#222429")
    licht, rueck = T.mat("ZugLicht", "#fffbe6"), T.mat("ZugRueck", "#ff2a1a")
    piv = T.empty(name, loc)
    piv.rotation_euler[2] = math.radians(rot_z)
    L = ZUG_WAGEN_L
    for w in range(wagen):
        x1 = -0.0 - w * (L + 0.6)            # Vorderkante dieses Wagens
        xc = x1 - L / 2
        vorn = w == 0
        hinten = w == wagen - 1
        kx0 = x1 - (1.4 if vorn else 0.0)     # Kasten endet vor der Nase
        kx1 = x1 - L + (1.4 if hinten else 0.0)
        kl, kc = kx0 - kx1, (kx0 + kx1) / 2
        T.box(f"{name}_kasten{w}", (kl, 2.9, 3.25), weiss, loc=(kc, 0, 2.38), parent=piv, line=0.014, bevel=0.06)
        T.box(f"{name}_streifen{w}", (kl + 0.02, 2.92, 0.36), rot, loc=(kc, 0, 1.12), parent=piv, line=0)
        T.box(f"{name}_dach{w}", (kl - 0.4, 2.5, 0.28), grau, loc=(kc, 0, 4.1), parent=piv, line=0.008, bevel=0.05)
        for j in range(2):
            T.box(f"{name}_klima{w}{j}", (2.6, 1.6, 0.35), grau, loc=(kc + (j - 0.5) * 9.0, 0, 4.36), parent=piv, line=0.006)
        T.box(f"{name}_fensterband{w}", (kl - 1.2, 2.93, 0.86), fenster, loc=(kc, 0, 2.62), parent=piv, line=0.004)
        n = int((kl - 1.6) / 2.3)
        for j in range(n + 1):
            T.box(f"{name}_holm{w}_{j}", (0.18, 2.95, 0.86), weiss, loc=(kx1 + 0.8 + j * (kl - 1.6) / n, 0, 2.62),
                  parent=piv, line=0)
        for dx in (-7.0, 7.0):
            T.box(f"{name}_tuer{w}{dx}", (1.4, 2.96, 2.05), tuer, loc=(xc + dx, 0, 1.75), parent=piv, line=0.004)
            T.box(f"{name}_tuerfenster{w}{dx}", (0.95, 2.97, 0.85), fenster, loc=(xc + dx, 0, 2.3), parent=piv, line=0)
            T.box(f"{name}_tuerkante{w}{dx}", (0.06, 2.98, 2.05), rot, loc=(xc + dx, 0, 1.75), parent=piv, line=0)
        for bx in (kx0 - 2.6, kx1 + 2.6):
            T.box(f"{name}_drehgestell{w}{bx:.0f}", (2.8, 2.3, 0.55), dunkel, loc=(bx, 0, 0.62), parent=piv, line=0.006)
            for ax in (-1.05, 1.05):
                for sy in (-1, 1):
                    T.cylinder(f"{name}_rad{w}{bx:.0f}{ax}{sy}", 0.43, 0.14, T.mat("Reifen", "#18181b"),
                               loc=(bx + ax, sy * SPUR, 0.43), axis="Y", parent=piv, segs=18, line=0.004)
        T.box(f"{name}_schuerze{w}", (kl - 6.4, 2.6, 0.5), dunkel, loc=(kc, 0, 0.92), parent=piv, line=0.004)
        if not hinten:
            T.box(f"{name}_balg{w}", (0.9, 2.3, 2.9), dunkel, loc=(x1 - L - 0.3, 0, 2.3), parent=piv, line=0.006)
        if hinten:
            T.box(f"{name}_heck", (1.4, 2.9, 3.25), rot, loc=(kx1 - 0.7, 0, 2.38), parent=piv, line=0.012, bevel=0.08)
            for sy in (-1, 1):
                T.box(f"{name}_ruecklicht{sy}", (0.06, 0.24, 0.14), rueck, loc=(kx1 - 1.42, sy * 0.95, 1.4), parent=piv,
                      line=0.002)
    # Nase (Wagen 0): rote Front, schräge Scheibe, Zielanzeige, drei Spitzenlichter, Kupplung, Schienenräumer
    T.box(f"{name}_nase", (1.4, 2.9, 1.75), rot, loc=(-0.7, 0, 1.55), parent=piv, line=0.012, bevel=0.1)
    o = T.box(f"{name}_scheibe", (2.0, 2.6, 0.08), fenster, loc=(-0.95, 0, 3.05), parent=piv, line=0.006)
    o.rotation_euler[1] = math.radians(-58)
    for sy in (-1, 1):
        o = T.box(f"{name}_wange{sy}", (1.9, 0.12, 1.75), rot, loc=(-0.95, sy * 1.39, 3.1), parent=piv, line=0.006)
        o.rotation_euler[1] = math.radians(-58)
    T.box(f"{name}_stirn", (0.55, 2.9, 0.5), rot, loc=(-1.6, 0, 4.0), parent=piv, line=0.008, bevel=0.05)
    zz = T.plane(f"{name}_ziel", (1.7, 0.22), T.mat("Zugziel", "#0a0a0c", tex=tex("zugziel.png")),
                 loc=(-1.32, 0, 3.92), rot=(90, 0, 90), parent=piv)
    for k, (y, z, r) in enumerate(((-0.95, 1.3, 0.15), (0.95, 1.3, 0.15), (0.0, 4.15, 0.085))):   # oberes Licht über der Anzeige
        T.cylinder(f"{name}_licht{k}", r, 0.06, licht, loc=(0.02 if z < 2 else -1.30, y, z), axis="X", parent=piv,
                   segs=18, line=0.003)
    for sy in (-1, 1):
        T.box(f"{name}_schluss{sy}", (0.05, 0.16, 0.1), T.mat("ZugRueckAus", "#5a1010"), loc=(0.01, sy * 1.2, 1.3),
              parent=piv, line=0.002)
    T.box(f"{name}_kupplung", (0.5, 0.5, 0.35), dunkel, loc=(0.05, 0, 0.95), parent=piv, line=0.004)
    o = T.box(f"{name}_raeumer", (0.25, 2.6, 0.55), dunkel, loc=(0.0, 0, 0.42), parent=piv, line=0.005)
    o.rotation_euler[1] = math.radians(20)
    # Stromabnehmer auf dem mittleren Wagen (berührt den Fahrdraht bei z=5,5)
    px = -(L + 0.6) - L / 2 + 4.0 if sa_x is None else sa_x
    T.box(f"{name}_sa_fuss", (1.4, 1.0, 0.2), dunkel, loc=(px, 0, 4.32), parent=piv, line=0.004)
    stab(f"{name}_sa_unten", (px - 0.5, 0, 4.4), (px + 0.9, 0, 5.0), 0.04, dunkel, piv, segs=6, line=0.002)
    stab(f"{name}_sa_oben", (px + 0.9, 0, 5.0), (px - 0.1, 0, 5.43), 0.035, dunkel, piv, segs=6, line=0.002)
    T.box(f"{name}_sa_wippe", (0.25, 1.7, 0.06), T.mat("Silber", "#c9ced6"), loc=(px - 0.1, 0, 5.46), parent=piv, line=0.002)
    # Lichtsterne vor den Spitzenlichtern (Größe wird je Bild gesetzt: 0 = aus)
    flares = []
    fl_m = T.mat("ZugFlare", "#fffbe6")
    for k, (y, z) in enumerate(((-0.95, 1.3), (0.95, 1.3), (0.0, 4.15))):
        fl = T.empty(f"{name}_flare{k}", (0.15 if z < 2 else -1.2, y, z), piv)
        for j, (w, ang) in enumerate(((2.2, 0), (2.2, 90), (1.0, 45), (1.0, -45))):
            o = T.box(f"{name}_flare{k}_{j}", (0.012, w, 0.07 if w > 1.5 else 0.05), fl_m, parent=fl, line=0)
            o.rotation_euler[0] = math.radians(ang)
        fl.scale = (0.001, 0.001, 0.001)
        flares.append(fl)
    return piv, [zz], flares


def wolffs_auto(loc):
    """Herr Wolffs blauer Kombi (set_hof.auto) mit Hintertür rechts (beweglich), Handbremse mit Finns Hand, Duftbaum,
    Uhr/Radio-Display, Armaturen-Details, Unterboden."""
    root, glas, halter = HOF.auto("blaues_auto", farbe="#2a5db0", loc=loc, rot=0.0, innen=True, glas=True,
                                  tuer_hr=True)
    dunkel, chrom = T.mat("AutoDunkel", "#1d1f24"), T.mat("AutoChrom", "#c9ced6")
    # Handbremse (Drehpunkt vorn am Hebel, Hebel nach hinten; ziehen = negativer Winkel um X)
    hb = T.empty("blaues_auto_handbremse", (0.0, 0.46, 0.72), root, rot=(-8, 0, 0))
    T.box("blaues_auto_hb_hebel", (0.05, 0.34, 0.05), T.mat("HbHebel", "#43474f"), loc=(0, -0.17, 0.0), parent=hb,
          line=0.002, bevel=0.012)
    T.box("blaues_auto_hb_griff", (0.065, 0.16, 0.065), T.mat("Griff", "#8a8f99"), loc=(0, -0.29, 0.005), parent=hb,
          line=0.002, bevel=0.02)
    T.cylinder("blaues_auto_hb_knopf", 0.014, 0.03, chrom, loc=(0, -0.375, 0.008), axis="Y", parent=hb, segs=10, line=0)
    T.box("blaues_auto_hb_balg", (0.12, 0.16, 0.05), dunkel, loc=(0.0, 0.40, 0.70), parent=root, line=0.002)
    # Finns Hand am Hebel (nur in der Handbremsen-Einstellung sichtbar; sonst nach unten weggeschoben)
    hand = T.empty("blaues_auto_finnhand", (0, -0.29, 0.0), hb)
    haut, aermel = T.mat("Finn_haut", "#efc4a2"), T.mat("Finn_aermel", "#27365c")
    T.ellipsoid("blaues_auto_fh_hand", (0.1, 0.11, 0.075), haut, loc=(0.02, 0.0, 0.03), parent=hand, line=0.003)
    for k in range(4):
        T.ellipsoid(f"blaues_auto_fh_finger{k}", (0.026, 0.07, 0.026), haut, loc=(-0.035, -0.03 + 0.022 * k, 0.0),
                    parent=hand, line=0.002)
    T.ellipsoid("blaues_auto_fh_daumen", (0.026, 0.06, 0.026), haut, loc=(0.05, 0.04, 0.045), parent=hand, line=0.002)
    stab("blaues_auto_fh_arm", (0.06, 0.03, 0.06), (0.3, -0.12, 0.38), 0.045, aermel, hand, segs=10, line=0.003)
    # Duftbaum am Innenspiegel (pendelt)
    db = T.empty("blaues_auto_duftbaum", (0.0, 0.64, 1.53), root)
    T.box("blaues_auto_db_faden", (0.004, 0.004, 0.12), T.mat("Faden", "#e8e2d0"), loc=(0, 0, -0.06), parent=db, line=0)
    for k, (w, z) in enumerate(((0.07, -0.14), (0.055, -0.18), (0.04, -0.215))):
        T.box(f"blaues_auto_db_tanne{k}", (w, 0.006, 0.05), T.mat("Duftbaum", "#2f9e44"), loc=(0, 0, z), parent=db, line=0.001)
    # Uhr/Radio-Display mittig im Armaturenbrett (Textur je Einstellung, Material Uhr_bild)
    T.box("blaues_auto_radio", (0.36, 0.05, 0.2), dunkel, loc=(0, 0.765, 0.99), parent=root, line=0.003)
    uhr = T.plane("blaues_auto_uhr", (0.24, 0.092), T.mat("Uhr_bild", "#08121a", tex=tex("uhr_0818.png")),
                  loc=(0, 0.737, 1.02), parent=root)
    for k in range(4):
        T.cylinder(f"blaues_auto_knopf{k}", 0.012, 0.02, chrom, loc=(-0.12 + 0.08 * k, 0.737, 0.93), axis="Y", parent=root,
                   segs=8, line=0)
    T.box("blaues_auto_innenleuchte", (0.16, 0.08, 0.025), T.mat("Leuchte", "#eeeae0"), loc=(0, 0.42, 1.665), parent=root,
          line=0.002, bevel=0.008)
    # Unterboden/Schweller: verdeckt von außen die Füße der sitzenden Figuren
    T.box("blaues_auto_unterboden", (1.66, 3.9, 0.24), dunkel, loc=(0, 0.0, 0.21), parent=root, line=0.004)
    # Armaturenbrett-Details (aus Finns Sicht vorn rechts gut zu sehen)
    oben = T.mat("ArmaturOben", "#3b3e45")
    T.box("blaues_auto_armatur_oben", (1.56, 0.36, 0.012), oben, loc=(0, 1.0, 1.112), parent=root, line=0.002)
    T.box("blaues_auto_defroster", (1.1, 0.05, 0.006), dunkel, loc=(0, 1.15, 1.12), parent=root, line=0)
    T.box("blaues_auto_kombi_hutze", (0.46, 0.2, 0.1), dunkel, loc=(-0.40, 0.86, 1.15), parent=root, line=0.003, bevel=0.03)
    for k, x in enumerate((-0.49, -0.31)):
        T.cylinder(f"blaues_auto_instrument{k}", 0.065, 0.01, T.mat("Instrument", "#dfe4ea"), loc=(x, 0.775, 1.075),
                   axis="Y", parent=root, segs=18, line=0.002)
        T.box(f"blaues_auto_nadel{k}", (0.006, 0.004, 0.05), T.mat("Nadel", "#e0362c"), loc=(x + 0.01, 0.768, 1.085),
              parent=root, line=0)
    for k, x in enumerate((-0.68, -0.13, 0.13, 0.68)):
        T.box(f"blaues_auto_duese{k}", (0.15, 0.02, 0.075), dunkel, loc=(x, 0.748, 1.03 if abs(x) < 0.2 else 1.0),
              parent=root, line=0.002, bevel=0.01)
        for j in range(3):
            T.box(f"blaues_auto_lamelle{k}{j}", (0.13, 0.022, 0.006), chrom, loc=(x, 0.746, (1.03 if abs(x) < 0.2 else 1.0)
                                                                                       - 0.022 + 0.022 * j), parent=root, line=0)
    T.box("blaues_auto_warnblink", (0.05, 0.02, 0.035), T.mat("Warnblink", "#d8262e"), loc=(0, 0.74, 1.115), parent=root,
          line=0.001)
    T.box("blaues_auto_handschuhfach", (0.46, 0.006, 0.006), dunkel, loc=(0.42, 0.752, 0.88), parent=root, line=0)
    T.box("blaues_auto_handschuhfach_g", (0.09, 0.02, 0.025), chrom, loc=(0.42, 0.75, 0.86), parent=root, line=0.001)
    T.box("blaues_auto_parkscheibe", (0.15, 0.11, 0.004), T.mat("Parkscheibe", "#1f4fa8"), loc=(0.5, 1.0, 1.12),
          parent=root, line=0.001)
    T.box("blaues_auto_parkscheibe_f", (0.06, 0.05, 0.005), T.mat("Weiss", "#f4f4f0"), loc=(0.52, 1.0, 1.121),
          parent=root, line=0)
    T.ellipsoid("blaues_auto_lenknabe", (0.11, 0.05, 0.11), dunkel, loc=(-0.4, 0.68, 1.0), parent=root, segs=14, rings=8,
                line=0.002)
    T.box("blaues_auto_spiegelglas", (0.22, 0.004, 0.055), T.mat("Spiegelglas", "#9fb3c4"), loc=(0, 0.644, 1.58),
          parent=root, line=0)
    for sx in (-1, 1):
        T.box(f"blaues_auto_sonnenblende{sx}", (0.38, 0.2, 0.018), T.mat("AutoHimmel", "#cfcbc2"),
              loc=(sx * 0.4, 0.62, 1.664), parent=root, line=0.002, bevel=0.007)
    T.cylinder("blaues_auto_schalthebel", 0.012, 0.14, chrom, loc=(0, 0.68, 0.77), parent=root, segs=8, line=0.001)
    T.ellipsoid("blaues_auto_schaltknauf", (0.05, 0.05, 0.05), dunkel, loc=(0, 0.68, 0.85), parent=root, segs=12, rings=8,
                line=0.002)
    return root, glas, halter, uhr


def bewegliches():
    """Nach T.flatten_static(): Schranken, Fahrzeuge, Züge (je ein Objekt, Schilder mit Textur einzeln)."""
    m = M()
    for sy, y in (("s", SCHRANKE_S), ("n", SCHRANKE_N)):
        for sx, links in (("r", False), ("l", True)):
            x = SCHRANKE_X if sx == "r" else -SCHRANKE_X
            licht = T.mat("SchrankeLicht_sl", "#ff2a1a") if (sy, sx) == ("s", "l") else None   # Teil 3: platzt
            piv = schranke_baum(f"schranke_{sy}_{sx}", x, y, links, m, licht=licht)
            T.merge_children(piv, recursive=True)
            piv.rotation_euler[1] = math.radians(OFFEN if not links else -OFFEN)
    piv, keep = laster(loc=(SPUR_X, LASTER_Y, 0.0))
    T.merge_children(piv, recursive=True, keep=keep)
    piv, keep = transporter(loc=(SPUR_X, -30.0, 0.0))
    T.merge_children(piv, recursive=True, keep=keep)
    for name, y, rz in (("zug1", GLEIS_B, 0.0), ("zug2", GLEIS_A, 180.0)):
        if name == "zug2":
            piv, keep, flares = zug(name, (600.0, y, 0.0), rz, wagen=ZUG2_WAGEN, sa_x=ZUG2_SA)
        else:
            piv, keep, flares = zug(name, (-600.0, y, 0.0), rz)
        T.merge_children(piv, recursive=True, keep=keep + flares)
        for fl in flares:
            T.merge_children(fl, recursive=True)


def bauen():
    """Statisches Set (wird mit T.flatten_static() zu einer Mesh)."""
    m = M()
    boden(m)
    gleise(m)
    oberleitung(m)
    schilder(m)
    umgebung(m)


# ---------------------------------------------------------------------------------------------- Teil 3: Effekte
FUNKEN_POOL = 300
BOEGEN = 4


def _kurve(name, laengen, dicke, mat, punkte=None):
    cu = bpy.data.curves.new(name, "CURVE")
    cu.dimensions = "3D"
    cu.bevel_depth = dicke
    cu.bevel_resolution = 2
    cu.use_fill_caps = True
    for k, n in enumerate(laengen):
        sp = cu.splines.new("POLY")
        sp.points.add(n - 1)
        sp.use_smooth = True
        for i in range(n):
            p = punkte[k][i] if punkte is not None else (0.0, 0.0, -50.0 - i * 0.01)
            sp.points[i].co = (p[0], p[1], p[2], 1.0)
    cu.materials.append(mat)
    ob = bpy.data.objects.new(name, cu)
    bpy.context.scene.collection.objects.link(ob)
    return ob


def effekte():
    """Fallender Fahrdraht (zwei Splines, draht.py), Funkenvorrat (je Funke ein eigenes Material für die Farbe),
    Lichtbögen (Kurven), Laras Schuh in der Rille."""
    import draht as DR
    m = M()
    pl = [(x, 0.0, 5.5) for x in [DR.S_L[0] + (DR.REAL["bx"] - DR.S_L[0]) * i / (DR.N_L - 1) for i in range(DR.N_L)]]
    pr = [(x, 0.0, 5.5) for x in [DR.REAL["bx"] + (DR.S_R[0] - DR.REAL["bx"]) * i / (DR.N_R - 1) for i in range(DR.N_R)]]
    _kurve("fahrdraht_fall", (DR.N_L, DR.N_R), DR.R_DRAHT, m["draht"], (pl, pr))
    for k in range(FUNKEN_POOL):
        o = T.box(f"funke_{k:03d}", (1.0, 1.0, 1.0), T.mat(f"Funke_{k:03d}", "#fff2c4"), loc=(0, 0, -60), line=0)
        o.rotation_mode = "QUATERNION"
        o.scale = (0.001, 0.001, 0.001)
    bm = T.mat("Bogen", "#eef6ff")
    for k in range(BOEGEN):
        _kurve(f"bogen_{k}", (10,), 0.02, bm).hide_render = True
    # Schuh (Turnschuh) in der Rille vor der Schiene, Spitze nach Süden
    piv = T.empty("schuh_gleis", (0.0, -80.0, -40.0))
    T.ellipsoid("schuh_gleis_oben", (0.115, 0.25, 0.10), T.mat("SchuhLara", "#e9e4dc"), loc=(0, 0, 0.05), parent=piv,
                line=0.004)
    T.ellipsoid("schuh_gleis_sohle", (0.12, 0.255, 0.04), T.mat("SohleLara", "#f6f3ee"), loc=(0, 0, 0.012),
                parent=piv, line=0.003)
    T.ellipsoid("schuh_gleis_loch", (0.07, 0.11, 0.03), m["schwarz"], loc=(0, 0.05, 0.1), parent=piv, line=0)
    T.merge_children(piv, recursive=True)
