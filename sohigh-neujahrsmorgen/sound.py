"""Ton SO HIGH · „Neujahrsmorgen“: Stimmen vorn, dazu nur wenige, leise Geräusche, die man im Bild sieht (Raketen hinter
dem Fenster, Haustüren, Freizeichen, Besen, Handtasche, leere Dose). Keine Musik: den Sound legt TikTok darunter.

  <vx>/bin/python sound.py        -> build/mix_ohne_musik.wav, build/voice.wav
"""
import json
import os

import numpy as np
import soundfile as sf
from scipy.signal import butter, fftconvolve, resample_poly, sosfilt

from timeline import trim

HERE = os.path.dirname(os.path.abspath(__file__))
BUILD = os.path.join(HERE, "build")
CHORDIR = os.path.join(HERE, "tts_cache", "chor")        # fünf Aufnahmen für den Nachbarn-Chor
SR = 44100
TL = json.load(open(os.path.join(HERE, "timeline.json"), encoding="utf-8"))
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


# ---------------------------------------------------------------- Stimmen
RAUM = {"erzaehler": ("nah", 0.035, -17.5), "nachbar": ("draussen", 0.10, -18.2), "chor": ("draussen", 0.12, -21.8),
        "mama": ("zimmer", 0.06, -17.8), "muellmann": ("draussen", 0.06, -17.6), "oma": ("draussen", 0.06, -17.2)}
# Die Horde (n02): weitere Nachbarn murmeln versetzt mit (Take, Versatz s, Pegel dB gegen den ersten, Seite)
CHOR = (("chor_ben_lang_2", 0.03, -4.0, 0.35), ("chor_kassierer_f3_lang_1", 0.07, -4.5, -0.5),
        ("chor_radio_lang_2", 0.11, -5.0, 0.6), ("chor_lina_lang_2", 0.15, -7.0, -0.25), ("chor_kramer_lang_2", 0.19, -7.0, -0.65))
for l in TL["lines"]:
    p = os.path.join(HERE, "tts_cache", "trim", f'{l["id"]}.wav')
    if not os.path.exists(p):
        print("Stimme fehlt:", l["id"])
        continue
    raum, wet, db = RAUM[l["who"]]
    w = raender(laden(p))
    if l["who"] == "mama":                      # Videoanruf: kleiner Handy-Lautsprecher, aber klar verständlich
        w = bp(w, 240, 7000)
    put(voice, laut(hall(w, raum, wet), db), l["start"], 1.0, 0.0)
    if l["who"] == "chor":
        for take, dt, d_db, pan in CHOR:
            q = trim(laden(os.path.join(CHORDIR, f"{take}.wav")), SR)
            q = raender(q[:int((l["dur"] + 0.16 - dt) * SR)], aus=0.09)          # klingt aus, bevor der Erzähler weiterredet
            put(voice, laut(hall(q, raum, wet + 0.05), db + d_db), l["start"] + dt, 1.0, pan)


# ---------------------------------------------------------------- Geräusche
def rakete(hell=1.0):
    """Feuerwerk hinter geschlossenem Fenster: dumpfer Schlag, danach leises Knistern."""
    m = int(0.9 * SR)
    k = np.arange(m) / SR
    y = np.sin(2 * np.pi * np.cumsum(78 - 30 * np.minimum(1, k / 0.25)) / SR) * np.exp(-k * 11) + bp(rs.randn(m), 90, 520) * np.exp(-k * 14)
    kn = np.zeros(m)
    for t in np.sort(rs.uniform(0.18, 0.8, 26)):
        i = int(t * SR)
        L = int(0.012 * SR)
        kn[i:i + L] += (rs.randn(L) * np.exp(-np.arange(L) / SR * 420))[:max(0, m - i)] * (1 - t)
    return y + bp(kn, 900, 3200) * 0.22 * hell


def tuer_auf():
    """Haustür fliegt auf: Schloss schnappt, kurzer Luftzug, dumpfer Anschlag."""
    m = int(0.42 * SR)
    k = np.arange(m) / SR
    y = bp(rs.randn(m), 1200, 5200) * np.exp(-k * 150) * 0.9
    y += bp(rs.randn(m), 250, 1300) * np.exp(-((k - 0.09) / 0.045) ** 2) * 0.35
    a = np.maximum(0, k - 0.17)
    y += (np.sin(2 * np.pi * 88 * a) * np.exp(-a * 26) + bp(rs.randn(m), 120, 800) * np.exp(-a * 40) * 0.6) * (k > 0.17)
    return y


def freizeichen(dur=0.8):
    m = int(dur * SR)
    k = np.arange(m) / SR
    return np.sin(2 * np.pi * 425 * k) * np.minimum(1, k / 0.02) * np.minimum(1, (dur - k) / 0.02)


def besen(dur=0.42):
    """Straßenbesen: Borsten streichen über Pflaster und Papier."""
    m = int(dur * SR)
    u = np.arange(m) / m
    return (bp(rs.randn(m), 1500, 7500) * np.sin(np.pi * u) ** 1.6 + bp(rs.randn(m), 500, 1500) * np.sin(np.pi * u) ** 2.5 * 0.5) * (
        0.75 + 0.25 * bp(rs.randn(m), None, 60) / 0.05).clip(0.3, 1.3)


