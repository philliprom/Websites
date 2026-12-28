"""Technische Endkontrolle: technik.py [video.mp4]
Format, Lautheit, Spitzen, Standbilder, schwarze Bilder, ob an jedem geplanten Schnitt wirklich das Bild wechselt, ob mitten in einer
Einstellung ein Sprung steckt und ob die Farben des Videos zu den Einzelbildern passen."""
import json
import os
import re
import subprocess
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
PLAN = json.load(open(os.path.join(HERE, "build", "plan.json")))

V = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "out", "geboren_deutschland.mp4")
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
    S = [b[2] for b in PLAN["bilder"]][1:]; an = {b[2]: b[0] for b in PLAN["bilder"]}
    print(len(S), "Schnitte; kleinste Änderung am Schnitt %.1f bei %s" % min((d[k - 1], an[k]) for k in S))
    mitten = [(PLAN["bilder"][[b[2] <= k + 1 < b[3] for b in PLAN["bilder"]].index(True)][0], round((k + 1) / 30, 2), round(float(d[k]), 1)) for k in np.where(d > 22)[0] if k + 1 not in an and k + 1 < PLAN["ende"]]
    print("große Sprünge mitten in einer Einstellung:", mitten or "keine")
    F = os.path.join(os.environ.get("FRAMES", "/dev/shm/geboren"), "f_%05d.jpg")
    if os.path.exists(F % 0):
        from PIL import Image
        q = [np.asarray(Image.open(F % n).convert("RGB").resize((B, H), Image.BOX), np.float32).mean((0, 1)) - X[n].mean((0, 1)) for n in range(15, min(len(X), PLAN["ende"]), 97)]
        print("Farbabweichung Video gegen Einzelbilder (R, G, B im Mittel):", np.round(np.mean(q, 0), 2))
    print("Dauer Ton laut Zeitleiste", json.load(open(os.path.join(HERE, "timeline.json")))["dauer"])


if __name__ == "__main__":
    main()
