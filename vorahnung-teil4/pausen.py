"""Lange Pausen in emotionalen Takes kürzen (Panik ist schnell): stille Stellen im Inneren eines Takes, die länger als
MAX s sind, auf MAX s verkürzen (Mitte heraus, 10-ms-Überblendung). Ränder bleiben (die trimmt timeline.py).
  <vx>/bin/python pausen.py id,id,...      (ändert tts_cache/<id>.wav; Originale liegen in tts_cache/emo/)
"""
import os
import sys

import numpy as np
import soundfile as sf

HERE = os.path.dirname(os.path.abspath(__file__))
MAX = 0.25
FR = 0.02


def kuerzen(w, sr):
    n = int(FR * sr)
    e = np.array([np.sqrt(np.mean(w[k:k + n] ** 2)) for k in range(0, len(w) - n, n)])
    still = e < e.max() * 0.06
    laut = np.where(~still)[0]
    a, b = laut[0], laut[-1]                     # nur innerhalb der Sprache
    teile, k, x = [], a, int(a * n)
    out = [w[:x]]
    while k <= b:
        if still[k]:
            j = k
            while j <= b and still[j]:
                j += 1
            dauer = (j - k) * FR
            if dauer > MAX:
                s0, s1 = k * n, j * n
                rest = int(MAX * sr)
                links, rechts = w[x:s0 + rest // 2], w[s1 - rest // 2:]
                f = int(0.01 * sr)
                ueber = links[-f:] * np.linspace(1, 0, f) + rechts[:f] * np.linspace(0, 1, f)
                out.append(links[:-f])
                out.append(ueber)
                w = np.concatenate([w[:0], rechts[f:]])  # Rest weiter bearbeiten
                return np.concatenate(out + [kuerzen_rest(w, sr)]), dauer - MAX
            k = j
        else:
            k += 1
    out.append(w[x:])
    return np.concatenate(out), 0.0


def kuerzen_rest(w, sr):
    try:
        r, _ = kuerzen(w, sr)
        return r
    except (IndexError, ValueError):
        return w


if __name__ == "__main__":
    for i in sys.argv[1].split(","):
        p = os.path.join(HERE, "tts_cache", f"{i}.wav")
        w, sr = sf.read(p, dtype="float32")
        if w.ndim > 1:
            w = w.mean(1)
        neu = kuerzen_rest(w, sr)
        sf.write(p, neu, sr)
        print(i, round(len(w) / sr, 2), "->", round(len(neu) / sr, 2))
