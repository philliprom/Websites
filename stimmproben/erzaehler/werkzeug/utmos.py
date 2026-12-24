import sys, os, numpy as np, soundfile as sf, torch
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); torch.set_num_threads(2)
import bewerten_kurz as BW
from math import gcd
from scipy.signal import resample_poly
for p in sys.argv[1:]:
    x, sr = sf.read(p, dtype="float32"); x = x.mean(1) if x.ndim > 1 else x; g = gcd(sr, 16000); y = resample_poly(x, 16000 // g, sr // g).astype(np.float32); r = BW.eine(y); print(f"{os.path.basename(p)[:-4]:26s} UTMOS {r[0]:.2f}  F0 {r[1]:.0f}  {len(y) / 16000:.2f} s", flush=True)
