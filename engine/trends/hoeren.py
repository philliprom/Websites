"""hoeren.py <ordner…>: Text mit Wortzeiten, Sprechtempo, Pausen, Schnitte und Lautheit eines Clips"""
import json
import os
import sys

import soundfile as sf
from faster_whisper import WhisperModel
m = WhisperModel(os.environ["QA_WHISPER"], device="cpu", compute_type="int8", cpu_threads=int(os.environ.get("FAEDEN", "2")))
for d in sys.argv[1:]:
    a, sr = sf.read(os.path.join(d, "ton.wav"), dtype="float32"); segs, info = m.transcribe(a, beam_size=2, word_timestamps=True, condition_on_previous_text=False, vad_filter=True)
    S = list(segs); W = [w for s in S for w in s.words]
    out = [f"[{info.language}] {len(a)/sr:.1f}s, {len(W)} Wörter, {len(W)/(len(a)/sr)*60:.0f} W/min"] + [f"{s.start:5.1f}-{s.end:5.1f} {s.text.strip()}" for s in S]
    open(os.path.join(d, "text.txt"), "w").write("\n".join(out)); json.dump([(w.word, w.start, w.end) for w in W], open(os.path.join(d, "worte.json"), "w")); print(d, out[0], flush=True)
