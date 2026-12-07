"""Ton für SO HIGH · Folge 3 „Die Hose“: Erzähler nah und trocken, eigener Electro-Beat (Shaker statt Schellen,
6–9 dB unter der Stimme), Drop auf jedem der drei „high“.

Ablauf der Musik: Beat ab dem ersten „high“; beim zweiten Refrain dumpf mit Rauschen bis zum Drop. Im Kiosk auf „Lange.“
Plattenkratzer, Musik aus, nur Grillen (peinliche Stille) bis „Kalt?“ – dann Schlag und Beat. Ab dem Müllmann-Tipp dumpf,
vor „Junge… deine Hose.“ komplett still (nur Wind). Auflösung: drei absteigende Blech-Stiche (Boxershorts, Socken,
Latschen). Auf „Zwei Millionen“ setzt der Beat mit Schlag und Benachrichtigungs-Pings wieder ein, letzter Drop am Ende.

Geräusche synthetisch (Dose, Kapuze, Brillen-Glanz, Zähneklappern, Badelatschen-Schritte, Engelschor, Kinderlachen,
Kamera-Auslöser und Blitz, Glitzer, Fanfare, Edding-Quietschen, 110 wählen, Ladenklingel, Dosen auf der Theke, Kasse,
Lotusflöte, Tippen, Herzschlag, Krähe), Martinshorn als CC0-Aufnahme (assets/sfx, Quellen in QUELLEN.md).

  <vx>/bin/python sound.py      liest timeline.json, build/shots.json; schreibt build/mix.wav (mit Musik),
                                build/mix_ohne_musik.wav (Stimme + Geräusche, für einen TikTok-Sound), build/voice.wav
"""
import json
import os
import re
import subprocess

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
    if l["who"] == "kassierer":     # im Kiosk: kleiner Raum
        w = hall(w, "kiosk", 0.07)
        w = w * 10 ** ((-18.0 - rms_db(w[np.abs(w) > 1e-4])) / 20)
        put(voice, w, l["start"], 1.0, 0.05)
    elif l["who"] == "muellmann":   # draußen, leise und ernst
        w = hall(w, "draussen", 0.05)
        w = w * 10 ** ((-18.8 - rms_db(w[np.abs(w) > 1e-4])) / 20)
        put(voice, w, l["start"], 1.0, -0.05)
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


def impact(g=1.0, sub_nach=0.0):
    """Schlag. sub_nach: der Tiefbass setzt erst so viele Sekunden später ein (Knall sofort). Liegt der Bass auf dem
    kurzen „high“, hört Whisper im fertigen Video „heil“: Bass 14–18 dB über der Stimme unter 150 Hz."""
    m = int(1.6 * SR)
    k = np.arange(m) / SR
    sub = np.sin(2 * np.pi * np.cumsum(32 + 60 * np.exp(-k * 10)) / SR) * np.exp(-k * 2.6)
    if sub_nach > 0:
        d = int(sub_nach * SR)
        sub = np.concatenate([np.zeros(d), sub[:m - d]])
    crash = bp(rs.randn(m), 2500, 11000) * np.exp(-k * 3.5) * 0.35
    snap = bp(rs.randn(m), 300, 3000) * np.exp(-k * 25) * 0.6
    return hall(sub * 1.1 + crash + snap, "draussen", 0.18) * g


# Abschnitte (a, b, dumpf_ab, riser_ab): Drop auf jedem „high“, dumpf mit Rauschen vor dem nächsten Drop
HIGHS = [e["high"] for e in REFR]
STARTS = [e["t"] for e in REFR]
T_KRATZ = W("p11", 7) - 0.04          # „Lange.“: Plattenkratzer, Musik aus (Grillen)
T_KALT = S("p12") - 0.02              # „Kalt?“: Schlag, Beat wieder da
T_DUMPF = S("p16") - 0.02             # der Müllmann tippt: dumpf
T_STILL = E("p16") + 0.05             # Stille vor „Junge… deine Hose.“
T_VIRAL = W("p18", 4) - 0.02          # „Zwei Millionen Aufrufe“: Beat mit Schlag
segmente = [(HIGHS[0], HIGHS[1], STARTS[1], STARTS[1]),
            (HIGHS[1], T_KRATZ, None, None),
            (T_KALT, T_STILL, T_DUMPF, None),
            (T_VIRAL, HIGHS[2], STARTS[2], STARTS[2]),
            (HIGHS[2], D + 0.5, None, None)]
