"""buchstaben.py <projekt> <wav> : zweiter, unabhängiger Erkenner ohne Sprachmodell (Buchstaben, wav2vec2-german) auf jeder Zeile; nennt Wörter, die anders geschrieben würden"""
import difflib, json, os, re, sys, warnings
warnings.filterwarnings("ignore"); os.environ["TRANSFORMERS_VERBOSITY"] = "error"
S = os.environ["WERKZEUG"]; P_ = sys.argv[1]; sys.path[:0] = [os.path.dirname(os.path.abspath(__file__)), P_]
import numpy as np, torch, soundfile as sf
from math import gcd
from scipy.signal import resample_poly
from transformers import Wav2Vec2ForCTC
import story as ST
torch.set_num_threads(int(os.environ.get("THREADS", 2)))
d = S + "/models/ctc_de"; m = Wav2Vec2ForCTC.from_pretrained(d).eval(); v = json.load(open(d + "/vocab.json")); I = {i: k for k, i in v.items()}; leer = v.get("<pad>", 0)
x, sr = sf.read(sys.argv[2], dtype="float32"); x = x.mean(1) if x.ndim > 1 else x; g = gcd(sr, 16000); x = resample_poly(x, 16000 // g, sr // g)
Z = json.load(open(P_ + "/timeline.json"))["zeilen"]; ab = 0
for l in ST.IDS:
    z = Z[l]; q = x[int(max(0, z["start"] - .08) * 16000):int((z["ende"] + .1) * 16000)]; q = np.concatenate([np.zeros(4800), q, np.zeros(4800)]); q = (q - q.mean()) / (q.std() + 1e-7)
    with torch.inference_mode(): e = m(torch.tensor(q, dtype=torch.float32)[None]).logits[0].argmax(-1).numpy()
    t, alt = "", -1
    for i in e:
        if i != alt and i != leer: t += I[i]
        alt = i
    t = re.sub(r"\s+", " ", t.replace("|", " ").replace("<s>", "").replace("</s>", "").replace("<unk>", "")).strip().lower()
    n = lambda s: re.sub(r"[^a-zäöüß ]", "", s.lower()).replace("ß", "ss")
    a, b = n(ST.SAY[l]).split(), n(t).split(); F = []
    for op, i1, i2, j1, j2 in difflib.SequenceMatcher(None, a, b, autojunk=False).get_opcodes():
        if op != "equal" and "".join(a[i1:i2]) != "".join(b[j1:j2]): F.append(f"„{' '.join(a[i1:i2])}“ → „{' '.join(b[j1:j2])}“")
    ab += len(F)
    if F: print(l, " | ".join(F), flush=True)
print(ab, "abweichende Stellen")
