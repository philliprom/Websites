"""Schnitt „Papa aus dem Fenster geworfen“: Schild, Sprechblase, PUFF, Farbe."""
from grafik import *                                        # noqa: F401,F403
from grafik import _bis

NAME = "so_high_papa_aus_dem_fenster_ohne_musik.mp4"
ZIFFERN = {"siebenunddreißig": "37", "zwanzig": "20"}
SCHILD_ART = {                                              # Text -> (Bild, dx, y-Mitte, Winkel)
    "888 STUNDEN": (lambda t: pille(t, 74, WEISS, DUNKEL, icon_uhr), 0, 366, -3.0)}
OHNE = {("p05", 12)}                                        # „Schnurrbart“ steht groß auf der Liste
CAP_Y_AB = {"07b_muell": (0.0, 1060)}                       # Aufschrift am Müllwagen bleibt lesbar
# Standbild fürs Titelbild: werkzeug/titel.sh baum 01a_high:0.5 "0.42,-3.75,7.35,0.05,0,10.1,23"
TITELBILD = dict(t=0.5, zeilen=(("PAPA AUS DEM", 132, WEISS), ("FENSTER", 232, GELB)), runter=170)

_l = LINE["m01"]
blase_dazu(_l["start"] - 0.05, _bis(_l["start"], _l["end"] + 0.3), "Wo ist denn Papa?", ["Papa?"], W / 2 - 60, 330, "links", size=92, breite=760)


def grade(a, shot, t):
    """Klarer Wintertag draußen, warmes Licht im Wohnzimmer."""
    grau = a.mean(axis=2, keepdims=True)
    a = grau + (a - grau) * 1.12
    if shot["set"] == "wohnung" and shot["id"] != "02d_fenster":
        a = a * np.array([1.06, 1.03, 0.99], dtype=np.float32) + np.array([4, 3, 1], dtype=np.float32)
    else:
        a = a * np.array([1.03, 1.03, 1.04], dtype=np.float32) + np.array([2, 2, 3], dtype=np.float32)
    return a * vignette(0.22)


_PUFF = text_bild("PUFF!", 176, (226, 240, 255), stroke=16)
_ZACK = text_bild("ZACK!", 190, (255, 214, 74), stroke=16)


def darueber(img, t, shot, fdir):
    i, u = shot["id"], t - shot["t0"]
    if i == "04a_gut" and u < 0.50:
        legen(img, _PUFF, W / 2 - 40, 420, sc=0.70 + 0.36 * ease(u / 0.08), rot=-8, al=min(1.0, (0.50 - u) / 0.12))
    if i == "02e_zack":
        k = t - WT("p02", 13)
        if k >= 0:
            legen(img, _ZACK, W / 2 + 60, 430, sc=0.72 + 0.34 * ease(k / 0.08), rot=9, al=1.0)
