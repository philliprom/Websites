"""Stimmen für SO HIGH · „Neujahrsmorgen“ (alle Stimmen als Klone eigener Entwürfe; Auswahl per Whisper).

  QWEN_DTYPE=bf16 qw/bin/python stimmen.py klon <Base-Modell> [ids…]     Erzähler (Referenz REF) und alle Figuren
  QWEN_DTYPE=bf16 qw/bin/python stimmen.py chor <Base-Modell>             „Frohes Neueees…“ mit allen Chorstimmen
  QA_WHISPER=<medium> vx/bin/python stimmen.py messen                      Text, p(de), Tempo, Pausen -> takes/mess.json
  QA_WHISPER=<medium> vx/bin/python stimmen.py wahl                        beste Takes -> tts_cache/<id>.wav

Referenz des Erzählers: REF (Standard erzaehler_11 aus stimme_erzaehler.py), Klon = gleiche Stimme in jedem Abschnitt.
Auswahl: Text exakt (WER 0, „high“ = „hai“), deutscher Klang p(de) ≥ 0,85, dann das flüssigste Tempo (Vorbild 3,3 W/s).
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
from story import LINES  # noqa: E402

CACHE = os.path.join(HERE, "tts_cache")
TAKES = os.path.join(CACHE, "takes")
REF = os.environ.get("REF", "erzaehler_11")
VARIANTEN = [(1, 0.85), (2, 0.95), (3, 0.9)]   # (seed, Temperatur) je Abschnitt
if os.environ.get("VAR"):                     # z. B. VAR="3:0.9,4:0.85" für Nachzügler-Takes einzelner Zeilen
    VARIANTEN = [(int(v.split(":")[0]), float(v.split(":")[1])) for v in os.environ["VAR"].split(",")]
DE = "Native German speaker with clear standard German pronunciation, no accent."
DESIGN = {
    "mama": "A German mother in her early fifties with a warm, slightly husky voice. " + DE +
            " She says it gently and amused, a little tired, like explaining something obvious to her silly grown-up"
            " son, with a short pause after the first word.",
}
SEEDS_DESIGN = (3, 8, 15, 21)
# Figuren: eigene Entwurfsstimmen (VoiceDesign, keine echten Personen) aus den früheren Folgen, Klon aus refs/.
_WEG = "Noah? Dein Vater schickt mich. Steig ein. Schnell. Er wartet auf dich. Ich bring dich hin."
KLON_FIGUR = {
    "nachbar": ("kramer", _WEG),
    "chor": ("kramer", _WEG),            # die übrigen Chorstimmen: CHOR
    "mama": ("mama_f4", "Schatz, Heiligabend ist in zwei Wochen."),
    "muellmann": ("muellmann_f2", "Na, warst du dieses Jahr auch brav?"),
    "oma": ("oma", "Ich bin achtundsiebzig und fliege mit meiner Kuh zum Mond! Herr Krause sagt, das ist verboten. "
                   "Herr Krause kann mir mal den Buckel runterrutschen!"),
}
# Nachbarn im Chor (n02): fünf verschiedene Stimmen, im Ton leicht versetzt übereinander
CHOR = {
    "kassierer_f3": "Junge, ist dir nicht kalt?",
    "radio": "Nach dem Busunglück bleibt die Talbrücke gesperrt. Umleitung über Kreuzbach.",
    "lina": "Bei Feueralarm müssen wir raus! Das weiß jeder! Guckt mal raus. Die ganze Schule steht draußen. "
            "Nur wir nicht.",
    "ben": "Unbekannte Nummer? Alter, zeig her. Noah, wem glaubst du? Der ist krank. Seit Montag.",
}
VARIANTEN_FIGUR = [(1, 0.85), (2, 0.95), (3, 0.9), (4, 0.8)]


def ref_text():
    import stimme_erzaehler
    return stimme_erzaehler.TEXT


def klon(model, ids):
    import qwen3_engine as T
    T.load(model)
    os.makedirs(TAKES, exist_ok=True)
    ref = os.path.join(CACHE, "entwurf", f"{REF}.wav")
    rt = ref_text()
    for l in LINES:
        if ids and l["id"] not in ids:
            continue
        if l["who"] == "erzaehler":
            r_wav, r_txt, tag, var = ref, rt, REF, VARIANTEN
        elif l["who"] in KLON_FIGUR:
            nm, r_txt = KLON_FIGUR[l["who"]]
            r_wav, tag, var = os.path.join(CACHE, "refs", f"{nm}.wav"), nm, VARIANTEN_FIGUR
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


def chor(model):
    """„Frohes Neueees…“ (n01, n02) mit mehreren Stimmen und Schreibweisen -> takes/chor_<stimme>_<fassung>_<seed>.wav"""
    import qwen3_engine as T
    T.load(model)
    os.makedirs(TAKES, exist_ok=True)
    alle = dict(CHOR, kramer=_WEG)
    fassungen = {"lang": "Frohes Neueees.", "normal": "Frohes Neues."}
    for nm, r_txt in alle.items():
        for f, text in fassungen.items():
            for seed, temp in ((1, 0.85), (2, 0.95)):
                p = os.path.join(TAKES, f"chor_{nm}_{f}_{seed}.wav")
                if os.path.exists(p):
                    continue
                w = T.clone(text, os.path.join(CACHE, "refs", f"{nm}.wav"), r_txt, seed=seed, temperature=temp)
                sf.write(p, w, T.sample_rate())
                print(f"chor_{nm}_{f}_{seed}: {len(w) / T.sample_rate():.2f} s", flush=True)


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
        rows[f[:-4]] = r
        print(f"{f[:-4]:22} wer {r['wer']:.2f} de {r['pde']:.2f} f0 {r['f0']:3d} tempo {r['tempo']:.2f}/{r['tempo_kurz']:.2f}"
              f" pause {r['pause']:.2f} | {hyp}", flush=True)
        json.dump(rows, open(p_json, "w"), indent=1, ensure_ascii=False)


# Von Hand festgelegte Aufnahmen: Die Wahl nimmt sonst die schnellste (z. B. wenn eine hörbare Pause fehlt).
# Hier alle festgelegt nach: Laut-für-Laut-Prüfung, Natürlichkeit (UTMOS), gleichmäßiger Tonhöhe (165–192 Hz, nur beim
# Dackel und bei „Zombies“ höher) und Tempo. „gähnst“ ist in Take 8 am deutlichsten.
FEST = {"p01": "p01_erzaehler_11_3", "p02": "p02_erzaehler_11_3", "p03": "p03_erzaehler_11_1", "p04": "p04_erzaehler_11_2",
        "p05": "p05_erzaehler_11_3", "p06": "p06_erzaehler_11_3", "p07": "p07_erzaehler_11_1", "p08": "p08_erzaehler_11_3",
        "p09": "p09_erzaehler_11_3", "p10": "p10_erzaehler_11_1", "p11": "p11_erzaehler_11_8", "p12": "p12_erzaehler_11_3",
        "p13": "p13_erzaehler_11_1", "p14": "p14_erzaehler_11_2", "p15": "p15_erzaehler_11_2", "p16": "p16_erzaehler_11_1",
        "p17": "p17_erzaehler_11_2", "n01": "n01_kramer_1", "n02": "n02_kramer_4", "m01": "m01_mama_f4_2",
        "u01": "u01_muellmann_f2_1", "o01": "o01_oma_2"}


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
            return (0 if ok else 1, fremd, r["wer"], -r["pde"] if r["pde"] < min_de else 0.0, -r["tempo_kurz"])
        k, r = sorted(cand, key=note)[0]
        if l["id"] in FEST and FEST[l["id"]] in dict(cand):     # von Hand festgelegt (z. B. hörbare Pause)
            k = FEST[l["id"]]
            r = dict(cand)[k]
        shutil.copy(os.path.join(TAKES, f"{k}.wav"), os.path.join(CACHE, f'{l["id"]}.wav'))
        out[l["id"]] = dict(take=k, **{x: r[x] for x in ("wer", "pde", "tempo_kurz", "pause")})
        warn = "" if r["wer"] == 0 and r["pde"] >= min_de else "  <-- PRÜFEN"
        print(f'{l["id"]:4} {k:22} wer {r["wer"]:.2f} de {r["pde"]:.2f} tempo {r["tempo_kurz"]:.2f}{warn} | {r["hyp"]}')
    json.dump(out, open(os.path.join(CACHE, "wahl.json"), "w"), indent=1, ensure_ascii=False)


if __name__ == "__main__":
    cmd = sys.argv[1]
    if cmd == "klon":
        klon(sys.argv[2], sys.argv[3:])
    elif cmd == "chor":
        chor(sys.argv[2])
    elif cmd == "design":
        design(sys.argv[2])
    elif cmd == "messen":
        messen()
    else:
        wahl()
