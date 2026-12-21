"""Zeitleiste: gewählte Takes schneiden, straffen, Wortzeiten holen, Zeilen im 16tel-Raster des Beats (158 BPM) anlegen.

  QA_WHISPER=<whisper-medium> vx/bin/python timeline.py      -> timeline.json, build/stimme.wav (48 kHz)
  TEMPO=1.12 (Standard)  Sprechtempo; Tonhöhe bleibt (ffmpeg atempo, WSOLA)

Je Take: Stille vorn/hinten weg, Pausen im Satz auf höchstens INNEN_MAX gekürzt, dann um TEMPO schneller.
Jede Zeile beginnt (Sprecheinsatz) genau auf einer 16tel des Beats; die Karten schneiden dort.
Wortzeiten: Whisper je Zeile, den Wörtern des Sprechtexts zugeordnet (fehlende werden aufgeteilt).
"""
import difflib
import json
import math
import os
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
TEMPO_JE = {"l01": 1.0}   # Einstieg „Zwölftausend Tote.“ bleibt wie er war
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
    spur = []
    zeilen = {}
    t_ende = 0.0
    for idx, (lid, say) in enumerate(LINES):
        w, sr = sf.read(os.path.join(HERE, "tts_cache", f"{lid}.wav"), dtype="float32")
        w = w.mean(1) if w.ndim > 1 else w
        w = schneiden(w, sr)
        if sr != SR:
            g = math.gcd(SR, sr)
            w = resample_poly(w, SR // g, sr // g).astype(np.float32)
        roh = len(w) / SR
        w = schneller(pausen_kuerzen(w, SR), SR, TEMPO_JE.get(lid, TEMPO))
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
                                    for wd, z in zip(say.split(), zeit)], erkannt=hyp)
        spur.append((start, w))
        t_ende = start + dauer
        print(f"{lid} {start:6.2f}-{t_ende:6.2f} ({roh:.2f} -> {dauer:.2f} s) | {hyp}")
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
