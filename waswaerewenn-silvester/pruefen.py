"""Endkontrolle: jede Zeile im fertigen Video per Whisper prüfen.

  QA_WHISPER=<whisper-medium> vx/bin/python pruefen.py out/waswaerewenn_silvester.mp4 [l01 l11 …]
"""
import json
import os
import subprocess
import sys
import tempfile

import numpy as np
import soundfile as sf

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import asr  # noqa: E402
import story as ST  # noqa: E402

LINES = [(i, ST.SAY[i]) for i in ST.IDS]


def main():
    video = sys.argv[1]
    with tempfile.TemporaryDirectory() as td:
        tmp = os.path.join(td, "a16.wav")
        subprocess.run(["ffmpeg", "-nostdin", "-y", "-loglevel", "error", "-i", video, "-ac", "1", "-ar", "16000", tmp],
                       check=True)
        w, sr = sf.read(tmp, dtype="float32")
    tl = json.load(open(os.path.join(HERE, "timeline.json")))
    schlecht = 0
    nur = sys.argv[2:] or [i for i, _ in LINES]
    for lid, say in LINES:
        if lid not in nur:
            continue
        z = tl["zeilen"][lid]
        seg = w[int(max(0, z["start"] - 0.1) * sr):int((z["ende"] + 0.15) * sr)]
        seg = np.concatenate([np.zeros(int(.35 * sr), "float32"), seg, np.zeros(int(.25 * sr), "float32")])     # Whisper braucht etwas Stille vorweg
        hyp = asr.asr(seg, sr)
        if asr.norm(hyp) != asr.norm(say) and "".join(asr.norm(hyp)) != "".join(asr.norm(say)):
            schlecht += 1
            print(f"Abweichung {lid} | gehört: {hyp} | soll: {say}")
    print(f"{len(nur) - schlecht} von {len(nur)} Zeilen exakt erkannt")


if __name__ == "__main__":
    main()
