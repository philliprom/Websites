"""Set „strasse“: sonnige Wohnstraße am Morgen. Sein Haus (Haustür beweglich), daneben der Kiosk, gegenüber eine
Häuserreihe, Strommast mit Leitungen und Vögeln (drei bewegliche Gruppen), Bäume, Laterne, Mülltonnen, eine bewegliche
Tonne für den Müllmann und die riesige Sonne (Scheibe, dreht sich zur Kamera; Glanz kommt im Schnitt dazu).

Koordinaten: Straße entlang X. Hausfront bei y = 0 (Haus nach +Y), Gehweg y −2,6…0 (Oberkante z = 0),
Fahrbahn y −9,7…−2,7 (z = −0,12), gegenüber Gehweg und Häuser (Fassaden bei y = −12,3, Blick +Y).
"""
import math
import os
import random

import toon as T

HERE = os.path.dirname(os.path.abspath(__file__))
A = os.path.join(HERE, "assets")

TUER = (0.0, 0.0)            # Mitte der Haustür (Öffnung 1,1 × 2,2)
TUER_B, TUER_H = 1.1, 2.2
KIOSK_TUER = (9.2, 0.0)       # Kiosk-Eingang
SONNE = (-24.0, -150.0, 165.0)     # riesig, über den Dächern gegenüber
SONNE_HOCH = (-14.0, -92.0, 150.0)  # später „höher“
SONNE_R = 16.0
MAST_X = (-9.0, 12.0)
MAST_Y = -2.15
DRAHT_Z = (6.55, 6.9, 7.25)
TONNEN = [(2.25, -1.05, "#4a4f57"), (2.95, -1.05, "#2c5aa8")]   # zwei Tonnen neben der Haustür (Versteck)


def fenster(name, x, y, z, w, h, front=-1, rahmen="#f4f2ec", glas="#3f6487"):
    """Fenster in einer Fassade (front −1: Fassade schaut nach −Y, +1: nach +Y)."""
    rm = T.mat(f"S_rahmen_{rahmen}", rahmen)
    gm = T.mat(f"S_glas_{glas}", glas)
    hm = T.mat("S_glanz", "#9cc3e2")
    T.box(f"{name}_rahmen", (w + 0.14, 0.08, h + 0.14), rm, loc=(x, y + front * 0.03, z), line=0.008)
    T.box(f"{name}_glas", (w, 0.08, h), gm, loc=(x, y + front * 0.05, z), line=0)
    o = T.box(f"{name}_glanz", (0.14, 0.081, h * 0.9), hm, loc=(x - w * 0.2, y + front * 0.051, z), line=0)
    o.rotation_euler[1] = math.radians(25)
    T.box(f"{name}_sprosse", (0.05, 0.085, h), rm, loc=(x, y + front * 0.052, z), line=0)
    T.box(f"{name}_bank", (w + 0.24, 0.16, 0.05), rm, loc=(x, y + front * 0.09, z - h / 2 - 0.06), line=0.006)


def dach(name, x0, x1, y0, y1, z, farbe, front=-1):
    """Satteldach (First parallel zur Straße)."""
    m = T.mat(f"S_dach_{farbe}", farbe)
    tiefe = abs(y1 - y0)
    ym = (y0 + y1) / 2
    neig = 38.0
    lang = tiefe / 2 / math.cos(math.radians(neig)) + 0.3
    for s in (-1, 1):
        o = T.box(f"{name}_dach_{s}", (x1 - x0 + 0.4, lang, 0.16), m, line=0.012,
                  loc=((x0 + x1) / 2, ym + s * (tiefe / 4), z + tiefe / 4 * math.tan(math.radians(neig))))
        o.rotation_euler[0] = math.radians(s * neig)
    T.box(f"{name}_traufe", (x1 - x0 + 0.4, 0.2, 0.12), T.mat("S_traufe", "#e9e6df"),
          loc=((x0 + x1) / 2, ym + front * (tiefe / 2 + 0.05), z - 0.02), line=0.008)


