"""Das nachgestellte Foto des jungen Mannes in die Hände der Mutter legen: haende_foto.py <Ordner mit Rohbildern> -> roh/haende_12.png
Ausgang: roh/haende_11.png (dort zeigte der Abzug ein Gebäude) und das fertige Bild „foto“."""
import os, sys
import cv2
import numpy as np
D = sys.argv[1]; H = os.path.dirname(os.path.abspath(__file__))
a = cv2.imread(f"{D}/haende_11.png").astype(np.float32)
f = cv2.imread(f"{H}/fertig/foto.jpg", cv2.IMREAD_GRAYSCALE).astype(np.float32)
h, b = f.shape
f = f[int(.263 * h):int(.7596 * h), int(.195 * b):int(.805 * b)]       # nur das Bild ohne weißen Rand (wie ABZUG in plan.py)
sichtbar = np.float32([(340, 492), (569, 665), (520, 718), (500, 717), (475, 721), (450, 724), (425, 727), (400, 737), (388, 748), (377, 764),
                       (340, 748), (300, 731), (261, 714), (225, 682), (190, 650)])          # was Umschlag und Finger vom Abzug frei lassen
ol, or_, kante = np.float32((340, 492)), np.float32((569, 665)), np.float32((-150, 158))
k = np.linalg.norm(or_ - ol) * f.shape[0] / f.shape[1] / np.linalg.norm(kante)
M = cv2.getPerspectiveTransform(np.float32([(0, 0), (f.shape[1], 0), (f.shape[1], f.shape[0]), (0, f.shape[0])]), np.float32([ol, or_, or_ + k * kante, ol + k * kante]))
klein = cv2.GaussianBlur(f, (0, 0), .8)
g = cv2.warpPerspective(klein, M, (a.shape[1], a.shape[0]), flags=cv2.INTER_AREA, borderMode=cv2.BORDER_REPLICATE)
lo, hi = np.percentile(f, (1, 99))
g = np.clip((g - lo) / (hi - lo), 0, 1) ** .72 * 168 + 14
m = np.zeros(a.shape[:2], np.uint8); cv2.fillPoly(m, [np.int32(sichtbar * 16)], 255, cv2.LINE_AA, 4)
m = cv2.GaussianBlur(m.astype(np.float32) / 255, (0, 0), .9)
schatten = np.ones_like(m)                                              # Finger werfen Schatten auf das Papier
for zug, staerke, weit in ((((505, 600), (520, 630), (550, 640), (566, 640)), .55, 16), (((377, 764), (400, 737), (450, 724), (520, 718)), .45, 13), (((190, 650), (261, 714), (377, 764)), .30, 8)):
    q = np.full(m.shape, 255, np.uint8); cv2.polylines(q, [np.int32(zug)], False, 0, 2)
    schatten *= 1 - staerke * np.exp(-(cv2.distanceTransform(q, cv2.DIST_L2, 5) / weit) ** 2)
bild = (g * schatten)[..., None] * np.float32([.80, .93, 1.0]) + np.random.default_rng(3).normal(0, 2.0, (*m.shape, 1))
cv2.imwrite(f"{D}/haende_12.png", np.clip(a * (1 - m[..., None]) + bild * m[..., None], 0, 255).astype(np.uint8))
