"""Ton für SO HIGH · Folge 1: Erzähler nah und trocken, eigener Electro-Beat (6–9 dB unter der Stimme), Refrain-Drop.

Der Beat setzt beim ersten „high“ ein. Bei jedem weiteren Refrain wird er ab „Du bist so …“ dumpf und leiser, ein Rauschen
steigt an, und auf „high“ kommt der Drop mit Schlag. Bei „Mama ist still.“ ist die Musik weg (nur Grillen), nach Mamas
Satz geht es mit dem Beat weiter bis „TAG 4“. Danach Zimmergeräusche und das Spiel startet neu: das Video läuft in den
Anfang.

Geräusche synthetisch (Knarzen, Zischen, Geigerzähler, Vögel, Glöckchen, Plattenkratzer, Dosen, Rollladen, Grillen,
Freizeichen), Haustür-Knall als CC0-Aufnahme (assets/sfx, Quellen in QUELLEN.md).

  <vx>/bin/python sound.py      liest timeline.json, build/shots.json; schreibt build/mix.wav (mit Musik),
                                build/mix_ohne_musik.wav (Stimme + Geräusche, für einen TikTok-Sound), build/voice.wav
"""
import json
import os

import numpy as np
import soundfile as sf
from scipy.signal import butter, fftconvolve, resample_poly, sosfilt

HERE = os.path.dirname(os.path.abspath(__file__))
BUILD = os.path.join(HERE, "build")
SFX = os.path.join(HERE, "assets", "sfx")
SR = 44100
TL = json.load(open(os.path.join(HERE, "timeline.json"), encoding="utf-8"))
SHOTS = json.load(open(os.path.join(BUILD, "shots.json"), encoding="utf-8"))
SH = {s["id"]: s for s in SHOTS}
LN = {l["id"]: l for l in TL["lines"]}
D = TL["total"]
n = int((D + 0.6) * SR)
rs = np.random.RandomState(7)

voice = np.zeros((n, 2))
mus = np.zeros((n, 2))
fx = np.zeros((n, 2))
amb = np.zeros((n, 2))


def S(i):
    return LN[i]["start"]


def E(i):
    return LN[i]["end"]


def W(i, k):
    return LN[i]["start"] + LN[i]["words"][k][0]


SCHILD = {(e["id"], e["text"]): e["t"] for e in TL["events"] if e["kind"] == "schild"}
REFR = [e for e in TL["events"] if e["kind"] == "refrain"]


# ---------------------------------------------------------------- Werkzeuge
def bp(x, lo=None, hi=None, order=2):
    if lo and hi:
        sos = butter(order, [lo, hi], btype="bandpass", fs=SR, output="sos")
    elif lo:
        sos = butter(order, lo, btype="highpass", fs=SR, output="sos")
    else:
        sos = butter(order, hi, btype="lowpass", fs=SR, output="sos")
    return sosfilt(sos, x, axis=0)


def ar(m, a, d):
    k = np.arange(m) / SR
    return np.minimum(1, k / max(a, 1e-4)) * np.exp(-np.maximum(0, k - a) * d)


def ir(rt60, lo=200, hi=6000):
    m = int(rt60 * SR)
    k = np.arange(m) / SR
    y = bp(rs.randn(m) * np.exp(-6.9 * k / rt60), lo, hi)
    y[:int(0.003 * SR)] *= np.linspace(0, 1, int(0.003 * SR))
    return y / np.sqrt((y ** 2).sum())


IR = {"nah": ir(0.18, 250, 7000), "kiosk": ir(0.5, 200, 6000), "draussen": ir(1.6, 150, 4000),
      "zimmer": ir(0.35, 200, 6000)}


def hall(x, kind, wet):
    y = fftconvolve(x, IR[kind])[:len(x)]
    return x * (1 - wet) + y * wet * 2.0


def pan_g(p):
    p = float(np.clip(p, -1, 1))
    return np.cos((p + 1) * np.pi / 4) * 1.414, np.sin((p + 1) * np.pi / 4) * 1.414


def put(buf, sig, at, gain=1.0, pan=0.0):
    i = int(round(at * SR))
    if i >= n or i + len(sig) <= 0 or len(sig) == 0:
        return
    s0 = max(0, -i)
    j = min(n, i + len(sig))
    seg = sig[s0:j - i] * gain
    lg, rg = pan_g(pan)
    buf[max(0, i):j, 0] += seg * lg
    buf[max(0, i):j, 1] += seg * rg


def rms_db(x):
    return 20 * np.log10(np.sqrt((np.asarray(x) ** 2).mean()) + 1e-9)