PEGEL_MUSIK = -22.0          # dBFS (RMS) des Beats ohne Absenkung, Stimme liegt bei −17,5 (Vorbild: Musik 3–7 dB darunter)
for k_, (a, b, dumpf_ab, riser_ab) in enumerate(segmente):
    if b - a < 0.1:
        continue
    y = beat(b - a + 0.02, ab_takt=k_ * 2)
    y = y * 10 ** ((PEGEL_MUSIK - rms_db(y)) / 20)
    if dumpf_ab is not None:     # Tiefpass und leiser ab dumpf_ab
        i0 = int((dumpf_ab - a) * SR)
        lp = bp(y, None, 450, order=2) * 0.55
        mix_k = np.clip((np.arange(len(y)) - i0) / (0.12 * SR), 0, 1)[:, None]
        y = y * (1 - mix_k) + lp * mix_k
    if riser_ab is not None:     # Rauschen steigt bis zum Drop
        put(mus, norm(riser(max(0.3, b - riser_ab), 1.0), -20), riser_ab, 1.0, 0.0)
    fo = int((0.06 if riser_ab is not None else 0.3 if k_ < 4 else 0.5) * SR)
    y[-fo:] *= np.linspace(1, 0, fo)[:, None]
    i = int(a * SR)
    j = min(n, i + len(y))
    mus[i:j] += y[:j - i]
# Schlag auf jedem „high“ (liegt bei den Geräuschen: auch in der Fassung ohne Musik), auf „Kalt?“ und „Zwei Millionen“.
# Knall auf den Wortanfang, Tiefbass erst ans Wortende: so bleibt „high“ verständlich.
def high_ende(e):
    l = next(x for x in TL["lines"] if x["id"] == e["id"])
    for a, b, _w in l["words"]:
        if abs(l["start"] + a - e["high"]) < 0.03:
            return l["start"] + b
    return e["high"] + 0.25


for e in REFR:
    h = e["high"]
    _zust = rs.get_state()
    _ref = impact()                    # gleiches Rauschen, unverschoben: gibt den Pegel vor (Knall so laut wie vorher)
    rs.set_state(_zust)
    _x = impact(sub_nach=max(0.0, high_ende(e) - h))
    put(fx, _x * (10 ** (-6.5 / 20) / np.abs(_ref).max()), h - 0.01, 1.0, 0.0)
put(fx, norm(impact(0.7), -10), T_KALT, 1.0, 0.0)
put(fx, norm(impact(0.8), -9), T_VIRAL, 1.0, 0.0)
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


# ---------------------------------------------------------------- Atmosphären je Set
for s in SHOTS:
    a, b = s["t0"], min(s["t1"], D + 0.5)
    if b - a < 0.05:
        continue
    L = b - a + 0.1
    if s["set"] == "zimmer":
        put(amb, norm(brummen(L, 50.0), -37), a, 1.0, 0.0)                    # PC-Lüfter, Netzbrummen
    elif s["set"] == "strasse":
        put(amb, norm(wind(L), -33), a, 1.0, -0.2)                            # kalter Wind
        put(amb, norm(stadt(L), -36), a, 1.0, 0.25)                           # Stadt am Tag
    else:
        put(amb, norm(kuehlschrank(L), -37), a, 1.0, 0.15)                    # Kühlregal im Kiosk

# ---------------------------------------------------------------- Ereignisse
# p01: Uhr bei „168 STUNDEN“; die leere Dose wird geschüttelt (ein letzter Tropfen), dann hingestellt
t_uhr = SCHILD[("p01", "168 STUNDEN")]
for d in (0.0, 0.33):
    put(fx, norm(tick(), -25), t_uhr + d, 1.0, 0.2)
