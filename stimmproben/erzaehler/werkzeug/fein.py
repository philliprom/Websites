"""fein.py <nr:name:tempo:datei>... : gleiche Bearbeitung wie in den fertigen Videos (Tiefen, Präsenz, Zischlaute, Pegelausgleich),
Pausen auf höchstens .28 s, bei Bedarf sanft schneller (atempo, Tonhöhe bleibt; rubberband klang künstlich: UTMOS 4,2 -> 3,1), −15 LUFS, Spitze −1,5 dBTP -> fertig/<nr>_<name>.wav"""
import os, re, subprocess, sys
import numpy as np, soundfile as sf
P5 = "/home/user/Websites/alte-akten-blackout"; sys.path.insert(0, P5); import ton as T
H = os.environ["WERKZEUG"] + "/hoerproben"; SR = T.SR; PAUSE = float(os.environ.get("PAUSE", .28)); E = os.environ.get; HP = float(E("HP", 70)); PRAES = float(E("PRAES", T.PRAESENZ)); ZISCH = int(E("ZISCH", 1)); AGC = float(E("AGC", T.AGC_GRENZE)); ORDNER = E("ORDNER", "fertig")
def ff(*a): return subprocess.run(["ffmpeg", "-nostdin", "-hide_banner", "-y", *a], capture_output=True, text=True)
def lufs(p):
    r = ff("-i", p, "-af", "ebur128=peak=true", "-f", "null", "-").stderr; r = r[r.rindex("Summary"):]
    return float(re.search(r"I:\s+(-?[\d.]+)", r)[1]), float(re.search(r"Peak:\s+(-?[\d.]+)", r)[1])
def pausen(x):
    e = np.sqrt(np.convolve(x ** 2, np.ones(480) / 480, "same"))[::240]; laut = e > T.db(-36) * np.percentile(e, 97); w = np.where(laut)[0]; aus, zu, i = [], 0, w[0]; stuecke = []
    a = max(0, w[0] * 240 - int(.04 * SR)); j = w[0]
    while j < w[-1]:
        if laut[j]: j += 1; continue
        k = j
        while not laut[k]: k += 1
        if (k - j) * 240 / SR > PAUSE + .02:                      # Anfang und Ende der Pause (Ausklang, Atem) bleiben, die Mitte fällt weg
            z = int((k - j) * 240 - PAUSE * SR); m = j * 240 + int(.6 * PAUSE * SR); stuecke.append((a, m)); a = m + z; zu += z
        j = k
    stuecke.append((a, min(len(x), w[-1] * 240 + int(.16 * SR)))); f = int(.012 * SR); y = np.zeros(0)
    for p, q in stuecke:
        s = x[p:q].copy()
        if len(y): r = np.linspace(0, 1, f); y[-f:] = y[-f:] * (1 - r) + s[:f] * r; s = s[f:]
        y = np.r_[y, s]
    return y, zu / SR
for arg in sys.argv[1:]:
    nr, name, tempo, datei = arg.split(":"); q = f"{H}/{ORDNER}/_{nr}.wav"; tempo = float(tempo)
    r = ff("-i", datei, "-ac", "1", "-af", (f"atempo={tempo}," if tempo != 1 else "") + f"aresample={SR}:resampler=soxr", "-c:a", "pcm_f32le", q)
    if r.returncode: r = ff("-i", datei, "-ac", "1", "-af", (f"atempo={tempo}," if tempo != 1 else "") + f"aresample={SR}", "-c:a", "pcm_f32le", q)
    assert r.returncode == 0, r.stderr[-600:]
    st, sr = sf.read(q); st, weg = pausen(st); st = T.filt(st, "highpass", HP); st = st + (T.db(PRAES) - 1) * T.filt(st, "bandpass", [1200, 4500]); st *= T.db(-20) / (np.sqrt(np.mean(st[T.huellkurve(st, .4) > T.db(-45)] ** 2)) + 1e-9)
    st = T.entzischen(st) if ZISCH else st; env = T.huellkurve(st, T.AGC_FENSTER); g = T.mittel(np.clip(T.db(-20) / (env + 1e-4), T.db(-AGC), T.db(AGC)), T.AGC_GLATT); st = st * np.where(env > T.db(-45), g, 1.0); f = int(.03 * SR); st[-f:] *= np.linspace(1, 0, f)
    sf.write(q, (st * .5).astype(np.float32), SR, subtype="FLOAT"); aus = f"{H}/{ORDNER}/{nr}_{name}.wav"; plus = -15.0 - lufs(q)[0]
    for _ in range(6):
        ff("-i", q, "-af", f"volume={plus:.2f}dB,aresample=192000,alimiter=limit={10 ** (-1.7 / 20):.4f}:attack=3:release=60:level=false,aresample={SR}", "-c:a", "pcm_s16le", aus); l, tp = lufs(aus)
        if abs(l + 15) < .08: break
        plus += -15.0 - l
    os.remove(q); d = len(st) / SR; print(f"{nr} {name:10s} {d:5.2f} s  Tempo ×{tempo:.2f}  Pausen gekürzt um {weg:.2f} s  {57 / d:.2f} Silben/s  {l:.1f} LUFS  Spitze {tp:.1f} dBTP", flush=True)
