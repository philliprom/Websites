"""Ton für DIE VORAHNUNG · Teil 1: Reisebus auf der Brücke (Fahrgeräusch, Fahrtwind), Gurt reißt, Rohre knallen auf die
Fahrbahn, Reifen quietschen, Geländer kracht, Absturz (Wusch) – schwarz, Herzschlag, Einatmen. Bus im Stand vor der
Schule (Motor, Gemurmel), Tür zischt zu, Bus fährt weg; 12 Minuten später: Martinshörner. Echte CC0-Aufnahmen
(assets/sfx, Quellen in QUELLEN.md), Rest synthetisch.

  <vx>/bin/python sound.py   (liest timeline.json, build/shots.json; schreibt build/mix.wav)
"""
import json
import math
import os

import numpy as np
import soundfile as sf
from scipy.signal import butter, fftconvolve, resample_poly, sosfilt

from story import LINES
import zeitlupe as ZL

HERE = os.path.dirname(os.path.abspath(__file__))
BUILD = os.path.join(HERE, "build")
SR = 44100
TL = json.load(open(os.path.join(HERE, "timeline.json"), encoding="utf-8"))
SHOTS = json.load(open(os.path.join(BUILD, "shots.json"), encoding="utf-8"))
SH = {s["id"].split("_", 1)[1]: s for s in SHOTS}   # Einstellungen ohne Nummer (Umnummerieren bricht nichts)
LN = {l["id"]: l for l in TL["lines"]}
EMO = {l["id"]: l["emo"] for l in LINES}
D = TL["total"]
n = int((D + 0.6) * SR)
t = np.arange(n) / SR
rs = np.random.RandomState(11)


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


IR = {"klasse": ir(0.55, 0.9, 6000), "flur": ir(1.2, 1.3, 5000), "hall": ir(2.2, 2, 5000),
      "draussen": ir(2.8, 2.5, 3000)}


def reverb(x, kind, wet):
    y = fftconvolve(x, IR[kind])[:len(x)]
    return x * (1 - wet) + y * wet * 2.2


voice = np.zeros((n, 2))
bed = np.zeros((n, 2))     # Regen, Wind, Gemurmel (wird unter Stimmen abgesenkt)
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


def lay(m, sig, at):
    """sig ab Sekunde at in ein Feld der Länge m legen."""
    y = np.zeros(m)
    i = int(at * SR)
    L = max(0, min(len(sig), m - i))
    y[i:i + L] = sig[:L]
    return y


def rms_db(x):
    return 20 * np.log10(np.sqrt((x ** 2).mean()) + 1e-9)


S = lambda i: LN[i]["start"]  # noqa: E731
E = lambda i: LN[i]["end"]  # noqa: E731
BLITZE = [(e["t"], e.get("nah", False)) for e in TL["events"] if e["kind"] == "blitz"]
BUZZ = {e["regel"]: e["t"] for e in TL["events"] if e["kind"] == "buzz"}
ENDK = [e["t"] for e in TL["events"] if e["kind"] == "endkarte"][0]
_SW = [e for e in TL["events"] if e["kind"] == "schwarz"][0]
T_SCHWARZ = (_SW["t"], _SW["t1"])               # alle Handys aus (timeline.py, wie assemble.py)

# ---------------------------------------------------------------- Stimmen
PAN = {"emil": -0.3, "lara": -0.35, "fahrer": -0.25, "wolff": 0.05, "finn": 0.0}
for l in TL["lines"]:
    w, sr = sf.read(os.path.join(HERE, "tts_cache", "trim", f'{l["id"]}.wav'), dtype="float32")
    w = resample_poly(w, SR, sr).astype(np.float64)
    fi, fo = int(0.006 * SR), int(0.03 * SR)          # kurze Blenden: kein Knacken, falls eine Aufnahme hart endet
    w[:fi] *= np.linspace(0, 1, fi)
    w[-fo:] *= np.linspace(1, 0, fo)
    e = EMO[l["id"]].lower()
    target = -20.5
    if "whisper" in e:
        target = -22.0
    if any(k in e for k in ("shout", "scream", "loud")):
        target = -19.0
    w = w * 10 ** ((target - rms_db(w)) / 20)
    if l["kind"] == "regel":    # Finn liest die Nachricht leise vor: nah, fast trocken, klar über dem Rest
        w = reverb(w, "klasse", 0.04)
        w *= 10 ** ((-19.3 - rms_db(w)) / 20)
        pan = 0.0
    elif l["id"] >= "w10":      # draußen: kaum Hall
        w = reverb(w, "draussen", 0.03)
        pan = PAN.get(l["who"], 0.0) * 0.5
    else:                       # im Bus
        w = reverb(w, "klasse", 0.05)
        pan = PAN.get(l["who"], 0.0)
    put(voice, w, l["start"], 1.0, pan)


