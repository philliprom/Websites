"""Einstellungen im Tresorraum: szenen3d.py <name>[,<name>…] [breite höhe proben] [ordner]
Schreibt <ordner>/<name>.png und <name>.npy (Tiefe in Metern) sowie <name>.json (Bildpunkte wichtiger Orte)."""
import json, math, os, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
import numpy as np
import bau as B

GAENGE = [(-B.B / 2 + .02, -B.RX - .02, .1, 11.9), (B.RX + .02, B.B / 2 - .02, .1, 11.9), (-B.RX, B.RX, 10.5, 11.9), (-B.RX, B.RX, .1, 1.85)]
MITTE_L, MITTE_R = -(B.B / 2 + B.RX) / 2, (B.B / 2 + B.RX) / 2


def grad(anteil=.955, seed=11):
    r = np.random.default_rng(seed)
    return (r.random(B.ANZAHL) < anteil) * r.uniform(.45, 1.0, B.ANZAHL)


def licht(an=1.0, reihen=(1.6, 4.4, 7.2, 10.0), gaenge=(MITTE_L, MITTE_R), watt=52):
    for x in gaenge:
        for y in reihen:
            B.leuchte(x, y, watt=watt * an)


def zimmer(offen, muell=0, **kw):
    B.leer()
    B.raum()
    B.faecher(np.zeros(B.ANZAHL) if offen is None else offen)
    if muell:
        B.truemmer(muell, GAENGE, **kw)


def zu():
    zimmer(None); licht()
    B.kamera((MITTE_L + .12, .35, 1.42), (MITTE_L, 9, 1.18), 19)


def auf():
    zimmer(grad(), 9000, kassetten=230, dosen=300); licht()
    B.kamera((MITTE_L + .12, .35, 1.42), (MITTE_L, 9, 1.18), 19)


def nah_zu():
    zimmer(None); licht(.5)
    B.lampe((1.2, 2.4, 1.9), (2.7, 3.6, 1.3), 60, .12, art="SPOT", winkel=70)
    B.kamera((1.72, 2.75, 1.62), (2.7, 3.85, 1.36), 38, blende=2.0, schaerfe=1.42)


def nah_auf():
    zimmer(grad(1.0), 5000); licht(.4)
    B.lampe((1.2, 2.2, 1.9), (2.7, 3.6, 1.3), 80, .12, art="SPOT", winkel=75)
    B.kamera((1.60, 2.65, 1.66), (2.7, 3.95, 1.26), 32, blende=2.8, schaerfe=1.5)


def boden():
    zimmer(grad(), 12000, kassetten=260, dosen=420); licht(.55)
    B.lampe((MITTE_L - .7, .7, .9), (MITTE_L, 3.2, 0), 70, .08, art="SPOT", winkel=80)
    B.kamera((MITTE_L + .05, .55, .46), (MITTE_L, 3.4, .22), 22, blende=4.0, schaerfe=1.6)


def ende():
    """Letztes Bild: Tresorraum im Halbdunkel, nur eine Leuchte hinten an."""
    zimmer(grad(), 9000, kassetten=230, dosen=300)
    B.leuchte(MITTE_R, 7.2, watt=95)
    B.leuchte(MITTE_R, 2.4, watt=0, an=False)
    B.lampe((MITTE_R, .2, 1.0), (MITTE_R, 6, .5), 30, .05, art="SPOT", winkel=70)
    B.kamera((MITTE_R - .1, .3, 1.15), (MITTE_R, 9, 1.05), 20)


