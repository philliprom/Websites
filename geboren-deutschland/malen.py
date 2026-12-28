"""Gezeichnete Flächen für den Hof, die Stube und den Schreibtisch: alles in Graustufen (die Farbe kommt aus dem Holzstich-Look), nur Rot ist echt rot.
python malen.py [name …]  -> build/tex/*.png"""
import json
import math
import os
import sys

import numpy as np
import skia

HIER = os.path.dirname(os.path.abspath(__file__)); T = HIER + "/build/tex/"; os.makedirs(T, exist_ok=True); FO = HIER + "/assets/fonts/"
LAENDER = os.environ.get("LAENDER", "")                                          # Natural Earth, Länder 1:50 Mio. (gemeinfrei), nur für den Globus nötig
ROT = "#c81a16"


def F(h, a=255): h = h.lstrip("#"); return skia.Color(int(h[:2], 16), int(h[2:4], 16), int(h[4:6], 16), max(0, min(255, int(a))))
def grau(v, a=255): v = int(max(0, min(1, v)) * 255); return skia.Color(v, v, min(255, int(v * 1.02)), max(0, min(255, int(a))))
def P(f, a=255, w=0., weich=0.):
    p = skia.Paint(AntiAlias=True, Color=F(f, a) if isinstance(f, str) else grau(f, a))
    if w: p.setStyle(skia.Paint.kStroke_Style); p.setStrokeWidth(w); p.setStrokeCap(skia.Paint.kRound_Cap); p.setStrokeJoin(skia.Paint.kRound_Join)
    if weich: p.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, weich))
    return p
def weg(Q, zu=False):
    p = skia.Path(); p.addPoly([skia.Point(float(x), float(y)) for x, y in Q], zu); return p
def kurve(Q, n=40, zu=False):
    Q = np.asarray(Q, float); R = np.concatenate([Q[-1:], Q, Q[:2]]) if zu else np.concatenate([[2 * Q[0] - Q[1]], Q, [2 * Q[-1] - Q[-2]]]); m = len(Q) if zu else len(Q) - 1; t = np.linspace(0, m, n, endpoint=not zu); i = np.minimum(t.astype(int), m - 1); u = (t - i)[:, None]; a, b, c, d = R[i], R[i + 1], R[i + 2], R[i + 3]; return .5 * (2 * b + (c - a) * u + (2 * a - 5 * b + 4 * c - d) * u ** 2 + (3 * b - a - 3 * c + d) * u ** 3)
def strich(c, Q, d, f=.05, a=255, spitz=.6, n=26):
    """Tuschestrich, an beiden Enden spitz"""
    Q = np.asarray(Q, float); Q = kurve(Q, n) if len(Q) > 2 else Q[0] + (Q[1] - Q[0]) * np.linspace(0, 1, n)[:, None]; D = np.gradient(Q, axis=0); D /= np.linalg.norm(D, axis=1, keepdims=True) + 1e-9; N = np.stack([-D[:, 1], D[:, 0]], 1); b = np.sin(np.pi * np.linspace(.02, .98, len(Q))) ** spitz * d / 2; c.drawPath(weg(np.concatenate([Q + N * b[:, None], (Q - N * b[:, None])[::-1]]), True), P(f, a))
def blatt(w, h, f=None): s = skia.Surface(w, h); s.getCanvas().clear(skia.Color(0, 0, 0, 0) if f is None else grau(f) if not isinstance(f, str) else F(f)); return s, s.getCanvas()
def sichern(s, name): s.makeImageSnapshot().save(T + name + ".png", skia.kPNG); print(name, flush=True)
def schrift(datei, gr): return skia.Font(skia.Typeface.MakeFromFile(FO + datei), gr)
def text(c, t, x, y, font, f=.06, mitte=True, a=255): w = font.measureText(t); c.drawString(t, x - (w / 2 if mitte else 0), y, font, P(f, a)); return w


# ------------------------------------------------------------------ nahtlose Flächen
def bretter(name, n, f, seed, w=1024, senkrecht=False, streu=.12, astlos=False):
    s, c = blatt(w, w, f); r = np.random.default_rng(seed); H = w / n
    if senkrecht: c.rotate(90, w / 2, w / 2)
    for i in range(n):
        y0 = i * H; x0 = r.uniform(.1, .9) * w
        for a, b in ((0, x0), (x0, w)): c.drawRect(skia.Rect.MakeLTRB(a, y0, b, y0 + H), P(f * r.uniform(1 - streu, 1 + streu)))
        c.save(); c.clipRect(skia.Rect.MakeLTRB(0, y0 + 2, w, y0 + H - 2))
        for k in range(8):
            y = y0 + H * (k + .5 + r.uniform(-.25, .25)) / 8; a, l = r.uniform(-.1, .7) * w, r.uniform(.25, .8) * w; t = np.linspace(0, 1, 30); q, p = r.uniform(1, 3), r.uniform(0, 6.28); Q = np.stack([a + l * t, y + H * .035 * np.sin(t * q * 6.28 + p)], 1)
            for dx in (-w, 0): strich(c, Q + (dx, 0), r.uniform(1.4, 3.0), .05, r.uniform(80, 170), n=30)
        if not astlos:
            for k in range(r.integers(0, 2)):
                x, y, q = r.uniform(.1, .9) * w, y0 + H * r.uniform(.3, .7), r.uniform(.09, .16) * H
                for j, (m, al) in enumerate(((1., 220), (1.8, 140), (2.6, 80))): c.drawOval(skia.Rect.MakeXYWH(x - q * m * 1.5, y - q * m, q * m * 3, q * m * 2), P(.06, al, 0 if j == 0 else 2.2))
        c.restore(); strich(c, [(x0, y0 + 2), (x0, y0 + H - 2)], 4, .04, 230, .2)
        for yy in (y0, y0 + H): c.drawLine(0, yy, w, yy, P(.04, 240, 4.4))
    sichern(s, name)


