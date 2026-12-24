"""Schnittplan: welches Bild bei welchem Wort, welche Einblendung, Untertitel, Beat-Aussetzer. Zeiten kommen aus timeline.json.

Anker: "l07.4" = Beginn des 5. Wortes in Zeile l07, "l07.4e" = Ende, "+0.2"/"-0.1" dahinter verschiebt.
Ohne Beat (Standard) liegt jeder Schnitt auf dem Wortanfang, und das Aufflackern folgt den betonten Wörtern.
Mit MIT_BEAT=1 rasten Schnitte und Aufflackern wie in Fall 03 auf dem Takt ein (158 BPM).
"""
import bisect
import functools
import json
import math
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
BEAT = 60.0 / 158.0
ACHTEL = BEAT / 2
MIT_BEAT = os.environ.get("MIT_BEAT") == "1"

# ---------------------------------------------------------------- Bilder
_3D = "3D-MODELL"
BILDER = {}
for _n, _l in (("nase", 37), ("platz_voll", 23), ("platz_leer", 23), ("abend", 25), ("rad", 24), ("heck", 24), ("rollen", 27), ("rollen_nah", 24), ("meer_jet", 26), ("meer_leer", 26),
               ("meer_oben", 30), ("kabine", 21), ("flughafen", 30), ("wrack3d", 28), ("meeresgrund", 28), ("dschungel3d", 26)):
    BILDER[_n] = dict(datei=f"raum/bild/{_n}.jpg", tiefe=f"raum/bild/{_n}.npz", linse=_l, skala=1.25, marke=_3D)
for _n in ("draufsicht", "kreide_oben", "triebwerk"):
    BILDER[_n] = dict(datei=f"raum/bild/{_n}.jpg", skala=1.4, marke=_3D)
for _n in ("karte_gross", "karte_guinea"):
    BILDER[_n] = dict(datei=f"raum/bild/{_n}.jpg", skala=1.6, marke="KARTE")
BILDER["sitze"] = dict(datei="raum/film/sitze_%04d.png", folge=True, fps=15, n=18, marke=_3D + " · SCHEMA", gamma=1.45)
BILDER["tanks"] = dict(datei="raum/film/tanks_%04d.png", folge=True, fps=15, n=23, marke=_3D + " · SCHEMA", gamma=1.45)
BILDER["start"] = dict(datei="raum/film/start_%04d.png", folge=True, fps=30, n=35, marke=_3D, gamma=.90)
BILDER["radar"] = dict(datei="", radar=True, marke="GRAFIK")
KI = ("akte maenner treppe cockpit schubhebel funk lotse rechnungen ingenieur mechaniker bildschirme fahnder satellit zeuge guinea keller "
      "zerlegt teile familie entfuehrt").split()
for _n in KI:
    BILDER[_n] = dict(datei=f"bilder/fertig/{_n}.jpg", tiefe=f"bilder/fertig/{_n}_t.png")
for _n in ("nase", "platz_voll", "platz_leer", "draufsicht", "kreide_oben", "karte_gross", "karte_guinea"):
    BILDER[_n]["mitte"] = .20
BILDER["dschungel3d"]["mitte"] = BILDER["treppe"]["mitte"] = .27                    # sehr dunkle Bilder: sonst auf dem Handy kaum zu erkennen


# ---------------------------------------------------------------- Zeit
@functools.lru_cache(1)
def timeline():
    return json.load(open(os.path.join(HERE, "timeline.json"), encoding="utf8"))


@functools.lru_cache(None)
def zeit(a):
    if isinstance(a, (int, float)):
        return float(a)
    m = re.fullmatch(r"(l\d+)(?:\.(\d+)(e?))?([+-][\d.]+)?", a)
    z = timeline()["zeilen"][m.group(1)]
    if m.group(2) is None:
        t = z["start"]
    else:
        w = z["woerter"][int(m.group(2))]
        t = w[2] if m.group(3) else w[1]
    return t + float(m.group(4) or 0)


