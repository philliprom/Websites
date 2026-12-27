"""Titelbild (1080×1920): dein gerahmtes Foto mit Trauerflor und Kerze, daneben du, dazu die Frage in groß. Alles Wichtige liegt in der Mitte (3:4), die TikTok
im Profil zeigt.

  FAEDEN=4 PROBEN=24 <Blender-Python> dreh.py probe buero cover 0.5 build/cover 1080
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
    y = np.arange(V.BH); B *= (1 - .42 * np.clip((640 - y) / 260, 0, 1))[:, None, None]                          # hinter der Schrift etwas dunkler
    V.setze(B, V.kasten("WAS WÄRE, WENN …", V.ANTON, 84, V.SCHWARZ, V.GELB, 34, 14, 22), 540, 312, 1, 0)
    z = "SILVESTER? NICHTS."; gr = V.passt(V.ANTON, 220, z, 960); V.setze(B, V.text(z, V.ANTON, gr, V.WEISS, 13), 540, 466, 1, -2)
    os.makedirs(os.path.dirname(ziel), exist_ok=True); cv2.imwrite(ziel, np.clip(B, 0, 255).astype(np.uint8)[..., ::-1]); print(ziel, gr)


if __name__ == "__main__":
    main()
