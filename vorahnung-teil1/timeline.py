"""Zeitleiste aus den gewählten Stimmen: Stille abschneiden, Pausen setzen, Ereignisse (Vibration, Gong …).

  python3 timeline.py  ->  timeline.json, tts_cache/trim/<id>.wav
"""
import json
import os
import shutil

import numpy as np
import soundfile as sf

from story import LINES

HERE = os.path.dirname(os.path.abspath(__file__))
CACHE = os.path.join(HERE, "tts_cache")
TRIM = os.path.join(CACHE, "trim")

# Pause VOR der Zeile (Sekunden); Standard 0.2
GAP = {   # Pause VOR der Zeile
    "v03": 2.89,         # davor 2,65 s Vorschau: der Bus kracht durchs Geländer (Text-Haken), weißer Blitz
    "v02": 0.2,
    "v04": 1.6,          # Gurt reißt, Rohre überschlagen sich, eins knallt in die Frontscheibe
    "v05": 1.0,          # Außen: Bus bricht aus, durchs Geländer, kippt über die Kante
    "w01": 1.3,          # schwarz, Herzschlag – Finn wacht auf (Summe der Pausen wie vorher: ab w01 alles gleich)
    "w02": 0.25, "w03": 0.5, "r1": 0.6, "w04": 0.4, "w05": 0.2, "w06": 0.2, "w07": 0.2, "w08": 0.3, "w09": 0.2,
    "w10": 2.6,          # Tür zu, der Bus fährt ohne sie los
    "w11": 1.9,          # „12 MINUTEN SPÄTER“, Sirenen
    "w12": 0.3, "r2": 0.6, "w13": 0.3, "r3": 0.6, "w14": 0.4,
}
PROV = os.environ.get("PROV") == "1"   # Probe-Zeitleiste ohne Stimmen (13 Zeichen/s geschätzt)
END_PAUSE = 1.4
END_CARD = 4.0
REGEL_TEMPO = 1.0       # keine künstliche Beschleunigung mehr (klang unnatürlich)
MAX_PAUSE = 0.45        # nur sehr lange Pausen innerhalb einer Zeile kürzen


