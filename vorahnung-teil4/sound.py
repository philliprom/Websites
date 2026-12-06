"""Ton für DIE VORAHNUNG · Teil 3: Fahrdraht über dem Bahnübergang Kreuzbach.

Vision (Sekunde 0): Zug 2 bremst kreischend mit Funken durch den Übergang, Lichtbogen am Stromabnehmer brummt und knallt,
der Fahrdraht reißt (Peitschenknall), schlägt auf den Schrankenbaum: Überschlag, Zischen, Schreie, weiß.
Wirklichkeit: Signalhorn, Notbremsung, Rollen, Schritte; Zug donnert vorbei (Druckwelle). Danach Stille mit Läutewerk,
der beschädigte Draht brummt und knistert, reißt, schlägt auf den Baum (Lampen platzen) und auf Wolffs Motorhaube,
knistert weiter. Handy: Vibration bei den Regeln, am Ende klingelt es (UNBEKANNTE NUMMER) bis in die Endkarte.
Ereigniszeiten aus timeline.json und build/ton.json (render_shot.py liste). Echte CC0-Aufnahmen (assets/sfx, Quellen in
QUELLEN.md), Strom-Geräusche synthetisch.

  <vx>/bin/python sound.py   (liest timeline.json, build/shots.json, build/ton.json; schreibt build/mix.wav, build/voice.wav)
"""
import json
import math
import os

import numpy as np
import soundfile as sf
from scipy.signal import butter, fftconvolve, resample_poly, sosfilt

import mischung as MI
from story import LINES, ZWEIG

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
ENDK = EV["endkarte"]
WEISS = EV["weiss_v"]
TON = json.load(open(os.path.join(BUILD, "ton.json"), encoding="utf-8"))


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
akz = np.zeros((n, 2))     # Vision: Akzente (Riss-Knall, Aufschlag), nur unter Silben kurz abgesenkt (mischung.py)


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

def handy_stimme(w):
    """Stimme aus dem Handylautsprecher (Lautsprecher an): schmal, leicht verzerrt, kleiner Raum."""
    w = np.tanh(bp(w, 330, 3400, order=3) * 2.0) / 2.0
    return reverb(w, "auto", 0.06)


# ---------------------------------------------------------------- Stimmen
PAN = {"emil": -0.3, "lara": 0.3, "wolff": -0.15, "finn": 0.0, "radio": 0.05}
for l in TL["lines"]:
    _p = os.path.join(HERE, "tts_cache", "trim", f'{l["id"]}.wav')
    if not os.path.exists(_p):        # vorläufige Zeitleiste ohne fertige Stimmen: Ton trotzdem prüfen
        print("Stimme fehlt:", l["id"])
        continue
    w, sr = sf.read(_p, dtype="float32")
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
    if l["who"] == "ich":       # Teil 4 A: Finns eigene Stimme aus dem Handylautsprecher
        w = handy_stimme(w)
        w *= 10 ** ((-21.0 - rms_db(w)) / 20)
        pan = 0.0
    elif l["kind"] == "regel":  # Finn liest die Nachricht leise vor: nah, fast trocken
        w = reverb(w, "auto", 0.03)
        w *= 10 ** ((-19.3 - rms_db(w)) / 20)
        pan = 0.0
    elif l["kind"] == "radio":  # Verkehrsfunk aus dem Autoradio: schmal, leicht verzerrt, aus der Mitte vorn
        w = np.tanh(bp(w, 380, 3400, order=3) * 2.2) / 2.2
        w = reverb(w, "auto", 0.12)
        w *= 10 ** ((-22.0 - rms_db(w)) / 20)
        pan = 0.05
    elif l["who"] == "wolff":   # Wolff im Auto, Fahrerscheibe offen
        w = reverb(w, "auto", 0.05)
        pan = 0.35
    else:                       # draußen am Bahnübergang; Hall darf ausklingen (vorher am Zeilenende abgeschnitten)
        w = np.concatenate([w, np.zeros(int(0.45 * SR))])
        w = reverb(w, "draussen", float(os.environ.get("VIS_HALL", 0.04)) if l["start"] < WEISS else 0.035)   # Vision: etwas mehr Raum, verbindet die Rufe
        k = int(0.3 * SR)
        w[-k:] *= np.linspace(1, 0, k)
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


