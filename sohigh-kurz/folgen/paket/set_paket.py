"""Bühnenbilder „Selbst verschickt“: Bahnhofswand mit Automat und Paketladen, Verteilzentrum, Treppenhaus mit zwei Türen.

Laden: Wand y = 3 (Blick +Y), Automat x = −1,35, Paketladen x = 1,9.
Zentrum: Hauptband entlang X (y = 0, Oberkante BAND), Rutsche bei x = 8 (von y = 4 nach y = −2,4), Lieferwagen bei x = −6, y < −5,4.
Haus: Wand y = 3 mit Omas Tür (links) und der Tür des Nachbarn (rechts, NX), dahinter sein Flur voller Pakete.
"""
import math
import random

import bpy

import kulissen as KU
import props as P
import toon as T

BAND = 0.86                                    # Oberkante Förderband
KX, KY, KZ = 0.74, 0.58, 0.60                  # Karton (Breite, Tiefe, Höhe)
N_PK, N_STREIFEN, N_STAUB = 22, 14, 10
RUTSCHE = ((8.0, 4.2, 3.55), (8.0, -1.9, 0.95), (8.0, -2.9, 0.93))      # oben, unten, Auslauf
WAGEN = (-6.0, -5.6)                           # Heck des Lieferwagens (offen nach +Y)
GITTER = (8.0, -7.9)
OX, NX = -1.25, 0.95                           # Türmitten: Oma, Nachbar
TB, TH = 0.96, 2.08
PAPPE = ("#c99a62", "#d4a76c", "#bd8a52", "#dcb37c")


def karton(name, b, t, h, farbe=PAPPE[0], parent=None, loc=(0, 0, 0), rot=0.0, etikett=True, band="#efe0bd", line=0.007):
    """Paket mit Klebeband und Etikett; Ursprung = Mitte der Unterseite, Vorderseite −Y."""
    e = T.empty(name, loc, parent, rot=(0, 0, rot))
    T.box(f"{name}_k", (b, t, h), T.mat(f"Pappe_{farbe}", farbe), loc=(0, 0, h / 2), parent=e, line=line, bevel=0.008)
    m = T.mat(f"Band_{band}", band)
    T.box(f"{name}_b1", (0.07, t + 0.004, 0.004), m, loc=(0, 0, h + 0.001), parent=e, line=0)
    for s in (-1, 1):
        T.box(f"{name}_b2{s}", (0.07, 0.004, h * 0.28), m, loc=(0, s * (t / 2 + 0.001), h * 0.86), parent=e, line=0)
    if etikett:
        w = min(0.20, b * 0.42)
        KU.bild(f"{name}_et", "etikett", (w, w * 0.72), (b * 0.22, -t / 2 - 0.004, h * 0.40), parent=e)
    return e


def stapel(name, x0, x1, y0, y1, n, seed, z0=0.0, lagen=3, gross=1.0, rot=0.0):
    """Berg aus Paketen: Lagen übereinander, nach oben schmaler."""
    rnd = random.Random(seed)
    k = 0
    z = z0
    for lage in range(lagen):
        f = 1 - 0.22 * lage
        hh = 0
        m = max(1, int(n * f / lagen) + 1)
        for j in range(m):
            b, t, h = (rnd.uniform(0.28, 0.58) * gross for _ in range(3))
            x = (x0 + x1) / 2 + (rnd.uniform(-0.5, 0.5)) * (x1 - x0) * f
            y = (y0 + y1) / 2 + (rnd.uniform(-0.5, 0.5)) * (y1 - y0) * f
            karton(f"{name}_{k}", b, t, h, PAPPE[rnd.randrange(4)], loc=(x, y, z), rot=rot + rnd.uniform(-28, 28), line=0.006, etikett=rnd.random() < 0.7)
            hh = max(hh, h)
            k += 1
        z += hh * 0.78


def kiste(name, offen=True):
    """Dein Karton zum Anziehen: Drehpunkt = Oberkörper. Oben offen mit vier Klappen, vorn Aufkleber, unten gucken die Beine raus."""
    e = T.empty(name)
    m, d = T.mat("Pappe_du", "#d4a76c"), T.mat("Pappe_du_d", "#b98a50")
    z0, z1 = -0.16, -0.16 + KZ
    for s in (-1, 1):
        T.box(f"{name}_w{s}", (0.022, KY, KZ), m, loc=(s * KX / 2, 0, (z0 + z1) / 2), parent=e, line=0.007)
        T.box(f"{name}_v{s}", (KX, 0.022, KZ), m, loc=(0, s * KY / 2, (z0 + z1) / 2), parent=e, line=0.007)
    T.box(f"{name}_bo", (KX - 0.02, KY - 0.02, 0.012), d, loc=(0, 0, z0 + 0.02), parent=e, line=0)
    T.box(f"{name}_deckel", (KX - 0.02, KY - 0.02, 0.012), d, loc=(0, 0, z1 - 0.05), parent=e, line=0)      # innen dunkel statt Loch
    for s, w in ((-1, 122), (1, 122)):
        a = T.empty(f"{name}_ks{s}", (s * KX / 2, 0, z1), e, rot=(0, s * w, 0))
        T.box(f"{name}_ksb{s}", (0.018, KY - 0.03, 0.24), d, loc=(0, 0, 0.12), parent=a, line=0.006)
        if s > 0:                                            # vorn keine Klappe: Sie würde Gesicht oder Aufkleber verdecken
            a = T.empty(f"{name}_kv{s}", (0, s * KY / 2, z1), e, rot=(-38, 0, 0))
            T.box(f"{name}_kvb{s}", (KX - 0.03, 0.018, 0.26), d, loc=(0, 0, 0.13), parent=a, line=0.006)
    KU.bild(f"{name}_zb", "zerbrechlich", (0.60, 0.28), (0, -KY / 2 - 0.016, z0 + 0.37), parent=e)
    KU.bild(f"{name}_ad", "adresse", (0.24, 0.1725), (-0.20, -KY / 2 - 0.016, z0 + 0.11), parent=e)
    KU.bild(f"{name}_ad2", "adresse", (0.40, 0.2875), (KX / 2 + 0.016, 0, z0 + 0.32), rot=(90, 0, 90), parent=e)
    KU.bild(f"{name}_zb2", "zerbrechlich", (0.46, 0.215), (-KX / 2 - 0.016, 0, z0 + 0.34), rot=(90, 0, -90), parent=e)
    KU.bild(f"{name}_zb3", "zerbrechlich", (0.56, 0.26), (0, KY / 2 + 0.016, z0 + 0.34), rot=(90, 0, 180), parent=e)
    return e


