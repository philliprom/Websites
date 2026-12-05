"""Ton für DIE VORAHNUNG · Teil 2: Bahnübergang Kreuzbach.

Vision (Sekunde 0): Schranke knallt auf die Motorhaube, Läutewerk, Wolff hämmert auf die Hupe, Zugsignal von links,
Rückwärtsgang – RUMMS in den Transporter, der Zug bremst kreischend, Zeitlupe, weiß: Pfeifton, Herzschlag.
Schule: Vögel, ferner Verkehr, Handy-Vibration bei den Regeln. Zeitsprung (Wusch, Ticken). Im Auto: Fahrgeräusch,
Verkehrsfunk mit Rauschen, Motor im Leerlauf, der Transporter hupt, Läutewerk setzt ein, Handbremse (Ratsche, Reifen,
Ruck, Motor stirbt ab), Schrankenmotor, Zug 1 donnert vorbei (Horn, Druckwelle). Danach: Tür, Laras Schritte, draußen
das Läutewerk laut, Signalhorn von rechts, Zug 2 kommt näher bis zur Endkarte. Echte CC0-Aufnahmen (assets/sfx, Quellen
in QUELLEN.md), Rest synthetisch.

  <vx>/bin/python sound.py   (liest timeline.json, build/shots.json; schreibt build/mix.wav, build/voice.wav)
"""
import json
import math
import os

import numpy as np
import soundfile as sf
from scipy.ndimage import maximum_filter1d
from scipy.signal import butter, fftconvolve, resample_poly, sosfilt

from story import LINES

HERE = os.path.dirname(os.path.abspath(__file__))
BUILD = os.path.join(HERE, "build")
SR = 44100
TL = json.load(open(os.path.join(HERE, "timeline.json"), encoding="utf-8"))
SHOTS = json.load(open(os.path.join(BUILD, "shots.json"), encoding="utf-8"))
SHID = {s["id"]: s for s in SHOTS}
LN = {l["id"]: l for l in TL["lines"]}
EMO = {l["id"]: l["emo"] for l in LINES}
D = TL["total"]
n = int((D + 0.6) * SR)
t = np.arange(n) / SR
rs = np.random.RandomState(21)
EV = {e["kind"]: e["t"] for e in TL["events"] if "t" in e and e["kind"] not in ("buzz",)}
BUZZ = {e["regel"]: e["t"] for e in TL["events"] if e["kind"] == "buzz"}
ZS = [e for e in TL["events"] if e["kind"] == "zeitsprung"][0]
ENDK = EV["endkarte"]
WEISS = EV["aufprall_v"]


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
    return np.clip((t - t0) / max(fade, 1e-4), 0, 1) * np.clip((t1 - t) / max(fade, 1e-4), 0, 1)


def ir(rt60, size=1.0, bright=6000):
    m = int(rt60 * SR)
    k = np.arange(m) / SR
    y = rs.randn(m) * np.exp(-6.9 * k / rt60)
    y = bp(y, 200 / size, bright)
    y[:int(0.004 * SR)] *= np.linspace(0, 1, int(0.004 * SR))
    return y / np.sqrt((y ** 2).sum())


IR = {"auto": ir(0.22, 0.5, 7000), "klasse": ir(0.55, 0.9, 6000), "hall": ir(2.2, 2, 5000),
      "draussen": ir(2.4, 2.5, 3500), "weit": ir(3.5, 3.0, 2500)}


def reverb(x, kind, wet):
    y = fftconvolve(x, IR[kind])[:len(x)]
    return x * (1 - wet) + y * wet * 2.2


voice = np.zeros((n, 2))
bed = np.zeros((n, 2))     # Läutewerk, Motor, Umgebung (wird unter Stimmen abgesenkt)
fx = np.zeros((n, 2))      # Ereignisse
mus = np.zeros((n, 2))     # Musik
schrei = np.zeros((n, 2))  # Schreie: eigene, schnelle Absenkung (unter den Wörtern leise, in den Pausen voll)


def _pan_gain(pan):
    pan = np.clip(pan, -1, 1)
    return np.cos((pan + 1) * np.pi / 4) * 1.414, np.sin((pan + 1) * np.pi / 4) * 1.414


def put(buf, sig, at, gain=1.0, pan=0.0):
    """sig ab Sekunde at einmischen; pan: Zahl oder [(t, pan), …] (Zeiten absolut, dazwischen linear)."""
    i = int(round(at * SR))
    if i >= n or i + len(sig) <= 0:
        return
    s0 = max(0, -i)
    j = min(n, i + len(sig))
    seg = sig[s0:j - i] * gain
    if isinstance(pan, (list, tuple)):
        tt = (np.arange(max(0, i), j)) / SR
        p = np.interp(tt, [a for a, _ in pan], [b for _, b in pan])
        lg, rg = _pan_gain(p)
    else:
        lg, rg = _pan_gain(pan)
    buf[max(0, i):j, 0] += seg * lg
    buf[max(0, i):j, 1] += seg * rg


def summe(*sigs):
    """Signale verschiedener Länge addieren (kürzere werden aufgefüllt)."""
    m = max(len(x) for x in sigs)
    y = np.zeros(m)
    for x in sigs:
        y[:len(x)] += x
    return y


def lay(m, sig, at):
    """sig ab Sekunde at in ein Feld der Länge m legen."""
    y = np.zeros(m)
    i = int(at * SR)
    L = max(0, min(len(sig), m - i))
    y[i:i + L] = sig[:L]
    return y


def rms_db(x):
    return 20 * np.log10(np.sqrt((x ** 2).mean()) + 1e-9)


def kurve(sig, at, punkte):
    """Lautstärkeverlauf [(t, dB), …] (absolute Zeiten) auf ein Signal, das bei at beginnt."""
    tt = at + np.arange(len(sig)) / SR
    return sig * 10 ** (np.interp(tt, [a for a, _ in punkte], [b for _, b in punkte]) / 20)


