"""Eigener Acid-Techno-Beat für ALTE AKTEN · Fall 02 (158 BPM, a-Moll). Komplett synthetisch (numpy/scipy).

  vx/bin/python beat.py            -> build/beat.wav (48 kHz Stereo); Länge, Aussetzer und Sprechzeiten aus timeline.json
  vx/bin/python beat.py demo [s]   -> build/beat_demo.wav (ohne Zeitleiste, zum Anhören/Messen)

Keine Samples, keine fremde Musik. Bausteine wie im harten Techno: Kick auf jeder Viertel, Rumble (verhallte, gefilterte,
vom Kick weggedrückte Kick), 303-artige Acid-Linie (Sägezahn durch resonanten Tiefpass mit Hüllkurve, Akzent, Slide),
Clap auf 2 und 4, geschlossene Hats auf Sechzehnteln, offene Hats auf den Offbeats, Stabs, Einschläge, Riser.
Der Beat ist ab der ersten Sekunde voll da. Während der Sprecher redet, bleibt der Acid-Filter weiter zu (Platz für die
Stimme), in den Pausen geht er auf. Aussetzer vor dem Titelstempel und vor der Zahl „zwölftausend“.
"""
import math
import os
import sys

import numpy as np
import soundfile as sf
from scipy.signal import butter, fftconvolve, resample_poly, sosfilt

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

SR = 48000
BPM = 158.0
BEAT = 60.0 / BPM
S16 = BEAT / 4
TAKT = 4 * BEAT
RNG = np.random.default_rng(11)

ACID_SPRACHE = 10 ** (float(os.environ.get("ACID_SPRACHE_DB", -6.0)) / 20)   # Acid-Pegel, während gesprochen wird

# Acid-Muster (16 Schritte): (MIDI-Note, Akzent, Slide) oder None = Pause. a-Moll mit phrygischem b (B♭).
A1, B1b, C2, D2, E2, G2, A2, C3 = 33, 34, 36, 38, 40, 43, 45, 48
MUSTER = [
    [(A1, 1, 0), (A1, 0, 0), (A2, 0, 1), (A1, 0, 0), (C2, 0, 0), (A1, 1, 0), None, (A2, 0, 0),
     (G2, 0, 1), (A1, 0, 0), (D2, 1, 0), (A1, 0, 0), (E2, 0, 0), (A1, 0, 1), (A2, 1, 0), (C3, 0, 0)],
    [(A1, 1, 0), (A1, 0, 0), (A2, 0, 0), (A1, 0, 1), (B1b, 0, 0), (A1, 1, 0), (A1, 0, 0), (G2, 0, 1),
     (A2, 0, 0), None, (A1, 1, 0), (C2, 0, 0), (A1, 0, 0), (E2, 1, 1), (G2, 0, 0), (A2, 0, 0)],
    [(A1, 1, 0), None, (A1, 0, 0), (A2, 1, 1), (A1, 0, 0), (C2, 0, 0), (A1, 0, 0), (A2, 1, 0),
     (A1, 0, 1), (B1b, 0, 0), (A1, 1, 0), (A1, 0, 0), (G2, 0, 1), (A2, 0, 0), (A1, 1, 0), (E2, 0, 0)],
    [(A1, 1, 0), (A1, 0, 0), (C3, 0, 1), (A2, 0, 0), (A1, 1, 0), (A1, 0, 0), (D2, 0, 0), (E2, 0, 1),
     (A2, 1, 0), (A1, 0, 0), (A1, 0, 0), (G2, 1, 0), (A1, 0, 1), (A2, 0, 0), (C3, 1, 0), (A2, 0, 0)],
]
STAB = [57, 60, 64]          # a-Moll (A3 C4 E4)


def hz(m):
    return 440.0 * 2 ** ((m - 69) / 12)


def zeitachse(sek, sr=SR):
    return np.arange(int(sek * sr)) / sr


def hp(x, f, o=2, sr=SR):
    return sosfilt(butter(o, f, "highpass", fs=sr, output="sos"), x)


def lp(x, f, o=2, sr=SR):
    return sosfilt(butter(o, f, "lowpass", fs=sr, output="sos"), x)


def bp(x, lo, hi, o=2, sr=SR):
    return sosfilt(butter(o, [lo, hi], "bandpass", fs=sr, output="sos"), x)


