"""Schnitt „Oma umgetauscht“: was nur diese Folge braucht (Sprechblasen, Schilder, Farbe, BLA BLA BLA, PIEP)."""
from grafik import *                                        # noqa: F401,F403
from grafik import _bis

NAME = "so_high_oma_umgetauscht_ohne_musik.mp4"
ZIFFERN = {"dreiunddreißig": "33", "vierzig": "40", "dreißig": "30", "achtundzwanzig": "28", "zwölf": "12"}
SCHILD_ART = {                                              # Text -> (Bild, dx, y-Mitte, Winkel)
    "792 STUNDEN": (lambda t: pille(t, 74, WEISS, DUNKEL, icon_uhr), 0, 366, -3.0),
    "+12 €": (lambda t: pille(t, 104, WEISS, GRUEN, icon_euro), 0, 400, -5.0)}

OHNE = {("p04", 3), ("p04", 4), ("p04", 5)}                 # „40 € Gutschein“ steht groß auf dem Gutschein
CAP_X_AB = {"06a_hastdu": 735, "06b_gutschein": 715}        # Kassenzettel und Gutschein bleiben frei
TITELBILD = dict(t=1.5, zeilen=(("OMA", 210, WEISS), ("UMGETAUSCHT", 150, GELB)), runter=170)

_l = LINE["v01"]
blase_dazu(_l["start"] - 0.05, _bis(_l["start"], _l["end"] + 0.4), "Was stimmt denn damit nicht?", ["nicht"], W / 2 + 90, 288, "mitte")
_l = LINE["o01"]
blase_dazu(_l["start"] - 0.05, _bis(_l["start"], _l["end"] + 0.4), "Ich kratze überhaupt nicht!", ["kratze"], W / 2 - 20, 1010, "oben", size=72, breite=620)
_l = LINE["v02"]
blase_dazu(_l["start"] - 0.05, _bis(_l["start"], _l["end"] + 0.5), "Haben Sie den Kassenzettel?", ["Kassenzettel"], W / 2, 288, "mitte")
_l = LINE["o02"]
blase_dazu(_l["start"] - 0.05, _bis(_l["start"], 1e9), "Und Montag bringen wir…", ["Montag"], W / 2, 288, "mitte")
blase_dazu(WT("o02", 4) - 0.04, _bis(WT("o02", 4), 1e9), "…Opa!", ["Opa"], W / 2, 300, "mitte", size=124)


def grade(a, shot, t):
    """Helles, warmes Ladenlicht."""
    grau = a.mean(axis=2, keepdims=True)
    a = grau + (a - grau) * 1.10
    a = a * np.array([1.13, 1.10, 1.07], dtype=np.float32) + np.array([4, 3, 3], dtype=np.float32)
    return a * vignette(0.26)


# Oma redet und redet: BLA fliegt ihr aus dem Mund
_BLA = [text_bild("BLA", s, f, stroke=11) for s, f in ((120, WEISS), (92, GELB), (150, WEISS), (104, WEISS), (134, GELB))]
_T_PIEP = WT("p01", 9)
_PIEP = text_bild("PIEP!", 112, (255, 92, 84), stroke=12)


def darueber(img, t, shot, fdir):
    if "bla" in (shot.get("fx") or []):
        cx, cy = kopf_ort(fdir, shot["id"], "Oma_s", t)
        cy += 70
        k = 0
        while shot["t0"] + 0.05 + 0.17 * k < t:
            u = t - (shot["t0"] + 0.05 + 0.17 * k)
            if u < 1.0:
                wi = math.radians((150, 190, 118, 172, 95, 136)[k % 6])               # zu dir rüber, nie nach unten in den Untertitel
                r = 130 + 470 * ease(u / 0.9)
                legen(img, _BLA[k % 5], cx + r * math.cos(wi), cy - r * 0.85 * math.sin(wi), sc=0.35 + 0.75 * ease(u / 0.35),
                      rot=(12, -9, 6, -14, 9)[k % 5], al=min(1.0, (1.0 - u) / 0.3))
            k += 1
    if shot["id"] == "01b_piep" and 0 <= t - _T_PIEP < 0.55:
        u = t - _T_PIEP
        legen(img, _PIEP, 800, 470, sc=0.6 + 0.5 * ease(u / 0.12), rot=-8, al=min(1.0, (0.55 - u) / 0.15))