def norm(x, db):
    """Auf Spitzenpegel db (dBFS) bringen."""
    return x / (np.abs(x).max() + 1e-9) * 10 ** (db / 20)


def probe(name, peak_db=-3.0):
    p = os.path.join(SFX, f"{name}.wav")
    if not os.path.exists(p):
        return None
    w, sr = sf.read(p, dtype="float64")
    w = w.mean(1) if w.ndim > 1 else w
    if sr != SR:
        w = resample_poly(w, SR, sr)
    return norm(w, peak_db)


def shot(sid):
    return SH[sid]["t0"], SH[sid]["t1"]


# ---------------------------------------------------------------- Stimmen
for l in TL["lines"]:
    p = os.path.join(HERE, "tts_cache", "trim", f'{l["id"]}.wav')
    if not os.path.exists(p):
        print("Stimme fehlt:", l["id"])
        continue
    w, sr = sf.read(p, dtype="float32")
    w = resample_poly(w.astype(np.float64), SR, sr)
    fi, fo = int(0.005 * SR), int(0.025 * SR)
    w[:fi] *= np.linspace(0, 1, fi)
    w[-fo:] *= np.linspace(1, 0, fo)
    w = np.concatenate([w, np.zeros(int(0.35 * SR))])
    if l["who"] == "mama":          # am Telefon: schmal, leicht verzerrt
        w = np.tanh(bp(w, 320, 3300, order=3) * 2.5) / 2.5
        w = w * 10 ** ((-20.5 - rms_db(w[w != 0])) / 20)
        put(voice, w, l["start"], 1.0, 0.1)
    elif l["who"] == "kassierer":   # im Kiosk, etwas Raum
        w = hall(w, "kiosk", 0.1)
        w = w * 10 ** ((-18.5 - rms_db(w[np.abs(w) > 1e-4])) / 20)
        put(voice, w, l["start"], 1.0, 0.2)
    else:                           # Erzähler: nah, trocken, ein Hauch Raum
        w = hall(w, "nah", 0.035)
        w = w * 10 ** ((-17.5 - rms_db(w[np.abs(w) > 1e-4])) / 20)
        put(voice, w, l["start"], 1.0, 0.0)

# ---------------------------------------------------------------- Beat (eigener Electro-Track, 128 BPM, a-Moll)
BPM = 128.0
BEAT = 60.0 / BPM
AKK = [(55.0, (220.0, 261.6, 329.6)), (43.65, (174.6, 220.0, 261.6)),     # Am, F
       (65.41, (261.6, 329.6, 392.0)), (49.0, (196.0, 246.9, 293.7))]      # C, G


def kick():
    m = int(0.38 * SR)
    k = np.arange(m) / SR
    f = 44 + 120 * np.exp(-k * 32)
    y = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-k * 8.5)
    y[:int(0.002 * SR)] += bp(rs.randn(int(0.002 * SR)), 2000, 9000)[:int(0.002 * SR)] * 0.4
    return y


def clap():
    m = int(0.22 * SR)
    k = np.arange(m) / SR
    e = np.exp(-k * 22)
    for d in (0.0, 0.009, 0.018):
        e += (k >= d) * np.exp(-np.maximum(0, k - d) * 180) * 0.8
    return bp(rs.randn(m), 900, 6000) * e * 0.6


def hat(offen=False):
    m = int((0.16 if offen else 0.05) * SR)
    return bp(rs.randn(m), 7500, None, order=3) * ar(m, 0.001, 18 if offen else 70) * 0.35


def saw(f, m, det=0.0):
    k = np.arange(m) / SR
    return 2 * ((f * (1 + det) * k) % 1.0) - 1


def bassnote(f, dur):
    m = int(dur * SR)
    y = saw(f, m) * 0.6 + np.sin(2 * np.pi * f * np.arange(m) / SR) * 0.8
    y = bp(y, None, 520, order=3)
    e = ar(m, 0.004, 2.0)
    e[-int(0.02 * SR):] *= np.linspace(1, 0, int(0.02 * SR))
    return y * e


def pluck(f, dur):
    m = int(dur * SR)
    y = saw(f, m, -0.004) + saw(f, m, 0.005) + 0.5 * np.sign(np.sin(2 * np.pi * 2 * f * np.arange(m) / SR))
    return bp(y, 300, 3800) * ar(m, 0.002, 16) * 0.22


def pad(fs, dur):
    m = int(dur * SR)
    k = np.arange(m) / SR
    y = sum(np.sin(2 * np.pi * f * (1 + d) * k + rs.rand() * 6) for f in fs for d in (-0.003, 0.0, 0.004))
    e = np.minimum(1, k / 0.4) * np.minimum(1, (dur - k) / 0.4)
    return bp(y, 150, 2200) * e * 0.06


