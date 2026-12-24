"""messen.py <wav>… : prüft Aufnahmen gegen den Probetext (Buchstaben- und Lauterkenner) und misst Klang, Melodie, Tempo, Pausen, Höhen.
Env TEXTDATEI (Standard text.py daneben). Gibt je Aufnahme eine Zeile JSON aus."""
import json, os, re, sys
S = os.environ["WERKZEUG"]; HIER = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.abspath(HIER + "/../../.."); P5 = REPO + "/alte-akten-blackout"; sys.path[:0] = [HIER, REPO + "/stimmproben/erzaehler/werkzeug", P5 + "/stimme/werkzeug", P5]
import numpy as np, soundfile as sf, torch, parselmouth
import ausrichten as AR, bewerten_kurz as BW
from aussprache import Pruefer
from takepruefung import EGAL
from math import gcd
from scipy.signal import resample_poly
from probetext import TEXT
torch.set_num_threads(int(os.environ.get("FAEDEN", 2)))
SAG = os.environ.get("SAG", TEXT).replace("DNA", "De En A")            # so wird es gesprochen
P = Pruefer(); nb = lambda s: re.sub(r"[^a-zäöüß]", "", s.lower()); silben = len(re.findall(r"eu|äu|ei|ai|au|ie|[aeiouyäöü]", SAG.lower()))
I = {i: k for k, i in AR.V.items()}
def r16(x, sr): g = gcd(sr, 16000); return resample_poly(x, 16000 // g, sr // g).astype(np.float32)
def lev(a, b):
    D = list(range(len(b) + 1))
    for i, c in enumerate(a, 1):
        E = [i]
        for j, e in enumerate(b, 1): E.append(min(D[j] + 1, E[j - 1] + 1, D[j - 1] + (c != e)))
        D = E
    return D[-1]
for p in sys.argv[1:]:
    x, sr = sf.read(p, dtype="float32"); x = x.mean(1) if x.ndim > 1 else x; y = r16(x, sr); q = np.concatenate([np.zeros(4800), y, np.zeros(4800)]); q = (q - q.mean()) / (q.std() + 1e-7)
    with torch.inference_mode(): l = AR.m(torch.tensor(q, dtype=torch.float32)[None]).logits[0]
    t, alt = "", -1
    for i in l.argmax(-1).numpy():
        if i != alt and i != AR.leer: t += I[i]
        alt = i
    t = re.sub(r"\s+", " ", re.sub(r"<[^>]*>", "", t.replace("|", " "))).strip().lower(); fb = lev(nb(SAG), nb(t)); F = []
    for w, laute, f_ in P.zeile(y, SAG):
        f_ = [k for k in f_ if k[1] not in EGAL.get(k[0], ()) and not (k[0] == "+" and len(f_) == 1 and k[1] in ("ə", "t", "n", "d", "h", "ɪ", "ʔ"))]
        if f_: F.append(f"{w}[{' '.join(k[1] for k in laute)}]")
    e = np.sqrt(np.convolve(y ** 2, np.ones(320) / 320, "same"))[::160]; laut = e > .04 * np.percentile(e, 95); a, b = np.where(laut)[0][0], np.where(laut)[0][-1]; c, pausen = 0, []
    for k in laut[a:b + 1]:
        if k: pausen += [c / 100] if c >= 12 else []; c = 0
        else: c += 1
    f0 = parselmouth.Sound(y.astype(np.float64), 16000).to_pitch(.01, 60, 400).selected_array["frequency"]; g = f0[f0 > 0]; st = 12 * np.log2(g / np.median(g))
    X = np.abs(np.fft.rfft(x * np.hanning(len(x)))) ** 2; fr = np.fft.rfftfreq(len(x), 1 / sr); hoch = 10 * np.log10(X[(fr > 6000) & (fr < 11000)].sum() / X[(fr > 200) & (fr < 4000)].sum() + 1e-12)
    r = BW.eine(y); d = (b - a) / 100; spr = d - sum(pausen)
    print(json.dumps(dict(take=os.path.basename(p)[:-4], s=round(d, 1), buchst=fb, laute=len(F), utmos=round(r[0], 2), f0=round(float(np.median(g))), melodie=round(float(np.percentile(st, 95) - np.percentile(st, 5)), 1), tempo=round(silben / d, 2), sprechtempo=round(silben / spr, 2), pausen=[round(v, 2) for v in pausen], hoehen=round(float(hoch)), wo=" ".join(F), text=t if fb else ""), ensure_ascii=False), flush=True)
