"""Animierte Einstellungen für ALTE AKTEN · Fall 07.

verschwinden: fünf Kinder stehen vor dem Haus und verschwinden eins nach dem anderen (zwei deckungsgleiche KI-Bilder).
mischen:      dasselbe für ganze Bilder: Leiter da / Leiter weg, Haus heil / Haus brennt / Ruine; „brand“ frisst sich vom Erdgeschoss nach oben.
uhr:          Wanduhr aus dem 3D-Modell mit laufenden Zeigern.   dachball: etwas knallt aufs Dach und rollt herunter.
schild:       Reklametafel mit fünf Umrissen, auf Wunsch im Zeitraffer durch die Jahre.   foto: das Foto dreht sich auf die Rückseite.
Jede Szene bekommt (Einstellung, Zeit, Anteil 0…1, Kamera, video) und gibt das Bild als Helligkeit zurück."""
import functools
import json
import math
import os

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

import wirkung as W

HERE = os.path.dirname(os.path.abspath(__file__))
BW, BH = 1080, 1920
clip01, ease_out, ease_io = W.clip01, W.ease_out, W.ease_io
_xx, _yy = W._xx, W._yy
ANTON = os.path.join(HERE, "assets/fonts/Anton-Regular.ttf")
HAND = os.path.join(HERE, "assets/fonts/HomemadeApple-Regular.ttf")
SCHREIB = os.path.join(HERE, "assets/fonts/SpecialElite-Regular.ttf")


def _weich(x, a, b):
    q = np.clip((x - a) / (b - a), 0, 1)
    return q * q * (3 - 2 * q)


# ---------------------------------------------------------------- fünf Kinder verschwinden
P_FUSS = .820                                  # hier stehen die Schuhe im Bild „kinder“ (0…1)


@functools.lru_cache(4)
def _kindmasken(bw, bh, grenzen):
    """Streifen je Kind mit weichen Rändern; zusammen decken sie das ganze Bild ab. grenzen: (x, Fußhöhe, Neigung) in 0…1 des Bildes
    „kinder“, unterhalb der Füße laufen die Grenzen schräg zwischen den Schatten hindurch."""
    x, y = np.arange(bw, dtype=np.float32)[None] + .5, np.arange(bh, dtype=np.float32)[:, None] + .5
    k = [_weich(x - (gx * bw + neigung * np.maximum(0, y - gy * bh)), -8.0, 8.0) for gx, gy, neigung in grenzen]
    k = [np.ones((bh, bw), np.float32)] + k + [np.zeros((bh, bw), np.float32)]
    return [np.clip(a - b, 0, 1).astype(np.float32) for a, b in zip(k, k[1:])]


@functools.lru_cache(2)
def _gestalt(a, b, V):
    """Umrisse der Kinder (0…1): sie stehen näher als alles hinter ihnen (Tiefenkarten); die Beine heben sich dunkel vom hellen Schnee ab."""
    D = [cv2.imread(os.path.join(V.HERE, V.P.BILDER[n]["tiefe"]), cv2.IMREAD_GRAYSCALE).astype(np.float32) / 255 for n in (a, b)]
    d = cv2.resize(_weich(D[0] - D[1], .045, .085).astype(np.float32), (BW, BH), interpolation=cv2.INTER_CUBIC)
    A, B = V.quelle(a)[0], V.quelle(b)[0]
    fuss = P_FUSS * BH
    y = np.arange(BH, dtype=np.float32)[:, None]
    beine = _weich(cv2.GaussianBlur(B - A, (0, 0), 1.5), .05, .11) * _weich(y, .685 * BH, .70 * BH) * (1 - _weich(y, fuss - 14, fuss + 6))
    return np.clip(cv2.GaussianBlur(np.maximum(d, beine), (0, 0), 2.2), 0, 1).astype(np.float32)


