"""Sprechmelodie und Rhythmus gegen echte Sprecher: melodie.py name=wav[,wav] ..."""
import sys, numpy as np, soundfile as sf, parselmouth
from scipy.signal import resample_poly
from math import gcd
def eine(p):
    x, sr = sf.read(p, dtype="float32"); x = x.mean(1) if x.ndim > 1 else x
    g = gcd(sr, 16000); y = resample_poly(x, 16000//g, sr//g)
    s = parselmouth.Sound(y.astype(np.float64), 16000)
    f = s.to_pitch_ac(time_step=.01, pitch_floor=60, pitch_ceiling=350).selected_array["frequency"]
    v = f > 0; st = np.full(len(f), np.nan); st[v] = 12*np.log2(f[v]/np.median(f[v]))
    d = np.abs(np.diff(st)); d = d[~np.isnan(d)]; d = d[d < 3]
    e = 10*np.log10(np.convolve(y**2, np.ones(480)/480, "same")[::160]+1e-9); laut = e > np.percentile(e, 95)-30
    return [np.nanmedian(f[v]), np.nanpercentile(st,90)-np.nanpercentile(st,10), np.nanstd(st), d.mean()*100, np.std(e[laut])]
print(f"{'':16s}   F0  Umfang  Streuung  Bewegung(st/s)  Lautheits-Streuung(dB)")
for a in sys.argv[1:]:
    n, _, l = a.partition("="); m = np.mean([eine(p) for p in l.split(",")], 0)
    print(f"{n:16s} {m[0]:5.0f}  {m[1]:5.1f}  {m[2]:6.2f}   {m[3]:8.1f}   {m[4]:8.2f}")
