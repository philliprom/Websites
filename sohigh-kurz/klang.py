"""Klangwerkzeug der Kurzfolgen: Zeiten, Filter, Hall, Pegel und ein paar leise Geräusche, die mehrere Folgen brauchen.

Benutzt von sound.py (gemeinsame Mischung) und geraeusche.py der Folge (was man im Bild sieht, leise dazu).
"""
import json
import os

import numpy as np
import soundfile as sf
from scipy.signal import butter, fftconvolve, resample_poly, sosfilt

import pfad

BUILD = pfad.BUILD
SR = 44100
TL = json.load(open(os.path.join(pfad.EP, "timeline.json"), encoding="utf-8"))
SHOTS = json.load(open(os.path.join(BUILD, "shots.json"), encoding="utf-8"))
SH = {s["id"]: s for s in SHOTS}
LN = {l["id"]: l for l in TL["lines"]}
D = TL["total"]
n = int((D + 0.6) * SR)
rs = np.random.RandomState(7)
voice, fx, amb = np.zeros((n, 2)), np.zeros((n, 2)), np.zeros((n, 2))


def S(i):
    return LN[i]["start"]


def E(i):
    return LN[i]["end"]


def W(i, k):
    return LN[i]["start"] + LN[i]["words"][k][0]


def WE(i, k):
    return LN[i]["start"] + LN[i]["words"][k][1]


# ---------------------------------------------------------------- Werkzeuge
def bp(x, lo=None, hi=None, order=2):
    if lo and hi:
        sos = butter(order, [lo, hi], btype="bandpass", fs=SR, output="sos")
    elif lo:
        sos = butter(order, lo, btype="highpass", fs=SR, output="sos")
    else:
        sos = butter(order, hi, btype="lowpass", fs=SR, output="sos")
    return sosfilt(sos, x, axis=0)


def ir(rt60, lo=200, hi=6000):
    m = int(rt60 * SR)
    k = np.arange(m) / SR
    y = bp(rs.randn(m) * np.exp(-6.9 * k / rt60), lo, hi)
    y[:int(0.003 * SR)] *= np.linspace(0, 1, int(0.003 * SR))
    return y / np.sqrt((y ** 2).sum())


IR = {"nah": ir(0.18, 250, 7000), "draussen": ir(0.9, 180, 4500), "zimmer": ir(0.35, 200, 6000)}


def hall(x, kind, wet):
    y = fftconvolve(x, IR[kind])[:len(x)]
    return x * (1 - wet) + y * wet * 2.0


def put(buf, sig, at, gain=1.0, pan=0.0):
    i = int(round(at * SR))
    if i >= n or i + len(sig) <= 0 or len(sig) == 0:
        return
    s0 = max(0, -i)
    j = min(n, i + len(sig))
    seg = sig[s0:j - i] * gain
    p = float(np.clip(pan, -1, 1))
    buf[max(0, i):j, 0] += seg * np.cos((p + 1) * np.pi / 4) * 1.414
    buf[max(0, i):j, 1] += seg * np.sin((p + 1) * np.pi / 4) * 1.414


def rms_db(x):
    return 20 * np.log10(np.sqrt((np.asarray(x) ** 2).mean()) + 1e-9)


def norm(x, db):
    """Auf Spitzenpegel db (dBFS) bringen."""
    return x / (np.abs(x).max() + 1e-9) * 10 ** (db / 20)


def laden(p):
    w, sr = sf.read(p, dtype="float64")
    w = w.mean(1) if w.ndim > 1 else w
    return resample_poly(w, SR, sr) if sr != SR else w


def raender(w, ein=0.005, aus=0.025, stille=0.8):
    fi, fo = int(ein * SR), int(aus * SR)
    w = w.copy()
    w[:fi] *= np.linspace(0, 1, fi)
    w[-fo:] *= np.linspace(1, 0, fo)
    return np.concatenate([w, np.zeros(int(stille * SR))])


def laut(w, db):
    """Sprachpegel (Effektivwert der Stellen mit Stimme) auf db bringen."""
    return w * 10 ** ((db - rms_db(w[np.abs(w) > 1e-3])) / 20)