def archiv(bohrer=False):
    """Archivraum vor der Wand: Boden, Seitenwände, Regale mit Ordnern, Betonstaub und Brocken unter dem Loch."""
    be = B.mat("abeton", (.36, .36, .36), .85, 0, rauschen=(1, 1, 1), skala=3.0, beule=.3)
    bo = B.mat("aboden", (.2, .2, .2), .5, 0, rauschen=(1, 1, 1), skala=2.0)
    B.quader("ab", -1.2, 3.3, -5.2, -B.WAND, -.2, 0, bo)
    B.quader("ad", -1.2, 3.3, -5.2, -B.WAND, B.H, B.H + .2, be)
    B.quader("al", -1.4, -1.2, -5.2, -B.WAND, 0, B.H, be)
    B.quader("ar", 3.2, 3.4, -5.2, -B.WAND, 0, B.H, be)
    rng = B.zufall(21)
    reg = B.mat("regal", (.3, .3, .3), .45, .7)
    pap = [B.mat(f"ordner{k}", (c, c, c), .7) for k, c in enumerate((.10, .22, .42, .6))]
    for x0, x1 in ((-1.18, -.78), (2.78, 3.18)):
        for y in np.arange(-4.6, -.7, 1.0):
            for z in np.arange(.08, 2.3, .38):
                B.quader("b", x0, x1, y, y + .96, z, z + .02, reg)
                yy = y + .03
                while yy < y + .88:
                    d = rng.uniform(.045, .085)
                    if rng.random() < .9:
                        B.quader("o", x0 + .05, x1 - .05, yy, yy + d - .004, z + .02, z + .02 + rng.uniform(.27, .32), pap[rng.integers(4)])
                    yy += d
            for x in (x0, x1 - .03):
                B.quader("p", x, x + .03, y, y + .03, 0, 2.35, reg)
    # Brocken und Staub
    n = 5000
    lx, lz, r = B.LOCH
    x = lx + rng.normal(0, .46, n); y = -B.WAND - np.abs(rng.normal(0, .42, n)) - .02
    s = np.abs(rng.normal(0, .0045, n)) + .0015
    s[:140] = rng.uniform(.010, .030, 140)
    v, f = B.quader_vf(-1, 1, -1, 1, -1, 1)
    S = np.zeros((n, 4, 4)); S[:, 0, 0] = s * rng.uniform(.6, 1.4, n); S[:, 1, 1] = s * rng.uniform(.6, 1.4, n); S[:, 2, 2] = s * rng.uniform(.4, 1, n); S[:, 3, 3] = 1
    h = np.exp(-((x - lx) ** 2 + (y + B.WAND) ** 2) / .10) * .11
    B.verteilt("brocken", v, f, B._schieb(np.c_[x, y, h * rng.random(n) + s * .4]) @ B._dreh("z", rng.uniform(0, 6, n)) @ B._dreh("x", rng.uniform(0, 1.5, n)) @ S, be)
    # ausgebohrter Betonkern liegt am Boden
    kern = B.mat("kern", (.5, .5, .5), .7, 0, rauschen=(1, 1, 1), skala=14, beule=.4)
    B.zylinder("kern", r - .012, .44, kern, (lx - .72, -B.WAND - .42, r - .01), "Y", 64)


def loch():
    zimmer(None); licht(1.2)
    archiv()
    lx, lz, r = B.LOCH
    B.lampe((lx - .9, -3.0, 1.9), (lx + .1, -.5, .8), 260, .06, art="SPOT", winkel=58)
    B.lampe((lx + 1.0, -1.1, .25), (lx, -.5, 1.2), 14, .05, art="SPOT", winkel=95)
    B.kamera((lx + .10, -2.15, 1.18), (lx, -.5, 1.0), 26)


def durch():
    """Blick unmittelbar vor dem Loch in den Tresorraum."""
    zimmer(None); licht(1.2)
    archiv()
    lx, lz, r = B.LOCH
    B.lampe((lx - .3, -1.9, 1.5), (lx, -.5, 1.0), 110, .05, art="SPOT", winkel=70)
    B.kamera((lx + .03, -.98, 1.07), (lx, 1.0, 1.0), 26)


def oben():
    """Aufsicht ohne Decke: der ganze Raum mit Regal, offenen Fächern und dem Loch."""
    B.leer()
    B.raum(decke=False)
    B.faecher(grad())
    B.truemmer(9000, GAENGE, kassetten=260, dosen=300)
    for x in (MITTE_L, MITTE_R):
        for y in (1.6, 4.4, 7.2, 10.0):
            B.lampe((x, y, 3.2), (x, y, 0), 60, .3, 1.4)
    B.kamera((0, 5.75, 17.5), (0, 5.751, 0), 45)


WEG = [(-6.6, -25.2, .15), (-5.6, -21.0, .15), (-1.0, -17.6, .15), (1.55, -14.6, .15), (1.6, -10.2, .15), (1.6, -5.4, .15), (1.52, -2.4, .6), (1.52, -.25, 1.02), (1.52, 1.2, 1.0), (1.52, 7.5, .3)]
ORTE = {"garage": (-3.4, -19.5, 0), "tuer": (1.6, -10.15, 1.2), "melder": (2.35, -7.6, 1.3), "archiv": (1.0, -3.2, 0), "wand": (1.52, -.5, 1.02), "tresor": (0, 6, 2.4), "kombi": (-4.6, -13.4, .8), "schranke": (-8.0, -23.6, 1.0)}