def haus(name, x0, x1, hoehe, farbe, dachfarbe, front=-1, y=0.0, tiefe=8.0, fenster_x=None, ohne_eg=False):
    """Hausblock: Fassade bei y (Blick front), Fenster in zwei Etagen, Dach."""
    m = T.mat(f"S_fassade_{farbe}", farbe)
    yc = y - front * tiefe / 2
    T.box(f"{name}_koerper", (x1 - x0, tiefe, hoehe), m, loc=((x0 + x1) / 2, yc, hoehe / 2), line=0.012)
    T.box(f"{name}_sockel", (x1 - x0 + 0.02, 0.06, 0.5), T.mat("S_sockel", "#8d8a84"),
          loc=((x0 + x1) / 2, y + front * 0.03, 0.25), line=0.006)
    xs = fenster_x or [x0 + (x1 - x0) * k / 4 for k in (1, 2, 3)]
    for k, fx in enumerate(xs):
        fenster(f"{name}_f2_{k}", fx, y, hoehe * 0.68, 1.1, 1.3, front)
        if not ohne_eg:
            fenster(f"{name}_f1_{k}", fx, y, 1.75, 1.1, 1.3, front)
    dach(name, x0, x1, y, y - front * tiefe, hoehe, dachfarbe, front)


def vogel(name, loc, gross=False, rot=180.0, farbe=None):
    """Vogel auf dem Draht (Blick +Y bei rot 180): Körper, Kopf, Schnabel, Schwanz, Auge."""
    rnd = random.Random(name)
    piv = T.empty(name, loc)
    piv.rotation_euler[2] = math.radians(rot + rnd.uniform(-25, 25))
    s = 1.45 if gross else 1.0
    col = farbe or ("#2a2a30" if gross else rnd.choice(["#7a5a3a", "#8a6a44", "#6b4f35"]))
    bm = T.mat(f"S_vogel_{col}", col)
    T.ellipsoid(f"{name}_k", (0.15 * s, 0.24 * s, 0.17 * s), bm, loc=(0, 0, 0.1 * s), parent=piv, line=0.008, segs=14,
                rings=8)
    T.ellipsoid(f"{name}_kopf", (0.12 * s, 0.12 * s, 0.12 * s), bm, loc=(0, -0.1 * s, 0.2 * s), parent=piv, line=0.008,
                segs=12, rings=8)
    T.cylinder(f"{name}_schnabel", 0.022 * s, 0.07 * s, T.mat("S_schnabel", "#f0a020"), loc=(0, -0.18 * s, 0.195 * s),
               parent=piv, line=0.004, segs=8, axis="Y", r2=0.002)
    o = T.box(f"{name}_schwanz", (0.08 * s, 0.14 * s, 0.025 * s), bm, loc=(0, 0.15 * s, 0.06 * s), parent=piv, line=0.006)
    o.rotation_euler[0] = math.radians(-25)
    for sx in (-1, 1):
        T.ellipsoid(f"{name}_auge_{sx}", (0.026 * s, 0.02, 0.026 * s), T.mat("S_vogelauge", "#f8f8f4"),
                    loc=(sx * 0.04 * s, -0.15 * s, 0.225 * s), parent=piv, line=0.003, segs=8, rings=6)
    return piv


def baum(name, x, y):
    T.cylinder(f"{name}_stamm", 0.16, 3.2, T.mat("S_stamm", "#6b4f3a"), loc=(x, y, 1.6), line=0.01)
    for k, (dx, dy, dz, s, c) in enumerate(((0, 0, 3.9, 2.6, "#4f9a4a"), (0.7, -0.3, 3.4, 1.8, "#5fb357"),
                                            (-0.7, 0.2, 3.5, 1.9, "#4a8f45"), (0.1, -0.2, 4.6, 1.8, "#5fb357"))):
        T.ellipsoid(f"{name}_krone_{k}", (s, s, s * 0.9), T.mat(f"S_laub_{c}", c), loc=(x + dx, y + dy, dz), line=0.012)


def tonne(name, x, y, farbe, parent=None):
    """Mülltonne (Rollen hinten)."""
    piv = T.empty(name, (x, y, 0.0), parent)
    m = T.mat(f"S_tonne_{farbe}", farbe)
    T.box(f"{name}_koerper", (0.58, 0.68, 0.98), m, loc=(0, 0, 0.52), parent=piv, line=0.008, bevel=0.03)
    T.box(f"{name}_deckel", (0.62, 0.76, 0.06), m, loc=(0, -0.02, 1.04), parent=piv, line=0.008, bevel=0.02)
    T.box(f"{name}_griff", (0.5, 0.05, 0.05), m, loc=(0, 0.38, 1.0), parent=piv, line=0.006)
    for sx in (-1, 1):
        T.cylinder(f"{name}_rad_{sx}", 0.1, 0.06, T.mat("S_rad", "#1b1b1e"), loc=(sx * 0.3, 0.3, 0.1), parent=piv,
                   line=0.005, axis="X", segs=14)
    return piv