def auf_beat(t):
    """Nächste Achtel; ganze Schläge gewinnen, wenn sie kaum weiter weg sind. Ohne Beat: nächstes Einzelbild."""
    if not MIT_BEAT:
        return round(t * 30) / 30
    v = round(t / BEAT) * BEAT
    return v if abs(v - t) <= .115 else round(t / ACHTEL) * ACHTEL


def f(z=(1.0, 1.12), x=.5, y=.5, **k):
    return dict(z=z, x=x, y=y, **k)


def S(von, bild, fahrt=None, **k):
    return dict(von=von, bild=bild, fahrt=fahrt or f(), **k)


# ---------------------------------------------------------------- Einstellungen
SCHNITTE = [
    S("l01", "nase", f((1.12, 1.22), .47, .52, px=(-.5, .5), pz=(0, 1.0)), fx=dict(staub=.5, dunst=.10)),
    S("l01.2", "platz_voll", f((1.18, 1.24), .45, .40, pz=(0, 2.0)), fx=dict(staub=.4), hell=1.3),
    S("l01.3", "platz_leer", f((1.24, 1.31), .45, .40, pz=(2.0, 4.0)), fx=dict(staub=.9, dunst=.16), hell=1.15),
    S("l02", "funk", f((1.04, 1.20), .5, .47, px=(-30, 30)), fx=dict(staub=.4)),
    S("l02.2", "rollen", f((1.18, 1.06), .5, .46, px=(.7, -.7)), hell=.55, fx=dict(dunst=.14, staub=.3)),
    S("l02.4", "meer_leer", f((1.0, 1.08), .5, .5, pz=(0, 6)), fx=dict(dunst=.10)),
    S("l02.7-0.05", "radar", f((1.0, 1.06)), fx=dict(radar=dict(ziel=None))),
    S("l03", "akte", f((1.02, 1.10), .5, .5, px=(-24, 24), dreh=(-1.2, .6)), fx=dict(staub=.4), dunkel=.62),
    S("l04", "karte_gross", f((1.0, 1.65), (.5, .52), (.5, .57)), fx=dict(dunst=.08), lauf="weich"),
    S("l04.3", "flughafen", f((1.0, 1.12), .5, .5, pz=(0, 26)), fx=dict(dunst=.12)),
    S("l04.6", "heck", f((1.04, 1.16), .5, .5, px=(-.9, .9)), fx=dict(staub=.5, dunst=.08)),
    S("l04.9-0.05", "draufsicht", f((1.10, 1.03), .5, .455)),
    S("l05", "rad", f((1.03, 1.17), .5, .5, px=(-.07, .07), pz=(0, .15)), fx=dict(staub=.8, dunst=.08)),
    S("l05.4", "heck", f((1.55, 1.38), (.44, .56), .44, px=(.6, -.6)), fx=dict(staub=.5)),
    S("l05.7", "rechnungen", f((1.05, 1.22), .5, .5, px=(-34, 34)), fx=dict(staub=.6)),
    S("l06", "sitze", f((1.0, 1.05)), fx=dict(staub=.3)),
    S("l06.4", "tanks", f((1.05, 1.10)), fx=dict(staub=.3)),
    S("l06.9-0.05", "kabine", f((1.0, 1.10), .5, .5, pz=(0, 1.9)), fx=dict(staub=.6, dunst=.08)),
    S("l07", "abend", f((1.0, 1.10), .5, .5, px=(-1.2, 1.2)), fx=dict(dunst=.12)),
    S("l07.4", "maenner", f((1.02, 1.16), .5, .49, px=(-14, 14), pz=(0, .10)), fx=dict(staub=.6, dunst=.10)),
    S("l07.6", "treppe", f((1.04, 1.18), .5, .5, px=(36, -36), pz=(0, .16)), fx=dict(staub=.5), hell=1.15),
    S("l08", "ingenieur", f((1.04, 1.18), .5, .48, px=(-34, 34)), fx=dict(staub=.4)),
    S("l08.2", "mechaniker", f((1.20, 1.05), .5, .5, px=(34, -34)), fx=dict(staub=.5)),
    S("l08.5", "maenner", f((1.62, 1.80), .5, .465, px=(-26, 26)), fx=dict(staub=.5)),
    S("l08.8", "nase", f((1.30, 1.18), (.50, .46), .50, px=(.4, -.4)), fx=dict(staub=.5, dunst=.10), dunkel=.72),
    S("l09", "cockpit", f((1.0, 1.10), .5, (.46, .42)), fx=dict(staub=.4)),
    S("l09.4", "cockpit", f((1.16, 1.03), .5, (.50, .52)), fx=dict(staub=.4)),
    S("l10", "schubhebel", f((1.05, 1.24), .5, .5, px=(-30, 30)), fx=dict(staub=.4)),
    S("l10.2", "triebwerk", f((1.0, 1.10), .5, .5), beben=.5, fx=dict(fan=dict(von=1.5, bis=11), dunst=.08)),
    S("l10.4", "triebwerk", f((1.45, 1.75), .5, .5), beben=1.0, fx=dict(fan=dict(von=11, bis=34), dunst=.08)),
    S("l11", "rollen", f((1.0, 1.18), .5, .48, px=(-.2, .2), pz=(0, 5)), fx=dict(dunst=.14, staub=.5), beben=.25),
    S("l11.4", "lotse", f((1.24, 1.08), .5, .46, px=(30, -30)), fx=dict(staub=.4)),
    S("l11.6", "rollen_nah", f((1.02, 1.12), .5, .5, px=(-.3, .3), pz=(0, 1.2)), fx=dict(dunst=.16, staub=.4), hell=.85, beben=.4),
    S("l11.8", "funk", f((1.55, 1.40), (.44, .54), .46, px=(-24, 24)), fx=dict(staub=.4)),
    S("l12", "lotse", f((1.02, 1.14), .5, .5, px=(-36, 36), pz=(0, .16)), fx=dict(staub=.4)),
    S("l12.4-0.05", "funk", f((1.10, 1.26), .5, .5, px=(26, -26)), fx=dict(staub=.4), dunkel=.7),
    S("l13", "flughafen", f((1.06, 1.20), (.52, .56), (.54, .50)), fx=dict(dunst=.12)),
    S("l13.6", "schubhebel", f((1.55, 1.35), .5, .48, px=(26, -26)), beben=1.0, fx=dict(staub=.4)),
    S("l13.7e-0.02", "start", f((1.0, 1.0)), fx=dict(staub=.4), beben=.35),
    S("l14", "meer_jet", f((1.12, 1.0), .5, .46, px=(-2, 2)), fx=dict(dunst=.10)),
    S("l14.3", "meer_oben", f((1.0, 1.14), .5, .46, px=(-5, 5)), fx=dict(dunst=.20)),
    S("l14.6-0.05", "radar", f((1.0, 1.10)), fx=dict(radar=dict(ziel=.62))),
    S("l15", "kabine", f((1.75, 1.45), (.34, .40), (.56, .54), pz=(1.2, 0)), fx=dict(staub=.6, dunst=.08)),
    S("l15.4", "karte_gross", f((1.12, 1.0), (.54, .5), (.55, .5)), fx=dict(dunst=.08)),
    S("l15.7-0.10", "karte_gross", f((1.17, 1.09), .57, .60), fx=dict(dunst=.08)),
    S("l16", "bildschirme", f((1.02, 1.14), .5, .5, px=(-36, 36), pz=(0, .16)), fx=dict(staub=.4, roehre=4)),
    S("l16.4", "bildschirme", f((1.62, 1.48), (.42, .56), .40, px=(26, -26)), fx=dict(staub=.4, roehre=5)),
    S("l16.6", "rollen_nah", f((1.06, 1.24), .5, .47, px=(.3, -.3), pz=(0, 1.6)), fx=dict(dunst=.20, staub=.4), beben=.7),
    S("l16.10", "meer_oben", f((1.35, 1.75), (.51, .536), (.46, .447)), fx=dict(dunst=.16)),
    S("l17", "fahnder", f((1.02, 1.14), .5, .5, px=(-36, 36), pz=(0, .16)), fx=dict(staub=.4)),
    S("l17.3", "satellit", f((1.18, 1.04), .5, .5, px=(36, -36), dreh=(-2, 2)), fx=dict(staub=.25)),
    S("l17.6", "karte_gross", f((1.0, 1.12), .5, .5), fx=dict(dunst=.08)),
    S("l17.9", "karte_gross", f((1.35, 1.50), .56, .56), fx=dict(dunst=.08)),
    S("l18", "zeuge", f((1.02, 1.16), .5, .5, px=(-36, 36), pz=(0, .16)), fx=dict(dunst=.14, staub=.4)),
    S("l18.4", "guinea", f((1.22, 1.06), .5, .5, px=(34, -34)), fx=dict(regen=.8, dunst=.14)),
    S("l18.8", "karte_guinea", f((1.0, 1.10), .5, .5), fx=dict(dunst=.08)),
    S("l18.12", "guinea", f((1.65, 1.5), (.44, .55), .46, px=(26, -26)), fx=dict(regen=.8, dunst=.14), dunkel=.7),
    S("l19", "meeresgrund", f((1.02, 1.12), .5, .48, px=(-1.2, 1.2), pz=(0, 2.0)), fx=dict(strahlen=.30, blasen=.8, dunst=.12, lampe=dict(weg=[(0, .20, .62), (1, .74, .54)], r=.30, dunkel=.42))),
    S("l19.2", "meer_leer", f((1.6, 1.42), (.42, .58), .66), fx=dict(dunst=.10)),
    S("l19.4", "radar", f((1.22, 1.10)), fx=dict(radar=dict(ziel=None))),
    S("l20", "fahnder", f((1.7, 1.52), (.42, .56), .42, px=(26, -26)), fx=dict(staub=.4), dunkel=.85),
    S("l20.3", "keller", f((1.04, 1.18), .5, .5, px=(-34, 34)), fx=dict(staub=.7, roehre=7)),
    S("l20.8-0.05", "akte", f((1.12, 1.02), .5, .5, px=(24, -24), dreh=(1, -1)), fx=dict(staub=.5), dunkel=.62),
    S("l21", "meer_leer", f((1.0, 1.35), .5, (.55, .72)), fx=dict(dunst=.12)),
    S("l21.2", "wrack3d", f((1.0, 1.10), .5, .48, px=(-1.5, 1.5), pz=(0, 3.0)), fx=dict(strahlen=.34, blasen=.9, dunst=.12)),
    S("l21.6-0.05", "wrack3d", f((1.70, 1.52), (.40, .60), .50, px=(1.0, -1.0)), fx=dict(strahlen=.28, blasen=.9, dunst=.10)),
    S("l22", "dschungel3d", f((1.0, 1.10), .5, .5, px=(-.55, .55), pz=(0, 1.6)), fx=dict(dunst=.16, staub=.6, regen=.30), hell=1.12),
    S("l22.4", "dschungel3d", f((1.62, 1.46), (.36, .54), .47, px=(.45, -.45)), fx=dict(dunst=.14, staub=.6, regen=.30), hell=1.12),
    S("l22.6", "teile", f((1.20, 1.04), .5, .5, px=(30, -30), dreh=(1.5, -1.5)), fx=dict(staub=.5)),
    S("l22.10-0.03", "zerlegt", f((1.04, 1.18), .5, .5, px=(-34, 34)), fx=dict(funken=(.5, .48), staub=.9), beben=.5),
    S("l23", "maenner", f((1.40, 1.58), .5, .43, px=(-18, 18)), fx=dict(staub=.5), dunkel=.85),
    S("l23.4", "cockpit", f((1.30, 1.42), .46, .42, px=(26, -26)), fx=dict(staub=.4), dunkel=.62),
    S("l23.7", "familie", f((1.04, 1.18), .5, .5, px=(-32, 32)), fx=dict(staub=.6)),
    S("l23.10", "entfuehrt", f((1.22, 1.06), .5, .5, px=(30, -30)), fx=dict(staub=.8, dunst=.10, roehre=11)),
    S("l24", "draufsicht", f((1.03, 1.10), .5, .455)),
    S("l24.4", "nase", f((1.22, 1.10), .5, .44, px=(.5, -.5)), fx=dict(staub=.5, dunst=.10)),
    S("l24.6", "kreide_oben", f((1.05, 1.0), .5, .5), fx=dict(staub=.9)),
    S("l24.9", "kreide_oben", f((1.45, 1.30), .5, (.42, .48)), fx=dict(staub=.9)),
    S("l25", "meer_oben", f((1.05, 1.16), .5, .46, px=(-5, 5)), fx=dict(dunst=.18)),
    S("l25.3-0.03", "wrack3d", f((1.14, 1.05), .5, .48, px=(1.0, -1.0)), fx=dict(strahlen=.34, blasen=.9, dunst=.12)),
    S("l25.5-0.03", "dschungel3d", f((1.24, 1.36), .44, .37, px=(-.45, .45)), fx=dict(dunst=.16, staub=.6, regen=.30), hell=1.08),
    S("l26", "akte", f((1.10, 1.02), .5, .5, px=(24, -24), dreh=(1, -1)), fx=dict(staub=.4), dunkel=.60),
    S("l26.3", "akte", f((1.62, 1.44), (.44, .54), .48, px=(-20, 20), dreh=(-1, 1)), fx=dict(staub=.4), dunkel=.52),
]