def lege(spur, x, t, gain=1.0):
    i = int(round(t * SR))
    if i >= len(spur) or i + len(x) <= 0:
        return
    a = max(0, -i)
    n = min(len(x) - a, len(spur) - max(i, 0))
    spur[max(i, 0):max(i, 0) + n] += gain * x[a:a + n]


# ---------------------------------------------------------------- Klänge
def kick():
    """Harte Techno-Kick: Tonhöhe fällt schnell von 230 auf 48 Hz, Klick, leicht übersteuert."""
    t = zeitachse(0.32)
    f = 56 + 190 * np.exp(-t * 34)
    x = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 11)
    x += 0.5 * hp(RNG.standard_normal(len(t)), 2500) * np.exp(-t * 380)
    x = np.tanh(3.2 * x)                      # Übersteuerung: Obertöne bei 110–350 Hz, auf dem Handy hörbar
    return x * 0.92


def knack():
    """Mittenanteil der Kick für Handy-Lautsprecher (die unter ~400 Hz kaum etwas wiedergeben):
    stark übersteuerter Kick-Körper im Band 250–2500 Hz plus kurzer Klick, sehr kurz."""
    t = zeitachse(0.12)
    f = 56 + 190 * np.exp(-t * 34)
    body = np.sin(2 * np.pi * np.cumsum(f) / SR)
    x = bp(np.tanh(10 * body), 250, 2500) * np.exp(-t * 38)
    x += 0.8 * bp(RNG.standard_normal(len(t)), 1200, 5000) * np.exp(-t * 260)
    return x / (np.max(np.abs(x)) + 1e-9) * 0.6


def clap():
    t = zeitachse(0.5)
    n = RNG.standard_normal(len(t))
    hk = np.zeros(len(t))
    for d in (0.0, 0.009, 0.019, 0.027):
        hk += np.exp(-np.clip(t - d, 0, None) * 190) * (t >= d)
    hk += 0.5 * np.exp(-t * 16)
    return (bp(n, 1000, 6000) + 0.6 * bp(n, 700, 1800)) * hk * 0.75


def hat(offen=False):
    t = zeitachse(0.22 if offen else 0.05)
    x = hp(RNG.standard_normal(len(t)), 6500 if not offen else 5000, 4) * np.exp(-t * (20 if offen else 120))
    if offen:
        x += 0.3 * hp(np.sign(np.sin(2 * np.pi * 7100 * t) + np.sin(2 * np.pi * 5300 * t)), 6000) * np.exp(-t * 20)
    return x * (0.5 if offen else 0.4)


def einschlag(gross=True):
    """Tiefer Einschlag mit Rauschfahne (für Sekunde 0, Titel, Zahlen)."""
    t = zeitachse(2.4 if gross else 1.2)
    f = 32 + 90 * np.exp(-t * 9)
    x = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * (1.6 if gross else 3.5))
    x += 0.6 * lp(RNG.standard_normal(len(t)), 3000) * np.exp(-t * (5 if gross else 9))
    return np.tanh(1.8 * x) * 0.9


def crash():
    t = zeitachse(2.2)
    x = hp(RNG.standard_normal(len(t)), 4500, 2) * np.exp(-t * 2.2)
    x += 0.4 * bp(RNG.standard_normal(len(t)), 3000, 9000) * np.exp(-t * 4)
    return x * 0.35


def riser(sek):
    t = zeitachse(sek)
    p = t / sek
    n = RNG.standard_normal(len(t))
    out = np.zeros(len(t))
    k = int(0.05 * SR)
    for i in range(0, len(t), k):          # Rauschen, Bandpass wandert nach oben
        f = 400 + 7000 * p[i] ** 2
        out[i:i + k] = bp(n[i:i + k + 200], f * 0.7, min(f * 1.4, 20000))[:len(out[i:i + k])]
    return out * p ** 2 * 0.6


def stab(laenge=0.16):
    t = zeitachse(laenge)
    x = np.zeros(len(t))
    for m in STAB:
        for c in (-9, 0, 8):
            f = hz(m) * 2 ** (c / 1200)
            x += 2 * ((t * f + RNG.random()) % 1.0) - 1
    x = bp(x, 300, 2600) * np.exp(-t * 18)
    return np.tanh(x * 0.5) * 0.35


