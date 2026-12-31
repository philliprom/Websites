"""Set „strasse“. Folge 5: Baumverkauf vor dem Kiosk, der 8-m-Riese. Folge 3 (TAG = True): Wintertag, Schnee, Laternen aus, Fenster unbeleuchtet, kein Mond, keine Stiefel;
Lichterkette gegenüber hängt noch. Darunter die Beschreibung der Nachtfassung aus Folge 2:

Folge 2: dieselbe Wohnstraße wie in Folge 1, aber am 6. Dezember um halb fünf: dunkel, Schnee auf
den Dächern, Laternen, erleuchtete Fenster, Mond. Sein Haus mit Haustür (beweglich, Türspion), Klingel, Fußmatte mit
Nikolausstiefel (beweglich). Gegenüber Häuser mit Haustüren und Stiefeln davor; das Haus direkt gegenüber trägt eine
rot-grüne Lichterkette (zwei bewegliche Leuchtgruppen zum Blinken).

Koordinaten wie Folge 1: Straße entlang X, Hausfront bei y = 0 (Haus nach +Y), Gehweg y −2,6…0 (Oberkante z = 0),
Fahrbahn y −9,7…−2,7, gegenüber Gehweg und Häuser (Fassaden bei y = −12,3, Blick +Y).
Leuchtende Materialien heißen „L_…“ (bleiben hell), Schnee „H_…“ (nur wenig dunkler), alles andere wird nachtblau.
"""
import math
import os

import props as P
from mathutils import Vector
import toon as T
from nacht import Nacht

HERE = os.path.dirname(os.path.abspath(__file__))
A = os.path.join(HERE, "assets")

TUER = (0.0, 0.0)            # Mitte der Haustür (Öffnung 1,1 × 2,2)
TUER_B, TUER_H = 1.1, 2.2
SPION_Z = 1.55               # Türspion (Höhe)
KLINGEL = (0.85, -0.03, 1.25)
MATTE = (0.0, -0.45)
MOND = (-34.0, -170.0, 74.0)
MOND_R = 7.0
TONNEN = [(2.25, -1.05, "#4a4f57"), (2.95, -1.05, "#2c5aa8")]
GEGEN_Y = -12.3              # Fassaden gegenüber
GEGEN_GEH = -10.75           # Laufweg des Nikolaus auf dem Gehweg gegenüber
# Häuser gegenüber: (x0, x1, Höhe, Fassade, Dach); Tür in der Mitte
GEGEN = ((-20, -12.1, 8.0, "#e6c9a8", "#7a4134"), (-12, -4.1, 7.0, "#bcd3c2", "#5a5f6e"),
         (-4, 4.9, 8.6, "#f0e6d2", "#8a3b2e"), (5, 13, 7.4, "#d6c3e0", "#4f5566"), (13.1, 22, 8.2, "#e8d39a", "#7a4134"))
GEGEN_TUEREN = [((a + b) / 2, GEGEN_Y) for a, b, *_ in GEGEN]
STIEFEL_GEGEN = (0, 1, 3)    # vor diesen Türen steht schon ein Stiefel
LATERNEN = [(-6.2, -2.35, 1), (3.2, -10.0, -1), (-15.0, -10.0, -1), (12.5, -2.35, 1)]   # (x, y, Seite: Arm zur Straße)
LATERNE_BOSS = (3.2, -10.0)
LICHTER_HAUS = 2             # Lichterkette am Haus direkt gegenüber
TAG = True                   # Folge 3: Tagfassung
KIOSK_TUER = (9.2, -0.045)   # Glastür des Kiosks (Mitte, Fassade bei y = 0)
# Folge 5: Baumverkauf vor dem Kiosk
RIESE = (12.2, -1.35)        # Stammfuß des 8-m-Baums (steht rechts neben dem Kiosk)
RIESE_H, RIESE_R = 8.0, 1.25
NETZMASCHINE = (9.75, -1.95)  # Einnetz-Trichter (Auslauf nach +X, Richtung Riese)
KASSE = (8.35, -1.5)         # Klapptisch mit Geldkassette (hier legt er die 50 € hin)
KASSE_Z = 0.78
MARKT = False                # Folge 6: Weihnachtsmarkt auf der Straße vor dem Kiosk statt Baumverkauf
M = (8.0, -6.3)              # Mitte des Marktplatzes (Karussell)
KAR_R = 1.4                  # Radius der Karussell-Plattform
BUDEN = [("punsch", (8.0, -2.75), 0.0, "#2f6b46"), ("lebkuchen", (4.3, -7.9), 90.0, "#8a3b2a"),
         ("waffeln", (11.7, -6.3), -90.0, "#2c4f8a"), ("kerzen", (8.0, -9.85), 180.0, "#6a2f6a")]
TOPF = (8.55, -3.25)         # Kinderpunsch-Topf auf der Theke (Etikett zur Seite, +X)
THEKE_Z = 1.06
# Folge 7: Weihnachtsmann-Hütte mit Vorhang statt Waffelbude, Schlange mit Absperrung, kein Karussell
SCHLANGE = False
STADT = False                # „In dieser Stadt“: alle Fenster erleuchtet (einzeln abschaltbar), Rednerpult, kein Baumverkauf
FENSTER_LICHT = []           # STADT: (name, x, y, z, w, h, front, farbe) der Fenster, die beweglich leuchten
PULT = (-8.2, -1.75)         # STADT: Rednerpult des Bürgermeisters vor dem Nachbarhaus (Blick −Y, zur Straße)
PULT_Z = 1.12                # Oberkante der Pultplatte (schräg)
KNOPF = (PULT[0] + 0.24, PULT[1] - 0.05, PULT_Z + 0.04)   # großer roter Knopf auf dem Pult (rechts)
MIKRO = (PULT[0] - 0.12, PULT[1] - 0.12, PULT_Z + 0.33)   # Mikrofonkopf
QY = -6.1                    # Achse der Schlange (sie läuft von der Hütte nach −X)
VX = 10.15                   # Vorderwand der Hütte mit dem Vorhang (Blick −X, zur Schlange)
HX1 = 12.6                   # Rückwand der Hütte
HB = 0.9                     # halbe Breite der Hütte (y = QY ± HB)
VB = 0.74                    # halbe Breite der Vorhang-Öffnung
VH = 2.3                     # Höhe der Öffnung
THRON = (11.78, QY)          # Thron (Mitte der Sitzfläche ≈ 0,1 m davor), Blick −X
SEIL_Y = 0.6                 # Absperrseile bei QY ± SEIL_Y
SEIL_X = (5.45, 9.95)        # von … bis (Pfosten alle 1,125 m)
STATIV = (10.62, QY - 0.62)  # Fotokamera auf dem Stativ (in der Hütte, links vom Eingang)


