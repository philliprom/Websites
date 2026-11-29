"""Durchsage-Kandidaten (d01) sauber UND mit genau der Lautsprecher-Kette aus sound.py per Whisper prüfen.

  QA_WHISPER=<whisper-medium> <vx>/bin/python durchsage_check.py   (im Folgenordner)

Grund: „Hausmeister Pohl“ war sauber richtig, mit Hall/Lautsprecher aber „Paul“. Erst die Effektkette zeigt das.
"""
import glob, os, sys
import numpy as np, soundfile as sf
from scipy.signal import butter, sosfilt, resample_poly, fftconvolve
from faster_whisper import WhisperModel
sys.path.insert(0, ".")
import timeline as T
SR = 44100
rs = np.random.RandomState(7)
def bp(x, lo, hi):
    return sosfilt(butter(2, [lo, hi], btype="bandpass", fs=SR, output="sos"), x)
def ir(rt60, size=1.0, bright=6000):
    m = int(rt60 * SR); k = np.arange(m) / SR
    y = rs.randn(m) * np.exp(-6.9 * k / rt60)
    y = sosfilt(butter(2, [200 / size, bright], btype="bandpass", fs=SR, output="sos"), y)
    return y / np.sqrt((y ** 2).sum())
IRK = ir(0.5, 0.9, 6000)
def rms_db(x): return 20 * np.log10(np.sqrt((x ** 2).mean()) + 1e-9)
def pa(w):
    w = w * 10 ** ((-20.5 - rms_db(w)) / 20)
    w = bp(w, 280, 4500); w = np.tanh(w * 1.6) / 1.3
    return w * 0.7 + fftconvolve(w, IRK)[:len(w)] * 0.3 * 2.2
asr = WhisperModel(os.environ["QA_WHISPER"], device="cpu", compute_type="int8")
def hyp(x):
    x = x / (np.abs(x).max() + 1e-9) * 0.5
    segs, _ = asr.transcribe(resample_poly(x, 16000, SR).astype(np.float32), language="de", beam_size=5)
    return " ".join(s.text.strip() for s in segs)
for f in sorted(glob.glob("tts_cache/kandidaten/d01_c*.wav")):
    w, sr = sf.read(f, dtype="float32")
    w = T.cap_pauses(T.trim(w, sr), sr, T.MAX_PAUSE)
    w = resample_poly(w, SR, sr).astype(np.float64)
    print(os.path.basename(f), round(len(w) / SR, 2), "| sauber:", hyp(w), "| PA:", hyp(pa(w)), flush=True)
