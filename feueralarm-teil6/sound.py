"""Ton für DER FEUERALARM · Teil 6 – FINALE: Raum 204 (Sander zählt durch die Tür, Tür bricht auf, Stuhl kippt),
Keller K3 (Schlüssel, Tür, Heizkessel brummt, Umarmung mit warmer Musik, Klinke, Polizeisirenen, Absätze rennen weg,
Lina kommt), letzte Nachricht von PAPA mit warmem Schlussakkord. Alles synthetisch.

  VARIANTE=A|B <vx>/bin/python sound.py   (liest timeline.json, build/shots.json; schreibt build/mix.wav)
"""
import json
import math
import os

import numpy as np
import soundfile as sf
from scipy.signal import butter, fftconvolve, resample_poly, sosfilt

from story import LINES

HERE = os.path.dirname(os.path.abspath(__file__))
BUILD = os.path.join(HERE, "build")
SR = 44100
TL = json.load(open(os.path.join(HERE, "timeline.json"), encoding="utf-8"))
SHOTS = json.load(open(os.path.join(BUILD, "shots.json"), encoding="utf-8"))
SHOT = {s["id"]: s for s in SHOTS}
SH = {s["id"].split("_", 1)[1]: s for s in SHOTS}   # Einstellungen ohne Nummer (Umnummerieren bricht nichts)
LN = {l["id"]: l for l in TL["lines"]}
EMO = {l["id"]: l["emo"] for l in LINES}
D = TL["total"]
n = int((D + 0.6) * SR)
t = np.arange(n) / SR
rs = np.random.RandomState(7)


def bp(x, lo=None, hi=None, order=2):
    if lo and hi:
        sos = butter(order, [lo, hi], btype="bandpass", fs=SR, output="sos")
    elif lo:
        sos = butter(order, lo, btype="highpass", fs=SR, output="sos")
    else:
        sos = butter(order, hi, btype="lowpass", fs=SR, output="sos")
    return sosfilt(sos, x)


def env(m, a, d):
    k = np.arange(m) / SR
    return np.minimum(1, k / max(a, 1e-4)) * np.exp(-np.maximum(0, k - a) / d)


def mask(t0, t1, fade=0.08):
    return np.clip((t - t0) / fade, 0, 1) * np.clip((t1 - t) / fade, 0, 1)


def ir(rt60, size=1.0, bright=6000):
    m = int(rt60 * SR)
    k = np.arange(m) / SR
    y = rs.randn(m) * np.exp(-6.9 * k / rt60)
    y = bp(y, 200 / size, bright)
    y[:int(0.004 * SR)] *= np.linspace(0, 1, int(0.004 * SR))
    return y / np.sqrt((y ** 2).sum())


IR = {"keller6": ir(0.7, 0.8, 4500), "hall": ir(2.2, 2, 5000), "hof": ir(0.45, 1.6, 7000),
      "klasse6": ir(0.5, 0.9, 6000), "kflur": ir(1.0, 1.1, 5000)}
WET = {"keller6": 0.12, "klasse6": 0.07}


def reverb(x, kind, wet):
    y = fftconvolve(x, IR[kind])[:len(x)]
    return x * (1 - wet) + y * wet * 2.2


voice = np.zeros((n, 2))
bed = np.zeros((n, 2))     # Alarm, Atmosphäre (wird unter Stimmen abgesenkt)
fx = np.zeros((n, 2))      # Ereignisse
mus = np.zeros((n, 2))     # Musik


def put(buf, sig, at, gain=1.0, pan=0.0):
    i = int(at * SR)
    if i >= n or i + len(sig) <= 0:
        return
    s0 = max(0, -i)
    j = min(n, i + len(sig))
    lg, rg = math.cos((pan + 1) * math.pi / 4) * 1.414, math.sin((pan + 1) * math.pi / 4) * 1.414
    buf[max(0, i):j, 0] += sig[s0:j - i] * gain * lg
    buf[max(0, i):j, 1] += sig[s0:j - i] * gain * rg


def where(time):
    """Ort (hof/auto) zur Zeit."""
    loc = "hof"
    for s in SHOTS:
        if s["t0"] <= time:
            loc = s["set"]
    return loc


# ---------------------------------------------------------------- Stimmen
def rms_db(x):
    return 20 * np.log10(np.sqrt((x ** 2).mean()) + 1e-9)