def cap_pauses(w, sr, max_pause=MAX_PAUSE, thr_db=-40):
    win = int(0.02 * sr)
    env = np.sqrt(np.convolve(w ** 2, np.ones(win) / win, mode="same"))
    quiet = env < env.max() * 10 ** (thr_db / 20)
    out, i, n = [], 0, len(w)
    while i < n:
        if quiet[i]:
            j = i
            while j < n and quiet[j]:
                j += 1
            run = j - i
            keep = min(run, int(max_pause * sr))
            out.append(w[i:i + keep // 2])
            out.append(w[j - (keep - keep // 2):j])
            i = j
        else:
            j = i
            while j < n and not quiet[j]:
                j += 1
            out.append(w[i:j])
            i = j
    return np.concatenate(out) if out else w


def tempo(w, sr, factor):
    import parselmouth
    from parselmouth.praat import call
    snd = parselmouth.Sound(w.astype(np.float64), sampling_frequency=sr)
    out = call(snd, "Lengthen (overlap-add)", 75, 400, factor)
    return np.asarray(out.values[0], dtype=np.float32)


def apply_manual():
    p = os.path.join(CACHE, "auswahl_manuell.json")
    if not os.path.exists(p):
        return
    for i, j in json.load(open(p)).items():
        src = os.path.join(CACHE, "kandidaten", f"{i}_{j}.wav")
        if os.path.exists(src):
            shutil.copy(src, os.path.join(CACHE, f"{i}.wav"))


def trim(w, sr, thr_db=-38, pad=0.04):
    a = np.abs(w)
    win = int(0.01 * sr)
    env = np.convolve(a, np.ones(win) / win, mode="same")
    thr = env.max() * 10 ** (thr_db / 20)
    idx = np.where(env > thr)[0]
    if not len(idx):
        return w
    s = max(0, idx[0] - int(pad * sr))
    e = min(len(w), idx[-1] + int(pad * 1.5 * sr))
    return w[s:e]


def words_of(path):
    """Wortzeiten (Whisper) relativ zum Zeilenbeginn, für genaue Untertitel."""
    try:
        from faster_whisper import WhisperModel
        from scipy.signal import resample_poly
    except ImportError:
        return None
    global _ASR
    if "_ASR" not in globals():
        _ASR = WhisperModel(os.environ.get("QA_WHISPER", "small"), device="cpu", compute_type="int8")
    w, sr = sf.read(path, dtype="float32")
    segs, _ = _ASR.transcribe(resample_poly(w, 16000, sr).astype(np.float32), language="de", word_timestamps=True,
                              beam_size=5)
    return [[round(x.start, 3), round(x.end, 3), x.word.strip()] for s_ in segs for x in s_.words]


def dauer_von(l):
    if PROV:
        return None, max(0.8, len(l["say"]) / 13.0), 24000
    w, sr = sf.read(os.path.join(CACHE, f'{l["id"]}.wav'), dtype="float32")
    if w.ndim > 1:
        w = w.mean(1)
    w = cap_pauses(trim(w, sr), sr, MAX_PAUSE)
    return w, len(w) / sr, sr


def main():
    os.makedirs(TRIM, exist_ok=True)
    seen_n, t, out, events, sr = set(), 0.0, [], [], 24000
    for l in LINES:
        w, d, sr = dauer_von(l)
        if w is not None:
            sf.write(os.path.join(TRIM, f'{l["id"]}.wav'), w, sr)
        gap = GAP.get(l["id"], 0.2)
        if l["kind"] == "regel" and l["n"] not in seen_n:
            seen_n.add(l["n"])
            events.append(dict(kind="buzz", t=round(t + 0.1, 3), regel=l["n"]))
        t += gap
        out.append(dict(id=l["id"], who=l["who"], kind=l["kind"], start=round(t, 3), end=round(t + d, 3), dur=round(d, 3),
                        sub=l["sub"], rot=l.get("rot", []), n=l.get("n"),
                        words=None if PROV else words_of(os.path.join(TRIM, f'{l["id"]}.wav'))))
        t += d
    t += END_PAUSE
    events.append(dict(kind="endkarte", t=round(t, 3)))
    L = {o["id"]: o for o in out}
    t_zu = L["w10"]["start"] - GAP["w10"] + 0.9                       # Bustür geht zu (shots.py 12_abfahrt)
    events.append(dict(kind="schwarz", t=round(L["v05"]["end"] + 0.15, 3), t1=round(L["w01"]["start"] - 0.35, 3)))
    riss, aussen = L["v04"]["start"] - 0.15, L["v04"]["end"] + 0.15        # wie shots.py crash_zeiten()
    events.append(dict(kind="weiss", t=round(L["v03"]["start"] - 0.25, 3)))   # Schnitt von der Vorschau in die Vision
    events.append(dict(kind="riss", t=round(riss, 3), t1=round(aussen, 3)))
    events.append(dict(kind="weiss", t=round(riss, 3)))
    events.append(dict(kind="weiss", t=round(aussen + 0.6, 3)))
    events.append(dict(kind="countdown", t=round(L["w01"]["start"] - 0.3, 3), t1=round(t_zu, 3)))
    events.append(dict(kind="zeitsprung", t=round(L["w10"]["end"] + 0.25, 3), t1=round(L["w11"]["start"] - 0.25, 3),
                       text="12 MINUTEN SPÄTER"))
    total = round(t + END_CARD, 3)
    json.dump(dict(lines=out, events=events, total=total, sr=sr, vorlaeufig=PROV),
              open(os.path.join(HERE, "timeline.json"), "w"), indent=1, ensure_ascii=False)
    for o in out:
        print(f'{o["start"]:7.2f} {o["end"]:7.2f} {o["who"]:7} {o["sub"][:60]}')
    print("Gesamt", total, "s")


if __name__ == "__main__":
    main()
