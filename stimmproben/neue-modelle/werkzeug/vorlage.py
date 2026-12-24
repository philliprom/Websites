"""vorlage.py <wav> <von> <bis> <ziel> [max. Pause]: schneidet eine Vorlage zu und kürzt lange Pausen (mit weichen Übergängen)."""
import sys, numpy as np, soundfile as sf
q, a, b, z = sys.argv[1], float(sys.argv[2]), float(sys.argv[3]), sys.argv[4]; P = float(sys.argv[5]) if len(sys.argv) > 5 else .4
x, sr = sf.read(q, dtype="float32"); x = x[int(a * sr):int(b * sr)]; n = sr // 100
e = np.sqrt(np.convolve(x ** 2, np.ones(3 * n) / (3 * n), "same"))[::n]; still = e < .035 * np.percentile(e, 95); T, i, los = [], 0, 0
while i < len(still):
    if still[i]:
        j = i
        while j < len(still) and still[j]: j += 1
        if (j - i) / 100 > P and i > 0 and j < len(still): h = int(P * 50); T.append((los, i + h)); los = j - h
        i = j
    else: i += 1
T.append((los, len(still))); f = int(.01 * sr); r = np.linspace(0, 1, f, dtype=np.float32); w = x[T[0][0] * n:T[0][1] * n].copy()
for u, v in T[1:]: s = x[u * n:v * n].copy(); w[-f:] = w[-f:] * (1 - r) + s[:f] * r; w = np.concatenate([w, s[f:]])
w[:f] *= r; w[-f:] *= r[::-1]; w *= .7 / np.abs(w).max(); sf.write(z, np.concatenate([w, np.zeros(int(.25 * sr), np.float32)]), sr, subtype="PCM_16"); print(z.split("/")[-1], f"{len(w) / sr:.2f} s aus {b - a:.2f} s")
