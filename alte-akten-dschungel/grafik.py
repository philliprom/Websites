"""Schrift und Grafik für ALTE AKTEN · Fall 06: Schlagzeilen, Balken, Stempel, Zahlen, Höhenmesser, Sitzplan mit 92 Plätzen, Klapptafel,
Flugstrecke, Strichliste, Fadenkreuz, Untertitel. Alles liegt im sicheren Bereich (y 288–1248); rechts von x 905 beginnen ab y 720 TikToks Knöpfe."""
import functools
import math
import os

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
BW, BH = 1080, 1920
LINKS, RECHTS, RECHTS_OBEN, MITTE = 56, 905, 1024, 480
SCHWARZ, CREME, ROT, HELLROT = (12, 2, 3), (250, 238, 226), (200, 18, 26), (255, 74, 62)
SLAM = 0.12
_PFAD = {"anton": os.path.join(HERE, "assets/fonts/Anton-Regular.ttf"), "schreib": os.path.join(HERE, "assets/fonts/SpecialElite-Regular.ttf"),
         "mono": "/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf"}


@functools.lru_cache(None)
def F(name, gr):
    return ImageFont.truetype(_PFAD[name], int(gr))


def clip01(x):
    return min(1.0, max(0.0, x))


def ease_out(x):
    return 1 - (1 - clip01(x)) ** 3


def ease_io(x):
    x = clip01(x)
    return x * x * (3 - 2 * x)


def ease_back(x):
    x = clip01(x)
    return 1 + 3.2 * (x - 1) ** 3 + 2.2 * (x - 1) ** 2


def passend(name, gr, text, breite):
    while gr > 20 and F(name, gr).getlength(text) > breite:
        gr -= 2
    return gr


# ---------------------------------------------------------------- Zeichenfläche
_VOR = {}


def _vor(im):
    k = id(im)
    if k not in _VOR:
        a = np.asarray(im, dtype=np.float32) / 255.0
        a = a.copy()
        a[..., :3] *= a[..., 3:4]
        _VOR[k] = (im, a)
    return _VOR[k][1]


class Lage:
    def __init__(self, p, f):
        self.p, self.f = p, f

    def setze(self, im, x, y, skala=1.0, alpha=1.0, anker="lt"):
        if alpha <= .01 or skala <= .01:
            return
        a = im if isinstance(im, np.ndarray) else _vor(im)
        if abs(skala - 1) > 1e-3:
            a = cv2.resize(a, None, fx=skala, fy=skala, interpolation=cv2.INTER_AREA if skala < 1 else cv2.INTER_LINEAR)
        h, w = a.shape[:2]
        if anker[0] in "m":
            x -= w / 2
        elif anker[0] == "r":
            x -= w
        if anker[1] == "m":
            y -= h / 2
        elif anker[1] == "b":
            y -= h
        x, y = int(round(x)), int(round(y))
        x0, y0, x1, y1 = max(0, x), max(0, y), min(BW, x + w), min(BH, y + h)
        if x1 <= x0 or y1 <= y0:
            return
        t = a[y0 - y:y1 - y, x0 - x:x1 - x]
        r = self.p[y0:y1, x0:x1]
        r *= 1 - t[..., 3:4] * alpha
        r += t[..., :3] * (255.0 * alpha)


def neu(w, h):
    return Image.new("RGBA", (int(w), int(h)), (0, 0, 0, 0))


# ---------------------------------------------------------------- Bausteine
@functools.lru_cache(900)
def text(t, name, gr, farbe=CREME, schatten=1.0, rand=0, abstand=0):
    """Schrift mit weichem Schatten; gibt Bild zurück, dessen Ränder um 24 px größer sind (Anker mm bleibt mittig)."""
    f = F(name, gr)
    b = f.getbbox(t, stroke_width=rand)
    w = (b[2] - b[0]) if not abstand else sum(f.getlength(c) + abstand for c in t)
    h = b[3] - b[1]
    P = 26
    im = neu(w + 2 * P, h + 2 * P)
    d = ImageDraw.Draw(im)

    def schreib(d, fl, r=rand):
        if abstand:
            x = P
            for c in t:
                d.text((x, P - b[1]), c, font=f, fill=fl)
                x += f.getlength(c) + abstand
        else:
            d.text((P - b[0], P - b[1]), t, font=f, fill=fl, stroke_width=r, stroke_fill=SCHWARZ + (255,) if r else None)
    if schatten:
        s = neu(im.width, im.height)
        schreib(ImageDraw.Draw(s), (0, 0, 0, 255))
        a = np.asarray(s.filter(ImageFilter.GaussianBlur(max(3, gr * .07))).split()[3], np.float32) * 1.7 * schatten
        s = Image.merge("RGBA", (Image.new("L", im.size, 6), Image.new("L", im.size, 0), Image.new("L", im.size, 1),
                                 Image.fromarray(np.clip(a, 0, 225).astype(np.uint8))))
        im = Image.alpha_composite(im, s)
        d = ImageDraw.Draw(im)
    schreib(d, farbe + (255,))
    return im


@functools.lru_cache(400)
def kasten(t, gr, grund=SCHWARZ, farbe=CREME, name="anton", deck=242, px=.32, py=.20):
    f = F(name, gr)
    b = f.getbbox(t)
    x, y = int(gr * px), int(gr * py)
    im = Image.new("RGBA", (int(b[2] - b[0] + 2 * x), int(b[3] - b[1] + 2 * y)), grund + (deck,))
    ImageDraw.Draw(im).text((x - b[0], y - b[1]), t, font=f, fill=farbe + (255,))
    return im


