"""Geräusche „Chef gefeuert“: Stempel, Aufzug, Applaus, Pizzakartons. Nur, was man sieht."""
from klang import *                                         # noqa: F401,F403

RAUM = {"chef": ("zimmer", 0.05, -17.0), "kollegin": ("zimmer", 0.04, -17.4)}


def dazu():
    t0, t1 = (lambda i: SH[i]["t0"]), (lambda i: SH[i]["t1"])
    put(fx, norm(stempel(), -12), 0.08, 1.0, -0.1)                        # BAMM auf die Stirn
    put(fx, norm(rascheln(0.9), -27), 0.16, 1.0, 0.1)
    put(fx, norm(ding(1318, 0.9), -24), t0("02a_tag35") - 0.04, 1.0, 0.0) # Aufzug
    put(fx, norm(wusch(0.45), -28), t0("02a_tag35") + 0.02, 1.0, 0.0)
    schritte(t0("02b_buero"), t1("02b_buero"), -27, 0.27)
    a, b = t0("02d_dreht"), t1("02d_dreht")                               # Karussell auf dem Chefsessel
    for j, x in enumerate((0.02, 0.34, 0.72, 1.16)):
        if a + x < b - 0.25:
            put(fx, norm(wusch(0.34), -24 - 1.5 * j), a + x, 1.0, 0.3 if j % 2 else -0.3)
    for j in range(4):                                                    # Finger auf der Uhr
        put(fx, norm(klick(), -22), t0("03_spaet") + 0.10 + 0.20 * j, 1.0, 0.1)
    put(fx, norm(stempel(), -13), W("p03", 5) + 0.06, 1.0, 0.0)
    schritte(t0("05a_pflanze") + 0.05, t1("05a_pflanze"), -28, 0.42)
    a = t0("05b_geht")
    put(fx, norm(wusch(0.5), -27), a + 0.05, 1.0, 0.0)
    put(fx, norm(ding(988, 0.8), -26), t1("05b_geht") - 0.10, 1.0, 0.0)
    a, b = t0("05d_klatschen"), t1("05d_klatschen")
    put(fx, norm(applaus(b - a + 0.25, 11, 4), -25), a + 0.02, 1.0, 0.0)
    a, b = t0("06a_urlaub"), t1("06a_urlaub")
    put(fx, norm(wusch(0.3), -24), a, 1.0, 0.0)
    a, b = t0("06b_geld"), t1("06b_geld")
    put(fx, norm(rascheln(b - a + 0.1), -25), a, 1.0, 0.0)
    a, b = t0("06c_pizza"), t1("06c_pizza")
    for j in range(9):
        if a + 0.15 + 0.105 * j < b:
            put(fx, norm(plumps(0.20), -24 + 0.3 * j), a + 0.13 + 0.105 * j, 1.0, 0.0)
    a, b = t0("06d_tragen"), t1("06d_tragen")
    put(fx, norm(applaus(b - a, 9, 7), -27), a, 1.0, 0.0)
    a = t0("07_wer")                                                      # leiser im Hintergrund, bis alle stutzen
    put(fx, norm(applaus(max(0.4, W("k01", 2) - a), 4, 9), -32), a, 1.0, 0.3)
    a = t0("08b_nicht")
    put(fx, norm(applaus(0.45, 3, 12), -29), a, 1.0, -0.2)
    a, b = t0("08c_klo"), t1("08c_klo")
    put(fx, norm(tuer_auf(), -22), a + 0.05, 1.0, -0.2)
    put(fx, norm(applaus(b - W("p06", 10) + 0.1, 11, 15), -24), W("p06", 10) - 0.02, 1.0, 0.0)
    raumluft(-47)