def verschwinden(s, t, u, f, V):
    e = s["weg"]
    A, B = V.quelle(e.get("bild", "kinder"))[0], V.quelle(e.get("leer", "haus"))[0]
    U = _gestalt(e.get("bild", "kinder"), e.get("leer", "haus"), V)
    m = np.zeros((BH, BW), np.float32)
    leucht = np.zeros((BH, BW), np.float32)
    geist = np.zeros((BH, BW), np.float32)
    M = _kindmasken(BW, BH, tuple(e["grenzen"]))
    for k, ti in zip(e["folge"], e["zeiten"]):
        d = t - ti
        if d < -.0001:
            m = m + M[k]
        else:
            m = m + M[k] * (.75 if d < .034 else .30 if d < .067 else .55 if d < .10 else max(0.0, .25 - d) * 1.4)      # zuckt noch zweimal und ist weg
            leucht = leucht + M[k] * math.exp(-d / .045)
            geist = geist + M[k] * math.exp(-d / .22)
    L = B + (A - B) * m
    if leucht.any() or geist.any():                                   # das Kind glüht als heller Umriss nach, der Schein liegt kurz auf dem Schnee
        hof = cv2.resize(cv2.GaussianBlur(cv2.resize(U * leucht, (BW // 4, BH // 4), interpolation=cv2.INTER_AREA), (0, 0), 16), (BW, BH))
        L = L + U * (1.15 * leucht + .34 * geist) + .55 * hof * (.25 + L)
    return V.aufnahme(e.get("bild", "kinder"), f, statt=L.astype(np.float32))


# ---------------------------------------------------------------- von einem Bild ins andere
@functools.lru_cache(4)
def _unterschied(a, b, V):
    """Wo sich zwei deckungsgleiche Bilder unterscheiden (0…1), weich."""
    d = cv2.GaussianBlur(np.abs(V.quelle(a)[0] - V.quelle(b)[0]), (0, 0), 5)
    return _weich(d, .03, .12).astype(np.float32)


@functools.lru_cache(3)
def _form(ecken, weich=9):
    m = np.zeros((BH, BW), np.float32)
    cv2.fillPoly(m, [np.int32(np.float32(ecken) * (BW, BH))], 1.0, cv2.LINE_AA)
    return cv2.GaussianBlur(m, (0, 0), weich)


@functools.lru_cache(3)
def _reihenfolge(art, seed=5):
    """Wann ist welcher Bildpunkt dran (0…1)? brand: vom Erdgeschoss nach oben, ausgefranst."""
    n = .60 * cv2.resize(W._kachel(seed), (BW, BW), interpolation=cv2.INTER_CUBIC)
    n = np.vstack([n, n[::-1]])[:BH] + .40 * np.tile(cv2.resize(W._kachel(seed + 1), (360, 360), interpolation=cv2.INTER_CUBIC), (6, 3))[:BH]
    o = .62 * np.clip((.70 - _yy) / .44, 0, 1) + .38 * np.clip(np.abs(_xx - .5) * 1.5, 0, 1)
    o = .60 * o + .40 * n
    return ((o - o.min()) / (o.max() - o.min())).astype(np.float32)


@functools.lru_cache(1)
def _hauswand():
    m = np.zeros((BH, BW), np.float32)                              # Umriss des Hauses im Bild „haus“
    cv2.fillPoly(m, [np.int32(np.float32([(.10, .70), (.10, .56), (.15, .43), (.22, .36), (.40, .36), (.50, .31), (.60, .36), (.85, .36), (.92, .44), (.92, .56), (.95, .70)]) * (BW, BH))], 1.0)
    return cv2.GaussianBlur(m, (0, 0), 14)


def mischen(name, e, t, V):
    """Bild name geht ab e["ab"] in e["mit"] über. art: blitz (ein Zucken), brand (Feuer frisst sich durch)."""
    d = t - e["ab"]
    A = W.brennen(V.quelle(name)[0], t, name, e["brannte"]) if e.get("brannte") else V.quelle(name)[0]
    if e.get("brennt") and d > 0:
        B = W.brennen(V.quelle(e["mit"])[0], t, e["mit"], e["brennt"])
    else:
        B = V.quelle(e["mit"])[0]
    if d < 0:
        return A
    if e.get("art") == "brand":
        q = clip01(d / e.get("dauer", .8)) * 1.25 - .12
        o = _reihenfolge("brand")
        w = _weich(q - o, -.02, .10)
        saum = np.exp(-((q - o) / .035) ** 2) * (1 - clip01(d / e.get("dauer", .8))) * _hauswand()          # Glut nur am Haus, nicht im Schnee
        return (A * (1 - w) + B * w + .75 * saum).astype(np.float32)
    w = 1.0 if d > .17 else (.85, .15, .95, .35, 1.0, 1.0)[int(d * 30)]
    L = A + (B - A) * w
    if d < .30:
        U = _unterschied(name, e["mit"], V)
        if "form" in e:                                             # nur das Ding selbst blitzt auf, nicht die ganze Wand
            U = np.maximum(.10 * U, _form(e["form"], e.get("weich", 9)))
        L = L + U * .9 * math.exp(-d / .06)
    return L.astype(np.float32)


# ---------------------------------------------------------------- Wanduhr
@functools.lru_cache(2)
def _zeiger(n):
    im = cv2.imread(os.path.join(HERE, "assets", f"uhr_{n}.png"), cv2.IMREAD_UNCHANGED).astype(np.float32) / 255.0
    return (im[..., :3] @ np.array([.16, .52, .32], np.float32)) * im[..., 3], im[..., 3]


def _hhmm(z):
    a, b = z.split(":")
    return int(a) * 60 + int(b)


def _drehen(q, w, m, schatten=0):
    M = cv2.getRotationMatrix2D(m, -w, 1.0)
    M[:, 2] += schatten
    return cv2.warpAffine(q, M, (BW, BH), flags=cv2.INTER_LINEAR)


def uhr(s, t, u, f, V):
    """s["uhr"] = dict(von="23:50", bis="00:30", ab=Sekunden, dauer=…); ohne bis steht sie (Minutenzeiger zuckt weiter)."""
    e = s["uhr"]
    g = V.quelle("uhr")[0]
    c = tuple(json.load(open(os.path.join(HERE, "raum", "bild", "uhr.json")))["mitte"][:2])
    a = _hhmm(e["von"])
    ziel = _hhmm(e.get("bis", e["von"]))
    if ziel < a:
        ziel += 720 if ziel + 720 >= a else 1440
    d = clip01((t - e.get("ab", s["t0"])) / e.get("dauer", .5))
    q = ease_io(d)
    mi = a + (ziel - a) * q
    tempo = (ziel - a) * (6 * d * (1 - d)) / max(.05, e.get("dauer", .5)) / 30 if 0 < d < 1 else 0.0      # Minuten je Einzelbild
    if d >= 1 or "bis" not in e:
        tick = (t * 2.0) % 1.0
        mi += .12 * math.exp(-tick / .05) * math.cos(tick * 90)
    n = int(np.clip(abs(tempo) * 6 / 5, 1, 9))                      # Bewegungsunschärfe des Minutenzeigers
    L = g.copy()
    lagen = [("h", [mi * .5]), ("m", [(mi + tempo * (k / n - .5)) * 6 for k in range(n)])]
    for name, w in lagen:                                           # erst die Schatten
        A = sum(_drehen(_zeiger(name)[1], x, c, (15, 17)) for x in w) / len(w)
        L = L * (1 - .52 * cv2.GaussianBlur(A, (0, 0), 7))
    for name, w in lagen:
        q_, a_ = _zeiger(name)
        A = sum(_drehen(a_, x, c) for x in w) / len(w)
        Q = sum(_drehen(q_, x, c) for x in w) / len(w)
        L = L * (1 - A) + Q
    return V.aufnahme("uhr", f, statt=L.astype(np.float32))


# ---------------------------------------------------------------- etwas knallt aufs Dach
def dachball(s, t, u, f, V):
    """s["ball"] = dict(knall=Sekunde, rollt=Sekunde, weg=[(x, y)…] in 0…1 (Aufschlag … Traufe), r=Radius in Pixeln, dauer=…)."""
    e = s["ball"]
    g = V.quelle("dach")[0].copy()
    P_ = np.array(e["weg"], np.float32) * (BW, BH)
    lang = np.r_[0, np.cumsum(np.hypot(*np.diff(P_, axis=0).T))]
    r = e.get("r", 34)
    dk, dr = t - e["knall"], t - e["rollt"]
    ort = lambda q: np.array([np.interp(q * lang[-1], lang, P_[:, 0]), np.interp(q * lang[-1], lang, P_[:, 1])])
    richt = (P_[1] - P_[0]) / np.hypot(*(P_[1] - P_[0]))
    if dk < 0:                                                      # fällt von oben ins Bild
        q = clip01(1 + dk / .22)
        x, y = P_[0] + np.array([-60.0, -950.0]) * (1 - q * q)
    elif dr < 0:                                                    # hüpft kurz und bleibt fast liegen
        h = 74 * abs(math.sin(min(math.pi, dk / max(.08, e["rollt"] - e["knall"]) * math.pi)))
        x, y = P_[0] + richt * 16 * clip01(dk / .2)
        y -= h
    else:
        q = (dr / e.get("dauer", .8)) ** 1.55 * .97 + .03
        if q <= 1:
            x, y = ort(q)
            y -= abs(math.sin(q * 19)) * 16 * (1 - .4 * q)
        else:                                                       # über die Traufe
            z = (dr - e.get("dauer", .8))
            x, y = P_[-1] + richt * z * 620 + np.array([0, 1900 * z * z])
    # Spur im Schnee
    if dk > 0:
        k = np.zeros((BH, BW), np.float32)
        cv2.circle(k, tuple(int(c * 8) for c in P_[0]), int(r * 1.5 * 8), .9, -1, cv2.LINE_AA, 3)
        if dr > 0:
            pk = [ort(w) for w in np.linspace(0, min(1, (dr / e.get("dauer", .8)) ** 1.55 * .97 + .03), 24)]
            cv2.polylines(k, [np.int32(np.array(pk) * 8)], False, .85, int(r * 1.15), cv2.LINE_AA, 3)
        k = cv2.GaussianBlur(k, (0, 0), 4)
        rand = np.clip(cv2.GaussianBlur(k, (0, 0), 7) - k, 0, 1)
        g = g * (1 - .58 * k) + .34 * rand * (.35 + g)
    # Schatten und Ball
    if y > -r and y < BH + r:
        o = np.zeros((BH, BW), np.float32)
        hoch = 1.0 if dk < 0 else 0.0
        cv2.ellipse(o, (int(x + 16 + 90 * hoch), int(y + r * .8 + 40 * hoch)), (int(r * 1.15), int(r * .5)), 0, 0, 360, 1.0 - .7 * hoch, -1, cv2.LINE_AA)
        g = g * (1 - .62 * cv2.GaussianBlur(o, (0, 0), 8))
        v = 26 if dk < 0 else 0
        for j in range(3 if v else 1):                              # im Fallen verwischt
            yy = y - v * j
            m = np.zeros((BH, BW), np.float32)
            cv2.circle(m, (int(x * 8), int(yy * 8)), int(r * 8), 1.0, -1, cv2.LINE_AA, 3)
            nx, ny = (_xx * BW - x) / r, (_yy * BH - yy) / r
            licht = np.clip(-.55 * nx - .62 * ny + .55 * np.sqrt(np.clip(1 - nx * nx - ny * ny, 0, 1)), 0, 1)
            w = (dr if dr > 0 else 0) * 9
            naht = .10 * (np.abs(np.sin(3 * (nx * math.cos(w) + ny * math.sin(w)))) < .16)
            kugel = .030 + .42 * licht ** 2.2 + .75 * np.clip(licht - .86, 0, 1) * 6 * .2 + naht
            g = g * (1 - m / (1 + j)) + kugel * m / (1 + j)
    # Schnee spritzt
    for t0, n, wucht in ((e["knall"], 90, 1.0), (e["rollt"] + .55 * e.get("dauer", .8), 34, .5)):
        d = t - t0
        if 0 <= d < .75:
            z0 = P_[0] if t0 == e["knall"] else ort(.55 ** 1.55)
            q = np.random.default_rng(int(t0 * 100))
            k = np.zeros((BH // 2, BW // 2), np.float32)
            for _ in range(n):
                a, v_ = q.uniform(-math.pi * .97, -.05), q.uniform(.2, 1) * 900 * wucht
                X, Y = z0[0] + math.cos(a) * v_ * d, z0[1] + math.sin(a) * v_ * d * .9 + 1500 * d * d
                cv2.circle(k, (int(X * 4), int(Y * 4)), int(q.uniform(1.2, 5.5) * 4), float(q.uniform(.3, 1.0) * (1 - d / .75)), -1, cv2.LINE_AA, 3)
            g = g + 1.0 * cv2.resize(cv2.GaussianBlur(k, (0, 0), 1.1), (BW, BH), interpolation=cv2.INTER_LINEAR)
    return V.aufnahme("dach", f, statt=np.maximum(g, 0).astype(np.float32))


# ---------------------------------------------------------------- fünf Umrisse (Schild, Einblendung)
def umriss(k, b=300):
    """Ovales Bild mit schwarzem Kinderumriss: 0 Junge 14, 1 Mädchen 12, 2 Junge 9 mit Mütze, 3 Mädchen 8 mit Zöpfen, 4 Mädchen 5 mit Schleife. Helligkeit und Deckkraft."""
    q = 4
    B_, H_ = 200 * q, 250 * q
    y, x = np.mgrid[0:H_, 0:B_].astype(np.float32)
    grund = .60 - .34 * np.hypot((x - .40 * B_) / B_, (y - .34 * H_) / H_) * 1.6
    im = Image.fromarray((np.clip(grund, .04, 1) * 255).astype(np.uint8))
    d = ImageDraw.Draw(im)
    s = 6
    P = lambda *p: [(a * q, c * q) for a, c in p]
    E = lambda x0, y0, x1, y1: d.ellipse([x0 * q, y0 * q, x1 * q, y1 * q], fill=s)
    breit = (74, 62, 62, 58, 52)[k]
    d.polygon(P((100 - breit, 256), (100 - breit + 4, 222), (100 - breit * .72, 200), (84, 186), (84, 150), (116, 150), (116, 186), (100 + breit * .72, 200), (100 + breit - 4, 222), (100 + breit, 256)), fill=s)
    E(63, 66, 137, 160)
    if k == 0:
        E(58, 50, 142, 116); d.polygon(P((60, 84), (66, 56), (104, 46), (140, 62), (141, 92), (122, 70), (92, 74)), fill=s); E(55, 104, 67, 126); E(133, 104, 145, 126)
    elif k == 1:
        E(54, 52, 146, 140); d.polygon(P((55, 96), (145, 96), (156, 196), (128, 206), (72, 206), (44, 196)), fill=s)
    elif k == 2:
        E(52, 48, 148, 96); d.polygon(P((44, 92), (56, 74), (148, 74), (150, 92), (104, 88), (52, 104)), fill=s); E(56, 104, 67, 126); E(133, 104, 144, 126)
    elif k == 3:
        E(57, 54, 143, 132)
        for v in (-1, 1):
            for j in range(6):
                E(100 + v * (45 + j * 2.0) - 10, 116 + j * 14, 100 + v * (45 + j * 2.0) + 10, 137 + j * 14)
            d.polygon(P((100 + v * 57, 205), (100 + v * 44, 220), (100 + v * 72, 222)), fill=s)
    else:
        E(52, 54, 148, 142); d.rounded_rectangle([52 * q, 96 * q, 148 * q, 158 * q], 18 * q, fill=s)
        d.polygon(P((100, 54), (70, 34), (72, 66)), fill=s); d.polygon(P((100, 54), (130, 34), (128, 66)), fill=s); E(92, 45, 108, 62)
    a = Image.new("L", im.size, 0)
    ImageDraw.Draw(a).ellipse([6 * q, 6 * q, B_ - 6 * q, H_ - 6 * q], fill=255)
    ra = Image.new("L", im.size, 0)
    ImageDraw.Draw(ra).ellipse([6 * q, 6 * q, B_ - 6 * q, H_ - 6 * q], outline=255, width=5 * q)
    h = int(b * 1.25)
    L, A, R = (np.asarray(z.resize((b, h), Image.LANCZOS), np.float32) / 255 for z in (im, a, ra))
    return L * (1 - R) + .95 * R, A


# ---------------------------------------------------------------- Reklametafel an der Straße
TAFEL = (1500, 860)


@functools.lru_cache(1)
def _tafelbild():
    """Inhalt der Tafel als Helligkeit (nachgestellt: fünf Umrisse statt der echten Fotos)."""
    b, h = TAFEL
    r = np.random.default_rng(3)
    g = .055 + .035 * cv2.resize(W._kachel(77), (b, h), interpolation=cv2.INTER_CUBIC)
    im = Image.fromarray((g * 255).astype(np.uint8))
    d = ImageDraw.Draw(im)
    F = lambda p, n: ImageFont.truetype(p, n)
    d.rectangle([18, 18, b - 19, h - 19], outline=225, width=9)
    d.text((b / 2, 128), "WO SIND UNSERE KINDER?", font=F(ANTON, 142), fill=242, anchor="mm")
    d.rectangle([60, h - 190, b - 60, h - 52], fill=214)
    d.text((b / 2, h - 122), "10.000 $ BELOHNUNG", font=F(ANTON, 116), fill=14, anchor="mm")
    g = np.asarray(im, np.float32) / 255
    g = g.copy()
    for k in range(5):
        q, a = umriss(k, 272)
        x, y = 64 + k * 275, 246
        z = g[y:y + q.shape[0], x:x + q.shape[1]]
        z *= 1 - a
        z += q * a * 1.08
    g *= 1 - .10 * cv2.resize(W._kachel(78), (b, h), interpolation=cv2.INTER_CUBIC)
    for x in range(250, b, 250):                                    # Stöße der Bretter
        g[:, x - 1:x + 2] *= .72
    return g.astype(np.float32)


def tafel_drauf(g, ecken, hell=1.0, blass=0.0):
    """Tafelinhalt perspektivisch auf die vier Ecken (0…1: links oben, rechts oben, rechts unten, links unten) legen; Licht des Fotos bleibt."""
    h, w = g.shape
    q = np.float32([(x * w, y * h) for x, y in ecken])
    b, hh = TAFEL
    M = cv2.getPerspectiveTransform(np.float32([(0, 0), (b, 0), (b, hh), (0, hh)]), q)
    T = _tafelbild()
    T = T * (1 - blass) + (.34 + .30 * T) * blass
    k = max(1, int(b / max(1, abs(q[1][0] - q[0][0]))))
    if k > 1:
        T = cv2.GaussianBlur(T, (0, 0), .5 * k)
    m = cv2.warpPerspective(np.ones((hh, b), np.float32), M, (w, h), flags=cv2.INTER_LINEAR)
    p = cv2.warpPerspective(T, M, (w, h), flags=cv2.INTER_LINEAR)
    grund = cv2.GaussianBlur(g, (0, 0), 14)                         # Beleuchtung der leeren Tafel übernehmen
    norm = float(np.median(grund[m > .5])) if (m > .5).any() else .5
    licht = np.clip(grund / max(norm, .05), .45, 1.6)
    return (g * (1 - m) + p * licht * hell * m).astype(np.float32)


def schild(s, t, u, f, V):
    """s["schild"] = dict(ecken, ecken_w, zeitraffer=(von, bis) in Sekunden, hell)."""
    e = s["schild"]
    A = tafel_drauf(V.quelle("schild")[0], e["ecken"], e.get("hell", 1.0))
    if "zeitraffer" not in e:
        return V.aufnahme("schild", f, statt=A if not e.get("winter") else tafel_drauf(V.quelle("schild_winter")[0], e.get("ecken_w", e["ecken"]), e.get("hell_w", 1.0)))
    a, b = e["zeitraffer"]
    q = clip01((t - a) / (b - a))
    B = tafel_drauf(V.quelle("schild_winter")[0], e.get("ecken_w", e["ecken"]), e.get("hell_w", 1.0), .30 * q)
    ph = q * e.get("jahre", 7)                                      # Winter und Sommer wechseln, dazu Tag und Nacht
    w = _weich(np.array(.5 - .5 * math.cos(2 * math.pi * ph)), .32, .68).item()
    L = A + (B - A) * w
    tag = 1.0 + .34 * math.sin(2 * math.pi * ph * 2.0 + .8)
    zug = .16 * np.exp(-(((_xx + .25 * _yy) - ((ph * 1.7) % 1.6) + .15) / .13) ** 2) * (_yy < .55)         # Wolkenschatten und Licht laufen durch
    return V.aufnahme("schild", f, statt=(L * tag + zug * L).astype(np.float32))


# ---------------------------------------------------------------- das Foto dreht sich um
@functools.lru_cache(4)
def _papier(b, h, hell, seed):
    n = cv2.resize(W._kachel(seed), (b, h), interpolation=cv2.INTER_CUBIC)
    r = np.random.default_rng(seed)
    g = hell * (.86 + .20 * n) + r.normal(0, .012, (h, b))
    y, x = np.mgrid[0:h, 0:b].astype(np.float32)
    rand = np.minimum(np.minimum(x, b - x) / b, np.minimum(y, h - y) / h)
    return (g * (.80 + .20 * _weich(rand, 0, .10))).astype(np.float32)


@functools.lru_cache(1)
def _rueckseite():
    """Rückseite: Handschrift wie in den Quellen überliefert (nachgestellt)."""
    b, h = 760, 1060
    g = _papier(b, h, .72, 21)
    im = Image.new("L", (b * 2, h * 2), 0)
    d = ImageDraw.Draw(im)
    for z, x, y, gr in (("Louis Sodder", 128, 200, 184), ("I love brother Frankie", 126, 620, 108), ("Ilil boys", 140, 930, 128), ("A 90132 or 35", 140, 1270, 142)):
        d.text((x, y), z, font=ImageFont.truetype(HAND, gr), fill=245, stroke_width=4 if gr > 150 else 3, stroke_fill=245)
    a = np.asarray(im.rotate(3.2, resample=Image.BICUBIC, center=(b, h)).resize((b, h), Image.LANCZOS), np.float32) / 255
    a = a * (.80 + .35 * cv2.resize(W._kachel(22), (b, h), interpolation=cv2.INTER_CUBIC))
    return (g * (1 - .90 * np.clip(a, 0, 1))).astype(np.float32)


@functools.lru_cache(1)
def _vorderseite(V, x0, y0, x1, y1):
    """Ausschnitt aus dem KI-Bild „foto“ (nur der Abzug), mit weißem Rand."""
    g = V.quelle("foto")[0]
    h, w = g.shape
    q = g[int(y0 * h):int(y1 * h), int(x0 * w):int(x1 * w)]
    b, hh = 760, 1060
    p = _papier(b, hh, .92, 24).copy()
    r = 46
    p[r:hh - r, r:b - r] = cv2.resize(q, (b - 2 * r, hh - 2 * r), interpolation=cv2.INTER_CUBIC)
    return p


def _markiert(T, u):
    """Rückseite mit Stiftkreis um den Namen; u 0…1 = wie weit der Kreis gezogen ist."""
    T = T.copy()
    a = np.radians(-150 + np.linspace(0, 415 * u, max(2, int(90 * u))))
    k = np.linspace(0, u, len(a))
    P_ = np.stack([372 + (346 + 9 * np.sin(2.3 * a)) * np.cos(a), 190 + (104 + 14 * k + 5 * np.sin(3 * a)) * np.sin(a) - 8 * np.cos(a)], 1)
    for hell, d in ((.03, 21), (1.12, 12)):
        cv2.polylines(T, [np.int32(P_ * 16)], False, hell, d, cv2.LINE_AA, 4)
    return T


def foto(s, t, u, f, V):
    """s["foto"] = dict(ausschnitt=(x0, y0, x1, y1), dreht=Sekunde, dauer=…, seite="vorn"|"hinten", kreis=Sekunde)."""
    e = s["foto"]
    g = V.quelle(e.get("grund", "brief"))[0]
    L = cv2.GaussianBlur(V.aufnahme(e.get("grund", "brief"), dict(f, z=f["z"] * 1.25)), (0, 0), 13) * .50
    w = 180.0 if e.get("seite") == "hinten" else 0.0
    if "dreht" in e:
        w = 180.0 * ease_io((t - e["dreht"]) / e.get("dauer", .42))
    c, sn = math.cos(math.radians(w)), math.sin(math.radians(w))
    T = _vorderseite(V, *e["ausschnitt"]) if c > 0 else _rueckseite()
    if "kreis" in e and t > e["kreis"] and c < 0:
        T = _markiert(T, max(.02, ease_out((t - e["kreis"]) / .34)))
    h, b = T.shape
    gr = e.get("gross", .98) * f["z"]
    cx, cy = e.get("ort", (.5, .44))[0] * BW, e.get("ort", (.5, .44))[1] * BH
    dreh = math.radians(e.get("schief", -4) + 1.2 * math.sin(t * .9))
    ecken = []
    for x, y in ((-b / 2, -h / 2), (b / 2, -h / 2), (b / 2, h / 2), (-b / 2, h / 2)):
        X, Z = x * abs(c), x * sn * (1 if c > 0 else -1)
        p = 1 / (1 + Z / 2400.0)
        X, Y = X * p * gr, y * p * gr
        ecken.append((cx + X * math.cos(dreh) - Y * math.sin(dreh), cy + X * math.sin(dreh) + Y * math.cos(dreh)))
    M = cv2.getPerspectiveTransform(np.float32([(0, 0), (b, 0), (b, h), (0, h)]), np.float32(ecken))
    m = cv2.warpPerspective(np.ones((h, b), np.float32), M, (BW, BH), flags=cv2.INTER_LINEAR)
    p = cv2.warpPerspective(T, M, (BW, BH), flags=cv2.INTER_AREA if gr < .8 else cv2.INTER_LINEAR)
    sch = cv2.GaussianBlur(np.roll(m, (34, 22), (0, 1)), (0, 0), 26)
    L = L * (1 - .72 * sch)
    glanz = 1 + .55 * sn * np.exp(-(((_xx - .5) * 1.0 + (_yy - .44) * .5 + .5 - (w / 180)) / .16) ** 2) + .10 * (.5 - _xx)
    return (L * (1 - m) + p * glanz * e.get("hell", .92) * (.60 + .40 * abs(c)) * m).astype(np.float32)
