"""DIE VORAHNUNG: Reisebus (innen/außen), Brücke über einem Fluss, Laster mit Rohren und Gurt, Schule mit Haltestelle.

Alles beweglich (nach flatten_static bauen): Im Bus steht die Kamera fest, die WELT zieht vorbei (welt_bruecke wird
in −y verschoben, SPEED m/s). Für die Schul-Szenen wird welt_bruecke weggeschoben und welt_schule bleibt um den Bus.
Bus-Koordinaten: Bus steht bei x=0, vorn = +y (y −6…+6), Wagenboden innen z=BODEN.
"""
import bpy

import cast as C
import toon as T
import details_bus as D

BODEN = 0.9
SITZ_Z = BODEN + 0.45
REIHEN = [3.6 - 0.86 * k for k in range(10)]          # Sitzreihen von vorn nach hinten
PLAETZE = (-0.85, -0.4, 0.4, 0.85)                    # links Fenster, links Gang, rechts Gang, rechts Fenster
FINN = (0.85, 3.6)                                    # erste Reihe rechts am Fenster (POV)
EMIL = (0.4, 3.6)
LARA = (-0.4, 2.74)                                   # Reihe 2 links am Gang (von Finn aus sichtbar)
FINN_AUGE = (0.95, 3.45, BODEN + 1.31)
FAHRER = (-0.65, 5.05)
SPEED = 15.0
LASTER_Y = 24.0
WEG = (0.0, -3000.0, -800.0)


def _m():
    return dict(
        lack=T.mat("BusLack", "#f1f1ec"), streifen=T.mat("BusStreifen", "#c8102e"), dunkel=T.mat("BusDunkel", "#23272e"),
        boden=T.mat("BusBoden", "#4b4f57"), decke=T.mat("BusDecke", "#d9d6cf"), sitz=T.mat("BusSitz", "#2f4f8f"),
        kopf=T.mat("BusSitzKopf", "#c9c4b8"), reifen=T.mat("Reifen", "#1b1b1d"), felge=T.mat("Felge", "#9aa0a8"),
        armatur=T.mat("Armatur", "#2b2e33"), licht=T.mat("Scheinwerfer", "#fff6c8"), stange=T.mat("Haltestange", "#c0c4ca"),
    )


