"""Bausteine für Bühnenbilder der Kurzfolgen: Wände mit Öffnungen, Fenster, Türen, Winterlandschaft, Häuserzeile.

Maße in Metern. Was nur eine Folge braucht, steht in deren set_*.py. Leuchtende Materialien heißen „L_…“.
"""
import math
import random

import bmesh
import props as P
import toon as T
import pfad


def bild(name, datei, size, loc, rot=(90, 0, 0), parent=None):
    """Fläche mit Textur aus assets/ der Folge. rot (90, 0, 0) schaut nach −Y, (90, 0, 180) nach +Y, (90, 0, 90) nach +X, (90, 0, −90) nach −X."""
    return T.plane(name, size, T.mat(f"Bild_{datei}", "#ffffff", tex=pfad.asset(datei + ".png")), loc=loc, rot=rot, parent=parent)


def wand(name, achse, fest, a, b, h, loecher=(), mat=None, dicke=0.12, z0=0.0, line=0):
    """Wand entlang X (achse 'x', Mitte bei y = fest) oder Y (achse 'y', Mitte bei x = fest) von a bis b, Höhe h.
    loecher: (u0, u1, z0, z1) = Fenster und Türen."""
    def kasten(nm, u0, u1, za, zb):
        if u1 - u0 < 1e-3 or zb - za < 1e-3:
            return
        sz = (u1 - u0, dicke, zb - za) if achse == "x" else (dicke, u1 - u0, zb - za)
        lc = ((u0 + u1) / 2, fest, (za + zb) / 2) if achse == "x" else (fest, (u0 + u1) / 2, (za + zb) / 2)
        T.box(nm, sz, mat, loc=lc, line=line)
    u = a
    for k, (u0, u1, za, zb) in enumerate(sorted(loecher)):
        kasten(f"{name}_p{k}", u, u0, z0, z0 + h)
        kasten(f"{name}_u{k}", u0, u1, z0, za)
        kasten(f"{name}_o{k}", u0, u1, zb, z0 + h)
        u = u1
    kasten(f"{name}_p", u, b, z0, z0 + h)


def rahmen(name, achse, fest, u0, u1, z0, z1, mat, tiefe=0.16, br=0.07, mitte=(), quer=(), bank=None, parent=None):
    """Fensterrahmen um eine Öffnung; mitte = senkrechte Pfosten (u), quer = Riegel (z), bank = (Ausladung, Richtung ±1)."""
    def k(nm, u, z, du, dz, t=tiefe):
        sz = (du, t, dz) if achse == "x" else (t, du, dz)
        lc = (u, fest, z) if achse == "x" else (fest, u, z)
        T.box(nm, sz, mat, loc=lc, line=0.006, parent=parent)
    um, zm = (u0 + u1) / 2, (z0 + z1) / 2
    k(f"{name}_u", um, z0, u1 - u0 + br, br)
    k(f"{name}_o", um, z1, u1 - u0 + br, br)
    k(f"{name}_l", u0, zm, br, z1 - z0)
    k(f"{name}_r", u1, zm, br, z1 - z0)
    for j, u in enumerate(mitte):
        k(f"{name}_m{j}", u, zm, br * 0.8, z1 - z0, tiefe * 0.8)
    for j, z in enumerate(quer):
        k(f"{name}_q{j}", um, z, u1 - u0, br * 0.8, tiefe * 0.8)
    if bank:
        aus, r = bank
        sz = (u1 - u0 + 0.24, aus, 0.045) if achse == "x" else (aus, u1 - u0 + 0.24, 0.045)
        lc = (um, fest + r * aus / 2, z0 - 0.05) if achse == "x" else (fest + r * aus / 2, um, z0 - 0.05)
        T.box(f"{name}_bank", sz, mat, loc=lc, line=0.006)


