"""Lebendiger Handybildschirm fürs 3D-Bild „handy“: Der Akku läuft leer, Fehlermeldungen springen auf.
Gezeichnet wird wie die Vorlage raum/tafeln.py telefon(), dann perspektivisch auf den Bildschirm im Modell gelegt."""
import functools
import math
import os

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
B, H = 900, 1900
ANTON = os.path.join(HERE, "assets/fonts/Anton-Regular.ttf")
SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans%s.ttf"
SCHIRM = (.735, 1.575, .0865, .02, -.14)                             # Breite, Höhe, Lage im Modell (raum/szenen3d.py handy)


@functools.lru_cache(None)
def F(gr, fett=False, anton=False):
    return ImageFont.truetype(ANTON if anton else SANS % ("-Bold" if fett else ""), gr)


def _mitte(d, t, y, f, hell):
    d.text((B / 2, y), t, fill=hell, font=f, anchor="mm")


@functools.lru_cache(4)
def _grund():
    y, x = np.mgrid[0:H, 0:B]
    q = 9 + 34 * np.exp(-(((x - 640) / 420) ** 2 + ((y - 1500) / 620) ** 2)) + 16 * np.exp(-(((x - 160) / 300) ** 2 + ((y - 300) / 420) ** 2))
    return q.astype(np.uint8)


@functools.lru_cache(160)
def bild(n, netz, m1, m2, blink):
    """n = Akku in Prozent; netz = Balken 0…4 (0: „Kein Netz“); m1, m2 = Meldungen eingefahren 0…1; blink = Akku gerade dunkel."""
    im = Image.fromarray(_grund().copy())
    d = ImageDraw.Draw(im)
    if netz:
        for k in range(4):
            d.rectangle((60 + 24 * k, 78 - 12 * (k + 1), 76 + 24 * k, 80), fill=235 if k < netz else 70)
    else:
        d.text((58, 62), "Kein Netz", fill=235, font=F(44, True), anchor="lm")
    d.text((B - 190, 62), f"{n} %", fill=235, font=F(44, True), anchor="rm")
    d.rounded_rectangle((B - 172, 42, B - 82, 84), 10, outline=235, width=5)
    d.rectangle((B - 78, 54, B - 70, 72), fill=235)
    d.rectangle((B - 163, 51, B - 163 + int(72 * n / 100), 75), fill=235)
    _mitte(d, "06:41", 380, F(270, anton=True), 250)
    _mitte(d, "Sonntag, 4. Januar", 575, F(52), 215)
    x0, y0, x1, y1 = 190, 800, 700, 1050
    d.rounded_rectangle((x0, y0, x1, y1), 44, outline=250, width=16)
    d.rounded_rectangle((x1 + 8, y0 + 78, x1 + 38, y1 - 78), 12, fill=250)
    if not blink:
        d.rounded_rectangle((x0 + 30, y0 + 30, x0 + 30 + int(450 * n / 100), y1 - 30), 20, fill=255)
    _mitte(d, f"{n} %", 1180, F(190, anton=True), 255)
    if n <= 20:
        _mitte(d, "Akku schwach", 1320, F(54, True), 225)
    for j, (a, t, u) in enumerate((("Nachricht nicht gesendet", "Seid ihr okay?", m1), ("Kein Internet", "Verbindung verloren", m2))):
        if u <= 0:
            continue
        q = 1 + 2.7 * (u - 1) ** 3 + 1.7 * (u - 1) ** 2                      # kurz überschießen
        yy = int(1430 + 178 * j + 260 * (1 - q))
        d.rounded_rectangle((60, yy, B - 60, yy + 156), 34, fill=66 + int(120 * max(0, 1 - u) + 60 * max(0, .5 - abs(u - .8))))
        d.ellipse((92, yy + 38, 172, yy + 118), fill=200)
        d.text((132, yy + 78), "!" if j == 0 else "×", fill=30, font=F(56, True), anchor="mm")
        d.text((206, yy + 52), a, fill=245, font=F(40, True), anchor="lm")
        d.text((206, yy + 108), t, fill=190, font=F(38), anchor="lm")
    return np.asarray(im)