def dielen(): bretter("dielen", 6, .36, 4)
def wandholz(): bretter("wandholz", 7, .30, 7, senkrecht=True)
def balken(): bretter("balken", 3, .20, 9, streu=.2)
def schindel():
    w = 1024; s, c = blatt(w, w, .30); r = np.random.default_rng(3); nz, nx = 10, 12; H, B = w / nz, w / nx
    for j in range(nz):
        for i in range(-1, nx + 1):
            x = (i + (.5 if j % 2 else 0)) * B; g = .30 * np.random.default_rng((j * 97 + (i % nx)) % 1009).uniform(.65, 1.35); re = skia.Rect.MakeXYWH(x + 1, j * H, B - 2, H * 1.0); c.drawRect(re, P(g)); c.drawRect(re, P(.04, 230, 3.2)); [strich(c, [(x + B * k, j * H + 4), (x + B * k + 2, j * H + H * .8)], 1.6, .05, 120) for k in (.3, .62)]
    sichern(s, "schindel")
def kacheln():
    w = 1024; s, c = blatt(w, w, .10); n = 4; B = w / n
    for j in range(n):
        for i in range(n):
            x, y = i * B, j * B; g = .42 * np.random.default_rng(j * 7 + i).uniform(.85, 1.15); c.drawRoundRect(skia.Rect.MakeXYWH(x + 6, y + 6, B - 12, B - 12), 12, 12, P(g)); c.drawRoundRect(skia.Rect.MakeXYWH(x + 26, y + 26, B - 52, B - 52), 8, 8, P(g * .72)); m = (x + B / 2, y + B / 2); c.drawRoundRect(skia.Rect.MakeXYWH(x + 26, y + 26, B - 52, B - 52), 8, 8, P(.05, 220, 3))
            for k in range(8): a = k * math.pi / 4; strich(c, [(m[0] + 14 * math.cos(a), m[1] + 14 * math.sin(a)), (m[0] + 44 * math.cos(a + .12), m[1] + 44 * math.sin(a + .12)), (m[0] + 74 * math.cos(a), m[1] + 74 * math.sin(a))], 15, min(1, g * 1.6), 235, .9)
            c.drawCircle(*m, 12, P(min(1, g * 1.7)))
    sichern(s, "kacheln")
def tischtuch():
    w = 512; s, c = blatt(w, w, .80)
    for i in range(4): c.drawRect(skia.Rect.MakeXYWH(i * 128, 0, 64, w), P(.30, 120)); c.drawRect(skia.Rect.MakeXYWH(0, i * 128, w, 64), P(.30, 120))
    for k in range(0, w, 8): c.drawLine(k, 0, k, w, P(.2, 34, 1.2)); c.drawLine(0, k, w, k, P(.2, 34, 1.2))
    sichern(s, "tischtuch")
def tapete():
    w = 1024; s, c = blatt(w, w, .34)
    for i in range(8): c.drawRect(skia.Rect.MakeXYWH(i * 128, 0, 60, w), P(.29))
    for j in range(4):
        for i in range(4):
            x, y = i * 256 + 30 + (128 if j % 2 else 0), j * 256 + 128
            for dx in (0, -w):
                for k in range(5): a = -math.pi / 2 + (k - 2) * .55; strich(c, [(x + dx, y + 30), (x + dx + 24 * math.cos(a), y + 30 * math.sin(a)), (x + dx + 46 * math.cos(a), y + 52 * math.sin(a))], 13, .52, 200, .8)
                strich(c, [(x + dx, y + 24), (x + dx + 5, y + 60), (x + dx, y + 92)], 7, .50, 200)
    sichern(s, "tapete")


# ------------------------------------------------------------------ Himmel und Wald
def tanne(c, x, y, h, f, r, licht=0., schnee=False):
    n = 9; L, R = [(x, y - h)], []
    for i in range(n): u = (i + 1) / n; b = h * .24 * u ** .9; yy = y - h + h * u * .93; L += [(x - b * r.uniform(.85, 1.15), yy + h * .02), (x - b * .52, yy - h * .015)]; R += [(x + b * r.uniform(.85, 1.15), yy + h * .02), (x + b * .52, yy - h * .015)]
    c.drawPath(weg(L + [(x - h * .02, y), (x + h * .02, y)] + R[::-1], True), P(f))
    if licht:
        for i in range(n): u = (i + .7) / n; b = h * .22 * u ** .9; yy = y - h + h * u * .93; strich(c, [(x + b * .1, yy - h * .05), (x + b * .55, yy - h * .02), (x + b * .98, yy + h * .012)], h * (.022 if schnee else .010), licht, 235)


