"""Texturen für SO HIGH · Folge 4 „Heiligabend“ (PIL):

  notizblock.png      seine Rechnung (Tag 9 → 216 h → 216 : 9 = 24 → heute ist der 24.12.)
  adventskalender.png Adventskalender im Kiosk (alle Türchen zu)
  kalender_9.png      der Kalender des Kindes: Türchen 1–8 offen, hinter 9 die Schokolade (Klappe 9 ist ein 3D-Teil)
  kal_tuer9.png       Klappe von Türchen 9
  handy_2712.png      Sperrbildschirm: Sonntag, 27. Dezember, 37 verpasste Anrufe von Mama
  kalender4.png       Wandkalender in seinem Zimmer: steht noch auf NOVEMBER
  bildschirm_rechner.png  Monitor: Taschenrechner „216 : 9 = 24“

  python3 tex_folge4.py
"""
import math
import os
import random

try:
    from PIL import Image, ImageDraw, ImageFont
except ImportError:   # Blender-Python braucht nur die Maße (kal_tuer)
    Image = ImageDraw = ImageFont = None

HERE = os.path.dirname(os.path.abspath(__file__))
A = os.path.join(HERE, "assets")
F = os.path.join(A, "fonts")

KAL_PX = (600, 800)
KAL_KOPF = 150                     # Kopfbereich (Bild, Schrift)
KAL_RAND = 22
KAL_SP, KAL_ZE = 4, 6
# Türchen-Nummern im Raster (Zeile für Zeile), gemischt wie bei echten Kalendern; 9 gut sichtbar in der Mitte
KAL_NUMMERN = [17, 3, 22, 11,
               6, 24, 14, 1,
               20, 9, 5, 15,
               2, 13, 19, 8,
               23, 7, 16, 12,
               10, 18, 4, 21]


def font(name, size):
    return ImageFont.truetype(os.path.join(F, name), size)


def kal_tuer(n):
    """Pixel-Rechteck (u0, v0, u1, v1) von Türchen n im Kalenderbild."""
    i = KAL_NUMMERN.index(n)
    sp, ze = i % KAL_SP, i // KAL_SP
    bw = (KAL_PX[0] - 2 * KAL_RAND) / KAL_SP
    bh = (KAL_PX[1] - KAL_KOPF - KAL_RAND) / KAL_ZE
    u0 = KAL_RAND + sp * bw + 10
    v0 = KAL_KOPF + ze * bh + 10
    return (u0, v0, u0 + bw - 20, v0 + bh - 20)


def _nachthimmel(d, W, H, oben=(16, 28, 66), unten=(52, 74, 128)):
    for y in range(H):
        k = y / H
        d.line((0, y, W, y), fill=tuple(int(a + (b - a) * k) for a, b in zip(oben, unten)))


def _kalender(offen=(), datei="adventskalender.png"):
    W, H = KAL_PX
    im = Image.new("RGB", (W, H))
    d = ImageDraw.Draw(im)
    _nachthimmel(d, W, H)
    rnd = random.Random(7)
    for _ in range(70):   # Schneeflocken
        x, y, r = rnd.uniform(0, W), rnd.uniform(0, H), rnd.uniform(2, 5)
        d.ellipse((x - r, y - r, x + r, y + r), fill=(235, 242, 255))
    # verschneite Häuser unten
    for k, (x0, w, h, c) in enumerate(((0, 170, 170, (196, 70, 60)), (150, 150, 220, (226, 186, 120)),
                                       (290, 180, 150, (120, 150, 200)), (450, 150, 200, (200, 120, 160)))):
        d.rectangle((x0, H - h, x0 + w, H), fill=c)
        d.polygon([(x0 - 14, H - h), (x0 + w / 2, H - h - 70), (x0 + w + 14, H - h)], fill=(240, 244, 252))
    # Kopf: Schrift
    f = font("Nunito-Black.ttf", 74)
    t = "ADVENT"
    w = d.textlength(t, font=f)
    d.text(((W - w) / 2 + 4, 34 + 4), t, font=f, fill=(90, 20, 26))
    d.text(((W - w) / 2, 34), t, font=f, fill=(255, 214, 92))
    fz = font("Nunito-Black.ttf", 50)
    for n in range(1, 25):
        u0, v0, u1, v1 = kal_tuer(n)
        if n in offen:   # offenes Türchen: dunkles Fach (leer, Schokolade gegessen); Klappe steht nicht im Bild
            d.rounded_rectangle((u0, v0, u1, v1), 8, fill=(58, 34, 22), outline=(30, 16, 10), width=4)
            d.rounded_rectangle((u0 + 14, v0 + 12, u1 - 14, v1 - 12), 10, fill=(84, 52, 32))
            continue
        d.rounded_rectangle((u0, v0, u1, v1), 8, fill=(250, 240, 214), outline=(120, 40, 40), width=4)
        t = str(n)
        w = d.textlength(t, font=fz)
        d.text(((u0 + u1 - w) / 2, (v0 + v1) / 2 - 36), t, font=fz, fill=(196, 34, 44))
    im.save(os.path.join(A, datei))


