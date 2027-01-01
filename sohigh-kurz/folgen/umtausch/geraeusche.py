"""Geräusche „Oma umgetauscht“: wenige und leise, nur was man im Bild sieht (Kassenscanner, Kasse, Wagen, Münzen)."""
from klang import *                                         # noqa: F401,F403

RAUM = {"verkaeuferin": ("zimmer", 0.05, -17.6), "oma": ("zimmer", 0.05, -17.4)}


def piep():
    """Kassenscanner: kurzer, sauberer Ton."""
    m = int(0.11 * SR)
    k = np.arange(m) / SR
    return (np.sin(2 * np.pi * 1960 * k) + 0.18 * np.sin(2 * np.pi * 3920 * k)) * np.minimum(1, k / 0.004) * np.minimum(1, (0.11 - k) / 0.02)


def kasse():
    """Registrierkasse: zwei helle Glöckchen, dazu die Schublade."""
    m = int(0.9 * SR)
    k = np.arange(m) / SR
    y = np.zeros(m)
    for t0, f in ((0.0, 1975), (0.085, 2637)):
        a = np.maximum(0, k - t0)
        y += sum(np.sin(2 * np.pi * f * q * a) * g for q, g in ((1, 1.0), (2.01, .35), (2.99, .18))) * np.exp(-a * 7.5) * (k >= t0)
    y += bp(rs.randn(m), 300, 1600) * np.exp(-((k - 0.05) / 0.03) ** 2) * 1.3
    return y


def rollen(dur):
    """Einkaufswagen rollt über Fliesen: leises Rattern mit Fugenschlägen."""
    m = int(dur * SR)
    k = np.arange(m) / SR
    y = bp(rs.randn(m), 180, 1500) * (0.55 + 0.45 * np.abs(np.sin(2 * np.pi * 4.2 * k)))
    t = 0.05
    while t < dur - 0.05:
        i = int(t * SR)
        L = int(0.05 * SR)
        q = bp(rs.randn(L), 500, 3800) * np.exp(-np.arange(L) / SR * 90) * 2.2
        y[i:i + L] += q[:max(0, m - i)]
        t += 0.17
    f = int(0.06 * SR)
    y[:f] *= np.linspace(0, 1, f)
    y[-f:] *= np.linspace(1, 0, f)
    return y


def muenze():
    m = int(0.28 * SR)
    k = np.arange(m) / SR
    f = rs.uniform(3300, 5200)
    return sum(np.sin(2 * np.pi * f * q * k) * g for q, g in ((1, 1.0), (1.47, .6), (2.13, .35))) * np.exp(-k * 20)


def dazu():
    put(fx, norm(piep(), -27), W("p01", 9), 1.0, 0.25)
    a, b = SH["02b_schleppen"]["t0"], SH["02b_schleppen"]["t1"]
    schritte(a + 0.08, b - 0.1, -35, 0.27)
    put(fx, norm(kasse(), -27), W("p04", 2), 1.0, 0.2)
    put(fx, norm(wusch(0.4), -35), SH["07a_umdrehen"]["t0"] + 0.25, 1.0, 0.0)
    a, b = SH["08b_wagen"]["t0"], SH["08b_wagen"]["t1"]
    put(fx, norm(rollen(b - a), -31), a, 1.0, 0.0)
    a, b = SH["08c_gewinn"]["t0"], SH["08c_gewinn"]["t1"]
    for j in range(9):
        t = a + 0.12 + 0.11 * j
        if t < b - 0.1:
            put(fx, norm(muenze(), -36 + rs.uniform(-3, 1)), t, 1.0, (-0.4, 0.3, 0.0, 0.5, -0.2)[j % 5])
    raumluft(-47)