# ================================================================ Teil 3: Strom-Geräusche (synthetisch)
def brummen(dauer, f=100.0, g=1.0, knack=8.0, seed=None):
    """Hochspannung/Lichtbogen: rauer 100-Hz-Ton mit Obertönen, unruhig schwankend, Zischen und Knackser."""
    r = np.random.RandomState(seed) if seed is not None else rs
    m = int(dauer * SR)
    k = np.arange(m) / SR
    y = np.tanh(2.5 * (np.sin(2 * np.pi * f * k) + 0.6 * np.sin(2 * np.pi * 2 * f * k + 0.4)
                       + 0.35 * np.sin(2 * np.pi * 3 * f * k + 1.1)))
    wob = np.clip(0.75 + 6.0 * bp(r.randn(m), None, 9), 0.25, 1.4)          # unruhig, flackernd
    out = bp(y, 70, 5000) * wob * 0.6 + bp(r.randn(m), 2500, 10000) * 0.22 * wob
    for _ in range(int(dauer * knack)):
        i = r.randint(0, max(1, m - int(0.04 * SR)))
        c = click(0.03, 1500, 11000, 260) * (0.4 + r.rand())
        out[i:i + len(c)] += c[:m - i] * 1.6
    return out / (np.abs(out).max() + 1e-9) * g


def zapp(g=1.0, dauer=0.45):
    """Überschlag: harter Knall, kurz lautes Brummen, Zischen, Nachknistern."""
    m = int(dauer * SR)
    k = np.arange(m) / SR
    knall = bp(rs.randn(m), 250, 12000) * np.exp(-k * 38)
    br = brummen(dauer, 100.0, 1.0, 40.0) * np.exp(-k * 5.5)
    y = knall * 1.3 + br * 0.9 + thump(68, dauer, 0.9)[:m]
    return y / (np.abs(y).max() + 1e-9) * g


def peitsche(g=1.0):
    """Der Draht reißt: scharfer Peitschenknall, metallisches Nachsingen der Leitung."""
    m = int(1.2 * SR)
    k = np.arange(m) / SR
    crack = bp(rs.randn(m), 1200, 15000) * np.exp(-k * 80)
    sing = sum(np.sin(2 * np.pi * f * k * (1 - 0.04 * k)) * np.exp(-k * a)
               for f, a in ((1870, 4.0), (2630, 5.5), (3410, 7.0), (930, 3.0))) * 0.12
    y = crack + sing + thump(90, 1.2, 0.7)[:m]
    return y / (np.abs(y).max() + 1e-9) * g


def knistern(dauer, rate=30.0, g=1.0):
    """Funkensprühen: feine, dichte Knackser über leisem Zischen."""
    m = int(dauer * SR)
    out = bp(rs.randn(m), 3000, 10000) * 0.12
    for _ in range(int(dauer * rate)):
        i = rs.randint(0, max(1, m - 2000))
        c = click(0.012, 2000, 12000, 420) * rs.rand()
        out[i:i + len(c)] += c[:m - i]
    return out / (np.abs(out).max() + 1e-9) * g


def plopp(g=1.0):
    """Schrankenlampe platzt: kurzer Knall, Glas klirrt."""
    m = int(0.6 * SR)
    k = np.arange(m) / SR
    knall = bp(rs.randn(m), 500, 9000) * np.exp(-k * 55)
    glas = sum(np.sin(2 * np.pi * f * k + 6 * rs.rand()) * np.exp(-k * (18 + 25 * rs.rand()))
               for f in rs.uniform(3200, 7800, 8)) * 0.13 * (k > 0.012)
    y = knall + glas
    return y / (np.abs(y).max() + 1e-9) * g


def klingelton(dauer, g=1.0):
    """Handy klingelt: kurze helle Tonfolge (Marimba-artig), 1,0 s an, 0,6 s Pause."""
    m = int(dauer * SR)
    k = np.arange(m) / SR
    ph = k % 1.6
    noten = np.array([1318.5, 1568.0, 1975.5, 1568.0, 1318.5, 1975.5, 2349.3, 1975.5])
    idx = np.minimum((ph / 0.125).astype(int), len(noten) - 1)
    f = noten[idx]
    y = np.sin(2 * np.pi * np.cumsum(f) / SR) + 0.25 * np.sin(2 * np.pi * np.cumsum(3 * f) / SR)
    y *= np.exp(-(ph % 0.125) * 18) * (ph < 1.0)
    return bp(y, 400, 7000) * 0.5 * g


def rascheln(dauer=0.35, g=1.0):
    m = int(dauer * SR)
    return bp(rs.randn(m), 900, 6000) * env(m, 0.04, dauer * 0.35) * 0.4 * g