def fenster(name, x, y, z, w, h, front=-1, rahmen="#f4f2ec", licht=None):
    """Fenster (front −1: Fassade schaut nach −Y, +1: nach +Y). licht: Farbe eines erleuchteten Fensters."""
    rm = T.mat(f"S_rahmen_{rahmen}", rahmen)
    if TAG:
        licht = None
    if STADT and not TAG:   # alle Fenster wach: Licht als eigenes, abschaltbares Teil (beweglich), Glas dunkel
        FENSTER_LICHT.append((name, x, y, z, w, h, front, licht or ("#ffd98a", "#ffcf7a", "#ffe2a6")[len(FENSTER_LICHT) % 3]))
        licht = None
    gm = T.mat(f"L_glas_{licht}", licht) if licht else T.mat("S_glas", "#2c4560")
    T.box(f"{name}_rahmen", (w + 0.14, 0.08, h + 0.14), rm, loc=(x, y + front * 0.03, z), line=0.008)
    T.box(f"{name}_glas", (w, 0.08, h), gm, loc=(x, y + front * 0.05, z), line=0)
    if licht:   # Gardine als dunklere Kante oben, Lichtschein auf der Fensterbank
        T.box(f"{name}_gardine", (w, 0.081, h * 0.16), T.mat("L_gardine", "#e6b36a"), loc=(x, y + front * 0.051,
                                                                                         z + h * 0.42), line=0)
    else:
        o = T.box(f"{name}_glanz", (0.14, 0.081, h * 0.9), T.mat("S_glanz", "#5a7fa2"), loc=(x - w * 0.2, y + front * 0.051, z),
                  line=0)
        o.rotation_euler[1] = math.radians(25)
    T.box(f"{name}_sprosse", (0.05, 0.085, h), rm, loc=(x, y + front * 0.052, z), line=0)
    T.box(f"{name}_bank", (w + 0.24, 0.16, 0.05), rm, loc=(x, y + front * 0.09, z - h / 2 - 0.06), line=0.006)
    T.box(f"{name}_bankschnee", (w + 0.2, 0.15, 0.035), T.mat("H_schnee", "#eef3fa"),
          loc=(x, y + front * 0.09, z - h / 2 - 0.02), line=0.004)


def dach(name, x0, x1, y0, y1, z, front=-1):
    """Satteldach mit Schnee (First parallel zur Straße)."""
    m = T.mat("S_schnee_dach" if STADT else "H_schnee_dach", "#e6edf5")   # STADT: dunkle Nacht, Dächer nicht hell
    tiefe = abs(y1 - y0)
    ym = (y0 + y1) / 2
    neig = 38.0
    lang = tiefe / 2 / math.cos(math.radians(neig)) + 0.3
    for s in (-1, 1):
        o = T.box(f"{name}_dach_{s}", (x1 - x0 + 0.4, lang, 0.18), m, line=0.012,
                  loc=((x0 + x1) / 2, ym + s * (tiefe / 4), z + tiefe / 4 * math.tan(math.radians(neig))))
        o.rotation_euler[0] = math.radians(s * neig)
    T.box(f"{name}_traufe", (x1 - x0 + 0.4, 0.2, 0.12), T.mat("S_traufe", "#e9e6df"),
          loc=((x0 + x1) / 2, ym + front * (tiefe / 2 + 0.05), z - 0.02), line=0.008)


def haus_gegenueber(k, x0, x1, hoehe, farbe, y=GEGEN_Y, tiefe=8.0):
    """Haus gegenüber (Fassade schaut nach +Y): Tür in der Mitte, Lampe, Fußmatte, Fenster teils erleuchtet."""
    name = f"s_gegenueber_{k}"
    m = T.mat(f"S_fassade_{farbe}", farbe)
    T.box(f"{name}_koerper", (x1 - x0, tiefe, hoehe), m, loc=((x0 + x1) / 2, y - tiefe / 2, hoehe / 2), line=0.012)
    T.box(f"{name}_sockel", (x1 - x0 + 0.02, 0.06, 0.5), T.mat("S_sockel", "#8d8a84"), loc=((x0 + x1) / 2, y + 0.03, 0.25),
          line=0.006)
    xm = (x0 + x1) / 2
    xs = [x0 + (x1 - x0) * j / 4 for j in (1, 2, 3)]
    an = {0: (0, 2, 4), 1: (1, 3), 2: (0, 1, 3, 5), 3: (2, 3), 4: (0, 4, 5)}[k]
    if STADT:
        an = range(6)
    warm = ("#ffd98a", "#ffcf7a", "#ffe2a6")
    n = 0
    for j, fx in enumerate(xs):
        for z in (hoehe * 0.68, 1.75):
            if z == 1.75 and j == 1:
                continue     # unten Mitte: Haustür
            fenster(f"{name}_f_{n}", fx, y, z, 1.1, 1.3, front=1, licht=warm[n % 3] if n in an else None)
            n += 1
    # Haustür mit Vordach, Lampe und Fußmatte
    T.box(f"{name}_tuer", (1.05, 0.08, 2.1), T.mat(f"S_tuer_{k}", ("#6b3b2a", "#2f4f6b", "#7a2a2a", "#3d5a3a",
                                                                   "#4a3b5e")[k]), loc=(xm, y + 0.04, 1.05), line=0.008)
    T.box(f"{name}_zarge", (1.25, 0.06, 2.22), T.mat("S_zarge", "#f4f2ec"), loc=(xm, y + 0.02, 1.11), line=0.006)
    T.ellipsoid(f"{name}_knauf", (0.07, 0.05, 0.07), T.mat("S_knauf", "#d9b44a"), loc=(xm - 0.36, y + 0.1, 1.05),
                line=0.003)
    T.box(f"{name}_vordach", (1.7, 0.8, 0.08), T.mat("S_vordach", "#5a5f6e"), loc=(xm, y + 0.4, 2.55), line=0.008)
    T.box(f"{name}_vordachschnee", (1.66, 0.76, 0.06), T.mat("H_schnee", "#eef3fa"), loc=(xm, y + 0.4, 2.62), line=0.006)
    T.box(f"{name}_lampe", (0.15, 0.1, 0.2), T.mat("S_lampe_aus" if TAG else "L_lampe", "#ecebe4" if TAG else "#fff2c4"),
          loc=(xm + 0.8, y + 0.07, 2.2), line=0.005)
    T.box(f"{name}_matte", (0.9, 0.55, 0.02), T.mat("S_matte", "#7a5c3e"), loc=(xm, y + 0.38, 0.01), line=0.004)
    dach(name, x0, x1, y, y - tiefe, hoehe, front=1)


def lichtkreis(name, mitte, r, ky):
    """Heller Lichtfleck am Boden mit weichem Rand: drei flache Ellipsen, innen am hellsten (nur nachts)."""
    if TAG:
        return
    # feste Nachtfarben (L_: nicht umgefärbt), etwas heller und wärmer als der Gehweg (#7789ba bei Nacht)
    for k, (f, col) in enumerate(((1.0, "#8590b6"), (0.72, "#9c9cb0"), (0.44, "#b8b0a2"))):
        o = T.cylinder(f"{name}_{k}", r * f, 0.006, T.mat(f"L_lichtkreis_{k}", col),
                       loc=(mitte[0], mitte[1], 0.004 + 0.002 * k), line=0, segs=40)
        o.scale = (1.0, ky, 1.0)


def laterne(name, x, y, seite):
    """Straßenlaterne mit leuchtendem Kopf und hellem Lichtkreis am Boden."""
    grau = T.mat("S_laterne", "#41454d")
    T.cylinder(f"{name}_mast", 0.07, 5.0, grau, loc=(x, y, 2.5), line=0.006)
    T.box(f"{name}_arm", (0.08, 0.7, 0.08), grau, loc=(x, y - seite * 0.3, 5.0), line=0.005)
    T.box(f"{name}_kopf", (0.42, 0.26, 0.12), grau, loc=(x, y - seite * 0.62, 5.0), line=0.006)
    T.box(f"{name}_licht", (0.36, 0.2, 0.04), T.mat("S_laterne_aus" if TAG else "L_laterne", "#e9e6da" if TAG else "#fff1c2"),
          loc=(x, y - seite * 0.62, 4.93), line=0)
    lichtkreis(f"{name}_kreis", (x, y - seite * 0.5), 2.3, 0.62)


