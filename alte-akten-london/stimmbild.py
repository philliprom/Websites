"""Takes nach Stimmbild wählen (Rückmeldung 22.12.: „die Stimme schwankt immer noch, vom Stimmbild her“).

  vx/bin/python stimmbild.py messen              -> tts_cache/takes/stimmbild.json (Merkmale je Take, nur neue)
  vx/bin/python stimmbild.py wahl                -> tts_cache/wahl.json, tts_cache/<zeile>.wav
  vx/bin/python stimmbild.py zeilen [spur.wav]   Merkmale je Zeile der fertigen Stimmspur und ihre Streuung

Jeder Take wird mit Praat vermessen: Klarheit (HNR), Jitter, Shimmer, Formanten F3/F4 (Stimmgröße), Tonhöhe,
Spektrum der stimmhaften Stellen in Terzbändern. Gewählt wird je Zeile der Take, der klar klingt und am nächsten an
der Mitte aller Takes liegt (Formanten, Klangfarbe, Tonhöhe), nicht deutlich langsamer als der schnellste ist und
ohne Erkennungsfehler gesprochen wurde (mess.json aus `stimme.py messen`) und dessen Zahlwörter sich auf ihre Zieldauer
straffen lassen (Rückmeldung 21.12.: „spricht Zahlen langsam“). Tonhöhe, Klangfarbe und Pegel gleicht
danach timeline.py an; die Auswahl sorgt dafür, dass dafür nur wenig verbogen werden muss.
"""
import json
import math
import os
import shutil
import sys

import numpy as np
import soundfile as sf

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from story import LINES  # noqa: E402

CACHE = os.path.join(HERE, "tts_cache")
TAKES = os.path.join(CACHE, "takes")
REF = os.environ.get("REF", "kramer")
MITTEN = 125 * 2.0 ** (np.arange(0, 19) / 3)          # Terzbänder 125 Hz … 8 kHz
AUSSCHLUSS = {"l14_kramer_2": "im Mix mit Beat als „leiden“ statt „leiten“ erkannt"}


def merkmale(x, sr):
    import parselmouth
    from parselmouth.praat import call
    from scipy.signal import stft
    snd = parselmouth.Sound(x.astype(np.float64), sr)
    p = snd.to_pitch(0.01, 60, 300)
    f = p.selected_array["frequency"]
    tv = p.xs()
    sth = f > 0
    fr, tt, Z = stft(x, sr, nperseg=2048, noverlap=2048 - 480)
    P = np.abs(Z) ** 2
    maske = np.interp(tt, tv, sth.astype(float), left=0, right=0) > 0.5
    lt = P[:, maske].mean(1) if maske.sum() > 5 else P.mean(1)
    baender = np.array([lt[(fr >= m / 2 ** (1 / 6)) & (fr < m * 2 ** (1 / 6))].mean() for m in MITTEN])
    fo = snd.to_formant_burg(0.01, 5, 5000, 0.025, 50)
    F = []
    for i in (3, 4):
        v = np.array([fo.get_value_at_time(i, t) for t in tv[sth]])
        v = v[np.isfinite(v)]
        F.append(float(np.median(v)) if len(v) > 5 else 0.0)
    pp = call(p, "To PointProcess")
    n = int(0.02 * sr)
    k = len(x) // n
    db = 10 * np.log10(np.mean(x[:k * n].reshape(k, n) ** 2, 1) + 1e-12)
    aktiv = db[db > db.max() - 35]
    st = 12 * np.log2(f[sth] / np.median(f[sth])) if sth.sum() > 5 else np.zeros(1)
    return dict(hnr=call(snd.to_harmonicity_cc(0.01, 75, 0.1, 1.0), "Get mean", 0, 0),
                jitter=call(pp, "Get jitter (local)", 0, 0, 0.0001, 0.02, 1.3) * 100,
                shimmer=call([snd, pp], "Get shimmer (local)", 0, 0, 0.0001, 0.02, 1.3, 1.6) * 100,
                F3=F[0], F4=F[1], f0=float(np.median(f[sth])) if sth.any() else 0.0, bereich=float(np.std(st)),
                pegel=float(10 * np.log10(np.mean(10 ** (aktiv / 10)))),
                neigung=float(10 * np.log10(lt[(fr >= 1000) & (fr < 4000)].mean() / lt[(fr >= 100) & (fr < 1000)].mean())),
                baender=(10 * np.log10(baender + 1e-20)).tolist())