PAN = {"ben": -0.3, "sander": 0.15, "pohl": 0.1, "noah": 0.0, "papa": 0.05, "lina": -0.15}
LEVEL = {"c01": -19.0, "c02": -19.0, "n03": -20.0, "n04": -20.0, "v01": -20.0, "b02": -20.5, "b03": -20.0}
DURCH_TUER = ("s01", "s02", "s03", "s04", "s05")
for l in TL["lines"]:
    w, sr = sf.read(os.path.join(HERE, "tts_cache", "trim", f'{l["id"]}.wav'), dtype="float32")
    w = resample_poly(w, SR, sr).astype(np.float64)
    e = EMO[l["id"]].lower()
    target = -20.5
    if "whisper" in e:
        target = -21.5
    if any(k in e for k in ("shout", "scream", "loud", "calls out")):
        target = -19.0
    target = LEVEL.get(l["id"], target)
    w = w * 10 ** ((target - rms_db(w)) / 20)
    loc = where(l["start"] + 0.05)
    if l["id"] == "s03":       # „Drei.“ – Noah ist schon im Nebenraum: hinter zwei Türen, noch dumpfer
        w = reverb(bp(w, 120, 2000), loc, 0.18)
        w *= 10 ** ((-21.0 - rms_db(w)) / 20)
    elif l["id"] in DURCH_TUER:   # Sander hinter einer geschlossenen Tür: dumpfer, aber verständlich
        w = reverb(bp(w, 120, 2900), loc, 0.14)
        w *= 10 ** ((-20.0 - rms_db(w)) / 20)
    elif l["id"] == "l01":     # Lina ruft von oben aus dem Kellerflur, weit weg
        w = reverb(bp(w, 200, 4000), "kflur", 0.45)
        w *= 10 ** ((-21.5 - rms_db(w)) / 20)
    elif l["kind"] == "regel":  # Noah liest die Nachricht leise vor: nah, fast trocken, klar über dem Rest
        w = reverb(w, loc, 0.04)
        w *= 10 ** ((-19.3 - rms_db(w)) / 20)
    else:
        w = reverb(bp(w, 80, 9000) if l["who"] == "papa" else w, loc, WET[loc])
        w *= 10 ** ((target - rms_db(w)) / 20)
    put(voice, w, l["start"], 1.0, PAN.get(l["who"], 0) * (0.5 if l["kind"] == "regel" else 1))


# ---------------------------------------------------------------- Feueralarm (elektrische Glocke)
def bell(dur):
    m = int(dur * SR)
    k = np.arange(m) / SR
    strike = 0.5 + 0.5 * np.sign(np.sin(2 * np.pi * 19 * k))
    strike = bp(strike, None, 120)
    tone = sum(a * np.sin(2 * np.pi * f * k + p) for f, a, p in ((1180, 1.0, 0), (2460, 0.55, 1), (3720, 0.3, 2),
                                                               (5300, 0.15, 3)))
    rattle = bp(rs.randn(m), 2500, 9000) * 0.25
    y = (tone + rattle) * (0.35 + 0.65 * strike)
    return y / np.abs(y).max()


def smoothstep(a, b, x):
    k = np.clip((x - a) / max(b - a, 1e-6), 0, 1)
    return k * k * (3 - 2 * k)


S = lambda i: LN[i]["start"]  # noqa: E731
E = lambda i: LN[i]["end"]  # noqa: E731


def W(i, k):
    ws = LN[i].get("words") or []
    return S(i) + (ws[k][0] if k < len(ws) else LN[i]["dur"] * k / max(1, len(ws) or 5))