@functools.lru_cache(60)
def stempel(t, voll, dreh, gr):
    f = F("anton", gr)
    b = f.getbbox(t)
    tw, th = b[2] - b[0], b[3] - b[1]
    px, py = int(gr * .36), int(gr * .24)
    w, h = tw + 2 * px, th + 2 * py
    im = neu(w + 24, h + 24)
    d = ImageDraw.Draw(im)
    o, k = 12, max(4, gr // 13)
    if voll:
        d.rectangle([o, o, o + w, o + h], fill=ROT + (255,))
        d.rectangle([o + k, o + k, o + w - k, o + h - k], outline=CREME + (255,), width=max(3, k // 2))
        d.text((o + px - b[0], o + py - b[1]), t, font=f, fill=CREME + (255,))
    else:
        c = CREME + (255,)
        d.rectangle([o, o, o + w, o + h], fill=(120, 6, 12, 150), outline=c, width=k)
        d.rectangle([o + 2 * k, o + 2 * k, o + w - 2 * k, o + h - 2 * k], outline=c, width=max(2, k // 3))
        d.text((o + px - b[0], o + py - b[1]), t, font=f, fill=c)
    a = np.asarray(im.split()[3], np.float32)
    r = np.random.default_rng(sum(map(ord, t)))
    n = cv2.GaussianBlur(r.random(a.shape).astype(np.float32), (0, 0), 1.5)
    n = (n - n.min()) / np.ptp(n)
    g = cv2.GaussianBlur(r.random(a.shape).astype(np.float32), (0, 0), 11)
    g = (g - g.min()) / np.ptp(g)
    a = a * np.where(n > .72, .22, 1.0) * (.82 + .18 * g)
    im.putalpha(Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)))
    return im.rotate(dreh, expand=True, resample=Image.BICUBIC)


@functools.lru_cache(40)
def zielkreuz(r):
    ss = 2
    R = r * ss
    g = int(2.6 * R)
    c = g / 2
    fest, ring = neu(g, g), neu(g, g)
    a, b = ImageDraw.Draw(fest), ImageDraw.Draw(ring)
    fc = CREME + (255,)
    a.ellipse([c - .52 * R, c - .52 * R, c + .52 * R, c + .52 * R], outline=fc, width=3 * ss)
    for k in range(4):
        q = k * math.pi / 2
        a.line([(c + .22 * R * math.cos(q), c + .22 * R * math.sin(q)), (c + 1.18 * R * math.cos(q), c + 1.18 * R * math.sin(q))], fill=fc, width=4 * ss)
    a.ellipse([c - 7 * ss, c - 7 * ss, c + 7 * ss, c + 7 * ss], fill=HELLROT + (255,))
    for k in range(4):
        b.arc([c - R, c - R, c + R, c + R], k * 90 + 14, k * 90 + 76, fill=fc, width=7 * ss)
    for k in range(48):
        q = math.radians(k * 7.5)
        l = .15 if k % 12 == 6 else .06
        b.line([(c + 1.05 * R * math.cos(q), c + 1.05 * R * math.sin(q)), (c + (1.05 + l) * R * math.cos(q), c + (1.05 + l) * R * math.sin(q))], fill=fc,
               width=(4 if l > .1 else 2) * ss)
    return fest, ring


def pop(l, im, x, y, tau, anker="mm", alpha=1.0):
    if tau >= 0:
        l.setze(im, x, y, 1 + .22 * (1 - ease_out(tau / .15)), alpha * clip01(tau / .05), anker)


def wisch(l, im, x, y, tau, dauer=.13, rand=True):
    if tau < 0:
        return
    a = _vor(im)
    u = ease_out(tau / dauer)
    w = max(2, int(a.shape[1] * u))
    l.setze(a[:, :w], x, y)
    if rand and u < .97:
        l.p[int(y):int(y) + a.shape[0], int(x) + w - 8:int(x) + w] = CREME


def linie(l, pkt, farbe, breite, alpha=1.0, gluehen=0.0):
    """Linienzug direkt ins Bild, wahlweise mit Leuchtsaum."""
    q = (np.array(pkt, np.float32) * 8).astype(np.int32)
    x0, y0 = np.floor(q.min(0) / 8 - breite - 40).astype(int)
    x1, y1 = np.ceil(q.max(0) / 8 + breite + 40).astype(int)
    x0, y0, x1, y1 = max(0, x0), max(0, y0), min(BW, x1), min(BH, y1)
    if x1 <= x0 or y1 <= y0:
        return
    m = np.zeros((y1 - y0, x1 - x0), np.float32)
    cv2.polylines(m, [q - np.array([x0 * 8, y0 * 8])], False, 1.0, int(breite), cv2.LINE_AA, 3)
    r = l.p[y0:y1, x0:x1]
    if gluehen:
        s = cv2.GaussianBlur(m, (0, 0), breite * 1.8) * gluehen
        r += s[..., None] * np.array(HELLROT, np.float32) * alpha
    r *= 1 - m[..., None] * alpha
    r += m[..., None] * np.array(farbe, np.float32) * alpha


def kreis(l, x, y, r, farbe, alpha=1.0, breite=-1, gluehen=0.0):
    R = int(r + 60 * (gluehen > 0) + 6)
    x0, y0, x1, y1 = max(0, int(x) - R), max(0, int(y) - R), min(BW, int(x) + R), min(BH, int(y) + R)
    if x1 <= x0 or y1 <= y0:
        return
    m = np.zeros((y1 - y0, x1 - x0), np.float32)
    cv2.circle(m, (int((x - x0) * 8), int((y - y0) * 8)), int(r * 8), 1.0, int(breite), cv2.LINE_AA, 3)
    q = l.p[y0:y1, x0:x1]
    if gluehen:
        q += cv2.GaussianBlur(m, (0, 0), 16)[..., None] * np.array(HELLROT, np.float32) * gluehen * alpha
    q *= 1 - m[..., None] * alpha
    q += m[..., None] * np.array(farbe, np.float32) * alpha


# ---------------------------------------------------------------- Bildpunkt -> Bildschirm (für Maß, Ziel, Weg)
def schirm(f, X, Y, Z=None, brenn=0):
    """Punkt im Ausgangsbild (Pixel) nach der Kamerabewegung f. Mit Z (Meter): Fahrt im 3D-Modell eingerechnet, mit denselben
    Grenzen wie in video.aufnahme, damit Feuer und Lichter genau auf ihrem Platz bleiben."""
    if Z is not None and (f.get("px") or f.get("py") or f.get("pz")):
        q = f.get("pz", 0.0) / max(.25, Z)
        q = q / (1 + abs(q) / .42)
        sx, sy = brenn * f.get("px", 0.0) / Z, brenn * f.get("py", 0.0) / Z
        X = BW / 2 + (X - BW / 2 - sx / (1 + abs(sx) / 95.0)) / (1 - q)
        Y = BH / 2 + (Y - BH / 2 - sy / (1 + abs(sy) / 95.0)) / (1 - q)
    cx = min(max(f["x"], .5 / f["z"]), 1 - .5 / f["z"]) * BW
    cy = min(max(f["y"], .5 / f["z"]), 1 - .5 / f["z"]) * BH
    x, y = BW / 2 + (X - cx) * f["z"], BH / 2 + (Y - cy) * f["z"]
    if f.get("dreh"):
        a = -math.radians(f["dreh"])
        c, s = math.cos(a), math.sin(a)
        x, y = BW / 2 + c * (x - BW / 2) - s * (y - BH / 2), BH / 2 + s * (x - BW / 2) + c * (y - BH / 2)
    return x, y


def tausend(n):
    return f"{int(round(n)):,}".replace(",", ".")


# ---------------------------------------------------------------- die einzelnen Einblendungen; Rückgabe (dx, dy, blitz) oder None
def _gross(l, o, t, tau, s, P):
    y = o.get("y", 470)
    for k, z in enumerate(o["text"] if isinstance(o["text"], (list, tuple)) else [o["text"]]):
        gr = passend("anton", o.get("gr", 150), z, o.get("breite", 930))
        im = text(z, "anton", gr, o.get("farbe", CREME), rand=o.get("rand", 0))
        pop(l, im, o.get("x", BW / 2), y, tau - k * o.get("nach", .0))
        y += gr * 1.12


def _hook(l, o, t, tau, s, P):
    q = P.kick_puls(t)
    gr = passend("anton", 236, o["text"], 990)
    l.setze(text(o["text"], "anton", gr, CREME, rand=6), BW / 2, o.get("y", 560), 1 + .045 * q + .10 * (1 - ease_out(tau / .22)), 1, "mm")
    if o.get("klein"):
        pop(l, kasten(o["klein"], 40, SCHWARZ, CREME, "mono", 225), BW / 2, o.get("y", 560) + gr * .72, tau - o.get("nach", .15))


def _balken(l, o, t, tau, s, P):
    y = o.get("y", 760)
    for k, z in enumerate(o["text"]):
        von = o["zeiten"][k] if "zeiten" in o else o["t0"] + k * .12
        gr = passend("anton", o.get("gr", 78), z, (RECHTS_OBEN if y < 640 else RECHTS) - LINKS - 50)
        im = kasten(z, gr, *((ROT, CREME) if o.get("rot") == k or o.get("rot") is True else (SCHWARZ, CREME)))
        if o.get("anker") == "m":
            x = MITTE - im.width / 2
        else:
            x = o.get("x", LINKS)
        wisch(l, im, x, y, t - von)
        y += im.height + 12


def _stempel(l, o, t, tau, s, P):
    im = stempel(o["text"], o.get("voll", True), o.get("dreh", -7), o.get("gr", 120))
    x, y = o.get("x", MITTE), o.get("y", 760)
    if tau < SLAM:
        l.setze(im, x, y, 2.4 - 1.4 * (tau / SLAM) ** 2, .92 * clip01(tau / .04), "mm")
        return None
    l.setze(im, x, y, 1 + .02 * P.kick_puls(t), 1, "mm")
    n = tau - SLAM
    if n < .4:
        a = o.get("wucht", 20) * math.exp(-n / .09)
        return a * math.sin(107 * n), .7 * a * math.cos(82 * n), max(0, 1 - n / .07) * .30


def _zahl(l, o, t, tau, s, P):
    u = ease_out(tau / o["dauer"]) if o.get("dauer") else 1
    w = o.get("von", 0) + (o["ziel"] - o.get("von", 0)) * u
    fmt = o.get("fmt", "{}")
    ts = (lambda n: str(int(round(n)))) if o.get("roh") else tausend
    voll = fmt.format(ts(o["ziel"]))
    gr = passend("anton", o.get("gr", 210), voll, o.get("breite", 930))
    x, y = o.get("x", BW / 2), o.get("y", 520)
    l.setze(text(fmt.format(ts(w)), "anton", gr, CREME, rand=5), x, y, 1 + .16 * (1 - ease_out(tau / .16)) + .02 * P.kick_puls(t), clip01(tau / .04), "mm")
    if o.get("label"):
        pop(l, kasten(o["label"], passend("anton", o.get("lgr", 62), o["label"], 820), ROT), x, y + gr * .64 + 26, tau - o.get("nach", .12))


def _uhr(l, o, t, tau, s, P):
    """Digitaluhr im schwarzen Kasten, wahlweise laufend von … bis."""
    a = [int(q) for q in o["zeit"].split(":")]
    m = a[0] * 60 + a[1]
    if "bis" in o:
        b = [int(q) for q in o["bis"].split(":")]
        m += (b[0] * 60 + b[1] - m) * clip01((t - o["t0"] - o.get("ab", 0)) / o["dauer"])
    x, y, gr = o.get("x", MITTE), o.get("y", 470), o.get("gr", 170)
    h, mi = int(m // 60), int(m % 60)
    b = _uhrbild(f"{h:02d}", f"{mi:02d}", (t * 2.63) % 1 < .6 or "bis" in o, gr, o.get("label", ""))
    pop(l, b, x, y, tau)


@functools.lru_cache(600)
def _uhrbild(h, m, punkt, gr, label):
    f = F("mono", gr)
    zb = f.getlength("0")
    b = f.getbbox("0")
    w, hh = int(4 * zb + gr * .36 + gr * .5), int(b[3] - b[1] + gr * .42)
    kopf = int(gr * .30) if label else 0
    im = neu(w, hh + kopf)
    d = ImageDraw.Draw(im)
    d.rectangle([0, 0, w - 1, hh + kopf - 1], fill=SCHWARZ + (240,), outline=ROT + (255,), width=5)
    if label:
        d.rectangle([0, 0, w - 1, kopf + 4], fill=ROT + (255,))
        fl = F("mono", passend("mono", int(gr * .2), label, w - 24))
        d.text((w / 2, kopf / 2 + 3), label, font=fl, fill=CREME + (255,), anchor="mm")
    x, y = gr * .25, kopf + gr * .21 - b[1]
    for k, c in enumerate(h + m):
        d.text((x, y), "8", font=f, fill=(60, 6, 10, 255))
        d.text((x, y), c, font=f, fill=HELLROT + (255,))
        x += zb
        if k == 1:
            if punkt:
                for q in (.36, .68):
                    yy = kopf + (hh) * q
                    d.ellipse([x + gr * .11, yy - gr * .045, x + gr * .20, yy + gr * .045], fill=HELLROT + (255,))
            x += gr * .32
    return im


def _zaehler(l, o, t, tau, s, P):
    """Fächer-Zählwerk mit Fortschrittsbalken: läuft von 0 bis ziel."""
    u = clip01((t - o["t0"] - o.get("ab", 0)) / o["dauer"])
    n = o["ziel"] * u ** o.get("exp", .8)
    x, y, b = o.get("x", LINKS), o.get("y", 960), o.get("breite", 840)
    im = _zaehlerbild(tausend(n), o["label"], round(n / o["ziel"], 3), b)
    l.setze(im, x, y, 1, clip01(tau / .06))


@functools.lru_cache(200)
def _zaehlerbild(n, label, u, b):
    im = Image.new("RGBA", (b, 176), SCHWARZ + (236,))
    d = ImageDraw.Draw(im)
    d.text((26, 14), n, font=F("anton", 92), fill=CREME + (255,))
    d.text((b - 26, 66), label, font=F("mono", 32), fill=HELLROT + (255,), anchor="rm")
    d.rectangle([26, 138, b - 26, 154], fill=(70, 8, 12, 255))
    d.rectangle([26, 138, 26 + (b - 52) * u, 154], fill=HELLROT + (255,))
    return im


def _pin(l, o, t, tau, s, P):
    """Ort auf der Karte: Pulsringe, Punkt, Namensschild."""
    X, Y = schirm(l.f, *P.punkte(s["bild"])[o["ort"]][:2])
    for k in range(3):
        r = ((tau * .9 + k / 3) % 1.0)
        kreis(l, X, Y, 14 + 150 * r, HELLROT, (1 - r) * .9 * clip01(tau / .1), 5)
    kreis(l, X, Y, 17, CREME, 1, -1, 1.4)
    kreis(l, X, Y, 10, HELLROT)
    im = kasten(o["text"], o.get("gr", 118), ROT)
    tx = min(max(X + o.get("dx", 0), LINKS + im.width / 2), RECHTS - im.width / 2)
    ty = Y + o.get("dy", -170)
    linie(l, [(X, Y), (tx, ty)], CREME, 5, clip01(tau / .1))
    pop(l, im, tx, ty, tau - .06)
    if o.get("klein"):
        pop(l, kasten(o["klein"], 36, SCHWARZ, CREME, "mono", 235), tx, ty - im.height / 2 - 36, tau - .20)


def _wellen(l, o, t, tau, s, P):
    """Wellen laufen von einem Ort über die Karte."""
    X, Y = schirm(l.f, *P.punkte(s["bild"])[o["ort"]][:2])
    for k in range(5):
        r = (tau * .62 + k / 5) % 1.0
        kreis(l, X, Y, 30 + 760 * r, HELLROT if k % 2 else CREME, (1 - r) ** 1.4 * clip01(tau / .1), 6, .5)
    kreis(l, X, Y, 17, CREME, 1, -1, 1.4)
    kreis(l, X, Y, 10, HELLROT)


def _zwei(l, o, t, tau, s, P):
    """Zwei Möglichkeiten nebeneinander, jede zu ihrem Wort."""
    for k, (z, z0) in enumerate(zip(o["text"], o["zeiten"])):
        im = kasten(z, o.get("gr", 128), ROT if k else SCHWARZ)
        pop(l, im, 290 + k * 440, o.get("y", 640) + k * 60, t - z0)


def _ziel(l, o, t, tau, s, P):
    fest, ring = zielkreuz(o.get("r", 120))
    if "punkt" in o:                                                        # Punkt aus dem 3D-Modell, mit Tiefe
        x, y = schirm(l.f, *P.punkte(s["bild"])[o["punkt"]][:3], P.BILDER[s["bild"]]["linse"] / 36.0 * BH)
    elif "ort" in o:
        x, y = schirm(l.f, o["ort"][0] * BW, o["ort"][1] * BH)
    else:
        x, y = o["x"], o["y"]
    w = -30 * tau - 60 * (1 - ease_out(tau / .35))
    a = clip01(tau / .08) * (.35 if .28 < tau < .5 and int(tau * 28) % 2 == 0 else 1)
    k = .5 * (1 + .9 * (1 - ease_out(tau / .28)))
    l.setze(fest, x, y, k, a, "mm")
    R = _vor(ring)
    M = cv2.getRotationMatrix2D((R.shape[1] / 2, R.shape[0] / 2), w, 1)
    l.setze(cv2.warpAffine(R, M, (R.shape[1], R.shape[0])), x, y, k, a, "mm")
    if o.get("text") and tau > .22:
        ty = o.get("ty", 210)
        gr = passend("anton", o.get("gr", 66), o["text"], 760)
        im = kasten(o["text"], gr, ROT if o.get("rot", True) else SCHWARZ)
        tx = min(max(x + o.get("tx", 0), LINKS + im.width / 2), RECHTS - im.width / 2)
        linie(l, [(x, y + math.copysign(o.get("r", 120) * .6, ty)), (tx, y + ty)], CREME, 4)
        pop(l, im, tx, y + ty, tau - .22)


def _karte(l, o, t, tau, s, P):
    """Karteikarte; jede Zeile erscheint zu ihrer Zeit, die letzte in Rot."""
    n = sum(t >= z for z in o["zeiten"])
    im = _kartenbild(o["kopf"], tuple(tuple(z) for z in o["zeilen"]), o.get("breite", 800), n)
    u = ease_out(tau / .22)
    l.setze(im, LINKS - 60 * (1 - u), o.get("y", 820), 1, u)
    for k in range(n):                                                          # neue Zeile blitzt kurz auf
        d = t - o["zeiten"][k]
        if d < .25:
            y = int(o.get("y", 820)) + 84 + 124 * k
            r = l.p[y:y + 116, LINKS + 12:LINKS + im.width - 8]
            r += (np.array(HELLROT, np.float32) - r) * .55 * (1 - d / .25)


@functools.lru_cache(40)
def _kartenbild(kopf, zeilen, b, n):
    h = 124
    im = Image.new("RGBA", (b, 92 + h * n), SCHWARZ + (238,))
    d = ImageDraw.Draw(im)
    d.rectangle([0, 0, 10, im.height], fill=ROT + (255,))
    d.text((38, 45), kopf, font=F("mono", passend("mono", 40, kopf, b - 70)), fill=HELLROT + (255,), anchor="lm")
    for k, (a, w) in enumerate(zeilen[:n]):
        y = 84 + h * k + h // 2
        letzt = k == len(zeilen) - 1
        fw = F("anton", 92)
        ww = int(fw.getlength(w))
        if letzt:
            d.rectangle([b - ww - 62, y - 52, b - 18, y + 54], fill=ROT + (255,))
        d.text((38, y), a, font=F("mono", passend("mono", 38, a, b - ww - 120)), fill=CREME + (255,), anchor="lm")
        d.text((b - 40, y), w, font=fw, fill=CREME + (255,), anchor="rm")
        d.line([(38, y - h // 2 + 3), (b - 28, y - h // 2 + 3)], fill=(90, 14, 20, 255), width=2)
    return im


def _haken(l, o, t, tau, s, P):
    y = o.get("y", 640)
    for k, (name, z) in enumerate(zip(o["text"], o["zeiten"])):
        ta = t - z
        if ta < 0:
            continue
        im = kasten(name, o.get("gr", 104), SCHWARZ)
        wisch(l, im, LINKS, y, ta)
        x = LINKS + im.width + 66
        v = ease_out((ta - .1) / .12)
        if v > 0:
            q = 34 * v
            for farbe, dick, *glanz in ((SCHWARZ, 34), (HELLROT, 18, 1, .5)):          # dunkle Kontur: hält sich auch vor hellen Bildern
                linie(l, [(x - q, y + im.height / 2 - q), (x + q, y + im.height / 2 + q)], farbe, dick, *glanz)
                linie(l, [(x + q, y + im.height / 2 - q), (x - q, y + im.height / 2 + q)], farbe, dick, *glanz)
        y += im.height + 18


def _akte(l, o, t, tau, s, P):
    """Aktendeckel-Etikett mit Schreibmaschinenzeilen."""
    b, h = 820, 356
    x, y = MITTE + 20 - b / 2, o.get("y", 520)
    u = ease_out(tau / .16)
    im = _aktenbild(b, h)
    l.setze(im, x, y + 50 * (1 - u), 1, u)
    yy = y + 36
    n = int(tau * 62)
    for k, (z, gr) in enumerate(o["zeilen"]):
        if n <= 0:
            break
        l.setze(text(z[:n], "schreib", gr, (40, 6, 8), 0), x + 24, yy - 26)
        yy += gr * 1.28
        n -= len(z)


@functools.lru_cache(4)
def _aktenbild(b, h):
    r = np.random.default_rng(5)
    g = cv2.GaussianBlur(r.random((h, b)).astype(np.float32), (0, 0), 14)
    g = (g - g.min()) / np.ptp(g)
    a = np.stack([232 + 14 * g, 206 + 16 * g, 188 + 16 * g, np.full((h, b), 252)], -1)
    im = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), "RGBA")
    d = ImageDraw.Draw(im)
    d.rectangle([12, 12, b - 13, h - 13], outline=(150, 20, 24, 255), width=4)
    return im


def _zitat(l, o, t, tau, s, P):
    if not o.get("sinngemaess"):                                      # Anführungszeichen nur bei wörtlichen Zitaten
        pop(l, text("„", "anton", 260, HELLROT), LINKS + 60, o.get("y", 640) - 60, tau)
    y = o.get("y", 640) + 40
    for k, z in enumerate(o["text"]):
        im = kasten(z, passend("anton", o.get("gr", 96), z, 900), SCHWARZ)
        wisch(l, im, LINKS, y, tau - .08 - k * .1)
        y += im.height + 12
    if tau > .35:
        l.setze(kasten(o["wer"], 34, ROT, CREME, "mono"), LINKS, y + 8, 1, clip01((tau - .35) / .1))


def _antwort(l, o, t, tau, s, P):
    """Zwei Antwortfelder untereinander, jedes zu seinem Wort (Kommentarfrage)."""
    for k, (z, z0) in enumerate(zip(o["text"], o["zeiten"])):
        ta = t - z0
        if ta < 0:
            continue
        im = _pille(z, 124, ROT if k else CREME, CREME if k else ROT)
        q = .6 + .4 * ease_back(ta / .28)
        l.setze(im, MITTE, o.get("y", 860) + k * 218, q * (1 + .03 * P.kick_puls(t)), clip01(ta / .06), "mm")
    t1 = o["zeiten"][-1] + .30
    if t > t1:
        l.setze(kasten("SCHREIB ES IN DIE KOMMENTARE", 38, SCHWARZ, CREME, "mono", 235), MITTE, o.get("y", 860) + 382, 1, clip01((t - t1) / .1), "mm")


@functools.lru_cache(8)
def _pille(z, gr, grund, farbe):
    f = F("anton", gr)
    b = f.getbbox(z)
    w, h = max(b[2] - b[0] + gr, int(gr * 2.7)), int(b[3] - b[1] + gr * .64)
    im = neu(w + 12, h + 12)
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([6, 6, 6 + w, 6 + h], h // 2, fill=grund + (255,), outline=SCHWARZ + (255,), width=6)
    d.text((6 + w / 2, 6 + h / 2), z, font=f, fill=farbe + (255,), anchor="mm")
    return im


def _folgen(l, o, t, tau, s, P):
    im = _pille("+ FOLGEN", 104, ROT, CREME)
    q = .6 + .4 * ease_back(tau / .3)
    x, y = 430, o.get("y", 800)
    l.setze(im, x, y, q * (1 + .05 * P.kick_puls(t)), clip01(tau / .07), "mm")
    if tau > .25:                                                      # Pfeil zum Plus am Profilbild rechts
        a = ease_out((tau - .25) / .25)
        x0, y0, x1, y1 = 730, y - 6, 900, y - 6 + 40
        linie(l, [(x0, y0), (x0 + (x1 - x0) * a, y0 + (y1 - y0) * a)], CREME, 16, 1, .5)
        if a > .9:
            linie(l, [(x1 - 46, y1 - 52), (x1, y1), (x1 - 58, y1 + 34)], CREME, 16)


def _hud(l, o, t, tau, s, P):
    """Sucherrahmen wie bei einer Kameraansicht, mit Ort und Tag (keine erfundene Uhrzeit)."""
    a = clip01(tau / .1)
    x0, y0, x1, y1, k = 64, 372, 1016, 1080, 74
    for x, y, sx, sy in ((x0, y0, 1, 1), (x1, y0, -1, 1), (x0, y1, 1, -1), (x1, y1, -1, -1)):
        linie(l, [(x + sx * k, y), (x, y), (x, y + sy * k)], CREME, 6, .9 * a)
    im = kasten(o["text"], 34, SCHWARZ, CREME, "mono", 220)
    l.setze(im, x0 + 26, y0 + 24, 1, a)
    if (t * 1.32) % 1 < .6:
        kreis(l, x1 - 46, y0 + 48, 13, HELLROT, a, -1, .8)


# ---------------------------------------------------------------- Fall 06
def _hoehe(l, o, t, tau, s, P):
    """Höhenmesser: Skala läuft am linken Rand durch, daneben die Zahl."""
    u = clip01((t - o["t0"]) / max(.1, min(o["t1"], 1e6) - o["t0"]))
    h = o["von"] + (o["bis"] - o["von"]) * (u if not o.get("weich") else ease_io(u))
    x, y0, y1, a = LINKS, 396, 1066, clip01(tau / .08)
    r = l.p[y0:y1, x:x + 128]
    r *= 1 - .84 * a
    m, st = (y0 + y1) // 2, 1.15                                      # Pixel je Meter
    for k in range(int((h - 330 / st) // 50), int((h + 330 / st) // 50) + 1):
        z = k * 50
        y = m - (z - h) * st
        if z < 0 or not y0 + 10 < y < y1 - 10:
            continue
        voll = z % 250 == 0
        l.p[int(y) - 2:int(y) + 2, x + (18 if voll else 62):x + 92] = np.array(CREME, np.float32) * (.95 if voll else .55) * a + l.p[int(y) - 2:int(y) + 2, x + (18 if voll else 62):x + 92] * (1 - a)
        if voll and abs(y - m) > 66:
            l.setze(text(tausend(z), "mono", 25, CREME, 0), x + 50, y - 20, 1, a, "mm")
    l.p[y0:y1, x + 96:x + 102] = np.array(HELLROT, np.float32)
    im = _hoehenzahl(tausend(max(0, h)))
    l.setze(im, x + 84, m, 1 + .25 * (1 - ease_out(tau / .15)), a, "lm")


@functools.lru_cache(900)
def _hoehenzahl(z):
    f = F("anton", 96)
    b = int(max(f.getlength("3.000"), f.getlength(z))) + 118
    im = neu(b + 40, 136)
    d = ImageDraw.Draw(im)
    d.polygon([(0, 68), (38, 8), (b + 30, 8), (b + 30, 128), (38, 128)], fill=ROT + (255,))
    d.text((b - 44, 66), z, font=f, fill=CREME + (255,), anchor="rm")
    d.text((b - 26, 84), "M", font=F("anton", 50), fill=CREME + (255,), anchor="lm")
    return im


REIHEN, SIE = 23, (21, 0)                                             # 23 Reihen zu 4 = 92 Plätze; sie: vorletzte Reihe, Fenster


@functools.lru_cache(4)
def _umriss(b, h):
    """Flugzeug von oben: spitze Nase, lange gerade Tragflächen mit vier Motoren, Leitwerk."""
    ss = 2
    im = neu(b * ss, h * ss)
    d = ImageDraw.Draw(im)
    m, rb, v = b * ss / 2, 132 * ss, h * ss
    fl, ra = SCHWARZ + (225,), CREME + (255,)
    for s_ in (-1, 1):
        d.polygon([(m + s_ * rb * .7, v * .36), (m + s_ * b * ss * .495, v * .405), (m + s_ * b * ss * .495, v * .475), (m + s_ * rb * .7, v * .555)], fill=fl, outline=ra, width=3 * ss)
        for x in (.27, .39):
            d.rounded_rectangle([m + s_ * b * ss * x - 13 * ss, v * .315, m + s_ * b * ss * x + 13 * ss, v * .44], 12 * ss, fill=fl, outline=ra, width=3 * ss)
            d.line([(m + s_ * b * ss * x - 40 * ss, v * .315), (m + s_ * b * ss * x + 40 * ss, v * .315)], fill=ra, width=4 * ss)
        d.polygon([(m + s_ * rb * .3, v * .915), (m + s_ * rb * 1.75, v * .945), (m + s_ * rb * 1.75, v * .985), (m + s_ * rb * .3, v * .995)], fill=fl, outline=ra, width=3 * ss)
    r = np.linspace(0, 1, 40)
    seite = [(rb * math.sin(math.pi / 2 * k ** .62), 4 * ss + .13 * v * k) for k in r] + [(rb, v * .86)] + [(rb * (1 - .72 * k ** 1.8), v * (.86 + .135 * k)) for k in r]
    p = [(m + x, y) for x, y in seite] + [(m - x, y) for x, y in reversed(seite)]
    d.polygon(p, fill=SCHWARZ + (246,))
    d.line(p + [p[0]], fill=ra, width=5 * ss, joint="curve")
    return im.resize((b, h), Image.LANCZOS)


@functools.lru_cache(12)
def _platz(art):
    """Ein Sitz von oben mit Mensch: an, aus, sie."""
    ss = 4
    im = neu(46 * ss, 30 * ss)
    d = ImageDraw.Draw(im)
    fa = {"an": CREME, "aus": (92, 14, 18), "sie": HELLROT}[art]
    d.rounded_rectangle([3 * ss, 3 * ss, 43 * ss, 27 * ss], 7 * ss, fill=fa + (255,))
    k = {"an": (120, 12, 18), "aus": (44, 6, 9), "sie": CREME}[art] + (255,)
    d.ellipse([17 * ss, 4 * ss, 29 * ss, 16 * ss], fill=k)
    d.rounded_rectangle([11 * ss, 16 * ss, 35 * ss, 25 * ss], 4 * ss, fill=k)
    return im.resize((46, 30), Image.LANCZOS)


def _sitzplan(l, o, t, tau, s, P):
    """92 Plätze gehen Reihe für Reihe an; ab „weg“ erlöschen 91, nur ihrer bleibt hell."""
    b, h, y0 = 900, 690, o.get("y", 356)
    x0 = BW // 2 - b // 2
    sx, ab, zu = (-92, -48, 48, 92), 78, 22.6
    l.p *= 1 - .52 * clip01(tau / .12)
    l.setze(_umriss(b, h), x0, y0, 1, clip01(tau / .08))
    d = t - o["weg"]
    n = 0
    for r in range(REIHEN):
        for k in range(4):
            x = x0 + b / 2 + sx[k]
            y = y0 + ab + r * zu
            sie = (r, k) == SIE
            an = tau > .06 + .016 * r
            aus = d > .02 + .016 * ((r * 7 + k * 5 + (r * k) % 3) % 23) and not sie
            n += an and not aus
            if an:
                art = "sie" if sie and d > .30 else "aus" if aus else "an"
                l.setze(_platz(art), x, y, .74 if art != "sie" else 1.15 + .12 * math.sin(9 * t), 1, "mm")
    kopf = "AN BORD" if d < 0 else "ÜBERLEBT"
    pop(l, kasten(f"{n if d > 0 or tau < .5 else 92} {kopf}", 74, ROT), BW / 2, y0 + h + 10, tau if d < 0 else 1)
    if d > .30:                                                          # Ring und Pfeil zu ihrem Platz
        x, y = x0 + b / 2 + sx[SIE[1]], y0 + ab + SIE[0] * zu
        q = ease_out((d - .30) / .25)
        kreis(l, x, y, 46 + 60 * (1 - q), CREME, q, 6, .8)
        kreis(l, x, y, 46 + 74 * ((t * 1.2) % 1), HELLROT, 1 - (t * 1.2) % 1, 4)


_ZIFFERN = "ABCDEFGHIKLMNOPRSTUVWZ0123456789"


@functools.lru_cache(900)
def _klappe(c, halb):
    """Ein Feld der Klapptafel; halb: gerade beim Umklappen."""
    im = Image.new("RGBA", (54, 78), (16, 4, 5, 250))
    d = ImageDraw.Draw(im)
    d.rectangle([0, 0, 53, 77], outline=(70, 14, 18, 255), width=2)
    if c.strip():
        d.text((27, 39), c, font=F("anton", 58), fill=(CREME if not halb else (200, 120, 104)) + (255,), anchor="mm")
    d.line([(0, 39), (54, 39)], fill=(4, 1, 1, 255), width=4 if not halb else 12)
    return im


def _tafel(l, o, t, tau, s, P):
    """Anzeigetafel mit Klappbuchstaben: jede Zeile rattert, bis sie stimmt; „rot“ blinkt am Ende."""
    n, re_ = max(len(z) for z in o["text"]), o.get("rechts", RECHTS_OBEN)
    k = min(1.75, (re_ - LINKS) / (n * 58))
    x0, y0 = LINKS, o.get("y", 420)
    h = len(o["text"]) * 92 * k
    l.p[int(y0 - 22):int(y0 + h + 8), x0 - 18:re_ + 18] *= 1 - .86 * clip01(tau / .08)
    for r, z in enumerate(o["text"]):
        ab = o["zeiten"][r] if "zeiten" in o else o["t0"] + .07 * r
        for j, c in enumerate(z.ljust(n)):
            fertig = ab + .10 + .024 * j
            if t < fertig:
                q = int(t * 26) + 7 * j + 13 * r
                im = _klappe(_ZIFFERN[q % len(_ZIFFERN)] if t > ab - .05 or r else " ", True)
            else:
                im = _klappe(c, t < fertig + .04)
            l.setze(im, x0 + j * 58 * k, y0 + r * 92 * k, k, clip01(tau / .06))
        if o.get("kreuz") == r and t > o["bei"]:
            u = ease_out((t - o["bei"]) / .14)
            y = y0 + (r * 92 + 39) * k
            for fa, d_ in ((SCHWARZ, 26), (HELLROT, 15)):
                linie(l, [(x0 - 10, y + 10), (x0 - 10 + (re_ - x0 + 20) * u, y - 10)], fa, d_)


def _striche(l, o, t, tau, s, P):
    """Strichliste der Tage: jeder Strich wird in den Stamm geritzt, jeder fünfte quer."""
    y0 = o.get("y", 470)
    v = np.minimum(1, np.minimum(np.arange(460), np.arange(460)[::-1]) / 120.0)[:, None] * np.clip((800 - np.arange(l.p.shape[1])) / 360.0, 0, 1)[None]     # nur hinter den Strichen dunkler, Farbe bleibt rot
    l.p[int(y0 - 130):int(y0 + 330)] *= (1 - clip01(tau / .12) * v[..., None] * np.array([.36, .66, .66])).astype(np.float32)
    n = int(o["von"] + sum(t >= z for z in o["zeiten"]))
    pop(l, kasten(f"TAG {max(1, n)}", 112, ROT), LINKS, y0 - 62, tau, "lm")
    r = np.random.default_rng(3)
    for k in range(n):
        ab = o["zeiten"][int(k - o["von"])] if k >= o["von"] else -9
        u = ease_out((t - ab) / .13)
        g, j = divmod(k, 5)
        x, y, z = LINKS + 30 + g * 420, y0 + 60, r.uniform(-9, 9, 6)
        p = [(x + j * 68 + z[0], y + z[1]), (x + j * 68 + z[2], y + 105), (x + j * 68 + z[3], y + 222 + z[4])] if j < 4 else [(x - 34, y + 190 + z[0]), (x + 100, y + 112 + z[1]), (x + 246, y + 24 + z[2])]
        e = [p[0], tuple(np.array(p[0]) + (np.array(p[1]) - p[0]) * min(1, 2 * u))] + ([tuple(np.array(p[1]) + (np.array(p[2]) - p[1]) * (2 * u - 1))] if u > .5 else [])
        linie(l, [(a + 5, b + 6) for a, b in e], SCHWARZ, 22)
        linie(l, e, CREME, 15 if j < 4 else 17)


@functools.lru_cache(4)
def _flieger(b=120):
    """Flugzeug von oben als Zeichen, Nase nach rechts."""
    ss = 4
    im = neu(b * ss, b * ss)
    d = ImageDraw.Draw(im)
    e = b * ss / 100
    c = CREME + (255,)
    d.rounded_rectangle([12 * e, 45 * e, 92 * e, 55 * e], int(5 * e), fill=c)
    d.polygon([(58 * e, 50 * e), (52 * e, 4 * e), (43 * e, 4 * e), (40 * e, 50 * e), (43 * e, 96 * e), (52 * e, 96 * e)], fill=c)
    d.polygon([(22 * e, 50 * e), (17 * e, 32 * e), (11 * e, 32 * e), (12 * e, 50 * e), (11 * e, 68 * e), (17 * e, 68 * e)], fill=c)
    for y in (20, 34, 66, 80):
        d.rounded_rectangle([50 * e, (y - 2.6) * e, 63 * e, (y + 2.6) * e], int(2 * e), fill=c)
    return im.resize((b, b), Image.LANCZOS)


def _strecke(l, o, t, tau, s, P):
    """Flugstrecke auf der Karte: Linie wächst mit dem Flugzeug, endet am Absturzort."""
    q = P.punkte(s["bild"])
    a, b, z = (np.array(schirm(l.f, *q[k][:2])) for k in (o["start"], o["ziel"], o["ende"]))
    u = clip01((t - o["t0"] - o.get("ab", 0)) / o["dauer"])
    if not o.get("weich"):
        u = ease_io(u)
    ganz = [a + (b - a) * k / 40 for k in range(41)]
    for k in range(0, 40, 2):                                            # geplante Strecke gestrichelt
        linie(l, [ganz[k], ganz[k + 1]], (214, 150, 136), 4, .75 * clip01(tau / .1))
    p = a + (z - a) * u
    if u > .01:
        linie(l, [a, p], CREME, 9, 1, .8)
    for r in range(2):
        w = (t * .9 + r / 2) % 1
        kreis(l, *a, 12 + 60 * w, HELLROT, 1 - w, 4)
    for k, (ort, dx, dy) in enumerate(((o["start"], *o.get("d1", (60, 70))), (o["ziel"], *o.get("d2", (40, -80))))):
        x, y = a if k == 0 else b
        kreis(l, x, y, 13, CREME, 1, -1, 1.0)
        kreis(l, x, y, 7, ROT)
        im = kasten(o["namen"][k], o.get("gr", 74), SCHWARZ if k else ROT, CREME, "anton", 240)
        pop(l, im, min(max(x + dx, LINKS + im.width / 2), RECHTS_OBEN - im.width / 2), y + dy, tau - .05 * k)
    w = math.degrees(math.atan2(*(b - a)[::-1]))
    if u < 1 or not o.get("aus"):
        R = _vor(_flieger())
        M = cv2.getRotationMatrix2D((60, 60), -w, 1)
        l.setze(cv2.warpAffine(R, M, (120, 120), flags=cv2.INTER_LINEAR), *p, 1.0, clip01(tau / .06), "mm")
    if u >= 1 and o.get("aus"):
        d = t - o["t0"] - o.get("ab", 0) - o["dauer"]
        v = ease_out(d / .12)
        for fa, di in ((SCHWARZ, 30), (HELLROT, 17)):
            linie(l, [p - 40 * v, p + 40 * v], fa, di, 1, .6)
            linie(l, [p + np.array([-40, 40]) * v, p + np.array([40, -40]) * v], fa, di, 1, .6)
        im = kasten(o["aus"], o.get("gr", 74) + 10, ROT)
        pop(l, im, min(max(p[0] + 30, LINKS + im.width / 2), RECHTS_OBEN - im.width / 2), p[1] + 120, d)


def _kette(l, o, t, tau, s, P):
    """Schritte untereinander, dazwischen Pfeile; der letzte in Rot."""
    y = o.get("y", 420)
    n = len(o["text"])
    for k, (z, ab) in enumerate(zip(o["text"], o["zeiten"])):
        ta = t - ab
        im = kasten(z, o.get("gr", 116), ROT if k == n - 1 else SCHWARZ)
        if ta >= 0:
            if k:
                u = ease_out(ta / .10)
                x = LINKS + 78
                for fa, d_ in ((SCHWARZ, 26), (HELLROT, 14)):
                    linie(l, [(x, y - 62), (x, y - 62 + 46 * u)], fa, d_)
                    if u > .8:
                        linie(l, [(x - 26, y - 40), (x, y - 14), (x + 26, y - 40)], fa, d_)
            wisch(l, im, LINKS, y, ta - .05 * (k > 0))
        y += im.height + 74


ARTEN = dict(gross=_gross, hook=_hook, balken=_balken, stempel=_stempel, zahl=_zahl, uhr=_uhr, zaehler=_zaehler, ziel=_ziel, pin=_pin, wellen=_wellen, zwei=_zwei,
             karte=_karte, haken=_haken, akte=_akte, zitat=_zitat, antwort=_antwort, folgen=_folgen, hud=_hud, hoehe=_hoehe, sitzplan=_sitzplan, tafel=_tafel, striche=_striche, strecke=_strecke, kette=_kette)


def zeichne(l, o, t, s, P):
    return ARTEN[o["art"]](l, o, t, t - o["t0"], s, P)


# ---------------------------------------------------------------- Untertitel und Kopfzeile
UT_GR, UT_Y = 74, 1176


@functools.lru_cache(300)
def _utwort(w, an):
    return kasten(w, UT_GR, ROT, CREME, "anton", 255, .16, .15) if an else text(w, "anton", UT_GR, CREME, 1.0, 5)


def untertitel(l, t, P):
    """Zwei bis vier Wörter, das gesprochene im roten Kasten."""
    g = P.untertitel(t)
    if g is None:
        return
    W, tau = g
    f = F("anton", UT_GR)
    lu = 22
    br = [f.getlength(w) for w, _, _ in W]
    ges = sum(br) + lu * (len(W) - 1)
    k = min(1.0, 830 / ges)
    x = MITTE - ges * k / 2
    s0 = k * (1 + .10 * (1 - ease_out(tau / .10)))
    b = f.getbbox("ÄGg")
    im = Image.new("L", (1, 1))
    del im, b
    for (w, a, e), wb in zip(W, br):
        an = a - .03 <= t < e
        sp = _utwort(w, an)
        l.setze(sp, MITTE + (x + wb * k / 2 - MITTE) * s0 / k, UT_Y + _versatz(w), s0 * (1.04 if an else 1), 1, "mm")      # Abstände wachsen beim Aufspringen mit
        x += (wb + lu) * k


@functools.lru_cache(400)
def _versatz(w):
    """Senkrechte Lage: alle Wörter auf einer Grundlinie, obwohl die Bilder auf ihre Schriftbox zugeschnitten sind."""
    f = F("anton", UT_GR)
    b, r = f.getbbox(w), f.getbbox("H")
    return ((b[1] + b[3]) - (r[1] + r[3])) / 2


def kopfzeile(l, t, s, P):
    kreis(l, LINKS + 12, 316, 9, HELLROT, .55 + .45 * P.kick_puls(t), -1, .5)
    l.setze(text("ALTE AKTEN · FALL 06", "mono", 27, CREME, 1.2), LINKS + 8, 316, 1, .92, "lm")
    art = P.BILDER[s["bild"]].get("marke", "SYMBOLBILD · KI")
    l.setze(text(art, "mono", 23, (232, 190, 176), 1.2), RECHTS_OBEN + 26, 316, 1, .85, "rm")
