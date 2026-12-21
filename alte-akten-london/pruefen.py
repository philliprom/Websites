"""Endkontrolle: jede Zeile im fertigen Video (mit Beat und Geräuschen) per Whisper prüfen.

  QA_WHISPER=<whisper-medium> vx/bin/python pruefen.py out/alte_akten_koepenick.mp4
"""
import json
import os
import subprocess
import sys
import tempfile

import soundfile as sf

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import asr  # noqa: E402
from story import LINES  # noqa: E402


def main():
    video = sys.argv[1]
    with tempfile.TemporaryDirectory() as td:
        tmp = os.path.join(td, "a16.wav")
        subprocess.run(["ffmpeg", "-nostdin", "-y", "-loglevel", "error", "-i", video, "-ac", "1", "-ar", "16000", tmp],
                       check=True)
        w, sr = sf.read(tmp, dtype="float32")
    tl = json.load(open(os.path.join(HERE, "timeline.json")))
    schlecht = 0
    for lid, say in LINES:
        z = tl["zeilen"][lid]
        seg = w[int(max(0, z["start"] - 0.1) * sr):int((z["ende"] + 0.15) * sr)]
        hyp = asr.asr(seg, sr)
        if asr.norm(hyp) != asr.norm(say) and "".join(asr.norm(hyp)) != "".join(asr.norm(say)):
            schlecht += 1
            print(f"Abweichung {lid} | gehört: {hyp} | soll: {say}")
    print(f"{len(LINES) - schlecht} von {len(LINES)} Zeilen exakt erkannt")


if __name__ == "__main__":
    main()
