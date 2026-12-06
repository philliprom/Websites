"""Set „flur“ (Folge 2): der Hausflur hinter seiner Haustür, abends, warmes Deckenlicht. Innenseite der Haustür mit
Türspion, Türkette und Schlüssel; Garderobe mit Jacken, Schuhregal, Spiegel, Heizkörper, Bild. Vor der Tür die
„Barrikade“ aus 40 leeren Energydosen (Pyramide 10-9-8-7-6, beweglich; die letzte Dose einzeln beweglich).

Koordinaten wie die Straße: Haustür in der Südwand bei y = 0 (Mitte x = 0, Öffnung 1,1 × 2,2), Flur nach +Y
(x −1,3…1,3, y 0…4,2, Höhe 2,5). Figuren mit rot 0 schauen zur Tür (−Y).
"""
import math

import props as P
import toon as T

TUER_B, TUER_H = 1.1, 2.2
SPION_Z = 1.55
B, D, H = 2.6, 4.2, 2.5
BARRIKADE_Y = 0.24           # Mitte der Dosenreihe vor der Tür
DOSE_D = 0.068               # Abstand der Dosen in einer Reihe
DOSE_H = 0.125


def bauen():
    wand = T.mat("F_tapete", "#d6c29c")
    T.box("f_boden", (B + 0.2, D + 0.2, 0.06), T.mat("F_dielen", "#7a5a40"), loc=(0, D / 2, -0.03), line=0)
    for k in range(-6, 7):   # Dielenfugen
        T.box(f"f_fuge_{k}", (0.012, D, 0.004), T.mat("F_dielenfuge", "#5f4430"), loc=(k * 0.2, D / 2, 0.001), line=0)
    T.box("f_decke", (B + 0.2, D + 0.2, 0.06), T.mat("F_decke", "#efe8da"), loc=(0, D / 2, H + 0.03), line=0)
    for sx in (-1, 1):
        T.box(f"f_wand_{sx}", (0.1, D, H), wand, loc=(sx * (B / 2 + 0.05), D / 2, H / 2), line=0)
        T.box(f"f_sockelleiste_{sx}", (0.03, D, 0.08), T.mat("F_leiste", "#f2ede2"), loc=(sx * (B / 2 - 0.015), D / 2, 0.04),
              line=0.003)
    T.box("f_wand_hinten", (B, 0.1, H), wand, loc=(0, D + 0.05, H / 2), line=0)
    # Südwand mit Türöffnung
    tb, th = TUER_B, TUER_H
    seite = (B - tb) / 2
    for sx in (-1, 1):
        T.box(f"f_suedwand_{sx}", (seite, 0.1, H), wand, loc=(sx * (tb / 2 + seite / 2), -0.05, H / 2), line=0)
    T.box("f_suedwand_oben", (tb, 0.1, H - th), wand, loc=(0, -0.05, (H + th) / 2), line=0)
    zarge = T.mat("F_zarge", "#f4f2ec")
    T.box("f_zarge_o", (tb + 0.2, 0.05, 0.1), zarge, loc=(0, 0.02, th + 0.05), line=0.005)
    for sx in (-1, 1):
        T.box(f"f_zarge_{sx}", (0.1, 0.05, th), zarge, loc=(sx * (tb / 2 + 0.05), 0.02, th / 2), line=0.005)
    # draußen hinter der Tür nur Dunkel (falls die Tür sich bewegt)
    T.box("f_aussen", (3.0, 0.1, 3.0), T.mat("F_nacht", "#0d1428"), loc=(0, -0.6, 1.5), line=0)
    # Deckenlampe (Kugel), Lichtfleck am Boden
    T.cylinder("f_lampenkabel", 0.008, 0.3, T.mat("F_kabel", "#2a2a2a"), loc=(0, 1.6, H - 0.15), line=0)
    T.ellipsoid("f_lampe", (0.34, 0.34, 0.3), T.mat("F_lampe", "#fff3cf"), loc=(0, 1.6, H - 0.42), line=0.005)
    # Garderobe links: Leiste, Haken, drei Jacken; darunter Schuhregal mit Turnschuhen
    gx = -B / 2 + 0.06
    T.box("f_garderobe", (0.04, 1.3, 0.1), T.mat("F_holz", "#8a6242"), loc=(gx, 1.7, 1.75), line=0.004)
    for k, (y, col) in enumerate(((1.25, "#3d5a80"), (1.7, "#8a3b3b"), (2.15, "#4a6b42"))):
        T.ellipsoid(f"f_jacke_{k}", (0.2, 0.36, 0.85), T.mat(f"F_jacke_{k}", col), loc=(gx + 0.1, y, 1.3), line=0.006)
        T.ellipsoid(f"f_jackenkragen_{k}", (0.18, 0.26, 0.14), T.mat(f"F_jacke_{k}", col), loc=(gx + 0.1, y, 1.7),
                    line=0.005)
    T.box("f_schuhregal", (0.34, 1.1, 0.36), T.mat("F_holz", "#8a6242"), loc=(gx + 0.17, 1.7, 0.18), line=0.005)
    for k, (y, col) in enumerate(((1.35, "#f2f2f2"), (1.62, "#2b2b30"), (1.9, "#f2f2f2"), (2.1, "#c84a3a"))):
        T.ellipsoid(f"f_schuh_{k}", (0.12, 0.26, 0.1), T.mat(f"F_schuh_{k}", col), loc=(gx + 0.17, y, 0.42), line=0.004)
    # rechts: Spiegel, Heizkörper, Bild
    rx = B / 2 - 0.06
    T.box("f_spiegelrahmen", (0.04, 0.6, 0.9), T.mat("F_holz", "#8a6242"), loc=(rx, 1.4, 1.5), line=0.005)
    T.box("f_spiegel", (0.045, 0.5, 0.8), T.mat("F_spiegel", "#9fb7c9"), loc=(rx, 1.4, 1.5), line=0)
    T.box("f_heizung", (0.1, 0.9, 0.55), T.mat("F_heizung", "#eeeeea"), loc=(rx - 0.02, 2.6, 0.45), line=0.005,
          bevel=0.01)
    for k in range(8):
        T.box(f"f_heizrippe_{k}", (0.11, 0.02, 0.5), T.mat("F_heizrippe", "#d8d8d2"), loc=(rx - 0.02, 2.2 + k * 0.11, 0.45),
              line=0)
    T.box("f_bild", (0.03, 0.5, 0.38), T.mat("F_bildrahmen", "#2f2a26"), loc=(rx, 3.4, 1.6), line=0.004)
    T.box("f_bild_innen", (0.035, 0.42, 0.3), T.mat("F_bild", "#7fb0c8"), loc=(rx, 3.4, 1.6), line=0)
    T.ellipsoid("f_bild_berg", (0.036, 0.36, 0.2), T.mat("F_bildberg", "#4e7a5a"), loc=(rx, 3.4, 1.5), line=0,
                cut=lambda v: v.z < 0)
    # Zimmertür hinten (offen einen Spalt, lila Monitorlicht)
    T.box("f_zimmertuer", (0.85, 0.05, 2.05), T.mat("F_zimmertuer", "#efe9dd"), loc=(-0.5, D - 0.03, 1.03), line=0.006)
    T.box("f_zimmerspalt", (0.06, 0.06, 2.0), T.mat("F_monitorlicht", "#7f6cff"), loc=(-0.05, D - 0.04, 1.0), line=0)
    T.box("f_fussmatte_innen", (0.8, 0.5, 0.02), T.mat("F_matte", "#6b4a3a"), loc=(0, 0.62, 0.01), line=0.004)


