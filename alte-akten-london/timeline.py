"""Zeitleiste: gewählte Takes schneiden, straffen, Wortzeiten holen, Zeilen im 16tel-Raster des Beats (158 BPM) anlegen.

  QA_WHISPER=<whisper-medium> vx/bin/python timeline.py      -> timeline.json, build/stimme.wav (48 kHz)
  TEMPO=1.12 (Standard)  Sprechtempo; Tonhöhe bleibt
  F0_ZIEL=88               gemeinsame Tonhöhe (Hz), zu der jede Zeile zu 92 % hingezogen wird

Je Take: Stille vorn/hinten weg, Pausen im Satz auf höchstens INNEN_MAX gekürzt, dann mit Praat (PSOLA, overlap-add)
um TEMPO schneller, Zahlwörter zusätzlich bis auf ein zügiges Tempo gestrafft, Tonhöhe zur gemeinsamen Mitte gerückt
(Rückmeldung: „ändert die Stimmfarbe, spricht Zahlen langsam“). Dabei wird der Tonhöhenverlauf leicht geglättet
(entfernt das Zittern von Periode zu Periode, das Zeilen rau oder knarzig klingen lässt; die Satzmelodie bleibt) und der
Tonhöhenumfang zur Hälfte an den Median aller Zeilen angeglichen; die Formanten (Stimmgröße) werden über ein Umrechnen
der Abtastrate zu 60 % an den Median gerückt (höchstens ±5 %). Danach Klangfarbe (Spektrum der stimmhaften Stellen,
Terzbänder) und Pegel jeder Zeile an den Median angeglichen (Rückmeldung: „schwankt im Stimmbild“).
Jede Zeile beginnt (Sprecheinsatz) genau auf einer 16tel des Beats; die Karten schneiden dort.
Wortzeiten: Whisper je Zeile, den Wörtern des Sprechtexts zugeordnet (fehlende werden aufgeteilt).
"""
import difflib
import json
import math
import os
import re
import subprocess
import sys

import numpy as np
import soundfile as sf
from scipy.signal import resample_poly

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from story import LINES  # noqa: E402

SR = 48000
BPM = 158.0
ACHTEL = 60.0 / BPM / 2
RASTER = ACHTEL / 2  # Zeilenanfänge auf 16teln (Achteln ließen im Schnitt 0,1 s Lücke mehr)
VOR = 0.04          # Rand vor dem Sprecheinsatz im geschnittenen Take
NACH = 0.05         # Rand nach dem letzten lauten Stück
START = 2 * ACHTEL  # erste Zeile nach dem ersten Schlag: „Zwölftausend Tote.“ in der ersten halben Sekunde
PAUSE = 0.04        # Zeilen gehen fast ohne Lücke ineinander über (Rückmeldung: „alles so langsam gezogen“)
PAUSE_NACH = {"l01": 0.22, "l03": 0.18, "l04": 0.25, "l19": 0.12, "l20": 0.20, "l22": 0.18, "l26": 0.15}
INNEN_MAX = 0.13    # Pausen innerhalb einer Zeile (Punkt, Doppelpunkt) höchstens so lang
TEMPO = float(os.environ.get("TEMPO", "1.12"))
F0_ZIEL = float(os.environ.get("F0_ZIEL", "88"))
F0_ZUG = 0.92             # Anteil des Abstands zur Zieltonhöhe, der ausgeglichen wird (Satzmelodie bleibt)
F0_GRENZEN = (0.80, 1.22)  # stärkste Tonhöhenänderung
BEREICH_ZUG = 0.5         # Tonhöhenumfang je Zeile zur Hälfte an den Median aller Zeilen
GLAETTEN = 0.012          # Glättung des Tonhöhenverlaufs (s, Gauß-Sigma) gegen Jitter
KLANG_STAERKE = 0.9       # Angleichung der Klangfarbe an den Median (Terzbänder, nur stimmhafte Stellen)
KLANG_GRENZE = 7.0        # höchstens so viel dB je Band
ZAHL = re.compile(r"(zwölf|tausend|hundert|zwanzig|fünfzig|fünf|vier|neun|zehn|sechzehn|zwei)", re.I)
ZAHL_DAUER = (0.15, 0.135)  # Ziel für Zahlwörter: höchstens 0,15 s + 0,135 s je Silbe
ZAHL_MIN = 0.70           # stärkste zusätzliche Straffung (relative Dauer); 0,62 machte „Zwölftausend“ hörbar rau
ZAHL_MIN_LANG = 0.62      # lange Zahlwörter ab 6 Silben („neunzehnhundertzweiundfünfzig“): kostet nur 0,2–0,5 dB Klarheit
FORMANT_ZUG = 0.6         # Formanten (Stimmgröße, F3/F4) zu 60 % an den Median aller Zeilen
FORMANT_GRENZE = 0.05     # höchstens ±5 %
AUSKLANG = 2.0