def auto(x, y, w, farbe, laenge=4.7, breite=1.85, hoehe=1.42, kasten=False, name="auto"):
    """Einfaches Auto aus Querschnitten: Karosserie, Kabine, Räder."""
    lack = B.mat(name + "lack", farbe, .22, .3)
    glas = B.mat(name + "glas", (.02, .02, .02), .08, .2)
    gummi = B.mat(name + "gummi", (.015, .015, .015), .7)
    L, W2 = laenge / 2, breite / 2
    teile = []
    o = B.quader(name, -W2, W2, -L, L, .28, .88, lack, .14); teile.append(o)
    if kasten:
        teile.append(B.quader(name + "k", -W2 + .04, W2 - .04, -L + .05, L - 1.1, .8, hoehe + .35, lack, .1))
        teile.append(B.quader(name + "g", -W2 + .10, W2 - .10, L - 1.15, L - .75, .86, hoehe + .15, glas, .12))
    else:
        v = np.array([(-W2 + .10, -L + .25, .86), (W2 - .10, -L + .25, .86), (W2 - .10, L - 1.25, .86), (-W2 + .10, L - 1.25, .86),
                      (-W2 + .26, -L + .62, hoehe), (W2 - .26, -L + .62, hoehe), (W2 - .26, L - 2.15, hoehe), (-W2 + .26, L - 2.15, hoehe)])
        teile.append(B.netz(name + "kab", v, [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], glas))
        teile.append(B.quader(name + "d", -W2 + .25, W2 - .25, -L + .60, L - 2.12, hoehe - .02, hoehe + .03, lack, .02))
    for sx in (-1, 1):
        for sy in (-1, 1):
            teile.append(B.zylinder(name + "r", .33, .24, gummi, (sx * (W2 - .1), sy * (L - .85), .33), "X", 24))
    li = B.mat(name + "licht", (1, 1, 1), .2, 0, leuchten=5)
    for sx in (-1, 1):
        teile.append(B.quader(name + "s", sx * (W2 - .32) - .2, sx * (W2 - .32) + .2, L - .02, L + .02, .62, .74, li))
    c, s_ = math.cos(w), math.sin(w)
    for o in teile:
        o.location = (x + c * o.location.x - s_ * o.location.y, y + s_ * o.location.x + c * o.location.y, o.location.z)
        o.rotation_euler = (0, 0, w)
    return teile


