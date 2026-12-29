"""Gezeichnete Flächen im Tuschestil für den Zug: Teppich, Landschaft, Tunnel, Gegenzug, Anzeigen, Schilder, Jackenaufdruck. Laufende Flächen schließen seitlich nahtlos an."""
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


def schrift(c, t, x, y, g, f="#1c1518", mitte=True, name="serif", fett=True, breit=None):
    ty = skia.Typeface(name, skia.FontStyle.Bold() if fett else skia.FontStyle.Normal()); fo = skia.Font(ty, g); b = fo.measureText(t)
    if breit and b > breit: fo.setScaleX(breit / b); b = breit
    c.drawString(t, x - (b / 2 if mitte else 0), y, fo, P(f)); return b



ANTON = HIER + "/assets/fonts/Anton-Regular.ttf"


def anton(c, t, x, y, g, f="#ffffff", mitte=True, breit=None, rand=0., randf="#120c18"):
    """Text in Anton; y = Grundlinie"""
    ty = skia.Typeface.MakeFromFile(ANTON); fo = skia.Font(ty, g); b = fo.measureText(t)
    if breit and b > breit: fo.setScaleX(breit / b); b = breit
    x0 = x - (b / 2 if mitte else 0)
    if rand: c.drawString(t, x0, y, fo, P(randf, 255, rand))
    c.drawString(t, x0, y, fo, P(f)); return b


def verlauf(c, w, h, F_, S=None): c.drawPaint(skia.Paint(Shader=skia.GradientShader.MakeLinear([skia.Point(0, 0), skia.Point(0, h)], [F(f) for f in F_], S)))
def nahtlos(w, x, r, mal):                                                       # zeichnet am linken und rechten Rand doppelt
    for dx in (-w, 0, w):
        if -r < x + dx < w + r: mal(x + dx)


def teppich():
    w = 1024; s, c = blatt(w, w, "#3b3a6b"); r = np.random.default_rng(3); Fa = ("#e08a3a", "#5fb0b8", "#8a78c8", "#27264e", "#c8c0e8")
    for i in range(420):
        x, y, a, l = r.uniform(0, w), r.uniform(0, w), r.uniform(0, 3.14), r.uniform(9, 30); f = Fa[i % 5]
        for dx in (-w, 0, w):
            for dy in (-w, 0, w):
                X, Y = x + dx, y + dy
                if -40 < X < w + 40 and -40 < Y < w + 40: c.drawLine(X - l * math.cos(a), Y - l * math.sin(a), X + l * math.cos(a), Y + l * math.sin(a), P(f, 200, 7))
    flecken(c, w, w, "#14122e", 18, 40, 150, 40, 5); sichern(s, "teppich")


def tanne(c, x, y, g, f, schnee="#aab6f0"):
    for k in range(4): a = g * (.24 + .13 * k); yo = y - g * (1.75 - .42 * k); c.drawPath(weg([(x, yo - g * .32), (x + a, yo + g * .34), (x - a, yo + g * .34)], True), P(f)); strich(c, [(x - a * .1, yo - g * .18), (x - a * .62, yo + g * .20)], g * .055, schnee, 210)
    c.drawRect(skia.Rect.MakeLTRB(x - g * .05, y - g * .16, x + g * .05, y + 4), P(f))


