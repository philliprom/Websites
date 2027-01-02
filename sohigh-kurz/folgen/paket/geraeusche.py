"""Geräusche „Selbst verschickt“: Scanner, Klappen, Wurf, Klirren, Klingel, Lawine. Nur, was man sieht."""
from klang import *                                         # noqa: F401,F403

_norm = norm                                                # noqa: F405


def norm(x, db, leiser=4.0):
    """Alle Geräusche dieser Folge um `leiser` dB zurücknehmen (gemessen: sonst zu laut gegen die Stimme)."""
    return _norm(x, db - leiser)

RAUM = {"oma": ("zimmer", 0.05, -17.0), "nachbar": ("zimmer", 0.05, -17.0)}


def laufband(a, b, db=-33):
    """Förderband: leises, gleichmäßiges Brummen mit Rollenklackern."""
    d = max(0.25, b - a)
    y = brummen(d, 84.0)
    k, m = np.arange(len(y)) / SR, len(y) / SR
    put(fx, norm(y * np.minimum(1, k / 0.06) * np.minimum(1, np.maximum(0, m - k) / 0.08), db), a, 1.0, 0.0)
    put(fx, norm(rascheln(d, 16), db - 1), a, 1.0, 0.2)


def dazu():
    t0, t1 = (lambda i: SH[i]["t0"]), (lambda i: SH[i]["t1"])
    put(fx, norm(wusch(0.55), -20), 0.0, 1.0, 0.0)                                  # du fliegst
    put(fx, norm(plumps(0.30), -21), 0.62, 1.0, 0.4)                                # ein Paket landet
    laufband(t0("01b_scan"), t1("01b_scan"))
    put(fx, norm(ding(1976, 0.30), -17), W("p01", 9) - 0.01, 1.0, 0.0)              # PIEP
    put(fx, norm(muenze(), -26), W("p02", 9) + 0.05, 1.0, -0.2)                     # Automat
    put(fx, norm(ding(1318, 0.5), -24), W("p02", 13), 1.0, 0.1)                     # Idee
    a = W("p03", 1) + 0.26
    for k in range(4):                                                             # Klappen: klapp, klapp, klapp, klapp
        put(fx, norm(stempel(), -20 - 0.6 * k), a + 0.09 * k + 0.10, 1.0, (-0.2, 0.2, 0.0, 0.0)[k])
    put(fx, norm(klebeband(0.34), -24), t0("03b_aufkleber"), 1.0, 0.1)
    put(fx, norm(stempel(), -18), W("p03", 4) + 0.03, 1.0, 0.0)
    laufband(t0("04a_band"), t1("04a_band"), -32)
    put(fx, norm(wusch(0.34), -20), t0("04b_rutsche"), 1.0, 0.0)
    put(fx, norm(wusch(0.36), -19), t0("04c_freiflug"), 1.0, 0.2)
    los = W("p04", 10) - 0.02
    an = min(t1("04e_werfen") - 0.22, los + 0.46)
    put(fx, norm(wusch(0.42), -19), los, 1.0, 0.0)
    put(fx, norm(plumps(0.45), -14), an, 1.0, 0.0)
    put(fx, norm(klirr(0.6, 0.9), -21), an + 0.05, 1.0, 0.1)                        # so viel zu „zerbrechlich“
    put(fx, norm(hall(dingdong(), "zimmer", 0.15), -18), W("p05", 1) - 0.06, 1.0, 0.1)
    put(fx, norm(tuer_auf(), -24), W("p05", 9) - 0.20, 1.0, 0.3)
    put(fx, norm(wusch(0.30), -24), W("p05", 9) + 0.28, 1.0, 0.2)
    put(fx, norm(plumps(0.35), -18), W("p05", 12) + 0.24, 1.0, 0.3)                 # Tür zu
    a = E("n01") + 0.04                                                            # Lawine
    for k, (d, db) in enumerate(((0.10, -21), (0.19, -19), (0.27, -18), (0.34, -16), (0.43, -14), (0.52, -18), (0.62, -20), (0.73, -22))):
        put(fx, norm(plumps(0.40), db, 2.0), a + d, 1.0, (-0.3, 0.2, -0.1, 0.3, 0.0, -0.3, 0.2, 0.0)[k])
    put(fx, norm(rascheln(0.7, 40), -23, 2.0), a + 0.08, 1.0, 0.0)
    put(fx, norm(klirr(0.5, 0.8), -25, 2.0), a + 0.66, 1.0, 0.2)
    raumluft(-47)