def tanne(name, x, y, hoehe=3.4):
    """Tanne mit Schnee auf den Zweigen."""
    T.cylinder(f"{name}_stamm", 0.12, 0.6, T.mat("S_stamm", "#5a4030"), loc=(x, y, 0.3), line=0.008)
    gruen, schnee = T.mat("S_tanne", "#2f5a3c"), T.mat("H_schnee", "#eef3fa")
    for k in range(4):
        r = 1.15 * (1 - k * 0.22)
        z = 0.55 + k * hoehe * 0.21
        T.cylinder(f"{name}_ast_{k}", r, hoehe * 0.34, gruen, loc=(x, y, z + hoehe * 0.17), line=0.01, segs=18,
                   r2=0.05)
        T.cylinder(f"{name}_schnee_{k}", r * 0.55, hoehe * 0.1, schnee, loc=(x, y, z + hoehe * 0.27), line=0.006,
                   segs=18, r2=0.04)


def tonne(name, x, y, farbe, parent=None):
    """Mülltonne mit Schneehaube."""
    piv = T.empty(name, (x, y, 0.0), parent)
    m = T.mat(f"S_tonne_{farbe}", farbe)
    T.box(f"{name}_koerper", (0.58, 0.68, 0.98), m, loc=(0, 0, 0.52), parent=piv, line=0.008, bevel=0.03)
    T.box(f"{name}_deckel", (0.62, 0.76, 0.06), m, loc=(0, -0.02, 1.04), parent=piv, line=0.008, bevel=0.02)
    T.box(f"{name}_schnee", (0.56, 0.68, 0.06), T.mat("H_schnee", "#eef3fa"), loc=(0, -0.02, 1.09), parent=piv,
          line=0.006, bevel=0.025)
    for sx in (-1, 1):
        T.cylinder(f"{name}_rad_{sx}", 0.1, 0.06, T.mat("S_rad", "#1b1b1e"), loc=(sx * 0.3, 0.3, 0.1), parent=piv,
                   line=0.005, axis="X", segs=14)
    return piv


def lichterkette_punkte():
    """Kette am Haus gegenüber: an der Traufe mit Durchhang, an den Ecken herunter, über der Tür ein Bogen."""
    x0, x1, hh = GEGEN[LICHTER_HAUS][0] + 0.15, GEGEN[LICHTER_HAUS][1] - 0.15, GEGEN[LICHTER_HAUS][2]
    y = GEGEN_Y + 0.16
    pts = [(x0, y, 2.4), (x0, y, hh - 0.25)]
    n = 6
    for k in range(1, n + 1):
        xa = x0 + (x1 - x0) * (k - 0.5) / n
        xb = x0 + (x1 - x0) * k / n
        pts.append((xa, y, hh - 0.62))
        pts.append((xb, y, hh - 0.25))
    pts.append((x1, y, 2.4))
    return pts


def baumverkauf():
    """Folge 5: Baumverkauf vor dem Kiosk. Banner unter der Markise, Holzgestell mit offenen Bäumen, eingenetzte Bäume
    an der Scheibe, Klapptisch mit Geldkassette, Einnetz-Trichter mit Schild NETZ 5 €. Der Riese ist beweglich."""
    holz = T.mat("S_latte", "#a87a4c")
    T.plane("s_baumschild", (2.5, 0.75), T.mat("S_baumschild", "#ffffff", tex=os.path.join(A, "baumschild.png")),
            loc=(7.2, -1.3, 2.12))
    for sx in (-1, 1):
        P._stab(f"s_baumschild_schnur_{sx}", (7.2 + sx * 1.15, -1.29, 2.49), (7.2 + sx * 1.15, -1.25, 2.85), 0.008,
                T.mat("S_schnur", "#3a3a40"), None, 0)
    for k, x in enumerate((4.45, 5.45, 6.45)):
        T.box(f"s_gestell_pfosten_{k}", (0.07, 0.07, 1.6), holz, loc=(x, -0.3, 0.8), line=0.005)
    for k, z in enumerate((0.75, 1.45)):
        T.box(f"s_gestell_latte_{k}", (2.15, 0.05, 0.09), holz, loc=(5.45, -0.34, z), line=0.005)
    for k, (x, h, r, w) in enumerate(((4.6, 1.85, 0.5, 4), (5.15, 2.05, 0.56, -3), (5.7, 1.75, 0.48, 6),
                                      (6.2, 1.95, 0.52, -5))):
        P.tanne_klein(f"s_baum_offen_{k}", loc=(x, -0.95, 0.0), h=h, r=r, kipp=(-13, w))
    for k, (x, h, w) in enumerate(((6.85, 1.9, 3), (7.25, 2.1, -4), (7.65, 1.8, 5), (8.0, 2.0, -2))):
        P.netztanne(f"s_baum_netz_{k}", loc=(x, -0.55, 0.0), h=h, kipp=(-9, w))
    kx, ky = KASSE
    T.box("s_kasse_platte", (0.9, 0.55, 0.04), T.mat("S_klapptisch", "#e8e4da"), loc=(kx, ky, KASSE_Z - 0.02),
          line=0.005)
    for sx in (-1, 1):
        P._stab(f"s_kasse_bein_{sx}_a", (kx + sx * 0.38, ky - 0.2, KASSE_Z - 0.04), (kx + sx * 0.38, ky + 0.2, 0.0), 0.016,
                T.mat("S_tischbein", "#5b5f68"), None, 0.003)
        P._stab(f"s_kasse_bein_{sx}_b", (kx + sx * 0.38, ky + 0.2, KASSE_Z - 0.04), (kx + sx * 0.38, ky - 0.2, 0.0), 0.016,
                T.mat("S_tischbein", "#5b5f68"), None, 0.003)
    T.box("s_kasse_kassette", (0.3, 0.22, 0.09), T.mat("S_kassette", "#2f5fa8"), loc=(kx + 0.18, ky + 0.08, KASSE_Z + 0.045),
          line=0.004, bevel=0.008)
    T.box("s_kasse_griff", (0.12, 0.02, 0.02), T.mat("S_griff", "#c9ced6"), loc=(kx + 0.18, ky + 0.08, KASSE_Z + 0.1),
          line=0.002)
    P.netzmaschine("s_netzmaschine", loc=(NETZMASCHINE[0], NETZMASCHINE[1], 0.0), schild=os.path.join(A, "netzschild.png"))
    rx, ry = RIESE
    for k in range(2):   # Ständer-Kreuz unter dem Riesen (bleibt stehen, wenn er weg ist)
        o = T.box(f"s_riese_kreuz_{k}", (1.2, 0.12, 0.1), holz, loc=(rx, ry, 0.05), line=0.005)
        o.rotation_euler[2] = math.radians(45 + 90 * k)


