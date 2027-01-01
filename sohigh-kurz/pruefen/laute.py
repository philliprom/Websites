"""Laut für Laut: gewählte Aufnahmen (oder genannte takes) gegen den Sprechtext prüfen.

  FOLGE=x WERKZEUG=<scratchpad mit models/phon> <zn>/bin/python -W ignore -B pruefen/laute.py [take …]"""
import json
import os
import sys
import warnings

warnings.filterwarnings("ignore")
HIER = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path[:0] = [HIER, os.path.join(os.path.dirname(HIER), "alte-akten-dschungel", "stimme", "werkzeug")]
import numpy as np
import soundfile as sf
import torch
from scipy.signal import resample_poly

torch.set_num_threads(int(os.environ.get("THREADS", 2)))
import pfad  # noqa: E402
import story as ST  # noqa: E402
from aussprache import Pruefer  # noqa: E402

P = Pruefer()
L = {l["id"]: l for l in ST.LINES}
takes = sys.argv[1:] or [v["take"] for v in json.load(open(os.path.join(pfad.EP, "tts_cache", "wahl.json"))).values()]
for t in takes:
    y, sr = sf.read(os.path.join(pfad.EP, "tts_cache", "takes", f"{t}.wav"), dtype="float64")
    y = y.mean(1) if y.ndim > 1 else y
    g = np.gcd(sr, 16000)
    y = resample_poly(y, 16000 // g, sr // g)
    y = np.r_[np.zeros(3200), y / (np.abs(y).max() + 1e-6) * .7, np.zeros(3200)].astype(np.float32)
    F = [(w, "".join(q[0] for q in LL), [(q[0], q[1] if len(q) > 1 else "", round(float(q[2]), 2) if len(q) > 2 else "") for q in f])
         for w, LL, f in P.zeile(y, L[t.split("_")[0]]["say"]) if f]
    print(t, "ok" if not F else "; ".join(f"{w} [{l}]: {f}" for w, l, f in F)[:420], flush=True)
print("LAUTE FERTIG")