t_keller = SH["schluessel"]["t0"]
in_klasse = mask(0, t_keller, 0.03)
in_keller = mask(t_keller, D + 1, 0.03)
alarm = bell(D + 0.6)[:n]
# Raum 204: Glocke gedämpft durch die Tür, draußen Gemurmel, ferne Feuerwehr-Sirene
put(bed, bp(alarm, 300, 1200) * 0.022 * in_klasse, 0)
put(bed, bp(rs.randn(n), 200, 1500) * 0.006 * in_klasse, 0, 1, 0.4)
f_sir = 760 + 190 * np.sign(np.sin(2 * np.pi * t / 1.6))
sirene = bp(np.sin(2 * np.pi * np.cumsum(f_sir) / SR), 400, 2500)
put(bed, reverb(sirene, "hall", 0.5) * 0.005 * in_klasse, 0, 1, 0.5)
# Keller: Heizkessel brummt, Rohre tropfen, Glocke nur noch ganz fern
kessel = (np.sin(2 * np.pi * 50 * t) * 0.6 + np.sin(2 * np.pi * 100 * t) * 0.3 + bp(rs.randn(n), 40, 300) * 0.8) * 0.012
put(bed, kessel * in_keller, 0, 1, 0.3)
put(bed, bp(alarm, 300, 900) * 0.006 * in_keller, 0)
tropf = np.zeros(n)
for k in range(int(D / 2.3)):
    i = int((t_keller + 0.7 + k * 2.3 + rs.rand()) * SR)
    if i < n - 2000:
        kk = np.arange(1500) / SR
        tropf[i:i + 1500] += np.sin(2 * np.pi * (1800 - 900 * kk / 0.034) * kk) * np.exp(-kk * 80) * 0.25
put(bed, reverb(tropf, "keller6", 0.3) * in_keller, 0, 1, 0.5)
# Polizei: zwei Martinshörner kommen näher (durchs Kellerfenster), ab kurz vor Linas Ruf
T_BLAU = S("l01") - 1.3
k_ = np.clip((t - T_BLAU) / 3.0, 0, 1)
for j, (f1, f2, per, pan) in enumerate(((440.0, 587.0, 1.25, 0.5), (415.0, 554.0, 1.32, 0.3))):
    ft = np.where(((t - T_BLAU + j * 0.4) % per) < per / 2, f1, f2)
    horn = np.sign(np.sin(2 * np.pi * np.cumsum(ft) / SR)) * 0.4 + np.sin(2 * np.pi * np.cumsum(ft) / SR)
    put(bed, reverb(bp(horn, 300, 2600), "hall", 0.35) * 0.03 * k_ * (t >= T_BLAU), 0, 1, pan)


# ---------------------------------------------------------------- Ereignisse
def click(dur=0.03, lo=1000, hi=8000, decay=150):
    m = int(dur * SR)
    return bp(rs.randn(m), lo, hi) * np.exp(-np.arange(m) / SR * decay)


def buzz():
    m = int(0.9 * SR)
    k = np.arange(m) / SR
    gate = ((k % 0.45) < 0.3).astype(float)
    gate = bp(gate, None, 60)
    y = np.sign(np.sin(2 * np.pi * 165 * k)) * 0.5 + np.sin(2 * np.pi * 165 * k)
    y = bp(y, 90, 2500) * gate
    return y * 0.5


def ping():
    m = int(0.8 * SR)
    k = np.arange(m) / SR
    return (np.sin(2 * np.pi * 1318 * k) * np.exp(-k * 6) + 0.6 * np.sin(2 * np.pi * 1976 * k) * np.exp(-k * 8)) * 0.3


def gong():
    m = int(2.2 * SR)
    k = np.arange(m) / SR
    y = np.zeros(m)
    for at, f in ((0.0, 784), (0.55, 659)):
        kk = np.clip(k - at, 0, None)
        on = (k >= at).astype(float)
        y += on * (np.sin(2 * np.pi * f * kk) + 0.4 * np.sin(2 * np.pi * 2 * f * kk) + 0.2 * np.sin(
            2 * np.pi * 3.01 * f * kk)) * np.exp(-kk * 2.2)
    y = bp(np.tanh(y * 1.5), 400, 3400)
    return reverb(y, "hof", 0.35) * 0.35


def step(heel=True):
    m = int(0.12 * SR)
    k = np.arange(m) / SR
    if heel:
        return (bp(rs.randn(m), 1500, 7000) * np.exp(-k * 90) * 0.5 + np.sin(2 * np.pi * 220 * k) * np.exp(-k * 60) * 0.3)
    return (bp(rs.randn(m), 80, 900) * np.exp(-k * 45) * 0.9 + bp(rs.randn(m), 2000, 6000) * np.exp(-k * 120) * 0.15)


def steps(t0, t1, rate, heel, gain, loc, pan=0.0):
    tt = t0
    k = 0
    while tt < t1:
        s = step(heel) * (0.85 + 0.3 * rs.rand())
        put(fx, reverb(s, loc, 0.25), tt, gain, pan)
        tt += 1 / rate * (0.95 + 0.1 * rs.rand())
        k += 1