def himmel_mond(c, W, H, mx, my, mr, seed=1, wolken=True, horizont=.72):
    c.drawRect(skia.Rect.MakeWH(W, H), skia.Paint(Shader=skia.GradientShader.MakeLinear([skia.Point(0, 0), skia.Point(0, H * horizont)], [grau(.045), grau(.24)]))); r = np.random.default_rng(seed)
    c.drawCircle(mx, my, mr * 5.2, skia.Paint(AntiAlias=True, Shader=skia.GradientShader.MakeRadial(skia.Point(mx, my), mr * 5.2, [grau(.62, 230), grau(.40, 130), grau(.2, 0)], [0, .35, 1.])))
    for k in range(34):                                                          # Stichlinien rund um den Mond
        q = mr * (1.22 + .19 * k); a0 = r.uniform(0, 6.28)
        for j in range(4): a = a0 + j * 1.57 + r.uniform(-.2, .2); l = r.uniform(.6, 1.35); t = np.linspace(a, a + l, 26); strich(c, np.stack([mx + q * np.cos(t), my + q * np.sin(t)], 1), mr * .050 * (1.2 - k / 40), .86, 190 * (1 - k / 38), n=26)
    for _ in range(150): x, y = r.uniform(0, W), r.uniform(0, H * .55); q = r.uniform(1.2, 3.4) * W / 2048; math.hypot(x - mx, y - my) > mr * 3 and c.drawCircle(x, y, q, P(.92, r.uniform(120, 240)))
    c.drawCircle(mx, my, mr, P(.97))
    for a, b, q, f in ((-.3, -.25, .26, .84), (.35, .1, .20, .86), (-.05, .42, .23, .85), (.28, -.45, .13, .87), (-.55, .2, .14, .86), (.05, -.02, .10, .88)): c.drawCircle(mx + a * mr, my + b * mr, q * mr, P(f)); strich(c, [(mx + (a - q * .8) * mr, my + (b - q * .3) * mr), (mx + (a - q * .2) * mr, my + (b - q) * mr), (mx + (a + q * .7) * mr, my + (b - q * .6) * mr)], mr * .03, .62, 200)
    if wolken:
        for _ in range(11):
            x, y, l = r.uniform(-.1, .9) * W, my + r.uniform(-1.8, 3.6) * mr, r.uniform(.25, .6) * W; n = 9; t = np.linspace(0, 1, n); O = [(x + l * u, y - abs(math.sin(u * 9 + x)) * mr * .55 * math.sin(math.pi * u) - 4) for u in t]; O = kurve(O, 60); U = [(x + l * u, y + mr * .10 * math.sin(math.pi * u)) for u in np.linspace(1, 0, 20)]; near = 1 - min(1, abs(x + l / 2 - mx) / (W * .5)); c.drawPath(weg(list(O) + U, True), P(.14 + .20 * near, 235)); strich(c, O, mr * .055, .55 + .4 * near, 230, .4, 60)
            for j in range(4): v = .25 + .2 * j; strich(c, [(x + l * (.1 + .1 * j), y - mr * .10 * (3 - j)), (x + l * .5, y - mr * (.24 - .07 * j)), (x + l * (.9 - .08 * j), y - mr * .06 * (3 - j))], mr * .028, .06, 170)


def wald():
    """Nachthimmel mit Mond über dem Waldrand (hinter dem Hof)"""
    W, H = 3072, 3072; s, c = blatt(W, H, .1); himmel_mond(c, W, H, W * .56, H * .585, W * .047, 5, horizont=.95); r = np.random.default_rng(8)
    for z, (f, li, hoch, y0, n) in enumerate(((.26, .0, .10, .905, 80), (.17, .40, .14, .925, 56), (.085, .60, .19, .952, 40))):
        for i in range(n): x = (i + r.uniform(.1, .9)) / n * W; tanne(c, x, y0 * H + r.uniform(-10, 20), hoch * H * r.uniform(.6, 1.1), f * r.uniform(.8, 1.2), r, li, z > 0)
        c.drawRect(skia.Rect.MakeLTRB(0, y0 * H, W, H), P(f))
    c.drawRect(skia.Rect.MakeLTRB(0, .955 * H, W, H), P(.7)); sichern(s, "wald")


def wald_tag():
    W, H = 2048, 2048; s, c = blatt(W, H, .74); r = np.random.default_rng(9); c.drawRect(skia.Rect.MakeWH(W, H), skia.Paint(Shader=skia.GradientShader.MakeLinear([skia.Point(0, 0), skia.Point(0, H * .8)], [grau(.52), grau(.93)])))
    for k in range(60): y = r.uniform(0, .5) * H; x = r.uniform(-.1, .8) * W; l = r.uniform(.2, .6) * W; strich(c, [(x, y), (x + l / 2, y - 14), (x + l, y + 6)], 5, .42, 120)
    for f, li, hoch, y0, n in ((.66, 0, .10, .905, 70), (.48, .9, .14, .925, 50), (.24, .95, .19, .952, 34)):
        for i in range(n): x = (i + r.uniform(.1, .9)) / n * W; tanne(c, x, y0 * H + r.uniform(-10, 20), hoch * H * r.uniform(.6, 1.1), f * r.uniform(.85, 1.15), r, li, True)
        c.drawRect(skia.Rect.MakeLTRB(0, y0 * H, W, H), P(min(.95, f + .3)))
    sichern(s, "wald_tag")


def himmel():
    """nur Himmel mit großem Mond, für die Wilde Jagd"""
    W, H = 2304, 3072; s, c = blatt(W, H, .1); himmel_mond(c, W, H, W * .50, H * .40, W * .150, 11, horizont=1.); sichern(s, "himmel")


# ------------------------------------------------------------------ Wilde Jagd: laufende Hunde und Reiter, Skelette mit roten Augen (blicken nach rechts)
def glied(c, Q, R, f, zu=None):
    """dicker werdender Schlauch durch die Punkte"""
    Q = np.asarray(Q, float); K = kurve(Q, 34) if len(Q) > 2 else Q[0] + (Q[1] - Q[0]) * np.linspace(0, 1, 34)[:, None]; r = np.interp(np.linspace(0, 1, 34), np.linspace(0, 1, len(R)), R); D = np.gradient(K, axis=0); D /= np.linalg.norm(D, axis=1, keepdims=True) + 1e-9; N = np.stack([-D[:, 1], D[:, 0]], 1); p = weg(np.concatenate([K + N * r[:, None], (K - N * r[:, None])[::-1]]), True); c.drawPath(p, P(f)); c.drawCircle(*map(float, K[0]), float(r[0]), P(f)); c.drawCircle(*map(float, K[-1]), float(r[-1]), P(f)); return K


