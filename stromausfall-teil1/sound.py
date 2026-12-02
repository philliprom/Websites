"""Ton für DER STROMAUSFALL · Teil 1: Gewitter (Regen an den Fenstern, Wind, Donner zu jedem Blitz), der Strom fällt
aus (Röhren verstummen), Gemurmel der Klasse, Kramers Schritte, Tür zu, Schlüssel dreht sich zweimal, Vibrationen,
Nackenknacken, alle Handys gehen aus, im Dunkeln kippt ein Stuhl, Licht flackert zurück, Klopfen und Rütteln an der Tür,
Kramer und Mo hinter der Tür dumpf. Spannungsmusik, Herzschlag. Alles synthetisch.

  <vx>/bin/python sound.py   (liest timeline.json, build/shots.json; schreibt build/mix.wav)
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
T_KOPF = E("a15") + 0.1                         # der auf Jonas' Platz hebt den Kopf
_SW = [e for e in TL["events"] if e["kind"] == "schwarz"][0]
T_SCHWARZ = (_SW["t"], _SW["t1"])               # alle Handys aus (timeline.py, wie assemble.py)
T_BLITZ = T_SCHWARZ[0] - 0.2                    # Blitz direkt davor

# ---------------------------------------------------------------- Stimmen
PAN = {"mo": -0.3, "sophie": -0.2, "kramer": 0.35, "leon": 0.0}
DRAUSSEN = {"a22", "a24", "a26"}               # hinter der geschlossenen Klassentür (vorn rechts)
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
    if any(k in e for k in ("shout", "scream", "loud", "calls out", "calls through")):
        target = -19.0
    w = w * 10 ** ((target - rms_db(w)) / 20)
    pan = PAN.get(l["who"], 0.0)
    if l["id"] in DRAUSSEN:      # durch die Tür: dumpf, etwas Flurhall, aber verständlich
        w = reverb(bp(w, 140, 2700), "flur", 0.14)
        w = reverb(w, "klasse", 0.06)
        w *= 10 ** ((-20.0 - rms_db(w)) / 20)
        pan = 0.38
    elif l["kind"] == "regel":   # Leon liest die Nachricht leise vor: nah, fast trocken, klar über dem Rest
        w = reverb(w, "klasse", 0.04)
        w *= 10 ** ((-19.3 - rms_db(w)) / 20)
        pan = 0.0
    else:
        w = reverb(w, "klasse", 0.07)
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


# ---------------------------------------------------------------- Gewitter, Raum
schwarz = mask(T_SCHWARZ[0], T_SCHWARZ[1] + 0.3, 0.04)          # im Schwarz: alles fast weg, nur Regen ganz leise
hell = 1 - 0.75 * schwarz
tropfen = np.zeros(n)
idx = rs.randint(0, n, int(D * 160))
tropfen[idx] = rs.randn(len(idx)) * 3
regen = bp(rs.randn(n), 500, 9000) * 0.03 + bp(rs.randn(n), 90, 500) * 0.012 + bp(tropfen, 1500, 8000) * 0.035
wind = bp(rs.randn(n), 120, 900) * np.clip(bp(rs.randn(n), None, 0.4) * 40 + 0.5, 0.1, 1.6) * 0.012
r_echt = probe("regen", peak_db=-1, fade=0.0)
if r_echt is not None:   # echter Regen von drinnen, mit Überblendung auf Videolänge geschleift
    L_, xf = len(r_echt), int(1.0 * SR)
    ramp = np.linspace(0, 1, xf)
    seg = r_echt.copy()
    seg[:xf] *= ramp
    seg[-xf:] *= ramp[::-1]
    schleife, pos = np.zeros(n + L_), 0
    while pos < n:
        schleife[pos:pos + L_] += seg
        pos += L_ - xf
    schleife = schleife[:n]
    schleife *= np.sqrt((bp(regen, None, 5000) ** 2).mean()) * 1.1 / (np.sqrt((schleife ** 2).mean()) + 1e-12)
    put(bed, schleife * hell, 0, 1.0, -0.3)
    put(bed, np.roll(schleife, int(7.3 * SR)) * hell, 0, 0.5, 0.35)
else:
    put(bed, reverb(bp(regen, None, 5000), "klasse", 0.3) * hell, 0, 0.9, -0.45)    # Fensterseite links
    put(bed, bp(regen, None, 2500) * hell, 0, 0.35, 0.4)
put(bed, wind * hell, 0, 1.0, -0.3)
put(bed, bp(rs.randn(n), 60, 300) * 0.003 * hell, 0)                             # Raumton
# Gemurmel der Klasse nach dem Stromausfall – verstummt, als die Nachricht kommt
murmel = np.zeros(n)
for v in range(6):
    silben = np.clip(bp(rs.randn(n), 2.5, 7.0) * 9, 0, 1)
    murmel += bp(rs.randn(n), 250 + 60 * v, 1300 + 120 * v) * silben * (0.5 + 0.5 * rs.rand())
put(bed, reverb(murmel, "klasse", 0.4) * 0.006 * mask(0.0, BUZZ[1] + 0.3, 0.8), 0, 1, 0.1)
# Blitze: Donner (nah sofort, fern verzögert)
for tb, nah in BLITZE:
    kurz = abs(tb - T_BLITZ) < 0.05              # vor dem Schwarz: nur Knall, damit man im Dunkeln den Stuhl hört
    w_ = probe("donner_nah" if nah else "donner_fern", peak_db=-2, fade=0.05)
    if w_ is None:
        put(fx, donner(nah, 1.4 if kurz else (5.5 if nah else 4.5)), tb + (0.0 if nah else 0.7), 0.55 if nah else 0.4, -0.2)
        continue
    pk = np.argmax(np.abs(w_[:int(4 * SR)])) / SR if nah else 0.0        # Knall genau mit dem Blitz
    if kurz:
        w_ = w_[max(0, int((pk - 0.3) * SR)):int((pk + 1.4) * SR)].copy()
        w_[-int(0.4 * SR):] *= np.linspace(1, 0, int(0.4 * SR))
        pk = min(pk, 0.3)
    put(fx, reverb(w_, "draussen", 0.12), tb + 0.03 - pk + (0.0 if nah else 0.7), 0.5 if nah else 0.36, -0.2)
setze("strom_aus", 0.0, 0.45, 0.0, hall=0.2) or put(fx, strom_aus(), 0.0, 1.0, 0.0)

# ---------------------------------------------------------------- Ereignisse
for nr, tb in BUZZ.items():                      # Regeln: Vibration + Ton
    setze("vibration", tb, 0.75, 0.0, hall=0.0) or put(fx, buzz(), tb, 0.8)
    put(fx, ping(), tb + 0.3, 0.55)
# Kramer geht schon beim letzten Satz raus, Tür zu, Schlüssel zweimal (shots.py: te = E(a03) - 0.6)
te = E("a03") - 0.6
setze("schritte", te, 0.4, 0.4, hall=0.2, start="laut", dauer=1.1) or steps(te, te + 0.9, 2.3, True, 0.5, 0.4)
setze("tuer_zu", te + 1.08, 1.4, 0.4, hall=0.25, ausrichten=True) or put(fx, tuerknall(0.75), te + 1.08, 1, 0.4)
setze("schloss", te + 1.2, 1.5, 0.4, hall=0.12, start="laut", dauer=0.9) or put(fx, schloss(), te + 1.2, 1.25, 0.4)
# „Fünfundzwanzig“ – der auf Jonas' Platz; er hebt den Kopf (Nacken knackt), Blitz, alle Handys aus
put(fx, knacks(0.5), T_KOPF + 0.35, 1, 0.15)
put(fx, knacks(0.4), T_KOPF + 0.7, 1, 0.15)
put(fx, ausgehen(), T_SCHWARZ[0] - 0.02, 1.0)
setze("stuhl", T_SCHWARZ[0] + 0.25, 0.8, -0.3, hall=0.25) or put(fx, stuhl_kippt(), T_SCHWARZ[0] + 0.3, 0.9, -0.3)
put(fx, wusch(0.45, 0.7), T_SCHWARZ[0] + 0.75, 1, -0.1)
flackern(T_SCHWARZ[1])
# Es klopft: Kramer an der Tür; Mo rüttelt an der Klinke; zum Schluss verzweifelt
t16 = SH["klopfen"]["t0"]
setze("klopfen", t16 + 0.05, 1.6, 0.38, hall=0.15, start="laut", dauer=1.3) or klopfen(t16 + 0.1, 3, 0.22, 1.0)
setze("klinke", S("a24") + 0.3, 1.0, 0.38, start="laut", dauer=1.1) or ruetteln(S("a24") + 0.3, S("a24") + 1.4, 0.9)
setze("klopfen_wuetend", S("a24") + 1.5, 1.1, 0.38, dauer=1.0) or klopfen(S("a24") + 1.5, 2, 0.2, 0.7, faust=True)
setze("klinke", S("a26"), 1.1, 0.38, start="laut", dauer=1.1) or ruetteln(S("a26"), S("a26") + 1.2, 1.0)
setze("klopfen_wuetend", S("a26") + 1.25, 1.3, 0.38) or klopfen(S("a26") + 1.25, 4, 0.16, 0.8, faust=True)

# ---------------------------------------------------------------- Musik: Spannungsfläche + Schläge
drone = pad([55.0, 82.4, 110.0], D + 0.6, 1.0)[:n]
lvl = 0.06 + 0.03 * mask(BUZZ[2] - 1.0, D + 1, 0.8) + 0.04 * mask(BUZZ[5] - 1.0, D + 1, 0.6)
put(mus, drone * lvl * (1 - schwarz), 0)
high = pad([440.0, 466.2], D + 0.6, 1.0)[:n]
put(mus, bp(high, 300, 3000) * 0.018 * mask(S("a09") - 0.5, D + 1, 0.8) * (1 - schwarz), 0)
put(mus, hit(0.6, 2.0), E("a04") + 0.05)                          # abgeschlossen
put(mus, hit(0.8, 2.2), E("a09") + 0.03)                          # „Fünfundzwanzig. Ganz hinten.“
put(mus, riser(1.4, 0.35), T_BLITZ - 1.4)                         # er hebt den Kopf, starrt …
put(mus, hit(1.1, 1.3), T_BLITZ)                                  # … Blitz (dann sofort schwarz, Stille)
put(mus, hit(0.8, 2.2), S("a16") - 0.45)                          # Licht zurück: Mo ist weg
put(mus, hit(0.6, 2.0), E("a19") + 0.03)                          # „Vierundzwanzig. Ohne Mo.“
put(mus, hit(0.7, 2.2), E("r4") + 0.03)
put(mus, hit(0.8, 2.4), E("r5") + 0.03)                           # „Das ist nicht Mo.“
heart(E("a09") + 0.4, ENDK, 80, 128, pause=[(T_SCHWARZ[0] - 0.1, T_SCHWARZ[1] + 0.2)])
put(mus, riser(1.4, 0.35), ENDK - 1.4)
put(mus, hit(1.1, 3.5), ENDK)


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
