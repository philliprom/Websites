"""Texturen für SO HIGH · Staffel 2, Folge 1 „Der Tierarzt“ (PIL):

  praxis_schild.png     Praxisschild draußen: „Dr. Krause“, darunter „TIERARZT“ mit Pfote (TIER liegt anfangs unter Schnee)
  poster_zecken.png     Poster im Behandlungszimmer: ZECKEN! (Zecke als Comic)
  poster_floehe.png     … FLÖHE! (Floh)
  poster_wuermer.png    … WÜRMER! (Wurm)
  poster_impfen.png     Wartezimmer: „Schon geimpft?“ mit Hund und Katze (fairer Hinweis)
  poster_halsband.png   Wartezimmer: Werbung Zeckenhalsband „hält 6 Monate“ (wird am Schluss eingelöst)
  schild_anmeldung.png  Schild über der Theke: ANMELDUNG
  schild_anleinen.png   „Bitte Hunde anleinen!“ mit Hundekopf
  glas_leckerli.png     Etikett am Leckerli-Glas: LECKERLI · RIND
  tuer_behandlung.png   Türschild „Behandlung“

  python3 tex_s2f1.py
"""
import math
import os

from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
A = os.path.join(HERE, "assets")
F = os.path.join(A, "fonts")
PETROL = (22, 112, 118)
DUNKEL = (34, 38, 46)
ROT = (214, 52, 60)
CREME = (250, 247, 238)


def font(name, size):
    return ImageFont.truetype(os.path.join(F, name), size)


def mitte(d, y, text, name, size, W, fill, rand=20, x0=0, y1=None):
    """Text waagrecht mittig; mit y1 auch senkrecht mittig zwischen y und y1 (nach der echten Schriftbox)."""
    while size > 8:
        f = font(name, size)
        bb = d.textbbox((0, 0), text, font=f)
        if bb[2] - bb[0] <= W - 2 * rand and (y1 is None or bb[3] - bb[1] <= (y1 - y) * 0.8):
            break
        size -= 2
    bb = d.textbbox((0, 0), text, font=f)
    ty = y if y1 is None else (y + y1) / 2 - (bb[1] + bb[3]) / 2
    d.text((x0 + (W - (bb[2] - bb[0])) / 2 - bb[0], ty), text, font=f, fill=fill)
    return f


def pfote(d, cx, cy, r, fill):
    """Pfotenabdruck: großer Ballen und vier Zehen."""
    d.ellipse((cx - r, cy - r * 0.75, cx + r, cy + r * 0.85), fill=fill)
    for k, (dx, dy) in enumerate(((-1.25, -1.05), (-0.45, -1.6), (0.45, -1.6), (1.25, -1.05))):
        rr = r * 0.42
        x, y = cx + dx * r, cy + dy * r
        d.ellipse((x - rr, y - rr * 1.2, x + rr, y + rr * 1.2), fill=fill)


def praxis_schild():
    W, H = 1400, 620
    im = Image.new("RGB", (W, H), CREME)
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((10, 10, W - 11, H - 11), radius=40, outline=PETROL, width=22)
    mitte(d, 40, "Dr. Krause", "Nunito-Black.ttf", 230, W, DUNKEL, rand=80, y1=310)
    d.line((140, 318, W - 140, 318), fill=PETROL, width=10)
    # „TIERARZT“: links TIER (anfangs unter Schnee), rechts ARZT; Pfote ganz links
    f2 = font("Oswald-Bold.woff", 190)
    txt = "TIERARZT"
    bb = d.textbbox((0, 0), txt, font=f2)
    tw = bb[2] - bb[0]
    x0 = (W - tw) / 2 + 60 - bb[0]
    yt = (340 + H - 40) / 2 - (bb[1] + bb[3]) / 2
    d.text((x0, yt), txt, font=f2, fill=PETROL)
    pfote(d, x0 - 110, (340 + H - 40) / 2 + 22, 44, PETROL)
    im.save(os.path.join(A, "praxis_schild.png"))
    # Lage der Buchstaben für den Schnee (Anteil der Breite): TIER endet hier
    tier = d.textlength("TIER", font=f2)
    print("praxis_schild: TIER von", round((x0 - 170) / W, 3), "bis", round((x0 + tier) / W, 3))


def _poster(name, titel, farbe, zeichnen, unter=None):
    W, H = 600, 840
    im = Image.new("RGB", (W, H), (252, 250, 244))
    d = ImageDraw.Draw(im)
    d.rectangle((0, 0, W, 190), fill=farbe)
    mitte(d, 0, titel, "Oswald-Bold.woff", 150, W, (255, 255, 255), rand=30, y1=190)
    zeichnen(d, W, H)
    if unter:
        d.rectangle((0, H - 120, W, H), fill=DUNKEL)
        mitte(d, H - 120, unter, "Nunito-Black.ttf", 62, W, (255, 255, 255), rand=30, y1=H)
    d.rectangle((0, 0, W - 1, H - 1), outline=(200, 196, 186), width=6)
    im.save(os.path.join(A, name))


