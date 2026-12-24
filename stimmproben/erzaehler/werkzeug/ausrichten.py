"""ausrichten.py <auswahl.json> : Wortzeiten jeder Probe (Viterbi über den Buchstaben-Erkenner), angeglichene Lautheit, schreibt woerter in die Auswahl."""
import json, os, re, sys, warnings
warnings.filterwarnings("ignore"); os.environ["TRANSFORMERS_VERBOSITY"] = "error"; os.environ["OHNE_AES"] = "1"
import numpy as np, soundfile as sf, torch
from math import gcd
from scipy.signal import resample_poly
from transformers import Wav2Vec2ForCTC
S = os.environ["WERKZEUG"]; torch.set_num_threads(int(os.environ.get("THREADS", 4)))
d = S + "/models/ctc_de"; m = Wav2Vec2ForCTC.from_pretrained(d).eval(); V = json.load(open(d + "/vocab.json")); leer = V.get("<pad>", 0)
def zeiten(datei, text):
    x, sr = sf.read(datei, dtype="float32"); x = x.mean(1) if x.ndim > 1 else x; g = gcd(sr, 16000); y = resample_poly(x, 16000 // g, sr // g); vor = 4800
    q = np.concatenate([np.zeros(vor), y, np.zeros(vor)]); q = (q - q.mean()) / (q.std() + 1e-7)
    with torch.inference_mode(): lp = m(torch.tensor(q, dtype=torch.float32)[None]).logits[0].log_softmax(-1).numpy()
    W = text.split(); norm = [re.sub(r"[^a-zäöüß]", "", w.lower()) for w in W]; z, wo = [], []
    for k, w in enumerate(norm):
        if k: z.append(V["|"]); wo.append(-1)
        for c in w: z.append(V[c if c in V else c.upper()]); wo.append(k)
    n = len(z); st = [leer] + [s for c in z for s in (c, leer)]; N = len(st); T = len(lp); D = np.full((T, N), -np.inf); B = np.zeros((T, N), int); D[0, 0], D[0, 1] = lp[0, st[0]], lp[0, st[1]]
    st = np.array(st); darf = np.zeros(N, bool); darf[2:] = (st[2:] != leer) & (st[2:] != st[:-2]); r = np.arange(N)
    for t in range(1, T):                                                                # je Zeitschritt alle Zustände auf einmal
        q0 = D[t - 1]; q1 = np.r_[-np.inf, q0[:-1]]; q2 = np.where(darf, np.r_[-np.inf, -np.inf, q0[:-2]], -np.inf)
        K = np.stack([q0, q1, q2]); b = K.argmax(0); D[t] = K[b, r] + lp[t, st]; B[t] = r - b
    s = N - 1 if D[-1, N - 1] > D[-1, N - 2] else N - 2; pfad = [s]
    for t in range(T - 1, 0, -1): s = B[t, s]; pfad.append(s)
    pfad = pfad[::-1]; f = len(q) / T / 16000; aus = []
    for k, w in enumerate(W):
        i = [t for t, s in enumerate(pfad) if s % 2 and wo[s // 2] == k]; aus.append([w, round(max(0, i[0] * f - vor / 16000 - .02), 3), round((i[-1] + 1) * f - vor / 16000 + .04, 3)])
    for a, b in zip(aus, aus[1:]): a[2] = max(a[1] + .05, min(b[1], a[2] + .12))
    return aus, len(x) / sr
if __name__ == "__main__":
    A = json.load(open(sys.argv[1], encoding="utf8"))
    for a in A["stimmen"]:
        a["woerter"], a["dauer"] = zeiten(a["datei"], A["text"]); print(a["nr"], a["name"], round(a["dauer"], 1), a["woerter"][0], a["woerter"][-1], flush=True)
    json.dump(A, open(sys.argv[1], "w", encoding="utf8"), ensure_ascii=False, indent=1)
