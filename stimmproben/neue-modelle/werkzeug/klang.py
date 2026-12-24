"""klang.py <wav>… : Klang der stimmhaften Stellen. HNR (Klarheit, dB), Pegel je Lage gegen 0,3–1 kHz (dB), Rauigkeit (Jitter/Shimmer)."""
import sys, os, numpy as np, soundfile as sf, parselmouth
from parselmouth.praat import call
from scipy.signal import resample_poly
LAGE = [(1000, 2000), (2000, 4000), (4000, 6000), (6000, 8000), (8000, 10000), (10000, 11000)]
for p in sys.argv[1:]:
    x, sr = sf.read(p, dtype="float64"); x = x.mean(1) if x.ndim > 1 else x; s = parselmouth.Sound(x, sr); f0 = s.to_pitch_ac(time_step=.01, pitch_floor=60, pitch_ceiling=400); h = s.to_harmonicity_cc(time_step=.01, minimum_pitch=60, periods_per_window=1.0).values[0]; h = h[h > -100]
    n = int(.03 * sr); S = []
    for i, f in enumerate(f0.selected_array["frequency"]):
        t = f0.xs()[i]; a = int((t - .015) * sr)
        if f > 0 and a > 0 and a + n < len(x): S.append(np.abs(np.fft.rfft(x[a:a + n] * np.hanning(n))) ** 2)
    S = np.array(S); S = S[S.sum(1) > np.percentile(S.sum(1), 40)]; m = S.mean(0); fr = np.fft.rfftfreq(n, 1 / sr); g = lambda a, b: 10 * np.log10(m[(fr >= a) & (fr < b)].mean() + 1e-20); b0 = g(300, 1000)
    pp = call(s, "To PointProcess (periodic, cc)", 60, 400); j = call(pp, "Get jitter (local)", 0, 0, .0001, .02, 1.3); sh = call([s, pp], "Get shimmer (local)", 0, 0, .0001, .02, 1.3, 1.6)
    print(f"{os.path.basename(p):24s} {sr:6d} Hz | HNR {np.median(h):5.1f} dB | " + " ".join(f"{a // 1000}-{b // 1000}k {g(a, b) - b0:5.0f}" for a, b in LAGE) + f" | Jitter {100 * j:.1f} % Shimmer {100 * sh:.0f} %")