a, b = shot("01c_leer")
t_leer = W("p01", 15)
tt = a + 0.12
while tt < t_leer - 0.15:
    put(fx, norm(hall(tonk(1050 + 250 * rs.rand(), 0.6), "zimmer", 0.08), -26 - 3 * rs.rand()), tt, 1.0, 0.15)
    tt += 1 / 8.0
put(fx, norm(blip(1900, 0.05), -30), t_leer - 0.25, 1.0, 0.1)                     # der letzte Tropfen
put(fx, norm(hall(tonk(420, 1.0), "zimmer", 0.1), -17), t_leer + 0.05, 1.0, 0.1)   # Dose auf den Tisch
# p02: Faust („Kiosk“), Agenten-Zupfer („inkognito“), Zuschauerzahl
put(fx, norm(wusch(0.3), -22), W("p02", 3) - 0.3, 1.0, 0.0)
put(fx, norm(impact(0.35), -17), W("p02", 3) - 0.01, 1.0, 0.0)
for d_, f_ in ((0.0, 220.0), (0.22, 164.8)):
    put(fx, norm(pluck(f_, 0.3), -22), W("p02", 4) + d_, 1.0, -0.2 if d_ else 0.2)
put(fx, norm(blip(330, 0.14), -24), SCHILD[("p02", "7 ZUSCHAUER")], 1.0, 0.0)
# p03: Hoodie, Kapuze (FLUPP), Brille (Glanz), „100 % INKOGNITO“
put(fx, norm(rauschen(0.35, 300, 2400), -27), W("p03", 0), 1.0, -0.1)
put(fx, norm(flupp(), -16), SCHILD[("p03", "FLUPP")] - 0.2, 1.0, 0.0)
put(fx, norm(ching(), -21), W("p03", 4) + 0.1, 1.0, 0.25)
put(fx, norm(powerup(), -21), SCHILD[("p03", "100 % INKOGNITO")], 1.0, 0.0)
# p04: Haustür, Windstoß bei „-3 °C“, Zähneklappern (BRRR), eisiger Pfiff „untenrum“
a, b = shot("04_draussen")
tz = probe("tuer_zu", -3)
if tz is not None:
    put(fx, norm(tz[:int(0.8 * SR)], -16), a + 0.02, 1.0, -0.2)
put(fx, norm(wind(1.4, 1.0), -22), SCHILD[("p04", "-3 °C")] - 0.2, 1.0, 0.0)
put(fx, norm(klappern(0.7), -20), SCHILD[("p04", "BRRR")], 1.0, 0.0)
put(fx, norm(kaelte_pfiff(0.8), -21), W("p04", 7) + 0.05, 1.0, 0.0)
# p05: Badelatschen-Schritte (Ich-Sicht), Engelschor beim Bekreuzigen, Dackel winselt
a, b = shot("05a_jeder")
tt, k_ = a + 0.05, 0
while tt < b - 0.05:
    put(fx, norm(latsch(), -27), tt, 1.0, -0.15 if k_ % 2 else 0.15)
    tt += 0.31
    k_ += 1
put(fx, norm(chor(1.3), -24), W("p05", 6) - 0.05, 1.0, 0.0)
put(fx, norm(winseln(0.55), -23), W("p05", 13) + 0.05, 1.0, -0.15)
# p06: zwei Kinder lachen sich tot (zwei Stimmen, versetzt)
a, b = shot("06_kinder")
t_la = W("p06", 6)
put(fx, norm(kinderlachen(b - t_la + 0.3, 440.0, 5.6), -24), t_la, 1.0, 0.25)
put(fx, norm(kinderlachen(b - t_la + 0.2, 520.0, 6.3), -26), t_la + 0.08, 1.0, -0.25)
# p07: Auslöser + Blitz zweimal
for tb in (SCHILD[("p07", "KLICK!")], W("p07", 7)):
    put(fx, norm(ausloeser(), -15), tb - 0.01, 1.0, 0.0)
    put(fx, norm(blitz_pfeifen(), -27), tb + 0.08, 1.0, 0.0)