def schneiden(w, sr):
    """Stille vorn und hinten entfernen (Pegel in 10-ms-Stücken)."""
    n = int(0.01 * sr)
    k = len(w) // n
    rms = np.sqrt(np.mean(w[:k * n].reshape(k, n) ** 2, 1) + 1e-12)
    db = 20 * np.log10(rms)
    schwelle = max(-48.0, db.max() - 40)
    an = np.where(db > schwelle)[0]
    a = max(0, an[0] * n - int(VOR * sr))
    e = min(len(w), (an[-1] + 1) * n + int(NACH * sr))
    w = w[a:e].copy()
    fi, fo = int(0.006 * sr), int(0.03 * sr)
    w[:fi] *= np.linspace(0, 1, fi)
    w[-fo:] *= np.linspace(1, 0, fo)
    return w


def pausen_kuerzen(w, sr, hoechstens=INNEN_MAX):
    """Stille im Take (Pegel 38 dB unter dem lautesten 10-ms-Stück) länger als `hoechstens` auf `hoechstens` kürzen."""
    n = int(0.01 * sr)
    k = len(w) // n
    db = 20 * np.log10(np.sqrt(np.mean(w[:k * n].reshape(k, n) ** 2, 1) + 1e-12))
    still = db < db.max() - 38
    teile, letzt, j = [], 0, 0
    while j < k:
        if not still[j]:
            j += 1
            continue
        a = j
        while j < k and still[j]:
            j += 1
        if a == 0 or j >= k or (j - a) * n <= hoechstens * sr:
            continue
        halb = int(hoechstens * sr / 2)
        teile.append((letzt, a * n + halb))
        letzt = j * n - halb
    teile.append((letzt, len(w)))
    xf = int(0.008 * sr)
    out = w[teile[0][0]:teile[0][1]].copy()
    rampe = np.linspace(0, 1, xf, dtype=np.float32)
    for a, b in teile[1:]:
        seg = w[a:b]
        out[-xf:] = out[-xf:] * (1 - rampe) + seg[:xf] * rampe
        out = np.concatenate([out, seg[xf:]])
    return out


def silben(wort):
    """Silbenkerne (Diphthonge als ein Kern): neunzehnhundertzweiundfünfzig -> 8."""
    return max(1, len(re.findall(r"ei|ie|eu|äu|au|[aeiouäöüy]", wort.lower())))


def f0_median(w, sr):
    import parselmouth
    from parselmouth.praat import call
    snd = parselmouth.Sound(w.astype(np.float64), sampling_frequency=sr)
    f = call(call(snd, "To Pitch", 0.0, 60, 400), "Get quantile", 0, 0, 0.5, "Hertz")
    return float(f) if f == f and f > 0 else 0.0


def f0_bereich(w, sr):
    """Tonhöhenumfang: Standardabweichung in Halbtönen über die stimmhaften Rahmen."""
    import parselmouth
    f = parselmouth.Sound(w.astype(np.float64), sampling_frequency=sr).to_pitch(0.01, 60, 300).selected_array["frequency"]
    f = f[f > 0]
    return float(np.std(12 * np.log2(f / np.median(f)))) if len(f) > 5 else 0.0


def formanten(w, sr):
    """Median von F3 und F4 über die stimmhaften Rahmen (Burg, Männerstimme: 5 Formanten bis 5 kHz)."""
    import parselmouth
    snd = parselmouth.Sound(w.astype(np.float64), sampling_frequency=sr)
    p = snd.to_pitch(0.01, 60, 300)
    tv = p.xs()[p.selected_array["frequency"] > 0]
    fo = snd.to_formant_burg(0.01, 5, 5000, 0.025, 50)
    out = []
    for i in (3, 4):
        v = np.array([fo.get_value_at_time(i, t) for t in tv])
        v = v[np.isfinite(v)]
        out.append(float(np.median(v)) if len(v) > 5 else 0.0)
    return tuple(out)


def formant_verschieben(w, r):
    """Alle Frequenzen mal r durch Umrechnen der Abtastrate (Länge mal 1/r); Tonhöhe und Dauer stellt psola zurück."""
    from fractions import Fraction
    q = Fraction(1 / r).limit_denominator(400)
    if q == 1:
        return w, 1.0
    return resample_poly(w, q.numerator, q.denominator).astype(np.float32), float(q.denominator / q.numerator)


