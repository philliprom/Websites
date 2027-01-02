"""Mittlere Tonhöhe (Median) jeder gewählten Erzählzeile und Abstand zum Mittel der Folge in Halbtönen: tonhoehe.py <folge> …"""
import sys, glob, os, math
import numpy as np, parselmouth
W=os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),'folgen','')
for f in sys.argv[1:]:
    w={}
    for p in sorted(glob.glob(W+f+'/tts_cache/p*.wav')):
        s=parselmouth.Sound(p); q=s.to_pitch(0.01,75,400).selected_array['frequency']; q=q[q>0]
        if len(q): w[os.path.basename(p)[:-4]]=(float(np.median(q)), float(np.percentile(q,20)))
    m=np.median([v[0] for v in w.values()])
    print(f"{f:11s} Mitte {m:3.0f} Hz | "+"  ".join(f"{k} {v[0]:3.0f} ({12*math.log2(v[0]/m):+.1f})" for k,v in w.items()))
