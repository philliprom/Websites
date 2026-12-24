"""Lautheit und echte Spitzen des fertigen Videos richten.

Nach loudnorm + alimiter (assemble.py) lag Teil 2 bei −14,5 LUFS, aber mit echter Spitze +0,1 dBTP (Zwischenspitzen und
AAC-Überschwinger bei Schlägen und Schreien). Beim Umwandeln durch TikTok kann das übersteuern. Hier: Ton aus dem
Originalmix neu bauen (loudnorm ohne alimiter), auf die Ziel-Lautheit heben, echte Spitzen (4× überabgetastet erkannt)
mit einem Begrenzer unter der Decke halten (5 ms Vorlauf, weicher Angriff, 80 ms Rückgang), einmal AAC kodieren und die
Tonspur ersetzen (das Bild wird nur kopiert). Liegt die Spitze nach dem Kodieren noch über −1,5 dBTP, wird die Decke
gesenkt und neu gerechnet. AAC ohne Rauschersatz (PNS): Der Kodierer ersetzt sonst rauschige Bänder (Hats, Riser) durch
selbst erzeugtes Rauschen, das einzelne Spitzen bis 7 dB über das Original treibt (Fall 02, 68,7 s: −0,2 dBTP trotz
Decke −4 dBTP); ohne PNS bleibt das Überschwingen unter 1,5 dB.

  <vx>/bin/python lautheit.py <video.mp4> [quelle.wav] [ziel_lufs=-14.5]

Ohne quelle.wav wird der Ton des Videos selbst genommen (zweite AAC-Generation, nur als Notlösung).
"""
import atexit
import os
import re
import shutil
import subprocess
import sys
import tempfile

import numpy as np
import soundfile as sf
from scipy.ndimage import minimum_filter1d, uniform_filter1d
from scipy.signal import resample_poly

MAX_TP = -1.5          # höchste erlaubte echte Spitze im fertigen Video (dBTP)


def messen(pfad):
    """Integrierte Lautheit (LUFS) und echte Spitze (dBTP) mit ffmpeg ebur128 (nur Ton)."""
    r = subprocess.run(["ffmpeg", "-nostdin", "-hide_banner", "-i", pfad, "-vn", "-af", "ebur128=peak=true", "-f", "null",
                        "-"], capture_output=True, text=True)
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


def ff(*args):
    subprocess.run(["ffmpeg", "-nostdin", "-y", "-hide_banner", "-loglevel", "error", *args], check=True)


def main():
    video = sys.argv[1]
    quelle = sys.argv[2] if len(sys.argv) > 2 and sys.argv[2].endswith(".wav") else None
    ziel = float(sys.argv[3]) if len(sys.argv) > 3 else -14.5
    vorher = messen(video)
    tmp = tempfile.mkdtemp()
    atexit.register(shutil.rmtree, tmp, True)   # je Lauf ca. 40 MB: sonst läuft /tmp voll
    roh, neu, aus = os.path.join(tmp, "ton.wav"), os.path.join(tmp, "neu.wav"), video.replace(".mp4", "_laut.mp4")
    if quelle:      # wie assemble.py, nur ohne alimiter (den ersetzt der Begrenzer hier)
        ff("-i", quelle, "-af", "loudnorm=I=-14:TP=-1.5:LRA=11", "-ar", "44100", "-c:a", "pcm_f32le", roh)
    else:
        ff("-i", video, "-vn", "-c:a", "pcm_f32le", roh)
    x, sr = sf.read(roh, dtype="float32", always_2d=True)
    n_bild = float(subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "format=duration",
                                   "-of", "csv=p=0", video], capture_output=True, text=True).stdout.strip() or 0)
    gain, decke_db = 10 ** ((ziel - messen(roh)[0]) / 20), MAX_TP - 0.5
    for versuch in range(4):
        for _ in range(4):                                  # der Begrenzer senkt die Lautheit etwas: nachregeln
            y = x * gain
            y = y * verstaerkung(y, sr, 10 ** (decke_db / 20))[:, None]
            sf.write(neu, y.astype(np.float32), sr, subtype="FLOAT")
            lufs, _ = messen(neu)
            if abs(lufs - ziel) < 0.1:
                break
            gain *= 10 ** ((ziel - lufs) / 20)
        ff("-i", video, "-i", neu, "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-aac_pns", "0", "-b:a", "192k", "-ar",
           str(sr), "-t", f"{n_bild:.3f}", "-movflags", "+faststart", aus)
        nachher = messen(aus)
        print(f"Versuch {versuch + 1}: Decke {decke_db:.1f} dBTP -> {nachher[0]:.1f} LUFS, Spitze {nachher[1]:.1f} dBTP")
        if nachher[1] <= MAX_TP:
            break
        decke_db -= nachher[1] - MAX_TP + 0.2               # AAC schwingt über: Decke um den Überschuss senken
    os.replace(aus, video)
    print(f"vorher {vorher[0]:.1f} LUFS / {vorher[1]:.1f} dBTP  ->  nachher {nachher[0]:.1f} LUFS / {nachher[1]:.1f} dBTP")


if __name__ == "__main__":
    main()
