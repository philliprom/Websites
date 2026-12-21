"""Ton für SO HIGH · „Das Last-Minute-Geschenk“ – nur Stimme und Geräusche, keine Musik (den Sound legt der Kanal in
TikTok darunter). Erzähler nah und trocken, Oma mit etwas Wohnzimmer-Raum. Nach jedem „high“ nur Crash und Snap.

Geräusche synthetisch: Atmosphäre je Set (kalter Wind und Neon auf dem Vorplatz, Kühlregal und Neonröhren im Shop,
PC-Lüfter im Zimmer, Wanduhr bei Oma), Uhr bei „23:41 UHR“, Schiebetür und Ladenklingel, Schritte, der Kanister
schwappt, Glanz bei „klar“, Schnuppern am Duftbaum, Funke bei „anspringt“, Rollgrill und Biss in die Bockwurst, Kauen,
Nackenkissen-Plopp, Gemurmel in der Schlange, Scanner-Piepser, „NOCH 1 TÜRCHEN“-Ton, Münze für Münze und KLIMPER, der
Kassierer schnarcht, Klebeband-Ratschen, Schlittenschellen und Aufreißen an Heiligabend, Womp beim zweiten
Scheibenwischwasser, Rückblick-Wusch, Familie stapft zu Fuß, Fehler-Summer bei „AUTOS: 0“, Dackel bellt, Schnarchen
im Nackenkissen, FOLGEN-Pling, zum Schluss schwappt Omas Kanister und glänzt.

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
    if l["who"] == "zentrale":      # aus dem Kabinenlautsprecher: Bandpass, leicht angezerrt, etwas Kabinenhall
        w = bp(w, 380, 3200, order=3) * 1.6
        w = np.tanh(w * 2.4) / 2.4
        w = hall(w, "nah", 0.12)
        w = w * 10 ** ((-18.3 - rms_db(w[np.abs(w) > 1e-4])) / 20)
        put(voice, w, l["start"], 1.0, 0.0)
    elif l["who"] in ("oma", "mama", "papa"):       # im Wohnzimmer: etwas Raum
        w = hall(w, "zimmer", 0.07)
        w = w * 10 ** ((-17.8 - rms_db(w[np.abs(w) > 1e-4])) / 20)
        put(voice, w, l["start"], 1.0, 0.0)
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
def schuh(hell=1.0):
    """Turnschuh-Schritt auf dem Pflaster: kurzer, gedämpfter Tritt (hell > 1: Kinderschritt)."""
    m = int(0.07 * SR)
    k = np.arange(m) / SR
    return (bp(rs.randn(m), 300 * hell, 2200 * hell) * np.exp(-k * 60) * 0.7
            + bp(rs.randn(m), 80, 300) * np.exp(-k * 45) * 0.5)


def kichern(buf, t, db=-31.0, pan=0.0, dur=0.7):
    put(buf, norm(kinderlachen(dur, 420.0 + 90.0 * rs.rand(), 5.2 + 1.2 * rs.rand()), db), t, 1.0, pan)


# ---------------------------------------------------------------- Geräusche Folge 8
def knurren(dur=1.2):
    """Dackel knurrt: tiefes, rasselndes Rauschen mit leicht schwankendem Grundton."""
    m = int(dur * SR)
    k = np.arange(m) / SR
    grund = bp(rs.randn(m), 70, 520, order=3)
    rassel = 0.55 + 0.45 * np.sin(2 * np.pi * (26 + 5 * np.sin(2 * np.pi * 1.4 * k)) * k)
    ton = np.sin(2 * np.pi * np.cumsum(105 + 18 * np.sin(2 * np.pi * 2.2 * k)) / SR)
    hull = np.minimum(1, k / 0.1) * np.minimum(1, (dur - k) / 0.25)
    return (grund / (np.abs(grund).max() + 1e-9) + ton * 0.35) * rassel * hull


def marimba(f, dur=0.22):
    m = int(dur * SR)
    k = np.arange(m) / SR
    return (np.sin(2 * np.pi * f * k) + 0.25 * np.sin(2 * np.pi * 4 * f * k) * np.exp(-k * 40)) * np.exp(-k * 14)


def klingelton(dur=0.55):
    """Kurzer Handy-Klingelton (Marimba, vier Töne)."""
    out = np.zeros(int(dur * SR) + int(0.25 * SR))
    for t, f in ((0.0, 1318.5), (0.11, 1046.5), (0.22, 1568.0), (0.33, 1318.5)):
        if t < dur:
            x = marimba(f)
            i = int(t * SR)
            out[i:i + len(x)] += x[:len(out) - i]
    return out


def gluckern(dur=0.9):
    """Kaffee wird eingeschenkt: dichte, kleine Glucks über leisem Plätschern."""
    out = bp(rs.randn(int(dur * SR)), 900, 4000) * 0.12
    tt = 0.0
    while tt < dur - 0.1:
        g = gluck()
        i = int(tt * SR)
        out[i:i + len(g)] += g[:len(out) - i] * (0.6 + 0.4 * rs.rand())
        tt += 0.07 + 0.05 * rs.rand()
    k = np.arange(len(out)) / SR
    return out * np.minimum(1, k / 0.05) * np.minimum(1, (dur - k) / 0.15).clip(0)


def kanne_abstellen():
    return tonk(330.0, 1.0) + 0.5 * tonk(990.0, 1.0)


def tasse_klirr():
    return tonk(2350.0, 1.0) + 0.6 * tonk(3100.0, 1.0)


# ---------------------------------------------------------------- Geräusche S2F1 (Tierarzt)
def schnueffeln(n_=3, hoch=1.0, abstand=0.11):
    """Kurzes Schnuppern: n kleine Einatmer durch die Nase (hoch > 1: Dackelnase)."""
    L = int(0.075 * SR)
    k = np.arange(L) / SR
    eins = bp(rs.randn(L), 1100 * hoch, 5200 * hoch) * np.sin(np.pi * k / 0.075) ** 2
    out = np.zeros(int((abstand * n_ + 0.1) * SR))
    for j in range(n_):
        i = int(j * abstand * (1 + 0.1 * rs.randn()) * SR)
        out[i:i + L] += eins[:len(out) - i] * (0.7 + 0.3 * rs.rand())
    return out


def knirsch():
    """Schritt im Schnee: viele winzige Knackser plus dumpfer Tritt."""
    m = int(0.16 * SR)
    k = np.arange(m) / SR
    y = np.zeros(m)
    for _ in range(14):
        i = rs.randint(0, int(0.11 * SR))
        L = rs.randint(40, 200)
        y[i:i + L] += rs.randn(L)[:m - i] * np.exp(-np.arange(L)[:m - i] / SR * 900)
    return bp(y, 700, 5000) * 0.8 + bp(rs.randn(m), 70, 320) * np.exp(-k * 40) * 0.6


def fehler_summer():
    """Computer lehnt ab: zweimal kurzes, tiefes „Bzzt“."""
    out = np.zeros(int(0.34 * SR))
    for t_ in (0.0, 0.17):
        L = int(0.12 * SR)
        k = np.arange(L) / SR
        y = np.sign(np.sin(2 * np.pi * 116 * k)) * np.minimum(1, k / 0.004) * np.minimum(1, (0.12 - k) / 0.01)
        i = int(t_ * SR)
        out[i:i + L] += bp(y, 90, 2400)[:len(out) - i]
    return out


def plumps(dur=0.45):
    """Schnee fällt vom Schild und klatscht auf den Gehweg."""
    m = int(dur * SR)
    k = np.arange(m) / SR
    return bp(rs.randn(m), 60, 700) * np.exp(-k * 13) + bp(rs.randn(m), 900, 3200) * np.exp(-k * 28) * 0.35


def rutsch(dur=0.4):
    """Schnee rutscht vom Schild."""
    m = int(dur * SR)
    k = np.arange(m) / SR
    return bp(rs.randn(m), 400, 2600) * np.sin(np.pi * k / dur) ** 1.5


def marke_klimpern(n_=2):
    """Metallmarke am Halsband (Hund oder du): zwei, drei helle Ticks."""
    return schellen(0.12 * n_ + 0.12, 0.1)


# ---------------------------------------------------------------- Geräusche S2F2 (Kontrolleur)
def busmotor(dur, g=1.0):
    """Stadtbus innen: tiefes Dieselbrummen (leicht schwankend) und Abrollgeräusch."""
    m = int(dur * SR)
    k = np.arange(m) / SR
    f = 31.0 + 1.5 * np.sin(2 * np.pi * 0.23 * k)
    ph = 2 * np.pi * np.cumsum(f) / SR
    y = (np.sin(ph) + 0.5 * np.sin(2 * ph) + 0.3 * np.sin(3 * ph)) * 0.6
    y = y + bp(rs.randn(m), 60, 500) * 0.9
    y = y * (1 + 0.08 * np.sin(2 * np.pi * 1.7 * k))
    return y * g * np.minimum(1, k / 0.05) * np.minimum(1, (dur - k) / 0.05)


def bus_vorbei(dur=3.4):
    """Bus fährt vorbei: Motor schwillt an und ab, die Tonhöhe fällt (Doppler), Reifen rauschen."""
    m = int(dur * SR)
    k = np.arange(m) / SR
    mitte = dur * 0.45
    f = 42.0 * (1 + 0.12 * np.tanh((mitte - k) * 2.5))
    ph = 2 * np.pi * np.cumsum(f) / SR
    mot = np.sin(ph) + 0.6 * np.sin(2 * ph) + 0.4 * np.sin(3 * ph) + 0.2 * np.sin(5 * ph)
    env = 1 / (1 + ((k - mitte) / 0.55) ** 2)
    y = (mot * 0.5 + bp(rs.randn(m), 150, 2500) * 1.2) * env
    return y * np.minimum(1, k / 0.1) * np.minimum(1, (dur - k) / 0.2)


def geraet_tippen(dur, rate=7.0):
    """Tasten am Prüfgerät: kurze, leise Pieptöne in wechselnder Höhe."""
    m = int(dur * SR)
    y = np.zeros(m)
    tt = 0.03
    while tt < dur - 0.08:
        b = blip(rs.choice([1760.0, 1976.0, 2217.0, 2349.0]), 0.035)
        i = int(tt * SR)
        y[i:i + len(b)] += b[:max(0, min(len(b), m - i))]
        tt += rs.uniform(0.7, 1.3) / rate
    return y


def ducken(sig, at, rest=0.3):
    """Setzt kurz danach Sprache ein, wird das Geräusch dort leiser (Stimme bleibt frei)."""
    nxt = [t for t in WORT_STARTS if t > at + 0.08]
    if not nxt or nxt[0] - at > len(sig) / SR:
        return sig
    i = max(0, int((nxt[0] - at - 0.04) * SR))
    g = np.ones(len(sig))
    r = int(0.06 * SR)
    g[i:i + r] = np.linspace(1, rest, len(g[i:i + r]))
    g[i + r:] = rest
    return sig * g


# ---------------------------------------------------------------- Geräusche S2F3 (Casting)
def neon(dur):
    """Neonröhre im Warteraum: 100-Hz-Brummen mit leichtem Sirren."""
    m = int(dur * SR)
    k = np.arange(m) / SR
    y = sum(np.sin(2 * np.pi * 100 * h * k) / h ** 1.3 for h in (1, 2, 3, 5, 7)) * 0.5
    y = y + bp(rs.randn(m), 3000, 9000) * 0.08 * (1 + 0.5 * np.sin(2 * np.pi * 0.37 * k))
    return y * np.minimum(1, k / 0.1) * np.minimum(1, (dur - k) / 0.1)


def stoehnen(dur=1.1, f0=95.0, hell=1.0):
    """Zombie-Komparse stöhnt: tiefes, gezogenes „Uuuh“ (Stimmimpulse durch Vokalfilter), keine Wörter."""
    m = int(dur * SR)
    k = np.arange(m) / SR
    f = f0 * (1 + 0.05 * np.sin(2 * np.pi * 0.9 * k + rs.rand() * 6) - 0.1 * k / dur)
    src = 2 * ((np.cumsum(f) / SR) % 1) - 1
    y = bp(src, 250 * hell, 500 * hell) + 0.5 * bp(src, 600 * hell, 900 * hell) + bp(rs.randn(m), 200, 1500) * 0.15
    return y * np.sin(np.pi * np.clip(k / dur, 0, 1)) ** 0.8


def gaehnen(dur=1.2):
    """Riesiges Gähnen: Einatmen, dann ein langes „Aaaah-oh“, das erst steigt und dann tief abfällt, mit Hauch."""
    m = int(dur * SR)
    k = np.arange(m) / SR
    u = k / dur
    f = np.interp(u, [0, 0.15, 0.4, 0.75, 1.0], [140, 215, 195, 110, 85]) * (1 + 0.025 * np.sin(2 * np.pi * 5.5 * k))
    src = 2 * ((np.cumsum(f) / SR) % 1) - 1
    a = bp(src, 650, 950) + 0.7 * bp(src, 1100, 1400) + 0.25 * bp(src, 2400, 2900)
    o = bp(src, 380, 600) + 0.5 * bp(src, 700, 950) + 0.1 * bp(src, 2300, 2700)
    w = np.clip((u - 0.35) / 0.4, 0, 1)
    hauch = bp(rs.randn(m), 500, 4000) * (0.5 * np.exp(-u * 6) + 0.18)
    stimm = np.clip((u - 0.06) / 0.1, 0, 1)
    env = np.minimum(1, u / 0.12) * np.minimum(1, (1 - u) / 0.15)
    return ((a * (1 - w) + o * w) * stimm + hauch) * env


def pinselstrich(dur=0.2):
    """Puderpinsel streicht übers Gesicht: weiches, helles Wischen."""
    m = int(dur * SR)
    k = np.arange(m) / SR
    s = np.sin(np.pi * k / dur)
    return bp(rs.randn(m), 2500, 9000) * s ** 2 * 0.7 + bp(rs.randn(m), 800, 2500) * s ** 3 * 0.3


def schluchzer(n_=3, f0=230.0):
    """Er weint: kurze, zittrige „Hu-hu-hu“-Stöße (Stimme durch Vokalfilter, viel Hauch)."""
    L = int(0.13 * SR)
    k = np.arange(L) / SR
    out = np.zeros(int((0.19 * n_ + 0.2) * SR))
    for j in range(n_):
        f = f0 * (1 - 0.15 * k / 0.13) * (1 - 0.06 * j) * (1 + 0.04 * np.sin(2 * np.pi * 9 * k))
        src = 2 * ((np.cumsum(f) / SR) % 1) - 1
        y = (bp(src, 300, 700) + 0.4 * bp(src, 800, 1200) + bp(rs.randn(L), 600, 4000) * 0.5) * np.sin(np.pi * k / 0.13) ** 1.5
        i = int(j * 0.19 * SR)
        out[i:i + L] += y[:len(out) - i]
    return out


def dose_schuetteln(dur=1.4, rate=5.0):
    """Leere Dose geschüttelt: hohles Blech-Klonk, darin schwappt der letzte Tropfen."""
    m = int(dur * SR)
    y = np.zeros(m)
    tt = 0.02
    while tt < dur - 0.15:
        L = int(0.12 * SR)
        kk = np.arange(L) / SR
        kl = sum(np.sin(2 * np.pi * f * kk) * a for f, a in ((1180, 1.0), (1730, 0.6), (2950, 0.35))) * np.exp(-kk * 45)
        kl = kl + bp(rs.randn(L), 1500, 6000) * np.exp(-kk * 120) * 0.6
        i = int(tt * SR)
        j = min(m, i + L)
        y[i:j] += kl[:j - i] * rs.uniform(0.6, 1.0)
        g = gluck()[:int(0.14 * SR)] * 0.35
        i2 = i + int(0.04 * SR)
        j2 = min(m, i2 + len(g))
        y[i2:j2] += g[:j2 - i2]
        tt += 1 / rate
    return y


def schlurf(dur=0.32, hell=1.0):
    """Schlurfender Schritt: die Sohle schleift über den Studioboden, dann setzt sie auf."""
    m = int(dur * SR)
    k = np.arange(m) / SR
    y = bp(rs.randn(m), 400 * hell, 3000 * hell) * np.sin(np.pi * np.clip(k / dur, 0, 1)) ** 2 * 0.45
    t_ = schuh()
    i = int((dur - 0.08) * SR)
    y[i:i + len(t_)] += t_[:m - i]
    return y


def schritte(t0, t1, abstand, db, art=None, pan=0.15):
    tt, k_ = t0, 0
    while tt < t1:
        put(fx, norm((art or schuh)(), db), tt, 1.0, -pan if k_ % 2 else pan)
        tt += abstand
        k_ += 1


_V2 = voice.mean(1) ** 2
_VC = np.concatenate([[0.0], np.cumsum(_V2)])


def stimme_db(t, win=0.02):
    """Pegel der Stimmspur um t (gleitendes Fenster)."""
    i, h = int(t * SR), int(win * SR / 2)
    a, b = max(0, i - h), min(len(_V2), i + h)
    return 10 * np.log10((_VC[b] - _VC[a]) / max(1, b - a) + 1e-12)


def luecke(t0, t1, thr=-45.0, step=0.005):
    """Längste echte Sprechpause zwischen t0 und t1, aus der Stimmspur (die Wortzeiten liegen bis 0,2 s daneben)."""
    best, a = (t0, t0), None
    ts = np.arange(t0, t1, step)
    for k, t in enumerate(ts):
        still = stimme_db(t) < thr
        if still and a is None:
            a = t
        if a is not None and (not still or k == len(ts) - 1):
            if t - a > best[1] - best[0]:
                best = (a, t)
            a = None
    return best


def kurve(sig, at, punkte):
    """Lautstärkeverlauf über die Weltzeit: punkte = [(t, faktor), …] (zwischen den Punkten linear)."""
    tt = at + np.arange(len(sig)) / SR
    ts, gs = zip(*punkte)
    return sig * np.interp(tt, ts, gs)


# ---------------------------------------------------------------- Geräusche S2F4 (Aufzug)
def fahrt(dur):
    """Der Aufzug fährt: tiefes Motorbrummen, Surren der Seilrollen, leichtes Rumpeln im Schacht."""
    m = int(dur * SR)
    k = np.arange(m) / SR
    mot = sum(np.sin(2 * np.pi * f * k + rs.rand() * 6) / (j + 1) for j, f in enumerate((48.0, 96.0, 144.0, 192.0)))
    mot = mot * (1 + 0.08 * np.sin(2 * np.pi * 0.7 * k))
    surr = bp(rs.randn(m), 280, 900) * 0.35 * (1 + 0.3 * np.sin(2 * np.pi * 3.1 * k))
    rumpel = bp(rs.randn(m), 40, 160) * 0.5
    return (mot * 0.5 + surr + rumpel) * np.minimum(1, k / 0.3) * np.minimum(1, (dur - k) / 0.3)


def stahl_rumms():
    """Der Aufzug bleibt mit einem Schlag stecken: tiefer Stoß, die Blechkabine scheppert und schwingt nach."""
    m = int(1.4 * SR)
    k = np.arange(m) / SR
    boom = np.sin(2 * np.pi * np.cumsum(70 - 35 * np.minimum(k, 1)) / SR) * np.exp(-k * 5)
    klang = sum(a_ * np.sin(2 * np.pi * f * k + rs.rand() * 6) * np.exp(-k * d) for f, a_, d in
                ((187, 0.5, 4.5), (311, 0.45, 6), (467, 0.35, 7), (743, 0.25, 9), (1130, 0.18, 12), (1720, 0.12, 15)))
    krach = bp(rs.randn(m), 300, 5000) * np.exp(-k * 18) * 0.9
    return boom * 1.2 + klang + krach


def motor_aus(dur=0.9):
    """Der Motor geht aus: das Brummen sackt ab und verstummt."""
    m = int(dur * SR)
    k = np.arange(m) / SR
    ph = 2 * np.pi * np.cumsum(48.0 * (1 - 0.6 * k / dur)) / SR
    return (np.sin(ph) + 0.5 * np.sin(2 * ph) + 0.3 * np.sin(3 * ph)) * (1 - k / dur) ** 1.5


def tastenpiep(f=1760.0, dur=0.09):
    """Taste im Tableau: kurzer Piepton mit Klick."""
    m = int(dur * SR)
    k = np.arange(m) / SR
    y = (np.sin(2 * np.pi * f * k) + 0.2 * np.sin(4 * np.pi * f * k)) * np.minimum(1, k / 0.004) * np.minimum(1, (dur - k) / 0.012)
    c = click(0.01, 1500, 6000, 400)
    y[:len(c)] += c * 0.6
    return y


def alarmglocke(dur=1.2, rate=22.0):
    """Notrufglocke: der Klöppel schlägt schnell gegen die Schale (elektrisches Rrrring)."""
    m = int(dur * SR)
    k = np.arange(m) / SR
    schale = sum(a_ * np.sin(2 * np.pi * f * k) for f, a_ in ((1320, 1.0), (2860, 0.55), (4170, 0.3), (5600, 0.15)))
    schlag = np.exp(-((k * rate) % 1.0) * 7.0)
    return schale * (0.35 + 0.65 * schlag) * np.minimum(1, k / 0.01) * np.minimum(1, (dur - k) / 0.08)


def lautsprecher_knack():
    """Der Kabinenlautsprecher geht an oder aus: Knacken mit kurzem Brumm."""
    m = int(0.12 * SR)
    k = np.arange(m) / SR
    return bp(rs.randn(m), 400, 4000) * np.exp(-k * 40) * 0.8 + np.sin(2 * np.pi * 60 * k) * np.exp(-k * 25) * 0.4


def kein_netz():
    """Handy ohne Netz: drei steigende Töne wie bei „Kein Anschluss unter dieser Nummer“."""
    outs = []
    for f in (950.0, 1400.0, 1800.0):
        m = int(0.11 * SR)
        k = np.arange(m) / SR
        outs.append(np.sin(2 * np.pi * f * k) * np.minimum(1, k / 0.005) * np.minimum(1, (0.11 - k) / 0.01))
        outs.append(np.zeros(int(0.015 * SR)))
    return np.concatenate(outs)


FLACKER_TAKT = 2 / 30.0     # je Stufe zwei Bilder (gleiches Muster wie in assemble.py)
FLACKER = []


def flacker_summ(muster):
    """Das Licht flackert: 100-Hz-Brummen der Röhre geht mit dem Licht an und aus, Klick bei jedem Wechsel."""
    L = int(FLACKER_TAKT * SR)
    m = L * len(muster)
    k = np.arange(m) / SR
    summ = sum(np.sin(2 * np.pi * 100 * h * k) / h for h in (1, 2, 3, 4, 6)) * 0.6 + bp(rs.randn(m), 2000, 7000) * 0.1
    g = np.repeat(np.asarray(muster, float), L)
    g = np.convolve(g, np.ones(int(0.004 * SR)) / int(0.004 * SR), mode="same")
    y = summ * g
    for j in range(1, len(muster)):
        if abs(muster[j] - muster[j - 1]) > 0.3:
            c = click(0.008, 1500, 7000, 600) * 0.8
            i = j * L
            y[i:i + len(c)] += c[:m - i]
    return y


def ding(f=1046.5):
    """Aufzug-Ding: ein heller Gong-Ton."""
    m = int(1.2 * SR)
    k = np.arange(m) / SR
    return sum(a_ * np.sin(2 * np.pi * f * r * k) * np.exp(-k * d) for r, a_, d in
               ((1, 1, 2.5), (2.0, 0.35, 4), (2.76, 0.25, 5), (5.4, 0.1, 8)))


def tuer_gleiten(dur=0.9, stopp=True):
    """Aufzugtür gleitet: Rollen-Rauschen mit leisem Motorsirren, am Ende ein weicher Anschlag."""
    m = int(dur * SR)
    k = np.arange(m) / SR
    s_ = np.sin(np.pi * np.clip(k / dur, 0, 1)) ** 0.7
    y = bp(rs.randn(m), 150, 1400) * s_ * 0.7 + np.sin(2 * np.pi * np.cumsum(330 + 80 * s_) / SR) * s_ * 0.12
    if not stopp:
        return y
    e = int(0.25 * SR)
    kk = np.arange(e) / SR
    stop = np.sin(2 * np.pi * 85 * kk) * np.exp(-kk * 22) * 0.9 + bp(rs.randn(e), 300, 3000) * np.exp(-kk * 60) * 0.5
    return np.concatenate([y, stop])


def horror_brummen(dur=1.4):
    """„Wie in jedem Horrorspiel“: tiefes, schwebendes Brummen, das an- und abschwillt."""
    m = int(dur * SR)
    k = np.arange(m) / SR
    y = sum(np.sin(2 * np.pi * f * k + rs.rand() * 6) for f in (55.0, 58.3, 82.4, 116.5)) * 0.3
    y = y + bp(rs.randn(m), 60, 300) * 0.4
    return y * np.sin(np.pi * np.clip(k / dur, 0, 1)) ** 1.5


def keks_biss():
    """Biss in ein Plätzchen: trockenes Knacken mit Krümeln."""
    m = int(0.14 * SR)
    k = np.arange(m) / SR
    y = bp(rs.randn(m), 1200, 7000) * np.exp(-k * 45) * 0.9
    for _ in range(14):
        c = click(0.006, 2000, 8000, 700) * rs.uniform(0.3, 0.9)
        i = int(rs.uniform(0, 0.11) * SR)
        y[i:i + len(c)] += c[:m - i]
    return y


def rappeln(dur, rate=9.0):
    """Die Luke rappelt im Rahmen: hohle Metallschläge im Takt des Rüttelns."""
    m = int(dur * SR)
    y = np.zeros(m)
    tt = 0.0
    while tt < dur - 0.05:
        c = tonk(rs.uniform(380, 520), 1.0)[:int(0.12 * SR)].copy()
        cl = click(0.01, 800, 5000, 400)
        c[:len(cl)] += cl * 0.6
        i = int(tt * SR)
        y[i:i + len(c)] += c[:max(0, min(len(c), m - i))] * rs.uniform(0.5, 1.0)
        tt += 1 / rate * rs.uniform(0.85, 1.15)
    return y


def papier_tipp():
    """Finger tippt auf den Aushang (Papier an der Wand)."""
    m = int(0.06 * SR)
    k = np.arange(m) / SR
    return bp(rs.randn(m), 1500, 6000) * np.exp(-k * 90) * 0.8 + bp(rs.randn(m), 200, 900) * np.exp(-k * 60) * 0.5


def sterne_klang():
    """Fünf Sterne: fünf helle, steigende Plings."""
    out = np.zeros(int(1.0 * SR))
    for j, f in enumerate((1046.5, 1174.7, 1318.5, 1568.0, 2093.0)):
        m = int(0.35 * SR)
        k = np.arange(m) / SR
        y = (np.sin(2 * np.pi * f * k) + 0.3 * np.sin(2 * np.pi * 2 * f * k)) * np.exp(-k * 9)
        i = int(j * 0.09 * SR)
        out[i:i + m] += y[:len(out) - i]
    return out


def deckel():
    """Blechdeckel der Plätzchendose: hohles Plonk mit kurzem Schaben."""
    y = tonk(1250, 1.0).copy()
    m = int(0.12 * SR)
    y[:m] += bp(rs.randn(m), 2000, 6000) * np.exp(-np.arange(m) / SR * 30) * 0.4
    return y


# ---------------------------------------------------------------- Geräusche Weihnachts-Special (Bingo)
def stempel_ton():
    """Bingo-Stempel: dumpfer Schlag aufs Papier (tiefer Puls), kurzes Papierrascheln, heller Klick."""
    m = int(0.4 * SR)
    k = np.arange(m) / SR
    tief = np.sin(2 * np.pi * np.cumsum(70 + 170 * np.exp(-k * 18)) / SR) * np.exp(-k * 26)
    papier = bp(rs.randn(m), 900, 5000) * np.exp(-k * 40) * 0.45
    klick = bp(rs.randn(m), 3000, 9500) * np.exp(-k * 170) * 0.4
    return hall(tief + papier + klick, "nah", 0.08)


def salat_plumps():
    """Ein Löffel Kartoffelsalat landet auf dem Teller (weich, feucht)."""
    m = int(0.3 * SR)
    k = np.arange(m) / SR
    tief = np.sin(2 * np.pi * np.cumsum(90 + 120 * np.exp(-k * 30)) / SR) * np.exp(-k * 22)
    nass = bp(rs.randn(m), 400, 2500) * np.exp(-k * 30) * 0.5
    return tief * 0.8 + nass


def platsch():
    """Gesicht in die Salatschüssel: satter, nasser Klatsch mit Schmatzen."""
    m = int(0.7 * SR)
    k = np.arange(m) / SR
    tief = np.sin(2 * np.pi * np.cumsum(60 + 140 * np.exp(-k * 14)) / SR) * np.exp(-k * 9)
    nass = bp(rs.randn(m), 300, 3500) * (np.exp(-k * 14) + 0.25 * np.exp(-((k - 0.18) / 0.05) ** 2)) * 0.7
    schmatz = bp(rs.randn(m), 1200, 5000) * np.exp(-((k - 0.33) / 0.03) ** 2) * 0.35
    return hall(tief + nass + schmatz, "zimmer", 0.12)


def blubb(n_=3, f0=260.0):
    """Blubbern im Salat (du atmest hinein)."""
    out = []
    for j in range(n_):
        m = int(0.09 * SR)
        k = np.arange(m) / SR
        f = f0 * (1.0 + 0.25 * j) * (1 + 1.8 * k / 0.09)
        out.append(np.sin(2 * np.pi * np.cumsum(f) / SR) * np.sin(np.pi * k / 0.09) ** 2)
        out.append(np.zeros(int(0.07 * SR)))
    return np.concatenate(out)


def summen(dur=1.0, f=100.0):
    """Lichterkette unter Strom: leises Netzbrummen mit Obertönen, schwillt an."""
    m = int(dur * SR)
    k = np.arange(m) / SR
    y = sum(np.sin(2 * np.pi * f * h * k) / h for h in (1, 2, 3, 5))
    return y * np.minimum(1, k / 0.12) * np.minimum(1, (dur - k) / 0.3)


# ---------------------------------------------------------------- Geräusche „In dieser Stadt schläft keiner“
def nadeln(dur, rate=6.0):
    """Stricknadeln: helles Klicken im Wechsel der beiden Nadeln."""
    m = int(dur * SR)
    y = np.zeros(m)
    t, j = 0.02, 0
    while t < dur - 0.03:
        c_ = click(0.012, 2400, 9500, 650) * (1.0 if j % 2 else 0.7)
        i = int(t * SR)
        L = min(len(c_), m - i)
        y[i:i + L] += c_[:L]
        t += rs.uniform(0.8, 1.2) / rate
        j += 1
    return y


def schalter():
    """Lichtschalter: die Wippe kippt (zwei trockene Klacks dicht hintereinander)."""
    lo = rs.uniform(900, 1500)
    a_ = click(0.014, lo, 6500, 450)
    b_ = click(0.01, lo * 1.6, 9000, 700) * 0.55
    return np.concatenate([a_, np.zeros(int(0.016 * SR)), b_])


def rueckkopplung(dur=0.5, f=2650.0):
    """Mikrofon pfeift kurz: der Ton schwillt an und bricht ab."""
    m = int(dur * SR)
    k = np.arange(m) / SR
    y = np.sin(2 * np.pi * f * k + 0.4 * np.sin(2 * np.pi * 5.5 * k)) * (k / dur) ** 1.6
    r = int(0.02 * SR)
    y[-r:] *= np.linspace(1, 0, r)
    return y


def megafon(dur):
    """Der Bürgermeister durchs Mikrofon: eine Stimme ohne Wörter, blechern, mit Hall draußen."""
    y = gemurmel(dur, stimmen=1)
    y = bp(y, 450, 3200, order=3)
    y = np.tanh(y / (np.abs(y).max() + 1e-9) * 2.5)
    return hall(y, "draussen", 0.3)


def stecker_raus():
    """Netzstecker wird aus der Dose gerissen: Ratschen und Plopp."""
    m = int(0.07 * SR)
    k = np.arange(m) / SR
    ratsch = bp(rs.randn(m), 900, 6000) * np.exp(-k * 35)
    m2 = int(0.1 * SR)
    k2 = np.arange(m2) / SR
    plopp = np.sin(2 * np.pi * np.cumsum(260 - 140 * k2 / 0.1) / SR) * np.exp(-k2 * 30)
    return np.concatenate([ratsch, plopp * 1.1])


def strom_weg(dur=1.1):
    """PC und Monitore gehen aus: Knacken, das Netzteil-Fiepen fällt ab, der Lüfter läuft aus."""
    m = int(dur * SR)
    k = np.arange(m) / SR
    fiep = np.sin(2 * np.pi * np.cumsum(7000 * (1 - 0.75 * k / dur)) / SR) * np.exp(-k * 5) * 0.12
    luefter = bp(rs.randn(m), 150, 900) * (1 - k / dur) ** 2 * 0.5
    knack = bp(rs.randn(m), 300, 3000) * np.exp(-k * 90) * 0.9
    return fiep + luefter + knack + motor_aus(dur) * 0.35


def pc_lauf(dur):
    """Gaming-PC läuft: Lüfterrauschen und leises Brummen."""
    return rauschen(dur, 180, 1300) * 0.8 + brummen(dur, 50.0, 0.25)


def spiel_sfx(dur):
    """Spielgeräusche aus dem Headset: Laser-Blips und kleine Explosionen, blechern (keine Musik)."""
    m = int(dur * SR)
    y = np.zeros(m)
    t = 0.03
    while t < dur - 0.15:
        if rs.rand() < 0.7:
            mm = int(0.12 * SR)
            k = np.arange(mm) / SR
            s_ = np.sign(np.sin(2 * np.pi * np.cumsum(300 + 1700 * np.exp(-k * 18)) / SR)) * np.exp(-k * 14) * 0.6
        else:
            mm = int(0.35 * SR)
            k = np.arange(mm) / SR
            s_ = bp(rs.randn(mm), 150, 2500) * np.exp(-k * 9)
        i = int(t * SR)
        L = min(mm, m - i)
        y[i:i + L] += s_[:L] * rs.uniform(0.6, 1.0)
        t += rs.uniform(0.1, 0.26)
    return bp(y, 500, 4500, order=3)


def quiek():
    """Quietschtier: zweimal kurzes Gummiquieken."""
    out = []
    for f0, d in ((1700.0, 0.13), (2100.0, 0.16)):
        m = int(d * SR)
        k = np.arange(m) / SR
        f = f0 * (1 + 0.25 * np.sin(np.pi * k / d)) * (1 + 0.02 * np.sin(2 * np.pi * 38 * k))
        y = np.sin(2 * np.pi * np.cumsum(f) / SR) + 0.3 * np.sin(4 * np.pi * np.cumsum(f) / SR)
        y += bp(rs.randn(m), 1500, 5000) * 0.25
        out.append(y * np.sin(np.pi * k / d) ** 0.7)
        out.append(np.zeros(int(0.05 * SR)))
    return np.concatenate(out)


def grunz():
    """Der Schnarcher bricht ab: kurzes Schnauben."""
    m = int(0.16 * SR)
    k = np.arange(m) / SR
    return bp(rs.randn(m), 90, 900) * (np.sign(np.sin(2 * np.pi * 31 * k)) * 0.4 + 0.6) * np.sin(np.pi * k / 0.16) ** 0.5


def handy_aus():
    """Handy geht aus: zwei fallende Töne."""
    out = []
    for f in (1318.5, 880.0):
        m = int(0.1 * SR)
        k = np.arange(m) / SR
        out.append(np.sin(2 * np.pi * f * k) * np.minimum(1, k / 0.004) * np.exp(-k * 18))
    return np.concatenate(out)


def lauter_piep(n_=4):
    """Lautstärke hoch: kurze Tastentöne, jeder einen Ganzton höher."""
    out = []
    for j in range(n_):
        out.append(tastenpiep(1320.0 * 2 ** (2 * j / 12), 0.06))
        out.append(np.zeros(int(0.07 * SR)))
    return np.concatenate(out)


WIEGENLIED = [(64, 1), (64, 1), (67, 3), (64, 1), (64, 2), (67, 4), (64, 1), (67, 1), (72, 2), (71, 3), (69, 1),
              (69, 2), (67, 2), (62, 1), (64, 1), (65, 2), (62, 2), (62, 1), (64, 1), (65, 4)]   # Brahms 1868, gemeinfrei


def schlaflied(dur, achtel=0.16):
    """Die Nachbarn singen Brahms' Wiegenlied auf „la“ (drei Erwachsene, zwei Kinder, nicht ganz zusammen),
    durchs geschlossene Fenster gedämpft. Nur Stimmen, keine Instrumente."""
    y = np.zeros(int(dur * SR) + SR)
    for okt, g in ((1.0, 0.9), (1.0, 0.8), (0.5, 1.0), (1.0, 0.6), (1.0, 0.55)):
        det = okt * (1 + 0.01 * rs.randn())
        z = ton_folge(WIEGENLIED, achtel * (1 + 0.012 * rs.randn()), lambda f, d, det=det: _la(f * det, d))
        i = int(rs.uniform(0.0, 0.05) * SR)
        L = min(len(z), len(y) - i)
        y[i:i + L] += z[:L] * g
    y = hall(y[:int(dur * SR)], "draussen", 0.3)
    y = bp(y, 150, 3200)
    fo = int(0.25 * SR)
    y[-fo:] *= np.linspace(1, 0, fo)
    return y


# ---------------------------------------------------------------- Geräusche „Das Last-Minute-Geschenk“
def brutzeln(dur):
    """Rollgrill: leises Brutzeln (dichte kleine Knackser über Fettrauschen)."""
    m = int(dur * SR)
    y = bp(rs.randn(m), 1800, 7000) * 0.05
    t = 0.0
    while t < dur - 0.02:
        c_ = click(0.006, 2500, 9000, 900) * rs.uniform(0.2, 0.8)
        i = int(t * SR)
        L = min(len(c_), m - i)
        y[i:i + L] += c_[:L]
        t += rs.exponential(1 / 38.0)
    return y


def funke(dur=0.35):
    """Starthilfekabel: ein Funke springt über (Knall, Knistern, kurzes Sirren)."""
    m = int(dur * SR)
    k = np.arange(m) / SR
    knall = bp(rs.randn(m), 400, 8000) * np.exp(-k * 55)
    knister = np.zeros(m)
    t = 0.0
    while t < dur * 0.8:
        c_ = click(0.004, 3000, 10000, 1200) * rs.uniform(0.3, 1.0)
        i = int(t * SR)
        L = min(len(c_), m - i)
        knister[i:i + L] += c_[:L]
        t += rs.exponential(1 / 60.0)
    sirr = np.sin(2 * np.pi * np.cumsum(4200 - 2500 * k / dur) / SR) * np.exp(-k * 9) * 0.25
    return knall + knister * np.exp(-k * 6) + sirr


def wurst_biss():
    """Biss in die Bockwurst: die Pelle knackt, dann ein weiches Matschen."""
    m = int(0.22 * SR)
    k = np.arange(m) / SR
    knack = bp(rs.randn(m), 1500, 7000) * np.exp(-k * 120)
    matsch = bp(rs.randn(m), 150, 900) * np.exp(-((k - 0.06) / 0.05) ** 2) * 0.6
    return knack + matsch


def kauen(dur=1.0, rate=3.2):
    """Kauen mit vollen Backen: weiches, rhythmisches Schmatzen."""
    m = int(dur * SR)
    y = np.zeros(m)
    t = 0.0
    while t < dur - 0.12:
        mm = int(0.11 * SR)
        k = np.arange(mm) / SR
        s_ = bp(rs.randn(mm), 250, 2200) * np.sin(np.pi * k / 0.11) ** 2 * rs.uniform(0.6, 1.0)
        i = int(t * SR)
        L = min(mm, m - i)
        y[i:i + L] += s_[:L]
        t += 1.0 / rate * rs.uniform(0.9, 1.1)
    return y


def tape_ratsch(dur=0.45):
    """Klebeband wird abgerollt: kreischendes Ratschen (Knattern, das schneller wird), am Ende abgerissen."""
    m = int(dur * SR)
    k = np.arange(m) / SR
    ph = 2 * np.pi * np.cumsum(55 + 70 * k / dur) / SR
    am = (0.5 + 0.5 * np.sign(np.sin(ph))) * (0.6 + 0.4 * rs.rand(m))
    y = bp(rs.randn(m), 1200, 7500) * am
    y *= np.minimum(1, k / 0.03) * (1 - 0.3 * k / dur)
    return np.concatenate([y, click(0.03, 900, 6000, 140) * 1.5])


def reissen(dur=0.6):
    """Ein Klebeband-Klumpen wird aufgerissen: zähes Reißen mit Knistern."""
    m = int(dur * SR)
    k = np.arange(m) / SR
    am = 0.4 + 0.6 * np.abs(np.sin(2 * np.pi * 23 * k + 3 * np.sin(2 * np.pi * 3 * k)))
    return bp(rs.randn(m), 700, 6000) * am * np.sin(np.pi * k / dur) ** 0.6


def muenze_klirr():
    """Eine Münze fällt auf die Theke: heller Metallklang mit zwei kleinen Nachhüpfern."""
    f = rs.uniform(3800, 5200)
    out = np.zeros(int(0.35 * SR))
    m = int(0.18 * SR)
    k = np.arange(m) / SR
    ton = (np.sin(2 * np.pi * f * k) + 0.6 * np.sin(2 * np.pi * f * 1.48 * k)
           + 0.35 * np.sin(2 * np.pi * f * 2.03 * k)) * np.exp(-k * 38)
    for dt, g in ((0.0, 1.0), (0.07, 0.45), (0.115, 0.2)):
        i = int(dt * SR)
        out[i:i + m] += ton * g
    return out


def schwapp():
    """Der Kanister schwappt: dumpfes Rauschen mit drei Glucksern."""
    m = int(0.4 * SR)
    k = np.arange(m) / SR
    y = bp(rs.randn(m), 180, 1400) * np.exp(-((k - 0.12) / 0.09) ** 2)
    mm = int(0.06 * SR)
    kk = np.arange(mm) / SR
    for t_ in (0.05, 0.13, 0.22):
        g = np.sin(2 * np.pi * np.cumsum(500 + 900 * kk / 0.06) / SR) * np.exp(-kk * 50) * 0.5
        i = int(t_ * SR)
        y[i:i + mm] += g
    return y


# ---------------------------------------------------------------- Atmosphäre je Set
AUSSEN = {"01a_hook", "01b_tanke", "15b_autos"}          # wie assemble.py TANKE_AUSSEN
put(amb, norm(bp(rauschen(D + 0.5, 120, 1400), 120, 1400), -52), 0.0, 1.0, 0.0)          # Raumrauschen
for s_ in SHOTS:
    a, b = s_["t0"], s_["t1"]
    d_ = b - a + 0.1
    if s_["set"] == "tanke" and s_["id"] in AUSSEN:       # kalte Nacht auf dem Vorplatz, Neon unter dem Tankdach
        put(amb, norm(wind(d_), -45), a, 1.0, -0.1)
        put(amb, norm(neon(d_), -53), a, 1.0, 0.2)
    elif s_["set"] == "tanke":                            # Kühlregal und Neonröhren im Shop
        g_ = -49 if s_.get("rueckblick") else -44
        put(amb, norm(kuehlschrank(d_), g_), a, 1.0, 0.3)
        put(amb, norm(neon(d_), g_ - 4), a, 1.0, -0.2)
    elif s_["set"] == "zimmerpack":                       # der PC läuft
        put(amb, norm(pc_lauf(d_), -43), a, 1.0, 0.1)
    elif s_["set"] == "bescherung":                       # Wanduhr bei Oma
        tt = a + 0.3
        while tt < b:
            put(amb, norm(tick(), -42), tt, 1.0, 0.45)
            tt += 1.0


# ---------------------------------------------------------------- Ereignisse
# p01: Uhr bei „23:41 UHR“
for d in (0.0, 0.33):
    put(fx, norm(tick(), -28), SCHILD[("p01", "23:41 UHR")] + d, 1.0, 0.2)
# p02: die Schiebetür geht auf, Ladenklingel, du schlurfst rein
a, b = shot("02a_wach")
put(fx, norm(tuer_gleiten(0.7), -35), a - 0.25, 1.0, -0.2)
put(fx, norm(dingdong(), -31), a + 0.05, 1.0, -0.1)
schritte(a + 0.15, b - 0.2, 0.45, -41, art=schuh, pan=0.1)
# p03: der Kanister schwappt; bei „klar“ glänzt es
a, b = shot("03_wischwasser")
put(fx, norm(schwapp(), -30), a + 0.25, 1.0, -0.2)
put(fx, norm(schwapp(), -32), W("p03", 4) + 0.1, 1.0, -0.2)
put(fx, norm(ching(), -33), W("p03", 9), 1.0, 0.1)
# p04: du schnupperst am Duftbaum, bei „Ein Weihnachtsbaum“ reißt du ihn hoch
a, b = shot("04_duftbaum")
put(fx, norm(schnueffeln(3), -30), a + 0.3, 1.0, 0.0)
put(fx, norm(schnueffeln(4), -32), a + 1.25, 1.0, 0.0)
put(fx, norm(wusch(0.35), -36), W("p04", 4) - 0.22, 1.0, -0.2)
# p05: bei „anspringt“ springt ein Funke über (wie shots.py s05: Stoß bei t_a)
put(fx, norm(funke(), -22), W("p05", 8) - 0.01, 1.0, -0.15)
# p06: der Rollgrill brutzelt; bei „Die isst du“ der Biss (wie shots.py s06: t_b), dann kauen
a, b = shot("06_wurst")
put(fx, norm(brutzeln(b - a), -42), a, 1.0, 0.25)
t_b = W("p06", 5)
put(fx, norm(wurst_biss(), -24), t_b + 0.03, 1.0, -0.1)
put(fx, norm(kauen(b - t_b - 0.3), -37), t_b + 0.3, 1.0, -0.1)
# p07: das Nackenkissen ploppt um den Hals
put(fx, norm(flupp(), -33), shot("07_kissen")[0] + 0.12, 1.0, 0.0)
# p08–p10: die halbe Stadt murmelt in der Schlange, der Scanner piept
a, b = SH["08_schlange"]["t0"], SH["10b_kleingeld"]["t1"]
put(fx, kurve(norm(gemurmel(b - a + 0.2, 9), -41), a,
              [(0, 0.0), (a + 0.15, 1.0), (b - 0.25, 1.0), (b + 0.05, 0.0), (99, 0.0)]), a, 1.0, 0.0)
for t_ in (a + 0.3, a + 1.35):
    put(fx, norm(tastenpiep(2650.0, 0.12), -33), t_, 1.0, 0.3)
q0, q1 = luecke(WE("p09", 4) - 0.1, W("p09", 5) + 0.05)
put(fx, norm(tastenpiep(2650.0, 0.12), -28), q0 + 0.05, 1.0, 0.25)            # der Adventskalender wird gescannt
put(fx, norm(marimba(1046.5, 0.2), -33), SCHILD[("p09", "NOCH 1 TÜRCHEN")] + 0.02, 1.0, -0.3)
# p10: Oma zählt Münze für Münze (wie shots.py muenzen_zaehlen: 8 Münzen ab S(p10)+0,3 in 3,2 s); KLIMPER;
#      der Kassierer schläft dabei ein (wie shots.py s10b: t_z)
t0p = S("p10") + 0.3
for k_ in range(8):
    put(fx, norm(muenze_klirr(), -31 - 2 * rs.rand()), t0p + 3.2 * k_ / 7 + 0.02, 1.0, 0.2)
t_kl = SCHILD[("p10", "KLIMPER")]
for j in range(5):
    put(fx, norm(muenze_klirr(), -30 - 2 * j), t_kl + 0.05 + 0.07 * j, 1.0, rs.uniform(-0.3, 0.3))
a, b = shot("10b_kleingeld")
t_z = a + 0.6 * (b - a)
put(fx, norm(schnarchen(1.1), -33), t_z + 0.05, 1.0, 0.25)
# p11: der PC läuft (Atmosphäre); mit jedem Ratsch wird ein Teil zum Klumpen (wie shots.py s11a: t_p)
for k_, w_ in enumerate((5, 7, 9)):
    tp = W("p11", w_) + 0.05
    put(fx, norm(tape_ratsch(0.42), -27 - k_), tp - 0.42, 1.0, (-0.25, 0.0, 0.25)[k_])
# p12: Heiligabend: Schellen, dann wird überall Klebeband aufgerissen
a, b = shot("12_bescherung")
put(fx, norm(schellen(1.1), -33), a + 0.02, 1.0, 0.0)
for j, t_ in enumerate((W("p12", 1) + 0.05, W("p12", 1) + 0.4, W("p12", 2) + 0.1, W("p12", 3) - 0.05)):
    put(fx, norm(reissen(rs.uniform(0.45, 0.7)), -30 - 1.5 * j), t_, 1.0, (-0.5, 0.3, -0.1, 0.5)[j])
# p13: Oma hebt den Kanister (schwapp); beim zweiten „Scheibenwischwasser“ (wie shots.py s13b: Stoß) ein Womp
put(fx, norm(schwapp(), -31), shot("13a_oma")[0] + 0.15, 1.0, -0.2)
put(fx, norm(womp(), -29), WE("p13", 6) + 0.02, 1.0, 0.0)
# p14: Papas Kabel knistert kurz
put(fx, norm(funke(0.25), -33), W("p14", 7) + 0.35, 1.0, -0.2)
# p15: Rückblick-Wusch; draußen stapft die Familie über den leeren Vorplatz; „AUTOS: 0“: Fehler-Summer
a, b = shot("15a_rueckblick")
put(fx, norm(wusch(0.5), -30), a - 0.15, 1.0, 0.0)
put(fx, kurve(norm(gemurmel(b - a + 0.1, 7), -47), a,
              [(0, 0.0), (a + 0.2, 1.0), (b - 0.15, 1.0), (b + 0.05, 0.0), (99, 0.0)]), a, 1.0, 0.0)
a, b = shot("15b_autos")
for j, (t_, pn) in enumerate(((a + 0.05, -0.3), (a + 0.2, 0.1), (a + 0.12, -0.1), (a + 0.3, 0.3))):
    schritte(t_, b, 0.5 + 0.03 * j, -42 - j, art=schuh, pan=pn)
put(fx, norm(fehler_summer(), -27), SCHILD[("p15", "AUTOS: 0")] + 0.02, 1.0, 0.0)
# p16: der Dackel freut sich (zwei Beller, Schnüffeln)
a, b = shot("16_dackel")
put(fx, norm(bellen(), -28), a + 0.3, 1.0, 0.1)
put(fx, norm(bellen(), -30), a + 0.55, 1.0, 0.1)
put(fx, norm(schnueffeln(3, hoch=1.6), -33), a + 1.4, 1.0, 0.0)
# p17: du schnarchst im Nackenkissen (Periode 1,5 s), Opa daneben (1,3 s, ab +0,7 s); auf „high“ bist du wach
a, b = shot("17a_schlaeft")
for t_ in (a + 0.05, a + 1.55):
    put(fx, norm(schnarchen(1.35), -29), t_, 1.0, -0.1)
for t_ in (a + 0.75, a + 2.05):
    put(fx, norm(schnarchen(1.15), -34), t_, 1.0, 0.35)
a, b = shot("17b_refrain")
t_h = W("p17", 10)
put(fx, kurve(norm(schnarchen(1.35), -30), a + 0.05,
              [(0, 1.0), (t_h - 0.15, 1.0), (t_h - 0.05, 0.0), (99, 0.0)]), a + 0.05, 1.0, -0.1)
# o01: FOLGEN-Pling in der Pause nach „Minute?“; Oma stemmt den Kanister hoch (wie shots.py s18b: t_s), Glanz am Ende
t_cta = W("o01", 10) - 0.45           # wie assemble.py CTA_T0
c0, c1 = luecke(WE("o01", 9) - 0.45, W("o01", 10) + 0.05)
print(f"FOLGEN-Pling: {t_cta:.2f} (Pause {c0:.2f}–{c1:.2f})")
put(fx, ducken(norm(pling(1760.0), -16), t_cta), t_cta, 1.0, 0.35)
t_s = W("o01", 19)
put(fx, norm(schwapp(), -30), t_s - 0.25, 1.0, -0.2)
put(fx, norm(ching(), -30), E("o01") + 0.05, 1.0, -0.2)


# ---------------------------------------------------------------- Ausgabe
fx_amb = fx + amb
mix_om = voice + fx_amb
for nm, x in (("mix_ohne_musik", mix_om), ("voice", voice)):
    pk = np.abs(x).max()
    y = x / pk * 10 ** (-1.0 / 20) if pk > 10 ** (-1.0 / 20) else x
    sf.write(os.path.join(BUILD, f"{nm}.wav"), y.astype(np.float32), SR)
sprech = np.abs(voice).mean(1) > 1e-3
print(f"Stimme {rms_db(voice[sprech]):6.1f} dB  Geräusche {rms_db(fx_amb[fx_amb.any(1)]):6.1f} dB  Dauer {D:.2f} s")
