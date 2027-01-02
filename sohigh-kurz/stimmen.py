"""Stimmen der Kurzfolgen: Erzähler wie in der Serie (Klon der eigenen Entwurfsstimme erzaehler_11), Figuren aus refs/ (eigene
Entwurfsstimmen früherer Folgen, keine echten Personen). Wer welche Stimme hat, steht in story.py der Folge (FIGUREN).

  FOLGE=<name> QWEN_DTYPE=bf16 qw/bin/python stimmen.py klon <Base-Modell> [ids…]
  FOLGE=<name> QWEN_DTYPE=bf16 qw/bin/python stimmen.py design <VoiceDesign-Modell>     nur Figuren mit Beschreibung (DESIGN in story.py)
  FOLGE=<name> QA_WHISPER=<medium> vx/bin/python stimmen.py messen                        -> takes/mess.json
  FOLGE=<name> QA_WHISPER=<medium> vx/bin/python stimmen.py wahl                          beste Aufnahme -> tts_cache/<id>.wav

Auswahl: Text exakt (WER 0, „high“ = „hai“), deutscher Klang p(de) ≥ 0,85, dann das flüssigste Tempo ohne Ausreißer in der Tonhöhe; FEST in story.py geht vor.
"""
import math
import json
import os
import shutil
import sys
import time

import numpy as np
import soundfile as sf

import pfad
import story as ST
from story import LINES

CACHE = os.path.join(pfad.EP, "tts_cache")
TAKES = os.path.join(CACHE, "takes")
REFS = os.path.join(pfad.HERE, "refs")
REF = os.environ.get("REF", "erzaehler_11")
REF_TEXT = ("Du bist so fucking verstrahlt. Drei Tage durchgezockt, null Schlaf. Dein Energy ist leer. "
            "Dein scheiß Kühlschrank ist leer. Dein Kopf ist leer.")
VARIANTEN = [(1, 0.85), (2, 0.95), (3, 0.9), (4, 0.8)]      # (seed, Temperatur) je Abschnitt
if os.environ.get("VAR"):                                    # z. B. VAR="5:0.9,6:0.85": weitere Aufnahmen einzelner Zeilen
    VARIANTEN = [(int(v.split(":")[0]), float(v.split(":")[1])) for v in os.environ["VAR"].split(",")]
SEEDS_DESIGN = (3, 8, 15, 21)
# Textvorlagen der Stimmproben in refs/
PROBEN = {
    "kramer": "Noah? Dein Vater schickt mich. Steig ein. Schnell. Er wartet auf dich. Ich bring dich hin.",
    "mama_f4": "Schatz, Heiligabend ist in zwei Wochen.",
    "muellmann_f2": "Na, warst du dieses Jahr auch brav?",
    "oma": "Ich bin achtundsiebzig und fliege mit meiner Kuh zum Mond! Herr Krause sagt, das ist verboten. "
           "Herr Krause kann mir mal den Buckel runterrutschen!",
    "kassierer_f3": "Junge, ist dir nicht kalt?",
    "radio": "Nach dem Busunglück bleibt die Talbrücke gesperrt. Umleitung über Kreuzbach.",
    "lina": "Bei Feueralarm müssen wir raus! Das weiß jeder! Guckt mal raus. Die ganze Schule steht draußen. Nur wir nicht.",
    "papa": "Ich bin's. Papa. Geh nicht mit Pohl. Hinterhof. Blaues Auto.",
    "ben": "Unbekannte Nummer? Alter, zeig her. Noah, wem glaubst du? Der ist krank. Seit Montag.",
}
KLON_FIGUR = {who: (ref, PROBEN[ref]) for who, ref in ST.FIGUREN.items()}
DESIGN = getattr(ST, "DESIGN", {})
FEST = getattr(ST, "FEST", {})