def creak(dur=0.9):
    m = int(dur * SR)
    k = np.arange(m) / SR
    f = 380 + 90 * np.sin(2 * np.pi * 1.3 * k) + 40 * rs.randn(m).cumsum() / SR
    ph = 2 * np.pi * np.cumsum(f) / SR
    y = np.sign(np.sin(ph)) * (0.5 + 0.5 * np.abs(np.sin(2 * np.pi * 23 * k)))
    return bp(y, 300, 3000) * env(m, 0.1, dur * 0.6) * 0.25


def thump(f=55, dur=0.35, g=1.0):
    m = int(dur * SR)
    k = np.arange(m) / SR
    return np.sin(2 * np.pi * f * k * (1 - 0.3 * k)) * np.exp(-k * 12) * g


def heart(t0, t1, bpm0=88, bpm1=112, pause=()):
    tt = t0
    while tt < t1:
        bpm = bpm0 + (bpm1 - bpm0) * (tt - t0) / max(1e-3, t1 - t0)
        if not any(a <= tt <= b for a, b in pause):
            put(fx, thump(52, 0.3, 0.4), tt)
            put(fx, thump(46, 0.3, 0.28), tt + 0.17)
        tt += 60 / bpm


def hit(g=1.0, tail=2.5):
    m = int(tail * SR)
    k = np.arange(m) / SR
    y = np.sin(2 * np.pi * 42 * k * (1 - 0.15 * k)) * np.exp(-k * 2.2) * 1.2 + bp(rs.randn(m), 60, 2500) * np.exp(-k * 7) * 0.5
    return reverb(y, "hall", 0.4) * g


def riser(dur=1.2, g=0.5):
    m = int(dur * SR)
    k = np.arange(m) / SR
    y = bp(rs.randn(m), 800, 9000) * (k / dur) ** 2.5
    return y * g


S = lambda i: LN[i]["start"]  # noqa: E731
E = lambda i: LN[i]["end"]  # noqa: E731


def platsch():
    """Schritt auf nassem Asphalt."""
    m = int(0.16 * SR)
    k = np.arange(m) / SR
    return (bp(rs.randn(m), 80, 700) * np.exp(-k * 40) * 0.7 + bp(rs.randn(m), 1800, 9000) * np.exp(-k * 22) * 0.35)


def rennen(t0, t1, rate=3.2, gain=0.8):
    tt = t0
    while tt < t1:
        put(fx, reverb(platsch() * (0.85 + 0.3 * rs.rand()), "hof", 0.15), tt, gain, 0.05 * rs.randn())
        tt += 1 / rate * (0.92 + 0.16 * rs.rand())


def lay(m, sig, at):
    """sig ab Sekunde at in ein Feld der Länge m legen."""
    y = np.zeros(m)
    i = int(at * SR)
    L = max(0, min(len(sig), m - i))
    y[i:i + L] = sig[:L]
    return y


def mask_at(m, fade):
    """Ein-/Ausblende für ein Stück der Länge m (Samples)."""
    k = np.arange(m) / SR
    d = m / SR
    return np.clip(k / fade, 0, 1) * np.clip((d - k) / fade, 0, 1)


def autotuer(zu=True, g=1.0):
    m = int(0.6 * SR)
    k = np.arange(m) / SR
    if zu:   # dumpfer Schlag + Blech + Schloss
        y = np.sin(2 * np.pi * 70 * k) * np.exp(-k * 18) * 1.2 + bp(rs.randn(m), 100, 1800) * np.exp(-k * 30) * 0.8
        y += lay(m, click(0.04, 1500, 7000, 120) * 0.8, 0.025)
    else:    # Griff + Schloss auf + kurzes Quietschen
        y = lay(m, click(0.03, 1200, 6000, 150), 0.0)
        y += lay(m, click(0.05, 600, 4000, 80) * 0.7, 0.08)
        y += lay(m, creak(0.35) * 0.6, 0.12)
    return y * g


def zv():
    """Zentralverriegelung: zwei mechanische Klacks."""
    m = int(0.35 * SR)
    y = np.zeros(m)
    for at, f in ((0.0, 900), (0.09, 650)):
        i = int(at * SR)
        k = np.arange(m - i) / SR
        y[i:] += (bp(rs.randn(m - i), f, f * 5) * np.exp(-k * 90) + np.sin(2 * np.pi * f / 4 * k) * np.exp(-k * 60))
    return y * 0.8


