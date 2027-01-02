"""Geräusche „Papa aus dem Fenster geworfen“: Fall, Fenster, Landung, Müllwagen. Nur, was man sieht, und alles leise unter der Stimme."""
from klang import *                                         # noqa: F401,F403

_norm = norm


def norm(x, db, leiser=3.0):
    """Alle Geräusche dieser Folge etwas leiser, damit die Stimme vorn bleibt."""
    return _norm(x, db - leiser)


RAUM = {"mama": ("zimmer", 0.05, -17.2)}


def pfeifen(dur, f0, f1):
    """Fallendes Pfeifen wie im Zeichentrick."""
    t = np.arange(int(dur * SR)) / SR
    f = f0 * (f1 / f0) ** (t / dur) * (1 + 0.012 * np.sin(2 * np.pi * 7 * t))
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.minimum(1, t / 0.04) * np.minimum(1, (dur - t) / 0.08)


def verlauf(x, von, bis, pot=1.0):
    """Lautstärke gleichmäßig von `von` nach `bis` ziehen."""
    return x * np.linspace(von, bis, len(x)) ** pot


def hupe(dur=0.13):
    t = np.arange(int(dur * SR)) / SR
    x = sum(np.sign(np.sin(2 * np.pi * f * t)) * 0.3 + np.sin(2 * np.pi * f * t) for f in (370.0, 466.2))
    return bp(x, 250, 2600) * np.minimum(1, t / 0.01) * np.minimum(1, (dur - t) / 0.03)


def dazu():
    t0, t1 = (lambda i: SH[i]["t0"]), (lambda i: SH[i]["t1"])
    put(fx, norm(wusch(0.55), -21), 0.02, 1.0, 0.0)                                 # Papa kommt angeflogen
    put(fx, norm(rascheln(0.9), -28), 0.05, 1.0, 0.1)
    put(fx, norm(wusch(0.30), -23), t0("01b_fenster") + 0.02, 1.0, -0.4)
    a, b = t0("01c_tief"), t1("01c_tief")
    put(fx, norm(hall(pfeifen(b - a, 1250, 520), "draussen", 0.12), -27), a, 1.0, 0.0)
    put(fx, norm(rascheln(0.5), -30), t0("02a_tag37") + 0.30, 1.0, 0.3)             # Nadeln
    put(fx, norm(rascheln(t1("02b_raus") - t0("02b_raus")), -28), t0("02b_raus"), 1.0, 0.0)
    put(fx, norm(tuer_auf(), -23), W("p02", 11) - 0.10, 1.0, 0.0)                   # Fenster auf
    t = W("p02", 13)
    put(fx, norm(plumps(0.20), -19), t - 0.02, 1.0, 0.0)                            # zack
    put(fx, norm(wusch(0.40), -20), t + 0.02, 1.0, -0.3)
    put(fx, norm(wusch(0.80), -25), t0("03a_fliegt"), 1.0, -0.1)
    a = t1("03b_papa") - 0.34
    put(fx, norm(hall(pfeifen(0.38, 1500, 600), "draussen", 0.10), -25), a, 1.0, 0.0)
    a = t0("04a_gut")                                                               # Landung im Haufen
    put(fx, norm(plumps(0.40), -15), a - 0.02, 1.0, 0.0)
    put(fx, norm(rascheln(0.55), -23), a + 0.02, 1.0, 0.0)
    put(fx, norm(tropfen(), -20), a + 0.34, 1.0, 0.0)                               # Kopf ploppt heraus
    a, b, t = t0("04b_weich"), t1("04b_weich"), t0("04b_weich") + 0.62 * 0.58       # Trampolin
    while t < b - 0.05:
        put(fx, norm(plumps(0.18), -23), t, 1.0, 0.0)
        put(fx, norm(rascheln(0.25), -27), t, 1.0, 0.0)
        t += 0.62
    a, b = t0("05a_kommt"), t1("05a_kommt")                                         # Müllwagen fährt vor und bremst
    put(fx, norm(verlauf(brummen(b - a + 0.1, 58), 0.35, 1.0), -25), a, 1.0, 0.2)
    put(fx, norm(verlauf(bp(rs.randn(int(0.32 * SR)), 1800, 7000), 1, 0, 2), -27), W("p05", 3) + 0.28, 1.0, 0.2)
    a, b, j = t0("05b_alles"), t1("05b_alles"), 0                                   # Bäume fliegen auf die Ladefläche
    while a + 0.27 * j + 0.30 < b:
        put(fx, norm(rascheln(0.20), -26), a + 0.27 * j, 1.0, 0.3 if j % 2 else -0.3)
        put(fx, norm(plumps(0.16), -25), a + 0.27 * j + 0.30, 1.0, 0.1)
        j += 1
    put(fx, norm(klick(), -24), W("p05", 9), 1.0, -0.2)                             # Kugelschreiber
    put(fx, norm(raumluft_wind(t1("06_wo") - t0("06_wo")), -36), t0("06_wo"), 1.0, 0.0)
    a, b = t0("07b_muell"), t1("07b_muell")
    put(fx, norm(verlauf(brummen(b - a, 66), 1.0, 0.55), -25), a, 1.0, 0.0)
    put(fx, norm(hupe(), -26), b - 0.52, 1.0, -0.1)
    put(fx, norm(hupe(), -26), b - 0.32, 1.0, -0.1)
    raumluft(-47)


def raumluft_wind(dur):
    """Leiser Wind durchs offene Fenster."""
    n = int(dur * SR)
    return bp(rs.randn(n), 180, 900) * (0.6 + 0.4 * np.sin(np.linspace(0, 5, n)))
