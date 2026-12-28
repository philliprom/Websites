"""Gezeichnete Flächen im Tuschestil: Dielen, Bretter, Tapeten, Kacheln, Stein, Zeitung, Türen. Alle Muster schließen am Rand nahtlos an."""
import math
import os

import numpy as np
import skia

HIER = os.path.dirname(os.path.abspath(__file__)); T = HIER + "/build/tex/"; os.makedirs(T, exist_ok=True)
SCHR = {}


def F(h, a=255): h = h.lstrip("#"); return skia.Color(int(h[:2], 16), int(h[2:4], 16), int(h[4:6], 16), a)
def ab(h, f): h = h.lstrip("#"); return "#" + "".join(f"{max(0, min(255, int(int(h[i:i + 2], 16) * f))):02x}" for i in (0, 2, 4))
def P(f, a=255, w=0., weich=0.):
    p = skia.Paint(AntiAlias=True, Color=F(f, a))
    if w: p.setStyle(skia.Paint.kStroke_Style); p.setStrokeWidth(w); p.setStrokeCap(skia.Paint.kRound_Cap); p.setStrokeJoin(skia.Paint.kRound_Join)
    if weich: p.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, weich))
    return p


def weg(Q, zu=False):
    p = skia.Path(); p.moveTo(*map(float, Q[0]))
    for i in range(1, len(Q)): p.lineTo(*map(float, Q[i]))
    if zu: p.close()
    return p


def strich(c, Q, d, f="#1a0f18", a=255, spitz=.6):
    """Tuschestrich mit spitzen Enden durch die Punkte Q (Pixel)"""
    Q = np.asarray(Q, float)
    if len(Q) < 5: t = np.linspace(0, 1, 24); s = np.linspace(0, 1, len(Q)); Q = np.stack([np.interp(t, s, Q[:, 0]), np.interp(t, s, Q[:, 1])], 1)
    D = np.gradient(Q, axis=0); D /= np.linalg.norm(D, axis=1, keepdims=True) + 1e-9; N = np.stack([-D[:, 1], D[:, 0]], 1); b = np.sin(np.pi * np.linspace(0.02, .98, len(Q))) ** spitz * d / 2; c.drawPath(weg(np.concatenate([Q + N * b[:, None], (Q - N * b[:, None])[::-1]]), True), P(f, a))


def blatt(w, h, f): s = skia.Surface(w, h); s.getCanvas().clear(F(f)); return s, s.getCanvas()
def sichern(s, name): s.makeImageSnapshot().save(T + name + ".png", skia.kPNG); print(name, flush=True)


def flecken(c, w, h, f, n, r0, r1, a, seed):
    r = np.random.default_rng(seed)
    for _ in range(n):
        x, y, q = r.uniform(0, w), r.uniform(0, h), r.uniform(r0, r1); p = P(f, a, 0, q * .45)
        for dx in (-w, 0, w):
            for dy in (-h, 0, h):
                if -q * 2 < x + dx < w + q * 2 and -q * 2 < y + dy < h + q * 2: c.drawOval(skia.Rect.MakeXYWH(x + dx - q, y + dy - q * .6, 2 * q, 1.2 * q), p)


