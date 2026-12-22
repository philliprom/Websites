"""beatlage.py <projekt> : Abstand Stimme/Beat über die Zeit (Handyband ab 300 Hz und voll), je Zeile und in Pausen; laute Stellen des Beats"""
import json, os, sys
import numpy as np, soundfile as sf
from scipy.signal import butter, sosfilt
from scipy.ndimage import uniform_filter1d
d = sys.argv[1]; b = os.path.join(d, "build")
v, sr = sf.read(b + "/stem_stimme.wav"); m, _ = sf.read(b + "/stem_musik.wav"); n = min(len(v), len(m)); v, m = v[:n], m[:n]
hp = butter(4, 300, "highpass", fs=sr, output="sos")
def kurz(x, s=.10): return 10 * np.log10(uniform_filter1d(x ** 2, int(s * sr))[::sr // 100] + 1e-12)
V, M, Vf, Mf = kurz(sosfilt(hp, v)), kurz(sosfilt(hp, m)), kurz(v), kurz(m)
t = np.arange(len(V)) / 100
Z = json.load(open(d + "/timeline.json"))["zeilen"]
print("Zeile  Stimme  Beat  Abstand (ab 300 Hz) | voll | schlechteste 10 % der Silben | lauteste 0,1 s Beat")
rede = np.zeros(len(t), bool)
for k, z in Z.items():
    q = (t >= z["start"]) & (t <= z["ende"]); rede |= q
    laut = q & (V > V[q].max() - 25)
    a = V[laut] - M[laut]
    e = lambda X: 10 * np.log10(np.mean(10 ** (X[laut] / 10)))
    print(f"{k} {e(V):6.1f} {e(M):6.1f} {e(V)-e(M):5.1f} | {e(Vf)-e(Mf):5.1f} | {np.percentile(a,10):6.1f} | {M[q].max():6.1f}")
p = ~rede
print("Pausen: Beat ab 300 Hz %.1f dB (max %.1f), voll %.1f dB" % (10*np.log10(np.mean(10**(M[p]/10))), M[p].max(), 10*np.log10(np.mean(10**(Mf[p]/10)))))
print("Sprechzeit: Beat ab 300 Hz %.1f dB (max %.1f), voll %.1f dB" % (10*np.log10(np.mean(10**(M[~p]/10))), M[~p].max(), 10*np.log10(np.mean(10**(Mf[~p]/10)))))
s = [(10*np.log10(np.mean(10**(M[i:i+100]/10))), i/100) for i in range(0, len(M)-100, 50)]
print("lauteste Sekunden (Beat ab 300 Hz):", ", ".join(f"{b_:.1f}s {a_:.1f}" for a_, b_ in sorted(s, reverse=True)[:14]))
