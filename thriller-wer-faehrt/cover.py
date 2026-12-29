"""Titelbild (1080×1920): der Mann mit dem Kaffeebecher grinst, hinter ihm erschrickt der Schaffner. Alles Wichtige liegt in der Mitte (3:4), die TikTok im Profil zeigt.

  FAEDEN=4 PROBEN=24 ZIELB=1080 <Blender-Python> dreh.py probe bistro tit 0.5 build/cover 1080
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
    B = cv2.imread(os.path.join(HIER, "build", "cover", "tit_050.jpg"))[..., ::-1].astype(np.float32); assert B.shape[:2] == (V.BH, V.BW), B.shape
    B += (B - cv2.GaussianBlur(B, (0, 0), 1.4)) * .4; y = np.arange(V.BH); B *= (1 - .50 * np.clip((620 - y) / 260, 0, 1))[:, None, None]
    for text, py, gr, f in (("LOKFÜHRER HOLT KAFFEE.", 320, 150, V.WEISS), ("WER FÄHRT?", 450, 210, V.ORANGE)):
        gr = V.passt(V.NUNITO, gr, text, 900); V.setze(B, V._wort(text, gr, f, max(12, gr // 8)), 540, py, 1, 0)
    os.makedirs(os.path.dirname(ziel), exist_ok=True); cv2.imwrite(ziel, np.clip(B, 0, 255).astype(np.uint8)[..., ::-1]); print(ziel)


if __name__ == "__main__":
    main()