# ---------------------------------------------------------------- Geräusche für mehrere Folgen
def tuer_auf():
    """Haustür fliegt auf: Schloss schnappt, kurzer Luftzug, dumpfer Anschlag."""
    m = int(0.42 * SR)
    k = np.arange(m) / SR
    y = bp(rs.randn(m), 1200, 5200) * np.exp(-k * 150) * 0.9
    y += bp(rs.randn(m), 250, 1300) * np.exp(-((k - 0.09) / 0.045) ** 2) * 0.35
    a = np.maximum(0, k - 0.17)
    y += (np.sin(2 * np.pi * 88 * a) * np.exp(-a * 26) + bp(rs.randn(m), 120, 800) * np.exp(-a * 40) * 0.6) * (k > 0.17)
    return y


def tropfen():
    m = int(0.16 * SR)
    k = np.arange(m) / SR
    return np.sin(2 * np.pi * np.cumsum(700 + 1500 * k / 0.16) / SR) * np.exp(-k * 34) * np.minimum(1, k / 0.002)


def schuh():
    m = int(0.07 * SR)
    k = np.arange(m) / SR
    return bp(rs.randn(m), 300, 2200) * np.exp(-k * 60) * 0.7 + bp(rs.randn(m), 80, 300) * np.exp(-k * 45) * 0.5


def schritte(a, b, db, abstand=0.33, pan=0.0):
    """Schritte von a bis b (s)."""
    t = a
    while t < b - 0.05:
        put(fx, norm(schuh(), db + rs.uniform(-1.5, 1.5)), t, 1.0, pan)
        t += abstand


def wusch(dur=0.35, tief=300, hoch=2600):
    """Weicher Luftzug (etwas saust vorbei)."""
    m = int(dur * SR)
    u = np.arange(m) / m
    return bp(rs.randn(m), tief, hoch) * np.sin(np.pi * u) ** 2.2


def raumluft(db=-47, lo=140, mitte=900, hi=2600):
    """Hauch Raumluft, damit zwischen den Sätzen keine Leere klafft (kaum hörbar)."""
    luft = bp(rs.randn(n), lo, mitte) + 0.35 * bp(rs.randn(n), mitte, hi)
    lfo = 0.75 + 0.25 * np.sin(2 * np.pi * 0.21 * np.arange(n) / SR + 1.1)
    put(amb, norm(luft * lfo, db), 0.0, 1.0, 0.0)


# ---------------------------------------------------------------- Vorrat: Geräusche, die mehrere Folgen brauchen (erst norm(), dann put())
def _k(dur):
    m = int(dur * SR)
    return m, np.arange(m) / SR


def _blende(y, ein=0.05, aus=0.06):
    a, b = max(1, int(ein * SR)), max(1, int(aus * SR))
    y[:a] *= np.linspace(0, 1, a)
    y[-b:] *= np.linspace(1, 0, b)
    return y


def klirr(dur=0.8, hell=1.0):
    """Scheibe zerspringt: harter Schlag, dann viele kleine, hohe Splitter."""
    m, k = _k(dur)
    y = bp(rs.randn(m), 1800, 9000) * np.exp(-k * 26) * 1.2 + bp(rs.randn(m), 250, 1400) * np.exp(-k * 48) * 0.9
    for _ in range(26):
        t0 = abs(rs.normal(0.05, 0.16))
        if t0 > dur - 0.1:
            continue
        a = np.maximum(0, k - t0)
        y += np.sin(2 * np.pi * rs.uniform(2600, 7800) * a) * np.exp(-a * rs.uniform(16, 42)) * (k >= t0) * rs.uniform(0.10, 0.34) * hell
    return y


def knirsch(dur=0.13):
    """Schritt im Schnee: dumpf mit feinem Knistern."""
    m, k = _k(dur)
    y = bp(rs.randn(m), 250, 1400) * np.sin(np.pi * np.arange(m) / m) ** 1.3
    for _ in range(9):
        i = rs.randint(0, max(1, m - 200))
        L = min(160, m - i)
        y[i:i + L] += bp(rs.randn(L), 1500, 6500) * np.hanning(L) * rs.uniform(0.6, 1.6)
    return y