def landschaft():
    """Winternacht vor den Fenstern, 4096 breit, nahtlos: Himmel, Hügel, Schneefelder, Dörfer mit Licht"""
    w, h = 4096, 1024; s, c = blatt(w, h, "#101a4a"); verlauf(c, w, h, ("#0a1038", "#2a2f8a", "#5a55b8"), (0., .42, .66)); r = np.random.default_rng(6); k = 2 * math.pi / w
    for _ in range(260): c.drawCircle(r.uniform(0, w), r.uniform(0, h * .5), r.uniform(1., 3.2), P("#ffffff", int(r.uniform(90, 240))))
    for i in range(9):
        y, x = r.uniform(h * .08, h * .42), r.uniform(0, w)
        for q in range(5): nahtlos(w, x + q * 90, 300, lambda X: c.drawOval(skia.Rect.MakeXYWH(X, y - 18 * math.sin(q), 260, 42), P("#6a64c8", 105)))
    B_ = lambda x, d, a, m, p: h * d + a * math.sin(x * k * m + p) + a * .45 * math.sin(x * k * (2 * m + 1) + 2 * p)
    for d, f, a, m, p in ((.56, "#3a3a94", 46, 3, .4), (.63, "#5b5fc0", 34, 4, 1.7), (.72, "#8f98e6", 26, 5, 2.9)):
        c.drawPath(weg([(0, h)] + [(x, B_(x, d, a, m, p)) for x in range(0, w + 16, 16)] + [(w, h)], True), P(f))
        for _ in range(46): x = r.uniform(0, w); g = r.uniform(24, 54) * (1 + 3 * (d - .56)); nahtlos(w, x, 80, lambda X: tanne(c, X, B_(x, d, a, m, p) + 8, g, "#161a4c" if d < .7 else "#1a2058"))
    for i in range(7):                                                           # Dörfer
        x0 = (i + .5) * w / 7 + r.uniform(-140, 140)
        for j in range(r.integers(3, 7)):
            x = x0 + j * 62 + r.uniform(-14, 14); y = B_(x, .72, 26, 5, 2.9) + r.uniform(10, 46); b, hh = r.uniform(40, 60), r.uniform(30, 44)
            def haus(X):
                c.drawRect(skia.Rect.MakeLTRB(X - b / 2, y - hh, X + b / 2, y), P("#2a2458")); c.drawPath(weg([(X - b * .62, y - hh), (X, y - hh - b * .52), (X + b * .62, y - hh)], True), P("#dfe6ff"))
                for u in (-.24, .24): c.drawRect(skia.Rect.MakeXYWH(X + b * u - 7, y - hh * .72, 14, 16), P("#ffcf5a"))
                c.drawCircle(X, y - hh * .5, 46, P("#ffb84a", 42, 0, 18))
            nahtlos(w, x, 90, haus)
    for i in range(150): x, y, l = r.uniform(0, w), r.uniform(h * .80, h), r.uniform(80, 420); nahtlos(w, x, 500, lambda X: strich(c, [(X, y), (X + l, y)], r.uniform(3, 9), "#c4ccff" if i % 2 else "#6f78cc", 170))
    sichern(s, "landschaft")


def nahe():
    """dichter Vordergrund mit Lücken, durchsichtig: Tannen und Masten, die am Fenster vorbeiwischen"""
    w, h = 4096, 1024; s = skia.Surface(w, h); c = s.getCanvas(); c.clear(skia.Color(0, 0, 0, 0)); r = np.random.default_rng(16)
    for i in range(22): x, g = (i + r.uniform(.1, .9)) * w / 22, r.uniform(250, 420); nahtlos(w, x, 400, lambda X: tanne(c, X, h + 30, g, "#0c0e34", "#5a64c0"))
    for x in (500, 2300): c.drawRect(skia.Rect.MakeXYWH(x, 0, 34, h), P("#080a24")); c.drawRect(skia.Rect.MakeXYWH(x - 120, 150, 260, 16), P("#080a24"))
    sichern(s, "nahe")


def wischer():
    """waagerechte Lichtstriche, durchsichtig: Tempo"""
    w, h = 2048, 1024; s = skia.Surface(w, h); c = s.getCanvas(); c.clear(skia.Color(0, 0, 0, 0)); r = np.random.default_rng(26)
    for i in range(46): x, y, l, d = r.uniform(0, w), r.uniform(20, h - 20), r.uniform(200, 700), r.uniform(3, 9); f = ("#dfe8ff", "#9fb4ff", "#ffffff")[i % 3]; nahtlos(w, x, 760, lambda X: strich(c, [(X, y), (X + l, y)], d, f, 200, 1.2))
    sichern(s, "wischer")