def kiste_zu(name):
    """Großer Karton am Boden, Klappen einzeln beweglich (name_f0 … f3), vorn ein Griffloch für den Arm."""
    e = T.empty(name)
    b, t, h = 0.92, 0.84, 0.82
    m, d = T.mat("Pappe_du", "#d4a76c"), T.mat("Pappe_du_d", "#b98a50")
    for s in (-1, 1):
        T.box(f"{name}_w{s}", (0.022, t, h), m, loc=(s * b / 2, 0, h / 2), parent=e, line=0.008)
        T.box(f"{name}_v{s}", (b, 0.022, h), m, loc=(0, s * t / 2, h / 2), parent=e, line=0.008)
    T.ellipsoid(f"{name}_loch", (0.17, 0.02, 0.17), T.mat("Loch", "#3a2a1c"), loc=(-0.24, -t / 2 - 0.008, 0.46), parent=e, line=0.004)
    for k, (x, y, rx, ry, bb, tt) in enumerate(((-b / 2, 0, 0, -1, b / 2, t), (b / 2, 0, 0, 1, b / 2, t), (0, -t / 2, 1, 0, b, t / 2), (0, t / 2, -1, 0, b, t / 2))):
        a = T.empty(f"{name}_f{k}", (x, y, h + 0.008 * (k > 1)), e)       # zu = 0 Grad, offen ≈ 130 Grad um die Kante
        if k < 2:
            T.box(f"{name}_fb{k}", (bb, tt, 0.018), d, loc=(-ry * bb / 2, 0, 0), parent=a, line=0.006)
        else:
            T.box(f"{name}_fb{k}", (bb, tt, 0.018), d, loc=(0, rx * tt / 2, 0), parent=a, line=0.006)
    return e


def sackkarre(name):
    """Sackkarre, Fahrtrichtung −Y (Griffe hinten bei +Y)."""
    s = T.empty(name)
    m, r = T.mat("Karre_b", "#3a2e6e"), T.mat("Reifen", "#23252b")
    for dx in (-0.22, 0.22):
        P._stab(f"{name}_h{dx}", (dx, 0.34, 0.08), (dx, 0.74, 1.24), 0.02, m, s, 0.005)
        T.cylinder(f"{name}_r{dx}", 0.15, 0.07, r, loc=(dx * 1.4, 0.40, 0.15), parent=s, axis="X", line=0.006, segs=22)
    for u in (0.25, 0.55, 0.85):
        P._stab(f"{name}_q{u}", (-0.22, 0.34 + 0.40 * u, 0.08 + 1.16 * u), (0.22, 0.34 + 0.40 * u, 0.08 + 1.16 * u), 0.014, m, s, 0.004)
    T.box(f"{name}_s", (0.54, 0.46, 0.03), m, loc=(0, 0.06, 0.06), parent=s, line=0.006)
    return s


def _staub(out, n=N_STAUB):
    rnd = random.Random(5)
    for k in range(n):
        e = T.empty(f"staub_{k}")
        g = rnd.uniform(0.16, 0.30)
        T.ellipsoid(f"staub_{k}_b", (g, g, g * 0.8), T.mat(f"Staub_{k % 2}", ("#efe6d6", "#ddd0ba")[k % 2]), parent=e, line=0.005, segs=12, rings=8)
        out.append(e)


def _pakete(out, n=N_PK, seed=7):
    rnd = random.Random(seed)
    for k in range(n):
        g = 1.0 if k % 3 else 1.25
        out.append(karton(f"pk_{k}", rnd.uniform(0.28, 0.50) * g, rnd.uniform(0.26, 0.42) * g, rnd.uniform(0.20, 0.38) * g, PAPPE[k % 4], band=("#efe0bd", "#e8483f", "#5aa0e0")[k % 3]))