def girlande_licht(name, punkte, n, r=0.05):
    """Lichterkette mit warmweißen Birnen (fest im Set)."""
    km = T.mat("Kabel", "#141418")
    pts = [Vector(p) for p in punkte]
    for k in range(len(pts) - 1):
        P._stab(f"{name}_kabel_{k}", pts[k], pts[k + 1], 0.008, km)
    laengen = [(pts[k + 1] - pts[k]).length for k in range(len(pts) - 1)]
    total = sum(laengen)
    bm = T.mat("L_birne_warm", "#ffd36a")
    for i in range(n):
        d = total * (i + 0.5) / n
        k = 0
        while k < len(laengen) - 1 and d > laengen[k]:
            d -= laengen[k]
            k += 1
        q = pts[k].lerp(pts[k + 1], min(1.0, d / max(laengen[k], 1e-6))) + Vector((0, 0, -r * 0.9))
        T.ellipsoid(f"{name}_birne_{i}", (r, r, r * 1.4), bm, loc=tuple(q), line=0.003, segs=10, rings=6)


def durchhang(a, b, tief=0.35, n=8):
    a, b = Vector(a), Vector(b)
    return [tuple(a.lerp(b, k / n) + Vector((0, 0, -tief * math.sin(math.pi * k / n)))) for k in range(n + 1)]


def markt():
    """Folge 6: Weihnachtsmarkt mit vier Buden um ein Kinderkarussell, gepflastert über der Fahrbahn; Torbogen,
    geschmückte Tanne, Lichterketten. Der Kinderpunsch-Topf steht auf der Punsch-Theke."""
    T.box("s_pflaster", (12.4, 7.1, 0.12), T.mat("H_pflaster", "#c9c3b8"), loc=(8.0, -6.2, -0.06), line=0)
    fm = T.mat("H_pflasterfuge", "#aaa398")
    for k in range(13):
        T.box(f"s_pflaster_fuge_x_{k}", (0.025, 7.1, 0.004), fm, loc=(1.8 + k * 1.03, -6.2, 0.001), line=0)
    for k in range(7):
        T.box(f"s_pflaster_fuge_y_{k}", (12.4, 0.025, 0.004), fm, loc=(8.0, -2.95 - k * 1.08, 0.001), line=0)
    for nm, (x, y), rot, dach in BUDEN:
        if SCHLANGE and nm == "waffeln":
            continue
        P.bude(f"s_bude_{nm}", loc=(x, y, 0.0), rot=rot, schild=os.path.join(A, f"bude_{nm}.png"), dach=dach)
    # Punschstand: Topf, Becherstapel, Preistafel
    # (der Kinderpunsch-Topf ist beweglich: er wird in 13a gedreht)
    for k in range(4):
        P.tasse(f"s_becher_{k}", loc=(7.35 + 0.14 * k, -3.35, THEKE_Z), s=0.75)
    T.plane("s_preistafel", (0.5, 0.45), T.mat("S_preistafel", "#ffffff", tex=os.path.join(A, "preistafel.png")),
            loc=(6.62, -3.58, 1.55))
    # Torbogen am Eingang (Blick vom Haus nach +X)
    holz = T.mat("S_latte", "#a87a4c")
    for k, y in enumerate((-3.1, -9.4)):
        T.box(f"s_bogen_pfosten_{k}", (0.18, 0.18, 3.6), holz, loc=(2.2, y, 1.8), line=0.006)
    T.box("s_bogen_balken", (0.2, 6.6, 0.22), holz, loc=(2.2, -6.25, 3.5), line=0.006)
    T.plane("s_bogen_schild", (4.2, 0.78), T.mat("S_bogen", "#ffffff", tex=os.path.join(A, "markt_bogen.png")),
            loc=(2.08, -6.25, 3.05), rot=(90, 0, -90))
    # geschmückte Tanne an der Ecke (Kinderchor steht davor)
    P.tanne_klein("s_markttanne", loc=(12.9, -9.7, 0.0), h=3.4, r=1.05)
    farben = ("#d8343f", "#f0c64a", "#4f7fd9", "#f6f2ea")
    for k in range(18):
        a = k * 2.4
        z = 0.7 + 2.2 * (k / 18)
        rr = 0.95 * (1 - (z - 0.35) / 3.05) + 0.08
        T.ellipsoid(f"s_markttanne_kugel_{k}", (0.085, 0.085, 0.085), T.mat(f"Kugel_{k % 4}", farben[k % 4]),
                    loc=(12.9 + rr * math.cos(a), -9.7 + rr * math.sin(a), z), line=0.003, segs=12, rings=6)
    T.ellipsoid("s_markttanne_stern", (0.16, 0.06, 0.16), T.mat("Kar_gold", "#f0c64a"), loc=(12.9, -9.7, 3.55),
                line=0.004)
    # Lichterketten rund um den Platz (an den Dachecken der Buden)
    ecken = [(6.7, -3.7, 2.95), (5.2, -4.9, 2.95), (5.2, -7.7, 2.95), (6.7, -8.9, 2.95), (9.3, -8.9, 2.95),
             (10.8, -7.7, 2.95), (10.8, -4.9, 2.95), (9.3, -3.7, 2.95)]
    for k in range(len(ecken)):
        a, b = ecken[k], ecken[(k + 1) % len(ecken)]
        girlande_licht(f"s_marktlicht_{k}", durchhang(a, b, 0.3 if k % 2 == 0 else 0.18), 9 if k % 2 == 0 else 5)
    if SCHLANGE:
        huette()
        absperrung()