def E(art, a0, a1, **k):
    return dict(art=art, a0=a0, a1=a1, **k)


# ---------------------------------------------------------------- Einblendungen
TEXTE = [
    E("hook", "l01-1", "l01.3-0.02", text="45 TONNEN", klein="leer · 47 Meter lang", y=560, nach=.35),
    E("stempel", "l01.3-0.03", "l02", text="GEKLAUT!", y=600, gr=214, dreh=-8, x=540, wucht=34),
    E("balken", "l02", "l03", text=["KEIN FUNKSPRUCH", "KEIN LICHT", "KEINE SPUR"], zeiten=["l02", "l02.2", "l02.7"], y=420, gr=112, rot=2),
    E("akte", "l03", "l04", zeilen=[("AKTE NR. 04", 62), ("Luanda, Angola", 92), ("Tatzeit: 25. Mai 2003", 46), ("Beute: 1 Passagierflugzeug", 46)], y=470),
    E("stempel", "l03.4", "l04", text="UNGELÖST", y=905, gr=104, dreh=-6),
    E("pin", "l04", "l04.3", ort="luanda", text="LUANDA", klein="ANGOLA · MAI 2003", dx=-250, dy=-190),
    E("hud", "l04.3", "l04.6", text="FLUGHAFEN LUANDA"),
    E("balken", "l04.7", "l04.9", text=["BAUJAHR 1975", "3 TRIEBWERKE"], zeiten=["l04.7", "l04.8"], y=430, gr=96),
    E("massband", "l04.9-0.05", "l05", a="nase", b="heck", text="47 METER", ab=.05),
    E("zahl", "l05", "l05.7", ziel=14, dauer=.45, label="MONATE ABGESTELLT", y=520, gr=300),
    E("balken", "l05.8", "l06", text=["GEBÜHREN OFFEN", "ÜBER 50.000 DOLLAR"], zeiten=["l05.8", "l05.9"], y=430, gr=100, rot=1),
    E("balken", "l06.1", "l06.4", text=["SITZE RAUS"], y=430, gr=112),
    E("zahl", "l06.9-0.03", "l07", ziel=10, label="TANKS IN DER KABINE", y=520, gr=300),
    E("hud", "l07", "l07.4", text="SONNTAG · 25.5.2003 · ABEND"),
    E("balken", "l07.4", "l08", text=["ZWEI MÄNNER", "STEIGEN EIN"], zeiten=["l07.4", "l07.6"], y=430, gr=104),
    E("balken", "l08.1-0.05", "l08.2", text=["FLUGINGENIEUR"], y=430, gr=112),
    E("balken", "l08.4-0.05", "l08.5", text=["MECHANIKER"], y=430, gr=112),
    E("stempel", "l08.8", "l09", text="NICHT ZUGELASSEN", y=600, gr=130, dreh=-6, x=540),
    E("crew", "l09", "l10", orte=[(.16, .335, "1", 0), (.822, .345, "2", 0), (.80, .62, "FEHLT!", 1)], zeiten=["l09.1", "l09.2", "l09.4"]),
    E("balken", "l10.4-0.05", "l11", text=["TRIEBWERKE AN"], y=430, gr=108, rot=0),
    E("haken", "l11.4", "l12", text=["FREIGABE", "LICHT", "FUNKKONTAKT"], zeiten=["l11.5-0.05", "l11.7-0.05", "l11.10-0.05"], y=420),
    E("funkwelle", "l12", "l13", still="l12.4-0.05", y=1010),
    E("stempel", "l12.5-0.05", "l13", text="KEINE ANTWORT", y=600, gr=148, dreh=-6, x=540),
    E("weg", "l13", "l13.6", dauer=1.15, ab=.05, gr=56, orte=[("start", .02, "PARKPLATZ", 40, 170), ("bahn", .86, "STARTBAHN", -40, -190)]),
    E("balken", "l13.6", "l13.7e-0.02", text=["VOLLGAS"], y=430, gr=140, rot=0),
    E("stempel", "l13.10-0.03", "l14", text="ABGEHOBEN!", y=1010, gr=150, dreh=-6, x=480),
    E("hud", "l14", "l14.6", text="ATLANTIK · RICHTUNG SÜDWESTEN"),
    E("stempel", "l14.7-0.03", "l15", text="WEG.", y=505, gr=210, dreh=-6, x=540),
    E("zahl", "l15", "l15.4", ziel=53000, dauer=.6, label="LITER SPRIT", y=500, gr=230),
    E("reichweite", "l15.4", "l16", text="2.400 KM", dauer=1.1, ab=.10, bei="l15.6"),
    E("balken", "l16", "l16.6", text=["20 MONATE NACH", "DEM 11. SEPTEMBER"], zeiten=["l16", "l16.4"], y=430, gr=100, rot=1),
    E("gross", "l16.8-0.05", "l16.10", text="GROSSE ANGST", y=480, gr=150),
    E("ziel", "l16.10", "l17", ort=(.536, .447), r=190, text="FLUGZEUG ALS WAFFE?", ty=-330, gr=84),
    E("stempel", "l17.1-0.05", "l17.3", text="FBI", y=560, gr=260, dreh=-7, x=540),
    E("stempel", "l17.4-0.05", "l17.6", text="CIA", y=560, gr=260, dreh=6, x=540),
    E("wellen", "l17.6", "l18", ort="luanda"),
    E("balken", "l17.7-0.05", "l18", text=["MEHRERE STAATEN", "SUCHEN MIT"], zeiten=["l17.7-0.05", "l17.10-0.05"], y=430, gr=96),
    E("hud", "l18", "l18.4", text="GUINEA · SOMMER 2003"),
    E("stempel", "l18.7-0.05", "l18.8", text="GESEHEN?", y=600, gr=170, dreh=-6, x=540),
    E("strecke", "l18.8", "l18.12", text="3.600 KM", dauer=.8, ab=.05),
    E("stempel", "l18.13-0.05", "l19", text="VERWECHSLUNG", y=600, gr=142, dreh=-6, x=540),
    E("haken", "l19", "l20", text=["WRACK", "TRÜMMER", "LEBENSZEICHEN"], zeiten=["l19.1-0.05", "l19.3-0.05", "l19.5-0.05"], y=420),
    E("zahl", "l20", "l20.3", ziel=2005, von=2003, dauer=.5, roh=True, label="ZWEI JAHRE SPÄTER", y=520, gr=260),
    E("balken", "l20.3", "l20.8-0.05", text=["FBI SCHLIESST", "DEN FALL"], zeiten=["l20.3", "l20.6"], y=430, gr=108),
    E("stempel", "l20.8-0.03", "l21", text="UNGELÖST", y=600, gr=210, dreh=-7, x=540, wucht=30),
    E("balken", "l21", "l22", text=["THEORIE 1", "AUF DEM MEERESGRUND"], zeiten=["l21", "l21.6-0.05"], y=420, gr=108, rot=0),
    E("balken", "l22", "l23", text=["THEORIE 2", "HEIMLICH GELANDET", "UND ZERLEGT"], zeiten=["l22", "l22.4", "l22.10-0.05"], y=420, gr=108, rot=0),
    E("gross", "l23.2", "l23.4", text="DIE ZWEI MÄNNER?", y=480, gr=140),
    E("zwei", "l23.4", "l23.7", text=["DIEBE?", "OPFER?"], zeiten=["l23.4-0.03", "l23.6-0.03"], y=640),
    E("zitat", "l23.7", "l24", text=["WURDE ER", "ENTFÜHRT?"], wer="DAS GLAUBT EINE DER FAMILIEN", y=390, sinngemaess=True),
    E("massband", "l24", "l24.4", a="nase", b="heck", text="47 METER", ab=.0),
    E("stempel", "l24.8-0.03", "l25", text="SPURLOS", y=600, gr=230, dreh=-7, x=540),
    E("zahl", "l24.4", "l24.6", ziel=23, dauer=.35, label="JAHRE VERSCHWUNDEN", y=520, gr=280),
    E("gross", "l25", "l26", text=["WAS GLAUBST DU?"], y=470, gr=150),
    E("antwort", "l25", "l26", text=["ABGESTÜRZT", "VERSTECKT"], zeiten=["l25.3-0.03", "l25.5-0.03"], y=700),
    E("gross", "l26", 1e9, text=["NÄCHSTE AKTE?"], y=470, gr=160),
    E("folgen", "l26", 1e9, y=720),
]
OHNE_UT = {("l01", 3)} | {("l02", k) for k in range(9)} | {("l12", 4), ("l12", 5), ("l20", 8), ("l25", 3), ("l25", 5), ("l26", 0)}     # steht schon groß im Bild