# ---------------------------------------------------------------- Geräusche
def click(dur=0.03, lo=1000, hi=8000, decay=150):
    m = int(dur * SR)
    return bp(rs.randn(m), lo, hi) * np.exp(-np.arange(m) / SR * decay)


def thump(f=55, dur=0.35, g=1.0):
    m = int(dur * SR)
    k = np.arange(m) / SR
    return np.sin(2 * np.pi * f * k * (1 - 0.3 * k)) * np.exp(-k * 12) * g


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


def donner(nah=False, dur=5.0):
    """Blitzeinschlag: nah = sofortiger Knall + Grollen, fern = nur Grollen, später und dumpfer."""
    m = int(dur * SR)
    k = np.arange(m) / SR
    roll = np.clip(bp(rs.randn(m) * 0.2, None, 3) * 30, 0.2, 1.5)          # unregelmäßiges Rollen
    groll = bp(rs.randn(m), 25, 180 if nah else 120) * roll * np.exp(-k / (dur * 0.35)) * (k / 0.25).clip(0, 1)
    y = groll * (1.6 if nah else 1.1)
    if nah:
        kn = int(0.5 * SR)
        knall = np.tanh(bp(rs.randn(kn), 80, 6000) * 5) * env(kn, 0.002, 0.09) * 0.9
        knall += bp(rs.randn(kn), 1500, 9000) * env(kn, 0.001, 0.03) * 0.6
        y += lay(m, knall, 0.0)
    return reverb(y, "draussen", 0.35)


def step(heel=True):
    m = int(0.12 * SR)
    k = np.arange(m) / SR
    if heel:
        return (bp(rs.randn(m), 1500, 7000) * np.exp(-k * 90) * 0.5 + np.sin(2 * np.pi * 220 * k) * np.exp(-k * 60) * 0.3)
    return (bp(rs.randn(m), 80, 900) * np.exp(-k * 45) * 0.9 + bp(rs.randn(m), 2000, 6000) * np.exp(-k * 120) * 0.15)


def steps(t0, t1, rate, heel, gain, pan=0.0):
    tt = t0
    while tt < t1:
        put(fx, reverb(step(heel) * (0.85 + 0.3 * rs.rand()), "klasse", 0.25), tt, gain, pan)
        tt += 1 / rate * (0.95 + 0.1 * rs.rand())


def creak(dur=0.9):
    m = int(dur * SR)
    k = np.arange(m) / SR
    f = 380 + 90 * np.sin(2 * np.pi * 1.3 * k) + 40 * rs.randn(m).cumsum() / SR
    ph = 2 * np.pi * np.cumsum(f) / SR
    y = np.sign(np.sin(ph)) * (0.5 + 0.5 * np.abs(np.sin(2 * np.pi * 23 * k)))
    return bp(y, 300, 3000) * env(m, 0.1, dur * 0.6) * 0.25


def tuerknall(g=1.0):
    m = int(0.7 * SR)
    y = lay(m, thump(52, 0.6, 1.3), 0.0) + bp(rs.randn(m), 60, 1500) * env(m, 0.003, 0.12) * 0.8
    y += lay(m, click(0.05, 1500, 7000, 100) * 0.7, 0.03)
    return reverb(y, "klasse", 0.35) * g


def schloss():
    """Schlüssel im Schloss: Klimpern, dann zwei satte Klacks (zweimal umgedreht)."""
    m = int(0.75 * SR)
    y = lay(m, bp(rs.randn(int(0.12 * SR)), 3000, 9000) * env(int(0.12 * SR), 0.01, 0.04) * 0.25, 0.0)
    for at in (0.2, 0.45):
        kk = int(0.12 * SR)
        k = np.arange(kk) / SR
        klack = bp(rs.randn(kk), 700, 5000) * np.exp(-k * 70) + np.sin(2 * np.pi * 240 * k) * np.exp(-k * 50) * 0.5
        y += lay(m, klack, at)
    return reverb(y, "klasse", 0.2)


def klopfen(at, anzahl=3, abstand=0.22, g=1.0, faust=False):
    for k in range(anzahl):
        kk = int(0.25 * SR)
        y = thump(95 if not faust else 70, 0.25, 1.0) + bp(rs.randn(kk), 200, 2500) * env(kk, 0.001, 0.03) * 0.6
        put(fx, reverb(y, "klasse", 0.25), at + k * abstand * (0.9 + 0.2 * rs.rand()), g, 0.38)