def bein(o, l1, l2, a1, k1, l3=0., k2=0.):
    """Oberschenkel, Unterschenkel, Fuß: Winkel in Grad, 0 = senkrecht nach unten, + = nach vorn (rechts)"""
    p = np.array(o, float); L = [p]; a = a1
    for l, k in ((l1, 0), (l2, k1), (l3, k2)):
        if not l: continue
        a += k; p = p + l * np.array((math.sin(math.radians(a)), math.cos(math.radians(a)))); L.append(p)
    return L


def halo(c, x, y, r): c.drawCircle(x, y, r * 3.2, P(ROT, 120, 0, r * 1.6)); c.drawCircle(x, y, r, P("#ff3a22")); c.drawCircle(x, y, r * .45, P("#ffd8b0"))


def hund_bild(c, ph, dunkel=.055, hell=.80):
    """ein Bild des Galopps, ph 0…1; Mitte des Körpers im Ursprung, rund 620 breit"""
    w = 2 * math.pi * ph; f = math.sin(w); H, S = np.array((-135., 6 - 12 * f)), np.array((118., -6 + 10 * f)); r = np.random.default_rng(int(ph * 8) + 1); kn = lambda K, d=4.: strich(c, K, d, hell, 215, .8)
    for vorn, vs in ((0, .13), (1, .0)):                                          # hinten liegendes Beinpaar zuerst
        g = dunkel * (.7 if vorn == 0 else 1.); b = w + vs * 6.28
        h = bein(H + (8 if vorn else -8, 26), 74, 74, 8 - 58 * math.cos(b), -(28 + 34 * max(0, math.sin(b))) + 24, 58, 58 + 20 * math.cos(b)); v = bein(S + (-6 if vorn else 10, 40), 70, 74, 6 + 60 * math.cos(b), -(12 + 74 * max(0, math.sin(b - .5))), 34, 34)
        for L, R in ((h, (30, 17, 10, 7)), (v, (24, 14, 9, 7))): K = glied(c, L, R, g); vorn and kn(K[3:-3], 3.4); e = L[-1]; [strich(c, [e, e + (10 + 7 * q, 6 + 3 * q)], 6, g, 255) for q in range(3)]
    ru = kurve([(-196, 4 - 12 * f), H + (0, -34), (-10, -46 - 20 * f), S + (0, -52), (186, -44 + 8 * f)], 60); ba = kurve([(176, 16 + 8 * f), S + (10, 66), (40, 52 + 4 * f), (-52, 16 - 10 * f), H + (-16, 42), (-196, 14 - 12 * f)], 60); c.drawPath(weg(np.concatenate([ru, ba]), True), P(dunkel))
    K = glied(c, [S + (30, -20), (196, -66 + 12 * f), (238, -86 + 14 * f)], (54, 38, 32), dunkel); ko = np.array((252., -90 + 14 * f)); auf = 13 + 9 * math.sin(w * 2)
    c.drawPath(weg(kurve([ko + (-40, 16), ko + (-28, -26), ko + (10, -34), ko + (38, -18), ko + (92, -6), ko + (104, 6), ko + (88, 16), ko + (30, 20), ko + (-10, 34)], 50, True), True), P(dunkel)); uk = kurve([ko + (4, 24), ko + (40, 26 + auf * .5), ko + (82, 18 + auf * 1.5), ko + (76, 30 + auf * 1.6), ko + (34, 42 + auf * .8), ko + (-6, 36)], 40, True); c.drawPath(weg(uk, True), P(dunkel))
    for q in range(6): x = 34 + 11 * q; c.drawPath(weg([ko + (x, 15), ko + (x + 9, 15), ko + (x + 4.5, 30)], True), P(.93)); c.drawPath(weg([ko + (x - 2, 25 + auf * (.5 + .16 * q)), ko + (x + 7, 25 + auf * (.55 + .16 * q)), ko + (x + 3, 12 + auf * (.5 + .16 * q))], True), P(.90))
    for o in ((-20, -24), (-4, -30)): c.drawPath(weg([ko + o, ko + (o[0] - 58, o[1] - 32 + 8 * f), ko + (o[0] - 14, o[1] + 20)], True), P(dunkel))
    sc = [H + (-46, -14), (-236, -40 + 14 * f), (-300, -58 + 34 * math.cos(w)), (-352, -48 + 44 * math.cos(w - .8))]; K = glied(c, sc, (20, 13, 9, 3), dunkel)
    for i in range(30):                                                           # zerzaustes Fell am Rücken und Schweif
        q = ru[int(r.uniform(4, 58))]; strich(c, [q + (10, 6), q + (-14, -12 - 12 * r.random()), q + (-40 - 16 * r.random(), -16 - 14 * r.random())], 9, dunkel)
    for i in range(12): q = K[int(r.uniform(6, 33))]; strich(c, [q, q + (-24, 10 * r.normal()), q + (-46, 16 * r.normal())], 7, dunkel)
    for i in range(8):                                                            # Rippen und Wirbel
        x = S[0] + 16 - 21 * i; y = S[1] + (-28 if i < 6 else -24) - 5 * f * i / 8; strich(c, [(x, y), (x - 15, y + 34 - 2 * i), (x - 6, y + 72 - 7 * i)], 6.4 - .4 * i, hell, 230, .7)
    strich(c, ru[6:56] + (0, 10), 5, hell, 200, .5, 50); strich(c, [ko + (-26, -16), ko + (6, -26), ko + (40, -10), ko + (96, 0)], 4.4, hell, 220); strich(c, uk[2:16], 3.4, hell, 200); strich(c, [ko + (92, -2), ko + (100, 6)], 9, .5, 200); halo(c, *(ko + (22, -11)), 8.5)


def hunde():
    for i in range(8): s, c = blatt(900, 560); c.translate(478, 262); hund_bild(c, i / 8); sichern(s, f"hund_{i}")