def klon(model, ids):
    import qwen3_engine as T
    T.load(model)
    os.makedirs(TAKES, exist_ok=True)
    ref = os.path.join(REFS, f"{REF}.wav")
    rt = REF_TEXT
    for l in LINES:
        if ids and l["id"] not in ids:
            continue
        if l["who"] == "erzaehler":
            r_wav, r_txt, tag, var = ref, rt, REF, VARIANTEN
        elif l["who"] in KLON_FIGUR:
            nm, r_txt = KLON_FIGUR[l["who"]]
            r_wav, tag, var = os.path.join(REFS, f"{nm}.wav"), nm, VARIANTEN
        else:
            continue
        for seed, temp in var:
            p = os.path.join(TAKES, f'{l["id"]}_{tag}_{seed}.wav')
            if os.path.exists(p):
                continue
            t0 = time.time()
            w = T.clone(l["say"], r_wav, r_txt, seed=seed, temperature=temp)
            sf.write(p, w, T.sample_rate())
            print(f'{l["id"]}_{tag}_{seed}: {len(w) / T.sample_rate():.1f} s in {time.time() - t0:.0f} s', flush=True)


def design(model):
    import qwen3_engine as T
    T.load(model)
    os.makedirs(TAKES, exist_ok=True)
    for l in LINES:
        if l["who"] not in DESIGN:
            continue
        for seed in SEEDS_DESIGN:
            p = os.path.join(TAKES, f'{l["id"]}_d_{seed}.wav')
            if os.path.exists(p):
                continue
            w = T.design(l["say"], DESIGN[l["who"]], seed=seed)
            sf.write(p, w, T.sample_rate())
            print(f'{l["id"]}_d_{seed}: {len(w) / T.sample_rate():.1f} s', flush=True)


def _tempo(ws, n_ref, max_pause=0.15):
    """Wörter je Sekunde: roh (erstes bis letztes Wort) und mit gekappten Pausen (wie im Schnitt)."""
    if not ws:
        return 0.0, 0.0, 0.0
    roh = ws[-1][2] - ws[0][1]
    kurz = sum(w[2] - w[1] for w in ws) + sum(min(max(0.0, b[1] - a[2]), max_pause) for a, b in zip(ws, ws[1:]))
    groesste = max([b[1] - a[2] for a, b in zip(ws, ws[1:])] or [0.0])
    return n_ref / max(roh, 0.1), n_ref / max(kurz, 0.1), groesste


def messen():
    import asr
    m = asr.model()
    import parselmouth
    from parselmouth.praat import call
    L = {l["id"]: l for l in LINES}
    p_json = os.path.join(TAKES, "mess.json")
    rows = json.load(open(p_json)) if os.path.exists(p_json) else {}
    for f in sorted(os.listdir(TAKES)):
        if not f.endswith(".wav") or f[:-4] in rows:
            continue
        lid = f.split("_")[0]
        if lid not in L:
            continue
        w, sr = sf.read(os.path.join(TAKES, f), dtype="float32")
        w = w.mean(1) if w.ndim > 1 else w
        ws, hyp = asr.words(w, sr)
        _, info = m.transcribe(asr._16k(w, sr), language=None, beam_size=1)
        pde = dict(info.all_language_probs or []).get("de", 0.0)
        snd = parselmouth.Sound(w.astype(np.float64), sampling_frequency=sr)
        f0 = call(call(snd, "To Pitch", 0.0, 70, 450), "Get quantile", 0, 0, 0.5, "Hertz")
        n = len(L[lid]["say"].split())
        roh, kurz, gp = _tempo(ws, n)
        r = dict(id=lid, wer=round(asr.wer(L[lid]["say"], hyp), 3), pde=round(pde, 3), f0=round(f0 or 0),
                 tempo=round(roh, 2), tempo_kurz=round(kurz, 2), pause=round(gp, 2), dauer=round(len(w) / sr, 2),
                 sicher=round(float(np.mean([x[3] for x in ws] or [0])), 3), hyp=hyp)
        if ws:                                  # das undeutlichste Wort: ganzer Satz richtig, aber ein Wort verschluckt?
            w0 = min(ws, key=lambda x: x[3])
            r["schwach"] = [w0[0], round(float(w0[3]), 2)]
        rows[f[:-4]] = r
        print(f"{f[:-4]:22} wer {r['wer']:.2f} de {r['pde']:.2f} f0 {r['f0']:3d} tempo {r['tempo']:.2f}/{r['tempo_kurz']:.2f}"
              f" pause {r['pause']:.2f} | {hyp}", flush=True)
        json.dump(rows, open(p_json, "w"), indent=1, ensure_ascii=False)


