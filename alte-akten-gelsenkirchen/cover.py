"""Titelbild für ALTE AKTEN · Fall 03 (1080×1920): Täter im Gang, Zahl und Schlagzeile.

  vx/bin/python cover.py [ausgabe.png]      -> out/titelbild.png
Schrift im sicheren Bereich und in der Mitte (3:4), die TikTok im Profilraster zeigt.
"""
import os
import sys

import cv2
import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import grafik as G  # noqa: E402
import video as V  # noqa: E402


def main():
    out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "out", "titelbild.png")
    L = V.aufnahme("taeter_flur", dict(z=1.16, x=.5, y=.431, px=0, py=0, pz=0))
    L = V.staub(V.dunst(L, 2.0, .14), 2.0, staerke=.5) * V.VIG
    p = V.faerben(L * 1.05)
    d = np.clip((np.arange(V.BH) - 200) / 200, 0, 1) * np.clip((720 - np.arange(V.BH)) / 220, 0, 1)
    p = p * (1 - .55 * d[:, None, None])                                  # hinter der Schrift dunkler
    l = G.Lage(p.astype(np.float32), {})
    gr = G.passend("anton", 260, "150 MIO. €", 980)
    l.setze(G.text("150 MIO. €", "anton", gr, G.CREME, rand=8), 540, 460, 1, 1, "mm")
    l.setze(G.stempel("WEG!", True, -6, 205), 540, 1035, 1, 1, "mm")
    l.setze(G.kasten("KEINE FESTNAHME", 104), 540, 1262, 1, 1, "mm")
    l.setze(G.kasten("ALTE AKTEN · FALL 03: GELSENKIRCHEN", 38, G.SCHWARZ, G.CREME, "mono", 235), 540, 1388, 1, 1, "mm")
    os.makedirs(os.path.dirname(out), exist_ok=True)
    Image.fromarray(np.clip(l.p + V.korn(3)[..., None] * 3.5, 0, 255).astype(np.uint8)).save(out)
    print(out)


if __name__ == "__main__":
    main()
