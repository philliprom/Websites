"""endstimme.py <projekt> [wav] [zeilen] : jede Zeile der fertigen Stimmspur (oder eines Mixes) Laut für Laut prüfen, in Dreiergruppen im Zusammenhang"""
import json, os, sys
HIER = os.path.dirname(os.path.abspath(__file__)); P_ = sys.argv[1]; sys.path[:0] = [HIER, P_]
import numpy as np
from aussprache import Pruefer
from takepruefung import laden, EGAL
import story as ST
Z = json.load(open(P_ + "/timeline.json"))["zeilen"]; y = laden(sys.argv[2] if len(sys.argv) > 2 else P_ + "/build/stimme.wav"); P = Pruefer()
nur = sys.argv[3].split(",") if len(sys.argv) > 3 else ST.IDS; n = 0
for l in nur:
    z = Z[l]; q = y[int(max(0, z["start"] - .06) * 16000):int((z["ende"] + .08) * 16000)]
    F = []
    for w, laute, f in P.zeile(q, ST.SAY[l]):
        f = [e for e in f if e[1] not in EGAL.get(e[0], ()) and not (e[0] == "+" and len(f) == 1 and e[1] in ("ə", "t", "n", "d", "h", "ɪ", "ʔ"))]
        if f: F.append(f"{w} [{' '.join(e[1] for e in laute)}] " + ",".join(f"{a}→{b}" for a, b, _ in f))
    n += len(F)
    if F: print("  ", l, " | ".join(F), flush=True)
print(n, "Auffälligkeiten in", len(nur), "Zeilen")