def tunnelwand():
    w, h = 2048, 1024; s, c = blatt(w, h, "#3a3a48"); r = np.random.default_rng(9); verlauf(c, w, h, ("#22222e", "#4a4a5a", "#2a2a36"))
    for x in range(0, w, 512): c.drawRect(skia.Rect.MakeXYWH(x, 0, 14, h), P("#17171f"))
    for y, d in ((250, 22), (290, 14), (320, 14)): c.drawRect(skia.Rect.MakeXYWH(0, y, w, d), P("#101018")); c.drawRect(skia.Rect.MakeXYWH(0, y, w, 4), P("#7a7a92"))
    c.drawRect(skia.Rect.MakeXYWH(0, 700, w, 26), P("#c8a838")); flecken(c, w, h, "#0c0c14", 34, 60, 220, 70, 4)
    for x in (300, 1324): c.drawRect(skia.Rect.MakeXYWH(x, 420, 230, 120), P("#18a058")); c.drawRect(skia.Rect.MakeXYWH(x, 420, 230, 120), P("#e8fff0", 255, 8)); c.drawPath(weg([(x + 30, 480), (x + 80, 445), (x + 80, 465), (x + 200, 465), (x + 200, 495), (x + 80, 495), (x + 80, 515)], True), P("#ffffff"))
    sichern(s, "tunnelwand")


def gegenzug():
    """Seite des Gegenzugs: grelle Fenster mit Köpfen, dazwischen dunkles Blech"""
    w, h = 4096, 1024; s, c = blatt(w, h, "#10202e"); c.drawRect(skia.Rect.MakeXYWH(0, 0, w, h), P("#1a3a4a")); c.drawRect(skia.Rect.MakeXYWH(0, 700, w, 70), P("#ff8a2a")); r = np.random.default_rng(2)
    for i in range(16):
        x = i * 256; R_ = skia.Rect.MakeXYWH(x + 24, 180, 208, 390); c.drawRRect(skia.RRect.MakeRectXY(R_, 34, 34), P("#fff2b8")); c.save(); c.clipRRect(skia.RRect.MakeRectXY(R_, 34, 34))
        if i % 3 != 1: X = x + 90 + r.uniform(0, 70); c.drawCircle(X, 400, 44, P("#3a2030")); c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(X - 70, 445, 140, 180), 40, 40), P("#3a2030"))
        c.restore(); c.drawRRect(skia.RRect.MakeRectXY(R_, 34, 34), P("#0a1018", 255, 12))
    sichern(s, "gegenzug")


def punktschrift(name, text, w=640, h=150, f="#ffa52e", zeilen=15):
    """Zugzielanzeige: Text aus leuchtenden Punkten"""
    q = h / zeilen; n = int(w / q); k = skia.Surface(n, zeilen); d = k.getCanvas(); d.clear(skia.ColorBLACK); fo = skia.Font(skia.Typeface("DejaVu Sans Mono", skia.FontStyle.Bold()), zeilen * .92); fo.setEdging(skia.Font.Edging.kAlias); b = fo.measureText(text)
    if b > n - 2: fo.setScaleX((n - 2) / b); b = n - 2
    d.drawString(text, (n - b) / 2, zeilen * .84, fo, skia.Paint(Color=skia.ColorWHITE, AntiAlias=False)); A = np.asarray(k.makeImageSnapshot().toarray())[..., 0]; s, c = blatt(w, h, "#0c0a10")
    for j in range(zeilen):
        for i in range(n):
            an = A[j, i] > 110; c.drawCircle((i + .5) * q, (j + .5) * q, q * .40, P(f if an else "#2a2018"))
            if an: c.drawCircle((i + .5) * q, (j + .5) * q, q * .18, P("#fff0c0"))
    sichern(s, name)


def schild_fahrer():
    w, h = 700, 460; s, c = blatt(w, h, "#f2ead8"); c.drawRect(skia.Rect.MakeXYWH(0, 0, w, h), P("#c8201e", 255, 34)); anton(c, "FÜHRERSTAND", w / 2, 196, 146, "#c8201e", breit=590); strich(c, [(60, 238), (w - 60, 238)], 10, "#c8201e", spitz=.05); anton(c, "KEIN ZUTRITT", w / 2, 386, 122, "#17121a", breit=560); sichern(s, "schild_fahrer")


