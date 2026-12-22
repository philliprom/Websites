"""Zeitleiste: gewählte Takes schneiden, straffen, Wortzeiten holen, Zeilen im 16tel-Raster des Beats (158 BPM) anlegen.

  QA_WHISPER=<whisper-medium> vx/bin/python timeline.py      -> timeline.json, build/stimme.wav (48 kHz)
  TEMPO=1.12 (Standard)  Sprechtempo; Tonhöhe bleibt
  F0_ZIEL=88               gemeinsame Tonhöhe (Hz), zu der jede Zeile zu 70 % hingezogen wird

Je Take: Stille vorn/hinten weg, Pausen im Satz auf höchstens INNEN_MAX gekürzt, dann mit Praat (PSOLA, overlap-add)
um TEMPO schneller, Zahlwörter zusätzlich bis auf ein zügiges Tempo gestrafft, Tonhöhe zur gemeinsamen Mitte gerückt
(Rückmeldung: „ändert die Stimmfarbe, spricht Zahlen langsam“). Danach Klangfarbe an den Mittelwert angeglichen.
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
F0_ZUG = 0.7              # Anteil des Abstands zur Zieltonhöhe, der ausgeglichen wird (Satzmelodie bleibt)
ZAHL = re.compile(r"(zwölf|tausend|hundert|zwanzig|fünfzig|fünf|vier|neun|zehn|sechzehn|zwei)", re.I)
ZAHL_DAUER = (0.15, 0.135)  # Ziel für Zahlwörter: höchstens 0,15 s + 0,135 s je Silbe
ZAHL_MIN = 0.62           # stärkste zusätzliche Straffung (relative Dauer)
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


def psola(w, sr, basis, abschnitte=(), f0_faktor=1.0):
    """Praat-Manipulation (overlap-add): relative Dauer `basis`, in `abschnitte` [(a, b, d)] die Dauer d;
    Tonhöhe mal f0_faktor (Satzmelodie und Klangfarbe/Formanten bleiben)."""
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
    if abs(f0_faktor - 1) > 0.004:
        pt = call(man, "Extract pitch tier")
        call(pt, "Multiply frequencies", 0, snd.duration, f0_faktor)
        call([man, pt], "Replace pitch tier")
    out = call(man, "Get resynthesis (overlap-add)")
    return np.asarray(out.values[0], dtype=np.float32)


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
        d = max(ZAHL_MIN, min(basis, ziel / (b - a)))
        if d < basis - 0.01:
            out.append((a, b, d))
    return out


def klang_angleichen(spuren, sr, staerke=0.5, grenze=2.5):
    """Langzeitspektrum je Zeile (Oktavbänder) halb an den Median aller Zeilen angleichen (höchstens ±2,5 dB)."""
    from scipy.signal import firwin2, welch
    f, _ = welch(spuren[0], sr, nperseg=4096)
    spek = []
    for w in spuren:
        _, p = welch(w, sr, nperseg=4096)
        spek.append(10 * np.log10(p + 1e-14))
    spek = np.array(spek)
    mitten = 125 * 2.0 ** np.arange(0, 7)            # 125 Hz … 8 kHz
    def baender(x):
        return np.array([x[(f >= m / 2 ** 0.5) & (f < m * 2 ** 0.5)].mean() for m in mitten])
    b = np.array([baender(x) for x in spek])
    b -= b.mean(1, keepdims=True)                    # nur die Form, nicht der Pegel
    ziel = np.median(b, 0)
    out, korr = [], []
    for w, bz in zip(spuren, b):
        k = np.clip(staerke * (ziel - bz), -grenze, grenze)
        korr.append(k)
        frq = np.concatenate([[0], mitten, [sr / 2]]) / (sr / 2)
        gain = 10 ** (np.concatenate([[k[0]], k, [k[-1]]]) / 20)
        h = firwin2(1023, frq, gain)
        y = np.convolve(w, h)[511:511 + len(w)].astype(np.float32)
        out.append(y)
    return out, np.array(korr)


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
    # 1. Durchgang: jede Zeile schneiden, Pausen kürzen, mit Praat straffen und auf die gemeinsame Tonhöhe rücken
    verarbeitet, info, roh = [], {}, {}
    for lid, say in LINES:
        w, sr = sf.read(os.path.join(HERE, "tts_cache", f"{lid}.wav"), dtype="float32")
        w = w.mean(1) if w.ndim > 1 else w
        w = schneiden(w, sr)
        if sr != SR:
            g = math.gcd(SR, sr)
            w = resample_poly(w, SR // g, sr // g).astype(np.float32)
        roh[lid] = len(w) / SR
        w = pausen_kuerzen(w, SR)
        basis = 1.0 / TEMPO
        zahlen = zahl_abschnitte(say, w, SR, basis)
        f0 = f0_median(w, SR)
        f0_faktor = float(np.clip((F0_ZIEL + (1 - F0_ZUG) * (f0 - F0_ZIEL)) / f0, 0.86, 1.16)) if f0 else 1.0
        w = psola(w, SR, basis, zahlen, f0_faktor)
        info[lid] = dict(f0=round(f0, 1), f0_faktor=round(f0_faktor, 3),
                         zahlen=[(round(a, 2), round(b, 2), round(d, 2)) for a, b, d in zahlen])
        verarbeitet.append(w)
    # 2. Klangfarbe: Langzeitspektrum jeder Zeile halb an den Median aller Zeilen angleichen
    verarbeitet, korr = klang_angleichen(verarbeitet, SR)
    # 3. Durchgang: Wortzeiten und Lage im 16tel-Raster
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
              f"Zahlen {z['zahlen']} | {hyp}")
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
