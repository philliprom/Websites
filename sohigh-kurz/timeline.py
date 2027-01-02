"""Zeitleiste der Kurzfolge: Abschnitte hintereinander, kurze Pausen (Werte in story.py der Folge),
Wortzeiten per Whisper (für die Wort-für-Wort-Untertitel und Schnitte auf Wörter), Ereignisse (Refrain, Schilder).

  FOLGE=<name> QA_WHISPER=<whisper-medium> vx/bin/python timeline.py        -> timeline.json, tts_cache/trim/<id>.wav
  FOLGE=<name> PROV=1 vx/bin/python timeline.py                                    Probe ohne Stimmen (Dauer geschätzt)
"""
import difflib
import json
import os
import subprocess
import sys

import numpy as np

import pfad
import story as ST
from story import LINES

CACHE = os.path.join(pfad.EP, "tts_cache")
TRIM = os.path.join(CACHE, "trim")
PROV = os.environ.get("PROV") == "1"
START = 0.05
GAP = getattr(ST, "GAP", {})                       # Pause VOR dem Abschnitt (s)
GAP_STD = getattr(ST, "GAP_STD", 0.12)
MAX_PAUSE = {"erzaehler": 0.20}                    # Pausen im Abschnitt kappen: Satzgrenzen hörbar, aber kein Leerlauf
MAX_PAUSE_STD = 0.3
MAX_PAUSE_ID = getattr(ST, "MAX_PAUSE_ID", {})
PAUSE_NACH = getattr(ST, "PAUSE_NACH", {})         # nach Wort k zusätzliche Stille (nur an Satzgrenzen)
WORTZEIT = getattr(ST, "WORTZEIT", {})             # {Zeile: {Wort: (Anfang, Ende)}} in Sekunden ab Zeilenanfang, wo die Spracherkennung danebenliegt
TEMPO = getattr(ST, "TEMPO", {})                   # Aufnahmen leicht anziehen (Tonhöhe bleibt), damit alle Sätze gleich schnell laufen
ENDE = getattr(ST, "ENDE", 0.35)                   # kurz stehen lassen, dann läuft das Video in den Anfang


def trim(w, sr, thr_db=-38, pad=0.03):
    a = np.abs(w)
    win = max(1, int(0.01 * sr))
    env = np.convolve(a, np.ones(win) / win, mode="same")
    idx = np.where(env > env.max() * 10 ** (thr_db / 20))[0]
    if not len(idx):
        return w
    return w[max(0, idx[0] - int(pad * sr)):min(len(w), idx[-1] + int(pad * 1.5 * sr))]


