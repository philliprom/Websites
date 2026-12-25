"""KI-Bilder fertig machen: auf 9:16 schneiden, als JPG speichern, Tiefe schätzen (Depth-Anything-V2-Small, Apache-2.0).

  python fertig.py <ordner mit roh/*.png> <tiefenmodell>     -> bilder/fertig/<name>.jpg und <name>_t.png (hell = nah)
Dateiname roh/<name>_<seed>.png; gibt es mehrere, gewinnt der Eintrag in WAHL, sonst die neueste.
"""
import glob
import os
import sys

import cv2
import numpy as np
import torch
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
NAMEN = {}
WAHL = {}                                                 # {name: seed}, wenn nicht die neueste Fassung gewinnen soll


# ---------------------------------------------------------------- Retuschen (Bildpunkte im Rohbild)
def _maske(form, ecken, weich):
    m = np.zeros(form[:2], np.float32)
    cv2.fillPoly(m, [np.int32(ecken)], 1.0, cv2.LINE_AA)
    return cv2.GaussianBlur(m, (0, 0), weich)[..., None]


def _setze(a, stueck, maske, x, y):
    """Stück mit weicher Maske an (x, y) einsetzen, am Bildrand beschnitten."""
    h, w = maske.shape[:2]
    x0, y0, x1, y1 = max(0, x), max(0, y), min(a.shape[1], x + w), min(a.shape[0], y + h)
    s, m = stueck[y0 - y:y1 - y, x0 - x:x1 - x], maske[y0 - y:y1 - y, x0 - x:x1 - x]
    a[y0:y1, x0:x1] = a[y0:y1, x0:x1] * (1 - m) + s * m


def _ohne_schrift(a, felder, k=15):
    """Schriftzeichen auf Geräten ausblenden: weicher Median der Umgebung."""
    glatt = cv2.medianBlur(a.clip(0, 255).astype(np.uint8), k).astype(np.float32)
    m = sum(_maske(a.shape, e, 1.5) for e in felder).clip(0, 1)
    return a * (1 - m) + cv2.GaussianBlur(glatt, (0, 0), 1.2) * m


def _schatten(*flaechen, stark=.80, weich=5):
    def tun(im):
        a = np.asarray(im, np.float32).copy(); m = np.zeros(a.shape[:2], np.float32)
        for f in flaechen:
            cv2.fillPoly(m, [np.int32(f)], 1.0)
        return Image.fromarray((a * (1 - stark * cv2.GaussianBlur(m, (0, 0), weich)[..., None])).clip(0, 255).astype(np.uint8))
    return tun


RETUSCHE = {}


def tiefe_von(im, P, M):
    """Nähe 0…1 (hell = nah)."""
    x = P(images=im, return_tensors="pt", size={"height": 924, "width": 518}, keep_aspect_ratio=False)
    with torch.inference_mode():
        d = M(**x).predicted_depth[0].float().numpy()
    a, c = np.percentile(d, 1), np.percentile(d, 99)
    return np.clip((d - a) / max(c - a, 1e-6), 0, 1)


def main():
    roh, modell = sys.argv[1], sys.argv[2]
    ziel = os.path.join(HERE, "fertig")
    os.makedirs(ziel, exist_ok=True)
    from transformers import AutoImageProcessor, AutoModelForDepthEstimation
    torch.set_num_threads(int(os.environ.get("THREADS", 2)))
    P = M = None
    alle = {}
    sys.path.insert(0, os.path.dirname(HERE))
    import plan
    for p in sorted(glob.glob(os.path.join(roh, "*.png")), key=os.path.getmtime):
        n, s = os.path.basename(p)[:-4].rsplit("_", 1)
        if n not in plan.KI or not os.path.getsize(p):                                   # im Schnitt nicht benutzt
            continue
        if n not in WAHL or WAHL[n] == int(s):
            alle[n] = p
    for n, p in alle.items():
        z = os.path.join(ziel, NAMEN.get(n, n))
        if os.path.exists(z + "_t.png") and os.path.getmtime(z + "_t.png") > os.path.getmtime(p):
            continue
        im = Image.open(p).convert("RGB")
        im = RETUSCHE.get(n, lambda q: q)(im)
        if P is None:
            P = AutoImageProcessor.from_pretrained(modell)
            M = AutoModelForDepthEstimation.from_pretrained(modell).eval()
        w, h = im.size
        b = min(w, h * 9 / 16)
        im = im.crop((int((w - b) / 2), 0, int((w + b) / 2), h))
        d = tiefe_von(im, P, M)
        Image.fromarray((d * 255).astype(np.uint8)).resize((540, 960), Image.BICUBIC).save(z + "_t.png")
        im.save(z + ".jpg", quality=91)
        print(os.path.basename(z), im.size, flush=True)


if __name__ == "__main__":
    main()