def reiter_bild(c, ph, art=0, d=.05, hell=.80):
    """Reiter auf Knochenpferd; art 0 Speer, 1 Horn, 2 Anführer mit Geweih; Ursprung = Pferdebauch, rund 1100 breit, 1000 hoch"""
    w = 2 * math.pi * ph; f = math.sin(w); H, S = np.array((-210., 10 - 16 * f)), np.array((190., -14 + 14 * f)); r = np.random.default_rng(int(ph * 8) + 11 * art); kn = lambda K, q=6.: strich(c, K, q, hell, 220, .8, 30)
    for i in range(7): y = -60 + 26 * i; Q = [(-250, y * .5 + 6), (-360 - 14 * i, y * .8 + 26 * math.sin(w + i)), (-470 - 30 * r.random(), y * 1.1 + 40 * math.sin(w + i + .7) + 20)]; strich(c, Q, 26, d)                       # Schweif
    for vorn, vs in ((0, .12), (1, .0)):
        g = d * (.7 if vorn == 0 else 1.); b = w + vs * 6.28; h = bein(H + (0 if vorn else -20, 60), 128, 120, 10 - 50 * math.cos(b), -(34 + 36 * max(0, math.sin(b))) + 22, 96, 44 + 24 * math.cos(b)); v = bein(S + (-10 if vorn else 16, 76), 122, 112, 8 + 56 * math.cos(b), -(10 + 82 * max(0, math.sin(b - .5))), 62, 20)
        for L, R in ((h, (58, 28, 15, 13)), (v, (44, 24, 14, 13))): K = glied(c, L, R, g); vorn and kn(K[3:-2], 6.5); e, q = np.array(L[-1]), np.array(L[-1]) - np.array(L[-2]); q /= np.linalg.norm(q); n = np.array((-q[1], q[0])); c.drawPath(weg([e - n * 14 - q * 6, e + n * 14 - q * 6, e + n * 21 + q * 26, e - n * 21 + q * 26], True), P(g * 1.1)); vorn and strich(c, [e - n * 16 + q * 2, e + n * 16 + q * 2], 4, hell)
    ru = kurve([(-300, -10 - 14 * f), H + (6, -86), (0, -70 - 14 * f), S + (0, -92), (270, -120 + 12 * f)], 70); ba = kurve([(292, -10 + 12 * f), S + (30, 92), (60, 92 + 4 * f), (-80, 66 - 8 * f), H + (-30, 80), (-300, 14 - 14 * f)], 70); c.drawPath(weg(np.concatenate([ru, ba]), True), P(d)); ko = np.array((410., -262 + 26 * f)); glied(c, [S + (30, -30), (300, -168 + 18 * f), ko + (-26, 8)], (92, 58, 40), d)
    c.drawPath(weg(kurve([ko + (-54, 6), ko + (-34, -44), ko + (18, -40), ko + (80, 22), ko + (150, 92), ko + (146, 122), ko + (112, 126), ko + (60, 86), ko + (0, 56), ko + (-34, 46)], 60, True), True), P(d)); a_ = 14 + 8 * math.sin(w * 2); c.drawPath(weg(kurve([ko + (-10, 58), ko + (54, 100), ko + (108, 134 + a_), ko + (88, 154 + a_), ko + (30, 118), ko + (-22, 74)], 40, True), True), P(d))
    for o in ((-30, -36), (-8, -44)): c.drawPath(weg([ko + o, ko + (o[0] - 16, o[1] - 52), ko + (o[0] + 22, o[1] + 6)], True), P(d))
    for i in range(16): u = i / 15; q = (S + (40, -98)) * (1 - u) + (ko + (-24, -40)) * u; strich(c, [q, q + (-52, -26 + 14 * math.sin(w + i)), q + (-112 - 30 * r.random(), -10 + 26 * math.sin(w + i * .7))], 20, d)    # Mähne
    for i in range(11): x = S[0] + 34 - 31 * i; y = S[1] - 58 - 8 * f * i / 11; strich(c, [(x, y), (x - 24, y + 62 - 3 * i), (x - 8, y + 128 - 9 * i)], 10.5 - .5 * i, hell, 235, .7)
    kn(ru[8:62] + (0, 16), 8); kn([S + (60, -70), (300, -186 + 18 * f), ko + (-30, -18)], 8); kn([ko + (-34, -26), ko + (20, -24), ko + (84, 40), ko + (146, 104)], 7); kn([ko + (-10, 40), ko + (44, 78), ko + (110, 118)], 5); [c.drawRect(skia.Rect.MakeXYWH(float(ko[0]) + 86 + 9 * k, float(ko[1]) + 108 + 6 * k, 6, 15), P(.9)) for k in range(5)]; strich(c, [ko + (118, 86), ko + (134, 100)], 12, .45); halo(c, *(ko + (22, -4)), 11)
    si = np.array((10., -96 - 14 * f)); br = si + (34, -150 + 6 * f); kopf = br + (44, -104)                                                                              # Reiter: Umhang, Leib, Kopf
    U = [br + (6, -52), br + (-90, -24 + 14 * math.sin(w)), br + (-210, 30 + 30 * math.sin(w + .8)), br + (-340, 60 + 46 * math.sin(w + 1.6)), br + (-452, 120 + 60 * math.sin(w + 2.3))]; Un = [br + (-420, 190 + 50 * math.sin(w + 2.5)), br + (-372, 164 + 40 * math.sin(w + 2.)), br + (-330, 226 + 40 * math.sin(w + 1.7)), br + (-262, 186 + 30 * math.sin(w + 1.2)), br + (-196, 236 + 20 * math.sin(w + .8)), si + (-92, 40), si + (40, 30), br + (62, 30)]; c.drawPath(weg(np.concatenate([kurve(U, 60), Un]), True), P(d)); [strich(c, [br + (-20 - 12 * k, -18 + 24 * k), br + (-150 - 20 * k, 26 + 28 * k + 24 * math.sin(w + .8)), br + (-300 - 14 * k, 76 + 24 * k + 40 * math.sin(w + 1.6))], 5, hell * .8, 190) for k in range(5)]
    b_ = bein(si + (26, 14), 116, 110, 42, -66, 40, 74); K = glied(c, b_, (36, 24, 17, 12), d); kn(K[4:-4], 5); [strich(c, [br + (18, -14 + 20 * k), br + (48, -4 + 20 * k), br + (60, 14 + 20 * k)], 7, hell, 230) for k in range(6)]
    c.drawPath(weg(kurve([kopf + (-62, 52), kopf + (-58, -30), kopf + (-6, -66), kopf + (40, -44), kopf + (30, -14), kopf + (10, 40), kopf + (30, 92), kopf + (-40, 100)], 50, True), True), P(d * 1.2)); c.drawPath(weg(kurve([kopf + (-14, -26), kopf + (14, -44), kopf + (48, -30), kopf + (56, 4), kopf + (44, 20), kopf + (46, 42), kopf + (24, 50), kopf + (2, 30)], 50, True), True), P(.90)); c.drawCircle(float(kopf[0]) + 38, float(kopf[1]) - 8, 12, P(.03)); c.drawPath(weg([kopf + (54, 8), kopf + (46, 20), kopf + (56, 22)], True), P(.05)); [c.drawLine(float(kopf[0]) + 26 + 6 * k, float(kopf[1]) + 30, float(kopf[0]) + 26 + 6 * k, float(kopf[1]) + 43, P(.08, 255, 2.4)) for k in range(4)]; halo(c, *(kopf + (38, -8)), 8)
    if art == 2:
        for sx, q in ((-1, 0), (1, 14)):
            st = [kopf + (q - 8, -52), kopf + (q - 44, -128), kopf + (q - 24, -210), kopf + (q + 26, -262)]; glied(c, st, (11, 9, 7, 3), .70 if sx > 0 else .45); [glied(c, [np.array(p0), np.array(p0) + o], (7, 2), .70 if sx > 0 else .45) for p0, o in ((kopf + (q - 38, -112), (56, -44)), (kopf + (q - 40, -150), (-50, -46)), (kopf + (q - 26, -206), (-34, -52)), (kopf + (q - 36, -180), (52, -34)))]
    arm = br + (6, -26); hoch = 8 * math.sin(w)
    if art == 1: e, hn = arm + (74, 40), arm + (104, -64 + hoch); glied(c, [arm, e, hn], (20, 14, 9), d); kn([arm, e, hn], 5); Q = kurve([kopf + (52, 40), kopf + (104, 44 + hoch), kopf + (170, 6 + hoch), kopf + (206, -62 + hoch)], 30); glied(c, Q, (5, 13, 24, 40), .62); strich(c, [Q[-1] + (-38, -6), Q[-1] + (36, -10)], 9, .12)
    else: e, hn = arm + (50, 52), arm + (134, 6 + hoch); glied(c, [arm, e, hn], (20, 14, 9), d); kn([arm, e, hn], 5); q = np.array((math.cos(.30), -math.sin(.30))); glied(c, [hn - q * 330, hn + q * 330], (5, 6), .55); sp = hn + q * 330; n = np.array((-q[1], q[0])); c.drawPath(weg([sp - n * 17, sp + q * 78, sp + n * 17, sp - q * 14], True), P(.92))
    for k in range(4): c.drawCircle(float(hn[0]) + 4 * k - 6, float(hn[1]) + 5 * k - 8, 7, P(hell))