S = lambda i: LN[i]["start"]  # noqa: E731
E = lambda i: LN[i]["end"]  # noqa: E731

# ---------------------------------------------------------------- Stimmen
PAN = {"emil": -0.3, "lara": 0.3, "wolff": -0.15, "finn": 0.0, "radio": 0.05}
for l in TL["lines"]:
    w, sr = sf.read(os.path.join(HERE, "tts_cache", "trim", f'{l["id"]}.wav'), dtype="float32")
    w = resample_poly(w, SR, sr).astype(np.float64)
    fi, fo = int(0.006 * SR), int(0.03 * SR)          # kurze Blenden: kein Knacken
    w[:fi] *= np.linspace(0, 1, fi)
    w[-fo:] *= np.linspace(1, 0, fo)
    e = EMO[l["id"]].lower()
    target = -20.5
    if "whisper" in e or "almost whispering" in e:
        target = -22.0
    if any(k in e for k in ("shout", "scream", "loud")):
        target = -19.0
    w = w * 10 ** ((target - rms_db(w)) / 20)
    lid = l["id"]
    if l["kind"] == "regel":    # Finn liest die Nachricht leise vor: nah, fast trocken
        w = reverb(w, "auto", 0.03)
        w *= 10 ** ((-19.3 - rms_db(w)) / 20)
        pan = 0.0
    elif l["kind"] == "radio":  # Verkehrsfunk aus dem Autoradio: schmal, leicht verzerrt, aus der Mitte vorn
        w = np.tanh(bp(w, 380, 3400, order=3) * 2.2) / 2.2
        w = reverb(w, "auto", 0.12)
        w *= 10 ** ((-22.0 - rms_db(w)) / 20)
        pan = 0.05
    elif lid.startswith("v") or ("w09" <= lid <= "w16"):   # im Auto
        w = reverb(w, "auto", 0.06)
        pan = PAN.get(l["who"], 0.0)
    else:                       # draußen (Schule, Bahnübergang)
        w = reverb(w, "draussen", 0.035)
        pan = PAN.get(l["who"], 0.0) * 0.6
    put(voice, w, l["start"], 1.0, pan)


# ---------------------------------------------------------------- synthetische Bausteine
def click(dur=0.03, lo=1000, hi=8000, decay=150):
    m = int(dur * SR)
    return bp(rs.randn(m), lo, hi) * np.exp(-np.arange(m) / SR * decay)


def thump(f=55, dur=0.35, g=1.0):
    m = int(dur * SR)
    k = np.arange(m) / SR
    return np.sin(2 * np.pi * f * k * (1 - 0.3 * k)) * np.exp(-k * 12) * g


def ping():
    m = int(0.8 * SR)
    k = np.arange(m) / SR
    return (np.sin(2 * np.pi * 1318 * k) * np.exp(-k * 6) + 0.6 * np.sin(2 * np.pi * 1976 * k) * np.exp(-k * 8)) * 0.3


def buzz():
    m = int(0.9 * SR)
    k = np.arange(m) / SR
    gate = bp(((k % 0.45) < 0.3).astype(float), None, 60)
    y = np.sign(np.sin(2 * np.pi * 165 * k)) * 0.5 + np.sin(2 * np.pi * 165 * k)
    return bp(y, 90, 2500) * gate * 0.5


def wusch(dur=0.5, g=1.0):
    m = int(dur * SR)
    k = np.arange(m) / SR
    return bp(rs.randn(m), 200, 3000) * (k / dur) ** 1.5 * np.exp(-np.maximum(0, k - dur * 0.8) * 30) * 0.4 * g


def hit(g=1.0, tail=2.5):
    m = int(tail * SR)
    k = np.arange(m) / SR
    y = np.sin(2 * np.pi * 42 * k * (1 - 0.15 * k)) * np.exp(-k * 2.2) * 1.2 + bp(rs.randn(m), 60, 2500) * np.exp(-k * 7) * 0.5
    return reverb(y, "hall", 0.4) * g


def riser(dur=1.2, g=0.5):
    m = int(dur * SR)
    k = np.arange(m) / SR
    return bp(rs.randn(m), 800, 9000) * (k / dur) ** 2.5 * g


def heart(t0, t1, bpm0=80, bpm1=120, g=1.0):
    tt = t0
    while tt < t1:
        bpm = bpm0 + (bpm1 - bpm0) * (tt - t0) / max(1e-3, t1 - t0)
        put(mus, thump(52, 0.3, 0.4 * g), tt)
        put(mus, thump(46, 0.3, 0.28 * g), tt + 0.17)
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


def step(heel=True):
    m = int(0.12 * SR)
    k = np.arange(m) / SR
    if heel:
        return (bp(rs.randn(m), 1500, 7000) * np.exp(-k * 90) * 0.5 + np.sin(2 * np.pi * 220 * k) * np.exp(-k * 60) * 0.3)
    return (bp(rs.randn(m), 80, 900) * np.exp(-k * 45) * 0.9 + bp(rs.randn(m), 2000, 6000) * np.exp(-k * 120) * 0.15)


def kies_schritt():
    """Schritt auf Schotter: körniges Knirschen."""
    m = int(0.16 * SR)
    k = np.arange(m) / SR
    korn = (rs.rand(m) < 0.06) * rs.randn(m)
    return bp(korn, 900, 7000) * np.exp(-k * 28) * 1.4 + bp(rs.randn(m), 100, 700) * np.exp(-k * 50) * 0.5


def steps(t0, t1, rate, gain, pan=0.0, art="asphalt", hall=("draussen", 0.12)):
    tt = t0
    while tt < t1:
        s = kies_schritt() if art == "kies" else step(art == "asphalt")
        p = pan(tt) if callable(pan) else pan
        put(fx, reverb(s * (0.85 + 0.3 * rs.rand()), *hall), tt, gain, p)
        tt += 1 / rate * (0.92 + 0.16 * rs.rand())


