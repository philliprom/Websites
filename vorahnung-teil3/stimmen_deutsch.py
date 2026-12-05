"""Emotionale Zeilen mit deutschem Klang neu vertonen (Teil 3: die Schreie der Vision v01-v03 klangen halb englisch).

Ursache: VoiceDesign-Takes mit englischer Emotionsbeschreibung (voices_emo.py) schreien mit englischem Akzent. Whisper
ohne Sprachvorgabe hielt v01/v02/v03 für Englisch (p(en) 0,80 / 0,83 / 0,44), alle übrigen Zeilen für Deutsch.
Abhilfe hier:
  k*  Klone (Base) einer emotionalen, deutsch klingenden Referenz derselben Figur (geschriene Zeilen dieser Folge)
  n*  Klone der normalen Referenz (tts_cache/refs/), etwas freier (höhere Temperatur)
  d*  VoiceDesign mit „native German speaker“ in der Beschreibung
Auswahl: kein Wortfehler, Whisper ohne Vorgabe p(de) >= 0,85, Stimmlage, Sprecher-Ähnlichkeit, dann die
intensivste Variante, die auch im echten Mix besteht (sauber / Mix / Begrenzer / AAC, wie takes_pruefen.py).

  QWEN_DTYPE=bf16 qw/bin/python stimmen_deutsch.py design <VoiceDesign> v01,v02,v03
  QWEN_DTYPE=bf16 qw/bin/python stimmen_deutsch.py klon   <Base>        v01,v02,v03   (misst auch Ähnlichkeit/Lage)
  QA_WHISPER=...  vx/bin/python stimmen_deutsch.py wahl   v01,v02,v03   (braucht build/stem_*.wav eines Durchlaufs)
"""
import glob
import json
import os
import shutil
import subprocess
import sys
import tempfile
import time

import numpy as np
import soundfile as sf

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
os.environ.setdefault("ZWEIG", "alle")
from story import LINES  # noqa: E402

EMO_DIR = os.path.join(HERE, "tts_cache", "emo")
REFDIR = os.path.join(HERE, "tts_cache", "refs")
MESS = os.path.join(EMO_DIR, "deutsch_mess.json")
BERICHT = os.path.join(EMO_DIR, "deutsch_wahl.json")
LINE = {l["id"]: l for l in LINES}
# geschriene Zeilen dieser Folge, die Whisper sicher als Deutsch erkennt (p(de) >= 0,8): Referenz für den Klon
EMO_REF = {"lara": ["w00"], "emil": ["b02", "b03"], "finn": ["a01", "a02"]}
F0_SCHREI = {"lara": 600, "emil": 450, "finn": 420}
DEUTSCH = "A native German speaker with clear standard German pronunciation."


def kandidaten(i):
    out = {"alt": os.path.join(HERE, "tts_cache", "alt", f"{i}.wav")}
    for p in sorted(glob.glob(os.path.join(EMO_DIR, f"{i}_[ekdn]*.wav"))):
        out[os.path.basename(p)[len(i) + 1:-4]] = p
    return {k: p for k, p in out.items() if os.path.exists(p)}


def emo_ref(who):
    """Emotionale Referenz einer Figur: Zeilen aneinander (0,3 s Pause), Text dazu."""
    os.makedirs(os.path.join(EMO_DIR, "refs"), exist_ok=True)
    wav = os.path.join(EMO_DIR, "refs", f"{who}.wav")
    teile, sr = [], None
    for i in EMO_REF[who]:
        w, sr = sf.read(os.path.join(HERE, "tts_cache", f"{i}.wav"), dtype="float32")
        w = w.mean(1) if w.ndim > 1 else w
        teile += [w, np.zeros(int(0.3 * sr), np.float32)]
    sf.write(wav, np.concatenate(teile[:-1]), sr)
    return wav, " ".join(LINE[i]["say"] for i in EMO_REF[who])


