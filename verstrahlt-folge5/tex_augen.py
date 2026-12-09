"""Rote Augen (72 Stunden wach): Augapfel-Textur rosa mit roten Äderchen und rotem Rand unten.

  python3 tex_augen.py   ->  assets/augen_rot.png

Die Textur wird von vorn auf den Augapfel projiziert (figur._uv_vorn: u = x/Breite + 0,5, v = z/Höhe + 0,5).
Sichtbar ist nur das untere Drittel (das Oberlid reicht bis v ≈ 0,37) unter und neben der halb verdeckten Pupille
(Mitte v ≈ 0,45, Halbachsen ≈ 0,26). Dort laufen die Äderchen vom Rand zur Pupille, wie im Vorbild.
"""
import math
import os
import random

from PIL import Image, ImageDraw, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
N = 1024
GRUND = (244, 178, 170)        # rosa Augenweiß
RAND = (222, 96, 92)         # röter zum Rand hin
ADER = (192, 24, 34)
RANDLINIE = (214, 64, 64)


def main():
    rnd = random.Random(72)
    img = Image.new("RGB", (N, N), GRUND)
    px = img.load()
    # zum Rand hin röter (r = Abstand von der Mitte in UV, 0,5 = Silhouette)
    for y in range(N):
        for x in range(N):
            u, v = x / N - 0.5, (1 - y / N) - 0.5
            r = math.hypot(u, v)
            k = min(1.0, max(0.0, (r - 0.30) / 0.2)) ** 1.6
            px[x, y] = tuple(int(GRUND[i] + (RAND[i] - GRUND[i]) * k) for i in range(3))
    d = ImageDraw.Draw(img)
    # Äderchen: vom Rand (r 0,5) nach innen bis kurz vor die Pupille, vor allem unten und seitlich
    pv = 0.452                                   # Pupillenmitte (v)
    winkel = [200 + 140 * k / 13 + rnd.uniform(-5, 5) for k in range(14)]       # 200°..340° = untere Hälfte
    winkel += [rnd.uniform(160, 195) for _ in range(2)] + [rnd.uniform(345, 380) for _ in range(2)]
    for w in winkel:
        a = math.radians(w)
        ca, sa = math.cos(a), math.sin(a)
        s0 = (0.5 + 0.5 * ca, 0.5 + 0.5 * sa)                       # Start am Rand (Silhouette)
        rp = 0.28 + rnd.uniform(0.0, 0.05)
        s1 = (0.5 + rp * ca, pv + rp * sa)                           # Ende kurz vor der Pupille
        wob, ph = rnd.uniform(0.012, 0.03), rnd.uniform(0, 6.28)
        pts = []
        for i in range(25):
            t = i / 24
            q = math.sin(t * 9.0 + ph) * wob * math.sin(math.pi * t)  # leichtes Schlängeln quer zur Richtung
            u = s0[0] + (s1[0] - s0[0]) * t - sa * q
            v = s0[1] + (s1[1] - s0[1]) * t + ca * q
            pts.append((u * N, (1 - v) * N))
        for i in range(len(pts) - 1):
            breite = max(5, int(15 * (1 - i / len(pts)) + 5))
            d.line([pts[i], pts[i + 1]], fill=ADER, width=breite)
        if rnd.random() < 0.6 and len(pts) > 6:  # Abzweigung
            i0 = rnd.randint(2, len(pts) // 2)
            x0, y0 = pts[i0]
            b = a + rnd.choice((-1, 1)) * rnd.uniform(0.25, 0.45)
            x1, y1 = x0 - math.cos(b) * N * 0.07, y0 + math.sin(b) * N * 0.07
            d.line([(x0, y0), (x1, y1)], fill=ADER, width=6)
    img = img.filter(ImageFilter.GaussianBlur(1.2))
    # roter Rand unten (innerer Lidrand), wie im Vorbild
    d = ImageDraw.Draw(img)        # PIL-Winkel laufen im Uhrzeigersinn (y nach unten): 200°..340° -> 20°..160°
    d.arc((0.012 * N, 0.012 * N, 0.988 * N, 0.988 * N), start=18, end=162, fill=RANDLINIE, width=int(0.034 * N))
    out = os.path.join(HERE, "assets", "augen_rot.png")
    img.save(out)
    print(out)


if __name__ == "__main__":
    main()