def zacken(name, achse, fest, u0, u1, z0, z1, n=16, tief=0.34, seed=3, farbe="#bfe3f5"):
    """Glasreste im zerbrochenen Fenster: Dreiecke rundum am Rahmen."""
    rnd = random.Random(seed)
    m = T.mat("Glasrest", farbe)
    um = 2 * ((u1 - u0) + (z1 - z0))
    for k in range(n):
        s = um * (k + 0.5 * rnd.random()) / n
        br = um / n * rnd.uniform(0.9, 1.35)
        seiten = ((u0, z0, 1, 0, 0, 1, u1 - u0), (u1, z0, 0, 1, -1, 0, z1 - z0), (u1, z1, -1, 0, 0, -1, u1 - u0), (u0, z1, 0, -1, 1, 0, z1 - z0))
        for (u, z, du, dz, nu, nz, L) in seiten:
            if s < L:
                e = min(L, s + br)
                t = tief * rnd.uniform(0.45, 1.25)
                sp = s + (e - s) * rnd.uniform(0.2, 0.8)
                pts = [(u + du * s, z + dz * s), (u + du * e, z + dz * e), (u + du * sp + nu * t, z + dz * sp + nz * t)]
                _dreieck(f"{name}_{k}", achse, fest, pts, m)
                break
            s -= L