def plumps(dur=0.5):
    """Etwas Schweres fällt in Schnee oder Zweige: dumpfer Schlag, dann rieselt es."""
    m, k = _k(dur)
    y = np.sin(2 * np.pi * (170 * k - 120 * k ** 2)) * np.exp(-k * 17) * 0.4 + bp(rs.randn(m), 220, 1100) * np.exp(-k * 22) * 1.5
    return y + bp(rs.randn(m), 1300, 5600) * np.exp(-((k - 0.13) / 0.10) ** 2) * 0.35


def platsch(dur=0.5):
    """Etwas fällt ins Wasser."""
    m, k = _k(dur)
    y = bp(rs.randn(m), 250, 1700) * np.exp(-((k - 0.05) / 0.06) ** 2) * 1.4 + bp(rs.randn(m), 1200, 5600) * np.exp(-((k - 0.13) / 0.10) ** 2) * 0.8
    for t0 in (0.20, 0.27, 0.34):
        q = tropfen() * 0.35
        i = int(t0 * SR)
        if i < m:
            y[i:i + len(q)] += q[:m - i]
    return y


def strahl(dur):
    """Wasserstrahl: breites Rauschen, das leicht flattert."""
    m, k = _k(dur)
    y = bp(rs.randn(m), 500, 6500) * (0.84 + 0.16 * np.sin(2 * np.pi * 7.3 * k)) + bp(rs.randn(m), 160, 600) * 0.6
    return _blende(y, 0.08, 0.08)


def knistern(dur, dichte=15):
    """Kaminfeuer: leises Fauchen und viele kleine Knackser."""
    m, k = _k(dur)
    y = bp(rs.randn(m), 200, 1000) * 0.10 * (0.7 + 0.3 * np.sin(2 * np.pi * 0.8 * k))
    for _ in range(max(1, int(dur * dichte))):
        L = rs.randint(90, 460)
        i = rs.randint(0, max(1, m - L))
        y[i:i + L] += (bp(rs.randn(L), 900, 7500) * np.exp(-np.arange(L) / SR * rs.uniform(300, 900)) * rs.uniform(0.2, 1.0) ** 2 * 2.2)[:m - i]
    return _blende(y, 0.05, 0.08)


def schnarch(ein=0.55, aus=0.50):
    """Ein Schnarcher: rasselnd ein, leise pfeifend aus."""
    m, k = _k(ein)
    u = np.arange(m) / m
    y = (bp(rs.randn(m), 200, 1200) + 0.7 * bp(rs.randn(m), 120, 380)) * (0.12 + np.maximum(0, np.sin(2 * np.pi * (26 * k + 5 * k ** 2))) ** 2) * np.sin(np.pi * u) ** 0.7
    m2, _ = _k(aus)
    u2 = np.arange(m2) / m2
    return np.concatenate([y, np.zeros(int(0.06 * SR)), bp(rs.randn(m2), 900, 2300) * 0.22 * np.sin(np.pi * u2) ** 1.2])


def sirene(dur, lang=0.62):
    """Zweiton-Folgetonhorn in der Ferne."""
    m, k = _k(dur)
    f = np.where((k / lang).astype(int) % 2 == 0, 440.0, 585.0)
    ph = 2 * np.pi * np.cumsum(f) / SR
    y = sum(np.sin(j * ph) / j ** 1.1 for j in range(1, 8))
    return _blende(bp(y, 400, 3200), 0.12, 0.15)


def klick():
    """Taste auf der Fernbedienung."""
    m, k = _k(0.05)
    y = bp(rs.randn(m), 1400, 6000) * np.exp(-k * 420)
    i = int(0.022 * SR)
    y[i:] += bp(rs.randn(m - i), 1800, 7000) * np.exp(-k[:m - i] * 520) * 0.6
    return y


def bild_aus():
    """Fernseher geht aus: kurzes, fallendes Sirren."""
    m, k = _k(0.30)
    f = 2600 * np.exp(-k * 13) + 180
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-k * 11) + bp(rs.randn(m), 300, 1500) * np.exp(-k * 45) * 0.5


def blubber(dur, dichte=7):
    """Blasen und Plätschern im Zimmer."""
    m, k = _k(dur)
    y = np.zeros(m)
    for _ in range(max(1, int(dur * dichte))):
        L = int(rs.uniform(0.05, 0.11) * SR)
        i = rs.randint(0, max(1, m - L))
        a = np.arange(L) / SR
        f0 = rs.uniform(320, 760)
        y[i:i + L] += (np.sin(2 * np.pi * (f0 * a + 2600 * a ** 2)) * np.sin(np.pi * np.arange(L) / L) * rs.uniform(0.3, 1.0))[:m - i]
    return y


