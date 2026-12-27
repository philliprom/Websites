"""wie mix8, zusätzlich: Sätze dürfen nicht ineinanderlaufen (Lücke unter .08 s oder lauter als −22 dB kostet), in Abschnitt 2 bis zu zwei Wechsel"""
import os
S = os.environ["WERKZEUG"]; q = open(__import__("os").path.join(__import__("os").path.dirname(__import__("os").path.abspath(__file__)), "mischen.py")).read().rsplit('\nif __name__ == "__main__":', 1)[0]; exec(compile(q, "m", "exec"))
import soundfile as sf
_G = {}
def fuge(t, v, z):
    if (t, v, z) not in _G:
        a, b, _ = luecke(t, v, z); x, sr = sf.read(f"{S}/f8/teil{t}/v{v}.wav"); x = x if x.ndim == 1 else x.mean(1); q = x[int((a - .06) * sr):int((b + .06) * sr)]; m = int(.03 * sr); e = np.sqrt(np.convolve(q ** 2, np.ones(m) / m, "valid")); _G[t, v, z] = (b - a, 20 * np.log10(e.min() / np.sqrt(np.mean(x ** 2))))
    return _G[t, v, z]
LT = {1: T1, 2: T2, 3: T3}
def strafe(t, w):
    n = 0; L = LT[t]
    for (a, f), (b, _) in zip(w, w[1:] + ((len(L), 0),)):
        for z in L[a + 1:b]: g, p = fuge(t, f, z); n += .45 * (p > -22) + .25 * (g < .075) + (.6 if z in ("l26", "l16") and p > -24 else 0)
    return n
sperre = {tuple(x.split("@")) for x in os.environ["SPERRE"].split(",")}
def opt(t, wechsel):
    L = LT[t]; V = FASS[t]; o = [((0, f),) for f in V] + [((0, f), (k, g)) for f in V for g in V if f != g for k in range(1, len(L))]
    if wechsel > 1: o += [((0, f), (k, g), (m, h)) for f in V for g in V for h in V if f != g != h for k in range(1, len(L)) for m in range(k + 1, len(L))]
    o = [w for w in o if not any(p in sperre for p in stueck(t, w))]; o = [w for w in o if sauber(t, w)]; o = [(strafe(t, w), w) for w in o]; m = min(p for p, _ in o); return [(p, w) for p, w in o if p <= m + .95]
O = {t: opt(t, 2 if t < 3 else 1) for t in (1, 2, 3)}; print({t: (len(o), round(min(p for p, _ in o), 2)) for t, o in O.items()}, flush=True)
import time
for start in ((((0, 6), (1, 4), (6, 2)), ((0, 8), (6, 9)), ((0, 3),)), (((0, 2), (2, 4), (6, 2)), ((0, 8), (6, 4)), ((0, 5),)))[int(os.environ.get("REIHE", 0))::2]:
    w = list(start); alt = None; t0 = time.time()
    while alt != w:
        alt = list(w)
        for t in (3, 2, 1):
            c = O[t] if len(O[t]) < 420 else [O[t][i] for i in np.random.default_rng(len(O[t]) + t).permutation(len(O[t]))[:420]]
            w[t - 1] = min([(p, x) for p, x in c] + [(strafe(t, w[t - 1]), w[t - 1])], key=lambda o: note(w[:t - 1] + [o[1]] + w[t:])[0] + o[0])[1]
        if time.time() - t0 > float(os.environ.get("ZEIT", 45)): break
    r = note(w); print(round(time.time() - t0), "s", " | ".join(" + ".join(f"v{f}ab{LT[t][a]}" for a, f in x) for t, x in zip((1, 2, 3), w)), "|", [round(float(q), 2) if not isinstance(q, str) else q for q in r], "Fugen", [round(strafe(t, x), 2) for t, x in zip((1, 2, 3), w)], flush=True)