def tonhoehe_umbauen(pt, call, median, ziel, k, sigma=GLAETTEN):
    """PitchTier neu setzen: Verlauf geglättet (gegen Jitter), Umfang mal k um den Median, Median auf `ziel` (Hz)."""
    n = int(call(pt, "Get number of points"))
    if n < 3 or median <= 0:
        return
    t = np.array([call(pt, "Get time from index", i) for i in range(1, n + 1)])
    f = np.array([call(pt, "Get value at index", i) for i in range(1, n + 1)])
    lf = np.log2(np.maximum(f, 30.0))
    glatt = np.empty_like(lf)
    lauf = np.split(np.arange(n), np.nonzero(np.diff(t) > 0.03)[0] + 1)      # stimmhafte Abschnitte getrennt glätten
    for idx in lauf:
        tt = t[idx]
        g = np.exp(-0.5 * ((tt[:, None] - tt[None, :]) / sigma) ** 2)
        glatt[idx] = (g @ lf[idx]) / g.sum(1)
    neu = np.log2(ziel) + k * (glatt - np.log2(median))
    call(pt, "Remove points between", 0, t[-1] + 1)
    for ti, fi in zip(t, 2.0 ** neu):
        call(pt, "Add point", float(ti), float(fi))


def psola(w, sr, basis, abschnitte=(), f0_median=0.0, f0_ziel=0.0, bereich_k=1.0):
    """Praat-Manipulation (overlap-add): relative Dauer `basis`, in `abschnitte` [(a, b, d)] die Dauer d;
    Tonhöhenverlauf geglättet, Median auf f0_ziel, Umfang mal bereich_k (Klangfarbe/Formanten bleiben)."""
    import parselmouth
    from parselmouth.praat import call
    snd = parselmouth.Sound(w.astype(np.float64), sampling_frequency=sr)
    man = call(snd, "To Manipulation", 0.01, 60, 300)
    dt = call("Create DurationTier", "d", 0, snd.duration)
    call(dt, "Add point", 0.0, basis)
    for a, b, d in abschnitte:
        call(dt, "Add point", max(0.001, a - 0.015), basis)
        call(dt, "Add point", a + 0.015, d)
        call(dt, "Add point", b - 0.015, d)
        call(dt, "Add point", min(snd.duration - 0.001, b + 0.015), basis)
    call(dt, "Add point", snd.duration, basis)
    call([man, dt], "Replace duration tier")
    if f0_median > 0 and f0_ziel > 0:
        pt = call(man, "Extract pitch tier")
        tonhoehe_umbauen(pt, call, f0_median, f0_ziel, bereich_k)
        call([man, pt], "Replace pitch tier")
    out = call(man, "Get resynthesis (overlap-add)")
    return np.asarray(out.values[0], dtype=np.float32)


def zahl_min(wort):
    """Stärkste Straffung eines Zahlworts: lange Wörter vertragen mehr (viele Vokale, die Kürzung verteilt sich)."""
    return ZAHL_MIN_LANG if silben(wort) >= 6 else ZAHL_MIN


def zahl_abschnitte(say, w, sr, basis):
    """Zahlwörter, die nach dem Grundtempo noch länger als ihr Ziel wären: [(a, b, relative Dauer)]."""
    import asr
    ws, _ = asr.words(w, sr)
    zeit = ausrichten(say, ws, len(w) / sr)
    out = []
    for wort, (a, b) in zip(say.split(), zeit):
        if not ZAHL.search(wort) or b - a < 0.12:
            continue
        ziel = ZAHL_DAUER[0] + ZAHL_DAUER[1] * silben(wort)
        d = max(zahl_min(wort), min(basis, ziel / (b - a)))
        if d < basis - 0.01:
            out.append((a, b, d))
    return out


