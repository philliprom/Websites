"""Nummeriertes Hörproben-Video im roten Stil: hoervideo.py <auswahl.json> <teil> <teile>  (Einzelbilder), hoervideo.py <auswahl.json> ton  (Tonspur)."""
import json, os, subprocess, sys
import cv2, numpy as np, soundfile as sf
P5 = "/home/user/Websites/alte-akten-blackout"; sys.path.insert(0, P5)
import grafik as G
H = os.environ.get("ORDNER", os.environ["WERKZEUG"] + "/hoerproben"); FPS = 30; VOR, NACH = .55, .55; SR = 48000
A = json.load(open(sys.argv[1], encoding="utf8")); X = A["stimmen"]; t = 0.0
for a in X: a["ab"] = t; t += VOR + a["dauer"] + NACH
GES = t; N = int(GES * FPS); PEGEL = {}
def ton(a):
    x, sr = sf.read(a["laut"], dtype="float32"); return x.mean(1) if x.ndim > 1 else x
if sys.argv[2] == "ton":
    y = np.zeros(int(GES * SR) + SR // 10, np.float32)
    for a in X: x = ton(a); i = int((a["ab"] + VOR) * SR); y[i:i + len(x)] += x
    sf.write(H + "/ton.wav", y[:int(GES * SR)], SR); print("Ton", round(GES, 1), "s", N, "Bilder"); sys.exit()
teil, teile = int(sys.argv[2]), int(sys.argv[3]); os.makedirs(H + "/bilder", exist_ok=True); cv2.setNumThreads(1)
def rot(im, hell):
    g = cv2.cvtColor(im, cv2.COLOR_BGR2GRAY).astype(np.float32) / 255; g = np.clip((g - .03) * 1.1, 0, 1); f = np.stack([.03 + .95 * g ** .85, .01 + .22 * g ** 2.2, .02 + .24 * g ** 2.0], -1); return f * hell
@__import__("functools").lru_cache(3)
def grund(k):
    im = cv2.imread(f"{P5}/{X[k]['bild']}"); s = max(1240 / im.shape[1], 2200 / im.shape[0]); return rot(cv2.resize(im, None, fx=s, fy=s, interpolation=cv2.INTER_CUBIC), .50)
yy = np.linspace(-1, 1, G.BH)[:, None]; xx = np.linspace(-1, 1, G.BW)[None]; VIG = np.clip(1.08 - .50 * (xx ** 2 * .55 + yy ** 2 * .62), .25, 1)[..., None].astype(np.float32)
NUR = os.environ.get("NUR"); LISTE = [int(q) for q in open(NUR).read().split()] if NUR else range(N)
for i in LISTE[len(LISTE) * teil // teile:len(LISTE) * (teil + 1) // teile]:
    t = i / FPS; k = max(j for j, a in enumerate(X) if a["ab"] <= t + 1e-6); a = X[k]; tau = t - a["ab"]; ts = tau - VOR
    if k not in PEGEL: x = ton(a); w = SR // 60; PEGEL[k] = np.array([np.sqrt(np.mean(x[j * w:(j + 1) * w] ** 2) + 1e-9) for j in range(len(x) // w)])
    p = PEGEL[k]; b = grund(k); z = 1.0 + .05 * tau / (a["dauer"] + VOR + NACH); hb, wb = b.shape[:2]; cw, ch = G.BW / z, G.BH / z
    M = np.float32([[z, 0, -(wb - cw) / 2 * z], [0, z, -(hb - ch) / 2 * z]]); f = cv2.warpAffine(b, M, (G.BW, G.BH), flags=cv2.INTER_LINEAR) * VIG * 255
    l = G.Lage(f, None)
    G.kreis(l, G.LINKS + 12, 316, 9, G.HELLROT, .9, -1, .5); l.setze(G.text(os.environ.get("TITEL", "ALTE AKTEN · HÖRPROBEN"), "mono", 27, G.CREME, 1.2), G.LINKS + 8, 316, 1, .92, "lm")
    l.setze(G.kasten("BISHER" if a["nr"] == 0 else "STIMME", 92, G.ROT), G.MITTE + 60, 430, 1, 1, "mm")
    s = 1 + .9 * (1 - G.ease_out(tau / G.SLAM)); l.setze(G.text(str(a["nr"]), "anton", 430, G.CREME, 1.0), G.MITTE + 60, 700, s, G.clip01(tau / .06), "mm")
    if tau > .22: l.setze(G.kasten(a["text"], G.passend("anton", 74, a["text"], 760)), G.MITTE + 60, 985, 1 + .12 * (1 - G.ease_out((tau - .22) / .1)), 1, "mm")
    W = a["woerter"]; grp, akt = [], []                                                                    # Untertitel: bis drei Wörter, Satzende trennt
    for w in W:
        akt.append(w)
        if w[0][-1] in ".?!:," or len(akt) == 3 or sum(len(q[0]) for q in akt) > 17: grp.append(akt); akt = []
    if akt: grp.append(akt)
    for j, g in enumerate(grp):
        if g[0][1] - .04 <= ts < (grp[j + 1][0][1] - .04 if j + 1 < len(grp) else g[-1][2] + .35):
            fo = G.F("anton", 72); br = [fo.getlength(q[0].strip(".,:?!").upper()) for q in g]; ges = sum(br) + 22 * (len(g) - 1); kk = min(1, 860 / ges); x = G.MITTE + 60 - ges * kk / 2
            for q, wb_ in zip(g, br):
                u = q[0].strip(".,:").upper(); an = q[1] - .03 <= ts < q[2]
                l.setze(G.kasten(u, 72, G.ROT, G.CREME, "anton", 255, .16, .15) if an else G.text(u, "anton", 72, G.CREME, 1.0, 5), x + wb_ * kk / 2, 1150, kk * (1.04 if an else 1), 1, "mm"); x += (wb_ + 22) * kk
    for j in range(41):                                                                                    # Pegel läuft mit der Stimme
        q = int((ts - abs(j - 20) * .022) * 60); v = (p[q] / (np.percentile(p, 97) + 1e-6)) if 0 <= q < len(p) and ts > 0 else 0; h = 6 + 92 * min(1, v) * (1 - .55 * abs(j - 20) / 20); xb = G.MITTE + 60 + (j - 20) * 19
        cv2.rectangle(f, (int(xb - 6), int(1330 - h)), (int(xb + 6), int(1330 + h)), (250, 61, 51) if v > .05 else (115, 15, 18), -1)
    for j, b_ in enumerate(X):                                                                             # welche Probe läuft
        xb = G.MITTE + 60 + (j - (len(X) - 1) / 2) * 84; an = j == k; G.kreis(l, xb, 1520, 30, G.ROT if an else (60, 8, 12), 1, -1); l.setze(G.text(str(b_["nr"]), "anton", 34, G.CREME, .6), xb, 1520, 1, 1 if an else .6, "mm")
    if tau < .13: f = f * (1 - .75 * (1 - tau / .13)) + np.float32([237, 56, 51]) * .75 * (1 - tau / .13)     # Aufflackern beim Wechsel
    f = f + np.random.default_rng(i).normal(0, 3, (G.BH, G.BW, 1)).astype(np.float32)
    ok = cv2.imwrite(f"{H}/bilder/f_{i:05d}.jpg", np.clip(f, 0, 255)[..., ::-1].astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, 90]); assert ok, "Bild nicht geschrieben (Speicher voll?)"
print("Teil", teil, "fertig")
