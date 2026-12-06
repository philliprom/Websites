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
GAP = {   # Pause VOR der Zeile (Teil 4 · Finale, beide Zweige)
    "v01": 0.55,         # Sekunde 0: der Draht liegt funkensprühend auf Wolffs Haube und beginnt zu rutschen
    "v02": 0.5,          # Aufschlag auf dem Asphalt (Blitz), Funken kriechen auf Finn zu
    "a01": 1.9, "b01": 1.9,     # weiß, Catcher, dann klingelt das Handy: UNBEKANNTE NUMMER
    "a02": 0.4, "a03": 0.25, "a04": 0.55, "a05": 0.3,
    "b02": 1.0,          # weggedrückt, sofort vibriert es: Regel 12 als Nachricht
    "b03": 0.45, "b04": 0.3,
    "c01": 1.0,          # Stille, Knistern: der Draht rutscht wirklich
    "c02": 0.45, "c03": 0.15, "c04": 0.5,
    "c05": 1.7,          # alle schieben sich weg, dann sind die Funken weg (Strom aus)
    "r13": 1.3, "c06": 0.5, "c07": 0.35,
    "r1": 1.0,           # Finn tippt Regel 1 und schickt sie ab
}
PROV = os.environ.get("PROV") == "1"   # Probe-Zeitleiste ohne Stimmen (13 Zeichen/s geschätzt)
END_PAUSE = 2.5     # Teil 4: „Zugestellt 07:42“ muss wirken, bevor ENDE kommt
END_CARD = 4.0
REGEL_TEMPO = 1.0       # keine künstliche Beschleunigung mehr (klang unnatürlich)
MAX_PAUSE = 0.45        # nur sehr lange Pausen innerhalb einer Zeile kürzen
PAUSE = {"v02": 0.22, "c02": 0.22}    # Panikrufe in einem Atemzug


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
    if PROV or not os.path.exists(os.path.join(CACHE, f'{l["id"]}.wav')):   # Probe: Dauer geschätzt (13 Zeichen/s)
        if not PROV:
            print("fehlt (geschätzt):", l["id"])
        return None, max(0.8, len(l["say"]) / 13.0), 24000
    w, sr = sf.read(os.path.join(CACHE, f'{l["id"]}.wav'), dtype="float32")
    if w.ndim > 1:
        w = w.mean(1)
    w = cap_pauses(trim(w, sr), sr, PAUSE.get(l["id"], MAX_PAUSE))
    return w, len(w) / sr, sr


def main():
    os.makedirs(TRIM, exist_ok=True)
    seen_n, t, out, events, sr = set(), 0.0, [], [], 24000
    for l in LINES:
        w, d, sr = dauer_von(l)
        if w is not None:
            sf.write(os.path.join(TRIM, f'{l["id"]}.wav'), w, sr)
        gap = GAP.get(l["id"], 0.2)
        if l["kind"] == "regel" and l["n"] not in seen_n and l["who"] != "ich" and l["id"] != "r1":
            seen_n.add(l["n"])
            events.append(dict(kind="buzz", t=round(t + max(0.1, gap - 0.65), 3), regel=l["n"]))   # kurz vor der Regel
        t += gap
        out.append(dict(id=l["id"], who=l["who"], kind=l["kind"], start=round(t, 3), end=round(t + d, 3), dur=round(d, 3),
                        sub=l["sub"], rot=l.get("rot", []), n=l.get("n"),
                        words=None if (PROV or w is None) else words_of(os.path.join(TRIM, f'{l["id"]}.wav'))))
        t += d
    t += END_PAUSE
    events.append(dict(kind="endkarte", t=round(t, 3)))
    L = {o["id"]: o for o in out}
    S, E = (lambda i: L[i]["start"]), (lambda i: L[i]["end"])
    zw = "b" if "b01" in L else "a"
    ev = dict(
        rutsch_v=S("v01") + 0.15,                         # Vision: der Draht rutscht von der Haube
        weiss_v=E("v02") + 0.25,                          # ein Bogen springt vom Boden hoch -> weiß
        anruf=(S("a01") if zw == "a" else S("b01")) - 1.35,   # das Handy klingelt
        rutsch=S("c01") - 0.3,                            # Wirklichkeit: der Draht rutscht
        schritte=E("c03") + 0.05,                         # alle schieben sich mit kleinen Schritten weg
        strom_weg=E("c04") + 0.75,                        # Funken erlöschen: der Strom ist weg
        tippen=S("r1") - 0.6,                             # Finn tippt Regel 1
        senden=E("r1") + 0.25,                            # abgeschickt …
    )
    ev["zugestellt"] = ev["senden"] + 0.55                # … zugestellt um 07:42
    if zw == "a":
        ev["ran"] = S("a01") - 0.3                        # A: Finn nimmt ab (Lautsprecher)
        ev["aufgelegt"] = E("a03") + 0.35                 # das Gespräch bricht ab
    else:
        ev["weg"] = E("b01") + 0.05                       # B: Finn drückt weg
    events.append(dict(kind="weiss", t=round(ev["weiss_v"], 3)))
    for k, v in ev.items():
        events.append(dict(kind=k, t=round(v, 3)))
    total = round(t + END_CARD, 3)
    json.dump(dict(lines=out, events=events, total=total, sr=sr, vorlaeufig=PROV),
              open(os.path.join(HERE, "timeline.json"), "w"), indent=1, ensure_ascii=False)
    for o in out:
        print(f'{o["start"]:7.2f} {o["end"]:7.2f} {o["who"]:7} {o["sub"][:60]}')
    print("Gesamt", total, "s")


if __name__ == "__main__":
    main()