def klang_angleichen(spuren, sr, staerke=KLANG_STAERKE, grenze=KLANG_GRENZE):
    """Klangfarbe je Zeile an den Median aller Zeilen: Spektrum nur der stimmhaften Rahmen (Zischlaute und Stille
    verfälschen sonst den Vergleich), Terzbänder 100 Hz – 10 kHz, Korrektur geglättet, linearphasiger FIR."""
    import parselmouth
    from scipy.signal import firwin2, stft
    mitten = 100 * 2.0 ** (np.arange(0, 21) / 3)
    formen = []
    for w in spuren:
        p = parselmouth.Sound(w.astype(np.float64), sampling_frequency=sr).to_pitch(0.01, 60, 300)
        stimmhaft = p.selected_array["frequency"] > 0
        fr, tt, Z = stft(w, sr, nperseg=2048, noverlap=2048 - 480)
        maske = np.interp(tt, p.xs(), stimmhaft.astype(float), left=0, right=0) > 0.5
        lt = (np.abs(Z[:, maske]) ** 2).mean(1) if maske.sum() > 5 else (np.abs(Z) ** 2).mean(1)
        bd = np.array([10 * np.log10(lt[(fr >= m / 2 ** (1 / 6)) & (fr < m * 2 ** (1 / 6))].mean() + 1e-20) for m in mitten])
        formen.append(bd - bd.mean())
    formen = np.array(formen)
    ziel = np.median(formen, 0)
    out, korr = [], []
    for w, bz in zip(spuren, formen):
        k = np.clip(staerke * (ziel - bz), -grenze, grenze)
        k = np.convolve(np.concatenate([[k[0]], k, [k[-1]]]), [0.25, 0.5, 0.25], "valid")
        korr.append(k)
        frq = np.concatenate([[0], mitten, [sr / 2]]) / (sr / 2)
        gain = 10 ** (np.concatenate([[k[0]], k, [k[-1]]]) / 20)
        h = firwin2(2047, frq, gain)
        out.append(np.convolve(w, h)[1023:1023 + len(w)].astype(np.float32))
    return out, np.array(korr)


def sprechpegel(w, sr):
    """Pegel der aktiven Sprache (20-ms-Rahmen bis 35 dB unter dem lautesten)."""
    n = int(0.02 * sr)
    k = len(w) // n
    db = 10 * np.log10(np.mean(w[:k * n].reshape(k, n).astype(np.float64) ** 2, 1) + 1e-12)
    aktiv = db[db > db.max() - 35]
    return float(10 * np.log10(np.mean(10 ** (aktiv / 10))))


def pegel_angleichen(spuren, sr):
    pegel = np.array([sprechpegel(w, sr) for w in spuren])
    ziel = float(np.median(pegel))
    return [(w * 10 ** ((ziel - p) / 20)).astype(np.float32) for w, p in zip(spuren, pegel)], ziel - pegel


def schneller(w, sr, faktor):
    """Sprechtempo ändern, Tonhöhe bleibt (ffmpeg atempo: WSOLA, für Sprache sauberer als ein Phasenvocoder)."""
    if abs(faktor - 1) < 1e-3:
        return w
    p = subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-f", "f32le", "-ar", str(sr), "-ac", "1", "-i", "pipe:0",
                        "-af", f"atempo={faktor:.4f}", "-f", "f32le", "-ar", str(sr), "-ac", "1", "pipe:1"],
                       input=w.astype(np.float32).tobytes(), capture_output=True, check=True)
    return np.frombuffer(p.stdout, np.float32).copy()


def ausrichten(say, ws, dauer):
    import asr
    a = ["".join(asr.norm(x)) for x in say.split()]
    b = ["".join(asr.norm(x[0])) for x in ws]
    zeit = [None] * len(a)
    sm = difflib.SequenceMatcher(a=a, b=b, autojunk=False)
    for blk in sm.get_matching_blocks():
        for k in range(blk.size):
            zeit[blk.a + k] = [ws[blk.b + k][1], ws[blk.b + k][2]]
    i = 0
    while i < len(a):
        if zeit[i] is not None:
            i += 1
            continue
        j = i
        while j < len(a) and zeit[j] is None:
            j += 1
        t0 = zeit[i - 1][1] if i > 0 else VOR
        t1 = zeit[j][0] if j < len(a) else dauer - 0.1
        n = j - i
        for k in range(n):
            zeit[i + k] = [t0 + (t1 - t0) * k / n, t0 + (t1 - t0) * (k + 1) / n]
        i = j
    return zeit


