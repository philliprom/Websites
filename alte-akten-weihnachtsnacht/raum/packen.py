"""Karten fürs Repo klein machen: raum/bild/*.png -> *.jpg"""
import glob, os
import cv2
H = os.path.dirname(os.path.abspath(__file__))
for p in glob.glob(H + "/bild/*.png"):
    if os.path.basename(p).startswith("uhr_"): continue               # die Zeiger liegen freigestellt in assets/
    cv2.imwrite(p[:-4] + ".jpg", cv2.imread(p, cv2.IMREAD_COLOR), [cv2.IMWRITE_JPEG_QUALITY, 92]); print(os.path.basename(p), os.path.getsize(p[:-4] + ".jpg") // 1024, "KB")
