"""3D-Standbilder fürs Repo klein machen und die Reihenfolge des Stromausfalls bestimmen.

  vx/bin/python raum/packen.py [szene…]
raum/bild/<name>.png       -> .jpg (Qualität 93), ebenso <name>_aus.png (Zustand ohne Strom)
raum/bild/<name>.npy       -> .npz (Tiefe in Metern, float16)
raum/bild/<name>_ort.npy   -> <name>_folge.png (16 Bit): 0 = hier geht das Licht zuerst aus, 1 = zuletzt; gerechnet aus dem Ort im 3D-Modell,
damit ganze Häuserblöcke, Laternen, Lampenreihen oder einzelne Fenster nacheinander dunkel werden.
"""
import glob
import json
import os
import sys

import cv2
import numpy as np
from PIL import Image

HERE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "bild")


def zufall(*ganz, n=4096, seed=1):
    """Fester Zufallswert 0…1 je Zelle."""
    r = np.random.default_rng(seed).random(n)
    k = 0
    for q, p in zip(ganz, (1, 127, 911)):
        k = k + np.floor(q).astype(np.int64) * p
    return r[np.mod(k, n)]


def fernlauf(y, nah, fern):
    """0 in der Ferne, 1 vorn, gleichmäßig fürs Auge (nach Entfernung im Bild, nicht in Metern)."""
    q = np.log(np.clip(y, nah, fern))
    return 1 - (q - np.log(nah)) / (np.log(fern) - np.log(nah))


def folge(name, O, Z):
    x, y, z = O[..., 0], O[..., 1], O[..., 2]
    fern = Z > 2600
    if name == "stadt":                                                    # Block für Block auf den Betrachter zu
        seite = np.where(np.abs(x) < 20, 0, np.floor(x / 98))
        reihe = np.floor(y / 92)
        o = fernlauf(reihe * 92 + 46 + 75, 90, 1500) * .90 + .10 * zufall(reihe, seite + 50)
        o = np.where(np.abs(x) < 20, fernlauf(np.floor(y / 42) * 42 + 21 + 75, 90, 1500) * .94, o)
    elif name in ("strasse", "kreuzung"):                                  # eine Laterne nach der anderen
        s = dict(strasse=14.0, kreuzung=17.0)[name]
        o = fernlauf(np.floor(y / s) * s + s / 2 + 5, 9, 160)
    elif name == "zimmer":                                                 # erst die Straße, dann das Zimmer
        o = np.where(y > 5.05, .25 * zufall(np.floor(x / 1.8), np.floor(z / 1.6)), .75)
    elif name in ("markt", "klinik"):                                      # Lampenreihen von hinten nach vorn
        s = 2.5
        o = fernlauf(np.floor(y / s) * s + s / 2 + 1.6, 2.4, 26 if name == "markt" else 22)
    elif name == "karte":                                                  # vom Brandort aus nach außen
        p = json.load(open(os.path.join(HERE, "..", "berlin.json"), encoding="utf8"))["suedwest"]["ring"]
        f = np.array([(13.315 - 13.4094) * 111.32 * np.cos(np.radians(52.5208)), (52.4335 - 52.5208) * 111.19])
        r_ = np.hypot(*(np.array(p) - f).T).max()
        o = np.clip(np.hypot(x - f[0], y - f[1]) / r_, 0, 1) * .9 + .1 * zufall(np.floor(x / .5), np.floor(y / .5) + 200)
    elif name == "block":                                                  # Fenster für Fenster
        a, e = np.floor((x + 15.6) / 2.4), np.floor(z / 2.95)
        o = zufall(a + 40, e + 9, seed=5)
        o = np.where(y > 30, .3 + .5 * zufall(np.floor(x / 2.6) + 90, e + 9, seed=6), o)
        o = np.where(y < 14.3, 1.0, o)                                     # Laternen und Schnee davor zuletzt
    elif name == "laeden":                                                 # ein Laden nach dem anderen, hinten zuerst
        j = np.floor((x + 7.5) / 4.3)
        o = 1 - np.clip(j, 0, 6) / 6.0 * .80 - .06
        o = np.where(z > 3.75, .15 + .70 * zufall(np.floor((x + 7.7) / 2.18) + 30, np.floor((z - 3.75) / 3.2) + 5), o)
        o = np.where(y < 5.6, 1.0, o)
    else:
        o = np.zeros_like(x)
    return np.where(fern, .5, o)


def main():
    nur = sys.argv[1:]
    for p in sorted(glob.glob(os.path.join(HERE, "*.png"))):
        n = p[:-4]
        k = os.path.basename(n)
        if k.endswith("_folge") or (nur and k not in nur and k.replace("_aus", "") not in nur):
            continue
        if not nur and os.path.exists(n + ".jpg") and os.path.getmtime(n + ".jpg") > os.path.getmtime(p):
            continue
        if not os.path.exists(n.replace("_aus", "") + ".npy"):              # Szene wird gerade noch gerechnet
            print(k, "noch ohne Tiefe, übersprungen")
            continue
        im = Image.open(p).convert("RGB")
        im.save(n + ".jpg", quality=93)
        if k.endswith("_aus"):
            continue
        Z = np.load(n + ".npy")
        np.savez_compressed(n + ".npz", z=np.minimum(Z, 400).astype(np.float16))
        if os.path.exists(n + "_aus.png"):
            o = folge(k, np.load(n + "_ort.npy"), Z)
            cv2.imwrite(n + "_folge.png", (np.clip(o, 0, 1) * 65535).astype(np.uint16))
        print(k, os.path.getsize(n + ".jpg") // 1024, "KB,", os.path.getsize(n + ".npz") // 1024, "KB")


if __name__ == "__main__":
    main()
