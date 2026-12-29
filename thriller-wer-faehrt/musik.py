"""Leise, treibende Musik für „Wer fährt?“, komplett selbst erzeugt (numpy/scipy; keine Samples, keine fremde Musik, keine Geräusche).

  vx/bin/python musik.py          -> build/musik.wav (Stereo, 48 kHz), Takt und Einsätze aus timeline.json
Ein Puls aus Sechzehnteln in d-Moll, dazu ein Doppelschlag wie Räder über Schienenstößen. Tempo und Startpunkt sind so gewählt, dass die
Bassdrum genau bei „In einer Minute kommt die Kurve“ einsetzt und die Musik genau bei „und da sitzt ein Mann im Hemd“ abreißt.
Der Pegel bleibt überall fast gleich (keine Einschläge, keine Becken); gemischt wird in mischen.py rund 10 dB unter der Stimme."""
import json
import math
import os

import numpy as np
import soundfile as sf
from scipy.signal import butter, fftconvolve, resample_poly, sosfilt, sosfiltfilt

HIER = os.path.dirname(os.path.abspath(__file__)); SR = 48000; RNG = np.random.default_rng(7)


def hz(m): return 440. * 2 ** ((m - 69) / 12)
def achse(s): return np.arange(int(s * SR)) / SR
def hp(x, f, o=2): return sosfilt(butter(o, f, "highpass", fs=SR, output="sos"), x)
def lp(x, f, o=2): return sosfilt(butter(o, f, "lowpass", fs=SR, output="sos"), x)
def bp(x, a, b, o=2): return sosfilt(butter(o, [a, b], "bandpass", fs=SR, output="sos"), x)


def lege(S, x, t, g=1.):
    i = int(round(t * SR)); a = max(0, -i); n = min(len(x) - a, len(S) - max(i, 0))
    if n > 0: S[max(i, 0):max(i, 0) + n] += g * x[a:a + n]


def linie(n, *P):
    """Verlauf aus (Zeit, Wert) mit weichen Übergängen, je Sample"""
    t = np.arange(n) / SR; return np.interp(t, [p[0] for p in P], [p[1] for p in P])


# ------------------------------------------------------------------ Klänge
def trommel():
    """weiche Bassdrum mit etwas Mitten, damit sie auf dem Handy zu ahnen ist"""
    t = achse(.26); f = 50 + 120 * np.exp(-t * 36); k = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 14); m = bp(np.tanh(5 * k), 220, 1400) * np.exp(-t * 34); return np.tanh(1.7 * k) * .8 + .42 * m


def raeder(hoch=0):
    """gedämpfter Schlag für den Doppelschlag „ta-tam“"""
    t = achse(.16); f = (118 + 30 * hoch) * (1 + .35 * np.exp(-t * 60)); x = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 30) + .5 * np.sin(2 * np.pi * np.cumsum(f * 2.32) / SR) * np.exp(-t * 46); return np.tanh(1.6 * x + .28 * bp(RNG.standard_normal(len(t)), 500, 1900) * np.exp(-t * 70)) * .7


def hut(): t = achse(.045); return hp(RNG.standard_normal(len(t)), 6500, 4) * np.exp(-t * 130) * .4
def tick(): t = achse(.05); return (np.sin(2 * np.pi * 1850 * t) + .6 * np.sin(2 * np.pi * 2790 * t)) * np.exp(-t * 150) * .5


def hall(s=1.4, ab=4.2, keim=1): t = achse(s); r = np.random.default_rng(keim).standard_normal(len(t)) * np.exp(-t * ab); r = lp(r, 4200); r[:int(.012 * SR)] = 0; return r / np.sqrt((r ** 2).sum())


def flaeche(noten, a, e, n, seite):
    """gedämpfte Streicherfläche: verstimmte Sägezähne mit langsamem Ein- und Ausschwingen"""
    t = achse(e - a + .9); x = np.zeros(len(t)); r = np.random.default_rng(int(a * 10) + seite + 5)
    for m in noten:
        for c in (-7, 0, 6): f = hz(m) * 2 ** ((c + seite * 2) / 1200) * (1 + .0016 * np.sin(2 * np.pi * (4.6 + .3 * r.random()) * t + r.random() * 6)); x += 2 * ((np.cumsum(f) / SR + r.random()) % 1.) - 1
    h = np.minimum(1, t / .45) * np.clip((e - a + .85 - t) / .85, 0, 1); S = np.zeros(n); lege(S, lp(lp(x, 900), 1500) * h / (3 * len(noten)), a); return S


