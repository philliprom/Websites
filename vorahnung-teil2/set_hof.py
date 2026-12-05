"""Teil 2: Hinterhof (Regen, blaues Auto, Turnhalle) und Straße (Fahrt bis zur roten Ampel), Auto mit Innenraum.

Hof: Schul-Rückwand mit Kellertür bei y=0 (Tür schaut nach +Y), Hof nach +Y, Auto bei AUTO_HOF, Turnhalle rechts hinten.
Straße: läuft entlang +Y, Auto fährt auf der rechten Spur (x=+1.6) von y=0 bis zur Ampel bei AMPEL_Y.
Auto: Front zeigt nach +Y; Fahrer vorn links (x=-0.4), Noah hinten rechts (x=+0.42), Ben hinten links (x=-0.42).
"""
import math
import os

import toon as T
from figur import _hash

HERE = os.path.dirname(os.path.abspath(__file__))
A = os.path.join(HERE, "assets")
AUTO_HOF = (3.4, 8.8, 0.0)       # Auto im Hof: nah an der Kellertür, Front schräg zum Betrachter
AUTO_HOF_ROT = 120.0
AMPEL_Y = 250.0                  # Fahrt ca. 35 s mit Stadttempo bis zur roten Ampel
SPUR_X = 1.6
FAHRER_SITZ = (-0.40, 0.30)      # relativ zum Auto
SITZ_Z = {"Fahrer": 0.02, "Ben": 0.0}   # Wurzelhöhe der sitzenden Figuren im Auto
DACH_Z = 1.74                    # Dachmitte; Himmel innen bei 1.69 (Köpfe bis ca. 1.63)
HANDYHALTER = (0.22, 0.80, 1.2)
STOP_Y = 250.0 - 11.6            # Auto hält hinter einem wartenden Auto an der roten Ampel
BEN_SITZ = (-0.42, -0.62)
NOAH_SITZ = (0.42, -0.62)
NOAH_AUGE = (0.24, -0.6, 1.22)   # Kamera: Noah lehnt sich zur Mitte, damit er zwischen den Sitzen nach vorn sieht
NOAH_AUGE_Z = 1.22


def tex(n):
    return os.path.join(A, n)


def hof_welt(lx, ly, z=0.0):
    """Weltpunkt zu einem Punkt relativ zum Hof-Auto (x rechts, y nach vorn)."""
    a = math.radians(AUTO_HOF_ROT)
    return (AUTO_HOF[0] + lx * math.cos(a) - ly * math.sin(a), AUTO_HOF[1] + lx * math.sin(a) + ly * math.cos(a), z)