def reiter():
    for art in (0, 1, 2):
        for i in range(8): s, c = blatt(1240, 1240); c.translate(640, 800); reiter_bild(c, i / 8, art); sichern(s, f"reiter{art}_{i}")


# ------------------------------------------------------------------ Schreibtisch: Buch, Kalender, Handy, Globus
def papier(c, w, h, seed=2, f=.86):
    c.clear(grau(f)); r = np.random.default_rng(seed); [c.drawCircle(r.uniform(0, w), r.uniform(0, h), r.uniform(.05, .22) * w, P(f * r.uniform(.86, 1.06), 40, 0, w * .05)) for _ in range(40)]; [c.drawCircle(r.uniform(0, w), r.uniform(0, h), r.uniform(1, 4), P(.45, 90)) for _ in range(90)]
    for q in range(7): c.drawRect(skia.Rect.MakeXYWH(-q * 6, -q * 6, w + 12 * q, h + 12 * q), P(.42, 26, 60 - q * 6, 18))


def buch():
    W, H = 1200, 1700; s, c = blatt(W, H, .86); papier(c, W, H); f1, f2, f3 = schrift("Fell-SC.ttf", 118), schrift("Fell.ttf", 47), schrift("Fell.ttf", 210); text(c, "Die Zwölf Nächte", W / 2, 230, f1); c.drawLine(300, 275, 900, 275, P(.1, 255, 5)); text(c, "zwischen den Jahren", W / 2, 350, schrift("Fell.ttf", 62))
    L = ("n diesen Nächten hänge man keine", "Wäsche auf. Denn die Wilde Jagd", "zieht über Dach und Wald, ein Heer", "aus Toten, und wo sie Weißes hängen", "sieht, da nimmt sie es mit sich fort.", "Vor Ende des Jahres, so heißt es,", "bringt sie es wieder: als Leichentuch", "für einen aus demselben Haus."); y = 520; text(c, "I", 190, 640, f3, ROT, True)
    for i, t in enumerate(L): x = 236 if i < 2 else 150; text(c, t, x, y + i * 92, f2, .08, False)
    [c.drawCircle(x, 1330, 9, P(.1)) for x in (420, 600, 780)]; c.drawLine(300, 1390, 900, 1390, P(.1, 255, 4)); text(c, "24", W / 2, 1600, f2); sichern(s, "buch_l")
    s, c = blatt(W, H, .86); papier(c, W, H, 5); c.save(); c.clipRect(skia.Rect.MakeXYWH(110, 150, 980, 1240)); c.save(); c.translate(110, 150); himmel_mond(c, 980, 1240, 520, 400, 150, 21, horizont=.9); jagd(c, 980, 1240, .47, 3); dorf(c, 980, 1240); c.restore(); c.restore(); c.drawRect(skia.Rect.MakeXYWH(110, 150, 980, 1240), P(.06, 255, 9)); c.drawRect(skia.Rect.MakeXYWH(92, 132, 1016, 1276), P(.06, 255, 3)); text(c, "Die Wilde Jagd", W / 2, 1520, schrift("Fell-SC.ttf", 98)); sichern(s, "buch_r")


