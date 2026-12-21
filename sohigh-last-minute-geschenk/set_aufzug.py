"""Set „aufzug“ für SO HIGH · Staffel 2, Folge 4 „Der Aufzug“: Aufzugskabine und der Hausflur davor.

1. Kabine (um den Ursprung, innen 1,7 × 1,44 m, 2,3 m hoch): Tür in der Südwand (Mitte, zwei Schiebetüren aus Stahl),
   Wände aus gebürstetem Edelstahl mit Fugen, Rückwand oben Spiegel, Handlauf hinten und links. Ostwand nahe der Tür:
   Tastenfeld (Anzeige „3“, Lautsprecher, Tasten 0–9, gelbe Notruftaste als eigenes Teil), daneben Schild
   „8 Personen · 630 kg“ und die Prüfplakette „2019“. Westwand: Zettel der Hausverwaltung („Wartung 18.12. … HEUTE!!!“).
   Decke: Lichtfeld vorn, hinten die Luke „NOTAUSSTIEG“ mit Schloss. Noppen-Gummiboden.
2. Hausflur (südlich, y < −0,8): Fliesen, Aufzugstür in der Nordwand mit Rahmen, Ruftaste, Schild „4“ und noch
   einmal der Zettel; gegenüber eine Wohnungstür mit Fußmatte; im Westen die Treppe nach oben mit Geländer.

Koordinaten: rot 0 schaut nach −Y (zur Tür), rot 90 nach +X. Kopfmitten siehe shots.py.
"""
import math
import os

import props as P
import toon as T

HERE = os.path.dirname(os.path.abspath(__file__))
A = os.path.join(HERE, "assets")
CX = (-0.85, 0.85)
CY = (-0.72, 0.72)
CH = 2.3
TUER_B = 0.92                  # Türöffnung (Mitte x 0)
TUER_H = 2.06
WAND_S = (-0.80, -0.70)        # Südwand (Türwand) von … bis (y)
TAB = (CX[1] - 0.012, -0.36, 1.3)   # Mitte des Tastenfelds (Ostwand, Blick −X), 0,26 × 0,80 m
TAB_W, TAB_H = 0.26, 0.80
PLAKETTE = (CX[1] - 0.01, -0.03, 1.5)
SCHILD_KG = (CX[1] - 0.01, -0.03, 1.74)
ZETTEL = (CX[0] + 0.012, -0.12, 1.42)       # Westwand, Blick +X
LUKE = (0.0, 0.26)                          # Mitte der Deckenluke
LUKE_B = 0.56
FLUR_Y = (-3.4, WAND_S[0])
FLUR_X = (-3.6, 2.4)
FH = 2.7
TREPPE_X = (-3.5, -1.75)                    # Treppe steigt nach Westen
TREPPE_Y = (-2.15, -1.0)
ZETTEL_FLUR = (-0.86, WAND_S[0] - 0.104, 1.45)
KOFFER = (-0.6, -0.36)                      # Rollkoffer (aufrecht) vorn links neben dem Mann


def _tex(datei):
    return T.mat(f"Tex_{datei}", "#ffffff", tex=os.path.join(A, datei))


def _bild(name, datei, size, loc, rot=(90, 0, 0), parent=None):
    return T.plane(name, size, _tex(datei), loc=loc, rot=rot, parent=parent)


def tab_punkt(px, py):
    """Welt-Punkt eines Pixels des Tastenfelds (520 × 1600 px, Ansicht von innen)."""
    x, yc, zc = TAB
    return (x - 0.004, yc - (px / 520.0 - 0.5) * TAB_W, zc + (0.5 - py / 1600.0) * TAB_H)


