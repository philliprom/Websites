"""Eigener Beat für ALTE AKTEN: düster, 145 BPM mit Halftime-Clap, d-Moll. Komplett synthetisch (numpy/scipy).

  vx/bin/python beat.py         -> build/beat.wav (48 kHz Stereo); Länge und Aussetzer aus timeline.json

Keine Samples, keine fremde Musik: Kick, 808-Bass, Clap, Hi-Hats, Glocken-Arpeggio und Fläche werden hier erzeugt.
Aussetzer (nur Nachhall) vor dem Titelstempel und vor der Wendung („kein Passamt“); der Beat setzt mit dem Stempel wieder ein.
"""
import json
import math
import os
import sys

import numpy as np
import soundfile as sf
from scipy.signal import butter, fftconvolve, sosfilt

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import plan as P  # noqa: E402

SR = 48000
BPM = 145.0
BEAT = 60.0 / BPM
S16 = BEAT / 4
TAKT = 4 * BEAT
RNG = np.random.default_rng(7)

AKKORDE = [[62, 65, 69], [58, 62, 65], [55, 58, 62], [57, 61, 64]]      # Dm, B, Gm, A
BASS = [38, 34, 31, 33]
MELODIE = [{0: 74, 3: 77, 6: 81, 10: 77, 12: 76}, {0: 74, 3: 77, 6: 82, 10: 77, 12: 74},
           {0: 74, 3: 79, 6: 82, 10: 79, 12: 77}, {0: 73, 3: 76, 6: 81, 10: 79, 12: 76}]


def hz(m):
    return 440.0 * 2 ** ((m - 69) / 12)


def zeitachse(sek):
    return np.arange(int(sek * SR)) / SR


def bp(x, lo, hi, ordnung=2):
    return sosfilt(butter(ordnung, [lo, hi], "bandpass", fs=SR, output="sos"), x)


def hp(x, f, ordnung=2):
    return sosfilt(butter(ordnung, f, "highpass", fs=SR, output="sos"), x)


def lp(x, f, ordnung=2):
    return sosfilt(butter(ordnung, f, "lowpass", fs=SR, output="sos"), x)


# ---------------------------------------------------------------- Klänge
def kick():
    t = zeitachse(0.5)
    f = 44 + 120 * np.exp(-t * 30)
    x = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 6.5)
    x += 0.35 * RNG.standard_normal(len(t)) * np.exp(-t * 350)
    return np.tanh(1.8 * x) * 0.9


def bass808(m, laenge):
    t = zeitachse(laenge)
    f = hz(m) * (1 + 0.6 * np.exp(-t * 40))
    x = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 1.1)
    x = np.tanh(2.4 * x) * 0.75
    x[-int(0.02 * SR):] *= np.linspace(1, 0, int(0.02 * SR))
    return x


def clap():
    t = zeitachse(0.45)
    n = RNG.standard_normal(len(t))
    hk = np.zeros(len(t))
    for d in (0.0, 0.011, 0.023):
        hk += np.exp(-np.clip(t - d, 0, None) * 160) * (t >= d)
    hk += 0.55 * np.exp(-t * 14)
    x = bp(n, 900, 5200) * hk
    x += 0.4 * np.sin(2 * np.pi * 185 * t) * np.exp(-t * 35)
    return x * 0.8


def hat(offen=False):
    t = zeitachse(0.35 if offen else 0.07)
    x = hp(RNG.standard_normal(len(t)), 7500, 4) * np.exp(-t * (14 if offen else 95))
    return x * (0.45 if offen else 0.55)


def glocke(m, laenge=1.6):
    t = zeitachse(laenge)
    f = hz(m)
    idx = 2.6 * np.exp(-t * 7)
    x = np.sin(2 * np.pi * f * t + idx * np.sin(2 * np.pi * 3.5 * f * t)) * np.exp(-t * 2.4)
    x += 0.25 * np.sin(2 * np.pi * 2 * f * t) * np.exp(-t * 5)
    return x * 0.3


def flaeche(noten, laenge):
    t = zeitachse(laenge)
    l = np.zeros(len(t))
    r = np.zeros(len(t))
    for m in noten:
        for k, cent in enumerate((-8, 0, 7)):
            f = hz(m - 12) * 2 ** (cent / 1200)
            saw = 2 * ((t * f + RNG.random()) % 1.0) - 1
            if k % 2:
                l += saw
            else:
                r += saw
    hull = np.minimum(1, t / 0.35) * np.minimum(1, (laenge - t) / 0.5)
    return lp(l, 900) * hull * 0.05, lp(r, 900) * hull * 0.05


def nachhall_ir(laenge=2.2):
    t = zeitachse(laenge)
    ir = []
    for s in (1, 2):
        n = np.random.default_rng(s).standard_normal(len(t)) * np.exp(-t * 3.0)
        n = lp(n, 5000)
        n[:int(0.02 * SR)] = 0
        ir.append(n / np.sqrt(np.sum(n ** 2)))
    return ir


# ---------------------------------------------------------------- Arrangement
def gesperrt(t, sperren):
    return any(a <= t < b for a, b in sperren)


def lege(spur, x, t, gain=1.0):
    i = int(round(t * SR))
    if i >= len(spur):
        return
    n = min(len(x), len(spur) - i)
    spur[i:i + n] += gain * x[:n]