def motor(dauer, rpm, last=0.5):
    """Vierzylinder: Zündfrequenz aus der Drehzahl (rpm: [(s, U/min), …] relativ), Brummen + Ansaugrauschen."""
    m = int(dauer * SR)
    k = np.arange(m) / SR
    r = np.interp(k, [a for a, _ in rpm], [b for _, b in rpm])
    f = r / 60.0 * 2.0
    ph = 2 * np.pi * np.cumsum(f) / SR
    y = sum(np.sin(h * ph + 0.7 * h) / h ** 0.8 for h in range(1, 9))
    y *= 0.7 + 0.3 * np.sin(ph * 0.5)                 # Zylinder ungleich
    y = bp(y, 25, 700)
    y += bp(rs.randn(m), 150, 1500) * (0.15 + 0.35 * last) * (r / 3000.0)
    return y / (np.abs(y).max() + 1e-9)


def quietschen(dauer, g=1.0, f0=2300):
    """Zugbremse: mehrere schwankende Pfeiftöne über Rauschen, schwillt an."""
    m = int(dauer * SR)
    k = np.arange(m) / SR
    y = np.zeros(m)
    for j, (fm, a) in enumerate(((1.0, 1.0), (1.43, 0.6), (1.91, 0.45), (2.6, 0.25))):
        wob = np.cumsum(rs.randn(m)) / SR * 40 + 25 * np.sin(2 * np.pi * (3.1 + j) * k)
        ph = 2 * np.pi * np.cumsum(f0 * fm + wob) / SR
        am = 0.6 + 0.4 * np.clip(bp(rs.randn(m), None, 8) * 6, -1, 1)
        y += np.sin(ph) * a * am
    y += bp(rs.randn(m), 2000, 6000) * 0.35
    return y / (np.abs(y).max() + 1e-9) * g


def rumpeln(dauer, g=1.0, klack=0.0, rate=3.0):
    """Tiefes Rollen eines Zuges (+ Schienenstöße: Doppelklack je Drehgestell)."""
    m = int(dauer * SR)
    k = np.arange(m) / SR
    y = bp(rs.randn(m), 25, 220) * (0.7 + 0.3 * np.clip(bp(rs.randn(m), None, 2) * 8, -1, 1))
    if klack > 0:
        tt = 0.05
        while tt < dauer - 0.2:
            for dt in (0.0, 0.11):
                y += lay(m, summe(thump(70, 0.15, 1.0), click(0.04, 300, 3000, 90) * 0.8), tt + dt) * klack
            tt += 1.0 / rate * (0.9 + 0.2 * rs.rand())
    return y / (np.abs(y).max() + 1e-9) * g


def schienensingen(dauer, g=1.0):
    m = int(dauer * SR)
    k = np.arange(m) / SR
    y = bp(rs.randn(m), 3300, 3700, order=3) + 0.6 * bp(rs.randn(m), 5200, 5600, order=3)
    y *= 0.6 + 0.4 * np.sin(2 * np.pi * 0.7 * k) ** 2
    return y / (np.abs(y).max() + 1e-9) * g


def pfeifton(dauer, f=3400, g=1.0):
    m = int(dauer * SR)
    k = np.arange(m) / SR
    return (np.sin(2 * np.pi * f * k) + 0.2 * np.sin(2 * np.pi * f * 1.5 * k)) * np.exp(-k / (dauer * 0.45)) * g


def getriebe():
    """Rückwärtsgang krachend eingelegt: Zahnräder kratzen, dann Klack."""
    m = int(0.32 * SR)
    k = np.arange(m) / SR
    y = bp(rs.randn(m), 700, 3800) * (0.5 + 0.5 * np.sign(np.sin(2 * np.pi * 63 * k))) * env(m, 0.01, 0.12)
    y += lay(m, click(0.05, 400, 4000, 70) * 1.2, 0.2)
    return y * 0.6


def schrankenmotor(dauer):
    m = int(dauer * SR)
    k = np.arange(m) / SR
    y = (np.sin(2 * np.pi * 112 * k) + 0.5 * np.sin(2 * np.pi * 224 * k) + 0.25 * np.sign(np.sin(2 * np.pi * 560 * k)))
    y = bp(y, 80, 2500) * np.clip(k / 0.15, 0, 1) * np.clip((dauer - k) / 0.1, 0, 1)
    y += lay(m, summe(thump(90, 0.3, 1.2), click(0.05, 600, 5000, 60)), dauer - 0.06)   # Baum liegt auf
    return y * 0.4


def vogel():
    m = int(rs.uniform(0.08, 0.2) * SR)
    k = np.arange(m) / SR
    f = rs.uniform(3200, 5200) + rs.uniform(-1500, 1500) * k / k[-1] + 400 * np.sin(2 * np.pi * rs.uniform(18, 40) * k)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.sin(np.pi * k / k[-1]) ** 2


def rauschen_funk(dauer):
    m = int(dauer * SR)
    y = bp(rs.randn(m), 1800, 7500) * (0.7 + 0.3 * np.clip(bp(rs.randn(m), None, 6) * 5, -1, 1))
    return y / (np.abs(y).max() + 1e-9)


def jingle():
    """Verkehrsfunk-Kennung: drei helle Töne."""
    out = np.zeros(int(0.75 * SR))
    for j, f in enumerate((784.0, 1046.5, 1318.5)):
        m = int(0.35 * SR)
        k = np.arange(m) / SR
        y = (np.sin(2 * np.pi * f * k) + 0.3 * np.sin(4 * np.pi * f * k)) * np.exp(-k * 7)
        out += lay(len(out), y, 0.13 * j)
    return bp(out, 400, 3400) * 0.35


