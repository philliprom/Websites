"""Bildschirm fürs Handy des Kassierers in 11a: ein Bild aus dem Tanz (07b) hochkant zugeschnitten, unten eine dunkle
Leiste mit Herz und Fortschrittsbalken (keine Zahl: der Zähler rast erst in 11b auf 100.000).

  python3 handy_bild.py <bildnummer> [x0 y0 x1 y1]   ->  assets/handy_tanz.png (330×690)

Ausschnitt relativ (0–1) im 1080×1920-Bild, Standard 0.1 0.18 0.9 0.82.
"""
import os
import sys

from PIL import Image, ImageDraw

import assemble as A

HERE = os.path.dirname(os.path.abspath(__file__))
SW, SH = 330, 690
LEISTE = 110


def main():
    nr = int(sys.argv[1])
    x0, y0, x1, y1 = (float(v) for v in sys.argv[2:6]) if len(sys.argv) >= 6 else (0.1, 0.18, 0.9, 0.82)
    src = Image.open(A.frame_path(os.path.join(HERE, "build", "frames"), nr)).convert("RGB")
    w, h = src.size
    box = (int(x0 * w), int(y0 * h), int(x1 * w), int(y1 * h))
    bild = src.crop(box)
    ziel_h = SH - LEISTE
    s = max(SW / bild.width, ziel_h / bild.height)
    bild = bild.resize((max(SW, round(bild.width * s)), max(ziel_h, round(bild.height * s))), Image.LANCZOS)
    ox, oy = (bild.width - SW) // 2, (bild.height - ziel_h) // 2
    out = Image.new("RGB", (SW, SH), (24, 22, 30))
    out.paste(bild.crop((ox, oy, ox + SW, oy + ziel_h)), (0, 0))
    d = ImageDraw.Draw(out)
    # Fortschrittsbalken und Herz
    y = SH - LEISTE + 22
    d.rounded_rectangle((18, y, SW - 18, y + 8), radius=4, fill=(90, 88, 100))
    d.rounded_rectangle((18, y, int(18 + (SW - 36) * 0.62), y + 8), radius=4, fill=(255, 255, 255))
    cx, cy, r = SW // 2, SH - 42, 17
    d.ellipse((cx - r - 9, cy - r, cx - 9 + r, cy + r - 6), fill=(255, 45, 85))
    d.ellipse((cx + 9 - r, cy - r, cx + 9 + r, cy + r - 6), fill=(255, 45, 85))
    d.polygon(((cx - r - 8, cy - 2), (cx + r + 8, cy - 2), (cx, cy + r + 10)), fill=(255, 45, 85))
    p = os.path.join(HERE, "assets", "handy_tanz.png")
    out.save(p)
    print(p, box)


if __name__ == "__main__":
    main()
