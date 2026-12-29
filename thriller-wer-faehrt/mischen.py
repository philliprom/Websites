"""Leise Musik unter die Stimmen legen -> build/mix.wav (−15 LUFS, Spitze höchstens −1,5 dBTP).

  vx/bin/python mischen.py        (vorher ton.py und musik.py)
Die Musik liegt im Mittel ABSTAND dB unter den Stimmen und wird nirgends lauter als NAH; unter gesprochenen Wörtern gibt sie in den Sprachmitten noch etwas nach."""
import os

import numpy as np
import soundfile as sf
from scipy.ndimage import uniform_filter1d
from scipy.signal import butter, sosfiltfilt

import ton as T

HERE = os.path.dirname(os.path.abspath(__file__)); SR = 48000
ABSTAND, NAH = float(os.environ.get("ABSTAND", "10.5")), 7.5


def pegel(x, f=.4):
    """laufender K-bewerteter Pegel (dB), alle 10 ms"""
    y = sosfiltfilt(butter(1, 90, "highpass", fs=SR, output="sos"), x, axis=0); y = y + .5 * sosfiltfilt(butter(1, 1800, "highpass", fs=SR, output="sos"), y, axis=0); q = y ** 2 if y.ndim == 1 else (y ** 2).mean(1); return 10 * np.log10(uniform_filter1d(q, int(f * SR), mode="nearest")[::480] + 1e-12)


def main():
    b = lambda n: os.path.join(HERE, "build", n); s, _ = sf.read(b("mix_ohne_beat.wav")); s = s.mean(1) if s.ndim > 1 else s; m, _ = sf.read(b("musik.wav")); n = min(len(s), len(m)); s, m = s[:n], m[:n]
    m = m * 10 ** ((T.lufs(b("mix_ohne_beat.wav"))[0] - ABSTAND - T.lufs(b("musik.wav"))[0]) / 20); ps = pegel(s); da = np.interp(np.arange(n) / 480, np.arange(len(ps)), uniform_filter1d((ps > np.percentile(ps, 90) - 16).astype(float), 25, mode="nearest"))
    mitten = sosfiltfilt(butter(1, [900, 4200], "bandpass", fs=SR, output="sos"), m, axis=0); m = m - .35 * da[:, None] * mitten; pm = pegel(m); spitze = np.percentile(ps, 60) - NAH; zu = np.clip(spitze - pm, None, 0); m = m * (10 ** (np.interp(np.arange(n) / 480, np.arange(len(zu)), uniform_filter1d(zu, 40, mode="nearest")) / 20))[:, None]
    x = s[:, None] + m; roh, aus = b("_roh.wav"), b("mix.wav"); x = x * (.5 / np.abs(x).max()); sf.write(roh, x.astype(np.float32), SR, subtype="FLOAT"); plus = T.ZIEL - T.lufs(roh)[0]
    for _ in range(6):
        r = T.ff("-i", roh, "-af", f"volume={plus:.2f}dB,aresample=192000,alimiter=limit={T.db(-1.9):.4f}:attack=4:release=80:level=false,aresample={SR}", "-c:a", "pcm_s16le", aus); assert r.returncode == 0, r.stderr[-400:]; l_, tp = T.lufs(aus)
        if abs(l_ - T.ZIEL) < .08: break
        plus += T.ZIEL - l_
    os.remove(roh); w = ps > np.percentile(ps, 90) - 16; pm = pegel(m); print(f"{l_:.1f} LUFS, Spitze {tp:.1f} dBTP; Musik unter der Stimme: im Mittel {np.median(ps[w]) - np.median(pm[w]):.1f} dB, an der engsten Stelle {np.percentile(uniform_filter1d(ps, 100)[w] - uniform_filter1d(pm, 100)[w], 2):.1f} dB; Musikpegel schwankt vor dem Abriss um {np.percentile(uniform_filter1d(pm, 100)[:int(.75 * len(pm))], 95) - np.percentile(uniform_filter1d(pm, 100)[:int(.75 * len(pm))], 5):.1f} dB")


if __name__ == "__main__":
    main()
