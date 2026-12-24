"""takepruefung.py <abschnitt> <wav>… : je Zeile die auffälligen Wörter (Laut klar anders als erwartet), ganze Aufnahme auf einmal"""
import json, os, sys, time
S = os.environ["WERKZEUG"]; HIER = os.path.dirname(os.path.abspath(__file__)); PROJEKT = os.environ.get("PROJEKT") or os.path.dirname(os.path.dirname(HIER)); sys.path[:0] = [HIER, PROJEKT]
import numpy as np, soundfile as sf
from math import gcd
from scipy.signal import resample_poly
from aussprache import Pruefer
import story as ST
EGAL = {"ɔø": {"aʊ", "aɪ", "ɔ"}, "eː": {"ɛ", "ə", "ɪ", "iː"}, "ɜ": {"ɛ", "ɑː", "ɔ", "a"}, "œ": {"ə", "ɛ", "yː", "y"}, "j": {"–"}, "h": {"–"}, "t": {"–"}, "d": {"–"}}      # hört der Erkenner auch bei echten Sprechern oft anders
def laden(p):
    x, sr = sf.read(p, dtype="float32"); x = x.mean(1) if x.ndim > 1 else x
    g = gcd(sr, 16000); return resample_poly(x, 16000 // g, sr // g)
def pruefen(P, p, k):
    zeilen = ST.abschnitt(k) if len(k) == 1 else k.split(","); L = P.zeile(laden(p), " ".join(ST.SAY[i] for i in zeilen))
    aus, i = {}, 0
    for l in zeilen:
        n = len([w for w in ST.SAY[l].split() if any(c.isalpha() for c in w)]); q = []
        for w, laute, f in L[i:i + n]:
            f = [e for e in f if e[1] not in EGAL.get(e[0], ()) and not (e[0] == "+" and len(f) == 1 and e[1] in ("ə", "t", "n", "d", "h", "ɪ", "ʔ"))]
            if f: q.append((w, " ".join(e[1] for e in laute), [(e[0], e[1], round(e[2], 2)) for e in f]))
        aus[l] = q; i += n
    return aus
if __name__ == "__main__":
    P = Pruefer(); k = sys.argv[1]
    for p in sys.argv[2:]:
        t = time.time(); A = pruefen(P, p, k)
        print(f"== {os.path.basename(p)}  {sum(len(q) for q in A.values())} auffällige Wörter  ({time.time()-t:.0f} s)")
        for l, q in A.items():
            if q: print("  ", l, " | ".join(f"{w} [{ist}] " + ",".join(f"{a}→{b}" for a, b, _ in f) for w, ist, f in q))
