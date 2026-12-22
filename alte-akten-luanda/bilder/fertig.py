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
NAMEN = {"loch": "loch_ki"}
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


def glied(im, mitte, b, h, dicke):
    """Kettenglied zwischen den beiden Handschellen (das Modell hat die Kette vergessen)."""
    ss, w = 8, (b + 24, h + 24)
    gx, gy = np.meshgrid((np.arange(w[0] * ss) + .5) / ss - w[0] / 2, (np.arange(w[1] * ss) + .5) / ss - w[1] / 2)
    d = np.hypot(np.maximum(np.abs(gx) - (b - h) / 2, 0), gy) - (h - dicke) / 2          # Abstand zur Mittellinie des Ovals
    m = np.clip((dicke / 2 - np.abs(d)) * 2, 0, 1)
    licht = np.clip(.42 - .9 * (gy / h) + .75 * np.exp(-((np.abs(d) - .4) / (dicke * .16)) ** 2) * (gy < 0) - .35 * np.abs(d) / dicke, .06, 1)
    klein = lambda q: np.asarray(Image.fromarray((q * 255).astype(np.uint8)).resize(w, Image.LANCZOS)).astype(np.float32) / 255
    m, licht = klein(m), klein(licht)
    x, y = mitte[0] - w[0] // 2, mitte[1] - w[1] // 2
    a = np.asarray(im).astype(np.float32)
    sch = np.asarray(Image.fromarray((m * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(3))).astype(np.float32) / 255
    a[y + 5:y + 5 + w[1], x + 1:x + 1 + w[0]] *= 1 - .75 * sch[..., None]                  # Schatten auf dem Tisch
    q = a[y:y + w[1], x:x + w[0]]
    farbe = licht[..., None] * np.array([196, 206, 218], np.float32) + np.random.default_rng(3).normal(0, 3, (*licht.shape, 1))
    q[:] = q * (1 - m[..., None]) + farbe * m[..., None]
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))


RETUSCHE = {
    "handschellen": lambda im: glied(glied(im, (334, 837), 44, 23, 7), (370, 838), 44, 23, 7),
    "menge": lambda im: flaeche(im, (207, 308, 544, 350), (520, 310, 540, 326), "BANK", 31),
    "kombi": lambda im: klon(im, (425, 809), 28, (-58, -1)),
}


def main():
    roh, modell = sys.argv[1], sys.argv[2]
    ziel = os.path.join(HERE, "fertig")
    os.makedirs(ziel, exist_ok=True)
    from transformers import AutoImageProcessor, AutoModelForDepthEstimation
    torch.set_num_threads(int(os.environ.get("THREADS", 2)))
    P = M = None
    alle = {}
    for p in sorted(glob.glob(os.path.join(roh, "*.png")), key=os.path.getmtime):
        n, s = os.path.basename(p)[:-4].rsplit("_", 1)
        if n not in WAHL or WAHL[n] == int(s):
            alle[n] = p
    for n, p in alle.items():
        z = os.path.join(ziel, NAMEN.get(n, n))
        if os.path.exists(z + "_t.png") and os.path.getmtime(z + "_t.png") > os.path.getmtime(p):
            continue
        im = Image.open(p).convert("RGB")
        im = RETUSCHE.get(n, lambda q: q)(im)
        w, h = im.size
        b = min(w, h * 9 / 16)
        im = im.crop((int((w - b) / 2), 0, int((w + b) / 2), h))
        if P is None:
            P = AutoImageProcessor.from_pretrained(modell)
            M = AutoModelForDepthEstimation.from_pretrained(modell).eval()
        x = P(images=im, return_tensors="pt", size={"height": 924, "width": 518}, keep_aspect_ratio=False)
        with torch.inference_mode():
            d = M(**x).predicted_depth[0].float().numpy()
        a, c = np.percentile(d, 1), np.percentile(d, 99)
        d = np.clip((d - a) / max(c - a, 1e-6), 0, 1)
        Image.fromarray((d * 255).astype(np.uint8)).resize((540, 960), Image.BICUBIC).save(z + "_t.png")
        im.save(z + ".jpg", quality=91)
        print(os.path.basename(z), im.size, flush=True)


if __name__ == "__main__":
    main()
