"""KI-Bilder fertig machen: auf 9:16 schneiden, als JPG speichern, Tiefe schätzen (Depth-Anything-V2-Small, Apache-2.0).

  python fertig.py <ordner mit roh/*.png> <tiefenmodell>     -> bilder/fertig/<name>.jpg und <name>_t.png (hell = nah)
Dateiname roh/<name>_<seed>.png; gibt es mehrere, gewinnt der Eintrag in WAHL, sonst die neueste.
"""
import glob
import os
import sys

import cv2
import numpy as np
import torch
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
NAMEN = {}
WAHL = {"verband": 12, "nacht": 12, "bonbons": 12, "schuh": 12}


# ---------------------------------------------------------------- Retuschen (Bildpunkte im Rohbild)
def _maske(form, ecken, weich):
    m = np.zeros(form[:2], np.float32)
    cv2.fillPoly(m, [np.int32(ecken)], 1.0, cv2.LINE_AA)
    return cv2.GaussianBlur(m, (0, 0), weich)[..., None]


def _setze(a, stueck, maske, x, y):
    """Stück mit weicher Maske an (x, y) einsetzen, am Bildrand beschnitten."""
    h, w = maske.shape[:2]
    x0, y0, x1, y1 = max(0, x), max(0, y), min(a.shape[1], x + w), min(a.shape[0], y + h)
    s, m = stueck[y0 - y:y1 - y, x0 - x:x1 - x], maske[y0 - y:y1 - y, x0 - x:x1 - x]
    a[y0:y1, x0:x1] = a[y0:y1, x0:x1] * (1 - m) + s * m