TONHOEHE = 178                    # mittlere Tonhöhe der Erzählstimme (Hz); Aufnahmen, die weit daneben liegen, klingen „verstellt“


def wahl():
    import asr
    rows = json.load(open(os.path.join(TAKES, "mess.json")))
    out = {}
    for l in LINES:
        cand = [(k, r) for k, r in rows.items() if r["id"] == l["id"]]
        for _k, r in cand:      # WER neu aus dem gespeicherten Text (Wortzusammensetzungen werden jetzt angeglichen)
            r["wer"] = round(asr.wer(l["say"], r["hyp"]), 3)
        if l["who"] == "erzaehler":
            cand = [(k, r) for k, r in cand if f"_{REF}_" in k]
        if not cand:
            print("fehlt:", l["id"])
            continue
        n = len(l["say"].split())
        min_de = 0.6 if n <= 2 else 0.85

        klon_tag = f'_{KLON_FIGUR[l["who"]][0]}_' if l["who"] in KLON_FIGUR else None

        def note(kr):   # Mama: Klon (gleiche Stimme wie Folge 4) vor Design, wenn beide passen
            k, r = kr
            ok = r["wer"] == 0 and r["pde"] >= min_de
            fremd = 1 if klon_tag and klon_tag not in k else 0
            hoehe = abs(12 * math.log2(r["f0"] / TONHOEHE)) if l["who"] == "erzaehler" and r.get("f0") else 0.0
            zug = r["tempo_kurz"] - 0.25 * max(0.0, hoehe - 1.5)        # zügig, aber nicht auf Kosten einer gleichmäßigen Stimme
            zug -= 1.5 * max(0.0, 0.75 - r.get("schwach", ["", 1.0])[1])                    # … und nicht auf Kosten eines undeutlichen Worts
            return (0 if ok else 1, fremd, r["wer"], -r["pde"] if r["pde"] < min_de else 0.0, -zug)
        k, r = sorted(cand, key=note)[0]
        if l["id"] in FEST and FEST[l["id"]] in dict(cand):     # von Hand festgelegt (z. B. hörbare Pause)
            k = FEST[l["id"]]
            r = dict(cand)[k]
        shutil.copy(os.path.join(TAKES, f"{k}.wav"), os.path.join(CACHE, f'{l["id"]}.wav'))
        out[l["id"]] = dict(take=k, **{x: r[x] for x in ("wer", "pde", "tempo_kurz", "pause")})
        warn = "" if r["wer"] == 0 and r["pde"] >= min_de else "  <-- PRÜFEN"
        print(f'{l["id"]:4} {k:22} wer {r["wer"]:.2f} de {r["pde"]:.2f} tempo {r["tempo_kurz"]:.2f}{warn} | {r["hyp"]}' + (f' | undeutlichstes Wort: {r["schwach"][0]} {r["schwach"][1]:.2f}' if "schwach" in r else ""))
    json.dump(out, open(os.path.join(CACHE, "wahl.json"), "w"), indent=1, ensure_ascii=False)


if __name__ == "__main__":
    cmd = sys.argv[1]
    if cmd == "klon":
        klon(sys.argv[2], sys.argv[3:])
    elif cmd == "design":
        design(sys.argv[2])
    elif cmd == "messen":
        messen()
    else:
        wahl()
