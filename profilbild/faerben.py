"""Profilbild in den Farben der ALTE-AKTEN-Videos: faerben.py <motiv.png> <ziel.png> [größe]

Dieselbe Tonkurve wie in den Videos (schwarz – dunkelrot – rot – creme). Die Figur wird freigestellt und steht schwarz vor
einem glutroten Mond, das Auge in der Lupe leuchtet, dazu leichtes Aufflackern (verschobene Streifen, Farbversatz) und Korn.
Kein Text: im kleinen Kreis neben den Kommentaren wäre er nicht lesbar.
"""
import os
import sys

import cv2
import numpy as np

STUFEN = [(0.0, (7, 1, 2)), (.05, (20, 2, 4)), (.16, (70, 5, 9)), (.34, (146, 13, 17)), (.52, (206, 28, 28)), (.70, (240, 84, 62)),
          (.86, (253, 172, 134)), (1.0, (255, 238, 220)), (1.2, (255, 250, 242))]
LUT = np.stack([np.interp(np.arange(1229) / 1024.0, [a for a, _ in STUFEN], [c[k] for _, c in STUFEN]) for k in range(3)], 1).astype(np.float32)


def weich(a, r):
    return cv2.GaussianBlur(a, (0, 0), r)


def farbe(L):
    return LUT[np.clip(L * 1024, 0, 1228).astype(int)]


