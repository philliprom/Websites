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
        if n == "dach":                                                                   # Textur für den Sturz: bleibt quadratisch, braucht keine Tiefe
            im.save(z + ".jpg", quality=93)
            continue
        w, h = im.size
        b = min(w, h * 9 / 16)
        im = im.crop((int((w - b) / 2), 0, int((w + b) / 2), h))
        d = tiefe_von(im, P, M)
        Image.fromarray((d * 255).astype(np.uint8)).resize((540, 960), Image.BICUBIC).save(z + "_t.png")
        im.save(z + ".jpg", quality=91)
        print(os.path.basename(z), im.size, flush=True)


if __name__ == "__main__":
    main()