@functools.lru_cache(1)
def schnitte():
    S_ = []
    for s in SCHNITTE:
        t = 0.0 if not S_ else auf_beat(zeit(s["von"]) - .02)
        if S_ and t <= S_[-1]["t0"] + .30:                       # zu dicht am vorigen Schnitt: eine Achtel später
            t = S_[-1]["t0"] + ACHTEL * 2
        S_.append(dict(s, t0=round(t, 4)))
    for a, b in zip(S_, S_[1:]):
        a["t1"] = b["t0"]
    S_[-1]["t1"] = timeline()["dauer"]
    return S_


def _naechster_schnitt(t):
    c = [s["t0"] for s in schnitte()]
    k = min(c, key=lambda q: abs(q - t))
    return k if abs(k - t) <= .20 else t


@functools.lru_cache(1)
def einblendungen():
    """Anfang und Ende rasten auf den Bildschnitt ein, wenn einer in der Nähe liegt: Schrift und Bild wechseln gemeinsam."""
    out = []
    for e in TEXTE:
        o = dict(e)
        o["t0"] = _naechster_schnitt(zeit(e["a0"]))
        if e["a0"].startswith("l01-"):
            o["t0"] = -1.0
        o["t1"] = _naechster_schnitt(zeit(e["a1"])) if not isinstance(e["a1"], float) else 1e9
        if "zeiten" in e:
            o["zeiten"] = [max(o["t0"], zeit(q) - .03) for q in e["zeiten"]]
        for q in ("streich", "still", "bei"):
            if isinstance(e.get(q), str):
                o[q] = zeit(e[q])
        if isinstance(o.get("text"), list):
            o["text"] = tuple(o["text"])
        out.append(o)
    return out


