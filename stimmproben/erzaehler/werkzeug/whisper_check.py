import os, re, sys, glob
sys.path.insert(0, "/home/user/Websites/alte-akten-blackout")
import soundfile as sf, numpy as np
from faster_whisper import WhisperModel
from scipy.signal import resample_poly
m = WhisperModel(os.environ["QA_WHISPER"], device="cpu", compute_type="int8", cpu_threads=2)
for p in sys.argv[1:]:
    x, sr = sf.read(p, dtype="float32"); x = x.mean(1) if x.ndim > 1 else x; y = resample_poly(x, 1, sr // 16000).astype(np.float32)
    s, _ = m.transcribe(y, language="de", beam_size=5, condition_on_previous_text=False); print(os.path.basename(p), "|", " ".join(q.text.strip() for q in s), flush=True)
