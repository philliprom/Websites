"""Aussprache Laut für Laut prüfen (Phonem-Erkenner ohne Sprachmodell, wav2vec2-xlsr-53-espeak).
Erwartete Lautung aus espeak-ng (de) mit Korrekturen; gehörte Lautfolge wird ausgerichtet; je Laut: gehört, Wahrscheinlichkeit der erwarteten Klasse.
  from aussprache import Pruefer ; P = Pruefer(); P.zeile(y16k, text) -> [(wort, [(soll, ist, p)], fehler)]"""
import json, os, re, sys, warnings
warnings.filterwarnings("ignore"); os.environ["TRANSFORMERS_VERBOSITY"] = "error"
S = os.environ["WERKZEUG"]
import numpy as np, torch
import espeakng_loader
from phonemizer.backend.espeak.wrapper import EspeakWrapper
EspeakWrapper.set_library(espeakng_loader.get_library_path())
if hasattr(EspeakWrapper, "set_data_path"): EspeakWrapper.set_data_path(espeakng_loader.get_data_path())
from phonemizer.backend import EspeakBackend
from phonemizer.separator import Separator
from transformers import Wav2Vec2ForCTC
torch.set_num_threads(int(os.environ.get("THREADS", 3)))
KLASSEN = [("ɔø", "ɔɪ", "oɪ", "øi", "ɔɨ"), ("aɪ", "eɪ", "ai"), ("aʊ", "au"), ("yː", "ʏ", "y", "y:"), ("øː", "œ", "ø", "œː"), ("uː", "ʊ", "u", "u:"), ("iː", "ɪ", "i", "i:"),
           ("ɑː", "a", "aː", "ɑ", "a:"), ("oː", "ɔ", "o", "ɔː", "o:"), ("ɛː", "eː", "ɛ", "e", "e:", "æ"), ("ə", "ɜ", "ɐ", "ɚ", "e", "ɛ"), ("ɾ", "r", "ʁ", "ɹ", "ʀ", "x"),
           ("s", "z"), ("ʃ", "ʒ", "ɕ"), ("ç", "x", "ʃ"), ("x", "ç", "h", "χ"), ("k", "ɡ", "kʰ"), ("t", "d", "tʰ"), ("p", "b", "pʰ"), ("f", "v"), ("v", "f", "w"), ("ts", "s", "tʃ", "z"), ("ŋ", "n"), ("m",), ("n", "ŋ", "m"), ("l",), ("h",), ("j", "ʝ", "i"), ("b", "p"), ("d", "t", "ð"), ("ɡ", "k", "ɣ"), ("z", "s"), ("ʒ", "ʃ", "dʒ")]
KL = {}
for q in KLASSEN: KL.setdefault(q[0], set(q))
GR = {}
for n_, q in enumerate(KLASSEN):                       # die ersten zehn Reihen (Vokallänge) gelten in beide Richtungen
    for t in q: GR.setdefault(t, set()).update(q if t == q[0] or n_ < 10 else {t, q[0]})
AUSNAHME = {"weg": "v ɛ k", "einhundertfünfzig": "aɪ n h ʊ n d ɜ t f ʏ n f ts ɪ ç", "schauen": "ʃ aʊ n", "sehen": "z eː n", "viertel": "f ɪ ɾ t ə l", "feueralarm": "f ɔø ɜ a l a ɾ m", "fehlalarm": "f eː l a l a ɾ m", "garage": "ɡ a r ɑː ʒ ə", "tiefgarage": "t iː f ɡ a r ɑː ʒ ə",
            "betonwand": "b ə t ɔ ŋ v a n t", "alarmanlage": "a l a ɾ m a n l ɑː ɡ ə", "der": "d eː ɾ", "tresorraum": "t ɾ eː z oː ɾ r aʊ m", "sicherheitsgurte": "z ɪ ç ɜ h aɪ t s ɡ ʊ ɾ t ə",
            "durch": "d ʊ ɾ ç", "kurz": "k ʊ ɾ ts", "gelsenkirchen": "ɡ ɛ l z ə n k ɪ ɾ ç ə n", "erste": "eː ɾ s t ə", "vielleicht": "f iː l aɪ ç t", "vier": "f iː ɾ", "vor": "f oː ɾ", "direkt": "d iː r ɛ k t"}