_FEST = {}


def aufsetzen(g, ecken, t, h):
    """Bildschirm im Bild g (Helligkeit, beliebige Größe) ersetzen. ecken = vier Bildpunkte (oben links, rechts, unten rechts, links)
    im Raster von g; h = dict(akku=(t0, dauer) oder None, meldungen=(t1, t2) oder None, netz_weg=Zeit oder None)."""
    if "M" not in _FEST:
        q = np.float32([[0, 0], [B, 0], [B, H], [0, H]])
        M = cv2.getPerspectiveTransform(q, np.float32(ecken))
        m = np.zeros((H, B), np.uint8)
        cv2.rectangle(m, (0, 0), (B, H), 255, -1)
        r = int(.095 / SCHIRM[0] * B)
        rund = Image.new("L", (B, H), 0)
        ImageDraw.Draw(rund).rounded_rectangle((3, 3, B - 4, H - 4), r, fill=255)
        maske = cv2.warpPerspective(np.asarray(rund).astype(np.float32) / 255, M, (g.shape[1], g.shape[0]), flags=cv2.INTER_AREA)
        soll = cv2.warpPerspective(bild(20, 0, 1.0, 1.0, False).astype(np.float32), M, (g.shape[1], g.shape[0]), flags=cv2.INTER_LINEAR)
        k = maske > .98                                             # Kennlinie Vorlage -> Bild aus dem 3D-Modell ablesen
        st = np.array([9, 30, 66, 200, 245, 255], np.float32)
        we = [np.median(g[k & (np.abs(soll - v) < (6 if v < 100 else 9))]) for v in st]
        we = np.maximum.accumulate(np.nan_to_num(np.array(we, np.float32), nan=0.0))
        _FEST.update(M=M, maske=maske, st=st, we=we)
    akku, blink = 20, False
    if h.get("akku"):
        a, dauer = h["akku"]
        u = min(1.0, max(0.0, (t - a) / dauer))
        u = u * u * (3 - 2 * u)
        akku = int(round(100 - 80 * u))
        blink = u >= 1 and ((t - a - dauer) * 3.1) % 1 > .62
    m = (1.0, 1.0)
    if h.get("meldungen"):
        m = tuple(round(min(1.0, max(0.0, (t - z) / .24)), 2) for z in h["meldungen"])
    elif h.get("akku"):
        m = (0.0, 0.0)
    netz = 0
    if h.get("netz_weg") is not None:
        netz = max(0, 4 - int(max(0.0, t - h["netz_weg"]) / .07)) if t < h["netz_weg"] + .28 else 0
    q = bild(akku, netz, *m, blink).astype(np.float32)
    q = np.interp(q, _FEST["st"], _FEST["we"]).astype(np.float32)
    neu = cv2.warpPerspective(q, _FEST["M"], (g.shape[1], g.shape[0]), flags=cv2.INTER_AREA)
    if min(ecken[1][0] - ecken[0][0], 1e9) < B * .75:                 # verkleinert: vorher weich zeichnen, sonst flimmert die Schrift
        neu = cv2.warpPerspective(cv2.GaussianBlur(q, (0, 0), .45 * B / max(60, ecken[1][0] - ecken[0][0])), _FEST["M"], (g.shape[1], g.shape[0]), flags=cv2.INTER_LINEAR)
    return g * (1 - _FEST["maske"]) + neu * _FEST["maske"]


def ecken_im_modell():
    """Vier Ecken des Bildschirms in Modellkoordinaten."""
    b, h, z, hoch, w = SCHIRM
    c, s = math.cos(w), math.sin(w)
    return [(x * c - y * s, x * s + y * c, z + hoch) for x, y in ((-b / 2, h / 2), (b / 2, h / 2), (b / 2, -h / 2), (-b / 2, -h / 2))]