def bus():
    m = _m()
    piv = T.empty("bus", (0, 0, 0))
    L0, L1, W, H = -6.0, 6.0, 1.25, 3.4
    T.box("bus_unterbau", (2 * W, L1 - L0, 0.6), m["dunkel"], loc=(0, 0, 0.6), parent=piv, line=0.01)
    T.box("bus_boden", (2 * W - 0.1, L1 - L0 - 0.1, 0.06), m["boden"], loc=(0, 0, BODEN), parent=piv, line=0)
    T.box("bus_dach", (2 * W + 0.04, L1 - L0, 0.14), m["lack"], loc=(0, 0, H), parent=piv, line=0.01)
    T.box("bus_decke", (2 * W - 0.12, L1 - L0 - 0.12, 0.02), m["decke"], loc=(0, 0, H - 0.08), parent=piv, line=0)
    for sx in (-1, 1):
        x = sx * W
        stuecke = ((L0, 4.3), (5.7, L1 - 0.5)) if sx > 0 else ((L0, L1 - 0.5),)
        for j, (ya, yb) in enumerate(stuecke):
            T.box(f"bus_wand_u{sx}{j}", (0.08, yb - ya, 1.2), m["lack"], loc=(x, (ya + yb) / 2, 0.9), parent=piv, line=0.01)
            T.box(f"bus_streifen{sx}{j}", (0.09, yb - ya, 0.14), m["streifen"], loc=(x, (ya + yb) / 2, 1.25), parent=piv, line=0)
        T.box(f"bus_wand_o{sx}", (0.08, L1 - L0, 0.62), m["lack"], loc=(x, 0, H - 0.34), parent=piv, line=0.01)
        y = L0 + 0.1
        while y < L1 - 0.4:
            if not (sx > 0 and 4.2 < y < 5.8):
                T.box(f"bus_pfosten{sx}_{y:.1f}", (0.1, 0.12, 1.3), m["dunkel"], loc=(x, y, 2.1), parent=piv, line=0.006)
            y += 1.43
        T.box(f"bus_ecke{sx}", (0.12, 0.5, 2.5), m["lack"], loc=(sx * (W - 0.05), L1 - 0.25, 1.95), parent=piv, line=0.01)
    # vorn: Brüstung, große Frontscheibe (offen), oben; hinten geschlossen
    T.box("bus_front_u", (2 * W, 0.12, 1.05), m["lack"], loc=(0, L1, 0.85), parent=piv, line=0.01)
    T.box("bus_front_o", (2 * W, 0.12, 0.42), m["lack"], loc=(0, L1, H - 0.2), parent=piv, line=0.01)
    T.box("bus_front_mitte", (0.06, 0.1, 1.85), m["dunkel"], loc=(0, L1 + 0.01, 2.27), parent=piv, line=0.004)
    for sx in (-1, 1):
        T.box(f"bus_licht{sx}", (0.42, 0.06, 0.16), m["licht"], loc=(sx * 0.85, L1 + 0.06, 0.65), parent=piv, line=0.005)
    T.box("bus_heck", (2 * W, 0.12, H - 0.3), m["lack"], loc=(0, L0, 0.3 + (H - 0.3) / 2), parent=piv, line=0.01)
    for (x, y) in ((-1.2, 4.0), (1.2, 4.0), (-1.2, -3.8), (1.2, -3.8)):
        T.cylinder(f"bus_rad{x}{y}", 0.5, 0.3, m["reifen"], loc=(x, y, 0.5), axis="X", parent=piv, line=0.01, segs=20)
        T.cylinder(f"bus_felge{x}{y}", 0.26, 0.32, m["felge"], loc=(x, y, 0.5), axis="X", parent=piv, line=0.004, segs=16)
    # Fahrerplatz: Armaturenbrett, Lenkrad, Sitz
    T.box("bus_armatur", (2 * W - 0.15, 0.45, 0.35), m["armatur"], loc=(0, L1 - 0.3, 1.35), parent=piv, line=0.008)
    T.torus("bus_lenkrad", 0.22, 0.025, m["dunkel"], loc=(FAHRER[0], 5.45, 1.85), axis="Y", parent=piv, line=0.003)
    T.box("bus_fahrersitz", (0.5, 0.5, 0.12), m["sitz"], loc=(FAHRER[0], FAHRER[1], SITZ_Z), parent=piv, line=0.006)
    T.box("bus_fahrerlehne", (0.5, 0.1, 0.8), m["sitz"], loc=(FAHRER[0], FAHRER[1] - 0.26, SITZ_Z + 0.45), parent=piv, line=0.006)
    T.box("bus_trenn", (0.06, 0.06, 1.0), m["stange"], loc=(0.15, 4.25, BODEN + 0.5), parent=piv, line=0.003)
    T.box("bus_trennwand", (1.0, 0.05, 0.75), m["dunkel"], loc=(0.75, 4.25, BODEN + 0.4), parent=piv, line=0.005)
    # Sitzreihen (2 + 2), Haltestangen
    for r, y in enumerate(REIHEN):
        for x in PLAETZE:
            T.box(f"sitz_{r}_{x}", (0.42, 0.44, 0.12), m["sitz"], loc=(x, y, SITZ_Z), parent=piv, line=0.005)
            T.box(f"lehne_{r}_{x}", (0.42, 0.1, 0.75), m["sitz"], loc=(x, y - 0.25, SITZ_Z + 0.42), parent=piv, line=0.005)
            T.box(f"kopfteil_{r}_{x}", (0.42, 0.12, 0.2), m["kopf"], loc=(x, y - 0.25, SITZ_Z + 0.75), parent=piv, line=0.005)
    # Mitschüler auf den hinteren Plätzen (statisch, fahren mit dem Bus mit)
    k = 0
    for r, y in enumerate(REIHEN[1:8], start=1):
        for x in PLAETZE:
            if (r * 7 + int(x * 10)) % 5 == 0 or (abs(x - LARA[0]) < 0.01 and abs(y - LARA[1]) < 0.01):
                continue                                  # ein paar Plätze frei, Laras Platz frei
            k += 1
            R = C.baue(f"kid{k}", f"kid{k}", pose="sitzen", loc=(x, y, BODEN), rot=180, detail=False, line=0.006)
            R["root"].parent = piv
    print("Mitschüler im Bus:", k)
    D.bus_details(piv, m, W, L0, L1, H, BODEN)
    return piv


