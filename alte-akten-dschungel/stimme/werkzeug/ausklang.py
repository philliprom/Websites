"""Ein abgehacktes Wort am Satzende darf ausklingen: Der letzte Laut wird gedehnt und weich ausgeblendet, alles danach rückt nach hinten.

  vx/bin/python ausklang.py <ein.wav> <ein.json> <aus.wav> <aus.json> <wort> [länge in s, sonst .12] [eng]

Gemeint ist das letzte Vorkommen des Wortes. Ohne „eng“ (Ende der Aufnahme): letzter stimmhafter Laut um das gemessene Wortende, danach 0,12 s Stille.
Mit „eng“ (der nächste Satz klebt daran): letzte 45 ms vor der leisesten Stelle zwischen den beiden Wörtern; die Atempause setzt danach zeit.py.
"""
import json
import os
import sys

import numpy as np
import parselmouth
import soundfile as sf

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import dehn_satz as D  # noqa: E402


def pegel(x, sr, a, b, s=.005):
    T = np.arange(a, b, s)
    return T, np.array([10 * np.log10(np.mean(x[int(t * sr):int((t + s) * sr)] ** 2) + 1e-12) for t in T])


def main():
    D.STRECKER = D.bibliothek()
    ein, ej, aus, aj, wort = sys.argv[1:6]
    soll = float(sys.argv[6]) if len(sys.argv) > 6 else .12
    eng = "eng" in sys.argv[7:]
    x, sr = sf.read(ein, dtype="float32")
    K = json.load(open(ej))
    W = K["woerter"]
    i = max(k for k, w in enumerate(W) if w[0].strip(".,!?:") == wort)
    e0 = W[i][2]
    if eng:
        T, R = pegel(x, sr, e0 - .03, W[i + 1][1] + .03)
        b = float(T[np.argmin(np.convolve(R, [1 / 3] * 3, "same")[1:-1]) + 1]) - .002
        a = b - .045
    else:
        T, R = pegel(x, sr, e0 - .12, e0 + .12)
        p = parselmouth.Sound(x[int((e0 - .4) * sr):int((e0 + .3) * sr)].astype("float64"), sr).to_pitch_ac(.005, 65, voicing_threshold=.35, pitch_ceiling=300)
        tt, ff = p.xs() + e0 - .4, p.selected_array["frequency"]
        a = b = [t for t, f in zip(tt, ff) if f > 0 and e0 - .06 <= t <= e0 + .09][-1]
        for t in reversed([q for q in tt if q <= b]):
            if ff[np.argmin(abs(tt - t))] <= 0:
                break
            a = t
        spitze = R[(T >= a) & (T <= b)].max()
        while R[np.argmin(abs(T - b))] < spitze - 8:
            b -= .005
    print(f"letzter Laut {a - e0:+.3f} bis {b - e0:+.3f} s um das gemessene Wortende")
    u, v, rand, ziel = int(a * sr), int(b * sr), int(.05 * sr), int(soll * sr)
    z, l = x[u - rand:v].copy(), v - u
    while l < ziel * .97:
        f = min(1.9, ziel / l)
        q = D.dehnen(np.concatenate([z[rand:], z[-l // 3:]]), sr, f)[:int(l * f)].copy()
        n = min(int(.004 * sr), len(q) // 4)
        q[:n] = q[:n] * np.linspace(0, 1, n) + z[rand:rand + n] * np.linspace(1, 0, n)
        z = np.concatenate([z[:rand], q])
        l = len(q)
    k = int(min(.09, soll * .7) * sr)
    z[-k:] *= .5 + .5 * np.cos(np.pi * np.arange(k) / k)
    r = x[v:].copy()
    n = int((.004 if eng else .01) * sr)
    r[:n] *= np.linspace(0, 1, n)
    y = np.concatenate([x[:u - rand], z, np.zeros(0 if eng else int(.12 * sr), "f"), r])
    d = (len(y) - len(x)) / sr
    W[i][2] = round(u / sr + l / sr - .02, 3)
    for w in W[i + 1:]:
        w[1], w[2] = round(w[1] + d, 3), round(w[2] + d, 3)
    sf.write(aus, y, sr, subtype="PCM_16")
    json.dump(K, open(aj, "w"), ensure_ascii=False)
    print(f"jetzt {l / sr:.3f} s lang, alles danach {d:.2f} s später:", W[i:i + 3])


if __name__ == "__main__":
    main()