def vier_motoren(im):
    """Die Unglücksmaschine hatte vier Propeller, das Bild nur zwei: beide Triebwerke weiter außen verkleinert wiederholen."""
    a = np.asarray(im, np.float32).copy()
    for x, neu in ((344, 283), (477, 541)):
        s = a[572:624, x - 24:x + 24].copy()
        m = np.zeros(s.shape[:2], np.float32)
        cv2.ellipse(m, (24, 30), (14, 18), 0, 0, 360, 1.0, -1, cv2.LINE_AA)
        g = .88
        s, m = (cv2.resize(q_, None, fx=g, fy=g, interpolation=cv2.INTER_AREA) for q_ in (s, cv2.GaussianBlur(m, (0, 0), 1.6)))
        _setze(a, s, m[..., None], neu - s.shape[1] // 2, 572 + 2)
    return Image.fromarray(a.clip(0, 255).astype(np.uint8))


def blond(im):
    """Das Mädchen hat in allen anderen Bildern lange blonde Haare."""
    a = np.asarray(im, np.float32).copy()
    m = _maske(a.shape, [(352, 835), (366, 842), (374, 862), (378, 885), (378, 900), (368, 908), (350, 909), (334, 906), (324, 896), (330, 870), (335, 850), (343, 838)], 1.6)
    g = a.mean(2, keepdims=True)
    hell = 38 + 150 * (np.clip(g, 0, 90) / 90) ** .55
    r = np.random.default_rng(4)                                                          # Strähnen: fallen vom Scheitel nach außen
    y, x = np.mgrid[0:a.shape[0], 0:a.shape[1]].astype(np.float32)
    faecher = (x - 353) / np.clip(1 + (y - 838) * .012, 1, 2) * 3.2 + 2.0 * np.sin(y * .11 + x * .05)
    n = np.interp(faecher, np.arange(-120, 121), r.normal(0, 1, 241))[..., None]
    hell = hell * np.clip(1.02 + .30 * n - .25 * np.clip((y[..., None] - 838) / 70, 0, 1), .35, 1.7)
    a = a * (1 - m) + hell * np.array([1.0, .84, .60], np.float32) * m
    return Image.fromarray(a.clip(0, 255).astype(np.uint8))


def blatt_davor(im):
    """Beine und Hose des Liegenden verschwinden: Schatten, davor das große Blatt von rechts, gespiegelt."""
    a = np.asarray(im, np.float32).copy()
    ecken = np.array([(625, 995), (635, 1025), (682, 1045), (685, 1080), (655, 1095), (660, 1130), (625, 1170), (615, 1215), (575, 1248), (452, 1248), (452, 1180), (430, 1160), (440, 1105), (465, 1070),
                      (500, 1040), (545, 1025), (585, 1040), (590, 1015)])
    s, m = a[985:1248, 420:695].copy(), _maske(a.shape, ecken, 1.5)[985:1248, 420:695]
    a *= 1 - .93 * _maske(a.shape, [(322, 1035), (380, 1035), (425, 1100), (470, 1248), (225, 1248), (285, 1100)], 9)
    g = 1.16
    s, m = (cv2.resize(cv2.flip(q_, 1), None, fx=g, fy=g, interpolation=cv2.INTER_LINEAR) for q_ in (s, m))
    _setze(a, s * .92, m[..., None], 205, 985)
    return Image.fromarray(a.clip(0, 255).astype(np.uint8))


def eigene_tragflaeche(im):
    """Vor dem Fenster flog ein ganzes zweites Flugzeug. Stattdessen: die eigene Tragfläche mit zwei Triebwerken, vom Fensterplatz aus
    gesehen (raum/film.py tragflaeche), hinter denselben Regentropfen."""
    a = np.asarray(im, np.float32).copy()
    o, u = 548, 738                                                                       # Zeilen mit dem fremden Flugzeug: Himmel von oben und unten hineinziehen
    n = u - o
    w = (np.arange(n) / n)[:, None, None].astype(np.float32)
    w = w * w * (3 - 2 * w)
    oben, unten = a[o - n:o][::-1], a[u:u + n][::-1]
    a[o:u, 96:590] = (oben * (1 - w) + unten * w)[:, 96:590]
    a[o:u, 536:586] = a[o:u, 486:536][:, ::-1]                                            # dort lag gespiegelter Fensterrahmen
    oeffnung = _maske(a.shape, [(150, 300), (190, 258), (250, 240), (440, 252), (520, 290), (566, 360), (584, 450), (584, 760), (570, 830), (530, 885), (460, 908), (250, 920), (170, 890), (120, 820), (102, 720),
                                (100, 480), (112, 390)], 1.2)
    f = cv2.imread(os.path.join(HERE, "..", "raum", "film", "tragflaeche_000.png"), cv2.IMREAD_UNCHANGED).astype(np.float32)
    f = cv2.resize(f, (500, 706), interpolation=cv2.INTER_AREA)
    f, al = f[..., 2::-1], f[..., 3:] / 255
    g = 255 * (f.mean(2, keepdims=True) / 255) ** 1.5 * .90 * np.array([.94, .98, 1.06], np.float32)
    x, y = 92, 262
    v = np.zeros_like(a)
    m = np.zeros((*a.shape[:2], 1), np.float32)
    v[y:y + 706, x:x + 500], m[y:y + 706, x:x + 500] = g, al
    tropfen = a - cv2.GaussianBlur(a, (0, 0), 7)                                          # Tropfen und Schlieren auf der Scheibe liegen davor
    v += np.clip(tropfen, -22, 26) * .55
    m = m * oeffnung
    return Image.fromarray((a * (1 - m) + v * m).clip(0, 255).astype(np.uint8))


def zwei_arme(im):
    """Hinter dem Kopf des Kindes zeigte eine dritte Hand nach oben: mit dem unscharfen Hintergrund daneben überdeckt."""
    a = np.asarray(im, np.float32).copy()
    P = [(505, 420), (512, 370), (560, 296), (600, 255), (650, 250), (672, 305), (660, 390), (610, 475), (566, 490), (552, 545), (536, 560), (528, 500), (522, 450)]
    m = _maske(a.shape, [(190 + x / 5, 520 + y / 5) for x, y in P], 1.0)
    v = np.roll(a, -36, axis=1)                                                           # 36 Punkte weiter rechts liegt derselbe Dunst und dieselbe Uferlinie
    return Image.fromarray((a * (1 - m) + v * m).clip(0, 255).astype(np.uint8))


def _kleid_ruhig(a, ecken, k=21, stark=.92):
    """Dunkle Flecken und harte Schatten auf dem hellen Kleid ausgleichen: Es bleibt schmutzig und faltig, aber ohne Muster."""
    m0 = _maske(a.shape, ecken, .8)
    hell = cv2.morphologyEx(a, cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (k, k)))
    mittel = lambda b, s: cv2.GaussianBlur(b * m0, (0, 0), s) / np.maximum(cv2.GaussianBlur(m0, (0, 0), s)[..., None], 1e-3)     # nur über den Stoff gemittelt
    neu = mittel(hell, 42) * .90 + (hell - mittel(hell, 11)) * .55 + (a - cv2.GaussianBlur(a, (0, 0), 3)) * .5
    m = _maske(a.shape, ecken, 3) * stark
    return a * (1 - m) + neu * m


