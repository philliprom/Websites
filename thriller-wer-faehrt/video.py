"""Bildlage: gezeichnete Bilder (jedes zweite, 1080×1920) → 30 Bilder je Sekunde mit weicher 2D-Kamerafahrt, Beben, Untertiteln und Leuchtanzeige.
Die Anzeige „KURVE IN 0:41“ läuft mit: 0:30 und 0:15 stehen genau da, wo der Erzähler sie nennt, 0:00 beim letzten Wort (Abweichung von der Echtzeit: video.py uhr).

Alles Lesbare liegt im sicheren Bereich (y 288–1248, rechts bis x 905).

  vx/bin/python video.py [teil/teile]          -> $FRAMES/f_*.jpg (sonst /dev/shm/werfaehrt)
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
ROH, AUS = os.environ.get("ROH", os.path.join(HIER, "build", "roh")), os.environ.get("FRAMES", "/dev/shm/werfaehrt")
BW, BH, FPS = 1080, 1920, 30
WEISS, SCHWARZ, ORANGE = (255, 255, 255), (12, 8, 16), (255, 172, 38)                                 # Erzähler: weiß, Schlüsselwort orange
ROLLE = dict(er=(120, 226, 255), huber=(168, 240, 140))                                              # der Mann mit dem Kaffee: eisblau; der Lokführer: hellgrün
NUNITO = os.path.join(HIER, "assets", "fonts", "Nunito-Black.ttf")
MITTE, BREIT, UNTEN = 500, 790, 1130                                     # Untertitel: Mitte, Höchstbreite, Höhe
HOCH = dict(b02=1200, w12=1200, w13=1200, w14=1165, b09=1165, k05=1190, k09=1200, k10=1058, k11=1190, k16=1180)                                                            # {Bild: andere Höhe}, wo sonst Mund, Hand oder Schild verdeckt wären
HELL, GELB = set(), (255, 241, 130)                                      # Bilder mit viel Orange: Schlüsselwort hellgelb
# Schlüsselwörter je Zeile (Nummern der Wörter)
SCHLUESSEL = dict(l01=(2, 4), l02=(2, 10), l03=(1, 2, 3), l04=(4,), l06=(4, 6), l09=(1, 4, 5), l10=(0, 5), l11=(3, 9), l12=(8, 10, 12), l13=(4, 6, 7), l15=(3, 9, 10), l16=(5, 8, 12), l18=(1, 2), l19=(3, 5, 7), l20=(5, 9), l21=(4,), l23=(1, 8), l24=(7, 8, 9),
                  l25=(1, 2), l26=(9, 10, 11, 14, 15), l29=(3, 6, 7, 8, 9), l30=(3, 5))
STOSS = dict(b4b=.05, b05=.06, b06=.05, a03=.03, b08=.06, b09=.08, a04=.04, b10=.04, w03=.05, w05=.05, w07=.04, w10=.07, a05=.05, w13=.07, w14=.08, w16=.04, w17=.06, w19=.10, k02=.06, k04=.05, k09=.04, k12=.04, k13=.05, k15=.06, k16=.04)
WAGEN = dict(b10=8, w01=7, w02=6, w03=5, w04=5, w05=4, w06=3, w07=3, w08=2, w09=2, w10=2, a05=2, w11=2, w12=2, w13=2, w14=2, w15=2, w16=1, w17=1, w18=1, w19=1, k01=1, k02=1, k03=1, k04=1, k05=1, k06=1, k07=1, k08=1)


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
BRUCH = dict()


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
def _wort(w, gr, farbe, rand):
    f = F(NUNITO, gr); l = f.getlength(w); h = int(gr * 1.5); p = rand + 16; im = Image.new("RGBA", (int(l) + 2 * p, h + 2 * p), (0, 0, 0, 0)); o = ((im.width - l) / 2, p + gr * .06); s = im.copy(); ImageDraw.Draw(s).text((o[0], o[1] + 7), w, font=f, fill=(0, 0, 0, 200), stroke_width=rand, stroke_fill=(0, 0, 0, 200)); im = s.filter(ImageFilter.GaussianBlur(7)); ImageDraw.Draw(im).text(o, w, font=f, fill=farbe, stroke_width=rand, stroke_fill=SCHWARZ); return _vor(im)


def untertitel(B, t):
    g = next((g for g in UT if g["a"] <= t < g["e"]), None)
    if not g: return
    sid = _bild_bei(g["w"][0][1] + .02)[0]; fremd = g["z"] in ST.FREMD; W = [w[0] for w in g["w"]]; gr = passt(NUNITO, 100, " ".join(W), BREIT - 30); r = max(10, gr // 7); q = clip01((t - g["a"]) / .13); s = .84 + .16 * feder(q); y = HOCH.get(sid, UNTEN); luecke = F(NUNITO, gr).getlength(" ") * .95 + 4; L = [F(NUNITO, gr).getlength(w) for w in W]; x = MITTE - (sum(L) + luecke * (len(W) - 1)) * s / 2; z = 4 * math.sin(t * 90) * math.exp(-5 * (t - g["a"])) if fremd else 0
    for (w, a, e, k), l in zip(g["w"], L):
        f = ROLLE[ST.WER[g["z"]]] if fremd else (GELB if sid in HELL else ORANGE) if k in SCHLUESSEL.get(g["z"], ()) else WEISS; im = _wort(w, gr, f, r); setze(B, im, x + l * s / 2 + z, y, s * (1 + .05 * math.sin(clip01((t - a + .04) / .18) * math.pi)), 0, clip01(q * 3)); x += (l + luecke) * s


# ------------------------------------------------------------------ Leuchtanzeige mit Countdown (Punktraster wie im Zug)
PUNKTE = {k: v.split() for k, v in {"A": "01110 10001 10001 11111 10001 10001 10001", "E": "11111 10000 10000 11110 10000 10000 11111", "G": "01110 10001 10000 10111 10001 10001 01110", "I": "111 010 010 010 010 010 111", "K": "10001 10010 10100 11000 10100 10010 10001",
          "N": "10001 11001 10101 10011 10001 10001 10001", "R": "11110 10001 10001 11110 10100 10010 10001", "U": "10001 10001 10001 10001 10001 10001 01110", "V": "10001 10001 10001 10001 10001 01010 00100", "W": "10001 10001 10001 10101 10101 11011 10001",
          "0": "01110 10001 10001 10001 10001 10001 01110", "1": "00100 01100 00100 00100 00100 00100 01110", "2": "01110 10001 00001 00010 00100 01000 11111", "3": "11110 00001 00001 01110 00001 00001 11110", "4": "00010 00110 01010 10010 11111 00010 00010",
          "5": "11111 10000 11110 00001 00001 10001 01110", "6": "00110 01000 10000 11110 10001 10001 01110", "7": "11111 00001 00010 00100 01000 01000 01000", "8": "01110 10001 10001 01110 10001 10001 01110", "9": "01110 10001 10001 01111 00001 00010 01100",
          "F": "11111 10000 10000 11110 10000 10000 10000", "L": "10000 10000 10000 10000 10000 10000 11111", "O": "01110 10001 10001 10001 10001 10001 01110", "T": "11111 00100 00100 00100 00100 00100 00100", "?": "01110 10001 00001 00010 00100 00000 00100",
          "M": "10001 11011 10101 10101 10001 10001 10001", "H": "10001 10001 10001 11111 10001 10001 10001", "/": "00001 00001 00010 00100 01000 10000 10000", ":": "0 1 1 0 1 1 0", " ": "00 00 00 00 00 00 00"}.items()}
AMBER, ALARM = (255, 170, 48), (255, 74, 48); AX0, AX1, AY0, AY1 = 128, 872, 294, 394          # Fläche der Anzeige


@functools.lru_cache(400)
def _punkte(text, p, farbe):
    """Schrift aus leuchtenden Punkten, p = Punktabstand in Bildpunkten; mit weichem Schein"""
    grund = {"Ä": "A", "Ü": "U"}; Q = [PUNKTE[grund.get(c, c)] for c in text]; b = sum(len(q[0]) + 1 for q in Q) - 1; r = 14; o = r + (2 * p if set(text) & set(grund) else 0); f = 4; im = Image.new("L", ((b * p + 2 * r) * f, (7 * p + 2 * o) * f), 0); d = ImageDraw.Draw(im); x = 0
    for q, g in zip(Q, text):
        for j, z in ([(-1.7, "01010")] if g in grund else []) + list(enumerate(q)):      # Umlautpunkte über dem Großbuchstaben
            for i, c in enumerate(z):
                if c == "1": u, v = (r + (x + i + .5) * p) * f, (o + (j + .5) * p) * f; d.ellipse([u - .47 * p * f, v - .47 * p * f, u + .47 * p * f, v + .47 * p * f], fill=255)
        x += len(q[0]) + 1
    k = im.resize((im.width // f, im.height // f), Image.LANCZOS); g = np.asarray(k.filter(ImageFilter.GaussianBlur(p * 1.1)), np.float32) / 255; k = np.asarray(k, np.float32) / 255; a = np.zeros(k.shape + (4,), np.float32); a[..., :3] = np.array(farbe) / 255 * (k + .55 * g)[..., None]; a[..., 3] = np.clip(k, 0, 1); return a


@functools.lru_cache(4)
def _kasten(w=AX1 - AX0, h=AY1 - AY0):
    f = 2; im = Image.new("RGBA", ((w + 24) * f, (h + 24) * f), (0, 0, 0, 0)); d = ImageDraw.Draw(im); d.rounded_rectangle([12 * f, 12 * f, (12 + w) * f, (12 + h) * f], 16 * f, fill=(16, 12, 20, 236), outline=(6, 4, 10, 255), width=6 * f); d.rounded_rectangle([17 * f, 17 * f, (7 + w) * f, (7 + h) * f], 12 * f, outline=(96, 84, 120, 255), width=2 * f)
    im = im.resize((w + 24, h + 24), Image.LANCZOS); return _vor(im)


@functools.lru_cache(1)
def _uhr():
    """Stützstellen (Zeit, Restsekunden). Vor „dreißig“ läuft die Uhr höchstens 12 % schneller als echt, damit sie zu „in einer Minute“ passt."""
    W = lambda z, k: TL[z]["woerter"][k]; ab = W(*ST.UHR["ab"])[1] - .05; d, f = W(ST.UHR["dreissig"], 1)[1] - .10, W(ST.UHR["fuenfzehn"], 0)[1] - .05; return (ab, min(59., 30 + 1.12 * (d - ab))), (d, 30.), (f, 15.), (ENDE / FPS - .20, 0.)


TITEL = ("LOKFÜHRER HOLT KAFFEE", "WER FÄHRT?"); TITEL_BIS = "b01"      # steht ab dem ersten Bild und bis zum Ende dieser Einstellung


def titel(B, t):
    """Der Widerspruch der Geschichte auf einer Anzeige wie im Zug, damit man ihn auch ohne Ton in der ersten Sekunde versteht"""
    ende = next(b[3] for b in BILDER if b[0] == TITEL_BIS) / FPS
    if t >= ende: return
    q = clip01((ende - t) / .14); cx, cy = (AX0 + AX1) / 2, AY0 + 108 - (1 - q) ** 2 * 130; setze(B, _kasten(800, 216), cx, cy, 1, 0, q); setze(B, _punkte(TITEL[0], 6, AMBER), cx, cy - 59, 1, 0, q); setze(B, _punkte(TITEL[1], 13, (255, 88, 44)), cx, cy + 41, 1 + .02 * math.exp(-(t % .957) * 6), 0, q)


def anzeige(B, t):
    U = _uhr(); ab = U[0][0]
    if t < ab: return
    rest = float(np.interp(t, [u[0] for u in U], [u[1] for u in U])); z = int(math.ceil(rest - 1e-6)); q = clip01((t - ab) / .22); dy = (1 - feder(q)) * -90; cx, cy = (AX0 + AX1) / 2, (AY0 + AY1) / 2 + dy; setze(B, _kasten(), cx, cy, 1, 0, clip01(q * 3))
    b = next(b for b in BILDER[::-1] if b[2] / FPS <= t); n = next((WAGEN[c[0]] for c in BILDER[::-1] if c[2] <= b[2] and c[0] in WAGEN), 8); knapp = z <= 15; puls = 1 + (.06 * math.exp(-(1 - rest % 1.) * 7) if knapp and z else 0)
    setze(B, _punkte("KURVE IN", 5, AMBER), AX0 + 130, cy, 1, 0, q); setze(B, _punkte(f"0:{z:02d}", 9, ALARM if knapp else AMBER), cx + 14, cy, puls, 0, q); setze(B, _punkte(f"WAGEN {n}" if b[0] in WAGEN else "200 KM/H", 5, AMBER), AX1 - 132, cy, 1, 0, q)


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
    M = np.float32([[k, 0, BW / 2 - k * cx + bx], [0, k, BH * .46 - k * cy + by]]); B = cv2.warpAffine(R, M, (BW, BH), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE).astype(np.float32); titel(B, T); anzeige(B, T); untertitel(B, T); return np.clip(B, 0, 255).astype(np.uint8)


def main():
    if sys.argv[1:2] == ["uhr"]: U = _uhr(); print("Uhr:", " · ".join(f"{a:.2f} s = {r:.1f}" for a, r in U), "| Tempo gegen Echtzeit:", " / ".join(f"{(r - q) / (b - a):.3f}" for (a, r), (b, q) in zip(U, U[1:]))); return
    if sys.argv[1:2] == ["bild"]: cv2.imwrite(sys.argv[3], bild(min(ENDE - 1, int(round(float(sys.argv[2]) * FPS))))[..., ::-1], [cv2.IMWRITE_JPEG_QUALITY, 93]); return
    k, m = map(int, (sys.argv[1] if len(sys.argv) > 1 else "0/1").split("/")); os.makedirs(AUS, exist_ok=True); cv2.setNumThreads(1)
    for n in range(ENDE * k // m, ENDE * (k + 1) // m): cv2.imwrite(os.path.join(AUS, f"f_{n:05d}.jpg"), bild(n)[..., ::-1], [cv2.IMWRITE_JPEG_QUALITY, 95])
    print("fertig", k, ENDE, flush=True)


if __name__ == "__main__":
    main()