# p08: Brille rutscht (Lotusflöte runter), Glitzer bei „Star“
put(fx, norm(floete_runter(0.32), -23), W("p08", 4) + 0.02, 1.0, 0.0)
put(fx, norm(glitzer(1.2), -22), W("p08", 8) - 0.05, 1.0, 0.0)
# p09: Fanfare zum Queen-Winken, Edding quietscht (Strich für Strich)
put(fx, norm(fanfare(), -19), S("p09") + 0.04, 1.0, 0.0)
t0q, t1q = W("p09", 11), W("p09", 13) + 0.3
tt = t0q
while tt < t1q - 0.1:
    put(fx, norm(quietsch(rs.uniform(0.12, 0.2)), -22), tt, 1.0, 0.1)
    tt += rs.uniform(0.16, 0.24)
# p10: 1-1-0 gewählt, Martinshorn in der Ferne
put(fx, norm(dtmf("110"), -25), SCHILD[("p10", "110")] - 0.05, 1.0, 0.3)
sir = probe("sirene", -3)
if sir is not None:
    L_ = int(1.6 * SR)
    seg = bp(sir[int(0.5 * SR):int(0.5 * SR) + L_], 300, 4000)
    seg *= np.minimum(1, np.arange(len(seg)) / (0.3 * SR)) * np.minimum(1, (len(seg) - np.arange(len(seg))) / (0.5 * SR))
    put(fx, norm(seg, -26), W("p10", 4), 1.0, -0.3)
# p11: Ladenklingel; „Lange.“ Plattenkratzer, dann Grillen bis „Kalt?“
put(fx, norm(hall(glocke(), "kiosk", 0.12), -18), SCHILD[("p11", "KLING!")] - 0.02, 1.0, 0.1)
put(fx, norm(kratzer(), -13), T_KRATZ, 1.0, 0.0)
put(amb, norm(grillen(T_KALT - T_KRATZ - 0.2), -29), T_KRATZ + 0.25, 1.0, 0.0)
# p13: zwölf Dosen auf die Theke, Kasse bei „-50 %“
put(fx, norm(hall(dosen_theke(), "kiosk", 0.1), -14), W("p13", 2) - 0.03, 1.0, 0.0)
put(fx, norm(kasse(), -16), SCHILD[("p13", "-50 %")] - 0.02, 1.0, 0.1)
# p14: Ladenklingel beim Rausgehen, „VIP“-Glanz
put(fx, norm(hall(glocke(), "kiosk", 0.12), -20), S("p14") + 0.02, 1.0, -0.1)
put(fx, norm(ching(), -23), SCHILD[("p14", "VIP")], 1.0, 0.2)
# p15: Blick runter (Flöte runter), langsam wieder hoch (Flöte hoch, gedehnt)
put(fx, norm(floete_runter(0.45), -20), W("p15", 5) - 0.05, 1.0, 0.0)
put(fx, norm(floete_hoch(max(0.6, W("p15", 9) - W("p15", 7) + 0.25)), -21), W("p15", 7), 1.0, 0.0)
# p16: TIPP TIPP, Herzschlag bei „Zum ersten fucking Mal.“, Krähe in der Stille
t_tp = SCHILD[("p16", "TIPP TIPP")]
for d in (0.0, 0.19):
    put(fx, norm(tipp(), -17), t_tp + d, 1.0, -0.2)
for d in (0.0, 0.62):
    put(fx, norm(herzschlag(), -19), W("p16", 11) + d, 1.0, 0.0)
