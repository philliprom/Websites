"""Titelbild für ALTE AKTEN · Fall 07 (1080×1920): fünf Kinder von hinten vor dem Haus, dazu die Schlagzeile.

  vx/bin/python cover.py [ausgabe.png]      -> out/titelbild.png
Schrift im sicheren Bereich und in der Mitte (3:4), die TikTok im Profilraster zeigt."""
import os
import sys

import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import grafik as G  # noqa: E402
import video as V  # noqa: E402

BILD, KAM = "kinder", dict(z=1.06, x=.5, y=.56)


def main():
    out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "out", "titelbild.png")
    L = V.aufnahme(BILD, KAM) * V.VIG
    p = V.faerben(L * 1.15)
    y = np.arange(V.BH)
    d = np.clip((y - 120) / 200, 0, 1) * np.clip((900 - y) / 260, 0, 1)
    p = p * (1 - .50 * d[:, None, None])                                  # hinter der Schrift dunkler
    l = G.Lage(p.astype(np.float32), {})
    gr = G.passend("anton", 400, "5 KINDER", 960)
    l.setze(G.text("5 KINDER", "anton", gr, G.CREME, rand=9), 540, 450, 1, 1, "mm")
    l.setze(G.kasten("IN EINER NACHT WEG", G.passend("anton", 132, "IN EINER NACHT WEG", 900), G.ROT), 540, 450 + gr * .62 + 62, 1, 1, "mm")
    l.setze(G.stempel("WO SIND SIE?", True, -5, 150), 540, 1458, 1, 1, "mm")
    l.setze(G.kasten("FALL 07 · USA · 24.12.1945", 40, G.SCHWARZ, G.CREME, "mono", 235), 540, 1640, 1, 1, "mm")
    l.setze(G.kasten("SYMBOLBILD · KI", 26, G.SCHWARZ, G.CREME, "mono", 170), 540, 1702, 1, .9, "mm")
    os.makedirs(os.path.dirname(out), exist_ok=True)
    Image.fromarray(np.clip(l.p + V.korn(3)[..., None] * 3.5, 0, 255).astype(np.uint8)).save(out)
    print(out)


if __name__ == "__main__":
    main()
