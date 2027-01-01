"""Geräusche „Einem Fremden das Leben gerettet“: wenige, nur was man im Bild sieht (Schnee, Zischen, Tropfen, Möhre).

Pegel wie in den gut gelaufenen Folgen vom Dezember (S2F1, S2F2): Akzente um −30 dB je Zehntelsekunde, meist in den Sprechlücken,
insgesamt um −45 dB (Stimme −22 dB). Prüfen mit pruefen/geraeuschpegel.py."""
from klang import *                                         # noqa: F401,F403

RAUM = {"kind": ("zimmer", 0.05, -17.2)}


def knirsch(dur=0.13):
    """Schnee wird zusammengedrückt: dumpf mit feinem Knistern."""
    m = int(dur * SR)
    k = np.arange(m) / SR
    y = bp(rs.randn(m), 250, 1400) * np.sin(np.pi * np.arange(m) / m) ** 1.3
    for _ in range(9):
        i = rs.randint(0, max(1, m - 200))
        y[i:i + 160] += bp(rs.randn(160), 1500, 6500) * np.hanning(160) * rs.uniform(0.6, 1.6)
    return y


def knack(hell=1.0):
    """Biss in eine rohe Möhre: ein harter Bruch, dann kleine Nachbrüche."""
    m = int(0.24 * SR)
    k = np.arange(m) / SR
    y = bp(rs.randn(m), 700, 7000) * np.exp(-k * 70) * 1.4 + bp(rs.randn(m), 200, 900) * np.exp(-k * 55)
    for t0, g in ((0.028, .8), (0.055, .55), (0.083, .6), (0.12, .35), (0.16, .22)):
        i, L = int(t0 * SR), int(0.02 * SR)
        y[i:i + L] += bp(rs.randn(L), 1400, 8000) * np.exp(-np.arange(L) / SR * 260) * g * 1.6
    return y * hell


def kau():
    """Ein Kauschlag: gedämpftes Knuspern."""
    m = int(0.13 * SR)
    k = np.arange(m) / SR
    y = bp(rs.randn(m), 500, 3200) * np.exp(-k * 38) * np.minimum(1, k / 0.006)
    for _ in range(5):
        i, L = rs.randint(0, int(0.08 * SR)), int(0.012 * SR)
        y[i:i + L] += bp(rs.randn(L), 1200, 5000) * np.hanning(L) * rs.uniform(0.5, 1.2)
    return y


def zischen(dur):
    """Schnee an der heißen Heizung."""
    m = int(dur * SR)
    u = np.arange(m) / m
    return bp(rs.randn(m), 2400, 8000) * np.minimum(1, u / 0.08) * (1 - u) ** 0.8 * (0.8 + 0.2 * np.sin(2 * np.pi * 9 * np.arange(m) / SR))


def platsch(dur=0.5, tief=True):
    """Nasser Matsch sackt zusammen."""
    m = int(dur * SR)
    k = np.arange(m) / SR
    y = bp(rs.randn(m), 180, 1300) * np.exp(-((k - 0.10) / 0.07) ** 2) * 1.5
    y += bp(rs.randn(m), 900, 4200) * np.exp(-((k - 0.16) / 0.09) ** 2) * 0.7
    for t0 in (0.22, 0.30, 0.36):
        q = tropfen() * 0.35
        i = int(t0 * SR)
        y[i:i + len(q)] += q[:max(0, m - i)]
    return y


def dazu():
    a, b = SH["01a_high"]["t0"], W("p01", 11) - 0.1                      # Herzmassage
    t = a + 0.10
    while t < b:
        put(fx, norm(knirsch(), -18), t, 1.0, 0.0)
        t += 1 / 2.7
    a, b = SH["02b_garten"]["t0"], SH["02d_blass"]["t1"]                 # draußen: leiser Wind
    m = int((b - a) * SR)
    u = np.arange(m) / SR
    wind = bp(rs.randn(m), 180, 900) * (0.6 + 0.4 * np.sin(2 * np.pi * 0.45 * u + 0.6)) * np.minimum(1, u / 0.25) * np.minimum(1, (b - a - u) / 0.25)
    put(fx, norm(wind, -30), a)
    a, b = SH["03a_rein"]["t0"], SH["03a_rein"]["t1"]
    schritte(a + 0.06, b - 0.08, -26, 0.24)
    put(fx, norm(zischen(1.2), -26), SH["03b_heizung"]["t0"] + 0.1, 1.0, 0.1)
    put(fx, norm(wusch(0.35), -24), SH["03c_decke"]["t0"] + 0.02, 1.0, 0.0)
    for k in range(7):                                                   # er „weint“
        put(fx, norm(tropfen(), -27 + rs.uniform(-2, 1)), SH["04a_weint"]["t0"] + 0.35 + 0.27 * k, 1.0, 0.2 if k % 2 else -0.2)
    put(fx, norm(platsch(0.55), -17), W("p05", 4) - 0.05, 1.0, -0.25)    # sackt zusammen
    put(fx, norm(tropfen(), -22), W("p06", 7), 1.0, 0.1)
    put(fx, norm(tropfen(), -24), W("p06", 7) + 0.31, 1.0, -0.1)
    a, b = SH["07b_moehre"]["t0"], SH["07b_moehre"]["t1"]                # Biss und Kauen
    put(fx, norm(knack(), -10), a + 0.03, 1.0, 0.0)
    for k in range(12):
        t = a + 0.42 + 0.27 * k
        if t < b - 0.1:
            put(fx, norm(kau(), -24), t - 0.04, 1.0, 0.0)
    t, d = SH["09_langsamer"]["t0"] + 0.05, 0.24                         # … wird langsamer
    while t < D - 0.12:
        put(fx, norm(kau(), -17), t - 0.04, 1.0, 0.0)
        d *= 1.28
        t += d
    raumluft(-47)
