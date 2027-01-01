"""Schnitt „Familie aus den Flammen gerettet“: Schild, KLIRR, Schnarch-Zzz, Blaulicht, Sprechblase, Farbe."""
from grafik import *                                        # noqa: F401,F403
from grafik import _bis

NAME = "so_high_familie_gerettet_ohne_musik.mp4"
ZIFFERN = {"vierunddreißig": "34", "zwölf": "12"}
SCHILD_ART = {                                              # Text -> (Bild, dx, y-Mitte, Winkel)
    "816 STUNDEN": (lambda t: pille(t, 74, WEISS, DUNKEL, icon_uhr), 0, 366, -3.0)}
TITELBILD = dict(t=4.4, zeilen=(("FAMILIE", 190, WEISS), ("GERETTET", 172, GELB)), runter=175)

_l = LINE["v01"]
blase_dazu(_l["start"] - 0.05, _bis(_l["start"], 1e9), "Hey! Ich guck das noch!", ["guck", "noch!"], W / 2, 320, "mitte", size=86, breite=820)

GARTEN = {"01a_high", "01b_oma", "01c_gerettet", "03b_oma", "03c_dackel", "03d_schnee", "04a_feuerwehr", "07a_hey"}
BLAULICHT = {"04a_feuerwehr": (850, 620), "07a_hey": (880, 560)}


def grade(a, shot, t):
    """Garten in der blauen Stunde, Wohnzimmer im Feuerschein (flackert leicht), unter Wasser kühler. Blaulicht als weicher Schein."""
    grau = a.mean(axis=2, keepdims=True)
    i = shot["id"]
    if i in GARTEN:
        a = grau + (a - grau) * 1.14
        a = a * np.array([1.02, 1.05, 1.13], dtype=np.float32) + np.array([3, 3, 7], dtype=np.float32)
        if i in BLAULICHT:
            p = max(0.0, math.sin(2 * math.pi * 1.5 * (t - shot["t0"]))) ** 2
            a = a + _BLAU[i] * (46 * p)
        return a * vignette(0.28)
    a = grau + (a - grau) * 1.10
    f = 1.0 + 0.012 * math.sin(2 * math.pi * 3.1 * t) + 0.008 * math.sin(2 * math.pi * 5.3 * t + 1)
    if i[:2] in ("05", "06"):
        a = a * np.array([1.05, 1.07, 1.08], dtype=np.float32) + np.array([3, 4, 5], dtype=np.float32)
    else:
        a = a * np.array([1.13 * f, 1.07 * f, 1.00], dtype=np.float32) + np.array([5, 3, 1], dtype=np.float32)
    return a * vignette(0.26)


def _schein(cx, cy, r=420):
    y, x = np.mgrid[0:H, 0:W].astype(np.float32)
    m = np.clip(1 - np.sqrt(((x - cx) / r) ** 2 + ((y - cy) / r) ** 2), 0, 1) ** 1.6
    return np.stack([m * 0.15, m * 0.45, m], axis=2)


_BLAU = {k: _schein(*v) for k, v in BLAULICHT.items()}
_KLIRR = text_bild("KLIRR!", 140, (150, 214, 255), stroke=14)
_Z = [text_bild("Z", g, (255, 255, 255), stroke=11) for g in (92, 76, 62)]
_KLICK = text_bild("KLICK.", 112, (255, 255, 255), stroke=12)
ZZZ = {"02c_papa": (430, 520, 1), "03d_schnee": (430, 560, 1)}      # Startpunkt der Z (neben Papas Kopf), Richtung


def darueber(img, t, shot, fdir):
    i, u = shot["id"], t - shot["t0"]
    if i == "04b_fenster" and u < 0.55:
        legen(img, _KLIRR, 320, 400, sc=0.75 + 0.35 * ease(u / 0.10), rot=-10, al=min(1.0, (0.55 - u) / 0.14))
    if i in ZZZ:
        x0, y0, s_ = ZZZ[i]
        for j in range(3):
            v = (u + 0.25 - 0.34 * j) % 1.1 / 1.1
            if u + 0.25 - 0.34 * j < 0:
                continue
            legen(img, _Z[j], x0 + s_ * (26 * math.sin(5 * v + j) + 70 * v), y0 - 210 * v, sc=0.55 + 0.6 * v, rot=-10 + 20 * math.sin(4 * v + j), al=min(1.0, 4 * v) * min(1.0, (1 - v) * 3))
    if i == "06b_aus":
        k = t - WT("p06", 10)
        if 0 <= k < 0.7:
            legen(img, _KLICK, 690, 470, sc=0.7 + 0.35 * ease(k / 0.10), rot=7, al=min(1.0, (0.7 - k) / 0.15))
