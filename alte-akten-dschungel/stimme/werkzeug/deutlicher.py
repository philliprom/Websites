"""Macht einzelne Wörter der fertigen Erzählung deutlicher, ohne dass sich sonst etwas verschiebt.

  vx/bin/python deutlicher.py <ein.wav> <ein.json> <aus.wav> <aus.json> <stelle> …

Eine Stelle ist entweder
  absatz:<wort davor>:<wort>:<ms>            kleiner Stimmabsatz vor einem Wort mit Vokal am Anfang („reichst ihr“ klang wie „reichst dir“):
                                             Lücke, ein leiser Knarrpuls wie beim echten Knacklaut, harter Einsatz, der Vokal ein Drittel länger
  laenger:<wort davor>:<wort>:<faktor>       der stimmhafte Teil des Wortes wird gedehnt („vor Schreck“ klang wie „verschreckt“)
Den Platz dafür gibt die nächste ruhige Stelle von mindestens 0,12 s her, danach stimmen alle Wortzeiten wieder. Das Wasserzeichen bleibt erhalten.
"""
import json
import os
import sys

import numpy as np
import parselmouth
import soundfile as sf

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import dehn_satz as D  # noqa: E402

rein = lambda w: w.strip(".,!?:;„“").lower()  # noqa: E731


def main():
    D.STRECKER = D.bibliothek()
    ein, ej, aus, aj = sys.argv[1:5]
    x, sr = sf.read(ein, dtype="float32")
    K = json.load(open(ej))
    W = K["woerter"]
    laenge = len(x)
    for stelle in sys.argv[5:]:
        art, davor, wort, mass = stelle.split(":")
        i = next(k for k in range(1, len(W)) if rein(W[k][0]) == rein(wort) and rein(W[k - 1][0]) == rein(davor))
        p = parselmouth.Sound(x[int((W[i][1] - .3) * sr):int((W[i][2] + .3) * sr)].astype("float64"), sr).to_pitch_ac(.002, 65, voicing_threshold=.3, pitch_ceiling=300)
        T, F = p.xs() + W[i][1] - .3, p.selected_array["frequency"]
        if art == "absatz":
            c = int(next(t for t, f in zip(T, F) if f > 0 and t >= W[i][1] - .035) * sr)      # hier setzt der Vokal ein
            links = x[:c - int(.003 * sr)].copy()
            f, m = int(.004 * sr), int(.002 * sr)
            links[-f:] *= np.linspace(1, 0, f)
            e_ = int((W[i][2] + .027) * sr)
            v = x[c + int(.016 * sr):e_].copy()                                         # weicher Anlauf weg
            z = D.dehnen(np.concatenate([np.zeros(2400, "f"), v, x[e_:e_ + 2400]]), sr, 1.3)
            q = z[3120:3120 + int(len(v) * 1.3)].copy()
            q[-f:] = q[-f:] * np.linspace(1, 0, f) + v[-f:] * np.linspace(0, 1, f)
            q[:m] *= np.linspace(0, 1, m)
            luecke = np.random.default_rng(5).normal(0, 10 ** (-62 / 20), int(float(mass) / 1000 * sr)).astype("f")
            T0, a = int(sr / max(80, F[np.argmin(abs(T - c / sr - .02))])), c + int(.030 * sr)
            o = len(luecke) - int(1.9 * T0)
            luecke[o:o + T0] += x[a:a + T0] * np.hanning(T0) * .6                        # Knarrpuls
            y = np.concatenate([links, luecke, q, x[e_:]])
            grenze, dazu = c, len(y) - len(x)
        else:
            m = [t for t, f in zip(T, F) if f > 0 and W[i][1] - .02 <= t <= W[i][2] + .03]
            u, v = int(m[0] * sr), int(m[-1] * sr)
            z = D.dehnen(np.concatenate([x[u - 2400:u], x[u:v], x[v:v + 2400]]), sr, float(mass))
            k = int(2400 * float(mass))
            z = z[k:len(z) - k].copy()
            f = int(.004 * sr)
            z[:f] = z[:f] * np.linspace(0, 1, f) + x[u:u + f] * np.linspace(1, 0, f)
            z[-f:] = z[-f:] * np.linspace(1, 0, f) + x[v - f:v] * np.linspace(0, 1, f)
            y = np.concatenate([x[:u], z, x[v:]])
            grenze, dazu = u, len(y) - len(x)
        e = 10 * np.log10(np.convolve(y ** 2, np.ones(int(.01 * sr)) / int(.01 * sr), "same") + 1e-12)
        for k in range(i + 1, len(W)):                                                    # nächste ruhige Stelle suchen, dort gleich viel herausnehmen
            a, b = W[k - 1][2] + dazu / sr + .06, W[k][1] + dazu / sr - .05
            if b - a > dazu / sr + .03:
                break
        g = int(.008 * sr)
        lagen = np.arange(int(a * sr) + g, int(b * sr) - dazu - g, 24)
        o = min(lagen, key=lambda q: e[q - g:q + g].max() + e[q + dazu - g:q + dazu + g].max())
        r = np.linspace(0, 1, 2 * g)
        mitte = y[o - g:o + g] * np.sqrt(1 - r) + y[o + dazu - g:o + dazu + g] * np.sqrt(r)
        x = np.concatenate([y[:o - g], mitte, y[o + dazu + g:]]).astype("f")
        d = dazu / sr
        if art == "absatz":
            W[i][1] = round(W[i][1] + d, 3)
        W[i][2] = round(W[i][2] + d, 3)
        for w in W[i + 1:k]:
            w[1], w[2] = round(w[1] + d, 3), round(w[2] + d, 3)
        print(f"{stelle}: ab {grenze / sr:.3f} s {d * 1000:+.0f} ms, zurückgeholt bei {o / sr:.2f} s vor „{W[k][0]}“")
    assert len(x) == laenge
    sf.write(aus, x, sr, subtype="PCM_16")
    json.dump(K, open(aj, "w"), ensure_ascii=False)


if __name__ == "__main__":
    main()
