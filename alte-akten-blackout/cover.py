"""Titelbild für ALTE AKTEN · Fall 05 (1080×1920): Die Dunkelheit rollt durch die Stadt, dazu die Schlagzeile.

  vx/bin/python cover.py [ausgabe.png] [bruecke]      -> out/titelbild.png
Schrift im sicheren Bereich und in der Mitte (3:4), die TikTok im Profilraster zeigt.
"""
import os
import sys

import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import grafik as G  # noqa: E402
import video as V  # noqa: E402


def main():
    out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "out", "titelbild.png")
    if len(sys.argv) < 3:
        s = dict(bild="stadt", strom=dict(ab=0.0, dauer=1.0, an=False))
        f = dict(z=1.30, x=.515, y=.405, pz=20.0)
        L = V.verkehr(V.aufnahme("stadt", f, statt=V.strom("stadt", s, .66)), 3.0, "stadt", f)
    else:                                                                 # Zweitentwurf: die brennende Kabelbrücke
        s = dict(bild="bruecke", feuer=dict(ab=-9.0, wachs=.5, staerke=1.12))
        f = dict(z=1.62, x=.605, y=.475, px=.0, py=.0, pz=.0)
        L = V.feuer(V.aufnahme("bruecke", f, statt=V.strom("bruecke", s, 4.13)).astype(np.float32), s, 4.13, f)
    L = V.schnee(V.dunst(L, 2.0, .06), 2.0, staerke=.45) * V.VIG
    p = V.faerben(L * 1.06)
    y = np.arange(V.BH)
    d = np.clip((y - 200) / 200, 0, 1) * np.clip((800 - y) / 220, 0, 1)
    p = p * (1 - .52 * d[:, None, None])                                  # hinter der Schrift dunkler
    l = G.Lage(p.astype(np.float32), {})
    gr = G.passend("anton", 330, "BLACKOUT", 980)
    l.setze(G.text("BLACKOUT", "anton", gr, G.CREME, rand=9), 540, 500, 1, 1, "mm")
    l.setze(G.kasten("100.000 MENSCHEN OHNE STROM", G.passend("anton", 92, "100.000 MENSCHEN OHNE STROM", 900), G.ROT), 540, 500 + gr * .62 + 40, 1, 1, "mm")
    l.setze(G.stempel("KEINE FESTNAHME", True, -6, 138), 540, 1300, 1, 1, "mm")
    l.setze(G.kasten("FALL 05 · BERLIN · JANUAR 2026", 38, G.SCHWARZ, G.CREME, "mono", 235), 540, 1456, 1, 1, "mm")
    os.makedirs(os.path.dirname(out), exist_ok=True)
    Image.fromarray(np.clip(l.p + V.korn(3)[..., None] * 3.5, 0, 255).astype(np.uint8)).save(out)
    print(out)


if __name__ == "__main__":
    main()