def huette():
    """Folge 7: Weihnachtsmann-Hütte. Holzwände, rotes Satteldach mit Schnee und Lichterkette, vorn (Blick −X) eine
    Öffnung mit rotem Samtvorhang (beweglich, siehe beweglich()) und dem Giebelschild NUR HEUTE!. Innen: roter Teppich,
    Thron (rot mit Gold), Geschenke, kleine Tanne, Fotokamera auf Stativ, Schild WEIHNACHTSMANN an der Rückwand."""
    holz = T.mat("Huette_holz", "#9a6a40")
    fuge = T.mat("Huette_fuge", "#6e4a2c")
    gold = T.mat("Thron_gold", "#e3b341")
    y0, y1 = QY - HB, QY + HB
    L = HX1 - VX
    xm = (VX + HX1) / 2
    for k, y in enumerate((y0, y1)):   # Seitenwände mit Bretterfugen
        T.box(f"s_huette_seite_{k}", (L, 0.1, 2.5), holz, loc=(xm, y, 1.25), line=0.008)
        for j in range(9):
            T.box(f"s_huette_seite_{k}_fuge_{j}", (0.02, 0.112, 2.4), fuge, loc=(VX + 0.25 + 0.27 * j, y, 1.22), line=0)
    T.box("s_huette_rueck", (0.1, 2 * HB, 2.5), holz, loc=(HX1, QY, 1.25), line=0.008)
    # Vorderwand: Pfosten links und rechts der Öffnung, Balken darüber, Giebel
    for k, sy in enumerate((-1, 1)):
        yy = QY + sy * (VB + (HB - VB) / 2)
        T.box(f"s_huette_pfosten_{k}", (0.12, HB - VB, 2.5), holz, loc=(VX, yy, 1.25), line=0.008)
        T.box(f"s_huette_zier_{k}", (0.14, 0.05, 2.36), gold, loc=(VX - 0.01, QY + sy * (VB + 0.03), 1.18), line=0.004)
    T.box("s_huette_balken", (0.12, 2 * HB, 0.22), holz, loc=(VX, QY, VH + 0.11), line=0.008)
    T.box("s_huette_stange", (0.05, 2 * VB + 0.1, 0.05), gold, loc=(VX - 0.09, QY, VH - 0.02), line=0.003)
    # Satteldach (First längs X über QY) mit Schnee, Giebeldreieck vorn und hinten
    dm = T.mat("Huette_dach", "#b8282f")
    for k, sy in enumerate((-1, 1)):
        o = T.box(f"s_huette_dach_{k}", (L + 0.6, 1.25, 0.1), dm, loc=(xm, QY + sy * 0.52, 2.92), line=0.01)
        o.rotation_euler[0] = math.radians(-34 * sy)
        o = T.box(f"s_huette_dachschnee_{k}", (L + 0.56, 1.2, 0.07), T.mat("H_schnee", "#eef3fa"),
                  loc=(xm, QY + sy * 0.5, 2.99), line=0.006, bevel=0.02)
        o.rotation_euler[0] = math.radians(-34 * sy)
    for k, x in enumerate((VX, HX1)):
        g = T.box(f"s_huette_giebel_{k}", (0.1, 1.3, 1.3), holz, loc=(x, QY, 2.48), line=0.008)
        g.rotation_euler[0] = math.radians(45)
    T.plane("s_huette_schild", (1.5, 0.5), T.mat("S_nurheute", "#ffffff", tex=os.path.join(A, "nur_heute.png")),
            loc=(VX - 0.08, QY, 2.78), rot=(90, 0, -90))
    # warme Lichterkette unter der Dachkante vorn und an den Seiten
    girlande_licht("s_huette_licht_v", durchhang((VX - 0.1, y0 - 0.1, 2.58), (VX - 0.1, y1 + 0.1, 2.58), 0.12), 9)
    for k, y in enumerate((y0 - 0.12, y1 + 0.12)):
        girlande_licht(f"s_huette_licht_s{k}", durchhang((VX, y, 2.55), (HX1, y, 2.55), 0.1), 7)
    # Kranz neben dem Eingang
    kd = T.empty("s_huette_kranz_dreh", (VX - 0.08, QY + VB + 0.09, 1.78), rot=(0, 0, -90))
    P.tuerkranz("s_huette_kranz", loc=(0, 0, 0), s=0.62, parent=kd)
    # innen: Teppich, Rückwand-Schild, Sterne, Thron, Geschenke, Tanne, Stativ mit Kamera
    T.box("s_huette_boden", (L, 2 * HB, 0.04), T.mat("Huette_boden", "#7a5232"), loc=(xm, QY, 0.02), line=0)
    T.box("s_teppich", (L + 0.3, 0.9, 0.012), T.mat("Teppich_rot", "#a01e2a"), loc=(xm - 0.15, QY, 0.045), line=0.003)
    T.plane("s_huette_innenschild", (1.5, 0.42), T.mat("S_wm", "#ffffff", tex=os.path.join(A, "schild_wm.png")),
            loc=(HX1 - 0.06, QY, 2.18), rot=(90, 0, -90))
    for k, (dy, dz, r) in enumerate(((-0.62, 1.95, 0.16), (0.62, 1.95, 0.16), (-0.45, 2.35, 0.1), (0.45, 2.35, 0.1))):
        T.ellipsoid(f"s_huette_stern_{k}", (0.04, r * 2, r * 2), gold, loc=(HX1 - 0.07, QY + dy, dz), line=0.003)
    thron()
    farben = (("#2f7d4e", "#e3b341"), ("#c9343e", "#f6f2ea"), ("#3a62b0", "#e3b341"), ("#e3b341", "#c9343e"),
              ("#7a3fa0", "#f6f2ea"))
    for k, (dx, dy, w, h) in enumerate(((0.35, -0.68, 0.34, 0.3), (0.1, -0.72, 0.26, 0.22), (0.38, 0.66, 0.38, 0.34),
                                        (0.08, 0.72, 0.24, 0.2), (0.32, 0.66, 0.22, 0.2))):
        fa, fb = farben[k]
        z0 = 0.04 + (0.34 if k == 4 else 0.0)
        c = (THRON[0] + dx, THRON[1] + dy, z0 + h / 2)
        T.box(f"s_geschenk_{k}", (w, w, h), T.mat(f"Geschenk_{k}", fa), loc=c, line=0.004)
        T.box(f"s_geschenk_{k}_band_a", (w + 0.01, 0.04, h + 0.01), T.mat(f"Band_{k}", fb), loc=c, line=0)
        T.box(f"s_geschenk_{k}_band_b", (0.04, w + 0.01, h + 0.01), T.mat(f"Band_{k}", fb), loc=c, line=0)
    P.tanne_klein("s_huette_tanne", loc=(HX1 - 0.45, QY + 0.55, 0.04), h=1.7, r=0.42)
    stativ()


def thron():
    """Großer roter Samtsessel mit Goldrand (Blick −X). Sitzhöhe 0,52 m."""
    rot = T.mat("Thron_samt", "#b3202c")
    gold = T.mat("Thron_gold", "#e3b341")
    x, y = THRON
    T.box("s_thron_sockel", (0.78, 0.86, 0.4), rot, loc=(x + 0.02, y, 0.24), line=0.008, bevel=0.03)
    T.box("s_thron_kissen", (0.76, 0.8, 0.12), rot, loc=(x, y, 0.47), line=0.006, bevel=0.05)
    T.box("s_thron_saum", (0.8, 0.9, 0.05), gold, loc=(x + 0.02, y, 0.06), line=0.004)
    for k, sy in enumerate((-1, 1)):
        T.box(f"s_thron_lehne_{k}", (0.78, 0.14, 0.32), rot, loc=(x + 0.02, y + sy * 0.5, 0.66), line=0.006, bevel=0.04)
        T.cylinder(f"s_thron_lehnengold_{k}", 0.055, 0.8, gold, loc=(x + 0.02, y + sy * 0.5, 0.84), line=0.003,
                   axis="X", segs=14)
        T.ellipsoid(f"s_thron_knauf_{k}", (0.12, 0.12, 0.12), gold, loc=(x - 0.39, y + sy * 0.5, 0.84), line=0.003)
    T.box("s_thron_ruecken", (0.16, 0.98, 1.3), rot, loc=(x + 0.46, y, 1.1), line=0.008, bevel=0.04)
    T.ellipsoid("s_thron_krone", (0.18, 1.02, 0.42), rot, loc=(x + 0.46, y, 1.74), line=0.008)
    T.ellipsoid("s_thron_kronengold", (0.2, 1.06, 0.46), gold, loc=(x + 0.48, y, 1.74), line=0.005, cut=None)
    T.ellipsoid("s_thron_stern", (0.06, 0.26, 0.26), gold, loc=(x + 0.36, y, 1.86), line=0.003)


def stativ():
    """Fotokamera auf Stativ (Objektiv zum Thron, +X); der Blitz ist ein eigenes Teil in beweglich()."""
    x, y = STATIV
    schwarz = T.mat("Stativ_schwarz", "#1c1d22")
    for k in range(3):
        a = math.radians(90 + 120 * k)
        P._stab(f"s_stativ_bein_{k}", (x + 0.32 * math.cos(a), y + 0.32 * math.sin(a), 0.03), (x, y, 1.18), 0.014,
                schwarz, None, 0.003)
    T.box("s_kamera_koerper", (0.16, 0.22, 0.15), schwarz, loc=(x, y, 1.27), line=0.004, bevel=0.01)
    T.cylinder("s_kamera_objektiv", 0.055, 0.14, T.mat("Objektiv", "#2a2c33"), loc=(x + 0.14, y, 1.27), line=0.003,
               axis="X", segs=18)
    T.cylinder("s_kamera_linse", 0.042, 0.01, T.mat("Linse_blau", "#3a5a8a"), loc=(x + 0.215, y, 1.27), line=0,
               axis="X", segs=18)