def cap_pauses(w, sr, max_pause, thr_db=-40):
    win = max(1, int(0.02 * sr))
    env = np.sqrt(np.convolve(w ** 2, np.ones(win) / win, mode="same"))
    quiet = env < env.max() * 10 ** (thr_db / 20)
    out, i, n = [], 0, len(w)
    while i < n:
        j = i
        while j < n and quiet[j] == quiet[i]:
            j += 1
        if quiet[i]:
            keep = min(j - i, int(max_pause * sr))
            out.append(w[i:i + keep // 2])
            out.append(w[j - (keep - keep // 2):j])
        else:
            out.append(w[i:j])
        i = j
    return np.concatenate(out) if out else w


def anziehen(w, sr, f):
    """Tempo ändern, Tonhöhe behalten (ffmpeg atempo)."""
    r = subprocess.run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-f", "f32le", "-ar", str(sr), "-ac", "1", "-i", "pipe:0",
                        "-af", f"atempo={f}", "-f", "f32le", "-ar", str(sr), "pipe:1"], input=w.astype(np.float32).tobytes(),
                       capture_output=True, check=True)
    return np.frombuffer(r.stdout, dtype=np.float32).copy()


def _tokens(words):
    """Anzeigewörter -> normierte Teilwörter mit Rückverweis (Drecks-Sekte = drecks + sekte)."""
    import asr
    toks = []
    for k, w in enumerate(words):
        for t in asr.norm(w.replace("hai", "high")):
            toks.append((asr.norm(t)[0] if asr.norm(t) else t, k))
    return toks


def ausrichten(sub, hyp_words, dur):
    """Whisper-Wörter [(wort, a, b, p)] auf die Anzeigewörter von sub legen (Sequenzabgleich), Lücken interpolieren."""
    disp = sub.split()
    rt = _tokens(disp)
    ht = []
    for w, a, b, _p in hyp_words:
        for t, _k in _tokens([w]):
            ht.append((t, a, b))
    times = [[None, None] for _ in disp]
    sm = difflib.SequenceMatcher(a=[t for t, _ in rt], b=[t for t, _, _ in ht], autojunk=False)
    for blk in sm.get_matching_blocks():
        for j in range(blk.size):
            k = rt[blk.a + j][1]
            _, a, b = ht[blk.b + j]
            times[k][0] = a if times[k][0] is None else min(times[k][0], a)
            times[k][1] = b if times[k][1] is None else max(times[k][1], b)
    # Lücken: zwischen bekannten Nachbarn anteilig nach Zeichenzahl
    n = len(disp)
    k = 0
    while k < n:
        if times[k][0] is not None:
            k += 1
            continue
        j = k
        while j < n and times[j][0] is None:
            j += 1
        a = times[k - 1][1] if k > 0 else 0.0
        b = times[j][0] if j < n else dur
        L = sum(len(disp[i]) for i in range(k, j))
        t = a
        for i in range(k, j):
            d = (b - a) * len(disp[i]) / max(L, 1)
            times[i] = [t, t + d]
            t += d
        k = j
    return [[round(a, 3), round(b, 3), w] for (a, b), w in zip(times, disp)]


def pause_einfuegen(w, sr, words, k, extra):
    """Stille nach Wort k einfügen: Schnitt an der leisesten Stelle zwischen Wort k und k+1, kurze Blenden."""
    a0, b0 = words[k][1] - 0.04, words[k + 1][0] + 0.04
    i0, i1 = int(a0 * sr), int(b0 * sr)
    hop = max(1, int(0.005 * sr))
    win = int(0.02 * sr)
    best, cut = None, (i0 + i1) // 2
    for i in range(i0, max(i0 + 1, i1 - win), hop):
        e = float(np.mean(w[i:i + win] ** 2))
        if best is None or e < best:
            best, cut = e, i + win // 2
    f = int(0.006 * sr)
    w = w.copy()
    w[cut - f:cut] *= np.linspace(1, 0, f)
    w[cut:cut + f] *= np.linspace(0, 1, f)
    w = np.concatenate([w[:cut], np.zeros(int(extra * sr), dtype=w.dtype), w[cut:]])
    t_cut = cut / sr
    words = [[round(x + (extra if x >= t_cut else 0), 3), round(y + (extra if y > t_cut else 0), 3), z]
             for x, y, z in words]
    # Wort k+1 beginnt erst nach der eingefügten Stille (Whisper legt den Anfang manchmal in die Pause davor)
    nach = round(t_cut + extra, 3)
    if words[k + 1][0] < nach:
        words[k + 1][0] = nach
        words[k + 1][1] = max(words[k + 1][1], round(nach + 0.08, 3))
    return w, len(w) / sr, words


def main():
    import soundfile as sf
    os.makedirs(TRIM, exist_ok=True)
    t, out, sr = START, [], 24000
    for l in LINES:
        p = os.path.join(CACHE, f'{l["id"]}.wav')
        words = None
        if PROV or not os.path.exists(p):
            if not PROV:
                print("fehlt (geschätzt):", l["id"])
            d = max(0.7, len(l["say"].split()) / 2.9)
            n = len(l["sub"].split())
            words = [[round(d * k / n, 3), round(d * (k + 1) / n, 3), w] for k, w in enumerate(l["sub"].split())]
        else:
            w, sr = sf.read(p, dtype="float32")
            if w.ndim > 1:
                w = w.mean(1)
            w = cap_pauses(trim(w, sr), sr, MAX_PAUSE_ID.get(l["id"], MAX_PAUSE.get(l["who"], MAX_PAUSE_STD)))
            if l["id"] in TEMPO:
                w = anziehen(w, sr, TEMPO[l["id"]])
            sf.write(os.path.join(TRIM, f'{l["id"]}.wav'), w, sr)
            d = len(w) / sr
            import asr
            hw, _ = asr.words(w, sr)
            words = ausrichten(l["sub"], hw, d)
            for k_, (a_, b_) in WORTZEIT.get(l["id"], {}).items():
                words[k_][0], words[k_][1] = a_, b_
            for k_, extra_ in sorted(PAUSE_NACH.get(l["id"], [])):
                w, d, words = pause_einfuegen(w, sr, words, k_, extra_)
            if l["id"] in PAUSE_NACH:
                sf.write(os.path.join(TRIM, f'{l["id"]}.wav'), w, sr)
        t += GAP.get(l["id"], GAP_STD)
        out.append(dict(id=l["id"], who=l["who"], kind=l["kind"], start=round(t, 3), end=round(t + d, 3), dur=round(d, 3),
                        sub=l["sub"], gelb=l["gelb"], schilder=l["schilder"], refrain=l.get("refrain"),
                        sprechblase=l.get("sprechblase", False), farbe=l.get("farbe", {}), words=words))
        t += d
    total = round(t + ENDE, 3)
    events = []
    for o in out:
        if o["refrain"] is not None:
            k = o["refrain"]
            events.append(dict(kind="refrain", t=round(o["start"] + o["words"][k][0], 3),
                               high=round(o["start"] + o["words"][k + 4][0], 3), id=o["id"]))
        for (k, text, art) in o["schilder"]:
            events.append(dict(kind="schild", t=round(o["start"] + o["words"][k][0], 3), text=text, art=art, id=o["id"]))
    events.sort(key=lambda e: e["t"])
    json.dump(dict(lines=out, events=events, total=total, sr=sr, vorlaeufig=PROV),
              open(os.path.join(pfad.EP, "timeline.json"), "w"), indent=1, ensure_ascii=False)
    for o in out:
        print(f'{o["start"]:6.2f} {o["end"]:6.2f} {o["who"]:9} {o["sub"][:70]}')
    print("Gesamt", total, "s")


if __name__ == "__main__":
    main()
