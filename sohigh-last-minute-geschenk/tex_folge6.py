"""Texturen für SO HIGH · Folge 6 „Der Weihnachtsmarkt“ (PIL):

  kalender6.png         Wandkalender DEZEMBER, 1–10 durchgestrichen (Tag elf)
  bildschirm_markt.png  Monitor: Suche „weihnachtsmarkt in der nähe“ mit drei Treffern (4 Buden, Punsch: kommt drauf an)
  bude_punsch.png       Budenschild PUNSCH (heiß · süß · mit allem)
  bude_lebkuchen.png    Budenschild LEBKUCHEN
  bude_waffeln.png      Budenschild WAFFELN
  bude_kerzen.png       Budenschild KERZEN
  preistafel.png        Tafel am Punschstand: Punsch 4 €, Kinderpunsch 3 €, mit allem +1 €
  topf_kinder.png       Etikett am Punschtopf: KINDERPUNSCH 0,0 %
  markt_bogen.png       Torbogen WEIHNACHTSMARKT

  python3 tex_folge6.py
"""
import os

from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
A = os.path.join(HERE, "assets")
F = os.path.join(A, "fonts")


def font(name, size):
    return ImageFont.truetype(os.path.join(F, name), size)


def mitte(d, y, text, name, size, W, fill, rand=30, x0=0):
    """Text waagrecht mittig; wird so lange kleiner, bis er zwischen die Ränder passt."""
    while size > 8:
        f = font(name, size)
        w = d.textlength(text, font=f)
        if w <= W - 2 * rand:
            break
        size -= 2
    d.text((x0 + (W - w) / 2, y), text, font=f, fill=fill)
    return f


def kalender6():
    """Wandkalender DEZEMBER: 1–10 rot durchgestrichen (Tag elf ohne Schlaf)."""
    W, H = 360, 440
    im = Image.new("RGB", (W, H), (246, 244, 238))
    d = ImageDraw.Draw(im)
    d.rectangle((0, 0, W, 92), fill=(40, 120, 70))
    mitte(d, 2, "DEZEMBER", "Oswald-Bold.woff", 62, W, (255, 255, 255), rand=10)
    fz = font("Oswald-Bold.woff", 30)
    for k in range(31):
        x = 22 + (k % 7) * 47
        y = 106 + (k // 7) * 62
        d.text((x, y), str(k + 1), font=fz, fill=(40, 40, 46))
        if k < 10:
            d.line((x - 4, y + 8, x + 36, y + 40), fill=(200, 30, 40), width=4)
            d.line((x - 4, y + 40, x + 36, y + 8), fill=(200, 30, 40), width=4)
    im.save(os.path.join(A, "kalender6.png"))


def bildschirm_markt():
    """Monitor: neutrale Suchseite (kein echtes Logo) mit drei Treffern."""
    W, H = 960, 568
    im = Image.new("RGB", (W, H), (250, 250, 252))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((40, 30, W - 40, 110), 40, fill=(255, 255, 255), outline=(190, 194, 204), width=4)
    d.ellipse((66, 50, 104, 88), outline=(110, 116, 130), width=6)
    d.line((99, 83, 116, 100), fill=(110, 116, 130), width=7)
    f = font("Nunito-Black.ttf", 38)
    d.text((138, 44), "weihnachtsmarkt in der nähe", font=f, fill=(30, 30, 36))
    treffer = [("Weihnachtsmarkt vor dem Kiosk", "4 Buden · Punsch · Kinderkarussell"),
               ("Wie redet man mit Menschen?", "Kurze Antwort: langsam."),
               ("Ist Punsch Alkohol?", "Kommt drauf an.")]
    ft, fs = font("Nunito-Black.ttf", 40), font("Nunito-Black.ttf", 30)
    for k, (t, s) in enumerate(treffer):
        y = 150 + k * 140
        d.text((60, y), t, font=ft, fill=(40, 80, 200))
        d.text((60, y + 56), s, font=fs, fill=(70, 74, 84))
    im.save(os.path.join(A, "bildschirm_markt.png"))


def budenschild(datei, text, unter, grund, schrift=(255, 255, 255), akzent=(255, 214, 92)):
    W, H = 900, 260
    im = Image.new("RGB", (W, H), grund)
    d = ImageDraw.Draw(im)
    d.rectangle((10, 10, W - 11, H - 11), outline=(246, 238, 214), width=8)
    mitte(d, 6, text, "Oswald-Bold.woff", 160, W, schrift, rand=40)
    if unter:
        mitte(d, 184, unter, "Nunito-Black.ttf", 40, W, akzent, rand=50)
    im.save(os.path.join(A, datei))


def preistafel():
    """Kreidetafel: drei Zeilen, die mittlere ist der faire Hinweis."""
    W, H = 400, 360
    im = Image.new("RGB", (W, H), (38, 44, 40))
    d = ImageDraw.Draw(im)
    d.rectangle((0, 0, W - 1, H - 1), outline=(150, 105, 60), width=16)
    mitte(d, 22, "PREISE", "Oswald-Bold.woff", 64, W, (246, 244, 238), rand=40)
    f = font("Nunito-Black.ttf", 36)
    for k, (a, b) in enumerate((("Punsch", "4 €"), ("Kinderpunsch", "3 €"), ("mit allem", "+1 €"))):
        y = 128 + k * 70
        d.text((36, y), a, font=f, fill=(246, 244, 238))
        w = d.textlength(b, font=f)
        d.text((W - 36 - w, y), b, font=f, fill=(255, 214, 92))
    im.save(os.path.join(A, "preistafel.png"))


def topf_kinder():
    """Etikett am Punschtopf (rund um den Topf): KINDERPUNSCH, darunter 0,0 %."""
    W, H = 600, 200
    im = Image.new("RGB", (W, H), (250, 246, 236))
    d = ImageDraw.Draw(im)
    d.rectangle((6, 6, W - 7, H - 7), outline=(200, 40, 40), width=8)
    mitte(d, 8, "KINDERPUNSCH", "Oswald-Bold.woff", 110, W, (200, 40, 40), rand=24)
    mitte(d, 128, "0,0 %", "Nunito-Black.ttf", 54, W, (30, 30, 36), rand=24)
    im.save(os.path.join(A, "topf_kinder.png"))


def markt_bogen():
    W, H = 1400, 260
    im = Image.new("RGB", (W, H), (176, 36, 44))
    d = ImageDraw.Draw(im)
    d.rectangle((10, 10, W - 11, H - 11), outline=(255, 214, 92), width=10)
    mitte(d, 10, "WEIHNACHTSMARKT", "Oswald-Bold.woff", 190, W, (255, 255, 255), rand=50)
    im.save(os.path.join(A, "markt_bogen.png"))


def main():
    os.makedirs(A, exist_ok=True)
    kalender6()
    bildschirm_markt()
    budenschild("bude_punsch.png", "PUNSCH", "heiß · süß · mit allem", (40, 110, 64))
    budenschild("bude_lebkuchen.png", "LEBKUCHEN", "frisch · mit Herz", (150, 82, 40))
    budenschild("bude_waffeln.png", "WAFFELN", "mit Puderzucker", (46, 84, 150))
    budenschild("bude_kerzen.png", "KERZEN", "selbst gezogen", (120, 52, 120))
    preistafel()
    topf_kinder()
    markt_bogen()
    print("Texturen geschrieben")


if __name__ == "__main__":
    main()