def design(model, ids):
    import qwen3_engine as T
    import voices_emo as VE
    T.load(model)
    for i in ids:
        l = LINE[i]
        for j in range(3):
            p = os.path.join(EMO_DIR, f"{i}_d{j}.wav")
            if os.path.exists(p):
                continue
            t0 = time.time()
            w = T.design(l["say"], f'{VE.DESC[l["who"]]} {DEUTSCH} {VE.EMO[i]}', seed=7000 + 41 * j + len(l["say"]))
            sf.write(p, w, T.sample_rate())
            print(f"{i}_d{j} {len(w) / T.sample_rate():.2f}s {time.time() - t0:.0f}s", flush=True)


def klon(model, ids):
    import qwen3_engine as T
    import voices_emo as VE
    T.load(model)
    for i in ids:
        l = LINE[i]
        ref_e, txt_e = emo_ref(l["who"])
        ref_n = os.path.join(REFDIR, f'{l["who"]}.wav')
        txt_n = open(os.path.join(REFDIR, f'{l["who"]}.txt')).read()
        plan = [("k", ref_e, txt_e, t) for t in (0.8, 0.9, 1.0, 0.85, 0.95, 1.05)] + \
               [("n", ref_n, txt_n, t) for t in (0.9, 1.0, 1.1)]
        zaehler = {"k": 0, "n": 0}
        for art, ref, txt, temp in plan:
            j = zaehler[art]
            zaehler[art] += 1
            p = os.path.join(EMO_DIR, f"{i}_{art}{j}.wav")
            if os.path.exists(p):
                continue
            t0 = time.time()
            w = T.clone(l["say"], ref, txt, seed=8000 + 29 * j + len(l["say"]) + (500 if art == "n" else 0),
                        temperature=temp)
            sf.write(p, w, T.sample_rate())
            print(f"{i}_{art}{j} {len(w) / T.sample_rate():.2f}s {time.time() - t0:.0f}s", flush=True)
    mess = json.load(open(MESS)) if os.path.exists(MESS) else {}
    for i in ids:
        ref_n = os.path.join(REFDIR, f'{LINE[i]["who"]}.wav')
        for k, p in kandidaten(i).items():
            w, sr = sf.read(p, dtype="float32")
            w = w.mean(1) if w.ndim > 1 else w
            mess[f"{i}:{k}"] = dict(sim=round(T.speaker_similarity(w, sr, ref_n), 3), f0=round(T.pitch(w, sr) or 0),
                                    neig=round(VE.neigung(w, sr), 1), dur=round(len(w) / sr, 2))
    json.dump(mess, open(MESS, "w"), indent=1)


