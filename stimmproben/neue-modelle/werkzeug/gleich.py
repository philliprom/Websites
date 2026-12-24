"""gleich.py a.wav=b.wav … : bleibt die eigene künstliche Stimme dieselbe? Ähnlichkeit (Sprecher-Erkenner aus ZONOS3) zwischen den Paaren, zum Vergleich zwischen fremden Stimmen; dazu innerhalb jeder Aufnahme (5-s-Fenster)."""
import os, sys; S = os.environ["WERKZEUG"]; HIER = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.abspath(HIER + "/../../../alte-akten-blackout/stimme/werkzeug"))
import numpy as np, torch, stimmfarbe as SF
torch.set_num_threads(int(os.environ.get("FAEDEN", 2))); emb = SF.sprecher(); P = [a.split("=") for a in sys.argv[1:]]; E = {}
for p in {q for a in P for q in a}: y = SF.lade(p, 44100); E[p] = emb(y); n = int(5 * 44100); f = [emb(y[i:i + n]) for i in range(0, len(y) - n + 1, n // 2)]; print(f"{os.path.basename(p):24s} innerhalb der Aufnahme mindestens {min(float(a @ E[p]) for a in f):.2f}")
for a in P:
    if len(a) == 2: print(f"{os.path.basename(a[0])} gegen {os.path.basename(a[1])}: {float(E[a[0]] @ E[a[1]]):.2f}   (andere Stimmen höchstens {max(float(E[a[0]] @ E[b[-1]]) for b in P if b is not a):.2f})")
