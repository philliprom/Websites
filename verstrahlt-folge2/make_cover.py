"""Titelbild SO HIGH · Folge 1 (1080×1920): Gesicht aus 00a_refrain (volle Auflösung) + Schlagzeile.

  python3 make_cover.py <standbild>   ->  out/titelbild.png

Schrift im sicheren Bereich (y 288–1248); TikTok zeigt im Raster die Mitte (3:4), dort liegen Gesicht und Text.
"""
import os
import sys

from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
FONT = os.path.join(HERE, "assets", "fonts", "Nunito-Black.ttf")
W, H = 1080, 1920
GELB = (255, 210, 31)
DUNKEL = (14, 10, 20)
ZOOM = float(os.environ.get("ZOOM", "1.18"))
OBEN = int(os.environ.get("OBEN", "293"))


def font(sz):
    return ImageFont.truetype(FONT, sz)


def zeile(img, y, text, size, fill, stroke=14, winkel=0.0):
    f = font(size)
    d0 = ImageDraw.Draw(Image.new("RGBA", (10, 10)))
    bb = d0.textbbox((0, 0), text, font=f, stroke_width=stroke)
    t = Image.new("RGBA", (bb[2] - bb[0] + 40, bb[3] - bb[1] + 40), (0, 0, 0, 0))
    ImageDraw.Draw(t).text((20 - bb[0], 20 - bb[1]), text, font=f, fill=fill, stroke_width=stroke, stroke_fill=DUNKEL)
    if winkel:
        t = t.rotate(winkel, resample=Image.BICUBIC, expand=True)
    sh = Image.new("RGBA", t.size, (0, 0, 0, 0))
    sh.putalpha(t.getchannel("A").filter(ImageFilter.GaussianBlur(9)).point(lambda v: int(v * 0.6)))
    img.alpha_composite(sh, ((W - t.width) // 2, y + 8))
    img.alpha_composite(t, ((W - t.width) // 2, y))
    return y + t.height


def main():
    src = Image.open(sys.argv[1]).convert("RGB").resize((W, H), Image.LANCZOS)
    cw, ch = int(W / ZOOM), int(H / ZOOM)
    x0, y0 = (W - cw) // 2, max(0, min(H - ch, OBEN))
    img = src.crop((x0, y0, x0 + cw, y0 + ch)).resize((W, H), Image.LANCZOS)
    img = ImageEnhance.Contrast(img).enhance(1.1)
    img = ImageEnhance.Color(img).enhance(1.12)
    # unten abdunkeln (Text liegt über dem Hoodie)
    shade = Image.new("L", (W, H), 0)
    sd = ImageDraw.Draw(shade)
    for y in range(900, H):
        sd.line((0, y, W, y), fill=int(200 * min(1.0, (y - 900) / 500) ** 1.2))
    img = Image.composite(Image.new("RGB", (W, H), (0, 0, 0)), img, shade).convert("RGBA")
    # Pille oben
    d = ImageDraw.Draw(img)
    t = "SO HIGH · FOLGE 1"
    f = font(54)
    tw = d.textlength(t, font=f)
    d.rounded_rectangle(((W - tw) / 2 - 34, 300, (W + tw) / 2 + 34, 384), radius=42, fill=(255, 255, 255),
                        outline=DUNKEL, width=6)
    d.text(((W - tw) / 2, 312), t, font=f, fill=DUNKEL)
    y = 930
    y = zeile(img, y, "72 STUNDEN WACH.", 78, (255, 255, 255), 10) - 10
    y = zeile(img, y, "DU BIST SO", 104, (255, 255, 255), 12) - 22
    zeile(img, y, "FUCKING HIGH.", 132, GELB, 15, winkel=-3.0)
    os.makedirs(os.path.join(HERE, "out"), exist_ok=True)
    img.convert("RGB").save(os.path.join(HERE, "out", "titelbild.png"))
    print("out/titelbild.png")


if __name__ == "__main__":
    main()
