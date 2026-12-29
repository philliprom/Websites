"""dehn_satz.py <ein.wav> <woerter.json> <aus.wav> [ziel=7.0] [höchstens=1.14]
Beruhigt gehetzte Stellen einer Aufnahme: Der Ton wird in den leisesten Momenten zwischen Sätzen und langen Teilsätzen geteilt; ist ein Stück schneller als das Ziel
(Silben je Sekunde), wird nur dieses Stück grundperiodengenau gedehnt (Tonhöhe und Klang bleiben), alles andere bleibt unberührt.
ART=vokal (Vorgabe): innerhalb des Stücks werden nur die stimmhaften Stellen länger, so wie Menschen langsamer sprechen; Zischlaute, Verschlusslaute und Pausen bleiben, wie sie sind.
ART=ganz: das Stück wird gleichmäßig gedehnt. EXTRA="ganz langsam zu dir=1.2;…": diese Stelle bekommt mindestens den Faktor.
Vor dem Wasserzeichen anwenden (siegel.py), danach die Wortzeiten neu messen (lautzeiten.py).
Gemessen am 29.12.2026: +13 % Länge, UTMOS 3,63 gegen 3,56 im Original, Melodie unverändert. Laut für Laut geprüft hat „vokal“ die wenigsten Abweichungen (21 gegen 24 bei „ganz“ und
25 im Original). Dehnung: David Bryants audio-stretch (BSD) aus dem Paket audiostretchy, installiert mit pip install --no-deps audiostretchy; nur die Bibliothek wird benutzt."""
import importlib.util, json, os, re, sys, types
import numpy as np, soundfile as sf


def bibliothek():
    P = list(importlib.util.find_spec("audiostretchy").submodule_search_locations)[0]
    for n, p in (("audiostretchy", P), ("audiostretchy.c_interface", P + "/c_interface")):
        m = types.ModuleType(n); m.__path__ = [p]; sys.modules.setdefault(n, m)
    s = importlib.util.spec_from_file_location("audiostretchy.c_interface.wrapper", P + "/c_interface/wrapper.py"); m = importlib.util.module_from_spec(s); sys.modules[s.name] = m; s.loader.exec_module(m); return m.TDHSAudioStretch


