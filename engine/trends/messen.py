"""messen.py <ordner>: Schnitte, Bewegung, Pausenpegel (Musik ja/nein), Lautheit, Tonhöhe des Sprechers"""
import json
import os
import sys

import cv2
import numpy as np
import parselmouth
import soundfile as sf

d = sys.argv[1]; v = cv2.VideoCapture(d + "/video.mp4"); fps = v.get(5); alt = None; D = []; H = []
while True:
    ok, f = v.read()
    if not ok: break
    g = cv2.resize(f, (72, 128), interpolation=cv2.INTER_AREA).astype(np.float32); h = cv2.calcHist([cv2.cvtColor(g.astype(np.uint8), cv2.COLOR_BGR2HSV)], [0, 1, 2], None, [12, 6, 6], [0, 180, 0, 256, 0, 256]).ravel(); h /= h.sum()
    if alt is not None: D.append(np.abs(g - alt).mean()); H.append(np.abs(h - ah).sum() / 2)
    alt, ah = g, h
D, H = np.array(D), np.array(H); med = np.array([np.median(D[max(0, i - 8):i + 9]) for i in range(len(D))])
C = [i for i in range(1, len(D) - 1) if D[i] > max(9, 3.5 * med[i]) and D[i] == D[max(0, i - 4):i + 5].max()]
L = np.diff([0] + C + [len(D)]) / fps
a, sr = sf.read(d + "/ton.wav", dtype="float32"); W = json.load(open(d + "/worte.json")) if os.path.exists(d + "/worte.json") else []
e = lambda x: 10 * np.log10(np.mean(x ** 2) + 1e-12); P = [e(a[int(W[i][2] * sr) + 800:int(W[i + 1][1] * sr) - 800]) for i in range(len(W) - 1) if W[i + 1][1] - W[i][2] > .22]
S = [e(a[int(w[1] * sr):int(w[2] * sr)]) for w in W if w[2] > w[1]]
f0 = parselmouth.Sound(a.astype(float), sr).to_pitch_ac(time_step=.01, pitch_floor=65, pitch_ceiling=400).selected_array["frequency"]; f0 = f0[f0 > 0]
print(f"{os.path.basename(d)[:34]:34s} {len(D)/fps:5.1f}s | {len(C)+1:3d} Bilder, Schnitt alle {np.mean(L):.2f}s (Median {np.median(L):.2f}, längste {L.max():.1f}) | Bewegung zwischen Schnitten {np.median(D):.2f} | Pausen {np.median(P) if P else 0:.0f} dB, Stimme {np.median(S) if S else 0:.0f} dB, {len(P)} Pausen | Ton {np.percentile(f0,10):.0f}/{np.median(f0):.0f}/{np.percentile(f0,90):.0f} Hz | {len(W)} Wörter")
