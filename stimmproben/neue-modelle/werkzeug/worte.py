"""worte.py <wav>… : Wortzeiten (faster_whisper) und Pausen ab 0,12 s."""
import os, sys, numpy as np, soundfile as sf
from math import gcd
from faster_whisper import WhisperModel
from scipy.signal import resample_poly
m = WhisperModel(os.environ["QA_WHISPER"], device="cpu", compute_type="int8", cpu_threads=int(os.environ.get("FAEDEN", 2)))
for p in sys.argv[1:]:
    x, sr = sf.read(p, dtype="float32"); x = x.mean(1) if x.ndim > 1 else x; g = gcd(sr, 16000); y = resample_poly(x, 16000 // g, sr // g).astype(np.float32)
    s, _ = m.transcribe(y, language="de", beam_size=3, condition_on_previous_text=False, word_timestamps=True); W = [w for q in s for w in q.words]
    e = np.sqrt(np.convolve(y ** 2, np.ones(480) / 480, "same"))[::80]; still = e < .035 * np.percentile(e, 95); P = []; i = 0
    while i < len(still):
        if still[i]:
            j = i
            while j < len(still) and still[j]: j += 1
            if j - i >= 24: P.append((round(i / 200, 2), round(j / 200, 2)))
            i = j
        else: i += 1
    print(os.path.basename(p), f"{len(x) / sr:.2f} s\n ", " ".join(f"{w.start:.2f}{w.word}" for w in W), "\n  Pausen:", P, flush=True)
