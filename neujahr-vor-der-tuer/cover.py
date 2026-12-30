"""Titelbild (1080×1920): 2027 steht mit verschränkten Armen vor deiner Tür, dazu die Frage in groß. Alles Wichtige liegt in der Mitte (3:4), die TikTok im Profil zeigt.

  FAEDEN=4 PROBEN=24 <Blender-Python> dreh.py probe tuer cover 0.5 build/cover 1080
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
    B += (B - cv2.GaussianBlur(B, (0, 0), 1.4)) * .5; B = V.farbe(np.clip(B, 0, 255)) * V.VIG
    y = np.arange(V.BH); B *= (1 - .40 * np.clip((620 - y) / 260, 0, 1))[:, None, None]                          # hinter der Schrift etwas dunkler
    V.setze(B, V.kasten("WÜRDEST DU", V.ANTON, 104, V.SCHWARZ, V.WEISS, 34, 14, 22), 540, 330, 1, -1.5)
    z = "2027 REINLASSEN?"; gr = V.passt(V.ANTON, 170, z, 900); V.setze(B, V.kasten(z, V.ANTON, gr, V.SCHWARZ, V.GELB, 36, 16, 24), 540, 492, 1, -1.5)
    os.makedirs(os.path.dirname(ziel), exist_ok=True); cv2.imwrite(ziel, np.clip(B, 0, 255).astype(np.uint8)[..., ::-1]); print(ziel, gr)


if __name__ == "__main__":
    main()
