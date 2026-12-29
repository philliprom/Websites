"""Setzt den Erzähler (Stimme B) und die beiden anderen Männer zu EINER Aufnahme zusammen -> <aus.wav> + <aus>.json, danach zeit.py.

  WERKZEUG=<ordner> PROJEKT=<dieser ordner> zn/bin/python dialog.py <plan.json> <aus.wav>
  … dialog.py worte <aufnahme.wav> "<gesprochener Text>"      -> <aufnahme>.json mit den Wortzeiten (für dehn_satz.py)
plan.json: {"erzaehler": {"datei": "n.wav", "vorsatz": "…", "dazwischen": {"l05": "vom Erzähler mitgesprochene fremde Zeile, fällt weg", …}, "nachsatz": "…"}, "er": {"datei": "er.wav", "text": "…"}, "huber": {"datei": "h.wav", "text": "…"}}
Geschnitten wird nur in den Sprechpausen. LUECKE ist die Stille zwischen zwei Sprechern: im Streit fallen sie sich fast ins Wort, vor den Wendungen steht ein Atemzug.
Jede fremde Zeile bekommt den Pegel des Erzählers (er: 1 dB mehr, weil er schreit). Die Stimmen selbst bleiben unverändert.
"""
import json
import os
import sys

import numpy as np
import soundfile as sf
from scipy.ndimage import uniform_filter1d
from scipy.signal import butter, resample_poly, sosfilt

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.join(HERE, "..", "alte-akten-dschungel", "stimme", "werkzeug")]
import story as ST  # noqa: E402

SR = 48000
LUECKE = dict(l05=.12, l06=.17, l07=.12, l08=.21, l09=.16, l14=.14, l15=.19, l17=.09, l18=.18, l22=.13, l23=.16, l28=.19, l29=.27, l31=.29)     # Stille vor dieser Zeile (s)
PEGEL = dict(er=1., huber=0.)                                                                                                              # dB gegen den Erzähler