def main():
    import asr
    # 1. Durchgang: jede Zeile schneiden, Pausen kürzen, Zahlwörter finden, Tonhöhe und Tonhöhenumfang messen
    vor, info, roh = [], {}, {}
    for lid, say in LINES:
        w, sr = sf.read(os.path.join(HERE, "tts_cache", f"{lid}.wav"), dtype="float32")
        w = w.mean(1) if w.ndim > 1 else w
        w = schneiden(w, sr)
        if sr != SR:
            g = math.gcd(SR, sr)
            w = resample_poly(w, SR // g, sr // g).astype(np.float32)
        roh[lid] = len(w) / SR
        w = pausen_kuerzen(w, SR)
        vor.append((w, zahl_abschnitte(say, w, SR, 1.0 / TEMPO), f0_median(w, SR), f0_bereich(w, SR), formanten(w, SR)))
    ziel_bereich = float(np.median([x[3] for x in vor if x[3] > 0]))
    F3m = float(np.median([x[4][0] for x in vor if x[4][0] > 0]))
    F4m = float(np.median([x[4][1] for x in vor if x[4][1] > 0]))
    # 2. Durchgang: mit Praat straffen, Tonhöhe auf die gemeinsame Mitte, Umfang angleichen, Verlauf glätten
    verarbeitet = []
    for (lid, say), (w, zahlen, f0, bereich, (F3, F4)) in zip(LINES, vor):
        ziel = F0_ZIEL + (1 - F0_ZUG) * (f0 - F0_ZIEL) if f0 else 0.0
        if f0:
            ziel = f0 * float(np.clip(ziel / f0, *F0_GRENZEN))
        k = float(np.clip((ziel_bereich / bereich) ** BEREICH_ZUG, 0.7, 1.4)) if bereich else 1.0
        # Stimmgröße: Formanten über Umrechnen der Abtastrate verschieben; psola stellt Dauer und Tonhöhe wieder her
        r = 1.0
        if F3 > 0 and F4 > 0:
            abw = 0.5 * (math.log(F3 / F3m) + math.log(F4 / F4m))
            r = float(np.clip(math.exp(-FORMANT_ZUG * abw), 1 - FORMANT_GRENZE, 1 + FORMANT_GRENZE))
        w, r = formant_verschieben(w, r)
        abschnitte = [(a / r, b / r, d * r) for a, b, d in zahlen]
        verarbeitet.append(psola(w, SR, r / TEMPO, abschnitte, f0 * r, ziel, k))
        info[lid] = dict(f0=round(f0, 1), f0_faktor=round(ziel / f0, 3) if f0 else 1.0, bereich=round(bereich, 2),
                         bereich_k=round(k, 3), F3=round(F3), F4=round(F4), formant=round(r, 3),
                         zahlen=[(round(a, 2), round(b, 2), round(d, 2)) for a, b, d in zahlen])
    # 3. Klangfarbe und Pegel jeder Zeile an den Median aller Zeilen
    verarbeitet, korr = klang_angleichen(verarbeitet, SR)
    verarbeitet, pegel_korr = pegel_angleichen(verarbeitet, SR)
    for (lid, _), pk in zip(LINES, pegel_korr):
        info[lid]["pegel_db"] = round(float(pk), 2)
    # 4. Wortzeiten und Lage im 16tel-Raster
    spur = []
    zeilen = {}
    t_ende = 0.0
    for idx, ((lid, say), w, k) in enumerate(zip(LINES, verarbeitet, korr)):
        n = int(0.006 * SR)
        w[:n] *= np.linspace(0, 1, n)
        w[-int(0.03 * SR):] *= np.linspace(1, 0, int(0.03 * SR))
        dauer = len(w) / SR
        ws, hyp = asr.words(w, SR)
        zeit = ausrichten(say, ws, dauer)
        if idx == 0:
            start = START - VOR
        else:
            frei = t_ende + PAUSE_NACH.get(LINES[idx - 1][0], PAUSE)
            start = math.ceil((frei + VOR) / RASTER - 1e-6) * RASTER - VOR
        zeilen[lid] = dict(start=round(start, 4), ende=round(start + dauer, 4), einsatz=round(start + VOR, 4),
                           woerter=[[wd, round(start + z[0], 3), round(start + z[1], 3)]
                                    for wd, z in zip(say.split(), zeit)], erkannt=hyp,
                           stimme=dict(info[lid], klang_db=[round(float(x), 1) for x in k]))
        spur.append((start, w))
        t_ende = start + dauer
        z = info[lid]
        print(f"{lid} {start:6.2f}-{t_ende:6.2f} ({roh[lid]:.2f} -> {dauer:.2f} s) f0 {z['f0']:5.1f} x{z['f0_faktor']:.3f} "
              f"Umfang {z['bereich']:.2f} HT x{z['bereich_k']:.2f} Formant x{z['formant']:.3f} Pegel {z['pegel_db']:+.1f} dB Zahlen {z['zahlen']} | {hyp}")
    gesamt = t_ende + AUSKLANG
    out = np.zeros(int(gesamt * SR) + 1, np.float32)
    for s, w in spur:
        i = int(round(s * SR))
        out[i:i + len(w)] += w
    sf.write(os.path.join(HERE, "build", "stimme.wav"), out, SR)
    json.dump(dict(dauer=round(gesamt, 3), bpm=BPM, zeilen=zeilen), open(os.path.join(HERE, "timeline.json"), "w"),
              indent=1, ensure_ascii=False)
    print(f"Dauer {gesamt:.2f} s")


if __name__ == "__main__":
    main()
