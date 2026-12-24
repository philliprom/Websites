"""stimmbild.py <vergleichsprojekt> <wav>… : Klingt eine Aufnahme wie die Stimme eines früheren Videos?

Je Zeile: Tonhöhe, Klangabstand (Spektrum der stimmhaften Teile gegen das Mittel des Vergleichsprojekts, dB) und Zischlaute
gegen Stimme. Zeilengrenzen kommen aus build/urteil/<name>.json (gesamt.py) oder aus timeline.json (fertige Spur eines Projekts;
mit „projekt:ton.wav“ der Ton aus dessen fertigem Video).
"""
import json, os, sys
import numpy as np, parselmouth, soundfile as sf
from concurrent.futures import ProcessPoolExecutor
from scipy.signal import resample_poly

HIER = os.path.dirname(os.path.abspath(__file__)); PROJEKT = os.environ.get("PROJEKT") or os.path.dirname(os.path.dirname(HIER))
BAND = np.geomspace(150, 7500, 23)                                              # etwa Terzen


def laden(p):
    x, sr = sf.read(p, dtype="float64"); x = x.mean(1) if x.ndim > 1 else x
    g = np.gcd(sr, 16000); return resample_poly(x, 16000 // g, sr // g)


def zeilen_von(p):
    if ":" in p:                                                                # "projekt:ton.wav" = Ton aus dem fertigen Video dieses Projekts
        o, w = p.split(":", 1); return w, {k: (z["start"], z["ende"]) for k, z in json.load(open(os.path.join(o, "timeline.json")))["zeilen"].items()}
    if os.path.isdir(p):
        return os.path.join(p, "build", "stimme.wav"), {k: (z["start"], z["ende"]) for k, z in json.load(open(os.path.join(p, "timeline.json")))["zeilen"].items()}
    u = json.load(open(os.path.join(PROJEKT, "build", "urteil", os.path.splitext(os.path.basename(p))[0] + ".json")))
    return p, {k: (z["von"], z["bis"]) for k, z in u.items()}


def messen(p):
    w, Z = zeilen_von(p); y = laden(w); aus = {}
    n, h = 512, 160; fr = np.fft.rfftfreq(n, 1 / 16000)
    for k, (a, b) in Z.items():
        q = y[int(max(0, a) * 16000):int(b * 16000)]
        s = parselmouth.Sound(q, 16000); pi = s.to_pitch_ac(time_step=.01, pitch_floor=60, pitch_ceiling=350); f, t = pi.selected_array["frequency"], pi.xs()
        F = np.lib.stride_tricks.sliding_window_view(q, n)[::h] * np.hanning(n); L = np.abs(np.fft.rfft(F)) ** 2; tm = (np.arange(len(L)) * h + n / 2) / 16000
        st = np.interp(tm, t, (f > 0).astype(float)) > .9; e = L.sum(1); st &= e > np.percentile(e, 95) * 10 ** (-2.6)
        sp = L[st].mean(0); B = np.array([10 * np.log10(sp[(fr >= u) & (fr < v)].mean() + 1e-15) for u, v in zip(BAND, BAND[1:])]); B -= B.mean()
        hoch = L[:, (fr > 4000) & (fr < 7800)].sum(1); zi = (~st) & (hoch > .5 * e) & (e > np.percentile(e, 95) * 10 ** (-3))
        zs = 10 * np.log10(np.percentile(hoch[zi], 80) / np.median(e[st])) if zi.sum() > 2 else np.nan
        hn = s.to_harmonicity_cc(.01, 60).values; hn = hn[hn > 0]
        aus[k] = (float(np.median(f[f > 0])), B, float(zs), float(np.mean(hn)))
    return p, aus


def st_(a, b): return 12 * np.log2(a / b)


if __name__ == "__main__":
    with ProcessPoolExecutor(int(os.environ.get("KERNE", 2))) as ex:
        R = list(ex.map(messen, sys.argv[1:]))
    ref = np.mean([v[1] for v in R[0][1].values()], 0); f0 = np.median([v[0] for v in R[0][1].values()])
    for p, A in R:
        n = os.path.splitext(os.path.basename(p.rstrip("/")))[0]
        F = np.array([v[0] for v in A.values()]); D = np.array([np.sqrt(np.mean((v[1] - ref) ** 2)) for v in A.values()]); M = np.mean([v[1] for v in A.values()], 0)
        print(f"{n:26s} Tonhöhe {np.median(F):.0f} Hz ({st_(np.median(F), f0):+.1f} HT, Streuung {np.std(st_(F, np.median(F))):.2f})  Klang gesamt {np.sqrt(np.mean((M - ref) ** 2)):.2f} dB, je Zeile {D.mean():.1f} (max {D.max():.1f})  Zisch {np.nanmean([v[2] for v in A.values()]):+.1f}  HNR {np.mean([v[3] for v in A.values()]):.1f}")
        print("    " + " ".join(f"{k}:{v[0]:.0f}/{d:.1f}/{v[2]:+.0f}" for (k, v), d in zip(A.items(), D)), flush=True)