def zerren():
    """Lara zerrt am Schuh: Gummi quietscht kurz am Schienenkopf, Kies rutscht."""
    m = int(0.22 * SR)
    k = np.arange(m) / SR
    f = 900 + 500 * k / k[-1]
    q = np.sin(2 * np.pi * np.cumsum(f) / SR) * env(m, 0.02, 0.08) * 0.25
    return q + bp(rs.randn(m), 1500, 6000) * env(m, 0.01, 0.06) * 0.35


# ---------------------------------------------------------------- echte Aufnahmen (CC0, assets/sfx/QUELLEN.md)
SFX = os.path.join(HERE, "assets", "sfx")


def probe(name, start=None, dauer=None, peak_db=-3.0, fade=0.02):
    """Aufnahme laden (mono, SR); start="laut": lautestes Stück der Länge dauer. None, wenn die Datei fehlt."""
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


def setze(name, at, gain, pan=0.0, hall=("auto", 0.1), ausrichten=False, buf=None, dumpf=None, **kw):
    """Aufnahme einsetzen (ausrichten: lautester Moment genau auf at; dumpf: Tiefpass in Hz). False, wenn sie fehlt."""
    w = probe(name, **kw)
    if w is None:
        return False
    if ausrichten:
        at -= np.argmax(np.abs(w[:int(3 * SR)])) / SR
    if dumpf:
        w = bp(w, None, dumpf)
    if hall:
        w = reverb(w, *hall)
    put(fx if buf is None else buf, w, at, gain, pan)
    return True


def schleife(name, dauer, start=0.0, xf=0.5):
    w = probe(name, peak_db=-1, fade=0.0)
    if w is None:
        return np.zeros(int(dauer * SR))
    w = w[int(start * SR):]
    out, pos, x = np.zeros(int(dauer * SR) + len(w)), 0, int(xf * SR)
    seg = w.copy()
    seg[:x] *= np.linspace(0, 1, x)
    seg[-x:] *= np.linspace(1, 0, x)
    while pos < int(dauer * SR):
        out[pos:pos + len(seg)] += seg
        pos += len(seg) - x
    return out[:int(dauer * SR)]


def hupe(at, dauer, gain=1.0, pan=0.0, dumpf=None, buf=None):  # noqa: C901
    """Autohupe (Wolffs Kombi) beliebiger Länge aus dem langen Ton der Aufnahme."""
    w = probe("hupe_auto", start=0.1, dauer=0.34, peak_db=-2, fade=0.0)
    if w is None:
        return
    core = w[int(0.06 * SR):int(0.3 * SR)]
    reps = int(math.ceil(dauer / 0.2)) + 1
    xs = int(0.04 * SR)
    y = np.zeros((reps + 1) * len(core))
    for r in range(reps):
        seg = core.copy()
        seg[:xs] *= np.linspace(0, 1, xs)
        seg[-xs:] *= np.linspace(1, 0, xs)
        y[int(r * (len(core) - xs)):int(r * (len(core) - xs)) + len(seg)] += seg
    y = y[:int(dauer * SR)]
    y[:int(0.008 * SR)] *= np.linspace(0, 1, int(0.008 * SR))
    y[-int(0.03 * SR):] *= np.linspace(1, 0, int(0.03 * SR))
    if dumpf:
        y = bp(y, None, dumpf)
    put(fx if buf is None else buf, y, at, gain, pan)


# ================================================================ VISION (Sekunde 0 bis weiß)
T_SCHR, T_RUECK, T_RUMMS = EV["schranke_v"], EV["rueck_v"], EV["rumms_v"]
T_ZL = SHID["00e_zeitlupe"]["t0"]              # Zeitlupe außen (00e) bis weiß
T_INNEN = SHID["00b_hupe"]["t0"]                # ab hier im Auto
vis = np.zeros((n, 2))                          # alles aus der Vision endet hart beim Weiß
# Läutewerk: draußen laut, im Auto dumpf; in der Zeitlupe verlangsamt
gl = schleife("bahnglocke", WEISS + 0.2)
gl_innen = bp(gl, None, 2600) * 1.4
gl_mix = gl * mask(-1, T_INNEN, 0.05)[:len(gl)] * 0.75 + gl_innen * mask(T_INNEN, T_ZL, 0.05)[:len(gl)] * 0.5
put(vis, gl_mix, 0.0, 1.0, 0.15)
gl_zl = resample_poly(gl[int(T_ZL * SR):int((T_ZL + 0.3) * SR)], 5, 2)[:int((WEISS - T_ZL) * SR)]
put(vis, gl_zl * 0.45, T_ZL, 1.0, 0.1)
# Schranke knallt auf die Motorhaube (Sekunde 0,12) und federt zweimal nach
setze("rohr", T_SCHR, 0.9, 0.1, hall=("draussen", 0.06), ausrichten=True, buf=vis)
put(vis, thump(68, 0.45, 1.3) + bp(rs.randn(int(0.45 * SR)), 200, 4000) * env(int(0.45 * SR), 0.002, 0.05) * 0.7,
    T_SCHR, 1.0, 0.1)
for k, dt in enumerate((0.17, 0.33)):
    put(vis, summe(click(0.05, 900, 6000, 80) * (0.5 - 0.15 * k), thump(95, 0.15, 0.35 - 0.1 * k)), T_SCHR + dt, 1.0, 0.12)
# Wolff hämmert auf die Hupe: draußen (00a) dumpfer, innen (00b, Faustschläge wie shots.py) laut
for a, d in ((0.62, 0.32), (1.05, 0.2), (1.38, 0.22), (1.74, 0.18)):
    hupe(a, d, 0.55, -0.05, dumpf=3500, buf=vis)
for k in range(5):
    hupe(T_INNEN + 0.05 + 0.38 * k, 0.19, 0.75, -0.1, buf=vis)
