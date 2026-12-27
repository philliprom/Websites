"""Bildlage: gerechnete Bilder (720×1280) → 1080×1920 bei 30 Bildern je Sekunde, dazu Titel, Untertitel, Nachrichtengrafik mit
Verpixelung, Stoppuhr, Stempel, Countdown. Alles Lesbare liegt im sicheren Bereich (y 288–1248, rechts bis x 905).

  vx/bin/python video.py [teil/teile]          -> build/frames/f_*.jpg
  vx/bin/python video.py bild 12.4 aus.jpg     -> ein einzelnes Bild zur Zeit 12,4 s
Fehlt ein Zwischenbild (ungerade Nummer), steht das Bild davor doppelt: 15 Bilder je Sekunde wie bei echter Knetanimation."""
import functools
import glob
import json
import math
import os
import re
import sys

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

import story as ST

HIER = os.path.dirname(os.path.abspath(__file__))
ROH, AUS = os.environ.get("ROH", os.path.join(HIER, "build", "roh")), os.path.join(HIER, "build", "frames")
BW, BH, FPS = 1080, 1920, 30
GELB, WEISS, SCHWARZ, ROT = (255, 214, 26), (255, 255, 255), (14, 12, 16), (214, 26, 34)
ANTON, NUNITO = (os.path.join(HIER, "assets", "fonts", n) for n in ("Anton-Regular.ttf", "Nunito-Black.ttf"))
MITTE, BREIT, UNTEN = 500, 790, 1140                                     # Untertitel: Mitte, Höchstbreite, Höhe
# Höhe der Untertitel, wo unten etwas Lesbares im Bild steht
HOCH = {"e16": 430, "s02": 470, "s03": 470, "e04": 1150, "z06": 1165}
OHNE = {"j04": 2, "f07": 0, "f08": 0, "f09": 0, "f13": 0, "z08": 0}                          # {Bild: ab welchem Wort kein Untertitel, weil es groß im Bild steht}
STOSS = {"e04": .10, "e05": .06, "e09": .06, "e11": .05, "e14": .10, "e16": .08, "v02": .05, "v04": .07, "v06": .07, "v07": .12, "j01": .05, "j02": .06, "j04": .06, "z02": .06, "z03": .05, "z08": .10, "t04": .06, "f07": .06, "f08": .06, "f09": .06, "f12": .05}


# ------------------------------------------------------------------ Hilfen
def clip01(x): return min(1., max(0., x))
def aus(x, n=3): return 1 - (1 - clip01(x)) ** n


def feder(x):
    x = clip01(x); return 1 + 2.4 * (x - 1) ** 3 + 1.4 * (x - 1) ** 2


@functools.lru_cache(None)
def F(pfad, gr): return ImageFont.truetype(pfad, int(gr))


def passt(pfad, gr, text, breite):
    while gr > 24 and F(pfad, gr).getlength(text) > breite: gr -= 2
    return gr


def _vor(im):
    a = np.asarray(im, np.float32) / 255.; a = a.copy(); a[..., :3] *= a[..., 3:]; return a


@functools.lru_cache(700)
def text(t, pfad, gr, farbe=WEISS, rand=0, randfarbe=SCHWARZ, schatten=True):
    """Schrift mit Rand und weichem Schatten → vormultipliziertes RGBA (0…1)"""
    f = F(pfad, gr); b = f.getbbox(t, stroke_width=rand); p = 16 if schatten else 4; w, h = int(b[2] - b[0]) + 2 * p, int(b[3] - b[1]) + 2 * p; im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); o = (p - b[0], p - b[1])
    if schatten: s = Image.new("RGBA", (w, h), (0, 0, 0, 0)); ImageDraw.Draw(s).text((o[0], o[1] + 5), t, font=f, fill=(0, 0, 0, 175), stroke_width=rand, stroke_fill=(0, 0, 0, 175)); im = s.filter(ImageFilter.GaussianBlur(6))
    ImageDraw.Draw(im).text(o, t, font=f, fill=farbe, stroke_width=rand, stroke_fill=randfarbe); return _vor(im)


