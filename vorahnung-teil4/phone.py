"""Handy-Bildschirme für Teil 4 · Finale (Texturen fürs 3D-Handy, 540×1160).

  python3 phone.py  ->  assets/handy_<name>.png

anruf       eingehender Anruf UNBEKANNTE NUMMER (wie am Ende von Teil 3)
gespraech   A: Gespräch läuft, Lautsprecher an           beendet   A: Anruf beendet
verpasst    B: weggedrückt, Sperrbildschirm               b02       B: Regel 12 kommt trotzdem („Wegdrücken bringt nichts.“)
r13         Regel 13 – Absender ist Finns eigene Nummer (FINN (ICH)), darunter die alten von UNBEKANNTE NUMMER
r1_a … r1_c Finn tippt Regel 1 an sich selbst           r1_gesendet, r1_zugestellt: zugestellt um 07:42
"""
import os

from PIL import Image, ImageDraw, ImageFont

from story import ALLE

HERE = os.path.dirname(os.path.abspath(__file__))
A = os.path.join(HERE, "assets")
FB = os.path.join(A, "fonts", "Nunito-Black.ttf")
W, H = 540, 1160
SUB = {l["id"]: l["sub"] for l in ALLE}
REGEL_1 = "Steig aus. Bevor die Türen zugehen."
ALT = [(11, "Emil ist übersprungen. Jetzt bist DU dran.", "08:23"),
       (10, "Wenn der Draht reißt: Fass NICHTS aus Metall an.", "08:23")]
UNBEKANNT = ("UNBEKANNTE NUMMER", "?", (120, 125, 140))
ICH = ("FINN (ICH)", "F", (52, 120, 246))


def font(sz):
    return ImageFont.truetype(FB, sz)


def wrap(d, text, f, width):
    words, lines, cur = text.split(), [], ""
    for w in words:
        t = (cur + " " + w).strip()
        if d.textlength(t, font=f) <= width:
            cur = t
        else:
            lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def mitte(d, y, s, f, fill):
    d.text(((W - d.textlength(s, font=f)) / 2, y), s, font=f, fill=fill)


def verlauf(c0, c1):
    im = Image.new("RGB", (W, H))
    px = im.load()
    for y in range(H):
        t = y / H
        for x in range(W):
            px[x, y] = tuple(int(a + (b - a) * t + 8 * x / W) for a, b in zip(c0, c1))
    return im


def leiste(d, hell=True, uhr=None):
    col = (230, 230, 235) if hell else (30, 30, 36)
    d.text((40, 20), uhr or "LTE", font=font(22), fill=col)
    d.rounded_rectangle((W - 90, 24, W - 40, 44), 5, outline=col, width=2)
    d.rectangle((W - 86, 28, W - 66, 40), fill=(230, 80, 70))


def sperr(time):
    """Sperrbildschirm mit großer Uhr (wie Teil 1–3)."""
    im = verlauf((18, 24, 92), (48, 42, 52))
    d = ImageDraw.Draw(im)
    mitte(d, 120, time, font(150), (245, 245, 250))
    mitte(d, 90, "Freitag, 4. Dezember", font(30), (210, 214, 230))
    d.rounded_rectangle((W / 2 - 70, H - 30, W / 2 + 70, H - 22), 4, fill=(230, 230, 235))
    leiste(d)
    return im


def mitteilung(im, y, text, zeit, absender=UNBEKANNT, n=None, neu=False):
    """Eine Mitteilung; n = Regelnummer (oder None), neu = gelb umrandet, „jetzt“."""
    d = ImageDraw.Draw(im, "RGBA")
    f_h, f_t = font(22), font(26)
    lines = wrap(d, f"Regel {n}: {text}" if n else text, f_t, W - 110)
    h = 70 + 34 * len(lines)
    d.rounded_rectangle((24, y, W - 24, y + h), 26, fill=(245, 245, 248, 235) if neu else (220, 222, 230, 200),
                        outline=(255, 205, 40) if neu else None, width=4 if neu else 0)
    name, zeichen, farbe = absender
    d.ellipse((42, y + 16, 78, y + 52), fill=farbe)
    d.text((60 - d.textlength(zeichen, font=font(24)) / 2, y + 17), zeichen, font=font(24), fill=(255, 255, 255))
    d.text((92, y + 22), name, font=f_h, fill=(60, 60, 70) if absender is UNBEKANNT else (30, 80, 200))
    d.text((W - 110, y + 22), "jetzt" if neu else zeit, font=f_h, fill=(100, 100, 110))
    for k, ln in enumerate(lines):
        d.text((44, y + 62 + 34 * k), ln, font=f_t, fill=(20, 20, 25))
    return y + h + 14