# ---------------------------------------------------------------- Untertitel
@functools.lru_cache(1)
def _ut():
    G = []
    for lid, z in timeline()["zeilen"].items():
        gr = []
        for k, (w, a, e) in enumerate(z["woerter"]):
            if (lid, k) in OHNE_UT:
                if gr:
                    G.append(gr)
                gr = []
                continue
            t = w.rstrip(".,:").upper().replace("ß", "SS")
            zeichen = sum(len(q[0]) + 1 for q in gr)
            if gr and (len(gr) >= 4 or zeichen + len(t) > 19):
                G.append(gr)
                gr = []
            gr.append((t, a, e))
            if w[-1] in ".,:!?":
                G.append(gr)
                gr = []
        if gr:
            G.append(gr)
    # einzelne kurze Reste an die vorige Gruppe hängen
    out = []
    for g in G:
        if out and len(g) == 1 and len(g[0][0]) <= 4 and g[0][1] - out[-1][-1][2] < .12 and sum(len(q[0]) + 1 for q in out[-1]) + len(g[0][0]) <= 23:
            out[-1] = out[-1] + g
        else:
            out.append(list(g))
    R = []
    for i, g in enumerate(out):
        a = g[0][1] - .04
        e = g[-1][2] + .28
        if i + 1 < len(out):
            e = min(e, out[i + 1][0][1] - .04)
        w = [(q[0], q[1], (g[k + 1][1] - .03) if k + 1 < len(g) else e) for k, q in enumerate(g)]
        R.append((a, e, tuple(w)))
    return R


