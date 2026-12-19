"""Titelbild SO HIGH · Weihnachts-Special „Heiligabend-Bingo“ (1080×1920): du grinst mit roten Augen und hältst den
Bingo-Stift hoch (Bild aus build/frames mit derselben Farbstimmung wie im Schnitt, ohne Untertitel), darunter die
Bingo-Karte mit den ersten vier Stempeln (die Mitte bleibt verdeckt, verrät die Pointe nicht) und die Schlagzeile.
  python3 make_cover.py <bildnummer> [ausgabe.png]   ->  out/titelbild.png
Schrift im sicheren Bereich (y 288–1248) bzw. in der Mitte (3:4), die TikTok im Raster zeigt.
"""
import os
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageFont

import assemble as A

HERE = os.path.dirname(os.path.abspath(__file__))
FONT = os.path.join(HERE, "assets", "fonts", "Nunito-Black.ttf")
W, H = 1080, 1920
GELB = (255, 210, 31)
DUNKEL = (14, 10, 20)


def font(sz):
    return ImageFont.truetype(FONT, sz)


def zeile(img, y, text, size, fill, stroke=14, winkel=0.0, maxb=960):
    d0 = ImageDraw.Draw(Image.new("RGBA", (10, 10)))
    while True:                                  # so lange verkleinern, bis die Zeile in den Rand passt
        f = font(size)
        bb = d0.textbbox((0, 0), text, font=f, stroke_width=stroke)
        if bb[2] - bb[0] <= maxb or size < 50:
            break
        size -= 2
    t = Image.new("RGBA", (bb[2] - bb[0] + 40, bb[3] - bb[1] + 40), (0, 0, 0, 0))
    ImageDraw.Draw(t).text((20 - bb[0], 20 - bb[1]), text, font=f, fill=fill, stroke_width=stroke, stroke_fill=DUNKEL)
    if winkel:
        t = t.rotate(winkel, resample=Image.BICUBIC, expand=True)
    sh = Image.new("RGBA", t.size, (0, 0, 0, 0))
    sh.putalpha(t.getchannel("A").filter(ImageFilter.GaussianBlur(9)).point(lambda v: int(v * 0.6)))
    img.alpha_composite(sh, ((W - t.width) // 2, y + 8))
    img.alpha_composite(t, ((W - t.width) // 2, y))
    return y + t.height


def bild(f_nr):
    """Bild wie im Schnitt (Farbe, Leuchten, Glitzer), ohne Schrift."""
    t = (f_nr - 1) / A.FPS
    shot = A.set_at(t)
    src = Image.open(A.frame_path(os.path.join(HERE, "build", "frames"), f_nr)).convert("RGB")
    a = A.grade(np.asarray(src.resize((W, H), Image.LANCZOS), dtype=np.float32), shot)
    if shot["set"] == "zimmer":
        a = A.bloom(a, 185, 0.7)
    elif shot["set"] == "kiosk":
        a = A.bloom(a, 205, 0.45)
    elif shot["set"] in ("eltern", "nachbarn", "heiligabend"):
        a = A.bloom(a, 215, 0.35)
    elif shot["set"] in ("markt", "schlange"):
        a = A.bloom(a, 215, 0.4)
    elif shot["set"] == "casting" and shot["id"] >= "05":
        a = A.bloom(a, 228, 0.35)
    a = A.blaulicht(a, t, shot)
    img = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).convert("RGBA")
    if "glitzer" in (shot.get("fx") or []):
        A.glitzer(img, t, shot)
    return img.convert("RGB")


def main():
    roh = bild(int(sys.argv[1]))
    hoch = int(os.environ.get("HOCH", "170"))         # Bild etwas nach oben schieben: Platz für Karte und Schrift
    img = Image.new("RGB", (W, H), (10, 9, 14))
    img.paste(roh.crop((0, hoch, W, H)), (0, 0))
    if hoch > 0:
        img.paste(roh.crop((0, H - hoch, W, H)).transpose(Image.FLIP_TOP_BOTTOM), (0, H - hoch))
    img = ImageEnhance.Contrast(img).enhance(1.08)
    img = ImageEnhance.Color(img).enhance(1.1)
    shade = Image.new("L", (W, H), 0)                 # unten abdunkeln (Karte und Schrift liegen über dem Tisch)
    sd = ImageDraw.Draw(shade)
    ty = int(os.environ.get("TEXT_Y", "850"))
    for y in range(ty - 60, H):
        sd.line((0, y, W, y), fill=int(190 * min(1.0, (y - ty + 60) / 420) ** 1.2))
    img = Image.composite(Image.new("RGB", (W, H), (0, 0, 0)), img, shade).convert("RGBA")
    d = ImageDraw.Draw(img)
    t = "SO HIGH · WEIHNACHTS-SPECIAL"
    f = font(54)
    tw = d.textlength(t, font=f)
    d.rounded_rectangle(((W - tw) / 2 - 34, 300, (W + tw) / 2 + 34, 384), radius=42, fill=(255, 255, 255),
                        outline=DUNKEL, width=6)
    d.text(((W - tw) / 2, 312), t, font=f, fill=DUNKEL)
    k = A.karte_bild(float(os.environ.get("KARTE_T", "31.0")))     # vier Stempel, Mitte noch „???“
    breite = int(os.environ.get("KARTE_B", "400"))
    sc = breite / A.KW
    kv = k.resize((int(k.width * sc), int(k.height * sc)), Image.LANCZOS).rotate(-4, resample=Image.BICUBIC,
                                                                              expand=True)
    img.alpha_composite(kv, ((W - kv.width) // 2 + int(os.environ.get("KARTE_DX", "200")), ty - int(A.KM * sc)))
    y = ty + int(A.KH * sc) + 10
    y = zeile(img, y, "HEILIGABEND-", 112, GELB, 14, winkel=-3.0, maxb=940) - 34
    zeile(img, y, "BINGO!", 150, GELB, 15, winkel=-3.0, maxb=900)
    ziel = sys.argv[2] if len(sys.argv) > 2 else os.path.join(HERE, "out", "titelbild.png")
    os.makedirs(os.path.dirname(os.path.abspath(ziel)), exist_ok=True)
    img.convert("RGB").save(ziel)
    print(ziel)


if __name__ == "__main__":
    main()