put(fx, norm(kraeh(), -31), T_STILL + 0.15, 1.0, 0.45)
# p17: Blick runter (Wusch), drei absteigende Stiche: Boxershorts, Socken, Latschen
put(fx, norm(wusch(0.4), -20), W("p17", 1) - 0.1, 1.0, 0.0)
for k_, (wk, root, g) in enumerate(((3, 55.0, -16), (4, 49.0, -18), (5, 41.2, -16))):   # leiser: Stimme bleibt vorn
    put(fx, norm(blech(1.0 if k_ < 2 else 1.5, root), g), W("p17", wk) - 0.02, 1.0, 0.0)
put(fx, norm(impact(0.8), -13), W("p17", 3) - 0.02, 1.0, 0.0)
put(fx, norm(impact(0.6), -15), W("p17", 5) - 0.02, 1.0, 0.0)
# p18: Auslöser + Blitz, Pings werden schneller („Zwei Millionen Aufrufe“), Glitzer bei „Star“
t_bl = W("p18", 3)
put(fx, norm(ausloeser(), -16), t_bl, 1.0, 0.0)
put(fx, norm(blitz_pfeifen(), -28), t_bl + 0.09, 1.0, 0.0)
tt, dt_ = T_VIRAL + 0.05, 0.2
while tt < W("p18", 7):
    put(fx, norm(pling(1568.0 * (1.0 + 0.06 * rs.randn())), -24), tt, 1.0, rs.uniform(-0.5, 0.5))
    tt += dt_
    dt_ = max(0.06, dt_ * 0.82)
put(fx, norm(glitzer(1.4), -21), W("p18", 13) - 0.05, 1.0, 0.0)

# ---------------------------------------------------------------- Endstufe
# Früher machte erst assemble.py die Lautheit (loudnorm in einem Durchgang, dynamisch). Die Stimme hat aber laute
# Silben bis 22 dB über ihrem Mittel: loudnorm musste 5 dB lauter machen und zugleich bis zu 6 dB Spitzen abfangen und
# regelte die Stimme dabei mitten im Wort herunter (Whisper hörte im zweiten Refrain „heil“ statt „high“). Jetzt: Stimme
# verdichten und begrenzen, jede Mischung mit fester Verstärkung auf −14 LUFS bringen und bei −2,5 dBFS begrenzen.
# assemble.py verstärkt danach nur noch linear (loudnorm in zwei Durchgängen).
BLK = 32                     # Blocklänge der Regelung (0,7 ms)


def _bloecke(p, f=np.mean):
    m = len(p) // BLK * BLK
    pb = f(p[:m].reshape(-1, BLK), axis=1)
    return np.concatenate([pb, [f(p[m:])]]) if len(p) > m else pb


def _glaetten(z, an, ab, sofort=False):
    """Hüllkurve auf Blockwerten: steigt mit Zeitkonstante an (sofort: ohne Verzögerung), fällt mit ab."""
    a_an, a_ab = np.exp(-BLK / (an * SR)), np.exp(-BLK / (ab * SR))
    out = np.empty_like(z)
    c = float(z[0])
    for i, v in enumerate(z.tolist()):
        if v > c:
            c = v if sofort else v + (c - v) * a_an
        else:
            c = v + (c - v) * a_ab
        out[i] = c
    return out


def _auf_proben(zb, m):
    return np.interp(np.arange(m), (np.arange(len(zb)) + 0.5) * BLK, zb)


def kompressor(x, schwelle=-18.0, ratio=3.0, knie=6.0, an=0.004, ab=0.09):
    """Verdichter (Pegel aus der Leistung, beide Kanäle gekoppelt). Gibt Signal und Absenkung in dB (je Block) zurück."""
    pegel = 10 * np.log10(_glaetten(_bloecke((x ** 2).mean(1)), 0.002, 0.04) + 1e-12)
    ueber, k = pegel - schwelle, 1 - 1 / ratio
    gr = np.where(ueber <= -knie / 2, 0.0,
                  np.where(ueber >= knie / 2, k * ueber, k * (ueber + knie / 2) ** 2 / (2 * knie)))
    gr = _glaetten(gr, an, ab)
    return x * (10 ** (-_auf_proben(gr, len(x)) / 20))[:, None], gr


