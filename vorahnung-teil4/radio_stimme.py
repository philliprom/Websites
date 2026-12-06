"""Radiosprecherin (Verkehrsfunk) für f01: K Entwürfe mit VoiceDesign, Whisper prüft den Text, Auswahl nach Tonhöhe
(Frauenstimme 150–280 Hz) und natürlichem Tempo. Gewinner -> tts_cache/f01.wav und refs/radio.wav.

  QA_WHISPER=<whisper-medium> qw/bin/python radio_stimme.py <VoiceDesign> [K]
"""
import json
import os
import shutil
import sys

import soundfile as sf

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import asr as V  # noqa: E402
import qwen3_engine as T  # noqa: E402
from story import LINES  # noqa: E402
from voices_emo import DESC  # noqa: E402

L = {l["id"]: l for l in LINES}["f01"]


def main(model, k):
    T.load(model)
    out = os.path.join(HERE, "tts_cache", "radio")
    os.makedirs(out, exist_ok=True)
    rows = []
    for j in range(k):
        p = os.path.join(out, f"f01_r{j}.wav")
        if not os.path.exists(p):
            wav = T.design(L["say"], DESC["radio"] + " " + L["emo"], seed=7000 + 13 * j)
            sf.write(p, wav, T.sample_rate())
        w, sr = sf.read(p, dtype="float32")
        hyp = V.asr(w, sr)
        r = dict(j=j, wer=round(V.wer(L["say"], hyp), 2), f0=round(T.pitch(w, sr) or 0), dur=round(len(w) / sr, 2),
                 cps=round(len(L["say"]) / (len(w) / sr), 1), hyp=hyp)
        rows.append(r)
        print(json.dumps(r, ensure_ascii=False), flush=True)
    ok = [r for r in rows if r["wer"] == 0 and 150 <= r["f0"] <= 280] or sorted(rows, key=lambda r: r["wer"])[:2]
    best = min(ok, key=lambda r: abs(r["cps"] - 14.5))
    shutil.copy(os.path.join(out, f'f01_r{best["j"]}.wav'), os.path.join(HERE, "tts_cache", "f01.wav"))
    shutil.copy(os.path.join(out, f'f01_r{best["j"]}.wav'), os.path.join(HERE, "tts_cache", "refs", "radio.wav"))
    open(os.path.join(HERE, "tts_cache", "refs", "radio.txt"), "w").write(L["say"])
    json.dump(rows, open(os.path.join(out, "wahl.json"), "w"), indent=1, ensure_ascii=False)
    print("Radio:", best, flush=True)


if __name__ == "__main__":
    main(sys.argv[1], int(sys.argv[2]) if len(sys.argv) > 2 else 5)
