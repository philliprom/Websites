"""Ton: Erzähler (Stimme B), bearbeitet wie in der Hörprobe, die gefallen hat (stimmproben/neue-modelle/werkzeug/sanft.py).

  vx/bin/python ton.py     -> build/mix_ohne_beat.wav (−15 LUFS, Spitze höchstens −1,5 dBTP)
Tiefen unter 60 Hz weg, sehr langsamer Pegelausgleich (±2 dB). Kein Aufhellen, kein Entzischen, keine Geräusche, kein Beat.
Sätze, die messbar dunkler oder heller klingen als der Rest, gleicht stimme/farbe.json an (satzfarbe.py --angleichen)."""
import json
import os
import re
import subprocess

import numpy as np
import soundfile as sf
from scipy.ndimage import uniform_filter1d
from scipy.signal import butter, fftconvolve, firwin2, sosfiltfilt

HERE = os.path.dirname(os.path.abspath(__file__))
SR, ZIEL, AGC = 48000, float(os.environ.get("ZIEL", "-15")), float(os.environ.get("AGC", "2"))


def db(x):
    return 10 ** (x / 20)


def ff(*a):
    return subprocess.run(["ffmpeg", "-nostdin", "-hide_banner", "-y", *a], capture_output=True, text=True)


def lufs(p):
    r = ff("-i", p, "-af", "ebur128=peak=true", "-f", "null", "-").stderr
    r = r[r.rindex("Summary"):]
    return float(re.search(r"I:\s+(-?[\d.]+)", r)[1]), float(re.search(r"Peak:\s+(-?[\d.]+)", r)[1])


def klang(x):
    """leichter Klangregler für einzelne Sätze, damit die Stimme überall gleich klingt; weiche Übergänge in den Pausen"""
    p = os.path.join(HERE, "stimme", "farbe.json")
    if not os.path.exists(p):
        return x
    J, Z = json.load(open(p)), json.load(open(os.path.join(HERE, "timeline.json")))["zeilen"]
    y = x.copy()
    for q, k in J["zeilen"].items():
        zeile, _, nr = q.partition("/")                  # „l10“ ganze Zeile, „l10/2“ nur ihr zweiter Satz
        W = Z[zeile]["woerter"]
        n = [sum(w[0][-1] in ".!?" for w in W[:i]) + 1 for i in range(len(W))]
        W = [w for w, m in zip(W, n) if not nr or m == int(nr)]
        f = np.r_[0, J["mitte"], 9500, SR / 2]
        h = firwin2(2049, f, db(np.clip(np.r_[k[0], k, k[-1], k[-1] * .5], -4, 4)), fs=SR)
        t = np.arange(len(x)) / SR
        m = np.clip((t - W[0][1] + .05) / .04, 0, 1) * np.clip((W[-1][2] + .09 - t) / .04, 0, 1)
        y += (fftconvolve(x, h, "same") - x) * m
    for zeile, wort, d in J.get("anlaute", []):              # ein F, das wie S klingt: nur in diesem Anlaut (0,13 s) die Höhen ab 5 kHz um d dB ändern
        a = next(w[1] for w in Z[zeile]["woerter"] if w[0].strip(".,!?:") == wort)
        h = firwin2(2049, [0, 3500, 5500, SR / 2], [1, 1, db(d), db(d)], fs=SR)
        t = np.arange(len(x)) / SR
        y += (fftconvolve(y, h, "same") - y) * np.clip((t - a + .07) / .01, 0, 1) * np.clip((a + .065 - t) / .015, 0, 1)
    return y


def main():
    x, _ = sf.read(os.path.join(HERE, "build", "stimme.wav"))
    x = klang(sosfiltfilt(butter(2, 60, "highpass", fs=SR, output="sos"), x))
    env = np.sqrt(np.maximum(uniform_filter1d(x ** 2, int(1.2 * SR), mode="constant"), 0))
    m = np.sqrt(np.mean(x[env > .2 * env.max()] ** 2))
    g = np.clip(m / (env + 1e-6), db(-AGC), db(AGC))
    x = x * uniform_filter1d(g, int(.6 * SR), mode="nearest")
    x *= .5 / np.abs(x).max()
    roh, aus = (os.path.join(HERE, "build", n) for n in ("_roh.wav", "mix_ohne_beat.wav"))
    sf.write(roh, x.astype(np.float32), SR, subtype="FLOAT")
    plus = ZIEL - lufs(roh)[0]
    for _ in range(6):
        r = ff("-i", roh, "-af", f"volume={plus:.2f}dB,aresample=192000,alimiter=limit={db(-1.9):.4f}:attack=4:release=80:level=false,aresample={SR}", "-c:a", "pcm_s16le", aus)
        assert r.returncode == 0, r.stderr[-400:]
        l_, tp = lufs(aus)
        if abs(l_ - ZIEL) < .08:
            break
        plus += ZIEL - l_
    os.remove(roh)
    print(f"{l_:.1f} LUFS, Spitze {tp:.1f} dBTP, Verstärkung {plus:+.1f} dB, Pegelausgleich {20 * np.log10(g.min()):+.1f} bis {20 * np.log10(g.max()):+.1f} dB")


if __name__ == "__main__":
    main()