def knopf(d, cx, cy, r, farbe, symbol=None):
    d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=farbe)
    if symbol == "hoerer":
        d.rounded_rectangle((cx - 34, cy - 12, cx + 34, cy + 12), 12, fill=(255, 255, 255))


def anruf():
    """Eingehender Anruf der unbekannten Nummer (Annehmen grün, Ablehnen rot)."""
    im = verlauf((14, 16, 56), (36, 30, 30))
    d = ImageDraw.Draw(im)
    mitte(d, 150, "Eingehender Anruf", font(28), (190, 194, 210))
    d.ellipse((W / 2 - 90, 230, W / 2 + 90, 410), fill=(96, 100, 116))
    d.text((W / 2 - 22, 262), "?", font=font(110), fill=(240, 240, 246))
    for k, s in enumerate(("UNBEKANNTE", "NUMMER")):
        mitte(d, 450 + 56 * k, s, font(44), (248, 248, 252))
    mitte(d, 580, "Mobil · 08:23", font(28), (170, 174, 190))
    for cx, farbe, txt in ((W * 0.27, (232, 52, 46), "Ablehnen"), (W * 0.73, (52, 199, 89), "Annehmen")):
        knopf(d, cx, 942, 62, farbe, "hoerer")
        d.text((cx - d.textlength(txt, font=font(28)) / 2, 1020), txt, font=font(28), fill=(230, 232, 240))
    im.save(os.path.join(A, "handy_anruf.png"))


