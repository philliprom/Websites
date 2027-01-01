"""Endkontrolle: jede Zeile im fertigen Video (mit Geräuschen) per Whisper gegen den Sprechtext prüfen.

  FOLGE=x QA_WHISPER=<whisper-medium> <vx>/bin/python -B pruefen/aussprache.py <video.mp4>
Zahlen schreibt Whisper als Ziffern, das zählt nicht als Abweichung (ZIFFERN in schnitt.py)."""
import atexit
import json
import os
import shutil
import subprocess
import sys
import tempfile

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import soundfile as sf

import pfad
import asr
from story import LINES

_td = tempfile.mkdtemp()
atexit.register(shutil.rmtree, _td, True)
tmp = os.path.join(_td, "a16.wav")
subprocess.run(["ffmpeg", "-nostdin", "-y", "-v", "error", "-i", sys.argv[1], "-ac", "1", "-ar", "16000", tmp], check=True)
w, sr = sf.read(tmp, dtype="float32")
tl = json.load(open(os.path.join(pfad.EP, "timeline.json"), encoding="utf-8"))
say = {l["id"]: l["say"] for l in LINES}
ZAHL = {"dreiunddreißig": "33", "vierzig": "40", "dreißig": "30", "achtundzwanzig": "28", "zwölf": "12", "acht": "8", "prozent": "%", "euro": "€"}


def glatt(s):
    q = s.lower()
    for a, b in ZAHL.items():
        q = q.replace(a, b)
    q = q.replace("hai", "high")
    return "".join(c for c in q if c.isalnum() or c in "%€")


bad = 0
for l in tl["lines"]:
    seg = w[int(max(0, l["start"] - 0.1) * sr):int((l["end"] + 0.15) * sr)]
    hyp = asr.asr(seg, sr)
    if glatt(hyp) != glatt(say[l["id"]]):
        bad += 1
        print(f'Abweichung {l["id"]:5} {l["who"]:9} | gehört: {hyp} | soll: {say[l["id"]]}')
print(f'{len(tl["lines"]) - bad} von {len(tl["lines"])} Zeilen exakt erkannt')
