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
GAP = {
    "c01": 0.1,          # Noah flüstert den Catcher sofort: „Einer lügt mich an.“
    "c02": 0.15,         # „Heute weiß ich, wer.“
    "s01": 0.35,         # Sander hinter der Tür: „Ich zähle bis drei. Eins.“
    # Abstimmungs-Block (A: ZU POHL / B: NICHT ZU POHL) – wird auf gleiche Länge gebracht (FIX_SHARED)
    "x1a": 0.7, "x2a": 0.3, "r18a": 0.85, "x4a": 0.3,
    "x1b": 0.7, "r18b": 0.85, "x3b": 0.3, "x4b": 0.25,
    "s02": 1.1,          # zur Tür hinter dem Pult – „Zwei.“
    "s03": 1.2,          # Tür auf, durch – „Drei.“ – Sander bricht die Klassentür auf
    "p01": 3.6,          # „Drei.“ – Tür fliegt auf, Sander kommt rein, Noah rennt weg; Schnitt: Keller, Schlüssel
    "b02": 1.1,          # rein, Pohl schließt die Tür, hinten steht jemand
    "v01": 0.6, "b03": 0.3, "n03": 0.5, "v02": 0.45,
    "n04": 0.7, "v03": 0.6,
    "b04": 0.5, "v04": 0.35, "b05": 0.3, "p02": 0.35,
    "s04": 1.3,          # die Klinke wird gedrückt
    "n05": 0.45,
    "l01": 1.6,          # Sirenen, Blaulicht durchs Kellerfenster
    "s05": 0.35,
    "l02": 1.9,          # Absätze rennen weg, Tür geht auf: Lina
    "b06": 0.35,
    "r19": 0.95,         # letzte Vibration: Absender PAPA
}
END_PAUSE = 2.2         # Noah schaut hoch: Papa steckt sein Handy weg und lächelt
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


def main():
    os.makedirs(TRIM, exist_ok=True)
    if not os.path.exists(os.path.join(CACHE, "auswahl2.json")):
        apply_manual()  # alte Auswahl (Runde 1)
    seen_n = set()
    t = 0.0
    from story import ZWEIG

    def block_len(lines):
        tot = 0.0
        for l_ in lines:
            w_, sr_ = sf.read(os.path.join(CACHE, f'{l_["id"]}.wav'), dtype="float32")
            w_ = cap_pauses(trim(w_.mean(1) if w_.ndim > 1 else w_, sr_), sr_, MAX_PAUSE)
            tot += GAP.get(l_["id"], 0.2) + len(w_) / sr_
        return tot
    blk = max(block_len(ZWEIG["A"]), block_len(ZWEIG["B"]))
    zweig_ids = {l_["id"] for v in ZWEIG.values() for l_ in v}
    t_zweig = None
    out = []
    events = [dict(kind="alarm_start", t=0.0)]
    for l in LINES:
        w, sr = sf.read(os.path.join(CACHE, f'{l["id"]}.wav'), dtype="float32")
        if w.ndim > 1:
            w = w.mean(1)
        w = trim(w, sr)
        w = cap_pauses(w, sr, MAX_PAUSE)
        if l["kind"] == "regel" and REGEL_TEMPO != 1.0:
            w = tempo(w, sr, REGEL_TEMPO)
        sf.write(os.path.join(TRIM, f'{l["id"]}.wav'), w, sr)
        gap = GAP.get(l["id"], 0.2)
        if l["id"] in zweig_ids and t_zweig is None:
            t_zweig = t
        if l["id"] == "s02":     # gemeinsamer Teil beginnt in beiden Fassungen zur selben Zeit
            t = t_zweig + blk
        if l["kind"] == "regel" and l["n"] not in seen_n:
            seen_n.add(l["n"])
            events.append(dict(kind="buzz", t=round(t + 0.1, 3), regel=l["n"]))
        elif l["kind"] == "regel" and l["id"].endswith("b"):   # Teil 5: zweite Nachricht mit derselben Nummer
            t1 = [e["t"] for e in events if e["kind"] == "buzz" and e.get("regel") == l["n"]][0]
            events.append(dict(kind="buzz", t=round(t1 + 0.45, 3), regel=l["n"], zweite=True))
        t += gap
        d = len(w) / sr
        out.append(dict(id=l["id"], who=l["who"], kind=l["kind"], start=round(t, 3), end=round(t + d, 3),
                        dur=round(d, 3), sub=l["sub"], rot=l.get("rot", []), n=l.get("n"),
                        words=words_of(os.path.join(TRIM, f'{l["id"]}.wav'))))   # auch Regeln (für Ampel-Timing u. Ä.)
        t += d
    t += END_PAUSE
    events.append(dict(kind="endkarte", t=round(t, 3)))
    total = round(t + END_CARD, 3)
    json.dump(dict(lines=out, events=events, total=total, sr=sr, zweig=[round(t_zweig, 3), round(t_zweig + blk, 3)]),
              open(os.path.join(HERE, "timeline.json"), "w"), indent=1, ensure_ascii=False)
    for o in out:
        print(f'{o["start"]:7.2f} {o["end"]:7.2f} {o["who"]:9} {o["sub"][:60]}')
    print("Gesamt", total, "s")


if __name__ == "__main__":
    main()