def tuer():
    """Vordere Tür rechts (y 4.3–5.7): ein Flügel, Drehpunkt vorn. 0 = zu, 80 = offen (nach außen)."""
    piv = T.empty("bustuer", (1.27, 5.68, 0.3))
    T.box("bustuer_blatt", (0.06, 1.36, 2.55), T.mat("BusTuer", "#2d3540"), loc=(0, -0.68, 1.28), parent=piv, line=0.006)
    T.box("bustuer_rahmen", (0.08, 1.38, 0.08), T.mat("BusLack", "#f1f1ec"), loc=(0, -0.68, 2.6), parent=piv, line=0.004)
    return piv


def bruecke():
    beton, asph, linie = T.mat("Beton", "#a7a39b"), T.mat("Asphalt", "#5a5e66"), T.mat("Linie", "#f4f4f0")
    gel, wasser, gras = T.mat("Gelaender", "#b8bec7"), T.mat("Wasser", "#3f7f95"), T.mat("Ufer", "#6fa35a")
    baum, stamm = T.mat("Baum", "#3f7a3a"), T.mat("Stamm", "#6b4a2b")
    piv = T.empty("welt_bruecke", (0, 0, 0))
    y0, y1 = -60.0, 420.0
    ym, ly = (y0 + y1) / 2, y1 - y0
    T.box("br_deck", (12.0, ly, 0.8), beton, loc=(-2.4, ym, -0.4), parent=piv, line=0.02)
    T.box("br_asphalt", (11.2, ly, 0.02), asph, loc=(-2.4, ym, 0.01), parent=piv, line=0)
    y = y0
    while y < y1:
        T.box(f"br_strich_{y:.0f}", (0.15, 3.0, 0.03), linie, loc=(-1.75, y, 0.02), parent=piv, line=0)
        y += 7.0
    T.box("br_rand_r", (0.15, ly, 0.03), linie, loc=(2.55, ym, 0.02), parent=piv, line=0)
    for side, x in (("l", -8.1),):                      # rechts: Abschnitte (details_bus.gelaender_rechts)
        y = y0
        while y < y1:
            T.cylinder(f"br_pfosten_{side}_{y:.1f}", 0.045, 1.1, gel, loc=(x, y, 0.55), parent=piv, line=0.003, segs=8)
            y += 2.5
        for z in (0.62, 1.08):
            T.box(f"br_holm_{side}_{z}", (0.07, ly, 0.07), gel, loc=(x, ym, z), parent=piv, line=0.004)
    y = y0 + 10
    while y < y1:
        T.cylinder(f"br_mast_{y:.0f}", 0.09, 7.5, gel, loc=(3.65, y, 3.75), parent=piv, line=0.004, segs=10)
        T.box(f"br_arm_{y:.0f}", (1.6, 0.12, 0.12), gel, loc=(2.95, y, 7.45), parent=piv, line=0.004)
        T.box(f"br_lampe_{y:.0f}", (0.6, 0.3, 0.18), linie, loc=(2.3, y, 7.35), parent=piv, line=0.004)
        y += 30.0
    y = y0 + 25
    while y < y1:
        T.box(f"br_pfeiler_{y:.0f}", (3.0, 3.5, 50.0), beton, loc=(-2.4, y, -25.6), parent=piv, line=0.02)
        y += 45.0
    T.box("fluss", (1200.0, 1600.0, 0.1), wasser, loc=(0, 300, -50.0), parent=piv, line=0)
    for k, (bx, by) in enumerate(((45.0, 70.0), (85.0, 150.0), (60.0, 240.0), (120.0, 320.0), (-60.0, 110.0), (35.0, 380.0))):
        T.box(f"boot_rumpf{k}", (3.0, 9.0, 1.2), T.mat("Boot", "#f4f4f0"), loc=(bx, by, -49.3), parent=piv, line=0.01)
        T.box(f"boot_kabine{k}", (2.2, 3.0, 1.4), T.mat("BootKabine", "#c8102e"), loc=(bx, by - 1.0, -48.0), parent=piv, line=0.01)
    for side, x in (("r", 420.0), ("l", -440.0)):
        T.box(f"ufer_{side}", (300.0, 1600.0, 20.0), gras, loc=(x, 300, -42.0), parent=piv, line=0.02)
        for k in range(14):
            bx, by = x - (130 if x > 0 else -130) + (k % 3) * 18, -40 + k * 34
            T.cylinder(f"baum_s_{side}{k}", 0.8, 6.0, stamm, loc=(bx, by, -29.0), parent=piv, line=0.01, segs=8)
            T.ellipsoid(f"baum_k_{side}{k}", (6.0, 6.0, 8.0), baum, loc=(bx, by, -22.0), parent=piv, line=0.02, segs=12, rings=8)
    D.bruecke_details(piv)
    D.gelaender_rechts(piv)
    return piv