def gespraech(ende=False):
    """A: laufendes Gespräch (Lautsprecher an) oder „Anruf beendet“."""
    im = verlauf((14, 16, 56), (36, 30, 30))
    d = ImageDraw.Draw(im)
    for k, s in enumerate(("UNBEKANNTE", "NUMMER")):
        mitte(d, 120 + 56 * k, s, font(44), (248, 248, 252))
    if ende:
        mitte(d, 250, "Anruf beendet · 00:09", font(30), (255, 120, 110))
    else:
        mitte(d, 250, "00:03", font(34), (170, 230, 180))
    d.ellipse((W / 2 - 80, 330, W / 2 + 80, 490), fill=(96, 100, 116))
    d.text((W / 2 - 20, 356), "?", font=font(96), fill=(240, 240, 246))
    namen = ("stumm", "Tasten", "Lautspr.", "Video", "Kontakte", "Halten")
    for k, nm in enumerate(namen):
        cx, cy = W * (0.2 + 0.3 * (k % 3)), 620 + 170 * (k // 3)
        an = nm == "Lautspr." and not ende
        d.ellipse((cx - 52, cy - 52, cx + 52, cy + 52), fill=(245, 245, 248) if an else (70, 72, 84))
        if nm == "Lautspr.":      # Lautsprecher-Symbol
            c = (20, 20, 25) if an else (235, 235, 240)
            d.rectangle((cx - 22, cy - 10, cx - 10, cy + 10), fill=c)
            d.polygon([(cx - 10, cy - 10), (cx + 6, cy - 24), (cx + 6, cy + 24), (cx - 10, cy + 10)], fill=c)
            for r in (14, 24):
                d.arc((cx + 2 - r, cy - r, cx + 2 + r, cy + r), -45, 45, fill=c, width=4)
        mitte_x = cx - d.textlength(nm, font=font(22)) / 2
        d.text((mitte_x, cy + 60), nm, font=font(22), fill=(225, 228, 236))
    if not ende:
        knopf(d, W / 2, 1010, 62, (232, 52, 46), "hoerer")
    im.save(os.path.join(A, "handy_beendet.png" if ende else "handy_gespraech.png"))


def verpasst():
    im = sperr("08:23")
    mitteilung(im, 360, "Verpasster Anruf", "08:23", neu=True)
    im.save(os.path.join(A, "handy_verpasst.png"))


def b02():
    """B: Regel 12 kommt trotzdem, gleich nach dem Wegdrücken."""
    im = sperr("08:24")
    y = mitteilung(im, 360, SUB["b02"], "08:24", n=12, neu=True)
    y = mitteilung(im, y, "Wegdrücken bringt nichts.", "08:24", neu=True)
    mitteilung(im, y, "Verpasster Anruf", "08:23")
    im.save(os.path.join(A, "handy_b02.png"))


def r13(zweig):
    """Regel 13 von Finns eigener Nummer, darunter die alten Regeln der unbekannten Nummer."""
    im = sperr("08:25")
    y = mitteilung(im, 360, SUB["r13"], "08:25", absender=ICH, n=13, neu=True)
    if zweig == "B":
        y = mitteilung(im, y, SUB["b02"], "08:24", n=12)
    for n, text, zeit in ALT:
        if y > H - 200:
            break
        y = mitteilung(im, y, text, zeit, n=n)
    im.save(os.path.join(A, f"handy_r13_{zweig.lower()}.png"))


def chat(text, status=None, tippen=True):
    """Nachrichten-App: Unterhaltung mit FINN (ICH). tippen: Text steht im Eingabefeld (Tastatur offen),
    sonst als gesendete Blase mit Status darunter."""
    im = Image.new("RGB", (W, H), (246, 246, 249))
    d = ImageDraw.Draw(im)
    leiste(d, hell=False, uhr="08:25")
    d.rectangle((0, 60, W, 200), fill=(238, 238, 243))
    d.ellipse((W / 2 - 40, 70, W / 2 + 40, 150), fill=ICH[2])
    mitte(d, 80, "F", font(52), (255, 255, 255))
    mitte(d, 156, "FINN (ICH) ›", font(26), (30, 30, 36))
    d.text((30, 112), "‹", font=font(48), fill=(52, 120, 246))
    f_t = font(30)
    if tippen:
        # Tastatur unten, Eingabefeld darüber
        d.rectangle((0, 760, W, H), fill=(210, 213, 220))
        reihen = ("QWERTZUIOPÜ", "ASDFGHJKLÖÄ", "YXCVBNM")
        for r, reihe in enumerate(reihen):
            bw = (W - 20) / 11
            x0 = 10 + (11 - len(reihe)) * bw / 2
            for k, ch in enumerate(reihe):
                x = x0 + k * bw
                d.rounded_rectangle((x + 3, 790 + r * 92, x + bw - 3, 790 + r * 92 + 78), 8, fill=(252, 252, 254))
                d.text((x + bw / 2 - d.textlength(ch, font=font(26)) / 2, 808 + r * 92), ch, font=font(26),
                       fill=(30, 30, 36))
        d.rounded_rectangle((120, 1070, W - 120, 1140), 8, fill=(252, 252, 254))
        lines = wrap(d, text + "|", f_t, W - 150)
        h = 30 + 40 * len(lines)
        d.rounded_rectangle((20, 740 - h, W - 90, 740), 26, fill=(255, 255, 255), outline=(200, 200, 210), width=2)
        for k, ln in enumerate(lines):
            d.text((42, 740 - h + 14 + 40 * k), ln, font=f_t, fill=(20, 20, 25))
        d.ellipse((W - 78, 680, W - 22, 736), fill=(52, 120, 246))
        d.polygon([(W - 50, 692), (W - 34, 712), (W - 44, 712), (W - 44, 726), (W - 56, 726), (W - 56, 712),
                   (W - 66, 712)], fill=(255, 255, 255))
    else:
        lines = wrap(d, text, f_t, W - 170)
        h = 34 + 40 * len(lines)
        y = 300                     # weit oben: der Daumen liegt rechts in der unteren Hälfte
        d.rounded_rectangle((110, y, W - 24, y + h), 30, fill=(52, 120, 246))
        for k, ln in enumerate(lines):
            d.text((134, y + 16 + 40 * k), ln, font=f_t, fill=(255, 255, 255))
        if status == "zugestellt":  # mittig und groß, damit „07:42“ neben dem Daumen lesbar bleibt
            s1, s2 = "Zugestellt ", "07:42"
            f_s = font(42)
            w1 = d.textlength(s1, font=f_s)
            x = (W - w1 - d.textlength(s2, font=f_s)) / 2
            d.text((x, y + h + 22), s1, font=f_s, fill=(90, 90, 100))
            d.text((x + w1, y + h + 22), s2, font=f_s, fill=(230, 40, 40))
        else:
            s = "Wird gesendet…" if status == "senden" else "Gesendet"
            d.text(((W - d.textlength(s, font=font(32))) / 2, y + h + 24), s, font=font(32), fill=(120, 120, 130))
    return im


def main():
    anruf()
    gespraech(False)
    gespraech(True)
    verpasst()
    b02()
    for z in ("A", "B"):
        r13(z)
    voll = f"Regel 1: {REGEL_1}"
    for name, n in (("r1_a", 9), ("r1_b", 21), ("r1_c", len(voll))):
        chat(voll[:n]).save(os.path.join(A, f"handy_{name}.png"))
    chat(voll, "gesendet", tippen=False).save(os.path.join(A, "handy_r1_gesendet.png"))
    chat(voll, "zugestellt", tippen=False).save(os.path.join(A, "handy_r1_zugestellt.png"))
    print("Handy-Bildschirme fertig")


if __name__ == "__main__":
    main()