def auto(name, farbe="#2a5db0", loc=(0, 0, 0), rot=0.0, innen=True, glas=True, line=0.009, tuer_hl_offen=False,
         lichter=False, fenster_hr=False, tuer_hr=False):
    """Toon-Auto (Kombi-Limousine), Front nach +Y. Gibt (wurzel, glas_objekte, handyhalter-empty) zurück.
    tuer_hl_offen: Tür hinten links steht offen (Hof). lichter: Scheinwerfer-Blitze für die Lichthupe (Empties
    {name}_flare_±1, Größe wird animiert). fenster_hr: Scheibe hinten rechts als eigene Gruppe {name}_fenster_hr
    (kann herunterfahren). tuer_hr: Hintertür rechts beweglich (Drehpunkt {name}_tuer_hr an der Vorderkante,
    geschlossen 0°, offen ca. +70° um Z), samt Scheibe und Innenverkleidung."""
    root = T.empty(name, loc)
    root.rotation_euler[2] = math.radians(rot)
    lack = T.mat(f"{name}_lack", farbe)
    dunkel = T.mat("AutoDunkel", "#1d1f24")
    innenm = T.mat("AutoInnen", "#565a63")
    sitz = T.mat("AutoSitz", "#77716a")
    chrom = T.mat("AutoChrom", "#c9ced6")
    glasm = T.mat("AutoGlas", "#243447")
    # Unterboden, Seiten (Türen), Motorhaube, Kofferraum, Stoßstangen
    T.box(f"{name}_boden", (1.7, 4.3, 0.16), dunkel, loc=(0, 0, 0.36), parent=root, line=line)
    scharnier = None
    tuer_r = None
    for sx in (-1, 1):
        if sx == 1 and tuer_hr:
            # Vordertür rechts fest, Hintertür rechts an eigenem Drehpunkt (Vorderkante), geschlossen
            T.box(f"{name}_tuer_{sx}", (0.09, 1.1, 0.62), lack, loc=(sx * 0.87, 0.45, 0.66), parent=root, line=line,
                  bevel=0.03)
            tuer_r = T.empty(f"{name}_tuer_hr", (0.87, -0.10, 0.0), root)
            T.box(f"{name}_tuer_hr_blech", (0.09, 1.0, 0.62), lack, loc=(0, -0.5, 0.66), parent=tuer_r, line=line,
                  bevel=0.03)
            T.box(f"{name}_tuer_hr_innen", (0.05, 0.95, 0.45), innenm, loc=(-0.07, -0.5, 0.75), parent=tuer_r,
                  line=0.004)
            T.box(f"{name}_tuer_hr_griff", (0.1, 0.14, 0.03), chrom, loc=(0.05, -0.35, 0.86), parent=tuer_r,
                  line=0.003)
            T.box(f"{name}_tuer_hr_rahmen", (0.07, 0.95, 0.06), lack, loc=(-0.04, -0.48, 1.70), parent=tuer_r,
                  line=0.005)
            T.box(f"{name}_tuer_hr_rahmen_h", (0.07, 0.06, 0.73), lack, loc=(-0.04, -0.97, 1.33), parent=tuer_r,
                  line=0.005)
            T.box(f"{name}_tuer_hr_fuge", (0.1, 0.02, 0.5), dunkel, loc=(0.005, -0.005, 0.68), parent=tuer_r, line=0)
            T.box(f"{name}_tuer_hr_heber", (0.04, 0.08, 0.04), chrom, loc=(-0.1, -0.45, 0.92), parent=tuer_r,
                  line=0.002)
            T.box(f"{name}_tuer_hr_mulde", (0.02, 0.24, 0.1), dunkel, loc=(-0.098, -0.2, 0.95), parent=tuer_r,
                  line=0.002, bevel=0.01)
            T.box(f"{name}_tuer_hr_innengriff", (0.045, 0.18, 0.045), chrom, loc=(-0.118, -0.2, 0.95), parent=tuer_r,
                  line=0.003, bevel=0.01)
            T.box(f"{name}_griff_{sx}_v", (0.1, 0.14, 0.03), chrom, loc=(sx * 0.92, 0.35, 0.86), parent=root,
                  line=0.003)
            T.box(f"{name}_spiegel_{sx}", (0.16, 0.07, 0.1), lack, loc=(sx * 0.98, 0.98, 1.0), parent=root, line=0.004,
                  bevel=0.02)
            continue
        if sx == -1 and tuer_hl_offen:
            T.box(f"{name}_tuer_{sx}", (0.09, 1.1, 0.62), lack, loc=(sx * 0.87, 0.45, 0.66), parent=root, line=line,
                  bevel=0.03)
            # Hintertür links offen: Scharnier an ihrer Vorderkante, nach außen gedreht
            scharnier = T.empty(f"{name}_tuer_hl", (sx * 0.87, -0.10, 0.0), root, rot=(0, 0, -70))
            T.box(f"{name}_tuer_hl_blech", (0.09, 1.0, 0.62), lack, loc=(0, -0.5, 0.66), parent=scharnier, line=line,
                  bevel=0.03)
            T.box(f"{name}_tuer_hl_innen", (0.05, 0.95, 0.45), innenm, loc=(0.06, -0.5, 0.75), parent=scharnier,
                  line=0.004)
            T.box(f"{name}_tuer_hl_griff", (0.1, 0.14, 0.03), chrom, loc=(-0.05, -0.38, 0.86), parent=scharnier,
                  line=0.003)
            T.box(f"{name}_tuer_hl_rahmen", (0.07, 0.95, 0.06), lack, loc=(0, -0.48, 1.70), parent=scharnier,
                  line=0.005)
            T.box(f"{name}_tuer_hl_rahmen_h", (0.07, 0.06, 0.73), lack, loc=(0, -0.97, 1.33), parent=scharnier,
                  line=0.005)
        else:
            T.box(f"{name}_tuer_{sx}", (0.09, 2.1, 0.62), lack, loc=(sx * 0.87, -0.05, 0.66), parent=root, line=line,
                  bevel=0.03)
            T.box(f"{name}_tuerlinie_{sx}", (0.1, 0.02, 0.5), dunkel, loc=(sx * 0.875, -0.05, 0.68), parent=root,
                  line=0)
            T.box(f"{name}_griff_{sx}_h", (0.1, 0.14, 0.03), chrom, loc=(sx * 0.92, -0.45, 0.86), parent=root,
                  line=0.003)
        T.box(f"{name}_griff_{sx}_v", (0.1, 0.14, 0.03), chrom, loc=(sx * 0.92, 0.35, 0.86), parent=root, line=0.003)
        T.box(f"{name}_spiegel_{sx}", (0.16, 0.07, 0.1), lack, loc=(sx * 0.98, 0.98, 1.0), parent=root, line=0.004,
              bevel=0.02)
    T.box(f"{name}_haube", (1.8, 1.2, 0.36), lack, loc=(0, 1.62, 0.72), parent=root, line=line, bevel=0.1)
    T.box(f"{name}_koffer", (1.8, 1.1, 0.46), lack, loc=(0, -1.62, 0.77), parent=root, line=line, bevel=0.1)
    T.box(f"{name}_stoss_v", (1.84, 0.16, 0.22), dunkel, loc=(0, 2.24, 0.5), parent=root, line=line, bevel=0.05)
    T.box(f"{name}_stoss_h", (1.84, 0.16, 0.22), dunkel, loc=(0, -2.2, 0.5), parent=root, line=line, bevel=0.05)
    for sx in (-1, 1):
        T.box(f"{name}_licht_v_{sx}", (0.36, 0.05, 0.12), T.mat("Scheinwerfer", "#fff6c9"), loc=(sx * 0.6, 2.23, 0.78),
              parent=root, line=0.004, bevel=0.02)
        T.box(f"{name}_licht_h_{sx}", (0.34, 0.05, 0.12), T.mat("Ruecklicht", "#d8262e"), loc=(sx * 0.62, -2.18, 0.86),
              parent=root, line=0.004, bevel=0.02)
    T.plane(f"{name}_kennzeichen_v", (0.5, 0.12), T.mat("Kennzeichen", "#ffffff", tex=tex("kennzeichen.png")),
            loc=(0, 2.33, 0.52), rot=(90, 0, 180), parent=root)
    T.plane(f"{name}_kennzeichen_h", (0.5, 0.12), T.mat("Kennzeichen", "#ffffff", tex=tex("kennzeichen.png")),
            loc=(0, -2.29, 0.6), rot=(90, 0, 0), parent=root)
    # Dach und Säulen: hoher Fahrgastraum (Toon-Figuren haben große Köpfe), Frontscheibe nach hinten geneigt
    T.box(f"{name}_dach", (1.62, 1.75, 0.07), lack, loc=(0, -0.125, DACH_Z), parent=root, line=line, bevel=0.03)
    for sx in (-1, 1):
        o = T.box(f"{name}_saeule_a_{sx}", (0.07, 0.09, 0.9), lack, loc=(sx * 0.82, 0.90, 1.32), parent=root, line=0.005)
        o.rotation_euler[0] = math.radians(26.6)
        T.box(f"{name}_saeule_b_{sx}", (0.07, 0.1, 0.76), lack, loc=(sx * 0.82, -0.10, 1.345), parent=root, line=0.005)
        o = T.box(f"{name}_saeule_c_{sx}", (0.07, 0.14, 0.78), lack, loc=(sx * 0.82, -1.10, 1.36), parent=root,
                  line=0.005)
        o.rotation_euler[0] = math.radians(-22.6)
    # Räder
    for sx in (-1, 1):
        for sy in (-1, 1):
            T.cylinder(f"{name}_rad_{sx}_{sy}", 0.34, 0.24, T.mat("Reifen", "#18181b"), loc=(sx * 0.82, sy * 1.36, 0.34),
                       parent=root, axis="X", line=line, segs=28)
            T.cylinder(f"{name}_felge_{sx}_{sy}", 0.2, 0.26, chrom, loc=(sx * 0.82, sy * 1.36, 0.34), parent=root,
                       axis="X", line=0.003, segs=20)
    # Scheibe hinten rechts als eigene Gruppe (fährt in Teil 2 am Ende von selbst herunter)
    fenster = T.empty(f"{name}_fenster_hr", (0.83, -0.57, 0.0), root) if fenster_hr else None

    def scheibe_eltern(sx, k, x, y):
        """(Eltern, lokale x, lokale y) für Teile einer Seitenscheibe: Wurzel, offene Tür oder Fenstergruppe."""
        if sx == -1 and k == 1 and scharnier is not None:
            return scharnier, x + 0.87, y + 0.10
        if sx == 1 and k == 1 and fenster is not None:
            return fenster, x - 0.83, y + 0.57
        if sx == 1 and k == 1 and tuer_r is not None:
            return tuer_r, x - 0.87, y + 0.10
        return root, x, y

    glasobj = []
    if glas:
        for sx in (-1, 1):
            for k, (y, w) in enumerate(((0.45, 0.95), (-0.57, 0.86))):
                par, lx, ly = scheibe_eltern(sx, k, sx * 0.83, y)
                o = T.box(f"{name}_glas_seite_{sx}_{k}", (0.02, w, 0.7), glasm, loc=(lx, ly, 1.33), parent=par, line=0)
                glasobj.append(o)
        # Comic-Glanzstreifen auf den Seitenscheiben (innen und außen): zeigt, dass die Fenster zu sind
        glanz = T.mat("Glanz", "#e9f3ff")
        for sx in (-1, 1):
            for k, y in enumerate((0.45, -0.57)):
                for seite, xx in (("i", 0.812), ("a", 0.848)):
                    for j, (dy, b, h) in enumerate(((-0.12, 0.034, 0.52), (0.06, 0.016, 0.4))):
                        par, lx, ly = scheibe_eltern(sx, k, sx * xx, y + dy)
                        o = T.box(f"{name}_glanz_{sx}_{k}_{seite}_{j}", (0.006, b, h), glanz,
                                  loc=(lx, ly, 1.34), parent=par, line=0)
                        o.rotation_euler[0] = math.radians(-35)
        if fenster is not None:   # sichtbare Oberkante der Scheibe (wandert beim Öffnen mit nach unten)
            T.box(f"{name}_fenster_hr_kante", (0.03, 0.84, 0.022), T.mat("Glaskante", "#cfe0ee"), loc=(0, 0, 1.675),
                  parent=fenster, line=0)
        o = T.box(f"{name}_glas_front", (1.58, 0.02, 0.88), glasm, loc=(0, 0.9, 1.32), parent=root, line=0)
        o.rotation_euler[0] = math.radians(26.6)
        glasobj.append(o)
        o = T.box(f"{name}_glas_heck", (1.58, 0.02, 0.76), glasm, loc=(0, -1.1, 1.36), parent=root, line=0)
        o.rotation_euler[0] = math.radians(-22.6)
        glasobj.append(o)
    halter = None
    if innen:
        # Sitze vorn
        for sx in (-1, 1):
            T.box(f"{name}_sitz_v_{sx}", (0.5, 0.52, 0.12), sitz, loc=(sx * 0.4, 0.28, 0.5), parent=root, line=0.005,
                  bevel=0.03)
            o = T.box(f"{name}_lehne_v_{sx}", (0.5, 0.12, 0.55), sitz, loc=(sx * 0.4, 0.0, 0.82), parent=root,
                      line=0.005, bevel=0.04)
            o.rotation_euler[0] = math.radians(-10)
            T.box(f"{name}_kopfst_{sx}", (0.24, 0.09, 0.15), sitz, loc=(sx * 0.4, -0.06, 1.2), parent=root, line=0.004,
                  bevel=0.03)
        T.box(f"{name}_himmel", (1.52, 1.62, 0.03), T.mat("AutoHimmel", "#cfcbc2"), loc=(0, -0.125, DACH_Z - 0.05), parent=root,
              line=0.004)
        # Rückbank
        T.box(f"{name}_bank", (1.5, 0.55, 0.14), sitz, loc=(0, -0.62, 0.46), parent=root, line=0.005, bevel=0.03)
        o = T.box(f"{name}_banklehne", (1.5, 0.12, 0.62), sitz, loc=(0, -0.92, 0.82), parent=root, line=0.005, bevel=0.04)
        o.rotation_euler[0] = math.radians(10)
        # Armaturen, Lenkrad, Mittelkonsole, Innenspiegel
        T.box(f"{name}_armatur", (1.62, 0.45, 0.32), innenm, loc=(0, 0.98, 0.95), parent=root, line=0.006, bevel=0.06)
        T.box(f"{name}_konsole", (0.25, 0.9, 0.3), innenm, loc=(0, 0.35, 0.55), parent=root, line=0.005, bevel=0.04)
        lenk = T.torus(f"{name}_lenkrad", 0.17, 0.022, dunkel, loc=(-0.4, 0.66, 1.0), parent=root, line=0.003,
                       axis="Y")
        lenk.rotation_euler[0] = math.radians(-25)
        T.box(f"{name}_innenspiegel", (0.24, 0.03, 0.07), dunkel, loc=(0, 0.66, 1.58), parent=root, line=0.003,
              bevel=0.01)
        for sx in (-1, 1):
            if sx == 1 and tuer_r is not None:       # hinterer Teil der Verkleidung sitzt an der beweglichen Tür
                T.box(f"{name}_innentuer_{sx}", (0.06, 1.05, 0.45), innenm, loc=(sx * 0.8, 0.42, 0.75), parent=root,
                      line=0.004)
                continue
            if sx == -1 and scharnier is not None:   # hinterer Teil der Verkleidung sitzt an der offenen Tür
                T.box(f"{name}_innentuer_{sx}", (0.06, 1.05, 0.45), innenm, loc=(sx * 0.8, 0.42, 0.75), parent=root,
                      line=0.004)
                continue
            T.box(f"{name}_innentuer_{sx}", (0.06, 2.0, 0.45), innenm, loc=(sx * 0.8, -0.05, 0.75), parent=root,
                  line=0.004)
            T.box(f"{name}_fensterheber_{sx}", (0.04, 0.08, 0.04), chrom, loc=(sx * 0.77, -0.55, 0.92), parent=root,
                  line=0.002)
            T.box(f"{name}_griffmulde_{sx}", (0.02, 0.24, 0.1), dunkel, loc=(sx * 0.772, -0.3, 0.95), parent=root,
                  line=0.002, bevel=0.01)
            T.box(f"{name}_innengriff_{sx}", (0.045, 0.18, 0.045), chrom, loc=(sx * 0.752, -0.3, 0.95), parent=root,
                  line=0.003, bevel=0.01)
        # Handyhalter mit Fahrer-Handy (Bildschirm wird je Einstellung gesetzt)
        halter = T.empty(f"{name}_handyhalter", HANDYHALTER, root, rot=(70, 0, 0))
        T.box(f"{name}_fahrerhandy", (0.075, 0.15, 0.01), dunkel, parent=halter, line=0.003, bevel=0.005)
        T.plane(f"{name}_fahrerhandy_bild", (0.068, 0.142), T.mat("Fahrerhandy_bild", "#06080c", tex=tex("anruf_aus.png")),
                loc=(0, 0, 0.0055), rot=(0, 0, 0), parent=halter)
    if lichter:   # Lichthupe: vierstrahlige Blitze vor den Scheinwerfern, Größe 0 = aus
        flare = T.mat("Flare", "#fffbe0")
        for sx in (-1, 1):
            fl = T.empty(f"{name}_flare_{sx}", (sx * 0.6, 2.34, 0.78), root)
            for j, (w, ang) in enumerate(((1.1, 0), (1.1, 90), (0.5, 45), (0.5, -45))):
                o = T.box(f"{name}_flare_{sx}_{j}", (w, 0.012, 0.06 if w > 1 else 0.04), flare, parent=fl, line=0)
                o.rotation_euler[1] = math.radians(ang)
            fl.scale = (0.001, 0.001, 0.001)
    return root, glasobj, halter