# Zug von links: fernes Signal, dann langes Signal, Bremsen kreischen, Rollen schwillt an
setze("zug_horn", 0.15, 0.32, -0.75, hall=("weit", 0.35), dumpf=2500, start=0.4, dauer=2.8, fade=0.15, buf=vis)
setze("zug_horn", 5.3, 0.55, -0.7, hall=("weit", 0.25), dumpf=3200, start=6.4, dauer=3.6, fade=0.1, buf=vis)
_q = quietschen(WEISS - 3.6, 1.0)
put(vis, kurve(_q, 3.6, [(3.6, -40), (6.0, -22), (8.5, -14), (WEISS, -9)]), 3.6, 1.0, -0.6)
_r = rumpeln(WEISS - 2.0, 1.0, klack=0.35, rate=2.4)
put(vis, kurve(_r, 2.0, [(2.0, -40), (6.0, -24), (9.0, -12), (WEISS, -6)]), 2.0, 1.0, -0.55)
_b = probe("zug_berlin", start=0.0, dauer=8.0, peak_db=-3, fade=0.05)
if _b is not None:                                # echtes Heranrollen (Brückenrattern), endet hart bei weiß
    put(vis, kurve(_b, WEISS - 7.0, [(WEISS - 7.0, -30), (WEISS - 2.0, -14), (WEISS, -8)]), WEISS - 7.0, 1.0, -0.5)
# Rückwärtsgang, Motor heult auf, RUMMS in den Transporter
put(vis, getriebe(), T_RUECK - 0.05, 0.8, -0.1)
_m = motor(T_RUMMS - T_RUECK + 0.6, [(0, 900), (0.15, 2600), (T_RUMMS - T_RUECK, 3400), (T_RUMMS - T_RUECK + 0.6, 1500)],
           last=1.0)
put(vis, _m * env(len(_m), 0.08, 0.9) * 0.35, T_RUECK + 0.05, 1.0, -0.05)
setze("crash", T_RUMMS, 1.0, 0.0, hall=("auto", 0.1), ausrichten=True, buf=vis)
put(vis, thump(52, 0.6, 1.5), T_RUMMS, 1.0, 0.0)
# Zeitlupe: alles sackt ab (Wusch abwärts), das Signal tief und gedehnt
put(vis, riser(0.35, 0.55)[::-1], T_ZL - 0.05, 1.0, 0.0)
_h = probe("zug_horn", start=7.0, dauer=1.0, peak_db=-3, fade=0.05)
if _h is not None:
    _h = resample_poly(_h, 5, 2)[:int((WEISS - T_ZL) * SR)]
    put(vis, reverb(_h, "hall", 0.3) * 0.8, T_ZL, 1.0, -0.3)
# Schreie im Auto: Lara beim Knall der Schranke, zwischen Wolffs Rufen, beim Rumms; Emil beim Rumms und am Ende;
# Laras Schrei geht nach ihrem Satz in den Lärm über – alles endet hart beim Weiß
def schrei_ein(name, at, db, pan, ende=None, halbton=0.0, ab=0.0, raum=("auto", 0.06)):
    w = probe(name if name.startswith("schrei_") else os.path.join("schreie", name), peak_db=-1, fade=0.0)
    if w is None:
        return
    if halbton:
        w = resample_poly(w, 100, int(round(100 * 2 ** (halbton / 12))))
    w = w[int(ab * SR):]
    if ende is not None:
        w = w[:max(0, int((ende - at) * SR))]
    if len(w) < int(0.05 * SR):
        return
    w = w.copy()
    w[:int(0.008 * SR)] *= np.linspace(0, 1, int(0.008 * SR))
    w[-int(0.012 * SR):] *= np.linspace(1, 0, int(0.012 * SR))
    put(schrei, reverb(w / (np.sqrt((w ** 2).mean()) + 1e-9) * 10 ** (db / 20), *raum), at, 1.0, pan)


schrei_ein("261419_00", T_SCHR + 0.03, -17, 0.3, ende=WEISS)                    # Lara, als die Schranke knallt
schrei_ein("850492_12", 1.0, -22, 0.3, ende=T_INNEN + 1.4)                       # Lara schreit weiter
schrei_ein("850492_07", T_RUMMS + 0.03, -19, 0.3, ende=WEISS)                   # Rumms: Lara …
schrei_ein("schrei_finn", T_RUMMS + 0.05, -20, -0.3, ende=WEISS, halbton=1.0)   # … und Emil
schrei_ein("395735_00", E("v03") + 0.02, -20, 0.3, ende=WEISS)                  # Lara, bis zum Weiß
schrei_ein("schrei_finn", E("v03") - 0.9, -21, -0.3, ende=WEISS, halbton=2.0, ab=0.2)   # Emil
_k = np.clip((WEISS - t) / 0.005, 0, 1)                       # harter Schnitt beim Weiß
fx += vis * _k[:, None]
# Weiß: Aufprall-Anschlag, sofort Stille – nur ein Pfeifton, dann Herzschlag
_c = probe("crash", peak_db=-1, fade=0.0)
if _c is not None:
    _i = int(np.argmax(np.abs(_c[:int(3 * SR)])))
    _c = _c[max(0, _i - int(0.01 * SR)):_i + int(0.16 * SR)].copy()
    _c[-int(0.03 * SR):] *= np.linspace(1, 0, int(0.03 * SR))
    put(fx, _c, WEISS - 0.01, 1.0, -0.2)
put(fx, thump(40, 0.9, 1.6), WEISS, 1.0, 0.0)
put(fx, pfeifton(4.0, 3400, 0.05), WEISS + 0.05, 1.0, 0.0)

# ================================================================ SCHULE (Wirklichkeit, 8:05)
T_AUTO = ZS["t1"]                                  # Schnitt ins fahrende Auto
SCH = (WEISS + 0.3, ZS["t"])
umgebung = bp(rs.randn(n), 70, 700) * 0.006 + bp(rs.randn(n), 1500, 5000) * 0.0012   # ferner Verkehr, Blätter
put(bed, umgebung * mask(SCH[0], SCH[1] + 0.3, 0.8), 0, 1.0, 0.1)
tt = SCH[0] + 0.8
while tt < SCH[1] - 0.5:                           # Vögel in den Bäumen
    put(bed, reverb(vogel(), "draussen", 0.25) * rs.uniform(0.006, 0.016), tt, 1.0, rs.uniform(-0.8, 0.8))
    tt += rs.uniform(0.35, 2.2)