def bretter(name, f, n, seed, stoss=True, w=1536, linie=1.):
    """Bretter laufen waagerecht im Bild (u-Richtung)"""
    s, c = blatt(w, w, f); r = np.random.default_rng(seed); H = w / n
    for i in range(n):
        y0 = i * H; x0 = r.uniform(0, w) if stoss else -1; S = [(0, w, ab(f, r.uniform(.82, 1.12)))] if x0 < 0 else [(0, x0, ab(f, r.uniform(.82, 1.12))), (x0, w, ab(f, r.uniform(.82, 1.12)))]
        for a, b, g in S: c.drawRect(skia.Rect.MakeLTRB(a, y0, b, y0 + H), P(g))
        c.save(); c.clipRect(skia.Rect.MakeLTRB(0, y0 + 3, w, y0 + H - 3))
        for k in range(9):                                                       # Maserung
            y = y0 + H * (k + .5 + r.uniform(-.25, .25)) / 9; a, l = r.uniform(-.1, .7) * w, r.uniform(.25, .8) * w; t = np.linspace(0, 1, 40); f1, f2 = r.uniform(1, 3), r.uniform(0, 6.28); Q = np.stack([a + l * t, y + H * .035 * np.sin(t * f1 * 6.28 + f2)], 1)
            for dx in (-w, 0): strich(c, Q + (dx, 0), r.uniform(1.6, 3.6) * linie, "#20121a", int(r.uniform(90, 190)))
        for k in range(r.integers(0, 3)):                                        # Astloch
            x, y, q = r.uniform(.08, .92) * w, y0 + H * r.uniform(.3, .7), r.uniform(.09, .17) * H
            for j, (m, al) in enumerate(((1., 230), (1.8, 150), (2.6, 90))): c.drawOval(skia.Rect.MakeXYWH(x - q * m * 1.5, y - q * m, q * m * 3, q * m * 2), P("#20121a", al, 0 if j == 0 else 2.4))
        c.restore(); strich(c, [(-20, y0), (w + 20, y0)], 7 * linie, "#140b12", 255, .02)
        if x0 >= 0:
            strich(c, [(x0, y0), (x0, y0 + H)], 5 * linie, "#140b12", 255, .02)
            for q in (.25, .75): c.drawCircle(x0 - 16, y0 + H * q, 4.5, P("#140b12")); c.drawCircle(x0 + 16, y0 + H * q, 4.5, P("#140b12"))
    flecken(c, w, w, "#140b18", 26, 30, 130, 34, seed + 1); sichern(s, name)


def tapete_kueche():
    w = 1024; s, c = blatt(w, w, "#d9a24a"); r = np.random.default_rng(2)     # warmes Siebziger-Muster: Kreise in Orange, Braun, Creme
    for i in range(4):
        for j in range(4):
            x, y = (i + .5) * w / 4, (j + .5) * w / 4
            for q, f in ((.46, "#b8552f"), (.36, "#e9c98a"), (.25, "#8a3d2c"), (.13, "#f0dcae")): c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(x - q * w / 4, y - q * w / 4, 2 * q * w / 4, 2 * q * w / 4), q * w / 7, q * w / 7), P(f)); c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(x - q * w / 4, y - q * w / 4, 2 * q * w / 4, 2 * q * w / 4), q * w / 7, q * w / 7), P("#3a1a1c", 150, 2.6))
    flecken(c, w, w, "#3a1a10", 22, 40, 150, 26, 4); sichern(s, "tapete_kueche")


def tapete_schlaf():
    w = 1024; s, c = blatt(w, w, "#4d3a72"); g = "#6b52a0"; d = "#30224e"
    def ranke(x, y, m):
        for k in (-1, 1):
            t = np.linspace(0, 1, 30); Q = np.stack([x + k * m * (.05 + .34 * np.sin(t * 2.6)), y + m * (.55 - 1.05 * t)], 1); strich(c, Q, 13, g)
            for q in (.25, .45, .65, .85): i = int(q * 29); X, Y = Q[i]; c.save(); c.translate(X, Y); c.rotate(k * (38 - 60 * q)); c.drawOval(skia.Rect.MakeXYWH(-m * .055, -m * .17, m * .11, m * .2), P(g)); strich(c, [(0, m * .02), (0, -m * .15)], 3, d, 200); c.restore()
        for i in range(7): a = i * 2 * math.pi / 7; c.save(); c.translate(x, y - m * .52); c.rotate(math.degrees(a)); c.drawOval(skia.Rect.MakeXYWH(-m * .05, -m * .17, m * .10, m * .15), P("#8a6cc0")); c.drawOval(skia.Rect.MakeXYWH(-m * .05, -m * .17, m * .10, m * .15), P(d, 200, 2.6)); c.restore()
        c.drawCircle(x, y - m * .52, m * .055, P("#d8b86a"))
    for i in range(-1, 3):
        for j in range(-1, 4): ranke(i * w / 2 + (w / 4 if j % 2 else 0), j * w / 2 + w / 4, w * .23)
    for x in np.arange(0, w, w / 8): strich(c, [(x, -5), (x, w + 5)], 2.5, d, 120, .02)
    flecken(c, w, w, "#120a24", 20, 40, 150, 34, 6); sichern(s, "tapete_schlaf")