def haus(name, x, y, breite, tiefe, hoehe, farbe, dach, seite):
    root = T.empty(name, (x, y, 0))
    T.box(f"{name}_wand", (tiefe, breite, hoehe), T.mat(f"Fassade_{farbe}", farbe), loc=(0, 0, hoehe / 2), parent=root,
          line=0.03)
    T.box(f"{name}_dach", (tiefe + 0.6, breite + 0.6, 0.5), T.mat(f"Dach_{dach}", dach), loc=(0, 0, hoehe + 0.25),
          parent=root, line=0.03)
    fen = T.mat("HausFenster", "#9cc3de")
    rahmen = T.mat("HausRahmen", "#f4f4f0")
    etagen = max(1, int(hoehe / 3.0))
    for e in range(etagen):
        for k in range(max(1, int(breite / 3.0))):
            yy = -breite / 2 + 1.5 + k * 3.0
            if yy > breite / 2 - 1.0:
                continue
            T.box(f"{name}_fenster_{e}_{k}", (0.1, 1.3, 1.4), rahmen, loc=(-seite * (tiefe / 2 + 0.03), yy, 1.6 + e * 3.0),
                  parent=root, line=0.01)
            T.box(f"{name}_glas_{e}_{k}", (0.1, 1.1, 1.2), fen, loc=(-seite * (tiefe / 2 + 0.06), yy, 1.6 + e * 3.0),
                  parent=root, line=0)


