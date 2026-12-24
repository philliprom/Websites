"""auswahl.py <aufnahme.wav>… : ganze Aufnahmen (alles in einem Stück) prüfen und vergleichen -> build/urteil/<name>.json
Je Aufnahme: Laut-Erkenner (Wörter, die anders klingen), Buchstaben-Erkenner (Wörter, die anders geschrieben würden), Klangfarbe
(stimmfarbe.py), Tonhöhe und Tempo je Zeile."""
import difflib, json, os, re, sys, time, warnings
warnings.filterwarnings("ignore"); os.environ["TRANSFORMERS_VERBOSITY"] = "error"
S = os.environ["WERKZEUG"]; HIER = os.path.dirname(os.path.abspath(__file__)); PROJEKT = os.path.dirname(os.path.dirname(HIER)); sys.path[:0] = [HIER, PROJEKT]
import numpy as np, torch, parselmouth
from transformers import Wav2Vec2ForCTC
from aussprache import Pruefer
from takepruefung import EGAL
import stimmfarbe as SF, story as ST
torch.set_num_threads(int(os.environ.get("THREADS", 3)))
P = SF.einbauen(Pruefer()); emb = SF.sprecher(); d_ = S + "/models/ctc_de"; m = Wav2Vec2ForCTC.from_pretrained(d_).eval(); v_ = json.load(open(d_ + "/vocab.json")); I = {i: k for k, i in v_.items()}; leer = v_.get("<pad>", 0)
norm = lambda s: re.sub(r"[^a-zäöüß ]", "", s.lower()).replace("ß", "ss"); silben = lambda s: len(re.findall(r"eu|äu|ei|ai|au|ie|[aeiouyäöü]", s.lower()))
O = PROJEKT + "/build/urteil"; os.makedirs(O, exist_ok=True)


class Buchstaben:                                                # gleiche Stückelung wie beim Laut-Erkenner
    blank = leer
    @staticmethod
    def _kurz(y):
        y = np.concatenate([np.zeros(3200), y, np.zeros(3200)]); y = (y - y.mean()) / (y.std() + 1e-7)
        with torch.inference_mode(): return m(torch.tensor(y, dtype=torch.float32)[None]).logits[0].numpy()


def buchstaben(y, text):
    t, alt = "", -1
    for i in SF.emission_lang(Buchstaben, y).argmax(-1):
        if i != alt and i != leer: t += I[i]
        alt = i
    t = re.sub(r"\s+", " ", re.sub(r"<[^>]*>", "", t.replace("|", " "))).strip(); x, y_ = norm(text).split(), norm(t).split(); F = []
    for op, i1, i2, j1, j2 in difflib.SequenceMatcher(None, x, y_, autojunk=False).get_opcodes():
        if op != "equal" and "".join(x[i1:i2]) != "".join(y_[j1:j2]): F.append(f"„{' '.join(x[i1:i2])}“→„{' '.join(y_[j1:j2])}“")
    return F


for p in sys.argv[1:]:
    t0 = time.time(); n = os.path.splitext(os.path.basename(p))[0]; y = SF.lade(p, 16000).astype(np.float32); text = " ".join(ST.SAY[i] for i in ST.IDS) + " Schluss."
    E = P.emission(y); P.emission_alt = P.emission; P.emission = lambda _: E; L = P.zeile(y, text); Z = P.zeiten; P.emission = P.emission_alt
    s = parselmouth.Sound(y.astype(np.float64), 16000); pi = s.to_pitch_ac(time_step=.01, pitch_floor=60, pitch_ceiling=350); f, tt = pi.selected_array["frequency"], pi.xs(); aus, i, fehler = {}, 0, []
    for l in ST.IDS:
        k = len([w for w in ST.SAY[l].split() if any(c.isalpha() for c in w)]); q = []
        for w, laute, fe in L[i:i + k]:
            fe = [e for e in fe if e[1] not in EGAL.get(e[0], ()) and not (e[0] == "+" and len(fe) == 1 and e[1] in ("ə", "t", "n", "d", "h", "ɪ", "ʔ"))]
            if fe: q.append(f"{w} [{' '.join(e[1] for e in laute)}] " + ",".join(f"{a}→{b}" for a, b, _ in fe))
        t = [z[3] for z in Z if i <= z[0] < i + k]; a, b = min(t) - .05, max(t) + .08; v = f[(tt >= a) & (tt <= b) & (f > 0)]
        aus[l] = dict(von=round(a, 2), bis=round(b, 2), f0=round(float(np.median(v)), 1), tempo=round(silben(ST.SAY[l]) / (b - a), 2), fehler=q); fehler += [f"{l} {x}" for x in q]; i += k
    B = buchstaben(y, text); F = SF.auswerten(y, SF.lade(p, 44100), E, P.blank, aus["l01"]["von"], aus[ST.IDS[-1]]["bis"], emb); f0 = np.array([z["f0"] for z in aus.values()])
    json.dump(dict(zeilen=aus, buchstaben=B, farbe=F), open(f"{O}/{n}.json", "w"), ensure_ascii=False, indent=0)
    print(f"== {n}: Buchstaben {len(B)}, Laute {len(fehler)}, Tonhöhe {np.median(f0):.0f} Hz, Streuung {np.std(12 * np.log2(f0 / np.median(f0))):.2f} HT, {aus[ST.IDS[-1]]['bis'] - aus['l01']['von']:.1f} s  ({time.time() - t0:.0f} s Rechenzeit)"); SF.zeige("  ", F)
    print("   Buchstaben:", " | ".join(B)); print("   Laute:", " | ".join(fehler), flush=True)