def _zecke(d, W, H):
    cx, cy = W / 2, 470
    braun, dunkel = (110, 58, 36), (60, 30, 20)
    for k in range(4):        # acht Beine
        for sx in (-1, 1):
            a = math.radians(-50 + 33 * k)
            x1, y1 = cx + sx * 120 * math.cos(a), cy - 20 + 120 * math.sin(a)
            x2, y2 = cx + sx * 215 * math.cos(a * 0.8), cy + 40 + 170 * math.sin(a)
            d.line((cx + sx * 60, cy - 10 + 25 * k, x1, y1), fill=dunkel, width=16)
            d.line((x1, y1, x2, y2), fill=dunkel, width=13)
    d.ellipse((cx - 150, cy - 130, cx + 150, cy + 190), fill=braun, outline=dunkel, width=10)
    d.ellipse((cx - 70, cy - 210, cx + 70, cy - 90), fill=dunkel)
    for sx in (-1, 1):        # Comic-Augen, böse
        d.ellipse((cx + sx * 55 - 34, cy - 70, cx + sx * 55 + 34, cy - 2), fill=(255, 255, 255), outline=dunkel, width=5)
        d.ellipse((cx + sx * 55 - 13, cy - 44, cx + sx * 55 + 13, cy - 14), fill=dunkel)
        d.line((cx + sx * 20, cy - 70, cx + sx * 92, cy - 92), fill=dunkel, width=12)
    d.arc((cx - 60, cy + 30, cx + 60, cy + 110), 200, 340, fill=dunkel, width=10)


def _floh(d, W, H):
    cx, cy = W / 2 - 20, 470
    braun, dunkel = (150, 92, 44), (70, 40, 18)
    d.line((cx + 60, cy + 60, cx + 210, cy - 60), fill=dunkel, width=22)      # Sprungbein
    d.line((cx + 210, cy - 60, cx + 230, cy + 220), fill=dunkel, width=18)
    for k in range(2):
        d.line((cx - 40 + 50 * k, cy + 110, cx - 90 + 60 * k, cy + 240), fill=dunkel, width=14)
    d.ellipse((cx - 170, cy - 140, cx + 150, cy + 150), fill=braun, outline=dunkel, width=10)
    d.ellipse((cx - 230, cy - 150, cx - 90, cy - 20), fill=braun, outline=dunkel, width=10)
    d.ellipse((cx - 200, cy - 120, cx - 150, cy - 70), fill=(255, 255, 255), outline=dunkel, width=5)
    d.ellipse((cx - 186, cy - 104, cx - 164, cy - 80), fill=dunkel)
    d.line((cx - 230, cy - 60, cx - 290, cy - 10), fill=dunkel, width=10)
    for k in range(4):        # Sprungstriche
        d.line((cx + 250 + 0 * k, cy - 120 + 60 * k, cx + 290, cy - 140 + 60 * k), fill=ROT, width=8)


def _wurm(d, W, H):
    rosa, dunkel = (236, 134, 150), (150, 60, 80)
    pts = [(80 + k * 22, 520 + 90 * math.sin(k * 0.45)) for k in range(20)]
    for x, y in pts:
        d.ellipse((x - 48, y - 48, x + 48, y + 48), fill=rosa, outline=dunkel, width=6)
    x, y = pts[-1]
    for sx in (-1, 1):
        d.ellipse((x - 20 + sx * 20 - 14, y - 30, x - 20 + sx * 20 + 14, y), fill=(255, 255, 255), outline=dunkel,
                  width=4)
        d.ellipse((x - 20 + sx * 20 - 6, y - 20, x - 20 + sx * 20 + 6, y - 6), fill=dunkel)
    d.arc((x - 40, y - 4, x + 4, y + 30), 10, 170, fill=dunkel, width=6)


def _hund_kopf(d, cx, cy, r, fell=(196, 132, 70), dunkel=(92, 56, 30)):
    for sx in (-1, 1):
        d.ellipse((cx + sx * r * 0.95 - r * 0.32, cy - r * 0.55, cx + sx * r * 0.95 + r * 0.32, cy + r * 0.75),
                  fill=dunkel)
    d.ellipse((cx - r * 0.85, cy - r * 0.8, cx + r * 0.85, cy + r * 0.85), fill=fell)
    d.ellipse((cx - r * 0.45, cy + r * 0.05, cx + r * 0.45, cy + r * 0.7), fill=(236, 204, 160))
    d.ellipse((cx - r * 0.18, cy + r * 0.08, cx + r * 0.18, cy + r * 0.3), fill=(30, 24, 22))
    for sx in (-1, 1):
        d.ellipse((cx + sx * r * 0.35 - r * 0.11, cy - r * 0.3, cx + sx * r * 0.35 + r * 0.11, cy - r * 0.05),
                  fill=(30, 24, 22))


