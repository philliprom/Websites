"""Schrift und Grafik für ALTE AKTEN · Fall 07: Schlagzeilen, Balken, Stempel, Zahlen, Hausmodell mit Personen, Weg durchs Tal, Umrisse, Notizen,
Strichliste, Fadenkreuz, Untertitel. Alles liegt im sicheren Bereich (y 288–1248); rechts von x 905 beginnen ab y 720 TikToks Knöpfe."""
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
    """Liste mit Kreuz (Vorgabe) oder Haken hinter jeder Zeile: zeichen=["ja", "nein"]; ohne=True lässt die Zeichen weg."""
    y = o.get("y", 640)
    for k, (name, z) in enumerate(zip(o["text"], o["zeiten"])):
        ta = t - z
        if ta < 0:
            continue
        im = kasten(name, o.get("gr", 104), SCHWARZ)
        wisch(l, im, LINKS, y, ta)
        x = LINKS + im.width + 66
        v = ease_out((ta - .1) / .12)
        ja = o.get("zeichen", ())[k:k + 1] == ["ja"]
        if v > 0 and ja:
            m = y + im.height / 2
            for farbe, dick, *glanz in ((SCHWARZ, 34), (CREME, 18, 1, .5)):
                for a, b in (((-36, 2), (-9, 30)), ((-9, 30), (40, -34))):
                    linie(l, [(x + a[0] * v, m + a[1] * v), (x + b[0] * v, m + b[1] * v)], farbe, dick, *glanz)
        elif v > 0 and not o.get("ohne"):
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


# ---------------------------------------------------------------- Fall 07
def _countdown(l, o, t, tau, s, P):
    """Große Zahl, die mit jedem verschwundenen Kind um eins fällt; die Null schlägt rot ein."""
    da = [z for z in o["zeiten"] if z <= t]
    n, d = o["von"] - len(da), t - (da[-1] if da else o["t0"])
    gr, x, y = o.get("gr", 400), o.get("x", BW / 2), o.get("y", 500)
    null = n == 0
    l.setze(text(str(n), "anton", gr, HELLROT if null else CREME, rand=6), x, y, 1 + (.42 if null else .24) * (1 - ease_out(d / .13)) + .02 * P.kick_puls(t), 1, "mm")
    im = kasten(o["label"], o.get("lgr", 92), ROT)
    l.setze(im, x, y + gr * .64 + 30, 1, 1, "mm")
    if da and d < .3:
        w = (15 + 13 * null) * math.exp(-d / .06)
        return w * math.sin(113 * d), .6 * w * math.cos(91 * d), max(0, 1 - d / .05) * .22


def _punkt(l, x, y, farbe, r=15, alpha=1.0):
    kreis(l, x, y, r + 7, SCHWARZ, .85 * alpha)
    kreis(l, x, y, r, farbe, alpha, -1, .8)


def _modell(l, o, t, tau, s, P):
    """Hausmodell: jede Person ein Punkt. Wer herauskommt, läuft zur Haustür; die Fehlenden blinken rot."""
    q = P.punkte(s["bild"])
    ort = lambda k: np.array(schirm(l.f, *q[k][:2]))
    for name, weg, ab in o.get("raus", ()):
        d = t - ab
        W_ = [ort(k) for k in [name] + list(weg)]
        lang = np.r_[0, np.cumsum([np.hypot(*(b - a)) for a, b in zip(W_, W_[1:])])]
        u = ease_io(d / o.get("dauer", .8)) if d > 0 else 0.0
        z = u * lang[-1]
        p = np.array([np.interp(z, lang, [w[j] for w in W_]) for j in (0, 1)])
        if 0 < u < 1:                                                 # Schweif
            for k in range(1, 7):
                v = max(0, z - 13 * k)
                kreis(l, *[np.interp(v, lang, [w[j] for w in W_]) for j in (0, 1)], 11 - k, CREME, .42 * (1 - k / 7))
        _punkt(l, *p, CREME, 15, clip01(tau / .1))
    rot = o.get("rot_ab", 1e9)
    for j, k in enumerate(o.get("fehlen", ())):
        x, y = ort(k)
        d = t - rot - .06 * j
        if d > 0:
            for i in range(2):
                r = (d * 1.25 + i / 2) % 1.0
                kreis(l, x, y, 18 + 58 * r, HELLROT, (1 - r) * .95, 5)
            _punkt(l, x, y, HELLROT, 17 + 9 * (1 - ease_out(d / .16)))
        else:
            _punkt(l, x, y, CREME, 15, clip01(tau / .1))


