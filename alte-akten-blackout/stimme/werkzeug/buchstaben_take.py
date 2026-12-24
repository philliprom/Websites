"""buchstaben_take.py <wav>=<absatz> … : Buchstaben-Erkenner ohne Sprachmodell auf ganzen Aufnahmen; nennt Wörter, die anders geschrieben würden"""
import difflib, json, os, re, sys, warnings
warnings.filterwarnings("ignore"); os.environ["TRANSFORMERS_VERBOSITY"] = "error"
S = os.environ["WERKZEUG"]; sys.path[:0] = [os.path.dirname(os.path.abspath(__file__))]
import numpy as np, torch
from transformers import Wav2Vec2ForCTC
from takepruefung import laden
from text import ABS
torch.set_num_threads(int(os.environ.get("THREADS", 1)))
d = S + "/models/ctc_de"; m = Wav2Vec2ForCTC.from_pretrained(d).eval(); v = json.load(open(d + "/vocab.json")); I = {i: k for k, i in v.items()}; leer = v.get("<pad>", 0)
n = lambda s: re.sub(r"[^a-zäöüß ]", "", s.lower()).replace("ß", "ss")
for a in sys.argv[1:]:
    p, _, k = a.partition("="); q = np.concatenate([np.zeros(4800), laden(p), np.zeros(4800)]); q = (q - q.mean()) / (q.std() + 1e-7)
    with torch.inference_mode(): e = m(torch.tensor(q, dtype=torch.float32)[None]).logits[0].argmax(-1).numpy()
    t, alt = "", -1
    for i in e:
        if i != alt and i != leer: t += I[i]
        alt = i
    t = re.sub(r"\s+", " ", re.sub(r"<[^>]*>", "", t.replace("|", " "))).strip()
    x, y = n(ABS[k]).split(), n(t).split(); F = []
    for op, i1, i2, j1, j2 in difflib.SequenceMatcher(None, x, y, autojunk=False).get_opcodes():
        if op != "equal" and "".join(x[i1:i2]) != "".join(y[j1:j2]): F.append(f"„{' '.join(x[i1:i2])}“ → „{' '.join(y[j1:j2])}“")
    print(os.path.basename(p)[9:-4], len(F), " | ".join(F), flush=True)
