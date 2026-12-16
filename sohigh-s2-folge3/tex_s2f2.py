"""Texturen für SO HIGH · Staffel 2, Folge 2 „Der Follower“ (PIL):

  bus_stoff.png          Sitzbezug im Bus (dunkelblau mit bunten Schnörkeln, wie in jedem Stadtbus)
  bus_anzeige.png        Anzeige vorn unter der Decke: „Nächster Halt: Marktplatz“
  bus_hinweis.png        Aufkleber an der Tür: „Ohne gültigen Fahrschein: 60 €“ (fairer Hinweis, wird eingelöst)
  bus_linie.png          Zielanzeige außen am Bus: „7 Marktplatz“
  haltestelle.png        Haltestellenschild: grünes H auf gelbem Kreis
  haltestelle_name.png   Schild darunter: „Marktplatz“
  dienstausweis.png      seine „Fankarte“: Foto, PRÜFDIENST, Kontrolle (klein lesbar)
  ausweis_gamer.png      dein Ausweis (Foto mit roten Augen)
  fahrschein_oma.png     Omas Fahrschein (Einzelfahrt)
  geraet_name.png        Prüfgerät: Formular, Name: NACHTFALKE77
  geraet_herz.png        Prüfgerät: Unterschrift mit Herzchen
  handy_stream7.png      dein Handy im Bus: LIVE, 7 Zuschauer, Chat (Mama)
  handy_stream_zeigen.png  dasselbe, groß, zum Vorzeigen
  handy_stream8.png      sein Handy abends auf dem Bett: LIVE, 8 Zuschauer
  bildschirm_stream8.png Monitor abends: LIVE, 8 Zuschauer, Chat mit „Kontrolleur_Horst“

  python3 tex_s2f2.py
"""
import math
import os
import random

from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
A = os.path.join(HERE, "assets")
F = os.path.join(A, "fonts")
DUNKEL = (34, 38, 46)
ROT = (214, 52, 60)
CREME = (250, 247, 238)
GELB = (255, 214, 0)
LILA = (106, 69, 194)


def font(size, name="Nunito-Black.ttf"):
    return ImageFont.truetype(os.path.join(F, name), size)


def mitte(d, y, text, size, W, fill, x0=0, rand=20, name="Nunito-Black.ttf"):
    while size > 8:
        f = font(size, name)
        bb = d.textbbox((0, 0), text, font=f)
        if bb[2] - bb[0] <= W - 2 * rand:
            break
        size -= 2
    bb = d.textbbox((0, 0), text, font=f)
    d.text((x0 + (W - (bb[2] - bb[0])) / 2 - bb[0], y - bb[1]), text, font=f, fill=fill)