for _ in range(3):                                 # ein Auto fährt auf der Straße vorbei
    a = rs.uniform(SCH[0] + 3, SCH[1] - 4)
    m_ = int(3.0 * SR)
    k_ = np.arange(m_) / SR
    put(bed, bp(rs.randn(m_), 80, 1500) * np.sin(np.pi * k_ / 3.0) ** 2 * 0.012, a, 1.0, [(a, -0.7), (a + 3, 0.7)])
steps(E("w05") - 0.15, E("w05") + 1.35, 1.9, 0.12, 0.25, "asphalt")                     # Wolff geht zum Auto (07/08)
steps(SHID["10_auto"]["t0"] + 0.1, SHID["10_auto"]["t1"], 1.9, 0.05, -0.25, "asphalt")     # Wolff am Auto, weiter weg
steps(E("w08") - 0.05, ZS["t"] - 0.02, 1.9, 0.12, 0.05, "asphalt")                         # Lara kommt zurück
# Zeitsprung-Karte: Wusch, Uhr tickt zweimal
setze("woosh", ZS["t"], 0.8, 0.0, hall=None)
for k in range(2):
    put(fx, summe(click(0.03, 2500, 9000, 260) * 0.5, click(0.02, 800, 3000, 300) * 0.3), ZS["t"] + 0.45 + 0.5 * k, 1.0, 0.0)

# ================================================================ FAHRT (im Auto, 8:18 bis 8:21)
T_STOP = S("w11") + 1.3                            # fahrt.py: Auto steht hinter der Haltlinie
T_AN, T_HB = EV["anfahren"], EV["handbremse"]
T_HUPE, T_BLINK, T_SAB, T_ZUG1 = EV["hupe"], EV["blinken"], EV["schranke_ab"], EV["zug1"]
T_TUER = EV["tuer"]
fahrt = schleife("auto_innen", T_STOP - T_AUTO + 1.0)
fahrt = kurve(fahrt, T_AUTO - 0.15, [(T_AUTO - 0.15, -60), (T_AUTO + 0.1, 0), (T_STOP - 4.0, 0), (T_STOP - 0.3, -14),
                                       (T_STOP + 0.4, -60)])
put(bed, fahrt, T_AUTO - 0.15, 0.55, 0.0)
# Motor: Fahrt, Bremsen, Leerlauf, Anfahren, abgewürgt von der Handbremse
_dur = T_HB + 0.6 - T_AUTO
_rpm = [(0, 2200), (T_STOP - 4.0 - T_AUTO, 2100), (T_STOP - T_AUTO, 850), (T_AN - T_AUTO, 850), (T_AN + 0.4 - T_AUTO, 1800),
        (T_HB - T_AUTO, 1500), (T_HB + 0.35 - T_AUTO, 300), (_dur, 0)]
mot = motor(_dur, _rpm, last=0.3)
mot = kurve(mot, T_AUTO, [(T_AUTO - 0.1, -60), (T_AUTO + 0.15, -9), (T_STOP - 4.0, -9), (T_STOP, -12), (T_AN, -12),
                          (T_AN + 0.4, -7), (T_HB, -8), (T_HB + 0.4, -30), (T_HB + 0.55, -80)])
put(bed, mot, T_AUTO, 0.35, -0.05)
# Verkehrsfunk: Kennung, Rauschen unter der Ansage, Wolff macht das Radio aus
put(fx, jingle(), S("f01") - 0.78, 0.5, 0.05)
_fr = rauschen_funk(E("f01") - S("f01") + 1.4)
put(bed, kurve(_fr, S("f01") - 0.7, [(S("f01") - 0.7, -60), (S("f01") - 0.5, -36), (E("f01") + 0.4, -36),
                                      (E("f01") + 0.6, -80)]), S("f01") - 0.7, 1.0, 0.05)
