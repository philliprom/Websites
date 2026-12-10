"""Texturen für SO HIGH · Folge 5 „Der Baum“ (PIL):

  baumschild.png        Banner am Kiosk: WEIHNACHTSBÄUME · Nordmann · frisch geschlagen · ab 25 €
  preis_riese.png       Preisschild am Riesen: XXL · 8 m · 50 €
  netzschild.png        Schild am Einnetz-Trichter: NETZ 5 €
  schein50.png          gezeichneter Fünfziger (bewusst kein echtes Banknoten-Motiv)
  kalender5.png         Wandkalender DEZEMBER, 1–9 durchgestrichen
  bildschirm_suche.png  Monitor: Suche „größter weihnachtsbaum der stadt“ mit drei Treffern

  python3 tex_folge5.py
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


def baumschild():
    W, H = 1000, 300
    im = Image.new("RGB", (W, H), (34, 96, 58))
    d = ImageDraw.Draw(im)
    d.rectangle((10, 10, W - 11, H - 11), outline=(246, 238, 214), width=8)
    mitte(d, 22, "WEIHNACHTSBÄUME", "Oswald-Bold.woff", 150, W, (255, 255, 255), rand=40)
    mitte(d, 210, "Nordmann · frisch geschlagen · ab 25 €", "Nunito-Black.ttf", 44, W, (255, 214, 92), rand=50)
    im.save(os.path.join(A, "baumschild.png"))


def preis_riese():
    W, H = 360, 260
    im = Image.new("RGB", (W, H), (255, 214, 60))
    d = ImageDraw.Draw(im)
    d.rectangle((6, 6, W - 7, H - 7), outline=(200, 40, 40), width=10)
    mitte(d, 6, "XXL", "Oswald-Bold.woff", 130, W, (200, 40, 40), rand=20)
    mitte(d, 168, "8 m · 50 €", "Nunito-Black.ttf", 60, W, (30, 30, 36), rand=20)
    im.save(os.path.join(A, "preis_riese.png"))


def netzschild():
    W, H = 300, 190
    im = Image.new("RGB", (W, H), (250, 248, 240))
    d = ImageDraw.Draw(im)
    d.rectangle((5, 5, W - 6, H - 6), outline=(40, 90, 130), width=8)
    mitte(d, 4, "NETZ", "Oswald-Bold.woff", 100, W, (40, 90, 130), rand=20)
    mitte(d, 118, "5 €", "Nunito-Black.ttf", 56, W, (200, 40, 40), rand=20)
    im.save(os.path.join(A, "netzschild.png"))


def schein50():
    """Comic-Fünfziger: orange Fläche, dicke 50, Kreise – kein echtes Banknoten-Motiv."""
    W, H = 400, 210
    im = Image.new("RGB", (W, H), (240, 150, 60))
    d = ImageDraw.Draw(im)
    d.rectangle((8, 8, W - 9, H - 9), outline=(150, 80, 30), width=6)
    d.ellipse((230, 40, 360, 170), fill=(250, 190, 110), outline=(150, 80, 30), width=5)
    f = font("Oswald-Bold.woff", 120)
    d.text((40, 20), "50", font=f, fill=(110, 50, 20))
    f2 = font("Nunito-Black.ttf", 70)
    w = d.textlength("€", font=f2)
    d.text((295 - w / 2, 58), "€", font=f2, fill=(110, 50, 20))
    im.save(os.path.join(A, "schein50.png"))


def kalender5():
    """Wandkalender DEZEMBER: 1–9 rot durchgestrichen (Tag zehn ohne Schlaf)."""
    W, H = 360, 440
    im = Image.new("RGB", (W, H), (246, 244, 238))
    d = ImageDraw.Draw(im)
    d.rectangle((0, 0, W, 92), fill=(40, 120, 70))
    mitte(d, 2, "DEZEMBER", "Oswald-Bold.woff", 62, W, (255, 255, 255), rand=10)
    fz = font("Oswald-Bold.woff", 30)
    for k in range(31):
        x = 22 + (k % 7) * 47
        y = 106 + (k // 7) * 62
        t = str(k + 1)
        d.text((x, y), t, font=fz, fill=(40, 40, 46))
        if k < 9:
            d.line((x - 4, y + 8, x + 36, y + 40), fill=(200, 30, 40), width=4)
            d.line((x - 4, y + 40, x + 36, y + 8), fill=(200, 30, 40), width=4)
    im.save(os.path.join(A, "kalender5.png"))


def bildschirm_suche():
    """Monitor: neutrale Suchseite (kein echtes Logo) mit drei Treffern."""
    W, H = 960, 568
    im = Image.new("RGB", (W, H), (250, 250, 252))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((40, 30, W - 40, 110), 40, fill=(255, 255, 255), outline=(190, 194, 204), width=4)
    d.ellipse((66, 50, 104, 88), outline=(110, 116, 130), width=6)
    d.line((99, 83, 116, 100), fill=(110, 116, 130), width=7)
    f = font("Nunito-Black.ttf", 38)
    d.text((138, 44), "größter weihnachtsbaum der stadt", font=f, fill=(30, 30, 36))
    treffer = [("Baumverkauf am Kiosk: XXL, 8 Meter", "nur 50 € · direkt bei dir nebenan"),
               ("Passt ein 8-m-Baum in mein Zimmer?", "Kurze Antwort: nein."),
               ("Weihnachtsbaum allein tragen: Tipps", "Tipp 1: Lass es.")]
    ft, fs = font("Nunito-Black.ttf", 40), font("Nunito-Black.ttf", 30)
    for k, (t, s) in enumerate(treffer):
        y = 150 + k * 140
        d.text((60, y), t, font=ft, fill=(40, 80, 200))
        d.text((60, y + 56), s, font=fs, fill=(70, 74, 84))
    im.save(os.path.join(A, "bildschirm_suche.png"))


def main():
    os.makedirs(A, exist_ok=True)
    baumschild()
    preis_riese()
    netzschild()
    schein50()
    kalender5()
    bildschirm_suche()
    print("Texturen geschrieben")


if __name__ == "__main__":
    main()