def ruetteln(t0, t1, g=1.0):
    """Klinke wird runtergedrückt, die abgeschlossene Tür ruckt im Rahmen."""
    tt = t0
    while tt < t1:
        put(fx, reverb(click(0.03, 1500, 7000, 140) * 0.55, "klasse", 0.2), tt, g, 0.38)
        if rs.rand() < 0.5:
            put(fx, reverb(thump(80, 0.2, 0.45), "klasse", 0.25), tt + 0.03, g, 0.38)
        tt += 0.13 + 0.06 * rs.rand()


def knacks(g=1.0):
    """Nackenknacken: trocken, nah."""
    m = int(0.06 * SR)
    k = np.arange(m) / SR
    return (bp(rs.randn(m), 900, 6000) * np.exp(-k * 160) + np.sin(2 * np.pi * 180 * k) * np.exp(-k * 120) * 0.4) * g


def ausgehen():
    """Alle Handys gehen gleichzeitig aus: elektronischer Abwärtston, dann nichts."""
    m = int(0.45 * SR)
    k = np.arange(m) / SR
    f = 950 * np.exp(-k * 7) + 60
    y = np.sin(2 * np.pi * np.cumsum(f) / SR) * env(m, 0.005, 0.18)
    return bp(y + 0.3 * np.sign(y), 60, 4000) * 0.35


def stuhl_kippt():
    m = int(1.0 * SR)
    k = np.arange(m) / SR
    am = 0.6 + 0.4 * np.abs(np.sin(2 * np.pi * 19 * k))
    schurr = bp(rs.randn(m), 300, 2600) * am * env(m, 0.03, 0.15) * 0.4
    y = lay(m, schurr, 0.0)
    y += lay(m, thump(60, 0.5, 1.1) + bp(rs.randn(int(0.5 * SR)), 300, 4000) * env(int(0.5 * SR), 0.002, 0.06) * 0.6,
             0.28)
    y += lay(m, click(0.04, 1200, 6000, 90) * 0.6, 0.31)                     # Metallbeine
    return reverb(y, "klasse", 0.3)


def wusch(dur=0.5, g=1.0):
    m = int(dur * SR)
    k = np.arange(m) / SR
    return bp(rs.randn(m), 200, 3000) * (k / dur) ** 1.5 * np.exp(-np.maximum(0, k - dur * 0.8) * 30) * 0.4 * g


def strom_aus():
    """Leuchtstoffröhren sterben: Brummen bricht ab, Relais-Klack."""
    m = int(0.5 * SR)
    k = np.arange(m) / SR
    brumm = (np.sin(2 * np.pi * 100 * k) + 0.5 * np.sin(2 * np.pi * 200 * k) + 0.3 * np.sign(np.sin(2 * np.pi * 50 * k)))
    y = bp(brumm, 60, 3000) * np.exp(-k * 14) * 0.35
    y += lay(m, click(0.04, 400, 4000, 80) * 0.9, 0.02)
    return reverb(y, "klasse", 0.3)


def flackern(at):
    for k, dt in enumerate((0.0, 0.1, 0.16, 0.3)):
        put(fx, click(0.02, 2000, 9000, 220) * 0.25, at + dt, 1, 0.05 * k)


def hit(g=1.0, tail=2.5):
    m = int(tail * SR)
    k = np.arange(m) / SR
    y = np.sin(2 * np.pi * 42 * k * (1 - 0.15 * k)) * np.exp(-k * 2.2) * 1.2 + bp(rs.randn(m), 60, 2500) * np.exp(-k * 7) * 0.5
    return reverb(y, "hall", 0.4) * g


def riser(dur=1.2, g=0.5):
    m = int(dur * SR)
    k = np.arange(m) / SR
    return bp(rs.randn(m), 800, 9000) * (k / dur) ** 2.5 * g


def heart(t0, t1, bpm0=80, bpm1=120, pause=()):
    tt = t0
    while tt < t1:
        bpm = bpm0 + (bpm1 - bpm0) * (tt - t0) / max(1e-3, t1 - t0)
        if not any(a <= tt <= b for a, b in pause):
            put(mus, thump(52, 0.3, 0.4), tt)
            put(mus, thump(46, 0.3, 0.28), tt + 0.17)
        tt += 60 / bpm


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


# ---------------------------------------------------------------- echte Aufnahmen (CC0, assets/sfx/QUELLEN.md)
SFX = os.path.join(HERE, "assets", "sfx")


