"""sanft.py <nr:name:von:bis:datei>… : bewusst leichte Bearbeitung (kein Aufhellen, kein Entzischen, kaum Pegelausgleich).
Nur: Ausschnitt, Tiefen unter 60 Hz weg, sehr lange Pausen auf PAUSE Sekunden (Atem und Ausklang bleiben), ganz langsamer Pegelausgleich ±AGC dB, −15 LUFS, Spitze −1,5 dBTP."""
import os, re, subprocess, sys
import numpy as np, soundfile as sf
from scipy.ndimage import uniform_filter1d as mittel
from scipy.signal import butter, sosfiltfilt
S = os.environ["WERKZEUG"]; SR = 48000; E = os.environ.get; PAUSE = float(E("PAUSE", ".45")); AGC = float(E("AGC", "2")); RAUM = float(E("RAUM", "0")); ORDNER = E("ORDNER", f"{S}/neu/fertig"); os.makedirs(ORDNER, exist_ok=True); db = lambda v: 10 ** (v / 20)
def ff(*a): return subprocess.run(["ffmpeg", "-nostdin", "-hide_banner", "-y", *a], capture_output=True, text=True)
def lufs(p):
    r = ff("-i", p, "-af", "ebur128=peak=true", "-f", "null", "-").stderr; r = r[r.rindex("Summary"):]; return float(re.search(r"I:\s+(-?[\d.]+)", r)[1]), float(re.search(r"Peak:\s+(-?[\d.]+)", r)[1])
def pausen(x):
    e = np.sqrt(np.maximum(mittel(x ** 2, 1440, mode="constant"), 0))[::480]; still = e < .03 * np.percentile(e, 95); n = len(still); w = np.where(~still)[0]; a0, b0 = max(0, w[0] - 4), min(n, w[-1] + 22); T, i, los, weg = [], w[0], a0, 0.0
    while i < w[-1]:
        if not still[i]: i += 1; continue
        j = i
        while still[j]: j += 1
        if (j - i) / 100 > PAUSE + .03: h = PAUSE * 100; T.append((los, i + int(h * .6))); los = j - int(h * .4); weg += los / 100 - T[-1][1] / 100
        i = j
    T.append((los, b0)); f = int(.015 * SR); r = np.linspace(0, 1, f); y = x[T[0][0] * 480:T[0][1] * 480].copy()
    for u, v in T[1:]: s = x[u * 480:v * 480].copy(); y[-f:] = y[-f:] * np.sqrt(1 - r) + s[:f] * np.sqrt(r); y = np.r_[y, s[f:]]
    g = int(.012 * SR); y[:g] *= np.linspace(0, 1, g); y[-4 * g:] *= np.linspace(1, 0, 4 * g); return y, weg
for arg in sys.argv[1:]:
    nr, name, von, bis, datei = arg.split(":"); q = f"{ORDNER}/_{nr}.wav"; r = ff("-ss", von, "-to", bis, "-i", datei, "-ac", "1", "-af", f"aresample={SR}", "-c:a", "pcm_f32le", q); assert r.returncode == 0, r.stderr[-400:]
    x, _ = sf.read(q); x = sosfiltfilt(butter(2, 60, "highpass", fs=SR, output="sos"), x); x, weg = pausen(x)
    env = np.sqrt(np.maximum(mittel(x ** 2, int(1.2 * SR), mode="constant"), 0)); m = np.sqrt(np.mean(x[env > .2 * env.max()] ** 2)); g = np.clip(m / (env + 1e-6), db(-AGC), db(AGC)); x = x * mittel(g, int(.6 * SR), mode="nearest"); x *= .5 / np.abs(x).max()
    if RAUM:                                                                 # leises Raumrauschen (dunkel gefärbt), damit Pausen nicht digital still sind
        r = np.random.default_rng(7).normal(0, 1, len(x) + SR); F = np.fft.rfft(r); f = np.fft.rfftfreq(len(r), 1 / SR); F *= 1 / np.sqrt(np.maximum(f, 90) / 90) / (1 + (f / 7000) ** 4) * (f > 40); r = np.fft.irfft(F, len(r))[:len(x)]
        k = int(.02 * SR); r[:k] *= np.linspace(0, 1, k); r[-6 * k:] *= np.linspace(1, 0, 6 * k); x = x + r / r.std() * np.sqrt(np.mean(x[env > .2 * env.max()] ** 2)) * db(-RAUM)
    sf.write(q, x.astype(np.float32), SR, subtype="FLOAT"); aus = f"{ORDNER}/{nr}_{name}.wav"; plus = -15.0 - lufs(q)[0]
    for _ in range(6):
        ff("-i", q, "-af", f"volume={plus:.2f}dB,aresample=192000,alimiter=limit={db(-1.7):.4f}:attack=4:release=80:level=false,aresample={SR}", "-c:a", "pcm_s16le", aus); l, tp = lufs(aus)
        if abs(l + 15) < .08: break
        plus += -15.0 - l
    os.remove(q); d = len(x) / SR; print(f"{nr} {name}: {d:.2f} s, Pausen gekürzt um {weg:.2f} s, {l:.1f} LUFS, Spitze {tp:.1f} dBTP", flush=True)