def kacheln():
    w = 1024; n = 6; s, c = blatt(w, w, "#8f8a78"); r = np.random.default_rng(3); q = w / n
    for i in range(n):
        for j in range(n):
            x, y = i * q, j * q; f = ab("#dfe3d2" if (i + j) % 3 else "#8fb3a8", r.uniform(.90, 1.05)); c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(x + 4, y + 4, q - 8, q - 8), 9, 9), P(f)); c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(x + 4, y + 4, q - 8, q - 8), 9, 9), P("#1c1420", 220, 3.4)); strich(c, [(x + 18, y + 22), (x + q * .55, y + 18)], 5, "#ffffff", 150)
            if (i * 7 + j * 3) % 11 == 0: X = np.cumsum(r.normal(0, 9, 14)) + x + q * .5; Y = np.linspace(y + 10, y + q - 10, 14); strich(c, np.stack([X, Y], 1), 2.6)
    flecken(c, w, w, "#40301a", 16, 30, 110, 30, 8); sichern(s, "kacheln")


def stein():
    w = 1536; s, c = blatt(w, w, "#2c2a2e"); r = np.random.default_rng(5); n = 9; H = w / n
    for j in range(n):
        m = 6; v = (j % 2) * w / m / 2
        for i in range(-1, m + 1):
            a, b = i * w / m + v, (i + 1) * w / m + v; g = ab("#6f746a", r.uniform(.72, 1.12)); z = r.uniform(-7, 7, 8)
            Q = [(a + 9 + z[0], j * H + 8 + z[1]), ((a + b) / 2, j * H + 6 + z[2] * .4), (b - 9 + z[3], j * H + 8 + z[4]), (b - 7, (j + .5) * H), (b - 9 + z[5], (j + 1) * H - 8), ((a + b) / 2, (j + 1) * H - 6), (a + 9 + z[6], (j + 1) * H - 8 + z[7] * .5), (a + 7, (j + .5) * H)]
            for dx in (-w, 0, w):
                if b + dx < -5 or a + dx > w + 5: continue
                p = weg([(x + dx, y) for x, y in Q], True); c.drawPath(p, P(g)); c.drawPath(p, P("#141018", 255, 6.5))
                for k in range(5): x, y = a + dx + (b - a) * (.15 + .14 * k), (j + .72) * H; strich(c, [(x, y), (x + 16, y + H * .15)], 3, a=150)
    flecken(c, w, w, "#0c1410", 26, 50, 190, 60, 9); sichern(s, "stein")


def tuer(name, f, seed):
    """Brettertür hochkant 0.86 × 2.0"""
    w, h = 860, 2000; s, c = blatt(w, h, f); r = np.random.default_rng(seed); n = 5
    for i in range(n):
        x = i * w / n; c.drawRect(skia.Rect.MakeXYWH(x, 0, w / n, h), P(ab(f, r.uniform(.84, 1.1))))
        for k in range(6): X = x + w / n * (k + .5) / 6; t = np.linspace(0, 1, 40); y0, l = r.uniform(-.1, .6) * h, r.uniform(.2, .6) * h; strich(c, np.stack([X + 7 * np.sin(t * 9 + k), y0 + l * t], 1), r.uniform(2, 4), "#1a0a10", int(r.uniform(90, 180)))
        strich(c, [(x, -10), (x, h + 10)], 8, "#12080c", 255, .02)
    flecken(c, w, h, "#12060a", 20, 40, 180, 60, seed + 3); sichern(s, name)


def schrift(c, t, x, y, g, f="#1c1518", mitte=True, name="serif", fett=True, breit=None):
    ty = skia.Typeface(name, skia.FontStyle.Bold() if fett else skia.FontStyle.Normal()); fo = skia.Font(ty, g); b = fo.measureText(t)
    if breit and b > breit: fo.setScaleX(breit / b); b = breit
    c.drawString(t, x - (b / 2 if mitte else 0), y, fo, P(f)); return b