def taste(n):
    """Mitte der Taste n (0–9) im Tastenfeld."""
    return tab_punkt(160 + (n % 2) * 200, 1250 - (n // 2) * 150)


NOTRUF = tab_punkt(260, 1530)


def _wandfelder(name, achse, fest, von, bis, z0, z1, blick, n):
    """Wand aus n Stahlfeldern mit dunklen Fugen. achse: entlang „x“ oder „y“; fest: Lage der Wand; blick: Drehung der
    Bildfläche (Normale zeigt in den Raum)."""
    fuge = T.mat("Az_fuge", "#4a4f58")
    stahl = _tex("stahl.png")
    ln = (bis - von) / n
    for k in range(n):
        m = von + ln * (k + 0.5)
        loc = (m, fest, (z0 + z1) / 2) if achse == "x" else (fest, m, (z0 + z1) / 2)
        T.plane(f"{name}_{k}", (ln - 0.012, z1 - z0), stahl, loc=loc, rot=blick)
        if k:
            p = von + ln * k
            T.box(f"{name}_fuge_{k}", (0.012, 0.006, z1 - z0) if achse == "x" else (0.006, 0.012, z1 - z0), fuge,
                  loc=(p, fest, (z0 + z1) / 2) if achse == "x" else (fest, p, (z0 + z1) / 2), line=0)


def kabine():
    x0, x1 = CX
    y0, y1 = CY
    huelle = T.mat("Az_huelle", "#8e959e")
    # Boden: Noppen-Gummi, darunter die Bodenplatte
    T.box("az_bodenplatte", (x1 - x0 + 0.2, y1 - y0 + 0.2, 0.1), T.mat("Az_boden", "#3a3d44"), loc=(0, 0, -0.05),
          line=0)
    T.plane("az_boden", (x1 - x0, y1 - y0), _tex("boden_noppen.png"), loc=(0, 0, 0.002), rot=(0, 0, 0))
    T.box("az_sockel_w", (0.02, y1 - y0, 0.08), T.mat("Az_sockel", "#2b2e34"), loc=(x0 + 0.01, 0, 0.04), line=0)
    T.box("az_sockel_o", (0.02, y1 - y0, 0.08), T.mat("Az_sockel", "#2b2e34"), loc=(x1 - 0.01, 0, 0.04), line=0)
    T.box("az_sockel_n", (x1 - x0, 0.02, 0.08), T.mat("Az_sockel", "#2b2e34"), loc=(0, y1 - 0.01, 0.04), line=0)
    # Außenhülle (damit nichts durchscheint)
    T.box("az_huelle_w", (0.06, y1 - y0 + 0.2, CH + 0.1), huelle, loc=(x0 - 0.04, 0, CH / 2), line=0)
    T.box("az_huelle_o", (0.06, y1 - y0 + 0.2, CH + 0.1), huelle, loc=(x1 + 0.04, 0, CH / 2), line=0)
    T.box("az_huelle_n", (x1 - x0 + 0.2, 0.06, CH + 0.1), huelle, loc=(0, y1 + 0.04, CH / 2), line=0)
    # Wände innen: Stahlfelder
    _wandfelder("az_wand_w", "y", x0 + 0.004, y0, y1, 0.08, CH, (90, 0, 90), 3)
    _wandfelder("az_wand_o", "y", x1 - 0.004, y0, y1, 0.08, CH, (90, 0, -90), 3)
    # Rückwand: unten Stahl, oben Spiegel mit Rahmen
    _wandfelder("az_wand_n", "x", y1 - 0.004, x0, x1, 0.08, 0.98, (90, 0, 0), 3)
    _wandfelder("az_wand_n_oben", "x", y1 - 0.004, x0, x1, 2.02, CH, (90, 0, 0), 3)
    T.plane("az_spiegel", (x1 - x0 - 0.2, 1.0), _tex("spiegel.png"), loc=(0, y1 - 0.008, 1.5), rot=(90, 0, 0))
    rahmen = T.mat("Az_rahmen", "#6d747e")
    T.box("az_spiegel_rahmen_u", (x1 - x0 - 0.16, 0.02, 0.03), rahmen, loc=(0, y1 - 0.01, 0.99), line=0.002)
    T.box("az_spiegel_rahmen_o", (x1 - x0 - 0.16, 0.02, 0.03), rahmen, loc=(0, y1 - 0.01, 2.01), line=0.002)
    # Handlauf hinten und links (Chrom, mit Haltern)
    chrom = T.mat("Az_chrom", "#d5dae2")
    T.cylinder("az_handlauf_n", 0.018, x1 - x0 - 0.3, chrom, loc=(0, y1 - 0.07, 0.92), line=0.002, axis="X", segs=12)
    T.cylinder("az_handlauf_w", 0.018, y1 - y0 - 0.5, chrom, loc=(x0 + 0.07, 0.1, 0.92), line=0.002, axis="Y",
               segs=12)
    for k, (a, b) in enumerate(((-0.55, y1 - 0.035), (0.55, y1 - 0.035))):
        T.cylinder(f"az_halter_n_{k}", 0.012, 0.07, chrom, loc=(a, b, 0.92), line=0.002, axis="Y", segs=8)
    for k, b in enumerate((-0.3, 0.5)):
        T.cylinder(f"az_halter_w_{k}", 0.012, 0.07, chrom, loc=(x0 + 0.035, b, 0.92), line=0.002, axis="X", segs=8)
    T.box("az_schwelle", (TUER_B + 0.04, 0.1, 0.012), T.mat("Az_schwelle", "#c9ced6"), loc=(0, WAND_S[0] + 0.05, 0.006),
          line=0.002)
    # Decke: Platte, Lichtfeld vorn, Luke hinten
    T.box("az_decke", (x1 - x0 + 0.2, y1 - y0 + 0.2, 0.08), T.mat("Az_decke", "#e9ebee"), loc=(0, 0, CH + 0.04),
          line=0)
    T.box("az_licht", (1.1, 0.36, 0.03), T.mat("Az_licht", "#fffbea"), loc=(0, -0.42, CH - 0.012), line=0.003)
    lx, ly = LUKE
    T.box("az_luke_rahmen", (LUKE_B + 0.08, LUKE_B + 0.08, 0.02), T.mat("Az_lukenrahmen", "#7b828c"),
          loc=(lx, ly, CH - 0.008), line=0.003)
    T.plane("az_luke_schild", (0.36, 0.096), _tex("notausstieg.png"), loc=(lx, ly - LUKE_B / 2 - 0.1, CH - 0.002),
            rot=(180, 0, 0))
    # Ostwand: Tastenfeld, Schild, Prüfplakette
    tx, ty, tz = TAB
    T.box("az_tab_rahmen", (0.016, TAB_W + 0.03, TAB_H + 0.03), T.mat("Az_rahmen", "#6d747e"),
          loc=(tx + 0.004, ty, tz), line=0.002)
    _bild("az_tableau", "tableau.png", (TAB_W, TAB_H), (tx - 0.006, ty, tz), rot=(90, 0, -90))
    _bild("az_schild_kg", "schild_630kg.png", (0.24, 0.08), SCHILD_KG, rot=(90, 0, -90))
    T.plane("az_plakette", (0.13, 0.13), _tex("plakette_2019.png"), loc=PLAKETTE, rot=(90, 0, -90))
    # Westwand: Zettel der Hausverwaltung mit zwei Streifen Klebeband
    zx, zy, zz = ZETTEL
    z = T.plane("az_zettel", (0.25, 0.354), _tex("zettel_wartung.png"), loc=ZETTEL, rot=(90, 0, 90))
    z.rotation_euler[0] = math.radians(-2.5)
    band = T.mat("Klebeband", "#f2ead0")
    for k, (dy, dz, w) in enumerate(((-0.1, 0.17, 20), (0.1, 0.17, -25))):
        o = T.box(f"az_band_{k}", (0.003, 0.08, 0.025), band, loc=(zx + 0.003, zy + dy, zz + dz), line=0)
        o.rotation_euler[0] = math.radians(w)


def flur():
    x0, x1 = FLUR_X
    y0, y1 = FLUR_Y
    a, b = T.mat("Fl_fliese_a", "#d8cdb8"), T.mat("Fl_fliese_b", "#c4b79f")
    n = 0
    for i in range(int((x1 - x0) / 0.5)):
        for j in range(int((y1 - y0) / 0.5) + 1):
            T.box(f"fl_fliese_{n}", (0.5, 0.5, 0.06), a if (i + j) % 2 == 0 else b,
                  loc=(x0 + 0.25 + i * 0.5, y1 - 0.25 - j * 0.5, -0.03), line=0)
            n += 1
    wand = T.mat("Fl_wand", "#efe6d2")
    sockel = T.mat("Fl_sockel", "#7d7466")
    tb = TUER_B / 2
    ws0 = WAND_S[0]
    # Südwand mit Wohnungstür, Fußmatte; Ost- und Westwand, Decke, Lampe
    T.box("fl_wand_s", (x1 - x0, 0.1, FH), wand, loc=((x0 + x1) / 2, y0 - 0.05, FH / 2), line=0)
    T.box("fl_wohnungstuer", (0.95, 0.05, 2.08), T.mat("Fl_tuer", "#8a5a3a"), loc=(0.5, y0 + 0.02, 1.04), line=0.004)
    T.box("fl_tuergriff", (0.14, 0.05, 0.03), T.mat("Fl_griff", "#c9ced6"), loc=(0.15, y0 + 0.06, 1.0), line=0.002)
    T.box("fl_matte", (0.8, 0.5, 0.015), T.mat("Fl_matte", "#6b5a44"), loc=(0.5, y0 + 0.35, 0.008), line=0.002)
    T.box("fl_wand_o", (0.1, y1 - y0, FH), wand, loc=(x1 + 0.05, (y0 + y1) / 2, FH / 2), line=0)
    T.box("fl_wand_w", (0.1, y1 - y0, FH + 2.0), wand, loc=(x0 - 0.05, (y0 + y1) / 2, (FH + 2.0) / 2), line=0)
    T.box("fl_decke", (x1 - x0, y1 - y0, 0.1), T.mat("Fl_decke", "#f7f2e6"), loc=((x0 + x1) / 2, (y0 + y1) / 2,
                                                                                FH + 0.05), line=0)
    T.cylinder("fl_lampe", 0.18, 0.06, T.mat("Fl_lampe", "#fff8e0"), loc=(0.2, -2.1, FH - 0.03), line=0.003, segs=20)
    for nm, sz, lc in (("s", (x1 - x0, 0.02, 0.1), ((x0 + x1) / 2, y0 + 0.01, 0.05)),
                       ("o", (0.02, y1 - y0, 0.1), (x1 - 0.01, (y0 + y1) / 2, 0.05))):
        T.box(f"fl_sockel_{nm}", sz, sockel, loc=lc, line=0)
    # Treppe nach oben (steigt nach Westen), Geländer an der offenen Seite (Süden)
    tx0, tx1 = TREPPE_X
    ty0, ty1 = TREPPE_Y
    stufe = T.mat("Fl_stufe", "#b9ab92")
    kante = T.mat("Fl_kante", "#5d5448")
    n = int((tx1 - tx0) / 0.28)
    for k in range(n + 1):
        x = tx1 - 0.14 - k * 0.28
        h = 0.17 * (k + 1)
        T.box(f"fl_stufe_{k}", (0.28, ty1 - ty0, h), stufe, loc=(x, (ty0 + ty1) / 2, h / 2), line=0.003)
        T.box(f"fl_kante_{k}", (0.03, ty1 - ty0, 0.012), kante, loc=(x + 0.13, (ty0 + ty1) / 2, h + 0.004),
              line=0)
    gel = T.mat("Fl_gelaender", "#3a3f48")
    holz = T.mat("Fl_handlauf", "#8a5a3a")
    for k in range(0, n + 1, 2):
        x = tx1 - 0.14 - k * 0.28
        h = 0.17 * (k + 1)
        T.cylinder(f"fl_stab_{k}", 0.012, 0.9, gel, loc=(x, ty0 + 0.05, h + 0.45), line=0.002, segs=8)
    xa, xb = tx1 - 0.14, tx1 - 0.14 - n * 0.28
    ha, hb = 0.17 + 0.9, 0.17 * (n + 1) + 0.9
    P._stab("fl_handlauf", (xa, ty0 + 0.05, ha), (xb, ty0 + 0.05, hb), 0.025, holz, None, 0.003)
    T.box("fl_treppe_wange", (tx1 - tx0, 0.05, 0.3), T.mat("Fl_wange", "#a8997e"), loc=((tx0 + tx1) / 2, ty0 - 0.025,
                                                                                      0.15), line=0.002)


def _front_kabine(piv):
    """Südwand der Kabine (Türwand) als bewegliche Gruppe: bei Blick von außen ausblenden."""
    x1 = CX[1]
    # Südwand (Türwand) innen: Felder links/rechts der Tür, Sturz
    ws0, ws1 = WAND_S
    tb = TUER_B / 2
    tuerwand = T.mat("Az_tuerwand", "#a9b0b9")
    for sx in (-1, 1):
        cx = sx * (tb + (x1 - tb) / 2)
        T.box(f"az_wand_s_{sx}", (x1 - tb, ws1 - ws0, CH), tuerwand, loc=(cx, (ws0 + ws1) / 2, CH / 2), line=0, parent=piv)
        T.plane(f"az_wand_s_bild_{sx}", (x1 - tb - 0.01, CH - 0.08), _tex("stahl.png"),
                loc=(cx, ws1 + 0.003, CH / 2 + 0.04), rot=(90, 0, 180), parent=piv)
    T.box("az_sturz", (TUER_B + 0.02, ws1 - ws0, CH - TUER_H), tuerwand, loc=(0, (ws0 + ws1) / 2,
                                                                               (CH + TUER_H) / 2), line=0, parent=piv)
    for sx in (-1, 1):
        T.box(f"az_tuerkante_{sx}", (0.03, 0.06, TUER_H), T.mat("Az_rahmen", "#6d747e"),
              loc=(sx * (tb + 0.015), ws1 + 0.02, TUER_H / 2), line=0.002, parent=piv)


def _front_flur(piv):
    """Nordwand des Hausflurs mit Aufzugstür, Ruftaste, Schild „4“ und Zettel (bewegliche Gruppe)."""
    x0, x1 = FLUR_X
    wand = T.mat("Fl_wand", "#efe6d2")
    sockel = T.mat("Fl_sockel", "#7d7466")
    tb = TUER_B / 2
    ws0 = WAND_S[0]
    # Nordwand mit Aufzugstür (Rahmen aus Stahl)
    T.box("fl_wand_n_l", (-tb - x0, 0.1, FH), wand, loc=((x0 - tb) / 2, ws0 - 0.05, FH / 2), line=0, parent=piv)
    T.box("fl_wand_n_r", (x1 - tb, 0.1, FH), wand, loc=((tb + x1) / 2, ws0 - 0.05, FH / 2), line=0, parent=piv)
    T.box("fl_wand_n_o", (TUER_B, 0.1, FH - TUER_H), wand, loc=(0, ws0 - 0.05, (FH + TUER_H) / 2), line=0, parent=piv)
    stahl = T.mat("Fl_stahl", "#9aa2ac")
    for sx in (-1, 1):
        T.box(f"fl_rahmen_{sx}", (0.08, 0.04, TUER_H + 0.06), stahl, loc=(sx * (tb + 0.04), ws0 - 0.11,
                                                                       (TUER_H + 0.06) / 2), line=0.003, parent=piv)
    T.box("fl_rahmen_o", (TUER_B + 0.16, 0.04, 0.08), stahl, loc=(0, ws0 - 0.11, TUER_H + 0.04), line=0.003, parent=piv)
    _bild("fl_etage", "etage_4.png", (0.2, 0.2), (-0.72, ws0 - 0.102, 1.75), parent=piv)
    T.box("fl_ruf_platte", (0.1, 0.02, 0.2), stahl, loc=(0.68, ws0 - 0.11, 1.1), line=0.002, parent=piv)
    T.cylinder("fl_ruf_taste", 0.025, 0.02, T.mat("Fl_ruf", "#f0f2f5"), loc=(0.68, ws0 - 0.125, 1.1), line=0.002,
               axis="Y", segs=16, parent=piv)
    z = _bild("fl_zettel", "zettel_wartung.png", (0.25, 0.354), ZETTEL_FLUR, parent=piv)
    z.rotation_euler[1] = math.radians(3)
    T.box("fl_sockel_n", (x1 - x0, 0.02, 0.1), sockel, loc=((x0 + x1) / 2, ws0 - 0.11, 0.05), line=0, parent=piv)


def _finger(name, aermel, manschette=None):
    """Hand mit ausgestrecktem Zeigefinger für Nahaufnahmen (Taste drücken, auf den Zettel tippen). Drehpunkt = Spitze des
    Zeigefingers, der Finger zeigt nach +X, Hand und Ärmel liegen dahinter (−X). Liegt versteckt, bis eine Einstellung
    ihn mit schieb() holt."""
    piv = T.empty(name, (0.0, -80.0, -40.0))
    haut = T.mat("Finger_haut", "#f0c6a6")
    T.capsule(f"{name}_zeige", 0.0095, 0.075, haut, loc=(-0.0375, 0.0, 0.0), parent=piv, line=0.0018, axis="X")
    T.ellipsoid(f"{name}_hand", (0.1, 0.075, 0.085), haut, loc=(-0.112, 0.0, -0.014), parent=piv, line=0.0022)
    T.capsule(f"{name}_daumen", 0.0105, 0.045, haut, loc=(-0.09, 0.034, 0.004), parent=piv, line=0.0018, axis="X")
    for k in range(3):   # eingerollte Finger
        T.ellipsoid(f"{name}_faust_{k}", (0.03, 0.024, 0.026), haut, loc=(-0.068, -0.004 - 0.0, -0.03 - 0.022 * k),
                    parent=piv, line=0.0016)
    if manschette:
        T.cylinder(f"{name}_manschette", 0.037, 0.03, T.mat(f"Manschette_{manschette}", manschette),
                   loc=(-0.17, 0.0, -0.018), parent=piv, line=0.002, axis="X", segs=16)
    T.cylinder(f"{name}_aermel", 0.044, 0.5, T.mat(f"Aermel_{aermel}", aermel), loc=(-0.43, 0.0, -0.03),
               parent=piv, line=0.003, axis="X", segs=18)
    return piv


def bauen():
    kabine()
    flur()


def beweglich():
    """Schiebetüren (zu), Deckenluke, Notruftaste, beleuchtete Tastenringe (2, 0, 1, 9; klein = aus), Rollkoffer."""
    out = []
    fk = T.empty("az_front", (0.0, 0.0, 0.0))
    _front_kabine(fk)
    ff = T.empty("fl_front", (0.0, 0.0, 0.0))
    _front_flur(ff)
    out += [fk, ff]
    ws0, ws1 = WAND_S
    ym = (ws0 + ws1) / 2
    tm = _tex("stahl.png")
    kante = T.mat("Az_tuerkante", "#4a4f58")
    for sx, nm in ((-1, "az_tuer_l"), (1, "az_tuer_r")):
        piv = T.empty(nm, (sx * TUER_B / 4, ym, 0.0))
        T.box(f"{nm}_blatt", (TUER_B / 2 + 0.01, 0.03, TUER_H), T.mat("Az_tuerblatt", "#aeb5be"),
              loc=(0, 0, TUER_H / 2), parent=piv, line=0.002)
        T.plane(f"{nm}_innen", (TUER_B / 2, TUER_H - 0.02), tm, loc=(0, 0.016, TUER_H / 2), rot=(90, 0, 180),
                parent=piv)
        T.plane(f"{nm}_aussen", (TUER_B / 2, TUER_H - 0.02), tm, loc=(0, -0.016, TUER_H / 2), rot=(90, 0, 0),
                parent=piv)
        T.box(f"{nm}_kante", (0.012, 0.034, TUER_H), kante, loc=(-sx * (TUER_B / 4 - 0.004), 0, TUER_H / 2),
              parent=piv, line=0)
        out.append(piv)
    lx, ly = LUKE
    luke = T.empty("az_luke", (lx, ly, CH - 0.02))
    T.box("az_luke_deckel", (LUKE_B, LUKE_B, 0.02), T.mat("Az_lukendeckel", "#cfd3d9"), loc=(0, 0, 0), parent=luke,
          line=0.003)
    T.cylinder("az_luke_schloss", 0.03, 0.012, T.mat("Az_chrom", "#d5dae2"), loc=(0, -LUKE_B / 2 + 0.07, -0.014),
               parent=luke, line=0.002, segs=16)
    T.box("az_luke_schlitz", (0.006, 0.03, 0.004), T.mat("Az_fuge", "#4a4f58"), loc=(0, -LUKE_B / 2 + 0.07, -0.021),
          parent=luke, line=0)
    out.append(luke)
    nx, ny, nz = NOTRUF
    notruf = T.empty("az_notruf", (nx, ny, nz))
    T.cylinder("az_notruf_knopf", 0.026, 0.024, T.mat("Az_notruf", "#ffd21a"), loc=(-0.006, 0, 0), parent=notruf,
               line=0.002, axis="X", segs=20)
    T.plane("az_notruf_glocke", (0.03, 0.03), _tex("glocke.png"), loc=(-0.019, 0, 0), rot=(90, 0, -90),
            parent=notruf)
    out.append(notruf)
    for n in (2, 0, 1, 9):
        x, y, z = taste(n)
        piv = T.empty(f"az_licht_{n}", (x - 0.002, y, z))
        T.cylinder(f"az_licht_{n}_ring", 0.026, 0.004, T.mat("Az_tastenlicht", "#ffb31a"), loc=(0, 0, 0), parent=piv,
                   line=0, axis="X", segs=24)
        T.plane(f"az_licht_{n}_zahl", (0.036, 0.036), _tex(f"taste_{n}.png"), loc=(-0.003, 0, 0), rot=(90, 0, -90),
                parent=piv)
        piv.scale = (0.001, 0.001, 0.001)
        out.append(piv)
    for nm, aermel, manschette in (("az_finger_g", "#6a45c2", None), ("az_finger_a", "#2c3444", "#f7f7f4"),
                                   ("az_finger_t", "#3a5f8f", None)):
        out.append(_finger(nm, aermel, manschette))
    kx, ky = KOFFER
    koffer = T.empty("az_koffer", (kx, ky, 0.0))
    schale = T.mat("Koffer_schale", "#2b3a55")
    T.box("az_koffer_schale", (0.4, 0.25, 0.5), schale, loc=(0, 0, 0.27), parent=koffer, line=0.004, bevel=0.035)
    for k in range(3):
        T.box(f"az_koffer_rille_{k}", (0.41, 0.255, 0.012), T.mat("Koffer_rille", "#22304a"),
              loc=(0, 0, 0.12 + 0.14 * k), parent=koffer, line=0)
    for sx in (-1, 1):
        T.cylinder(f"az_koffer_rad_{sx}", 0.025, 0.03, T.mat("Koffer_rad", "#151518"), loc=(sx * 0.16, 0.09, 0.025),
                   parent=koffer, line=0.002, axis="X", segs=12)
        T.cylinder(f"az_koffer_stange_{sx}", 0.008, 0.2, T.mat("Az_chrom", "#d5dae2"), loc=(sx * 0.09, 0.1, 0.62),
                   parent=koffer, line=0.002, segs=8)
    T.box("az_koffer_griff", (0.22, 0.03, 0.03), T.mat("Koffer_rad", "#151518"), loc=(0, 0.1, 0.73), parent=koffer,
          line=0.002)
    out.append(koffer)
    return out