_B = EspeakBackend("de", with_stress=False, language_switch="remove-flags", words_mismatch="ignore")
def soll(text):
    out = []
    for w in re.findall(r"[a-zäöüßéA-ZÄÖÜ]+", text):
        k = w.lower()
        if k in AUSNAHME: p = AUSNAHME[k].split()
        else: p = _B.phonemize([w], separator=Separator(phone=" ", word=" | ", syllable=""), strip=True)[0].replace("|", " ").split()
        out.append((w, [q.replace("ʊɐ", "ʊ") for q in p]))
    return out
class Pruefer:
    def __init__(s):
        d = S + "/models/phon"; s.m = Wav2Vec2ForCTC.from_pretrained(d).eval(); v = json.load(open(d + "/vocab.json")); s.id = v; s.v = {i: k for k, i in v.items()}; s.blank = v["<pad>"]
    def emission(s, y):
        y = np.concatenate([np.zeros(3200), y, np.zeros(3200)]); y = (y - y.mean()) / (y.std() + 1e-7)
        with torch.inference_mode(): return torch.softmax(s.m(torch.tensor(y, dtype=torch.float32)[None]).logits[0], -1).numpy()
    def gehoert(s, E):
        out, alt = [], -1
        for t, i in enumerate(E.argmax(-1)):
            if i != alt and i != s.blank and not s.v[i].startswith("<"): out.append((s.v[i], t))
            alt = i
        return out
    def zeile(s, y, text):
        E = s.emission(y); H = s.gehoert(E); W = soll(text); s.zeiten = []; s.woerter = [w for w, _ in W]
        X = [(wi, p) for wi, (_, ps) in enumerate(W) for p in ps]
        n, m = len(X), len(H)
        C = np.zeros((n + 1, m + 1)); R = np.zeros((n + 1, m + 1), int); C[1:, 0] = np.arange(1, n + 1) * .9; C[0, 1:] = np.arange(1, m + 1) * .8; R[1:, 0] = 1; R[0, 1:] = 2
        vok = set("aeiouyɪʊʏɛɔœøəɜɐɑæ")
        def k(a, b):
            if a == b: return 0
            if b in GR.get(a, ()): return .15
            return .9 if (a[0] in vok) == (b[0] in vok) else 1.6
        for i in range(1, n + 1):
            for j in range(1, m + 1):
                c = (C[i-1, j-1] + k(X[i-1][1], H[j-1][0]), C[i-1, j] + (.35 if X[i-1][1] in "ɾr" else .9), C[i, j-1] + (.35 if H[j-1][0] in ("ɾ", "r", "ʁ", "j") else .8))
                R[i, j] = int(np.argmin(c)); C[i, j] = min(c)
        i, j, Z = n, m, []
        while i or j:
            r = R[i, j]
            if r == 0: Z.append((i-1, j-1)); i -= 1; j -= 1
            elif r == 1: Z.append((i-1, None)); i -= 1
            else: Z.append((None, j-1)); j -= 1
        Z.reverse(); aus = [(w, []) for w, _ in W]; zuletzt = 0
        for a, b in Z:
            if a is None:
                if H[b][0] not in ("ɾ", "r", "ʁ", "j") and aus: aus[min(zuletzt, len(aus)-1)][1].append(("+", H[b][0], 0.0))
                continue
            wi, p = X[a]; zuletzt = wi
            if b is None: aus[wi][1].append((p, "–", 0.0 if p not in ("ɾ", "r") else 1.0)); continue
            h, t = H[b]; ids = [s.id[q] for q in KL.get(p, {p}) | {p} if q in s.id]
            pr = float(E[max(0, t-1):t+2][:, ids].sum(-1).max())
            aus[wi][1].append((p, h, 1.0 if h == p or h in GR.get(p, ()) else pr))
            s.zeiten.append((wi, p, h, (t - 10) * .02 + .01))
        return [(w, L, [q for q in L if q[2] < .35 and q[0] != "+"] + [q for q in L if q[0] == "+"]) for w, L in aus]
