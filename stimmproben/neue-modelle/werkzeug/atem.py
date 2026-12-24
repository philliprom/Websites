"""atem.py <auswahl.json> : wird zwischen den Satzteilen geatmet? Zeiten aus der Auswahl (ausrichten.py).
Atem = rauschhaft (kein Grundton), −48 bis −18 dB unter der Stimme, Schwerpunkt 1–6 kHz. Ausgegeben wird je Pause die längste solche Strecke; nach „Phantom“, „gesehen“, „testen“
kann es kein Nachklang eines Zischlauts sein, ab etwa 80 ms ist es dort ein echter Atemzug."""
import json, sys, numpy as np, soundfile as sf, parselmouth
for a in json.load(open(sys.argv[1], encoding="utf8"))["stimmen"]:
    x, sr = sf.read(a["datei"], dtype="float32"); x = x.mean(1) if x.ndim > 1 else x; m = sr // 100; e = np.sqrt((x[:len(x) // m * m].reshape(-1, m) ** 2).mean(1)) + 1e-9; L = 20 * np.log10(e / np.percentile(e, 95))
    f0 = parselmouth.Sound(x.astype(float), sr).to_pitch_ac(time_step=.01, pitch_floor=60, pitch_ceiling=420); W = a["woerter"]; aus = []
    for u, v in zip(W, W[1:]):
        if u[0][-1] not in ".,:": continue
        lauf, best, hoch = 0, 0, -99
        for k in range(int((u[1] + (u[2] - u[1]) * .5) * 100), int((v[1] + .05) * 100)):
            s = x[k * m:(k + 2) * m]; sp = np.abs(np.fft.rfft(s * np.hanning(len(s)))) ** 2; fr = np.fft.rfftfreq(len(s), 1 / sr); mitte = 10 * np.log10(sp[(fr > 1000) & (fr < 6000)].sum() / (sp[fr < 1000].sum() + 1e-12) + 1e-12)
            lauf = lauf + 1 if np.isnan(f0.get_value_at_time(k / 100)) and -48 < L[k] < -18 and mitte > -3 else 0
            if lauf > best: best, hoch = lauf, max(L[max(0, k - lauf + 1):k + 1])
        if best >= 5: aus.append(f"{u[0].strip('.,:')} {best * 10} ms ({hoch:.0f} dB)")
    print(a["nr"], " | ".join(aus) or "kein Atem")
