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
