"""Natürlichkeit messen: bewerten.py <wav>... ; Gruppen über gruppe=wav,wav möglich.
UTMOS (Natürlichkeits-Vorhersage 1–5), Audiobox PQ/CE (0–10), Tempo, Melodie, Pausen. Lange Dateien in 8-s-Stücken."""
import json, os, sys, warnings
warnings.filterwarnings("ignore")
S = os.environ["WERKZEUG"]
sys.path.insert(0, S + "/speechmos/src")
import numpy as np, soundfile as sf, torch, parselmouth
from scipy.signal import resample_poly
from math import gcd
torch.set_num_threads(4)
import hubconf
U = hubconf.utmos22_strong(progress=False)
A = None
if not os.environ.get("OHNE_AES"):
    from audiobox_aesthetics import infer
    _fp = infer.AesMultiOutput.from_pretrained           # Gewichte aus dem lokalen Ordner statt aus dem Netz
    infer.AesMultiOutput.from_pretrained = classmethod(lambda cls, *a, **k: _fp(S + "/models/Aesthetik"))
    A = infer.AesPredictor(checkpoint_pth=None)

def lade(p):
    x, sr = sf.read(p, dtype="float32"); x = x.mean(1) if x.ndim > 1 else x
    return x, sr

def r16(x, sr):
    g = gcd(sr, 16000); y = resample_poly(x, 16000 // g, sr // g).astype(np.float32)
    return y / (np.sqrt(np.mean(y[np.abs(y) > 0.01] ** 2)) + 1e-9) * 0.07

def stuecke(y, n=8 * 16000):
    k = max(1, round(len(y) / n)); return [y[i * len(y) // k:(i + 1) * len(y) // k] for i in range(k)]

def prosodie(y):
    s = parselmouth.Sound(y.astype(np.float64), 16000)
    f = s.to_pitch_ac(time_step=0.01, pitch_floor=60, pitch_ceiling=350).selected_array["frequency"]; f = f[f > 0]
    if len(f) < 10: return 0, 0, 0
    st = 12 * np.log2(f / np.median(f))
    e = np.sqrt(np.convolve(y ** 2, np.ones(400) / 400, "same"))[::160]; still = e < 0.07 * np.percentile(e, 95)
    return float(np.median(f)), float(np.percentile(st, 95) - np.percentile(st, 5)), float(still.mean())

def eine(p):
    x, sr = lade(p); y = r16(x, sr); T = stuecke(y)
    with torch.inference_mode():
        u = [float(U(torch.from_numpy(t)[None], 16000)) for t in T]
        a = A.forward([{"path": torch.from_numpy(t)[None], "sample_rate": 16000} for t in T]) if A else [{"PQ": 0, "CE": 0}]
    f, um, st = prosodie(y)
    return dict(utmos=np.mean(u), umin=min(u), pq=np.mean([q["PQ"] for q in a]), ce=np.mean([q["CE"] for q in a]), f0=f, umfang=um, still=st, s=len(x) / sr)

if __name__ == "__main__":
    print(f"{'':34s} UTMOS  (min)   PQ    CE    F0  Umfang  still    s")
    for arg in sys.argv[1:]:
        name, _, liste = arg.partition("=") if "=" in arg else (os.path.basename(arg)[:-4], "", arg)
        R = [eine(p) for p in liste.split(",")]
        m = {k: np.mean([r[k] for r in R]) for k in R[0]}
        print(f"{name[:34]:34s} {m['utmos']:.2f}  ({min(r['umin'] for r in R):.2f})  {m['pq']:.2f}  {m['ce']:.2f}  {m['f0']:4.0f}  {m['umfang']:5.1f}  {m['still']*100:4.0f}%  {m['s']:5.1f}" + (f"  n={len(R)}" if len(R) > 1 else ""), flush=True)
