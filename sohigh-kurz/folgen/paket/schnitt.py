"""Schnitt „Selbst verschickt“: Schild, Sprechblasen, PIEP und RUMMS, Farbe."""
from grafik import *                                        # noqa: F401,F403
from grafik import _bis

NAME = "so_high_selbst_verschickt_ohne_musik.mp4"
ZIFFERN = {"sechsunddreißig": "36", "hundertvierzig": "140", "neunundneunzig": "99", "sechs": "6"}
SCHILD_ART = {                                              # Text -> (Bild, dx, y-Mitte, Winkel)
    "864 STUNDEN": (lambda t: pille(t, 74, WEISS, DUNKEL, icon_uhr), 0, 366, -3.0)}
OHNE = {("p04", 6)}                                         # „zerbrechlich“ steht groß auf dem Karton
CAP_X_AB = {"02c_paket": 690}                              # links steht der Aufsteller mit dem Preis
# Standbild fürs Titelbild: werkzeug/titel.sh paket 01a_high:0.9 "-0.47,-5.8,1.3,-0.52,-4.3,2.5,28"
TITELBILD = dict(t=0.9, zeilen=(("SELBST", 200, WEISS), ("VERSCHICKT", 170, GELB)), runter=130)

_l = LINE["o01"]
blase_dazu(_l["start"] - 0.05, _bis(_l["start"], _l["end"] + 0.15), "Haben Sie ein Paket für mich?", ["Paket"], W / 2 - 20, 366, "mitte", size=86, breite=800)
_l = LINE["n01"]
blase_dazu(_l["start"] - 0.04, _l["end"] + 0.42, "Nö.", ["Nö."], W / 2 - 250, 400, "rechts", size=150, breite=420)


def grade(a, shot, t):
    """Laden und Hausflur warm, Paketzentrum hell und kühl."""
    grau = a.mean(axis=2, keepdims=True)
    a = grau + (a - grau) * 1.12
    if shot["set"] == "zentrum":
        a = a * np.array([1.02, 1.03, 1.05], dtype=np.float32) + np.array([3, 3, 4], dtype=np.float32)
    else:
        a = a * np.array([1.06, 1.04, 0.99], dtype=np.float32) + np.array([5, 3, 1], dtype=np.float32)
    return a * vignette(0.22)


_PIEP = text_bild("PIEP!", 150, (255, 92, 76), stroke=14)
_RUMMS = text_bild("RUMMS!", 170, (255, 170, 60), stroke=15)
_KLIRR = text_bild("KLIRR!", 140, (92, 224, 255), stroke=14)


def darueber(img, t, shot, fdir):
    i, u = shot["id"], t - shot["t0"]
    if i == "01b_scan" and t >= WT("p01", 9):
        k = t - WT("p01", 9)
        if k < 0.55:
            legen(img, _PIEP, 720, 470, sc=0.72 + 0.34 * ease(k / 0.08), rot=7, al=min(1.0, (0.55 - k) / 0.10))
    if i == "04e_werfen":
        k = u - (min(shot["t1"] - shot["t0"] - 0.22, WT("p04", 10) - 0.02 - shot["t0"] + 0.46))
        if k >= 0:
            legen(img, _KLIRR, 690, 420, sc=0.72 + 0.34 * ease(k / 0.08), rot=-7)
    if i == "07_noe":
        k = t - (LINE["n01"]["end"] + 0.42)
        if k >= 0:
            legen(img, _RUMMS, W / 2 - 30 + 10 * math.sin(70 * k) * max(0, 1 - k / 0.4), 400, sc=0.70 + 0.40 * ease(k / 0.10), rot=-5)
