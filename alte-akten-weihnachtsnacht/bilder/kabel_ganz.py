"""Heile Fassung des durchgeschnittenen Kabels: kabel_ganz.py <Ordner mit Rohbildern> [seed] -> roh/kabel_ganz_<seed>.png
Die Schnittstelle bekommt ein Stück desselben Kabels von weiter oben; Versatz so gewählt, dass die Windungen oben und unten anschließen."""
import sys
import cv2
import numpy as np
D = sys.argv[1]; seed = sys.argv[2] if len(sys.argv) > 2 else "11"
a = cv2.imread(f"{D}/kabel_{seed}.png").astype(np.float32)
X0, X1, Y0, Y1 = 284, 458, 536, 782                                     # Feld um die Schnittstelle samt abstehenden Drähten
k0, k1 = 306, 396                                                       # das Kabel selbst
beste = None
for d in range(Y1 - 552, Y0 - 12):                                      # so weit weg, dass das Stück heil ist
    for s in range(-6, 7):
        q = a[Y0 - d - 12:Y1 - d + 12, k0 + s:k1 + s]
        f = np.abs(q[:26] - a[Y0 - 12:Y0 + 14, k0:k1]).mean() + np.abs(q[-26:] - a[Y1 - 14:Y1 + 12, k0:k1]).mean()
        if beste is None or f < beste[0]:
            beste = (f, d, s)
f, d, s = beste
stueck = a[Y0 - d:Y1 - d, X0 + s:X1 + s]
h, b = stueck.shape[:2]
y, x = np.mgrid[0:h, 0:b].astype(np.float32)
w = np.clip(np.minimum(y, h - 1 - y) / 16, 0, 1) * np.clip(np.minimum(x, b - 1 - x) / 22, 0, 1)
w = (w * w * (3 - 2 * w))[..., None]
rand = lambda p: np.median(np.concatenate([p[:, :14].reshape(-1, 3), p[:, -14:].reshape(-1, 3)]), 0)
stueck = stueck + (rand(a[Y0:Y1, X0:X1]) - rand(stueck)) * (1 - ((x > k0 - X0) & (x < k1 - X0)))[..., None]     # Himmel in gleicher Helligkeit
kante = (k1 + 4) - X0                                                    # rechts vom Kabel: Himmel derselben Zeile statt des Stücks von oben (dort steht der Mast)
himmel = cv2.GaussianBlur(np.repeat(a[Y0:Y1, X1 - 8:X1 + 10].mean(1, keepdims=True), b, 1), (0, 0), 5) + np.random.default_rng(1).normal(0, 1.6, (h, b, 1))
r = np.clip((x - kante) / 5, 0, 1)[..., None]
stueck = stueck * (1 - r) + himmel * r
a[Y0:Y1, X0:X1] = a[Y0:Y1, X0:X1] * (1 - w) + stueck * w
cv2.imwrite(f"{D}/kabel_ganz_{seed}.png", np.clip(a, 0, 255).astype(np.uint8))
print("Versatz", d, s, "Fehler", round(float(f), 1))
