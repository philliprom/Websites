"""Sprecherstimme für ALTE AKTEN (Qwen3-TTS, lokal) und Auswahl per Whisper.

  QWEN_DTYPE=bf16 qw/bin/python stimme.py entwurf <VoiceDesign>      Stimmentwürfe -> tts_cache/entwurf/<name>_<seed>.wav
  QA_WHISPER=<medium> vx/bin/python stimme.py messen entwurf          Text, p(de), Tonhöhe, Tempo der Entwürfe
  QWEN_DTYPE=bf16 REF=<name_seed> qw/bin/python stimme.py klon <Base> [ids]   jede Zeile als Klon -> tts_cache/takes/
  QA_WHISPER=<medium> vx/bin/python stimme.py messen takes            Prüfung aller Takes -> takes/mess.json
  QA_WHISPER=<medium> REF=<name_seed> vx/bin/python stimme.py wahl    beste Takes -> tts_cache/<id>.wav

Auswahl: Text exakt (WER 0), deutscher Klang p(de) ≥ 0,85, Tonhöhe nah an der Referenz, dann sicherste Erkennung.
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
from story import ERZAEHLER, LINES, SAY  # noqa: E402

CACHE = os.path.join(HERE, "tts_cache")
ENTWURF = os.path.join(CACHE, "entwurf")
TAKES = os.path.join(CACHE, "takes")
REF = os.environ.get("REF", "tief_11")
DE = "Native German speaker with clear standard German pronunciation, no accent."
PROBE = ("Und trotzdem nimmt er an einem einzigen Tag ein ganzes Rathaus ein. Mit einer Uniform vom Trödler. "
         "Das ist der Fall Köpenick.")
STIMMEN = {
    "tief": ERZAEHLER,
    "doku": "A German male narrator around fifty, like a classic TV crime documentary voice. " + DE +
            " Dark, warm bass voice, calm and controlled, slow pace, every sentence weighed, slightly mysterious.",
    "rau": "A German man in his late thirties with a raspy, low, intense voice. " + DE +
           " He narrates a true crime story for social media, tense and gripping, medium pace, short pauses.",
    "podcast": "A German male podcaster around thirty with a clear, dark, confident voice. " + DE +
               " True-crime podcast style, engaging and suspenseful, medium pace, crisp articulation.",
}
SEEDS = (11, 29)
# von Hand festgelegte Takes (alle mit WER 0): l01 abgehackt wie im Text („Ein Schuster. Vorbestraft.“) statt als Aufzählung
FEST = {"l01": "l01_kramer_4"}
VARIANTEN = [(1, 0.8), (2, 0.9)]
if os.environ.get("VAR"):                     # z. B. VAR="3:0.85,4:0.75" für weitere Takes einzelner Zeilen
    VARIANTEN = [(int(v.split(":")[0]), float(v.split(":")[1])) for v in os.environ["VAR"].split(",")]


def entwurf(model):
    import qwen3_engine as T
    T.load(model)
    os.makedirs(ENTWURF, exist_ok=True)
    for name, desc in STIMMEN.items():
        for s in SEEDS:
            p = os.path.join(ENTWURF, f"{name}_{s}.wav")
            if os.path.exists(p):
                continue
            t0 = time.time()
            w = T.design(PROBE, desc, seed=s)
            sf.write(p, w, T.sample_rate())
            print(f"{name}_{s}: {len(w) / T.sample_rate():.1f} s Audio in {time.time() - t0:.0f} s", flush=True)


def klon(model, ids):
    import qwen3_engine as T
    T.load(model)
    os.makedirs(TAKES, exist_ok=True)
    ref, ref_text = _ref()
    for lid, say in LINES:
        if ids and lid not in ids:
            continue
        for seed, temp in VARIANTEN:
            p = os.path.join(TAKES, f"{lid}_{REF}_{seed}.wav")
            if os.path.exists(p):
                continue
            t0 = time.time()
            w = T.clone(say, ref, ref_text, seed=seed, temperature=temp)
            sf.write(p, w, T.sample_rate())
            print(f"{lid}_{REF}_{seed}: {len(w) / T.sample_rate():.1f} s in {time.time() - t0:.0f} s", flush=True)


def _ref():
    """Referenz: tts_cache/refs/<REF>.wav mit Text (vorhandene Stimme) oder ein Entwurf aus tts_cache/entwurf/."""
    p = os.path.join(CACHE, "refs", f"{REF}.wav")
    if os.path.exists(p):
        return p, open(p[:-4] + ".txt").read().strip()
    return os.path.join(ENTWURF, f"{REF}.wav"), PROBE


def _f0(w, sr):
    import parselmouth
    from parselmouth.praat import call
    snd = parselmouth.Sound(w.astype(np.float64), sampling_frequency=sr)
    f = call(call(snd, "To Pitch", 0.0, 60, 400), "Get quantile", 0, 0, 0.5, "Hertz")
    return float(f) if f == f and f > 0 else 0.0


def _rand_db(w, sr):
    """Pegel im ersten und letzten 20-ms-Stück (abgeschnittene Laute erkennen)."""
    n = max(1, int(0.02 * sr))
    a, b = w[:n], w[-n:]
    return max(20 * np.log10(np.sqrt(np.mean(a ** 2)) + 1e-9), 20 * np.log10(np.sqrt(np.mean(b ** 2)) + 1e-9))


def messen(wo):
    import asr
    m = asr.model()
    ordner = ENTWURF if wo == "entwurf" else TAKES
    p_json = os.path.join(ordner, "mess.json")
    rows = json.load(open(p_json)) if os.path.exists(p_json) else {}
    for f in sorted(os.listdir(ordner)):
        if not f.endswith(".wav") or f[:-4] in rows:
            continue
        lid = f.split("_")[0]
        ref_text = PROBE if wo == "entwurf" else SAY.get(lid)
        if ref_text is None:
            continue
        w, sr = sf.read(os.path.join(ordner, f), dtype="float32")
        w = w.mean(1) if w.ndim > 1 else w
        ws, hyp = asr.words(w, sr)
        _, info = m.transcribe(asr._16k(w, sr), language=None, beam_size=1)
        pde = dict(info.all_language_probs or []).get("de", 0.0)
        dauer = (ws[-1][2] - ws[0][1]) if ws else len(w) / sr
        r = dict(id=lid, wer=round(asr.wer(ref_text, hyp), 3), pde=round(pde, 3), f0=round(_f0(w, sr)),
                 tempo=round(len(ref_text.split()) / max(dauer, 0.1), 2), dauer=round(len(w) / sr, 2),
                 sicher=round(float(np.mean([x[3] for x in ws] or [0])), 3),
                 min_sicher=round(float(min([x[3] for x in ws] or [0])), 3), rand=round(float(_rand_db(w, sr)), 1),
                 hyp=hyp)
        rows[f[:-4]] = r
        print(f"{f[:-4]:20} wer {r['wer']:.2f} de {r['pde']:.2f} f0 {r['f0']:3d} tempo {r['tempo']:.2f} "
              f"sicher {r['sicher']:.2f}/{r['min_sicher']:.2f} rand {r['rand']:.0f} | {hyp}", flush=True)
        json.dump(rows, open(p_json, "w"), indent=1, ensure_ascii=False)


def wahl():
    import asr
    rows = json.load(open(os.path.join(TAKES, "mess.json")))
    rw, rsr = sf.read(_ref()[0], dtype="float32")
    ref_f0 = _f0(rw.mean(1) if rw.ndim > 1 else rw, rsr)
    out = {}
    for lid, say in LINES:
        cand = [(k, r) for k, r in rows.items() if r["id"] == lid and f"_{REF}_" in k]
        if not cand:
            print("fehlt:", lid)
            continue
        for _k, r in cand:
            r["wer"] = round(asr.wer(say, r["hyp"]), 3)

        def note(kr):
            r = kr[1]
            ok = r["wer"] == 0 and r["pde"] >= 0.85
            lage = abs(r["f0"] - ref_f0) / max(ref_f0, 1) > 0.25
            rand = r["rand"] > -40
            return (0 if ok else 1, r["wer"], lage, rand, -(r["sicher"] + 0.8 * r["min_sicher"]))
        k, r = sorted(cand, key=note)[0]
        if FEST.get(lid) in rows:
            k, r = FEST[lid], rows[FEST[lid]]
        shutil.copy(os.path.join(TAKES, f"{k}.wav"), os.path.join(CACHE, f"{lid}.wav"))
        out[lid] = dict(take=k, **{x: r[x] for x in ("wer", "pde", "f0", "tempo", "min_sicher", "rand")})
        warn = "" if r["wer"] == 0 and r["pde"] >= 0.85 and r["min_sicher"] >= 0.6 else "  <-- PRÜFEN"
        print(f"{lid} {k:18} wer {r['wer']:.2f} de {r['pde']:.2f} f0 {r['f0']:3d} (Ref {ref_f0:.0f}) "
              f"min {r['min_sicher']:.2f}{warn} | {r['hyp']}")
    json.dump(out, open(os.path.join(CACHE, "wahl.json"), "w"), indent=1, ensure_ascii=False)


if __name__ == "__main__":
    cmd = sys.argv[1]
    if cmd == "entwurf":
        entwurf(sys.argv[2])
    elif cmd == "klon":
        klon(sys.argv[2], sys.argv[3:])
    elif cmd == "messen":
        messen(sys.argv[2])
    else:
        wahl()