def kal_tuer9():
    u0, v0, u1, v1 = kal_tuer(9)
    W, H = int(u1 - u0), int(v1 - v0)
    im = Image.new("RGB", (W, H), (250, 240, 214))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, W - 1, H - 1), 8, outline=(120, 40, 40), width=4)
    fz = font("Nunito-Black.ttf", 50)
    w = d.textlength("9", font=fz)
    d.text(((W - w) / 2, H / 2 - 36), "9", font=fz, fill=(196, 34, 44))
    im.save(os.path.join(A, "kal_tuer9.png"))


def notizblock():
    """Gelber Notizblock mit seiner Rechnung (Edding-Schrift, schief)."""
    W, H = 600, 800
    im = Image.new("RGB", (W, H), (255, 236, 120))
    d = ImageDraw.Draw(im)
    for y in range(120, H, 62):
        d.line((30, y, W - 30, y), fill=(214, 190, 90), width=3)
    d.rectangle((0, 0, W, 46), fill=(226, 200, 80))
    zeilen = [("TAG 9 OHNE SCHLAF", 70, (30, 30, 40), 60, -2),
              ("9 × 24 h = 216 h", 190, (30, 30, 40), 60, 1),
              ("216 : 9 = 24 !!!", 310, (30, 30, 40), 60, -1),
              ("HEUTE = 24.12.", 450, (206, 30, 40), 74, 2),
              ("HEILIGABEND!!!", 600, (206, 30, 40), 74, -3)]
    kreis = None
    for t, y, c, gr, rot in zeilen:
        f = font("PermanentMarker.woff", gr)
        while d.textlength(t, font=f) > W - 90:   # passt in die Zeile
            gr -= 2
            f = font("PermanentMarker.woff", gr)
        lay = Image.new("RGBA", (W, 160), (0, 0, 0, 0))
        dl = ImageDraw.Draw(lay)
        dl.text((40, 10), t, font=f, fill=c + (255,))
        if t.startswith("HEUTE"):
            x0 = 40 + dl.textlength("HEUTE = ", font=f)
            kreis = (x0 - 22, y - 8, 40 + dl.textlength(t, font=f) + 22, y + gr + 40)
        lay = lay.rotate(rot, resample=Image.BICUBIC, center=(W / 2, 80))
        im.paste(lay, (0, y - 20), lay)
    # roter Kreis um „24.12.“ und doppelte Unterstreichung
    d.ellipse(kreis, outline=(206, 30, 40), width=8)
    d.line((40, 740, 540, 726), fill=(206, 30, 40), width=9)
    d.line((60, 762, 520, 752), fill=(206, 30, 40), width=7)
    im.save(os.path.join(A, "notizblock.png"))