def stempel():
    """Stempel, Karton, Deckel: kurzer, trockener Schlag."""
    m, k = _k(0.30)
    return np.sin(2 * np.pi * (230 * k - 180 * k ** 2)) * np.exp(-k * 34) * 0.4 + bp(rs.randn(m), 320, 2100) * np.exp(-k * 50) * 1.7 + bp(rs.randn(m), 2000, 7000) * np.exp(-k * 150) * 0.6


def applaus(dur, leute=9, seed=4):
    """Eine Handvoll Leute klatscht, jeder in seinem Takt."""
    r = np.random.RandomState(seed)
    m, _ = _k(dur)
    y = np.zeros(m + int(0.2 * SR))
    for _ in range(leute):
        takt, f, g, t = r.uniform(0.24, 0.31), r.uniform(900, 2100), r.uniform(0.45, 1.0), r.uniform(0, 0.25)
        while t < dur:
            L = int(0.06 * SR)
            i = int(t * SR)
            a = np.arange(L) / SR
            y[i:i + L] += bp(r.randn(L), f * 0.6, f * 2.1) * np.exp(-a * 95) * g * r.uniform(0.75, 1.1)
            t += takt * r.uniform(0.95, 1.05)
    return _blende(y[:m], 0.02, 0.15)


def ding(f=1318.0, lang=0.9):
    """Aufzugsglocke."""
    m, k = _k(lang)
    return _blende((np.sin(2 * np.pi * f * k) + 0.4 * np.sin(2 * np.pi * 2 * f * k) + 0.15 * np.sin(2 * np.pi * 3.01 * f * k)) * np.exp(-k * 5.5), 0.002, 0.1)


def dingdong():
    """Haustürklingel."""
    a, b = ding(659.0, 0.55), ding(523.0, 0.9)
    y = np.zeros(int(0.42 * SR) + len(b))
    y[:len(a)] += a
    y[int(0.42 * SR):] += b
    return y


def rascheln(dur, dichte=26):
    """Papier, Laub, Nadeln."""
    m, k = _k(dur)
    y = bp(rs.randn(m), 2000, 8000) * 0.06
    for _ in range(max(1, int(dur * dichte))):
        L = rs.randint(300, 1500)
        i = rs.randint(0, max(1, m - L))
        y[i:i + L] += (bp(rs.randn(L), 1500, 8500) * np.hanning(L) * rs.uniform(0.2, 1.0) ** 1.5)[:m - i]
    return _blende(y, 0.04, 0.08)


def muenze():
    """Eine Münze fällt in die Kasse."""
    m, k = _k(0.35)
    y = sum(g * np.sin(2 * np.pi * f * k) * np.exp(-k * d) for f, g, d in ((3120, 1.0, 20), (5270, 0.7, 26), (7390, 0.4, 34), (1840, 0.3, 30)))
    i = int(0.07 * SR)
    y[i:] += 0.5 * y[:m - i]
    return y + bp(rs.randn(m), 800, 4000) * np.exp(-k * 120) * 0.5


def brummen(dur, f0=122.0):
    """Saugroboter: Motor mit leichtem Schwanken und Luftrauschen."""
    m, k = _k(dur)
    ph = 2 * np.pi * np.cumsum(f0 * (1 + 0.012 * np.sin(2 * np.pi * 1.3 * k))) / SR
    y = sum(np.sin(j * ph + j) / j ** 0.8 for j in (1, 2, 3, 4, 6, 8, 12)) * 0.25
    return _blende(bp(y, 180, 3000) + bp(rs.randn(m), 500, 4500) * 0.55, 0.08, 0.10)


def klebeband(dur=0.45):
    """Paketband wird abgerollt."""
    m, k = _k(dur)
    ph = 2 * np.pi * np.cumsum(70 + 60 * k / dur) / SR
    return _blende(bp(rs.randn(m), 1100, 7000) * (0.35 + 0.65 * np.maximum(0, np.sin(ph)) ** 3), 0.02, 0.03)
