"""Schnitt „Drei Könige ausgeraubt“: Schild, Sprechblase, DING DONG, KLING, Farbe."""
from grafik import *                                        # noqa: F401,F403
from grafik import _bis

NAME = "so_high_drei_koenige_ohne_musik.mp4"
ZIFFERN = {"siebenunddreißig": "37", "zwanzig": "20"}
SCHILD_ART = {                                              # Text -> (Bild, dx, y-Mitte, Winkel)
    "888 STUNDEN": (lambda t: pille(t, 74, WEISS, DUNKEL, icon_uhr), 0, 366, -3.0)}
CAP_Y_AB = {"02d_krone": (0.0, 520), "02f_kasse": (0.0, 1008), "03b_hinhalten": (0.0, 640), "04b_konto": (0.0, 470),      # Gesichter, Aufschrift der Kasse,
            "05a_weinen": (0.0, 640), "06b_wlan": (0.0, 560)}                                                             # Handy und Kreideschrift bleiben frei
# Standbild fürs Titelbild: werkzeug/titel.sh koenige 01a_high:1.0 "0.02,-4.0,1.3,-0.08,-1.2,1.6,24"
TITELBILD = dict(t=1.0, zeilen=(("3 KÖNIGE", 210, WEISS), ("AUSGERAUBT", 158, GELB)), runter=150)

_l = LINE["k01"]
blase_dazu(_l["start"] - 0.05, _bis(_l["start"], _l["end"] + 0.3), "Das ist für arme Kinder!", ["arme", "Kinder!"], W / 2, 330, "mitte", size=86, breite=760)


def grade(a, shot, t):
    """Abendrot draußen, warmes Licht aus dem Flur."""
    grau = a.mean(axis=2, keepdims=True)
    a = grau + (a - grau) * 1.13
    a = a * np.array([1.06, 1.02, 1.00], dtype=np.float32) + np.array([4, 2, 3], dtype=np.float32)
    return a * vignette(0.22)


_DING = text_bild("DING DONG!", 132, (255, 214, 74), stroke=14)
_KLING = text_bild("KLING!", 150, (255, 224, 96), stroke=14)


def darueber(img, t, shot, fdir):
    i, u = shot["id"], t - shot["t0"]
    if i == "02b_klingelt":
        k = t - WT("p02", 5)
        if 0 <= k < 0.75:
            legen(img, _DING, W / 2 - 40, 350, sc=0.74 + 0.32 * ease(k / 0.08), rot=-6 + 3 * math.sin(40 * k), al=min(1.0, (0.75 - k) / 0.12))
    if i == "03d_nimmt":
        k = t - WT("p03", 15)
        if 0 <= k < 0.7:
            legen(img, _KLING, 300, 400, sc=0.74 + 0.30 * ease(k / 0.08), rot=-9, al=min(1.0, (0.7 - k) / 0.12))