# ---------------------------------------------------------------- 303-Acid-Linie
def acid(schritte, n, basis_hz, env_hz, reso, sr=24000):
    """schritte: [(t_start, midi, akzent, slide)] je Sechzehntel. Sägezahn -> resonanter TPT-SVF-Tiefpass mit
    Hüllkurve (Grenzfrequenz basis_hz + env_hz·Hüllkurve, basis_hz kann ein Array je Sample sein)."""
    m = int(n / SR * sr) + 1
    f = np.zeros(m)
    amp = np.zeros(m)
    env = np.zeros(m)
    akz = np.zeros(m)
    d16 = int(S16 * sr)
    for k, (t0, note, a, s) in enumerate(schritte):
        i = int(t0 * sr)
        if i >= m:
            break
        j = min(m, i + d16)
        ziel = hz(note)
        vor = f[i - 1] if i > 0 and f[i - 1] > 0 else ziel
        lauf = np.arange(j - i)
        if k > 0 and schritte[k - 1][3]:                     # Slide vom vorigen Ton
            f[i:j] = ziel + (vor - ziel) * np.exp(-lauf / (0.035 * sr))
        else:
            f[i:j] = ziel
        gate = d16 if s else int(d16 * 0.62)
        g = np.zeros(j - i)
        g[:gate] = 1.0
        g[gate:] = np.exp(-np.arange(j - i - gate) / (0.004 * sr))
        amp[i:j] = g * (1.35 if a else 1.0)
        if not (k > 0 and schritte[k - 1][3]):               # neuer Anschlag: Hüllkurve neu (beim Slide nicht)
            env[i:j] = np.exp(-lauf / ((0.11 if a else 0.17) * sr))
            akz[i:j] = a
        else:
            env[i:j] = env[i - 1] * np.exp(-lauf / (0.17 * sr)) if i > 0 else 0
            akz[i:j] = akz[i - 1] if i > 0 else 0
    # Lücken (Pausen) füllen, damit die Phase sauber weiterläuft
    for i in range(1, m):
        if f[i] == 0:
            f[i] = f[i - 1]
    ph = np.cumsum(f) / sr
    saw = 2 * (ph % 1.0) - 1
    saw = np.tanh(1.6 * saw)
    b = np.interp(np.arange(m) / sr, np.arange(len(basis_hz)) / SR, basis_hz) if np.ndim(basis_hz) else basis_hz
    fc = np.clip(b + env_hz * env * (1 + 0.8 * akz), 60, sr * 0.45)
    g = np.tan(np.pi * fc / sr)
    k = 2.0 - 2.0 * reso
    a1 = 1.0 / (1.0 + g * (g + k))
    a2 = g * a1
    a3 = g * a2
    y = np.zeros(m)
    ic1 = ic2 = 0.0
    x = saw * amp
    for i in range(m):                                        # TPT-State-Variable-Filter (stabil bei hoher Resonanz)
        v3 = x[i] - ic2
        v1 = a1[i] * ic1 + a2[i] * v3
        v2 = ic2 + a2[i] * ic1 + a3[i] * v3
        ic1 = 2 * v1 - ic1
        ic2 = 2 * v2 - ic2
        y[i] = v2
    y = np.tanh(2.2 * y) * 0.55
    return resample_poly(y, SR, sr)[:n]


def nachhall_ir(laenge=1.6, abfall=4.0, seed=1):
    t = zeitachse(laenge)
    n = np.random.default_rng(seed).standard_normal(len(t)) * np.exp(-t * abfall)
    n = lp(n, 6000)
    n[:int(0.01 * SR)] = 0
    return n / np.sqrt(np.sum(n ** 2))


