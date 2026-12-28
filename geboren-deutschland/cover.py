"""Titelbild (1080×1920): der Anführer der Wilden Jagd hinter dem Laken, davor du mit der roten Mütze. Alles Wichtige liegt in der Mitte (3:4),
die TikTok im Profil zeigt.

  FAEDEN=4 PROBEN=24 ZIELB=1080 <Blender-Python> dreh.py probe hof cover 0.5 build/cover 1080
  vx/bin/python cover.py [ausgabe.png]      -> out/titelbild.png"""
import os
import sys

import cv2
import numpy as np

HIER = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HIER)
import video as V  # noqa: E402


def main():
    ziel = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HIER, "out", "titelbild.png")
    B = cv2.imread(os.path.join(HIER, "build", "cover", "cover_050.jpg"))[..., ::-1].astype(np.float32); assert B.shape[:2] == (V.BH, V.BW), B.shape
    y, x = np.mgrid[0:V.BH, 0:V.BW].astype(np.float32); B *= (1 - .45 * np.clip((520 - y) / 220, 0, 1))[..., None]            # hinter dem Titel etwas dunkler
    for ax, ay in AUGEN:                                                                                                   # rot glimmende Augen
        d = np.hypot(x - ax, y - ay); B += (np.float32((255, 40, 20)) - B) * np.clip(1.25 * np.exp(-(d / 9.) ** 2) + .50 * np.exp(-(d / 30.) ** 2), 0, 1)[..., None]
    for text, py, gr, f, breite in (("WO WIRST DU GEBOREN?", 300, 120, V.WEISS, 880), ("DEUTSCHLAND", 420, 190, V.ROT, 930)):
        while V._wort(text, gr, f, max(9, gr // 9), V.TITEL, 6).shape[1] > breite + 80: gr -= 2
        V.setze(B, V._wort(text, gr, f, max(9, gr // 9), V.TITEL, 6), 540, py)
    os.makedirs(os.path.dirname(ziel), exist_ok=True); cv2.imwrite(ziel, np.clip(B, 0, 255).astype(np.uint8)[..., ::-1]); print(ziel)


AUGEN = ((525, 983), (569, 983))

if __name__ == "__main__":
    main()
