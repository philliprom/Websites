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
    "c01": 0.1,          # Blitz, Mo hämmert ans Türfenster
    "c02": 0.45,         # Klopfen aus dem Nebenraum
    "c03": 0.25,
    "xa1": 0.5, "xa2": 2.0,   # A: aufschließen, Tür auf, „Mo“ stolpert rein
    "xa3": 0.6, "r6a": 0.6, "xa4": 1.6,   # A: es starrt erst schweigend
    "xb1": 0.5, "xb2": 0.15, "xb3": 1.3,   # B: Rütteln hört auf, Stille
    "r6b": 0.6, "xb4": 1.0,  # weiße Augen tauchen im Fenster auf
    "g01": 0.35, "g02": 0.25, "r7": 0.6, "g03": 0.3, "g04": 0.3, "g05": 0.3,
    "g06": 1.4,          # Tür zum Nebenraum geht auf, Mo kommt raus
    "g07": 0.25, "r8": 0.6, "g08": 0.4, "g09": 0.2, "g10": 0.35,
}
SCHWARZ = 2.0            # Blitz nach der letzten Zweig-Zeile, schwarz, Flackern: so lange bis zum gemeinsamen Teil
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
    from story import GEMEINSAM, ZWEIG
    os.makedirs(TRIM, exist_ok=True)
    blk = {v: sum(GAP.get(l_["id"], 0.2) + dauer_von(l_)[1] for l_ in ZWEIG[v]) for v in ZWEIG}
    BLK = max(blk.values())
    print("Zweig-Längen:", {k: round(v, 2) for k, v in blk.items()})
    zweig_ids = {l_["id"] for v in ZWEIG.values() for l_ in v}
    seen_n, t, t_zweig, out, events, sr = set(), 0.0, None, [], [], 24000
    for l in LINES:
        w, d, sr = dauer_von(l)
        if w is not None:
            sf.write(os.path.join(TRIM, f'{l["id"]}.wav'), w, sr)
        gap = GAP.get(l["id"], 0.2)
        if l["id"] in zweig_ids and t_zweig is None:
            t_zweig = t
        if l["id"] == GEMEINSAM[0]["id"]:   # Zweig zu Ende: Blitz, schwarz; gemeinsamer Teil in beiden Fassungen gleich
            t_blitz = t + 0.35
            t_gem = t_zweig + BLK + SCHWARZ
            events.append(dict(kind="blitz", t=round(t_blitz, 3), nah=True))
            events.append(dict(kind="schwarz", t=round(t_blitz + 0.2, 3), t1=round(t_gem - 0.45, 3)))
            t = t_gem
        if l["kind"] == "regel" and l["n"] not in seen_n:
            seen_n.add(l["n"])
            events.append(dict(kind="buzz", t=round(t + 0.1, 3), regel=l["n"]))
        t += gap
        out.append(dict(id=l["id"], who=l["who"], kind=l["kind"], start=round(t, 3), end=round(t + d, 3), dur=round(d, 3),
                        sub=l["sub"], rot=l.get("rot", []), n=l.get("n"), fake=l.get("fake", False),
                        words=None if PROV else words_of(os.path.join(TRIM, f'{l["id"]}.wav'))))
        t += d
    t += END_PAUSE
    events.append(dict(kind="endkarte", t=round(t, 3)))
    L = {o["id"]: o for o in out}
    events.append(dict(kind="blitz", t=0.0, nah=True))                                # erstes Bild: Blitz
    events.append(dict(kind="blitz", t=round(L["g06"]["start"] + 0.6, 3), nah=False))
    total = round(t + END_CARD, 3)
    json.dump(dict(lines=out, events=events, total=total, sr=sr, vorlaeufig=PROV),
              open(os.path.join(HERE, "timeline.json"), "w"), indent=1, ensure_ascii=False)
    for o in out:
        print(f'{o["start"]:7.2f} {o["end"]:7.2f} {o["who"]:7} {o["sub"][:60]}')
    print("Gesamt", total, "s")


if __name__ == "__main__":
    main()
