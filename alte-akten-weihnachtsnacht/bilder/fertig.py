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


def _foto(im):
    """Im Foto ragen die Haare über den Rand, und hinter der Schulter steckt der Briefumschlag: beides weg."""
    a = np.asarray(im, np.float32).copy()
    x0, x1 = 262, 430                                                      # Haare: Zeile für Zeile von links nach rechts überbrücken
    for y in range(262, 301):
        q = np.linspace(0, 1, x1 - x0)[:, None]
        a[y, x0:x1] = a[y, x0 - 9:x0].mean(0) * (1 - q) + a[y, x1:x1 + 9].mean(0) * q + np.random.default_rng(y).normal(0, 1.6, (x1 - x0, 1))
    f = [(488, 404), (605, 404), (605, 719), (540, 687), (474, 657), (434, 628), (446, 588), (466, 548), (477, 500), (487, 455)]
    m = np.zeros(a.shape[:2], np.uint8)
    cv2.fillPoly(m, [np.int32(f)], 255)
    links = cv2.resize(a[336:640, 97:196][:, ::-1], (170, 320), interpolation=cv2.INTER_CUBIC)      # Hintergrund der linken Seite, gespiegelt
    F = a.copy()
    hoch = a[394:403, 510:600].mean() / max(links[2:12, 73:163].mean(), 1)
    F[402:722, 437:607] = links * (1 + (hoch - 1) * np.exp(-np.arange(320) / 70.0))[:, None, None]
    kern = cv2.erode(m, np.ones((17, 17), np.uint8))                        # am Kopf nur abdunkeln, damit die Haarkante bleibt
    r, k = (cv2.GaussianBlur(q.astype(np.float32) / 255, (0, 0), g)[..., None] for q, g in ((m, 1.2), (kern, 3.0)))
    a = a * (1 - r) + np.minimum(a, F) * r
    a = a * (1 - k) + F * k
    return Image.fromarray(a.clip(0, 255).astype(np.uint8))


def _zug(im):
    """Nach dem Brand leuchtet keine Lichterkette mehr, und der Teddy dahinter ist nur noch ein Schatten; die Lok bleibt im Licht."""
    a = np.asarray(im, np.float32).copy()
    oben = _maske(a.shape, [(0, 0), (704, 0), (704, 610), (0, 610)], 14)
    glatt = cv2.medianBlur(cv2.medianBlur(a.clip(0, 255).astype(np.uint8), 31), 31).astype(np.float32)
    licht = cv2.GaussianBlur((a.max(2) - glatt.max(2) > 34).astype(np.float32), (0, 0), 5)[..., None].clip(0, .25) * 4      # nur die Lämpchen, der Balken bleibt scharf
    a = a * (1 - oben * licht) + glatt * oben * licht
    lok = _maske(a.shape, [(246, 1000), (246, 836), (258, 812), (276, 792), (298, 796), (308, 756), (362, 756), (354, 800), (372, 806), (428, 782), (436, 768), (520, 760), (534, 784), (540, 1000)], 3.5)
    y = np.arange(a.shape[0], dtype=np.float32)[:, None, None]
    fern = .17 + .83 * np.clip((y - 742) / 100, 0, 1) ** 1.4
    return Image.fromarray((a * np.maximum(fern, lok)).clip(0, 255).astype(np.uint8))


def _kasten(im):
    """Licht fällt in den Briefkasten: das Foto hebt sich vom Dunkel ab, der Schattenriss bleibt schwarz."""
    a = np.asarray(im, np.float32).copy()
    ecken = np.float32([(254, 557), (445, 543), (477, 800), (286, 827)])
    m, hof = _maske(a.shape, ecken, 1.2), _maske(a.shape, ecken, 42)
    y = np.linspace(1.0, .72, a.shape[0])[:, None, None] ** 1.0
    hell = np.clip(a * 2.35 * y - 14, 0, 236)
    a = a * (1 - m) + hell * m + hof * (1 - m) * 26 * (a / 255 + .18)
    return Image.fromarray(a.clip(0, 255).astype(np.uint8))


def _ohne_rohr(im):
    """Das Auspuffrohr neben dem Führerhaus sah unter der großen 7 wie eine kleine 1 aus: Himmel darüber."""
    a = np.asarray(im, np.float32).copy(); F = a.copy(); x0, x1 = 249, 281
    q = np.linspace(0, 1, x1 - x0)[:, None]
    for y in range(374, 466):
        z = slice(max(0, y - 2), y + 3)
        F[y, x0:x1] = a[z, x0 - 5:x0].mean((0, 1)) * (1 - q) + a[min(y, 450), x1:x1 + 5].mean(0) * q + np.random.default_rng(y).normal(0, 1.5, (x1 - x0, 1))
    m = _maske(a.shape, [(250, 379), (280, 379), (280, 453), (270, 455), (257, 458), (250, 461)], 1.0)
    return Image.fromarray((a * (1 - m) + F * m).clip(0, 255).astype(np.uint8))


RETUSCHE = {"foto": _foto, "zug": _zug, "briefkasten": _kasten, "anfahrt": _ohne_rohr}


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