def _dreieck(name, achse, fest, pts, m, dicke=0.012, parent=None, line=0.004):
    bm = bmesh.new()
    vorn, hinten = [], []
    for u, z in pts:
        a = (u, fest - dicke / 2, z) if achse == "x" else (fest - dicke / 2, u, z)
        b = (u, fest + dicke / 2, z) if achse == "x" else (fest + dicke / 2, u, z)
        vorn.append(bm.verts.new(a))
        hinten.append(bm.verts.new(b))
    bm.faces.new(vorn)
    bm.faces.new(hinten[::-1])
    for i in range(len(pts)):
        j = (i + 1) % len(pts)
        bm.faces.new((vorn[j], vorn[i], hinten[i], hinten[j]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return T._obj(name, bm, m, parent, False, line)


def scherben(n=16, name="scherbe", gross=0.17, seed=5, farbe="#cdeafa"):
    """Bewegliche Glassplitter name_0 … name_(n−1), Ursprung in der Mitte."""
    rnd = random.Random(seed)
    out = []
    for k in range(n):
        piv = T.empty(f"{name}_{k}")
        g = gross * rnd.uniform(0.5, 1.5)
        pts = [(g * math.cos(a + rnd.uniform(-0.4, 0.4)), g * math.sin(a + rnd.uniform(-0.4, 0.4))) for a in (0.3, 2.3, 4.4)]
        _dreieck(f"{name}_{k}_g", "x", 0.0, pts, T.mat("Scherbe", farbe), parent=piv)
        out.append(piv)
    return out


def tuerblatt(name, loc, rot, b=0.95, h=2.06, farbe="#b98a55", richtung=1, glas=None, klinke="#5d6672", schild=None, dicke=0.05):
    """Türblatt am Scharnier (bewegliches Teil): Blatt liegt in der Ebene X/Z, erstreckt sich nach richtung·X; öffnen mit c.dreh(name, 2, …)."""
    piv = T.empty(name, loc, rot=(0, 0, rot))
    m = T.mat(f"Tuer_{farbe}", farbe)
    r = richtung
    T.box(f"{name}_blatt", (b, dicke, h), m, loc=(r * b / 2, 0, h / 2), parent=piv, line=0.007)
    for z in (0.55, 1.5):
        T.box(f"{name}_feld_{z}", (b * 0.68, dicke + 0.012, 0.62), T.mat(f"Tuerfeld_{farbe}", glas if glas and z > 1 else farbe), loc=(r * b / 2, 0, z), parent=piv, line=0.005)
    for s in (-1, 1):
        T.cylinder(f"{name}_klinke_{s}", 0.013, 0.14, T.mat(f"Klinke_{klinke}", klinke), loc=(r * (b - 0.12), s * (dicke / 2 + 0.045), 1.04), parent=piv, axis="X", line=0.003, segs=10)
        T.cylinder(f"{name}_rosette_{s}", 0.026, 0.02, T.mat(f"Klinke_{klinke}", klinke), loc=(r * (b - 0.07), s * (dicke / 2 + 0.012), 1.04), parent=piv, axis="Y", line=0.003, segs=14)
    return piv


def haus(name, x, y, b, h, farbe, dach="#8a4b3a", schnee=True, licht=0.5, seed=1, front=1, tiefe=4.0, z=0.0, line=0.02):
    """Nachbarhaus (Fassade schaut nach front·Y) mit Fenstern (ein Teil leuchtet) und Satteldach mit Schnee."""
    rnd = random.Random(seed)
    T.box(name, (b, tiefe, h), T.mat(f"Haus_{farbe}", farbe), loc=(x, y - front * tiefe / 2, z + h / 2), line=line)
    P._prisma(f"{name}_dach", [(-b / 2 - 0.4, 0), (b / 2 + 0.4, 0), (0, b * 0.3)], tiefe + 0.6, T.mat("Hausdach_schnee" if schnee else f"Hausdach_{dach}", "#eef3fb" if schnee else dach),
              loc=(x, y - front * tiefe / 2, z + h), line=line)
    n = max(2, int(b / 2.0))
    et = max(1, int(h / 2.5))
    for i in range(n):
        for j in range(et):
            an = rnd.random() < licht
            xx = x + (i - (n - 1) / 2) * (b - 1.2) / max(1, n - 1)
            T.box(f"{name}_fr_{i}_{j}", (1.02, 0.06, 1.16), T.mat("Hausrahmen", "#fbf8f0"), loc=(xx, y + front * 0.03, z + 1.45 + 2.45 * j), line=line * 0.5)
            T.box(f"{name}_f_{i}_{j}", (0.86, 0.1, 1.0), T.mat("L_hausfenster" if an else "Hausfenster_dunkel", "#ffd67a" if an else "#587095"),
                  loc=(xx, y + front * 0.04, z + 1.45 + 2.45 * j), line=0)


def schneeland(name, x0, x1, y0, y1, z=0.0, farbe="#eaf1fb", huegel=14, seed=6, frei=()):
    """Verschneiter Boden mit flachen Hügeln; frei = [(x, y, r), …] bleibt eben."""
    m = T.mat("Schneeboden", farbe)
    T.box(f"{name}_boden", (x1 - x0, y1 - y0, 0.1), m, loc=((x0 + x1) / 2, (y0 + y1) / 2, z - 0.05), line=0)
    rnd = random.Random(seed)
    for k in range(huegel):
        x, y = rnd.uniform(x0 + 1, x1 - 1), rnd.uniform(y0 + 1, y1 - 1)
        gx, gy = rnd.uniform(1.0, 2.6), rnd.uniform(0.8, 1.6)
        if any(math.hypot(x - a, y - b) < r + max(gx, gy) / 2 for a, b, r in frei):
            continue
        T.ellipsoid(f"{name}_h{k}", (gx, gy, rnd.uniform(0.14, 0.34)), m, loc=(x, y, z), line=0.006)


def himmel(name, datei, x, y, z, b=60, h=34, rot=0):
    """Himmelsfläche; rot 0 = schaut nach −Y (steht hinten bei +Y), 180 = schaut nach +Y."""
    return bild(name, datei, (b, h), (x, y, z), rot=(90, 0, rot))


def himmel_rund(name, datei, mitte=(0.0, 0.0), r=58.0, z0=-9.0, h=72.0, kacheln=4, n=12, start=0.0):
    """Himmel ringsum ohne Nahtstellen: Zylinder von innen, das Bild wird abwechselnd gespiegelt angesetzt (kacheln gerade wählen)."""
    bm = bmesh.new()
    uv = bm.loops.layers.uv.new("UVMap")
    N = kacheln * n
    ring = []
    for k in range(N):
        a = math.radians(start) + 2 * math.pi * k / N
        ring.append([bm.verts.new((mitte[0] + r * math.sin(a), mitte[1] - r * math.cos(a), z)) for z in (z0, z0 + h)])
    for k in range(N):
        f = bm.faces.new((ring[(k + 1) % N][0], ring[k][0], ring[k][1], ring[(k + 1) % N][1]))
        kachel, j = divmod(k, n)
        u0, u1 = j / n, (j + 1) / n
        if kachel % 2:
            u0, u1 = 1 - u0, 1 - u1
        for l, (u, v) in zip(f.loops, ((u1, 0), (u0, 0), (u0, 1), (u1, 1))):
            l[uv].uv = (min(0.999, max(0.001, u)), min(0.999, max(0.001, v)))
    return T._obj(name, bm, T.mat(f"Bild_{datei}", "#ffffff", tex=pfad.asset(datei + ".png")), smooth=True, line=0)


def sitzbank(name, x, y, rot=0.0, farbe="#8a5a44", schnee=True):
    e = T.empty(name, (x, y, 0), rot=(0, 0, rot))
    h = T.mat(f"Bank_{farbe}", farbe)
    for k in range(3):
        T.box(f"{name}_sitz_{k}", (1.5, 0.12, 0.04), h, loc=(0, -0.14 + 0.14 * k, 0.45), parent=e, line=0.005)
    for k in range(2):
        T.box(f"{name}_lehne_{k}", (1.5, 0.04, 0.13), h, loc=(0, 0.24, 0.66 + 0.17 * k), parent=e, line=0.005)
    for s in (-1, 1):
        T.box(f"{name}_fuss_{s}", (0.06, 0.42, 0.84), T.mat("Bankfuss", "#3a3f4b"), loc=(s * 0.6, 0.05, 0.42), parent=e, line=0.005)
    if schnee:
        T.box(f"{name}_schnee", (1.46, 0.4, 0.07), T.mat("Schneeboden", "#eaf1fb"), loc=(0, 0, 0.5), parent=e, line=0.005, bevel=0.03)
    return e


def deckenlampe(name, x, y, h, b=0.3, t=1.2):
    T.box(name, (b, t, 0.06), T.mat("L_lampe", "#fffdf2"), loc=(x, y, h - 0.04), line=0.005)


def wimpel(name, p0, p1, n=9, farben=("#e8483f", "#ffd34d", "#36a06c", "#3f8fe0", "#ff8ad0"), tief=0.28, g=0.2, parent=None):
    """Wimpelkette zwischen zwei Punkten, hängt durch. parent: Drehpunkt, wenn die Kette je Einstellung verschiebbar sein soll."""
    pts = []
    for k in range(n + 1):
        u = k / n
        pts.append(tuple(a + (b - a) * u - (0 if i < 2 else tief * 4 * u * (1 - u)) for i, (a, b) in enumerate(zip(p0, p1))))
    w = math.degrees(math.atan2(p1[1] - p0[1], p1[0] - p0[0]))
    for k, (a, b) in enumerate(zip(pts, pts[1:])):
        P._stab(f"{name}_s{k}", a, b, 0.008, T.mat("Wimpelband", "#fbf8f0"), parent, 0)
        m = [(x + y) / 2 for x, y in zip(a, b)]
        P._prisma(f"{name}_w{k}", [(-g / 2, 0), (g / 2, 0), (0, -g * 1.15)], 0.012, T.mat(f"Wimpel_{farben[k % len(farben)]}", farben[k % len(farben)]), parent, loc=tuple(m), line=0.004).rotation_euler[2] = math.radians(w)


def flocke(name, loc, r=0.16, laenge=0.5, farbe="#ffffff"):
    """Papierflocke an einem Faden (beweglich, pendelt mit c.wackel(name, 1, …)); Ursprung = Aufhängung."""
    piv = T.empty(name, loc)
    P._stab(f"{name}_faden", (0, 0, 0), (0, 0, -laenge), 0.004, T.mat("Faden", "#d9d4c8"), piv, 0)
    m = T.mat(f"Flocke_{farbe}", farbe)
    z = -laenge - r
    for j in range(3):
        a = math.radians(60 * j + 30)
        dx, dz = r * math.cos(a), r * math.sin(a)
        P._stab(f"{name}_a{j}", (-dx, 0, z - dz), (dx, 0, z + dz), 0.016, m, piv, 0.004)
        for s in (-1, 1):
            q = (s * dx * 0.62, 0, z + s * dz * 0.62)
            for b in (-38, 38):
                c_ = a + math.radians(b) + (math.pi if s < 0 else 0)
                P._stab(f"{name}_z{j}_{s}_{b}", q, (q[0] + 0.34 * r * math.cos(c_), 0, q[2] + 0.34 * r * math.sin(c_)), 0.011, m, piv, 0.003)
    return piv
