"""Tonspur (16 kHz wav) mit faster-whisper umschreiben. python -I transkript.py <ton.wav> [sprache|auto]"""
import os, sys
from faster_whisper import WhisperModel
m = WhisperModel(os.environ.get("QA_WHISPER", "medium"), device="cpu", compute_type="int8")
lang = None if len(sys.argv) < 3 or sys.argv[2] == "auto" else sys.argv[2]
import soundfile as sf
import numpy as np
a, sr = sf.read(sys.argv[1], dtype="float32")
if a.ndim > 1: a = a.mean(axis=1)
segs, info = m.transcribe(a, language=lang, vad_filter=True, beam_size=1)
txt = " ".join(s.text.strip() for s in segs)
print(f"[{info.language}] {txt}")