@functools.lru_cache(4)
def _wagen(b=132):
    """Altes Feuerwehrauto von der Seite als Zeichen, fährt nach rechts."""
    ss = 4
    im = neu(b * ss, b * ss)
    d = ImageDraw.Draw(im)
    e = b * ss / 100
    R = lambda x0, y0, x1, y1, f, r=2: d.rounded_rectangle([x0 * e, y0 * e, x1 * e, y1 * e], int(r * e), fill=f + (255,))
    R(3, 24, 97, 80, SCHWARZ, 9)
    R(8, 44, 62, 68, ROT, 2); R(60, 34, 78, 68, ROT, 3); R(76, 47, 93, 68, ROT, 3)
    R(65, 38, 76, 49, CREME, 1); R(10, 34, 58, 37, CREME, 1); R(10, 41, 58, 43, CREME, 1)
    for x in range(14, 58, 8):
        R(x, 34, x + 1.6, 43, CREME, 0)
    R(90, 52, 95, 58, CREME, 1); R(8, 55, 93, 57.5, CREME, 0)
    for x in (24, 80):
        d.ellipse([(x - 10) * e, 59 * e, (x + 10) * e, 79 * e], fill=SCHWARZ + (255,), outline=CREME + (255,), width=int(2.6 * e))
        d.ellipse([(x - 3) * e, 66 * e, (x + 3) * e, 72 * e], fill=CREME + (255,))
    return im.resize((b, b), Image.LANCZOS)


