"""tonlage.py name=timeline.json=ton.wav … : Tonhöhe (Median) je Zeile, Streuung über die Zeilen in Halbtönen, größte Sprünge zwischen Nachbarzeilen, Lautstärke je Zeile"""
import json, sys, numpy as np, parselmouth, soundfile as sf
for a in sys.argv[1:]:
    n, t, w = a.split("="); Z = json.load(open(t))["zeilen"]; x, sr = sf.read(w); x = x if x.ndim == 1 else x.mean(1); p = parselmouth.Sound(x, sr).to_pitch_ac(.01, 65, voicing_threshold=.5, pitch_ceiling=350); T, F = p.xs(), p.selected_array["frequency"]; M, L = {}, {}
    for l, z in Z.items():
        f = F[(T >= z["start"]) & (T <= z["ende"]) & (F > 0)]; q = x[int(z["start"] * sr):int(z["ende"] * sr)]; M[l] = np.median(f); L[l] = 10 * np.log10(np.mean(q ** 2))
    K = list(M); s = 12 * np.log2(np.array([M[k] for k in K]) / np.median(list(M.values()))); d = np.abs(np.diff(s)); i = np.argsort(d)[::-1][:4]
    print(f"{n}: Mitte {np.median(list(M.values())):.0f} Hz, Streuung {s.std():.1f} Halbtöne, Lautheit ±{np.std(list(L.values())):.1f} dB (min {min(L, key=L.get)} {min(L.values()):.1f}, max {max(L, key=L.get)} {max(L.values()):.1f}); größte Sprünge " + ", ".join(f"{K[j]}→{K[j + 1]} {s[j + 1] - s[j]:+.1f}" for j in i)); print("   ", " ".join(f"{k}:{M[k]:.0f}" for k in K))
