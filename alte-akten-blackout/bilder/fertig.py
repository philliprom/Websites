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
WAHL = {}


def schilder_leer(im):
    """Fantasieschrift auf den kleinen Schildchen im Schnee entfernen: dunkle Striche auf hellem Grund auffüllen."""
    a = np.asarray(im).copy()
    m = np.zeros(a.shape[:2], np.uint8)
    for x0, y0, x1, y1 in ((349, 975, 411, 998), (41, 1026, 99, 1066), (264, 912, 288, 932), (241, 897, 259, 911)):
        h = a[y0:y1, x0:x1].mean(-1)
        m[y0:y1, x0:x1] = (h < np.percentile(h, 75) * .86) * 255
    m = cv2.dilate(m, np.ones((3, 3), np.uint8))
    return Image.fromarray(cv2.inpaint(a, m, 4, cv2.INPAINT_TELEA))


def foto_tauschen(im):
    """An der Ermittlungswand hing ein Foto mit zwei Männern: gegen den gespiegelten Ausschnitt eines Straßenfotos tauschen."""
    teil = im.crop((447, 394, 522, 472)).transpose(Image.FLIP_LEFT_RIGHT).resize((77, 88), Image.LANCZOS)
    im = im.copy()
    im.paste(teil, (477, 295))
    return im


RETUSCHE = {"ermittler": schilder_leer, "wand": foto_tauschen}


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
        if n not in plan.KI or not os.path.getsize(p):                                   # im Schnitt durch 3D-Bilder ersetzt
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