def _katze_kopf(d, cx, cy, r):
    fell, dunkel = (150, 150, 158), (60, 60, 66)
    for sx in (-1, 1):
        d.polygon([(cx + sx * r * 0.85, cy - r * 0.2), (cx + sx * r * 0.75, cy - r * 1.15), (cx + sx * r * 0.2,
                                                                                               cy - r * 0.7)],
                  fill=fell)
    d.ellipse((cx - r * 0.9, cy - r * 0.8, cx + r * 0.9, cy + r * 0.8), fill=fell)
    for sx in (-1, 1):
        d.ellipse((cx + sx * r * 0.38 - r * 0.15, cy - r * 0.3, cx + sx * r * 0.38 + r * 0.15, cy + r * 0.05),
                  fill=(240, 210, 60))
        d.ellipse((cx + sx * r * 0.38 - r * 0.04, cy - r * 0.28, cx + sx * r * 0.38 + r * 0.04, cy + r * 0.03),
                  fill=(20, 20, 20))
        for k in (-1, 1):
            d.line((cx + sx * r * 0.25, cy + r * 0.3 + k * r * 0.08, cx + sx * r * 1.05, cy + r * 0.25 + k * r * 0.18),
                   fill=dunkel, width=4)
    d.polygon([(cx - r * 0.1, cy + r * 0.15), (cx + r * 0.1, cy + r * 0.15), (cx, cy + r * 0.28)], fill=(220, 120, 130))


def _impfen(d, W, H):
    _hund_kopf(d, 190, 470, 140)
    _katze_kopf(d, 420, 500, 120)
    # Spritze mit Herz
    d.rounded_rectangle((120, 640, 470, 680), radius=14, fill=(120, 190, 220), outline=DUNKEL, width=5)
    d.line((470, 660, 540, 660), fill=DUNKEL, width=6)
    d.line((90, 640, 90, 680), fill=DUNKEL, width=10)


def _halsband(d, W, H):
    cx, cy = W / 2, 390
    d.ellipse((cx - 200, cy - 130, cx + 200, cy + 130), outline=ROT, width=44)
    d.rounded_rectangle((cx - 36, cy + 96, cx + 36, cy + 156), radius=12, fill=(230, 190, 60), outline=DUNKEL,
                        width=5)
    mitte(d, 570, "HÄLT", "Oswald-Bold.woff", 90, W, DUNKEL, y1=670)
    mitte(d, 670, "6 MONATE!", "Oswald-Bold.woff", 120, W, ROT, y1=810)


def schilder():
    W, H = 1200, 260
    im = Image.new("RGB", (W, H), PETROL)
    d = ImageDraw.Draw(im)
    mitte(d, 0, "ANMELDUNG", "Oswald-Bold.woff", 190, W, (255, 255, 255), rand=60, y1=H)
    im.save(os.path.join(A, "schild_anmeldung.png"))

    W, H = 700, 460
    im = Image.new("RGB", (W, H), (255, 214, 64))
    d = ImageDraw.Draw(im)
    d.rectangle((0, 0, W - 1, H - 1), outline=DUNKEL, width=14)
    _hund_kopf(d, W / 2, 130, 85)
    mitte(d, 235, "Bitte Hunde", "Nunito-Black.ttf", 84, W, DUNKEL, rand=40, y1=335)
    mitte(d, 335, "anleinen!", "Nunito-Black.ttf", 84, W, DUNKEL, rand=40, y1=435)
    im.save(os.path.join(A, "schild_anleinen.png"))

    W, H = 600, 300
    im = Image.new("RGB", (W, H), (255, 255, 255))
    d = ImageDraw.Draw(im)
    d.rectangle((0, 0, W, 90), fill=ROT)
    mitte(d, 0, "LECKERLI", "Oswald-Bold.woff", 70, W, (255, 255, 255), y1=90)
    # Knochen
    cx, cy = W / 2, 190
    d.rounded_rectangle((cx - 150, cy - 26, cx + 150, cy + 26), radius=20, fill=(214, 160, 96))
    for sx in (-1, 1):
        for sy in (-1, 1):
            d.ellipse((cx + sx * 160 - 36, cy + sy * 28 - 36, cx + sx * 160 + 36, cy + sy * 28 + 36),
                      fill=(214, 160, 96))
    mitte(d, 236, "mit RIND", "Nunito-Black.ttf", 44, W, DUNKEL, y1=296)
    im.save(os.path.join(A, "glas_leckerli.png"))

    W, H = 520, 160
    im = Image.new("RGB", (W, H), (240, 242, 244))
    d = ImageDraw.Draw(im)
    d.rectangle((0, 0, W - 1, H - 1), outline=PETROL, width=10)
    mitte(d, 0, "BEHANDLUNG", "Oswald-Bold.woff", 90, W, PETROL, rand=30, y1=H)
    im.save(os.path.join(A, "tuer_behandlung.png"))


def main():
    praxis_schild()
    _poster("poster_zecken.png", "ZECKEN!", ROT, _zecke, "Jetzt schützen!")
    _poster("poster_floehe.png", "FLÖHE!", (226, 130, 40), _floh, "Juckt's?")
    _poster("poster_wuermer.png", "WÜRMER!", (128, 70, 160), _wurm, "Wurmkur!")
    _poster("poster_impfen.png", "GEIMPFT?", PETROL, _impfen, "Impfpass mitbringen!")
    _poster("poster_halsband.png", "ZECKENHALSBAND", ROT, _halsband)
    schilder()


if __name__ == "__main__":
    main()
