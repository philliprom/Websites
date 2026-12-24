"""waehlen.py <wav>... : schneidet den Opfersatz am Ende ab, misst jeden Take und schreibt die geschnittene Fassung nach schnitt/."""
import json, os, re, sys
H = os.environ["WERKZEUG"] + "/hoerproben"; P5 = "/home/user/Websites/alte-akten-blackout"; sys.path[:0] = [os.path.dirname(os.path.abspath(__file__)), P5 + "/stimme/werkzeug", P5]
import numpy as np, soundfile as sf, torch
import ausrichten as AR
import bewerten_kurz as BW
from aussprache import Pruefer
from takepruefung import EGAL
from math import gcd
from scipy.signal import resample_poly
torch.set_num_threads(int(os.environ.get("THREADS", 2)))
KURZ = "Hunderttausend Menschen. Kein Strom. Keine Heizung. Kein Internet. Eine Million Euro Belohnung. Und bis heute keine Festnahme. Stell dir das mal vor: Dein Handy hat noch zwanzig Prozent. Und jede Steckdose ist tot."
LANG = KURZ + " Doch wer sagt die Wahrheit?"
P = Pruefer(); nb = lambda s: re.sub(r"[^a-zäöüß]", "", s.lower()); silben = len(re.findall(r"eu|äu|ei|ai|au|ie|[aeiouyäöü]", KURZ.lower()))
def r16(x, sr): g = gcd(sr, 16000); return resample_poly(x, 16000 // g, sr // g).astype(np.float32)
def lp_(y):
    q = np.concatenate([np.zeros(4800), y, np.zeros(4800)]); q = (q - q.mean()) / (q.std() + 1e-7)
    with torch.inference_mode(): return AR.m(torch.tensor(q, dtype=torch.float32)[None]).logits[0].log_softmax(-1)
def punkt(lp, text):
    z = [AR.V[c if c in AR.V else c.upper()] for c in "|".join(nb(w) for w in text.split())]
    return -float(torch.nn.functional.ctc_loss(lp[:, None], torch.tensor([z]), torch.tensor([len(lp)]), torch.tensor([len(z)]), blank=AR.leer, reduction="sum", zero_infinity=True))
def lev(a, b):
    D = list(range(len(b) + 1))
    for i, c in enumerate(a, 1):
        E = [i]
        for j, e in enumerate(b, 1): E.append(min(D[j] + 1, E[j - 1] + 1, D[j - 1] + (c != e)))
        D = E
    return D[-1]
I = {i: k for k, i in AR.V.items()}
for p in sys.argv[1:]:
    x, sr = sf.read(p, dtype="float32"); x = x.mean(1) if x.ndim > 1 else x; y = r16(x, sr); lp = lp_(y); lang = punkt(lp, LANG) > punkt(lp, KURZ)
    e = np.sqrt(np.convolve(y ** 2, np.ones(320) / 320, "same"))[::160]; laut = e > .035 * np.percentile(e, 95); a0 = max(0, np.where(laut)[0][0] / 100 - .05)
    if lang:
        W, _ = AR.zeiten(p, LANG); n = len(KURZ.split()); a, b = W[n - 1][1] + .12, W[n][1]; k = np.arange(int(a * 100), max(int(a * 100) + 2, int(b * 100))); k = k[k < len(e)]
        still = [q for q in k if not laut[q]]; end = (still[len(still) // 2] / 100) if still else b - .02
    else: end = min(len(x) / sr, np.where(laut)[0][-1] / 100 + .18)
    z = x[int(a0 * sr):int(end * sr)].copy(); f = int(.05 * sr); z[-f:] *= np.linspace(1, 0, f); z[:200] *= np.linspace(0, 1, 200); aus = f"{H}/schnitt/{os.path.basename(p)}"; sf.write(aus, z, sr)
    yz = r16(z, sr); l2 = lp_(yz); t, alt = "", -1
    for i in l2.argmax(-1).numpy():
        if i != alt and i != AR.leer: t += I[i]
        alt = i
    t = re.sub(r"\s+", " ", re.sub(r"<[^>]*>", "", t.replace("|", " "))).strip().lower(); fb = lev(nb(KURZ), nb(t)); F = []
    for w, laute, f_ in P.zeile(yz, KURZ):
        f_ = [q for q in f_ if q[1] not in EGAL.get(q[0], ()) and not (q[0] == "+" and len(f_) == 1 and q[1] in ("ə", "t", "n", "d", "h", "ɪ", "ʔ"))]
        if f_: F.append(f"{w}[{' '.join(q[1] for q in laute)}]")
    ez = np.sqrt(np.convolve(yz ** 2, np.ones(320) / 320, "same"))[::160]; lz = ez > .05 * np.percentile(ez, 95); c, mx = 0, 0
    for q in lz[np.where(lz)[0][0]:np.where(lz)[0][-1]]: c = 0 if q else c + 1; mx = max(mx, c)
    r = BW.eine(yz); d = len(z) / sr; ende = 20 * np.log10(np.sqrt(np.mean(z[-int(.06 * sr):-f // 2 or None] ** 2)) / np.sqrt(np.mean(z ** 2)) + 1e-9)
    print(json.dumps(dict(take=os.path.basename(p)[:-4], s=round(d, 2), buchst=fb, laute=len(F), utmos=round(r[0], 2), f0=round(r[1]), umfang=round(r[2], 1), tempo=round(silben / (d - .2), 2), pause=mx / 100, ausklang=round(float(ende)), satz=bool(lang), wo=" ".join(F), text=t if fb else ""), ensure_ascii=False), flush=True)
