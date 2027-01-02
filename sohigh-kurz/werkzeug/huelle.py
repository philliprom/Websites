# huelle.py <wav> <a> <b>: Lautstärke (dB) und Anteil hoher Töne in 30-ms-Schritten, um Wortgrenzen zu sehen
import sys, numpy as np, soundfile as sf
w, sr = sf.read(sys.argv[1], dtype="float32"); w = w if w.ndim == 1 else w.mean(1)
a, b = float(sys.argv[2]), float(sys.argv[3]); n = int(.03 * sr)
for i in range(int(a * sr), min(len(w), int(b * sr)) - n, n):
    x = w[i:i + n]; r = 20 * np.log10(np.sqrt((x ** 2).mean()) + 1e-9); f = np.abs(np.fft.rfft(x * np.hanning(n))) ** 2; h = f[int(3500 * n / sr):].sum() / (f.sum() + 1e-12)
    print(f"{i / sr:5.2f} {r:6.1f} {'#' * max(0, int((r + 60) / 2)):30} {'s' * int(h * 20)}")
