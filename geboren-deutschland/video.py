"""Bildlage: gezeichnete Bilder (jedes zweite, 1080×1920) → 30 Bilder je Sekunde mit weicher 2D-Kamerafahrt, Beben und Untertiteln.
Alles Lesbare liegt im sicheren Bereich (y 288–1248, rechts bis x 905).

  vx/bin/python video.py [teil/teile]          -> $FRAMES/f_*.jpg (sonst /dev/shm/geboren)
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
ROH, AUS = os.environ.get("ROH", os.path.join(HIER, "build", "roh")), os.environ.get("FRAMES", "/dev/shm/geboren")
BW, BH, FPS = 1080, 1920, 30
WEISS, SCHWARZ, ROT = (250, 246, 236), (14, 11, 14), (236, 50, 40)                                     # wie im Bild: Papierweiß, Tusche, ein einziges Rot
SCHRIFT, TITEL = (os.path.join(HIER, "assets", "fonts", n) for n in ("Vollkorn.ttf", "Fell-SC.ttf"))
MITTE, BREIT, UNTEN = 500, 790, 1130                                     # Untertitel: Mitte, Höchstbreite, Höhe
HOCH = dict(h15=335, m05=335, n2=1200, h10=335, k03=335, x01=430, c01=318, m01=420, m03=335, m02=1195)                          # {Bild: andere Höhe}, wo unten etwas Wichtiges steht
STUMM = {("l03", k) for k in range(5, 12)}                               # Häppchen ohne Untertitel (steht schon groß als Titel da)
# Schlüsselwörter je Zeile (Nummern der Wörter)
SCHLUESSEL = dict(l01=(5,), l02=(7,), l03=(2, 3, 4), l04=(8,), l05=(3, 11, 12), l06=(3, 5, 6), l07=(8,), l08=(7, 8, 18), l09=(7, 15, 16), l10=(4, 5, 6), l11=(5, 11, 13), l12=(7, 11, 12), l13=(0, 1), l14=(2, 3, 8, 9, 13), l15=(5, 6), l16=(5, 6, 11, 12), l17=(5, 6, 8),
                  l18=(4, 9), l19=(1, 4, 5, 13, 14), l20=(10, 11, 17, 19), l21=(4, 5, 10), l22=(8, 10), l23=(7, 12))
STOSS = dict(h17=.10, h15=.06, m05=.04, z02=.05, n1=.04, g01=.05, g02=.10, h04=.03, k01=.05, k02=.09, k03=.05, n2=.05, h06=.04, h07=.07, h09=.05, k06=.04, x01=.05, h11=.07, h12=.05, h13=.03, k12=.05, k13=.05, n3=.09, m01=.03, j02=.05, j03=.10, h14=.07, z01=.03)
BLITZ = {"h17": .30, "j03": .55, "h14": .35}                                         # {Bild: Stärke} kurzes Mondlicht beim Schnitt, nur wo die Szene es hergibt


def clip01(x): return min(1., max(0., x))


def feder(x):
    x = clip01(x); return 1 + 2.4 * (x - 1) ** 3 + 1.4 * (x - 1) ** 2


@functools.lru_cache(None)
def F(pfad, gr):
    f = ImageFont.truetype(pfad, int(gr))
    if pfad == SCHRIFT:
        try: f.set_variation_by_axes([900])
        except OSError: pass
    return f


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


KLEIN = {"der", "die", "das", "dein", "deine", "ein", "eine", "einen", "in", "im", "am", "an", "und", "aus", "zu", "dem", "den", "zwischen", "über", "keine", "manche", "nur", "ist", "als", "für", "bei", "nach", "wer", "aber", "dann", "diesen", "diesem", "zwei"}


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
BRUCH = dict(l06=(0, 2, 4), l07=(0, 3, 5), l08=(0, 4, 7, 9, 11, 14, 16), l09=(0, 2, 4, 8, 11, 14), l12=(0, 2, 4, 6, 8, 10), l13=(0, 3, 4), l14=(0, 2, 4, 7, 10, 12), l19=(0, 2, 4, 6, 9, 11, 13), l20=(0, 4, 8, 12, 15, 18), l23=(0, 3, 5, 8, 10))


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
        a = g[0][1] - .05; n = G[i + 1][1][0][1] - .05 if i + 1 < len(G) else 1e9; out.append(dict(z=z, w=g, a=max(0, a), e=min(n, g[-1][2] + .45)))
    return out


UT = _gruppen()


@functools.lru_cache(900)
def _wort(w, gr, farbe, rand, pfad=SCHRIFT, weit=0):
    """ein Wort mit Tuscherand und weichem Schatten; weit = Sperrung in Bildpunkten"""
    f = F(pfad, gr); L = [f.getlength(c) + weit for c in w] if weit else [f.getlength(w)]; l = sum(L); h = int(gr * 1.6); p = rand + 18; im = Image.new("RGBA", (int(l) + 2 * p, h + 2 * p), (0, 0, 0, 0)); x0, y0 = (im.width - l) / 2, p
    def male(d, dy, **k):
        x = x0
        for c, b in zip(w, L) if weit else [(w, l)]: d.text((x, y0 + dy), c, font=f, **k); x += b
    s = im.copy(); male(ImageDraw.Draw(s), 7, fill=(0, 0, 0, 210), stroke_width=rand, stroke_fill=(0, 0, 0, 210)); im = s.filter(ImageFilter.GaussianBlur(7)); d = ImageDraw.Draw(im); male(d, 0, fill=SCHWARZ, stroke_width=rand, stroke_fill=SCHWARZ); male(d, 0, fill=farbe); return _vor(im)


def untertitel(B, t):
    g = next((g for g in UT if g["a"] <= t < g["e"]), None)
    if not g or (g["z"], g["w"][0][3]) in STUMM: return
    sid = _bild_bei(g["w"][0][1] + .02)[0]; W = [w[0] for w in g["w"]]; gr = passt(SCHRIFT, 112, " ".join(W), BREIT - 30); r = max(10, gr // 7); q = clip01((t - g["a"]) / .13); s = .86 + .14 * feder(q); y = HOCH.get(sid, UNTEN); luecke = F(SCHRIFT, gr).getlength(" ") * .95 + 4; L = [F(SCHRIFT, gr).getlength(w) for w in W]; x = MITTE - (sum(L) + luecke * (len(W) - 1)) * s / 2
    for (w, a, e, k), l in zip(g["w"], L): im = _wort(w, gr, ROT if k in SCHLUESSEL.get(g["z"], ()) else WEISS, r); setze(B, im, x + l * s / 2, y, s * (1 + .05 * math.sin(clip01((t - a + .04) / .18) * math.pi)), 0, clip01(q * 3)); x += (l + luecke) * s


# ------------------------------------------------------------------ Titel und Beschriftungen
def _zt(z, k=0, ende=False): w = TL[z]["woerter"][k]; return w[2 if ende else 1]


def stempel(B, text, x, y, gr, t, a, e, farbe=WEISS, weit=6, dreh=0., pfad=TITEL):
    """Titel schlägt wie ein Stempel auf und bleibt leicht unruhig stehen, wie von Hand gezeichnet"""
    if not a <= t < e: return
    q = clip01((t - a) / .12); r = int(t * 8); s = 1 + .55 * (1 - q) ** 2; al = clip01(q * 4) * clip01((e - t) / .10); setze(B, _wort(text, gr, farbe, max(9, gr // 9), pfad, weit), x + 1.6 * math.sin(r * 2.7), y + 1.6 * math.cos(r * 1.9), s, dreh + .35 * math.sin(r * 1.3), al)


def pfeil(B, P, t, a, e, farbe=ROT, dick=13):
    """gebogener Pfeil, zieht sich in 0,15 s auf"""
    if not a <= t < e: return
    q = clip01((t - a) / .15); (x0, y0), (x1, y1), (x2, y2) = P; n = max(2, int(24 * q)); u = np.linspace(0, q, n)[:, None]; K = ((1 - u) ** 2 * np.array((x0, y0)) + 2 * u * (1 - u) * np.array((x1, y1)) + u ** 2 * np.array((x2, y2))) * 8; L = [K.astype(np.int32)]
    if q > .8: d = K[-1] - K[-2]; w = math.atan2(d[1], d[0]); L += [np.array([K[-1], K[-1] + 8 * 46 * np.array((math.cos(w + s * 2.55), math.sin(w + s * 2.55)))]).astype(np.int32) for s in (-1, 1)]
    for f, b in ((SCHWARZ, dick + 13), (farbe, dick)): cv2.polylines(B, L, False, f, b, cv2.LINE_AA, 3)


def beschriftung(B, t):
    S, D = P["start"], P["dauer"]; ab = lambda b: (S[b], S[b] + D[b])
    a, e = ab("h02"); stempel(B, "DU", 232, 372, 150, t, a + .06, e, ROT); pfeil(B, ((330, 392), (420, 330), (446, 420)), t, a + .14, e)
    a, e = ab("g01"); stempel(B, "WO WIRST DU", 540, 318, 118, t, a + .03, e - .02); stempel(B, "GEBOREN?", 540, 446, 150, t, a + .16, e - .02, ROT)
    a, e = ab("g02"); stempel(B, "DEUTSCHLAND", 520, 392, 104, t, max(a + .06, _zt("l03", 11) - .05), e)
    a, e = ab("h11"); stempel(B, "6. JANUAR", 540, 345, 118, t, _zt("l14", 2) - .04, e)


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
    M = np.float32([[k, 0, BW / 2 - k * cx + bx], [0, k, BH * .46 - k * cy + by]]); B = cv2.warpAffine(R, M, (BW, BH), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE).astype(np.float32); 
    if sid in BLITZ: B += (np.float32((206, 222, 255)) - B) * BLITZ[sid] * math.exp(-t / .07)
    beschriftung(B, T); untertitel(B, T); return np.clip(B, 0, 255).astype(np.uint8)


def main():
    if sys.argv[1:2] == ["bild"]: cv2.imwrite(sys.argv[3], bild(min(ENDE - 1, int(round(float(sys.argv[2]) * FPS))))[..., ::-1], [cv2.IMWRITE_JPEG_QUALITY, 93]); return
    k, m = map(int, (sys.argv[1] if len(sys.argv) > 1 else "0/1").split("/")); os.makedirs(AUS, exist_ok=True); cv2.setNumThreads(1)
    for n in range(ENDE * k // m, ENDE * (k + 1) // m): cv2.imwrite(os.path.join(AUS, f"f_{n:05d}.jpg"), bild(n)[..., ::-1], [cv2.IMWRITE_JPEG_QUALITY, 95])
    print("fertig", k, ENDE, flush=True)


if __name__ == "__main__":
    main()