def _barrikade_plaetze():
    """Pyramide 10-9-8-7-6 (40 Dosen) vor der Tür; liefert (x, z) je Dose, die letzte zuerst oben rechts."""
    out = []
    for reihe, n in enumerate((10, 9, 8, 7, 6)):
        for k in range(n):
            out.append(((k - (n - 1) / 2) * DOSE_D, reihe * DOSE_H))
    return out


LETZTE = _barrikade_plaetze()[-1]


def beweglich():
    """Haustür (Innenseite, Drehpunkt am Scharnier links), Barrikade (39 Dosen) und die letzte Dose."""
    out = []
    tuer = T.empty("haustuer", (-TUER_B / 2 + 0.02, 0.0, 0.0))
    weiss = T.mat("F_tuer_innen", "#ece6da")
    T.box("haustuer_blatt", (TUER_B - 0.04, 0.07, TUER_H - 0.02), weiss, loc=(TUER_B / 2 - 0.02, 0, TUER_H / 2),
          parent=tuer, line=0.008, bevel=0.01)
    for k, z in enumerate((0.55, 1.45)):
        T.box(f"haustuer_kassette_{k}", (0.7, 0.02, 0.62), T.mat("F_tuer_kassette", "#ddd5c6"),
              loc=(TUER_B / 2 - 0.02, 0.04, z), parent=tuer, line=0.004)
    gold = T.mat("F_messing", "#d9b44a")
    xm = TUER_B / 2 - 0.02
    T.torus("haustuer_spion", 0.024, 0.009, gold, loc=(xm, 0.042, SPION_Z), parent=tuer, line=0.0, axis="Y", segs=16,
            rsegs=6)
    T.cylinder("haustuer_linse", 0.017, 0.014, T.mat("F_linse", "#1a2a38"), loc=(xm, 0.04, SPION_Z), parent=tuer,
               line=0, axis="Y", segs=14)
    T.box("haustuer_klinke", (0.14, 0.05, 0.03), gold, loc=(TUER_B - 0.2, 0.07, 1.05), parent=tuer, line=0.003,
          bevel=0.006)
    T.box("haustuer_schloss", (0.05, 0.03, 0.12), gold, loc=(TUER_B - 0.17, 0.05, 0.92), parent=tuer, line=0.003)
    T.box("haustuer_schluessel", (0.02, 0.06, 0.04), T.mat("F_schluessel", "#c9ced6"), loc=(TUER_B - 0.17, 0.09, 0.9),
          parent=tuer, line=0.002)
    # Türkette (eingehängt): Schiene an der Tür, Kette zum Rahmen
    T.box("haustuer_kettenschiene", (0.16, 0.02, 0.03), gold, loc=(TUER_B - 0.18, 0.05, 1.42), parent=tuer, line=0.002)
    for k in range(6):
        T.torus(f"haustuer_kette_{k}", 0.012, 0.0035, gold, loc=(TUER_B - 0.09 + k * 0.022, 0.06, 1.42 - 0.01 * math.sin(k / 5 * math.pi)),
                parent=tuer, line=0, axis="Y" if k % 2 else "Z", segs=10, rsegs=4)
    out.append(tuer)
    barr = T.empty("barrikade", (0.0, BARRIKADE_Y, 0.0))
    for k, (x, z) in enumerate(_barrikade_plaetze()[:-1]):
        P.dose(f"barrikade_dose_{k}", barr, (x, 0.0, z + 0.002), rot=(0, 0, 37 * k))
    out.append(barr)
    letzte = P.dose("barrikade_letzte", None, (LETZTE[0], BARRIKADE_Y, LETZTE[1] + 0.002))
    out.append(letzte)
    return out