def _langes_haar(a, ecken, scheitel, alt_bis, neu_bis, seed=4, breit=1.0):
    """Dunkles, kürzeres Haar wird lang und blond; Strähnen fallen vom Scheitel nach außen."""
    m = _maske(a.shape, ecken, 1.8)
    g = cv2.GaussianBlur(a.mean(2), (0, 0), .8)[..., None]
    y, x = np.mgrid[0:a.shape[0], 0:a.shape[1]].astype(np.float32)
    sx, sy = scheitel
    unten = np.clip((y - alt_bis) / 12, 0, 1)[..., None]                                  # unterhalb der alten Spitzen liegt Stoff: dort nur neue Strähnen
    hell = (48 + 128 * (np.clip(g, 0, 90) / 90) ** .5) * (1 - unten) + 118 * unten
    faecher = (x - sx) / np.clip(1 + (y - sy) * .008, 1, 2) / breit + 1.5 * np.sin(y * .040 + x * .030)
    r = np.random.default_rng(seed)
    n = sum(s * np.interp(faecher * f, np.arange(-300, 301), r.normal(0, 1, 601)) for f, s in ((.35, .6), (1.1, .5), (2.6, .35)))[..., None]
    hell = hell * np.clip(1.0 + .22 * n - .22 * np.clip((y[..., None] - sy) / max(neu_bis - sy, 1), 0, 1), .35, 1.7)
    return a * (1 - m) + hell * np.array([1.0, .85, .62], np.float32) * m


def waten(im):
    """Langes blondes Haar wie in den anderen Bildern, ruhigeres Kleid, das Wasser steht bis über die Knöchel."""
    a = np.asarray(im, np.float32).copy()
    a = _kleid_ruhig(a, [(332, 664), (384, 664), (390, 700), (396, 760), (406, 830), (409, 890), (306, 890), (309, 830), (322, 760), (326, 700)])
    m = _maske(a.shape, [(336, 985), (350, 981), (376, 981), (390, 986), (394, 1000), (384, 1016), (342, 1016), (332, 1000)], 2.4)
    a = a * (1 - m) + np.roll(a, -46, axis=1) * m
    a = _langes_haar(a, [(352, 561), (366, 560), (378, 568), (388, 588), (391, 612), (394, 640), (392, 668), (386, 690), (378, 702), (370, 696), (360, 706), (350, 697), (342, 703), (332, 690), (325, 668), (323, 640),
                         (330, 610), (334, 586), (342, 569)], (360, 562), 652, 704)
    return Image.fromarray(a.clip(0, 255).astype(np.uint8))


def _ohne_schrift(a, felder, k=15):
    """Schriftzeichen auf Geräten ausblenden: weicher Median der Umgebung."""
    glatt = cv2.medianBlur(a.clip(0, 255).astype(np.uint8), k).astype(np.float32)
    m = sum(_maske(a.shape, e, 1.5) for e in felder).clip(0, 1)
    return a * (1 - m) + cv2.GaussianBlur(glatt, (0, 0), 1.2) * m


def motor_ohne_schrift(im):
    a = np.asarray(im, np.float32).copy()
    a = _ohne_schrift(a, [[(78, 588), (106, 588), (106, 614), (76, 614)], [(100, 612), (194, 622), (196, 646), (98, 638)]], 17)
    return Image.fromarray(a.clip(0, 255).astype(np.uint8))


def maedchen_in_der_tuer(im):
    """In der Tür stand der Umriss eines Mannes. Jetzt: ein schmales Mädchen mit langen Haaren und Kleid, vor demselben Licht."""
    a = np.asarray(im, np.float32).copy()
    x0, y0, k = 330, 570, 5                                                               # gezeichnet in fünffacher Größe
    w, h = 180, 220

    def feld(polys, linien=()):
        m = np.zeros((h * k, w * k), np.float32)
        for q in polys:
            cv2.fillPoly(m, [np.int32(q)], 1.0, cv2.LINE_AA)
        for q, d in linien:
            cv2.polylines(m, [np.int32(q)], False, 1.0, d, cv2.LINE_AA)
        return cv2.resize(m, (w, h), interpolation=cv2.INTER_AREA)

    hut = feld([[(130, 1010), (190, 960), (195, 880), (225, 825), (293, 812), (303, 742), (340, 700), (385, 675), (430, 660), (480, 656), (530, 675), (570, 710), (592, 760), (612, 828), (680, 850), (760, 885), (780, 920), (780, 1100), (130, 1100)]])
    alt = feld([[(500, 278), (452, 292), (428, 380), (446, 430), (442, 470), (400, 492), (335, 530), (318, 600), (300, 760), (610, 840), (735, 890), (742, 760), (700, 620), (682, 536), (600, 492), (556, 468), (560, 420), (580, 380), (566, 296)]])
    neu = feld([[(500, 300), (472, 305), (450, 326), (442, 366), (438, 410), (430, 460), (421, 520), (417, 575), (430, 604), (450, 590), (470, 612), (500, 598), (528, 614), (552, 592), (572, 604), (584, 575), (579, 520), (570, 460), (562, 410),
                 (558, 366), (550, 326), (528, 305)],
                [(410, 528), (440, 505), (560, 505), (590, 528), (594, 562), (566, 604), (556, 660), (572, 740), (606, 870), (394, 870), (428, 740), (444, 660), (434, 604), (406, 562)]],
               [([(416, 540), (384, 650), (368, 760)], 25), ([(584, 540), (622, 660), (640, 770), (646, 850)], 25)])
    alt = cv2.GaussianBlur(alt, (0, 0), 1.6) * (1 - hut)
    neu = cv2.GaussianBlur(neu, (0, 0), .7) * (1 - cv2.GaussianBlur(hut, (0, 0), .5))
    t = np.linspace(0, 1, h)[:, None, None]
    f = a[y0:y0 + h, x0:x0 + w]
    f = f * (1 - alt[..., None]) + np.array([247, 250, 252], np.float32) * alt[..., None]
    ton = np.array([92, 116, 134], np.float32) * (1 - t) + np.array([150, 172, 186], np.float32) * t
    a[y0:y0 + h, x0:x0 + w] = f * (1 - .94 * neu[..., None]) + ton * .94 * neu[..., None]
    return Image.fromarray(a.clip(0, 255).astype(np.uint8))