def zeitung():
    w, h = 1400, 1900; s, c = blatt(w, h, "#d8ccb0"); r = np.random.default_rng(7)
    flecken(c, w, h, "#8a6a3a", 14, 60, 240, 26, 12); schrift(c, "DORFBOTE", w / 2, 210, 210, breit=1200); strich(c, [(60, 250), (w - 60, 250)], 9, spitz=.02); schrift(c, "Montag   ·   Nr. 52   ·   Wetter: dunkel", w / 2, 300, 40, fett=False); strich(c, [(60, 325), (w - 60, 325)], 5, spitz=.02)
    c.drawRect(skia.Rect.MakeLTRB(90, 380, w - 90, 1230), P("#efe6cc")); c.drawRect(skia.Rect.MakeLTRB(90, 380, w - 90, 1230), P("#1c1518", 255, 10)); schrift(c, "VERMISST", w / 2, 590, 220, breit=1080); schrift(c, "niemand", w / 2, 980, 250, name="serif", fett=False, breit=900); strich(c, [(300, 1060), (w - 300, 1045)], 8)
    schrift(c, "Alle da. Alles gut.", w / 2, 1180, 72, fett=False)
    for sp in range(3):
        for z in range(15): x = 90 + sp * 415; y = 1310 + z * 36; strich(c, [(x, y), (x + r.uniform(300, 385), y)], 13, "#4a4038", 170, .04)
    sichern(s, "zeitung")


def zeitung2():
    """Rückseite: Rätsel und Rezept"""
    w, h = 1400, 1900; s, c = blatt(w, h, "#d8ccb0"); r = np.random.default_rng(17); flecken(c, w, h, "#8a6a3a", 14, 60, 240, 26, 13); schrift(c, "REZEPT DER WOCHE", w / 2, 190, 130, breit=1220); strich(c, [(60, 230), (w - 60, 230)], 8, spitz=.02); schrift(c, "So wird er richtig rund", w / 2, 320, 84, fett=False, breit=1100)
    cx, cy = w / 2, 660; c.drawPath(weg([(cx - 300, cy + 130), (cx + 300, cy + 130), (cx + 300, cy - 60), (cx - 300, cy - 110)], True), P("#efe6cc")); [c.drawPath(weg([(cx - 300, cy + a), (cx + 300, cy + a), (cx + 300, cy + a + 34), (cx - 300, cy + a + 34)], True), P("#5a3a2a")) for a in (-60, 20, 96)]; c.drawPath(weg([(cx - 300, cy + 130), (cx + 300, cy + 130), (cx + 300, cy - 60), (cx - 300, cy - 110)], True), P("#1c1518", 255, 10)); c.drawCircle(cx + 160, cy - 130, 66, P("#a8322e")); c.drawCircle(cx + 160, cy - 130, 66, P("#1c1518", 255, 9)); strich(c, [(cx + 160, cy - 190), (cx + 190, cy - 270), (cx + 260, cy - 290)], 11)
    for i in range(9):
        for j in range(9):
            x, y = 90 + i * 68, 960 + j * 68; c.drawRect(skia.Rect.MakeXYWH(x, y, 68, 68), P("#1c1518" if (i * 5 + j * 7) % 4 == 0 else "#efe6cc")); c.drawRect(skia.Rect.MakeXYWH(x, y, 68, 68), P("#1c1518", 255, 4))
    for z in range(17): y = 985 + z * 37; strich(c, [(770, y), (770 + r.uniform(420, 540), y)], 13, "#4a4038", 170, .04)
    for z in range(6): y = 1640 + z * 37; strich(c, [(90, y), (90 + r.uniform(1050, 1210), y)], 13, "#4a4038", 170, .04)
    sichern(s, "zeitung2")


def zifferblatt():
    s, c = blatt(512, 512, "#efe6cc"); c.drawCircle(256, 256, 250, P("#efe6cc"))
    for i in range(12): a = i * math.pi / 6; schrift(c, str(i or 12), 256 + 190 * math.sin(a), 256 - 190 * math.cos(a) + 22, 62)
    sichern(s, "uhr")