def freistellen(im, o):
    """Maske der Figur (0…1): GrabCut mit sicherem Kern (Vielecke) und sicherem Hintergrund."""
    n = im.shape[0]
    u = (np.clip(im * 2.2, 0, 1) ** .5 * 255).astype(np.uint8)                          # aufhellen: schwarzer Mantel vor schwarzem Grund
    m = np.full((n, n), cv2.GC_PR_BGD, np.uint8)
    for q in o["wohl"]:
        cv2.fillPoly(m, [np.int32(np.array(q) * n)], int(cv2.GC_PR_FGD))
    for q in o["sicher"]:
        cv2.fillPoly(m, [np.int32(np.array(q) * n)], int(cv2.GC_FGD))
    for q in o["weg"]:
        cv2.fillPoly(m, [np.int32(np.array(q) * n)], int(cv2.GC_BGD))
    cv2.grabCut(u, m, None, np.zeros((1, 65)), np.zeros((1, 65)), 6, cv2.GC_INIT_WITH_MASK)
    f = ((m == cv2.GC_FGD) | (m == cv2.GC_PR_FGD)).astype(np.uint8)
    z, lab, st, _ = cv2.connectedComponentsWithStats(f)
    f = (lab == 1 + int(np.argmax(st[1:, 4]))).astype(np.uint8)                          # nur die größte Fläche, Löcher füllen
    h = cv2.morphologyEx(f, cv2.MORPH_CLOSE, np.ones((9, 9), np.uint8))
    kont, _ = cv2.findContours(h, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
    v = np.zeros_like(h)
    cv2.drawContours(v, kont, -1, 1, -1)
    return np.clip(weich(v.astype(np.float32), 1.6) * 1.5 - .3, 0, 1)


def grund(G, o, xx, yy, rng):
    """Glutroter Mond mit Strahlen, Flecken und dunklem Rand."""
    mx, my, mr = o["mond"]
    d = np.hypot(xx - mx, yy - my) / mr
    fleck = weich(rng.normal(0, 1, (G, G)).astype(np.float32), G / 26)
    fleck = fleck / fleck.std()
    fein = weich(rng.normal(0, 1, (G, G)).astype(np.float32), G / 110)
    fein = fein / fein.std()
    mond = .50 - .13 * d ** 2 + .035 * fleck + .018 * fein
    w = np.arctan2(yy - my, xx - mx)
    strahl = .5 + .5 * np.sin(w * 22 + 1.3 * np.sin(w * 5))
    hof = (.25 + .10 * strahl) * np.exp(-np.clip(d - 1, 0, None) * 3.0)
    s = np.clip((1.0 - d) * mr * G / 5 + .5, 0, 1)
    return hof * (1 - s) + mond * s


def bauen(pfad, G=1080, o=None):
    im = cv2.imread(pfad, cv2.IMREAD_COLOR).astype(np.float32) / 255.0
    n = im.shape[0]
    M = freistellen(im, o) if "sicher" in o else None
    x0, y0, w = o.get("ausschnitt", (0.0, 0.0, 1.0))
    M3 = np.float32([[w * n / G, 0, x0 * n], [0, w * n / G, y0 * n]])
    hole = lambda q, rand=0: cv2.warpAffine(q, M3, (G, G), flags=cv2.INTER_CUBIC | cv2.WARP_INVERSE_MAP, borderMode=cv2.BORDER_CONSTANT, borderValue=rand)
    a, m = np.clip(hole(im), 0, 1), np.clip(hole(M), 0, 1)
    rng = np.random.default_rng(o.get("seed", 5))
    yy, xx = (np.mgrid[0:G, 0:G].astype(np.float32) + .5) / G
    L = a @ np.array([.16, .52, .32], np.float32)
    lo, hi = np.percentile(L[m > .5], 2.0), np.percentile(L[m > .5], 99.3)
    L = np.clip((L - lo) / (hi - lo), 0, 1.15)
    L = np.where(L < .30, L * (.55 + 1.5 * L), L)                                       # Hut und Mantel tiefer, Knochen bleiben hell
    L = L + .35 * (L - weich(L, 1.6)) + .28 * (L - weich(L, 18))
    # rotes Kantenlicht vom Mond auf der Figur
    kante = np.clip(m - weich(m, 7), 0, 1) * 1.7
    L = np.clip(L, 0, None) + kante * .34 * np.clip(1.15 - 1.1 * np.hypot(xx - o["mond"][0], yy - o["mond"][1]), 0, 1)
    p = farbe(grund(G, o, xx, yy, rng)) * (1 - m[..., None]) + farbe(L) * m[..., None]
    # Augen: Augapfel creme, Iris glühend, Pupille schwarz, Lichtpunkt weiß
    for ex, ey, er, ri, rp, st in o.get("augen", ()):
        d = np.hypot(xx - ex, yy - ey) / er                                             # er = Radius des Augapfels, ri/rp = Iris/Pupille
        z = np.clip(L, 0, 1.1)
        apfel = np.clip((1 - d) / .10, 0, 1) * st
        weiss = farbe(np.clip(.74 + .42 * z - .9 * np.clip(d - .80, 0, 1), 0, 1.06))
        i_ = np.clip((ri - d) / .05, 0, 1)
        q = np.clip(d / ri, 0, 1)
        faser = np.clip((z - weich(z, 9)) * 3.0 + .5, 0, 1)
        iris = np.stack([255 * np.clip(.62 + .55 * faser, 0, 1), 10 + 66 * faser * (1 - q) + 26 * faser, 14 + 34 * faser * (1 - q) + 14 * faser], -1) * np.clip(1.25 - .80 * q ** 5, 0, 1)[..., None]
        pu = np.clip((rp - d) / .05, 0, 1)
        k = weiss * (1 - i_[..., None]) + iris * i_[..., None]
        k = k * (1 - .97 * pu[..., None])
        gl = np.clip((z - .80) / .14, 0, 1) * np.clip((1.0 - d) / .05, 0, 1) * np.clip((d - rp * .15) / .1, 0, 1)
        k = k + (np.array([255, 246, 236], np.float32) - k) * gl[..., None]
        p = p * (1 - apfel[..., None]) + k * apfel[..., None]
        hof = np.exp(-(d / 1.55) ** 2) * (1 - apfel) * st
        p = p + hof[..., None] * np.array([105, 10, 8], np.float32) * (1 - p / 255)
    r = np.hypot(xx - .5, yy - .5) / .5
    p = p * (1 - .50 * np.clip(r - .80, 0, 1) / .20)[..., None].clip(.3, 1)
    for yb, h, v in o.get("streifen", ()):                                              # Aufflackern: verschobene Streifen
        i, j = int(yb * G), int((yb + h) * G)
        p[i:j] = np.roll(p[i:j], int(v * G), 1)
    p[..., 0] = np.roll(p[..., 0], int(.0022 * G), 1)
    p[..., 2] = np.roll(p[..., 2], -int(.0022 * G), 1)
    p = p + weich(rng.normal(0, 1, (G, G)).astype(np.float32), .7)[..., None] * 7
    return np.clip(p, 0, 255).astype(np.uint8), m


def rund(p, g):
    k = cv2.resize(p, (g, g), interpolation=cv2.INTER_AREA)
    yy, xx = np.mgrid[0:g, 0:g] + .5
    return k, np.clip(g / 2 - np.hypot(xx - g / 2, yy - g / 2) + .5, 0, 1)[..., None]


def vorschau(ps, ziel):
    """Wie auf TikTok: rund, 320/110/52 Pixel, auf dunklem und hellem Grund."""
    zeilen = []
    for grund_ in (18, 250):
        f = np.full((400, 40 + len(ps) * 610, 3), grund_, np.float32)
        x = 40
        for p in ps:
            for g in (320, 110, 52):
                k, m = rund(p, g)
                y = (400 - g) // 2
                f[y:y + g, x:x + g] = f[y:y + g, x:x + g] * (1 - m) + k * m
                x += g + 32
            x += 32
        zeilen.append(f)
    cv2.imwrite(ziel, np.concatenate(zeilen).astype(np.uint8)[..., ::-1])


EINST = {
    "detektiv_1": dict(
        ausschnitt=(.085, -.005, .845), mond=(.50, .41, .475),
        sicher=[[(.33, .10), (.66, .10), (.70, .28), (.82, .37), (.70, .42), (.70, .50), (.668, .545), (.650, .60), (.62, .70), (.80, .84), (.95, .98), (.30, .98), (.36, .70), (.31, .45), (.18, .36), (.30, .28)],
                [(.16, .64), (.28, .55), (.36, .60), (.32, .74), (.20, .88), (.12, .96), (.15, .72)]],
        wohl=[[(.27, .03), (.72, .03), (.86, .36), (.735, .47), (.70, .545), (.674, .552), (.674, .562), (.86, .72), (1, .80), (1, 1), (0, 1), (0, .78), (.12, .72), (.12, .62), (.26, .50), (.14, .36), (.26, .28)]],
        weg=[[(0, 0), (.24, 0), (.24, .26), (.10, .34), (.10, .60), (0, .70)], [(.76, 0), (1, 0), (1, .74), (.90, .69), (.80, .67), (.76, .630), (.746, .622), (.703, .590), (.684, .566), (.676, .551), (.695, .547), (.708, .545), (.748, .46), (.90, .36), (.76, .26)]],
        augen=((.387, .497, .112, .57, .205, 1.0),),
        streifen=((.105, .012, .020), (.742, .013, .022), (.915, .018, -.024))),
}

if __name__ == "__main__":
    n = os.path.splitext(os.path.basename(sys.argv[1]))[0]
    p, m = bauen(sys.argv[1], int(sys.argv[3]) if len(sys.argv) > 3 else 1080, EINST[n])
    cv2.imwrite(sys.argv[2], p[..., ::-1])
    if os.environ.get("MASKE"):
        cv2.imwrite(os.environ["MASKE"], (m * 255).astype(np.uint8))
    vorschau([p], os.path.splitext(sys.argv[2])[0] + "_rund.png")