def schild_not():
    """quer, damit es zwischen Bremskasten und Gepäckablage passt; dazu der kleine Hinweis auf dem Kasten"""
    w, h = 960, 300; s, c = blatt(w, h, "#d81e1a"); c.drawRect(skia.Rect.MakeXYWH(0, 0, w, h), P("#f8ecd8", 255, 26)); anton(c, "NOTBREMSE", w / 2, 236, 226, "#ffffff", breit=820); sichern(s, "schild_not")
    w, h = 800, 190; s, c = blatt(w, h, "#f2ead8"); anton(c, "NUR BEI GEFAHR", w / 2, 146, 142, "#a01410", breit=720); sichern(s, "schild_gefahr")


def karte():
    w, h = 1100, 620; s, c = blatt(w, h, "#241c30"); anton(c, "BORDBISTRO", w / 2, 130, 118, "#ffc04a", breit=900); strich(c, [(60, 165), (w - 60, 165)], 8, "#ffc04a", spitz=.05)
    for i, (a, b) in enumerate((("KAFFEE", "3,20"), ("TEE", "2,90"), ("BREZEL", "2,50"), ("SUPPE", "5,90"))): y = 275 + i * 98; anton(c, a, 90, y, 84, "#fff4dc", False); anton(c, b, 860, y, 84, "#ff9a3a", False); [c.drawCircle(x, y - 14, 4, P("#8a7a9a")) for x in range(420, 830, 26)]
    sichern(s, "karte")


def gesucht():
    """Bildschirm im Bistro: gezeichnetes Fahndungsbild, sieht dem Mann mit dem Kaffee verdächtig ähnlich"""
    w, h = 960, 600; s, c = blatt(w, h, "#16306a"); verlauf(c, w, h, ("#24489a", "#0e1e4a")); c.drawRect(skia.Rect.MakeXYWH(0, 0, w, 96), P("#d01e22")); anton(c, "POLIZEI SUCHT", 40, 76, 74, "#ffffff", False); c.drawRect(skia.Rect.MakeXYWH(50, 126, 400, 390), P("#e4dfd0")); I = "#1a141c"; x, y = 250, 330
    c.drawPath(weg([(80, 516), (120, 452), (205, 430), (295, 430), (380, 452), (420, 516)], True), P("#2a2632")); c.drawPath(weg([(205, 380), (295, 380), (300, 450), (250, 470), (200, 450)], True), P("#c8a68c")); e = skia.Path(); e.addOval(skia.Rect.MakeXYWH(x - 82, y - 130, 164, 232)); c.drawPath(e, P("#d6b49a")); c.drawPath(e, P(I, 255, 6))
    c.drawPath(weg([(164, 300), (160, 236), (190, 192), (250, 176), (312, 192), (340, 236), (336, 300), (318, 244), (250, 226), (182, 244)], True), P(I))
    for q in (-1, 1): c.drawOval(skia.Rect.MakeXYWH(x + q * 36 - 19, y - 32, 38, 22), P("#f6ead0")); c.drawCircle(x + q * 36, y - 21, 8, P(I)); strich(c, [(x + q * 14, y - 46), (x + q * 62, y - 54)], 14, I); strich(c, [(x + q * 20, y + 4), (x + q * 52, y + 6)], 5, "#6a4a62"); strich(c, [(x + q * 46, y + 26), (x + q * 38, y + 62)], 7, "#6a4a52")
    strich(c, [(x - 4, y - 20), (x - 16, y + 24), (x + 8, y + 30)], 7, I); strich(c, [(x - 34, y + 62), (x, y + 58), (x + 34, y + 62)], 8, I)
    for t, yy, g in (("WER KENNT", 260, 92), ("DIESEN MANN?", 376, 92)): anton(c, t, 700, yy, g, "#ffffff" if yy < 300 else "#ffd23a", breit=430)
    c.drawRect(skia.Rect.MakeXYWH(0, 540, w, 60), P("#ffd23a")); anton(c, "HINWEISE BITTE AN DEN SCHAFFNER", w / 2, 588, 46, "#16122a", breit=900); sichern(s, "gesucht")


