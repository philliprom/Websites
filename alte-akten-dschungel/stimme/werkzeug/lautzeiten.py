"""lautzeiten.py <aufnahme.wav>… : Wortzeiten aus den Lauten -> <aufnahme>.json daneben: [Wort, erster Laut, letzter Laut].
Gesprochen wird: Vorsatz, alle Zeilen, Nachsatz (story.py); die Zahl der Vorsatzwörter steht in der Datei."""
import json, os, sys
HIER = os.path.dirname(os.path.abspath(__file__)); PROJEKT = os.environ.get("PROJEKT") or os.path.dirname(os.path.dirname(HIER)); sys.path[:0] = [HIER, PROJEKT]
from aussprache import Pruefer
from takepruefung import laden
from stimmfarbe import einbauen
import story as ST
P = einbauen(Pruefer()); vor, nach = len(ST.VORSATZ.split()), len(ST.NACHSATZ.split())
for p in sys.argv[1:]:
    y = laden(p); text = " ".join([ST.VORSATZ, *(ST.SAY[i] for i in ST.IDS), ST.NACHSATZ])
    P.zeile(y, text); W = [[w, None, None] for w in text.split()]
    assert len(P.woerter) == len(W), (len(P.woerter), len(W))
    for wi, soll, ist, t in P.zeiten:
        W[wi][1] = t if W[wi][1] is None else W[wi][1]; W[wi][2] = t
    fehlt = [w[0] for w in W if w[1] is None]
    for i, w in enumerate(W):                                   # gar nicht gehört (sehr selten): zwischen die Nachbarn legen
        if w[1] is None: a0 = W[i-1][2] if i else 0; w[1] = w[2] = a0 + .06
    for i in range(1, len(W)): W[i][1] = max(W[i][1], W[i-1][2] + .02); W[i][2] = max(W[i][2], W[i][1])
    json.dump(dict(art="laute", vorsatz=vor, nachsatz=nach, woerter=[[w, round(float(b), 3), round(float(c), 3)] for w, b, c in W]), open(os.path.splitext(p)[0] + ".json", "w"), ensure_ascii=False)
    print(os.path.basename(p), len(W), "Wörter,", f"{len(y) / 16000:.2f} s, Text von {W[vor][1]:.2f} bis {W[-nach - 1][2]:.2f} s; nicht gehört: {fehlt or 'keins'}", flush=True)