def laster():
    rot, grau, dunkel = T.mat("LasterRot", "#b8312f"), T.mat("LasterGrau", "#6c727a"), T.mat("LasterDunkel", "#1f2329")
    reifen, rohr_m, gurt_m = T.mat("Reifen", "#1b1b1d"), T.mat("Rohr", "#9aa3ad"), T.mat("Gurt", "#e8b923")
    piv = T.empty("laster", (0, LASTER_Y, 0))
    T.box("la_kabine", (2.4, 2.2, 2.7), rot, loc=(0, 4.6, 1.95), parent=piv, line=0.01)
    T.box("la_heckscheibe", (1.8, 0.04, 0.8), dunkel, loc=(0, 3.48, 2.6), parent=piv, line=0.004)
    T.box("la_pritsche", (2.5, 8.4, 0.3), grau, loc=(0, -0.6, 1.25), parent=piv, line=0.01)
    T.box("la_rahmen", (1.4, 11.0, 0.35), dunkel, loc=(0, 0.6, 0.8), parent=piv, line=0.008)
    for sx in (-1, 1):
        for y in (3.3, -4.7):
            T.box(f"la_runge{sx}{y}", (0.1, 0.1, 1.2), dunkel, loc=(sx * 1.2, y, 1.95), parent=piv, line=0.004)
        T.box(f"la_ruecklicht{sx}", (0.3, 0.05, 0.15), T.mat("Ruecklicht", "#e0201c"), loc=(sx * 1.0, -4.82, 1.15),
              parent=piv, line=0.003)
    for y in (4.2, -2.4, -3.8):
        for sx in (-1, 1):
            T.cylinder(f"la_rad{sx}{y}", 0.55, 0.4, reifen, loc=(sx * 1.15, y, 0.55), axis="X", parent=piv, line=0.008, segs=18)
    rohre = []
    for k, (x, z) in enumerate(((-0.62, 1.68), (0.0, 1.68), (0.62, 1.68), (-0.31, 2.2), (0.31, 2.2))):
        rohre.append(T.cylinder(f"rohr_{k + 1}", 0.27, 4.5, rohr_m, loc=(x, LASTER_Y - 2.2, z), axis="Y", line=0.008, segs=16))
    gurt = T.box("gurt", (2.7, 0.12, 0.03), gurt_m, loc=(0, LASTER_Y - 2.2, 2.5), line=0.003)
    return piv, rohre, gurt