put(fx, click(0.03, 1000, 6000, 200) * 0.5, E("f01") + 0.55, 1.0, -0.05)
# der Transporter hinten hupt (lang, dann kurz), dumpf durchs Heckfenster
setze("hupe_lang", T_HUPE, 0.55, 0.0, hall=("draussen", 0.12), dumpf=2600, start=0.0, dauer=1.35, fade=0.04)
setze("hupe_kurz", T_HUPE + 1.55, 0.5, 0.0, hall=("draussen", 0.12), dumpf=2600, start=1.38, dauer=0.55, fade=0.02)
# Läutewerk setzt ein (vorn, dumpf durchs Auto; offene Tür: lauter; draußen: voll)
T_DRAUSSEN = SHID["24_draussen"]["t0"]
gl2 = schleife("bahnglocke", ENDK - T_BLINK + 0.05)
gl2_d = bp(gl2, None, 2400) * 1.5
tt_ = T_BLINK + np.arange(len(gl2)) / SR
w_innen = np.interp(tt_, [T_BLINK, T_TUER, T_TUER + 0.4, T_DRAUSSEN - 0.05, T_DRAUSSEN], [0.38, 0.38, 0.55, 0.55, 0.0])
w_aussen = np.interp(tt_, [T_BLINK, T_TUER, T_TUER + 0.4, T_DRAUSSEN - 0.05, T_DRAUSSEN], [0.0, 0.0, 0.18, 0.18, 0.62])
gl2_mix = gl2_d * w_innen + gl2 * w_aussen
gl2_mix[:int(0.02 * SR)] *= np.linspace(0, 1, int(0.02 * SR))
gl2_mix[-int(0.01 * SR):] *= np.linspace(1, 0, int(0.01 * SR))
put(bed, gl2_mix, T_BLINK, 1.0, 0.1)
# Handbremse: Ratsche, Reifen quietschen kurz, Ruck; Schrankenmotor, Bäume legen sich vor der Haube ab
setze("handbremse2", T_HB - 0.25, 0.7, 0.15, hall=("auto", 0.05))
setze("handbremse", T_HB, 1.0, 0.12, hall=("auto", 0.05), ausrichten=True)
setze("reifen", T_HB + 0.05, 0.55, 0.0, hall=("draussen", 0.08), dumpf=5000)
put(fx, thump(48, 0.5, 1.2), T_HB + 0.08, 1.0, 0.0)
put(fx, schrankenmotor(2.6), T_SAB, 0.6, 0.1)
put(fx, bp(schrankenmotor(2.6), None, 1500), T_SAB + 0.9, 0.3, 0.2)
# Zug 1: Signal von links, Druckwelle, donnert vorbei (31 m/s), Rattern; danach nur noch das Läutewerk
P1 = [(T_ZUG1 - 3.0, -0.9), (T_ZUG1 - 0.3, -0.5), (T_ZUG1 + 0.4, 0.0), (T_ZUG1 + 2.6, 0.8)]
setze("zug_horn", T_ZUG1 - 2.3, 0.6, -0.7, hall=("weit", 0.18), dumpf=4500, start=6.4, dauer=2.9, fade=0.1)
_v = probe("zug_vorbei", peak_db=-1, fade=0.05)
if _v is not None:
    _v = kurve(_v, T_ZUG1 - 3.25, [(T_ZUG1 - 3.25, -12), (T_ZUG1 + 2.0, 0), (T_ZUG1 + 2.6, -4), (T_ZUG1 + 3.4, -40)])
    put(fx, _v[:int(6.8 * SR)], T_ZUG1 - 3.25, 0.95, P1)
_r1 = rumpeln(3.2, 1.0, klack=0.6, rate=4.5)
put(fx, kurve(_r1, T_ZUG1 - 0.1, [(T_ZUG1 - 0.1, -10), (T_ZUG1 + 2.4, -6), (T_ZUG1 + 3.1, -40)]), T_ZUG1 - 0.1, 0.9, P1)
put(fx, thump(36, 1.0, 1.6) + bp(rs.randn(int(1.0 * SR)), 40, 900) * env(int(1.0 * SR), 0.03, 0.3) * 0.8, T_ZUG1 - 0.05,
    1.0, -0.3)                                     # Druckwelle: das Auto wackelt
put(fx, wusch(0.6, 1.2), T_ZUG1 - 0.5, 1.0, -0.6)
# Tür, Laras Schritte (Asphalt, dann Schotter), unter der Schranke durch, Schuh steckt fest
setze("klinke", T_TUER - 0.15, 0.55, 0.35, hall=("auto", 0.08), ausrichten=True)
put(fx, click(0.06, 300, 3000, 40) * 0.6, T_TUER + 0.05, 1.0, 0.45)
lauf_pan = lambda x: float(np.interp(x, [EV["lauf"], EV["unter"]], [0.55, 0.15]))  # noqa: E731
steps(EV["lauf"], EV["unter"] - 0.2, 3.4, 0.16, lauf_pan, "asphalt")
put(fx, bp(rs.randn(int(0.35 * SR)), 900, 5000) * env(int(0.35 * SR), 0.05, 0.12) * 0.18, EV["unter"] - 0.2, 1.0, 0.1)
steps(EV["unter"] + 0.25, EV["stecken"] - 0.05, 3.0, 0.2, 0.1, "kies")
put(fx, summe(thump(110, 0.2, 0.6), click(0.05, 700, 5000, 90) * 0.7), EV["stecken"], 1.0, 0.1)
tt = EV["stecken"] + 0.6
while tt < ENDK - 1.5:                             # sie zerrt am Fuß
    put(fx, reverb(zerren(), "draussen", 0.15), tt, 0.35 if tt > T_DRAUSSEN else 0.18, 0.2)
    tt += 0.7
# draußen: Wind
put(bed, bp(rs.randn(n), 200, 1800) * 0.006 * mask(T_DRAUSSEN, ENDK, 0.1), 0, 1.0, -0.2)
# Zug 2 von rechts: Signalhorn fern, Rollen schwillt an, Schienen singen, Signal wieder, immer näher – Endkarte
T_H2 = EV["horn2"]
setze("zug_horn", T_H2 - 0.25, 0.42, 0.75, hall=("weit", 0.4), dumpf=2200, start=0.4, dauer=2.8, fade=0.15)
_dur2 = ENDK - T_H2
_r2 = rumpeln(_dur2, 1.0, klack=0.0)
put(fx, kurve(_r2, T_H2, [(T_H2, -40), (T_H2 + 4, -28), (ENDK - 2.0, -14), (ENDK, -6)]), T_H2, 1.0, 0.65)
_ss = schienensingen(_dur2, 1.0)
put(fx, kurve(_ss, T_H2, [(T_H2, -60), (T_H2 + 3, -40), (ENDK - 1.0, -22), (ENDK, -18)]), T_H2, 1.0, 0.5)
_n = probe("zug_nah", start=0.0, dauer=9.0, peak_db=-3, fade=0.05)
if _n is not None:                                 # echtes Heranrollen am Bahnübergang (Oldenburg)
    put(fx, kurve(_n, ENDK - 9.0, [(ENDK - 9.0, -24), (ENDK - 3.0, -10), (ENDK, -4)]), ENDK - 9.0, 1.0, 0.6)