def klingelton(dur):
    """Handy des Fahrers: einfache Marimba-Melodie, wiederholt."""
    m = int(dur * SR)
    y = np.zeros(m)
    noten = (784, 988, 1175, 988, 784, 0, 784, 988)
    tt = 0.0
    while tt < dur:
        for f in noten:
            if f:
                i = int(tt * SR)
                L = min(int(0.2 * SR), m - i)
                if L <= 0:
                    break
                k = np.arange(L) / SR
                y[i:i + L] += (np.sin(2 * np.pi * f * k) + 0.3 * np.sin(2 * np.pi * 4 * f * k) * np.exp(-k * 30)) * \
                    np.exp(-k * 14)
            tt += 0.13
        tt += 0.5
    return bp(y, 300, 6000) * 0.3


def quietsch(dur=0.12):
    """Turnschuh auf Hallenboden."""
    m = int(dur * SR)
    k = np.arange(m) / SR
    f = 1900 + 900 * np.sin(np.pi * k / dur)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * env(m, 0.01, dur * 0.5) * 0.25


def hallen_schritte(t0, t1, rate, gain, pan=0.0, quietschen=0.3):
    tt = t0
    while tt < t1:
        put(fx, reverb(step(False) * (0.8 + 0.3 * rs.rand()), "halle", 0.3), tt, gain, pan)
        if rs.rand() < quietschen:
            put(fx, reverb(quietsch(0.08 + 0.08 * rs.rand()), "halle", 0.3), tt + 0.02, gain * 0.6, pan)
        tt += 1 / rate * (0.92 + 0.16 * rs.rand())


def schurren(dur=0.7, g=1.0):
    """Stuhl über den Boden schieben."""
    m = int(dur * SR)
    k = np.arange(m) / SR
    am = 0.6 + 0.4 * np.abs(np.sin(2 * np.pi * 17 * k))
    return bp(rs.randn(m), 300, 2600) * am * env(m, 0.05, dur * 0.5) * 0.35 * g


def wusch(dur=0.5, g=1.0):
    m = int(dur * SR)
    k = np.arange(m) / SR
    return bp(rs.randn(m), 200, 3000) * (k / dur) ** 1.5 * np.exp(-np.maximum(0, k - dur * 0.8) * 30) * 0.4 * g


def tuerknall(loc, g=1.0):
    m = int(0.7 * SR)
    y = thump(52, 0.6, 1.3)[:m]
    y = lay(m, y, 0.0) + bp(rs.randn(m), 60, 1500) * env(m, 0.003, 0.12) * 0.8
    y += lay(m, click(0.05, 1500, 7000, 100) * 0.7, 0.03)        # Schloss / Metall
    return reverb(y, loc, 0.4) * g


# Regeln: Vibration + Ton
for ev in TL["events"]:
    if ev["kind"] == "buzz":
        put(fx, buzz(), ev["t"], 0.8)
        put(fx, ping(), ev["t"] + 0.3, 0.55)
# Raum 204: Ruck an der Tür bei „Eins.“
for k in range(3):
    put(fx, reverb(click(0.03, 1500, 7000, 140) * 0.5, "klasse6", 0.2), E("s01") - 0.2 + k * 0.11, 1, 0.4)
put(fx, reverb(thump(70, 0.3, 0.7), "klasse6", 0.3), E("s01") - 0.1, 1, 0.4)
# Flucht durch die Tür hinter dem Pult: leise, vorsichtig (Klinke langsam, Tür knarrt), Schleichen
t05 = SH["zwei"]["t0"]
put(fx, click(0.05, 700, 4000, 60) * 0.3, t05 + 0.3, 1, -0.4)
put(fx, reverb(creak(1.2) * 0.45, "klasse6", 0.2), t05 + 0.5, 1, -0.4)
steps(t05 + 1.9, t05 + 3.5, 1.6, False, 0.28, "klasse6", -0.3)
t06 = SH["drei"]["t0"]
steps(t06 + 0.1, t06 + 0.8, 1.6, False, 0.25, "klasse6", -0.2)
put(fx, reverb(creak(1.0) * 0.4, "klasse6", 0.2), t06 + 0.9, 1, -0.2)
put(fx, click(0.04, 900, 5000, 120) * 0.35, t06 + 2.0, 1, -0.2)          # Tür leise ins Schloss
# „Drei.“ – draußen fliegt die Klassentür auf, der Stuhl kippt: nur dumpf durch die geschlossene Tür
tk = E("s03") - 0.05
put(fx, bp(tuerknall("klasse6", 1.2), None, 900), tk + 0.05, 1, 0.3)
m_ = int(0.6 * SR)
put(fx, bp(reverb(bp(rs.randn(m_), 800, 6000) * env(m_, 0.002, 0.08) * 0.6 + lay(m_, thump(120, 0.2, 0.5), 0.0),
                  "klasse6", 0.3), None, 1200), tk + 0.45, 1, 0.3)