def lokfuehrer(): w, h = 1024, 272; s, c = blatt(w, h, "#1d3260"); c.drawRect(skia.Rect.MakeXYWH(0, 0, w, h), P("#d8f03a", 255, 20)); anton(c, "LOKFÜHRER", w / 2, 222, 168, "#f6f6ea", breit=930); sichern(s, "lokfuehrer")
def name_huber(): w, h = 640, 340; s, c = blatt(w, h, "#f8f4e8"); c.drawRect(skia.Rect.MakeXYWH(0, 0, w, 84), P("#d02a2a")); c.drawRect(skia.Rect.MakeXYWH(0, 0, w, h), P("#1a141c", 255, 14)); anton(c, "HUBER", w / 2, 296, 216, "#17121a", breit=560); sichern(s, "name_huber")


def tacho():
    w = 900; s, c = blatt(w, w, "#0a1220"); c.drawCircle(450, 450, 420, P("#101e36")); c.drawCircle(450, 450, 420, P("#58d8ff", 255, 10)); fo = lambda v: math.radians(222 - 264 * v / 250)
    for v in range(0, 251, 10):
        a = fo(v); r1 = 330 if v % 50 == 0 else 366; c.drawLine(450 + r1 * math.cos(a), 450 - r1 * math.sin(a), 450 + 396 * math.cos(a), 450 - 396 * math.sin(a), P("#ffffff" if v < 180 else "#ff4a3a", 255, 13 if v % 50 == 0 else 6))
        if v % 50 == 0: anton(c, str(v), 450 + 270 * math.cos(a), 450 - 270 * math.sin(a) + 24, 66, "#dff4ff")
    a = fo(200); c.drawPath(weg([(450 + 380 * math.cos(a), 450 - 380 * math.sin(a)), (450 + 26 * math.cos(a + 1.57), 450 - 26 * math.sin(a + 1.57)), (450 - 60 * math.cos(a), 450 + 60 * math.sin(a)), (450 + 26 * math.cos(a - 1.57), 450 - 26 * math.sin(a - 1.57))], True), P("#ff5a2a")); c.drawCircle(450, 450, 40, P("#ff5a2a"))
    anton(c, "200", 450, 700, 190, "#ffffff"); anton(c, "KM/H", 450, 776, 60, "#58d8ff"); sichern(s, "tacho")


def strecke():
    w, h = 900, 700; s, c = blatt(w, h, "#0a1220"); c.drawRect(skia.Rect.MakeXYWH(0, 0, w, h), P("#58d8ff", 255, 12)); Q = [(80, 610), (330, 600), (470, 560), (520, 450), (500, 330), (540, 190), (690, 110), (840, 100)]; t = np.linspace(0, 1, 60); X = np.stack([np.interp(t, np.linspace(0, 1, 8), [q[i] for q in Q]) for i in (0, 1)], 1); c.drawPath(weg(X), P("#58d8ff", 255, 20))
    c.drawPath(weg([(640, 380), (820, 380), (730, 230)], True), P("#ffd23a")); anton(c, "!", 730, 370, 110, "#17121a"); anton(c, "KURVE 80", 700, 500, 100, "#ff5a3a", breit=330); c.drawCircle(330, 600, 26, P("#ff5a2a")); anton(c, "200 KM/H", 220, 520, 70, "#ffffff", breit=260); sichern(s, "strecke")


def schild_80():
    w = 700; s, c = blatt(w, w, "#ffd23a"); c.drawRect(skia.Rect.MakeXYWH(0, 0, w, w), P("#17121a", 255, 60)); anton(c, "80", w / 2, 560, 560, "#17121a", breit=520); sichern(s, "schild_80")