def sturz(g=1.0):
    """Körper fällt auf den Asphalt."""
    m = int(0.5 * SR)
    return (thump(58, 0.5, 1.2) + bp(rs.randn(m), 120, 2500) * env(m, 0.003, 0.07) * 0.8) * g


# ================================================================ Teil 4: weitere Bausteine
def kratzen(dauer, g=1.0):
    """Draht schabt über die Motorhaube: körniges Metallkratzen, wird schneller (lauter, heller)."""
    m = int(dauer * SR)
    k = np.arange(m) / SR
    korn = (rs.rand(m) < (0.02 + 0.08 * k / dauer)) * rs.randn(m)
    y = bp(korn, 1500, 9000) * 1.6 + bp(rs.randn(m), 2200, 4200) * 0.35 * (0.4 + k / dauer)
    y += sum(np.sin(2 * np.pi * f * k + 6 * rs.rand()) * 0.05 for f in (2870, 3620, 4410))
    return y / (np.abs(y).max() + 1e-9) * g * np.minimum(1.0, k / 0.03)


def tuten(n_=3, g=1.0):
    """Gespräch beendet: Besetztzeichen 425 Hz, 0,2 s an / 0,2 s aus (klingt aus dem Handylautsprecher)."""
    m = int(0.4 * n_ * SR)
    k = np.arange(m) / SR
    y = np.sin(2 * np.pi * 425 * k) * ((k % 0.4) < 0.2)
    y = bp(np.tanh(y * 1.8), 350, 3400)
    return y / (np.abs(y).max() + 1e-9) * g


def tasten(t0, t1, rate=7.0, g=1.0):
    """Tippen auf dem Display: leise, weiche Klicks."""
    tt = t0
    while tt < t1:
        put(fx, click(0.012, 1800, 7000, 520) * (0.5 + 0.5 * rs.rand()) * g, tt, 1.0, 0.0)
        tt += 1 / rate * (0.6 + 0.8 * rs.rand())


def trippeln(t0, t1, gain, pan):
    """Kleine Schritte, Füße zusammen: kurzes Schleifen der Sohlen statt Auftreten."""
    tt = t0
    while tt < t1:
        m = int(0.16 * SR)
        k = np.arange(m) / SR
        s = bp(rs.randn(m), 700, 5000) * np.sin(np.pi * np.minimum(1, k / 0.16)) * 0.35
        st = step(False)[:m]
        s[:len(st)] += st * 0.5
        put(fx, reverb(s * (0.8 + 0.4 * rs.rand()), "draussen", 0.1), tt, gain, pan)
        tt += 1 / 2.6 * (0.9 + 0.2 * rs.rand())


def vogel_ruf(g=1.0):
    m = int(0.35 * SR)
    k = np.arange(m) / SR
    f = 3200 + 900 * np.sin(2 * np.pi * 14 * k) + 600 * k / 0.35
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-((k - 0.15) / 0.09) ** 2) * 0.12 * g


# ================================================================ Zeiten
RUTSCH_V, RUTSCH, SCHRITTE, STROM_WEG = EV["rutsch_v"], EV["rutsch"], EV["schritte"], EV["strom_weg"]
ANRUF, TIPPEN, SENDEN, ZUGESTELLT = EV["anruf"], EV["tippen"], EV["senden"], EV["zugestellt"]
RAN, AUFGELEGT, WEG = EV.get("ran"), EV.get("aufgelegt"), EV.get("weg")
_auf = sorted(e["t"] for e in TON if e["art"] == "aufschlag")
LAND_V = next((a for a in _auf if a < WEISS), RUTSCH_V + 0.77)
LAND_R = next((a for a in _auf if a > WEISS), RUTSCH + 0.77)
TREFFER = next((e["t"] for e in TON if e["art"] == "bogen"), WEISS - 0.3)
LAUF_V = SHID["00c_lauf"]["t0"] + 0.05
KANTE_DT = 0.45                                  # rutscht 0,45 s über die Haube, dann fällt es