def laden(p):
    x, sr = sf.read(p, dtype="float64"); x = x.mean(1) if x.ndim > 1 else x; g = np.gcd(sr, SR); return resample_poly(x, SR // g, sr // g) if sr != SR else x


def pegel(x):
    """K-bewerteter Pegel der gesprochenen Stellen (dB)"""
    y = sosfilt(butter(2, 90, "highpass", fs=SR, output="sos"), x); y = y + .58 * sosfilt(butter(1, 1800, "highpass", fs=SR, output="sos"), y); e = np.maximum(uniform_filter1d(y ** 2, int(.2 * SR), mode="constant"), 0)[::480]; return 10 * np.log10(np.mean(e[e > .06 * e.max()]))


def grenzen(x, a, b, davor, danach):
    """Anfang und Ende so weit nach außen, bis wirklich Stille ist, höchstens bis zum leisesten Punkt der Nachbarpause (davor, danach: Zeiten der Nachbarlaute)"""
    e = np.sqrt(np.maximum(uniform_filter1d(x ** 2, 960, mode="constant"), 0))[::240]; g = .022 * np.percentile(e, 97); i, j = int(a * 200), int(b * 200); u, v = int(max(davor, a - .30) * 200), int(min(danach, b + .40) * 200)
    if i > u: u += int(np.argmin(e[u:i + 1]))
    if v > j: v = j + int(np.argmin(e[j:v + 1]))
    while i > u and (e[max(0, i - 5):i] > g).any(): i -= 1
    while j < v and j < len(e) - 1 and (e[j:j + 6] > g).any(): j += 1
    return i / 200, j / 200


def stueck(x, a, b, f=(.006, .030)):
    y = x[int(a * SR):int(b * SR)].copy(); n, m = int(f[0] * SR), int(f[1] * SR); y[:n] *= np.linspace(0, 1, n); y[-m:] *= np.linspace(1, 0, m); return y


def zeiten(P, x, text):
    """[[Wort, erster Laut, letzter Laut] …] aus der Lauterkennung"""
    w = [[q, None, None] for q in text.split()]; P.zeile(resample_poly(x, 1, 3).astype(np.float32), text); assert len(P.woerter) == len(w), (len(P.woerter), len(w))
    for wi, _, _, t in P.zeiten: w[wi][1] = t if w[wi][1] is None else w[wi][1]; w[wi][2] = t
    fehlt = [q[0] for q in w if q[1] is None]
    for i, q in enumerate(w):
        if q[1] is None: q[1] = q[2] = (w[i - 1][2] if i else 0) + .06
    for i in range(1, len(w)): w[i][1] = max(w[i][1], w[i - 1][2] + .02); w[i][2] = max(w[i][2], w[i][1])
    if fehlt: print("nicht gehört:", fehlt)
    return [[q, round(float(a), 3), round(float(b), 3)] for q, a, b in w]


def main():
    from aussprache import Pruefer
    P = Pruefer()
    if sys.argv[1] == "worte": json.dump(dict(art="laute", woerter=zeiten(P, laden(sys.argv[2]), sys.argv[3])), open(os.path.splitext(sys.argv[2])[0] + ".json", "w"), ensure_ascii=False); return
    plan = json.load(open(sys.argv[1], encoding="utf8")); basis = os.path.dirname(os.path.abspath(sys.argv[1])); pf = lambda p: p if os.path.isabs(p) else os.path.join(basis, p); NZ = [i for i in ST.IDS if i not in ST.FREMD]
    E = plan["erzaehler"]; n = laden(pf(E["datei"])); vor, nach = len(E["vorsatz"].split()), len(E["nachsatz"].split()); M = E.get("dazwischen", {}); T_ = [(i, ST.SAY[i] if i in NZ else M[i]) for i in ST.IDS if i in NZ or i in M]; W = zeiten(P, n, " ".join([E["vorsatz"], *(t for _, t in T_), E["nachsatz"]])); soll = pegel(n)
    Q = {}; k = vor
    for i, t_ in T_:
        c = len(t_.split())
        if i in NZ: Q[i] = (n, W[k:k + c], W[k - 1][2], W[k + c][1], 0.)
        k += c
    for r in ("er", "huber"):
        R = plan[r]; x = laden(pf(R["datei"])); w = zeiten(P, x, R["text"]); los = 0
        for z in [i for i in ST.IDS if ST.WER.get(i) == r]:
            T = ST.SAY[z].split(); a = next(i for i in range(los, len(w)) if [q[0].strip(".,!?").lower() for q in w[i:i + len(T)]] == [q.strip(".,!?").lower() for q in T]); los = a + len(T); u, v = (w[a - 1][2] if a else 0.), (w[los][1] if los < len(w) else len(x) / SR)
            y = x[int(max(0, w[a][1] - .05) * SR):int((w[los - 1][2] + .08) * SR)]; Q[z] = (x, [[s, *q[1:]] for s, q in zip(T, w[a:los])], u, v, soll + PEGEL[r] - pegel(y))
    # Blöcke: aufeinanderfolgende Erzählerzeilen bleiben am Stück, so wie gesprochen
    B = []
    for i in ST.IDS:
        if B and i not in ST.FREMD and B[-1][-1] not in ST.FREMD: B[-1].append(i)
        else: B.append([i])
    aus, worte, t = [], [], 0.
    for z in B:
        x, w0, davor, _, g = Q[z[0]]; w1, danach = Q[z[-1]][1], Q[z[-1]][3]; a, b = grenzen(x, w0[0][1], w1[-1][2], davor, danach); erst, letzt = z[0] == ST.IDS[0], z[-1] == ST.IDS[-1]
        if not erst: aus.append(np.zeros(int(LUECKE[z[0]] * SR))); t += len(aus[-1]) / SR
        if erst: a = 0.                                                              # Vorsatz bleibt davor stehen, zeit.py schneidet ihn ab
        y = stueck(x, a, b) * 10 ** (g / 20); aus.append(y)
        if erst: worte += [[q[0], q[1], q[2]] for q in W[:vor]]
        for i in z: worte += [[s, round(u - a + t, 3), round(v - a + t, 3)] for s, u, v in Q[i][1]]
        print(f"{z[0]}–{z[-1]} {ST.WER.get(z[0], 'Erzähler'):9s} {a:6.2f}–{b:6.2f} s, Pegel {g:+.1f} dB, beginnt bei {t:.2f}"); t += len(y) / SR
    # Nachsatz des Erzählers ganz hinten
    a, _ = grenzen(n, W[-nach][1], W[-1][2], W[-nach - 1][2], len(n) / SR); aus.append(np.zeros(int(.40 * SR))); t += len(aus[-1]) / SR; worte += [[q[0], round(q[1] - a + t, 3), round(q[2] - a + t, 3)] for q in W[-nach:]]; aus.append(stueck(n, a, len(n) / SR))
    x = np.concatenate(aus); m = np.abs(x).max(); x = x * (.95 / m) if m > .95 else x; sf.write(sys.argv[2], x.astype(np.float32), SR, subtype="FLOAT"); json.dump(dict(art="laute", vorsatz=vor, nachsatz=nach, woerter=worte), open(os.path.splitext(sys.argv[2])[0] + ".json", "w"), ensure_ascii=False); print(f"{len(worte)} Wörter, {len(x) / SR:.2f} s")


if __name__ == "__main__":
    main()
