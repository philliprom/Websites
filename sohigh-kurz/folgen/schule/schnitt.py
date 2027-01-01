"""Schnitt „In die Schule eingebrochen“: Schilder, Sprechblasen des Hausmeisters, KLIRR, Alarmblinken, Farbe."""
from grafik import *                                        # noqa: F401,F403
from grafik import _bis

NAME = "so_high_schule_eingebrochen_ohne_musik.mp4"
ZIFFERN = {"vierunddreißig": "34"}
CAP_Y_AB = {"04c_klassenbuch": (0.0, 428)}                  # das Klassenbuch bleibt lesbar
SCHILD_ART = {                                              # Text -> (Bild, dx, y-Mitte, Winkel)
    "816 STUNDEN": (lambda t: pille(t, 74, WEISS, DUNKEL, icon_uhr), 0, 366, -3.0)}
TITELBILD = dict(t=0.9, zeilen=(("IN DIE SCHULE", 138, WEISS), ("EINGEBROCHEN", 142, GELB)), runter=290)

_l = LINE["h01"]
blase_dazu(_l["start"] - 0.05, _bis(_l["start"], _l["end"] + 0.3), "Junge, es ist Sonntag.", ["Sonntag"], W / 2 + 40, 300, "mitte")
_l = LINE["h02"]
blase_dazu(_l["start"] - 0.05, _bis(_l["start"], _l["end"] + 0.3), "Und es sind Ferien.", ["Ferien"], W / 2 + 60, 300, "rechts")
_l = LINE["h03"]
blase_dazu(_l["start"] - 0.05, _bis(_l["start"], _l["end"] + 0.3), "Und deinen Abschluss hast du seit zwei Jahren.", ["Abschluss", "zwei"], W / 2, 300, "mitte", size=74, breite=880)

DRAUSSEN = {"02a_tag34", "02b_sprint", "02c_zu", "02d_fenster", "07b_sitzen"}


def grade(a, shot, t):
    """Klare Wintersonne draußen, warmes Klassenzimmer drinnen; beim Alarm pulsiert ein roter Schein am rechten Rand."""
    grau = a.mean(axis=2, keepdims=True)
    if shot["id"] in DRAUSSEN:
        a = grau + (a - grau) * 1.10
        a = a * np.array([1.05, 1.06, 1.08], dtype=np.float32) + np.array([2, 2, 4], dtype=np.float32)
        return a * vignette(0.22)
    a = grau + (a - grau) * 1.10
    a = a * np.array([1.07, 1.05, 1.02], dtype=np.float32) + np.array([4, 3, 2], dtype=np.float32)
    if shot["id"] == "03_alarm":
        p = 0.5 + 0.5 * math.sin(2 * math.pi * 1.6 * (t - shot["t0"]) + 1.0)
        a = a + _SCHEIN * (10 + 46 * p)
    return a * vignette(0.24)


def _schein():
    """Weicher roter Schein um die Alarmleuchte (oben rechts)."""
    y, x = np.mgrid[0:H, 0:W].astype(np.float32)
    d = np.sqrt(((x - 790) / 330) ** 2 + ((y - 690) / 330) ** 2)
    m = np.clip(1 - d, 0, 1) ** 1.6
    return np.stack([m, m * 0.12, m * 0.08], axis=2)


_SCHEIN = _schein()
_KLIRR = text_bild("KLIRR!", 150, (150, 214, 255), stroke=14)
_RING = text_bild("RRRING!", 108, (255, 96, 84), stroke=12)


def darueber(img, t, shot, fdir):
    if shot["id"] == "01a_high" and t < 0.62:
        legen(img, _KLIRR, 300, 380, sc=0.75 + 0.35 * ease(t / 0.10), rot=-11, al=min(1.0, (0.62 - t) / 0.16))
    if shot["id"] == "03_alarm":
        u = t - shot["t0"]
        legen(img, _RING, 300 + 5 * math.sin(60 * u), 470 + 4 * math.cos(71 * u), sc=0.7 + 0.35 * ease(u / 0.12), rot=-8 + 2.5 * math.sin(44 * u),
              al=min(1.0, max(0.0, (shot["t1"] - t) / 0.12)))
