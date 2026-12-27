"""Schnittplan aus der Zeitleiste: build/plan.json (welches Bild von wann bis wann) und build/laut.npy (Lautstärke für die Münder).

  vx/bin/python schnittplan.py
Bildnummern zählen 30 je Sekunde. Jede Einstellung beginnt auf einer geraden Nummer, damit zuerst nur jedes zweite Bild gerechnet werden kann
(15 Bilder je Sekunde, vollständiges Video) und die Zwischenbilder danach."""
import json
import os

import numpy as np
import soundfile as sf
from scipy.ndimage import uniform_filter1d

from einstellungen import PLAN

HIER = os.path.dirname(os.path.abspath(__file__))
FPS, VOR, SCHLUSS = 30, .06, .22                         # Bild kommt 60 ms vor dem Wort; Schlussbild .22 s nach dem letzten Wort
NACH = {"v08": .10}                                      # {Bild: s} beginnt so lange nach dem Ende des Wortes davor


def main():
    J = json.load(open(HIER + "/timeline.json")); Z = J["zeilen"]; W = [(i, k, *w) for i in sorted(Z) for k, w in enumerate(Z[i]["woerter"])]; nr = {(i, k): n for n, (i, k, *_) in enumerate(W)}
    A = []
    for sid, welt, zeile, wort in PLAN:
        if zeile == "ENDE": t = W[-1][4] + SCHLUSS
        else:
            n = nr[zeile, wort]; a = W[n][3]; e = W[n - 1][4] if n else 0.
            t = 0. if n == 0 else e + NACH[sid] if sid in NACH else max(a - VOR, min(a, e - .02) if a - e < .10 else a - max(VOR, .35 * (a - e)))
        A.append((sid, welt, 2 * round(t * FPS / 2)))
    ende = 2 * int(np.ceil(J["dauer"] * FPS / 2)); B = [(s, w, a, (A[i + 1][2] if i + 1 < len(A) else ende)) for i, (s, w, a) in enumerate(A)]
    assert all(e - a >= 6 for _, _, a, e in B), [b for b in B if b[3] - b[2] < 6]
    json.dump(dict(fps=FPS, ende=ende, bilder=B, start={s: a / FPS for s, _, a, _ in B}, dauer={s: (e - a) / FPS for s, _, a, e in B}), open(HIER + "/build/plan.json", "w"))
    x, sr = sf.read(HIER + "/build/stimme.wav"); x = x if x.ndim == 1 else x.mean(1); r = np.sqrt(np.maximum(uniform_filter1d(x ** 2, int(.028 * sr)), 0)); n = int(len(x) / sr * 60); q = r[(np.arange(n) * sr / 60).astype(int)]
    q = np.clip(q / np.percentile(q[q > .02 * q.max()], 92), 0, 1.1) ** .65; q[q < .16] = 0
    for i in range(1, n): q[i] = max(q[i], q[i - 1] - .20)                                                  # Mund geht schnell auf, etwas weicher zu
    np.save(HIER + "/build/laut.npy", q.astype(np.float32))
    D = np.array([(e - a) / FPS for _, _, a, e in B]); print(len(B), "Einstellungen,", ende, "Bilder,", round(ende / FPS, 2), "s; im Mittel", round(D.mean(), 2), "s, kürzeste", [(s, round((e - a) / FPS, 2)) for s, _, a, e in sorted(B, key=lambda b: b[3] - b[2])[:6]], "längste", [(s, round((e - a) / FPS, 2)) for s, _, a, e in sorted(B, key=lambda b: b[2] - b[3])[:6]])
    for w in dict.fromkeys(b[1] for b in B): print(f"  {w}: {sum(e - a for _, v, a, e in B if v == w)} Bilder")


if __name__ == "__main__":
    main()
