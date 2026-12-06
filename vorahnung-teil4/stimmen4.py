"""Stimmen für Teil 4 (Finale): jede Zeile als Klon mit deutschem Klang, Auswahl nach Text, Sprache, Lage, Ähnlichkeit.

Lehre aus Teil 3: VoiceDesign-Takes mit englischer Emotionsangabe klangen „halb Englisch“. Deshalb hier nur Klone:
  n*  Klone der normalen Referenz der Figur (tts_cache/refs/<figur>.wav)
  k*  Klone einer Stil-Referenz derselben Figur aus Teil 3 (geschrien, leise, Regel vorlesen, dringend), deren Takes
      im Teil-3-Endmix deutlich und deutsch klangen (tts_cache/emo/refs3/)
„ich“ (Finns eigene Stimme am Telefon, Zweig A) ist ein Finn-Klon; geprüft wird er durch den Telefonfilter (telefon.py).

Auswahl: kein Wortfehler (Whisper, Deutsch), Whisper ohne Vorgabe p(de) >= 0,85 (Einwortzeilen 0,6), Tonhöhe der Figur,
Sprecher-Ähnlichkeit; geschriene Zeilen: die intensivste Variante, sonst die sicherste. Danach Robustheit: sauber, mit
Teil-3-Kulisse (Knistern, Funken), Begrenzer, AAC – jedes Mal exakt erkannt.

  QWEN_DTYPE=bf16 qw/bin/python stimmen4.py klon <Qwen3-TTS-Base> [id,id]
  QA_WHISPER=<whisper-medium> vx/bin/python stimmen4.py wahl [id,id]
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

CACHE = os.path.join(HERE, "tts_cache")
TAKES = os.path.join(CACHE, "takes")
REFDIR = os.path.join(CACHE, "refs")
R3 = os.path.join(CACHE, "emo", "refs3")
MESS = os.path.join(TAKES, "mess.json")
BERICHT = os.path.join(TAKES, "wahl.json")
LINE = {l["id"]: l for l in LINES}
FIGUR = {"ich": "finn"}
# Teil-3-Takes als Stil-Referenz (Text = Sprechtext aus Teil 3)
T3 = {"v01": "Emil! Der Draht!", "v02": "Finn! Hilf mir!", "a01": "Lara! Halt still! Ich komme!",
      "w00": "Mein Fuß steckt fest!", "b01": "Ich darf nicht. Ich darf nicht zu ihr.", "b02": "Dann geh ich!",
      "w01": "Ich lebe noch,", "w02": "Der Draht. Genau das hab ich gesehen!",
      "r10": "Regel zehn. Wenn der Draht reißt, fass nichts aus Metall an.", "w03": "Emil! Lass die Schranke los!",
      "w06": "Kinder! Seid ihr verletzt?", "w07": "Bleiben Sie im Auto! Der Draht liegt auf der Haube!",
      "r11": "Regel elf. Emil ist übersprungen. Jetzt bist du dran.", "w08": "Finn, die Nummer ruft dich an."}
STIL_REF = {("emil", "schrei"): ["v02", "b02"], ("emil", "leise"): ["w08"],
            ("lara", "schrei"): ["v01", "w00"], ("lara", "leise"): ["w01"],
            ("finn", "schrei"): ["a01", "w03"], ("finn", "leise"): ["b01"], ("finn", "regel"): ["r10", "r11"],
            ("finn", "dringend"): ["w07", "w02"], ("wolff", "schrei"): ["w06"]}
F0_MAX = {"finn": 420, "emil": 450, "lara": 600, "wolff": 320}   # geschrien höchstens (Teil 3)
TEMP_N, TEMP_K = (0.9, 1.05), (0.85, 0.95, 1.0, 1.1)


def figur(i):
    w = LINE[i]["who"]
    return FIGUR.get(w, w)


def stil_ref(who, stil):
    """Stil-Referenz: Teil-3-Takes aneinander (0,3 s Pause, Ränder beschnitten) -> (wav, text) oder None."""
    ids = STIL_REF.get((who, stil))
    if not ids:
        return None
    os.makedirs(os.path.join(TAKES, "refs"), exist_ok=True)
    wav = os.path.join(TAKES, "refs", f"{who}_{stil}.wav")
    if not os.path.exists(wav):
        import timeline as TL
        teile, sr = [], None
        for i in ids:
            w, sr = sf.read(os.path.join(R3, f"{i}.wav"), dtype="float32")
            w = TL.trim(w.mean(1) if w.ndim > 1 else w, sr)
            teile += [w, np.zeros(int(0.3 * sr), np.float32)]
        sf.write(wav, np.concatenate(teile[:-1]), sr)
    return wav, " ".join(T3[i] for i in ids)


def kandidaten(i):
    return {os.path.basename(p)[len(i) + 1:-4]: p for p in sorted(glob.glob(os.path.join(TAKES, f"{i}_[nk]*.wav")))}


def klon(model, ids):
    import qwen3_engine as T
    import voices_emo as VE
    T.load(model)
    os.makedirs(TAKES, exist_ok=True)
    for i in ids:
        l, who = LINE[i], figur(i)
        ref_n = os.path.join(REFDIR, f"{who}.wav")
        plan = [("n", ref_n, open(os.path.join(REFDIR, f"{who}.txt")).read(), t) for t in TEMP_N]
        sr_ = stil_ref(who, l.get("stil", ""))
        if sr_:
            plan += [("k", sr_[0], sr_[1], t) for t in TEMP_K]
        else:
            plan += [("n", ref_n, open(os.path.join(REFDIR, f"{who}.txt")).read(), t) for t in (0.95, 1.0)]
        # NACHBESSERN: EXTRA_N=<n> erzeugt zusätzliche Klone der normalen Referenz (neue Seeds, Dateien n2, n3, …)
        plan += [("n", ref_n, open(os.path.join(REFDIR, f"{who}.txt")).read(), t)
                 for t in (0.95, 0.85, 1.0, 0.9, 1.1, 0.8)[:int(os.environ.get("EXTRA_N", "0"))]]
        zaehler = {"k": 0, "n": 0}
        for art, ref, txt, temp in plan:
            j = zaehler[art]
            zaehler[art] += 1
            p = os.path.join(TAKES, f"{i}_{art}{j}.wav")
            if os.path.exists(p):
                continue
            t0 = time.time()
            w = T.clone(l["say"], ref, txt, seed=9100 + 37 * j + len(l["say"]) + (500 if art == "n" else 0),
                        temperature=temp)
            sf.write(p, w, T.sample_rate())
            print(f"{i}_{art}{j} {len(w) / T.sample_rate():.2f}s {time.time() - t0:.0f}s", flush=True)
    mess = json.load(open(MESS)) if os.path.exists(MESS) else {}
    for i in ids:
        ref_n = os.path.join(REFDIR, f"{figur(i)}.wav")
        for k, p in kandidaten(i).items():
            if f"{i}:{k}" in mess:
                continue
            w, sr = sf.read(p, dtype="float32")
            w = w.mean(1) if w.ndim > 1 else w
            mess[f"{i}:{k}"] = dict(sim=round(T.speaker_similarity(w, sr, ref_n), 3), f0=round(T.pitch(w, sr) or 0),
                                    neig=round(VE.neigung(w, sr), 1), dur=round(len(w) / sr, 2))
        json.dump(mess, open(MESS, "w"), indent=1)
    print("Klone fertig:", ",".join(ids), flush=True)


def _kulisse(sr):
    """Hintergrund aus dem Teil-3-Endmix (nach dem Riss: Knistern, Überschläge, Musik), falls vorhanden."""
    t3 = os.path.join(HERE, "..", "vorahnung-teil3", "build")
    bg = None
    for k in ("stem_bed", "stem_fx", "stem_mus", "stem_schrei"):
        p = os.path.join(t3, f"{k}.wav")
        if not os.path.exists(p):
            return None, None
        w, r = sf.read(p, dtype="float32")
        w = w.mean(1) if w.ndim > 1 else w
        bg = w if bg is None else bg + w
    v, _ = sf.read(os.path.join(t3, "voice.wav"), dtype="float32")
    v = v.mean(1) if v.ndim > 1 else v
    if r != sr:
        from scipy.signal import resample_poly
        bg, v = resample_poly(bg, sr, r).astype(np.float32), resample_poly(v, sr, r).astype(np.float32)
    return bg, v


def wahl(ids):
    import asr
    import telefon
    import timeline as TL
    m = asr.model()
    mess = json.load(open(MESS))
    sr = 24000
    bg, v3 = _kulisse(sr)
    rms = lambda x: float(np.sqrt(np.mean(x ** 2)) + 1e-9)  # noqa: E731
    ziel_rms = rms(v3[int(40 * sr):int(55 * sr)][np.abs(v3[int(40 * sr):int(55 * sr)]) > 0.01]) if v3 is not None else 0.1

    def laden(i, p):
        w, r = sf.read(p, dtype="float32")
        w = w.mean(1) if w.ndim > 1 else w
        if r != sr:
            from scipy.signal import resample_poly
            w = resample_poly(w, sr, r).astype(np.float32)
        w = TL.cap_pauses(TL.trim(w, sr), sr, TL.PAUSE.get(i, TL.MAX_PAUSE))
        if LINE[i]["who"] == "ich":                      # so klingt es im Video: aus dem Handylautsprecher
            w = telefon.filter(w, sr)
        return w

    def robust(i, w, k):
        """sauber / mit Kulisse / Begrenzer / AAC: jedes Mal exakt erkannt?"""
        w = w * ziel_rms / rms(w[np.abs(w) > 0.01] if (np.abs(w) > 0.01).any() else w)
        a, b = int(0.1 * sr), int(0.15 * sr)
        clean = np.concatenate([np.zeros(a, np.float32), w, np.zeros(b, np.float32)])
        if bg is None:
            back = np.zeros_like(clean)
        else:
            s0 = int((38.0 + 1.7 * (k % 9)) * sr)        # je Zeile eine andere Stelle mit Knistern/Funken
            back = bg[s0:s0 + len(clean)]
            back = np.pad(back, (0, len(clean) - len(back)))
        misch = np.tanh(back * 1.1) / 1.1 + clean * 0.95
        hart = np.clip(misch / (np.abs(misch).max() + 1e-9) * 1.6, -1, 1) * 0.8
        td = tempfile.mkdtemp()
        try:
            sf.write(f"{td}/h.wav", hart, sr)
            for cmd in (["-i", f"{td}/h.wav", "-af", "alimiter=limit=0.5:level=0", "-c:a", "aac", "-b:a", "192k",
                         "-ar", "44100", f"{td}/h.m4a"], ["-i", f"{td}/h.m4a", "-ac", "1", "-ar", str(sr), f"{td}/d.wav"]):
                subprocess.run(["ffmpeg", "-nostdin", "-y", "-loglevel", "error"] + cmd, check=True)
            aac, _ = sf.read(f"{td}/d.wav", dtype="float32")
        finally:
            shutil.rmtree(td, ignore_errors=True)
        hyps = [asr.asr(x, sr) for x in (clean, misch, hart, aac)]
        return all(asr.norm(h) == asr.norm(LINE[i]["say"]) for h in hyps), hyps

    bericht = json.load(open(BERICHT)) if os.path.exists(BERICHT) else {}
    fehlt = []
    for n_i, i in enumerate(ids):
        l, who = LINE[i], figur(i)
        stil = l.get("stil", "")
        kurz = len(l["say"].split()) <= 2
        zeilen = []
        for k, p in kandidaten(i).items():
            w = laden(i, p)
            segs, _ = m.transcribe(asr._16k(w, sr), language="de", beam_size=5, word_timestamps=True)
            ws = [x for s in segs for x in s.words]
            hyp = " ".join(x.word.strip() for x in ws)
            probs = [x.probability for x in ws] or [0.0]
            _, info = m.transcribe(asr._16k(w, sr), language=None, beam_size=1)
            pr = dict(info.all_language_probs or [])
            z = dict(k=k, hyp=hyp, wer=round(asr.wer(l["say"], hyp), 2), pde=round(pr.get("de", 0.0), 3),
                     pen=round(pr.get("en", 0.0), 3), sicher=round(float(np.mean(probs)) + 0.8 * min(probs), 3),
                     **mess.get(f"{i}:{k}", {}))
            zeilen.append(z)
            print(f'{i} {k:3} wer {z["wer"]:.2f} de {z["pde"]:.2f} en {z["pen"]:.2f} f0 {z.get("f0")} '
                  f'sim {z.get("sim")} neig {z.get("neig")} sicher {z["sicher"]:.2f} | {hyp}', flush=True)
        f0s = sorted(z.get("f0", 0) for z in zeilen if z.get("f0"))
        f0_med = f0s[len(f0s) // 2] if f0s else 0
        grenze = 0.6 if kurz else 0.85

        def lage_ok(z):
            f0 = z.get("f0", 0)
            if not f0:
                return False
            if stil in ("schrei", "dringend"):
                return f0 <= F0_MAX[who]
            return 0.7 * f0_med <= f0 <= 1.35 * f0_med
        ok = [z for z in zeilen if z["wer"] == 0 and z["pde"] >= grenze and lage_ok(z)]
        if ok:
            smax = max(z["sim"] for z in ok)
            ok = [z for z in ok if z["sim"] >= smax - 0.08]
        if stil in ("schrei", "dringend"):
            ok.sort(key=lambda z: z["neig"] + 0.01 * z["f0"] + 2.0 * z["sicher"], reverse=True)
        else:
            ok.sort(key=lambda z: z["sicher"] + 1.5 * z["sim"] + 0.5 * z["pde"], reverse=True)
        rest = sorted([z for z in zeilen if z["wer"] == 0 and z not in ok], key=lambda z: z["pde"], reverse=True)
        sieger = None
        for z in ok + rest:
            gut, hyps = robust(i, laden(i, kandidaten(i)[z["k"]]), n_i)
            z["robust"] = hyps
            print(f'{i} {z["k"]:3} im Mix: {"OK" if gut else hyps}', flush=True)
            if gut:
                sieger = z
                break
        if sieger is None and (ok or rest):
            # keiner besteht alle vier: den nehmen, der in den meisten Fassungen exakt erkannt wird (bei Gleichstand
            # die Reihenfolge der Rangliste)
            treffer = lambda z: sum(asr.norm(h) == asr.norm(LINE[i]["say"]) for h in z.get("robust", []))  # noqa: E731
            sieger = max(ok + rest, key=treffer)
            fehlt.append(i)
            print(f'{i}: kein Take besteht alle vier Prüfungen – nehme {sieger["k"]}', flush=True)
        if sieger is None:
            fehlt.append(i)
            print(f"{i}: KEIN TAKE OHNE WORTFEHLER", flush=True)
        else:
            shutil.copy(kandidaten(i)[sieger["k"]], os.path.join(CACHE, f"{i}.wav"))
            print(f'{i}: -> {sieger["k"]} (de {sieger["pde"]}, f0 {sieger["f0"]}, sim {sieger["sim"]})', flush=True)
        bericht[i] = dict(sieger=sieger and sieger["k"], kandidaten=zeilen)
        json.dump(bericht, open(BERICHT, "w"), indent=1, ensure_ascii=False)
    if fehlt:
        print("NACHBESSERN:", ",".join(fehlt), flush=True)


if __name__ == "__main__":
    alle = [l["id"] for l in LINES]
    if sys.argv[1] == "klon":
        klon(sys.argv[2], sys.argv[3].split(",") if len(sys.argv) > 3 else alle)
    else:
        wahl(sys.argv[2].split(",") if len(sys.argv) > 2 else alle)
