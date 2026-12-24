"""zusammen.py <ziel.wav> <abschnitt1.wav> <abschnitt2.wav> …
Fügt die Klangrahmen der Abschnitte zu EINER Folge zusammen (Schnitt in den Sprechpausen an denselben Rahmen, an denen der nächste
Abschnitt weitergesprochen hat) und schreibt <ziel.wav>.pt samt Auftrag. Danach: NUR=ton kugel.py <ziel.wav>.json  -> eine durchgehende WAV."""
import json, os, sys
HIER = os.path.dirname(os.path.abspath(__file__)); PROJEKT = os.path.dirname(os.path.dirname(HIER)); sys.path[:0] = [HIER, PROJEKT]
import torch
from weiter import RATE, grenze
ziel, teile = sys.argv[1], sys.argv[2:]; aus, bericht = [], []
for i, w in enumerate(teile):
    J = json.load(open(w[:-4] + ".json", encoding="utf8")); L = torch.load(J["pt"], weights_only=True)
    if i + 1 < len(teile):                                       # bis genau dorthin, wo der nächste Abschnitt übernommen hat
        A = json.load(open(os.path.join(os.path.dirname(teile[i + 1]), "auftrag.json"), encoding="utf8")); assert os.path.samefile(A["vorspann"]["datei"], J["pt"]), (A["vorspann"]["datei"], J["pt"]); n = A["vorspann"]["bis"]
    else: n = len(L)
    aus.append(L[:n]); bericht.append((os.path.basename(os.path.dirname(w)) + "/" + os.path.basename(w), n, round(n / RATE, 2)))
G = torch.cat(aus); torch.save(G, ziel + ".pt"); json.dump(dict(stapel=[dict(ziel=ziel)], abschnitte=bericht), open(ziel + ".json", "w"), ensure_ascii=False, indent=1); print(bericht, f"zusammen {len(G) / RATE:.1f} s")