def probe(name, start=None, dauer=None, peak_db=-3.0, fade=0.02):
    """Aufnahme laden; start="laut": lautestes Stück der Länge dauer. None, wenn die Datei fehlt (dann Synth-Ton)."""
    p = os.path.join(SFX, f"{name}.wav")
    if not os.path.exists(p):
        return None
    w, sr = sf.read(p, dtype="float64")
    w = w.mean(1) if w.ndim > 1 else w
    if sr != SR:
        w = resample_poly(w, SR, sr)
    if start == "laut" and dauer:
        k = int(dauer * SR)
        i = int(np.argmax(np.convolve(w ** 2, np.ones(k), mode="valid"))) if len(w) > k else 0
        w = w[i:i + k]
    elif start is not None or dauer:
        i = int((start or 0) * SR)
        w = w[i:i + int(dauer * SR)] if dauer else w[i:]
    w = w.copy()
    f = min(int(fade * SR), len(w) // 4)
    if f > 0:
        w[:f] *= np.linspace(0, 1, f)
        w[-f:] *= np.linspace(1, 0, f)
    return w / (np.abs(w).max() + 1e-9) * 10 ** (peak_db / 20)


def setze(name, at, gain, pan=0.0, hall=0.15, ausrichten=False, buf=None, **kw):
    """Aufnahme einsetzen (ausrichten: lautester Moment genau auf at). False, wenn sie fehlt."""
    w = probe(name, **kw)
    if w is None:
        return False
    if ausrichten:
        at -= np.argmax(np.abs(w[:int(3 * SR)])) / SR
    put(fx if buf is None else buf, reverb(w, "klasse", hall) if hall else w, at, gain, pan)
    return True


# ---------------------------------------------------------------- Bus, Brücke, Unfall
SCHWARZ = T_SCHWARZ
CD = [e for e in TL["events"] if e["kind"] == "countdown"][0]
ZS = [e for e in TL["events"] if e["kind"] == "zeitsprung"][0]
T_ZU = CD["t1"]                                   # Bustür zu (shots.py 12_abfahrt: t0 + 0.9)
T_AB = T_ZU + 0.4                                 # Bus fährt los


def schleife(name, dauer, start=0.0):
    w = probe(name, peak_db=-1, fade=0.0)
    if w is None:
        return np.zeros(int(dauer * SR))
    w = w[int(start * SR):]
    out, pos, xf = np.zeros(int(dauer * SR) + len(w)), 0, int(0.5 * SR)
    seg = w.copy()
    seg[:xf] *= np.linspace(0, 1, xf)
    seg[-xf:] *= np.linspace(1, 0, xf)
    while pos < int(dauer * SR):
        out[pos:pos + len(seg)] += seg
        pos += len(seg) - xf
    return out[:int(dauer * SR)]


fahrt = schleife("bus_fahrt", SCHWARZ[0] + 0.1, 5.0)
fahrt *= np.clip((SCHWARZ[0] - np.arange(len(fahrt)) / SR) / 0.15, 0, 1)
put(bed, fahrt, 0.0, 0.55, -0.05)
wind = bp(rs.randn(int(SCHWARZ[0] * SR)), 300, 3000) * 0.012
put(bed, wind * (0.6 + 0.4 * np.sin(np.arange(len(wind)) / SR * 2.1) ** 2), 0.0, 1.0, 0.5)   # Fahrtwind (Fenster rechts)
# Unfall (Zeiten wie shots.py crash_zeiten / timeline.py)
A_ = E("v02")                                     # Gurt reißt nach Laras Satz
T_GURT, T_RISS, T_AUSSEN = A_ + 0.55, S("v04") - 0.15, E("v04") + 0.15
T_AUFPRALL, T_FALL = T_AUSSEN + 0.6, T_AUSSEN + 1.05
ts, tk, ta, tf = T_GURT, T_AUSSEN, T_AUFPRALL, T_FALL
put(fx, click(0.05, 1500, 8000, 60) * 1.2, T_GURT, 1.0, 0.0)                              # Gurt reißt
put(fx, wusch(0.35, 0.9), T_GURT + 0.02, 1, 0.3)
setze("rohr", T_GURT + 0.12, 0.7, 0.0, hall=0.05)                                         # Ladung verrutscht
for k, dt in enumerate((0.42, 0.55, 0.68, 0.8, 0.93, 1.05, 1.2, 1.35)):                    # Rohre springen auf der Fahrbahn
    setze("rohr", T_GURT + dt, 0.95 - 0.06 * k, (-0.5, 0.4, -0.2, 0.5, -0.6, 0.3, -0.4, 0.6)[k], hall=0.06) or \
        put(fx, thump(140, 0.3, 0.8), T_GURT + dt)
setze("crash", T_RISS, 1.0, 0.0, hall=0.03, ausrichten=True)                               # Rohr in die Frontscheibe
put(fx, thump(60, 0.5, 1.4), T_RISS, 1, 0.0)
setze("unfall", T_AUFPRALL, 1.0, 0.25, hall=0.05, ausrichten=True)                         # Reifen + Geländer
setze("crash", T_AUFPRALL + 0.05, 0.75, 0.35, hall=0.05, ausrichten=True)
setze("woosh", T_FALL, 1.0, 0.0, hall=0.0)
# Vorschau (Sekunde 0) mit Zeitlupe (zeitlupe.py): Schrammen in Echtzeit (Reifen, Metall schleift), ab 0,3 s bremst die
# Zeit ab (Abwärts-Wusch), Durchbruch durchs Geländer in Zeitlupe (Aufprall 2,5-fach gedehnt und tiefer, mit Hall), dann
# reißt die Zeit wieder an (Aufwärts-Wusch) und der Bus stürzt; weißer Blitz, Schnitt in die Vision. Lara schreit.
H_AUF, H_FALL = ZL.ausgabe(0.45), ZL.ausgabe(0.9)               # Ausgabezeiten von Aufprall und Kippen über die Kante
_u = probe("unfall", peak_db=-3.0)
if _u is not None:                                               # nur das Quietschen vor dem Aufprall, blendet mit der Zeitlupe aus
    _i = int(np.argmax(np.abs(_u[:int(3 * SR)])))
    _u = _u[:_i]
    _u *= np.clip((0.40 - (H_AUF - (len(_u) - np.arange(len(_u))) / SR)) / 0.12, 0, 1)
    put(fx, reverb(_u, "klasse", 0.05), H_AUF - len(_u) / SR, 0.6, 0.25)
_m = int(0.45 * SR)                                              # Metall schleift an der Leitplanke (Funken)
_r = np.random.RandomState(7)
_s = bp(_r.randn(_m), 1800, 6500) * (0.55 + 0.45 * np.abs(np.sin(2 * np.pi * 11 * np.arange(_m) / SR)))
put(fx, _s * np.clip((0.42 - np.arange(_m) / SR) / 0.12, 0, 1) * 0.10, 0.0, 1, 0.35)


def zeitlupe_ton(name, at, gain, pan, hall=0.25):
    """Aufnahme 2,5-fach gedehnt (wie 0,4-fache Zeitlupe, entsprechend tiefer), lautester Moment auf at."""
    w = probe(name, peak_db=-3.0)
    if w is None:
        return
    w = resample_poly(w, 5, 2)
    i = int(np.argmax(np.abs(w[:int(8 * SR)])))
    put(fx, reverb(w, "hall", hall), at - i / SR, gain, pan)


zeitlupe_ton("crash", H_AUF, 1.0, 0.3)
zeitlupe_ton("unfall", H_AUF + 0.04, 0.6, 0.2)
put(fx, thump(45, 1.4, 1.6), H_AUF, 1, 0.0)
put(fx, riser(0.3, 0.5)[::-1], 0.28, 1, 0.0)                    # Zeit bremst ab
put(fx, riser(0.3, 0.6), H_FALL - 0.3, 1, 0.0)                  # Zeit reißt wieder an
setze("woosh", H_FALL + 0.05, 1.0, 0.0, hall=0.0)
put(fx, wusch(1.0, 1.0), H_FALL + 0.1, 1, 0.0)
_v5, _sr5 = sf.read(os.path.join(HERE, "tts_cache", "trim", "v05.wav"), dtype="float32")
_v5 = resample_poly(_v5, SR, _sr5).astype(np.float64)
put(fx, reverb(_v5 * 10 ** ((-21.0 - rms_db(_v5)) / 20), "klasse", 0.05), 0.35, 1.0, -0.35)
put(fx, riser(0.6, 0.4), S("v03") - 0.85)
put(fx, wusch(1.4, 1.1), T_FALL + 0.1, 1, 0.0)                                            # Fall
# schwarz: nur Herzschlag, am Ende scharf einatmen (Finn wacht auf)
m_ = int(0.45 * SR)
einatmen = bp(rs.randn(m_), 400, 3500) * np.linspace(0, 1, m_) ** 1.5 * np.exp(-np.maximum(0, np.arange(m_) / SR - 0.35) * 30)
if not os.path.exists(os.path.join(SFX, "schrei_finn.wav")):    # sonst wacht Finn schreiend auf (unten)
    put(fx, einatmen * 0.5, SCHWARZ[1] - 0.25, 1, 0.0)
# im Bus vor der Schule: Motor im Stand, Gemurmel; Tür zischt zu, Bus fährt weg
leer = schleife("bus_leerlauf", T_AB + 3.0 - SCHWARZ[1], 2.0)
leer *= np.clip((np.arange(len(leer)) / SR) / 0.4, 0, 1)
put(bed, leer, SCHWARZ[1], 0.45, -0.1)
murmel = np.zeros(n)
for v in range(6):
    silben = np.clip(bp(rs.randn(n), 2.5, 7.0) * 9, 0, 1)
    murmel += bp(rs.randn(n), 250 + 60 * v, 1300 + 120 * v) * silben * (0.5 + 0.5 * rs.rand())
put(bed, reverb(murmel, "klasse", 0.3) * 0.005 * mask(SCHWARZ[1], T_ZU - 1.0, 0.6), 0, 1, 0.0)
m_ = int(0.9 * SR)
zisch = bp(rs.randn(m_), 1500, 7000) * env(m_, 0.02, 0.35) * 0.35
put(fx, zisch, T_ZU - 0.55, 1, -0.2)
setze("tuer_zu", T_ZU, 0.7, -0.2, hall=0.05, ausrichten=True)
weg = schleife("bus_fahrt", 6.0, 12.0)
weg *= np.clip((np.arange(len(weg)) / SR) / 0.5, 0, 1) * np.exp(-np.maximum(0, np.arange(len(weg)) / SR - 1.0) / 1.6)
put(bed, weg, T_AB, 0.7, -0.5)
# draußen: leiser Straßenhintergrund, nach dem Zeitsprung Martinshörner in der Ferne
strasse = bp(rs.randn(n), 80, 900) * 0.006 * mask(T_ZU, D + 1, 0.5)
put(bed, strasse, 0, 1, 0.2)
sir = schleife("sirene", D - ZS["t1"] + 1.0)
sir *= np.clip((np.arange(len(sir)) / SR) / 1.5, 0, 1)
put(bed, sir, ZS["t1"] - 0.6, 0.35, 0.4)
for nr, tb in BUZZ.items():                      # Regeln: Vibration + Ton
    setze("vibration", tb, 0.75, 0.0, hall=0.0) or put(fx, buzz(), tb, 0.8)
    put(fx, ping(), tb + 0.3, 0.55)

# ---------------------------------------------------------------- Musik: Spannungsfläche + Schläge
drone = pad([55.0, 82.4, 110.0], D + 0.6, 1.0)[:n]
lvl = 0.05 + 0.04 * mask(S("v03"), SCHWARZ[0], 0.5) + 0.05 * mask(S("w03"), D + 1, 0.6)
put(mus, drone * lvl * (1 - mask(SCHWARZ[0], SCHWARZ[1], 0.05)), 0)
high = pad([440.0, 466.2], D + 0.6, 1.0)[:n]
put(mus, bp(high, 300, 3000) * 0.018 * mask(S("w03"), D + 1, 0.8), 0)
put(mus, hit(1.1, 1.6), H_AUF)                                   # Vorschau: Aufprall (in der Zeitlupe)
put(mus, hit(0.8, 1.4), S("v03") - 0.25)                          # Schnitt in die Vision
put(mus, riser(1.2, 0.3), T_GURT - 0.5)
put(mus, hit(0.7, 1.2), T_GURT)
put(mus, hit(1.0, 1.0), T_RISS)
put(mus, hit(1.2, 1.2), T_AUFPRALL)
put(mus, hit(1.1, 2.5), SCHWARZ[0])                                # Schnitt ins Schwarz
put(mus, hit(0.8, 2.2), S("w03") + 0.05)                          # Déjà-vu: derselbe Satz
put(mus, hit(0.7, 2.2), T_AB + 0.2)                               # der Bus fährt ohne sie
put(mus, hit(0.9, 2.4), E("w11") + 0.05)                          # „von der Brücke gestürzt?“
put(mus, hit(0.8, 2.4), E("r2") + 0.03)
put(mus, hit(0.9, 2.4), E("r3") + 0.03)
heart(SCHWARZ[0] + 0.2, ENDK, 78, 124, pause=[(T_AB, ZS["t1"])])
put(mus, riser(1.4, 0.35), ENDK - 1.4)
put(mus, hit(1.1, 3.5), ENDK)


# ---------------------------------------------------------------- Mischen: Hintergrund mind. 12 dB unter der Stimme
def short_db(x, win=0.1):
    k = int(win * SR)
    p = np.convolve((x ** 2).mean(1) if x.ndim > 1 else x ** 2, np.ones(k) / k, mode="same")
    return 10 * np.log10(p + 1e-10)


# ---------------------------------------------------------------- Schreie (Rückmeldung: „bis jetzt nur die eine Dame, die Nein ruft“)
# Haken: der ganze Bus schreit, schon beim Schrammen, voll ab dem Aufprall, bis zum weißen Blitz. Vision: ab dem Rohr in der
# Scheibe über den Sturz bis zum Schwarz (harter Schnitt in die Stille); außen (04d) dumpf durch den Bus, innen (04e) nah.
# Finn wacht schreiend auf („Du hast geschrien“). Unter Stimmen (auch Laras Schrei im Haken) 6 dB zusätzlich leiser.
schrei = np.zeros((n, 2))
PEGEL = {}


POOL = sorted(f[:-4] for f in os.listdir(os.path.join(SFX, "schreie"))) if os.path.isdir(os.path.join(SFX, "schreie")) else []


def menge(a, b, db, seed, dichte=3.5, punkte=None, dumpf=None, vorlauf=0.0, auf=0.03, aus=0.015):
    """Schreiender Bus aus Einzelschreien (assets/sfx/schreie, nur vom Erkenner bestätigte Angstschreie): im Mittel
    `dichte` Stimmen gleichzeitig, Tonhöhe -3..+2 Halbtöne (andere Stimmen), Panorama und Pegel zufällig, Raumhall.
    punkte [(t, dB)]: Verlauf; dumpf (ta, tb): Tiefpass (außen); vorlauf: läuft bei a schon."""
    if not POOL:
        return
    r = np.random.RandomState(seed)
    buf = np.zeros((n, 2))
    tt = a - vorlauf
    while tt < b:
        w = probe(os.path.join("schreie", POOL[r.randint(len(POOL))]), peak_db=-1, fade=0.0)
        st = r.choice([-3, -2, -1, 0, 0, 1, 2])
        w = resample_poly(w, 100, int(round(100 * 2 ** (st / 12))))
        w = w / (np.sqrt((w ** 2).mean()) + 1e-9) * 10 ** ((db - r.uniform(0, 6)) / 20)
        put(buf, w, tt, 1.0, r.uniform(-0.8, 0.8))
        tt += len(w) / SR / dichte * r.uniform(0.5, 1.3)
    buf = np.stack([reverb(buf[:, 0], "klasse", 0.12), reverb(buf[:, 1], "klasse", 0.12)], 1)
    i0, i1 = int(a * SR), int(b * SR)
    hk = np.ones(i1 - i0)
    f1, f2 = int(auf * SR), int(aus * SR)
    hk[:f1] = np.linspace(0, 1, f1)
    hk[-f2:] = np.linspace(1, 0, f2)
    if punkte:
        hk *= 10 ** (np.interp(t[i0:i1], *zip(*punkte)) / 20)
    x = buf[i0:i1] * hk[:, None]
    if dumpf:
        m_ = (np.clip((t[i0:i1] - dumpf[0]) / 0.04, 0, 1) * np.clip((dumpf[1] - t[i0:i1]) / 0.04, 0, 1))[:, None]
        x = x * (1 - m_) + np.stack([bp(x[:, 0], None, 1200), bp(x[:, 1], None, 1200)], 1) * m_ * 2.0
    schrei[i0:i1] += x


HAKEN_E = S("v03") - 0.25                                                  # weißer Blitz = Schnitt in die Vision
menge(0.0, HAKEN_E + 0.02, -19, 1, vorlauf=1.0, punkte=[(0, -3), (0.25, 0), (2.4, 0)])
for _nm, _at, _pn in (("850492_00", 0.06, -0.25), ("395735_00", H_AUF + 0.03, 0.2), ("406088_00", H_FALL + 0.02, -0.1)):
    _w = probe(os.path.join("schreie", _nm), peak_db=-1, fade=0.0)  # einzelne Schreie ganz vorn (nah, kaum Hall)
    if _w is not None:
        _w = _w[:int((HAKEN_E + 0.02 - _at) * SR)].copy()
        _w[-int(0.015 * SR):] *= np.linspace(1, 0, int(0.015 * SR))
        put(schrei, reverb(_w / (np.sqrt((_w ** 2).mean()) + 1e-9) * 10 ** (-16 / 20), "klasse", 0.05), _at, 1.0, _pn)
TV = T_RISS + 0.06                                                         # Rohr in der Scheibe: alle schreien los
P_ = [(TV, -6), (TV + 0.12, 0), (TV + 0.9, -3), (T_AUFPRALL - 0.05, -3), (T_AUFPRALL + 0.12, 1), (T_FALL, 0), (SCHWARZ[0], 1)]
menge(TV, SCHWARZ[0], -23, 2, punkte=P_, dumpf=(T_AUSSEN, T_FALL), auf=0.06)
_nah = probe(os.path.join("schreie", "395735_00"), peak_db=-1, fade=0.0)  # innen: ein Mädchen direkt neben Finn
if _nah is not None:
    _nah = _nah[:int((SCHWARZ[0] - T_FALL - 0.05) * SR)].copy()
    _nah[-int(0.015 * SR):] *= np.linspace(1, 0, int(0.015 * SR))
    put(schrei, reverb(_nah / (np.sqrt((_nah ** 2).mean()) + 1e-9) * 10 ** (-23 / 20), "klasse", 0.06), T_FALL + 0.05, 1.0, 0.25)
_f = probe("schrei_finn", peak_db=-1, fade=0.0)
if _f is not None:                                                        # Finn wacht auf: +3 Halbtöne (jünger), 0,65 s
    _f = resample_poly(_f, 37, 44)
    _e = np.abs(_f)
    _i = max(0, int(np.argmax(_e > _e.max() * 0.1)) - int(0.02 * SR))
    _f = _f[_i:_i + int(0.65 * SR)].copy()
    _f *= np.clip((len(_f) - np.arange(len(_f))) / (0.14 * SR), 0, 1)
    _f = _f / (np.sqrt((_f ** 2).mean()) + 1e-9) * 10 ** (-19 / 20)
    put(schrei, reverb(_f, "klasse", 0.08), SCHWARZ[1] - 0.58, 1.0, 0.0)
# Schreie laufen NICHT durch die Absenkung unten (die drückt den ganzen Crash), sondern haben eine eigene, schnelle:
# 25 ms Vorlauf, während der Wörter mind. 15 dB unter der Stimme, in den Pausen zwischen den Wörtern wieder voll da.
# Im Haken schreit der ganze Bus mit Lara zusammen (keine Absenkung: „nicht nur die eine, die Nein ruft“).
from scipy.ndimage import maximum_filter1d  # noqa: E402


def huelle_db(x, win=0.03):
    k = int(win * SR)
    return 10 * np.log10(np.convolve(x ** 2, np.ones(k) / k, mode="same") + 1e-10)


seite = voice.mean(1).copy()                                              # Seitenkette: nur die Sprechzeilen
_la = int(0.025 * SR)
_vd = maximum_filter1d(huelle_db(seite), size=_la, origin=-(_la // 2))
_need = np.where(_vd > -45, np.minimum(0.0, (_vd - 15.0) - huelle_db(schrei.mean(1))), 0.0)
_z = _need[::64]
_g = np.zeros(len(_z))
cur = 0.0
for i, z in enumerate(_z):
    cur = z + (cur - z) * (math.exp(-64 / (0.008 * SR)) if z < cur else math.exp(-64 / (0.09 * SR)))
    _g[i] = cur
schrei *= (10 ** (np.repeat(_g, 64)[:n] / 20))[:, None]
for nm, (a, b) in dict(haken=(0.5, 2.6), scheibe=(9.7, 12.4), aussen=(T_AUSSEN, T_FALL), innen=(T_FALL, SCHWARZ[0]),
                       finn=(SCHWARZ[1] - 0.6, SCHWARZ[1])).items():
    i0, i1 = int(a * SR), int(b * SR)
    PEGEL[nm] = (round(rms_db(schrei[i0:i1]), 1), round(rms_db(fx[i0:i1]), 1), round(rms_db(voice[i0:i1]), 1))
print("Schreie / restliche Effekte / Stimme (dB RMS):", PEGEL)


back = bed + mus + fx
v_db = short_db(voice)
b_db = short_db(back)
active = v_db > -45
need = np.where(active, np.minimum(0.0, (v_db - 13.5) - b_db), 0.0)   # 1,5 dB Reserve über dem Ziel von 12 dB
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
if os.environ.get("STEMS"):                                               # nur zur Prüfung: Schreie gegen den Rest
    os.makedirs(BUILD, exist_ok=True)
    sf.write(os.path.join(BUILD, "stem_schrei.wav"), schrei.astype(np.float32), SR)
    sf.write(os.path.join(BUILD, "stem_rest.wav"), (back * gain[:, None] + voice * 0.95).astype(np.float32), SR)
mix = mix + schrei                                                         # eigene Absenkung (oben)
mix = np.tanh(mix * 1.1) / 1.1
mix = mix + voice * 0.95
peak = np.abs(mix).max()
if peak > 0.98:
    mix = mix / peak * 0.98
os.makedirs(BUILD, exist_ok=True)
sf.write(os.path.join(BUILD, "mix.wav"), mix.astype(np.float32), SR)
sf.write(os.path.join(BUILD, "voice.wav"), (voice * 0.95 * (0.98 / max(peak, 0.98))).astype(np.float32), SR)
print("Mischung fertig:", round(D, 2), "s")
