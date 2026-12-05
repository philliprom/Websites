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
    "v01": 0.45,         # Sekunde 0: Schranke knallt auf die Motorhaube, Glocken, Hupe, Zug-Signal
    "v02": 0.1, "v03": 0.75,   # vor v03: Rückwärtsgang, RUMMS in den Transporter
    "w00": 1.55,         # Aufprall -> weiß, Finn steht wieder vor der Schule (Herzschlag), Teil-2-Pille
    "w01": 0.35, "w02": 0.3, "w03": 0.25, "r4": 0.75, "w04": 0.35, "w05": 0.4, "w06": 0.25, "r5": 0.75, "w07": 0.35,
    "w08": 0.3,
    "f01": 2.1,          # Zeitsprung-Karte „08:18 / NOCH 3 MINUTEN“, dann im Auto: Verkehrsfunk
    "w09": 0.45, "w10": 0.25,
    "w11": 1.6,          # Kurve, der Bahnübergang taucht auf, vorn der gelbe Laster
    "r6": 0.75,
    "w12": 1.0,          # der Transporter hinten hupt
    "w13": 0.5,          # Lichter blinken, Glocken – Finn reißt die Handbremse hoch
    "w14": 3.5,          # Schranke vor der Motorhaube, der erste Zug donnert vorbei (8:21)
    "r7": 0.8, "w15": 0.4,
    "w16": 0.9,          # Lara reißt die Tür auf und rennt zur Schranke
    "w17": 1.1,          # sie duckt sich unter der Schranke durch, bleibt im Gleis hängen
    "w18": 0.75,         # Signalhorn von rechts
    "r8": 0.7, "w19": 0.45,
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
    if PROV or not os.path.exists(os.path.join(CACHE, f'{l["id"]}.wav')):   # Probe: Dauer geschätzt (13 Zeichen/s)
        if not PROV:
            print("fehlt (geschätzt):", l["id"])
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
                        words=None if (PROV or w is None) else words_of(os.path.join(TRIM, f'{l["id"]}.wav'))))
        t += d
    t += END_PAUSE
    events.append(dict(kind="endkarte", t=round(t, 3)))
    L = {o["id"]: o for o in out}
    S, E = (lambda i: L[i]["start"]), (lambda i: L[i]["end"])
    ev = dict(
        schranke_v=0.12,                                  # Vision: Schranke knallt auf die Motorhaube
        rueck_v=E("v02") + 0.12, rumms_v=E("v02") + 0.42,  # Rückwärts, Aufprall am Transporter
        aufprall_v=E("v03") + 0.35,                       # Zug trifft das Auto -> weiß
        schule=E("v03") + 0.35,
        sprung0=E("w08") + 0.25, sprung1=S("f01") - 0.3,  # Zeitsprung-Karte
        kurve=E("w10") + 0.1,                             # Bahnübergang kommt in Sicht
        hupe=S("w12") - GAP["w12"] + 0.2,                 # Transporter hupt
        anfahren=S("w12") + 0.55,                         # Wolff lässt die Kupplung kommen
        blinken=E("w12") - 0.25,                          # Lichtzeichen + Läutewerk
        handbremse=S("w13") + 0.3,                        # Finn reißt die Handbremse hoch
        schranke_ab=S("w13") + 0.55,                      # Schranken senken sich (ca. 2,6 s)
        zug1=E("w13") + 0.55,                             # Zugspitze von Zug 1 auf der Straßenmitte
        tuer=S("w15") + 0.95,                             # Lara stößt die Tür auf
        lauf=E("w15") + 0.05,                             # Lara rennt los
        unter=S("w16") + 1.2,                             # Lara duckt sich unter der Schranke durch
        stecken=E("w16") + 0.25,                          # ihr Schuh steckt in der Rille fest
        horn2=S("w18") - 0.6,                             # Signalhorn von Zug 2 (rechts)
    )
    events.append(dict(kind="weiss", t=round(ev["aufprall_v"], 3)))
    events.append(dict(kind="zeitsprung", t=round(ev["sprung0"], 3), t1=round(ev["sprung1"], 3),
                       text="08:18\nNOCH 3 MINUTEN"))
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
