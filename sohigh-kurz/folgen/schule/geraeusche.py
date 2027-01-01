"""Geräusche „In die Schule eingebrochen“: nur was man sieht (Glas, Schnee, Rütteln, Klingel, Kreide, Sackkarre)."""
from klang import *                                         # noqa: F401,F403

RAUM = {"hausmeister": ("zimmer", 0.05, -17.4)}


def klirr(dur=0.8, hell=1.0):
    """Scheibe zerspringt: harter Schlag, dann viele kleine, hohe Splitter."""
    m = int(dur * SR)
    k = np.arange(m) / SR
    y = bp(rs.randn(m), 1800, 9000) * np.exp(-k * 26) * 1.2 + bp(rs.randn(m), 250, 1400) * np.exp(-k * 48) * 0.9
    for _ in range(26):
        t0 = abs(rs.normal(0.05, 0.16))
        if t0 > dur - 0.1:
            continue
        a = np.maximum(0, k - t0)
        f = rs.uniform(2600, 7800)
        y += np.sin(2 * np.pi * f * a) * np.exp(-a * rs.uniform(16, 42)) * (k >= t0) * rs.uniform(0.10, 0.34) * hell
    return y


def klingel(dur):
    """Elektrische Schulklingel: Klöppel schlägt 21-mal je Sekunde auf eine Glocke."""
    m = int(dur * SR)
    k = np.arange(m) / SR
    ph = (k * 21.0) % 1.0
    g = np.exp(-ph * 2.6)
    y = (np.sin(2 * np.pi * 1480 * k) + 0.55 * np.sin(2 * np.pi * 2290 * k + 0.4) + 0.3 * np.sin(2 * np.pi * 3710 * k + 1.1)) * g
    f = int(0.02 * SR)
    y[:f] *= np.linspace(0, 1, f)
    L = int(0.25 * SR)
    y[-L:] *= np.linspace(1, 0, L) ** 1.5
    return y


def knirsch(dur=0.13):
    m = int(dur * SR)
    y = bp(rs.randn(m), 250, 1400) * np.sin(np.pi * np.arange(m) / m) ** 1.3
    for _ in range(9):
        i = rs.randint(0, max(1, m - 200))
        y[i:i + 160] += bp(rs.randn(160), 1500, 6500) * np.hanning(160) * rs.uniform(0.6, 1.6)
    return y


def ruetteln():
    m = int(0.16 * SR)
    k = np.arange(m) / SR
    return bp(rs.randn(m), 120, 700) * np.exp(-k * 34) + bp(rs.randn(m), 900, 3200) * np.exp(-k * 60) * 0.5


def kreide(dur):
    """Ein Kreidestrich: raues, leicht schwankendes Kratzen."""
    m = int(dur * SR)
    k = np.arange(m) / SR
    u = np.arange(m) / m
    y = bp(rs.randn(m), 1400, 5200) * (0.7 + 0.3 * np.sin(2 * np.pi * 47 * k)) * np.sin(np.pi * np.clip(u * 1.02, 0, 1)) ** 0.5
    y[:int(0.006 * SR)] *= 1.8
    return y


def rollen(dur):
    """Sackkarre rollt über den Hof: leises Rumpeln mit Fugen."""
    m = int(dur * SR)
    k = np.arange(m) / SR
    y = bp(rs.randn(m), 120, 900) * (0.55 + 0.45 * np.abs(np.sin(2 * np.pi * 3.1 * k)))
    t = 0.06
    while t < dur - 0.06:
        i, L = int(t * SR), int(0.05 * SR)
        y[i:i + L] += (bp(rs.randn(L), 400, 2800) * np.exp(-np.arange(L) / SR * 80) * 1.9)[:max(0, m - i)]
        t += 0.21
    f = int(0.05 * SR)
    y[:f] *= np.linspace(0, 1, f)
    y[-f:] *= np.linspace(1, 0, f)
    return y


def dazu():
    put(fx, norm(hall(klirr(0.9), "zimmer", 0.10), -14), 0.0, 1.0, -0.1)
    a, b = SH["02b_sprint"]["t0"], SH["02b_sprint"]["t1"]
    t = a + 0.05
    while t < b - 0.08:
        put(fx, norm(knirsch(0.11), -27), t, 1.0, 0.1)
        t += 0.25
    for j in range(5):
        t = SH["02c_zu"]["t0"] + 0.10 + 0.14 * j
        if t < W("p02", 12) - 0.05:
            put(fx, norm(ruetteln(), -25), t, 1.0, -0.1)
    put(fx, norm(klirr(0.7), -18), SH["02d_fenster"]["t1"] - 0.24, 1.0, 0.1)
    a, b = SH["03_alarm"]["t0"], SH["03_alarm"]["t1"]
    put(fx, norm(hall(klingel(b - a + 0.15), "zimmer", 0.12), -25), a - 0.02, 1.0, 0.3)
    a = SH["05_eins"]["t0"]
    put(fx, norm(kreide(0.26), -27), a + 0.10, 1.0, 0.1)
    put(fx, norm(kreide(0.32), -26), a + 0.48, 1.0, 0.1)
    for j in range(5):
        put(fx, norm(kreide(0.09), -27), W("p05", 6) - 0.34 + 0.08 * j, 1.0, 0.2)
    put(fx, norm(hall(tuer_auf(), "zimmer", 0.10), -22), SH["06a_sonntag"]["t0"] - 0.12, 1.0, 0.35)
    a, b = SH["07b_sitzen"]["t0"], SH["07b_sitzen"]["t1"]
    put(fx, norm(rollen(b - a), -25), a, 1.0, 0.0)
    raumluft(-47)