# ================================================================ VISION (Sekunde 0 bis weiß)
vis = np.zeros((n, 2))                           # alles aus der Vision endet hart beim Weiß
put(vis, schleife("bahnglocke", WEISS + 0.2) * 0.32, 0.0, 1.0, 0.3)
put(vis, brummen(LAND_V + 0.05, 100.0, 1.0, 10, seed=3) * 0.3, 0.0, 1.0, 0.35)     # Draht auf der Haube
put(vis, knistern(LAND_V, 30, 1.0) * 0.18, 0.0, 1.0, 0.35)
put(akz, kratzen(KANTE_DT + 0.05, 0.75), RUTSCH_V, 1.0, [(RUTSCH_V, 0.35), (RUTSCH_V + KANTE_DT, 0.15)])
put(vis, wusch(LAND_V - RUTSCH_V - KANTE_DT, 0.9), RUTSCH_V + KANTE_DT, 1.0, 0.1)
put(akz, zapp(1.0, 0.6), LAND_V, 1.0, 0.1)                                       # Aufschlag auf dem Asphalt
put(akz, thump(70, 0.5, 1.0), LAND_V, 1.0, 0.1)
_br = brummen(WEISS - LAND_V + 0.1, 100.0, 1.0, 30, seed=4)                     # Strom im Asphalt, kriecht heran
put(vis, kurve(_br, LAND_V, [(LAND_V, -9), (LAUF_V, -8), (WEISS, -4)]), LAND_V, 1.0,
    [(LAND_V, 0.1), (WEISS, 0.0)])
put(vis, kurve(knistern(WEISS - LAND_V + 0.1, 90, 1.0), LAND_V, [(LAND_V, -12), (WEISS, -6)]), LAND_V, 1.0, 0.0)
steps(LAUF_V, WEISS, 3.8, 0.3, 0.0, "asphalt")                                    # Finn rennt
put(vis, riser(TREFFER - LAUF_V, 0.45), LAUF_V)
put(akz, zapp(1.0, 0.35), TREFFER, 1.0, 0.0)                                      # Bogen springt hoch
put(vis, brummen(WEISS - TREFFER + 0.05, 100.0, 1.0, 60, seed=12) * 1.0, TREFFER, 1.0, 0.0)


def schrei_ein(name, at, db, pan, ende=None, halbton=0.0, ab=0.0, raum=("draussen", 0.08), buf=None):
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
    put(schrei if buf is None else buf, reverb(w / (np.sqrt((w ** 2).mean()) + 1e-9) * 10 ** (db / 20), *raum), at,
        1.0, pan)


schrei_ein("850492_12", LAND_V + 0.04, -21, 0.3, ende=S("v02") - 0.05)          # Lara beim Aufschlag
schrei_ein("schrei_finn", TREFFER - 0.04, -21, 0.0, ende=WEISS, halbton=1.0)     # Finn, als der Bogen hochspringt
_k = np.clip((WEISS - t) / 0.005, 0, 1)                       # harter Schnitt beim Weiß
fx += vis * _k[:, None]
akz *= _k[:, None]
# Weiß: Entladung, sofort Stille – nur ein Pfeifton
put(fx, zapp(1.0, 0.18), WEISS - 0.01, 1.0, 0.0)
put(fx, thump(40, 0.9, 1.6), WEISS, 1.0, 0.0)
put(fx, pfeifton(3.0, 3400, 0.05), WEISS + 0.05, 1.0, 0.0)

# ================================================================ WIRKLICHKEIT
put(bed, bp(rs.randn(n), 200, 1800) * 0.006 * mask(WEISS, ENDK, 0.3), 0, 1.0, -0.2)          # Wind
_gl = schleife("bahnglocke", STROM_WEG - WEISS + 0.1)
put(bed, kurve(_gl, WEISS, [(WEISS, -60), (WEISS + 1.2, -10), (STROM_WEG - 0.05, -10), (STROM_WEG, -60)]) * 0.45,
    WEISS, 1.0, 0.3)
# der Draht brummt und knistert: erst auf Haube und Baum, nach dem Rutschen am Boden (lauter, näher)
_h = brummen(LAND_R - WEISS + 0.1, 100.0, 1.0, 4, seed=6)
put(bed, kurve(_h, WEISS, [(WEISS, -60), (WEISS + 1.0, -30), (RUTSCH, -28), (LAND_R, -24)]), WEISS, 1.0, 0.35)
put(bed, knistern(LAND_R - WEISS, 16, 1.0) * 0.05, WEISS, 1.0, 0.3)
_rr = np.random.RandomState(9)
tt = WEISS + 1.5
while tt < RUTSCH - 0.4:                         # einzelne Überschläge auf der Haube
    put(fx, zapp(0.14 + 0.1 * _rr.rand(), 0.2), tt, 1.0, 0.35)
    tt += 1.2 + 2.0 * _rr.rand()