def absperrung():
    """Folge 7: Absperrpfosten (Messing) mit roten Samtseilen links und rechts der Schlange."""
    messing = T.mat("Pfosten_messing", "#d9b44a")
    seil = T.mat("Seil_samt", "#a01e2a")
    n = 5
    for sy in (-1, 1):
        y = QY + sy * SEIL_Y
        xs = [SEIL_X[0] + (SEIL_X[1] - SEIL_X[0]) * k / n for k in range(n + 1)]
        for k, x in enumerate(xs):
            T.cylinder(f"s_pfosten_{sy}_{k}_fuss", 0.13, 0.04, messing, loc=(x, y, 0.02), line=0.003, segs=18)
            T.cylinder(f"s_pfosten_{sy}_{k}", 0.025, 0.9, messing, loc=(x, y, 0.47), line=0.003, segs=12)
            T.ellipsoid(f"s_pfosten_{sy}_{k}_kopf", (0.07, 0.07, 0.07), messing, loc=(x, y, 0.94), line=0.003, segs=12,
                        rings=7)
        for k in range(n):
            pts = durchhang((xs[k], y, 0.9), (xs[k + 1], y, 0.9), 0.14, 8)
            for j in range(len(pts) - 1):
                P._stab(f"s_seil_{sy}_{k}_{j}", pts[j], pts[j + 1], 0.018, seil)


def rednerpult():
    """STADT: Rednerpult mit Stadtwappen, Schwanenhals-Mikrofon und großem rotem Knopf (Internet aus)."""
    px, py = PULT
    holz = T.mat("S_pult", "#7a4a2c")
    T.box("s_pult_fuss", (0.6, 0.45, 0.06), holz, loc=(px, py, 0.03), line=0.006)
    T.box("s_pult_saeule", (0.5, 0.36, 1.02), holz, loc=(px, py, 0.57), line=0.008)
    o = T.box("s_pult_platte", (0.74, 0.5, 0.06), T.mat("S_pultplatte", "#8f5a36"), loc=(px, py + 0.02, PULT_Z), line=0.006)
    o.rotation_euler[0] = math.radians(-14)
    T.plane("s_pult_wappen", (0.34, 0.4), T.mat("L_wappen", "#ffffff", tex=os.path.join(A, "stadtwappen.png")),
            loc=(px, py - 0.185, 0.72))
    T.cylinder("s_knopf_sockel", 0.09, 0.05, T.mat("S_knopfsockel", "#f2c84a"), loc=(KNOPF[0], KNOPF[1], KNOPF[2] - 0.02),
               line=0.004, segs=24)
    T.cylinder("s_knopf", 0.07, 0.05, T.mat("L_knopf_rot", "#e8302c"), loc=KNOPF, line=0.004, segs=24)
    grau = T.mat("S_mikro", "#2b2d33")
    mx, my, mz = MIKRO
    for k in range(6):   # Schwanenhals aus kleinen Gliedern
        u = k / 5
        T.cylinder(f"s_mikro_hals_{k}", 0.012, 0.07, grau, loc=(mx, my + 0.12 * (1 - u), PULT_Z + 0.03 + 0.3 * u),
                   line=0, segs=10)
    T.ellipsoid("s_mikro_kopf", (0.06, 0.06, 0.09), T.mat("S_mikrokopf", "#3a3d45"), loc=(mx, my, mz), line=0.004)


def bauen():
    if TAG:
        _bauen()
        return
    with Nacht():
        _bauen()


