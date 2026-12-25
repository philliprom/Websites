"""Technische Endkontrolle: technik.py [video.mp4]
Format, Lautheit, Spitzen, Standbilder, schwarze Bilder und ob es an jedem Schnitt aufflackert (Helligkeit der dunklen Stellen
im ersten Bild nach dem Schnitt gegen die Bilder danach)."""
import json
import os
import re
import subprocess
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import plan as P  # noqa: E402

V = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "out", "alte_akten_weihnachtsnacht.mp4")
B, H = 135, 240


def lauf(*a):
    return subprocess.run(["ffmpeg", "-nostdin", "-hide_banner", *a], capture_output=True)


def main():
    i = lauf("-i", V).stderr.decode()
    print(re.search(r"Duration: [\d:.]+", i)[0], "|", re.search(r"Video: (\w+).*?(\d{3,4}x\d{3,4}).*?([\d.]+) fps", i).groups(), "|", re.search(r"Audio: .*", i)[0][:60], "|", round(os.path.getsize(V) / 1e6, 1), "MB")
    e = lauf("-i", V, "-af", "ebur128=peak=true", "-f", "null", "-").stderr.decode()
    e = e[e.rindex("Summary"):]
    print("Lautheit", re.search(r"I:\s+(-?[\d.]+)", e)[1], "LUFS, Spitze", re.search(r"Peak:\s+(-?[\d.]+)", e)[1], "dBTP, Spanne", re.search(r"LRA:\s+(-?[\d.]+)", e)[1])
    r = lauf("-loglevel", "error", "-i", V, "-vf", f"scale={B}:{H}:flags=area", "-pix_fmt", "rgb24", "-f", "rawvideo", "-").stdout
    X = np.frombuffer(r, np.uint8).reshape(-1, H, B, 3).astype(np.float32)
    rot = X[..., 0].reshape(len(X), -1)
    d = np.abs(np.diff(X.mean(-1), axis=0)).mean((1, 2))
    print(len(X), "Bilder; schwarz:", int((rot.max(1) < 60).sum()), "; Standbilder:", int((d < .05).sum()), "; kleinste Änderung %.2f" % d.min())
    S = P.schnitte()
    dunkel = np.percentile(rot, 10, axis=1)
    fehlt, w = [], []
    for s in S[1:]:
        k = int(np.ceil(s["t0"] * 30 - 1e-6))
        q = dunkel[k:k + 2].max() - np.median(dunkel[k + 4:k + 9])
        w.append(q)
        if q < 6:
            fehlt.append((round(s["t0"], 2), s["bild"], round(float(q), 1)))
    print(len(S) - 1, "Schnitte, Aufflackern im Mittel +%.0f (von 255); schwach oder ohne:" % np.mean(w), fehlt or "keiner")
    sprung = [int(np.ceil(s["t0"] * 30 - 1e-6)) for s in S[1:]]
    print("Bildwechsel an den Schnitten: kleinste Änderung %.1f" % min(d[k - 1] for k in sprung))
    print("Dauer Ton laut Zeitleiste", json.load(open(os.path.join(HERE, "timeline.json")))["dauer"])


if __name__ == "__main__":
    main()