def baum(name, x, y, s=1.0):
    T.cylinder(f"{name}_stamm", 0.18 * s, 2.6 * s, T.mat("Stamm", "#6b4a32"), loc=(x, y, 1.3 * s), line=0.015)
    T.ellipsoid(f"{name}_krone", (2.6 * s, 2.6 * s, 2.9 * s),
                T.mat("Krone", ("#4f8a3e", "#5c9a47", "#467d37")[int(_hash(name, 1) * 3) % 3]),
                loc=(x, y, 3.6 * s), line=0.03, segs=16, rings=10)


def hof():
    """Hinterhof der Schule im Regen. Gibt (auto_wurzel, glas, halter) zurück."""
    asph = T.mat("HofAsphalt", "#6d7178")
    T.box("hof_boden", (60, 60, 0.2), asph, loc=(0, 20, -0.1), line=0)
    pfuetze = T.mat("Pfuetze", "#525861")
    for k in range(9):
        o = T.ellipsoid(f"pfuetze_{k}", (1.6 + _hash("p", k) * 2, 0.9 + _hash("p", k + 3), 0.01), pfuetze,
                        loc=(-8 + _hash("p", k + 5) * 16, 3 + _hash("p", k + 7) * 14, 0.006), line=0, segs=20, rings=4)
    # Schul-Rückwand mit Kellertür (Treppenschacht) und Fenstern
    wand = T.mat("Rueckwand", "#d9c7a8")
    T.box("rueckwand", (40, 0.4, 10), wand, loc=(0, -0.2, 5), line=0.02)
    T.box("tuer_rahmen", (1.3, 0.1, 2.3), T.mat("TuerRahmen", "#5d6672"), loc=(0, 0.02, 1.15), line=0.01)
    T.box("tuer_blatt", (1.05, 0.08, 2.1), T.mat("Kellertuer", "#7f8c99"), loc=(-0.45, 0.45, 1.05), line=0.01)
    T.plane("hof_notausgang", (0.5, 0.18), T.mat("HofNotausgang", "#16964f", tex=tex("notausgang.png")),
            loc=(0, 0.06, 2.55), rot=(90, 0, 180))
    fen = T.mat("RueckFenster", "#8fb3cc")
    for k in range(10):
        for e in range(2):
            x = -16 + k * 3.6
            if abs(x) < 2:
                continue
            T.box(f"rueck_fenster_{k}_{e}", (1.8, 0.1, 1.3), fen, loc=(x, 0.02, 3.6 + e * 3.4), line=0.012)
    # Müllcontainer, Fahrradständer, Zaun mit Tor
    gruen = T.mat("Container", "#3c7d4a")
    for k, x in enumerate((-6.5, -4.2)):
        T.box(f"container_{k}", (2.0, 1.3, 1.3), gruen, loc=(x, 2.5, 0.75), line=0.012, bevel=0.04)
        T.box(f"container_deckel_{k}", (2.05, 1.4, 0.08), T.mat("Deckel", "#2f6a3c"), loc=(x, 2.5, 1.44), line=0.008)
        for sx in (-1, 1):
            T.cylinder(f"container_rad_{k}_{sx}", 0.1, 0.08, T.mat("Reifen", "#18181b"), loc=(x + sx * 0.8, 2.0, 0.1),
                       axis="X", line=0.004)
    metall = T.mat("HofMetall", "#8a9099")
    for k in range(6):
        T.torus(f"radbuegel_{k}", 0.38, 0.03, metall, loc=(6 + k * 0.8, 3.0, 0.38), line=0.004, axis="X")
    for k in range(25):
        x = -12 + k * 1.2
        if 1.0 < x < 6.0:
            continue  # Tor
        T.cylinder(f"zaun_pfosten_{k}", 0.04, 2.0, metall, loc=(x, 18.5, 1.0), line=0.004, segs=8)
    for z in (0.35, 0.95, 1.55, 2.0):  # Spanndrähte statt Gittertextur (Workbench kann keine Transparenz)
        T.box(f"zaun_draht_l_{z}", (11.0, 0.03, 0.03), metall, loc=(-6.5, 18.5, z), line=0.002)
        T.box(f"zaun_draht_r_{z}", (6.0, 0.03, 0.03), metall, loc=(9.0, 18.5, z), line=0.002)
    # Turnhalle rechts hinten (Regel 6: „hinter der Turnhalle“)
    T.box("turnhalle", (14, 22, 7.5), T.mat("Turnhalle", "#c7b08f"), loc=(19, 26, 3.75), line=0.04)
    T.box("turnhalle_dach", (14.6, 22.6, 0.6), T.mat("TurnhalleDach", "#6e4b3c"), loc=(19, 26, 7.8), line=0.03)
    T.plane("turnhalle_schild", (5.0, 1.0), T.mat("Turnhalleschild", "#ffffff", tex=tex("schild_turnhalle.png")),
            loc=(11.95, 22.0, 5.8), rot=(90, 0, -90))
    for k in range(5):
        T.box(f"turnhalle_fenster_{k}", (0.1, 2.4, 1.0), fen, loc=(11.95, 17 + k * 4.0, 5.0), line=0.015)
    # Straße hinter dem Zaun, Häuser, Bäume
    T.box("hof_strasse", (60, 8, 0.05), T.mat("StrasseAsphalt", "#55595f"), loc=(0, 23, 0.02), line=0)
    for k in range(6):
        haus(f"hofhaus_{k}", -24 + k * 9.5, 33, 8, 7, 9 + 3 * _hash("hh", k),
             ("#e3cfae", "#c9d6e3", "#e6b8a2", "#d8d0c4")[k % 4], ("#7a4a3a", "#5a5f6b")[k % 2], seite=-1)
    for k in range(5):
        baum(f"hofbaum_{k}", -15 + k * 6.5 + 2 * _hash("hb", k), 21.0, 0.9 + 0.2 * _hash("hb", k + 9))
    r, g, h = auto("blaues_auto", loc=AUTO_HOF, rot=AUTO_HOF_ROT, innen=True, glas=True, tuer_hl_offen=True,
                   lichter=True)
    return r, g, h


