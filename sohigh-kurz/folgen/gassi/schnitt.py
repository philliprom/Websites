"""Schnitt „Mit dem Staubsauger Gassi“: Schild, Sprechblasen, Brummen und Bonk, Farbe."""
from grafik import *                                        # noqa: F401,F403
from grafik import _bis

NAME = "so_high_staubsauger_gassi_ohne_musik.mp4"
ZIFFERN = {"fünfunddreißig": "35", "achtzig": "80"}
SCHILD_ART = {                                              # Text -> (Bild, dx, y-Mitte, Winkel)
    "840 STUNDEN": (lambda t: pille(t, 74, WEISS, DUNKEL, icon_uhr), 0, 366, -3.0)}
CAP_Y_AB = {"01a_high": (0.0, 1040), "04d_handschuh": (0.0, 1030)}                        # unten fährt der Sauger durchs Bild
# Standbild fürs Titelbild: werkzeug/titel.sh gassi 02b_flach:6.75 "-1.48,-1.65,1.0,-1.6,0.25,1.8,31"
TITELBILD = dict(t=0.9, zeilen=(("STAUBSAUGER", 142, WEISS), ("GASSI", 250, GELB)), runter=130)

_l = LINE["f01"]
blase_dazu(_l["start"] - 0.05, _bis(_l["start"], _l["end"] + 0.3), "Was ist das denn für eine Rasse?", ["Rasse?"], W / 2 - 30, 366, "links", size=80, breite=800)
_l = LINE["m01"]
blase_dazu(_l["start"] - 0.05, _bis(_l["start"], _l["end"] + 0.3), "Wo ist denn der Hund?", ["Hund?"], W / 2 - 40, 330, "links", size=86, breite=800)


def grade(a, shot, t):
    """Klarer Wintertag draußen, warmes Licht im Flur."""
    grau = a.mean(axis=2, keepdims=True)
    a = grau + (a - grau) * 1.12
    if shot["set"] == "flur":
        a = a * np.array([1.07, 1.04, 0.99], dtype=np.float32) + np.array([5, 3, 1], dtype=np.float32)
    else:
        a = a * np.array([1.03, 1.03, 1.05], dtype=np.float32) + np.array([2, 2, 4], dtype=np.float32)
    return a * vignette(0.22)


_BRR = text_bild("BRRRRR", 118, (92, 224, 255), stroke=13)
_POFF = text_bild("POFF!", 150, (255, 170, 60), stroke=14)
_BONK = text_bild("BONK!", 150, (255, 92, 76), stroke=14)


def _akku(laedt):
    """Ladeanzeige über dem Dackel: vier von fünf Balken voll, der fünfte blinkt."""
    im = Image.new("RGBA", (470, 230), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((420, 72, 462, 158), radius=14, fill=WEISS, outline=DUNKEL, width=12)
    d.rounded_rectangle((8, 8, 432, 222), radius=40, fill=WEISS, outline=DUNKEL, width=14)
    for k in range(5):
        x = 38 + 74 * k
        d.rounded_rectangle((x, 38, x + 60, 192), radius=12, fill=(46, 204, 92) if k < 4 else ((140, 232, 166) if laedt else (224, 228, 234)))
    return mit_schatten(im)


_AKKU = (_akku(False), _akku(True))


def darueber(img, t, shot, fdir):
    i, u = shot["id"], t - shot["t0"]
    if i == "02c_brummt" and t >= WT("p02", 11):
        k = t - WT("p02", 11)
        legen(img, _BRR, W / 2 + 14 * math.sin(92 * k), 330 + 6 * math.sin(71 * k), sc=0.86 + 0.16 * ease(k / 0.12), rot=-4 + 2.4 * math.sin(83 * k))
    if i == "04c_boeller" and u >= 0.24:
        k = u - 0.24
        legen(img, _POFF, 700, 560, sc=0.72 + 0.36 * ease(k / 0.09), rot=8)
    if i == "06b_rammt":
        k = (u - 0.13) % 0.30                               # im Takt der Stöße
        if u >= 0.13 and int((u - 0.13) / 0.30) < 3 and k < 0.22:
            j = int((u - 0.13) / 0.30)
            legen(img, _BONK, (760, 800, 700)[j], (640, 760, 560)[j], sc=0.70 + 0.34 * ease(k / 0.07), rot=(9, -8, 5)[j], al=min(1.0, (0.22 - k) / 0.06))
    if i == "08b_prozent" and t >= WT("p06", 6) - 0.05:
        k = t - WT("p06", 6) + 0.05
        legen(img, _AKKU[int(k / 0.30) % 2], W / 2 + 30, 440, sc=0.66 + 0.34 * ease(k / 0.10), rot=-4)