def karo(name, a, b, c_):
    """Karotuch: zwei Streifenrichtungen, wo sie sich kreuzen dunkler"""
    w = 512; s, c = blatt(w, w, a); n = 4; q = w / n
    for i in range(n): c.drawRect(skia.Rect.MakeXYWH(i * q, 0, q / 2, w), P(b)); 
    for j in range(n):
        c.drawRect(skia.Rect.MakeXYWH(0, j * q, w, q / 2), P(b))
        for i in range(n): c.drawRect(skia.Rect.MakeXYWH(i * q, j * q, q / 2, q / 2), P(c_))
    for i in range(2 * n):
        for d in (0, 1): strich(c, [(i * q / 2, -9), (i * q / 2, w + 9)] if d else [(-9, i * q / 2), (w + 9, i * q / 2)], 2.2, "#2a1218", 110, .02)
    sichern(s, name)


def flicken():
    """Flickendecke mit Nähten"""
    w = 1024; n = 5; q = w / n; s, c = blatt(w, w, "#7a2f3a"); r = np.random.default_rng(12); Fa = ("#8f3340", "#c9863a", "#3f6f6a", "#d8c59a", "#5a4a86", "#a8503a", "#6f8f5a")
    for i in range(n):
        for j in range(n):
            f = Fa[(i * 3 + j * 5 + (i * j) % 3) % 7]; x, y = i * q, j * q; c.save(); c.clipRect(skia.Rect.MakeXYWH(x, y, q, q)); c.drawRect(skia.Rect.MakeXYWH(x, y, q, q), P(f)); k = (i + 2 * j) % 4; g = ab(f, 1.28)
            if k == 0: [c.drawCircle(x + q * (a + .5) / 4, y + q * (b + .5) / 4, q * .05, P(g)) for a in range(4) for b in range(4)]
            if k == 1: [c.drawRect(skia.Rect.MakeXYWH(x + q * a / 5, y, q * .09, q), P(g)) for a in range(5)]
            if k == 2: [c.drawLine(x - q + q * a / 3, y + q, x + q * a / 3, y, P(g, 255, q * .06)) for a in range(7)]
            c.restore()
            for a in np.arange(.06, .98, .11):
                for A, B_ in (((x + 14, y + q * a), (x + 14, y + q * (a + .05))), ((x + q * a, y + 14), (x + q * (a + .05), y + 14)), ((x + q - 14, y + q * a), (x + q - 14, y + q * (a + .05))), ((x + q * a, y + q - 14), (x + q * (a + .05), y + q - 14))): c.drawLine(*A, *B_, P("#f0e2c4", 230, 4.5))
            strich(c, [(x, y - 5), (x, y + q + 5)], 7, "#2a1018", 255, .02); strich(c, [(x - 5, y), (x + q + 5, y)], 7, "#2a1018", 255, .02)
    sichern(s, "flicken")


def himmel(name, oben, unten, mond, stadt):
    """Nachthimmel hinter dem Fenster: Mond, Wolken, kahle Äste"""
    w, h = 800, 1000; s = skia.Surface(w, h); c = s.getCanvas(); c.drawPaint(skia.Paint(Shader=skia.GradientShader.MakeLinear([skia.Point(0, 0), skia.Point(0, h)], [F(oben), F(unten)]))); r = np.random.default_rng(4)
    for _ in range(60): c.drawCircle(r.uniform(0, w), r.uniform(0, h * .7), r.uniform(1.5, 4), P("#ffffff", int(r.uniform(90, 230))))
    mx, my = mond; c.drawCircle(mx, my, 210, P("#fff0c0", 50, 0, 60)); c.drawCircle(mx, my, 118, P("#fff4d0"))
    for x, y, q in ((-40, -20, 22), (30, 40, 30), (46, -46, 14), (-20, 56, 12)): c.drawCircle(mx + x, my + y, q, P("#e2cf9a"))
    for i in range(5): y = my + r.uniform(-120, 160); x = r.uniform(-100, w); [c.drawOval(skia.Rect.MakeXYWH(x + k * 60, y - 14 * math.sin(k), 170, 40), P(ab(unten, .8), 170)) for k in range(4)]
    def ast(x, y, a, l, d, t):
        X, Y = x + math.cos(a) * l, y - math.sin(a) * l; c.drawLine(x, y, X, Y, P("#0c0814", 255, d))
        if t: [ast(X, Y, a + v + r.normal(0, .1), l * r.uniform(.62, .8), d * .62, t - 1) for v in (-.48, .42)]
    ast(w * .92, h + 40, 1.85, 260, 34, 6); ast(w * .02, h + 60, 1.2, 190, 22, 5); c.drawPath(weg([(0, h)] + [(x, h - 90 - 30 * math.sin(x * .01) - 14 * math.sin(x * .05)) for x in range(0, w + 40, 40)] + [(w, h)], True), P("#dfe6ff" if stadt else "#8f9ad0")); sichern(s, name)


