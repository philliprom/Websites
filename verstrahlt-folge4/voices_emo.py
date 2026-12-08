"""Emotionale Neufassung einzelner Zeilen (Rückmeldung: „zu emotionslos“, v. a. der Busfahrer).
Die bisherigen Takes sind Klone neutraler Referenzen und klingen deshalb ruhig. Hier entstehen je Zeile K Entwürfe mit
VoiceDesign: ursprüngliche Figurenbeschreibung (gleiche Stimme wie die Referenz) + starke Emotion.
Auswahl: Text exakt (Whisper), Tonhöhe plausibel, Sprecher nah an der Referenz, dann die „angestrengteste“ Variante
(Spektral-Neigung: Anteil 1–5 kHz gegen 80–1000 Hz, steigt beim Rufen/Schreien).
  QA_WHISPER=<whisper-medium> qw/bin/python voices_emo.py gen <VoiceDesign> [K]
  qw/bin/python voices_emo.py wahl <Base>      -> tts_cache/emo/wahl.json, Gewinner nach tts_cache/<id>.wav (alt: tts_cache/alt/)
"""
import json
import os
import shutil
import sys
import time

import numpy as np
import soundfile as sf

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import qwen3_engine as T  # noqa: E402
from story import LINES  # noqa: E402

EMO_DIR = os.path.join(HERE, "tts_cache", "emo")
REFDIR = os.path.join(HERE, "tts_cache", "refs")
DESC = {
    "emil": "A 14-year-old German boy with a bright, high, youthful voice, fast and expressive.",
    "lara": "A 15-year-old German teenage girl with a clear, confident voice.",
    "finn": "A 15-year-old German teenage boy, voice recently broken, slightly husky, natural.",
    "wolff": "A German man in his late thirties, a teacher, with a deep voice.",
    "fahrer": "A German man in his late thirties with a deep, slightly rough voice.",
    "radio": "A German female radio news presenter in her forties, calm, clear and professional, studio quality.",
}
EMO = {   # Teil 3: alle Rufe, Schreie und Schockmomente mit starker Emotion (Figurenbeschreibung wie die Referenz)
    "v01": "She screams in pure terror, shrill and desperate, her voice breaking.",
    "v02": "He screams in sheer panic, very loud and shrill, begging for help.",
    "v03": "He screams at the top of his lungs in horror, desperate, his voice cracking.",
    "a01": "He screams while sprinting, desperate and out of breath, very loud.",
    "b01": "He whispers in agony, frozen, close to tears, his voice trembling.",
    "b02": "He shouts with fierce determination, loud, already running.",
    "w00": "She screams in panic, hysterical, pulling at her stuck foot.",
    "a02": "He screams, pulling with all his strength, desperate and very loud.",
    "b03": "He screams, pulling with all his strength, desperate and very loud.",
    "w01": "She sobs in shock, shaking, barely able to speak, close to tears.",
    "w02": "He realizes it in horror, staring up, his voice trembling.",
    "w03": "He screams in panic at the top of his lungs, desperate.",
    "w05": "He gasps, completely shaken, half laughing in shock.",
    "w06": "He shouts in panic, worried and loud, but his voice stays deep.",
    "w07": "He screams urgently, commanding and desperate, very loud.",
    "w08": "He whispers, terrified, his voice trembling.",
}
F0_MAX = {"fahrer": 230, "wolff": 230, "finn": 340, "emil": 400, "lara": 600}


def gen(model, k):
    import asr as V
    os.makedirs(EMO_DIR, exist_ok=True)
    T.load(model)
    for j in range(k):
        for l in LINES:
            if l["id"] not in EMO:
                continue
            path = os.path.join(EMO_DIR, f'{l["id"]}_e{j}.wav')
            if os.path.exists(path):
                continue
            t0 = time.time()
            wav = T.design(l["say"], DESC[l["who"]] + " " + EMO[l["id"]], seed=5000 + 37 * j + len(l["say"]))
            sr = T.sample_rate()
            sf.write(path, wav, sr)
            hyp = V.asr(wav, sr)
            rec = dict(id=l["id"], j=j, dur=round(len(wav) / sr, 2), f0=round(T.pitch(wav, sr) or 0),
                       wer=round(V.wer(l["say"], hyp), 2), hyp=hyp, sec=round(time.time() - t0, 1))
            print(json.dumps(rec, ensure_ascii=False), flush=True)
            with open(os.path.join(EMO_DIR, "gen.jsonl"), "a") as f:
                f.write(json.dumps(rec, ensure_ascii=False) + "\n")


def neigung(wav, sr):
    spec = np.abs(np.fft.rfft(wav * np.hanning(len(wav)))) ** 2
    fr = np.fft.rfftfreq(len(wav), 1 / sr)
    hi = spec[(fr >= 1000) & (fr < 5000)].sum()
    lo = spec[(fr >= 80) & (fr < 1000)].sum() + 1e-12
    return float(10 * np.log10(hi / lo + 1e-12))


def wahl(model):
    T.load(model)
    recs = [json.loads(x) for x in open(os.path.join(EMO_DIR, "gen.jsonl"))]
    who = {l["id"]: l["who"] for l in LINES}
    bericht = {}
    for i in EMO:
        ref = os.path.join(REFDIR, f"{who[i]}.wav")
        kand = []
        for r in [r for r in recs if r["id"] == i]:
            w, sr = sf.read(os.path.join(EMO_DIR, f'{i}_e{r["j"]}.wav'), dtype="float32")
            kand.append(dict(r, sim=round(T.speaker_similarity(w, sr, ref), 3), neig=round(neigung(w, sr), 1)))
        alt, sr = sf.read(os.path.join(HERE, "tts_cache", f"{i}.wav"), dtype="float32")
        alt_info = dict(sim=round(T.speaker_similarity(alt, sr, ref), 3), neig=round(neigung(alt, sr), 1),
                        f0=round(T.pitch(alt, sr) or 0))
        ok = [k for k in kand if k["wer"] == 0 and 0 < k["f0"] <= F0_MAX[who[i]]]
        if not ok:
            bericht[i] = dict(gewinner=None, alt=alt_info, kandidaten=kand)
            print(i, "kein sauberer Kandidat – alter Take bleibt", flush=True)
            continue
        smax = max(k["sim"] for k in ok)
        ok = [k for k in ok if k["sim"] >= smax - (0.25 if who[i] == "fahrer" else 0.08)]
        best = max(ok, key=lambda k: k["neig"] + 0.01 * k["f0"])
        os.makedirs(os.path.join(HERE, "tts_cache", "alt"), exist_ok=True)
        ziel = os.path.join(HERE, "tts_cache", f"{i}.wav")
        sicher = os.path.join(HERE, "tts_cache", "alt", f"{i}.wav")
        if not os.path.exists(sicher):
            shutil.copy(ziel, sicher)
        shutil.copy(os.path.join(EMO_DIR, f'{i}_e{best["j"]}.wav'), ziel)
        bericht[i] = dict(gewinner=best["j"], alt=alt_info, kandidaten=kand)
        print(f'{i}: e{best["j"]} f0 {best["f0"]} sim {best["sim"]} neig {best["neig"]} | alt: {alt_info}', flush=True)
    json.dump(bericht, open(os.path.join(EMO_DIR, "wahl.json"), "w"), indent=1, ensure_ascii=False)


if __name__ == "__main__":
    if sys.argv[1] == "gen":
        gen(sys.argv[2], int(sys.argv[3]) if len(sys.argv) > 3 else 6)
    else:
        wahl(sys.argv[2])