def jagd(c, W, H, k, bild=0):
    """eine Schar quer über das Bild"""
    for art, x, y, q in ((0, .20, .24, .62), (1, .62, .17, .58), (2, .50, .46, .95)): c.save(); c.translate(W * x, H * y); c.rotate(-7); c.scale(k * q, k * q); reiter_bild(c, (bild / 8 + x) % 1, art); c.restore()
    for x, y, q in ((.90, .38, .62), (.84, .56, .80), (.30, .64, .74), (.62, .68, .70)): c.save(); c.translate(W * x, H * y); c.rotate(-7); c.scale(k * q, k * q); hund_bild(c, (bild / 8 + x * 3) % 1); c.restore()


def dorf(c, W, H):
    r = np.random.default_rng(4); y0 = H * .86; c.drawPath(weg([(0, H), (0, y0 + 20)] + list(kurve([(0, y0 + 20), (W * .3, y0 - 20), (W * .6, y0 + 10), (W, y0 - 26)], 30)) + [(W, H)], True), P(.72))
    for x, b, h in ((.08, .15, .085), (.27, .13, .075), (.62, .15, .09), (.84, .16, .085)): X = W * x; B, Q = W * b, H * h; c.drawRect(skia.Rect.MakeLTRB(X, y0 - Q * .9, X + B, y0 + 30), P(.10)); c.drawPath(weg([(X - 14, y0 - Q * .85), (X + B / 2, y0 - Q * 1.9), (X + B + 14, y0 - Q * .85)], True), P(.90)); c.drawPath(weg([(X - 14, y0 - Q * .85), (X + B / 2, y0 - Q * 1.9), (X + B + 14, y0 - Q * .85)], True), P(.05, 255, 5)); [c.drawRect(skia.Rect.MakeXYWH(X + B * u, y0 - Q * .55, B * .16, Q * .36), P(.96)) for u in (.2, .62)]
    X = W * .46; c.drawRect(skia.Rect.MakeLTRB(X, y0 - H * .15, X + W * .075, y0 + 20), P(.09)); c.drawPath(weg([(X - 8, y0 - H * .15), (X + W * .0375, y0 - H * .27), (X + W * .075 + 8, y0 - H * .15)], True), P(.82)); [tanne(c, W * u, y0 + 40 + 60 * r.random(), H * .13, .06, r, .7, True) for u in (.03, .22, .42, .57, .79, .97)]


TAGE = [("DEZEMBER", str(d)) for d in range(25, 32)] + [("JANUAR", str(d)) for d in range(1, 7)]


def kalender():
    for i, (m, d) in enumerate(TAGE):
        W, H = 640, 860; s, c = blatt(W, H, .9); papier(c, W, H, 30 + i, .90); c.drawRect(skia.Rect.MakeXYWH(0, 0, W, 170), P(.14)); text(c, m, W / 2, 118, schrift("Vollkorn.ttf", 92), .95); letzt = (m, d) == ("JANUAR", "6"); text(c, d, W / 2, 640, schrift("Fell.ttf", 520), ROT if letzt else .07); c.drawRect(skia.Rect.MakeXYWH(26, 196, W - 52, H - 222), P(.1, 255, 4)); text(c, "Rauhnacht" if 0 < i < 12 else "Weihnachten" if i == 0 else "Dreikönig", W / 2, 790, schrift("Fell.ttf", 72), .12); sichern(s, f"kal_{i:02d}")


def _vorschau(c, x, y, b, h):
    """drei dunkle Bildtreffer nebeneinander: Mond mit Reitern, Laken auf der Leine, verschneites Haus"""
    q = (b - 40) / 3
    for i in range(3):
        c.save(); c.translate(x + i * (q + 20), y); c.clipRRect(skia.RRect.MakeRectXY(skia.Rect.MakeWH(q, h), 26, 26), True); himmel_mond(c, q, h, q * (.5, .82, .25)[i], h * (.42, .22, .25)[i], q * (.26, .10, .12)[i], 50 + i, horizont=.95)
        if i == 0:
            for u, v, k in ((.52, .44, .19), (.80, .72, .15), (.22, .74, .14)): c.save(); c.translate(q * u, h * v); c.rotate(-7); c.scale(k, k); reiter_bild(c, u, 0); c.restore()
        if i == 1: c.drawLine(0, h * .30, q, h * .26, P(.05, 255, 6)); c.drawPath(weg([(q * .16, h * .29), (q * .74, h * .27), (q * .70, h * .80), (q * .44, h * .84), (q * .20, h * .80)], True), P(.93)); [c.drawLine(q * a, h * .22, q * a, h * .36, P(ROT, 255, 12)) for a in (.22, .67)]
        if i == 2: c.drawRect(skia.Rect.MakeLTRB(0, h * .86, q, h), P(.88)); c.drawRect(skia.Rect.MakeLTRB(q * .38, h * .56, q * .86, h * .90), P(.10)); c.drawPath(weg([(q * .32, h * .58), (q * .62, h * .28), (q * .92, h * .58)], True), P(.90)); [c.drawRect(skia.Rect.MakeXYWH(q * a, h * .66, 24, 28), P(.95)) for a in (.47, .69)]
        c.restore()