setze("zug_horn", E("r8") - 0.3, 0.55, 0.7, hall=("weit", 0.3), dumpf=3200, start=6.4, dauer=3.0, fade=0.1)
setze("zug_horn", ENDK - 1.9, 0.85, 0.6, hall=("draussen", 0.2), dumpf=5000, start=0.45, dauer=1.95, fade=0.04)
# Laras Schrei, als sie sich zu Finn umdreht – hart abgeschnitten von der Endkarte
schrei_ein("406088_00", max(E("w19") + 0.08, ENDK - 1.25), -21, 0.25, ende=ENDK, raum=("draussen", 0.12))
for nr, tb in BUZZ.items():                        # Regeln: Vibration + Ton
    setze("vibration", tb, 0.75, 0.0, hall=None) or put(fx, buzz(), tb, 0.8)
    put(fx, ping(), tb + 0.3, 0.55)

# ================================================================ Musik: Spannungsfläche, Schläge, Herzschlag
drone = pad([55.0, 82.4, 110.0], D + 0.6, 1.0)[:n]
lvl = (0.05 * mask(WEISS + 1.5, ENDK, 1.5) + 0.03 * mask(S("w11"), ENDK, 1.0) + 0.04 * mask(T_DRAUSSEN, ENDK, 0.5)
       + 0.03 * mask(0.0, WEISS, 0.05))
put(mus, drone * lvl, 0)
high = pad([440.0, 466.2], D + 0.6, 1.0)[:n]
put(mus, bp(high, 300, 3000) * (0.012 * mask(S("w01"), ZS["t"], 0.8) + 0.02 * mask(T_H2, ENDK, 1.0)), 0)
for at, g, tail in ((T_SCHR, 1.0, 1.2), (T_RUMMS, 0.8, 1.0), (WEISS, 1.2, 2.5), (E("w01") + 0.05, 0.7, 2.2),
                    (E("r4") + 0.03, 0.8, 2.2), (E("w06") + 0.03, 0.6, 2.0), (ZS["t"] + 0.02, 0.8, 2.0),
                    (S("w11") + 0.05, 0.7, 2.0), (T_HB + 0.05, 0.9, 1.8), (T_ZUG1, 1.0, 2.5), (E("r7") + 0.03, 0.9, 2.4),
                    (EV["stecken"] + 0.02, 0.8, 2.2), (T_H2, 0.9, 2.4), (E("r8") + 0.03, 0.8, 2.2)):
    put(mus, hit(g, tail), at)
put(mus, riser(1.2, 0.3), T_HB - 1.2)
heart(WEISS + 0.35, S("w01") - 0.2, 118, 84, 1.0)
heart(T_HB + 0.4, S("r7"), 105, 96, 0.8)
heart(T_DRAUSSEN, ENDK - 0.05, 96, 150, 1.0)
put(mus, riser(1.4, 0.35), ENDK - 1.4)

# ---------------------------------------------------------------- Endkarte: harter Schnitt (Bild friert ein)
_cut = np.ones(n)
_i = int(ENDK * SR)
_cut[_i:] = 0.0
_cut[_i - int(0.006 * SR):_i] = np.linspace(1, 0, int(0.006 * SR))
fx *= _cut[:, None]
bed *= _cut[:, None]
mus *= _cut[:, None]
put(mus, hit(1.1, 3.5), ENDK)                       # unter der Endkarte: der Schlag und leise die Fläche
put(mus, drone * 0.05 * mask(ENDK, D + 1, 0.4), 0)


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
_la = int(0.03 * SR)
need = -maximum_filter1d(-need, size=_la, origin=-(_la // 2))          # 30 ms Vorlauf: Konsonanten frei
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


def huelle_db(x, win=0.03):
    k = int(win * SR)
    return 10 * np.log10(np.convolve(x ** 2, np.ones(k) / k, mode="same") + 1e-10)


_la = int(0.025 * SR)                              # Schreie: 25 ms Vorlauf, unter den Wörtern mind. 15 dB leiser
_vd = maximum_filter1d(huelle_db(voice.mean(1)), size=_la, origin=-(_la // 2))
_need = np.where(_vd > -45, np.minimum(0.0, (_vd - 15.0) - huelle_db(schrei.mean(1))), 0.0)
_z = _need[::64]
_g = np.zeros(len(_z))
cur = 0.0
for i, z in enumerate(_z):
    cur = z + (cur - z) * (math.exp(-64 / (0.008 * SR)) if z < cur else math.exp(-64 / (0.09 * SR)))
    _g[i] = cur
schrei *= (10 ** (np.repeat(_g, 64)[:n] / 20))[:, None]
mix = mix + schrei
if os.environ.get("STEMS"):
    os.makedirs(BUILD, exist_ok=True)
    for nm, b in (("bed", bed), ("fx", fx), ("mus", mus)):
        sf.write(os.path.join(BUILD, f"stem_{nm}.wav"), (b * gain[:, None]).astype(np.float32), SR)
    sf.write(os.path.join(BUILD, "stem_schrei.wav"), schrei.astype(np.float32), SR)
mix = np.tanh(mix * 1.1) / 1.1
mix = mix + voice * 0.95
peak = np.abs(mix).max()
if peak > 0.98:
    mix = mix / peak * 0.98
os.makedirs(BUILD, exist_ok=True)
sf.write(os.path.join(BUILD, "mix.wav"), mix.astype(np.float32), SR)
sf.write(os.path.join(BUILD, "voice.wav"), (voice * 0.95 * (0.98 / max(peak, 0.98))).astype(np.float32), SR)
for nm, (a, b) in dict(haken=(0.0, 3.5), vision=(3.5, WEISS), schule=(WEISS, ZS["t"]), auto=(T_AUTO, T_HB),
                       zug1=(T_ZUG1 - 1, T_ZUG1 + 2.5), draussen=(T_DRAUSSEN, ENDK)).items():
    i0, i1 = int(a * SR), int(b * SR)
    print(f"{nm:9} Stimme {rms_db(voice[i0:i1]):6.1f} dB  Rest {rms_db(back[i0:i1] * gain[i0:i1, None]):6.1f} dB"
          f"  Schreie {rms_db(schrei[i0:i1]):6.1f} dB")
print("Mischung fertig:", round(D, 2), "s")
