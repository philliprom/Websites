"""Ton für ALTE AKTEN: Sprecher, eigener Beat (abgesenkt unter der Stimme) und Geräusche zu Schnitten und Stempeln.

  vx/bin/python ton.py     -> build/mix.wav (mit Beat) und build/mix_ohne_beat.wav (Stimme + Geräusche)
Geräusche komplett synthetisch: Wisch bei Schnitten, Aufschlag bei Stempeln, Zählwerk, Schreibmaschine, Pling.
"""
import os
import sys

import numpy as np
import soundfile as sf
from scipy.signal import butter, sosfilt

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import plan as P  # noqa: E402

SR = 48000
RNG = np.random.default_rng(3)


def db(x):
    return 10 ** (x / 20)


def filt(x, art, f, o=2):
    return sosfilt(butter(o, f, art, fs=SR, output="sos"), x)


def t_(sek):
    return np.arange(int(sek * SR)) / SR


def wisch(laenge=0.32):
    t = t_(laenge)
    n = RNG.standard_normal(len(t))
    hull = np.sin(np.pi * t / laenge) ** 2
    lo = filt(n, "bandpass", [400, 1400])
    hi = filt(n, "bandpass", [1800, 6000])
    mix = lo * (1 - t / laenge) + hi * (t / laenge)
    return mix * hull * 0.5


def aufschlag(gross=False):
    t = t_(1.4 if gross else 0.6)
    f = 38 + (90 if gross else 70) * np.exp(-t * 18)
    boom = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * (2.2 if gross else 6))
    n = RNG.standard_normal(len(t))
    knall = filt(n, "bandpass", [900, 4500]) * np.exp(-t * 60)
    klatsch = filt(n, "bandpass", [200, 1200]) * np.exp(-t * 25) * 0.6
    x = boom * 0.9 + knall * 0.7 + klatsch
    if gross:
        x += filt(n, "highpass", 3000) * np.exp(-t * 3.5) * 0.25     # Becken-Nachklang
    return np.tanh(1.4 * x) * 0.8


def klick(hell=1.0):
    t = t_(0.03)
    n = RNG.standard_normal(len(t))
    return filt(n, "bandpass", [1500 * hell, 6000]) * np.exp(-t * 300) * 0.5


def ding():
    t = t_(0.6)
    return (np.sin(2 * np.pi * 1568 * t) + 0.5 * np.sin(2 * np.pi * 2349 * t)) * np.exp(-t * 7) * 0.25


def pling():
    t = t_(0.9)
    a = np.sin(2 * np.pi * 1318.5 * t) * np.exp(-t * 6)
    b = np.sin(2 * np.pi * 1760 * t) * np.exp(-np.clip(t - 0.09, 0, None) * 6) * (t > 0.09)
    return (a + b) * 0.3


def pop():
    t = t_(0.12)
    return (np.sin(2 * np.pi * (220 + 300 * np.exp(-t * 40)) * t) * np.exp(-t * 30) * 0.4
            + filt(RNG.standard_normal(len(t)), "bandpass", [2000, 7000]) * np.exp(-t * 120) * 0.15)


def anschwellen(laenge=1.2):
    """Rückwärts-Becken: Rauschen schwillt an und bricht ab."""
    t = t_(laenge)
    n = filt(RNG.standard_normal(len(t)), "highpass", 2500)
    return n * (t / laenge) ** 3 * 0.35


def lege(spur, x, t, gain_db=0.0):
    i = int(round(t * SR))
    if i < 0:
        x, i = x[-i:], 0
    n = min(len(x), len(spur) - i)
    if n > 0:
        spur[i:i + n] += db(gain_db) * x[:n]


def huellkurve(x, fenster=0.03):
    n = int(fenster * SR)
    k = np.ones(n) / n
    return np.sqrt(np.convolve(x ** 2, k, "same"))


def main():
    tl = P.timeline()
    ks = P.karten(tl)
    stimme, sr = sf.read(os.path.join(HERE, "build", "stimme.wav"), dtype="float32")
    beat, sr2 = sf.read(os.path.join(HERE, "build", "beat.wav"), dtype="float32")
    assert sr == SR and sr2 == SR
    n = max(len(stimme), len(beat))
    st = np.zeros(n)
    st[:len(stimme)] = stimme
    st = filt(st, "highpass", 70)
    # sanfte Verdichtung der Stimme (gleichmäßiger Pegel)
    env = huellkurve(st, 0.05)
    ziel = db(-20)
    g = np.clip(ziel / (env + 1e-4), db(-6), db(6))
    g = np.convolve(g, np.ones(int(0.08 * SR)) / int(0.08 * SR), "same")
    aktiv = env > db(-45)
    st = st * np.where(aktiv, g, 1.0)
    st *= db(-20) / (np.sqrt(np.mean(st[aktiv] ** 2)) + 1e-9)

    fx = np.zeros(n)
    lege(fx, aufschlag(gross=True), 0.0, -6)                 # Einstieg
    for t, art, info in P.ereignisse(ks):
        if art == "schnitt":
            lege(fx, wisch(), t - 0.22, -12)
        elif art == "stempel":
            lege(fx, aufschlag(), t - 0.005, -7)
        elif art == "titel":
            lege(fx, anschwellen(), t - 1.2, -10)
            lege(fx, aufschlag(gross=True), t - 0.005, -4)
        elif art == "zaehlen":
            k = 0
            while k * 0.045 < info:
                lege(fx, klick(0.8), t + k * 0.045, -20)
                k += 1
            lege(fx, ding(), t + info, -14)
        elif art == "icon":
            lege(fx, pop(), t, -16)
        elif art == "tippen":
            for k in range(int(info)):
                lege(fx, klick(1.3), t + k / 30.0 + RNG.uniform(0, 0.008), -24)
        elif art == "folgen":
            lege(fx, pling(), t + 0.05, -8)
    # Wendung: Anschwellen vor „GIBT ES NICHT“
    c18 = next(k for k in ks if k["lid"] == "l18")
    lege(fx, anschwellen(1.6), c18["stempel_t"] + P.SLAM - 1.6, -8)

    # Beat unter der Stimme absenken (bis 8 dB), weich
    sv = huellkurve(st, 0.04)
    duck = np.clip((20 * np.log10(sv + 1e-6) + 45) / 20, 0, 1)
    duck = np.convolve(duck, np.ones(int(0.25 * SR)) / int(0.25 * SR), "same")
    musik = beat[:n] if len(beat) >= n else np.pad(beat, ((0, n - len(beat)), (0, 0)))
    musik = musik * db(-15.5) * (db(-8) ** duck)[:, None]

    trocken = st + fx
    mit = np.stack([trocken, trocken], 1) + musik
    ohne = np.stack([trocken, trocken], 1)
    for name, x in (("mix", mit), ("mix_ohne_beat", ohne)):
        x = x / max(1.0, np.max(np.abs(x)) / db(-1))
        sf.write(os.path.join(HERE, "build", f"{name}.wav"), x.astype(np.float32), SR)
    print(f"Ton: {n / SR:.1f} s; Stimme RMS {20 * np.log10(np.sqrt(np.mean(st[aktiv] ** 2))):.1f} dB, "
          f"Beat RMS {20 * np.log10(np.sqrt(np.mean(musik ** 2)) + 1e-9):.1f} dB")


if __name__ == "__main__":
    main()