def zahl_rest(say, x, sr):
    """Wie viel länger als ihr Ziel das langsamste Zahlwort nach der Straffung in timeline.py noch ist (1,0 = passt).
    Gleiche Rechnung wie timeline.zahl_abschnitte: Ziel 0,15 s + 0,135 s je Silbe, höchstens auf zahl_min(wort) gekürzt."""
    import asr
    import timeline as TL
    if not TL.ZAHL.search(say):
        return 1.0
    ws, _ = asr.words(x.astype(np.float32), sr)
    rest = 1.0
    for wort, (a, b) in zip(say.split(), TL.ausrichten(say, ws, len(x) / sr)):
        if TL.ZAHL.search(wort) and b - a >= 0.12:
            ziel = TL.ZAHL_DAUER[0] + TL.ZAHL_DAUER[1] * TL.silben(wort)
            d = max(TL.zahl_min(wort), min(1.0 / TL.TEMPO, ziel / (b - a)))
            rest = max(rest, (b - a) * d / ziel)
    return float(rest)


def messen():
    p = os.path.join(TAKES, "stimmbild.json")
    rows = json.load(open(p)) if os.path.exists(p) else {}
    say = dict(LINES)
    neu = 0
    for f in sorted(os.listdir(TAKES)):
        k = f[:-4]
        if not f.endswith(".wav") or f"_{REF}_" not in f or k.split("_")[0] not in say:
            continue
        if k in rows and "zahl_rest" in rows[k]:
            continue
        x, sr = sf.read(os.path.join(TAKES, f), dtype="float64")
        x = x.mean(1) if x.ndim > 1 else x
        if k not in rows:
            rows[k] = merkmale(x, sr)
        rows[k]["zahl_rest"] = zahl_rest(say[k.split("_")[0]], x, sr)
        neu += 1
        json.dump(rows, open(p, "w"), indent=0)
    print(f"{neu} Takes neu vermessen, {len(rows)} insgesamt")


def bewerten(mk, mess):
    """Punkte je Take (kleiner = besser) und ihre Teile."""
    gueltig = [k for k in mk if k in mess and mess[k]["wer"] == 0 and k not in AUSSCHLUSS]
    F3m = np.median([mk[k]["F3"] for k in gueltig])
    F4m = np.median([mk[k]["F4"] for k in gueltig])
    form = {k: np.array(mk[k]["baender"]) - np.mean(mk[k]["baender"]) for k in gueltig}
    form_m = np.median(np.array(list(form.values())), 0)
    out = {}
    for lid, say in LINES:
        kand = [k for k in gueltig if mess[k]["id"] == lid]
        if not kand:
            continue
        sprech = {k: len(say.split()) / max(mess[k]["tempo"], 0.1) for k in kand}     # Sprechdauer ohne Ränder
        schnellste = min(sprech.values())
        for k in kand:
            x, m = mk[k], mess[k]
            # Was timeline.py nicht reparieren kann, zählt voll: Klarheit, Jitter, Shimmer, Tempo. Formanten (bis ±5 %),
            # Tonhöhe und Klangfarbe gleicht timeline.py an; dort zählt nur, was über das leicht Korrigierbare hinausgeht.
            abw = abs(0.5 * (math.log(x["F3"] / F3m) + math.log(x["F4"] / F4m))) if x["F3"] and x["F4"] else 0.1
            teile = dict(
                klar=1.5 * max(0.0, 11.0 - x["hnr"]),
                jitter=max(0.0, x["jitter"] - 2.1) / 0.25,
                shimmer=max(0.0, x["shimmer"] - 11.0) / 2.0,
                groesse=max(0.0, abw - 0.02) / 0.02,
                klang=0.3 * float(np.sqrt(np.mean((form[k] - form_m) ** 2))),
                tonhoehe=max(0.0, abs(math.log(max(x["f0"], 50) / 90.0)) - 0.08) / 0.08,
                langsam=max(0.0, sprech[k] / schnellste - 1.05) * 8,
                zahl=max(0.0, x.get("zahl_rest", 1.0) - 1.05) * 12,       # Zahlwörter bleiben sonst hörbar langsam
                unsicher=max(0.0, 0.6 - m["min_sicher"]) / 0.1,
                rand=2.0 if m["rand"] > -45 else 0.0)
            out[k] = (sum(teile.values()), teile)
    return out, (F3m, F4m)