def gleis():
    """Schotter mit Schwellen, Fahrtrichtung = v, nahtlos"""
    w, h = 1024, 2048; s, c = blatt(w, h, "#4a4a72"); r = np.random.default_rng(8)
    for _ in range(2600): x, y, q = r.uniform(0, w), r.uniform(0, h), r.uniform(6, 17); f = ("#6a6a96", "#3a3a5e", "#7f80aa", "#54547e")[r.integers(0, 4)]; [c.drawOval(skia.Rect.MakeXYWH(x - q, y + dy - q * 1.6, 2 * q, 3.2 * q), P(f)) for dy in (-h, 0, h) if -40 < y + dy < h + 40]
    for i in range(8): y = i * h / 8; c.drawRect(skia.Rect.MakeXYWH(120, y + 40, w - 240, 116), P("#2c2844")); c.drawRect(skia.Rect.MakeXYWH(120, y + 40, w - 240, 20), P("#8a86b8")); c.drawRect(skia.Rect.MakeXYWH(120, y + 40, w - 240, 116), P("#14121f", 255, 8))
    sichern(s, "gleis")


def feld():
    """Schneefeld mit Wischspuren in Fahrtrichtung (v), nahtlos"""
    w, h = 1024, 2048; s, c = blatt(w, h, "#7f8ae0"); r = np.random.default_rng(18)
    for i in range(240):
        x, y, l, d = r.uniform(0, w), r.uniform(0, h), r.uniform(200, 800), r.uniform(5, 20); f = ("#a8b2f6", "#5a64be", "#c8d0ff", "#6a74d0")[i % 4]
        for dy in (-h, 0, h):
            for dx in (-w, 0, w):
                if -30 < x + dx < w + 30 and -900 < y + dy < h: strich(c, [(x + dx, y + dy), (x + dx, y + dy + l)], d, f, 200)
    sichern(s, "feld")


def riffel():
    w = 512; s, c = blatt(w, w, "#7a7f92"); n = 8; q = w / n
    for i in range(n):
        for j in range(n): x, y = (i + .5) * q, (j + .5) * q; a = .78 if (i + j) % 2 else -.78; l = q * .34; c.drawLine(x - l * math.cos(a), y - l * math.sin(a) + 4, x + l * math.cos(a), y + l * math.sin(a) + 4, P("#3a3c4e", 255, 15)); c.drawLine(x - l * math.cos(a), y - l * math.sin(a), x + l * math.cos(a), y + l * math.sin(a), P("#c8ccdc", 255, 11))
    flecken(c, w, w, "#1a1a2a", 12, 20, 80, 60, 5); sichern(s, "riffel")


def himmel_weit():
    """Himmel und Berge hinter dem Zug, von außen gesehen; 182 m x 150 m, Horizont bei 24 % von unten"""
    w, h = 4096, 3376; s, c = blatt(w, h, "#101a4a"); verlauf(c, w, h, ("#04061e", "#0a0f3a", "#1c2478", "#5a54c0", "#8a7ad8"), (0., .30, .54, .70, .78)); r = np.random.default_rng(12); mx, my = 2750, 1560
    for _ in range(900): c.drawCircle(r.uniform(0, w), r.uniform(0, h * .68), r.uniform(1., 4.2), P("#ffffff", int(r.uniform(90, 250))))
    c.drawCircle(mx, my, 400, P("#fff0c0", 60, 0, 110)); c.drawCircle(mx, my, 190, P("#fff4d0")); [c.drawCircle(mx + a, my + b, q, P("#e2cf9a")) for a, b, q in ((-60, -40, 36), (50, 60, 46), (80, -70, 22), (-30, 90, 18))]
    for i in range(20): x, y = r.uniform(-200, w), r.uniform(h * .20, h * .66); [c.drawOval(skia.Rect.MakeXYWH(x + q * 130, y - 26 * math.sin(q), 380, 64), P("#7a70d8" if y > h * .45 else "#3a3f9a", 95)) for q in range(5)]
    H = 2048; o = h * .76 - H * .74
    for d, f, a, z in ((.66, "#2c2f86", 120, 7), (.71, "#454cb0", 80, 11), (.76, "#6f7ad8", 50, 17)):
        X = np.arange(0, w + 32, 32); Y = o + H * d - a * np.abs(np.sin(X * z / w * math.pi + d * 20)) - a * .4 * np.abs(np.sin(X * z * 2.7 / w * math.pi + d * 9)); c.drawPath(weg([(0, h)] + list(zip(X, Y)) + [(w, h)], True), P(f))
        for i in range(0, len(X) - 1, 3): strich(c, [(X[i], Y[i]), (X[i] - 40, Y[i] + a * .6)], 9, "#cfd8ff", 90)
        for _ in range(60): x = r.uniform(0, w); y = np.interp(x, X, Y) + r.uniform(20, 60); tanne(c, x, y, r.uniform(26, 60) * (1 + (d - .66) * 9), "#12164a")
    sichern(s, "himmel_weit")