def begrenzer(x, decke_db, vorlauf=0.004, ab=0.05, name=None):
    """Begrenzer mit Vorlauf: keine Probe über decke_db; die Absenkung beginnt vorlauf s vor der Spitze."""
    from scipy.ndimage import minimum_filter1d
    g = np.minimum(1.0, 10 ** (decke_db / 20) / (np.abs(x).max(1) + 1e-12))
    L_ = max(2, int(vorlauf * SR) // 2 * 2)
    zen = minimum_filter1d(g, size=L_ + 1, mode="nearest")             # Minimum über [i − L/2, i + L/2]
    gmin = np.concatenate([zen[L_ // 2:], np.full(L_ // 2, zen[-1])])    # → Minimum über [i, i + L]
    cs = np.cumsum(np.concatenate([np.ones(L_), gmin]))
    gs = (cs[L_:] - cs[:-L_]) / L_                                       # Mittel über [i − L + 1, i]: ≤ g[i]
    gr = 1 - _glaetten(1 - _bloecke(gs, np.min), 1e-4, ab, sofort=True)  # Absenkung sofort, Erholung mit ab
    g = np.minimum(gs, _auf_proben(gr, len(x)))
    if name:
        print(f"Begrenzer {name}: höchstens {-20 * np.log10(g.min()):.1f} dB, "
              f"mehr als 1 dB in {100 * (g < 10 ** (-1 / 20)).mean():.2f} % der Zeit")
    return x * g[:, None]


def lufs(x):
    """Integrierte Lautheit (EBU R128) über ffmpeg."""
    p = os.path.join(BUILD, "messung.wav")
    sf.write(p, x.astype(np.float32), SR, subtype="FLOAT")
    r = subprocess.run(["ffmpeg", "-nostdin", "-hide_banner", "-i", p, "-af", "ebur128", "-f", "null", "-"],
                       capture_output=True, text=True, check=True)
    return float(re.search(r"I:\s+(-?[\d.]+) LUFS", r.stderr[r.stderr.rindex("Summary:"):]).group(1))


def endstufe(x, name, ziel=-14.0, decke=-2.5):    # −2,5 dBFS: echte Spitze bleibt unter −1,5 dBTP
    for k_ in range(2):                  # Begrenzen senkt die Lautheit etwas: zweimal nachstellen
        x = begrenzer(x * 10 ** ((ziel - lufs(x)) / 20), decke, name=name if k_ else None)
    return x


sprech = np.abs(voice).mean(1) > 1e-3
rms_vorher = rms_db(voice[sprech])
voice, _gr = kompressor(voice, schwelle=-20.0)
voice *= 10 ** ((rms_vorher - rms_db(voice[sprech])) / 20)      # Sprechpegel wie vorher
voice = begrenzer(voice, rms_vorher + 12.0, name="Stimme")     # Spitzen höchstens 12 dB über dem Mittel
print(f"Verdichter: Absenkung im Mittel {_gr[_gr > 0.05].mean():.1f} dB, höchstens {_gr.max():.1f} dB")

# ---------------------------------------------------------------- Ausgabe
fx_amb = fx + amb
mix = endstufe(voice + mus + fx_amb, "Mischung")
mix_om = endstufe(voice + fx_amb, "ohne Musik")
for nm, x in (("mix", mix), ("mix_ohne_musik", mix_om), ("voice", voice)):
    pk = np.abs(x).max()
    y = x / pk * 10 ** (-1.0 / 20) if pk > 10 ** (-1.0 / 20) else x
    sf.write(os.path.join(BUILD, f"{nm}.wav"), y.astype(np.float32), SR)
sprech = np.abs(voice).mean(1) > 1e-3
print(f"Stimme {rms_db(voice[sprech]):6.1f} dB  Musik {rms_db(mus[mus.any(1)]):6.1f} dB  "
      f"Geräusche {rms_db(fx_amb[fx_amb.any(1)]):6.1f} dB  Dauer {D:.2f} s")
