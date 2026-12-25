"""zusammen.py <ziel.wav> <abschnitt.wav>[@l10-l12] …
Fügt die Klangrahmen der Abschnitte zu EINER Folge zusammen; geschnitten wird nur in den Sprechpausen. Mit @von-bis kommen nur diese Zeilen
hinein. Vorsatz und Nachsatz bleiben ganz vorn und ganz hinten stehen (zeit.py schneidet sie ab), dazwischen fallen sie weg.
Zwischen zwei Abschnitten bleibt so viel Atempause stehen wie zwischen den anderen Sätzen (PAUSE).
Schreibt <ziel.wav>.pt samt Auftrag. Danach: NUR=ton kugel.py <ziel.wav>.json  -> eine durchgehende WAV, in einem Zug umgewandelt."""
import json, math, os, sys
HIER = os.path.dirname(os.path.abspath(__file__)); PROJEKT = os.environ.get("PROJEKT") or os.path.dirname(os.path.dirname(HIER)); sys.path[:0] = [HIER, PROJEKT]
import torch
from weiter import RATE, grenze
PAUSE = .28                                                                             # s zwischen zwei Sätzen, Mittel innerhalb der Abschnitte


def anfang(W, plan, zeile, rest):
    """Rahmengrenze in der Pause vor der Zeile, sodass mit dem Rest der vorigen Pause zusammen ungefähr PAUSE herauskommt."""
    i = 0
    for k, n in plan:
        if k == zeile: break
        i += n
    a, b = W[i - 1][2], W[i][1]; eng = range(math.ceil((a + .03) * RATE), math.floor((b - .01) * RATE) + 1)
    return min(eng or range(math.ceil(a * RATE), math.floor(b * RATE) + 1), key=lambda k: abs(rest + b - k / RATE - PAUSE))     # sehr kurze Pause: ganze Lücke nehmen, danach auf Lautreste prüfen


ziel, teile = sys.argv[1], sys.argv[2:]; aus, bericht, zeilen, rest = [], [], [], 0.0
for i, t in enumerate(teile):
    w, _, wahl = t.partition("@"); J = json.load(open(w[:-4] + ".json", encoding="utf8")); L = torch.load(J["pt"], weights_only=True); plan = J["plan"]; v = J.get("versatz", 0); K = [k for k, _ in plan]
    alle = K[1:-1] if K[0] == "vor" else [k for k in K[:-1] if k not in zeilen]          # Vorspann-Zeilen stehen schon im vorigen Abschnitt
    a, b = wahl.split("-") if wahl else (alle[0], alle[-1]); W = J["woerter"]; von = anfang(W, plan, a, rest) - v if i else 0
    bis = grenze(w, W, plan, None, K[K.index(b) + 1]) - v if i + 1 < len(teile) else len(L); rest = (bis + v) / RATE - W[sum(n for _, n in plan[:K.index(b) + 1]) - 1][2]
    aus.append(L[von:bis]); zeilen += K[K.index(a):K.index(b) + 1]; bericht.append((os.path.basename(os.path.dirname(w)) + "/" + os.path.basename(w), f"{a}-{b}", von, bis, round((bis - von) / RATE, 2)))
G = torch.cat(aus); torch.save(G, ziel + ".pt"); json.dump(dict(stapel=[dict(ziel=ziel)], abschnitte=bericht), open(ziel + ".json", "w"), ensure_ascii=False, indent=1); print(bericht, f"zusammen {len(G) / RATE:.1f} s", *zeilen)
