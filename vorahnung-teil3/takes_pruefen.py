"""Robustheit einzelner Takes: Whisper sauber, mit dem echten Hintergrund aus dem A-Mix und mit Begrenzer (wie Lautheit/AAC).
Aufruf (im Folgenordner, nach einem Durchlauf mit STEMS=1): QA_WHISPER=... vx/bin/python takes_pruefen.py a01 w00 v03:k5,k3
"""
import json
import os
import sys

import numpy as np
import soundfile as sf

sys.path.insert(0, os.getcwd())
import asr  # noqa: E402
import timeline as TL  # noqa: E402
from story import LINES  # noqa: E402

SAY = {l["id"]: l["say"] for l in LINES}
tl = json.load(open("timeline.json"))
pos = {l["id"]: l for l in tl["lines"]}
bg = None
for k in ("stem_bed", "stem_fx", "stem_mus", "stem_schrei"):
    w, sr = sf.read(f"build/{k}.wav", dtype="float32")
    w = w.mean(1) if w.ndim > 1 else w
    bg = w if bg is None else bg + w
voice, _ = sf.read("build/voice.wav", dtype="float32")
voice = voice.mean(1) if voice.ndim > 1 else voice


def rs(w, a, b):
    import scipy.signal as ss
    return ss.resample_poly(w, b, a).astype(np.float32)


def rms(x):
    return float(np.sqrt(np.mean(x ** 2)) + 1e-9)


for arg in sys.argv[1:]:
    i, _, nur = arg.partition(":")          # z. B. v03:k5,k3 = nur diese Kandidaten
    l = pos[i]
    s0 = int(l["start"] * sr)
    ref_rms = rms(voice[s0:int(l["end"] * sr)])
    kand = {"alt": f"tts_cache/alt/{i}.wav"}
    import glob
    for q in sorted(glob.glob(f"tts_cache/emo/{i}_[ekdn]*.wav")):
        kand[q.rsplit("_", 1)[1][:-4]] = q
    if nur:
        kand = {k: q for k, q in kand.items() if k in nur.split(",")}
    erg = {}
    for name, p in kand.items():
        if not os.path.exists(p):
            continue
        w, r = sf.read(p, dtype="float32")
        w = w.mean(1) if w.ndim > 1 else w
        if r != sr:
            w = rs(w, r, sr)
        w = TL.cap_pauses(TL.trim(w, sr), sr, TL.PAUSE.get(i, TL.MAX_PAUSE))
        w = w * ref_rms / rms(w)
        n = len(w)
        pad = int(0.1 * sr), int(0.15 * sr)
        clean = np.concatenate([np.zeros(pad[0], np.float32), w, np.zeros(pad[1], np.float32)])
        back = bg[s0 - pad[0]:s0 + n + pad[1]]
        back = np.pad(back, (0, len(clean) - len(back)))
        misch = np.tanh(back * 1.1) / 1.1 + clean * 0.95
        hart = np.clip(misch / (np.abs(misch).max() + 1e-9) * 1.6, -1, 1) * 0.8   # Begrenzer, kräftig
        import subprocess, tempfile
        td = tempfile.mkdtemp()
        sf.write(f"{td}/h.wav", hart, sr)
        subprocess.run(["ffmpeg", "-nostdin", "-y", "-loglevel", "error", "-i", f"{td}/h.wav", "-af",
                        "alimiter=limit=0.5:level=0", "-c:a", "aac", "-b:a", "192k", "-ar", "44100", f"{td}/h.m4a"], check=True)
        subprocess.run(["ffmpeg", "-nostdin", "-y", "-loglevel", "error", "-i", f"{td}/h.m4a", "-ac", "1", "-ar", str(sr),
                        f"{td}/d.wav"], check=True)
        aac, _ = sf.read(f"{td}/d.wav", dtype="float32")
        import shutil
        shutil.rmtree(td, ignore_errors=True)
        res = []
        for x in (clean, misch, hart, aac):
            hyp = asr.asr(x, sr)
            res.append("OK " if asr.norm(hyp) == asr.norm(SAY[i]) else f"[{hyp}]")
        print(f"{i} {name:4} {n / sr:5.2f}s  sauber {res[0]}  misch {res[1]}  hart {res[2]}  aac {res[3]}", flush=True)
        erg[name] = dict(ok=all(x == "OK " for x in res), dauer=round(n / sr, 2))
    json.dump(erg, open(os.path.join("build", f"robust_{i}.json"), "w"), indent=1)
