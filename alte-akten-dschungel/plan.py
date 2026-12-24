"""Schnittplan Fall 06: welches Bild bei welchem Wort, welche Einblendung, Untertitel, Beat-Aussetzer. Zeiten kommen aus timeline.json.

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
KI = ("dach wolken gewitter flughafen treppe kabine fenster forscher abschluss vater propeller fluegel haende panik aufwachen roentgen brille schuh urwald "
      "suchflug kronen vaterkind bach fluss waten nacht bonbons boot huette kanister verband hund arbeiter goettin kanu biologin station").split()
for _n in KI:
    BILDER[_n] = dict(datei=f"bilder/fertig/{_n}.jpg", tiefe=f"bilder/fertig/{_n}_t.png")
for _n in ("karte", "karte_nah"):
    BILDER[_n] = dict(datei=f"raum/bild/{_n}.jpg", skala=1.5, marke="KARTE · VEREINFACHT", linse=47, mitte=.13)
for _n, _s in (("sturz", "sturz"), ("kopf", "kopfueber"), ("weit", "weit"), ("flug", "flug"), ("bruch", "bruch"), ("suche", "suche")):     # Animationen aus sturz.py
    BILDER[_n] = dict(szene=_s, marke="3D-MODELL")
BILDER["roentgen"]["mitte"] = .11
# Wasserflächen (Vielecke 0…1), Strömung in Pixeln je Sekunde, Höhe des Horizonts
WASSER = dict(
    bach=dict(poly=[[(.355, .473), (.291, .506), (.244, .521), (.270, .551), (.355, .557), (.372, .579), (.256, .597), (.085, .609), (0, .665), (0, 1), (1, 1), (1, .641), (.909, .613), (.795, .579), (.717, .561), (.625, .571), (.547, .561), (.568, .535), (.646, .522), (.597, .490), (.551, .474)]], fluss=(0, 90), hoch=.44),
    waten=dict(poly=[[(0, .705), (.128, .681), (.234, .641), (.234, .621), (.341, .595), (.401, .595), (.372, .659), (.256, .804), (.284, .813), (.483, .816), (.561, .816), (.682, .795), (.625, .657), (.604, .597), (.710, .599), (.739, .633), (.795, .669), (1, .699), (1, 1), (0, 1)], [(.412, .669), (.423, .725), (.463, .728), (.483, .789), (.298, .801), (.358, .725)], [(.591, .725), (.614, .669), (.662, .785), (.561, .789), (.565, .728)]], fluss=(0, 60), hoch=.57),
    fluss=dict(poly=[[(.469, .314), (.405, .333), (.412, .353), (.440, .377), (.443, .417), (.426, .449), (.415, .497), (.426, .545), (.415, .609), (.409, .665), (.398, .721), (.372, .785), (.358, .849), (.372, .921), (.381, 1), (.724, 1), (.710, .921), (.682, .849), (.639, .785), (.604, .721), (.597, .641), (.589, .577), (.561, .529), (.547, .481), (.557, .433), (.547, .393), (.504, .373), (.490, .345), (.497, .317)], [(.537, .255), (.619, .261), (.571, .287), (.540, .298), (.511, .314), (.490, .317), (.528, .280)]], fluss=(0, 30), hoch=.12, skala=.35, stark=.5, glanz=.28),
    boot=dict(poly=[[(0, .389), (.909, .375), (.994, .401), (.938, .449), (.874, .481), (.838, .513), (.795, .521), (.824, .449), (.827, .405), (.767, .403), (.526, .469), (.291, .517), (.284, .473), (.185, .457), (.097, .489), (.085, .553), (.131, .593), (.213, .696), (.128, .833), (0, .954)], [(.213, .697), (.355, .662), (.597, .597), (.774, .525), (.810, .545), (.795, .589), (.710, .617), (.625, .665), (.554, .705), (.469, .745), (.327, .801), (.284, .865), (.185, .929), (.128, 1), (0, 1), (0, .954), (.128, .833)]], fluss=(40, 10), hoch=.36),
    kanu=dict(poly=[[(0, .346), (.500, .334), (1, .343), (1, .471), (.597, .471), (.594, .401), (.526, .389), (.469, .401), (.452, .471), (0, .479)], [(0, .481), (.426, .474), (.381, .486), (.213, .530), (.051, .571), (0, .572)], [(0, .599), (.114, .597), (.256, .561), (.372, .513), (.270, .633), (.156, .753), (.043, .881), (0, .921)], [(.602, .474), (1, .474), (1, .551), (.923, .559), (.838, .543), (.682, .497), (.646, .484)], [(.682, .522), (.810, .562), (.881, .585), (.795, .613), (.776, .641), (.710, .585)]], fluss=(0, 34), hoch=.56),
    goettin=dict(poly=[[(0, .720), (.337, .720), (.349, .740), (.240, .774), (.102, .805), (.216, .839), (.397, .839), (.517, .825), (.673, .808), (.721, .781), (.709, .747), (.655, .730), (.649, .713), (1, .707), (1, 1), (0, 1)], [(.288, .611), (.387, .591), (.367, .707), (.343, .719), (.156, .719), (.138, .679), (.180, .645), (.284, .645)], [(.611, .581), (.709, .584), (.716, .632), (.769, .635), (.883, .652), (.887, .710), (.649, .710), (.627, .666)]], fluss=(30, 20), hoch=.56),
)
for _n, _w in WASSER.items():
    BILDER[_n]["wasser"] = _w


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
W_ = dict(wasser=True)                                                     # Wasser fließt
ST = dict(strahlen=dict(staerke=.30))                                      # Sonnenstrahlen
SCHNITTE = [
    # Dreitausend Meter
    S("l01", "sturz", f((1.0, 1.08)), sturz=dict(film=("oben", 0, 1.0), gross=(.98, 1.12), breite=(1500, 900), dreh=(-25, 40), ort=(.5, .62), wolken=((760, 900, .50), (1350, 900, .56)))),
    S("l01.4", "kopf", f((1.0, 1.10)), kopf=dict(film=("seite", 0, 1.0), grund="wolken", gross=(.94, 1.02), dreh=(-7, 5), ort=(.60, .41), zoom=1.35)),
    S("l01.7", "sturz", f((1.0, 1.12)), sturz=dict(film=("oben", 44, 1.0), gross=(1.14, 1.32), breite=(760, 420), dreh=(60, 150), ort=(.50, .67), wolken=((420, 700, .52),), wseed=3)),
    S("l01.9", "sturz", f((1.0, 1.05)), sturz=dict(film=("oben", 74, 1.0), gross=(.95, .30), breite=(420, 120), dreh=(150, 250), ort=(.5, .50), wolken=((200, 500, .54),), wseed=5)),
    # Heiligabend 1971
    S("l02", "flughafen", f((1.02, 1.14), .5, .5, px=(-34, 34), pz=(0, .14)), fx=dict(dunst=.12)),
    S("l02.2", "karte", f((1.0, 1.32), (.5, .47), (.5, .47)), fx=dict(dunst=.05)),
    S("l02.3", "treppe", f((1.30, 1.19), .5, (.424, .434), px=(32, -32)), fx=dict(staub=.4)),
    S("l02.5", "kabine", f((1.03, 1.16), .5, .5, px=(-30, 30), pz=(0, .16)), fx=dict(staub=.6)),
    S("l02.9", "kabine", f((1.55, 1.42), .5, .46, px=(26, -26)), fx=dict(staub=.4, flackern=.6), dunkel=.55),
    # Siebzehn, Tochter deutscher Forscher
    S("l03", "fenster", f((1.03, 1.18), (.5, .46), (.5, .47), px=(-34, 34)), fx=dict(tropfen=.0, staub=.5)),
    S("l03.3", "forscher", f((1.20, 1.05), .5, .5, px=(32, -32)), fx=dict(staub=.5, dunst=.12)),
    S("l03.5", "forscher", f((1.62, 1.50), (.46, .54), (.56, .52), px=(26, -26)), fx=dict(staub=.5, dunst=.12)),
    S("l03.7", "abschluss", f((1.03, 1.17), .5, .5, px=(-34, 34), pz=(0, .14)), fx=dict(staub=.8)),
    S("l03.11", "abschluss", f((1.62, 1.48), (.44, .55), (.55, .50), px=(26, -26)), fx=dict(staub=.8)),
    S("l03.14", "kabine", f((1.24, 1.08), .5, .5, px=(28, -28)), fx=dict(staub=.6)),
    S("l03.17", "fenster", f((1.52, 1.66), (.56, .52), (.42, .44), px=(-26, 26)), fx=dict(staub=.4)),
    S("l03.20", "fenster", f((1.42, 1.28), (.42, .46), (.58, .54), px=(26, -26)), fx=dict(staub=.4)),
    # Die Warnung
    S("l04", "vater", f((1.03, 1.18), .5, .5, px=(-34, 34), pz=(0, .14)), fx=dict(staub=.5, dunst=.10)),
    S("l04.4", "vater", f((1.66, 1.52), (.44, .52), (.50, .54), px=(24, -24)), fx=dict(staub=.5)),
    S("l04.6", "flughafen", f((1.50, 1.36), (.40, .56), (.40, .42), px=(26, -26)), fx=dict(dunst=.16, regen=.5), dunkel=.62),
    S("l04.10", "propeller", f((1.04, 1.20), .5, .5, px=(-30, 30)), fx=dict(regen=.8)),
    # Gewitter
    S("l05", "karte_nah", f((1.04, 1.24), (.5, .52), (.5, .47)), fx=dict(dunst=.06)),
    S("l05.3", "gewitter", f((1.02, 1.30), (.5, .5), (.5, .52), px=(-26, 26)), fx=dict(leuchten=[("l05.3+0.10", .55, .30, .16, 1.0), ("l05.4+0.30", .40, .42, .12, .8)], dunst=.10)),
    S("l05.6", "flug", f((1.0, 1.12)), flug=dict(film=("flug", 0, 1.0), grund="wolken", gross=1.45, ort=(.50, .42)), fx=dict(regen=.8, leuchten=[("l05.7+0.05", .3, .25, .15, .9)])),
    S("l05.8", "fluegel", f((1.03, 1.14), .5, .5, px=(-30, 30)), fx=dict(tropfen=1.0, blitze=[("l05.9", .575, .235, .425, .468, 5, 1.0)]), beben=.5),
    S("l05.10", "flug", f((1.10, 1.22)), flug=dict(film=("flug", 34, 1.0), grund="wolken", gross=1.75, ort=(.50, .43), vorn=.4), fx=dict(regen=.8, blitze=[("l05.10+0.02", .74, -.02, .50, .44, 9, 1.2)]), beben=1.0),
    S("l05.12", "panik", f((1.22, 1.08), .5, .5, px=(32, -32), dreh=(-3, 3)), fx=dict(leuchten=[("l05.13", .12, .42, .16, .75)], flackern=.8), beben=.9),
    S("l05.16", "haende", f((1.03, 1.17), .5, .5, px=(-28, 28)), fx=dict(leuchten=[("l05.16+0.15", .2, .3, .25, .9), ("l05.19", .8, .3, .25, .7)], staub=.4), beben=.5),
    S("l05.20", "flug", f((1.04, 1.12)), flug=dict(film=("flug", 10, 1.0), grund="wolken", gross=1.45, ort=(.50, .43)), fx=dict(regen=.8, blitze=[("l05.21", .22, -.02, .40, .40, 13, 1.0)]), beben=.8),
    S("l05.22", "bruch", f((1.0, 1.08)), bruch=dict(film=("bruch", 0, .9), grund="wolken", gross=1.45, ort=(.50, .44)), fx=dict(regen=.5), beben=1.0),
    S("l05.25", "bruch", f((1.25, 1.10)), bruch=dict(film=("bruch", 20, .75), grund="wolken", gross=1.80, ort=(.46, .44)), fx=dict(regen=.5), beben=.8),
    # Stille
    S("l06", "weit", f((1.0, 1.16), .5, (.46, .50)), weit=dict(film=("seite", 16, .8), grund="wolken", gross=.20, bahn=(.56, .33, .50, .52)), flacker=.6),
    S("l06.5", "kopf", f((1.0, 1.12)), kopf=dict(film=("seite", 80, 1.0), grund="wolken", gross=(1.00, 1.06), dreh=(-8, 8), ort=(.50, .395))),
    S("l06.8", "kopf", f((1.0, 1.10)), kopf=dict(film=("seite", 38, 1.0), grund="wolken", gross=(1.22, 1.34), dreh=(9, -4), ort=(.54, .45), zoom=1.7)),
    S("l06.11", "sturz", f((1.0, 1.10)), sturz=dict(film=("oben", 18, 1.0), gross=(1.55, 1.75), breite=(900, 620), dreh=(-60, 10), ort=(.60, .52), wolken=((500, 600, .50),), wseed=7)),
    S("l06.14", "weit", f((1.30, 1.10), .5, (.52, .48)), weit=dict(film=("seite", 62, 1.0), grund="wolken", gross=.30, bahn=(.42, .36, .52, .48))),
    S("l06.17", "kopf", f((1.0, 1.10)), kopf=dict(film=("seite", 86, 1.0), grund="wolken", gross=(.86, .78), dreh=(-9, 9), ort=(.50, .445), zoom=1.6)),
    S("l06.20", "kopf", f((1.0, 1.14)), kopf=dict(film=("seite", 58, 1.0), grund="wolken", gross=(1.28, 1.40), dreh=(12, -8), ort=(.67, .47), zoom=1.9, dunst=.75, vorn=.60), fx=dict(wind=.9)),
    S("l06.23", "sturz", f((1.0, 1.06)), sturz=dict(film=("oben", 40, 1.0), gross=(1.06, .88), breite=(560, 260), dreh=(0, 130), ort=(.64, .52), wolken=((330, 520, .52),), wseed=9)),
    S("l06.27", "sturz", f((1.0, 1.0)), sturz=dict(breite=(260, 9), dreh=(130, 250), wolken=(), kranz=.8, wackeln=1.6)),
    # Der nächste Morgen
    S("l07", "aufwachen", f((1.12, 1.03), .5, .5, dreh=(-5, 2)), fx=dict(strahlen=dict(staerke=.42, quelle=(.5, -.05)), unscharf=(34, 5), lider=True, blaetter=.7), flacker=1.25),               # der Aufprall: ein Lichtschlag, dann schwarz
    S("l07.4", "aufwachen", f((1.30, 1.50), (.5, .52), (.42, .38), dreh=(2, -2)), fx=dict(strahlen=dict(staerke=.42, quelle=(.5, -.05)), blaetter=1.0)),
    S("l07.8", "roentgen", f((1.08, 1.62), (.53, .72), (.46, .39), px=(-18, 18)), fx=dict(staub=.3)),
    S("l07.11", "kronen", f((1.30, 1.12), .5, .5, px=(28, -28)), fx=dict(blaetter=.8)),
    S("l07.13", "brille", f((1.04, 1.20), .5, .5, px=(-28, 28)), fx=dict(staub=.4, **ST)),
    S("l07.16", "schuh", f((1.40, 1.26), .5, (.372, .398), px=(28, -28)), fx=dict(blaetter=.6, **ST)),
    S("l07.19", "urwald", f((1.30, 1.06), .5, (.58, .5), px=(-34, 34), pz=(.10, 0)), fx=dict(dunst=.16, blaetter=.8)),
    S("l07.22", "sturz", f((1.0, 1.0)), sturz=dict(breite=(26, 1500), dreh=(0, 30), wolken=(), kranz=.0, wackeln=.0, my=-.12)),
    # Die Suche
    S("l08", "suche", f((1.0, 1.10)), suche=dict(gross=.34, ph=-1.5, bahn=(.5, .37, .24, .10))),
    S("l08.3", "suchflug", f((1.04, 1.22), .5, (.5, .46), px=(-30, 30)), fx=dict(dunst=.10)),
    S("l08.4", "kronen", f((1.03, 1.18), .5, .5, px=(-32, 32), pz=(0, .16)), fx=dict(blaetter=1.0, **ST)),
    S("l08.8", "suche", f((1.35, 1.12)), suche=dict(gross=.26, breite=330)),
    # Der Rat des Vaters
    S("l09", "nacht", f((1.32, 1.18), .5, (.438, .444), px=(30, -30)), fx=dict(regen=.7, dunst=.10)),
    S("l09.5", "vaterkind", f((1.03, 1.17), .5, .5, px=(-34, 34), pz=(0, .14)), fx=dict(blaetter=.8, **ST)),
    S("l09.9", "vaterkind", f((1.60, 1.46), (.46, .54), (.52, .55), px=(26, -26)), fx=dict(blaetter=.8, **ST)),
    S("l09.12", "urwald", f((1.12, 1.40), .5, (.52, .58), px=(-34, 34)), fx=dict(dunst=.20, blaetter=.6)),
    S("l09.16", "bach", f((1.02, 1.16), .5, .5, px=(-28, 28), pz=(0, .18)), fx=dict(blaetter=.5, **W_, **ST)),
    S("l09.20", "bach", f((1.52, 1.40), (.46, .54), (.62, .60), px=(24, -24)), fx=dict(blaetter=.5, **W_)),
    S("l09.23", "fluss", f((1.03, 1.18), .5, .5, px=(-26, 26)), fx=dict(dunst=.10, **W_)),
    S("l09.26", "fluss", f((1.60, 1.44), (.5, .52), (.40, .42), px=(20, -20)), fx=dict(dunst=.10, **W_)),
    # Tagelang
    S("l10", "waten", f((1.03, 1.18), .5, .5, px=(-32, 32), pz=(0, .16)), fx=dict(dunst=.10, **W_, **ST)),
    S("l10.4", "nacht", f((1.17, 1.28), .5, (.440, .447), px=(-28, 28)), fx=dict(regen=.8)),
    S("l10.5", "schuh", f((1.44, 1.30), (.5, .5), (.455, .465), px=(24, -24)), fx=dict(blaetter=.5, **ST)),
    S("l10.8", "waten", f((1.72, 1.56), (.5, .5), (.48, .50), px=(24, -24)), fx=dict(dunst=.12, **W_)),
    S("l10.11", "bonbons", f((1.34, 1.46), .5, (.378, .386), px=(-26, 26)), fx=dict(regen=.45)),
    # Das Boot
    S("l11", "fluss", f((1.10, 1.26), .5, (.52, .56), px=(-26, 26)), fx=dict(dunst=.14, **W_)),
    S("l11.3", "waten", f((1.36, 1.22), .5, .52, px=(26, -26)), fx=dict(dunst=.16, **W_), dunkel=.80),
    S("l11.5", "boot", f((1.03, 1.18), .5, .5, px=(-32, 32), pz=(0, .14)), fx=dict(dunst=.16, **W_)),
    S("l11.10", "huette", f((1.20, 1.05), .5, .5, px=(32, -32)), fx=dict(dunst=.16, kaefer=.8)),
    S("l11.13", "huette", f((1.60, 1.75), (.5, .5), (.46, .45), px=(-22, 22)), fx=dict(dunst=.12, kaefer=.8)),
    S("l11.15", "kanister", f((1.03, 1.20), .5, .5, px=(-28, 28)), fx=dict(staub=.9)),
    S("l11.19", "verband", f((1.18, 1.05), .5, .5, px=(28, -28)), fx=dict(staub=.6)),
    S("l11.23", "verband", f((1.50, 1.64), (.5, .5), (.50, .50), px=(-22, 22)), fx=dict(staub=.6)),
    S("l11.26", "hund", f((1.03, 1.17), .5, .5, px=(-32, 32), pz=(0, .14)), fx=dict(staub=.4, kaefer=.5)),
    S("l11.31", "hund", f((1.62, 1.48), (.46, .52), (.58, .56), px=(24, -24)), fx=dict(staub=.4)),
    # Die Wassergöttin
    S("l12", "arbeiter", f((1.03, 1.17), .5, .5, px=(-34, 34), pz=(0, .14)), fx=dict(dunst=.14, **ST)),
    S("l12.5", "arbeiter", f((1.75, 1.60), (.5, .5), (.44, .45), px=(24, -24)), fx=dict(dunst=.14)),
    S("l12.9", "goettin", f((1.60, 1.42), .5, (.40, .44), px=(-24, 24)), fx=dict(kaefer=1.0, **W_)),
    S("l12.12", "goettin", f((1.10, 1.24), .5, .44, px=(-28, 28)), fx=dict(kaefer=1.0, dunst=.12, **W_)),
    # Gerettet
    S("l13", "urwald", f((1.40, 1.20), .5, (.56, .52), px=(30, -30)), fx=dict(dunst=.14, blaetter=.8, **ST)),
    S("l13.3", "sturz", f((1.0, 1.0)), sturz=dict(breite=(260, 700), dreh=(20, 70), wolken=((900, 260, .54),), kranz=.0, wackeln=.0)),
    S("l13.6", "kanu", f((1.02, 1.16), .5, .5, px=(-30, 30), pz=(0, .14)), fx=dict(dunst=.10, **W_)),
    # Das Verrückteste
    S("l14", "nacht", f((1.40, 1.26), (.5, .5), (.40, .42), px=(26, -26)), fx=dict(regen=.4, kaefer=.8), dunkel=.70),
    S("l14.3", "kronen", f((1.10, 1.28), .5, .5, px=(-30, 30)), fx=dict(blaetter=1.0, **ST), dunkel=.70),
    S("l14.7", "biologin", f((1.03, 1.17), .5, .5, px=(-32, 32), pz=(0, .14)), fx=dict(dunst=.12, kaefer=1.0)),
    S("l14.10", "station", f((1.20, 1.05), .5, .5, px=(30, -30)), fx=dict(dunst=.10, kaefer=1.0)),
    S("l14.13", "station", f((1.45, 1.70), .5, (.46, .44), px=(-22, 22)), fx=dict(dunst=.10, kaefer=1.0)),
    # Und du?
    S("l15", "sturz", f((1.0, 1.06)), sturz=dict(film=("oben", 6, 1.0), gross=(.90, 1.00), breite=(1500, 1000), dreh=(-30, 20), ort=(.5, .60), wolken=((700, 700, .50),), wseed=11), dunkel=.62),
    S("l15.3", "urwald", f((1.05, 1.22), .5, (.5, .55), px=(-32, 32), pz=(0, .16)), fx=dict(dunst=.16, blaetter=.8), dunkel=.66),
    S("l15.7", "wolken", f((1.05, 1.18), .5, .5, px=(-20, 20)), fx=dict(leuchten=[("l15.8", .3, .3, .2, .7), ("l15.11", .7, .4, .2, .8)], regen=.4), dunkel=.60),
]


def E(art, a0, a1, **k):
    return dict(art=art, a0=a0, a1=a1, **k)


# ---------------------------------------------------------------- Einblendungen
TEXTE = [
    E("zahl", "l01-1", "l01.4", ziel=3000, label="METER FREIER FALL", y=490, gr=330, lgr=92),
    E("hoehe", "l01.4", "l01.9", von=2640, bis=1180),
    E("stempel", "l01.7-0.02", "l01.9", text="OHNE FALLSCHIRM", y=905, gr=115, dreh=-6, x=474, wucht=26),
    E("stempel", "l01.10", "l02", text="SIE ÜBERLEBT", y=560, gr=182, dreh=-6, x=540, wucht=32),
    E("tafel", "l02", "l02.2", text=["24.12.1971", "HEILIGABEND"], y=430),
    E("pin", "l02.2", "l02.3", ort="peru", text="PERU", klein="SÜDAMERIKA", gr=150, dx=90, dy=-250),
    E("zahl", "l02.3", "l02.5", ziel=92, dauer=.45, label="MENSCHEN AN BORD", y=520, gr=380, lgr=92),
    E("sitzplan", "l02.5", "l03", weg="l02.10"),
    E("zahl", "l03", "l03.3", ziel=17, von=1, dauer=.45, label="JAHRE ALT", y=500, gr=330, lgr=92),
    E("balken", "l03.3", "l03.7", text=["TOCHTER DEUTSCHER", "FORSCHER"], zeiten=["l03.3", "l03.6-0.05"], y=420, gr=118, rot=1),
    E("tafel", "l03.7", "l03.14", text=["23.12.1971", "ABSCHLUSS"], zeiten=["l03.7", "l03.12-0.10"], y=430),
    E("balken", "l03.14", "l03.20", text=["FENSTERPLATZ", "VORLETZTE REIHE"], zeiten=["l03.14+0.05", "l03.18-0.05"], y=420, gr=104, rot=0),
    E("balken", "l03.20", "l04", text=["NEBEN IHRER MUTTER"], y=420, gr=112, rot=0),
    E("balken", "l04", "l04.6", text=["DER VATER", "WARNT NOCH!"], zeiten=["l04", "l04.5-0.10"], y=420, gr=124, rot=1),
    E("tafel", "l04.6", "l04.10", text=["FLUG 1    OK", "FLUG 2    OK", "FLUG 3    OK", "DIESER  NEIN"], zeiten=["l04.6", "l04.7", "l04.8", "l04.9"], y=412, rechts=905, kreuz=3, bei="l04.10-0.10"),
    E("stempel", "l04.11", "l05", text="NICHT DIESE!", y=600, gr=184, dreh=-7, x=540, wucht=32),
    E("strecke", "l05", "l05.3", start="lima", ziel="pucallpa", ende="absturz", namen=["LIMA", "PUCALLPA"], ab=.02, dauer=.40, d1=(150, 70), d2=(90, -90)),
    E("stempel", "l05.9", "l05.12", text="BLITZEINSCHLAG", y=560, gr=150, dreh=-6, x=540, wucht=34),
    E("balken", "l05.12", "l05.16", text=["IHRE MUTTER:"], y=430, gr=120, rot=0),
    E("zitat", "l05.16", "l05.20", text=["JETZT IST", "ALLES AUS"], wer="SO ERINNERT SICH DIE TOCHTER", y=476, gr=166),
    E("gross", "l06.4-0.15", "l06.5", text=["STILLE."], y=470, gr=150, rand=4),
    E("stempel", "l06.13-0.04", "l06.14", text="ANGESCHNALLT", y=500, gr=160, dreh=-6, x=540, wucht=22),
    E("haken", "l06.17", "l06.20", text=["FLUGZEUG"], zeiten=["l06.18-0.05"], y=400, gr=150),
    E("hoehe", "l06.20", "l07", von=980, bis=0),
    E("hud", "l07.4", "l07.8", text="25. DEZEMBER 1971 · MORGEN"),
    E("karte", "l07.8", "l07.19", kopf="NACH DEM STURZ", zeilen=[("SCHLÜSSELBEIN", "GEBROCHEN"), ("SCHNITTE", "TIEF"), ("BRILLE", "WEG"), ("EIN SCHUH", "WEG")], zeiten=["l07.8", "l07.11", "l07.13", "l07.16"], y=372, breite=850),
    E("ziel", "l07.10-0.05", "l07.11", ort=(.815, .335), r=150),
    E("ziel", "l07.22", "l08", x=540, y=830, r=120, text="SIE", ty=190, gr=110),
    E("hud", "l08", "l08.4", text="SUCHE LÄUFT"),
    E("balken", "l08.4", "l08.8", text=["VON OBEN:", "NUR BAUMKRONEN"], zeiten=["l08.4", "l08.7-0.05"], y=420, gr=112, rot=1),
    E("ziel", "l08.8", "l09", x=560, y=880, r=130, text="SIE IST GENAU HIER", ty=-270, gr=96),
    E("balken", "l09.5", "l09.12", text=["DER RAT", "IHRES VATERS"], zeiten=["l09.5", "l09.7-0.05"], y=420, gr=120, rot=1),
    E("balken", "l09.12", "l09.16", text=["VERIRRT?"], y=430, gr=170, rot=0),
    E("kette", "l09.16", "l10", text=["BACH SUCHEN", "IHM FOLGEN", "MENSCHEN"], zeiten=["l09.16", "l09.20", "l09.26"], y=400, gr=118),
    E("striche", "l10", "l10.5", von=1, zeiten=["l10.1", "l10.2", "l10.3", "l10.4", "l10.4+0.12", "l10.4+0.24"], y=470),
    E("balken", "l10.5", "l11", text=["1 SCHUH", "1 DÜNNES KLEID", "1 TÜTE BONBONS"], zeiten=["l10.5", "l10.8", "l10.11"], y=410, gr=118, rot=2),
    E("zahl", "l11", "l11.5", ziel=10, von=6, dauer=.5, label="TAGE ALLEIN", y=510, gr=360, lgr=96),
    E("balken", "l11.6", "l11.10", text=["EIN BOOT!"], y=430, gr=170, rot=0),
    E("balken", "l11.10", "l11.15", text=["UND EINE HÜTTE"], zeiten=["l11.11"], y=430, gr=124, rot=0),
    E("balken", "l11.16", "l11.19", text=["BENZIN"], zeiten=["l11.18-0.06"], y=430, gr=190, rot=0),
    E("stempel", "l11.21", "l11.26", text="NICHT NACHMACHEN!", y=470, gr=122, dreh=-5, x=540, wucht=18),
    E("balken", "l11.26", "l12", text=["GELERNT VOM VATER:", "BEIM EIGENEN HUND"], zeiten=["l11.27", "l11.31"], y=420, gr=104, rot=1),
    E("hud", "l12", "l12.5", text="TAG 11 · WALDARBEITER"),
    E("gross", "l12.12", "l13", text=["WASSERGÖTTIN?!"], y=455, gr=170, rand=5),
    E("zahl", "l13", "l13.6", ziel=11, von=1, dauer=.6, label="TAGE ALLEIN IM DSCHUNGEL", y=500, gr=360, lgr=74),
    E("stempel", "l13.8-0.04", "l14", text="GERETTET!", y=540, gr=220, dreh=-7, x=540, wucht=30),
    E("gross", "l14.3", "l14.7", text=["DAS", "VERRÜCKTESTE:"], y=440, gr=170, nach=.10, rand=4),
    E("balken", "l14.7", "l14.10", text=["SIE WIRD BIOLOGIN"], y=430, gr=124, rot=0),
    E("stempel", "l14.11", "l14.13", text="GEHT ZURÜCK", y=520, gr=176, dreh=-6, x=540, wucht=22),
    E("balken", "l14.13", "l15", text=["GENAU IN DIESEN", "DSCHUNGEL"], zeiten=["l14.13", "l14.16-0.05"], y=420, gr=130, rot=1),
    E("gross", "l15.3", "l15.7", text=["HÄTTEST DU DAS", "GESCHAFFT?"], y=430, gr=160, nach=.20, rand=4),
    E("antwort", "l15.4", "l15.7", text=["JA", "NIEMALS"], zeiten=["l15.4+0.10", "l15.5+0.10"], y=800),
    E("gross", "l15.7", 1e9, text=["NÄCHSTE AKTE?"], y=470, gr=160),
    E("folgen", "l15.7", 1e9, y=720),
]
OHNE_UT = ({("l01", 0), ("l01", 1), ("l01", 7), ("l01", 8), ("l01", 10), ("l01", 11), ("l04", 10), ("l04", 11), ("l04", 12), ("l06", 13), ("l12", 14), ("l13", 8)}
           | {("l05", k) for k in range(16, 20)} | {("l15", k) for k in range(3, 12)})     # steht schon groß im Bild


def _sekunden(e, t0):
    """Anker in fx (blitze, leuchten) durch Sekunden ersetzen; Zahlen zählen ab dem Schnitt."""
    e = dict(e)
    for k in ("blitze", "leuchten"):
        if k in e:
            e[k] = tuple((zeit(q[0]) if isinstance(q[0], str) else t0 + q[0], *q[1:]) for q in e[k])
    return e


@functools.lru_cache(1)
def schnitte():
    S_ = []
    for s in SCHNITTE:
        t = 0.0 if not S_ else auf_beat(zeit(s["von"]) - .02)
        if S_ and t <= S_[-1]["t0"] + .30:                       # zu dicht am vorigen Schnitt: eine Achtel später
            t = S_[-1]["t0"] + ACHTEL * 2
        S_.append(dict(s, t0=round(round(t * 30) / 30, 6), fx=_sekunden(s.get("fx", {}), t)))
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
        for q in ("streich", "still", "bei", "weg"):
            if isinstance(e.get(q), str):
                o[q] = zeit(e[q])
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
STELLEN = (("l01.10", 1), ("l05.22", 2), ("l06.4", 1), ("l13.8", 2))     # Wort mit Einschlag, davor so viele Schläge Ruhe (nur mit Beat)


def schluessel():
    """Einschläge: „überlebt“, der Bruch, die Stille, „gerettet“."""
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
