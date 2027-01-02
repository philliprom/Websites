"""blitzkarte.py <video> <t_ende>: wo im Bild blitzt es in der Sekunde vor t_ende, und wie läuft die Helligkeit dort?"""
import subprocess, sys
import numpy as np
B, H = 36, 64
t1 = float(sys.argv[2]); t0 = max(0, t1 - 1.2)
r = subprocess.run(["ffmpeg", "-nostdin", "-loglevel", "error", "-ss", f"{t0:.3f}", "-i", sys.argv[1], "-t", "1.3", "-vf", f"scale={B}:{H}:flags=area", "-pix_fmt", "rgb24", "-f", "rawvideo", "-"], capture_output=True).stdout
X = np.frombuffer(r, np.uint8).reshape(-1, H, B, 3).astype(np.float32) / 255
L = np.where(X <= .04045, X / 12.92, ((X + .055) / 1.055) ** 2.4); Y = L @ np.array([.2126, .7152, .0722], np.float32)
def wechsel(W, s):
    n, h, b = W.shape; W = W.reshape(n, -1); aus = np.zeros(W.shape, bool); tief = W[0].copy(); hoch = W[0].copy(); ri = np.zeros(W.shape[1], int)
    for k in range(1, n):
        w = W[k]; tief = np.minimum(tief, w); hoch = np.maximum(hoch, w)
        rauf = (w - tief >= s) & (ri <= 0) & (tief < .8); runter = (hoch - w >= s) & (ri >= 0) & (w < .8)
        aus[k] = rauf | runter; ri = np.where(rauf, 1, np.where(runter, -1, ri)); hoch = np.where(aus[k], w, hoch); tief = np.where(aus[k], w, tief); hoch = np.where(ri == 1, np.maximum(hoch, w), hoch); tief = np.where(ri == -1, np.minimum(tief, w), tief)
    return aus
A = wechsel(Y, .10); K = A.sum(0).reshape(H, B)
print("Blitze je Feld (Zeilen = Höhe, je 2 Felder):")
for y in range(0, H, 3):
    print(f"{y*30:5d}", "".join(str(min(9, int(v))) if v else "." for v in K[y]))
print("Wechsel je Bild (Anteil):", " ".join(f"{t0 + k/30:.2f}:{A[k].mean()*100:.0f}" for k in range(len(A)) if A[k].mean() > .02))
