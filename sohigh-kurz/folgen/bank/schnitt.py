"""Schnitt „Aus Versehen eine Bank überfallen“: Schild, Sprechblase, UFF, Farbe, Blaulicht-Schein."""
from grafik import *                                        # noqa: F401,F403
from grafik import _bis

NAME = "so_high_bank_ueberfallen_ohne_musik.mp4"
ZIFFERN = {"sechsunddreißig": "36", "zwölf": "12", "zehn": "10"}
SCHILD_ART = {                                              # Text -> (Bild, dx, y-Mitte, Winkel)
    "864 STUNDEN": (lambda t: pille(t, 74, WEISS, DUNKEL, icon_uhr), 0, 366, -3.0)}
# Standbild fürs Titelbild: werkzeug/titel.sh bank 01a_high:1.0 "0.05,-1.5,1.0,0.05,0.3,2.09,24"
TITELBILD = dict(t=1.0, zeilen=(("BANK", 300, WEISS), ("ÜBERFALLEN", 156, GELB)), runter=130)

_l = LINE["b01"]
blase_dazu(_l["start"] - 0.05, _bis(_l["start"], _l["end"] + 0.3), "Hier, nehmen Sie alles!", ["alles!"], W / 2 - 50, 340, (236, 262), size=86, breite=800)


def grade(a, shot, t):
    """Schalterhalle warm, draußen klarer Frosttag."""
    grau = a.mean(axis=2, keepdims=True)
    a = grau + (a - grau) * 1.12
    if shot["set"] == "strasse":
        a = a * np.array([1.00, 1.03, 1.08], dtype=np.float32) + np.array([1, 2, 6], dtype=np.float32)
    else:
        a = a * np.array([1.05, 1.03, 0.99], dtype=np.float32) + np.array([4, 3, 1], dtype=np.float32)
    return a * vignette(0.22)


_UFF = text_bild("UFF!", 160, (255, 170, 60), stroke=14)
_BRR = text_bild("KLAPPER KLAPPER", 84, (160, 226, 255), stroke=11)


def darueber(img, t, shot, fdir):
    i, u = shot["id"], t - shot["t0"]
    if i == "02b_minus":
        legen(img, _BRR, W / 2 - 40 + 9 * math.sin(80 * u), 340 + 5 * math.sin(63 * u), sc=0.90 + 0.06 * math.sin(40 * u), rot=-4 + 1.6 * math.sin(71 * u))
    if i == "06b_sack":
        k = t - (WT("p05", 4) + 0.10)
        if k >= 0:
            legen(img, _UFF, 730, 470, sc=0.70 + 0.36 * ease(k / 0.08), rot=8)
