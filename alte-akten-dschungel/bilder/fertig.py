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


def vier_motoren(im):
    """Die Unglücksmaschine hatte vier Propeller, das Bild nur zwei: beide Triebwerke weiter außen verkleinert wiederholen."""
    a = np.asarray(im, np.float32).copy()
    for x, neu in ((344, 283), (477, 541)):
        s = a[572:624, x - 24:x + 24].copy()
        m = np.zeros(s.shape[:2], np.float32)
        cv2.ellipse(m, (24, 30), (14, 18), 0, 0, 360, 1.0, -1, cv2.LINE_AA)
        g = .88
        s, m = (cv2.resize(q_, None, fx=g, fy=g, interpolation=cv2.INTER_AREA) for q_ in (s, cv2.GaussianBlur(m, (0, 0), 1.6)))
        _setze(a, s, m[..., None], neu - s.shape[1] // 2, 572 + 2)
    return Image.fromarray(a.clip(0, 255).astype(np.uint8))


def blond(im):
    """Das Mädchen hat in allen anderen Bildern lange blonde Haare."""
    a = np.asarray(im, np.float32).copy()
    m = _maske(a.shape, [(352, 835), (366, 842), (374, 862), (378, 885), (378, 900), (368, 908), (350, 909), (334, 906), (324, 896), (330, 870), (335, 850), (343, 838)], 1.6)
    g = a.mean(2, keepdims=True)
    hell = 38 + 150 * (np.clip(g, 0, 90) / 90) ** .55
    r = np.random.default_rng(4)                                                          # Strähnen: fallen vom Scheitel nach außen
    y, x = np.mgrid[0:a.shape[0], 0:a.shape[1]].astype(np.float32)
    faecher = (x - 353) / np.clip(1 + (y - 838) * .012, 1, 2) * 3.2 + 2.0 * np.sin(y * .11 + x * .05)
    n = np.interp(faecher, np.arange(-120, 121), r.normal(0, 1, 241))[..., None]
    hell = hell * np.clip(1.02 + .30 * n - .25 * np.clip((y[..., None] - 838) / 70, 0, 1), .35, 1.7)
    a = a * (1 - m) + hell * np.array([1.0, .84, .60], np.float32) * m
    return Image.fromarray(a.clip(0, 255).astype(np.uint8))


def blatt_davor(im):
    """Beine und Hose des Liegenden verschwinden: Schatten, davor das große Blatt von rechts, gespiegelt."""
    a = np.asarray(im, np.float32).copy()
    ecken = np.array([(625, 995), (635, 1025), (682, 1045), (685, 1080), (655, 1095), (660, 1130), (625, 1170), (615, 1215), (575, 1248), (452, 1248), (452, 1180), (430, 1160), (440, 1105), (465, 1070),
                      (500, 1040), (545, 1025), (585, 1040), (590, 1015)])
    s, m = a[985:1248, 420:695].copy(), _maske(a.shape, ecken, 1.5)[985:1248, 420:695]
    a *= 1 - .93 * _maske(a.shape, [(322, 1035), (380, 1035), (425, 1100), (470, 1248), (225, 1248), (285, 1100)], 9)
    g = 1.16
    s, m = (cv2.resize(cv2.flip(q_, 1), None, fx=g, fy=g, interpolation=cv2.INTER_LINEAR) for q_ in (s, m))
    _setze(a, s * .92, m[..., None], 205, 985)
    return Image.fromarray(a.clip(0, 255).astype(np.uint8))


RETUSCHE = dict(gewitter=vier_motoren, urwald=blond, aufwachen=blatt_davor)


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