# ---------------------------------------------------------------- Arrangement
def render(dauer, sperren=(), sprache=None, einschlaege=(), riser_bis=(), stark_ab=None):
    """dauer s; sperren [(a, b)] ohne Trommeln; sprache Maske 0..1 je Sample (1 = Sprecher redet);
    einschlaege [Zeit]; riser_bis [Zeit] (Riser endet dort); stark_ab: ab hier Stabs und offener Filter."""
    n = int((dauer + 0.5) * SR)
    if sprache is None:
        sprache = np.zeros(n)
    sprache = np.pad(sprache, (0, max(0, n - len(sprache))))[:n]

    def frei(t):
        return not any(a <= t < b for a, b in sperren)

    spur = {k: np.zeros(n) for k in ("kick", "knack", "clap", "hat", "ohat", "stab", "fx")}
    K, KN, CL = kick(), knack(), clap()
    takte = int(math.ceil(dauer / TAKT))
    schritte = []
    for b in range(takte + 1):
        t0 = b * TAKT
        letzte4 = (b % 8 == 7)                  # alle 8 Takte: Wirbel/Fill auf der letzten Viertel
        for v in range(4):
            t = t0 + v * BEAT
            if t > dauer or not frei(t):
                continue
            if letzte4 and v == 3:              # Fill: Kick auf 16tel 0 und 2
                lege(spur["kick"], K, t, 0.9)
                lege(spur["kick"], K, t + 2 * S16, 0.7)
                lege(spur["knack"], KN, t, 0.9)
                lege(spur["knack"], KN, t + 2 * S16, 0.7)
            else:
                lege(spur["kick"], K, t)
                lege(spur["knack"], KN, t)
            if v in (1, 3):
                lege(spur["clap"], CL, t)
        for s in range(16):
            t = t0 + s * S16
            if t > dauer or not frei(t):
                continue
            vel = (0.55, 0.3, 1.0, 0.35)[s % 4]
            lege(spur["hat"], hat(), t, vel)
            if s % 4 == 2:
                lege(spur["ohat"], hat(offen=True), t, 0.8)
            if letzte4 and s >= 12:             # Snare-/Clap-Wirbel
                lege(spur["clap"], CL, t, 0.25 + 0.15 * (s - 12))
        muster = MUSTER[(b // 2) % len(MUSTER)] if b % 2 == 0 else MUSTER[((b // 2) + 1) % len(MUSTER)]
        for s, st in enumerate(muster):
            t = t0 + s * S16
            if st is not None and t < dauer + 0.2:
                schritte.append((t, st[0], st[1], st[2]))
        if stark_ab is not None and t0 >= stark_ab:
            for s in (0, 3, 6, 10, 14):        # Stab-Rhythmus (3-3-4-4-2)
                t = t0 + s * S16
                if frei(t):
                    lege(spur["stab"], stab(), t, 1.0 if s == 0 else 0.7)

    # Acid: Filter während der Sprache weiter zu, in Pausen und Aussetzern offen
    t = np.arange(n) / SR
    offen = 1 - np.clip(sprache, 0, 1)
    if stark_ab is not None:
        offen = np.clip(offen + 0.25 * (t >= stark_ab), 0, 1)
    welle = 0.5 + 0.5 * np.sin(2 * np.pi * t / (8 * TAKT))             # langsames Auf und Zu über 8 Takte
    basis = 430 + 650 * offen + 300 * welle         # Resonanz im Bereich, den Handys wiedergeben (über ~400 Hz)
    acid_spur = acid(schritte, n, basis, 1900 + 900 * offen.mean(), 0.86)

    for a in einschlaege:
        lege(spur["fx"], einschlag(True), a, 1.0)
        lege(spur["fx"], crash(), a, 0.9)
    for e in riser_bis:
        lege(spur["fx"], riser(1.8), e - 1.8, 0.8)

    # Rumble: Kick verhallt, tiefpass, übersteuert, vom Kick weggedrückt (Sidechain)
    ir = nachhall_ir(1.4, 3.2, seed=3)
    rumble = fftconvolve(spur["kick"], ir)[:n]
    rumble = lp(lp(rumble, 150), 150)
    rumble = np.tanh(3.0 * rumble / (np.max(np.abs(rumble)) + 1e-9)) * 0.5
    side = np.ones(n)
    for b in range(takte + 1):
        for v in range(4):
            tk = b * TAKT + v * BEAT
            i = int(tk * SR)
            if i < n and frei(tk):
                lauf = np.arange(min(int(BEAT * SR), n - i)) / SR
                side[i:i + len(lauf)] = np.minimum(side[i:i + len(lauf)], 1 - np.exp(-lauf / 0.07))
    rumble *= side
    acid_spur *= 0.55 + 0.45 * side                       # Pumpen
    acid_spur *= ACID_SPRACHE ** np.clip(sprache, 0, 1)   # Melodie unter der Sprache leiser, Trommeln bleiben

    # Bus
    ir_l, ir_r = nachhall_ir(1.2, 4.5, 5), nachhall_ir(1.2, 4.5, 6)
    send = spur["clap"] * 0.5 + spur["stab"] * 0.8 + acid_spur * 0.12
    hall_l = fftconvolve(send, ir_l)[:n] * 0.35
    hall_r = fftconvolve(send, ir_r)[:n] * 0.35
    d = int(0.75 * BEAT * SR)                              # punktiertes Achtel-Echo auf Acid und Stab
    echo = np.zeros(n)
    echo[d:] = (acid_spur[:-d] * 0.22 + spur["stab"][:-d] * 0.35)
    mono = (spur["kick"] * 0.95 + spur["knack"] * 0.55 + rumble * 0.2 + spur["clap"] * 0.75 + acid_spur * 1.0
            + spur["fx"] * 0.8)
    L = mono + spur["hat"] * 0.4 + spur["ohat"] * 0.5 + spur["stab"] * 0.5 + hall_l + echo
    R = mono + spur["hat"] * 0.44 + spur["ohat"] * 0.45 + spur["stab"] * 0.5 + hall_r + 0.6 * echo
    out = np.stack([L, R], 1)
    # Klang fürs Handy: Tiefbass unter 35 Hz weg, unter 100 Hz deutlich leiser (sonst bestimmt der Sub die Spitze
    # und alles Hörbare muss leiser sein), Druck 120–300 Hz und Biss 0,9–3,5 kHz lauter
    for c in range(2):
        x = hp(out[:, c], 35, 2)
        tief = lp(x, 100, 2)
        druck = bp(x, 120, 300, 2)
        biss = bp(x, 900, 3500, 2)
        out[:, c] = x - 0.75 * tief + 0.25 * druck + 0.45 * biss
    out = np.tanh(out * 1.3) / 1.3
    ausblenden = np.clip((dauer + 0.3 - t) / 1.5, 0, 1)
    out *= ausblenden[:, None]
    out /= np.max(np.abs(out)) + 1e-9
    out *= 10 ** (-1.0 / 20)
    return out[:int(dauer * SR)].astype(np.float32)


def main():
    if len(sys.argv) > 1 and sys.argv[1] == "demo":
        dauer = float(sys.argv[2]) if len(sys.argv) > 2 else 24.0
        out = render(dauer, einschlaege=[0.0], stark_ab=dauer / 2)
        sf.write(os.path.join(HERE, "build", "beat_demo.wav"), out, SR)
        print(f"Demo: {dauer:.1f} s")
        return
    import plan as P
    tl = P.timeline()
    ks = P.karten(tl)
    dauer = tl["dauer"]
    n = int((dauer + 0.5) * SR)
    sprache = np.zeros(n)
    for z in tl["zeilen"].values():
        sprache[int(max(0, z["start"] - 0.05) * SR):int((z["ende"] + 0.08) * SR)] = 1
    k = int(0.15 * SR)
    sprache = np.convolve(sprache, np.ones(k) / k, "same")
    titel = next(c for c in ks if c.get("layout") == "titel")
    t_titel = titel["stempel_t"] + P.SLAM
    zwoelf = next(c for c in ks if c["lid"] == "l22")
    t_zwoelf = zwoelf["zahl_t"]
    sperren = [(tl["zeilen"]["l04"]["einsatz"] - S16, t_titel),
               (tl["zeilen"]["l20"]["einsatz"] - S16, tl["zeilen"]["l21"]["einsatz"] - S16),
               (t_zwoelf - BEAT, t_zwoelf)]
    sperren = [(a, math.ceil(b / S16 - 1e-6) * S16) for a, b in sperren]
    out = render(dauer, sperren, sprache, einschlaege=[0.0, t_titel, t_zwoelf], riser_bis=[t_titel, t_zwoelf],
                 stark_ab=t_zwoelf)
    sf.write(os.path.join(HERE, "build", "beat.wav"), out, SR)
    print(f"Beat: {dauer:.1f} s, {BPM:.0f} BPM, Aussetzer {[(round(a, 2), round(b, 2)) for a, b in sperren]}")


if __name__ == "__main__":
    main()
