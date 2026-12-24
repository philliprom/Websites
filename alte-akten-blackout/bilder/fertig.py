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


def spiegelung(im, glas, gesicht, r, richtung=(.36, -.93), breite=64):
    """Erfundenes Gesicht im Bilderrahmen verdecken: weich zeichnen und eine Lichtspiegelung im Glas darüberlegen.
    Bei einem echten Fall soll niemand glauben, das sei der verschwundene Mann."""
    import cv2
    a = np.asarray(im).astype(np.float32)
    h, w = a.shape[:2]
    y, x = np.mgrid[0:h, 0:w].astype(np.float32)
    g = np.zeros((h, w), np.uint8)
    cv2.fillPoly(g, [np.array(glas, np.int32)], 255)
    g = cv2.GaussianBlur(cv2.erode(g, np.ones((5, 5), np.uint8)).astype(np.float32) / 255, (0, 0), 1.6)
    k = np.clip(1.35 - np.hypot((x - gesicht[0]) / r[0], (y - gesicht[1]) / r[1]), 0, .35) / .35 * g
    a = a * (1 - k[..., None]) + cv2.GaussianBlur(a, (0, 0), 17) * k[..., None]
    d = np.array(richtung) / np.hypot(*richtung)
    quer = (x - gesicht[0]) * -d[1] + (y - gesicht[1]) * d[0]
    laengs = (x - gesicht[0]) * d[0] + (y - gesicht[1]) * d[1]
    band = np.clip((breite - np.abs(quer)) / 16 + .5, 0, 1) + .55 * np.clip((9 - np.abs(quer - breite - 34)) / 6 + .5, 0, 1)
    band *= (.62 + .38 * np.clip((laengs + 60) / 200, 0, 1)) * np.clip((laengs + 330) / 160, 0, 1) * g
    licht = np.array([214, 206, 196], np.float32)
    a += (licht - a) * (band * .86)[..., None]
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))


def grau(im):
    """Helligkeit wie in video.py: die Videos sind einfarbig, deshalb reicht sie zum Zusammensetzen."""
    return np.asarray(im).astype(np.float32) @ np.array([.32, .52, .16], np.float32)


def jet_dahinter(im, tiefe):
    """Zwei Männer: Das KI-Modell malte ein anderes Flugzeug (Triebwerke an den Flügeln). Himmel, Maschine und Horizont kommen deshalb
    aus dem 3D-Modell (raum/szenen3d.py maenner_jet, gleiche Augenhöhe und gleicher Horizont), Männer, Boden und Schatten bleiben."""
    import cv2
    w, h = im.size
    g = grau(im)
    m3 = grau(Image.open(os.path.join(HERE, "..", "raum", "bild", "maenner_jet.png")).convert("RGB").resize((w, h), Image.LANCZOS))
    D = cv2.resize(tiefe.astype(np.float32), (w, h), interpolation=cv2.INTER_CUBIC)
    s = MAENNER
    y = np.arange(h)[:, None] / h
    grenze = np.interp(np.arange(h) / h, *s["tiefe"])[:, None]                          # ab dieser Nähe gehört ein Punkt zu den Männern
    M = np.clip((D - grenze) / .05 + .5, 0, 1)
    M *= (np.abs(np.arange(w)[None] / w - .52) < .36)
    M = np.clip(cv2.ximgproc.guidedFilter((g / 255).astype(np.float32), M.astype(np.float32), 9, 4e-4) if hasattr(cv2, "ximgproc") else gefuehrt(g / 255, M, 7, 3e-4), 0, 1)
    M = np.clip((M - .18) / .64, 0, 1)
    band = (int(s["band"][0] * h), int(s["band"][1] * h))
    boden = (M[band[0]:band[1]] < .05)
    f = np.median(g[band[0]:band[1]][boden]) / max(1.0, np.median(m3[band[0]:band[1]][boden]))        # Helligkeit an der Nahtstelle angleichen
    v = np.clip((y - s["band"][0]) / (s["band"][1] - s["band"][0]), 0, 1); v = v * v * (3 - 2 * v)
    m3 = m3 * (1 + (np.clip(f, .4, 2.2) - 1) * np.clip((y - .44) / .06, 0, 1))
    hinten = m3 * (1 - v) + g * v
    aus = hinten * (1 - M) + g * M
    aus += np.random.default_rng(4).normal(0, 2.0, aus.shape) * (1 - v) * (1 - M)
    return Image.fromarray(np.clip(aus, 0, 255).astype(np.uint8)).convert("RGB")


def gefuehrt(I, p, r, eps):
    """Kantenerhaltender Filter (guided filter), nur mit Mittelwertfiltern."""
    import cv2
    I, p = I.astype(np.float32), p.astype(np.float32)
    k = (2 * r + 1, 2 * r + 1); b = lambda q: cv2.blur(q, k)
    mI, mp = b(I), b(p)
    a = (b(I * p) - mI * mp) / (b(I * I) - mI * mI + eps)
    return b(a) * I + b(mp - a * mI)


MAENNER = dict(tiefe=([.0, .60, .70, 1.0], [.42, .42, .55, .9]), band=(.505, .575))
RETUSCHE = {
    "cockpit": lambda im: im.crop((2, 46, 766, 1404)),                                   # rechts am Rand saß eine dritte Person, an Bord waren nur zwei
    "zerlegt": lambda im: weg(im, [(126, 731), (168, 713), (173, 721), (164, 730), (130, 739)], [(544, 731), (581, 720), (587, 731), (551, 744)]),
    "guinea": lambda im: weg(im, [(200, 584), (223, 582), (227, 613), (202, 617)]),       # Zeichen am Leitwerk
    "familie": lambda im: spiegelung(im, [(183, 530), (464, 488), (541, 840), (258, 914)], (338, 612), (74, 98)),
}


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
        if n == "maenner":
            im = jet_dahinter(im, tiefe_von(im, P, M))
        w, h = im.size
        b = min(w, h * 9 / 16)
        im = im.crop((int((w - b) / 2), 0, int((w + b) / 2), h))
        d = tiefe_von(im, P, M)
        Image.fromarray((d * 255).astype(np.uint8)).resize((540, 960), Image.BICUBIC).save(z + "_t.png")
        im.save(z + ".jpg", quality=91)
        print(os.path.basename(z), im.size, flush=True)


if __name__ == "__main__":
    main()
