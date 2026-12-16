"""Titelbild SO HIGH · Staffel 2, Folge 1 (1080×1920): du mit roten Augen im Wartezimmer zwischen Dackel und Oma mit
Katzenbox (Bild aus build/frames mit derselben Farbstimmung wie im Schnitt, ohne Untertitel) + Schlagzeile. Verrät die
Wendung nicht (dass es ein Tierarzt ist, kommt erst am Ende).

  python3 make_cover.py <bildnummer> [ausgabe.png]   ->  out/titelbild.png

Schrift im sicheren Bereich (y 288–1248); TikTok zeigt im Raster die Mitte (3:4), dort liegen Gesicht und Text.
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
    elif shot["set"] in ("eltern", "nachbarn"):
        a = A.bloom(a, 215, 0.35)
    elif shot["set"] in ("markt", "schlange"):
        a = A.bloom(a, 215, 0.4)
    a = A.blaulicht(a, t, shot)
    img = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).convert("RGBA")
    if "glitzer" in (shot.get("fx") or []):
        A.glitzer(img, t, shot)
    return img.convert("RGB")


def main():
    roh = bild(int(sys.argv[1]))
    zoom = float(os.environ.get("ZOOM", "1"))         # Ausschnitt vergrößern, Mitte bei (ZX, ZY) im Bild
    if zoom > 1:
        zx, zy = int(os.environ.get("ZX", W // 2)), int(os.environ.get("ZY", H // 2))
        w, h = W / zoom, H / zoom
        x0, y0 = min(max(zx - w / 2, 0), W - w), min(max(zy - h / 2, 0), H - h)
        roh = roh.crop((int(x0), int(y0), int(x0 + w), int(y0 + h))).resize((W, H), Image.LANCZOS)
    hoch = int(os.environ.get("HOCH", "120"))        # Bild etwas nach oben schieben: Platz für die Schrift
    img = Image.new("RGB", (W, H), (10, 9, 14))
    img.paste(roh.crop((0, hoch, W, H)), (0, 0))
    if hoch > 0:                                      # unten keinen schwarzen Streifen: Hoodie gespiegelt fortsetzen
        img.paste(roh.crop((0, H - hoch, W, H)).transpose(Image.FLIP_TOP_BOTTOM), (0, H - hoch))
    img = ImageEnhance.Contrast(img).enhance(1.08)
    img = ImageEnhance.Color(img).enhance(1.1)
    # unten abdunkeln (Text liegt über dem Hoodie)
    shade = Image.new("L", (W, H), 0)
    sd = ImageDraw.Draw(shade)
    ty = int(os.environ.get("TEXT_Y", "1090"))           # Oberkante der Schlagzeile (unter dem Kinn)
    for y in range(ty - 110, H):
        sd.line((0, y, W, y), fill=int(200 * min(1.0, (y - ty + 110) / 380) ** 1.2))
    img = Image.composite(Image.new("RGB", (W, H), (0, 0, 0)), img, shade).convert("RGBA")
    d = ImageDraw.Draw(img)
    t = "SO HIGH · STAFFEL 2 · FOLGE 2"
    f = font(54)
    tw = d.textlength(t, font=f)
    d.rounded_rectangle(((W - tw) / 2 - 34, 300, (W + tw) / 2 + 34, 384), radius=42, fill=(255, 255, 255),
                        outline=DUNKEL, width=6)
    d.text(((W - tw) / 2, 312), t, font=f, fill=DUNKEL)
    y = ty
    y = zeile(img, y, "TAG 16 OHNE SCHLAF.", 62, (255, 255, 255), 9) - 12
    y = zeile(img, y, "ENDLICH SEIN ERSTER", 84, (255, 255, 255), 12) - 26
    y = zeile(img, y, "ECHTER FOLLOWER.", 84, (255, 255, 255), 12) - 30
    zeile(img, y, "ER MERKT NIX.", 140, GELB, 15, winkel=-3.0, maxb=900)
    ziel = sys.argv[2] if len(sys.argv) > 2 else os.path.join(HERE, "out", "titelbild.png")
    os.makedirs(os.path.dirname(os.path.abspath(ziel)), exist_ok=True)
    img.convert("RGB").save(ziel)
    print(ziel)


if __name__ == "__main__":
    main()
