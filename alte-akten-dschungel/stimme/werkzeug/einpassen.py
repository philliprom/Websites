"""einpassen.py <ganz.wav> <ganz.json> <neu.wav> <neu.json> <von-wort> <bis-wort> <trenner> <aus-ordner> schneiden|einsetzen
Ersetzt eine Stelle der fertigen Erzählung durch eine neue Aufnahme derselben Wörter, zeitgleich: Geschnitten wird in den leisesten Momenten der Pausen davor und danach;
jedes der beiden Stücke (bis zum Trennwort und danach) wird so gedehnt oder gerafft, dass Anfang und Ende auf den alten Zeiten liegen. Alles andere bleibt bitgleich.
schneiden: schreibt <aus>/stueck.wav (die ganze neue Aufnahme, zeitlich angepasst, noch ohne Wasserzeichen); danach siegel.py darauf; einsetzen: baut <aus>/ganz.wav und <aus>/ganz.json"""
import json, os, sys, numpy as np, soundfile as sf
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import dehn_satz as D
A, AJ, N, NJ, VON, BIS, TRENN, AUS, ART = sys.argv[1:10]; os.makedirs(AUS, exist_ok=True)
x, sr = sf.read(A, dtype="float32"); WA = json.load(open(AJ)); W = WA["woerter"]; y, s2 = sf.read(N, dtype="float32"); y = y if y.ndim == 1 else y.mean(1); assert sr == s2 and x.ndim == 1; V = json.load(open(NJ))["woerter"]; rein = lambda w: w.strip(".,!?:„“").lower()
def stelle(W):
    for i in range(len(W)):
        if rein(W[i][0]) == rein(VON):
            t = next(k for k in range(i, len(W)) if rein(W[k][0]) == rein(TRENN)); j = next((k for k in range(t, min(len(W), t + 9)) if rein(W[k][0]) == rein(BIS)), None)
            if j is not None: return i, t, j
i, t, j = stelle(W); p, q, r = stelle(V); W[t][1] -= float(os.environ.get("FRUEHER", 0)); assert [rein(w[0]) for w in W[i:j + 1]] == [rein(w[0]) for w in V[p:r + 1]], (W[i:j + 1], V[p:r + 1])
def tal(x, a, b):
    e = np.convolve(x ** 2, np.ones(int(.012 * sr)), "same"); u, v = int(a * sr), max(int(a * sr) + 2, int(b * sr)); return u + int(np.argmin(e[u:v]))
c0, c1 = tal(x, W[i - 1][2] - .01, W[i][1] + .02), tal(x, W[j][2] - .01, W[j + 1][1] + .02); m = tal(y, V[q - 1][2] - .01, V[q][1] + .02); n0, n1 = tal(y, V[p - 1][2] - .01, V[p][1] + .02), tal(y, V[r][2] - .01, (V[r + 1][1] if r + 1 < len(V) else len(y) / sr) + .02)
f1, f2 = (W[t - 1][2] - W[i][1]) / (V[q - 1][2] - V[p][1]), (W[j][2] - W[t][1]) / (V[r][2] - V[q][1]); print(f"alt {c0 / sr:.2f}–{c1 / sr:.2f} s, neu {n0 / sr:.2f}–{n1 / sr:.2f} s; Stück 1 ×{f1:.2f}, Stück 2 ×{f2:.2f}; Pause alt {W[t][1] - W[t - 1][2]:.2f}, neu {V[q][1] - V[q - 1][2]:.2f} s")
if ART == "schneiden":
    D.STRECKER = D.bibliothek(); L = c1 - c0; aus = np.zeros(L, "f"); lagen = []
    for a, b, f, wo, alt in ((n0, m, f1, V[p][1], W[i][1]), (m, n1, f2, V[q][1], W[t][1])):
        z = np.concatenate([np.zeros(2400, "f"), y[a:b], np.zeros(2400, "f")]); z = D.dehnen(z, sr, f) if abs(f - 1) > .015 else z; k = int(2400 * (f if abs(f - 1) > .015 else 1)); z = z[k:len(z) - k]; g = f if abs(f - 1) > .015 else 1.
        o = int(alt * sr) - c0 - int((wo * sr - a) * g); u, v = max(0, -o), min(len(z), L - o); h = z[u:v].copy(); n = min(len(h) // 8, int(.008 * sr)); h[:n] *= np.linspace(0, 1, n); h[-n:] *= np.linspace(1, 0, n); aus[o + u:o + v] += h; lagen.append((round((o + u + c0) / sr, 2), round((o + v + c0) / sr, 2)))
    print("liegt bei", lagen); P = lambda z: np.sqrt(np.mean(z ** 2)); k = P(x[int(W[i][1] * sr):int(W[j][2] * sr)]) / P(aus[int(W[i][1] * sr) - c0:int(W[j][2] * sr) - c0]); print(f"Pegel {20 * np.log10(k):+.1f} dB"); sf.write(AUS + "/stueck.wav", np.concatenate([np.zeros(sr, "f"), aus * min(k, 1.6), np.zeros(sr, "f")]), sr, subtype="PCM_16"); json.dump([c0, c1], open(AUS + "/lage.json", "w"))
else:
    z, _ = sf.read(AUS + "/stueck.wav", dtype="float32"); z = z[sr:sr + c1 - c0]; assert len(z) == c1 - c0 and json.load(open(AUS + "/lage.json")) == [c0, c1]; g = x.copy(); n = int(.006 * sr); r1 = np.linspace(0, 1, n, dtype="f"); z = z.copy(); z[:n] = z[:n] * r1 + x[c0:c0 + n] * (1 - r1); z[-n:] = z[-n:] * r1[::-1] + x[c1 - n:c1] * r1; g[c0:c1] = z; sf.write(AUS + "/ganz.wav", g, sr, subtype="PCM_16")
    for k in range(i, j + 1):
        w = V[p + k - i]; o, f, b = (W[i][1], f1, V[p][1]) if k < t else (W[t][1], f2, V[q][1]); W[k] = [W[k][0], round(o + (w[1] - b) * f, 3), round(o + (w[2] - b) * f, 3)] + list(W[k][3:])
    json.dump(WA, open(AUS + "/ganz.json", "w"), ensure_ascii=False); print("eingesetzt:", " ".join(f"{w[0]} {w[1]:.2f}–{w[2]:.2f}" for w in W[i:j + 1]))
