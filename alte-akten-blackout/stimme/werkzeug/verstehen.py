"""Aussprache: Whisper-Text gegen Sprechtext. verstehen.py <wav>=<absatz> ..."""
import os, sys
S = os.environ["WERKZEUG"]
os.environ.setdefault("QA_WHISPER", S + "/models/whisper-medium")
H = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [H, os.path.join(H, "..", "..")]
import numpy as np, soundfile as sf, asr
from text import ABS
asr.ZAHL.update({"150": "hundertfünfzig", "40": "vierzig", "1045": "viertel vor elf", "3000": "dreitausend", "10000": "zehntausend"})
for a in sys.argv[1:]:
    p, _, k = a.partition("=")
    x, sr = sf.read(p, dtype="float32"); W, t = asr.words(x, sr)
    soll, ist = asr.norm(ABS.get(k, k)), asr.norm(t)
    import difflib
    sm = difflib.SequenceMatcher(None, soll, ist, autojunk=False)
    d = [f"{' '.join(soll[i:j])}→{' '.join(ist[u:v])}" for o, i, j, u, v in sm.get_opcodes() if o != "equal"]
    dauer = W[-1][2] - W[0][1]
    pausen = [round(b[1] - a[2], 2) for a, b in zip(W, W[1:]) if b[1] - a[2] > 0.25]
    print(f"{os.path.basename(p):28s} {len(soll)/dauer:.2f} W/s  sicher {np.mean([w[3] for w in W]):.3f} (min {min(w[3] for w in W):.2f})  Pausen {pausen}  Abweichung: {d or 'keine'}", flush=True)
