"""Setzt den Erzähler (Stimme B) und alle Figuren zu EINER Aufnahme zusammen -> <aus.wav> + <aus>.json, danach zeit.py.

  WERKZEUG=<ordner> PROJEKT=<dieser ordner> zn/bin/python dialog.py <plan.json> <aus.wav>
  … dialog.py worte <aufnahme.wav> "<gesprochener Text>"      -> <aufnahme>.json mit den Wortzeiten (für dehn_satz.py)
plan.json: {"erzaehler": {"datei": "n.wav", "vorsatz": "…", "dazwischen": {"l03": "vom Erzähler mitgesprochene fremde Zeile, fällt weg", …}, "nachsatz": "…"},
            "neu": {"datei": "neu1.wav", "text": "ganzer Text der Aufnahme"}, …, "menge": {"stimmen": [{"datei": "ex1.wav", "text": "…"}, …], "takt": .52, "frage": 1}}
Geschnitten wird nur in den Sprechpausen. LUECKE ist die Stille zwischen zwei Sprechern: Schlagabtausch, sie fallen sich fast ins Wort; vor den Pointen steht ein Atemzug.
Jede fremde Zeile bekommt den Pegel des Erzählers plus PEGEL. Die Stimmen selbst bleiben unverändert. Die Menge ist ein Chor aus mehreren Figurenstimmen,
Wort für Wort übereinandergelegt (chor).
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
LUECKE = dict(l03=.11, l04=.10, l05=.10, l06=.08, l08=.09, l09=.10, l10=.09, l11=.11, l12=.08, l13=.07, l14=.10, l15=.11, l17=.13, l18=.05, l19=.09, l20=.14, l21=.13, l25=.09, l26=.06, l27=.10, l28=.09, l29=.10, l31=.13, l32=.14, l35=.12, l36=.11, l38=.18)     # Stille vor dieser Zeile (s)
PEGEL = dict(neu=0., alt=0., ex=.8, menge=1., teen=.6, frau=.6, uwe=.8, zz=0.)                       # dB gegen den Erzähler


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


def nackt(q): return q.strip(".,!?…„“").lower()


def chor(P, R, pf, worte=("Drei!", "Zwei!", "Eins!", "Eins?", "Eins!")):
    """mehrere Stimmen rufen gemeinsam: jedes Wort einzeln aus jeder Aufnahme, Anfänge auf denselben Takt gelegt (wenige ms Streuung, wie echte Leute); das fragende „Eins?“ ruft nur eine"""
    q = np.random.default_rng(4); takt = R.get("takt", .52); B = [.10 + takt * k + (.24 if k > 3 else .12 if k > 2 else 0.) for k in range(len(worte))]; aus = np.zeros(int((B[-1] + 1.6) * SR)); E = [0.] * len(worte)
    for s, S in enumerate(R["stimmen"]):
        x = laden(pf(S["datei"])); w = zeiten(P, x, S["text"]); x = x * 10 ** ((-20. - pegel(x)) / 20); a = next(i for i in range(len(w)) if [nackt(v[0]) for v in w[i:i + len(worte)]] == [nackt(v) for v in worte])
        for k in range(len(worte)):
            if k == 3 and s != R.get("frage", 0): continue
            u, v = grenzen(x, w[a + k][1], w[a + k][2], w[a + k - 1][2] if a + k else 0., w[a + k + 1][1] if a + k + 1 < len(w) else len(x) / SR); y = stueck(x, u, v, (.004, .040)) * (1.35 if k == 3 else 1 / len(R["stimmen"]) ** .5) * (1.25 if s == 0 else 1.); t = B[k] - min(.08, w[a + k][1] - u) + (0 if s == 0 else q.uniform(-.012, .030)); i = max(0, int(t * SR)); y = y[:len(aus) - i]; aus[i:i + len(y)] += y; E[k] = max(E[k], B[k] + w[a + k][2] - w[a + k][1])
    print("Chor:", [round(b, 2) for b in B], [round(e, 2) for e in E]); return aus, [[t, round(b, 3), round(min(e, B[k + 1] - .03 if k + 1 < len(B) else 9.), 3)] for k, (t, b, e) in enumerate(zip(worte, B, E))]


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
    # einzelne Erzählersätze aus einer anderen Fassung derselben Stimme, wenn dort ein Wort klarer gesprochen ist: {"l12": {"datei": "v5.wav", "worte": "v5.json"}}
    for z, R in plan.get("ersatz", {}).items():
        x = laden(pf(R["datei"])); w = json.load(open(pf(R["worte"]), encoding="utf8"))["woerter"]; T = ST.SAY[z].split(); a = next(i for i in range(len(w)) if [nackt(q[0]) for q in w[i:i + len(T)]] == [nackt(q) for q in T]); b = a + len(T)
        s = lambda y, W_: pegel(y[int(max(0, W_[0][1] - .05) * SR):int((W_[-1][2] + .08) * SR)]); Q[z] = (x, [[t_, *q[1:]] for t_, q in zip(T, w[a:b])], w[a - 1][2], w[b][1], s(n, Q[z][1]) - s(x, w[a:b]))
    for r in dict.fromkeys(ST.WER.values()):
        R = plan[r]; x, w = chor(P, R, pf) if "stimmen" in R else (lambda y: (y, zeiten(P, y, R["text"])))(laden(pf(R["datei"]))); los = 0
        for z in [i for i in ST.IDS if ST.WER.get(i) == r]:
            T = ST.SAY[z].split(); a = next(i for i in range(los, len(w)) if [nackt(q[0]) for q in w[i:i + len(T)]] == [nackt(q) for q in T]); los = a + len(T); u, v = (w[a - 1][2] if a else 0.), (w[los][1] if los < len(w) else len(x) / SR)
            y = x[int(max(0, w[a][1] - .05) * SR):int((w[los - 1][2] + .08) * SR)]; Q[z] = (x, [[s, *q[1:]] for s, q in zip(T, w[a:los])], u, v, soll + PEGEL[r] - pegel(y))
    # Blöcke: aufeinanderfolgende Erzählerzeilen bleiben am Stück, so wie gesprochen
    B = []
    for i in ST.IDS:
        if B and i not in ST.FREMD and B[-1][-1] not in ST.FREMD and not {i, B[-1][-1]} & set(plan.get("ersatz", {})): B[-1].append(i)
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
