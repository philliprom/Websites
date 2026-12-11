"""Erzählerstimme entwerfen (Qwen3-TTS VoiceDesign) und messen.

  QWEN_DTYPE=bf16 qw/bin/python stimme_erzaehler.py entwurf <VoiceDesign>     -> tts_cache/entwurf/<name>_<seed>.wav
  QA_WHISPER=<whisper-medium> vx/bin/python stimme_erzaehler.py messen       -> tts_cache/entwurf/mess.json

Gemessen wird: Text exakt (Whisper, Deutsch), deutscher Klang (Whisper ohne Vorgabe: p(de), Lehre aus Vorahnung Teil 3),
Tonhöhe, Sprechtempo (Wörter/s; Vorbild 3,3). Die beste Stimme wird Referenz für alle Abschnitte (Klon = gleiche Stimme).
"""
import json
import os
import sys
import time

import numpy as np
import soundfile as sf

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
OUT = os.path.join(HERE, "tts_cache", "entwurf")
TEXT = ("Du bist so fucking verstrahlt. Drei Tage durchgezockt, null Schlaf. Dein Energy ist leer. "
        "Dein scheiß Kühlschrank ist leer. Dein Kopf ist leer.")
DE = "Native German speaker with clear standard German pronunciation, no accent."
STIMMEN = {
    "trocken": "A young German man in his early twenties. " + DE + " Comedic storyteller voice, talks fast, slightly "
               "raspy, dry deadpan humor, punchy emphasis on the swear words, like a popular German TikTok narrator.",
    "rau": "A German male narrator around 25 with a deep, slightly hoarse voice. " + DE + " He talks fast with sarcastic "
           "deadpan delivery and comedic timing, short dramatic pauses.",
    "hell": "A German guy around 19 with a bright, lively voice. " + DE + " He talks very fast and excited, comedic and "
            "exaggerated, as if telling his friends a crazy story.",
    "erzaehler": "A German man in his late twenties with a warm, confident voice. " + DE + " Fast, rhythmic, mocking "
                 "storytelling, every sentence lands like a punchline.",
}
SEEDS = (11, 29)


def entwurf(model):
    import qwen3_engine as T
    T.load(model)
    os.makedirs(OUT, exist_ok=True)
    for name, desc in STIMMEN.items():
        for s in SEEDS:
            p = os.path.join(OUT, f"{name}_{s}.wav")
            if os.path.exists(p):
                continue
            t0 = time.time()
            w = T.design(TEXT, desc, seed=s)
            sf.write(p, w, T.sample_rate())
            print(f"{name}_{s}: {len(w) / T.sample_rate():.1f} s Audio in {time.time() - t0:.0f} s", flush=True)


def messen():
    import asr
    m = asr.model()
    import parselmouth
    from parselmouth.praat import call
    rows = {}
    for f in sorted(os.listdir(OUT)):
        if not f.endswith(".wav"):
            continue
        w, sr = sf.read(os.path.join(OUT, f), dtype="float32")
        w = w.mean(1) if w.ndim > 1 else w
        segs, _ = m.transcribe(asr._16k(w, sr), language="de", beam_size=5, word_timestamps=True)
        ws = [x for s in segs for x in s.words]
        hyp = " ".join(x.word.strip() for x in ws)
        _, info = m.transcribe(asr._16k(w, sr), language=None, beam_size=1)
        pde = dict(info.all_language_probs or []).get("de", 0.0)
        snd = parselmouth.Sound(w.astype(np.float64), sampling_frequency=sr)
        f0 = call(call(snd, "To Pitch", 0.0, 70, 450), "Get quantile", 0, 0, 0.5, "Hertz")
        dauer = (ws[-1].end - ws[0].start) if ws else len(w) / sr
        r = dict(wer=round(asr.wer(TEXT, hyp), 2), pde=round(pde, 3), f0=round(f0 or 0),
                 tempo=round(len(TEXT.split()) / max(dauer, 0.1), 2), dauer=round(dauer, 2),
                 sicher=round(float(np.mean([x.probability for x in ws] or [0])), 3), hyp=hyp)
        rows[f[:-4]] = r
        print(f"{f[:-4]:16} wer {r['wer']:.2f} de {r['pde']:.2f} f0 {r['f0']:3d} Hz tempo {r['tempo']:.2f} W/s "
              f"sicher {r['sicher']:.2f} | {hyp}", flush=True)
    json.dump(rows, open(os.path.join(OUT, "mess.json"), "w"), indent=1, ensure_ascii=False)


if __name__ == "__main__":
    entwurf(sys.argv[2]) if sys.argv[1] == "entwurf" else messen()