def handy():
    W, H = 900, 1900; s, c = blatt(W, H, .95); g = lambda n: schrift("Vollkorn.ttf", n); c.drawRect(skia.Rect.MakeXYWH(0, 0, W, 100), P(.90)); text(c, "23:58", 110, 68, g(44), .1); c.drawRoundRect(skia.Rect.MakeXYWH(W - 150, 34, 84, 40), 9, 9, P(.15, 255, 5)); c.drawRect(skia.Rect.MakeXYWH(W - 142, 42, 30, 24), P(ROT))
    c.drawRoundRect(skia.Rect.MakeXYWH(50, 170, W - 100, 150), 75, 75, P(1.)); c.drawRoundRect(skia.Rect.MakeXYWH(50, 170, W - 100, 150), 75, 75, P(.25, 255, 7)); c.drawCircle(128, 238, 24, P(.2, 255, 8)); c.drawLine(146, 256, 166, 276, P(.2, 255, 9)); r = np.random.default_rng(3)
    for i, (t, u) in enumerate((("Keine Wäsche zwischen den Jahren?", "Woher der alte Brauch kommt"), ("Rauhnächte: Was man nicht tun soll", "Weiße Laken bleiben im Schrank"), ("Die Wilde Jagd", "Wer nachts über die Dächer zieht"), ("Leichentuch auf der Leine", "Was Großmütter erzählen"))):
        y = 430 + i * 350
        if i == 1: _vorschau(c, 50, y, W - 100, 310); continue
        c.drawRoundRect(skia.Rect.MakeXYWH(50, y, W - 100, 310), 26, 26, P(.86)); text(c, t, 90, y + 84, g(45), .08, False); text(c, u, 90, y + 146, g(36), .36, False); [c.drawRoundRect(skia.Rect.MakeXYWH(90, y + 184 + 38 * k, (W - 220) * r.uniform(.6, 1), 17), 8, 8, P(.62)) for k in range(3)]
    sichern(s, "handy")
    wort = "rauhnächte wäsche"
    for n in range(len(wort) + 1): s, c = blatt(620, 120, 1.); text(c, wort[:n], 6, 80, g(64), .06, False); x = 10 + g(64).measureText(wort[:n]); c.drawRect(skia.Rect.MakeXYWH(x, 24, 5, 74), P(ROT)); sichern(s, f"tipp_{n:02d}")


def globus():
    W, H = 4096, 2048; s, c = blatt(W, H, .16); D = json.load(open(LAENDER)); X = lambda lo: (lo + 180) / 360 * W; Y = lambda la: (90 - la) / 180 * H; r = np.random.default_rng(2)
    for la in np.arange(-88, 90, 1.5): c.drawLine(0, Y(la), W, Y(la), P(.30, 70, 2.0))
    for q in range(0, 360, 15): c.drawLine(X(q - 180), 0, X(q - 180), H, P(.42, 130, 2.4))
    for q in range(-75, 90, 15): c.drawLine(0, Y(q), W, Y(q), P(.42, 130, 2.4))
    for aussen in (True, False):
        for f in D["features"]:
            p = f["properties"]; de = p.get("ADM0_A3") == "DEU"; g = f["geometry"]; M = g["coordinates"] if g["type"] == "MultiPolygon" else [g["coordinates"]]
            for poly in M:
                pf = skia.Path(); pf.setFillType(skia.PathFillType.kEvenOdd); [pf.addPoly([skia.Point(X(a), Y(b)) for a, b, *_ in ri], True) for ri in poly]
                if aussen: c.drawPath(pf, P(.03, 255, 17))
                else: c.drawPath(pf, P(ROT if de else .62 + .12 * ((p.get("MAPCOLOR7", 3) or 3) % 4) / 3)); c.drawPath(pf, P(.10, 255, 2.2 if not de else 3.4))
    sichern(s, "globus")


def stadt():
    """Blick aus einer Wohnung von heute: Nachbarhäuser bei Nacht, Schnee auf den Simsen"""
    W, H = 1400, 1600; s, c = blatt(W, H, .1); himmel_mond(c, W, H, W * .70, H * .20, W * .055, 31, horizont=.8); r = np.random.default_rng(6)
    for f, y0, n in ((.20, .42, 6), (.10, .56, 4)):
        for i in range(n):
            b = W / n; x = i * b + r.uniform(-20, 20); y = H * (y0 + r.uniform(-.07, .07)); c.drawRect(skia.Rect.MakeLTRB(x, y, x + b * .97, H), P(f)); c.drawRect(skia.Rect.MakeLTRB(x - 8, y - 14, x + b * .97 + 8, y + 10), P(.82)); k = 4 if n == 6 else 5
            for j in range(9):
                for q in range(k): X, Y, w_, h_ = x + b * (.10 + .84 * q / k), y + 60 + j * 104, b * .52 / k * 1.2, 62; an = r.random() < .30; c.drawRect(skia.Rect.MakeXYWH(X, Y, w_, h_), P(.96 if an else f * .45)); c.drawRect(skia.Rect.MakeXYWH(X - 4, Y + h_, w_ + 8, 7), P(.70)); c.drawLine(X + w_ / 2, Y, X + w_ / 2, Y + h_, P(.05, 255, 3))
    sichern(s, "stadt")


ALLE = dict(stadt=stadt, dielen=dielen, wandholz=wandholz, balken=balken, schindel=schindel, kacheln=kacheln, tischtuch=tischtuch, tapete=tapete, wald=wald, wald_tag=wald_tag, himmel=himmel, hunde=hunde, reiter=reiter, buch=buch, kalender=kalender, handy=handy, globus=globus)
if __name__ == "__main__":
    for n in (sys.argv[1:] or ALLE): ALLE[n]()