def puls(S, n, grenz, gueter=.62, sr=24000):
    """Sägezahnpuls durch einen resonanten Tiefpass, dessen Grenze mit jedem Anschlag kurz aufgeht. S: [(Zeit, Dauer, Note, Stärke)]"""
    m = int(n / SR * sr) + 1; f, amp, env = np.full(m, hz(38)), np.zeros(m), np.zeros(m)
    for t0, d, note, g in S:
        i, j = int(t0 * sr), min(m, int((t0 + d) * sr))
        if i >= m or j <= i: continue
        l = np.arange(j - i) / sr; f[i:j] = hz(note); h = np.minimum(1, l / .003) * np.where(l < d * .60, 1., np.exp(-(l - d * .60) / .010)); amp[i:j] = g * h; env[i:j] = np.exp(-l / .075) * g
    ph = np.cumsum(f) / sr; x = np.tanh(1.3 * ((2 * (ph % 1) - 1) + .5 * (2 * ((ph * 1.006) % 1) - 1))) * amp; b = np.interp(np.arange(m) / sr, np.arange(n) / SR, grenz); fc = np.clip(b * (1 + 1.5 * env), 80, sr * .42); g = np.tan(np.pi * fc / sr); k = 2 - 2 * gueter; a1 = 1 / (1 + g * (g + k)); a2 = g * a1; a3 = g * a2; y = np.zeros(m); u = v = 0.
    x, a1, a2, a3 = x.tolist(), a1.tolist(), a2.tolist(), a3.tolist(); aus = [0.] * m
    for i in range(m): w = x[i] - v; p = a1[i] * u + a2[i] * w; q = v + a2[i] * u + a3[i] * w; u = 2 * p - u; v = 2 * q - v; aus[i] = q
    return resample_poly(np.tanh(1.3 * np.array(aus)), SR, sr)[:n]


# ------------------------------------------------------------------ Aufbau
def takt(ab, stopp):
    """Tempo zwischen 122 und 130, bei dem zwischen Einsatz und Abriss ganze Takte liegen; Rückgabe (Schlaglänge, Zeit eines Taktanfangs)"""
    d = stopp - ab; N = min(range(4, 60), key=lambda k: abs(k * 240 / d - 126)); return d / N / 4, ab