def aussen():
    """Winternacht um das Haus: Sterne, Hügel, Tannen, ein fernes Dorf"""
    w, h = 1400, 2100; s = skia.Surface(w, h); c = s.getCanvas(); c.drawPaint(skia.Paint(Shader=skia.GradientShader.MakeLinear([skia.Point(0, 0), skia.Point(0, h * .68)], [F("#120c36"), F("#4c3c96")]))); r = np.random.default_rng(6); y0 = h * .655
    for _ in range(240): c.drawCircle(r.uniform(0, w), r.uniform(0, y0 * .95), r.uniform(.8, 2.8), P("#ffffff", int(r.uniform(80, 230))))
    for i in range(7): y = r.uniform(h * .20, h * .5); x = r.uniform(-100, w); [c.drawOval(skia.Rect.MakeXYWH(x + k * 70, y - 16 * math.sin(k), 210, 44), P("#5a4aa6", 120)) for k in range(4)]
    for d, f, a in ((0, "#3a3080", 60), (44, "#5a52a8", 44), (96, "#8a86d0", 30)):
        c.drawPath(weg([(0, h)] + [(x, y0 - 70 + d + a * math.sin(x * .0052 + d) + a * .4 * math.sin(x * .013 + 2 * d)) for x in range(0, w + 20, 20)] + [(w, h)], True), P(f))
        for _ in range(26):
            x = r.uniform(0, w); y = y0 - 66 + d + a * math.sin(x * .0052 + d) + a * .4 * math.sin(x * .013 + 2 * d); g = r.uniform(26, 58) * (1 + d / 90); c.drawPath(weg([(x, y - g * 1.9), (x + g * .5, y + 6), (x - g * .5, y + 6)], True), P("#171038" if d else "#241c5c"))
    for i in range(9): x = 250 + i * 26 + r.uniform(-8, 8); c.drawRect(skia.Rect.MakeXYWH(x, y0 - 34 + 10 * math.sin(i), 7, 8), P("#ffd070"))
    sichern(s, "aussen")


