"""zuschneiden.py <auftrag.json> <zielordner> [nummern…] : findet mit dem Buchstaben-Erkenner Anfang und Ende des Probetextes in jeder Aufnahme und schneidet an der leisesten Stelle davor und danach."""
import json, os, sys
import numpy as np, soundfile as sf
S = os.environ["WERKZEUG"]; HIER = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HIER, os.path.abspath(HIER + "/../../erzaehler/werkzeug")]
from ausrichten import zeiten
from probetext import TEXT
A = json.load(open(sys.argv[1]))["stapel"]; nur = set(sys.argv[3:])
for a in A:
    a["text"] = a["text"].replace("{TEXT}", TEXT); n = os.path.basename(a["ziel"])
    if nur and n[:-4] not in nur: continue
    x, sr = sf.read(a["ziel"], dtype="float32"); W, d = zeiten(a["ziel"], a["text"].replace("-", " ")); vor = len(a["text"][:a["text"].index(TEXT)].replace("-", " ").split()); m = len(TEXT.split())
    e = np.sqrt(np.convolve(x ** 2, np.ones(sr // 100) / (sr // 100), "same")); t = np.arange(len(x)) / sr
    def leise(u, v, spaet): i = np.where((t >= u) & (t <= v))[0]; g = np.convolve(e, np.ones(sr // 50) / (sr // 50), "same")[i]; k = np.where(g <= g.min() * 1.6 + 1e-5)[0]; return i[k[-1] if spaet else k[0]]
    p = leise(W[vor - 1][1] + .12, W[vor][1] + .03, True); q = leise(W[vor + m - 1][1] + .10, W[vor + m][1] + .04, False) if len(W) > vor + m else len(x)
    y = x[p:q].copy(); f = int(.012 * sr); g = int(.05 * sr); y[:f] *= np.linspace(0, 1, f); y[-g:] *= np.linspace(1, 0, g); y = np.concatenate([y, np.zeros(int(.12 * sr), np.float32)]); z = f"{sys.argv[2]}/{n}"; sf.write(z, y, sr, subtype="FLOAT")
    db = lambda i: 20 * np.log10(e[max(0, i - 120):i + 120].mean() / np.percentile(e, 95) + 1e-6); print(f"{n}: Schnitt {p / sr:.2f} s ({db(p):.0f} dB) bis {q / sr:.2f} s ({db(min(q, len(x) - 200)):.0f} dB) = {len(y) / sr:.2f} s; erstes Wort {W[vor][:2]}, letztes {W[vor + m - 1]}", flush=True)
