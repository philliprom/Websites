"""Lautheit nachziehen: Der Ton des fertigen Videos kommt nach loudnorm + alimiter oft unter −14 LUFS an (Schläge und
Schreie haben hohe Spitzen). Hier: Ton anheben, echte Spitzen (4× überabgetastet erkannt) mit einem Begrenzer unter der
Decke halten (5 ms Vorlauf, weicher Angriff, 80 ms Rückgang), Tonspur ersetzen (das Bild wird nur kopiert).

  <vx>/bin/python lautheit.py <video.mp4> [ziel_lufs=-14.5] [decke_dbtp=-1.8]
"""
import os
import re
import subprocess
import sys
import tempfile

import numpy as np
import soundfile as sf
from scipy.ndimage import minimum_filter1d, uniform_filter1d
from scipy.signal import resample_poly


def messen(pfad):
    """Integrierte Lautheit (LUFS) und echte Spitze (dBTP) mit ffmpeg ebur128."""
    r = subprocess.run(["ffmpeg", "-nostdin", "-hide_banner", "-i", pfad, "-af", "ebur128=peak=true", "-f", "null", "-"],
                       capture_output=True, text=True)
    teil = r.stderr.split("Summary:")[-1]
    lufs = float(re.search(r"I:\s+(-?[\d.]+) LUFS", teil).group(1))
    spitze = float(re.search(r"Peak:\s+(-?[\d.]+) dBFS", teil).group(1))
    return lufs, spitze


def verstaerkung(x, sr, decke, vorlauf=0.005, rueckgang=0.08):
    """Verstärkungskurve je Probe für x (n, k). Erkennung 4× überabgetastet, Steuerung in 1-ms-Blöcken."""
    hoch = resample_poly(x, 4, 1, axis=0)
    spitze = np.abs(hoch).max(axis=1)[:len(x) * 4].reshape(len(x), 4).max(axis=1)
    g = np.minimum(1.0, decke / np.maximum(spitze, 1e-9))
    B = max(1, int(0.001 * sr))
    nb = int(np.ceil(len(g) / B))
    gb = np.pad(g, (0, nb * B - len(g)), constant_values=1.0).reshape(nb, B).min(axis=1)
    k = max(2, int(round(vorlauf / 0.001)))
    gb = minimum_filter1d(gb, size=2 * k + 1, mode="nearest")    # k Blöcke vor und nach jeder Spitze schon unten
    gdb = 20 * np.log10(gb)
    a = np.exp(-0.001 / rueckgang)
    env = np.empty_like(gdb)
    e = 0.0
    for i, v in enumerate(gdb):                                  # sofort runter, langsam zurück
        e = v if v < e else a * e + (1 - a) * v
        env[i] = e
    env = uniform_filter1d(env, size=k + 1, mode="nearest")      # weicher Angriff; bleibt an der Spitze unter der Decke
    return np.interp(np.arange(len(g)), (np.arange(nb) + 0.5) * B, 10 ** (env / 20))


def main():
    video = sys.argv[1]
    ziel = float(sys.argv[2]) if len(sys.argv) > 2 else -14.5
    decke = 10 ** ((float(sys.argv[3]) if len(sys.argv) > 3 else -1.8) / 20)
    vorher = messen(video)
    tmp = tempfile.mkdtemp()
    roh, neu = os.path.join(tmp, "ton.wav"), os.path.join(tmp, "neu.wav")
    subprocess.run(["ffmpeg", "-nostdin", "-y", "-hide_banner", "-loglevel", "error", "-i", video, "-vn", "-c:a", "pcm_f32le",
                    roh], check=True)
    x, sr = sf.read(roh, dtype="float32", always_2d=True)
    gain = 10 ** ((ziel - vorher[0]) / 20)
    for _ in range(4):                                      # der Begrenzer senkt die Lautheit etwas: nachregeln
        y = x * gain
        y = y * verstaerkung(y, sr, decke)[:, None]
        sf.write(neu, y.astype(np.float32), sr, subtype="FLOAT")
        lufs, _ = messen(neu)
        if abs(lufs - ziel) < 0.1:
            break
        gain *= 10 ** ((ziel - lufs) / 20)
    aus = video.replace(".mp4", "_laut.mp4")
    subprocess.run(["ffmpeg", "-nostdin", "-y", "-hide_banner", "-loglevel", "error", "-i", video, "-i", neu,
                    "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-ar", str(sr),
                    "-movflags", "+faststart", aus], check=True)
    nachher = messen(aus)
    os.replace(aus, video)
    print(f"vorher {vorher[0]:.1f} LUFS / {vorher[1]:.1f} dBTP  ->  nachher {nachher[0]:.1f} LUFS / {nachher[1]:.1f} dBTP")


if __name__ == "__main__":
    main()
