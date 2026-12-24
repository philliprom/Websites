"""KI-Bilder fertig machen: auf 9:16 schneiden, als JPG speichern, Tiefe schätzen (Depth-Anything-V2-Small, Apache-2.0).

  python fertig.py <ordner mit roh/*.png> <tiefenmodell>     -> bilder/fertig/<name>.jpg und <name>_t.png (hell = nah)
Dateiname roh/<name>_<seed>.png; gibt es mehrere, gewinnt der Eintrag in WAHL, sonst die neueste.
"""
import glob
import os
import sys

import numpy as np
import torch
from PIL import Image, ImageDraw, ImageFilter, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
NAMEN = {}
WAHL = {}


# ---------------------------------------------------------------- Retusche: Kauderwelsch-Schrift und Marken-Embleme weg
def flaeche(im, kasten, probe, schrift=None, gr=30, farbe=(34, 38, 42)):
    """Kasten mit der Farbe der Probe füllen (Helligkeitsverlauf und Korn bleiben), wahlweise neu beschriften."""
    x0, y0, x1, y1 = kasten
    a = np.asarray(im).astype(np.float32)
    q = a[probe[1]:probe[3], probe[0]:probe[2]].reshape(-1, 3)
    r = np.random.default_rng(1)
    w = np.linspace(-1, 1, x1 - x0)[None, :, None]
    neu = np.median(q, 0) * (1 - .05 * w) + r.normal(0, 3.2, (y1 - y0, x1 - x0, 1))
    a[y0:y1, x0:x1] = neu
    im = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
    if schrift:
        ss = 4
        t = Image.new("L", ((x1 - x0) * ss, (y1 - y0) * ss), 0)
        ImageDraw.Draw(t).text((t.width / 2, t.height / 2), schrift, 255, ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", gr * ss), "mm")
        t = t.resize((x1 - x0, y1 - y0), Image.LANCZOS).filter(ImageFilter.GaussianBlur(.5))
        im.paste(Image.new("RGB", t.size, farbe), (x0, y0), t.point(lambda v: int(v * .9)))
    return im


def klon(im, mitte, r, versatz):
    """Runden Fleck mit der Stelle daneben überdecken, weicher Rand."""
    a = np.asarray(im).astype(np.float32)
    y, x = np.ogrid[:a.shape[0], :a.shape[1]]
    m = np.clip((r + 5 - np.hypot(x - mitte[0], y - mitte[1])) / 6, 0, 1)[..., None]
    q = np.roll(a, (-versatz[1], -versatz[0]), axis=(0, 1))
    return Image.fromarray(np.clip(a * (1 - m) + q * m, 0, 255).astype(np.uint8))


def weg(im, *polygone):
    """Unleserliche KI-Schrift mit der Umgebung übermalen; Ecken in Bildpunkten des Rohbilds."""
    import cv2
    a = np.asarray(im)
    m = np.zeros(a.shape[:2], np.uint8)
    for q in polygone:
        cv2.fillPoly(m, [np.round(np.array(q)).astype(np.int32)], 255)
    b = cv2.inpaint(a[..., ::-1].copy(), cv2.dilate(m, np.ones((3, 3), np.uint8)), 6, cv2.INPAINT_TELEA)[..., ::-1].astype(np.float32)
    k = cv2.GaussianBlur((m > 0).astype(np.float32), (0, 0), 1.0)[..., None]
    b += np.random.default_rng(7).normal(0, 2.4, a.shape[:2] + (1,)) * k
    return Image.fromarray(np.clip(a * (1 - k) + b * k, 0, 255).astype(np.uint8))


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
