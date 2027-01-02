"""Geräusche „Drei Könige ausgeraubt“: Klingel, Lied, Münzen, Tränen, Geschenke, Kreide. Nur, was man sieht."""
from klang import *                                         # noqa: F401,F403

_norm = norm


def norm(x, db, leiser=3.5):
    """Alle Geräusche dieser Folge etwas leiser, damit die Stimme vorn bleibt."""
    return _norm(x, db - leiser)


RAUM = {"kind": ("draussen", 0.05, -17.0)}


def stimmchen(f, dur, seed=0):
    """Gesummter Ton wie von weit weg (Kinderchor, ohne Worte)."""
    t = np.arange(int(dur * SR)) / SR
    vib = 1 + 0.006 * np.sin(2 * np.pi * 5.4 * t + seed)
    ph = 2 * np.pi * np.cumsum(f * vib) / SR
    x = np.sin(ph) + 0.42 * np.sin(2 * ph) + 0.16 * np.sin(3 * ph) + 0.05 * np.sin(4 * ph)
    return x * np.minimum(1, t / 0.05) * np.minimum(1, (dur - t) / 0.07)


def lied(a, b, db=-31):
    """„Ihr Kinderlein, kommet“ (Johann Abraham Peter Schulz, 1794, gemeinfrei), erste Takte, zweistimmig gesummt."""
    h, c, d = 493.9, 523.3, 587.3
    noten = ((d, 0.5), (d, 1), (h, 0.5), (d, 0.5), (d, 1), (h, 0.5), (d, 0.5), (c, 1), (440.0, 0.5), (c, 0.5), (h, 1))
    takt, t = 0.27, a
    for k, (f, n) in enumerate(noten):
        if t + 0.1 > b:
            break
        dur = min(n * takt * 2 * 0.96, b + 0.15 - t)
        put(fx, norm(hall(stimmchen(f, dur, k) + 0.5 * stimmchen(f * 0.7937, dur, k + 2), "draussen", 0.15), db), t, 1.0, -0.1)
        t += n * takt * 2


def dazu():
    t0, t1 = (lambda i: SH[i]["t0"]), (lambda i: SH[i]["t1"])
    put(fx, norm(rascheln(0.5, 40), -26), 0.02, 1.0, 0.3)                           # Scheine
    put(fx, norm(muenze(), -24), 0.10, 1.0, 0.1)
    put(fx, norm(klirr(0.18, 0.8), -27), W("p01", 10) + 0.10, 1.0, -0.3)            # Krone rutscht
    put(fx, norm(hall(dingdong(), "zimmer", 0.15), -19), W("p02", 5), 1.0, 0.0)
    put(fx, norm(tuer_auf(), -22), t0("02c_drei") + 0.03, 1.0, -0.2)
    put(fx, norm(ding(2093, 0.45), -25), W("p02", 12) + 0.02, 1.0, 0.1)
    put(fx, norm(ding(2637, 0.45), -25), W("p02", 13) + 0.02, 1.0, -0.1)
    put(fx, norm(muenze(), -21), W("p02", 16) + 0.05, 1.0, 0.0)
    lied(t0("03a_singen") + 0.02, t1("03a_singen"))
    put(fx, norm(wusch(0.28), -24), W("p03", 4) + 0.02, 1.0, 0.0)
    put(fx, norm(muenze(), -21), W("p03", 4) + 0.34, 1.0, 0.0)
    put(fx, norm(rascheln(0.3, 50), -22), W("p03", 13) + 0.05, 1.0, 0.1)            # Griff in die Kasse
    put(fx, norm(ding(1976, 0.6), -22), W("p03", 15) + 0.02, 1.0, 0.1)
    put(fx, norm(wusch(0.25), -25), W("p04", 1) + 0.02, 1.0, 0.1)
    a, b = t0("05a_weinen"), t1("05a_weinen")                                       # Tränen plätschern
    k = 0
    while a + 0.09 * k < b:
        put(fx, norm(tropfen(), -27 - 2 * (k % 3)), a + 0.09 * k, 1.0, (-0.4, 0.0, 0.4)[k % 3])
        k += 1
    a, n = W("p05", 5) - 0.12, 9                                                    # Geschenke und Kronen landen
    takt = max(0.10, (t1("05b_drauf") - 0.28 - a) / n)
    for j in range(n):
        krone = j in (1, 4, 7)
        put(fx, norm(ding(1568 + 260 * (j // 3), 0.30) if krone else plumps(0.16), -23 if krone else -19), a + takt * j + 0.15, 1.0, 0.0)
    a, b = W("p06", 1), W("p06", 6)                                                 # Kreide quietscht über die Tür
    for j in range(7):
        put(fx, norm(bp(rs.randn(int(0.11 * SR)), 2600, 6200) * np.hanning(int(0.11 * SR)), -25), a + (b - a) * j / 7, 1.0, 0.1)
    put(fx, norm(ding(1318, 0.35), -22), W("p06", 9) + 0.38, 1.0, 0.1)              # verbunden
    put(fx, norm(ding(1976, 0.5), -21), W("p06", 9) + 0.50, 1.0, 0.1)
    raumluft(-47)