def glascontainer(name, x, y, farbe):
    """Altglascontainer (Glocke) mit Einwurflöchern."""
    m = T.mat(f"Glascontainer_{farbe}", farbe)
    T.box(f"{name}_koerper", (1.35, 1.35, 1.25), m, loc=(x, y, 0.65), line=0.012, bevel=0.08)
    T.ellipsoid(f"{name}_haube", (1.35, 1.35, 0.7), m, loc=(x, y, 1.27), line=0.012, cut=lambda v: v.z < -0.01)
    loch = T.mat("Einwurf", "#1b1c1f")
    for sy in (-1, 1):
        T.cylinder(f"{name}_loch_{sy}", 0.13, 0.04, loch, loc=(x - 0.68, y + sy * 0.32, 1.12), axis="X", line=0.002,
                   segs=16)
    T.box(f"{name}_sockel", (1.2, 1.2, 0.08), T.mat("Sockel", "#3a3c40"), loc=(x, y, 0.04), line=0.006)


TOR_Y = (-2.2, -6.4)              # Teil 4: Einfahrt im linken Zaun (y von … bis)


def turnhalle_hinten():
    """Teil 3: Rückseite der Turnhalle am Abend. Wand bei y=0 (Front nach -Y), Hintereingang bei x=0 offen,
    Lampe über der Tür, Mülltonnen, Zaun, Hecken. Der Betrachter kommt von -Y."""
    T.box("th_boden", (44, 44, 0.2), T.mat("HofAsphalt", "#5d6168"), loc=(0, -12, -0.1), line=0)
    pf = T.mat("Pfuetze", "#495058")
    for k in range(8):
        T.ellipsoid(f"th_pfuetze_{k}", (1.4 + _hash("tp", k) * 2, 0.8 + _hash("tp", k + 3), 0.01), pf,
                    loc=(-7 + _hash("tp", k + 5) * 14, -2.5 - _hash("tp", k + 7) * 12, 0.006), line=0, segs=20, rings=4)
    wand = T.mat("TurnhalleHinten", "#b5a183")
    T.box("th_wand", (32, 0.6, 7.5), wand, loc=(0, 0.3, 3.75), line=0.03)
    T.box("th_dach", (32.6, 1.4, 0.6), T.mat("TurnhalleDach", "#6e4b3c"), loc=(0, 0.25, 7.8), line=0.03)
    fen = T.mat("RueckFenster", "#5f7c92")
    for k in range(7):
        T.box(f"th_fenster_{k}", (2.4, 0.1, 0.9), fen, loc=(-12 + k * 4.0, -0.02, 5.6), line=0.012)
    # Hintereingang: Rahmen, dunkle Öffnung mit schwachem Licht, offene Stahltür
    T.box("th_rahmen", (1.45, 0.12, 2.38), T.mat("TuerRahmen", "#4f5864"), loc=(0, -0.02, 1.19), line=0.01)
    T.box("th_dunkel", (1.15, 0.1, 2.16), T.mat("Innen", "#121317"), loc=(0, -0.07, 1.08), line=0)
    T.box("th_flur", (0.5, 0.05, 1.5), T.mat("FlurLicht", "#6e5d3f"), loc=(-0.15, -0.125, 1.0), line=0)
    o = T.box("th_tuer", (1.1, 0.07, 2.12), T.mat("StahlTuer", "#6f7a86"), loc=(0.382, -0.597, 1.07), line=0.01)
    o.rotation_euler[2] = math.radians(70)
    T.plane("th_notausgang", (0.5, 0.18), T.mat("HofNotausgang", "#16964f", tex=tex("notausgang.png")),
            loc=(0, -0.09, 2.5), rot=(90, 0, 180))
    # Lampe über der Tür und heller Fleck auf dem Boden
    T.box("th_lampe", (0.46, 0.22, 0.16), T.mat("LampeGehaeuse", "#2b2e33"), loc=(0, -0.13, 2.82), line=0.006)
    T.box("th_lampe_licht", (0.38, 0.05, 0.07), T.mat("LampeLicht", "#fff1b8"), loc=(0, -0.25, 2.76), line=0)
    T.ellipsoid("th_lichtfleck", (3.6, 2.6, 0.01), T.mat("Lichtfleck", "#8e8a7b"), loc=(0, -1.4, 0.009), line=0,
                segs=24, rings=4)
    # Mülltonnen, Zaun, Hecken, Bäume
    for k, (x, c) in enumerate(((-2.7, "#3f5d8a"), (-3.5, "#55595f"), (2.6, "#55595f"))):
        T.box(f"th_tonne_{k}", (0.72, 0.78, 1.12), T.mat(f"Tonne_{c}", c), loc=(x, -0.62, 0.56), line=0.01, bevel=0.03)
        T.box(f"th_deckel_{k}", (0.76, 0.84, 0.07), T.mat("Deckel", "#2d3035"), loc=(x, -0.62, 1.155), line=0.006)
    metall = T.mat("HofMetall", "#7c828b")
    for sx in (-1, 1):
        for k in range(12):
            y = -0.5 - k * 1.3
            if sx == -1 and TOR_Y[1] < y < TOR_Y[0]:   # Teil 4: Einfahrt links (das blaue Auto kommt hier herein)
                continue
            T.cylinder(f"th_pfosten_{sx}_{k}", 0.04, 1.9, metall, loc=(sx * 8.5, y, 0.95), line=0.004, segs=8)
        for z in (0.4, 1.0, 1.6):
            if sx == -1:
                for j, (a, b) in enumerate(((-0.5, TOR_Y[0]), (TOR_Y[1], -15.0))):
                    T.box(f"th_draht_{sx}_{z}_{j}", (0.03, abs(b - a), 0.03), metall, loc=(sx * 8.5, (a + b) / 2, z),
                          line=0.002)
            else:
                T.box(f"th_draht_{sx}_{z}", (0.03, 15.0, 0.03), metall, loc=(sx * 8.5, -7.5, z), line=0.002)
        for k in range(6):
            y = -1.5 - k * 2.4
            if sx == -1 and TOR_Y[1] - 1.0 < y < TOR_Y[0] + 1.0:
                continue
            T.ellipsoid(f"th_hecke_{sx}_{k}", (1.6, 1.4, 1.5), T.mat("Hecke", "#3f6a3a"),
                        loc=(sx * (9.4 + _hash("hk", k)), y, 0.7), line=0.02, segs=14, rings=8)
        baum(f"th_baum_{sx}", sx * 11.5, -9.0 if sx == -1 else -6.0, 1.1)
    T.box("th_zufahrt", (14, 3.6, 0.03), T.mat("StrasseAsphalt", "#55595f"), loc=(-15.5, sum(TOR_Y) / 2, 0.005), line=0)