def handtasche():
    """BAMM: Leder klatscht, dumpfer Schlag, die Schnalle klimpert kurz nach."""
    m = int(0.75 * SR)
    k = np.arange(m) / SR
    y = bp(rs.randn(m), 500, 5200) * np.exp(-k * 48) * 1.0
    y += np.sin(2 * np.pi * np.cumsum(125 - 55 * np.minimum(1, k / 0.16)) / SR) * np.exp(-k * 13) * 1.15
    y += bp(rs.randn(m), 140, 700) * np.exp(-k * 24) * 0.7
    a = np.maximum(0, k - 0.05)
    y += sum(np.sin(2 * np.pi * f * a) * g for f, g in ((2380, .05), (3710, .035), (5120, .02))) * np.exp(-a * 16) * (k > 0.05)
    return y


def dose_schuetteln(dur, rate=5.4):
    """Leere Dose geschüttelt: hohles Blech, darin klackert nichts mehr."""
    m = int(dur * SR)
    y = np.zeros(m)
    t = 0.02
    while t < dur - 0.1:
        L = int(0.1 * SR)
        k = np.arange(L) / SR
        q = sum(np.sin(2 * np.pi * f * k) * a for f, a in ((1180, 1.0), (1730, .6), (2950, .3))) * np.exp(-k * 55)
        q += bp(rs.randn(L), 1500, 6000) * np.exp(-k * 130) * 0.6
        i = int(t * SR)
        j = min(m, i + L)
        y[i:j] += q[:j - i] * rs.uniform(0.55, 1.0)
        t += 1 / rate
    return y


def tropfen():
    m = int(0.16 * SR)
    k = np.arange(m) / SR
    return np.sin(2 * np.pi * np.cumsum(700 + 1500 * k / 0.16) / SR) * np.exp(-k * 34) * np.minimum(1, k / 0.002)


def schuh():
    m = int(0.07 * SR)
    k = np.arange(m) / SR
    return bp(rs.randn(m), 300, 2200) * np.exp(-k * 60) * 0.7 + bp(rs.randn(m), 80, 300) * np.exp(-k * 45) * 0.5


# Raketen (Zeitpunkte wie im Bild, assemble.py RAKETEN)
for sid, zeiten, db in (("02b_himmel", (-0.1, .34, .75), -33), ("02c_gebrannt", (-0.05, .58), -33)):
    for j, dt in enumerate(zeiten):
        put(fx, norm(rakete(), db - 1.5 * (j % 2)), SH[sid]["t0"] + dt, 1.0, (-0.3, 0.35, 0.0)[j % 3])
# Du rennst; Haustüren fliegen auf (10b zweimal, 10c einmal)
a, b = SH["10a_rennst"]["t0"], SH["10b_tueren"]["t0"]
t = a + 0.05
while t < b - 0.05:
    put(fx, norm(schuh(), -36), t, 1.0, 0.0)
    t += 0.19
a, b = SH["10b_tueren"]["t0"], SH["10b_tueren"]["t1"]
for t, pan in ((a, -0.25), ((a + b) / 2, 0.25), (SH["10c_einer"]["t0"] + 0.03, 0.0)):
    put(fx, norm(tuer_auf(), -29), t, 1.0, pan)
# Freizeichen, bevor Mama abhebt (im Bild: „Videoanruf …“)
a, b = SH["14b_anruf"]["t0"], SH["14b_anruf"]["t1"]
put(fx, norm(freizeichen(min(0.75, b - a - 0.25)), -37), a + 0.15, 1.0, 0.15)
# Der Müllmann fegt (18b, leise noch einmal in 21a)
for sid, db, n_ in (("18b_fegt", -34, 3), ("21a_haufen", -38, 2)):
    a, b = SH[sid]["t0"], SH[sid]["t1"]
    for j in range(n_):
        t = a + 0.12 + 0.62 * j
        if t < b - 0.2:
            put(fx, norm(besen(), db), t, 1.0, 0.25 if j % 2 else -0.1)
# Handtasche (wie shots.py s20a, assemble.py T_BAMM)
put(fx, norm(handtasche(), -11), WE("o01", 3) - 0.02 + 0.17, 1.0, 0.0)
# Leere Dose, letzter Tropfen
a = SH["22a_schuettelst"]["t0"]
put(fx, norm(dose_schuetteln(max(0.4, WE("p17", 3) - a - 0.1)), -31), a + 0.05, 1.0, -0.15)
put(fx, norm(tropfen(), -29), SH["22b_leer"]["t0"] + 0.30, 1.0, -0.1)
# Hauch Außenluft, damit zwischen den Sätzen keine Leere klafft (kaum hörbar)
luft = bp(rs.randn(n), 140, 900) + 0.35 * bp(rs.randn(n), 900, 2600)
lfo = 0.75 + 0.25 * np.sin(2 * np.pi * 0.21 * np.arange(n) / SR + 1.1)
put(amb, norm(luft * lfo, -47), 0.0, 1.0, 0.0)

# ---------------------------------------------------------------- Ausgabe
mix = voice + fx + amb
for nm, x in (("mix_ohne_musik", mix), ("voice", voice)):
    pk = np.abs(x).max()
    y = x / pk * 10 ** (-1.0 / 20) if pk > 10 ** (-1.0 / 20) else x
    sf.write(os.path.join(BUILD, f"{nm}.wav"), y.astype(np.float32), SR)
sprech = np.abs(voice).mean(1) > 1e-3
print(f"Stimme {rms_db(voice[sprech]):6.1f} dB  Geräusche {rms_db(fx[np.abs(fx).max(1) > 1e-5]):6.1f} dB  Dauer {D:.2f} s")