def bauen():
    # Gehwege, Bordsteine, Fahrbahn, Mittellinie
    geh = T.mat("S_gehweg", "#c9c4ba")
    fuge = T.mat("S_fuge", "#aaa59b")
    T.box("s_gehweg", (60, 2.6, 0.12), geh, loc=(0, -1.3, -0.06), line=0)
    T.box("s_gehweg_g", (60, 2.6, 0.12), geh, loc=(0, -11.0, -0.06), line=0)
    for k in range(-30, 31):
        T.box(f"s_fuge_{k}", (0.03, 2.6, 0.005), fuge, loc=(k * 1.0, -1.3, 0.0), line=0)
    T.box("s_fuge_l", (60, 0.03, 0.005), fuge, loc=(0, -1.3, 0.0), line=0)
    bord = T.mat("S_bord", "#e0ddd6")
    T.box("s_bord", (60, 0.16, 0.18), bord, loc=(0, -2.66, -0.05), line=0.006)
    T.box("s_bord_g", (60, 0.16, 0.18), bord, loc=(0, -9.74, -0.05), line=0.006)
    T.box("s_fahrbahn", (60, 7.2, 0.1), T.mat("S_asphalt", "#5c5f66"), loc=(0, -6.2, -0.17), line=0)
    weiss = T.mat("S_linie", "#f2f2ee")
    for k in range(-10, 11):
        T.box(f"s_linie_{k}", (1.6, 0.13, 0.006), weiss, loc=(k * 3.0, -6.2, -0.118), line=0)
    # Sein Haus: Fassade mit Türöffnung, dunkler Flur dahinter
    farbe = T.mat("S_haus", "#efe1c6")
    x0, x1, hh = -4.0, 4.0, 7.2
    tb, th = TUER_B, TUER_H
    T.box("s_haus_l", (-tb / 2 - x0, 0.3, hh), farbe, loc=((x0 - tb / 2) / 2, 0.15, hh / 2), line=0.012)
    T.box("s_haus_r", (x1 - tb / 2, 0.3, hh), farbe, loc=((x1 + tb / 2) / 2, 0.15, hh / 2), line=0.012)
    T.box("s_haus_o", (tb, 0.3, hh - th), farbe, loc=(0, 0.15, (hh + th) / 2), line=0.012)
    T.box("s_haus_koerper", (x1 - x0, 7.6, hh), farbe, loc=(0, 4.2, hh / 2), line=0.012)
    T.box("s_haus_sockel", (x1 - x0, 0.06, 0.5), T.mat("S_sockel", "#8d8a84"), loc=(0, -0.03, 0.25), line=0.006)
    flur = T.mat("S_flur", "#3b3330")
    T.box("s_flur_boden", (tb, 2.2, 0.05), T.mat("S_flurboden", "#5a4a40"), loc=(0, 1.2, 0.0), line=0)
    T.box("s_flur_hinten", (2.0, 0.1, th), flur, loc=(0, 2.3, th / 2), line=0)
    for sx in (-1, 1):
        T.box(f"s_flur_seite_{sx}", (0.1, 2.2, th), flur, loc=(sx * (tb / 2 + 0.05), 1.2, th / 2), line=0)
    T.box("s_flur_decke", (tb + 0.2, 2.2, 0.1), flur, loc=(0, 1.2, th + 0.05), line=0)
    zarge = T.mat("S_zarge", "#f4f2ec")
    T.box("s_zarge_o", (tb + 0.24, 0.1, 0.12), zarge, loc=(0, -0.03, th + 0.06), line=0.006)
    for sx in (-1, 1):
        T.box(f"s_zarge_{sx}", (0.12, 0.1, th), zarge, loc=(sx * (tb / 2 + 0.06), -0.03, th / 2), line=0.006)
    T.box("s_vordach", (1.8, 0.9, 0.08), T.mat("S_vordach", "#5a5f6e"), loc=(0, -0.45, th + 0.45), line=0.008)
    T.box("s_lampe", (0.16, 0.1, 0.22), T.mat("S_lampe", "#f7f1d0"), loc=(0.9, -0.06, th + 0.05), line=0.006)
    T.box("s_klingel", (0.12, 0.04, 0.26), T.mat("S_klingel", "#c9ced6"), loc=(0.85, -0.03, 1.25), line=0.004)
    T.box("s_fussmatte", (0.9, 0.55, 0.02), T.mat("S_matte", "#7a5c3e"), loc=(0, -0.45, 0.01), line=0.004)
    for k, fx in enumerate((-2.4, 2.4)):
        fenster(f"s_haus_f1_{k}", fx, 0.0, 1.75, 1.1, 1.3)
    for k, fx in enumerate((-2.4, 0.0, 2.4)):
        fenster(f"s_haus_f2_{k}", fx, 0.0, 4.9, 1.1, 1.3)
    dach("s_haus", x0, x1, 0.0, 8.0, hh, "#8a3b2e")
    # Nachbarhaus links, Kiosk-Haus rechts
    haus("s_nachbar", -12.0, -4.05, 7.6, "#cddbe6", "#5a5f6e", fenster_x=[-10.0, -8.0, -6.0])
    kf = T.mat("S_kioskhaus", "#f2d2a0")
    T.box("s_kiosk_koerper", (6.9, 8.0, 7.0), kf, loc=(7.55, 4.0, 3.5), line=0.012)
    for k, fx in enumerate((5.6, 7.6, 9.6)):
        fenster(f"s_kiosk_f2_{k}", fx, 0.0, 4.8, 1.1, 1.3)
    dach("s_kiosk", 4.1, 11.0, 0.0, 8.0, 7.0, "#6e4a3a")
    T.plane("s_kiosk_schild", (4.2, 1.02), T.mat("S_kioskschild", "#ffffff", tex=os.path.join(A, "kiosk_schild.png")),
            loc=(7.1, -0.07, 3.05))
    T.plane("s_kiosk_fenster", (3.1, 2.2), T.mat("S_kioskfenster", "#ffffff", tex=os.path.join(A, "kiosk_fenster.png")),
            loc=(6.35, -0.03, 1.35))
    T.box("s_kiosk_fensterrahmen", (3.3, 0.06, 2.4), T.mat("S_kioskrahmen", "#2b2d33"), loc=(6.35, -0.01, 1.35), line=0.008)
    T.box("s_kiosk_tuerrahmen", (1.24, 0.06, 2.34), T.mat("S_kioskrahmen", "#2b2d33"), loc=(KIOSK_TUER[0], -0.01, 1.17),
          line=0.008)
    T.plane("s_kiosk_tuerglas", (1.0, 2.1), T.mat("S_kioskglas", "#bfe3f2"), loc=(KIOSK_TUER[0], -0.045, 1.1))
    T.box("s_kiosk_griff", (0.05, 0.06, 0.5), T.mat("S_griff", "#c9ced6"), loc=(KIOSK_TUER[0] - 0.38, -0.09, 1.1), line=0.004)
    rot, weiss2 = T.mat("S_markise_rot", "#d8343f"), T.mat("S_markise_weiss", "#f6f2ea")
    for k in range(12):
        o = T.box(f"s_markise_{k}", (0.42, 1.3, 0.05), rot if k % 2 == 0 else weiss2, line=0.004,
                  loc=(4.9 + k * 0.42, -0.6, 2.65))
        o.rotation_euler[0] = math.radians(-22)
    # gegenüber: vier Häuser (Fassaden bei y = −12,3, Blick +Y)
    for k, (xa, xb, hh2, col, dcol) in enumerate(((-20, -12.1, 8.0, "#e6c9a8", "#7a4134"), (-12, -4.1, 7.0, "#bcd3c2", "#5a5f6e"),
                                                   (-4, 4.9, 8.6, "#f0e6d2", "#8a3b2e"), (5, 13, 7.4, "#d6c3e0", "#4f5566"),
                                                   (13.1, 22, 8.2, "#e8d39a", "#7a4134"))):
        haus(f"s_gegenueber_{k}", xa, xb, hh2, col, dcol, front=1, y=-12.3)
    # Bäume, Laterne, Strommasten mit Leitungen
    baum("s_baum_1", -6.6, -2.0)
    baum("s_baum_2", 13.6, -2.0)
    baum("s_baum_3", -1.5, -10.9)
    grau = T.mat("S_laterne", "#41454d")
    T.cylinder("s_laterne", 0.07, 5.0, grau, loc=(3.6, -2.25, 2.5), line=0.006)
    T.box("s_laterne_kopf", (0.5, 0.25, 0.14), grau, loc=(3.6, -2.45, 5.0), line=0.006)
    holz = T.mat("S_mast", "#6b4f3a")
    for k, mx in enumerate(MAST_X):
        T.cylinder(f"s_mast_{k}", 0.13, 7.8, holz, loc=(mx, MAST_Y, 3.9), line=0.008)
        T.box(f"s_mast_traverse_{k}", (0.12, 1.2, 0.12), holz, loc=(mx, MAST_Y, 7.35), line=0.006)
    draht = T.mat("S_draht", "#1d1d22")
    for j, dz in enumerate(DRAHT_Z):
        dy = (-0.45, 0.0, 0.45)[j]
        T.cylinder(f"s_draht_{j}", 0.014, MAST_X[1] - MAST_X[0], draht, loc=(sum(MAST_X) / 2, MAST_Y + dy, dz), line=0,
                   axis="X", segs=6)
    # stehende Mülltonnen neben der Haustür
    for k, (x, y, c) in enumerate(TONNEN):
        tonne(f"s_tonne_{k}", x, y, c)
    # Fahrräder-Ersatz: Poller am Bordstein
    for k, x in enumerate((-3.0, 1.6, 5.5)):
        T.cylinder(f"s_poller_{k}", 0.06, 0.9, T.mat("S_poller", "#2f3440"), loc=(x, -2.4, 0.45), line=0.005)