def bildschirm_rechner():
    """Monitor: großer Taschenrechner „216 : 9 = 24“, daneben der Stream im kleinen Fenster."""
    W, H = 640, 380
    im = Image.new("RGB", (W, H), (20, 16, 34))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((150, 24, 490, 356), 24, fill=(40, 42, 52), outline=(90, 92, 110), width=4)
    d.rounded_rectangle((172, 46, 468, 130), 12, fill=(196, 232, 180))
    fb = font("Nunito-Black.ttf", 46)
    t = "216 : 9 = 24"
    w = d.textlength(t, font=fb)
    d.text((460 - w, 62), t, font=fb, fill=(20, 40, 20))
    ft = font("Nunito-Black.ttf", 34)
    tasten = ["7", "8", "9", ":", "4", "5", "6", "×", "1", "2", "3", "−", "0", ",", "=", "+"]
    for k, t in enumerate(tasten):
        x = 176 + (k % 4) * 74
        y = 148 + (k // 4) * 52
        d.rounded_rectangle((x, y, x + 64, y + 44), 10, fill=(236, 120, 40) if t == "=" else (70, 72, 86))
        w = d.textlength(t, font=ft)
        d.text((x + 32 - w / 2, y + 0), t, font=ft, fill=(255, 255, 255))
    im.save(os.path.join(A, "bildschirm_rechner.png"))


def handy_2712():
    """Sperrbildschirm am 27.12.: Uhrzeit, Datum, drei Mitteilungen (Mama, Mama, Oma)."""
    W, H = 300, 620
    im = Image.new("RGB", (W, H))
    d = ImageDraw.Draw(im)
    _nachthimmel(d, W, H, oben=(28, 30, 64), unten=(96, 54, 110))
    fz = font("Nunito-Black.ttf", 88)
    t = "14:37"
    w = d.textlength(t, font=fz)
    d.text(((W - w) / 2, 52), t, font=fz, fill=(255, 255, 255))
    fd = font("Nunito-Black.ttf", 24)
    t = "Sonntag, 27. Dezember"
    w = d.textlength(t, font=fd)
    d.text(((W - w) / 2, 30), t, font=fd, fill=(255, 255, 255))
    fn = font("Nunito-Black.ttf", 21)
    fs = font("Nunito-Black.ttf", 17)
    karten = [("MAMA", "37 verpasste Anrufe", (226, 50, 60)),
              ("MAMA", "Wo bist du???", None),
              ("OMA", "Frohe Weihnachten!", None)]
    y = 200
    for k, (wer, was, farbe) in enumerate(karten):
        d.rounded_rectangle((14, y, W - 14, y + 92), 18, fill=(246, 246, 250))
        d.ellipse((26, y + 22, 74, y + 70), fill=(92, 200, 110) if k else (226, 50, 60))
        d.text((88, y + 16), wer, font=fn, fill=(30, 30, 40))
        d.text((88, y + 48), was, font=fs, fill=farbe or (70, 70, 84))
        y += 106
    im.save(os.path.join(A, "handy_2712.png"))


def kalender4():
    """Wandkalender in seinem Zimmer: steht noch auf NOVEMBER (Monatsblatt, alles durchgestrichen)."""
    W, H = 360, 440
    im = Image.new("RGB", (W, H), (246, 244, 238))
    d = ImageDraw.Draw(im)
    d.rectangle((0, 0, W, 92), fill=(214, 64, 70))
    f = font("Oswald-Bold.woff", 62)
    t = "NOVEMBER"
    w = d.textlength(t, font=f)
    d.text(((W - w) / 2, 2), t, font=f, fill=(255, 255, 255))
    fz = font("Oswald-Bold.woff", 30)
    for k in range(30):
        x = 22 + (k % 7) * 47
        y = 112 + (k // 7) * 62
        t = str(k + 1)
        d.text((x, y), t, font=fz, fill=(40, 40, 46))
        d.line((x - 4, y + 8, x + 36, y + 40), fill=(200, 30, 40), width=4)
        d.line((x - 4, y + 40, x + 36, y + 8), fill=(200, 30, 40), width=4)
    im.save(os.path.join(A, "kalender4.png"))


def main():
    os.makedirs(A, exist_ok=True)
    _kalender()
    _kalender(offen=tuple(range(1, 10)), datei="kalender_9.png")
    kal_tuer9()
    notizblock()
    bildschirm_rechner()
    handy_2712()
    kalender4()
    print("Texturen geschrieben")


if __name__ == "__main__":
    main()
