"""Titelbild für ALTE AKTEN · Fall 06 (1080×1920): die Sitzreihe im freien Fall über dem Dschungel, dazu die Schlagzeile.

  vx/bin/python cover.py [ausgabe.png]      -> out/titelbild.png
Schrift im sicheren Bereich und in der Mitte (3:4), die TikTok im Profilraster zeigt."""
import os
import sys

import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import grafik as G  # noqa: E402
import sturz as Z  # noqa: E402
import video as V  # noqa: E402

BILD = int(os.environ.get("BILD", 24))                                    # welches Bild des Films „oben“


def main():
    out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "out", "titelbild.png")
    s = dict(t0=0.0, t1=1.0, sturz=dict(film=("oben", BILD, 0.0), gross=1.22, breite=(900, 900), dreh=(24, 24), ort=(.5, .60), my=.10, wolken=((520, 0, .52), (900, 0, .56)), wseed=2, kranz=.5, wackeln=0))
    L = Z.sturz(s, .4, .4, dict(z=1.0), V) * V.VIG
    p = V.faerben(L * 1.08)
    y = np.arange(V.BH)
    d = np.clip((y - 180) / 200, 0, 1) * np.clip((860 - y) / 240, 0, 1)
    p = p * (1 - .50 * d[:, None, None])                                  # hinter der Schrift dunkler
    l = G.Lage(p.astype(np.float32), {})
    gr = G.passend("anton", 400, "3.000 METER", 960)
    l.setze(G.text("3.000 METER", "anton", gr, G.CREME, rand=9), 540, 500, 1, 1, "mm")
    l.setze(G.kasten("OHNE FALLSCHIRM", G.passend("anton", 132, "OHNE FALLSCHIRM", 900), G.ROT), 540, 500 + gr * .62 + 62, 1, 1, "mm")
    l.setze(G.stempel("SIE ÜBERLEBT", True, -6, 150), 540, 1330, 1, 1, "mm")
    l.setze(G.kasten("FALL 06 · PERU · 24.12.1971", 40, G.SCHWARZ, G.CREME, "mono", 235), 540, 1482, 1, 1, "mm")
    os.makedirs(os.path.dirname(out), exist_ok=True)
    Image.fromarray(np.clip(l.p + V.korn(3)[..., None] * 3.5, 0, 255).astype(np.uint8)).save(out)
    print(out)


if __name__ == "__main__":
    main()