def auge(d, x, y, s, col):
    """Auge-Symbol (Zuschauer)."""
    d.ellipse((x, y + s * 0.2, x + s * 1.5, y + s * 0.95), outline=col, width=max(3, s // 7))
    d.ellipse((x + s * 0.5, y + s * 0.33, x + s * 1.0, y + s * 0.83), fill=col)


def herz(d, cx, cy, r, fill):
    d.ellipse((cx - r, cy - r * 0.8, cx, cy + r * 0.2), fill=fill)
    d.ellipse((cx, cy - r * 0.8, cx + r, cy + r * 0.2), fill=fill)
    d.polygon([(cx - r * 0.98, cy - r * 0.18), (cx + r * 0.98, cy - r * 0.18), (cx, cy + r * 1.05)], fill=fill)


def bus_stoff():
    W = H = 512
    im = Image.new("RGB", (W, H), (32, 52, 104))
    d = ImageDraw.Draw(im)
    rnd = random.Random(7)
    farben = [(236, 84, 62), (255, 196, 40), (64, 196, 168), (240, 240, 236), (120, 168, 255)]
    for k in range(70):
        x, y = rnd.uniform(0, W), rnd.uniform(0, H)
        c = farben[k % len(farben)]
        art = k % 3
        if art == 0:   # Schnörkel
            pts = [(x + 26 * math.cos(a / 3) + 6 * a, y + 18 * math.sin(a)) for a in range(0, 12)]
            d.line(pts, fill=c, width=7, joint="curve")
        elif art == 1:   # Dreieck
            s = rnd.uniform(14, 26)
            d.polygon([(x, y - s), (x + s, y + s), (x - s, y + s)], fill=c)
        else:            # Punktreihe
            for i in range(4):
                d.ellipse((x + i * 14, y, x + i * 14 + 9, y + 9), fill=c)
    im.save(os.path.join(A, "bus_stoff.png"))


def bus_anzeige():
    W, H = 1200, 200
    im = Image.new("RGB", (W, H), (16, 16, 18))
    d = ImageDraw.Draw(im)
    orange = (255, 150, 30)
    d.text((40, 38), "Nächster Halt:", font=font(84), fill=orange)
    d.text((660, 38), "Marktplatz", font=font(84), fill=orange)
    im.save(os.path.join(A, "bus_anzeige.png"))


def bus_hinweis():
    W, H = 600, 760
    im = Image.new("RGB", (W, H), (255, 255, 255))
    d = ImageDraw.Draw(im)
    d.rectangle((0, 0, W, 210), fill=ROT)
    mitte(d, 40, "ACHTUNG", 110, W, (255, 255, 255))
    mitte(d, 250, "Ohne gültigen", 74, W, DUNKEL)
    mitte(d, 340, "Fahrschein:", 74, W, DUNKEL)
    mitte(d, 450, "60 €", 230, W, ROT)
    d.rectangle((0, 0, W - 1, H - 1), outline=DUNKEL, width=10)
    im.save(os.path.join(A, "bus_hinweis.png"))


def bus_linie():
    W, H = 1400, 220
    im = Image.new("RGB", (W, H), (16, 16, 18))
    d = ImageDraw.Draw(im)
    orange = (255, 150, 30)
    d.text((50, 22), "7", font=font(170), fill=orange)
    d.text((300, 40), "Marktplatz", font=font(130), fill=orange)
    im.save(os.path.join(A, "bus_linie.png"))


def haltestelle():
    W = H = 600
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.ellipse((8, 8, W - 8, H - 8), fill=(250, 208, 30), outline=(20, 120, 70), width=40)
    f = font(400)
    bb = d.textbbox((0, 0), "H", font=f)
    d.text(((W - (bb[2] - bb[0])) / 2 - bb[0], (H - (bb[3] - bb[1])) / 2 - bb[1]), "H", font=f, fill=(20, 120, 70))
    im.save(os.path.join(A, "haltestelle.png"))
    W, H = 900, 220
    im = Image.new("RGB", (W, H), (250, 250, 246))
    d = ImageDraw.Draw(im)
    mitte(d, 40, "Marktplatz", 130, W, DUNKEL)
    d.rectangle((0, 0, W - 1, H - 1), outline=(20, 120, 70), width=14)
    im.save(os.path.join(A, "haltestelle_name.png"))


def gesicht(d, x, y, s, haut, haar, rot_augen=False, bart=None):
    """Passfoto: Kopf mit Schultern."""
    d.rectangle((x, y, x + s, y + s * 1.25), fill=(196, 214, 232))
    d.ellipse((x + s * 0.12, y + s * 0.95, x + s * 0.88, y + s * 1.6), fill=(70, 80, 96))
    d.ellipse((x + s * 0.22, y + s * 0.18, x + s * 0.78, y + s * 0.95), fill=haut)
    d.chord((x + s * 0.2, y + s * 0.1, x + s * 0.8, y + s * 0.62), 180, 360, fill=haar)
    ay = y + s * 0.5
    for ax in (x + s * 0.38, x + s * 0.62):
        if rot_augen:
            d.ellipse((ax - s * 0.075, ay - s * 0.06, ax + s * 0.075, ay + s * 0.06), fill=(244, 150, 150))
            d.ellipse((ax - s * 0.03, ay - s * 0.03, ax + s * 0.03, ay + s * 0.03), fill=(120, 20, 20))
        else:
            d.ellipse((ax - s * 0.03, ay - s * 0.03, ax + s * 0.03, ay + s * 0.03), fill=DUNKEL)
    if bart:
        d.chord((x + s * 0.3, y + s * 0.6, x + s * 0.7, y + s * 0.92), 0, 180, fill=bart)
    d.line((x + s * 0.42, y + s * 0.76, x + s * 0.58, y + s * 0.76), fill=(120, 50, 50), width=max(2, int(s * 0.02)))


def dienstausweis():
    W, H = 640, 420
    im = Image.new("RGB", (W, H), (246, 248, 250))
    d = ImageDraw.Draw(im)
    d.rectangle((0, 0, W, 92), fill=(28, 92, 160))
    d.text((24, 16), "PRÜFDIENST", font=font(58), fill=(255, 255, 255))
    gesicht(d, 28, 116, 190, (232, 186, 152), (74, 59, 48), bart=(90, 74, 60))
    d.text((250, 120), "Fahrschein-", font=font(44), fill=DUNKEL)
    d.text((250, 172), "kontrolle", font=font(44), fill=DUNKEL)
    d.text((250, 250), "Nr. 0815", font=font(36), fill=(90, 98, 110))
    d.text((250, 300), "H. Krüger", font=font(36), fill=(90, 98, 110))
    d.rectangle((0, 0, W - 1, H - 1), outline=DUNKEL, width=8)
    im.save(os.path.join(A, "dienstausweis.png"))


def ausweis_gamer():
    W, H = 640, 420
    im = Image.new("RGB", (W, H), (224, 236, 226))
    d = ImageDraw.Draw(im)
    d.rectangle((0, 0, W, 80), fill=(120, 150, 128))
    d.text((24, 12), "AUSWEIS", font=font(54), fill=(255, 255, 255))
    gesicht(d, 28, 104, 190, (240, 198, 166), (59, 42, 32), rot_augen=True)
    d.text((250, 112), "Name:", font=font(36), fill=(90, 98, 110))
    d.text((250, 156), "M. Mustermann", font=font(44), fill=DUNKEL)
    d.text((250, 240), "Augenfarbe:", font=font(36), fill=(90, 98, 110))
    d.text((250, 284), "rot", font=font(52), fill=ROT)
    d.rectangle((0, 0, W - 1, H - 1), outline=DUNKEL, width=8)
    im.save(os.path.join(A, "ausweis_gamer.png"))


def fahrschein_oma():
    W, H = 420, 560
    im = Image.new("RGB", (W, H), (255, 252, 240))
    d = ImageDraw.Draw(im)
    d.rectangle((0, 0, W, 110), fill=(20, 120, 70))
    mitte(d, 22, "FAHRSCHEIN", 64, W, (255, 255, 255))
    mitte(d, 150, "Einzelfahrt", 52, W, DUNKEL)
    mitte(d, 240, "3,20 €", 96, W, DUNKEL)
    mitte(d, 380, "GÜLTIG", 64, W, (20, 120, 70))
    d.line([(150, 500), (190, 535), (270, 455)], fill=(20, 120, 70), width=16, joint="curve")
    d.rectangle((0, 0, W - 1, H - 1), outline=DUNKEL, width=8)
    im.save(os.path.join(A, "fahrschein_oma.png"))


def geraet(name, herzchen):
    W, H = 360, 420
    im = Image.new("RGB", (W, H), (226, 238, 246))
    d = ImageDraw.Draw(im)
    d.rectangle((0, 0, W, 70), fill=(28, 92, 160))
    d.text((18, 10), "60 €", font=font(48), fill=(255, 255, 255))
    d.text((160, 18), "Kontrolle", font=font(34), fill=(255, 255, 255))
    d.text((18, 96), "Name:", font=font(32), fill=(90, 98, 110))
    d.text((18, 136), "NACHTFALKE77", font=font(40), fill=DUNKEL)
    d.text((18, 210), "Unterschrift:", font=font(32), fill=(90, 98, 110))
    d.rectangle((18, 256, W - 18, H - 24), outline=(90, 98, 110), width=4)
    if herzchen:
        d.line([(40, 330), (70, 300), (90, 350), (120, 290), (150, 345), (175, 315)], fill=(20, 40, 140), width=8,
               joint="curve")
        herz(d, 250, 320, 52, ROT)
    im.save(os.path.join(A, name))


def stream_bild(name, zuschauer, chat, W=640, H=380, gross=False):
    im = Image.new("RGB", (W, H), (40, 20, 80))
    d = ImageDraw.Draw(im)
    for y in range(H):   # lila Verlauf (das Spiel im Hintergrund)
        t = y / H
        d.line((0, y, W, y), fill=(int(48 + 120 * t), int(22 + 30 * t), int(92 + 60 * t)))
    s = 1.0 if not gross else 1.0
    d.rounded_rectangle((16, 14, 132, 58), radius=12, fill=(232, 42, 52))
    d.text((26, 14), "LIVE", font=font(34), fill=(255, 255, 255))
    d.rounded_rectangle((144, 14, 268, 58), radius=12, fill=(0, 0, 0))
    auge(d, 152, 18, 30, (255, 255, 255))
    d.text((206, 12), str(zuschauer), font=font(36), fill=(255, 255, 255))
    y0 = H - 40 - 46 * len(chat)
    d.rectangle((0, y0 - 16, W, H), fill=(22, 18, 40))
    for k, (wer, text, col) in enumerate(chat):
        y = y0 + 46 * k
        d.text((22, y), wer + ":", font=font(32), fill=col)
        tw = d.textlength(wer + ": ", font=font(32))
        d.text((22 + tw, y), text, font=font(32), fill=(236, 236, 244))
    im.save(os.path.join(A, name))
    return im


def handy(name, zuschauer, chat):
    """Handy hochkant (300×620): oben der Stream, unten der Chat."""
    W, H = 300, 620
    im = Image.new("RGB", (W, H), (18, 16, 30))
    d = ImageDraw.Draw(im)
    for y in range(330):
        t = y / 330
        d.line((0, y, W, y), fill=(int(48 + 120 * t), int(22 + 30 * t), int(92 + 60 * t)))
    d.rounded_rectangle((12, 16, 136, 76), radius=14, fill=(232, 42, 52))
    d.text((24, 15), "LIVE", font=font(42), fill=(255, 255, 255))
    d.rounded_rectangle((148, 16, 288, 76), radius=14, fill=(0, 0, 0))
    auge(d, 156, 22, 38, (255, 255, 255))
    d.text((222, 10), str(zuschauer), font=font(50), fill=(255, 255, 255))
    mitte(d, 170, "NACHTFALKE77", 40, W, (255, 255, 255))
    for k, (wer, text, col) in enumerate(chat[:2]):
        y = 356 + 120 * k
        d.text((14, y), wer + ":", font=font(38), fill=col)
        d.text((14, y + 44), text, font=font(34), fill=(236, 236, 244))
    im.save(os.path.join(A, name))


if __name__ == "__main__":
    bus_stoff()
    bus_anzeige()
    bus_hinweis()
    bus_linie()
    haltestelle()
    dienstausweis()
    ausweis_gamer()
    fahrschein_oma()
    geraet("geraet_name.png", False)
    geraet("geraet_herz.png", True)
    handy("handy_stream7.png", 7, [("Mama", "Iss was, Schatz", (255, 120, 170)),
                                   ("Mama", "Zieh ne Jacke an", (255, 120, 170))])
    handy("handy_stream8.png", 8, [("Horst", "60 €", (120, 200, 255)),
                                   ("Mama", "Wer ist Horst?", (255, 120, 170))])
    stream_bild("bildschirm_stream8.png", 8, [("Mama", "Schlaf mal, Schatz", (255, 120, 170)),
                                              ("Kontrolleur_Horst", "60 €", (120, 200, 255)),
                                              ("Kontrolleur_Horst", "aber guter Stream", (120, 200, 255))])
    print("ok")
