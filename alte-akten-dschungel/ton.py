"""Ton für ALTE AKTEN · Fall 06: nur Stimme B, bearbeitet wie in der Hörprobe, die gefallen hat (stimmproben/neue-modelle/werkzeug/sanft.py).

  vx/bin/python ton.py     -> build/mix_ohne_beat.wav (−15 LUFS, Spitze höchstens −1,5 dBTP)
Tiefen unter 60 Hz weg, sehr langsamer Pegelausgleich (±2 dB). Kein Aufhellen, kein Entzischen, keine Geräusche, kein Beat."""
import os
import re
import subprocess

import numpy as np
import soundfile as sf
from scipy.ndimage import uniform_filter1d
from scipy.signal import butter, sosfiltfilt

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


def main():
    x, _ = sf.read(os.path.join(HERE, "build", "stimme.wav"))
    x = sosfiltfilt(butter(2, 60, "highpass", fs=SR, output="sos"), x)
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
