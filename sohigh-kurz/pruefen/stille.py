"""Alle Pausen über 0,22 s in der fertigen Stimme (build/voice.wav), mit den Wörtern davor und danach.   FOLGE=x <vx>/bin/python -B pruefen/stille.py"""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
import soundfile as sf

import pfad

v, sr = sf.read(os.path.join(pfad.BUILD, "voice.wav"))
v = v.mean(1) if v.ndim > 1 else v
L = json.load(open(os.path.join(pfad.EP, "timeline.json"), encoding="utf-8"))["lines"]
W = [(l["start"] + a, l["start"] + b, w, l["id"]) for l in L for a, b, w in l["words"]]
h = int(.01 * sr)
e = np.array([np.sqrt((v[i:i + 2 * h] ** 2).mean()) for i in range(0, len(v) - 2 * h, h)])
q = 20 * np.log10(e / e.max() + 1e-9) < -34
d = np.diff(np.r_[0, q.astype(int), 0])
S = 0
for a, b in zip(np.where(d == 1)[0] * .01, np.where(d == -1)[0] * .01):
    if b - a >= .22:
        vor = ([w for w in W if w[0] <= a + .05] or [("", "", "ANFANG", "")])[-1]
        nach = ([w for w in W if w[1] >= b] or [("", "", "ENDE", "")])[0]
        S += b - a
        print(f"{a:6.2f}–{b:6.2f}  {b - a:.2f} s   … {vor[2]} | {nach[2]}  ({vor[3]}→{nach[3]})")
print("Summe", round(S, 2), "s von", round(len(v) / sr, 2), "s")