def main():
    tl = P.timeline()
    ks = P.karten(tl)
    dauer = tl["dauer"]
    # Aussetzer: vom Einsatz der Zeile bis zum Stempelaufschlag (Titel und Wendung)
    sperren = []
    for lid in ("l04", "l18"):
        c = next(k for k in ks if k["lid"] == lid)
        a = tl["zeilen"][lid]["einsatz"] - S16
        b = c["stempel_t"] + P.SLAM
        sperren.append((a, math.ceil(b / S16 - 1e-6) * S16))
    ende_stimme = max(z["ende"] for z in tl["zeilen"].values())
    letzter_takt = math.ceil((ende_stimme + 0.3) / TAKT) * TAKT
    n = int((dauer + 0.5) * SR)
    dry = {k: np.zeros(n) for k in ("kick", "bass", "clap", "hat", "glocke")}
    hall_l, hall_r = np.zeros(n), np.zeros(n)
    pad_l, pad_r = np.zeros(n), np.zeros(n)
    hat_pan = np.zeros(n)

    K, CL = kick(), clap()
    takte = int(letzter_takt / TAKT)
    for b in range(takte + 1):
        t0 = b * TAKT
        akk = b % 4
        letzter = b == takte
        pause = (b % 8 == 7)                       # alle 8 Takte: Trommelpause auf der letzten Zählzeit
        kicks = [0, 7, 10] if b % 2 == 0 else [0, 10, 13]
        if letzter:
            kicks = [0]
        bass_noten = []
        for s in kicks:
            t = t0 + s * S16
            if gesperrt(t, sperren) or (pause and s >= 12) or t > dauer:
                continue
            lege(dry["kick"], K, t)
            bass_noten.append(t)
        for k, t in enumerate(bass_noten):
            laenge = (bass_noten[k + 1] - t) if k + 1 < len(bass_noten) else (TAKT - (t - t0) + 0.4)
            if letzter:
                laenge = 2.5
            lege(dry["bass"], bass808(BASS[akk], max(0.15, laenge)), t)
        if letzter:
            continue
        for s in (8,) + ((14,) if b % 4 == 3 else ()):
            t = t0 + s * S16
            if not gesperrt(t, sperren) and not (pause and s >= 12):
                lege(dry["clap"], CL, t, 1.0 if s == 8 else 0.35)
        schritte = list(range(0, 16, 2))
        if b % 2 == 1:
            schritte += [13, 15]
        for s in schritte:
            t = t0 + s * S16
            if gesperrt(t, sperren) or (pause and s >= 12):
                continue
            g = 1.0 if s % 4 == 0 else 0.6
            lege(dry["hat"], hat(offen=(s == 6 and b % 4 == 1)), t, g)
            hat_pan[int(t * SR):int((t + 0.07) * SR)] = 0.25 if (s // 2) % 2 else -0.25
        if b % 4 == 3 and not pause:                # Hi-Hat-Wirbel (Triolen-32stel) am Ende jeder Vierergruppe
            for k in range(6):
                t = t0 + 12 * S16 + k * (BEAT / 6)
                if not gesperrt(t, sperren):
                    lege(dry["hat"], hat(), t, 0.35 + 0.08 * k)
        for s, m in MELODIE[akk].items():
            t = t0 + s * S16
            if not gesperrt(t, sperren):
                lege(dry["glocke"], glocke(m), t, 1.0 if s == 0 else 0.75)
        l, r = flaeche(AKKORDE[akk], TAKT + 0.5)
        g = 0.35 if any(a <= t0 + TAKT / 2 < e for a, e in sperren) else 1.0
        lege(pad_l, l, t0, g)
        lege(pad_r, r, t0, g)

    # Pegel und Bus
    kick_bus = dry["kick"] * 0.9
    bass_bus = lp(dry["bass"], 1800) * 0.85
    clap_bus = dry["clap"] * 0.55
    hat_bus = dry["hat"] * 0.32
    gl = dry["glocke"] * 0.55
    # Ping-Pong-Echo der Glocke (punktierte Achtel)
    d = int(0.75 * BEAT * SR)
    gl_l, gl_r = gl.copy(), gl.copy()
    echo = np.zeros(n)
    echo[d:] = gl[:-d] * 0.38
    gl_r += echo
    echo2 = np.zeros(n)
    echo2[2 * d:] = gl[:-2 * d] * 0.2
    gl_l += echo2
    ir_l, ir_r = nachhall_ir()
    send = clap_bus * 0.6 + gl * 0.9 + (pad_l + pad_r) * 0.3
    hall_l = fftconvolve(send, ir_l)[:n] * 0.5
    hall_r = fftconvolve(send, ir_r)[:n] * 0.5
    mono = kick_bus + bass_bus + clap_bus
    L = mono + hat_bus * (1 - hat_pan) + gl_l + pad_l + hall_l
    R = mono + hat_bus * (1 + hat_pan) + gl_r + pad_r + hall_r
    out = np.stack([L, R], 1)
    out = np.tanh(out * 1.2) / 1.2
    t = np.arange(n) / SR
    ausblenden = np.clip((dauer + 0.3 - t) / 1.2, 0, 1)
    out *= ausblenden[:, None]
    out /= np.max(np.abs(out)) + 1e-9
    out *= 10 ** (-1.0 / 20)
    sf.write(os.path.join(HERE, "build", "beat.wav"), out[:int(dauer * SR)].astype(np.float32), SR)
    print(f"Beat: {dauer:.1f} s, {takte} Takte, Aussetzer {[(round(a, 2), round(b, 2)) for a, b in sperren]}")


if __name__ == "__main__":
    main()
