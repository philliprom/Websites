"""UTMOS und Tonhöhe, ohne die übrigen Bewerter."""
import os
import sys, warnings
warnings.filterwarnings("ignore")
sys.path.insert(0, os.environ["WERKZEUG"] + "/speechmos/src")
import numpy as np, torch, parselmouth, hubconf
U = hubconf.utmos22_strong(progress=False)
def eine(y):
    y = y / (np.sqrt(np.mean(y[np.abs(y) > .01] ** 2)) + 1e-9) * .07; k = max(1, round(len(y) / 128000)); T = [y[i * len(y) // k:(i + 1) * len(y) // k] for i in range(k)]
    with torch.inference_mode(): u = float(np.mean([float(U(torch.from_numpy(t)[None], 16000)) for t in T]))
    f = parselmouth.Sound(y.astype(np.float64), 16000).to_pitch_ac(time_step=.01, pitch_floor=55, pitch_ceiling=350).selected_array["frequency"]; f = f[f > 0]; st = 12 * np.log2(f / np.median(f))
    return u, float(np.median(f)), float(np.percentile(st, 95) - np.percentile(st, 5))