def _weg(l, o, t, tau, s, P):
    """Straße im Talmodell: Feuerwache und Haus, dazwischen vier Kilometer; der Wagen steht, bis „faehrt“ kommt."""
    q = P.punkte(s["bild"])
    n = sum(k.startswith("w") and k[1:].isdigit() for k in q)
    W_ = [np.array(schirm(l.f, *q[f"w{i:02d}"][:2])) for i in range(n)]
    u = ease_out(tau / o.get("zeichnen", .5))
    for i in range(int((n - 1) * u)):
        if i % 2 == 0:
            linie(l, [W_[i], W_[i + 1]], SCHWARZ, 17, .8)
            linie(l, [W_[i], W_[i + 1]], CREME, 8, 1, .5)
    a, b = (np.array(schirm(l.f, *q[k][:2])) for k in ("feuerwehr", "haus"))
    for r in range(2):
        w = (t * .9 + r / 2) % 1
        kreis(l, *b, 22 + 84 * w, HELLROT, 1 - w, 5)
    fa = o.get("faehrt", 1e9)
    v = clip01((t - fa) / o.get("dauer", 1.0))
    lang = np.r_[0, np.cumsum([np.hypot(*(y - x)) for x, y in zip(W_, W_[1:])])]
    p = [np.interp(v * lang[-1], lang, [w[j] for w in W_]) for j in (0, 1)]
    if o.get("wagen", True):
        l.setze(_wagen(), p[0] - 84 * (1 - v), p[1] - 34, 1 + .16 * (1 - ease_out(tau / .16)), clip01(tau / .06), "mm")
    for (x, y), z, dx, dy, farbe, ab in ((a, "FEUERWEHR", *o.get("d1", (150, 84)), SCHWARZ, .06), (b, "HAUS", *o.get("d2", (120, -96)), ROT, .16)):
        im = kasten(z, o.get("gr", 74), farbe, CREME, "anton", 244)
        pop(l, im, min(max(x + dx, LINKS + im.width / 2), RECHTS - im.width / 2), y + dy, tau - ab)
    if o.get("km"):
        m = W_[n // 2]
        im = kasten(o["km"], 118, SCHWARZ, CREME, "anton", 246)
        pop(l, im, min(max(m[0] + o.get("dk", 170), LINKS + im.width / 2), RECHTS - im.width / 2), m[1], tau - .30)


def _klingel(l, o, t, tau, s, P):
    """Bögen links und rechts neben dem Telefon, im Takt des Läutens."""
    x, y = schirm(l.f, o["ort"][0] * BW, o["ort"][1] * BH)
    ph = (tau % .78) / .78
    an = ph < .30 or .40 < ph < .70
    for k in range(3):
        r = (o.get("r", 170) + 62 * k + (6 * math.sin(t * 150) if an else 0)) * l.f["z"]
        for sx in (-1, 1):
            w = np.radians(np.linspace(-34, 34, 15))
            linie(l, [(x + sx * r * math.cos(a), y + r * math.sin(a)) for a in w], CREME if k % 2 == 0 else HELLROT, 13 - 2 * k, (1.0 if an else .18) * clip01(tau / .05), .6 if an else 0)


def _kinder(l, o, t, tau, s, P):
    """Fünf Umrisse nebeneinander, jeder zu seiner Zeit, darunter das Alter. „weg“: danach werden sie nacheinander schwarz mit Fragezeichen."""
    n = 5
    b = o.get("b", 158)
    ab_ = (RECHTS_OBEN if o.get("y", 460) < 640 else RECHTS) - LINKS
    st = (ab_ - b) / (n - 1)
    y = o.get("y", 460)
    for k in range(n):
        d = t - o["zeiten"][k]
        if d < 0:
            continue
        x = LINKS + b / 2 + k * st
        w = o.get("weg", [1e9] * n)[k]
        im = _kindbild(k, b, t > w)
        l.setze(im, x, y, (.72 + .28 * ease_back(d / .22)) * (1 + (.18 * (1 - ease_out((t - w) / .14)) if t > w else 0)), clip01(d / .05), "mm")
        if o.get("alter"):
            l.setze(kasten(o["alter"][k], 58, ROT if t > w else SCHWARZ), x, y + b * .78, 1, clip01(d / .08), "mm")


@functools.lru_cache(20)
def _kindbild(k, b, weg):
    import szenen as Z
    h, a = Z.umriss(k, b)
    if weg:
        h = h * .34
    f = np.stack([np.interp(h, [0, .2, .5, .8, 1], c) for c in ((12, 90, 190, 236, 252), (2, 8, 30, 120, 236), (3, 12, 30, 96, 220))], -1)
    im = Image.fromarray(np.dstack([f, a * 255]).clip(0, 255).astype(np.uint8), "RGBA")
    if weg:
        ImageDraw.Draw(im).text((b / 2, h.shape[0] * .50), "?", font=F("anton", int(b * .86)), fill=HELLROT + (255,), anchor="mm")
    return im


def _luecke(l, o, t, tau, s, P):
    """Hier fehlt etwas: gestrichelter Umriss der Leiter genau dort, wo sie stand. holme = (Fuß, Spitze) links und rechts (0…1 im Bild), sprossen = Lage auf dem Holm."""
    H = [[np.array(schirm(l.f, x * BW, y * BH)) for x, y in h] for h in o["holme"]]
    u = ease_out(tau / .35)
    an = .62 + .38 * math.sin(t * 15)
    n = 15
    for a, b in H:
        for k in range(0, int(n * 2 * u), 2):
            p0, p1 = a + (b - a) * k / (2 * n), a + (b - a) * (k + 1.1) / (2 * n)
            linie(l, [p0, p1], SCHWARZ, 20, .75)
            linie(l, [p0, p1], HELLROT, 11, an, .9)
    for q in o["sprossen"]:
        if q < u:
            m = [a + (b - a) * q for a, b in H]
            linie(l, m, SCHWARZ, 16, .6)
            linie(l, m, HELLROT, 8, an * .85, .6)


def _notiz(l, o, t, tau, s, P):
    """Randnotiz in Schreibmaschinenschrift: was die Akten dazu noch sagen."""
    im = _notizbild(o.get("kopf", "NOTIZ"), tuple(o["text"]), o.get("gr", 35))
    u = ease_out(tau / .2)
    l.setze(im, LINKS - 40 * (1 - u), o.get("y", 1090), 1, u, "lb")


@functools.lru_cache(20)
def _notizbild(kopf, zeilen, gr):
    f, k = F("mono", gr), F("mono", int(gr * .72))
    b = int(max([f.getlength(z) for z in zeilen] + [k.getlength(kopf)])) + 62
    h = int(gr * 1.36 * len(zeilen) + gr * 1.75)
    im = Image.new("RGBA", (b, h), SCHWARZ + (238,))
    d = ImageDraw.Draw(im)
    d.rectangle([0, 0, 9, h], fill=HELLROT + (255,))
    d.text((32, gr * .76), kopf, font=k, fill=HELLROT + (255,), anchor="lm")
    for i, z in enumerate(zeilen):
        d.text((32, gr * 1.98 + i * gr * 1.36), z, font=f, fill=CREME + (255,), anchor="lm")
    return im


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
             karte=_karte, haken=_haken, akte=_akte, zitat=_zitat, antwort=_antwort, folgen=_folgen, hud=_hud, tafel=_tafel, striche=_striche, kette=_kette, countdown=_countdown, modell=_modell,
             weg=_weg, klingel=_klingel, kinder=_kinder, luecke=_luecke, notiz=_notiz)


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
    l.setze(text("ALTE AKTEN · FALL 07", "mono", 27, CREME, 1.2), LINKS + 8, 316, 1, .92, "lm")
    art = P.BILDER[s["bild"]].get("marke", "SYMBOLBILD · KI")
    l.setze(text(art, "mono", 23, (232, 190, 176), 1.2), RECHTS_OBEN + 26, 316, 1, .85, "rm")