def wahl(ids):
    import asr
    import timeline as TL
    m = asr.model()
    mess = json.load(open(MESS))
    tl = {l["id"]: l for l in json.load(open(os.path.join(HERE, "timeline.json")))["lines"]}
    bg, sr = None, None
    for k in ("stem_bed", "stem_fx", "stem_mus", "stem_schrei"):
        w, sr = sf.read(os.path.join(HERE, "build", f"{k}.wav"), dtype="float32")
        w = w.mean(1) if w.ndim > 1 else w
        bg = w if bg is None else bg + w
    voice, _ = sf.read(os.path.join(HERE, "build", "voice.wav"), dtype="float32")
    voice = voice.mean(1) if voice.ndim > 1 else voice
    rms = lambda x: float(np.sqrt(np.mean(x ** 2)) + 1e-9)  # noqa: E731

    def laden(p):
        w, r = sf.read(p, dtype="float32")
        w = w.mean(1) if w.ndim > 1 else w
        if r != sr:
            from scipy.signal import resample_poly
            w = resample_poly(w, sr, r).astype(np.float32)
        return w

    def robust(i, p):
        """sauber / im echten Mix / mit Begrenzer / nach AAC: jedes Mal exakt erkannt?"""
        s0 = int(tl[i]["start"] * sr)
        w = TL.cap_pauses(TL.trim(laden(p), sr), sr, TL.PAUSE.get(i, TL.MAX_PAUSE))
        w = w * rms(voice[s0:int(tl[i]["end"] * sr)]) / rms(w)
        a, b = int(0.1 * sr), int(0.15 * sr)
        clean = np.concatenate([np.zeros(a, np.float32), w, np.zeros(b, np.float32)])
        back = bg[max(0, s0 - a):max(0, s0 - a) + len(clean)]
        back = np.pad(back, (0, len(clean) - len(back)))
        misch = np.tanh(back * 1.1) / 1.1 + clean * 0.95
        hart = np.clip(misch / (np.abs(misch).max() + 1e-9) * 1.6, -1, 1) * 0.8
        td = tempfile.mkdtemp()
        sf.write(f"{td}/h.wav", hart, sr)
        for cmd in (["-i", f"{td}/h.wav", "-af", "alimiter=limit=0.5:level=0", "-c:a", "aac", "-b:a", "192k",
                     "-ar", "44100", f"{td}/h.m4a"], ["-i", f"{td}/h.m4a", "-ac", "1", "-ar", str(sr), f"{td}/d.wav"]):
            subprocess.run(["ffmpeg", "-nostdin", "-y", "-loglevel", "error"] + cmd, check=True)
        aac, _ = sf.read(f"{td}/d.wav", dtype="float32")
        shutil.rmtree(td, ignore_errors=True)
        hyps = [asr.asr(x, sr) for x in (clean, misch, hart, aac)]
        return all(asr.norm(h) == asr.norm(LINE[i]["say"]) for h in hyps), hyps

    bericht = json.load(open(BERICHT)) if os.path.exists(BERICHT) else {}
    fehlt = []
    for i in ids:
        who = LINE[i]["who"]
        zeilen = []
        for k, p in kandidaten(i).items():
            w = laden(p)
            hyp = asr.asr(w, sr)
            _, info = m.transcribe(asr._16k(w, sr), language=None, beam_size=1)
            pr = dict(info.all_language_probs or [])
            z = dict(k=k, hyp=hyp, wer=round(asr.wer(LINE[i]["say"], hyp), 2), pde=round(pr.get("de", 0.0), 3),
                     pen=round(pr.get("en", 0.0), 3), **mess.get(f"{i}:{k}", {}))
            zeilen.append(z)
            print(f'{i} {k:4} wer {z["wer"]:.2f} de {z["pde"]:.2f} en {z["pen"]:.2f} f0 {z.get("f0")} '
                  f'sim {z.get("sim")} neig {z.get("neig")} | {hyp}', flush=True)
        ok = [z for z in zeilen if z["wer"] == 0 and z["pde"] >= 0.85 and 0 < z.get("f0", 0) <= F0_SCHREI[who]]
        if ok:
            smax = max(z["sim"] for z in ok)
            ok = [z for z in ok if z["sim"] >= smax - 0.08]
        ok.sort(key=lambda z: z["neig"] + 0.01 * z["f0"], reverse=True)
        # zweite Reihe: deutsch und ohne Wortfehler, aber außerhalb von Lage/Ähnlichkeit (nach p(de))
        rest = sorted([z for z in zeilen if z["wer"] == 0 and z["pde"] >= 0.85 and z not in ok],
                      key=lambda z: z["pde"], reverse=True)
        sieger = None
        for z in ok + rest:
            gut, hyps = robust(i, kandidaten(i)[z["k"]])
            z["robust"] = hyps
            print(f'{i} {z["k"]:4} im Mix: {"OK" if gut else hyps}', flush=True)
            if gut:
                sieger = z
                break
        if sieger is None:
            fehlt.append(i)
            print(f"{i}: kein Kandidat besteht – bisheriger Take bleibt", flush=True)
        else:
            shutil.copy(kandidaten(i)[sieger["k"]], os.path.join(HERE, "tts_cache", f"{i}.wav"))
            print(f'{i}: -> {sieger["k"]} (de {sieger["pde"]}, f0 {sieger["f0"]}, sim {sieger["sim"]})', flush=True)
        bericht[i] = dict(sieger=sieger and sieger["k"], kandidaten=zeilen)
        json.dump(bericht, open(BERICHT, "w"), indent=1, ensure_ascii=False)
    if fehlt:
        print("OHNE DEUTSCHEN TAKE:", ",".join(fehlt), flush=True)
        sys.exit(2)


if __name__ == "__main__":
    if sys.argv[1] == "design":
        design(sys.argv[2], sys.argv[3].split(","))
    elif sys.argv[1] == "klon":
        klon(sys.argv[2], sys.argv[3].split(","))
    else:
        wahl(sys.argv[2].split(","))