def untertitel(t):
    R = _ut()
    k = bisect.bisect_right([r[0] for r in R], t) - 1
    if k < 0 or t >= R[k][1]:
        return None
    return R[k][2], t - R[k][0]


# ---------------------------------------------------------------- Beat
STELLEN = (("l01.3", 1), ("l03", 2), ("l13.8", 2), ("l14.6", 2), ("l20.8", 1))     # Wort mit Einschlag, davor so viele Schläge Ruhe


def schluessel():
    """Einschläge: „Geklaut!“, Aktentitel, „Und hebt ab!“, „Und verschwindet.“, „Ungelöst.“."""
    return [auf_beat(zeit(a)) for a, _ in STELLEN]


def aussetzer():
    return [(t - BEAT * n, t) for t, (_, n) in zip(schluessel(), STELLEN)]


def _betont():
    """Pulse ohne Beat: Anfänge der betonten Wörter (Hauptwörter, Zahlen, Satzanfänge), mindestens .32 s auseinander."""
    W, neu = [], True
    for z in timeline()["zeilen"].values():
        for w, a, _ in z["woerter"]:
            W.append((a, 2 if neu else 1 if w[0].isupper() or len(w) > 9 else 0))
            neu = w[-1] in ".!?:"
    P_ = []
    for a, g in W:
        if not g:
            continue
        if P_ and a - P_[-1] < .32:
            continue
        if P_ and a - P_[-1] > .95:                              # lange Strecke ohne Hauptwort: das mittlere Wort nehmen
            m = (P_[-1] + a) / 2
            k = min((b for b, _ in W), key=lambda b: abs(b - m))
            if k - P_[-1] >= .32 and a - k >= .32:
                P_.append(k)
        P_.append(a)
    return [q - .02 for q in P_]