tt = tk + 0.5
while tt < SH["schluessel"]["t0"] - 0.1:                              # ihre Absätze im Klassenzimmer, gedämpft
    put(fx, bp(reverb(step(True), "klasse6", 0.3), None, 1500), tt, 0.4, 0.3)
    tt += 0.55
# Keller: Schlüssel, Tür auf, Pohl schließt wieder ab
t07 = SH["schluessel"]["t0"]
put(fx, click(0.03, 2000, 8000, 160) * 0.45, t07 + 0.35, 1, -0.2)
put(fx, click(0.05, 900, 5000, 90) * 0.6, t07 + 0.7, 1, -0.2)
put(fx, reverb(creak(0.6) * 0.8, "keller6", 0.3), t07 + 0.9, 1, -0.2)
steps(t07 + 2.0, SH["wer"]["t0"] + 0.4, 3.0, False, 0.5, "keller6", -0.1)
t08 = SH["wer"]["t0"]
put(fx, tuerknall("keller6", 0.7), t08 + 0.6, 1, -0.3)
put(fx, click(0.05, 1200, 6000, 110) * 0.6, t08 + 0.8, 1, -0.3)          # abgeschlossen
steps(t08 + 0.7, t08 + 1.4, 1.6, False, 0.35, "keller6", -0.4)
# Papa dreht sich um, Umarmung
put(fx, reverb(bp(rs.randn(int(0.4 * SR)), 300, 3000) * env(int(0.4 * SR), 0.05, 0.15) * 0.2, "keller6", 0.2),
    SH["hallo"]["t0"] + 0.1, 1, 0.2)
steps(S("v02") + 0.6, E("v02") + 0.4, 1.5, False, 0.35, "keller6", 0.1)
put(fx, reverb(bp(rs.randn(int(0.6 * SR)), 250, 2500) * env(int(0.6 * SR), 0.1, 0.25) * 0.3, "keller6", 0.2),
    S("n04") + 0.6, 1, 0.0)
# Die Klinke wird gedrückt, die Tür ruckt
t14 = SH["klinke"]["t0"]
for k in range(8):
    put(fx, reverb(click(0.03, 1500, 7000, 140) * 0.5, "keller6", 0.2), t14 + 0.1 + k * 0.11, 1, -0.35)
for k in range(3):
    put(fx, reverb(thump(65, 0.25, 0.7), "keller6", 0.3), t14 + 0.2 + k * 0.3, 1, -0.35)
steps(t14 + 0.4, t14 + 1.2, 2.0, False, 0.35, "keller6", -0.3)       # Pohl stellt sich vor die Tür
# Sander rennt weg (Absätze, schnell, leiser werdend); Lina kommt die Treppe runter
te = E("s05") + 0.15
tt = te
while tt < te + 1.8:
    put(fx, reverb(step(True), "kflur", 0.35), tt, 0.55 * (1 - (tt - te) / 2.0), -0.4)
    tt += 0.19
t17 = SH["lina"]["t0"]
steps(t17 - 0.4, t17 + 1.4, 3.8, False, 0.5, "kflur", -0.3)
put(fx, reverb(creak(0.6) * 0.8, "keller6", 0.3), t17 + 0.6, 1, -0.3)


# ---------------------------------------------------------------- Musik: Spannungsfläche + Schläge
def pad(freqs, dur, g=1.0):
    m = int(dur * SR)
    k = np.arange(m) / SR
    y = np.zeros(m)
    for f in freqs:
        for det in (-0.12, 0.0, 0.15):
            ph = rs.rand() * 6.28
            y += np.sign(np.sin(2 * np.pi * (f + det) * k + ph)) * 0.2 + np.sin(2 * np.pi * (f + det) * k + ph)
    y = bp(y, 50, 1200)
    return y / np.abs(y).max() * g