def _bauen():
    # Gehwege (überzuckert), Bordsteine, Fahrbahn mit Schneerändern, Mittellinie
    geh = T.mat("H_gehweg", "#b8bec8")
    fuge = T.mat("H_fuge", "#9aa1ac")
    T.box("s_gehweg", (60, 2.6, 0.12), geh, loc=(0, -1.3, -0.06), line=0)
    T.box("s_gehweg_g", (60, 2.6, 0.12), geh, loc=(0, -11.0, -0.06), line=0)
    for k in range(-30, 31):
        T.box(f"s_fuge_{k}", (0.03, 2.6, 0.005), fuge, loc=(k * 1.0, -1.3, 0.0), line=0)
        T.box(f"s_fuge_g_{k}", (0.03, 2.6, 0.005), fuge, loc=(k * 1.0, -11.0, 0.0), line=0)
    bord = T.mat("S_bord", "#e0ddd6")
    T.box("s_bord", (60, 0.16, 0.18), bord, loc=(0, -2.66, -0.05), line=0.006)
    T.box("s_bord_g", (60, 0.16, 0.18), bord, loc=(0, -9.74, -0.05), line=0.006)
    T.box("s_fahrbahn", (60, 7.2, 0.1), T.mat("S_asphalt", "#4c5058"), loc=(0, -6.2, -0.17), line=0)
    schnee = T.mat("H_schnee", "#eef3fa")
    for k, y in enumerate((-2.95, -9.45)):
        T.box(f"s_schneerand_{k}", (60, 0.45, 0.07), schnee, loc=(0, y, -0.1), line=0.005, bevel=0.02)
    weiss = T.mat("S_linie", "#f2f2ee")
    for k in range(-10, 11):
        T.box(f"s_linie_{k}", (1.6, 0.13, 0.006), weiss, loc=(k * 3.0, -6.2, -0.118), line=0)
    # Sein Haus: Fassade mit Türöffnung, warmer Flur dahinter
    farbe = T.mat("S_haus", "#efe1c6")
    x0, x1, hh = -4.0, 4.0, 7.2
    tb, th = TUER_B, TUER_H
    T.box("s_haus_l", (-tb / 2 - x0, 0.3, hh), farbe, loc=((x0 - tb / 2) / 2, 0.15, hh / 2), line=0.012)
    T.box("s_haus_r", (x1 - tb / 2, 0.3, hh), farbe, loc=((x1 + tb / 2) / 2, 0.15, hh / 2), line=0.012)
    T.box("s_haus_o", (tb, 0.3, hh - th), farbe, loc=(0, 0.15, (hh + th) / 2), line=0.012)
    T.box("s_haus_koerper", (x1 - x0, 7.6, hh), farbe, loc=(0, 4.2, hh / 2), line=0.012)
    T.box("s_haus_sockel", (x1 - x0, 0.06, 0.5), T.mat("S_sockel", "#8d8a84"), loc=(0, -0.03, 0.25), line=0.006)
    flur = T.mat("F_flur", "#6e5a48")
    T.box("s_flur_boden", (tb, 2.2, 0.05), T.mat("F_flurboden", "#7a5a40"), loc=(0, 1.2, 0.0), line=0)
    T.box("s_flur_hinten", (2.0, 0.1, th), flur, loc=(0, 2.3, th / 2), line=0)
    for sx in (-1, 1):
        T.box(f"s_flur_seite_{sx}", (0.1, 2.2, th), flur, loc=(sx * (tb / 2 + 0.05), 1.2, th / 2), line=0)
    T.box("s_flur_decke", (tb + 0.2, 2.2, 0.1), flur, loc=(0, 1.2, th + 0.05), line=0)
    zarge = T.mat("S_zarge", "#f4f2ec")
    T.box("s_zarge_o", (tb + 0.24, 0.1, 0.12), zarge, loc=(0, -0.03, th + 0.06), line=0.006)
    for sx in (-1, 1):
        T.box(f"s_zarge_{sx}", (0.12, 0.1, th), zarge, loc=(sx * (tb / 2 + 0.06), -0.03, th / 2), line=0.006)
    T.box("s_vordach", (1.8, 0.9, 0.08), T.mat("S_vordach", "#5a5f6e"), loc=(0, -0.45, th + 0.45), line=0.008)
    T.box("s_vordachschnee", (1.76, 0.86, 0.07), schnee, loc=(0, -0.45, th + 0.52), line=0.006)
    T.box("s_lampe", (0.16, 0.1, 0.22), T.mat("L_lampe", "#fff2c4"), loc=(0.9, -0.06, th + 0.05), line=0.006)
    lichtkreis("s_lampenkreis", (0.1, -0.85), 1.25, 0.75)
    # Klingel mit zwei Knöpfen (der obere leuchtet) und Namensschildern
    kx, ky, kz = KLINGEL
    T.box("s_klingel", (0.12, 0.04, 0.26), T.mat("S_klingel", "#c9ced6"), loc=KLINGEL, line=0.004)
    for k, dz in enumerate((0.055, -0.055)):
        T.cylinder(f"s_klingelknopf_{k}", 0.018, 0.02, T.mat("L_klingel" if k == 0 else "S_knopf",
                                                             "#ffb347" if k == 0 else "#d9b44a"),
                   loc=(kx + 0.025, ky - 0.03, kz + dz), line=0.002, axis="Y", segs=14)
        T.box(f"s_namensschild_{k}", (0.05, 0.01, 0.022), T.mat("S_schild", "#f4f2ec"), loc=(kx - 0.03, ky - 0.022, kz + dz),
              line=0)
    T.box("s_fussmatte", (0.9, 0.55, 0.02), T.mat("S_matte", "#7a5c3e"), loc=(MATTE[0], MATTE[1], 0.01), line=0.004)
    T.box("s_hausnummer", (0.22, 0.02, 0.16), T.mat("S_nummer", "#2b2d33"), loc=(-0.85, -0.02, 2.0), line=0.003)
    zimmer = "#7f6cff"     # sein Zimmer unten links: Monitorlicht (lila-blau)
    fenster("s_haus_f1_0", -2.4, 0.0, 1.75, 1.1, 1.3, licht=zimmer)
    fenster("s_haus_f1_1", 2.4, 0.0, 1.75, 1.1, 1.3)
    for k, fx in enumerate((-2.4, 0.0, 2.4)):
        fenster(f"s_haus_f2_{k}", fx, 0.0, 4.9, 1.1, 1.3, licht="#ffd98a" if k == 2 else None)
    dach("s_haus", x0, x1, 0.0, 8.0, hh)
    # Nachbarhaus links, Kiosk-Haus rechts (Kiosk hat noch auf)
    m = T.mat("S_fassade_nachbar", "#cddbe6")
    T.box("s_nachbar_koerper", (7.95, 8.0, 7.6), m, loc=(-8.025, 4.0, 3.8), line=0.012)
    for k, fx in enumerate((-10.0, -8.0, -6.0)):
        fenster(f"s_nachbar_f2_{k}", fx, 0.0, 7.6 * 0.68, 1.1, 1.3, licht="#ffd98a" if k == 0 else None)
        fenster(f"s_nachbar_f1_{k}", fx, 0.0, 1.75, 1.1, 1.3, licht="#ffcf7a" if k == 2 else None)
    dach("s_nachbar", -12.0, -4.05, 0.0, 8.0, 7.6)
    kf = T.mat("S_kioskhaus", "#f2d2a0")
    T.box("s_kiosk_koerper", (6.9, 8.0, 7.0), kf, loc=(7.55, 4.0, 3.5), line=0.012)
    for k, fx in enumerate((5.6, 7.6, 9.6)):
        fenster(f"s_kiosk_f2_{k}", fx, 0.0, 4.8, 1.1, 1.3, licht="#ffe2a6" if k == 1 else None)
    dach("s_kiosk", 4.1, 11.0, 0.0, 8.0, 7.0)
    T.plane("s_kiosk_schild", (4.2, 1.02), T.mat("S_kioskschild", "#ffffff", tex=os.path.join(A, "kiosk_schild.png")),
            loc=(7.1, -0.07, 3.05))
    T.box("s_kiosk_fenster", (3.1, 0.04, 2.2), T.mat("L_kioskfenster", "#ffe3a3"), loc=(6.35, -0.03, 1.35), line=0)
    T.box("s_kiosk_fensterrahmen", (3.3, 0.06, 2.4), T.mat("S_kioskrahmen", "#2b2d33"), loc=(6.35, -0.01, 1.35),
          line=0.008)
    T.box("s_kiosk_tuerrahmen", (1.24, 0.06, 2.34), T.mat("S_kioskrahmen", "#2b2d33"), loc=(9.2, -0.01, 1.17), line=0.008)
    T.box("s_kiosk_tuerglas", (1.0, 0.04, 2.1), T.mat("L_kioskfenster", "#ffe3a3"), loc=(9.2, -0.045, 1.1), line=0)
    lichtkreis("s_kioskkreis", (7.4, -1.2), 2.0, 0.5)
    rot, weiss2 = T.mat("S_markise_rot", "#d8343f"), T.mat("S_markise_weiss", "#f6f2ea")
    for k in range(12):
        o = T.box(f"s_markise_{k}", (0.42, 1.3, 0.05), rot if k % 2 == 0 else weiss2, line=0.004,
                  loc=(4.9 + k * 0.42, -0.6, 2.65))
        o.rotation_euler[0] = math.radians(-22)
    # Folge 5: Nachbarhaus rechts vom Kiosk (hinter dem Riesen) und der Baumverkauf
    m2 = T.mat("S_fassade_rechts", "#d9c9e6")
    T.box("s_rechts_koerper", (7.95, 8.0, 7.4), m2, loc=(15.05, 4.0, 3.7), line=0.012)
    for k, fx in enumerate((13.0, 15.0, 17.0)):
        fenster(f"s_rechts_f2_{k}", fx, 0.0, 7.4 * 0.68, 1.1, 1.3, licht="#ffd98a" if k == 1 else None)
        fenster(f"s_rechts_f1_{k}", fx, 0.0, 1.75, 1.1, 1.3)
    dach("s_rechts", 11.05, 19.0, 0.0, 8.0, 7.4)
    if MARKT:
        markt()
    elif STADT:
        rednerpult()
    else:
        baumverkauf()
    # gegenüber: fünf Häuser mit Türen; vor dreien steht schon ein Stiefel
    for k, (xa, xb, hh2, col, _d) in enumerate(GEGEN):
        haus_gegenueber(k, xa, xb, hh2, col)
    P.lichterkette("lichter", lichterkette_punkte(), 46, r=0.09, teil="statisch")
    for k in (() if TAG or STADT else STIEFEL_GEGEN):
        x, y = GEGEN_TUEREN[k]
        P.stiefel(f"s_stiefel_gegen_{k}", loc=(x + 0.18, y + 0.42, 0.02), rot=170 + 12 * k, s=0.9)
    # Tannen, Laternen, Mülltonnen, Poller
    tanne("s_tanne_1", -6.6, -1.9, 3.6)
    tanne("s_tanne_2", 17.6, -1.9, 3.2)
    tanne("s_tanne_3", -1.5, -11.2, 3.0)
    for k, (x, y, sd) in enumerate(LATERNEN):
        laterne(f"s_laterne_{k}", x, y, sd)
    for k, (x, y, c) in enumerate(TONNEN):
        tonne(f"s_tonne_{k}", x, y, c)
    for k, x in enumerate((-3.0,)):   # Folge 5: Poller bei 1,6 und 5,5 standen im Bild
        T.cylinder(f"s_poller_{k}", 0.06, 0.9, T.mat("S_poller", "#2f3440"), loc=(x, -2.4, 0.45), line=0.005)
        T.cylinder(f"s_pollerschnee_{k}", 0.065, 0.05, schnee, loc=(x, -2.4, 0.92), line=0.003)


