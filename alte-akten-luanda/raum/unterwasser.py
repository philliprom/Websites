"""Wasser über ein 3D-Bild legen: Trübung nach Entfernung, Helligkeit von oben, gebrochene Oberfläche. wasser(L 0…1, Z in Metern) -> L"""
import numpy as np


def _wellen(h, w, seed, fx, fy, n=5):
    r = np.random.default_rng(seed)
    y, x = np.mgrid[0:h, 0:w].astype(np.float32)
    s = np.zeros((h, w), np.float32)
    for k in range(n):
        a = r.uniform(-.35, .35)
        s += np.sin((x / w * fx * (1.7 ** k) + y / h * fy * (1.6 ** k) * (1 + a)) * 6.28 + r.uniform(0, 6.28) + 1.3 * np.sin(x / w * 6.28 * r.uniform(1, 4) + r.uniform(0, 6.28))) / 1.35 ** k
    return s / np.abs(s).max()


def wasser(L, Z, sicht=33.0):
    import cv2
    h, w = L.shape
    Z = cv2.resize(np.minimum(Z, 400).astype(np.float32), (w, h), interpolation=cv2.INTER_LINEAR)
    y = np.arange(h, dtype=np.float32)[:, None] / h
    x = np.arange(w, dtype=np.float32)[None] / w
    T = np.exp(-np.maximum(Z - 9, 0) / sicht)
    licht = .060 + .40 * np.exp(-y / .20) * np.exp(-((x - .62) / .55) ** 2) + .10 * np.exp(-y / .45)
    o = _wellen(h, w, 3, 3.2, 9.0)                                         # Unterseite der Wasseroberfläche
    flaeche = np.exp(-y / .055) * np.clip(.35 + o, 0, 1.4) ** 1.6 * np.exp(-((x - .62) / .42) ** 2)
    L = L * (1 - .50 * np.clip((y - .60) / .30, 0, 1))                       # Sand im Vordergrund ruhiger
    aus = L * T * 1.25 + licht * (1 - T) + .75 * flaeche * (Z > 200)
    schein = cv2.GaussianBlur(aus, (0, 0), w / 60)
    return np.clip(aus * .86 + schein * .24, 0, 1)


def nebel(L, Z, sicht=62.0):
    """Nachtnebel im Wald: Entfernung verschwimmt, dichter über dem Boden, heller Schein in der Bildmitte."""
    import cv2
    h, w = L.shape
    Z = cv2.resize(np.minimum(Z, 160).astype(np.float32), (w, h), interpolation=cv2.INTER_LINEAR)
    y = np.arange(h, dtype=np.float32)[:, None] / h
    x = np.arange(w, dtype=np.float32)[None] / w
    T = np.exp(-np.maximum(Z - 14, 0) / sicht)
    licht = .060 + .20 * np.exp(-((y - .44) / .17) ** 2) * np.exp(-((x - .52) / .42) ** 2)
    aus = L * T * 1.12 + licht * (1 - T)
    return np.clip(aus * .88 + .22 * cv2.GaussianBlur(aus, (0, 0), w / 50), 0, 1)