def dehnen(x, sr, f, unten=70, oben=333):
    """x einkanalig −1…1, f = neue Länge / alte Länge"""
    r = STRECKER(max(24, sr // oben), sr // unten, 1, 0); i = np.ascontiguousarray((np.clip(x, -1, 1) * 32767).astype(np.int16)); c = r.output_capacity(len(i), float(f)) + 4096
    a, b = np.zeros(c, np.int16), np.zeros(c, np.int16); n = r.process_samples(i, len(i), a, float(f)); k = r.flush(b); r.deinit(); return np.concatenate([a[:n], b[:k]]).astype(np.float32) / 32767


def fliessend(x, sr, G, h, unten=70, oben=333):
    """wie dehnen, aber der Faktor wechselt alle h Abtastwerte: G = Faktor je Block"""
    r = STRECKER(max(24, sr // oben), sr // unten, 1, 0); i = np.ascontiguousarray((np.clip(x, -1, 1) * 32767).astype(np.int16)); aus = []
    for k, g in enumerate(G):
        b = np.ascontiguousarray(i[k * h:(k + 1) * h])
        if not len(b): break
        a = np.zeros(r.output_capacity(len(b), 2.) + 8192, np.int16); n = r.process_samples(b, len(b), a, float(g)); aus.append(a[:n].copy())
    a = np.zeros(60000, np.int16); n = r.flush(a); aus.append(a[:n].copy()); r.deinit(); return np.concatenate(aus).astype(np.float32) / 32767


def stimmhaft(x, sr, h):
    """je Block: hier schwingt die Stimme deutlich; nur zusammenhängende Stellen ab 50 ms, an den Rändern bleibt je ein Block frei"""
    import parselmouth
    n = len(x) // h + 1; p = parselmouth.Sound(x.astype("float64"), sr).to_pitch_ac(.01, 65, voicing_threshold=.45, pitch_ceiling=350); m = np.zeros(n, bool)
    for t, f0 in zip(p.xs(), p.selected_array["frequency"]): m[min(n - 1, int(t * sr / h))] = f0 > 0
    e = np.sqrt([np.mean(x[k * h:(k + 1) * h] ** 2) if k * h < len(x) else 0 for k in range(n)]); m &= e > .10 * np.percentile(e, 95); k = 0
    while k < n:
        j = k
        while j < n and m[j]: j += 1
        if j - k >= 5: m[k] = m[j - 1] = False
        else: m[k:j] = False
        k = j + 1
    return m


silben = lambda w: max(1, len(re.findall(r"eu|äu|ei|ai|au|ie|[aeiouyäöü]", w.lower())))
if __name__ == "__main__":
    STRECKER = bibliothek(); E, J, A = sys.argv[1:4]; ZIEL = float(sys.argv[4]) if len(sys.argv) > 4 else 7.0; MAX = float(sys.argv[5]) if len(sys.argv) > 5 else 1.14; EXTRA = [q.split("=") for q in os.environ.get("EXTRA", "").split(";") if q]; ART = os.environ.get("ART", "vokal")
    x, sr = sf.read(E, dtype="float32"); x = x if x.ndim == 1 else x.mean(1); W = json.load(open(J))["woerter"]; e = np.convolve(x ** 2, np.ones(int(.02 * sr)), "same"); S = [[]]
    for i, w in enumerate(W):
        S[-1].append(w); z = w[0].rstrip("“\"")[-1]
        if i + 1 < len(W) and (z in ".!?:" or (z == "," and len(S[-1]) >= 6 and i + 5 < len(W))) and W[i + 1][1] - w[2] > .03: S.append([])
    T = [0]
    for a, b in zip(S, S[1:]): u, v = int((a[-1][2] - .03) * sr), int((b[0][1] + .03) * sr); T.append(u + int(np.argmin(e[u:v])))
    T.append(len(x)); F, K = [], []                                                          # K: so lang darf ein Vokal höchstens werden; in sehr schnellen Sätzen sind die Vokale kurz und vertragen mehr
    for s in S:
        r = sum(silben(w[0]) for w in s) / max(.2, s[-1][2] - s[0][1]); f = min(MAX, max(1., r / ZIEL)) if len(s) >= 3 else 1.; text = " ".join(w[0] for w in s); f = max([f] + [float(v) for q, v in EXTRA if q in text])
        F.append(f if f > 1.015 else 1.); K.append(1.6 if r > 9.5 else 1.45); print(f"{r:4.1f} → {r / F[-1]:4.1f}  ×{F[-1]:.2f}  {text[:90]}")
    if ART == "vokal":
        h = sr // 100; m = stimmhaft(x, sr, h); G = np.ones(len(m))
        for f, g, a, b in zip(F, K, T, T[1:]):
            u, v = a // h, b // h
            if f > 1 and m[u:v].any(): G[u:v][m[u:v]] = min(g, 1 + (f - 1) * (v - u) / m[u:v].sum())
        y = fliessend(x, sr, np.convolve(np.pad(G, 1, "edge"), [.25, .5, .25], "valid"), h)
    else:
        aus = []
        for f, a, b in zip(F, T, T[1:]):
            y = x[a:b]
            if f > 1: r0 = int(.1 * sr); z = dehnen(np.concatenate([np.zeros(r0, "f"), y, np.zeros(r0, "f")]), sr, f); k = int(r0 * f); y = z[k:k + int(round(len(y) * f))]
            m = min(len(y) // 4, int(.004 * sr))                                            # winziger Übergang im leisesten Moment, damit nichts knackt
            if aus and m: h = np.linspace(0, 1, m, dtype="float32"); y = y.copy(); y[:m] *= h; aus[-1] = aus[-1].copy(); aus[-1][-m:] *= h[::-1]
            aus.append(y)
        y = np.concatenate(aus)
    sf.write(A, y, sr, subtype="PCM_16"); print(f"{ART}: {len(x) / sr:.2f} s → {len(y) / sr:.2f} s")
