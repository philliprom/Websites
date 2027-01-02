"""Schnitt „Chef gefeuert“: Schild, BAMM, Stempelabdruck auf dem Bildschirm, Sprechblasen, Farbe."""
import os

from PIL import Image

import pfad
from grafik import *                                        # noqa: F401,F403
from grafik import _bis

NAME = "so_high_chef_gefeuert_ohne_musik.mp4"
ZIFFERN = {"fünfunddreißig": "35"}
SCHILD_ART = {                                              # Text -> (Bild, dx, y-Mitte, Winkel)
    "840 STUNDEN": (lambda t: pille(t, 74, WEISS, DUNKEL, icon_uhr), 0, 366, -3.0)}
OHNE = {("p03", 5)}                                         # „gefeuert“ knallt als Stempel aufs Bild
# Standbild fürs Titelbild: werkzeug/titel.sh chef 01b_chef:3.1 "-0.56,2.72,2.08,-0.60,1.5,1.725,25"
TITELBILD = dict(t=3.1, zeilen=(("CHEF", 250, WEISS), ("GEFEUERT", 176, GELB)), runter=150)

_l = LINE["c01"]
blase_dazu(_l["start"] - 0.05, _bis(_l["start"], _l["end"] + 0.3), "Sie sind zu spät!", ["spät!"], 770, 430, "links", size=92, breite=470)
_l = LINE["k01"]
blase_dazu(_l["start"] - 0.05, _bis(_l["start"], _l["end"] + 0.3), "Wer ist das eigentlich?", ["Wer"], 330, 985, "oben", size=76, breite=560)


def grade(a, shot, t):
    """Helles Büro, klare Farben; beim Jubel etwas wärmer."""
    grau = a.mean(axis=2, keepdims=True)
    a = grau + (a - grau) * 1.12
    if shot["id"][:2] in ("05", "06", "08"):
        a = a * np.array([1.08, 1.05, 1.01], dtype=np.float32) + np.array([5, 3, 2], dtype=np.float32)
    else:
        a = a * np.array([1.05, 1.05, 1.05], dtype=np.float32) + np.array([3, 3, 4], dtype=np.float32)
    return a * vignette(0.24)


_BAMM = text_bild("BAMM!", 176, (255, 92, 76), stroke=16)


def _abdruck():
    """Der Stempel trifft die Kamera: GEFEUERT quer über den Bildschirm."""
    im = Image.open(pfad.asset("gefeuert.png")).convert("RGBA")
    b = 940
    im = im.resize((b, int(b * im.height / im.width)), Image.LANCZOS)
    a = im.getchannel("A")
    im.putalpha(a)
    return mit_schatten(im, blur=10, dy=4, alpha=0.35)


_STEMPEL = _abdruck()


def darueber(img, t, shot, fdir):
    i, u = shot["id"], t - shot["t0"]
    if i == "01a_high" and 0.06 <= t < 0.72:
        k = t - 0.06
        legen(img, _BAMM, 384, 470, sc=0.72 + 0.36 * ease(k / 0.09), rot=-10, al=min(1.0, (0.72 - t) / 0.16))
    if i == "04b_stempel":
        k = t - (WT("p03", 5) + 0.24)                        # erst wenn die Platte wieder weg ist
        if k >= 0:
            legen(img, _STEMPEL, W / 2, 1110, sc=1.22 - 0.22 * ease(k / 0.07), rot=-11)