def hochzeit():
    """altes Hochzeitsfoto: er mit dunklem Schnurrbart, sie mit Schleier im Schatten, zwei helle Augen, viel zu lange Finger auf seiner Schulter"""
    w, h = 900, 1200; s, c = blatt(w, h, "#b89a6a"); r = np.random.default_rng(3); I = "#1c120e"; c.drawPaint(skia.Paint(Shader=skia.GradientShader.MakeRadial(skia.Point(w / 2, h * .42), 760, [F("#cfb482"), F("#6a4a2c")])))
    for x in range(-60, w, 130): strich(c, [(x, 0), (x + 30, h * .4), (x, h)], 8, "#5a3f26", 130, .1)
    p = lambda Q, f, l=7.: (c.drawPath(weg(Q, True), P(f)), c.drawPath(weg(Q, True), P(I, 255, l)))
    def ei(x, y, a, b, f, l=7.): R_ = skia.Rect.MakeXYWH(x - a, y - b, 2 * a, 2 * b); c.drawOval(R_, P(f)); c.drawOval(R_, P(I, 255, l))
    # Braut (rechts), etwas größer als er: runder Schleier mit Blumenkranz, langes dunkles Haar, leichenblasses Gesicht mit hohlen Augen, Brautstrauß
    bogen = lambda a, b_, y: [(640 + a * math.cos(q), y - b_ * math.sin(q)) for q in np.linspace(0, math.pi, 40)]
    p(bogen(172, 172, 385) + [(446, 640), (398, 1210), (892, 1210), (838, 640)], "#e4d6b4"); [strich(c, [(486 + i * 28, 300 + abs(i - 5.5) * 14), (460 + i * 33, 660), (436 + i * 40, 1200)], 5, "#8f7a52", 150, .3) for i in range(12)]
    p([(566, 570), (528, 640), (548, 800), (500, 1210), (806, 1210), (764, 800), (780, 640), (728, 570), (690, 620), (640, 634), (594, 620)], "#efe4c6"); [strich(c, [(560 + i * 40, 800), (545 + i * 54, 1010), (532 + i * 64, 1205)], 5, "#a08c62", 150, .3) for i in range(5)]
    p(bogen(128, 150, 390) + [(504, 560), (516, 770), (560, 690), (572, 520), (710, 520), (724, 690), (768, 770), (778, 560)], "#1a100c", 5); ei(640, 412, 88, 126, "#d3cfae", 5)
    for x, s_ in ((604, 1), (677, -1)): c.drawOval(skia.Rect.MakeXYWH(x - 36, 356, 72, 88), P("#8d8a6a", 170, 0, 8)); ei(x, 398, 25, 33, "#150c0a", 4); c.drawCircle(x + 3 * s_, 402, 14, P("#fff6d8", 80, 0, 7)); c.drawCircle(x + 3 * s_, 402, 6.5, P("#fffbe8"))
    strich(c, [(634, 428), (630, 446), (640, 452)], 5, "#4a4030"); [strich(c, [(x, 440 + d), (x + 6 * s_, 462 + d), (x + 2 * s_, 480 + d)], 4, "#6d694c", 200) for x, s_, d in ((578, 1, 0), (702, -1, 0))]
    M = [(578, 474), (606, 494), (640, 501), (676, 493), (704, 472)]; U = [(690, 500), (664, 519), (640, 523), (614, 519), (592, 501)]; p(M + U, "#150c0a", 4); [c.drawLine(x, y + 2, x + d, y + 19 - abs(x - 640) * .06, P("#e9e2c0", 255, 6)) for x, y, d in ((600, 491, 1), (614, 497, 0), (628, 500, 0), (642, 501, 0), (656, 499, 0), (670, 495, -1), (683, 489, -1))]
    for Q, l in ((((596, 268), (570, 360), (582, 470), (566, 600)), 11), (((612, 262), (592, 340), (600, 440), (590, 560)), 6), (((690, 268), (712, 360), (700, 480), (718, 610)), 12), (((668, 262), (686, 330), (676, 372), (690, 450), (684, 540)), 6), (((640, 258), (646, 320), (636, 366)), 5)): strich(c, list(Q), l, "#1a100c")
    def bluete(x, y, k, f): [c.drawCircle(x + k * math.cos(q), y + k * math.sin(q), k * .72 + 3, P(I)) for q in np.linspace(.3, 6.58, 6)[:5]]; [c.drawCircle(x + k * math.cos(q), y + k * math.sin(q), k * .72, P(f)) for q in np.linspace(.3, 6.58, 6)[:5]]; c.drawCircle(x, y, k * .62, P("#c08a3a"))
    for i, q in enumerate(np.linspace(math.radians(158), math.radians(22), 9)): x, y = 640 + 138 * math.cos(q), 352 - 112 * math.sin(q); [p([(x, y), (x + s_ * 20, y - 22), (x + s_ * 36, y - 6)], "#6a6a3a", 3) for s_ in (-1, 1)]; bluete(x, y, 13 + 3 * (i % 2), "#f6ecd2" if i % 2 else "#e2c79a")
    for i in range(9): q = i * 2.4; bluete(664 + 15 * math.sqrt(i) * 1.7 * math.cos(q), 905 + 15 * math.sqrt(i) * 1.5 * math.sin(q), 15, "#f6ecd2" if i % 2 else "#dcb98a")
    # Bräutigam
    p([(110, 1210), (120, 760), (200, 660), (330, 630), (470, 670), (520, 760), (530, 1210)], "#2f2824"); p([(285, 640), (330, 880), (385, 640)], "#efe4c6"); p([(300, 665), (332, 690), (366, 665), (366, 705), (332, 690), (300, 705)], I, 4); ei(330, 480, 108, 138, "#dcb98a"); ei(222, 490, 22, 34, "#dcb98a"); ei(438, 490, 22, 34, "#dcb98a")
    p([(222, 440), (232, 350), (330, 318), (430, 350), (440, 440), (400, 385), (330, 370), (262, 388)], "#3a2820")
    for x in (290, 370): ei(x, 470, 21, 15, "#f6ead0", 5); c.drawCircle(x, 471, 8, P(I)); strich(c, [(x - 30, 436), (x, 426), (x + 30, 436)], 13, I)
    ei(330, 520, 24, 30, "#d8a878", 5); p([(250, 585), (290, 545), (330, 556), (370, 545), (412, 585), (370, 580), (330, 572), (290, 580)], "#3a2820", 4); strich(c, [(300, 596), (330, 606), (362, 596)], 6)
    for i, (x, y) in enumerate(((486, 660), (462, 640), (436, 628), (410, 626))):      # ihre Hand auf seiner Schulter
        Q = [(560, 690 + i * 8), (x + 34, y - 14), (x, y + 6), (x - 34, y + 118 + 8 * i)]; t = np.linspace(0, 1, 24); X = np.interp(t, np.linspace(0, 1, 4), [q[0] for q in Q]); Y = np.interp(t, np.linspace(0, 1, 4), [q[1] for q in Q]); c.drawPath(weg(np.stack([X, Y], 1)), P(I, 255, 27)); c.drawPath(weg(np.stack([X, Y], 1)), P("#cdbf98", 255, 16)); c.drawCircle(float(X[-1]), float(Y[-1]) + 8, 7, P(I))
    flecken(c, w, h, "#3a2412", 26, 30, 150, 34, 9); c.drawRect(skia.Rect.MakeLTRB(0, 0, w, h), P("#e8d8b0", 255, 60)); sichern(s, "hochzeit")


