"""Titelbild (1080x1920) aus einem Standbild in voller Auflösung + Schlagzeile.

  python3 make_cover.py <standbild> [<bilderordner> <bildnummer>]  ->  out/titelbild.png

Mit Bilderordner und Bildnummer kommt der Lichtschein (glanz_*.json) wie im Video auf das Standbild.
Teil 2: Bild 302 aus 00e_zeitlupe (die Vision: der Zug direkt hinter dem Auto), der Zug rot umkreist wie der Gurt in Teil 1.
Teil 3: Standbild aus 00c_baum beim Aufschlag (der Draht schlägt neben Emils Händen auf den Baum), Aufschlag rot umkreist.
Teil 4 (FINALE): Bild 66 aus 00b_boden (Vision nach dem Aufschlag: Funken kriechen über den Asphalt), Funken rot
umkreist: ZOOM=1.15 OBEN=60 KREIS="190,830,790,1290".
"""
import os
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageEnhance, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
FONT = os.path.join(HERE, "assets", "fonts", "Nunito-Black.ttf")
W, H = 1080, 1920


sys.path.insert(0, HERE)
from story import PART  # noqa: E402
import glanz as GL  # noqa: E402

SCHLAGZEILE = [("EMIL HAT ÜBERLEBT…", False), ("JETZT BIN ICH DRAN.", True)]
ZOOM, OBEN = float(os.environ.get("ZOOM", "1.3")), int(os.environ.get("OBEN", "20"))   # Ausschnitt (Teil 2: 1,3 / 20)
KREIS = tuple(int(v) for v in os.environ.get("KREIS", "205,795,800,1190").split(","))   # rote Markierung (Ellipse)


def font(sz):
    return ImageFont.truetype(FONT, sz)


def centered(d, y, text, f, fill, stroke=12):
    w = d.textlength(text, font=f)
    d.text(((W - w) / 2, y), text, font=f, fill=fill, stroke_width=stroke, stroke_fill=(8, 8, 10))


def main():
    src = Image.open(sys.argv[1]).convert("RGB").resize((W, H))
    if len(sys.argv) > 3:                                   # Lichtschein wie im Schnitt
        items = GL.laden(sys.argv[2]).get(int(sys.argv[3]), [])
        src = Image.fromarray(GL.anwenden(np.asarray(src).astype(np.float32), items).astype(np.uint8))
    cw, ch = int(W / ZOOM), int(H / ZOOM)
    x0, y0 = max(0, (W - cw) // 2 - 10 - int(os.environ.get("LINKS", "0"))), max(0, min(H - ch, OBEN))
    img = src.crop((x0, y0, x0 + cw, y0 + ch)).resize((W, H), Image.LANCZOS)
    img = ImageEnhance.Contrast(img).enhance(1.08)
    img = ImageEnhance.Color(img).enhance(1.1)
    # oben abdunkeln für die Schrift
    shade = Image.new("L", (W, H), 0)
    sd = ImageDraw.Draw(shade)
    for y in range(0, 1000):
        sd.line((0, y, W, y), fill=int(185 * max(0, 1 - y / 1000) ** 1.3))
    img = Image.composite(Image.new("RGB", (W, H), (0, 0, 0)), img, shade)
    d = ImageDraw.Draw(img)
    # rote Markierung mit dunklem Rand, damit sie auch auf dem roten Zug lesbar bleibt
    d.ellipse(KREIS, outline=(8, 8, 10), width=22)
    d.ellipse(KREIS, outline=(255, 59, 48), width=13)
    # Pille oben
    t = "POV: VORAHNUNG"
    f = font(60)
    w = d.textlength(t, font=f)
    d.rounded_rectangle(((W - w) / 2 - 40, 250, (W + w) / 2 + 40, 342), 46, fill=(255, 204, 0))
    d.text(((W - w) / 2, 258), t, font=f, fill=(15, 15, 15))
    for k, (zeile, rot) in enumerate(SCHLAGZEILE):
        sz = 146
        while d.textlength(zeile, font=font(sz)) > 990:   # zu breite Zeilen verkleinern
            sz -= 4
        centered(d, 380 + 150 * k + (146 - sz) // 2, zeile, font(sz), (255, 59, 48) if rot else (255, 255, 255))
    # Teil
    f2 = font(46)
    yp = 380 + 150 * len(SCHLAGZEILE) + 20                  # direkt unter der Schlagzeile
    bw = d.textlength(PART, font=f2) / 2 + 40                 # Pille wächst mit dem Text („TEIL 4 · FINALE“)
    d.rounded_rectangle((W / 2 - bw, yp, W / 2 + bw, yp + 76), 22, fill=(214, 40, 40))
    d.text((W / 2 - d.textlength(PART, font=f2) / 2, yp + 6), PART, font=f2, fill=(255, 255, 255))
    os.makedirs(os.path.join(HERE, "out"), exist_ok=True)
    img.save(os.path.join(HERE, "out", "titelbild.png"))
    img.resize((540, 960)).save(os.path.join(HERE, "build", "titelbild_klein.png"))
    print("Titelbild fertig")


if __name__ == "__main__":
    main()
