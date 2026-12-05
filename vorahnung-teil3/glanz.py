"""Lichtschein im Schnitt: Zug-Spitzenlichter, rote Blinklichter am Andreaskreuz, Lampen auf den Schrankenbäumen,
Teil 3: Lichtbögen, Funken und Blitze am Fahrdraht.

render_shot.py schreibt je Einstellung glanz_<id>.json (Bildnummer -> [[x, y, r, stärke, art], ...]; x, y, r relativ zur
Bildbreite bzw. -höhe, y von oben). Hier wird der Schein additiv auf das fertige Bild gelegt (numpy, float 0..255).
"""
import glob
import json
import math
import os

import numpy as np

ARTEN = {   # Kern, Hof, Strahl (Farben 0..255), Anteile
    "zug": dict(kern=(255, 252, 238), hof=(255, 226, 170), strahl=(255, 240, 210), k=1.0, h=0.55, s=0.55),
    "rot": dict(kern=(255, 214, 200), hof=(255, 36, 24), strahl=(255, 90, 70), k=0.75, h=0.85, s=0.25),
    "lampe": dict(kern=(255, 200, 190), hof=(255, 40, 28), strahl=(255, 80, 60), k=0.6, h=0.7, s=0.0),
    # Teil 3: Lichtbogen (blauweiß), glühende Funken (orange), Blitz beim Riss und Aufschlag (sehr hell, groß)
    "bogen": dict(kern=(236, 246, 255), hof=(105, 155, 255), strahl=(190, 220, 255), k=1.0, h=0.9, s=0.35),
    "funke": dict(kern=(255, 246, 215), hof=(255, 145, 40), strahl=(255, 200, 120), k=0.9, h=0.75, s=0.0),
    "blitz": dict(kern=(255, 255, 255), hof=(185, 212, 255), strahl=(232, 242, 255), k=1.0, h=1.0, s=0.6),
    "funkchen": dict(kern=(255, 242, 205), hof=(255, 150, 50), strahl=(255, 200, 120), k=0.85, h=0.6, s=0.0),
}
_KERNEL = {}


def _kernel(r, art):
    """Leuchtbild (h, w, 3) für Radius r (Pixel), auf 2 Pixel gerundet und zwischengespeichert."""
    r = max(2, int(round(r / 2.0)) * 2)
    key = (r, art)
    if key in _KERNEL:
        return _KERNEL[key]
    a = ARTEN[art]
    hw = int(r * (3.6 if a["s"] > 0 else 2.6))     # halbe Breite (Strahl reicht weiter)
    hh = int(r * 2.6)
    y, x = np.mgrid[-hh:hh + 1, -hw:hw + 1].astype(np.float32)
    d = np.sqrt(x * x + y * y) / r
    kern = np.exp(-(d / 0.2) ** 2)
    hof = np.exp(-(d / 0.62) ** 1.4) * (d < 2.6)
    out = kern[..., None] * np.array(a["kern"], np.float32) * a["k"]
    out += hof[..., None] * np.array(a["hof"], np.float32) * a["h"]
    if a["s"] > 0:   # waagrechter Strahl und schwaches Kreuz
        st = np.exp(-(y / (0.045 * r)) ** 2) * np.exp(-np.abs(x) / (1.25 * r))
        st += 0.45 * np.exp(-(x / (0.04 * r)) ** 2) * np.exp(-np.abs(y) / (0.75 * r))
        out += st[..., None] * np.array(a["strahl"], np.float32) * a["s"]
    _KERNEL[key] = out
    if len(_KERNEL) > 400:
        _KERNEL.clear()
    return out


def anwenden(arr, items):
    """arr: float32 (H, W, 3) 0..255, wird verändert. items: [[x, y, r, stärke, art], ...] relativ."""
    H, W = arr.shape[:2]
    for x, y, r, s, art in items:
        if s <= 0.01:
            continue
        rp = r * W
        if rp < 1.0:
            continue
        k = _kernel(rp, art)
        kh, kw = k.shape[0] // 2, k.shape[1] // 2
        cx, cy = int(round(x * W)), int(round(y * H))
        x0, x1, y0, y1 = cx - kw, cx + kw + 1, cy - kh, cy + kh + 1
        ax0, ay0, ax1, ay1 = max(0, x0), max(0, y0), min(W, x1), min(H, y1)
        if ax0 >= ax1 or ay0 >= ay1:
            continue
        arr[ay0:ay1, ax0:ax1] += k[ay0 - y0:ay1 - y0, ax0 - x0:ax1 - x0] * s
    np.clip(arr, 0, 255, out=arr)
    return arr


def laden(fdir):
    """Alle glanz_*.json eines Bildordners zusammenführen: {bildnummer: [...]}."""
    out = {}
    for p in sorted(glob.glob(os.path.join(fdir, "glanz_*.json"))):
        for f, items in json.load(open(p)).items():
            out.setdefault(int(f), []).extend(items)
    return out


def radius(art, d, lens):
    """Scheinradius relativ zur Bildbreite: wächst, wenn die Lampe näher kommt; Teleobjektiv vergrößert etwas."""
    basis = {"zug": 0.105, "rot": 0.05, "lampe": 0.022, "bogen": 0.07, "funke": 0.035, "blitz": 0.2,
             "funkchen": 0.006}[art]
    unten = 0.5 if art == "zug" else 0.32          # ferner Zug: Lichter bleiben als heller Stern sichtbar
    return basis * min(3.2, max(unten, (18.0 / max(d, 0.5)) ** 0.55)) * (lens / 24.0) ** 0.35


def staerke(d):
    return min(1.0, max(0.35, math.sqrt(70.0 / max(d, 1.0))))
