"""Bildlage: gezeichnete Bilder (jedes zweite, 1080×1920) → 30 Bilder je Sekunde mit weicher 2D-Kamerafahrt, Beben und Untertiteln.
Alles Lesbare liegt im sicheren Bereich (y 288–1248, rechts bis x 905).

  vx/bin/python video.py [teil/teile]          -> $FRAMES/f_*.jpg (sonst /dev/shm/dachboden)
  vx/bin/python video.py bild 12.4 aus.jpg     -> ein einzelnes Bild zur Zeit 12,4 s"""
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
from einstellungen import FAHRT

HIER = os.path.dirname(os.path.abspath(__file__))
ROH, AUS = os.environ.get("ROH", os.path.join(HIER, "build", "roh")), os.environ.get("FRAMES", "/dev/shm/dachboden")
BW, BH, FPS = 1080, 1920, 30
WEISS, SCHWARZ, ORANGE, EIS = (255, 255, 255), (12, 8, 16), (255, 172, 38), (120, 226, 255)          # Erzähler: Schlüsselwort orange; der Fremde: eisblau
NUNITO, BANGERS = (os.path.join(HIER, "assets", "fonts", f) for f in ("Nunito-Black.ttf", "Bangers-Regular.ttf"))
MITTE, BREIT, UNTEN = 500, 790, 1130                                     # Untertitel: Mitte, Höchstbreite, Höhe
HOCH = dict(s30=655, n08=822, s03=1190, s16=1198, s19=335, s25=1190, s35=690, n02=1195, n04=1195, n05=430, n09=690)     # {Bild: andere Höhe}, wo sonst Mund, Torte oder Schild verdeckt wären
HELL, GELB = {"s24", "s26", "s31", "n09", "n05"}, (255, 241, 130)        # Bilder mit viel Orange: Schlüsselwort hellgelb
# Schlüsselwörter je Zeile (Nummern der Wörter)
SCHLUESSEL = dict(l01=(2, 5, 6, 8, 9), l02=(8, 9), l03=(0, 4, 11, 12), l04=(3, 7, 8), l05=(6, 12), l06=(6,), l07=(5, 14), l08=(6, 7), l09=(2, 5), l10=(5, 10), l11=(3, 6), l12=(2, 9, 10, 12), l13=(3, 4, 7, 11), l14=(5,), l15=(5, 10, 11), l16=(7,), l17=(8, 9),
                  l18=(3, 4, 12), l19=(6, 8, 14), l20=(4, 10), l21=(11, 12), l22=(3, 9), l23=(8, 13, 14), l24=(5, 8), l25=(6, 8), l26=(3, 6))
STOSS = dict(n08=.04, s02=.05, s05=.03, n01=.03, s41=.07, n02=.04, n12=.05, n03=.03, s07=.03, n04=.05, n05=.03, s39=.05, n06=.05, s15=.03, s16=.04, s18=.08, s19=.10, s20=.04, n07=.08, s21=.08, s26=.05, s28=.08, s43=.06, n10=.05, s30=.07, s31=.05, n09=.08, s32=.10, s33=.03, s34=.07, s35=.04, n11=.05)


def clip01(x): return min(1., max(0., x))


def feder(x):
    x = clip01(x); return 1 + 2.4 * (x - 1) ** 3 + 1.4 * (x - 1) ** 2


@functools.lru_cache(None)
def F(pfad, gr): return ImageFont.truetype(pfad, int(gr))


def passt(pfad, gr, text, breite):
    while gr > 24 and F(pfad, gr).getlength(text) > breite: gr -= 2
    return gr


def _vor(im):
    a = np.asarray(im, np.float32) / 255.; a = a.copy(); a[..., :3] *= a[..., 3:]; return a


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


KLEIN = set("der die das den dem des ein eine einen einem einer mein meine meinen meinem meiner dein deine deinem seine seinen ihre ihrem keine einzige in im an am auf aus bei beim mit nach von vom zu zum zur über unter vor für um seit ob als wie und oder aber denn dass wenn was wer nur ganz so sehr noch schon auch viel jede jeden diese diesen manche drei vierzig zwei acht elf bis doch ins bloß".split())
KURZ = set("ich du er sie es wir man mich dich ihn ihm mir dir sich auf an raus runter weg um wieder da durch".split())