class Laden:
    OHNE_SCHATTEN = ("wand_", "decke", "lampe")

    @staticmethod
    def bauen():
        KU.wand("wand_n", "x", 3.06, -6, 6, 3.3, mat=T.mat("Bahn_wand", "#f3e6c8"))
        KU.wand("wand_w", "y", -6, -5, 3, 3.3, mat=T.mat("Bahn_wand_d", "#e7d6b0"))
        KU.wand("wand_o", "y", 6, -5, 3, 3.3, mat=T.mat("Bahn_wand_d", "#e7d6b0"))
        T.box("boden", (12, 9, 0.06), T.mat("Bahn_boden", "#a9b4c4"), loc=(0, -1, -0.03), line=0)
        for k in range(13):
            T.box(f"fuge_x{k}", (0.012, 9, 0.003), T.mat("Bahn_fuge", "#8d99ab"), loc=(-6 + k, -1, 0.001), line=0)
            if k < 9:
                T.box(f"fuge_y{k}", (12, 0.012, 0.003), T.mat("Bahn_fuge", "#8d99ab"), loc=(0, -5 + k, 0.001), line=0)
        T.box("decke", (12, 9, 0.1), T.mat("Decke", (1.46, 1.42, 1.32)), loc=(0, -1, 3.35), line=0)
        for k in range(24):                                 # Kachelband unten
            for j in range(3):
                T.box(f"kachel_{k}_{j}", (0.47, 0.02, 0.29), T.mat(f"Kachel_{(k + j) % 2}", ("#3f8f8a", "#57a8a0")[(k + j) % 2]), loc=(-5.75 + 0.5 * k, 2.985, 0.17 + 0.31 * j), line=0.003)
        T.box("leiste", (12, 0.05, 0.05), T.mat("Kachel_l", "#2c6a66"), loc=(0, 2.97, 0.96), line=0.004)
        # Fahrkartenautomat
        x = -1.35
        T.box("aut", (1.00, 0.52, 2.02), T.mat("Automat", "#d8423a"), loc=(x, 2.70, 1.01), line=0.012, bevel=0.03)
        T.box("aut_r", (0.84, 0.03, 1.02), T.mat("Automat_d", "#2b2f3a"), loc=(x, 2.435, 1.38), line=0.006)
        KU.bild("aut_s", "automat", (0.78, 0.956), (x, 2.415, 1.38))
        T.box("aut_schlitz", (0.20, 0.03, 0.05), T.mat("Automat_d", "#2b2f3a"), loc=(x + 0.24, 2.43, 0.74), line=0.004)
        T.box("aut_fach", (0.42, 0.04, 0.20), T.mat("Automat_d", "#2b2f3a"), loc=(x - 0.1, 2.43, 0.40), line=0.005)
        for k in range(6):
            T.box(f"aut_t{k}", (0.055, 0.03, 0.045), T.mat("Griff", "#d9dde3"), loc=(x - 0.28 + 0.08 * (k % 3), 2.43, 0.77 - 0.065 * (k // 3)), line=0.003)
        # Anzeigetafel
        T.box("tafel", (1.62, 0.12, 0.70), T.mat("Automat_d", "#2b2f3a"), loc=(x, 2.90, 2.66), line=0.008)
        KU.bild("tafel_b", "anzeige", (1.52, 0.61), (x, 2.83, 2.66))
        # Paketladen: Nische mit Theke, Schild, Preisplakat
        y, b = 1.95, 2.5
        T.box("nische", (b, 0.03, 2.0), T.mat("Laden_innen", "#5a4b9a"), loc=(y, 2.985, 1.30), line=0.008)
        for s in (-1, 1):
            T.box(f"nische_s{s}", (0.10, 0.34, 2.36), T.mat("Laden_r", "#3a2e6e"), loc=(y + s * b / 2, 2.84, 1.18), line=0.008)
        T.box("laden_o", (b + 0.20, 0.42, 0.52), T.mat("Laden_r", "#3a2e6e"), loc=(y, 2.80, 2.56), line=0.010, bevel=0.02)
        KU.bild("laden_schild", "pakete_schild", (2.1, 0.458), (y, 2.58, 2.56))
        T.box("theke", (b, 0.52, 0.92), T.mat("Theke", "#ff8a2a"), loc=(y, 2.62, 0.46), line=0.010, bevel=0.015)
        T.box("theke_p", (b + 0.06, 0.60, 0.05), T.mat("Theke_p", "#f6efe2"), loc=(y, 2.62, 0.945), line=0.007, bevel=0.01)
        for j in range(2):                                  # Regal mit Paketen
            T.box(f"regal_{j}", (b - 0.1, 0.22, 0.03), T.mat("Laden_r", "#3a2e6e"), loc=(y, 2.88, 1.40 + 0.50 * j), line=0.005)
            rnd = random.Random(3 + j)
            for k in range(6):
                karton(f"rp_{j}_{k}", rnd.uniform(0.22, 0.36), 0.18, rnd.uniform(0.18, 0.36), PAPPE[rnd.randrange(4)], loc=(y - 1.02 + 0.41 * k, 2.88, 1.415 + 0.50 * j), line=0.005)
        T.box("waage", (0.42, 0.34, 0.06), T.mat("Griff", "#d9dde3"), loc=(y + 0.7, 2.60, 1.0), line=0.005, bevel=0.01)
        T.box("waage_a", (0.05, 0.10, 0.24), T.mat("Automat_d", "#2b2f3a"), loc=(y + 0.95, 2.66, 1.10), line=0.004)
        # Preisplakat als Aufsteller vor dem Laden
        e = T.empty("steller", (0.30, 2.30, 0.0), rot=(0, 0, -6))
        T.box("steller_r", (0.80, 0.06, 1.34), T.mat("Automat_d", "#2b2f3a"), loc=(0, 0.02, 1.16), parent=e, line=0.009, bevel=0.015)
        KU.bild("steller_b", "paket_preis", (0.74, 0.955), (0, -0.016, 1.30), parent=e)
        for s in (-1, 1):
            P._stab(f"steller_f{s}", (s * 0.3, 0.1, 0.5), (s * 0.34, -0.10 if s < 0 else 0.30, 0.0), 0.02, T.mat("Automat_d", "#2b2f3a"), e, 0.004)
        KU.sitzbank("bank", -4.0, 2.3, rot=0, schnee=False)
        T.cylinder("muell", 0.20, 0.70, T.mat("Eimer", "#3f7a5a"), loc=(-2.5, 2.6, 0.35), line=0.008)
        for k, x in enumerate((-4.4, -1.4, 1.6, 4.4)):
            KU.deckenlampe(f"lampe_{k}", x, 0.6, 3.3, b=0.3, t=1.6)
        KU.wimpel("wi", (-5.8, 2.7, 3.15), (-2.4, 2.7, 3.15), n=8)
        stapel("lb", 3.6, 4.6, 2.2, 2.8, 9, 4, lagen=3)

    @staticmethod
    def beweglich():
        out = [kiste("kiste"), kiste_zu("gross")]
        out += [bpy.data.objects[f"gross_f{k}"] for k in range(4)]      # Klappen bleiben einzeln drehbar
        e = T.empty("aufkl")                                # der Aufkleber in deiner Hand (Vorderseite −Y)
        KU.bild("aufkl_b", "zerbrechlich", (0.62, 0.29), (0, 0, 0), parent=e)
        T.box("aufkl_r", (0.63, 0.006, 0.30), T.mat("Papier", "#fbfaf5"), loc=(0, 0.005, 0), parent=e, line=0.005)
        out.append(e)
        return out


class Zentrum:
    OHNE_SCHATTEN = ("wand_", "decke", "lampe", "traeger")

    @staticmethod
    def band(name, x0, x1, y, h=BAND, b=1.0, farbe="#ff8a2a"):
        m = (x0 + x1) / 2
        T.box(f"{name}_gurt", (x1 - x0, b, 0.05), T.mat("Gurt", "#3a3e4c"), loc=(m, y, h - 0.025), line=0.006)
        for s in (-1, 1):
            T.box(f"{name}_s{s}", (x1 - x0, 0.09, 0.20), T.mat(f"Band_{farbe}", farbe), loc=(m, y + s * (b / 2 + 0.045), h - 0.05), line=0.009, bevel=0.015)
        k, x = 0, x0 + 0.5
        while x < x1:
            for s in (-1, 1):
                T.box(f"{name}_f{k}{s}", (0.09, 0.09, h - 0.14), T.mat("Gestell", "#5d6880"), loc=(x, y + s * b / 2, (h - 0.14) / 2), line=0.005)
            x, k = x + 1.6, k + 1

    @staticmethod
    def bauen():
        X, Y0, Y1, H = 13.0, -11.0, 10.0, 6.4
        T.box("boden", (2 * X, Y1 - Y0, 0.06), T.mat("Halle_boden", "#b6bfcd"), loc=(0, (Y0 + Y1) / 2, -0.03), line=0)
        for k in range(9):
            T.box(f"linie_{k}", (0.10, Y1 - Y0, 0.004), T.mat("Linie", "#f6c83c"), loc=(-12 + 3 * k, (Y0 + Y1) / 2, 0.002), line=0)
        wa = T.mat("Halle_wand", "#dfe6f0")
        KU.wand("wand_n", "x", Y1, -X, X, H, mat=wa)
        KU.wand("wand_s", "x", Y0, -X, X, H, mat=wa)
        KU.wand("wand_w", "y", -X, Y0, Y1, H, mat=T.mat("Halle_wand_d", "#cfd8e6"))
        KU.wand("wand_o", "y", X, Y0, Y1, H, mat=T.mat("Halle_wand_d", "#cfd8e6"))
        for nm, size, loc in (("n", (2 * X, 0.04, 1.1), (0, Y1 - 0.09, 1.9)), ("s", (2 * X, 0.04, 1.1), (0, Y0 + 0.09, 1.9)), ("w", (0.04, Y1 - Y0, 1.1), (-X + 0.09, -0.5, 1.9)), ("o", (0.04, Y1 - Y0, 1.1), (X - 0.09, -0.5, 1.9))):
            T.box(f"wand_streif_{nm}", size, T.mat("Halle_lila", "#5a4b9a"), loc=loc, line=0)
        T.box("decke", (2 * X, Y1 - Y0, 0.1), T.mat("Decke_h", (1.34, 1.38, 1.46)), loc=(0, -0.5, H + 0.05), line=0)
        for k in range(7):
            x = -12 + 4 * k
            T.box(f"traeger_{k}", (0.22, Y1 - Y0, 0.30), T.mat("Traeger", "#3a2e6e"), loc=(x, -0.5, H - 0.22), line=0.010)
            for y in (-7.0, -1.0, 5.0):
                T.box(f"lampe_{k}_{y}", (0.34, 2.2, 0.08), T.mat("L_lampe", "#fffdf2"), loc=(x + 2, y, H - 0.5), line=0.006)
        KU.bild("motto", "halle_motto", (6.6, 1.408), (-1.0, Y1 - 0.14, 4.1))
        KU.bild("motto2", "halle_motto", (6.6, 1.408), (-1.0, Y0 + 0.14, 4.1), rot=(90, 0, 180))
        KU.bild("motto3", "halle_motto", (6.0, 1.28), (X - 0.14, -1.0, 4.1), rot=(90, 0, -90))
        KU.bild("motto4", "halle_motto", (6.0, 1.28), (-X + 0.14, 0.0, 4.1), rot=(90, 0, 90))
        Zentrum.band("band1", -12.5, 5.6, 0.0)
        Zentrum.band("band2", -12.5, 5.0, 3.3, farbe="#36a06c")
        Zentrum.band("band3", -12.5, 12.5, 6.4, h=1.2, farbe="#3f8fe0")
        # Scanner-Bogen über dem Hauptband
        T.box("scan_p", (0.40, 0.26, 2.55), T.mat("Scanner", "#3a2e6e"), loc=(-1.0, 0.76, 1.275), line=0.010, bevel=0.02)      # nur hinten ein Pfosten: vorn freie Sicht auf dich
        T.box("scan_o", (0.40, 1.50, 0.34), T.mat("Scanner", "#3a2e6e"), loc=(-1.0, 0.14, 2.62), line=0.010, bevel=0.02)
        T.box("scan_l", (0.10, 1.2, 0.06), T.mat("L_rot", "#ff3b30"), loc=(-1.0, 0, 2.43), line=0.004)
        T.box("scan_t", (0.62, 0.05, 0.22), T.mat("Auge_s", "#1b1d22"), loc=(-1.0, -0.64, 2.62), line=0.006)
        KU.bild("scan_s", "scanner_schild", (0.60, 0.20), (-1.0, -0.668, 2.62))
        # Rutsche: gerade Rinne nach −Y, unten flacher Auslauf
        (rx, y0, z0), (_, y1, z1), (_, y2, z2) = RUTSCHE
        st, ra = T.mat("Rutsche", "#f6c83c"), T.mat("Rutsche_r", "#e0902a")
        for nm, a, b in (("a", (y0, z0), (y1, z1)), ("b", (y1, z1), (y2, z2))):
            l = math.hypot(b[0] - a[0], b[1] - a[1])
            e = T.empty(f"rutsche_{nm}", (rx, (a[0] + b[0]) / 2, (a[1] + b[1]) / 2), rot=(-math.degrees(math.atan2(a[1] - b[1], a[0] - b[0])) * -1, 0, 0))
            T.box(f"rutsche_{nm}_b", (1.10, l + 0.04, 0.05), st, loc=(0, 0, -0.03), parent=e, line=0.008)
            for s in (-1, 1):
                T.box(f"rutsche_{nm}_w{s}", (0.07, l + 0.04, 0.34), ra, loc=(s * 0.56, 0, 0.11), parent=e, line=0.008, bevel=0.015)
        for y in (3.4, 1.2, -1.0):
            zz = z1 + (y - y1) / (y0 - y1) * (z0 - z1)
            for s in (-1, 1):
                T.box(f"rutsche_s{y}{s}", (0.12, 0.12, zz - 0.1), T.mat("Gestell", "#5d6880"), loc=(rx + s * 0.5, y, (zz - 0.1) / 2), line=0.006)
        T.box("podest", (2.2, 2.0, 0.12), T.mat("Gestell", "#5d6880"), loc=(rx, y0 + 1.0, z0 - 0.09), line=0.010)
        for s in (-1, 1):
            T.box(f"podest_g{s}", (0.06, 2.0, 0.06), T.mat("Rutsche_r", "#e0902a"), loc=(rx + s * 1.05, y0 + 1.0, z0 + 0.95), line=0.005)
            for j in range(3):
                T.box(f"podest_p{s}{j}", (0.05, 0.05, 1.0), T.mat("Rutsche_r", "#e0902a"), loc=(rx + s * 1.05, y0 + 0.1 + 0.9 * j, z0 + 0.45), line=0.004)
        # Gitterwagen am Ende der Rutsche
        gx, gy = GITTER
        gm = T.mat("Gitter", "#8a95a8")
        T.box("gitter_b", (1.7, 1.9, 0.08), T.mat("Gestell", "#5d6880"), loc=(gx, gy, 0.22), line=0.008)
        for s in (-1, 1):
            for j in range(8):
                P._stab(f"gitter_x{s}{j}", (gx - 0.85 + 1.7 * j / 7, gy + s * 0.95, 0.24), (gx - 0.85 + 1.7 * j / 7, gy + s * 0.95, 0.95 if s > 0 else 1.5), 0.012, gm, None, 0.003)
                P._stab(f"gitter_y{s}{j}", (gx + s * 0.85, gy - 0.95 + 1.9 * j / 7, 0.24), (gx + s * 0.85, gy - 0.95 + 1.9 * j / 7, 1.2), 0.012, gm, None, 0.003)
            for z in (0.6, 0.95):
                P._stab(f"gitter_h{s}{z}", (gx - 0.85, gy + s * 0.95, z), (gx + 0.85, gy + s * 0.95, z), 0.016, gm, None, 0.003)
                P._stab(f"gitter_k{s}{z}", (gx + s * 0.85, gy - 0.95, z), (gx + s * 0.85, gy + 0.95, z), 0.016, gm, None, 0.003)
        stapel("gp", gx - 0.55, gx + 0.55, gy - 0.6, gy + 0.6, 12, 21, z0=0.26, lagen=2)
        # Lieferwagen: Laderaum offen nach +Y
        wx, wy = WAGEN
        wb, wt, wh, wz = 2.3, 3.6, 2.15, 0.62
        la, li = T.mat("Wagen", "#ff8a2a"), T.mat("Wagen_innen", "#f2e9da")
        T.box("wagen_boden", (wb, wt, 0.10), T.mat("Wagen_d", "#3a2e6e"), loc=(wx, wy - wt / 2, wz - 0.05), line=0.010)
        for s in (-1, 1):
            T.box(f"wagen_s{s}", (0.08, wt, wh), la, loc=(wx + s * wb / 2, wy - wt / 2, wz + wh / 2), line=0.012)
            T.box(f"wagen_i{s}", (0.02, wt - 0.1, wh - 0.1), li, loc=(wx + s * (wb / 2 - 0.055), wy - wt / 2, wz + wh / 2), line=0)
            e = T.empty(f"wagen_tuer{s}", (wx + s * wb / 2, wy + 0.03, wz), rot=(0, 0, s * 62))
            T.box(f"wagen_tb{s}", (wb / 2, 0.06, wh), la, loc=(s * wb / 4, 0, wh / 2), parent=e, line=0.010, bevel=0.015)
            T.cylinder(f"wagen_rad{s}", 0.36, 0.24, T.mat("Reifen", "#23252b"), loc=(wx + s * 1.02, wy - 0.75, 0.36), axis="X", line=0.008)
            T.box(f"wagen_li{s}", (0.14, 0.05, 0.30), T.mat("Ruecklicht", "#e0342e"), loc=(wx + s * 1.06, wy + 0.06, 0.52), line=0.005)
        T.box("wagen_dach", (wb + 0.08, wt, 0.10), la, loc=(wx, wy - wt / 2, wz + wh + 0.03), line=0.012)
        T.box("wagen_rw", (wb, 0.05, wh), li, loc=(wx, wy - wt + 0.05, wz + wh / 2), line=0.006)
        T.box("wagen_st", (wb + 0.1, 0.22, 0.20), T.mat("Wagen_d", "#3a2e6e"), loc=(wx, wy + 0.05, 0.38), line=0.008, bevel=0.02)
        stapel("wp", wx - 0.85, wx + 0.85, wy - 3.42, wy - 2.98, 9, 31, z0=wz, lagen=3)      # ganz hinten: davor steht die Kamera
        KU.bild("nw", "nicht_werfen", (1.15, 0.78), (wx - 1.95, wy + 0.2, 2.45))
        T.cylinder("nw_m", 0.035, 2.1, T.mat("Gestell", "#5d6880"), loc=(wx - 1.95, wy + 0.24, 1.05), line=0.005)
        KU.bild("nw3", "nicht_werfen", (1.25, 0.85), (wx - 1.15, wy + 3.3, 2.35))      # steht hinter den beiden Werfern: im Blick aus dem Wagen
        T.cylinder("nw3_m", 0.035, 2.0, T.mat("Gestell", "#5d6880"), loc=(wx - 1.15, wy + 3.34, 1.0), line=0.005)
        KU.bild("haenger", "halle_motto", (3.5, 0.747), (-0.6, -1.15, 3.42))               # hängt über dem Hauptband: im ersten Bild direkt über dir
        T.box("haenger_r", (3.6, 0.04, 0.84), T.mat("Traeger", "#3a2e6e"), loc=(-0.6, -1.12, 3.42), line=0.010)
        for s in (-1, 1):
            P._stab(f"haenger_s{s}", (-0.6 + s * 1.6, -1.12, 3.8), (-0.6 + s * 1.6, -1.12, H), 0.014, T.mat("Gestell", "#5d6880"), None, 0.003)
        KU.bild("nw2", "nicht_werfen", (1.3, 0.88), (RUTSCHE[0][0] + 2.2, -3.2, 2.5), rot=(90, 0, -60))
        # Paketberge, Gabelhubwagen, Bänder mit Paketen
        for k, (x, y, n, l) in enumerate(((-10.5, -3.6, 16, 4), (-10.2, -7.6, 18, 4), (-2.2, -8.4, 20, 4), (1.6, -5.6, 14, 3), (4.4, -8.8, 18, 4), (11.2, -3.0, 16, 4), (11.3, 2.4, 14, 3), (5.2, 8.4, 12, 3), (-4.5, 8.5, 14, 3), (-9.5, 8.6, 12, 3))):
            stapel(f"berg{k}", x - 0.9, x + 0.9, y - 0.8, y + 0.8, n, 40 + k, lagen=l, gross=1.12)
        rnd = random.Random(12)
        for k in range(15):
            b, t, h = rnd.uniform(0.3, 0.6), rnd.uniform(0.3, 0.6), rnd.uniform(0.2, 0.5)
            karton(f"b2_{k}", b, t, h, PAPPE[k % 4], loc=(-12 + 1.15 * k, 3.3 + rnd.uniform(-0.15, 0.15), BAND), rot=rnd.uniform(-20, 20))
            b, t, h = rnd.uniform(0.3, 0.6), rnd.uniform(0.3, 0.6), rnd.uniform(0.2, 0.5)
            karton(f"b3_{k}", b, t, h, PAPPE[(k + 2) % 4], loc=(-11.5 + 1.6 * k, 6.4 + rnd.uniform(-0.15, 0.15), 1.2), rot=rnd.uniform(-20, 20))

    @staticmethod
    def beweglich():
        out = [kiste("kiste")]
        _pakete(out)
        _staub(out)
        for k in range(N_STREIFEN):
            e = T.empty(f"streifen_{k}")
            T.box(f"streifen_{k}_b", (0.05, 0.98, 0.004), T.mat("Gurt_h", "#5f6579"), parent=e, line=0)
            out.append(e)
        e = T.empty("strahl")                               # Scannerblitz
        T.box("strahl_b", (0.02, 0.98, 1.54), T.mat("L_scan", "#ff6a5e"), loc=(0, 0, BAND + 0.78), parent=e, line=0)
        out.append(e)
        return out


class Haus:
    OHNE_SCHATTEN = ("wand_", "decke", "lampe", "f_decke")

    @staticmethod
    def bauen():
        H, wx0, wx1 = 2.75, -3.6, 3.4
        gr = T.mat("Haus_wand", "#f6dca6")
        KU.wand("wand_n", "x", 3.06, wx0, wx1, H, loecher=((OX - TB / 2, OX + TB / 2, 0, TH), (NX - TB / 2, NX + TB / 2, 0, TH)), mat=gr)
        KU.wand("wand_w", "y", wx0, -3.2, 3, H, mat=T.mat("Haus_wand_d", "#eccb8c"))
        KU.wand("wand_o", "y", wx1, -3.2, 3, H, mat=T.mat("Haus_wand_d", "#eccb8c"))
        kanten = (wx0, OX - TB / 2 - 0.07, OX + TB / 2 + 0.07, NX - TB / 2 - 0.07, NX + TB / 2 + 0.07, wx1)
        for k in range(3):                                  # Wandsockel mit Lücken an den Türen
            u0, u1 = kanten[2 * k], kanten[2 * k + 1]
            T.box(f"sockel_{k}", (u1 - u0, 0.02, 1.05), T.mat("Haus_sockel", "#7fb8a8"), loc=((u0 + u1) / 2, 2.985, 0.525), line=0)
            T.box(f"sockel_l{k}", (u1 - u0, 0.05, 0.05), T.mat("Haus_sockel_d", "#4f8f80"), loc=((u0 + u1) / 2, 2.975, 1.07), line=0.005)
        T.box("sockel_w", (0.02, 6.2, 1.05), T.mat("Haus_sockel", "#7fb8a8"), loc=(wx0 + 0.07, -0.1, 0.525), line=0)
        for j in range(8):                                  # Schachbrettboden
            for k in range(9):
                T.box(f"fliese_{j}_{k}", (0.80, 0.80, 0.03), T.mat(f"Fliese_{(j + k) % 2}", ("#f2eadb", "#c8574a")[(j + k) % 2]), loc=(wx0 + 0.4 + 0.8 * k, -2.8 + 0.8 * j - 0.0, -0.016), line=0)
        T.box("decke", (wx1 - wx0, 6.4, 0.1), T.mat("Decke", (1.46, 1.40, 1.28)), loc=((wx0 + wx1) / 2, -0.1, H + 0.05), line=0)
        KU.deckenlampe("lampe", -0.2, 0.6, H, b=0.5, t=0.5)
        ra = T.mat("Zarge", "#fbf6ea")
        for nm, x, sch, mat_ in (("o", OX, "schild_oma", "matte_oma"), ("n", NX, "schild_nachbar", "matte_nachbar")):
            for s in (-1, 1):
                T.box(f"zarge_{nm}{s}", (0.09, 0.27, TH + 0.08), ra, loc=(x + s * (TB / 2 + 0.035), 3.035, (TH + 0.08) / 2), line=0.007)
            T.box(f"zarge_{nm}o", (TB + 0.16, 0.27, 0.09), ra, loc=(x, 3.035, TH + 0.055), line=0.007)
            KU.bild(f"schild_{nm}", sch, (0.34, 0.1214), (x + TB / 2 + 0.30, 2.965, 1.52))
            T.box(f"klingel_{nm}", (0.11, 0.03, 0.16), T.mat("Griff", "#d9dde3"), loc=(x + TB / 2 + 0.30, 2.965, 1.30), line=0.005, bevel=0.01)
            T.cylinder(f"klingel_k{nm}", 0.028, 0.03, T.mat("Klingel", "#e0342e"), loc=(x + TB / 2 + 0.30, 2.945, 1.30), axis="Y", line=0.004)
            KU.bild(f"matte_{nm}", mat_, (0.84, 0.456), (x, 2.52, 0.014), rot=(0, 0, 0))
            T.box(f"schwelle_{nm}", (TB + 0.02, 0.26, 0.03), T.mat("Schwelle", "#c9a878"), loc=(x, 3.12, 0.004), line=0.004)      # deckt die Naht der beiden Böden ab
        # Treppe rechts nach oben, Geländer, Fenster links, Pflanze, Briefkästen
        for k in range(8):
            T.box(f"stufe_{k}", (0.9, 0.30, 0.18 * (k + 1)), T.mat("Stufe", "#b98a5a"), loc=(wx1 - 0.55, -1.6 + 0.30 * k, 0.09 * (k + 1)), line=0.006)
        P._stab("gel", (wx1 - 1.05, -1.75, 0.95), (wx1 - 1.05, 0.65, 2.35), 0.03, T.mat("Gelaender", "#7a4a2a"), None, 0.006)
        for k in range(8):
            P._stab(f"gel_{k}", (wx1 - 1.05, -1.6 + 0.30 * k, 0.18 * (k + 1)), (wx1 - 1.05, -1.6 + 0.30 * k, 1.02 + 0.18 * k), 0.012, T.mat("Gelaender_s", "#3a3f4b"), None, 0.003)
        T.cylinder("topf", 0.20, 0.34, T.mat("Topf", "#c8643c"), loc=(-2.75, 2.55, 0.17), line=0.007, r2=0.15)
        rnd = random.Random(6)
        for k in range(11):
            a, l = rnd.uniform(0, 360), rnd.uniform(0.35, 0.6)
            o = T.ellipsoid(f"blatt_{k}", (0.15, 0.05, l), T.mat(f"Blatt_{k % 2}", ("#3f9a56", "#57b36a")[k % 2]), loc=(-2.75 + 0.16 * math.cos(math.radians(a)), 2.55 + 0.16 * math.sin(math.radians(a)), 0.62 + 0.2 * l), line=0.005, segs=14, rings=10)
            o.rotation_euler = (math.radians(24 * math.sin(math.radians(a))), math.radians(24 * math.cos(math.radians(a))), math.radians(a))
        for k in range(6):
            T.box(f"brief_{k}", (0.03, 0.34, 0.22), T.mat("Brief", "#5f86b8"), loc=(wx0 + 0.08, 0.4 + 0.38 * (k % 3), 1.25 + 0.26 * (k // 3)), line=0.005)
            T.box(f"brief_s{k}", (0.012, 0.22, 0.025), T.mat("Gelaender_s", "#3a3f4b"), loc=(wx0 + 0.10, 0.4 + 0.38 * (k % 3), 1.30 + 0.26 * (k // 3)), line=0)
        # Türkranz bei Oma
        for k in range(16):
            a = 2 * math.pi * k / 16
            T.ellipsoid(f"kranz_{k}", (0.12, 0.07, 0.10), T.mat("Kranz", "#2f7a46"), loc=(OX + 0.15 * math.cos(a), 2.985, 1.62 + 0.15 * math.sin(a)), line=0.004, segs=12, rings=8)
        for k in range(5):
            a = 2 * math.pi * k / 5 + 0.3
            T.ellipsoid(f"kranz_b{k}", (0.045, 0.04, 0.045), T.mat("Beere", "#e23b4a"), loc=(OX + 0.15 * math.cos(a), 2.935, 1.62 + 0.15 * math.sin(a)), line=0.003, segs=10, rings=6)
        # Flur des Nachbarn: Pakete bis unter die Decke
        fx0, fx1, fy1 = NX - 1.15, NX + 1.25, 8.2
        fw = T.mat("Flur_n", "#8fb0c8")
        KU.wand("f_wand_w", "y", fx0, 3.1, fy1, H, mat=fw)
        KU.wand("f_wand_o", "y", fx1, 3.1, fy1, H, mat=fw)
        KU.wand("f_wand_n", "x", fy1, fx0, fx1, H, mat=fw)
        T.box("f_boden", (fx1 - fx0, fy1 - 3.1, 0.05), T.mat("Flur_boden", "#a8713f"), loc=((fx0 + fx1) / 2, (3.1 + fy1) / 2, -0.026), line=0)
        T.box("f_decke", (fx1 - fx0, fy1 - 3.1, 0.1), T.mat("Decke", (1.46, 1.40, 1.28)), loc=((fx0 + fx1) / 2, (3.1 + fy1) / 2, H + 0.05), line=0)
        stapel("fl", fx0 + 0.20, fx0 + 0.55, 4.0, 7.8, 46, 51, lagen=5, gross=0.95)
        stapel("fr", fx1 - 0.55, fx1 - 0.20, 4.0, 7.8, 46, 52, lagen=5, gross=0.95)
        stapel("fh", fx0 + 0.5, fx1 - 0.5, 7.0, 7.9, 30, 53, lagen=5, gross=1.1)
        stapel("fm", NX - 0.5, NX + 0.5, 5.9, 6.7, 14, 54, lagen=3, gross=1.0)

    @staticmethod
    def beweglich():
        out = [kiste("kiste"), sackkarre("karre")]
        t = KU.tuerblatt("tuer_oma", (OX - TB / 2, 3.03, 0), 0, b=TB, h=TH - 0.02, farbe="#d2607c")
        out.append(t)
        z = T.empty("zettel_oma", (OX + 0.02, 2.90, 1.28), rot=(0, 4, 0))
        KU.bild("zettel_oma_b", "zettel_oma", (0.40, 0.40), (0, 0, 0), parent=z)
        out.append(z)
        out.append(KU.tuerblatt("tuer_nachbar", (NX - TB / 2, 3.03, 0), 0, b=TB, h=TH - 0.02, farbe="#5a7d52"))
        _pakete(out)
        _staub(out)
        return out
