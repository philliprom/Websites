"""teil_pruefen.py <auftrag.json> [schon gewählte Aufnahmen: a.wav:von:bis …] : vergleicht alle Fassungen eines Abschnitts.
Wortzeiten und Aussprache Laut für Laut, Tempo, Pausen, Tonhöhe, Melodie; Klangfarbe gegen die schon gewählten Teile (dB, Zufall abgezogen,
unter 0,4 = kein hörbarer Unterschied) und Sprecher-Ähnlichkeit. Schreibt <fassung>.json (Wörter mit erstem und letztem Laut)."""
import json, os, re, sys, time, warnings
warnings.filterwarnings("ignore")
HIER = os.path.dirname(os.path.abspath(__file__)); PROJEKT = os.environ.get("PROJEKT") or os.path.dirname(os.path.dirname(HIER)); sys.path[:0] = [HIER, PROJEKT]
import numpy as np, parselmouth, torch
import stimmfarbe as SF
from aussprache import Pruefer
from takepruefung import EGAL
torch.set_num_threads(int(os.environ.get("THREADS", 2)))
P = SF.einbauen(Pruefer()); emb = SF.sprecher(); A = json.load(open(sys.argv[1], encoding="utf8")); nur = os.environ.get("NUR_FASSUNG", "").split(",") if os.environ.get("NUR_FASSUNG") else None
silben = lambda t: len(re.findall(r"eu|äu|ei|ai|au|ie|[aeiouyäöü]", t.lower()))
R16, R44 = [], []
for a in sys.argv[2:]:
    p, u, v = a.rsplit(":", 2); R16.append(SF.lade(p, 16000)[int(float(u) * 16000):int(float(v) * 16000)]); R44.append(SF.lade(p, 44100)[int(float(u) * 44100):int(float(v) * 44100)])
r16 = np.concatenate(R16) if R16 else None; e0 = emb(np.concatenate(R44)) if R44 else None
for f in A["stapel"]:
    n = os.path.basename(f["ziel"])[:-4]
    while os.environ.get("WARTE") and not os.path.exists(f["ziel"] + ".fertig"): time.sleep(1)              # Vertonung läuft noch
    if nur and n not in nur or not os.path.exists(f["ziel"]): continue
    y = SF.lade(f["ziel"], 16000); y4 = SF.lade(f["ziel"], 44100); F = []; W = [[w, None, None] for w in f["text"].split()]
    for w, laute, q in P.zeile(y.astype(np.float32), f["text"]):
        q = [k for k in q if k[1] not in EGAL.get(k[0], ()) and not (k[0] == "+" and len(q) == 1 and k[1] in ("ə", "t", "n", "d", "h", "ɪ", "ʔ"))]
        if q: F.append(f"{w}[{' '.join(k[1] for k in laute)}]")
    assert len(P.woerter) == len(W), (len(P.woerter), len(W))
    for wi, soll, ist, t in P.zeiten: W[wi][1] = t if W[wi][1] is None else W[wi][1]; W[wi][2] = t
    fehlt = [w[0] for w in W if w[1] is None]
    for i, w in enumerate(W):
        if w[1] is None: w[1] = w[2] = (W[i - 1][2] if i else 0) + .06
    for i in range(1, len(W)): W[i][1] = max(W[i][1], W[i - 1][2] + .02); W[i][2] = max(W[i][2], W[i][1])
    vs = A.get("vorspann") or dict(von=0, bis=0); json.dump(dict(plan=A.get("plan"), pt=f["ziel"] + ".pt", versatz=vs["bis"] - vs["von"], woerter=[[w, round(float(b), 3), round(float(c), 3)] for w, b, c in W]), open(f["ziel"][:-4] + ".json", "w"), ensure_ascii=False)
    ab, zu = A.get("ab", 0), A.get("schluss", 2); a, b = W[ab][1] - .03, W[-1 - zu][2] + .06; s = y[int(max(0, a) * 16000):int(b * 16000)]; txt = " ".join(f["text"].split()[ab:len(W) - zu])
    e = np.sqrt(np.convolve(s ** 2, np.ones(320) / 320, "same"))[::160]; still = e < .035 * np.percentile(e, 95); pz, c = [], 0
    for k in still:
        if k: c += 1
        else: pz += [round(c / 100, 2)] if c >= 9 else []; c = 0
    f0 = parselmouth.Sound(s.astype(np.float64), 16000).to_pitch(.01, 60, 400).selected_array["frequency"]; g = f0[f0 > 0]; st = 12 * np.log2(g / np.median(g)); zus = ""
    if r16 is not None:
        z = np.concatenate([r16, s]); t, R = SF.farbe(z, P.emission(z), P.blank); m = t >= len(r16) / 16000; d = R[m].mean(0) - R[~m].mean(0); r = (R[m].var(0) / (m.sum() / 6) + R[~m].var(0) / ((~m).sum() / 6)).mean()
        zus = f"  Klang {np.sqrt(max(0, (d ** 2).mean() - r)):.2f} dB  Stimme {float(emb(y4[int(max(0, a) * 44100):int(b * 44100)]) @ e0):.3f}"
    print(f"{n}: {b - a:5.1f} s  {silben(txt) / (b - a):.2f} Silben/s  Pausen {len(pz)} ({sum(pz):.1f} s, längste {max(pz or [0]):.2f})  {np.median(g):.0f} Hz  Melodie {np.percentile(st, 95) - np.percentile(st, 5):.1f}{zus}  Laute {len(F)}: {' '.join(F)}" + (f"  NICHT GEHÖRT {fehlt}" if fehlt else ""), flush=True)