def haus():
    """Schnittmodell des Kellergeschosses von schräg oben (Schema): Garage, Tür, Gang, Archivraum, Wand, Tresorraum."""
    B.leer()
    B.raum(decke=False, vorn=False)
    B.faecher(np.zeros(B.ANZAHL))
    schnitt = B.mat("schnitt", (.78, .78, .78), .6)
    putz = B.mat("putz", (.30, .30, .30), .8, 0, rauschen=(1, 1, 1), skala=2)
    bo = B.mat("gboden", (.10, .10, .10), .45, 0, rauschen=(1, 1, 1), skala=1.2)
    bo2 = B.mat("fboden", (.24, .24, .24), .5, 0, rauschen=(1, 1, 1), skala=1.6)
    linie = B.mat("linie", (.7, .7, .7), .6)

    def mauer(x0, x1, y0, y1, h=1.15):
        B.quader("m", x0, x1, y0, y1, 0, h, putz)
        B.quader("mt", x0 - .01, x1 + .01, y0 - .01, y1 + .01, h, h + .03, schnitt)
    B.quader("grund", -30, 30, -40, 26, -.6, -.32, B.mat("erde", (.03, .03, .03), .9))
    B.quader("gb", -9.6, 7.0, -26.4, -10, -.3, 0, bo)
    B.quader("fb", .3, 2.9, -10, -5.2, -.3, .0, bo2)
    B.quader("ab2", -1.5, 3.5, -5.3, 0, -.3, .0, bo2)
    # Garage
    mauer(-9.9, -9.6, -26.7, -9.7); mauer(7.0, 7.3, -26.7, -9.7); mauer(-3.4, 7.3, -26.7, -26.4); mauer(-9.9, .75, -10, -9.7); mauer(2.45, 7.3, -10, -9.7)
    # Gang, Archiv
    mauer(.45, .75, -9.7, -5.3); mauer(2.45, 2.75, -9.7, -5.3); mauer(-1.5, .75, -5.5, -5.2); mauer(2.45, 3.5, -5.5, -5.2)
    mauer(-1.5, -1.2, -5.2, -.5); mauer(3.2, 3.5, -5.2, -.5)
    # Tresorraum: dicke Wände außen
    k = .4
    for a in ((-B.B / 2 - k - .5, -B.B / 2 - k, -.5, B.T + k + .5), (B.B / 2 + k, B.B / 2 + k + .5, -.5, B.T + k + .5), (-B.B / 2 - k, B.B / 2 + k, B.T + k, B.T + k + .5)):
        mauer(*a, h=2.75)
    w = B.wand_mit_loch(putz, x0=-B.B / 2 - k, x1=B.B / 2 + k, z1=1.75)
    B.quader("wt", -B.B / 2 - k, B.B / 2 + k, -B.WAND, 0, 1.75, 1.78, schnitt)
    # Stellplätze, Pfeiler, Autos
    rng = B.zufall(4)
    for sy, yr in ((-1, -23.6), (1, -13.0)):
        for i in range(7):
            x = -1.6 + i * 2.6 if sy < 0 else -9.0 + i * 2.6
            if x > 6.8 or (sy > 0 and .2 < x < 3.4):
                continue
            B.quader("li", x - .05, x + .05, yr - 2.4, yr + 2.4, .0, .012, linie)
    for x in (-5.2, 3.6):
        for y in (-20.6, -16.2):
            B.quader("pf", x - .3, x + .3, y - .3, y + .3, 0, 1.15, putz); B.quader("pt", x - .31, x + .31, y - .31, y + .31, 1.15, 1.18, schnitt)
    for i, (x, y, f, ks) in enumerate(((-.35, -23.6, .42, 0), (2.3, -23.7, .18, 0), (4.9, -23.5, .6, 0), (5.5, -12.9, .33, 0))):
        auto(x, y, 0 if y < -20 else math.pi, (f, f, f), kasten=ks, name=f"a{i}")
    auto(-4.7, -13.2, math.pi, (.012, .012, .012), 4.95, 1.92, 1.42, name="kombi")
    auto(-7.4, -13.2, math.pi, (.85, .85, .85), 4.5, 1.9, 1.75, kasten=True, name="transporter")
    # Schranke an der Einfahrt
    B.quader("sch", -9.2, -8.9, -23.8, -23.5, 0, 1.1, linie)
    B.zylinder("arm", .06, 4.6, linie, (-6.6, -23.65, 1.0), "X", 12)
    # Regale im Archiv, Tür (offen), Bewegungsmelder
    reg = B.mat("regal", (.42, .42, .42), .5, .4)
    for y in np.arange(-4.7, -1.0, 1.0):
        for x0, x1 in ((-1.15, -.65), (2.65, 3.15)):
            for z in (.05, .42, .8):
                B.quader("r", x0, x1, y, y + .9, z, z + .3, reg)
    t = B.quader("tuer", 0, 1.62, -.05, .05, 0, 1.15, B.mat("tuerblatt", (.55, .55, .55), .4, .6)); t.location = (.78, -9.85, 0); t.rotation_euler = (0, 0, math.radians(68))
    B.quader("mel", 2.32, 2.45, -7.7, -7.5, .98, 1.14, B.mat("melder", (1, 1, 1), .4, 0, leuchten=1.5))
    # Licht: weich von oben, hell im Tresorraum, Lichtkegel in der Garage
    B.lampe((-14, -26, 26), (0, -8, 0), 5200, 5)
    for x in (MITTE_L, MITTE_R):
        for y in (2, 6, 10):
            B.lampe((x, y, 3.0), (x, y, 0), 60, .3, 1.6)
    B.lampe((1.6, -3, 3.2), (1.5, -2.6, 0), 90, .5)
    B.lampe((1.6, -7.5, 3.0), (1.6, -7.5, 0), 45, .4)
    for x, y in ((-5, -18.5), (3, -18.5)):
        B.lampe((x, y, 4.2), (x, y, 0), 190, .4, 2)
    c = B.kamera((8.1, -44.6, 40), (-1.25, -10.5, 0), 50)
    c.data.type = "ORTHO"; c.data.ortho_scale = 41; c.data.shift_y = .115


ALLE = {k: v for k, v in globals().items() if callable(v) and k in ("zu", "auf", "nah_zu", "nah_auf", "boden", "ende", "loch", "durch", "oben", "haus")}
if __name__ == "__main__":
    namen = sys.argv[1].split(",") if sys.argv[1] != "alle" else list(ALLE)
    b, h, n = (int(x) for x in sys.argv[2:5]) if len(sys.argv) > 4 else (1080, 1920, 24)
    ordner = sys.argv[5] if len(sys.argv) > 5 else os.path.join(B.HERE, "bild")
    os.makedirs(ordner, exist_ok=True)
    for k in namen:
        t = time.time()
        ALLE[k]()
        t1 = time.time()
        B.rendern(os.path.join(ordner, k + ".png"), b, h, n, int(os.environ.get("THREADS", 0)))
        t2 = time.time()
        if n > 8:
            B.tiefe(os.path.join(ordner, k + ".npy"))
        lx, lz, r = B.LOCH
        json.dump({"loch": B.punkt2d((lx, -B.WAND, lz)), "loch_rand": B.punkt2d((lx + r, -B.WAND, lz)),
                   "weg": [B.punkt2d(q) for q in WEG], "orte": {a: B.punkt2d(q) for a, q in ORTE.items()}}, open(os.path.join(ordner, k + ".json"), "w"))
        print(f"{k}: Aufbau {t1 - t:.1f} s, Bild {t2 - t1:.1f} s, Tiefe {time.time() - t2:.1f} s", flush=True)