def beweglich():
    """Haustür (mit Türspion), Lichterkette (zwei Leuchtgruppen); nachts Mond und Nikolausstiefel.
    Folge 3 (Tag): Dackel der Oma und der Oma-Arm für die Nahaufnahme (Augen zuhalten)."""
    out = []
    import contextlib
    with (contextlib.nullcontext() if TAG else Nacht()):
        tuer = T.empty("haustuer", (-TUER_B / 2 + 0.02, 0.06, 0.0))
        blau = T.mat("S_haustuer", "#2f5e8c")
        T.box("haustuer_blatt", (TUER_B - 0.04, 0.07, TUER_H - 0.02), blau, loc=(TUER_B / 2 - 0.02, 0, TUER_H / 2),
              parent=tuer, line=0.008, bevel=0.01)
        for k, z in enumerate((0.55, 1.45)):
            T.box(f"haustuer_kassette_{k}", (0.7, 0.02, 0.62), T.mat("S_haustuer_k", "#285178"),
                  loc=(TUER_B / 2 - 0.02, -0.04, z), parent=tuer, line=0.004)
        T.ellipsoid("haustuer_knauf", (0.08, 0.06, 0.08), T.mat("S_knauf", "#d9b44a"), loc=(TUER_B - 0.18, -0.07, 1.05),
                    parent=tuer, line=0.004)
        for sy in (-1, 1):   # Türspion: Messingring mit dunkler Linse (außen und innen)
            T.torus(f"haustuer_spion_{sy}", 0.022, 0.008, T.mat("S_spion", "#d9b44a"),
                    loc=(TUER_B / 2 - 0.02, sy * 0.04, SPION_Z), parent=tuer, line=0.0, axis="Y", segs=16, rsegs=6)
            T.cylinder(f"haustuer_linse_{sy}", 0.016, 0.012, T.mat("S_linse", "#101820"),
                       loc=(TUER_B / 2 - 0.02, sy * 0.036, SPION_Z), parent=tuer, line=0, axis="Y", segs=14)
        out.append(tuer)
        rot_, gruen = P.lichterkette("lichter", lichterkette_punkte(), 46, r=0.09)
        out += [rot_, gruen]
        if not TAG:
            mond = T.empty("mond", MOND)
            T.cylinder("mond_scheibe", MOND_R, 0.4, T.mat("L_mond", "#fff4d2"), parent=mond, line=0, axis="Y", segs=48)
            for k, (dx, dz, r) in enumerate(((-2.0, 1.5, 1.4), (2.2, -1.0, 1.0), (0.4, -2.8, 0.8))):   # Krater
                T.cylinder(f"mond_krater_{k}", r, 0.42, T.mat("L_mondkrater", "#ece0b8"), loc=(dx, -0.02, dz),
                           parent=mond, line=0, axis="Y", segs=20)
            out.append(mond)
    if STADT and not TAG:
        for k, (nm, x, y, z, w, h, front, farbe) in enumerate(FENSTER_LICHT):
            fid = "fl_du" if nm == "s_haus_f1_0" else f"fl_{k:02d}"
            piv = T.empty(fid, (x, y + front * 0.097, z))   # vor dem dunklen Glas (Glas reicht bis front·0,09)
            T.box(f"{fid}_glas", (w, 0.012, h), T.mat(f"L_glas_{farbe}", farbe), parent=piv, line=0)
            T.box(f"{fid}_gardine", (w, 0.013, h * 0.16), T.mat("L_gardine", "#e6b36a"), loc=(0, 0, h * 0.42), parent=piv,
                  line=0)
            T.box(f"{fid}_sprosse", (0.05, 0.016, h), T.mat("S_sprosse_licht", "#d9d4c8"), parent=piv, line=0)
            out.append(piv)
        return out
    if not TAG:
        # Der Stiefel steht im Licht der Haustürlampe: Originalfarben
        out.append(P.stiefel("stiefel", loc=(MATTE[0] + 0.05, MATTE[1] + 0.05, 0.02), rot=-8))
        return out
    out.append(P.dackel("dackel", loc=(3.6, -1.75, 0.0), rot=200))
    if MARKT and SCHLANGE:   # Folge 7: Vorhanghälften (Drehpunkt am Pfosten, Skalierung y öffnet) und Kamerablitz
        samt = T.mat("Vorhang_samt", "#9e1b28")
        falte = T.mat("Vorhang_falte", "#7a1220")
        gold = T.mat("Thron_gold", "#e3b341")
        for nm, sy in (("vorhang_n", 1), ("vorhang_s", -1)):
            piv = T.empty(nm, (VX - 0.05, QY + sy * VB, VH))
            T.box(f"{nm}_tuch", (0.05, VB, VH - 0.02), samt, loc=(0, -sy * VB / 2, -VH / 2), parent=piv, line=0.006)
            for j in range(5):
                T.box(f"{nm}_falte_{j}", (0.062, 0.02, VH - 0.06), falte, loc=(-0.002, -sy * (0.08 + 0.14 * j), -VH / 2),
                      parent=piv, line=0)
            T.box(f"{nm}_saum", (0.064, VB, 0.06), gold, loc=(-0.003, -sy * VB / 2, -VH + 0.05), parent=piv, line=0.003)
            out.append(piv)
        bl = T.empty("blitz", (STATIV[0] + 0.02, STATIV[1], 1.4))
        T.box("blitz_lampe", (0.08, 0.12, 0.07), T.mat("L_blitz", "#ffffff"), parent=bl, line=0.003)
        out.append(bl)
        out.append(P.punschtopf("s_topf", loc=(TOPF[0], TOPF[1], THEKE_Z), etikett=os.path.join(A, "topf_kinder.png"),
                                rot=90.0))
        return out
    if MARKT:   # Folge 6: das Karussell dreht sich (Drehteil mit Autos und Elch)
        out.append(P.karussell("karussell", loc=(M[0], M[1], 0.0), r=KAR_R))
        out.append(P.punschtopf("s_topf", loc=(TOPF[0], TOPF[1], THEKE_Z), etikett=os.path.join(A, "topf_kinder.png"),
                                rot=90.0))
        return out
    # Folge 5: der Riese (Drehpunkt am Stammfuß), der Arm, der aus der Krone winkt, der Fünfziger auf dem Tisch
    out.append(P.riesenbaum("riesenbaum", loc=(RIESE[0], RIESE[1], 0.0), hoehe=RIESE_H, r=RIESE_R,
                            preis=os.path.join(A, "preis_riese.png")))
    out.append(P.kassiererarm("karm", loc=(0, -60, -20)))
    out.append(P.schein("schein_tisch", loc=(0, -60, -20), tex=os.path.join(A, "schein50.png")))
    return out