def beat(dur, ab_takt=0):
    """Stereo-Beat der Länge dur (Takt 1 bei 0), mit Pumpen (Sidechain auf Bass, Pluck, Fläche)."""
    m = int(dur * SR) + SR
    dr = np.zeros(m)
    mel = np.zeros((m, 2))
    pump = np.ones(m)
    nb = int(dur / BEAT) + 2
    K, C = kick(), clap()
    for b in range(nb):
        t0 = b * BEAT
        i = int(t0 * SR)
        takt = (b // 4 + ab_takt)
        root, chord = AKK[(takt // 2) % 4]
        dr[i:i + len(K)] += K[:max(0, min(len(K), m - i))]
        if b % 4 in (1, 3):
            dr[i:i + len(C)] += C[:max(0, min(len(C), m - i))]
        for h in (0, 1):
            hh = hat(offen=(h == 1))
            j = int((t0 + h * BEAT / 2) * SR)
            dr[j:j + len(hh)] += hh[:max(0, min(len(hh), m - j))] * (0.7 if h == 0 else 1.0)
        # Pumpen: nach jedem Kick kurz leiser
        L = int(0.3 * SR)
        kk = np.arange(min(L, m - i)) / SR
        pump[i:i + len(kk)] = np.minimum(pump[i:i + len(kk)], 1 - 0.65 * np.exp(-kk / 0.07))
        # Bass auf der Zählzeit „und“
        bn = bassnote(root * (2 if b % 2 else 1), BEAT * 0.45)
        j = int((t0 + BEAT / 2) * SR)
        mel[j:j + len(bn), 0] += bn[:max(0, min(len(bn), m - j))] * 0.9
        mel[j:j + len(bn), 1] += bn[:max(0, min(len(bn), m - j))] * 0.9
        # Pluck-Arpeggio in Sechzehnteln (auf und ab), leicht in die Breite
        folge = [chord[0], chord[1], chord[2], chord[1] * 2 if b % 2 else chord[2] * 2]
        for s16 in range(4):
            pn = pluck(folge[s16] * 2, BEAT / 4 * 1.6)
            j = int((t0 + s16 * BEAT / 4) * SR)
            q = max(0, min(len(pn), m - j))
            pl = 0.35 if s16 % 2 else -0.35
            mel[j:j + q, 0] += pn[:q] * (1 - pl) * 0.7
            mel[j:j + q, 1] += pn[:q] * (1 + pl) * 0.7
        if b % 8 == 0:      # Fläche je zwei Takte
            pd = pad([f * 2 for f in chord], 8 * BEAT)
            q = max(0, min(len(pd), m - i))
            mel[i:i + q, 0] += pd[:q]
            mel[i:i + q, 1] += pd[:q]
    y = np.stack([dr, dr], 1) * 0.9 + mel * pump[:, None]
    return y[:int(dur * SR)]


def riser(dur, g=1.0):
    m = int(dur * SR)
    k = np.arange(m) / SR
    y = bp(rs.randn(m), 1200, 9000) * (k / dur) ** 2.2
    tone = np.sin(2 * np.pi * np.cumsum(300 + 900 * (k / dur) ** 2) / SR) * (k / dur) ** 2 * 0.25
    return (y + tone) * g


def impact(g=1.0):
    m = int(1.6 * SR)
    k = np.arange(m) / SR
    sub = np.sin(2 * np.pi * np.cumsum(32 + 60 * np.exp(-k * 10)) / SR) * np.exp(-k * 2.6)
    crash = bp(rs.randn(m), 2500, 11000) * np.exp(-k * 3.5) * 0.35
    snap = bp(rs.randn(m), 300, 3000) * np.exp(-k * 25) * 0.6
    return hall(sub * 1.1 + crash + snap, "draussen", 0.18) * g


# Abschnitte: Drop auf jedem „high“, dumpf ab dem nächsten Refrain, Pause bei „Mama ist still.“
HIGHS = [e["high"] for e in REFR]
STARTS = [e["t"] for e in REFR]
T_STILL = S("p15") - 0.05
T_WEITER = S("p16") - 0.02
T_TAG4 = SCHILD.get(("p16", "TAG 4"), E("p16"))
segmente = []
for k, h in enumerate(HIGHS):
    ende = HIGHS[k + 1] if k + 1 < len(HIGHS) else T_STILL
    segmente.append((h, ende, STARTS[k + 1] if k + 1 < len(HIGHS) else None))
segmente.append((T_WEITER, T_TAG4, None))
PEGEL_MUSIK = -22.0          # dBFS (RMS) des Beats ohne Absenkung, Stimme liegt bei −17,5 (Vorbild: Musik 3–7 dB darunter)
for a, b, dumpf_ab in segmente:
    y = beat(b - a + 0.02)
    y = y * 10 ** ((PEGEL_MUSIK - rms_db(y)) / 20)
    if dumpf_ab is not None:     # ab „Du bist so …“: Tiefpass und leiser, Rauschen steigt bis zum Drop
        i0 = int((dumpf_ab - a) * SR)
        lp = bp(y, None, 450, order=2) * 0.55
        mix_k = np.clip((np.arange(len(y)) - i0) / (0.12 * SR), 0, 1)[:, None]
        y = y * (1 - mix_k) + lp * mix_k
        rd = max(0.3, b - dumpf_ab)
        r = riser(rd, 1.0)
        put(mus, norm(r, -20), dumpf_ab, 1.0, 0.0)
    else:
        fo = int(0.05 * SR)
        y[-fo:] *= np.linspace(1, 0, fo)[:, None]
    i = int(a * SR)
    j = min(n, i + len(y))
    mus[i:j] += y[:j - i]
# Schlag auf jedem „high“ (auch ohne Musik: liegt bei den Geräuschen) und auf „TAG 4“
for h in HIGHS:
    put(fx, norm(impact(), -6.5), h - 0.01, 1.0, 0.0)
put(fx, norm(impact(), -5.5), T_TAG4 - 0.01, 1.0, 0.0)
# vor dem ersten „high“: leises Rauschen steigt an
put(mus, norm(riser(max(0.4, HIGHS[0] - 0.1), 1.0), -24), 0.1, 1.0, 0.0)

# Musik unter der Stimme leicht absenken (3 dB, schnell)
_v = np.convolve((voice ** 2).mean(1), np.ones(int(0.05 * SR)) / (0.05 * SR), mode="same")
_akt = (10 * np.log10(_v + 1e-10) > -40).astype(float)
_g = np.copy(_akt)
_a, _r = np.exp(-1 / (0.02 * SR)), np.exp(-1 / (0.25 * SR))
_cur = 0.0
_blk = 64
for i in range(0, n, _blk):        # blockweise Hüllkurve (schnell genug)
    tgt = _akt[i]
    c = _a if tgt > _cur else _r
    _cur = tgt + (_cur - tgt) * c ** _blk
    _g[i:i + _blk] = _cur
mus *= (10 ** (-3.0 * _g / 20))[:, None]


# ---------------------------------------------------------------- Geräusche (synthetisch)
def click(dur=0.012, lo=2000, hi=9000, d=400):
    m = int(dur * SR)
    return bp(rs.randn(m), lo, hi) * np.exp(-np.arange(m) / SR * d)


def tonk(f=520, g=1.0):
    """leere Dose / Blech: kurze, hohle Resonanz."""
    m = int(0.35 * SR)
    k = np.arange(m) / SR
    y = sum(a * np.sin(2 * np.pi * f * r * k) * np.exp(-k * dd) for r, a, dd in ((1, 1, 14), (2.38, 0.6, 22), (4.1, 0.35, 30)))
    y[:int(0.003 * SR)] += bp(rs.randn(int(0.003 * SR)), 1500, 8000) * 0.8
    return y * g


def knarz(dur=0.75):
    """Türknarzen: Haft-Gleit-Impulse mit wechselnder Rate durch Resonanzen."""
    m = int(dur * SR)
    k = np.arange(m) / SR
    rate = 35 + 70 * np.sin(np.pi * k / dur) ** 2 + 10 * np.sin(2 * np.pi * 3 * k)
    ph = np.cumsum(rate) / SR
    imp = (np.diff(np.floor(ph), prepend=0) > 0).astype(float) * (0.6 + 0.4 * rs.rand(m))
    y = bp(imp, 380, 520, order=2) * 3 + bp(imp, 900, 1300, order=2) * 2 + bp(imp, 2100, 2600) * 1.2
    return y * np.minimum(1, k / 0.05) * np.minimum(1, (dur - k) / 0.1)


def zischen(dur=0.9):
    m = int(dur * SR)
    k = np.arange(m) / SR
    y = bp(rs.randn(m), 3500, 12000) * np.minimum(1, k / 0.03) * np.exp(-k * 2.2)
    kn = (rs.rand(m) < 0.004) * rs.randn(m)
    return y + bp(kn, 1500, 8000) * 2.5 * np.exp(-k * 2)


def geiger(dur=1.1):
    m = int(dur * SR)
    y = np.zeros(m)
    tt = 0.0
    while tt < dur - 0.01:
        c = click(0.002, 1500, 9000, 2500)
        i = int(tt * SR)
        y[i:i + len(c)] += c[:max(0, min(len(c), m - i))] * (0.6 + 0.4 * rs.rand())
        rate = 8 + 70 * (tt / dur) ** 1.5
        tt += rs.exponential(1 / rate)
    return y


def piep(n_=3, f0=3200):
    """Spatz: schnelle Tschilp-Folge."""
    outs = []
    for j in range(n_):
        m = int(0.07 * SR)
        k = np.arange(m) / SR
        f = f0 + 1800 * (k / 0.07) - 600 * (j % 2)
        outs.append(np.sin(2 * np.pi * np.cumsum(f) / SR) * np.sin(np.pi * k / 0.07) ** 2)
        outs.append(np.zeros(int(0.035 * SR)))
    return np.concatenate(outs) * 0.8


def kraeh(dur=0.42):
    m = int(dur * SR)
    k = np.arange(m) / SR
    f = 420 + 60 * np.sin(2 * np.pi * 23 * k) - 120 * k
    y = 2 * ((np.cumsum(f) / SR) % 1) - 1 + rs.randn(m) * 0.35
    y = bp(y, 700, 2600, order=2) + bp(y, 1400, 1900, order=2) * 1.5
    return np.tanh(y * 2.0) * np.minimum(1, k / 0.02) * np.exp(-np.maximum(0, k - 0.25) * 9)


def glocke():
    m = int(1.3 * SR)
    k = np.arange(m) / SR
    y = sum(a * np.sin(2 * np.pi * f * k) * np.exp(-k * d) for f, a, d in
            ((2093, 1, 3), (2793, 0.6, 4), (4186, 0.35, 6), (5274, 0.25, 8)))
    return y + np.concatenate([np.zeros(int(0.13 * SR)), y[:-int(0.13 * SR)]]) * 0.7


def kratzer():
    """Plattenkratzer (vor – zurück – vor)."""
    m = int(0.42 * SR)
    k = np.arange(m) / SR
    sp = np.interp(k, [0, 0.12, 0.2, 0.32, 0.42], [0.2, 1.6, -0.9, 1.3, 0.1])
    ph = np.cumsum(np.abs(sp)) / SR
    y = np.sin(2 * np.pi * 380 * ph * 3) * 0.6 + bp(rs.randn(m), 600, 4000) * np.abs(sp) * 0.5
    return bp(y, 250, 5000) * np.minimum(1, k / 0.01) * np.minimum(1, (0.42 - k) / 0.03)


def floete_hoch(dur=0.55):
    m = int(dur * SR)
    k = np.arange(m) / SR
    f = 480 * (1800 / 480) ** (k / dur) * (1 + 0.02 * np.sin(2 * np.pi * 7 * k))
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.minimum(1, k / 0.04) * np.minimum(1, (dur - k) / 0.06)


def grillen(dur):
    m = int(dur * SR)
    k = np.arange(m) / SR
    tr = np.sin(2 * np.pi * 4400 * k)
    puls = (np.sin(2 * np.pi * 28 * k) > 0.2).astype(float)
    gruppe = ((k % 0.62) < 0.16).astype(float)
    return bp(tr * puls * gruppe, 3000, 6000) * 0.5


def freizeichen(dur=0.85):
    m = int(dur * SR)
    k = np.arange(m) / SR
    return np.sin(2 * np.pi * 425 * k) * np.minimum(1, k / 0.01) * np.minimum(1, (dur - k) / 0.01)


def womp():
    outs = []
    for f, dd in ((233.1, 0.28), (220.0, 0.28), (207.7, 0.62)):
        m = int(dd * SR)
        k = np.arange(m) / SR
        ff = f * (1 + (0.025 * np.sin(2 * np.pi * 6 * k) if dd > 0.5 else 0))
        y = (2 * ((np.cumsum(ff) / SR) % 1) - 1)
        y = bp(y, 150, 900 + 500 * np.sin(np.pi * min(1.0, 0.25 / dd)))
        outs.append(y * np.minimum(1, k / 0.03) * np.minimum(1, (dd - k) / 0.05))
    return np.concatenate(outs) * 0.6


def powerup():
    outs = []
    for f in (523.3, 659.3, 784.0, 1046.5, 1318.5):
        m = int(0.065 * SR)
        k = np.arange(m) / SR
        outs.append(np.sign(np.sin(2 * np.pi * f * k)) * 0.5 * np.exp(-k * 8))
    return bp(np.concatenate(outs), 200, 6000)


def rollladen(dur=0.62):
    m = int(dur * SR)
    y = np.zeros(m)
    tt, rate = 0.0, 16.0
    while tt < dur - 0.02:
        c = tonk(900 + 200 * rs.rand(), 0.25)[:int(0.05 * SR)].copy()
        c[:int(0.01 * SR)] += click(0.01, 1500, 6000, 300)
        i = int(tt * SR)
        y[i:i + len(c)] += c[:max(0, min(len(c), m - i))]
        tt += 1 / rate
        rate = min(30.0, rate * 1.06)
    k = np.arange(int(0.4 * SR)) / SR
    end = np.sin(2 * np.pi * 70 * k) * np.exp(-k * 14) * 1.2 + bp(rs.randn(len(k)), 200, 2000) * np.exp(-k * 30)
    return np.concatenate([y, end])


def schritt_socke():
    m = int(0.1 * SR)
    k = np.arange(m) / SR
    return bp(rs.randn(m), 80, 600) * np.exp(-k * 40) + bp(rs.randn(m), 1500, 4000) * np.exp(-k * 90) * 0.1


def atem(dur=0.28):
    m = int(dur * SR)
    k = np.arange(m) / SR
    return bp(rs.randn(m), 500, 2600) * np.sin(np.pi * k / dur) ** 2 * 0.5


def wusch(dur=0.45):
    m = int(dur * SR)
    k = np.arange(m) / SR
    return bp(rs.randn(m), 250, 3500) * (k / dur) ** 1.6 * np.exp(-np.maximum(0, k - dur * 0.8) * 25)


def chor(dur=2.2):
    """„Aaah“: Fläche mit Vokal-Formanten (Himmelsschein)."""
    m = int(dur * SR)
    k = np.arange(m) / SR
    y = sum(saw(f, m, d) for f in (261.6, 329.6, 392.0, 523.3) for d in (-0.004, 0.003))
    y = bp(y, 600, 1000, order=2) * 1.2 + bp(y, 1100, 1300, order=2) * 0.8 + bp(y, 2500, 2900) * 0.3
    return y * np.minimum(1, k / 0.35) * np.minimum(1, (dur - k) / 0.5)


def brummen(dur, f=50.0, g=1.0):
    m = int(dur * SR)
    k = np.arange(m) / SR
    y = sum(np.sin(2 * np.pi * f * h * k) / h for h in (1, 2, 3, 4)) * 0.4 + bp(rs.randn(m), 60, 350) * 0.6
    return y * np.minimum(1, k / 0.1) * np.minimum(1, (dur - k) / 0.1) * g


def rauschen(dur, lo, hi, g=1.0):
    m = int(dur * SR)
    k = np.arange(m) / SR
    return bp(rs.randn(m), lo, hi) * np.minimum(1, k / 0.08) * np.minimum(1, (dur - k) / 0.08) * g


def tasten(dur, rate=9.0):
    m = int(dur * SR)
    y = np.zeros(m)
    tt = 0.0
    while tt < dur - 0.02:
        c = click(0.015, 1800, 8000, 350) + tonk(1700, 0.08)[:int(0.015 * SR)]
        i = int(tt * SR)
        y[i:i + len(c)] += c[:max(0, min(len(c), m - i))] * (0.5 + 0.5 * rs.rand())
        tt += rs.exponential(1 / rate)
    return y


# ---------------------------------------------------------------- Atmosphären je Set
for s in SHOTS:
    a, b = s["t0"], min(s["t1"], D + 0.5)
    if b - a < 0.05:
        continue
    if s["set"] == "zimmer":
        put(amb, norm(brummen(b - a + 0.1, 50.0), -36), a, 1.0, 0.0)          # PC-Lüfter, Netzbrummen
    elif s["set"] == "strasse":
        put(amb, norm(rauschen(b - a + 0.1, 60, 400), -33), a, 1.0, -0.2)     # Stadt in der Ferne
        put(amb, norm(rauschen(b - a + 0.1, 800, 3000), -46), a, 1.0, 0.3)
    else:
        put(amb, norm(brummen(b - a + 0.1, 60.0), -38), a, 1.0, 0.1)          # Kühltheke
# Tastatur am Anfang und am Ende (Schleife)
a, b = shot("00a_refrain")
put(fx, norm(tasten(SH["00b_zimmer"]["t1"] - a), -30), a, 1.0, 0.25)
a, b = shot("32_tag4")
put(fx, norm(tasten(D + 0.5 - a, 11.0), -29), a + 0.3, 1.0, 0.25)
put(fx, norm(powerup(), -20), T_TAG4 + 0.45, 1.0, 0.0)

# ---------------------------------------------------------------- Ereignisse
a, b = shot("03_energy")
tt = a + 0.25
while tt < a + 1.2:                                   # leere Dose schütteln
    put(fx, tonk(1400 + 300 * rs.rand(), 0.25)[:int(0.08 * SR)], tt, 0.5, 0.25)
    tt += 0.07 + 0.03 * rs.rand()
for txt in ("LEER.",):
    for e in TL["events"]:
        if e["kind"] == "schild" and e["text"] == txt:
            put(fx, norm(tonk(430), -15), e["t"], 1.0, 0.0)
a, b = shot("04_kuehl")
put(fx, norm(rauschen(0.25, 300, 3000) + np.concatenate([np.sin(2 * np.pi * 80 * np.arange(int(0.25 * SR)) / SR) *
                                                          np.exp(-np.arange(int(0.25 * SR)) / SR * 20)]), -16), a + 0.02)
put(amb, norm(brummen(b - a, 60.0), -30), a, 1.0, 0.15)
a, b = shot("06_raus")
t_geh = W("p03", 3)
tt = t_geh
while tt < min(b, t_geh + 1.9):
    put(fx, hall(schritt_socke(), "zimmer", 0.1), tt, 0.35, 0.0)
    tt += 0.52
put(fx, norm(rauschen(0.3, 1500, 6000), -26), SCHILD[("p03", "MO")], 1.0, -0.2)      # Kalenderblatt
t_knarz = SCHILD[("p04", "KNARZ")]
put(fx, norm(hall(knarz(0.8), "draussen", 0.12), -12), t_knarz - 0.05, 1.0, -0.1)
put(fx, norm(chor(2.4), -19), SCHILD[("p04", "FEUERBALL")] - 0.3, 1.0, 0.0)
put(fx, norm(wusch(0.5), -18), SH["08_sonne"]["t0"] - 0.45, 1.0, 0.0)
put(fx, norm(zischen(1.0), -15), SCHILD[("p05", "TSSS!")] - 0.02, 1.0, 0.0)
put(fx, norm(geiger(1.2), -17), W("p05", 6) - 0.1, 1.0, 0.15)            # „Atomunfall“
put(fx, norm(freizeichen(0.12) * 0.7, -20), SCHILD[("p05", "100 %")], 1.0, 0.0)
# Vögel: erst einzelne, dann Krach, beim Angriff ganz nah
a11, _ = shot("11_voegel")
_, b12 = shot("12_angriff")
tt = a11 - 0.3
while tt < b12:
    dichte = 0.35 if tt < SCHILD[("p06", "KRÄÄH!")] else 0.13
    put(amb, norm(hall(piep(rs.randint(2, 5), 2800 + 900 * rs.rand()), "draussen", 0.2), -30 + 6 * rs.rand()), tt, 1.0,
        rs.uniform(-0.8, 0.8))
    tt += dichte * (0.5 + rs.rand())
put(fx, norm(hall(piep(4, 3300), "draussen", 0.1), -16), SCHILD[("p06", "PIEP!")], 1.0, -0.4)
put(fx, norm(hall(kraeh(), "draussen", 0.15), -14), SCHILD[("p06", "KRÄÄH!")], 1.0, 0.45)
put(fx, norm(hall(kraeh(0.3), "draussen", 0.15), -19), SCHILD[("p06", "KRÄÄH!")] + 0.45, 1.0, 0.3)
for e in TL["events"]:
    if e["kind"] == "schild" and e["id"] == "p06" and e["text"] == "PIEP!" and e["t"] > SCHILD[("p06", "KRÄÄH!")]:
        put(fx, norm(piep(5, 3600), -17), e["t"], 1.0, 0.5)
t_angriff = SCHILD[("p06", "ANGRIFF!")]
for k in range(5):                                    # Flügelschläge ganz nah
    put(fx, norm(wusch(0.22), -20), t_angriff - 0.5 + 0.18 * k, 1.0, (-0.6, 0.6)[k % 2])
put(fx, norm(np.sin(2 * np.pi * np.cumsum(700 + 500 * np.sin(2 * np.pi * 3 * np.arange(int(0.8 * SR)) / SR)) / SR) *
             np.minimum(1, np.arange(int(0.8 * SR)) / SR / 0.03), -22), t_angriff, 1.0, 0.0)   # Alarm-Heuler
# Müllmann: Tonne rollt, Lächeln blitzt
a, b = shot("13_muellmann")
put(fx, norm(hall(rauschen(b - a, 90, 700) * (0.6 + 0.4 * np.sin(2 * np.pi * 11 * np.arange(int((b - a) * SR)) / SR)),
                  "draussen", 0.1), -27), a, 1.0, -0.3)
put(fx, norm(glocke()[:int(0.5 * SR)] * np.exp(-np.arange(int(0.5 * SR)) / SR * 6), -20), SCHILD[("p07", ":)")], 1.0, 0.2)
put(fx, norm(impact(0.6), -14), W("p07", len(LN["p07"]["words"]) - 1) - 0.02, 1.0, 0.0)   # das letzte „Niemand.“
# Rennen in Socken: dumpfe Schritte, Atem, Vorbeiflug
t_r0, t_r1 = S("p08") - 0.2, S("p09") + 1.8
tt = t_r0
while tt < t_r1:
    put(fx, hall(schritt_socke(), "draussen", 0.06), tt, 0.55, rs.uniform(-0.15, 0.15))
    tt += 0.3
tt = t_r0 + 0.1
while tt < t_r1:
    put(fx, norm(atem(), -31), tt, 1.0, 0.0)
    tt += 0.62
put(fx, norm(wusch(0.4), -19), SH["18_headset"]["t0"] + 0.4, 1.0, 0.5)
# Kiosk: Glöckchen, Plattenkratzer, Kasse, Dosen
put(fx, norm(hall(glocke(), "kiosk", 0.15), -15), SCHILD[("p09", "KLING!")], 1.0, -0.2)
put(fx, norm(kratzer(), -13), SCHILD[("p09", "SEKTE?!")] - 0.05, 1.0, 0.0)
put(fx, norm(hall(np.concatenate([tonk(1900, 0.6)[:int(0.12 * SR)], tonk(2400, 0.6)[:int(0.3 * SR)]]), "kiosk", 0.1),
             -22), S("k01") - 0.4, 1.0, 0.3)          # Kassen-Piep
t12 = W("p12", 2)
for k in range(6):                                    # zwölf Dosen knallen auf die Theke
    put(fx, norm(hall(tonk(480 + 90 * rs.rand()), "kiosk", 0.1), -14 - 2 * rs.rand()), t12 + 0.035 * k, 1.0,
        rs.uniform(-0.4, 0.4))
put(fx, norm(impact(0.5), -16), t12 + 0.1, 1.0, 0.0)
# draußen: höher, verfolgt
put(fx, norm(floete_hoch(0.55), -17), SCHILD[("p13", "HÖHER?!")] - 0.1, 1.0, 0.0)
a, b = shot("25_verfolgt")
put(fx, norm(riser(b - a + 0.2, 1.0), -19), a, 1.0, 0.0)
# Anruf: Freizeichen, Abheben
t_mama = SCHILD[("p14", "MAMA")]
put(fx, norm(bp(freizeichen(0.8), 300, 3400), -24), t_mama + 0.25, 1.0, 0.1)
put(fx, norm(click(0.02, 800, 4000, 200), -24), W("p14", 6) - 0.12, 1.0, 0.1)
# Stille: nur Grillen (Musik ist aus)
put(amb, norm(grillen(S("m01") - S("p15") + 0.8), -27), S("p15") - 0.1, 1.0, -0.3)
put(amb, norm(grillen(S("m01") - S("p15") + 0.6)[::-1], -33), S("p15") + 0.2, 1.0, 0.4)
put(fx, norm(womp(), -18), E("m01") + 0.12, 1.0, 0.0)
# zurück ins Haus: Tür knallt, Rollladen
a, b = shot("30_rein")
t_knall = a + 1.05 + 0.22
_tz = probe("tuer_zu", -4)
if _tz is not None:
    i = int(np.argmax(np.abs(_tz[:int(2 * SR)])))
    put(fx, hall(_tz, "draussen", 0.1), t_knall - i / SR, 0.85, 0.0)
else:
    put(fx, norm(impact(0.7), -10), t_knall, 1.0, 0.0)
a, b = shot("31_rollladen")
put(fx, norm(hall(rollladen(), "zimmer", 0.1), -12), a + 0.1, 1.0, -0.3)

# ---------------------------------------------------------------- Ausgabe
fx_amb = fx + amb
mix = voice + mus + fx_amb
mix_om = voice + fx_amb
for nm, x in (("mix", mix), ("mix_ohne_musik", mix_om), ("voice", voice)):
    pk = np.abs(x).max()
    y = x / pk * 10 ** (-1.0 / 20) if pk > 10 ** (-1.0 / 20) else x
    sf.write(os.path.join(BUILD, f"{nm}.wav"), y.astype(np.float32), SR)
sprech = np.abs(voice).mean(1) > 1e-3
print(f"Stimme {rms_db(voice[sprech]):6.1f} dB  Musik {rms_db(mus[mus.any(1)]):6.1f} dB  "
      f"Geräusche {rms_db(fx_amb[fx_amb.any(1)]):6.1f} dB  Dauer {D:.2f} s")
