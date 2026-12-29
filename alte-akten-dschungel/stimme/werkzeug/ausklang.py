"""ausklang.py <ein.wav> <ein.json> <aus.wav> <aus.json> <wort> [länge in s=.12] : das letzte Vorkommen des Wortes darf ausklingen: der letzte Vokal wird auf die Länge gedehnt und
weich ausgeblendet, danach etwas Stille; was folgt (Nachsatz, wird ohnehin abgeschnitten), rückt nach hinten"""
import json, sys, numpy as np, parselmouth, soundfile as sf
sys.path.insert(0, __import__("os").path.dirname(__import__("os").path.abspath(__file__))); import dehn_satz as D
D.STRECKER = D.bibliothek(); E, J, A, AJ, WORT = sys.argv[1:6]; SOLL = float(sys.argv[6]) if len(sys.argv) > 6 else .12; x, sr = sf.read(E, dtype="float32"); K = json.load(open(J)); W = K["woerter"]; i = max(k for k, w in enumerate(W) if w[0].strip(".,!?") == WORT); e0 = W[i][2]
R = np.array([10 * np.log10(np.mean(x[int(t * sr):int((t + .005) * sr)] ** 2) + 1e-12) for t in np.arange(e0 - .12, e0 + .12, .005)]); T = np.arange(e0 - .12, e0 + .12, .005); p = parselmouth.Sound(x[int((e0 - .4) * sr):int((e0 + .3) * sr)].astype("float64"), sr).to_pitch_ac(.005, 65, voicing_threshold=.35, pitch_ceiling=300); tt, ff = p.xs() + e0 - .4, p.selected_array["frequency"]
st = [t for t, f in zip(tt, ff) if f > 0 and e0 - .06 <= t <= e0 + .09]; b = st[-1]; a = b
for t in reversed([q for q in tt if q <= b]):
    if ff[np.argmin(abs(tt - t))] <= 0: break
    a = t
spitze = R[(T >= a) & (T <= b)].max()
while R[np.argmin(abs(T - b))] < spitze - 8: b -= .005
print(f"Vokal {a - e0:+.3f} bis {b - e0:+.3f} s um das gemessene Wortende, {b - a:.3f} s lang, {np.median(ff[(tt >= a) & (tt <= b)]):.0f} Hz")
u, v = int(a * sr), int(b * sr); rand = int(.05 * sr); z = x[u - rand:v].copy(); l = v - u; ziel = int(SOLL * sr)
while l < ziel * .97:
    f = min(1.9, ziel / l); q = D.dehnen(np.concatenate([z[rand:], z[-l // 3:]]), sr, f)[:int(l * f)]; n = min(int(.004 * sr), len(q) // 4); m = z[:rand].copy(); q = q.copy(); q[:n] = q[:n] * np.linspace(0, 1, n) + z[rand:rand + n] * np.linspace(1, 0, n); z = np.concatenate([m, q]); l = len(q)
k = int(min(.09, SOLL * .7) * sr); z[-k:] *= .5 + .5 * np.cos(np.pi * np.arange(k) / k); still = np.zeros(int(.12 * sr), "f"); r = x[v:].copy(); n = int(.01 * sr); r[:n] *= np.linspace(0, 1, n); y = np.concatenate([x[:u - rand], z, still, r]); d = (len(y) - len(x)) / sr; W[i][2] = round(u / sr + l / sr - .02, 3)
for w in W[i + 1:]: w[1], w[2] = round(w[1] + d, 3), round(w[2] + d, 3)
sf.write(A, y, sr, subtype="PCM_16"); json.dump(K, open(AJ, "w"), ensure_ascii=False); print(f"letzter Vokal jetzt {l / sr:.3f} s, Rest um {d:.2f} s verschoben", W[i:])
