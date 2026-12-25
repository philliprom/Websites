"""Titelbild für ALTE AKTEN · Fall 07 (1080×1920): vor dem Haus stehen nur noch fünf weiße Umrisse, dazu die Schlagzeile.

  vx/bin/python cover.py [ausgabe.png]      -> out/titelbild.png
Schrift im sicheren Bereich und in der Mitte (3:4), die TikTok im Profilraster zeigt."""
import os
import sys

import cv2
import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import grafik as G  # noqa: E402
import szenen as Z  # noqa: E402
import video as V  # noqa: E402

KAM = dict(z=1.06, x=.5, y=.56)
FRAGEN = ((.199, .632, 236), (.349, .672, 200), (.487, .676, 200), (.628, .672, 200), (.748, .738, 144))      # Oberkörper im Bild „kinder“, Schriftgröße


def main():
    out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "out", "titelbild.png")
    A, U = V.quelle("kinder")[0], Z._gestalt("kinder", "haus", V)
    k = np.clip((U - .50) / .28, 0, 1)                                    # klare Kante
    hof = cv2.GaussianBlur(U, (0, 0), 26)
    L = A * (1 - k) + 1.25 * k + .26 * hof * (.2 + A) * (1 - k)
    p = V.faerben(V.aufnahme("kinder", KAM, statt=L.astype(np.float32)) * V.VIG * 1.15)
    y = np.arange(V.BH)
    d = np.clip((y - 120) / 200, 0, 1) * np.clip((900 - y) / 260, 0, 1)
    p = p * (1 - .50 * d[:, None, None])                                  # hinter der Schrift dunkler
    l = G.Lage(p.astype(np.float32), {})
    gr = G.passend("anton", 400, "5 KINDER", 960)
    l.setze(G.text("5 KINDER", "anton", gr, G.CREME, rand=9), 540, 450, 1, 1, "mm")
    l.setze(G.kasten("IN EINER NACHT WEG", G.passend("anton", 132, "IN EINER NACHT WEG", 900), G.ROT), 540, 450 + gr * .62 + 62, 1, 1, "mm")
    for fx, fy, g in FRAGEN:
        l.setze(G.text("?", "anton", g, G.ROT, schatten=0), 540 + (fx - KAM["x"]) * V.BW * KAM["z"], 960 + (fy - KAM["y"]) * V.BH * KAM["z"], 1, 1, "mm")
    l.setze(G.kasten("FALL 07 · USA · 24.12.1945", 40, G.SCHWARZ, G.CREME, "mono", 235), 540, 1650, 1, 1, "mm")
    l.setze(G.kasten("SYMBOLBILD · KI", 26, G.SCHWARZ, G.CREME, "mono", 170), 540, 1710, 1, .9, "mm")
    os.makedirs(os.path.dirname(out), exist_ok=True)
    Image.fromarray(np.clip(l.p + V.korn(3)[..., None] * 3.5, 0, 255).astype(np.uint8)).save(out)
    print(out)


if __name__ == "__main__":
    main()
