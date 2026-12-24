"""satzfarbe.py: klingt ein einzelner Satz anders als der Rest?  (findet den Wechsel in Fall 04 bei Sekunde 27, den stimmbild.py und
stimmfarbe.py nicht zeigen, weil sie über ganze Zeilen oder 10 Sekunden mitteln)

Klangfarbe = Spektrum jedes 20-ms-Schritts minus Mittel desselben Lauts im ganzen Text. Je Zeile: Abstand zum Rest in dB, Zufall
abgezogen (0,00 = kein Unterschied über den Zufall hinaus). Je Satzteil: Rangliste, 1 = übliche Abweichung.

  satzfarbe.py <projekt>:<ton.wav> …                         messen
  satzfarbe.py --angleichen l01,l02 <projekt>:<ton.wav>      Klangregler für diese Zeilen nach <projekt>/stimme/farbe.json schreiben (nutzt ton.py)
"""
import json, os, sys, warnings
warnings.filterwarnings("ignore")
HIER = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HIER]
import numpy as np
import stimmfarbe as SF
LAGEN = [(120, 300), (300, 600), (600, 1200), (1200, 2400), (2400, 4000), (4000, 7600)]


def lagen(d): return " ".join(f"{d[(SF.MITTE >= a) & (SF.MITTE < b)].mean():+5.1f}" for a, b in LAGEN)


def abstand(R, m):
    """(Unterschied je Band, Abstand ohne Zufall, Zufall²); nur jeder 6. Schritt zählt als unabhängig"""
    a, b = R[m], R[~m]; d = a.mean(0) - b.mean(0); r = (a.var(0) / (len(a) / 6) + b.var(0) / (len(b) / 6)).mean()
    return d, float(np.sqrt(max(0, (d ** 2).mean() - r))), float(r)


def zeilen(t, R, L):
    aus = {}
    for q, v in L.items():
        m = (t >= v["start"] - .05) & (t <= v["ende"] + .05)
        if m.sum() >= 20: aus[q] = abstand(R, m) + (v["start"],)
    return aus


def teile(t, R, L):
    T = []
    for q, v in L.items():
        a = None
        for w in v["woerter"]:
            a = w[1] if a is None else a
            if w[0][-1] in ".,:!?":
                m = (t >= a - .03) & (t <= w[2] + .03)
                if m.sum() >= 24: d = R[m].mean(0) - R[~m].mean(0); T.append((np.sqrt((d ** 2).mean() * m.sum()), q, a, w[2], w[0], d))
                a = None
    med = np.median([x[0] for x in T]); return sorted(((x[0] / med,) + x[1:] for x in T), key=lambda x: -x[0])


if __name__ == "__main__":
    import torch
    from aussprache import Pruefer
    arg = sys.argv[1:]; ziel = arg[1].split(",") if arg[0] == "--angleichen" else None; arg = arg[2:] if ziel else arg
    torch.set_num_threads(int(os.environ.get("THREADS", 2))); P = SF.einbauen(Pruefer())
    for x in arg:
        o, w = x.split(":", 1); L = json.load(open(o + "/timeline.json"))["zeilen"]; y = SF.lade(w, 16000); t, R = SF.farbe(y, P.emission(y), P.blank); Z = zeilen(t, R, L)
        if ziel:
            glatt = lambda d: np.convolve(np.pad(d, 1, mode="edge"), [.25, .5, .25], "valid"); K = {}
            for q in ziel: d, s, r, _ = Z[q]; k = -s * s / (s * s + .375 * r) * glatt(d); K[q] = [round(float(v), 2) for v in k - k.mean()]
            json.dump(dict(mitte=[round(float(v), 1) for v in SF.MITTE], zeilen=K), open(o + "/stimme/farbe.json", "w"), indent=1); print("geschrieben:", " ".join(K)); continue
        auf = [f"{q} {s:.2f} dB bei {a:.0f} s" for q, (d, s, r, a) in Z.items() if s >= .4]
        print(f"{os.path.basename(os.path.abspath(o))}: {len(Z)} Zeilen, anders als der Rest (ab 0,4 dB): {', '.join(auf) or 'keine'}")
        for s, q, a, b, wort, d in teile(t, R, L)[:4]: print(f"    {s:4.2f}  {q} {a:5.1f} bis {b:4.1f} s, endet auf {wort:14s} Tiefen … Höhen: {lagen(d)}")