def gleis_schnell():
    """Schotter und Schwellen bei Tempo 200: lange Wischer in Fahrtrichtung (v), nahtlos"""
    w, h = 1024, 2048; s, c = blatt(w, h, "#454670"); r = np.random.default_rng(28)
    for i in range(420):
        x, y, l, d = r.uniform(0, w), r.uniform(0, h), r.uniform(240, 900), r.uniform(5, 17); f = ("#6a6a98", "#33335a", "#8586b4", "#55557e", "#2a2848")[i % 5]
        for dy in (-h, 0, h): strich(c, [(x, y + dy), (x, y + dy + l)], d, f, 210)
    for i in range(5): y = r.uniform(0, h); [c.drawRect(skia.Rect.MakeXYWH(120, y + dy, w - 240, 46), P("#241f3c", 150, 0, 9)) for dy in (-h, 0, h)]
    sichern(s, "gleis_schnell")


def scheibe():
    """dunkle Frontscheibe: Wer genau hinsieht, erkennt darin ein weißes Hemd"""
    w, h = 1400, 700; s, c = blatt(w, h, "#0a1026"); verlauf(c, w, h, ("#26346e", "#0a1026", "#070a1a")); x, y = 880, 420
    c.drawPath(weg([(x - 190, h), (x - 170, y + 120), (x - 80, y + 70), (x + 80, y + 70), (x + 170, y + 120), (x + 190, h)], True), P("#141b3e")); c.drawPath(weg([(x - 22, y + 80), (x + 22, y + 80), (x + 30, h), (x - 30, h)], True), P("#141c3c")); c.drawOval(skia.Rect.MakeXYWH(x - 70, y - 110, 140, 185), P("#0f1532")); c.drawPath(weg([(x - 66, y + 30), (x, y + 10), (x + 66, y + 30), (x + 40, y + 50), (x - 40, y + 50)], True), P("#15152e"))
    c.drawPath(weg([(120, 0), (430, 0), (150, h), (-160, h)], True), P("#8fa4f0", 60)); c.drawPath(weg([(520, 0), (590, 0), (310, h), (240, h)], True), P("#8fa4f0", 46)); sichern(s, "scheibe")


def pfeil():
    """Kurvenpfeil, rot auf weiß"""
    w = 700; s, c = blatt(w, w, "#f4f0e4"); c.drawRect(skia.Rect.MakeXYWH(0, 0, w, w), P("#d41c1c", 255, 60))
    for x in (120, 330): c.drawPath(weg([(x, 130), (x + 120, 130), (x + 270, 350), (x + 120, 570), (x, 570), (x + 150, 350)], True), P("#d41c1c"))
    sichern(s, "pfeil")