@functools.lru_cache(1)
def _kicks():
    if not MIT_BEAT:
        return _betont()
    sp = aussetzer()
    n = int(timeline()["dauer"] / BEAT) + 1
    return [k * BEAT for k in range(n) if not any(a - 1e-3 <= k * BEAT < b - 1e-3 for a, b in sp)]


def _letzte_kick(t):
    K = _kicks()
    k = bisect.bisect_right(K, t + 1e-6) - 1
    return K[k] if k >= 0 else None


def kick_puls(t):
    tk = _letzte_kick(t)
    if tk is None or t - tk > .6:
        return 0.0
    eins = round(tk / BEAT) % 4 == 0 if MIT_BEAT else any(abs(tk - q) < .06 for q in schluessel())
    return (1.0 if eins else .72) * math.exp(-(t - tk) / .11)


def kick_bild(t):
    """0/1/2 = Bilder seit jedem zweiten Puls (leichtes Aufflackern zwischen den Schnitten)."""
    tk = _letzte_kick(t)
    if tk is None or (round(tk / BEAT) if MIT_BEAT else bisect.bisect_left(_kicks(), tk - 1e-6)) % 2:
        return None
    k = int(math.floor((t - tk) * 30 + 1e-4))
    return k if k <= 2 else None


@functools.lru_cache(None)
def punkte(name):
    p = os.path.join(HERE, "raum", "bild", name + ".json")
    if os.environ.get("PROBE") and not os.path.exists(p):
        p = os.path.join(os.environ["PROBE"], name + ".json")
    return json.load(open(p))
