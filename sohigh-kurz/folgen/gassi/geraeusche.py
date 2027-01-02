"""Geräusche „Mit dem Staubsauger Gassi“: das Brummen, Blätter, Poff, Bonk. Nur, was man sieht."""
from klang import *                                         # noqa: F401,F403

_norm = norm                                                # noqa: F405


def norm(x, db, leiser=3.0):
    """Alle Geräusche dieser Folge um `leiser` dB zurücknehmen (gemessen: sonst zu laut gegen die Stimme)."""
    return _norm(x, db - leiser)

RAUM = {"frau": ("draussen", 0.05, -17.0), "mama": ("zimmer", 0.05, -17.2)}


def motor(a, b, db, f0=122.0, pan=0.0):
    """Sauger läuft von a bis b, weich ein- und ausgeblendet."""
    y = brummen(max(0.25, b - a), f0)
    k, m = np.arange(len(y)) / SR, len(y) / SR
    put(fx, norm(y * np.minimum(1, k / 0.08) * np.minimum(1, np.maximum(0, m - k) / 0.10), db), a, 1.0, pan)


def dazu():
    t0, t1 = (lambda i: SH[i]["t0"]), (lambda i: SH[i]["t1"])
    motor(0.0, t1("01a_high"), -27)
    schritte(0.05, t1("01a_high"), -29, 0.27)
    motor(t0("01b_gassi"), t1("01b_gassi"), -28, 136.0, 0.2)
    put(fx, norm(rascheln(t1("01b_gassi") - t0("01b_gassi"), 40), -28), t0("01b_gassi"), 1.0, -0.2)      # Latschen rutschen durch den Schnee
    a = W("p02", 11)
    motor(a, t1("02c_brummt"), -20, 118.0)
    motor(t0("03_rasse"), t1("03_rasse"), -35)
    a, b = t0("04b_blaetter"), t1("04b_blaetter")
    motor(a, b, -28)
    put(fx, norm(rascheln(b - a, 34), -24), a, 1.0, 0.1)
    a, b = t0("04c_boeller"), t1("04c_boeller")
    motor(a, b, -29)
    put(fx, norm(klirr(0.35, 0.3), -30), a + 0.05, 1.0, 0.1)
    put(fx, norm(plumps(0.45), -15), a + 0.24, 1.0, 0.0)                  # Poff
    a, b = t0("04d_handschuh"), t1("04d_handschuh")
    motor(a, b, -28, 96.0)                                                # verschluckt sich: tiefer
    a = W("p04", 4)
    motor(t0("05a_haeufchen"), t1("05a_haeufchen"), -33)
    put(fx, norm(blubber(0.28, 9), -24), a + 0.0, 1.0, 0.1)
    put(fx, norm(rascheln(0.45, 40), -25), W("p04", 11) - 0.10, 1.0, 0.0) # Tüte drüber
    a, b = t0("05d_gehoert"), t1("05d_gehoert")
    put(fx, norm(applaus(b - a, 1, 5), -27), a, 1.0, -0.4)
    motor(t0("06a_baeume"), t1("06a_baeume"), -31)
    a, b = t0("06b_rammt"), t1("06b_rammt")
    motor(a, b, -30)
    j = 0
    while a + 0.13 + 0.30 * j < b - 0.05:
        put(fx, norm(plumps(0.22), -17 - 1.0 * j), a + 0.13 + 0.30 * j, 1.0, 0.2)
        j += 1
    put(fx, norm(platsch(0.5), -20), a + 0.13 + 0.30 + 0.10 + 0.34, 1.0, -0.1)      # Schnee vom Baum
    motor(t0("07_wo"), t1("07_wo"), -36)
    a = t0("08a_station")
    put(fx, norm(ding(1568, 0.5), -22), a + 0.55, 1.0, 0.0)
    put(fx, norm(ding(2093, 0.7), -20), W("p06", 7) - 0.04, 1.0, 0.0)     # Ladestation piept
    raumluft(-47)
