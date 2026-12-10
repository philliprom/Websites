"""Ton für SO HIGH · Folge 6 „Weihnachtsmarkt“ – nur Stimme und Geräusche, keine Musik (den Sound legt der Kanal in
TikTok darunter). Erzähler nah und trocken; Kassierer draußen am Punschstand. Nach jedem „high“ (und nach „drunk“) nur
Crash und Snap.

Geräusche synthetisch: Uhr, Tastatur, Pling, Grillen (der Baum klopft nicht mehr), FLUPP, Boing, Lichterkette,
Badelatschen auf dem Pflaster, Schlittenschellen, Marktgemurmel, Schlucke, HICKS, Umarmungs-Quietschen, Chor-„Aaah“,
Dackel-Beller, Karussell-Glocke und Drehorgel („Jingle Bells“, gemeinfrei), Kinderchor auf „la“ und sein falsches
Kazoo („Stille Nacht“, gemeinfrei), Zähler-Plings, Plattenkratzer vor der Pointe, Sprühsahne, Streusel-Glitzer.

  <vx>/bin/python sound.py      liest timeline.json, build/shots.json; schreibt build/mix_ohne_musik.wav (Stimme +
                                Geräusche) und build/voice.wav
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


def WE(i, k):
    return LN[i]["start"] + LN[i]["words"][k][1]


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
    if l["who"] == "kassierer":     # draußen am Punschstand
        w = hall(w, "draussen", 0.05)
        w = w * 10 ** ((-18.2 - rms_db(w[np.abs(w) > 1e-4])) / 20)
        put(voice, w, l["start"], 1.0, 0.05)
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


def shaker(dur=0.09, hell=1.0):
    """Shaker: kurzes, helles Rauschen mit weichem Anschlag."""
    m = int(dur * SR)
    k = np.arange(m) / SR
    return bp(rs.randn(m), 4500 * hell, 13000) * np.minimum(1, k / 0.006) * np.exp(-k * 38) * 0.32


SHAKER = [shaker(0.09, 0.9 + 0.2 * rs.rand()) for _ in range(8)]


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
        for s16 in range(4):   # Shaker in Sechzehnteln, Akzent auf dem Nachschlag
            sb = SHAKER[(b * 4 + s16) % len(SHAKER)]
            j = int((t0 + s16 * BEAT / 4) * SR)
            q = max(0, min(len(sb), m - j))
            dr[j:j + q] += sb[:q] * (0.6 if s16 == 2 else 0.3)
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


def impact_teile(g=1.0):
    """Schlag in zwei Teilen (beide mit Hall): Tiefbass-Boom und Crash mit Snap."""
    m = int(1.6 * SR)
    k = np.arange(m) / SR
    sub = np.sin(2 * np.pi * np.cumsum(32 + 60 * np.exp(-k * 10)) / SR) * np.exp(-k * 2.6)
    crash = bp(rs.randn(m), 2500, 11000) * np.exp(-k * 3.5) * 0.35
    snap = bp(rs.randn(m), 300, 3000) * np.exp(-k * 25) * 0.6
    return hall(sub * 1.1, "draussen", 0.18) * g, hall(crash + snap, "draussen", 0.18) * g


def impact(g=1.0):
    tief, hoch = impact_teile(g)
    return tief + hoch


def high_ende(e):
    """Ende des Worts „high“ eines Refrains (aus den Wortzeiten)."""
    l = next(x for x in TL["lines"] if x["id"] == e["id"])
    for a, b, _w in l["words"]:
        if abs(l["start"] + a - e["high"]) < 0.03:
            return l["start"] + b
    return e["high"] + 0.25


# Folge 5/6: keine Musik. Schlag am Ende jedes „high“: nur Crash und Snap bei den Geräuschen.
HIGHS = [e["high"] for e in REFR]
HIGH_ENDE = [high_ende(e) for e in REFR]
WORT_STARTS = sorted(l["start"] + a for l in TL["lines"] for a, _b, _w in l["words"])


def crash_ducken(sig, at):
    """Folge 6: Setzt gleich danach die nächste Zeile ein, klingt der Crash dort schnell ab (Stimme bleibt frei)."""
    nxt = [t for t in WORT_STARTS if t > at + 0.1]
    if not nxt or nxt[0] - at > 1.2:
        return sig
    i = max(0, int((nxt[0] - at - 0.04) * SR))
    g = np.ones(len(sig))
    r = int(0.06 * SR)
    g[i:i + r] = np.linspace(1, 0.3, len(g[i:i + r]))
    g[i + r:] = 0.3
    return sig * g


for he in HIGH_ENDE:
    tief, hoch = impact_teile()
    s_ = 10 ** (-6.5 / 20) / (np.abs(tief + hoch).max() + 1e-9)
    put(fx, crash_ducken(hoch * s_, he - 0.01), he - 0.01, 1.0, 0.0)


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


# ---------------------------------------------------------------- Geräusche (aus Folge 2)
def floete_runter(dur=0.6):
    m = int(dur * SR)
    k = np.arange(m) / SR
    f = 1700 * (380 / 1700) ** (k / dur) * (1 + 0.015 * np.sin(2 * np.pi * 6 * k))
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.minimum(1, k / 0.03) * np.minimum(1, (dur - k) / 0.08)


def blip(f, dur=0.09):
    m = int(dur * SR)
    k = np.arange(m) / SR
    return (np.sin(2 * np.pi * f * k) * np.exp(-k * 30) + np.sin(2 * np.pi * f * 2 * k) * np.exp(-k * 45) * 0.3) * \
        np.minimum(1, k / 0.002)


def blech(dur=1.3, root=55.0):
    """Stich: tiefe Blechbläser (Sägezähne, der Tiefpass öffnet sich), angezerrt."""
    m = int(dur * SR)
    k = np.arange(m) / SR
    y = sum(saw(f, m, d) for f in (root, root * 1.5, root * 2) for d in (-0.006, 0.0, 0.007))
    sw = np.minimum(1, k / 0.12)
    y = bp(y, None, 900, order=2) * (1 - sw * 0.6) + bp(y, None, 2600, order=2) * sw * 0.6
    env = np.minimum(1, k / 0.02) * np.exp(-k * 1.6)
    return np.tanh(y * env * 1.5)


def tick():
    m = int(0.03 * SR)
    k = np.arange(m) / SR
    return bp(rs.randn(m), 2500, 7000) * np.exp(-k * 250) + np.sin(2 * np.pi * 3100 * k) * np.exp(-k * 160) * 0.4


def wind(dur, g=1.0):
    m = int(dur * SR)
    k = np.arange(m) / SR
    lfo = 0.55 + 0.45 * np.sin(2 * np.pi * 0.23 * k + 1.3) * np.sin(2 * np.pi * 0.07 * k)
    y = bp(rs.randn(m), 180, 900, order=2) * lfo + bp(rs.randn(m), 1200, 2600) * lfo ** 2 * 0.25
    return y * np.minimum(1, k / 0.2) * np.minimum(1, (dur - k) / 0.2) * g


# ---------------------------------------------------------------- Geräusche Folge 3
def ausloeser():
    """Handykamera: zwei mechanische Klicks (Verschluss auf, zu)."""
    out = np.zeros(int(0.16 * SR))
    for t_, g in ((0.0, 1.0), (0.075, 0.7)):
        c = click(0.03, 1200, 7000, 160) * g + tonk(2300, 0.25 * g)[:int(0.03 * SR)]
        i = int(t_ * SR)
        out[i:i + len(c)] += c[:len(out) - i]
    return out


def blitz_pfeifen(dur=0.38):
    """Blitz lädt nach: dünnes, steigendes Pfeifen."""
    m = int(dur * SR)
    k = np.arange(m) / SR
    f = 2200 + 7000 * (k / dur) ** 0.7
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.minimum(1, k / 0.02) * np.exp(-k * 3) * 0.35


def pling(f=1568.0):
    """Benachrichtigung: zwei helle Töne."""
    out = np.zeros(int(0.32 * SR))
    for t_, ff in ((0.0, f), (0.07, f * 1.5)):
        m = int(0.22 * SR)
        k = np.arange(m) / SR
        y = (np.sin(2 * np.pi * ff * k) + 0.3 * np.sin(2 * np.pi * ff * 2 * k)) * np.exp(-k * 18) * np.minimum(1, k / 0.002)
        i = int(t_ * SR)
        out[i:i + m] += y[:len(out) - i]
    return out


def dtmf(ziffern, d=0.1, pause=0.07):
    tab = {"1": (697, 1209), "0": (941, 1336)}
    outs = []
    for z in ziffern:
        fl, fh = tab[z]
        m = int(d * SR)
        k = np.arange(m) / SR
        outs.append((np.sin(2 * np.pi * fl * k) + np.sin(2 * np.pi * fh * k)) * 0.5 * np.minimum(1, k / 0.003)
                    * np.minimum(1, (d - k) / 0.003))
        outs.append(np.zeros(int(pause * SR)))
    return np.concatenate(outs)


def fanfare():
    """Königliche Fanfare (C-Dur): ta-ta-taaa."""
    outs = []
    for fs, dd in (((261.6, 329.6, 392.0), 0.13), ((261.6, 329.6, 392.0), 0.13), ((349.2, 440.0, 523.3), 0.16),
                   ((392.0, 493.9, 587.3), 0.62)):
        m = int(dd * SR)
        k = np.arange(m) / SR
        y = sum(saw(f, m, d) for f in fs for d in (-0.004, 0.005))
        y = bp(y, 200, 3200, order=2) * np.minimum(1, k / 0.015) * np.minimum(1, (dd - k) / 0.04)
        outs.append(y)
        outs.append(np.zeros(int(0.025 * SR)))
    return np.tanh(np.concatenate(outs) * 0.6)


def quietsch(dur=0.22):
    """Edding auf Haut: hohes, ruckelndes Quietschen."""
    m = int(dur * SR)
    k = np.arange(m) / SR
    f = 2600 + 900 * np.sin(2 * np.pi * 13 * k) + 300 * rs.randn(m).cumsum() / np.sqrt(m)
    y = np.sin(2 * np.pi * np.cumsum(f) / SR) * (0.6 + 0.4 * (np.sin(2 * np.pi * 47 * k) > 0))
    return bp(y, 1500, 6000) * np.minimum(1, k / 0.015) * np.minimum(1, (dur - k) / 0.03) * 0.6


def klappern(dur=0.7):
    """Zähneklappern: schnelle, harte Klicks."""
    m = int(dur * SR)
    y = np.zeros(m)
    tt = 0.0
    while tt < dur - 0.02:
        c = click(0.012, 1500, 6000, 500) + tonk(1100 + 300 * rs.rand(), 0.3)[:int(0.012 * SR)]
        i = int(tt * SR)
        y[i:i + len(c)] += c[:max(0, min(len(c), m - i))] * (0.6 + 0.4 * rs.rand())
        tt += 1 / 19.0 * (0.85 + 0.3 * rs.rand())
    return y


def flupp():
    """Kapuze klappt hoch: Stoff-Wusch und weicher Plopp."""
    m = int(0.12 * SR)
    k = np.arange(m) / SR
    plopp = np.sin(2 * np.pi * np.cumsum(180 - 90 * k / 0.12) / SR) * np.exp(-k * 35)
    return np.concatenate([wusch(0.22) * 0.8, plopp * 1.2])


def ching():
    """Glanz auf der Sonnenbrille."""
    m = int(0.9 * SR)
    k = np.arange(m) / SR
    y = sum(a * np.sin(2 * np.pi * f * k) * np.exp(-k * d) for f, a, d in
            ((3520, 1.0, 5), (5274, 0.6, 7), (7040, 0.4, 9), (4186, 0.5, 6)))
    return y * np.minimum(1, k / 0.002)


def latsch():
    """Badelatschen-Schritt: Klatsch der Sohle an der Ferse."""
    m = int(0.09 * SR)
    k = np.arange(m) / SR
    return bp(rs.randn(m), 700, 3500) * np.exp(-k * 70) + bp(rs.randn(m), 120, 500) * np.exp(-k * 40) * 0.6


def winseln(dur=0.5):
    """Dackel winselt."""
    m = int(dur * SR)
    k = np.arange(m) / SR
    f = 950 + 450 * np.sin(np.pi * k / dur) + 25 * np.sin(2 * np.pi * 7 * k)
    y = np.sin(2 * np.pi * np.cumsum(f) / SR) + 0.3 * np.sin(2 * np.pi * np.cumsum(2 * f) / SR)
    return bp(y, 600, 4000) * np.sin(np.pi * k / dur) ** 1.5 * 0.6


def kinderlachen(dur, f0=430.0, rate=5.6):
    """Kicherndes „ha-ha-ha“: Stimmimpulse durch Vokalformanten (a), mit Hauch."""
    m = int(dur * SR)
    y = np.zeros(m)
    tt, k_ = 0.0, 0
    while tt < dur - 0.12:
        hd = 0.11
        mm = int(hd * SR)
        kk = np.arange(mm) / SR
        f = f0 * (1.08 - 0.12 * kk / hd) * (1 - 0.05 * (k_ % 4))
        src = np.sign(np.sin(2 * np.pi * np.cumsum(f) / SR)) * 0.5 + rs.randn(mm) * 0.15
        v = bp(src, 750, 1150, order=2) * 1.3 + bp(src, 1250, 1700, order=2) * 0.8 + bp(src, 2600, 3200) * 0.25
        hauch = bp(rs.randn(int(0.03 * SR)), 900, 4000) * 0.35
        v[:len(hauch)] += hauch
        v *= np.minimum(1, kk / 0.025) * np.minimum(1, (hd - kk) / 0.04)
        i = int(tt * SR)
        y[i:i + mm] += v[:max(0, min(mm, m - i))]
        tt += 1 / rate * (0.9 + 0.2 * rs.rand())
        k_ += 1
    return y * np.minimum(1, (dur - np.arange(m) / SR) / 0.15).clip(0, 1)


def glitzer(dur=1.0, dichte=26.0):
    """Sternchen: zufällige helle Glöckchen."""
    m = int(dur * SR)
    y = np.zeros(m)
    tt = 0.0
    while tt < dur - 0.05:
        mm = int(0.35 * SR)
        kk = np.arange(mm) / SR
        f = rs.uniform(3000, 8000)
        g = np.sin(2 * np.pi * f * kk) * np.exp(-kk * rs.uniform(10, 18)) * rs.uniform(0.4, 1.0)
        i = int(tt * SR)
        y[i:i + mm] += g[:max(0, min(mm, m - i))]
        tt += rs.exponential(1 / dichte)
    return y * 0.4


def dosen_theke(n_=12, dur=0.32):
    """Zwölf Dosen knallen auf die Theke."""
    y = np.zeros(int((dur + 0.4) * SR))
    for j in range(n_):
        c = tonk(380 + 160 * rs.rand(), 0.8 + 0.4 * rs.rand())
        c[:int(0.004 * SR)] += bp(rs.randn(int(0.004 * SR)), 800, 6000) * 1.5
        i = int(rs.uniform(0, dur) * SR)
        y[i:i + len(c)] += c[:len(y) - i]
    return y


def kasse():
    """Ka-tsching: Glocke der Ladenkasse, Schublade, Münzen."""
    m = int(0.9 * SR)
    k = np.arange(m) / SR
    glo = sum(a * np.sin(2 * np.pi * f * k) * np.exp(-k * d) for f, a, d in ((2637, 1, 4), (3951, 0.5, 6), (5274, 0.3, 8)))
    sch = np.zeros(m)
    i = int(0.02 * SR)
    sch[i:i + int(0.08 * SR)] += bp(rs.randn(int(0.08 * SR)), 150, 1200) * np.exp(-np.arange(int(0.08 * SR)) / SR * 30)
    muenz = np.zeros(m)
    for _ in range(9):
        c = tonk(rs.uniform(3000, 5200), 0.2)[:int(0.08 * SR)]
        j = int(rs.uniform(0.05, 0.35) * SR)
        muenz[j:j + len(c)] += c
    return glo * 0.8 + sch + muenz


def tipp():
    """Finger tippt auf die Schulter (Stoff)."""
    m = int(0.08 * SR)
    k = np.arange(m) / SR
    return bp(rs.randn(m), 150, 1100) * np.exp(-k * 55) + np.sin(2 * np.pi * 160 * k) * np.exp(-k * 50) * 0.5


def herzschlag():
    out = np.zeros(int(0.6 * SR))
    for t_, g in ((0.0, 1.0), (0.2, 0.7)):
        m = int(0.16 * SR)
        k = np.arange(m) / SR
        y = np.sin(2 * np.pi * np.cumsum(55 - 15 * k / 0.16) / SR) * np.exp(-k * 22) * g
        i = int(t_ * SR)
        out[i:i + m] += y[:len(out) - i]
    return out


def kaelte_pfiff(dur=0.7):
    """Eisiger Windstoß „untenrum“: pfeifendes Rauschen, fallend."""
    m = int(dur * SR)
    k = np.arange(m) / SR
    f = 1500 - 700 * k / dur
    ton = np.sin(2 * np.pi * np.cumsum(f) / SR) * 0.25
    return (bp(rs.randn(m), 500, 3000) * 0.6 + ton) * np.sin(np.pi * k / dur) ** 1.2


def kuehlschrank(dur):
    m = int(dur * SR)
    k = np.arange(m) / SR
    y = sum(np.sin(2 * np.pi * 50 * h * k) / h for h in (1, 2, 3)) * 0.4 + np.sin(2 * np.pi * 120 * k) * 0.15
    y = y * (1 + 0.1 * np.sin(2 * np.pi * 0.3 * k)) + bp(rs.randn(m), 80, 400) * 0.3
    return y * np.minimum(1, k / 0.1) * np.minimum(1, (dur - k) / 0.1)


def stadt(dur):
    """Stadt am Tag: tiefes Rauschen, ab und zu ein fernes Auto."""
    m = int(dur * SR)
    k = np.arange(m) / SR
    y = bp(rs.randn(m), 50, 320, order=2)
    tt = rs.uniform(0.3, 2.0)
    while tt < dur - 0.5:
        L = rs.uniform(1.8, 3.0)
        mm = int(L * SR)
        kk = np.arange(mm) / SR
        auto = bp(rs.randn(mm), 120, 1600) * np.sin(np.pi * kk / L) ** 2 * 1.4
        i = int(tt * SR)
        y[i:i + mm] += auto[:max(0, min(mm, m - i))]
        tt += L + rs.uniform(1.5, 4.0)
    return y * np.minimum(1, k / 0.1) * np.minimum(1, (dur - k) / 0.1)



# ---------------------------------------------------------------- Geräusche Folge 4
def hz(n):
    return 440.0 * 2 ** ((n - 69) / 12)


def schellen(dur=1.2, takt=0.12):
    """Schlittenschellen: helle Metall-Stöße im Achteltakt, leicht unregelmäßig."""
    m = int(dur * SR)
    y = np.zeros(m)
    t = 0.0
    while t < dur - 0.06:
        L = int(0.1 * SR)
        k = np.arange(L) / SR
        s_ = sum(np.sin(2 * np.pi * f * (1 + 0.01 * rs.randn()) * k + rs.rand() * 6) for f in (5200, 6100, 7300, 8600))
        s_ = s_ * np.exp(-k * 36) * 0.25 + bp(rs.randn(L), 4500, 11000) * np.exp(-k * 45) * 0.5
        i = int(t * SR)
        j = min(m, i + L)
        y[i:j] += s_[:j - i] * (0.7 + 0.3 * rs.rand())
        t += takt * (1 + 0.15 * rs.randn())
    k = np.arange(m)
    return y * np.minimum(1, k / (0.08 * SR)) * np.minimum(1, (m - k) / (0.25 * SR))


def boing(dur=0.5):
    """Feder-Boing (Geweih ploppt auf)."""
    m = int(dur * SR)
    k = np.arange(m) / SR
    f = 190 * (1 + 0.55 * np.exp(-k * 6) * np.sin(2 * np.pi * 13 * k)) + 70 * np.exp(-k * 5)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-k * 5.5) * np.minimum(1, k / 0.004)


def plopp(f0=700.0):
    """Nasser Plopp (Gurkenscheibe)."""
    m = int(0.13 * SR)
    k = np.arange(m) / SR
    f = f0 * np.exp(-k * 18) + 170
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-k * 32) * np.minimum(1, k / 0.002)


def voegel(dur):
    """Gezwitscher: kurze Pfeif-Folgen (Idylle, alle entspannt)."""
    m = int(dur * SR)
    y = np.zeros(m)
    t = 0.05
    while t < dur - 0.4:
        f0 = rs.uniform(2600, 4300)
        for j in range(rs.randint(2, 6)):
            L = int(rs.uniform(0.05, 0.09) * SR)
            k = np.arange(L) / SR
            f = f0 * (1 + 0.28 * np.sin(np.pi * k / (L / SR))) * (1 + 0.07 * j)
            s_ = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.sin(np.pi * k / (L / SR)) ** 2
            i = int((t + j * 0.09) * SR)
            if i + L < m:
                y[i:i + L] += s_
        t += rs.uniform(0.45, 1.0)
    return y


def ton_folge(noten, takt, stimme, nachhall=0.0):
    """Melodie: noten = [(MIDI-Ton, Länge in Takteinheiten)], stimme(f, L) -> Signal; mit Nachklang überlappend."""
    gesamt = sum(v for _, v in noten) * takt + nachhall + 0.05
    y = np.zeros(int(gesamt * SR))
    t = 0.0
    for n_, v in noten:
        if n_ is not None:
            sig = stimme(hz(n_), v * takt + nachhall)
            i = int(t * SR)
            j = min(len(y), i + len(sig))
            y[i:j] += sig[:j - i]
        t += v * takt
    return y


def _spielzeug(f, dur):
    m = int(dur * SR)
    k = np.arange(m) / SR
    y = np.sign(np.sin(2 * np.pi * f * k)) * 0.5 + np.sign(np.sin(2 * np.pi * 2 * f * k)) * 0.15
    return y * np.minimum(1, k / 0.004) * np.exp(-k * 2.5) * np.minimum(1, (dur - k) / 0.02)


def elch_lied(dur=None, viertel=0.16):
    """Der Plüschelch singt „Jingle Bells“ (gemeinfrei) aus einem winzigen Lautsprecher."""
    noten = [(76, 1), (76, 1), (76, 2), (76, 1), (76, 1), (76, 2), (76, 1), (79, 1), (72, 1.5), (74, 0.5), (76, 4)]
    y = ton_folge(noten, viertel, _spielzeug)
    y = np.tanh(bp(y, 650, 4200) * 2.2) * 0.5
    if dur is not None:
        y = y[:int(dur * SR)]
    fo = int(0.06 * SR)
    y[-fo:] *= np.linspace(1, 0, fo)
    return y


def _kazoo(f, dur):
    m = int(dur * SR)
    k = np.arange(m) / SR
    schief = 1 + 0.022 * rs.randn()                       # schief gesungen
    ff = f * schief * (1 + 0.014 * np.sin(2 * np.pi * 5.6 * k)) * (1 + 0.035 * np.minimum(1, k / 0.6))
    ph = np.cumsum(ff) / SR
    y = 2 * (ph % 1) - 1
    y = y + 0.35 * bp(rs.randn(m), 1500, 4200) * (0.5 + 0.5 * np.sin(2 * np.pi * ph))      # Schnarren
    y = bp(y, 420, 950) * 1.2 + bp(y, 1100, 1700) * 0.8 + bp(y, 2400, 3300) * 0.3          # näselnd
    return y * np.minimum(1, k / 0.025) * np.minimum(1, (dur - k) / 0.03)


def kazoo_stille_nacht(dur, achtel=0.13):
    """Er singt „Stille Nacht“ (gemeinfrei) – schief, mit Inbrunst. Bricht nach dur ab."""
    noten = [(67, 3), (69, 1), (67, 2), (64, 6), (67, 3), (69, 1), (67, 2), (64, 6), (74, 4), (74, 2), (71, 6)]
    y = ton_folge(noten, achtel, _kazoo)[:int(dur * SR)]
    fo = int(0.04 * SR)
    y[-fo:] *= np.linspace(1, 0, fo)
    return y


def _spieluhr(f, dur):
    f = f * 2
    m = int(max(dur, 1.4) * SR)
    k = np.arange(m) / SR
    y = sum(a * np.sin(2 * np.pi * f * h * k) * np.exp(-k * d) for h, a, d in ((1, 1.0, 3.0), (3.0, 0.3, 8), (5.4, 0.1, 14)))
    return y * np.minimum(1, k / 0.002)


def spieluhr(achtel=0.17):
    """Spieluhr mit „Stille Nacht“ (Rückgriff auf sein Ständchen)."""
    noten = [(67, 3), (69, 1), (67, 2), (64, 6), (67, 3), (69, 1), (67, 2), (64, 6)]
    return ton_folge(noten, achtel, _spieluhr, nachhall=1.2) * 0.5


def dingdong():
    """Türklingel: zwei Töne mit Glockenobertönen."""
    out = np.zeros(int(1.7 * SR))
    for t, f in ((0.0, 659.3), (0.42, 523.3)):
        L = int(1.2 * SR)
        k = np.arange(L) / SR
        y = sum(a * np.sin(2 * np.pi * f * h * k) * np.exp(-k * d) for h, a, d in ((1, 1, 2.2), (2.0, 0.25, 4), (3.0, 0.12, 6)))
        y *= np.minimum(1, k / 0.003)
        i = int(t * SR)
        out[i:i + L] += y[:len(out) - i]
    return out


def knister(dur=1.0):
    """Chipstüte knistert, dazu zwei Knusper-Bisse."""
    m = int(dur * SR)
    y = np.zeros(m)
    for _ in range(int(dur * 90)):
        L = rs.randint(60, 420)
        i = rs.randint(0, m - L)
        k = np.arange(L) / SR
        y[i:i + L] += rs.randn(L) * np.exp(-k * rs.uniform(300, 900)) * rs.uniform(0.2, 1.0)
    y = bp(y, 1800, 9500) + 0.5 * bp(y, 300, 1500)
    for t in (0.32, 0.62):
        L = int(0.12 * SR)
        k = np.arange(L) / SR
        i = int(t * SR)
        if i + L < m:
            y[i:i + L] += bp(rs.randn(L), 500, 4000) * np.exp(-k * 30) * 2.2
    k = np.arange(m)
    return y * np.minimum(1, k / (0.03 * SR)) * np.minimum(1, (m - k) / (0.1 * SR))


def schnarchen(dur=1.3):
    """Schnarcher: rasselndes Einatmen, dann pfeifendes Ausatmen."""
    m1 = int(dur * 0.6 * SR)
    k = np.arange(m1) / SR
    rassel = 0.5 + 0.5 * np.sign(np.sin(2 * np.pi * 27 * k))
    ein = bp(rs.randn(m1), 120, 1100) * rassel + saw(52 + 12 * k / (dur * 0.6), m1) * 0.3 * rassel
    ein = bp(ein, 70, 1400) * np.sin(np.pi * k / (dur * 0.6)) ** 1.5
    m2 = int(dur * 0.4 * SR)
    k2 = np.arange(m2) / SR
    f = 1250 - 350 * k2 / (dur * 0.4)
    aus = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.sin(np.pi * k2 / (dur * 0.4)) * 0.25
    aus += bp(rs.randn(m2), 600, 2500) * np.sin(np.pi * k2 / (dur * 0.4)) * 0.15
    return np.concatenate([ein, aus])


def vibrieren(dur=0.38):
    """Handy brummt (auf der Matratze)."""
    m = int(dur * SR)
    k = np.arange(m) / SR
    y = np.sign(np.sin(2 * np.pi * 165 * k)) * 0.6 + np.sin(2 * np.pi * 330 * k) * 0.3
    y = bp(y, 110, 1600) * (0.7 + 0.3 * np.sin(2 * np.pi * 21 * k))
    return y * np.minimum(1, k / 0.01) * np.minimum(1, (dur - k) / 0.02)


# ---------------------------------------------------------------- Geräusche Folge 5
def rascheln(dur, rate=10.0):
    """Zweige rascheln: kurze Rauschstöße (Nadeln), dichter je höher rate."""
    m = int(dur * SR)
    k = np.arange(m) / SR
    env = np.zeros(m)
    tt = 0.0
    while tt < dur:
        i = int(tt * SR)
        L = int(rs.uniform(0.03, 0.09) * SR)
        e = np.exp(-np.arange(L) / SR * rs.uniform(25, 60)) * rs.uniform(0.4, 1.0)
        j = min(m, i + L)
        env[i:j] += e[:j - i]
        tt += rs.exponential(1 / rate)
    y = bp(rs.randn(m), 1800, 9000) * env + bp(rs.randn(m), 500, 1800) * env * 0.4
    return y * np.minimum(1, k / 0.04) * np.minimum(1, (dur - k) / 0.08)


def schleifen(dur):
    """Der Riese schleift über den Gehweg: Reiben und Kratzen der Zweige, im Schritt-Rhythmus ungleichmäßig."""
    m = int(dur * SR)
    k = np.arange(m) / SR
    lfo = 0.55 + 0.45 * np.abs(np.sin(np.pi * 1.25 * k + rs.rand() * 3))
    y = (bp(rs.randn(m), 250, 1200) * 0.8 + bp(rs.randn(m), 2000, 7000) * 0.35) * lfo + rascheln(dur, 6.0) * 0.6
    return y * np.minimum(1, k / 0.15) * np.minimum(1, (dur - k) / 0.15)


def klatsch():
    """Hand knallt den Schein auf den Klapptisch."""
    m = int(0.25 * SR)
    k = np.arange(m) / SR
    return (bp(rs.randn(m), 600, 5000) * np.exp(-k * 45) * 1.2 + np.sin(2 * np.pi * 110 * k) * np.exp(-k * 25) * 0.8
            + bp(rs.randn(m), 150, 600) * np.exp(-k * 30) * 0.6)


def bellen():
    """Ein Dackel-Beller: kurz, rau, Tonhöhe fällt."""
    m = int(0.16 * SR)
    k = np.arange(m) / SR
    ph = np.cumsum(720 - 260 * k / 0.16) / SR
    y = sum(np.sin(2 * np.pi * h * ph) / h ** 0.7 for h in range(1, 9))
    y = bp(np.tanh(y * 1.5) + bp(rs.randn(m), 1000, 4000) * 0.35, 350, 4200)
    return y * np.minimum(1, k / 0.008) * np.exp(-k * 9) * np.minimum(1, (0.16 - k) / 0.03)


def klopf():
    """Knöchel klopft auf Holz: dumpf und kurz."""
    m = int(0.18 * SR)
    k = np.arange(m) / SR
    y = (np.sin(2 * np.pi * 190 * k) * np.exp(-k * 38) + 0.6 * np.sin(2 * np.pi * 430 * k) * np.exp(-k * 55)
         + 0.3 * np.sin(2 * np.pi * 870 * k) * np.exp(-k * 80))
    y[:int(0.004 * SR)] += bp(rs.randn(int(0.004 * SR)), 1500, 6000)
    return y


def rumms():
    """Der Riese knallt gegen die Türzarge."""
    m = int(0.5 * SR)
    k = np.arange(m) / SR
    return (np.sin(2 * np.pi * np.cumsum(95 - 40 * k) / SR) * np.exp(-k * 9)
            + bp(rs.randn(m), 200, 2500) * np.exp(-k * 30) * 0.8)


def zensur(dur=0.32):
    """Piep über dem Fluch."""
    m = int(dur * SR)
    k = np.arange(m) / SR
    return np.sin(2 * np.pi * 1000 * k) * np.minimum(1, k / 0.005) * np.minimum(1, (dur - k) / 0.005)


def grummeln(dur=0.9):
    """Gedämpftes Fluchen aus dem Baum: Kassierer-Stimme rückwärts und dumpf (keine Wörter erkennbar)."""
    w, sr = sf.read(os.path.join(HERE, "tts_cache", "trim", "k01.wav"), dtype="float64")
    w = w.mean(1) if w.ndim > 1 else w
    w = resample_poly(w, SR, sr)[::-1]
    i0 = int(len(w) * 0.2)
    w = w[i0:i0 + int(dur * SR)]
    k = np.arange(len(w)) / SR
    w = bp(w, 150, 900, order=2) * (1 + 0.3 * np.sin(2 * np.pi * 7 * k))
    return w * np.minimum(1, k / 0.03) * np.minimum(1, (len(w) / SR - k) / 0.08)


def gluck():
    """Zwei Schlucke aus der Dose."""
    out = np.zeros(int(0.45 * SR))
    for j, f0 in enumerate((210.0, 180.0)):
        m = int(0.12 * SR)
        k = np.arange(m) / SR
        i = int(j * 0.22 * SR)
        out[i:i + m] += np.sin(2 * np.pi * np.cumsum(f0 - 70 * k / 0.12) / SR) * np.sin(np.pi * k / 0.12)
    return out


def kazoo_tannenbaum(dur, achtel=0.15):
    """Er singt „O Tannenbaum“ (Volksweise, gemeinfrei) – schief und laut. Bricht nach dur ab."""
    noten = [(62, 1), (67, 1.5), (67, 0.5), (67, 2), (69, 2), (71, 1.5), (71, 0.5), (71, 3),
             (71, 1), (69, 1), (71, 1), (72, 2), (66, 2), (69, 2), (67, 2)]
    y = ton_folge(noten, achtel, _kazoo)[:int(dur * SR)]
    fo = int(0.06 * SR)
    y[-fo:] *= np.linspace(1, 0, fo)
    return y


# ---------------------------------------------------------------- Geräusche Folge 6
def gemurmel(dur, stimmen=8):
    """Marktgemurmel: viele ferne Stimmen (Silben-Hüllkurven auf Stimmimpulsen mit Vokalformanten), keine Wörter."""
    m = int(dur * SR)
    k = np.arange(m) / SR
    y = np.zeros(m)
    for _ in range(stimmen):
        f0 = rs.uniform(105, 240)
        f = f0 * (1 + 0.08 * np.sin(2 * np.pi * rs.uniform(0.3, 0.8) * k + rs.rand() * 6))
        src = 2 * ((np.cumsum(f) / SR) % 1) - 1
        silben = np.clip(np.sin(2 * np.pi * rs.uniform(3.0, 4.6) * k + rs.rand() * 6), 0, 1) ** 1.5
        saetze = np.clip(np.sin(2 * np.pi * rs.uniform(0.12, 0.3) * k + rs.rand() * 6) + 0.3, 0, 1)
        v = bp(src, 300, 900, order=2) + bp(src, 1100, 2200, order=2) * 0.5
        y += v * silben * saetze * rs.uniform(0.5, 1.0)
    y = bp(y, 200, 2500) + bp(rs.randn(m), 300, 1500) * 0.15
    return hall(y, "draussen", 0.5) * np.minimum(1, k / 0.15) * np.minimum(1, (dur - k) / 0.15)


def hicks():
    """Schluckauf „hick“: harter Stimmeinsatz, Tonhöhe springt hoch, Vokal i, abrupt zu."""
    m = int(0.14 * SR)
    k = np.arange(m) / SR
    f = 250 + 330 * np.minimum(1, k / 0.045)
    src = 2 * ((np.cumsum(f) / SR) % 1) - 1
    y = bp(src, 250, 450, order=2) * 1.2 + bp(src, 2000, 2600, order=2) * 0.9 + bp(src, 2900, 3400) * 0.3
    y = y * np.minimum(1, k / 0.004) * np.clip((0.1 - k) / 0.012, 0, 1)
    y[:int(0.006 * SR)] += bp(rs.randn(int(0.006 * SR)), 800, 6000) * 1.5
    i = int(0.1 * SR)
    kl = click(0.01, 1500, 5000, 600) * 0.8
    y[i:i + len(kl)] += kl[:m - i]
    return y


def schluck(f0=200.0):
    """Ein großer Schluck (Gluck)."""
    m = int(0.13 * SR)
    k = np.arange(m) / SR
    return np.sin(2 * np.pi * np.cumsum(f0 - 75 * k / 0.13) / SR) * np.sin(np.pi * k / 0.13)


STILLE_NACHT = [(67, 3), (69, 1), (67, 2), (64, 6), (67, 3), (69, 1), (67, 2), (64, 6), (74, 4), (74, 2), (71, 6),
                (72, 4), (72, 2), (67, 6)]


def _la(f, dur):
    """Kinderstimme auf „la“: Stimmimpulse, erst dunkel (l), dann offenes a; leichtes Vibrato."""
    m = int(dur * SR)
    k = np.arange(m) / SR
    ff = f * (1 + 0.012 * np.sin(2 * np.pi * 5.2 * k + rs.rand() * 6))
    src = 2 * ((np.cumsum(ff) / SR) % 1) - 1 + rs.randn(m) * 0.06
    a = bp(src, 850, 1250, order=2) * 1.2 + bp(src, 1500, 2000, order=2) * 0.7 + bp(src, 3000, 3600) * 0.2
    l_ = bp(src, 250, 600, order=2) * 0.8
    w = np.minimum(1, k / 0.06)
    return (l_ * (1 - w) + a * w) * np.minimum(1, k / 0.02) * np.minimum(1, (dur - k) / 0.05)


def kinderchor(dur, achtel=0.15):
    """Vier Kinder singen „Stille Nacht“ (gemeinfrei) auf „la“, nicht ganz zusammen."""
    y = np.zeros(int(dur * SR) + SR)
    for j in range(4):
        det = 1 + 0.012 * rs.randn()
        z = ton_folge([(n_, v) for n_, v in STILLE_NACHT], achtel * (1 + 0.01 * rs.randn()),
                      lambda f, d, det=det: _la(f * det, d))
        i = int(rs.uniform(0.0, 0.03) * SR)
        L = min(len(z), len(y) - i)
        y[i:i + L] += z[:L] * rs.uniform(0.7, 1.0)
    y = hall(y[:int(dur * SR)], "draussen", 0.25)
    fo = int(0.15 * SR)
    y[-fo:] *= np.linspace(1, 0, fo)
    return y


def kazoo_falsch(dur, achtel=0.12):
    """Er singt mit – laut und falsch: dieselbe Melodie, jeder Ton daneben (Kazoo wie in Folge 5)."""
    falsch = [1, -1, 2, -2, 1, 3, -1, 2, -3, 1, 2, -2, 1, -1]
    noten = [(n_ + falsch[i % len(falsch)], v) for i, (n_, v) in enumerate(STILLE_NACHT)]
    y = ton_folge(noten, achtel, _kazoo)[:int(dur * SR)]
    fo = int(0.04 * SR)
    y[-fo:] *= np.linspace(1, 0, fo)
    return y


def _orgel(f, dur):
    """Karussell-Orgelpfeife: Grundton mit Obertönen, Tremolo, kurzes Anblasen."""
    m = int(dur * SR)
    k = np.arange(m) / SR
    y = sum(a * np.sin(2 * np.pi * f * h * k) for h, a in ((1, 1.0), (2, 0.55), (3, 0.3), (4, 0.18), (6, 0.08)))
    y = y * (1 + 0.12 * np.sin(2 * np.pi * 6.5 * k)) + bp(rs.randn(m), 1500, 5000) * np.exp(-k * 40) * 0.15
    return y * np.minimum(1, k / 0.015) * np.minimum(1, (dur - k) / 0.03)


JINGLE = [(64, 1), (64, 1), (64, 2), (64, 1), (64, 1), (64, 2), (64, 1), (67, 1), (60, 1.5), (62, 0.5), (64, 4),
          (65, 1), (65, 1), (65, 1.5), (65, 0.5), (65, 1), (64, 1), (64, 1), (64, 0.5), (64, 0.5),
          (64, 1), (62, 1), (62, 1), (64, 1), (62, 2), (67, 2)]
JINGLE_AKK = [48, 48, 48, 48, 41, 48, 50, 43]           # Bass je Takt (C C C C F C D G)


def drehorgel(dur, viertel=0.19):
    """Karussell-Orgel mit „Jingle Bells“ (gemeinfrei) und Umpa-Bass, in Schleife bis dur."""
    mel = ton_folge(JINGLE, viertel, _orgel)
    bass = np.zeros_like(mel)
    for takt, r in enumerate(JINGLE_AKK):
        for schlag, n_ in ((0, r), (2, r + 7)):
            sig = _orgel(hz(n_ - 12), viertel * 0.8) * 0.8
            i = int((takt * 4 + schlag) * viertel * SR)
            j = min(len(bass), i + len(sig))
            bass[i:j] += sig[:j - i]
        for schlag in (1, 3):
            sig = sum(_orgel(hz(n_), viertel * 0.45) for n_ in (r + 12, r + 16, r + 19)) * 0.18
            i = int((takt * 4 + schlag) * viertel * SR)
            j = min(len(bass), i + len(sig))
            bass[i:j] += sig[:j - i]
    y = mel + bass
    reps = int(np.ceil(dur * SR / len(y)))
    y = np.tile(y, reps)[:int(dur * SR)]
    y = np.tanh(bp(y, 150, 6000) * 1.4)
    k = np.arange(len(y)) / SR
    return y * np.minimum(1, k / 0.45) ** 2 * np.minimum(1, (dur - k) / 0.2)


# ---------------------------------------------------------------- Atmosphären je Set
MARKT = [s for s in SHOTS if s["set"] == "markt"]
for s in SHOTS:
    a, b = s["t0"], min(s["t1"], D + 0.5)
    if b - a < 0.05 or s["set"] == "markt":
        continue
    L = b - a + 0.1
    put(amb, norm(brummen(L, 50.0), -37), a, 1.0, 0.0)                        # Zimmer: PC-Lüfter, Netzbrummen
if MARKT:                                                                     # Markt: ein durchgehendes Bett
    a, b = min(s["t0"] for s in MARKT), min(max(s["t1"] for s in MARKT), D + 0.5)
    L = b - a + 0.3
    put(amb, norm(gemurmel(L), -31), a, 1.0, 0.1)                            # Leute an den Buden
    put(amb, norm(wind(L), -37), a, 1.0, -0.25)                               # kalte Luft

# ---------------------------------------------------------------- Ereignisse
def schritte(t0, t1, abstand, db):
    tt, k_ = t0, 0
    while tt < t1:
        put(fx, norm(latsch(), db), tt, 1.0, -0.15 if k_ % 2 else 0.15)
        tt += abstand
        k_ += 1


# p01: Uhr bei „264 STUNDEN“, Tippen bei der Suche, Pling auf „Weihnachtsmarkt“, Schreck-Flöte bei „Menschen“
t_uhr = SCHILD[("p01", "264 STUNDEN")]
for d in (0.0, 0.33):
    put(fx, norm(tick(), -25), t_uhr + d, 1.0, 0.2)
a, b = shot("01c_suche")
put(fx, norm(tasten(min(0.55, b - a), 11.0), -27), a + 0.02, 1.0, -0.1)
put(fx, norm(pling(1568.0), -23), W("p01", 10) + 0.1, 1.0, 0.0)
put(fx, norm(floete_runter(0.36), -25), W("p01", 12) + 0.12, 1.0, 0.0)
# p02: der Baum raschelt; „Er klopft nicht mehr.“: er lauscht, nur Grillen; Ching bei „Gutes Zeichen“
put(fx, norm(rascheln(0.7, 8.0), -30), S("p02") + 0.3, 1.0, 0.2)
t_g0, t_g1 = W("p02", 9), W("p02", 12) + 0.1
put(fx, norm(grillen(t_g1 - t_g0), -31), t_g0, 1.0, 0.0)
put(fx, norm(ching(), -22), W("p02", 13), 1.0, 0.2)
# p03: FLUPP (Mütze), Boing (Geweih), Lichterkette an, dreimal runtergucken, Ching nach „kontrolliert“
put(fx, norm(flupp(), -18), SCHILD[("p03", "FLUPP")] - 0.2, 1.0, 0.0)
put(fx, norm(boing(0.45), -21), W("p03", 1) - 0.02, 1.0, 0.1)
put(fx, norm(powerup(), -23), W("p03", 2) - 0.02, 1.0, 0.0)
put(fx, norm(glitzer(1.0), -25), W("p03", 2) + 0.1, 1.0, 0.0)
t_z = W("p03", 4)
for k_ in range(3):
    put(fx, norm(wusch(0.16), -28), t_z + 0.24 * k_ - 0.08, 1.0, 0.0)
put(fx, norm(ching(), -21), t_z + 0.75, 1.0, 0.2)
# p04: Schellen am Markttor, Badelatschen auf dem Pflaster, die Nadeln im Bart knistern
a, b = shot("04a_markt")
put(fx, norm(schellen(1.3, 0.13), -27), a + 0.05, 1.0, 0.25)
schritte(a + 0.1, b, 0.31, -27)
put(fx, norm(rascheln(0.45, 12.0), -28), W("p04", 13), 1.0, 0.15)
# p05: Blick runter auf die Hose, „Alles da.“, Pling auf „Den größten.“
put(fx, norm(floete_runter(0.35), -23), WE("p05", 5) - 0.05, 1.0, 0.0)            # nach „Hose.“
put(fx, norm(ching(), -21), W("p05", 7), 1.0, 0.2)
put(fx, norm(pling(1568.0), -23), W("p05", 13), 1.0, 0.0)
# k01: die Riesentasse ploppt hoch (Plopp, Glitzer)
t_m = W("k01", 7)
put(fx, norm(plopp(520.0), -19), t_m - 0.08, 1.0, 0.0)
put(fx, norm(glitzer(0.9), -24), t_m, 1.0, 0.1)
# p06: drei Schlucke, HICKS, Flöte hoch bei „warm“; nach „drunk“ Crash wie nach jedem „high“
t_a = W("p06", 0)
for k_ in range(3):
    put(fx, norm(schluck(205.0 - 15 * k_), -25), t_a + 0.1 + 0.3 * k_, 1.0, 0.0)
T_HICKS = min(W("p06", 2) - 0.16, WE("p06", 1) + 0.08)          # in der Pause nach „Schlucke.“ (wie shots.py)
put(fx, norm(hicks(), -14), T_HICKS, 1.0, 0.0)
put(fx, norm(floete_hoch(0.5), -26), W("p06", 4), 1.0, 0.0)
t_dr = WE("p06", 13)
_, hoch_ = impact_teile(0.8)
put(fx, crash_ducken(norm(hoch_, -13), t_dr - 0.01), t_dr - 0.01, 1.0, 0.0)
# p07: Umarmung (Quietschen), die Oma japst und bekreuzigt sich (kurzes „Aaah“); Tanz: der Dackel bellt,
# bei „führt“ dreht er sich (Wusch), er macht es nach (Wusch), Beller
put(fx, norm(quietsch(0.22), -25), W("p07", 1) + 0.15, 1.0, -0.1)
put(fx, norm(atem(0.28), -26), W("p07", 3), 1.0, 0.1)
put(fx, norm(chor(0.9), -28), W("p07", 5), 1.0, -0.1)
a, b = shot("07b_tanz")
put(fx, norm(bellen(), -21), WE("p07", 11) + 0.01, 1.0, 0.2)          # in der Pause nach „Dackel.“
t_f = W("p07", 12)
put(fx, norm(wusch(0.4), -23), t_f + 0.4, 1.0, 0.2)
put(fx, norm(wusch(0.4), -23), t_f + 0.7, 1.0, -0.2)
put(fx, norm(bellen(), -20), WE("p07", 14), 1.0, 0.2)                    # nach „führt.“
# p08: Karussell: Drehorgel leise (blendet langsam ein, „Du fährst“ bleibt frei), im Mitfahren Wusch für Wusch;
# am Ende wird ihm schlecht
a, _ = shot("08a_karussell")
a2, b = shot("08b_runde")
put(fx, norm(drehorgel(b - a + 0.25), -29), a + 0.05, 1.0, 0.1)
put(fx, norm(pling(1760.0), -24), SCHILD[("p08", "11 RUNDEN")], 1.0, 0.0)
tt, k_ = a2 + 0.1, 0
while tt < b - 0.2:
    put(fx, norm(wusch(0.32), -29), tt, 1.0, -0.4 if k_ % 2 else 0.4)
    tt += 0.62
    k_ += 1
put(fx, norm(floete_runter(0.5), -26), W("p08", 9) - 0.3, 1.0, 0.0)
# p09: Kinderchor „Stille Nacht“ auf „la“ (gemeinfrei), leise; ab „Laut“ singt er falsch und laut bis zum Refrain
a, _ = shot("09a_chor")
t_l, t_f = W("p09", 4), W("p09", 5)
put(fx, norm(kinderchor(t_f - a + 0.3), -29), a + 0.03, 1.0, 0.3)
t_r = W("p09", 6) - 0.06
kz = norm(kazoo_falsch(t_r - (t_l - 0.1)), -22)
kk = (t_l - 0.1) + np.arange(len(kz)) / SR                 # unter „Laut.“ und „Falsch.“ leiser, dazwischen voll
g_kz = np.ones(len(kz))
for wi in (4, 5):
    g_kz[(kk > W("p09", wi) - 0.03) & (kk < WE("p09", wi) + 0.02)] = 0.4
g_kz = np.convolve(g_kz, np.ones(int(0.03 * SR)) / int(0.03 * SR), mode="same")
put(fx, kz * g_kz, t_l - 0.1, 1.0, -0.1)
# p10: Badelatschen den Gang entlang; von oben läuft er im Kreis; „4 BUDEN“: vier Blips zum Abzählen
a, b = shot("10a_ausgang")
schritte(a + 0.05, W("p10", 9), 0.33, -27)
a, b = shot("10b_buden")
schritte(a + 0.02, b, 0.26, -29)
t_4 = SCHILD[("p10", "4 BUDEN")]
for k_ in range(4):
    put(fx, norm(blip(880.0 * 1.12 ** k_, 0.08), -28), t_4 + 0.11 * k_, 1.0, 0.0)
# p11: das Handy kommt über die Theke (Wusch); darauf bellt der Dackel blechern; der Zähler rast (Plings werden
# schneller), bei 100.000 Ching und Glitzer
a, b = shot("11a_handy")
put(fx, norm(wusch(0.35), -24), a + 0.02, 1.0, 0.0)
a, b = shot("11b_viral")
put(fx, norm(bp(bellen(), 900, 3500), -29), W("p11", 12) + 0.1, 1.0, 0.25)
t_ende = W("p11", 13) + 0.35                                 # wie viral_ende() in assemble.py
tt, dt_ = a + 0.3, 0.2
while tt < t_ende:
    put(fx, norm(pling(1568.0 * (1.0 + 0.06 * rs.randn())), -26), tt, 1.0, rs.uniform(-0.3, 0.6))
    tt += dt_
    dt_ = max(0.06, dt_ * 0.84)
put(fx, norm(ching(), -22), t_ende, 1.0, 0.25)
put(fx, norm(glitzer(1.0), -23), t_ende + 0.05, 1.0, 0.2)
# k02: nach „Kinderpunsch.“ Plattenkratzer, das Marktgemurmel bricht weg (Stille bis „Mit Sahne“)
t_k = WE("k02", 4)
put(fx, norm(kratzer(), -19), t_k - 0.05, 1.0, 0.0)
t_s0, t_s1 = t_k + 0.05, W("p12", 2)
if t_s1 > t_s0 + 0.2:
    i0, i1 = int(t_s0 * SR), int(t_s1 * SR)
    r = int(0.08 * SR)
    g = np.ones(n)
    g[i0:i1] = 0.12
    g[i0 - r:i0] = np.linspace(1, 0.12, r)
    g[i1:i1 + r] = np.linspace(0.12, 1, r)
    amb *= g[:, None]
# p12: „Null Prozent.“ Der Topf dreht sich (Wusch) und zeigt das Etikett (Tonk); Sprühsahne (Zisch), Streusel
# (Glitzer); „nicht drunk“: Flöte runter
a, b = shot("13a_null")
put(fx, norm(wusch(0.35), -24), a + 0.08, 1.0, 0.0)
put(fx, norm(tonk(660, 1.0), -26), a + 0.45, 1.0, 0.0)
put(fx, norm(zischen(0.45), -25), W("p12", 2), 1.0, 0.1)                # Sprühsahne vor „Sahne“
put(fx, norm(glitzer(0.8), -24), W("p12", 5), 1.0, 0.1)
put(fx, norm(floete_runter(0.4), -25), W("p12", 9) + 0.05, 1.0, 0.0)


# ---------------------------------------------------------------- Ausgabe
fx_amb = fx + amb
mix_om = voice + fx_amb
for nm, x in (("mix_ohne_musik", mix_om), ("voice", voice)):
    pk = np.abs(x).max()
    y = x / pk * 10 ** (-1.0 / 20) if pk > 10 ** (-1.0 / 20) else x
    sf.write(os.path.join(BUILD, f"{nm}.wav"), y.astype(np.float32), SR)
sprech = np.abs(voice).mean(1) > 1e-3
print(f"Stimme {rms_db(voice[sprech]):6.1f} dB  Geräusche {rms_db(fx_amb[fx_amb.any(1)]):6.1f} dB  Dauer {D:.2f} s")
