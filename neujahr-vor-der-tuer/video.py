"""Bildlage: gerechnete Bilder (810×1440) → 1080×1920 bei 30 Bildern je Sekunde, dazu Titel, Untertitel (jede Figur in ihrer Farbe),
Countdown, Türspion und Rechnungsstempel. Alles Lesbare liegt im sicheren Bereich (y 288–1248, rechts bis x 905).

  vx/bin/python video.py [teil/teile]          -> build/frames/f_*.jpg
  vx/bin/python video.py bild 12.4 aus.jpg     -> ein einzelnes Bild zur Zeit 12,4 s
Fehlt ein Zwischenbild (ungerade Nummer), steht das Bild davor doppelt: 15 Bilder je Sekunde wie bei echter Knetanimation."""
import functools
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
HOCH = {"e01": 1036, "e02": 1236} | dict.fromkeys(("a01", "c01", "d07", "g01", "g07", "h02", "i03", "i04", "i05", "i06", "j04", "k03"), 1216) | dict.fromkeys(("a02", "i07", "j05"), 1236)                                        # Höhe der Untertitel, wo sie sonst etwas Wichtiges verdecken
STOSS = dict(a03=.09, b01=.10, b03=.05, d03=.05, d06=.07, d07=.12, e03=.10, f02=.06, f03=.05, g02=.07, g03=.08, g04=.10, g05=.03, g06=.05, h02=.05, i03=.08, i04=.07, i06=.10, i07=.05, j04=.05, k03=.06, k04=.05, k05=.06)     # kurzer Ruck am Schnitt
FARBE = dict(neu=(255, 168, 44), alt=(196, 214, 255), ex=(255, 112, 112), teen=(94, 230, 214), frau=(255, 150, 208), uwe=(166, 236, 104), zz=(140, 208, 255))     # Untertitel der Figuren; der Erzähler ist weiß, gesprochenes Wort gelb
RUF = {"l19": GELB, "l20": GELB}                                         # Zeilen, die Wort für Wort riesig im Bild stehen
GROSS = ("l28",)                                                         # ganze Zeilen in groß
SPION = ("i03", "i04", "i06")                                            # Blick durch den Türspion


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


def _bild_bei(t):
    n = int(t * FPS + 1e-6); return next((b for b in BILDER if b[2] <= n < b[3]), BILDER[-1])