def wahl():
    mk = json.load(open(os.path.join(TAKES, "stimmbild.json")))
    mess = json.load(open(os.path.join(TAKES, "mess.json")))
    p = os.path.join(CACHE, "wahl.json")
    alt = json.load(open(p)) if os.path.exists(p) else {}
    punkte, (F3m, F4m) = bewerten(mk, mess)
    print(f"Mitte aller Takes: F3 {F3m:.0f} Hz, F4 {F4m:.0f} Hz")
    out = {}
    for lid, _ in LINES:
        kand = sorted((v[0], k) for k, v in punkte.items() if k.startswith(lid + "_"))
        if not kand:
            print("fehlt:", lid)
            continue
        best = kand[0][1]
        x, m, (s, teile) = mk[best], mess[best], punkte[best]
        vorher = alt.get(lid, {}).get("take")
        grund = "Stimmbild: " + ", ".join(f"{a} {b:.1f}" for a, b in teile.items() if b >= 0.3) if s > 0.3 else "Stimmbild: in der Mitte"
        out[lid] = dict(take=best, wer=m["wer"], pde=m["pde"], f0=m["f0"], tempo=m["tempo"], min_sicher=m["min_sicher"],
                        rand=m["rand"], hnr=round(x["hnr"], 1), jitter=round(x["jitter"], 2), shimmer=round(x["shimmer"], 1),
                        F3=round(x["F3"]), F4=round(x["F4"]), punkte=round(s, 2),
                        grund=f"{grund} (Kandidaten: " + ", ".join(f"{k.rsplit('_', 1)[1]} {v:.1f}" for v, k in kand) + ")")
        shutil.copyfile(os.path.join(TAKES, best + ".wav"), os.path.join(CACHE, f"{lid}.wav"))
        wechsel = "" if vorher == best else f"  (vorher {vorher})"
        print(f"{lid}: {best:15} Punkte {s:4.1f} HNR {x['hnr']:4.1f} F4 {x['F4']:4.0f} f0 {m['f0']:3d}{wechsel}")
    json.dump(out, open(p, "w"), indent=1, ensure_ascii=False)


def zeilen(spur):
    tl = json.load(open(os.path.join(HERE, "timeline.json")))
    w, sr = sf.read(spur, dtype="float64")
    w = w.mean(1) if w.ndim > 1 else w
    ids = sorted(tl["zeilen"])
    rows = {l: merkmale(w[int(tl["zeilen"][l]["start"] * sr):int(tl["zeilen"][l]["ende"] * sr)], sr) for l in ids}
    keys = ["pegel", "f0", "bereich", "neigung", "hnr", "jitter", "shimmer", "F3", "F4"]
    form = np.array([np.array(rows[l]["baender"]) - np.mean(rows[l]["baender"]) for l in ids])
    abw = np.sqrt(np.mean((form - np.median(form, 0)) ** 2, 1))
    print("Zeile " + "".join(f"{k:>9}" for k in keys) + "    Klang")
    for l, a in zip(ids, abw):
        print(f"{l:5} " + "".join(f"{rows[l][k]:9.2f}" for k in keys) + f" {a:8.2f}")
    M = np.array([[rows[l][k] for k in keys] for l in ids])
    print("Streu " + "".join(f"{v:9.2f}" for v in M.std(0)) + f" {abw.mean():8.2f} (Mittel)")
    print("Spanne" + "".join(f"{v:9.2f}" for v in np.ptp(M, 0)))


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else ""
    if cmd == "messen":
        messen()
    elif cmd == "wahl":
        wahl()
    elif cmd == "zeilen":
        zeilen(sys.argv[2] if len(sys.argv) > 2 else os.path.join(HERE, "build", "stimme.wav"))
    else:
        print(__doc__)