drone = pad([55.0, 82.4, 110.0], D + 0.6, 1.0)[:n]
endk = [e["t"] for e in TL["events"] if e["kind"] == "endkarte"][0]
t_warm = S("n04")                                    # „Papa… du bist es wirklich.“
t_kalt = SH["klinke"]["t0"]                          # die Klinke: Gefahr ist zurück
t_gut = E("s05") + 0.3                               # Sander rennt weg
spannung = mask(0, t_warm + 0.5, 1.2) + mask(t_kalt - 0.2, t_gut + 0.8, 1.0)
put(mus, drone * 0.1 * spannung, 0)
high = pad([440.0, 466.2], D + 0.6, 1.0)[:n]
put(mus, bp(high, 300, 3000) * 0.018 * mask(0, t_keller, 0.6), 0)
# warme Fläche (C-Dur) bei der Umarmung und am Ende
warm = pad([130.8, 164.8, 196.0, 261.6], D + 0.6, 1.0)[:n]
warm = bp(warm, 80, 2000)
put(mus, warm * (0.06 * mask(t_warm + 0.2, t_kalt, 1.5) + 0.075 * mask(t_gut + 0.5, D + 1, 2.0)), 0)


def glocke(f, dur=2.5):
    m = int(dur * SR)
    k = np.arange(m) / SR
    return (np.sin(2 * np.pi * f * k) + 0.4 * np.sin(2 * np.pi * 2.01 * f * k) + 0.15 * np.sin(2 * np.pi * 3.0 * f * k)) \
        * np.exp(-k * 2.2) * 0.25


tb19 = [e["t"] for e in TL["events"] if e["kind"] == "buzz" and e.get("regel") == 19][0]
for k, f in enumerate((523.3, 659.3, 784.0)):        # C – E – G: die letzte Nachricht ist von Papa
    put(mus, reverb(glocke(f), "hall", 0.3), E("r19") + 0.15 + 0.35 * k, 0.8)
for k, f in enumerate((261.6, 329.6, 392.0, 523.3)):  # Schlussakkord zur Endkarte
    put(mus, reverb(glocke(f, 4.0), "hall", 0.4), endk + 0.05, 0.7)
# Akzente (nie über Regel-Zeilen)
put(mus, hit(0.7, 2.2), E("c02") + 0.05)
put(mus, hit(0.6, 2.0), tk + 0.05)                   # Tür fliegt auf (draußen, dumpf)
put(mus, hit(0.5), SH["hallo"]["t0"] + 0.05)         # da steht jemand
put(mus, hit(0.6), t_kalt + 0.1)                     # die Klinke
heart(E("c02") + 0.3, t_warm, 84, 120)
heart(t_kalt, t_gut, 100, 128)


# ---------------------------------------------------------------- Mischen: Hintergrund mind. 12 dB unter der Stimme
def short_db(x, win=0.1):
    k = int(win * SR)
    p = np.convolve((x ** 2).mean(1) if x.ndim > 1 else x ** 2, np.ones(k) / k, mode="same")
    return 10 * np.log10(p + 1e-10)


back = bed + mus + fx
v_db = short_db(voice)
b_db = short_db(back)
active = v_db > -45
need = np.where(active, np.minimum(0.0, (v_db - 13.5) - b_db), 0.0)   # 1,5 dB Reserve über dem Ziel von 12 dB
# glätten: schnell absenken, langsam zurück
g = np.zeros(n)
cur = 0.0
a_att, a_rel = math.exp(-1 / (0.02 * SR)), math.exp(-1 / (0.3 * SR))
for i in range(0, n, 64):
    tgt = need[i]
    a = a_att if tgt < cur else a_rel
    for _ in range(64):
        cur = tgt + (cur - tgt) * a
    g[i:i + 64] = cur
gain = 10 ** (g / 20)
mix = back * gain[:, None]
mix = np.tanh(mix * 1.1) / 1.1
mix = mix + voice * 0.95
peak = np.abs(mix).max()
if peak > 0.98:
    mix = mix / peak * 0.98
os.makedirs(BUILD, exist_ok=True)
sf.write(os.path.join(BUILD, "mix.wav"), mix.astype(np.float32), SR)
sf.write(os.path.join(BUILD, "voice.wav"), (voice * 0.95 * (0.98 / max(peak, 0.98))).astype(np.float32), SR)
print("Mischung fertig:", round(D, 2), "s")