def _teilen(T):
    """bester Umbruch für einen Satz: Sinneinheiten bleiben zusammen (kein Artikel oder Verhältniswort am Ende, kein loses Fürwort am Anfang), Kommas trennen gern"""
    n = len(T); rein = lambda w: re.sub(r"[^A-Za-zÄÖÜäöüß]", "", w); K = [0.] + [1e9] * n; V_ = [0] * (n + 1)
    for j in range(1, n + 1):
        for i in range(max(0, j - 5), j):
            g = T[i:j]; c = len(" ".join(g))
            if c > 21 or K[i] > 1e8: continue
            k = .34 + .5 * ((c - 13) / 8) ** 2 + 1.1 * sum(w[-1] in ",:" for w in g[:-1])
            if len(g) == 1: k += .2 if c >= 10 else .8 if c >= 7 else 1.7
            if j < n and g[-1][-1] not in ",:;":
                w, m = rein(g[-1]), rein(T[j]); k += .25 + 1.3 * (w.lower() in KLEIN) + .8 * (m in KURZ) + .7 * (m[:1].isupper() and w[:1].islower() and re.search(r"(e|en|er|es|em)$", w) is not None)
            if K[i] + k < K[j]: K[j], V_[j] = K[i] + k, i
    A, j = [], n
    while j: A.append((V_[j], j)); j = V_[j]
    return A[::-1]


# von Hand gesetzt, wo der Umbruch sonst eine Wendung zerreißt: {Zeile: erstes Wort jedes Häppchens}
BRUCH = dict(l01=(0, 3, 7), l02=(0, 3, 4, 7), l07=(0, 2, 4, 7, 9, 12, 15), l10=(0, 3, 6, 7, 10), l14=(0, 3, 5), l15=(0, 3, 5, 7, 10), l17=(0, 2, 4, 7), l20=(0, 3, 5, 9, 10), l23=(0, 3, 6, 10, 13, 14), l24=(0, 3, 6))


def _gruppen():
    """Untertitel in Häppchen von meist zwei bis vier Wörtern, umbrochen nach Sinneinheiten"""
    G = []
    for z in sorted(TL):
        W = TL[z]["woerter"]; T = ST.ZEILE[z].split(); assert len(W) == len(T), z; i = 0
        if z in BRUCH: b = BRUCH[z] + (len(T),); G += [(z, [(T[q], W[q][1], W[q][2], q) for q in range(u, v)]) for u, v in zip(b, b[1:])]; continue
        for k in range(len(T)):
            if T[k][-1] in ".!?:" or k + 1 == len(T): G += [(z, [(T[q], W[q][1], W[q][2], q) for q in range(i + a, i + b)]) for a, b in _teilen(T[i:k + 1])]; i = k + 1
    out = []
    for i, (z, g) in enumerate(G):
        a = g[0][1] - .05; n = G[i + 1][1][0][1] - .05 if i + 1 < len(G) else 1e9; out.append(dict(z=z, w=g, a=max(0, a) if i else -1., e=min(n, g[-1][2] + .45)))
    return out


UT = _gruppen()


@functools.lru_cache(900)
def _wort(w, gr, farbe, rand, pfad=NUNITO):
    f = F(pfad, gr); l = f.getlength(w); h = int(gr * 1.5); p = rand + 16; im = Image.new("RGBA", (int(l) + 2 * p, h + 2 * p), (0, 0, 0, 0)); o = ((im.width - l) / 2, p + gr * .06); s = im.copy(); ImageDraw.Draw(s).text((o[0], o[1] + 7), w, font=f, fill=(0, 0, 0, 200), stroke_width=rand, stroke_fill=(0, 0, 0, 200)); im = s.filter(ImageFilter.GaussianBlur(7)); ImageDraw.Draw(im).text(o, w, font=f, fill=farbe, stroke_width=rand, stroke_fill=SCHWARZ); return _vor(im)