def schule():
    asph, geh, kante = T.mat("Asphalt", "#5a5e66"), T.mat("Gehweg", "#b9b4aa"), T.mat("Bordstein", "#8f8b84")
    fassade, fenster, dach = T.mat("Schulfassade", "#e8d9b5"), T.mat("Schulfenster", "#3b5163"), T.mat("Schuldach", "#8a4b3a")
    gruen, stamm, schild = T.mat("Baum", "#3f7a3a"), T.mat("Stamm", "#6b4a2b"), T.mat("Haltestelle", "#f2c200")
    piv = T.empty("welt_schule", (0, 0, 0))
    T.box("sch_strasse", (16.0, 160.0, 0.1), asph, loc=(-5.5, 10, -0.05), parent=piv, line=0)
    T.box("sch_mitte", (0.15, 160.0, 0.02), T.mat("Linie", "#f4f4f0"), loc=(-5.0, 10, 0.01), parent=piv, line=0)
    T.box("sch_gehweg", (6.0, 160.0, 0.2), geh, loc=(4.6, 10, 0.1), parent=piv, line=0.01)
    T.box("sch_kante", (0.2, 160.0, 0.22), kante, loc=(1.6, 10, 0.11), parent=piv, line=0.005)
    T.box("sch_fassade", (1.0, 70.0, 10.0), fassade, loc=(12.0, 8.0, 5.0), parent=piv, line=0.02)
    T.box("sch_dach", (1.4, 70.0, 0.5), dach, loc=(12.0, 8.0, 10.2), parent=piv, line=0.02)
    for row, z in enumerate((2.0, 5.2, 8.2)):
        y = -24.0
        while y < 42:
            if not (row == 0 and 5.5 < y < 10.5):
                T.box(f"sch_fenster_{row}_{y:.0f}", (0.06, 1.6, 1.6), fenster, loc=(11.47, y, z), parent=piv, line=0.006)
            y += 3.2
    T.box("sch_eingang", (0.08, 3.6, 3.0), T.mat("Schultuer", "#6a4a32"), loc=(11.46, 8.0, 1.6), parent=piv, line=0.008)
    T.box("sch_grund", (40.0, 160.0, 0.1), T.mat("Rasen", "#7fae5f"), loc=(27.0, 10, -0.02), parent=piv, line=0)
    T.cylinder("hs_mast", 0.05, 2.7, kante, loc=(2.3, 9.8, 1.55), parent=piv, line=0.004, segs=10)
    T.cylinder("hs_schild", 0.32, 0.06, schild, loc=(2.3, 9.8, 2.75), axis="X", parent=piv, line=0.005, segs=24)
    for k, y in enumerate(range(-30, 60, 12)):
        T.cylinder(f"sch_stamm{k}", 0.16, 3.0, stamm, loc=(6.8, y, 1.7), parent=piv, line=0.006, segs=10)
        T.ellipsoid(f"sch_krone{k}", (2.6, 2.6, 3.0), gruen, loc=(6.8, y, 4.3), parent=piv, line=0.01, segs=14, rings=10)
    hf, hr_, ht = T.mat("HausFenster", "#4b6272"), T.mat("HausRahmen", "#f1eee6"), T.mat("Haustuer", "#6e4a33")
    sims = T.mat("Gesims", "#7d6a5c")
    for k, y in enumerate(range(-40, 70, 14)):
        h = 7.0 + (k % 3) * 2.5
        T.box(f"haus{k}", (8.0, 11.0, h), T.mat(f"Haus{k % 4}", ("#d8c7a8", "#c9a89a", "#b9c4c9", "#e0d2b4")[k % 4]),
              loc=(-19.0, y, h / 2), parent=piv, line=0.02)
        T.box(f"haus{k}_sims", (8.5, 11.5, 0.35), sims, loc=(-19.0, y, h + 0.17), parent=piv, line=0.01)
        for e, z in enumerate((1.7, 4.4, 7.1)):        # Fensterreihen zur Straße (Front bei x = -15)
            if z > h - 1.2:
                break
            for j in range(4):
                yy = y - 3.9 + j * 2.6
                if e == 0 and j == 3:                    # Haustür statt Fenster
                    T.box(f"haus{k}_tuer", (0.08, 1.2, 2.2), ht, loc=(-14.97, yy, 1.1), parent=piv, line=0.006)
                    continue
                T.box(f"haus{k}_rahmen_{e}_{j}", (0.06, 1.35, 1.55), hr_, loc=(-14.98, yy, z), parent=piv, line=0.004)
                T.box(f"haus{k}_fenster_{e}_{j}", (0.07, 1.1, 1.3), hf, loc=(-14.97, yy, z), parent=piv, line=0)
    return piv


def splitter():
    """Geländerteile, Funken, Glassplitter für den Aufprall (frei beweglich, anfangs weit weg)."""
    D.partikel()


def bauen():
    """Nach T.flatten_static() aufrufen: alle Gruppen bauen und je zu einem Objekt verschmelzen."""
    T.merge_children(bus(), recursive=True)
    tuer().parent = bpy.data.objects["bus"]                 # Tür fährt mit dem Bus mit (dreh lokal)
    dreh = T.empty("welt_dreh", (0, 0, 0))                  # Drehpunkt am Bus: Kurve/Absturz drehen die Welt um den Bus
    br = bruecke()
    T.merge_children(br, recursive=True, keep=[o for o in br.children if o.name.startswith("gel_seg_")])
    D.wolken(dreh)
    bpy.data.objects["welt_bruecke"].parent = dreh          # fährt in −y (schieb), dreht mit welt_dreh
    piv, rohre, gurt = laster()
    T.merge_children(piv, recursive=True)
    bpy.data.objects["laster"].parent = dreh
    T.merge_children(schule(), recursive=True)
    splitter()