def main():
    J = json.load(open(HIER + "/timeline.json")); Z = J["zeilen"]; dauer = J["dauer"]; w = lambda z, k=0, e=False: Z[z]["woerter"][k][2 if e else 1]
    ab, tunnel, dreissig, tuer, stopp, jacke, schluss = w("l08") - .03, w("l15"), w("l18"), w("l21"), w("l26", 5) - .06, w("l29"), w("l31"); sch, t0 = takt(ab, stopp); s16 = sch / 4; n = int((dauer + .5) * SR); t = np.arange(n) / SR; print(f"{60 / sch:.1f} Schläge je Minute, Einsatz {ab:.2f} s, Abriss {stopp:.2f} s, Dauer {dauer:.2f} s")
    q0 = -int(math.ceil(t0 / s16 / 16)) * 16; T = lambda q: t0 + q * s16; Q = [q for q in range(q0, int((dauer - t0) / s16) + 1) if T(q) > -.01]; wieder = T(math.ceil((jacke - t0) / s16 / 8 - .01) * 8)
    an = lambda x: x < stopp - .01 or x >= wieder - .01
    # Akkorde (zwei Takte je Akkord): d-Moll, B, g-Moll, A; der Puls bleibt auf dem Grundton stehen und zieht sonst mit
    AK = [(38, (50, 57, 62, 65)), (38, (50, 57, 62, 65)), (34, (46, 53, 62, 65)), (33, (45, 52, 61, 64))]; ak = lambda q: AK[((q - q0) // 32) % 4] if T(q) < stopp else AK[0]
    M = (0, 0, 12, 0, 0, 12, 0, 0, 10, 0, 0, 12, 0, 3, 0, 12); G = (1, .55, .8, .55, .75, .85, .55, .7, .9, .55, .7, .85, .55, .75, .6, .8)
    P_ = [(T(q), s16, ak(q)[0] + M[(q - q0) % 16], G[(q - q0) % 16]) for q in Q if an(T(q))]
    grenz = linie(n, (0, 760), (ab - .1, 900), (ab, 1250), (tunnel - .3, 1600), (tunnel + .2, 600), (dreissig - .3, 800), (dreissig, 1350), (tuer - .2, 2200), (tuer + .3, 850), (stopp, 1300), (jacke, 420), (schluss, 820), (dauer, 1200)); pu = puls(P_, n, grenz) * linie(n, (0, 1), (stopp, 1), (stopp + .02, .55), (schluss, .85), (dauer, 1))
    k_, r_, h_, ti = (np.zeros(n) for _ in range(4)); K, H, C = trommel(), hut(), tick()
    for q in Q:
        x, s = T(q), (q - q0) % 16
        if not an(x): continue
        if s % 4 == 0 and (ab - .02 <= x < tuer or x >= schluss - .02): lege(k_, K, x)
        if s in (0, 6) and tuer <= x < stopp: lege(k_, K, x, .85)                                            # vor der Tür nur noch wie ein Herzschlag
        if s in (2, 3, 10, 11) and x < tuer: lege(r_, raeder(s % 2), x, .8 if s % 2 else .55)
        if ab <= x < tunnel or dreissig <= x < tuer: lege(h_, H * (.9 + .2 * RNG.random()), x, (.5, .3, .9, .35)[s % 4])
        if dreissig <= x < stopp and s % (4 if x < w("l25") else 2) == 0: lege(ti, C, x, .8)                 # die Uhr läuft ab
    # Flächen
    L, R = np.zeros(n), np.zeros(n); q = Q[0] - (Q[0] - q0) % 32
    while T(q) < min(stopp, dauer): a, e = max(0, T(q)), min(T(q + 32), stopp); L += flaeche(ak(q)[1], a, e, n, -1); R += flaeche(ak(q)[1], a, e, n, 1); q += 32
    fl = linie(n, (0, .55), (ab, .8), (tunnel, .9), (dreissig, .9), (tuer, 1.15), (stopp, 1.2), (stopp + .4, 1.), (dauer, 1.)); L *= fl; R *= fl
    st = flaeche((38, 45), stopp + .10, dauer, n, 0) * .75 + flaeche((74, 75), jacke, dauer, n, 0) * linie(n, (0, 0), (jacke, 0), (schluss, .30), (dauer, .34)); L += st; R += st       # danach nur ein tiefer Ton, ab „Dem mit dem Kaffee“ eine reibende Sekunde
    # steigender Ton in den letzten dreißig Sekunden (Musik, kein Geräusch)
    m = (t > dreissig) & (t < stopp); p = np.clip((t - dreissig) / (stopp - dreissig), 0, 1); f = hz(50) * 2 ** (p * 1.0); ph = np.cumsum(f) / SR; an_ = (np.sin(2 * np.pi * ph) + .4 * np.sin(4 * np.pi * ph) + .22 * np.sin(6 * np.pi * ph)) * m * np.clip((t - dreissig) / 3, 0, 1) * np.clip((stopp - t) / .03, 0, 1) * .20 * (.7 + .3 * p)
    # Pumpen: Puls und Flächen geben der Bassdrum kurz Platz
    pump = np.ones(n)
    for q in Q:
        x = T(q)
        if (q - q0) % 4 == 0 and an(x) and (ab - .02 <= x < tuer or x >= schluss - .02): i = max(0, int(x * SR)); l = np.arange(min(int(.2 * SR), n - i)) / SR; pump[i:i + len(l)] = np.minimum(pump[i:i + len(l)], 1 - .45 * np.exp(-l / .06))
    m_ = pu * .80 * pump + k_ * .62 + r_ * .42 + an_; send = pu * .16 + r_ * .5 + ti * .5 + k_ * .05; E = [fftconvolve(send, hall(1.3, 4.4, k))[:n] * .30 for k in (1, 2)]
    L, R = m_ + L * .85 * pump + E[0] + h_ * .34 + ti * .20, m_ + R * .85 * pump + E[1] + h_ * .38 + ti * .24; aus = []
    for x in (L, R): x = hp(x, 45); x = x - .62 * lp(x, 120) - .30 * bp(x, 95, 230) + 1.25 * bp(x, 380, 1500); aus.append(x - .25 * bp(x, 2200, 4200))                         # unter 230 Hz weniger (hört am Handy keiner), 380–1500 Hz mehr, 2,2–4,2 kHz Platz für die Stimme
    X = np.stack(aus, 1)
    # gleichmäßiger Pegel: langsamer Ausgleich je Abschnitt, der Abriss bleibt leise
    e = np.sqrt(np.maximum(sosfiltfilt(butter(1, .45, fs=SR / 480, output="sos"), (X[::480] ** 2).mean(1)), 1e-9)); te = np.arange(len(e)) * 480 / SR; ref = np.median(e[(te > 1) & (te < stopp - .5)]); g = np.clip(ref / e, .62, 1.6); g[(te > stopp - .3)] = np.clip(g[(te > stopp - .3)], None, 1.); X *= np.interp(t, te, g)[:, None]
    X *= (np.clip(t / .02, 0, 1) * np.clip((dauer - t) / .10, 0, 1))[:, None]; X = np.tanh(1.1 * X / np.percentile(np.abs(X), 99.9)) / 1.1; sf.write(HIER + "/build/musik.wav", (X[:int((dauer + .2) * SR)] * .5).astype(np.float32), SR, subtype="FLOAT")
    k = int(SR * 1.); z = [20 * math.log10(np.sqrt((X[i:i + k] ** 2).mean()) + 1e-6) for i in range(0, int(dauer * SR) - k + 1, k)]; print("Pegel je Sekunde:", " ".join(f"{v:.0f}" for v in z))


if __name__ == "__main__":
    main()