def kanister_ohne_schrift(im):
    a = np.asarray(im, np.float32).copy()
    a = _ohne_schrift(a, [[(516, 620), (584, 620), (584, 644), (516, 644)]], 19)
    return Image.fromarray(a.clip(0, 255).astype(np.uint8))


def lampe_ohne_kabel(im):
    a = np.asarray(im, np.uint8).copy(); m = np.zeros(a.shape[:2], np.uint8)
    cv2.polylines(m, [np.int32([(553, 1061), (588, 1073), (637, 1095), (672, 1110), (704, 1121)])], False, 255, 13)
    return Image.fromarray(cv2.inpaint(a, m, 7, cv2.INPAINT_TELEA))


RETUSCHE = dict(hund=lampe_ohne_kabel, kanister=kanister_ohne_schrift, arbeiter=maedchen_in_der_tuer, boot=motor_ohne_schrift, waten=waten, vaterkind=zwei_arme, gewitter=vier_motoren, urwald=blond, aufwachen=blatt_davor, fluegel=eigene_tragflaeche)


def tiefe_von(im, P, M):
    """Nähe 0…1 (hell = nah)."""
    x = P(images=im, return_tensors="pt", size={"height": 924, "width": 518}, keep_aspect_ratio=False)
    with torch.inference_mode():
        d = M(**x).predicted_depth[0].float().numpy()
    a, c = np.percentile(d, 1), np.percentile(d, 99)
    return np.clip((d - a) / max(c - a, 1e-6), 0, 1)


def main():
    roh, modell = sys.argv[1], sys.argv[2]
    ziel = os.path.join(HERE, "fertig")
    os.makedirs(ziel, exist_ok=True)
    from transformers import AutoImageProcessor, AutoModelForDepthEstimation
    torch.set_num_threads(int(os.environ.get("THREADS", 2)))
    P = M = None
    alle = {}
    sys.path.insert(0, os.path.dirname(HERE))
    import plan
    for p in sorted(glob.glob(os.path.join(roh, "*.png")), key=os.path.getmtime):
        n, s = os.path.basename(p)[:-4].rsplit("_", 1)
        if n not in plan.KI or not os.path.getsize(p):                                   # im Schnitt nicht benutzt
            continue
        if n not in WAHL or WAHL[n] == int(s):
            alle[n] = p
    for n, p in alle.items():
        z = os.path.join(ziel, NAMEN.get(n, n))
        if os.path.exists(z + "_t.png") and os.path.getmtime(z + "_t.png") > os.path.getmtime(p):
            continue
        im = Image.open(p).convert("RGB")
        im = RETUSCHE.get(n, lambda q: q)(im)
        if P is None:
            P = AutoImageProcessor.from_pretrained(modell)
            M = AutoModelForDepthEstimation.from_pretrained(modell).eval()
        if n == "dach":                                                                   # Textur für den Sturz: bleibt quadratisch, braucht keine Tiefe
            im.save(z + ".jpg", quality=93)
            continue
        w, h = im.size
        b = min(w, h * 9 / 16)
        im = im.crop((int((w - b) / 2), 0, int((w + b) / 2), h))
        d = tiefe_von(im, P, M)
        Image.fromarray((d * 255).astype(np.uint8)).resize((540, 960), Image.BICUBIC).save(z + "_t.png")
        im.save(z + ".jpg", quality=91)
        print(os.path.basename(z), im.size, flush=True)


if __name__ == "__main__":
    main()