def fenster():
    """Fensterband des Zuges von außen, 20 m: warmes Licht, Reisende; 8192 x 460"""
    w, h = 8192, 460; s, c = blatt(w, h, "#10303a"); r = np.random.default_rng(21); I = "#1a1018"; n = 10; q = w / n; M_ = ("#c8362e", "#2f8f8a", "#e0a030", "#5a4aa0", "#3a6ab8", "#d86a9a", "#4a8a3a", "#e07030")
    for i in range(n):
        x0 = i * q + 60; b, hh = q - 120, h - 70; R_ = skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(x0, 35, b, hh), 60, 60); c.save(); c.clipRRect(R_, True); c.drawPaint(skia.Paint(Shader=skia.GradientShader.MakeLinear([skia.Point(0, 35), skia.Point(0, h)], [F("#ffe9a8"), F("#ffb850"), F("#c86a34")], [0., .55, 1.])))
        c.drawRect(skia.Rect.MakeXYWH(x0, 92, b, 14), P("#8a4a2a"))                          # Ablage mit Koffern
        for k in range(3): kx = x0 + 40 + k * b / 3 + r.uniform(-10, 20); kb, kh = r.uniform(90, 150), r.uniform(34, 52); c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(kx, 92 - kh, kb, kh), 12, 12), P(M_[r.integers(0, 8)])); c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(kx, 92 - kh, kb, kh), 12, 12), P(I, 255, 6))
        for k in range(2): sx = x0 + 90 + k * 360; c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(sx, 190, 120, 300), 40, 40), P("#2f6f9a")); c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(sx, 190, 120, 300), 40, 40), P(I, 255, 7)); c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(sx + 14, 200, 92, 46), 12, 12), P("#f0ece0"))
        for k in range(2):
            if (i * 2 + k) % 5 == 3: continue
            X = x0 + 262 + k * 300 + r.uniform(-24, 24); Y = 236 + r.uniform(-14, 20); m = M_[(3 * i + 5 * k) % 8]; ha = ("#5a3420", "#1b1722", "#d8a440", "#e6e4ee", "#8a3a1a")[r.integers(0, 5)]; hu = ("#efb78e", "#c98a62", "#f0c2a2", "#a86a48")[r.integers(0, 4)]
            K = skia.Path(); K.addRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(X - 88, Y + 70, 176, 260), 70, 70)); c.drawPath(K, P(m)); c.drawPath(K, P(I, 255, 8)); c.drawRect(skia.Rect.MakeXYWH(X - 20, Y + 40, 40, 44), P(hu)); K = skia.Path(); K.addOval(skia.Rect.MakeXYWH(X - 50, Y - 60, 100, 122)); c.drawPath(K, P(hu)); c.drawPath(K, P(I, 255, 7)); d = -1 if (i + k) % 2 else 1
            c.drawPath(weg([(X - 54, Y - 4), (X - 56, Y - 46), (X - 20, Y - 78), (X + 26, Y - 76), (X + 56, Y - 42), (X + 54, Y - 4), (X + 34, Y - 30), (X - 30, Y - 34)], True), P(ha))
            for e in (-1, 1): c.drawCircle(X + d * 14 + e * 17, Y + 4, 6.5, P(I))
            strich(c, [(X + d * 14 - 12, Y + 32), (X + d * 14 + 12, Y + 32)], 6, I)
            if (i + k) % 3 == 0: c.save(); c.rotate(-12 * d, X, Y + 130); c.drawRect(skia.Rect.MakeXYWH(X - 74, Y + 92, 148, 96), P("#f6f0e0")); c.drawRect(skia.Rect.MakeXYWH(X - 74, Y + 92, 148, 96), P(I, 255, 6)); [strich(c, [(X - 56, Y + 112 + 18 * z), (X + 56, Y + 112 + 18 * z)], 5, "#8a8078") for z in range(4)]; c.restore()
        c.drawPath(weg([(x0 + 110, 0), (x0 + 210, 0), (x0 + 60, h), (x0 - 40, h)], True), P("#ffffff", 46)); c.restore(); c.drawRRect(R_, P("#0a141c", 255, 16))
    sichern(s, "fenster")


def alle():
    gleis_schnell(); pfeil(); fenster(); teppich(); landschaft(); nahe(); wischer(); tunnelwand(); gegenzug(); schild_fahrer(); schild_not(); karte(); gesucht(); lokfuehrer(); name_huber(); tacho(); strecke(); schild_80(); gleis(); feld(); riffel(); himmel_weit(); scheibe(); stein()
    for i in range(1, 9): punktschrift(f"led_{i}", f"WAGEN {i}")
    punktschrift("led_kurve", "KURVE 80", 720, f="#ff4a3a"); punktschrift("led_200", "200 KM/H", 760)


if __name__ == "__main__":
    import sys
    [globals()[n]() for n in sys.argv[1:]] if sys.argv[1:] else alle()