VOEGEL_GRUPPEN = ("voegel_a", "voegel_b", "voegel_c")


def beweglich():
    """Haustür, Kiosktür, Vögel (drei Gruppen), Müllmann-Tonne, Sonne. Gibt die Drehpunkte zurück."""
    out = []
    # Haustür (Scharnier links, öffnet nach innen +Y)
    tuer = T.empty("haustuer", (-TUER_B / 2 + 0.02, 0.06, 0.0))
    blau = T.mat("S_haustuer", "#2f5e8c")
    T.box("haustuer_blatt", (TUER_B - 0.04, 0.07, TUER_H - 0.02), blau, loc=(TUER_B / 2 - 0.02, 0, TUER_H / 2),
          parent=tuer, line=0.008, bevel=0.01)
    for k, z in enumerate((0.55, 1.45)):
        T.box(f"haustuer_kassette_{k}", (0.7, 0.02, 0.62), T.mat("S_haustuer_k", "#285178"),
              loc=(TUER_B / 2 - 0.02, -0.04, z), parent=tuer, line=0.004)
    T.ellipsoid("haustuer_knauf", (0.08, 0.06, 0.08), T.mat("S_knauf", "#d9b44a"), loc=(TUER_B - 0.18, -0.07, 1.05),
                parent=tuer, line=0.004)
    out.append(tuer)
    # Vögel: drei Gruppen auf den Drähten (+ ein paar auf dem Dach gegenüber)
    rnd = random.Random(11)
    for g, name in enumerate(VOEGEL_GRUPPEN):
        piv = T.empty(name, (0, 0, 0))
        out.append(piv)
        for k in range(7):
            j = rnd.randint(0, 2)
            x = rnd.uniform(-7.5, 10.0)
            gross = rnd.random() < 0.3
            v = vogel(f"{name}_v{k}", (x, MAST_Y + (-0.45, 0.0, 0.45)[j], DRAHT_Z[j] + 0.012), gross=gross)
            v.parent = piv
    # Müllmann-Tonne (eigene Wurzel, folgt dem Müllmann)
    out.append(tonne("tonne_m", -30.0, -1.0, "#3d4046"))
    # Sonne: flache Scheibe, im Schnitt bekommt sie Glanz und Strahlen
    sonne = T.empty("sonne", SONNE)
    T.cylinder("sonne_scheibe", SONNE_R, 0.4, T.mat("S_sonne", "#ffd629"), parent=sonne, line=0, axis="Y", segs=64)
    out.append(sonne)
    return out