def _gruppen():
    """Untertitel in Häppchen von höchstens drei Wörtern; Satzzeichen trennen"""
    G = []
    for z in sorted(TL):
        W = TL[z]["woerter"]; T = ST.ZEILE[z].split(); assert len(W) == len(T), z; g = []
        T = [ST.KURZ.get((z, k), w) for k, w in enumerate(T)]
        for k, (w, (_, a, e)) in enumerate(zip(T, W)):
            if not w: g[-1] = (g[-1][0], g[-1][1], e, g[-1][3]); continue      # steht schon beim Wort davor („1,50 m.“)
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
    if g["z"] in RUF: return
    fig = FARBE.get(ST.WER.get(g["z"])); gross = g["z"] in GROSS; W = [w[0] for w in g["w"]]; gr = passt(NUNITO, 124 if gross else 98, " ".join(W), BREIT - 30); r = max(9, gr // 9); q = clip01((t - g["a"]) / .14); s = .80 + .20 * feder(q); y = HOCH.get(sid, UNTEN); luecke = F(NUNITO, gr).getlength(" ") * .92 + 2; L = [F(NUNITO, gr).getlength(w) for w in W]; x = MITTE - (sum(L) + luecke * (len(W) - 1)) * s / 2
    zitter = 5 * math.sin(t * 95) * math.exp(-5 * (t - g["a"])) if gross else 0
    for (w, a, e, _), l in zip(g["w"], L):
        an = a - .04 <= t < max(e, a + .10) or len(W) == 1; f = fig or (GELB if an else WEISS); k = s * (1 + (.09 if fig else .07) * math.sin(clip01((t - a + .04) / .16) * math.pi)) if an else s
        # Grundlinie: alle Wörter haben denselben Kasten, damit nichts springt
        im = _wort(w, gr, f, r); setze(B, im, x + l * s / 2 + zitter, y, k, 0, clip01(.55 + q * 3)); x += (l + luecke) * s


def ruf(B, t):
    """DREI! ZWEI! EINS! EINS? EINS!: jedes Wort riesig, solange es das letzte ist"""
    beginn = [a for z in RUF for _, a, _ in TL[z]["woerter"]] + [g["a"] + .04 for g in UT if g["z"] not in RUF]
    for z, f in RUF.items():
        W = TL[z]["woerter"]; T = [w.upper() for w in ST.ZEILE[z].split()]
        for k, (_, a, e) in enumerate(W):
            bis = min([x - .04 for x in beginn if x > a] + [e + .30])                  # nie zwei Wörter übereinander
            if a - .04 <= t < bis: q = clip01((t - a + .04) / .16); frage = T[k].endswith("?"); setze(B, text(T[k], ANTON, 250, WEISS if frage else f, 17), MITTE + 6 * math.sin(t * 90) * math.exp(-7 * (t - a)), 1108, 1 if frage else 1.7 - .7 * aus(q, 4), -4 if frage else 0, clip01(.5 + q * 4))


@functools.lru_cache(900)
def _wort(w, gr, farbe, rand):
    f = F(NUNITO, gr); l = f.getlength(w); h = int(gr * 1.5); p = rand + 14; im = Image.new("RGBA", (int(l) + 2 * p, h + 2 * p), (0, 0, 0, 0)); o = ((im.width - l) / 2, p + gr * .06); s = im.copy(); ImageDraw.Draw(s).text((o[0], o[1] + 6), w, font=f, fill=(0, 0, 0, 190), stroke_width=rand, stroke_fill=(0, 0, 0, 190)); im = s.filter(ImageFilter.GaussianBlur(6)); ImageDraw.Draw(im).text(o, w, font=f, fill=farbe, stroke_width=rand, stroke_fill=SCHWARZ); return _vor(im)


def titel(B, t):
    a, e = -.16, 3.05                                                            # steht schon im ersten Bild: wer vorbeiwischt, soll die Frage sofort lesen
    if not a <= t < e: return
    ab = clip01((e - t) / .16)
    for i, (z, gr, f, g, y) in enumerate((("WÜRDEST DU", 76, SCHWARZ, WEISS, 346), ("2027 REINLASSEN?", 92, SCHWARZ, GELB, 456))):
        q = clip01((t - a - .05 * i) / .20); setze(B, kasten(z, ANTON, gr, f, g, 28, 12, 18), 540, y, (.7 + .3 * feder(q)) * (.9 + .1 * ab), -1.5, clip01(q * 3) * ab)


def stempel(B, t):
    """Rechnung: der Betrag knallt quer auf die Papierbahn"""
    if t < 0: return
    q = clip01(t / .15); setze(B, kasten("NACHZAHLUNG 2.847,13 €", ANTON, 70, WEISS, ROT, 26, 12, 10, WEISS), MITTE, 992, 1.8 - .8 * aus(q, 4), 5, clip01(q * 4))


def spion(B, t, T):
    """Türspion: runde, leicht gewölbte Sicht, Messingrand, ringsum das dunkle Türblatt"""
    K, M, L = _spion(); B = cv2.remap(B, K[0], K[1], cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE); return B * M + L


def _tuerblatt():
    """Helligkeit des Türblatts um den Spion: senkrechte Maserung und eine Zierleiste oben und unten"""
    g = np.random.default_rng(4); m = cv2.resize(g.normal(size=(60, 270)).astype(np.float32), (BW, BH), interpolation=cv2.INTER_CUBIC); T = 1 + .05 * m
    for y0, y1 in ((60, 210), (1420, 1860)):
        d = np.minimum(np.minimum(XX - 90, BW - 90 - XX), np.minimum(YY - y0, y1 - YY)); T += .55 * np.exp(-((d - 3) / 5) ** 2) - .45 * np.exp(-((d + 9) / 6) ** 2) - .10 * (d > 0)
    return np.clip(T, .3, 1.8)


@functools.lru_cache(1)
def _spion():
    x0, y0, R = 500., 800., 466.; dx, dy = (XX - x0) / R, (YY - y0) / R; r = np.sqrt(dx * dx + dy * dy); s = .84 + .16 * np.minimum(r, 1.2) ** 2
    M = np.clip((1 - r) / .012, 0, 1) * (1 - .62 * np.clip((r - .74) / .26, 0, 1) ** 2); ring = np.clip((r - 1) / .006, 0, 1) * np.clip((1.052 - r) / .006, 0, 1); w = np.arctan2(dy, dx); hell = .34 + .40 * np.clip(np.cos(w + 2.2), 0, 1) ** 3 + .16 * np.clip(np.cos(w - .9), 0, 1) ** 4; holz = np.clip((r - 1.05) / .006, 0, 1) * (.17 + .26 * np.exp(-(r - 1.05) * 3.2)) * (.86 + .14 * np.clip(-dy, -1, 1))
    L = ring[..., None] * hell[..., None] * np.array([232, 178, 84], np.float32) + holz[..., None] * _tuerblatt()[..., None] * np.array([44, 122, 88], np.float32); return ((x0 + dx * s * R).astype(np.float32), (y0 + dy * s * R).astype(np.float32)), M[..., None].astype(np.float32), L.astype(np.float32)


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


def gluehen(B, k):
    """Lichtschein um kleine helle Dinge vor dunklem Himmel (Feuerwerk, Lichterketten); große helle Flächen bleiben, wie sie sind"""
    q = cv2.resize(B, None, fx=.25, fy=.25, interpolation=cv2.INTER_AREA); h = np.clip(q - cv2.GaussianBlur(q, (0, 0), 11) - 52, 0, 255); g = cv2.GaussianBlur(h, (0, 0), 3.2) * .9 + cv2.GaussianBlur(h, (0, 0), 11) * 1.3
    return B + cv2.resize(g, (B.shape[1], B.shape[0]), interpolation=cv2.INTER_LINEAR) * k


def bild(n):
    sid, welt, a, e = next(b for b in BILDER if b[2] <= n < b[3]); t, u, T, d = (n - a) / FPS, (n - a) / max(1, e - a - 1), n / FPS, (e - a) / FPS; R = _roh(n)
    if R is None: R = np.full((1280, 720, 3), 90, np.uint8)
    s = BW / R.shape[1] * (1 + .014 * u + STOSS.get(sid, 0) * math.exp(-t / .055)); cx, cy = R.shape[1] / 2, R.shape[0] * .46; M = np.float32([[s, 0, BW / 2 - s * cx], [0, s, BH * .46 - s * cy]]); B = cv2.warpAffine(R, M, (BW, BH), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE).astype(np.float32)
    B += (B - cv2.GaussianBlur(B, (0, 0), 1.6)) * .55; B = farbe(np.clip(B, 0, 255)) * VIG
    if welt == "platz": B = gluehen(B, .7)
    if sid in SPION: B = spion(B, t, T)
    if sid == "d06": stempel(B, t - .42 * d)
    if sid == "k05": B += (np.array([255, 250, 240], np.float32) - B) * .34 * math.exp(-t / .06)     # die Tür geht auf: kalter Lichtschwall
    titel(B, T); untertitel(B, T, sid); ruf(B, T); return np.clip(B, 0, 255).astype(np.uint8)


def main():
    if sys.argv[1:2] == ["bild"]: cv2.imwrite(sys.argv[3], bild(min(ENDE - 1, int(round(float(sys.argv[2]) * FPS))))[..., ::-1], [cv2.IMWRITE_JPEG_QUALITY, 93]); return
    k, m = map(int, (sys.argv[1] if len(sys.argv) > 1 else "0/1").split("/")); os.makedirs(AUS, exist_ok=True); cv2.setNumThreads(1)
    for n in range(ENDE * k // m, ENDE * (k + 1) // m): cv2.imwrite(os.path.join(AUS, f"f_{n:05d}.jpg"), bild(n)[..., ::-1], [cv2.IMWRITE_JPEG_QUALITY, 96])
    print("fertig", k, ENDE, flush=True)


if __name__ == "__main__":
    main()