def drehen(a, b):
    from PIL import Image
    Image.open(T + a + ".png").transpose(Image.Transpose.ROTATE_90).save(T + b + ".png"); print(b, flush=True)


def kalender():
    w, h = 600, 800; s, c = blatt(w, h, "#efe6cc"); c.drawRect(skia.Rect.MakeXYWH(0, 0, w, 210), P("#a8322e")); schrift(c, "DEZEMBER", w / 2, 145, 96, "#f6ecd2", breit=520)
    for i in range(31):
        x, y = 75 + (i % 7) * 75, 300 + (i // 7) * 100; schrift(c, str(i + 1), x, y, 44)
        if 5 <= i <= 25: strich(c, [(x - 30, y + 14), (x + 28, y - 44)], 9, "#b8302a"); strich(c, [(x - 28, y - 42), (x + 30, y + 12)], 9, "#b8302a")
    sichern(s, "kalender")


if __name__ == "__main__":
    bretter("dielen", "#a8663a", 7, 1); bretter("decke", "#8a5a44", 7, 4, False); bretter("dach", "#6a5562", 8, 9); tapete_kueche(); tapete_schlaf(); kacheln(); stein(); tuer("tuer_keller", "#8c2a2a", 3); tuer("tuer_haus", "#3f5a48", 8); aussen(); zeitung(); zeitung2(); zifferblatt(); karo("karo_rot", "#f0e6d2", "#d9675a", "#b0322e"); karo("karo_blau", "#e9e6da", "#8fa8c8", "#4a6a9a"); flicken(); himmel("himmel_nacht", "#1c1448", "#5a4a9c", (250, 300), True); himmel("himmel_morgen", "#7aa8c8", "#f2c890", (-400, 300), True); hochzeit(); drehen("dielen", "dielen_q"); drehen("decke", "decke_q"); kalender()