put(fx, kratzen(KANTE_DT + 0.05, 0.7), RUTSCH, 1.0, [(RUTSCH, 0.35), (RUTSCH + KANTE_DT, 0.15)])
put(fx, wusch(LAND_R - RUTSCH - KANTE_DT, 0.9), RUTSCH + KANTE_DT, 1.0, 0.1)
put(fx, zapp(1.0, 0.6), LAND_R, 1.0, 0.1)
put(fx, thump(70, 0.5, 1.0), LAND_R, 1.0, 0.1)
_g = brummen(STROM_WEG - LAND_R + 0.05, 100.0, 1.0, 22, seed=7)
put(fx, kurve(_g, LAND_R, [(LAND_R, -12), (SCHRITTE, -13), (STROM_WEG - 0.05, -14), (STROM_WEG, -70)]), LAND_R, 1.0,
    0.05)
put(fx, kurve(knistern(STROM_WEG - LAND_R + 0.05, 70, 1.0), LAND_R,
              [(LAND_R, -12), (STROM_WEG - 0.05, -15), (STROM_WEG, -70)]), LAND_R, 1.0, 0.0)
tt = LAND_R + 0.4
while tt < STROM_WEG - 0.3:                      # die Finger: kleine Überschläge am Boden
    put(fx, zapp(0.16 + 0.12 * _rr.rand(), 0.18), tt, 1.0, float(_rr.uniform(-0.3, 0.3)))
    tt += 0.35 + 0.7 * _rr.rand()
schrei_ein("850492_12", LAND_R + 0.04, -21, 0.3, ende=S("c02") - 0.05)          # Lara, genau wie in der Vision
# kleine Schritte: Emil links, Lara rechts, Finn selbst
for g_, p_ in ((0.3, 0.0), (0.18, -0.35), (0.18, 0.35)):
    trippeln(SCHRITTE + 0.05 + 0.13 * rs.rand(), STROM_WEG - 0.45, g_, p_)
# Strom weg: Maschine fährt herunter, Brummen, Knistern und Läutewerk brechen ab – Stille
setze("strom_aus", STROM_WEG - 0.05, 0.55, 0.1, hall=("draussen", 0.1))
put(fx, zapp(0.5, 0.25), STROM_WEG - 0.04, 1.0, 0.05)
_vr = np.random.RandomState(4)
for k in range(4):                               # nach einer Weile: Vögel
    put(bed, vogel_ruf(1.0), STROM_WEG + 2.2 + 0.9 * k + 0.4 * _vr.rand(), 1.0, float(_vr.uniform(-0.6, 0.6)))

# ================================================================ Handy
_kl_bis = (RAN if RAN is not None else WEG) or (ANRUF + 3.0)
_kl = klingelton(_kl_bis - ANRUF + 0.05, 1.0)
if "b01" in LN:   # B: Finn spricht, während es klingelt – Klingelton darunter leiser (sonst klingt „geh“ wie „gehe“)
    _tt = ANRUF + np.arange(len(_kl)) / SR
    _a, _e = LN["b01"]["start"] - 0.05, LN["b01"]["end"] + 0.05
    _kl = _kl * (1 - 0.7 * np.clip(np.minimum((_tt - _a + 0.1) / 0.1, (_e + 0.1 - _tt) / 0.1), 0, 1))
put(fx, _kl * 0.5, ANRUF, 1.0, 0.0)
_vb = probe("vibration", peak_db=-6, fade=0.01)
if _vb is not None:
    tt = ANRUF
    while tt < _kl_bis - 0.3:
        put(fx, _vb[:int(min(0.9, _kl_bis - tt) * SR)] * 0.5, tt, 1.0, 0.0)
        tt += 1.6
put(fx, click(0.03, 900, 6000, 160) * 0.8, _kl_bis, 1.0, 0.0)                 # Daumen auf dem Display
if AUFGELEGT is not None:                                                       # A: Gespräch bricht ab
    put(fx, reverb(tuten(3, 0.12), "auto", 0.05), AUFGELEGT, 1.0, 0.0)
for nr, tb in BUZZ.items():                                                     # B: Regel 12; beide: Regel 13
    setze("vibration", tb, 0.75, 0.0, hall=None) or put(fx, buzz(), tb, 0.8)
    put(fx, ping(), tb + 0.3, 0.55)
tasten(TIPPEN, SENDEN - 0.15, 7.0, 0.5)
setze("woosh", SENDEN, 0.35, 0.0, hall=None, start="laut", dauer=0.6) or put(fx, wusch(0.4, 1.0), SENDEN, 1.0)
put(fx, ping() * 0.8, ZUGESTELLT, 1.0, 0.0)