def untertitel(B, t):
    g = next((g for g in UT if g["a"] <= t < g["e"]), None)
    if not g: return
    sid = _bild_bei(g["w"][0][1] + .02)[0]; fremd = g["z"] in ST.FREMD; W = [w[0] for w in g["w"]]; gr = passt(NUNITO, 100, " ".join(W), BREIT - 30); r = max(10, gr // 7); q = clip01((t - g["a"]) / .13); s = .84 + .16 * feder(q); y = HOCH.get(sid, UNTEN); luecke = F(NUNITO, gr).getlength(" ") * .95 + 4; L = [F(NUNITO, gr).getlength(w) for w in W]; x = MITTE - (sum(L) + luecke * (len(W) - 1)) * s / 2; z = 4 * math.sin(t * 90) * math.exp(-5 * (t - g["a"])) if fremd else 0
    for (w, a, e, k), l in zip(g["w"], L):
        f = EIS if fremd else (GELB if sid in HELL else ORANGE) if k in SCHLUESSEL.get(g["z"], ()) else WEISS; im = _wort(w, gr, f, r); setze(B, im, x + l * s / 2 + z, y, s * (1 + .05 * math.sin(clip01((t - a + .04) / .18) * math.pi)), 0, clip01(q * 3)); x += (l + luecke) * s


# ------------------------------------------------------------------ gezeichnete Geräuschwörter wie im Comic (zu hören ist nur die Stimme)
# Bild: (Wort, x, y, Größe, Drehung, Farbe, Zeile, Wort ab, Versatz in s, Dauer in s)
LAUTE = dict(n03=("CHRRRR", 655, 500, 150, 14, (255, 241, 130), "l06", 0, .10, 9.), s39=("KNAAARZ", 640, 560, 165, -9, (255, 172, 38), "l09", 2, -.05, 9.), n11=("KNARR", 640, 560, 175, -10, (255, 172, 38), "l25", 8, -.06, 9.))


def lautwort(B, t):
    sid, _, a, e = _bild_bei(t)
    if sid not in LAUTE: return
    w, x, y, gr, dr, f, z, k, v, d = LAUTE[sid]; los = TL[z]["woerter"][k][1] + v; q = t - los
    if q < 0 or q > d: return
    n = len(w); G = [int(gr * (.82 + .30 * i / max(1, n - 1))) for i in range(n)]; L = [F(BANGERS, g).getlength(c) * .97 for c, g in zip(w, G)]; ges = sum(L); r = math.radians(dr); u = -ges / 2; weg = clip01((d - q) / .12)
    for i, (c, l, g) in enumerate(zip(w, L, G)):
        p = clip01((q - .045 * i) / .16); m = u + l / 2; u += l; zi = math.sin(t * 17 + i * 1.7)
        if p > 0: setze(B, _wort(c, g, f, max(9, g // 11), BANGERS), x + m * math.cos(r) + 2 * zi, y - m * math.sin(r) + 3 * math.sin(t * 13 + i * 2.1), (.55 + .45 * feder(p)) * (.6 + .4 * weg), dr + 3 * zi, clip01(p * 3) * weg)


# ------------------------------------------------------------------ Bild
@functools.lru_cache(3)
def _roh(i):
    for k in (i, i - i % 2, i - i % 2 - 2):
        p = os.path.join(ROH, f"f_{k:05d}.jpg")
        if os.path.exists(p): return cv2.imread(p)[..., ::-1]
    return None


def beben(T, k):
    """ruhiges Wackeln wie von Hand gehalten, in Bildpunkten"""
    return k * (math.sin(T * 23.1) + .6 * math.sin(T * 37.7 + 1.3)), k * (math.sin(T * 27.3 + .7) + .6 * math.sin(T * 41.9 + 2.1))


def bild(n):
    sid, _, a, e = next(b for b in BILDER if b[2] <= n < b[3]); t, u, T = (n - a) / FPS, (n - a) / max(1, e - a - 1), n / FPS; R = _roh(n)
    if R is None: R = np.full((BH, BW, 3), 60, np.uint8)
    z0, z1, x0, x1, y0, y1, b = FAHRT.get(sid, (1.02, 1.06, 0, 0, 0, 0, 0)); w = u * u * (3 - 2 * u); s = z0 + (z1 - z0) * w + STOSS.get(sid, 0) * math.exp(-t / .06); bx, by = beben(T, b); rand = (s - 1) * .5 * BW - 1; bx, by = max(-rand, min(rand, bx + (x0 + (x1 - x0) * w) * BW)), max(-rand, min(rand, by + (y0 + (y1 - y0) * w) * BH)); k = BW / R.shape[1] * s; cx, cy = R.shape[1] / 2, R.shape[0] * .46
    M = np.float32([[k, 0, BW / 2 - k * cx + bx], [0, k, BH * .46 - k * cy + by]]); B = cv2.warpAffine(R, M, (BW, BH), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE).astype(np.float32); lautwort(B, T); untertitel(B, T); return np.clip(B, 0, 255).astype(np.uint8)


def main():
    if sys.argv[1:2] == ["bild"]: cv2.imwrite(sys.argv[3], bild(min(ENDE - 1, int(round(float(sys.argv[2]) * FPS))))[..., ::-1], [cv2.IMWRITE_JPEG_QUALITY, 93]); return
    k, m = map(int, (sys.argv[1] if len(sys.argv) > 1 else "0/1").split("/")); os.makedirs(AUS, exist_ok=True); cv2.setNumThreads(1)
    for n in range(ENDE * k // m, ENDE * (k + 1) // m): cv2.imwrite(os.path.join(AUS, f"f_{n:05d}.jpg"), bild(n)[..., ::-1], [cv2.IMWRITE_JPEG_QUALITY, 95])
    print("fertig", k, ENDE, flush=True)


if __name__ == "__main__":
    main()
