"""Schnitt „Einem Fremden das Leben gerettet“: was nur diese Folge braucht (Puls, Schilder, Blasen, Farbe innen/außen, KNACK)."""
from grafik import *                                        # noqa: F401,F403
from grafik import _bis, icon_herz

NAME = "so_high_leben_gerettet_ohne_musik.mp4"
ZIFFERN = {"dreiunddreißig": "33", "acht": "8"}
SCHILD_ART = {                                              # Text -> (Bild, dx, y-Mitte, Winkel)
    "792 STUNDEN": (lambda t: pille(t, 74, WEISS, DUNKEL, icon_uhr), 0, 366, -3.0),
    "−8 °C": (lambda t: pille(t, 104, (38, 104, 214), WEISS, icon_thermo), 0, 380, -4.0)}
TITELBILD = dict(t=1.5, zeilen=(("LEBEN", 210, WEISS), ("GERETTET", 172, GELB)), runter=205, oben="rand")

_t = WT("p02", 14)
blase_dazu(_t - 0.02, _bis(_t, 1e9), "…", [], 215, 290, "mitte", size=130, breite=300)      # über dem Hut: er sagt nichts, nicht du
_l = LINE["k01"]
blase_dazu(_l["start"] - 0.05, _bis(_l["start"], _l["end"] + 0.5), "Hast du unseren Schneemann gesehen?", ["Schneemann"], W / 2, 288, "mitte", size=74, breite=860)

DRAUSSEN = {"02b_garten", "02c_minus8", "02d_blass"}


def grade(a, shot, t):
    """Drinnen warmes Lampenlicht, draußen kühle blaue Stunde."""
    grau = a.mean(axis=2, keepdims=True)
    if shot["id"] in DRAUSSEN:
        a = grau + (a - grau) * 1.16
        a = a * np.array([1.00, 1.05, 1.17], dtype=np.float32) + np.array([2, 3, 8], dtype=np.float32)
        return a * vignette(0.34)
    a = grau + (a - grau) * 1.10
    a = a * np.array([1.15, 1.09, 1.02], dtype=np.float32) + np.array([5, 3, 1], dtype=np.float32)
    return a * vignette(0.28)


# Herzmassage: Puls-Anzeige, die bei jedem Druck zuckt und trotzdem auf null bleibt
_PULS = pille("PULS: 0", 92, (226, 42, 48), WEISS, icon_herz)
_KNACK = text_bild("KNACK!", 128, (255, 158, 40), stroke=13)
FREQ = 2.7


def darueber(img, t, shot, fdir):
    if shot["id"] in ("01a_high", "01b_gerettet"):
        u = (t * FREQ) % 1.0
        legen(img, _PULS, W / 2, 370, sc=1.0 + 0.09 * max(0.0, 1 - u / 0.45), rot=-3)
    if shot["id"] == "07b_moehre" and 0 <= t - shot["t0"] < 0.5:
        u = t - shot["t0"]
        legen(img, _KNACK, 715, 400, sc=0.6 + 0.5 * ease(u / 0.1), rot=-9, al=min(1.0, (0.5 - u) / 0.14))
