"""lautzeiten.py <abschnitt> <aufnahme.flac|wav>… : Wortzeiten aus den Lauten -> <aufnahme>.json neben der Datei: [Wort, erster Laut, letzter Laut]"""
import json, os, sys
S = os.environ["WERKZEUG"]; HIER = os.path.dirname(os.path.abspath(__file__)); PROJEKT = os.path.dirname(os.path.dirname(HIER)); sys.path[:0] = [HIER, PROJEKT]
from aussprache import Pruefer
from takepruefung import laden
import story as ST
P = Pruefer()
for a in sys.argv[1:]:
    k, _, p = a.partition("="); y = laden(p); d = len(y) / 16000
    zeilen = ST.abschnitt(k) if len(k) == 1 else k.split(","); text = " ".join(ST.SAY[i] for i in zeilen) + (" Schluss." if os.path.splitext(p)[0].endswith(("g", "h", "G")) else " Ende.")
    P.zeile(y, text); W = [[w, None, None] for w in text.split()]
    assert len(P.woerter) == len(W), (len(P.woerter), len(W))
    for wi, soll, ist, t in P.zeiten:
        W[wi][1] = t if W[wi][1] is None else W[wi][1]; W[wi][2] = t
    for i, w in enumerate(W):                                   # gar nicht gehört (sehr selten): zwischen die Nachbarn legen
        if w[1] is None: a0 = W[i-1][2] if i else 0; w[1] = w[2] = a0 + .06
    for i in range(1, len(W)): W[i][1] = max(W[i][1], W[i-1][2] + .02); W[i][2] = max(W[i][2], W[i][1])
    json.dump(dict(art="laute", zeilen=zeilen, woerter=[[w, round(float(b), 3), round(float(c), 3)] for w, b, c in W]), open(os.path.splitext(p)[0] + ".json", "w"), ensure_ascii=False)
    print(os.path.basename(p), len(W), "Wörter", W[0], W[-1])