@functools.lru_cache(200)
def kasten(t, pfad, gr, farbe, grund, px=26, py=12, rund=20, rahmen=None):
    """Schrift in gefülltem Kasten"""
    f = F(pfad, gr); b = f.getbbox(t); h0 = f.getbbox("ÄHgp"); w, h = int(b[2] - b[0]) + 2 * px, int(h0[3] - h0[1]) + 2 * py; im = Image.new("RGBA", (w + 24, h + 24), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    s = Image.new("RGBA", im.size, (0, 0, 0, 0)); ImageDraw.Draw(s).rounded_rectangle((12, 17, 12 + w, 17 + h), rund, fill=(0, 0, 0, 130)); im = s.filter(ImageFilter.GaussianBlur(5)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((12, 12, 12 + w, 12 + h), rund, fill=(*grund, 255), outline=rahmen and (*rahmen, 255), width=6 if rahmen else 0); d.text((12 + px - b[0], 12 + py - h0[1]), t, font=f, fill=farbe); return _vor(im)


def setze(B, a, x, y, s=1., dreh=0., alpha=1.):
    """legt a (vormultipliziert) mit der Mitte auf (x, y)"""
    if alpha <= .003 or s <= .01: return
    if abs(s - 1) > .002 or dreh:
        h, w = a.shape[:2]; r = math.radians(dreh); c, q = abs(math.cos(r)), abs(math.sin(r)); W, H = int((w * c + h * q) * s) + 4, int((w * q + h * c) * s) + 4; M = cv2.getRotationMatrix2D((w / 2, h / 2), dreh, s); M[0, 2] += W / 2 - w / 2; M[1, 2] += H / 2 - h / 2; a = cv2.warpAffine(a, M, (W, H), flags=cv2.INTER_AREA if s < .7 else cv2.INTER_LINEAR)
    h, w = a.shape[:2]; x0, y0 = int(round(x - w / 2)), int(round(y - h / 2)); u0, v0 = max(0, -x0), max(0, -y0); u1, v1 = min(w, BW - x0), min(h, BH - y0)
    if u1 <= u0 or v1 <= v0: return
    q = a[v0:v1, u0:u1] * alpha; Z = B[y0 + v0:y0 + v1, x0 + u0:x0 + u1]; Z *= 1 - q[..., 3:]; Z += q[..., :3] * 255.


# ------------------------------------------------------------------ Zeitleiste
P = json.load(open(os.path.join(HIER, "build", "plan.json"))); TL = json.load(open(os.path.join(HIER, "timeline.json")))["zeilen"]; BILDER = P["bilder"]; ENDE = P["ende"]
PUNKTE = {}
for _p in glob.glob(os.path.join(ROH, "punkte_*.json")): PUNKTE.update({int(k): v for k, v in json.load(open(_p)).items()})


def _bild_bei(t):
    n = int(t * FPS + 1e-6); return next((b for b in BILDER if b[2] <= n < b[3]), BILDER[-1])


def _gruppen():
    """Untertitel in Häppchen von höchstens drei Wörtern; Satzzeichen trennen"""
    G = []
    for z in sorted(TL):
        W = TL[z]["woerter"]; T = ST.ZEILE[z].split(); assert len(W) == len(T), z; g = []
        for k, (w, (_, a, e)) in enumerate(zip(T, W)):
            voll = g and (len(g) >= 3 or len(" ".join(x[0] for x in g)) + 1 + len(w) > 17 or re.search(r"[.,:!?]$", g[-1][0]))
            if voll: G.append((z, g)); g = []
            g.append((w, a, e, k))
        G.append((z, g))
    out = []
    for i, (z, g) in enumerate(G):
        a = g[0][1] - .05; n = G[i + 1][1][0][1] - .05 if i + 1 < len(G) else 1e9; out.append(dict(z=z, w=g, a=max(0, a), e=min(n, g[-1][2] + .40)))
    return out


UT = _gruppen()


# ------------------------------------------------------------------ Einblendungen
def untertitel(B, t, sid):
    g = next((g for g in UT if g["a"] <= t < g["e"]), None)
    if not g: return
    b = _bild_bei(g["w"][0][1] + .02)[0]
    if b in OHNE and g["w"][0][3] >= OHNE[b]: return
    gross = g["z"] in ("l03", "l08") or (g["z"] == "l11" and g["w"][0][0].startswith("Ananas")); W = [w[0] for w in g["w"]]; gr = passt(NUNITO, 124 if gross else 98, " ".join(W), BREIT - 30); r = max(9, gr // 9); q = clip01((t - g["a"]) / .14); s = .80 + .20 * feder(q); y = HOCH.get(sid, UNTEN); luecke = F(NUNITO, gr).getlength(" ") * .92 + 2; L = [F(NUNITO, gr).getlength(w) for w in W]; x = MITTE - (sum(L) + luecke * (len(W) - 1)) * s / 2
    zitter = 5 * math.sin(t * 95) * math.exp(-5 * (t - g["a"])) if gross else 0
    for (w, a, e, _), l in zip(g["w"], L):
        an = a - .04 <= t < max(e, a + .10) or len(W) == 1 or gross; f = GELB if an else WEISS; k = s * (1 + .07 * math.sin(clip01((t - a + .04) / .16) * math.pi)) if an else s
        # Grundlinie: alle Wörter haben denselben Kasten, damit nichts springt
        im = _wort(w, gr, f, r); setze(B, im, x + l * s / 2 + zitter, y, k, 0, clip01(q * 3)); x += (l + luecke) * s


@functools.lru_cache(900)
def _wort(w, gr, farbe, rand):
    f = F(NUNITO, gr); l = f.getlength(w); h = int(gr * 1.5); p = rand + 14; im = Image.new("RGBA", (int(l) + 2 * p, h + 2 * p), (0, 0, 0, 0)); o = ((im.width - l) / 2, p + gr * .06); s = im.copy(); ImageDraw.Draw(s).text((o[0], o[1] + 6), w, font=f, fill=(0, 0, 0, 190), stroke_width=rand, stroke_fill=(0, 0, 0, 190)); im = s.filter(ImageFilter.GaussianBlur(6)); ImageDraw.Draw(im).text(o, w, font=f, fill=farbe, stroke_width=rand, stroke_fill=SCHWARZ); return _vor(im)


def titel(B, t):
    a, e = .22, 3.05
    if not a <= t < e: return
    ab = clip01((e - t) / .16)
    for i, (z, pf, gr, f, g, y) in enumerate((("WAS WÄRE, WENN …", ANTON, 62, SCHWARZ, GELB, 338), ("du beim Raclette das falsche", NUNITO, 56, SCHWARZ, WEISS, 428), ("Pfännchen nimmst?", NUNITO, 56, SCHWARZ, WEISS, 508))):
        q = clip01((t - a - .05 * i) / .20); setze(B, kasten(z, pf, gr, f, g, 26, 11, 18), 540, y, (.7 + .3 * feder(q)) * (.9 + .1 * ab), 0, clip01(q * 3) * ab)


def stoppuhr(B, t, d, oben):
    """0:00 → 11:00, wird immer schneller"""
    u = clip01((t - .10) / max(.3, d - .45)); m = 660 * u ** 1.7 if u < 1 else 660; z = f"{int(m) // 60:02d}:{int(m) % 60:02d}"; q = feder(clip01(t / .18)); s = (.7 + .3 * q) * (1 + (.10 * math.sin(clip01((t - d + .35) / .22) * math.pi) if u >= 1 else 0)); f = F(ANTON, 128); w, h = 380, 190; im = Image.new("RGBA", (w + 40, h + 40), (0, 0, 0, 0)); ImageDraw.Draw(im).rounded_rectangle((20, 26, 20 + w, 26 + h), 30, fill=(0, 0, 0, 120)); im = im.filter(ImageFilter.GaussianBlur(6)); D = ImageDraw.Draw(im); D.rounded_rectangle((20, 20, 20 + w, 20 + h), 30, fill=(18, 18, 22, 255), outline=(*(GELB if u < 1 else ROT), 255), width=8); x = 20 + w / 2 - 2 * 62 - 14
    for i, c in enumerate(z): b = 28 if c == ":" else 62; D.text((x + b / 2, 20 + h / 2 + 2), c, font=f, fill=GELB if u < 1 else (255, 92, 84), anchor="mm"); x += b
    setze(B, _vor(im), 540, 430, s, 0, clip01(t / .06)); setze(B, kasten(oben, ANTON, 40, SCHWARZ, GELB, 20, 7, 12), 540, 314, s, 0, clip01(t / .06))


@functools.lru_cache(4)
def _laufband():
    t = "+++ BERND (58): „ICH HABE ELF MINUTEN GEWARTET“ +++ ANANAS BESTÄTIGT +++ OMA SCHWER ENTTÄUSCHT +++ ZEUGIN GABI: „ER KAUT NOCH“ +++ SILVESTER IN GEFAHR +++ "; f = F(ANTON, 34); im = Image.new("RGB", (int(f.getlength(t)), 54), (24, 24, 30)); ImageDraw.Draw(im).text((0, 27), t, font=f, fill=GELB, anchor="lm"); return np.asarray(im, np.float32)


def nachrichten(B, t, T, zeile, neu):
    """erfundener Sender „RACLETTE 24“: Eilmeldung, Schlagzeile, Laufband, Bildzeilen"""
    B[::4] *= .90; q = aus(t / .20) if neu else 1.; y0, x1 = 1006, BW; dy = (1 - q) * 60
    def flaeche(a, b, f, x=0, w=BW): B[int(a + dy):int(b + dy), x:x + w] = np.array(f, np.float32) * q + B[int(a + dy):int(b + dy), x:x + w] * (1 - q)
    flaeche(y0, y0 + 56, ROT, 0, 420); flaeche(y0 + 56, y0 + 166, (246, 246, 248)); flaeche(y0 + 166, y0 + 220, (24, 24, 30)); setze(B, text("EILMELDUNG", ANTON, 38, WEISS, 0, SCHWARZ, False), 206, y0 + 28 + dy, 1, 0, q); z = clip01(t / .16); gr = passt(ANTON, 66, zeile, 830); im = text(zeile, ANTON, gr, SCHWARZ, 0, SCHWARZ, False); setze(B, im, 56 + im.shape[1] / 2 + (1 - aus(z)) * 40, y0 + 111 + dy, 1, 0, z * q)
    L = _laufband(); o = int(T * 210) % L.shape[1]; s = np.concatenate([L, L], 1)[:, o:o + BW]; a = int(y0 + 166 + dy); B[a:a + 54] = s * q + B[a:a + 54] * (1 - q)
    setze(B, kasten("LIVE", ANTON, 40, WEISS, ROT, 18, 6, 8), 118, 330, 1, 0, 1 if (T * 1.5) % 1 < .75 else .55); setze(B, kasten("RACLETTE 24", ANTON, 40, SCHWARZ, GELB, 18, 6, 8), 810, 330)


def verpixeln(B, x, y, r):
    """grobe Klötze im Kreis"""
    k = 46; x0, x1, y0, y1 = max(0, int(x - r)) // k * k, min(BW, int(x + r)), max(0, int(y - r)) // k * k, min(BH, int(y + r)); Z = B[y0:y1, x0:x1]
    if Z.size == 0: return
    n, m = max(1, math.ceil((y1 - y0) / k)), max(1, math.ceil((x1 - x0) / k))
    for j in range(n):
        for i in range(m):
            cx, cy = x0 + (i + .5) * k, y0 + (j + .5) * k
            if (cx - x) ** 2 + (cy - y) ** 2 < r * r: q = Z[j * k:(j + 1) * k, i * k:(i + 1) * k]; q[:] = q.mean((0, 1))


@functools.lru_cache(2)
def _stempel(z):
    f = F(ANTON, 190); b = f.getbbox(z); w, h = int(b[2] - b[0]) + 90, int(b[3] - b[1]) + 80; im = Image.new("L", (w + 40, h + 40), 0); D = ImageDraw.Draw(im); D.rounded_rectangle((20, 20, 20 + w, 20 + h), 26, outline=255, width=16); D.rounded_rectangle((44, 44, w - 4, h - 4), 14, outline=255, width=5); D.text((20 + w / 2, 20 + h / 2), z, font=f, fill=255, anchor="mm"); a = np.asarray(im, np.float32) / 255; g = cv2.GaussianBlur(np.random.default_rng(4).random(a.shape).astype(np.float32), (0, 0), 2.2); g = (g - g.min()) / (g.max() - g.min()); a *= np.clip((g - .30) * 9, .25, 1); weiss = cv2.GaussianBlur(cv2.dilate((a > .2).astype(np.float32), np.ones((13, 13))), (0, 0), 2); o = np.zeros((*a.shape, 4), np.float32); o[..., :3] = np.array(ROT, np.float32) / 255 * a[..., None] + (1 - a[..., None]) * weiss[..., None] * .95; o[..., 3] = np.maximum(a, weiss * .95); return o


def zahl(B, t, z):
    q = clip01(t / .16); setze(B, text(z, ANTON, 330, GELB, 18), 500, 1092, 1.9 - .9 * aus(q, 4), 0, clip01(q * 4))


# ------------------------------------------------------------------ Bild
YY, XX = np.mgrid[0:BH, 0:BW].astype(np.float32); VIG = 1 - .20 * np.clip((((XX - BW / 2) / (BW * .74)) ** 2 + ((YY - BH / 2) / (BH * .70)) ** 2) - .35, 0, 1)[..., None]


@functools.lru_cache(3)
def _roh(i):
    for k in (i, i - i % 2):
        p = os.path.join(ROH, f"f_{k:05d}.jpg")
        if os.path.exists(p): return cv2.imread(p)[..., ::-1]
    return None


def farbe(b):
    """etwas mehr Sättigung und Kontrast, helle Mitten"""
    b = b * (1 / 255.); g = b @ np.array([.30, .59, .11], np.float32); b = g[..., None] + (b - g[..., None]) * 1.13; b = np.clip(b, 0, 1.2) ** .93; return np.clip(b + .055 * np.sin((np.clip(b, 0, 1) - .5) * 2 * np.pi) * -1 * -1 * .9, 0, 1.05) * 255.


def bild(n):
    sid, welt, a, e = next(b for b in BILDER if b[2] <= n < b[3]); t, u, T, d = (n - a) / FPS, (n - a) / max(1, e - a - 1), n / FPS, (e - a) / FPS; R = _roh(n)
    if R is None: R = np.full((1280, 720, 3), 90, np.uint8)
    s = BW / R.shape[1] * (1 + .014 * u + STOSS.get(sid, 0) * math.exp(-t / .055)); cx, cy = R.shape[1] / 2, R.shape[0] * .46; M = np.float32([[s, 0, BW / 2 - s * cx], [0, s, BH * .46 - s * cy]]); B = cv2.warpAffine(R, M, (BW, BH), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE).astype(np.float32)
    B += (B - cv2.GaussianBlur(B, (0, 0), 1.6)) * .55; B = farbe(np.clip(B, 0, 255)) * VIG; ort = lambda p: (M[0, 0] * p[0] * R.shape[1] + M[0, 2], M[1, 1] * p[1] * R.shape[0] + M[1, 2])
    pk = PUNKTE.get(n) or PUNKTE.get(n - n % 2)
    if pk and sid in ("s02", "s03"): (x, y), (rx, ry) = ort(pk["kopf"]), ort(pk["rand"]); verpixeln(B, x, y, math.hypot(rx - x, ry - y) * 1.04)
    # Licht: nur wo die Szene einen Grund liefert
    if sid == "e13": B += 235 * math.exp(-max(0, t - .13) / .05) * (t >= .13)
    if sid == "z05": B *= (93 / max(40., float(R.mean()))) ** .35                       # Tag und Nacht im Zeitraffer, aber ohne hartes Blinken
    if sid == "v01" and t < .34: B *= (.12, 1.15, .25, 1.1, .5, 1., .8, 1., 1., 1., 1.)[int(t * FPS)]
    if sid in ("z05", "t01", "f01"): B += (250 - B) * .85 * math.exp(-t / .06)
    if sid in ("f10", "f11"): B *= 1 + .10 * math.exp(-((t * 1.9) % 1) / .18)
    if sid == "s02" and t < .17: k = int(18 * (1 - t / .17)); B[..., 0] = np.roll(B[..., 0], k, 1); B[..., 2] = np.roll(B[..., 2], -k, 1); B *= .8 + .4 * ((n * 7) % 3 == 0)
    if sid == "s02": nachrichten(B, t, T, "MANN ISST FREMDES PFÄNNCHEN", True)
    if sid == "s03": nachrichten(B, t, T, "PFÄNNCHEN WILL ANONYM BLEIBEN", False)
    if sid == "e07": stoppuhr(B, t, d, "BERNDS WARTEZEIT")
    if sid == "t07": stoppuhr(B, t, d, "UMARMUNG")
    if sid == "t01": q = clip01((t - .10) / .2); setze(B, kasten("12 JAHRE SPÄTER", ANTON, 74, SCHWARZ, GELB, 30, 12, 18), 540, 392, .7 + .3 * feder(q), 0, clip01(q * 3))
    if sid == "j04":
        w = TL["l16"]["woerter"][2][1] + .10; q = clip01((T - w) / .11)
        if T >= w: setze(B, _stempel("12 JAHRE"), 500, 1118, 2.4 - 1.4 * aus(q, 2), 7, clip01(q * 2.5))
    if sid in ("f07", "f08", "f09"): zahl(B, t, {"f07": "3", "f08": "2", "f09": "1"}[sid])
    titel(B, T); untertitel(B, T, sid); return np.clip(B, 0, 255).astype(np.uint8)


def main():
    if sys.argv[1:2] == ["bild"]: cv2.imwrite(sys.argv[3], bild(min(ENDE - 1, int(round(float(sys.argv[2]) * FPS))))[..., ::-1], [cv2.IMWRITE_JPEG_QUALITY, 93]); return
    k, m = map(int, (sys.argv[1] if len(sys.argv) > 1 else "0/1").split("/")); os.makedirs(AUS, exist_ok=True); cv2.setNumThreads(1)
    for n in range(ENDE * k // m, ENDE * (k + 1) // m): cv2.imwrite(os.path.join(AUS, f"f_{n:05d}.jpg"), bild(n)[..., ::-1], [cv2.IMWRITE_JPEG_QUALITY, 96])
    print("fertig", k, ENDE, flush=True)


if __name__ == "__main__":
    main()