def turnhalle_innen(teil5=False):
    """Teil 4 (neu): dunkle Turnhalle von innen. Wand mit dem Hintereingang bei y=0 (Innenseite y=0.6, Tür bei x=0),
    Halle bis y≈20.6, Breite x −14..14. Geräteraum rechts hinter einer Öffnung (x 14..20, y 9.5..13.5) mit halb offenem
    Rolltor, Weichbodenmatte schräg an der Rückwand (Versteck). Notlicht grün über den Türen."""
    holz = T.mat("Hallenboden", "#b8915c")
    T.box("h_boden", (34, 22, 0.1), holz, loc=(3, 10.6, -0.05), line=0)
    for k, (x0, y0, w, h, c) in enumerate(((0, 10.6, 0.07, 19.6, "#e9e4d8"), (-13.6, 10.6, 0.07, 19.6, "#e9e4d8"),
                                            (13.6, 10.6, 0.07, 19.6, "#e9e4d8"), (0, 1.0, 27.2, 0.07, "#e9e4d8"),
                                            (0, 20.2, 27.2, 0.07, "#e9e4d8"), (-8, 10.6, 0.06, 19.6, "#c8403a"),
                                            (8, 10.6, 0.06, 19.6, "#c8403a"), (0, 6.0, 27.2, 0.06, "#3d63a8"),
                                            (0, 15.2, 27.2, 0.06, "#3d63a8"))):
        T.box(f"h_linie_{k}", (w, h, 0.012), T.mat(f"Linie_{c}", c), loc=(x0, y0, 0.006), line=0)
    T.torus("h_mittelkreis", 1.8, 0.035, T.mat("Linie_#e9e4d8", "#e9e4d8"), loc=(0, 10.6, 0.008), line=0, axis="Z")
    wand = T.mat("HallenWand", "#b9b2a3")
    prall = T.mat("Prallschutz", "#2f4a6e")
    # Wände (rechts mit Öffnung zum Geräteraum)
    T.box("h_wand_tuer", (28.4, 0.6, 9), wand, loc=(0, 0.3, 4.5), line=0.02)
    T.box("h_wand_hinten", (28.4, 0.6, 9), wand, loc=(0, 20.9, 4.5), line=0.02)
    T.box("h_wand_links", (0.6, 21.2, 9), wand, loc=(-14.3, 10.6, 4.5), line=0.02)
    for k, (y0, y1) in enumerate(((0.6, 9.5), (13.5, 20.6))):
        T.box(f"h_wand_rechts_{k}", (0.6, y1 - y0, 9), wand, loc=(14.3, (y0 + y1) / 2, 4.5), line=0.02)
    T.box("h_sturz", (0.6, 4.0, 6.0), wand, loc=(14.3, 11.5, 6.0), line=0.02)
    for k, (sx, sy, sz, lx, ly) in enumerate(((28.0, 0.08, 2.0, 0, 0.64), (28.0, 0.08, 2.0, 0, 20.56),
                                              (0.08, 20.0, 2.0, -13.96, 10.6))):
        T.box(f"h_prall_{k}", (sx, sy, sz), prall, loc=(lx, ly, 1.0), line=0.01)
    for k, (y0, y1) in enumerate(((0.6, 9.5), (13.5, 20.6))):
        T.box(f"h_prall_r_{k}", (0.08, y1 - y0, 2.0), prall, loc=(13.96, (y0 + y1) / 2, 1.0), line=0.01)
    fen = T.mat("HallenFenster", "#1f2b3f")
    for sx in (-1, 1):
        for k in range(5):
            T.box(f"h_fenster_{sx}_{k}", (0.1, 2.6, 1.4), fen, loc=(sx * 13.95, 2.6 + k * 4.0, 6.8), line=0.012)
    for k in range(6):   # Dachbinder
        T.box(f"h_binder_{k}", (28.4, 0.25, 0.5), T.mat("Binder", "#4a4f57"), loc=(0, 1.5 + k * 3.6, 8.6), line=0.01)
    # Hintereingang von innen (zu), Notausgang-Schilder, Notleuchten
    T.box("h_tuerrahmen", (1.45, 0.12, 2.38), T.mat("TuerRahmen", "#4f5864"), loc=(0, 0.66, 1.19), line=0.01)
    T.box("h_tuer", (1.12, 0.08, 2.12), T.mat("StahlTuer", "#6f7a86"), loc=(0, 0.7, 1.07), line=0.01)
    T.box("h_tuergriff", (0.18, 0.06, 0.04), T.mat("AutoChrom", "#c9ced6"), loc=(0.38, 0.77, 1.05), line=0.003)
    for k, (x, y, rz) in enumerate(((0, 0.66, 0), (13.9, 4.0, 90), (-13.9, 16.0, -90))):
        T.plane(f"h_notausgang_{k}", (0.6, 0.22), T.mat("HofNotausgang", "#16964f", tex=tex("notausgang.png")),
                loc=(x, y + (0.02 if k == 0 else 0), 2.62), rot=(90, 0, 180 + rz))
    notlicht = T.mat("Notlicht", "#e8fff0")
    for k, (x, y) in enumerate(((-7, 0.66), (7, 0.66), (-7, 20.54), (7, 20.54))):
        T.box(f"h_notlicht_{k}", (0.5, 0.06, 0.12), notlicht, loc=(x, y, 4.2), line=0.004)
    # Basketballkörbe an den Stirnseiten (links/rechts)
    for sx in (-1, 1):
        T.box(f"h_brett_{sx}", (0.06, 1.8, 1.05), T.mat("Brett", "#f2f2ee"), loc=(sx * 13.2, 10.6, 3.4), line=0.01)
        T.box(f"h_brett_q_{sx}", (0.07, 0.6, 0.45), T.mat("BrettQ", "#c8403a"), loc=(sx * 13.17, 10.6, 3.25), line=0.004)
        T.torus(f"h_korb_{sx}", 0.23, 0.02, T.mat("Korb", "#e2702a"), loc=(sx * 12.85, 10.6, 3.05), line=0.003, axis="Z")
        T.box(f"h_arm_{sx}", (0.9, 0.08, 0.08), T.mat("Binder", "#4a4f57"), loc=(sx * 13.65, 10.6, 3.6), line=0.004)
    # Sprossenwand an der hinteren Wand
    hz = T.mat("Sprossen", "#c89b5f")
    for k in range(9):
        x = -12 + k * 1.0
        T.box(f"h_spross_pfosten_{k}", (0.08, 0.08, 2.7), hz, loc=(x, 20.45, 1.35), line=0.004)
    for j in range(16):
        T.cylinder(f"h_sprosse_{j}", 0.025, 8.0, hz, loc=(-8.0, 20.42, 0.2 + j * 0.16), axis="X", line=0.002, segs=8)
    # Kletterseile
    seil = T.mat("Seil", "#cdb88d")
    for k in range(4):
        T.cylinder(f"h_seil_{k}", 0.025, 7.4, seil, loc=(-3 + k * 1.2, 14.0, 4.9), line=0.002, segs=8)
    # Langbänke (eine an der Tür als Barrikade)
    bank = T.mat("Bank", "#a77c48")
    for k, (x, y, rz) in enumerate(((-9, 3.0, 0), (9, 18.5, 0), (0.0, 1.25, 0))):
        o = T.box(f"h_bank_{k}", (3.5, 0.24, 0.06), bank, loc=(x, y, 0.32), line=0.006)
        o.rotation_euler[2] = math.radians(rz)
        for sx in (-1, 1):
            T.box(f"h_bankfuss_{k}_{sx}", (0.05, 0.3, 0.29), bank, loc=(x + sx * 1.5, y, 0.145), line=0.004)
    # Geräteraum (x 14.6..20, y 8..15), niedrige Decke, halb offenes Rolltor
    gr = T.mat("GeraeteWand", "#8f897d")
    T.box("g_wand_hinten", (0.4, 7.4, 3.4), gr, loc=(20.2, 11.5, 1.7), line=0.015)
    for k, y in enumerate((7.8, 15.2)):
        if teil5 and k == 0:   # Teil 5: Notausgang in der linken Seitenwand (x 18.6..19.6), dahinter helles Treppenhaus
            for j, (sx, sz, cx, cz) in enumerate(((4.0, 3.4, 16.6, 1.7), (0.6, 3.4, 19.9, 1.7), (1.0, 1.25, 19.1, 2.775))):
                T.box(f"g_wand_0_{j}", (sx, 0.4, sz), gr, loc=(cx, y, cz), line=0.015)
            rahmen = T.mat("NotRahmen", "#3f6b55")
            for j, (sx, sz, cx, cz) in enumerate(((0.08, 2.2, 18.56, 1.1), (0.08, 2.2, 19.64, 1.1),
                                                  (1.16, 0.08, 19.1, 2.19))):
                T.box(f"g_notrahmen_{j}", (sx, 0.46, sz), rahmen, loc=(cx, y, cz), line=0.006)
            T.box("g_draussen", (2.4, 0.1, 3.0), T.mat("Treppenhauslicht", "#f2fbf4"), loc=(19.1, 6.9, 1.5), line=0)
            T.box("g_draussen_boden", (2.4, 1.0, 0.1), T.mat("Treppenhausboden", "#c9d1cc"), loc=(19.1, 7.3, -0.05),
                  line=0)
            T.plane("g_notausgang_schild", (0.62, 0.23), T.mat("HofNotausgang", "#16964f", tex=tex("notausgang.png")),
                    loc=(19.1, 8.02, 2.5), rot=(90, 0, 180))
            T.box("g_notlicht_tuer", (0.5, 0.06, 0.12), T.mat("Notlicht", "#e8fff0"), loc=(19.1, 8.03, 2.78), line=0.004)
            continue
        T.box(f"g_wand_{k}", (5.6, 0.4, 3.4), gr, loc=(17.4, y, 1.7), line=0.015)
    T.box("g_decke", (6.0, 7.8, 0.2), T.mat("GeraeteDecke", "#5c5a55"), loc=(17.4, 11.5, 3.45), line=0.01)
    T.box("g_rolltor_rolle", (0.5, 4.2, 0.5), T.mat("Rolltor", "#6c737d"), loc=(14.1, 11.5, 2.95), line=0.008)
    for k in range(5):
        T.box(f"g_lamelle_{k}", (0.06, 4.0, 0.16), T.mat("Rolltor", "#6c737d"), loc=(14.05, 11.5, 2.62 - k * 0.17),
              line=0.004)
    matte = T.mat("Weichboden", "#2d4f9e")
    T.box("g_matte_liegend", (3.0, 2.1, 0.45), matte, loc=(17.0, 9.4, 0.225), line=0.012, bevel=0.05)
    T.box("g_matte_liegend2", (3.0, 2.1, 0.45), matte, loc=(17.0, 9.4, 0.675), line=0.012, bevel=0.05)
    if not teil5:      # Teil 5: die schräge Matte ist beweglich (geraete_beweglich, nach dem Verschmelzen gebaut)
        o = T.box("g_matte_schraeg", (0.45, 2.3, 2.9), matte, loc=(19.15, 12.4, 1.32), line=0.012, bevel=0.05)
        o.rotation_euler[1] = math.radians(24)           # oben an der Rückwand, unten 1,4 m davor: Versteck dahinter
    for k in range(4):
        T.box(f"g_kleinmatte_{k}", (2.0, 1.0, 0.08), T.mat("Kleinmatte", "#3c6fb6"), loc=(15.6, 14.2, 0.04 + k * 0.08),
              line=0.004)
    T.box("g_ballwagen", (1.0, 0.7, 0.6), T.mat("Ballwagen", "#3d4148"), loc=(15.6, 8.7, 0.45), line=0.006)
    for k in range(6):
        T.ellipsoid(f"g_ball_{k}", (0.24, 0.24, 0.24), T.mat("Ball" + str(k % 2), ("#e2702a", "#e9e4d8")[k % 2]),
                    loc=(15.3 + (k % 3) * 0.3, 8.55 + (k // 3) * 0.3, 0.86), line=0.004, segs=12, rings=8)
    for k in range(4):   # Kasten
        T.box(f"g_kasten_{k}", (1.4 - k * 0.04, 0.9, 0.24), T.mat("Kasten", "#b8895a"), loc=(15.8, 12.3, 0.12 + k * 0.24),
              line=0.006)
    T.box("g_kasten_deckel", (1.3, 0.86, 0.1), T.mat("KastenLeder", "#7b4a2c"), loc=(15.8, 12.3, 1.01), line=0.005)



MATTE_ANGEL = (18.56, 12.4, 0.0)      # untere Kante der schrägen Matte (Drehachse parallel zu Y)
NOTTUER_ANGEL = (18.62, 7.98, 0.0)    # Scharnier der Notausgangstür (öffnet in den Geräteraum hinein? nein: nach außen)


def geraete_beweglich():
    """Teil 5: schräge Weichbodenmatte und Notausgangstür als eigene, drehbare Objekte (nach flatten_static bauen).
    Matte: Drehpunkt an der unteren Kante, rotation_euler[1] = 24° (lehnt) … −80° (umgerissen, liegt fast flach).
    Tür: Drehpunkt am Scharnier links, rotation_euler[2] = 0 (zu) … 100° (aufgestoßen, nach außen)."""
    matte = T.mat("Weichboden", "#2d4f9e")
    piv = T.empty("matte_angel", MATTE_ANGEL)
    T.box("matte_beweglich", (0.45, 2.3, 2.9), matte, loc=(0.0, 0.0, 1.45), parent=piv, line=0.012, bevel=0.05)
    piv.rotation_euler[1] = math.radians(24)
    tuer = T.empty("nottuer_angel", NOTTUER_ANGEL)
    T.box("nottuer_blatt", (0.96, 0.06, 2.1), T.mat("NotTuer", "#cfd6d2"), loc=(0.48, -0.03, 1.05), parent=tuer,
          line=0.008)
    T.box("nottuer_stange", (0.8, 0.06, 0.06), T.mat("AutoChrom", "#c9ced6"), loc=(0.5, 0.04, 1.0), parent=tuer,
          line=0.003)
    T.box("nottuer_fenster", (0.3, 0.07, 0.5), T.mat("NotTuerGlas", "#e9f6ff"), loc=(0.48, -0.03, 1.55), parent=tuer,
          line=0.004)
    return piv, tuer


def strasse(laenge=280.0):
    """Gerade Straße entlang +Y bis zur Ampel. Gibt die Ampel-Lichter zurück (rot/gelb/grün)."""
    T.box("str_asphalt", (9, laenge, 0.1), T.mat("StrasseAsphalt", "#55595f"), loc=(0, laenge / 2 - 10, -0.05), line=0)
    weiss = T.mat("Markierung", "#f2f2ee")
    for k in range(int(laenge / 6)):
        T.box(f"str_strich_{k}", (0.15, 3.0, 0.01), weiss, loc=(0, -8 + k * 6, 0.006), line=0)
    for sx in (-1, 1):
        T.box(f"str_gehweg_{sx}", (3.0, laenge, 0.2), T.mat("Gehweg", "#a7a39b"), loc=(sx * 6.0, laenge / 2 - 10, 0.1),
              line=0)
        T.box(f"str_bordstein_{sx}", (0.2, laenge, 0.22), T.mat("Bordstein", "#c9c5bd"), loc=(sx * 4.5, laenge / 2 - 10, 0.11),
              line=0.01)
    T.box("str_wiese", (80, laenge, 0.05), T.mat("Rasen", "#7fae5d"), loc=(0, laenge / 2 - 10, -0.12), line=0)
    farben = ("#e3cfae", "#c9d6e3", "#e6b8a2", "#d8d0c4", "#cfe0c3", "#e9d8a6")
    dach = ("#7a4a3a", "#5a5f6b", "#8a5a44")
    for sx in (-1, 1):
        y = -6.0
        k = 0
        while y < laenge - 15:
            b = 7 + 4 * _hash(f"h{sx}", k)
            haus(f"str_haus_{sx}_{k}", sx * (11.5 + 2 * _hash(f"hx{sx}", k)), y + b / 2, b, 7,
                 6 + 6 * _hash(f"hz{sx}", k), farben[(k + (sx > 0)) % len(farben)], dach[k % 3], seite=sx)
            y += b + 1.5 + 3 * _hash(f"hg{sx}", k)
            k += 1
        for j in range(int(laenge / 11)):
            baum(f"str_baum_{sx}_{j}", sx * 7.6, -4 + j * 11 + 3 * _hash(f"b{sx}", j), 0.8 + 0.3 * _hash(f"bs{sx}", j))
        for j in range(int(laenge / 25)):
            T.cylinder(f"laterne_{sx}_{j}", 0.07, 5.0, T.mat("Laterne", "#3e434b"), loc=(sx * 5.2, 4 + j * 25, 2.5),
                       line=0.008, segs=10)
            T.box(f"laternenkopf_{sx}_{j}", (0.8, 0.3, 0.14), T.mat("Laterne", "#3e434b"), loc=(sx * 4.9, 4 + j * 25, 5.0),
                  line=0.006)
    # geparkte Autos am Rand (ohne Innenraum)
    for k, (yy, c) in enumerate(((24, "#c0392b"), (67, "#ecf0f1"), (121, "#2d3436"), (178, "#f1c40f"), (222, "#8e44ad"))):
        auto(f"geparkt_{k}", farbe=c, loc=(3.4, yy, 0), rot=0, innen=False, glas=True, line=0.01)
    # Teil 3: Altglascontainer am Gehweg hinter der Ampel (Versteck), Auto hinter dem blauen (hupt)
    for k, (dy, c) in enumerate(((5.6, "#3f7a46"), (7.2, "#e4e4dc"), (8.8, "#7a4a2a"))):
        glascontainer(f"altglas_{k}", 6.35, AMPEL_Y + dy, c)
    auto("hinten", farbe="#d9d4c7", loc=(SPUR_X, STOP_Y - 6.2, 0), rot=0, innen=False, glas=True, line=0.01)
    # wartendes Auto an der Haltelinie (Bremslichter an); das blaue Auto hält dahinter
    auto("wartend", farbe="#b8423a", loc=(SPUR_X, AMPEL_Y - 5.6, 0), rot=0, innen=False, glas=True, line=0.01)
    # Ampel rechts vor der Haltelinie
    T.box("haltelinie", (4.2, 0.4, 0.012), weiss, loc=(SPUR_X, AMPEL_Y - 3.0, 0.006), line=0)
    T.cylinder("ampel_mast", 0.09, 4.2, T.mat("AmpelMast", "#3e434b"), loc=(4.4, AMPEL_Y, 2.1), line=0.008, segs=12)
    T.box("ampel_kasten", (0.42, 0.32, 1.15), T.mat("AmpelKasten", "#202227"), loc=(4.4, AMPEL_Y - 0.18, 3.6), line=0.008,
          bevel=0.04)
    lichter = {}
    for k, (n, c) in enumerate((("rot", "#ff3b30"), ("gelb", "#ffcc00"), ("gruen", "#34c759"))):
        lichter[n] = T.mat(f"Ampel_{n}", c)
        T.cylinder(f"ampel_{n}", 0.12, 0.05, lichter[n], loc=(4.4, AMPEL_Y - 0.36, 3.95 - k * 0.35), axis="Y",
                   line=0.003, segs=20)
    return lichter
