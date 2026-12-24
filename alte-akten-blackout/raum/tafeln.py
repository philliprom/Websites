"""Beschriftete Flächen für die 3D-Szenen: vx/bin/python raum/tafeln.py -> raum/tafel/*.png (alles selbst gezeichnet, keine Marken)."""
import os
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__)); Z = os.path.join(HERE, "tafel"); os.makedirs(Z, exist_ok=True)
F = lambda n, g: ImageFont.truetype(os.path.join(HERE, "..", "assets", "fonts", n), g)
ANTON = "Anton-Regular.ttf"
SANS = next(p for p in ("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",) if os.path.exists(p)); FETT = SANS.replace("Sans.ttf", "Sans-Bold.ttf")
S = lambda g, f=False: ImageFont.truetype(FETT if f else SANS, g)


def papier(b, h, hell=225, seed=1, fleck=10):
    r = np.random.default_rng(seed); q = np.zeros((h, b), np.float32)
    for k in (8, 24, 80):
        q += np.asarray(Image.fromarray((r.random((h // (400 // k) + 2, b // (400 // k) + 2)) * 255).astype(np.uint8)).resize((b, h), Image.BICUBIC), np.float32) / 255 - .5
    return Image.fromarray(np.clip(hell + fleck * q + r.normal(0, 1.6, (h, b)), 0, 255).astype(np.uint8))


def mitte(d, t, y, f, fill, b): d.text((b / 2, y), t, fill=fill, font=f, anchor="mm")


def telefon():
    """Sperrbildschirm: kein Netz, 20 Prozent, gezeichnetes Batteriezeichen."""
    b, h = 900, 1900; im = Image.new("L", (b, h), 9); d = ImageDraw.Draw(im)
    q = np.asarray(im, np.float32).copy(); y, x = np.mgrid[0:h, 0:b]; q += 34 * np.exp(-(((x - 640) / 420) ** 2 + ((y - 1500) / 620) ** 2)) + 16 * np.exp(-(((x - 160) / 300) ** 2 + ((y - 300) / 420) ** 2)); im = Image.fromarray(q.astype(np.uint8)); d = ImageDraw.Draw(im)
    d.text((58, 62), "Kein Netz", fill=235, font=S(44, True), anchor="lm"); d.text((b - 190, 62), "20 %", fill=235, font=S(44, True), anchor="rm")
    d.rounded_rectangle((b - 172, 42, b - 82, 84), 10, outline=235, width=5); d.rectangle((b - 78, 54, b - 70, 72), fill=235); d.rectangle((b - 163, 51, b - 163 + 15, 75), fill=235)
    mitte(d, "06:41", 380, F(ANTON, 270), 250, b); mitte(d, "Sonntag, 4. Januar", 575, S(52), 215, b)
    x0, y0, x1, y1 = 190, 800, 700, 1050; d.rounded_rectangle((x0, y0, x1, y1), 44, outline=250, width=16); d.rounded_rectangle((x1 + 8, y0 + 78, x1 + 38, y1 - 78), 12, fill=250); d.rounded_rectangle((x0 + 30, y0 + 30, x0 + 30 + 92, y1 - 30), 20, fill=255)
    mitte(d, "20 %", 1180, F(ANTON, 190), 255, b); mitte(d, "Akku schwach", 1320, S(54, True), 225, b)
    for j, (a, t) in enumerate((("Nachricht nicht gesendet", "Seid ihr okay?"), ("Kein Internet", "Verbindung verloren"))):
        yy = 1430 + 178 * j; d.rounded_rectangle((60, yy, b - 60, yy + 156), 34, fill=66); d.ellipse((92, yy + 38, 172, yy + 118), fill=200); d.text((132, yy + 78), "!" if j == 0 else "×", fill=30, font=S(56, True), anchor="mm")
        d.text((206, yy + 52), a, fill=245, font=S(40, True), anchor="lm"); d.text((206, yy + 108), t, fill=190, font=S(38), anchor="lm")
    im.save(Z + "/telefon.png")


def plakat():
    """Belohnungs-Plakat für die Litfaßsäule (eigener Entwurf, kein amtliches Zeichen)."""
    b, h = 1000, 1500; im = papier(b, h, 232, 3); d = ImageDraw.Draw(im)
    d.rectangle((0, 0, b, 260), fill=22); mitte(d, "BELOHNUNG", 134, F(ANTON, 212), 245, b)
    mitte(d, "BIS ZU", 340, F(ANTON, 86), 30, b); mitte(d, "1.000.000", 510, F(ANTON, 262), 12, b); mitte(d, "EURO", 745, F(ANTON, 200), 12, b)
    d.rectangle((70, 890, b - 70, 902), fill=22)
    mitte(d, "WER HAT ETWAS GESEHEN?", 975, F(ANTON, 88), 20, b); mitte(d, "3. JANUAR 2026 · GEGEN 6 UHR", 1072, S(43, True), 30, b)
    for j, w in enumerate((760, 820, 700, 540)): d.rounded_rectangle((b / 2 - w / 2, 1138 + 46 * j, b / 2 + w / 2, 1138 + 46 * j + 20), 8, fill=120)
    d.rectangle((0, h - 160, b, h), fill=22); mitte(d, "HINWEISE BITTE MELDEN", h - 82, F(ANTON, 84), 245, b)
    im = im.filter(ImageFilter.GaussianBlur(.6)); im.save(Z + "/plakat.png")


def plakate_neutral():
    """Nachbarplakate ohne echte Werbung: Winterkonzert, Fahrplan, Flächen."""
    b, h = 1000, 1500
    im = papier(b, h, 205, 5); d = ImageDraw.Draw(im); d.rectangle((60, 60, b - 60, 900), fill=70)
    for j in range(9): d.ellipse((160 + j * 70, 420 - 34 * j, 420 + j * 70, 680 - 34 * j), outline=200, width=8)
    mitte(d, "WINTER", 1010, F(ANTON, 170), 40, b); mitte(d, "KONZERT", 1190, F(ANTON, 170), 40, b); mitte(d, "ABGESAGT", 1370, F(ANTON, 90), 60, b); im.save(Z + "/plakat2.png")
    im = papier(b, h, 214, 6); d = ImageDraw.Draw(im); d.rectangle((0, 0, b, 180), fill=48); mitte(d, "AUSHANG", 92, F(ANTON, 130), 235, b)
    for j in range(16): d.rounded_rectangle((80, 250 + 74 * j, 80 + [780, 640, 820, 700][j % 4], 250 + 74 * j + 26), 8, fill=130)
    im.save(Z + "/plakat3.png")


def brief(name, kopf, zeilen, stempel=None, seed=1):
    """Schreiben mit geschwärzten Zeilen: lesbar ist nur die Überschrift."""
    b, h = 1000, 1414; im = papier(b, h, 236, seed, 14); d = ImageDraw.Draw(im); r = np.random.default_rng(seed)
    d.text((90, 150), kopf[0], fill=16, font=F(ANTON, 98), anchor="lm")
    if len(kopf) > 1: d.text((92, 238), kopf[1], fill=60, font=S(38, True), anchor="lm")
    d.rectangle((90, 282, b - 90, 290), fill=40); y = 340
    for j in range(zeilen):
        x = 90
        while x < b - 130:
            w = min(int(r.uniform(50, 230)), b - 90 - x); d.rectangle((x, y, x + w, y + 27), fill=int(r.choice([18, 24, 90, 105])) if r.random() < .5 else 135); x += w + 18
            if x > b - 90 - 60 or (j % 6 == 5 and x > 420): break
        y += 49 if j % 6 != 5 else 80
        if y > h - 130: break
    if stempel:
        t = Image.new("L", (760, 210), 0); q = ImageDraw.Draw(t); q.rounded_rectangle((8, 8, 752, 202), 22, outline=230, width=14); q.text((380, 102), stempel, fill=230, font=F(ANTON, 122), anchor="mm"); t = t.rotate(9, expand=True, resample=Image.BICUBIC)
        im.paste(34, (150, 860), t)
    a = np.asarray(im, np.float32).copy()
    for yy in (h // 3, 2 * h // 3): a[yy - 3:yy] *= .86; a[yy:yy + 3] *= 1.06                # Faltkanten
    Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).save(Z + f"/{name}.png")


def kalender():
    b, h = 900, 1000; im = papier(b, h, 238, 9); d = ImageDraw.Draw(im); d.rectangle((0, 0, b, 190), fill=30); mitte(d, "JANUAR 2027", 98, F(ANTON, 128), 244, b)
    mitte(d, "3", 520, F(ANTON, 610), 16, b); mitte(d, "SONNTAG", 890, F(ANTON, 118), 60, b); im.save(Z + "/kalender.png")
    im = papier(b, h, 230, 10); d = ImageDraw.Draw(im); d.rectangle((0, 0, b, 190), fill=30); mitte(d, "JANUAR 2026", 98, F(ANTON, 128), 244, b); mitte(d, "3", 520, F(ANTON, 610), 16, b); mitte(d, "SAMSTAG", 890, F(ANTON, 118), 60, b); im.save(Z + "/kalender26.png")


def thermostat():
    """Abwicklung des Drehgriffs: Schneestern, 1 bis 5."""
    b, h = 2400, 300; im = Image.new("L", (b, h), 214); d = ImageDraw.Draw(im); n = ["*", "1", "2", "3", "4", "5"]
    for j, t in enumerate(n * 2):
        x = b * (j + .5) / 12
        if t == "*":
            for w in range(3): a = np.pi * w / 3; d.line((x - 46 * np.cos(a), h / 2 - 46 * np.sin(a), x + 46 * np.cos(a), h / 2 + 46 * np.sin(a)), fill=40, width=10)
        else: d.text((x, h / 2), t, fill=40, font=S(118, True), anchor="mm")
        for q in (-.25, .25): d.rectangle((x + q * 200 - 3, 30, x + q * 200 + 3, 70), fill=120)
    im.save(Z + "/thermostat.png")


def notausgang():
    b, h = 900, 300; im = Image.new("L", (b, h), 78); d = ImageDraw.Draw(im); w = 250
    d.text((40, h / 2), "NOTAUSGANG", fill=w, font=F(ANTON, 136), anchor="lm"); x = 690
    d.polygon([(x, 120), (x + 90, 120), (x + 90, 70), (x + 180, 150), (x + 90, 230), (x + 90, 180), (x, 180)], fill=w); im.save(Z + "/notausgang.png")


def preisschilder():
    r = np.random.default_rng(4); b, h = 2048, 64; im = Image.new("L", (b, h), 40); d = ImageDraw.Draw(im); x = 10
    while x < b - 90:
        w = int(r.uniform(70, 110)); d.rectangle((x, 6, x + w, h - 6), fill=int(r.uniform(190, 245))); d.text((x + w / 2, h / 2 + 2), f"{r.integers(0, 9)},{r.integers(10, 99)}", fill=20, font=S(28, True), anchor="mm"); x += w + int(r.uniform(14, 110))
    im.save(Z + "/preise.png")


if __name__ == "__main__":
    telefon(); plakat(); plakate_neutral(); brief("brief1", ("BEKENNERSCHREIBEN",), 26, None, 3); brief("brief2", ("ZWEITES SCHREIBEN", "7. JANUAR 2026"), 14, None, 5); kalender(); thermostat(); notausgang(); preisschilder()
    print(sorted(os.listdir(Z)))


def aktendeckel():
    """Deckel der Fallakte mit Etikett und Stempel."""
    b, h = 1100, 1500; im = papier(b, h, 150, 12, 26); d = ImageDraw.Draw(im); r = np.random.default_rng(2)
    a = np.asarray(im, np.float32).copy(); a += r.normal(0, 5, (h, b)); a[:, :70] *= .72; a[:, 70:76] *= .5; im = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)); d = ImageDraw.Draw(im)
    et = papier(760, 420, 232, 7); q = ImageDraw.Draw(et); q.rectangle((14, 14, 746, 406), outline=40, width=5); q.text((380, 92), "AKTE 05", fill=20, font=F(ANTON, 104), anchor="mm"); q.rectangle((60, 158, 700, 163), fill=60)
    q.text((380, 238), "BLACKOUT", fill=14, font=F(ANTON, 132), anchor="mm"); q.text((380, 352), "BERLIN · 3. JANUAR 2026", fill=50, font=S(40, True), anchor="mm"); im.paste(et, (120, 230))
    t = Image.new("L", (820, 250), 0); q = ImageDraw.Draw(t); q.rounded_rectangle((8, 8, 812, 242), 24, outline=235, width=17); q.text((410, 122), "UNGEKLÄRT", fill=235, font=F(ANTON, 160), anchor="mm"); t = t.rotate(-11, expand=True, resample=Image.BICUBIC)
    n = np.asarray(t, np.float32) / 255 * np.clip(r.normal(.86, .22, (t.height, t.width)), .3, 1); im.save(Z + "/deckel.png"); im.paste(26, (150, 880), Image.fromarray((n * 255).astype(np.uint8))); im.save(Z + "/deckel2.png")


if __name__ == "__main__":
    aktendeckel()