# ================================================================ Musik: Spannungsfläche, Schläge, Herzschlag
drone = pad([55.0, 82.4, 110.0], D + 0.6, 1.0)[:n]
lvl = (0.035 * mask(0.0, WEISS, 0.05) + 0.03 * mask(ANRUF, RUTSCH, 1.0) + 0.05 * mask(RUTSCH, STROM_WEG, 0.4)
       + 0.03 * mask(BUZZ.get(13, STROM_WEG + 3.0), ENDK, 1.0))
put(mus, drone * lvl, 0)
high = pad([440.0, 466.2], D + 0.6, 1.0)[:n]
put(mus, bp(high, 300, 3000) * (0.015 * mask(LAND_R, STROM_WEG, 0.3) + 0.018 * mask(BUZZ.get(13, ENDK), ENDK, 0.8)), 0)
for at, g, tail in ((LAND_V, 0.5, 1.2), (WEISS, 1.2, 2.5), (ANRUF, 0.6, 1.6), (LAND_R, 1.0, 2.2),
                    (STROM_WEG, 0.7, 2.6), (BUZZ.get(13, STROM_WEG + 3.0), 0.8, 2.2), (S("c07"), 0.7, 2.4),
                    (ZUGESTELLT, 1.0, 3.0)):
    put(mus, hit(g, tail), at)
heart(WEISS + 0.35, ANRUF + 2.5, 124, 104, 0.8)
heart(LAND_R + 0.6, STROM_WEG - 0.05, 118, 150, 1.0)
heart(BUZZ.get(13, STROM_WEG + 3.0) + 0.5, ZUGESTELLT - 0.1, 84, 112, 0.6)
put(mus, riser(1.6, 0.3), ZUGESTELLT - 1.6)

# ---------------------------------------------------------------- Endkarte: harter Schnitt, ein letzter Schlag
_cut = np.ones(n)
_i = int(ENDK * SR)
_cut[_i:] = 0.0
_cut[_i - int(0.006 * SR):_i] = np.linspace(1, 0, int(0.006 * SR))
fx *= _cut[:, None]
bed *= _cut[:, None]
mus *= _cut[:, None]
put(mus, hit(1.1, 3.5), ENDK)
put(mus, pad([110.0, 138.6, 164.8], D - ENDK + 0.5, 1.0) * 0.03 * np.linspace(1, 0, int((D - ENDK + 0.5) * SR)), ENDK)



# ---------------------------------------------------------------- Mischen (mischung.py): Hintergrund, Schreie, Akzente
_vz = [(l["start"], l["end"]) for l in TL["lines"] if l["start"] < WEISS]     # Zeilen der Vision
if os.environ.get("VORMISCH"):          # Spuren vor dem Mischen sichern: Mischwerte ohne Neuberechnung testen
    np.savez(os.environ["VORMISCH"], bed=bed.astype(np.float32), mus=mus.astype(np.float32), fx=fx.astype(np.float32),
             schrei=schrei.astype(np.float32), akz=akz.astype(np.float32), voice=voice.astype(np.float32), sr=SR,
             weiss=WEISS, zeilen=np.array(_vz))
M = MI.mischen(bed, mus, fx, schrei, akz, voice, SR, WEISS, _vz, stems=bool(os.environ.get("STEMS")))
if os.environ.get("STEMS"):
    os.makedirs(BUILD, exist_ok=True)
    for nm in ("bed", "fx", "mus", "schrei"):
        sf.write(os.path.join(BUILD, f"stem_{nm}.wav"), M[nm].astype(np.float32), SR)
mix, voice_mix = MI.endmix(M, voice)
os.makedirs(BUILD, exist_ok=True)
sf.write(os.path.join(BUILD, "mix.wav"), mix.astype(np.float32), SR)
sf.write(os.path.join(BUILD, "voice.wav"), voice_mix.astype(np.float32), SR)
for nm, (a, b) in dict(vision=(0.0, WEISS), anruf=(WEISS, RUTSCH), draht=(RUTSCH, STROM_WEG),
                       ende=(STROM_WEG, ENDK)).items():
    i0, i1 = int(a * SR), int(b * SR)
    print(f"{nm:9} Stimme {rms_db(voice[i0:i1]):6.1f} dB  Rest {rms_db(M['back'][i0:i1] + M['akz'][i0:i1]):6.1f} dB"
          f"  Schreie {rms_db(M['schrei'][i0:i1]):6.1f} dB")
print("Mischung fertig:", round(D, 2), "s")
