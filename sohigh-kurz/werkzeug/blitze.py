"""blitze.py <video> : zählt Helligkeitsblitze je Bildfeld (Paare gegenläufiger Sprünge ab 10 % Leuchtdichte, dunkler Teil unter 80 %) und Rotblitze.
Grenze: höchstens drei Blitze in einer Sekunde auf mehr als einem Viertel des Bildes."""
import subprocess, sys
import numpy as np
B, H = 36, 64
r = subprocess.run(["ffmpeg", "-nostdin", "-loglevel", "error", "-i", sys.argv[1], "-vf", f"scale={B}:{H}:flags=area", "-pix_fmt", "rgb24", "-f", "rawvideo", "-"], capture_output=True).stdout
X = np.frombuffer(r, np.uint8).reshape(-1, H, B, 3).astype(np.float32) / 255
L = np.where(X <= .04045, X / 12.92, ((X + .055) / 1.055) ** 2.4); Y = L @ np.array([.2126, .7152, .0722], np.float32)
R = np.maximum(0, L[..., 0] - L[..., 1] - L[..., 2]); satt = L[..., 0] / np.maximum(1e-4, L.sum(-1)) >= .8
def wechsel(W, schwelle, ok):
    """je Feld: Zeitpunkte, an denen ein Sprung ab `schwelle` in Gegenrichtung zum vorigen vollendet ist"""
    n, h, b = W.shape; W = W.reshape(n, -1); ok = ok.reshape(n, -1); aus = np.zeros(W.shape, bool); tief = W[0].copy(); hoch = W[0].copy(); ri = np.zeros(W.shape[1], int); okk = ok[0].copy()
    for k in range(1, n):
        w = W[k]; tief = np.minimum(tief, w); hoch = np.maximum(hoch, w); okk |= ok[k]
        rauf = (w - tief >= schwelle) & (ri <= 0) & (tief < .8) & okk; runter = (hoch - w >= schwelle) & (ri >= 0) & (w < .8) & okk
        aus[k] = rauf | runter; ri = np.where(rauf, 1, np.where(runter, -1, ri)); hoch = np.where(aus[k], w, hoch); tief = np.where(aus[k], w, tief); hoch = np.where(ri == 1, np.maximum(hoch, w), hoch); tief = np.where(ri == -1, np.minimum(tief, w), tief); okk = np.where(aus[k], ok[k], okk)
    return aus
for name, W, s, ok in (("hell", Y, .10, np.ones(Y.shape, bool)), ("rot", R, 20 / 320, satt)):
    A = wechsel(W, s, ok); K = np.cumsum(np.vstack([np.zeros((1, A.shape[1]), int), A]), 0); n = len(A)
    F = np.array([((K[k] - K[max(0, k - 30)]) // 2 > 3).mean() for k in range(1, n + 1)]); M = np.array([np.sort((K[k] - K[max(0, k - 30)]) // 2)[-A.shape[1] // 4] for k in range(1, n + 1)])
    print(f"{name}: größter Bildanteil mit mehr als drei Blitzen je Sekunde {F.max() * 100:.1f} % bei {F.argmax() / 30:.2f} s; auf einem Viertel des Bildes höchstens {M.max()} Blitze je Sekunde (bei {M.argmax() / 30:.2f} s)", "-> ZU VIEL" if F.max() > .25 else "-> in Ordnung")
    if len(sys.argv) > 2:                                             # zweites Argument: build/plan.json -> höchste Werte je Einstellung
        import json; P = json.load(open(sys.argv[2]))["bilder"]; w = sorted(((F[b[2]:b[3]].max() * 100, b[0]) for b in P), reverse=True)[:8]; print("   je Einstellung:", ", ".join(f"{k} {v:.0f} %" for v, k in w))
