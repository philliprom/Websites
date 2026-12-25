"""Schnittplan Fall 07: welches Bild bei welchem Wort, welche Einblendung, Untertitel, Beat-Aussetzer. Zeiten kommen aus timeline.json.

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
BILDER = {}
KI = ("haus kinder brand ruine briefkasten foto stadt eltern wohnzimmer wohnzimmer_leer spielzeug telefon fremde lachen mutter dach familie fenster vater leiter leiter_weg "
      "laster kabine zuendung feuerwehr anfahrt asche zug betten mast kabel kabel_ganz drohung schatten alt schild schild_winter brief haende detektiv buero auto spuren").split()
for _n in KI:
    BILDER[_n] = dict(datei=f"bilder/fertig/{_n}.jpg", tiefe=f"bilder/fertig/{_n}_t.png")
for _n, _q in (("kinder", "haus"), ("leiter_weg", "leiter"), ("schild_winter", "schild"), ("wohnzimmer_leer", "wohnzimmer"), ("kabel_ganz", "kabel")):       # gleiche Belichtung wie das Ausgangsbild
    BILDER[_n]["ton"] = _q
BILDER["ruine"]["mitte"] = .115                                                                # grauer Morgen, trotzdem düster
for _n in ("karte", "karte_nah"):
    BILDER[_n] = dict(datei=f"raum/bild/{_n}.jpg", skala=1.5, marke="KARTE · VEREINFACHT", mitte=.13)
for _n in ("hausmodell", "tal"):
    BILDER[_n] = dict(datei=f"raum/bild/{_n}.jpg", skala=1.25, marke="3D-MODELL · VEREINFACHT", mitte=.14)
BILDER["uhr"] = dict(datei="raum/bild/uhr.jpg", mitte=.15, marke="3D-MODELL")
BILDER["uhr_"] = dict(szene="uhr", marke="3D-MODELL")                                             # Animationen aus szenen.py
BILDER["weg"] = dict(szene="verschwinden")
BILDER["ball"] = dict(szene="dachball")
BILDER["tafel"] = dict(szene="schild", marke="NACHGESTELLT · KI")
BILDER["abzug"] = dict(szene="foto", marke="NACHGESTELLT · KI")
# Lage der Dinge in den Bildern (0…1), nach Augenmaß
KINDER = ((.2785, .816, -.43), (.4138, .816, -.15), (.5598, .816, .39), (.6923, .816, .95))     # Grenzen zwischen den fünf Kindern: x, Fußhöhe, Neigung zwischen den Schatten
TAFEL = ((.1296, .2949), (.8875, .3377), (.8989, .5697), (.1225, .5557))                   # Ecken der leeren Reklametafel: links oben, rechts oben, rechts unten, links unten
TAFEL_W = TAFEL
LAMPEN = [(.072, .5725, 38), (.4285, .5665, 38), (.605, .5645, 38), (.9375, .5615, 38)]          # Scheinwerfer im Bild „laster“ und ihr Radius
DACHWEG = [(.717, .413), (.417, .600), (.142, .830)]                           # Aufschlag … Traufe im Bild „dach“
LEITER = dict(holme=(((.312, .865), (.647, .101)), ((.470, .891), (.742, .056))),                   # die Holme der Leiter im Bild „leiter“, Fuß und Spitze
              sprossen=(.088, .168, .25, .343, .438, .533, .616, .695, .775, .863, .935))
ABZUG = (.195, .263, .805, .7596)                                             # nur das Bild ohne weißen Rand, aus „foto“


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
FIRST = (((.200, .392), (.245, .366), (.420, .352), (.485, .322), (.555, .352), (.800, .366), (.850, .392)), 540)      # Dachlinie des brennenden Hauses und Höhe der Flammen
FE = dict(feuerlicht=.30)                                                  # Feuerschein auf Gesichtern und Metall
SCHNITTE = [
    # Fünf Kinder verschwinden
    S("l01", "weg", f((1.0, 1.10), .5, (.52, .56)), weg=dict(grenzen=KINDER, folge=(4, 0, 3, 1, 2), zeiten=["l01.1+0.10", "l01.2", "l01.2+0.30", "l01.3+0.10", "l01.5"]), fx=dict(schnee=.8)),
    S("l01.6", "alt", f((1.50, 1.62), (.55, .56), (.336, .324), px=(-24, 24)), fx=dict(staub=.4)),
    S("l01.11", "briefkasten", f((1.24, 1.60), (.51, .52), (.575, .60), px=(-24, 24)), fx=dict(schnee=.7)),
    S("l01.13", "foto", f((1.08, 1.30), .5, (.44, .42), px=(-26, 26)), fx=dict(staub=.6)),
    S("l01.16", "briefkasten", f((1.56, 1.08), (.515, .5), (.59, .535), px=(26, -26)), fx=dict(schnee=.8)),
    # Weihnachten 1945
    S("l02", "stadt", f((1.02, 1.14), .5, .5, px=(-34, 34), pz=(0, .14)), fx=dict(schnee=.8, dunst=.10)),
    S("l02.1+0.55", "stadt", f((1.62, 1.48), (.42, .54), (.52, .50), px=(26, -26)), fx=dict(schnee=.9)),
    S("l02.2", "karte", f((1.0, 1.50), (.5, .60), (.5, .47)), fx=dict(dunst=.05)),
    S("l02.5", "karte_nah", f((1.02, 1.22), .5, (.5, .47)), fx=dict(dunst=.05)),
    S("l02.7", "eltern", f((1.03, 1.18), .5, .5, px=(-30, 30), pz=(0, .16)), fx=dict(staub=.5)),
    S("l02.11", "wohnzimmer", f((1.03, 1.17), .5, .5, px=(-32, 32), pz=(0, .14)), fx=dict(staub=.5)),
    S("l02.15", "wohnzimmer", f((1.60, 1.46), (.44, .54), (.56, .54), px=(26, -26)), fx=dict(staub=.5)),
    S("l02.18", "spielzeug", f((1.10, 1.26), .5, (.54, .57), px=(-32, 32), pz=(0, .16)), fx=dict(staub=.6)),
    S("l02.21", "spielzeug", f((1.72, 1.86), (.54, .52), (.695, .705), px=(-24, 24)), fx=dict(staub=.6)),
    # Der Anruf
    S("l03", "uhr_", f((1.0, 1.09), .5, .49), uhr=dict(von="22:10", bis="00:30", ab="l03+0.03", dauer=.50), fx=dict(staub=.4)),
    S("l03.3", "telefon", f((1.44, 1.62), .49, (.660, .668), px=(-28, 28)), beben=.55, fx=dict(staub=.5)),
    S("l03.6", "fremde", f((1.03, 1.18), .5, .5, px=(-30, 30)), fx=dict(dunst=.14, staub=.4)),
    S("l03.9", "mutter", f((1.62, 1.54), .5, (.318, .328), px=(26, -26)), fx=dict(staub=.5)),
    S("l03.13", "fremde", f((1.62, 1.78), (.47, .45), (.36, .36), px=(-22, 22)), fx=dict(dunst=.16)),
    S("l03.17", "lachen", f((1.16, 1.32), .5, (.46, .47), px=(-32, 32)), fx=dict(dunst=.10, flackern=.35)),
    S("l03.22", "lachen", f((1.86, 1.72), (.46, .54), (.455, .455), px=(26, -26)), fx=dict(dunst=.10, flackern=.5)),
    # Der Schlag auf dem Dach
    S("l04", "mutter", f((1.03, 1.16), .5, .5, px=(-30, 30)), fx=dict(staub=.5)),
    S("l04.4", "haus", f((1.36, 1.22), .5, (.44, .46), px=(28, -28)), fx=dict(schnee=.9), dunkel=.72),
    S("l04.9", "ball", f((1.06, 1.12), .5, .48), ball=dict(knall="l04.10+0.04", rollt="l04.15-0.10", weg=DACHWEG, r=36, dauer=.62), fx=dict(schnee=.7)),
    S("l04.14", "ball", f((1.38, 1.52), (.50, .35), (.52, .65)), ball=dict(knall="l04.10+0.04", rollt="l04.15-0.10", weg=DACHWEG, r=36, dauer=.62), fx=dict(schnee=.8)),
    # Feuer
    S("l05", "uhr_", f((1.14, 1.05), (.47, .52), .46), uhr=dict(von="01:00", bis="01:30", ab="l05+0.05", dauer=.55), fx=dict(staub=.4)),
    S("l05.4", "haus", f((1.02, 1.14), .5, .48, px=(-26, 26)), wechsel=dict(mit="brand", ab="l05.5", dauer=.75, art="brand", brennt=1.0), fx=dict(schnee=.5, first=FIRST, first_ab="l05.6+0.10"), beben=.4),
    S("l05.8", "brand", f((1.55, 1.36), (.52, .48), (.40, .42), px=(24, -24)), fx=dict(brennt=1.1, first=FIRST, glut=[(.5, .52, 330, 760, 70)], **FE), beben=.6),
    # Fünf fehlen
    S("l06", "familie", f((1.03, 1.16), .5, .5, px=(-30, 30), pz=(0, .12)), fx=dict(brennt=1.0, glut=[(.5, .55, 420, 820, 60)], **FE)),
    S("l06.2", "hausmodell", f((1.0, 1.08), .5, .5)),
    S("l06.8", "hausmodell", f((1.45, 1.62), (.5, .5), (.33, .31)), fx=dict(feuerlicht=.25)),
    S("l06.12", "wohnzimmer", f((1.05, 1.20), .5, (.52, .54), px=(-28, 28)), wechsel=dict(mit="wohnzimmer_leer", ab="l06.12+0.12", weich=46, form=((.10, .80), (.15, .60), (.85, .59), (.92, .80), (.62, .85), (.24, .84))), fx=dict(staub=.6)),
    # Die Leiter
    S("l07", "vater", f((1.03, 1.20), .5, .5, px=(-32, 32), pz=(0, .16)), fx=dict(brennt=1.0, glut=[(.5, .55, 420, 820, 50)], **FE), beben=.5),
    S("l07.3", "fenster", f((1.26, 1.46), (.5, .52), (.597, .61), px=(-26, 26)), fx=dict(brennt=1.1, glut=[(.5, .5, 260, 700, 46)], **FE)),
    S("l07.7", "leiter", f((1.03, 1.15), .5, .5, px=(-28, 28)), wechsel=dict(mit="leiter_weg", ab="l07.10+0.05", form=((.300, .872), (.640, .095), (.755, .050), (.482, .897))), fx=dict(schnee=.5)),
    S("l07.12", "leiter_weg", f((1.30, 1.42), .5, (.56, .54), px=(-22, 22)), fx=dict(schnee=.6)),
    # Zwei Laster
    S("l08", "laster", f((1.04, 1.15), .5, (.525, .55), px=(-30, 30), pz=(0, .14)), fx=dict(schnee=.6, **FE)),
    S("l08.4", "kabine", f((1.06, 1.26), (.50, .57), (.48, .44), px=(-28, 28)), fx=dict(brennt=.8, staub=.4, **FE)),
    S("l08.9", "laster", f((1.62, 1.50), (.33, .64), (.60, .60), px=(26, -26)), fx=dict(schnee=.6, **FE)),
    S("l08.13", "zuendung", f((1.22, 1.42), (.52, .55), (.585, .59), px=(-24, 24)), fx=dict(staub=.4, **FE), beben=.9),
    S("l08.16", "kabine", f((1.66, 1.52), (.58, .56), (.415, .425), px=(24, -24)), fx=dict(brennt=.9, **FE), beben=.8),
    S("l08.18", "laster", f((1.20, 1.09), .5, (.575, .545), px=(24, -24)), fx=dict(schnee=.8, lampen=LAMPEN, lampen_aus="l08.22+0.06"), dunkel=.86),
    # Sieben Stunden
    S("l09", "feuerwehr", f((1.14, 1.30), (.50, .52), (.555, .60), px=(-30, 30), pz=(0, .16)), fx=dict(schnee=.5, staub=.4)),
    S("l09.3", "tal", f((1.0, 1.10), .5, .5), fx=dict(dunst=.06)),
    S("l09.8", "uhr_", f((1.0, 1.12), .5, .48), uhr=dict(von="01:00", bis="08:00", ab="l09.8+0.02", dauer=.62), fx=dict(staub=.4)),
    S("l09.12", "anfahrt", f((1.10, 1.40), .5, (.462, .452), px=(-22, 22), pz=(0, .20)), fx=dict(schnee=.7, dunst=.14)),
    # Asche
    S("l10", "brand", f((1.03, 1.14), .5, .48, px=(-26, 26)), wechsel=dict(mit="ruine", ab="l10.2", brannte=.9), fx=dict(schnee=.4, first=FIRST, first_bis="l10.2")),
    S("l10.5", "ruine", f((1.52, 1.40), (.46, .54), (.50, .50), px=(26, -26)), fx=dict(schnee=.5, rauch=[(.5, .60, 260, 700, .35, .10)])),
    S("l10.8", "zug", f((1.72, 1.86), (.54, .52), (.695, .705), px=(-20, 20)), fx=dict(staub=.6, glut=[(.5, .74, 420, 260, 26)], rauch=[(.60, .70, 200, 620, .30, .08)])),
    S("l10.12", "asche", f((1.46, 1.35), (.42, .47), (.346, .374), px=(-24, 24)), fx=dict(dunst=.18), dunkel=.76),
    S("l10.17", "betten", f((1.03, 1.18), .5, .5, px=(-28, 28)), fx=dict(staub=.6), dunkel=.78),
    S("l10.21", "asche", f((1.03, 1.16), (.5, .5), (.50, .51), px=(-28, 28)), fx=dict(dunst=.16)),
    S("l10.24", "zug", f((1.70, 1.55), (.50, .52), (.56, .55), px=(22, -22)), fx=dict(staub=.5), dunkel=.80),
    # Die Leitung
    S("l11", "mast", f((1.06, 1.24), .5, (.475, .445), px=(-28, 28), pz=(0, .14)), fx=dict(schnee=.7)),
    S("l11.4", "mast", f((1.72, 1.58), (.48, .54), (.33, .35), px=(24, -24)), fx=dict(schnee=.8)),
    S("l11.10", "kabel_ganz", f((1.20, 1.34), .5, (.575, .59), px=(-26, 26)), fx=dict(schnee=.7)),
    S("l11.13", "kabel", f((1.66, 1.90), .52, (.60, .605), px=(-20, 20)), fx=dict(schnee=.8, funken=(.515, .560)), beben=.7),
    # Die Drohung
    S("l12", "drohung", f((1.70, 1.58), (.47, .53), (.296, .318), px=(-24, 24)), fx=dict(blaetter=1.2, dunst=.10)),
    S("l12.5", "drohung", f((1.03, 1.20), .5, (.50, .49), px=(30, -30), pz=(0, .16)), fx=dict(blaetter=1.2)),
    S("l12.10", "schatten", f((1.03, 1.16), .5, .5, px=(-24, 24)), fx=dict(blaetter=1.0, flackern=.3)),
    S("l12.14", "brand", f((1.30, 1.46), .5, (.44, .42), px=(-22, 22)), fx=dict(brennt=1.1, first=FIRST, glut=[(.5, .52, 330, 760, 60)], **FE), beben=.5),
    S("l12.16", "schatten", f((1.45, 1.62), .5, (.42, .40), px=(-20, 20)), fx=dict(blaetter=1.0, flackern=.4)),
    # Das Schild
    S("l13", "alt", f((1.03, 1.17), .5, .5, px=(-30, 30), pz=(0, .12)), fx=dict(staub=.4)),
    S("l13.6", "alt", f((1.62, 1.52), (.55, .54), (.330, .338), px=(24, -24)), fx=dict(staub=.4)),
    S("l13.11", "tafel", f((1.0, 1.10), .5, .48), schild=dict(ecken=TAFEL), fx=dict(dunst=.10)),
    S("l13.14", "tafel", f((1.40, 1.28), .5, (.475, .48)), schild=dict(ecken=TAFEL), fx=dict(dunst=.08)),
    S("l13.19", "tafel", f((1.75, 1.62), (.42, .58), (.42, .42)), schild=dict(ecken=TAFEL)),
    S("l13.21", "tafel", f((1.13, 1.22), .5, (.457, .462)), schild=dict(ecken=TAFEL), dunkel=.80),
    S("l13.24", "tafel", f((1.02, 1.16), .5, .46), schild=dict(ecken=TAFEL, ecken_w=TAFEL_W, zeitraffer=("l13.25", "l13.30e"), jahre=6), fx=dict(schnee=.5)),
    # Der Brief
    S("l14", "brief", f((1.22, 1.38), .5, (.585, .625), px=(-26, 26)), fx=dict(staub=.5)),
    S("l14.3", "brief", f((1.66, 1.82), (.50, .52), (.665, .675), px=(-22, 22)), fx=dict(staub=.5)),
    S("l14.7", "haende", f((1.18, 1.46), (.50, .52), (.575, .555), px=(-24, 24)), fx=dict(staub=.4)),
    S("l14.10", "abzug", f((1.0, 1.10)), foto=dict(ausschnitt=ABZUG, schief=-5, gross=.98), fx=dict(staub=.4)),
    S("l14.12", "foto", f((1.55, 1.75), .5, (.40, .38), px=(-22, 22)), fx=dict(staub=.5)),
    S("l14.15", "abzug", f((1.0, 1.06)), foto=dict(ausschnitt=ABZUG, schief=3, gross=.98, dreht="l14.15+0.10", dauer=.42), fx=dict(staub=.4)),
    S("l14.19", "abzug", f((1.36, 1.48)), foto=dict(ausschnitt=ABZUG, schief=2, gross=1.0, seite="hinten", ort=(.50, .655), kreis="l14.20-0.05"), fx=dict(staub=.4)),
    # Der Detektiv
    S("l15", "detektiv", f((1.03, 1.16), .5, .5, px=(-26, 26)), fx=dict(nebel=(.05, .18))),
    S("l15.4", "buero", f((1.03, 1.20), .5, .5, px=(-28, 28)), fx=dict(staub=.8, flackern=.4)),
    S("l15.8", "detektiv", f((1.62, 1.40), .5, (.60, .57), px=(22, -22)), fx=dict(nebel=(.22, 1.0))),
    # Und du?
    S("l16", "weg", f((1.0, 1.08), .5, .54), weg=dict(grenzen=KINDER, folge=(), zeiten=[]), fx=dict(schnee=.8), dunkel=.66),
    S("l16.3", "brand", f((1.05, 1.20), .5, .46, px=(-24, 24)), fx=dict(brennt=1.0, first=FIRST, glut=[(.5, .52, 330, 760, 60)], **FE), dunkel=.74),
    S("l16.8", "spuren", f((1.66, 1.80), .5, (.695, .70), px=(-18, 18), pz=(0, .10)), fx=dict(schnee=.6), dunkel=.72),
    S("l16.12", "auto", f((1.08, 1.26), .5, (.525, .532), px=(-24, 24)), fx=dict(schnee=.7, dunst=.10), dunkel=.74),
    S("l16.13", "weg", f((1.0, 1.10), .5, .54), weg=dict(grenzen=KINDER, folge=(0, 1, 2, 3, 4), zeiten=["l16.14", "l16.15", "l16.16", "l16.16+0.20", "l16.17"]), fx=dict(schnee=.8), dunkel=.70),
]


def E(art, a0, a1, **k):
    return dict(art=art, a0=a0, a1=a1, **k)


# ---------------------------------------------------------------- Einblendungen
_AUS = ["flur", "tuer"]
TEXTE = [
    E("countdown", "l01-1", "l01.6", von=5, label="KINDER", zeiten=["l01.1+0.10", "l01.2", "l01.2+0.30", "l01.3+0.10", "l01.5"], y=490, gr=330, lgr=92),
    E("zahl", "l01.7", "l01.11", ziel=20, von=0, dauer=.45, fmt="ÜBER {}", label="JAHRE SPÄTER", y=508, gr=284, lgr=90),
    E("gross", "l01.13", "l01.16", text=["WER IST DAS?"], y=1010, gr=150, rand=5, breite=830, x=480),
    E("tafel", "l02", "l02.2", text=["24.12.1945", "HEILIGABEND"], y=430),
    E("pin", "l02.5", "l02.7", ort="fayetteville", text="WEST VIRGINIA", klein="KLEINSTADT IN DEN USA", gr=104, dx=20, dy=-260),
    E("notiz", "l02.7+0.10", "l02.11", kopf="IM HAUS", text=["ELTERN + 9 KINDER"], gr=46),
    E("kinder", "l02.12", "l02.18", zeiten=["l02.12", "l02.12+0.10", "l02.13", "l02.13+0.10", "l02.14"], alter=["14", "12", "9", "8", "5"], y=500, b=176),
    E("klingel", "l03.3", "l03.6", ort=(.49, .640), r=250),
    E("uhr", "l03.3+0.10", "l03.6", zeit="00:30", label="NACHTS", y=470, gr=150),
    E("balken", "l03.9", "l03.13", text=["EIN NAME, DEN", "KEINER KENNT"], zeiten=["l03.9", "l03.10+0.10"], y=362, gr=98, rot=1),
    E("gross", "l03.13", "l03.17", text=["?"], x=640, y=640, gr=470, farbe=(255, 74, 62), rand=7),
    E("notiz", "l03.17+0.15", "l04", kopf="SPÄTER GEKLÄRT", text=["SIE HATTE SICH NUR", "VERWÄHLT"], gr=44, y=566),
    E("uhr", "l04.9", "l05", zeit="01:00", label="NACHTS", y=470, gr=150),
    E("stempel", "l05.8", "l06", text="IN FLAMMEN", y=520, gr=176, dreh=-6, x=540, wucht=30),
    E("modell", "l06.2", "l06.12", raus=[("vater", ["t_eltern"] + _AUS + ["a1"], "l06.2+0.02"), ("mutter", ["t_eltern"] + _AUS + ["a2"], "l06.2+0.12"), ("baby", ["t_eltern"] + _AUS + ["a3"], "l06.3"),
                                        ("marion", ["t_wohn"] + _AUS + ["a4"], "l06.3+0.10"), ("john", ["t_brueder", "flur_o", "treppe_o", "treppe_u", "tuer", "a5"], "l06.4"), ("george", ["t_brueder", "flur_o", "treppe_o", "treppe_u", "tuer", "a6"], "l06.4+0.12")],
      fehlen=["k1", "k2", "k3", "k4", "k5"], rot_ab="l06.8", dauer=.62),
    E("stempel", "l06.11-0.03", "l07", text="5 FEHLEN", y=880, gr=190, dreh=-6, x=500, wucht=32),
    E("luecke", "l07.10+0.10", "l08", **LEITER),
    E("stempel", "l07.11-0.04", "l07.14-0.03", text="WEG!", y=560, gr=230, dreh=-7, x=540, wucht=28),
    E("balken", "l07.14", "l08", text=["SONST IMMER HIER"], y=420, gr=116, rot=0),
    E("haken", "l08.11", "l08.13", text=["LASTER 1", "LASTER 2"], zeiten=["l08.11", "l08.12"], y=410, gr=128, ohne=True),
    E("stempel", "l08.15", "l08.18", text="SPRINGT NICHT AN", y=560, gr=122, dreh=-6, x=540, wucht=30),
    E("haken", "l08.18", "l09", text=["GESTERN", "HEUTE"], zeichen=["ja", "nein"], zeiten=["l08.18+0.10", "l08.22+0.06"], y=400, gr=128),
    E("weg", "l09.3", "l09.8", km="4 KM", d1=(255, 4)),
    E("zahl", "l09.12", "l10", ziel=7, von=1, dauer=.5, label="STUNDEN SPÄTER", y=500, gr=360, lgr=88),
    E("uhr", "l10", "l10.5", zeit="08:00", label="MORGENS", y=470, gr=150),
    E("gross", "l10.12", "l10.17", text=["DAS VERSTEHT", "BIS HEUTE KEINER"], y=412, gr=132, nach=.18, rand=4),
    E("kinder", "l10.17", "l10.21", zeiten=["l10.17", "l10.17+0.06", "l10.17+0.12", "l10.18", "l10.18+0.06"], weg=["l10.19", "l10.19+0.10", "l10.19+0.20", "l10.20", "l10.20+0.10"], y=520, b=184),
    E("stempel", "l10.24-0.04", "l11", text="KEINE KNOCHEN", y=540, gr=150, dreh=-6, x=540, wucht=32),
    E("haken", "l11.6", "l11.10", text=["VERBRANNT"], zeiten=["l11.8-0.05"], y=410, gr=140),
    E("stempel", "l11.13-0.02", "l12", text="DURCHGESCHNITTEN", y=520, gr=120, dreh=-6, x=540, wucht=34),
    E("notiz", "l11.13+0.05", "l12", kopf="SPÄTER", text=["EIN DIEB GAB DAS ZU"], gr=46),
    E("tafel", "l12", "l12.5", text=["OKTOBER", "1945"], y=430, rechts=766),
    E("zitat", "l12.10", "l12.14", text=["DEIN HAUS GEHT", "IN RAUCH AUF"], wer="DROHUNG AN DEN VATER, 1945", y=440, gr=102),
    E("zitat", "l12.16", "l13", text=["DEINE KINDER", "WERDEN VERNICHTET"], wer="DROHUNG AN DEN VATER, 1945", y=440, gr=102),
    E("notiz", "l13+0.10", "l13.6", kopf="OFFIZIELL", text=["UNFALL,", "DEFEKTE LEITUNG"], gr=46),
    E("gross", "l13.9-0.05", "l13.11", text=["TOT?"], y=540, gr=300, farbe=(255, 74, 62), rand=6),
    E("zahl", "l13.21", "l13.24", ziel=10000, von=0, dauer=.5, label="DOLLAR BELOHNUNG", y=452, gr=206, lgr=66),
    E("zahl", "l13.25", "l14", ziel=1989, von=1952, dauer=1.45, roh=True, label="FAST 40 JAHRE", y=430, gr=210, lgr=74),
    E("stempel", "l14.5-0.02", "l14.7", text="OHNE ABSENDER", y=520, gr=142, dreh=-6, x=540, wucht=26),
    E("balken", "l14.20-0.05", "l15", text=["NAME IHRES SOHNES"], y=400, gr=112, rot=0),
    E("balken", "l15.4", "l15.8", text=["KEIN ANRUF."], zeiten=["l15.4+0.06"], y=420, gr=128, rot=1),
    E("stempel", "l15.10-0.02", "l16", text="NIE WIEDER GEHÖRT", y=540, gr=116, dreh=-6, x=540, wucht=28),
    E("gross", "l16", "l16.3", text=["WAS GLAUBST DU?"], y=440, gr=170, rand=4),
    E("antwort", "l16.3", "l16.13", text=["FEUER", "ENTFÜHRT"], zeiten=["l16.6-0.05", "l16.12-0.05"], y=560),
    E("gross", "l16.13", 1e9, text=["NÄCHSTE AKTE?"], y=470, gr=160),
    E("folgen", "l16.13", 1e9, y=720),
]
OHNE_UT = ({("l01", 0), ("l01", 1), ("l02", 1), ("l06", 11), ("l06", 12), ("l07", 11), ("l11", 13), ("l14", 5), ("l14", 6)} | {("l01", k) for k in range(7, 11)}
           | {("l12", k) for k in range(10, 21)} | {("l13", k) for k in (21, 22, 23, 28, 29, 30)} | {("l16", k) for k in (0, 1, 2, 6, 12, 13, 14, 15, 16, 17)})     # steht schon groß im Bild


_ANKER = re.compile(r"l\d+(?:\.\d+e?)?(?:[+-][\d.]+)?")


def _tief(e):
    """Alle Anker in einer verschachtelten Angabe durch Sekunden ersetzen."""
    if isinstance(e, str):
        return zeit(e) if _ANKER.fullmatch(e) else e
    if isinstance(e, dict):
        return {k: _tief(v) for k, v in e.items()}
    if isinstance(e, (list, tuple)):
        return type(e)(_tief(v) for v in e)
    return e


def _sekunden(e, t0):
    """Anker in fx (blitze, leuchten) durch Sekunden ersetzen; Zahlen zählen ab dem Schnitt."""
    e = dict(e)
    for k in ("first_ab", "first_bis", "lampen_aus"):
        if isinstance(e.get(k), str):
            e[k] = zeit(e[k])
    for k in ("blitze", "leuchten"):
        if k in e:
            e[k] = tuple((zeit(q[0]) if isinstance(q[0], str) else t0 + q[0], *q[1:]) for q in e[k])
    return e


_TIEF = ("weg", "wechsel", "uhr", "ball", "schild", "foto")


@functools.lru_cache(1)
def schnitte():
    S_ = []
    for s in SCHNITTE:
        t = 0.0 if not S_ else auf_beat(zeit(s["von"]) - .02)
        if S_ and t <= S_[-1]["t0"] + .30:                       # zu dicht am vorigen Schnitt: eine Achtel später
            t = S_[-1]["t0"] + ACHTEL * 2
        S_.append(dict(s, t0=round(t * 30) / 30, fx=_sekunden(s.get("fx", {}), t), **{k: _tief(s[k]) for k in _TIEF if k in s}))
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
        for q in ("streich", "still", "bei", "weg", "rot_ab", "faehrt", "raus"):
            if q in e:
                o[q] = _tief(e[q])
        if isinstance(o.get("text"), list):
            o["text"] = tuple(o["text"])
        out.append(o)
    return out


# ---------------------------------------------------------------- Untertitel
_KLEB = set("der die das den dem des ein eine einen einem einer eines ihr ihre ihren ihrer ihrem dein sein seinen und oder in im am an auf aus mit von vom zu zum zur bei bis für nach vor so wie dass".upper().split())


def _teilen(W, danach):
    """Einen Satzteil in Untertitel-Gruppen teilen: kurz genug zum Lesen, lang genug zu sehen, kein Artikel allein am Zeilenende."""
    n = len(W)
    best = [(0.0, None)] + [(1e9, None)] * n
    for j in range(1, n + 1):
        for i in range(max(0, j - 6), j):
            c = sum(len(q[0]) + 1 for q in W[i:j]) - 1
            d = (W[j][1] if j < n else danach) - W[i][1]
            k = 1 + 7 * max(0, .50 - d) + .30 * max(0, c - 18) + 1.0 * max(0, j - i - 4) + (60 if c > 26 and j - i > 1 else 0) + (.45 if j < n and W[j - 1][0] in _KLEB else 0)
            if best[i][0] + k < best[j][0]:
                best[j] = (best[i][0] + k, i)
    out, j = [], n
    while j:
        i = best[j][1]
        out.append(list(W[i:j]))
        j = i
    return out[::-1]


@functools.lru_cache(1)
def _ut():
    teile = []                                                   # Satzteile: bis zum nächsten Satzzeichen oder zu einem Wort, das schon groß im Bild steht
    for lid, z in timeline()["zeilen"].items():
        gr = []
        for k, (w, a, e) in enumerate(z["woerter"]):
            if (lid, k) in OHNE_UT:
                if gr:
                    teile.append((gr, a))
                gr = []
                continue
            gr.append((w.rstrip(".,:").upper().replace("ß", "SS"), a, e))
            if w[-1] in ".,:!?":
                teile.append((gr, None))
                gr = []
        if gr:
            teile.append((gr, None))
    out = []
    for i, (gr, ende) in enumerate(teile):
        danach = ende if ende is not None else min(gr[-1][2] + .28, teile[i + 1][0][0][1] if i + 1 < len(teile) else 1e9)
        out += _teilen(gr, danach)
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
STELLEN = (("l01.5", 1), ("l05.5", 2), ("l06.12", 1), ("l10.24", 2))     # Wort mit Einschlag, davor so viele Schläge Ruhe (nur mit Beat)


def schluessel():
    """Einschläge: das letzte Kind weg, das Haus fängt Feuer, „fehlen“, „nichts“."""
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
