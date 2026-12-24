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
_ZWEI = "stadt strasse kreuzung zimmer markt klinik karte bruecke bruecke_herbst block laeden".split()      # Szenen mit und ohne Strom
for _n, _l in (("stadt", 25), ("strasse", 28), ("kreuzung", 27), ("bruecke", 25), ("bruecke_herbst", 27), ("zimmer", 24), ("heizkoerper", 37), ("handy", 38), ("steckdose", 52),
               ("markt", 24), ("klinik", 23), ("turnhalle", 26), ("block", 25), ("laeden", 26), ("litfass", 30), ("brief", 37), ("briefe", 37), ("kalender", 46), ("akte", 37), ("akte2", 37)):
    BILDER[_n] = dict(datei=f"raum/bild/{_n}.jpg", tiefe=f"raum/bild/{_n}.npz", linse=_l, skala=1.25, marke=_3D)
BILDER["karte"] = dict(datei="raum/bild/karte.jpg", skala=1.5, marke="KARTE · VEREINFACHT", linse=31)
for _n in _ZWEI:
    BILDER[_n].update(aus=f"raum/bild/{_n}_aus.jpg", folge=f"raum/bild/{_n}_folge.png")
KI = ("decken rollstuhl schwester soldaten verkohlt laptop ermittler wand gericht handschellen schatten monteur leitstelle streichholz "
      "reporter halle supermarkt schlange umspann kerze").split()
for _n in KI:
    BILDER[_n] = dict(datei=f"bilder/fertig/{_n}.jpg", tiefe=f"bilder/fertig/{_n}_t.png")
for _n in ("stadt", "block", "laeden", "markt", "kreuzung"):
    BILDER[_n]["mitte"] = .20
for _n, _h in (("strasse", .60), ("block", .72), ("kreuzung", .80), ("laeden", 1.35), ("stadt", .90)):
    BILDER[_n]["aus_hell"] = _h                                                      # ohne Strom darf es wirklich dunkel sein
BILDER["karte"]["mitte"] = .13                                                       # Karte lebt vom Schwarz ringsum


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
def weg(ab, dauer=.5, **k):
    """Der Strom fällt aus: ab = Anker, dauer = so lange läuft die Dunkelheit durchs Bild."""
    return dict(ab=ab, dauer=dauer, an=False, **k)


def da(ab, dauer=.5, **k):
    return dict(ab=ab, dauer=dauer, an=True, **k)


SCHNITTE = [
    # Kein Strom, keine Heizung, kein Internet
    S("l01", "stadt", f((1.04, 1.13), .5, (.50, .47), pz=(0, 46)), strom=weg("l01.2-0.03", .60, zuck=("l01.1-0.12",)), fx=dict(verkehr=1.0, dunst=.06, schnee=.45), lauf="weich"),
    S("l01.4", "heizkoerper", f((1.36, 1.18), (.62, .55), .52, px=(.03, -.03)), fx=dict(dunst=.16, staub=.5)),
    S("l01.6", "handy", f((1.75, 2.05), .43, (.60, .615), px=(-.10, .10)), handy=dict(meldungen=("l01.6+0.02", "l01.7+0.05"), netz_weg="l01.6+0.02"), fx=dict(staub=.4)),
    S("l02", "karte", f((1.0, 1.30), .5, (.5, .46)), fx=dict(dunst=.05)),
    S("l02.2", "karte", f((1.42, 1.62), (.50, .52), .43), fx=dict(dunst=.05)),
    S("l02.4", "decken", f((1.04, 1.18), .5, .5, px=(-34, 34), pz=(0, .16)), fx=dict(schnee=.30, dunst=.14)),
    S("l02.7", "strasse", f((1.0, 1.12), .5, .5, px=(-.12, .12), pz=(0, 1.6)), strom="aus", fx=dict(schnee=.75, dunst=.10)),
    # Belohnung
    S("l03", "litfass", f((1.02, 1.45), (.5, .495), (.5, .47), px=(-.16, .16)), fx=dict(schnee=.6)),
    S("l03.3-0.03", "litfass", f((2.05, 1.86), .485, (.502, .507), px=(.10, -.10)), fx=dict(schnee=.6)),
    S("l03.4", "schatten", f((1.04, 1.18), .5, .5, px=(-34, 34)), fx=dict(staub=.5, dunst=.10)),
    S("l03.7", "handschellen", f((1.26, 1.06), .5, .5, px=(30, -30), dreh=(1.5, -1)), fx=dict(staub=.5)),
    S("l04", "akte", f((1.0, 1.12), .5, .5, px=(-.25, .15), dreh=(-1.5, .4)), fx=dict(staub=.5, kerzen=[(.045, .40)])),
    S("l04.3", "akte", f((1.62, 1.44), (.46, .49), (.55, .56), px=(.14, -.10)), fx=dict(staub=.5, kerzen=[(.045, .40)])),
    # 3. Januar, sechs Uhr
    S("l05", "strasse", f((1.0, 1.10), .5, .5, px=(.16, -.10), pz=(0, 1.8)), fx=dict(schnee=.8, dunst=.08)),
    S("l05.3", "block", f((1.05, 1.22), (.5, .52), (.5, .44), px=(-.6, .6)), fx=dict(schnee=.8)),
    S("l05.6", "strasse", f((1.60, 1.42), (.30, .36), (.60, .57), px=(-.14, .14)), fx=dict(schnee=1.0, dunst=.10)),
    S("l06", "bruecke", f((1.0, 1.14), (.5, .53), .5, px=(-.5, .4), pz=(0, .9)), strom="aus", fx=dict(schnee=.6, dunst=.08)),
    S("l06.3", "bruecke", f((1.52, 1.66), (.62, .60), .56, px=(.4, -.1)), strom="aus", fx=dict(schnee=.6, dunst=.08)),
    S("l06.5", "bruecke", f((1.42, 1.22), (.60, .56), (.55, .50), px=(-.1, .2)), feuer=dict(ab="l06.5+0.06", wachs=.75), beben=.5, fx=dict(schnee=.4)),
    S("l06.8-0.06", "bruecke", f((1.95, 1.72), (.60, .58), (.50, .48), px=(.2, -.2)), feuer=dict(ab="l06.5-0.6", wachs=.6, staerke=1.15), beben=.6),
    S("l07", "karte", f((1.25, 1.55), (.44, .36), (.49, .50)), fx=dict(dunst=.05)),
    S("l07.4-0.03", "karte", f((1.95, 2.10), (.30, .28), (.59, .60)), strom=weg("l07.4+0.03", .62), fx=dict(dunst=.05)),
    S("l07.6", "strasse", f((1.06, 1.16), .5, .5, px=(-.12, .12), pz=(0, 1.2)), strom=weg("l07.7", .42), fx=dict(schnee=.8, dunst=.08)),
    # 45.000 Haushalte, 2.200 Betriebe
    S("l08", "block", f((1.0, 1.12), .5, .5, px=(.8, -.6)), strom=weg("l08+0.18", 1.15), fx=dict(schnee=.7)),
    S("l08.1", "block", f((1.75, 1.95), (.42, .50), (.40, .44), px=(-.4, .4)), strom=weg("l08+0.18", 1.15), fx=dict(schnee=.7)),
    S("l08.2", "laeden", f((1.0, 1.12), (.46, .52), .5, px=(-.45, .35)), strom=weg("l08.2+0.30", 1.0), fx=dict(schnee=.7)),
    S("l08.3", "laeden", f((1.62, 1.48), (.32, .42), .55, px=(.3, -.3)), strom=weg("l08.2+0.30", 1.0), fx=dict(schnee=.7)),
    S("l08.4", "stadt", f((1.18, 1.30), .5, .46, pz=(10, 40)), strom=weg("l08.4+0.02", .28), fx=dict(verkehr=1.0, schnee=.4)),
    # Heizung, Ampeln, Supermarkt
    S("l09", "heizkoerper", f((1.0, 1.16), (.5, .54), .5, px=(-.04, .04), pz=(0, .06)), fx=dict(dunst=.22, staub=.5)),
    S("l09.2", "heizkoerper", f((1.95, 1.75), .70, .545, px=(.02, -.02)), fx=dict(dunst=.22, staub=.5)),
    S("l09.3", "kreuzung", f((1.04, 1.20), (.54, .58), (.48, .46), px=(-.10, .10), pz=(0, .5)), strom=weg("l09.4+0.05", .24), fx=dict(schnee=.8)),
    S("l09.5", "kreuzung", f((1.95, 1.78), (.71, .69), (.42, .43), px=(.06, -.06)), strom="aus", fx=dict(schnee=.8)),
    S("l09.6", "markt", f((1.0, 1.12), .5, .5, px=(-.10, .10), pz=(0, 1.0)), strom=weg("l09.7+0.02", .42), fx=dict(staub=.4)),
    S("l09.8", "supermarkt", f((1.24, 1.08), .5, .5, px=(30, -30)), fx=dict(staub=.5, dunst=.10)),
    # Bis Donnerstag
    S("l10", "leitstelle", f((1.02, 1.14), .5, .5, px=(-36, 36), pz=(0, .16)), fx=dict(staub=.4, roehre=4)),
    S("l10.3", "umspann", f((1.20, 1.06), .5, .5, px=(32, -32)), fx=dict(schnee=.6, dunst=.12)),
    S("l10.4", "leitstelle", f((1.62, 1.46), (.42, .56), .42, px=(26, -26)), fx=dict(staub=.4, roehre=5), dunkel=.62),
    S("l10.6+0.05", "schlange", f((1.04, 1.18), .5, .5, px=(-32, 32)), fx=dict(schnee=.6), dunkel=.62),
    # Stell dir vor
    S("l11", "zimmer", f((1.0, 1.10), .5, .5, px=(-.06, .06), pz=(0, .12)), strom=weg("l11.3+0.10", .10), fx=dict(staub=.5, kerzen=["kerze"])),
    S("l11.5", "handy", f((1.10, 1.34), (.47, .44), (.57, .57), px=(-.16, .10)), handy=dict(akku=("l11.5+0.12", .88)), fx=dict(staub=.4)),
    S("l11.9", "handy", f((2.10, 1.90), .44, (.565, .575), px=(.10, -.08), dreh=(-3, -5)), handy=dict(akku=("l11.5+0.12", .88)), fx=dict(staub=.4)),
    S("l11.11", "steckdose", f((1.04, 1.18), .5, .5, px=(-.12, .12)), fx=dict(staub=.6)),
    S("l11.14", "steckdose", f((1.95, 1.75), .49, (.24, .28), px=(.08, -.08)), fx=dict(staub=.6), dunkel=.86),
    # Pflegeheime, Krankenhäuser, Turnhallen, Soldaten
    S("l12", "rollstuhl", f((1.02, 1.16), .5, .5, px=(-34, 34), pz=(0, .14)), fx=dict(staub=.4, roehre=3)),
    S("l12.2-0.03", "schwester", f((1.22, 1.06), .5, .5, px=(32, -32)), fx=dict(staub=.4)),
    S("l12.3", "klinik", f((1.0, 1.12), .5, .5, px=(-.10, .10), pz=(0, 1.0)), strom=weg("l12.4-0.05", .34), fx=dict(staub=.4)),
    S("l12.5", "klinik", f((1.70, 1.52), (.46, .50), .50, px=(.08, -.08), pz=(.4, 1.2)), strom="aus", fx=dict(staub=.4, roehre=8)),
    S("l13", "turnhalle", f((1.0, 1.12), .5, .5, px=(-.3, .3), pz=(0, 2.0)), fx=dict(staub=.6, dunst=.08)),
    S("l13.2", "halle", f((1.20, 1.05), .5, .5, px=(32, -32)), fx=dict(staub=.5)),
    S("l13.4", "soldaten", f((1.03, 1.17), .5, .5, px=(-34, 34), pz=(0, .14)), fx=dict(schnee=.7)),
    S("l13.6-0.03", "soldaten", f((1.95, 1.72), (.68, .60), (.50, .53), px=(28, -28)), fx=dict(schnee=.7)),
    # Nach über hundert Stunden
    S("l14", "strasse", f((1.22, 1.08), (.52, .5), .5, px=(.14, -.14), pz=(1.2, 0)), strom="aus", fx=dict(schnee=.7)),
    S("l14.3", "block", f((1.12, 1.02), .5, .5, px=(-.6, .6)), strom="aus", fx=dict(schnee=.7)),
    S("l14.5", "stadt", f((1.0, 1.10), .5, .5, pz=(0, 32)), strom=da("l14.7-0.05", .55), fx=dict(verkehr=1.0, schnee=.35)),
    S("l15", "umspann", f((1.03, 1.17), .5, .5, px=(-34, 34)), fx=dict(schnee=.6, dunst=.10)),
    S("l15.4", "monteur", f((1.20, 1.05), .5, .48, px=(32, -32)), fx=dict(schnee=.6)),
    S("l15.7", "stadt", f((1.42, 1.55), (.50, .52), (.44, .42), pz=(0, 26)), strom="aus", fx=dict(verkehr=1.0, schnee=.35)),
    # Brandstiftung
    S("l16", "verkohlt", f((1.03, 1.16), .5, .5, px=(-32, 32)), fx=dict(staub=.7, dunst=.12)),
    S("l16.3", "verkohlt", f((1.62, 1.48), (.42, .56), .5, px=(26, -26)), fx=dict(staub=.7, dunst=.12)),
    S("l16.5", "streichholz", f((1.10, 1.28), .5, .5, px=(-22, 22)), fx=dict(staub=.4)),
    S("l16.7-0.03", "bruecke", f((1.30, 1.14), (.58, .55), (.50, .48), px=(.3, -.3)), feuer=dict(ab="l16.5", wachs=.3, staerke=1.2), beben=.8),
    S("l16.7+0.45", "bruecke", f((1.95, 2.15), (.60, .59), (.47, .46), px=(-.2, .2)), feuer=dict(ab="l16.5", wachs=.3, staerke=1.25), beben=.6),
    # Zwei Schreiben
    S("l17", "laptop", f((1.03, 1.17), .5, .5, px=(-34, 34), pz=(0, .14)), fx=dict(staub=.5)),
    S("l17.2", "laptop", f((1.58, 1.44), (.44, .55), .46, px=(26, -26)), fx=dict(staub=.5)),
    S("l17.4", "brief", f((1.30, 1.62), (.40, .34), (.44, .37), px=(-.16, .10), dreh=(2, 5)), fx=dict(staub=.5)),
    S("l17.6", "schatten", f((1.42, 1.28), .5, .44, px=(26, -26)), fx=dict(staub=.5, dunst=.10), dunkel=.80),
    S("l17.8", "brief", f((2.30, 2.05), (.30, .42), (.46, .47), px=(.10, -.10), dreh=(6, 5)), fx=dict(staub=.5), dunkel=.80),
    S("l17.10", "ermittler", f((1.02, 1.15), .5, .5, px=(-34, 34), pz=(0, .14)), fx=dict(staub=.5, blitz=(.32,))),
    S("l17.12", "ermittler", f((1.58, 1.45), (.44, .55), .46, px=(26, -26)), fx=dict(staub=.5, blitz=(.10,))),
    S("l18", "briefe", f((1.16, 1.36), (.50, .60), (.48, .55), px=(-.20, .16), dreh=(0, -3)), fx=dict(staub=.5)),
    S("l18.4", "briefe", f((2.05, 1.90), .66, (.50, .52), px=(.10, -.10), dreh=(-6, -5)), fx=dict(staub=.5)),
    S("l18.6", "briefe", f((1.0, 1.10), .5, .5, px=(.18, -.18)), fx=dict(staub=.5)),
    S("l18.8", "laptop", f((1.20, 1.06), .5, .5, px=(30, -30)), fx=dict(staub=.5)),
    S("l18.11", "briefe", f((1.72, 1.92), (.60, .64), (.60, .64), px=(-.10, .10), dreh=(-5, -6)), fx=dict(staub=.5), dunkel=.86),
    S("l18.14", "briefe", f((2.35, 2.15), (.56, .66), .66, px=(.08, -.08), dreh=(-6, -5)), fx=dict(staub=.5), dunkel=.80),
    S("l19", "schatten", f((1.06, 1.22), .5, .48, px=(-30, 30)), fx=dict(staub=.5, dunst=.12)),
    S("l19.2", "schatten", f((1.62, 1.75), .5, .42, px=(22, -22)), fx=dict(staub=.5, dunst=.12)),
    # Die Bundesanwälte
    S("l20", "gericht", f((1.02, 1.15), .5, .5, px=(-34, 34), pz=(0, .14)), fx=dict(schnee=.6, dunst=.10)),
    S("l20.2", "gericht", f((1.55, 1.42), (.46, .54), .42, px=(26, -26)), fx=dict(schnee=.6)),
    S("l20.3+0.02", "wand", f((1.22, 1.06), .5, .5, px=(30, -30)), fx=dict(staub=.5)),
    S("l20.6", "litfass", f((1.30, 1.62), (.5, .49), (.545, .500), px=(.18, -.14)), fx=dict(schnee=.6)),
    S("l20.9", "litfass", f((2.35, 2.15), .485, (.62, .60), px=(-.10, .10)), fx=dict(schnee=.6)),
    S("l20.10", "litfass", f((1.12, 1.02), (.52, .5), .5, px=(-.18, .18)), fx=dict(schnee=.6), dunkel=.58),
    # Keine Festnahme
    S("l21", "wand", f((1.03, 1.16), .5, .5, px=(-34, 34), pz=(0, .14)), fx=dict(staub=.5)),
    S("l21.2", "reporter", f((1.20, 1.05), .5, .5, px=(32, -32)), fx=dict(staub=.4, blitz=(.12, .42, .66))),
    S("l21.4", "wand", f((1.75, 1.60), (.40, .58), .44, px=(26, -26)), fx=dict(staub=.5)),
    S("l21.6", "schatten", f((1.24, 1.08), .5, .5, px=(28, -28)), fx=dict(staub=.5, dunst=.12)),
    S("l21.7", "handschellen", f((1.04, 1.18), .5, .5, px=(-30, 30), dreh=(-1.5, 1)), fx=dict(staub=.5)),
    S("l21.10", "handschellen", f((1.62, 1.45), .5, .5, px=(24, -24), dreh=(2, 0)), fx=dict(staub=.5), dunkel=.82),
    # Und im Oktober?
    S("l22", "bruecke_herbst", f((1.0, 1.12), (.5, .54), .5, px=(-.4, .3)), strom="aus", fx=dict(dunst=.12)),
    S("l22.3", "bruecke_herbst", f((1.26, 1.14), (.62, .58), (.49, .47), px=(.2, -.2)), feuer=dict(ab="l22.4", wachs=.5, staerke=1.0), beben=.5, fx=dict(dunst=.10)),
    S("l22.7", "karte", f((1.30, 1.50), (.56, .62), (.48, .46)), fx=dict(dunst=.05)),
    S("l22.10", "bruecke_herbst", f((1.72, 1.90), (.70, .72), (.46, .45), px=(-.2, .2)), feuer=dict(ab="l22.4", wachs=.5, staerke=1.15), beben=.5, fx=dict(dunst=.10)),
    S("l23", "kalender", f((1.02, 1.14), .5, .5, px=(-.35, .25)), fx=dict(staub=.6)),
    S("l23.5", "kalender", f((1.42, 1.32), (.48, .50), (.49, .50), px=(.20, -.20)), fx=dict(staub=.6)),
    # Und du?
    S("l24", "zimmer", f((1.10, 1.0), (.46, .5), (.54, .5), px=(.06, -.06), pz=(.10, 0)), strom="aus", fx=dict(staub=.5, kerzen=["kerze"])),
    S("l24.3", "kerze", f((1.04, 1.16), .5, .5, px=(-26, 26)), fx=dict(staub=.6), dunkel=.62),
    S("l24.7", "zimmer", f((1.75, 1.60), (.24, .30), (.62, .60), px=(-.04, .04)), strom="aus", fx=dict(staub=.5, kerzen=["kerze"]), dunkel=.70),
    S("l25", "akte2", f((1.34, 1.26), (.50, .49), .405, px=(.18, -.18), dreh=(1, -1)), fx=dict(staub=.4, kerzen=[(.045, .40)]), dunkel=.62),
    S("l25.3", "akte2", f((1.42, 1.28), (.44, .48), .400, px=(-.12, .12), dreh=(-1, 1)), fx=dict(staub=.4, kerzen=[(.045, .40)]), dunkel=.52),
]


def E(art, a0, a1, **k):
    return dict(art=art, a0=a0, a1=a1, **k)


# ---------------------------------------------------------------- Einblendungen
_KREUZ = ["blitz", "heizung", "netz"]
TEXTE = [
    E("zahl", "l01-1", "l01.2-0.03", ziel=100000, label="MENSCHEN", y=520, gr=330, lgr=118),
    E("kein", "l01.2-0.03", "l02", symbole=_KREUZ, text=["STROM", "HEIZUNG", "INTERNET"], zeiten=["l01.2", "l01.4", "l01.6"], y=392),
    E("pin", "l02.2", "l02.4", ort="turm", text="BERLIN", klein="JANUAR 2026", dx=-60, dy=-250),
    E("hud", "l02.4", "l02.7", text="SCHNEE UND FROST"),
    E("zahl", "l02.7", "l03", ziel=4, von=1, dauer=.55, roh=True, label="TAGE OHNE STROM", y=530, gr=350),
    E("stempel", "l03.7-0.03", "l04", text="KEINE FESTNAHME", y=600, gr=142, dreh=-6, x=540, wucht=28),
    E("stempel", "l04.4-0.05", "l05", text="UNGEKLÄRT", y=930, gr=168, dreh=-9, x=500, wucht=30),
    E("hud", "l05", "l05.3", text="BERLIN-SÜDWEST · SAMSTAG, 3.1.2026"),
    E("uhr", "l05.3", "l05.6", zeit="05:59", bis="06:00", ab=.20, dauer=.10, label="SAMSTAG · 3. JANUAR", y=500, gr=200, x=540),
    E("ziel", "l06.3", "l06.5", punkt="feuer", r=170, text="STROMKABEL", ty=-330, gr=104),
    E("stempel", "l06.7-0.04", "l07", text="FEUER!", y=560, gr=230, dreh=-7, x=540, wucht=34),
    E("pin", "l07", "l07.4-0.03", ort="feuer", text="LICHTERFELDE", klein="KABELBRÜCKE BRENNT", gr=100, dx=120, dy=-250),
    E("orte", "l07.4-0.03", "l07.6", orte=[("lichterfelde", "LICHTERFELDE", 160, 150), ("zehlendorf", "ZEHLENDORF", 60, -190), ("nikolassee", "NIKOLASSEE", -60, -300), ("wannsee", "WANNSEE", -40, 170)], nach=.11, gr=56),
    E("zahl", "l08", "l08.2", ziel=45000, dauer=1.05, label="HAUSHALTE", y=490, gr=300, lgr=92),
    E("zahl", "l08.2", "l08.4", ziel=2200, dauer=1.0, label="BETRIEBE", y=490, gr=300, lgr=92),
    E("stempel", "l08.4-0.03", "l09", text="ALLES AUS", y=560, gr=215, dreh=-7, x=540, wucht=30),
    E("haken", "l09", "l10", text=["HEIZUNG", "AMPELN", "SUPERMARKT"], zeiten=["l09", "l09.3", "l09.6"], y=400),
    E("balken", "l10.2", "l10.4", text=["DER NETZBETREIBER:"], y=430, gr=96),
    E("tage", "l10.4", "l11", text=["SA", "SO", "MO", "DI", "MI", "DO"], datum=["3.1.", "4.1.", "5.1.", "6.1.", "7.1.", "8.1."], zeiten=["l10.4", "l10.7+0.06"], y=480, kopf="OHNE STROM BIS …"),
    E("stempel", "l10.7+0.10", "l11", text="DONNERSTAG!", y=880, gr=150, dreh=-5, x=500),
    E("stempel", "l11.15-0.05", "l12", text="TOT.", y=960, gr=230, dreh=-7, x=500),
    E("balken", "l12", "l12.3", text=["PFLEGEHEIME", "GERÄUMT"], zeiten=["l12", "l12.2-0.03"], y=420, gr=116, rot=1),
    E("balken", "l12.3", "l13", text=["KRANKENHÄUSER", "NOTSTROM"], zeiten=["l12.3", "l12.6-0.1"], y=420, gr=116, rot=1),
    E("hud", "l13", "l13.4", text="NOTUNTERKUNFT · TURNHALLE"),
    E("balken", "l13.4", "l14", text=["SOLDATEN BRINGEN", "DIESEL"], zeiten=["l13.4", "l13.6-0.03"], y=420, gr=108, rot=1),
    E("zahl", "l14", "l14.5", ziel=100, dauer=.95, fmt="{}+", label="STUNDEN", y=520, gr=350, lgr=110),
    E("hud", "l14.5", "l15", text="MITTWOCH, 7. JANUAR 2026"),
    E("balken", "l15.3", "l16", text=["LÄNGSTER STROMAUSFALL", "SEIT DEM KRIEG"], zeiten=["l15.3", "l15.7"], y=420, gr=108, rot=1),
    E("haken", "l16.3", "l16.5", text=["UNFALL"], zeiten=["l16.4-0.10"], y=430, gr=150),
    E("stempel", "l16.7-0.03", "l17", text="BRANDSTIFTUNG!", y=520, gr=150, dreh=-6, x=540, wucht=36),
    E("balken", "l17.6", "l17.10", text=["ABSENDER:", "LINKSEXTREME GRUPPE"], zeiten=["l17.6", "l17.8"], y=420, gr=108, rot=1),
    E("balken", "l17.11", "l18", text=["DIE POLIZEI SAGT:"], y=410, gr=78),
    E("stempel", "l17.15-0.05", "l18", text="ECHT", y=735, gr=240, dreh=-7, x=540),
    E("hud", "l18.3", "l18.6", text="7. JANUAR 2026 · ZWEITER BRIEF"),
    E("balken", "l18.6", "l18.8", text=["GLEICHER NAME"], y=420, gr=128, rot=0),
    E("zitat", "l18.11-0.05", "l19", text=["DAMIT HABEN WIR", "NICHTS ZU TUN"], wer="ZWEITES SCHREIBEN · SINNGEMÄSS", y=370, sinngemaess=True, gr=122),
    E("gross", "l19", "l20", text=["WER SAGT DIE", "WAHRHEIT?"], y=480, gr=176, nach=.38),
    E("balken", "l20", "l20.6", text=["GENERALBUNDESANWALT", "ÜBERNIMMT"], zeiten=["l20.1", "l20.3"], y=420, gr=108, rot=1),
    E("wochen", "l20.10", "l21", dauer=.58, ab=.05, von="27. JANUAR", bis="24. FEBRUAR", y=430),
    E("balken", "l21", "l21.2", text=["VIELE HINWEISE"], y=430, gr=128),
    E("balken", "l21.2+0.25", "l21.7", text=["VERDÄCHTIGE?", "NICHT BESTÄTIGT"], zeiten=["l21.6-0.12", "l21.6+0.32"], y=420, gr=112, rot=1),
    E("balken", "l21.7", "l22", text=["STAND: 24.12.2026"], y=400, gr=60),
    E("stempel", "l21.12-0.05", "l22", text="NIEMAND.", y=705, gr=192, dreh=-7, x=478, wucht=30),
    E("hud", "l22", "l22.3", text="OKTOBER 2026"),
    E("pin", "l22.7", "l22.10", ort="marzahn", text="MARZAHN", klein="5. OKTOBER 2026", dx=-130, dy=-260),
    E("balken", "l22.10", "l23", text=["VERDACHT:", "BRANDSTIFTUNG"], zeiten=["l22.10", "l22.10+0.30"], y=420, gr=108, rot=1),
    E("stempel", "l23.6-0.05", "l24", text="EIN JAHR HER", y=770, gr=154, dreh=-7, x=474),
    E("gross", "l24.3", "l25", text=["WIE LANGE", "HÄLTST DU DURCH?"], y=430, gr=158, nach=.38),
    E("antwort", "l24.6", "l25", text=["1 TAG", "4 TAGE"], zeiten=["l24.7", "l24.9-0.08"], y=800),
    E("gross", "l25", 1e9, text=["NÄCHSTE AKTE?"], y=470, gr=160),
    E("folgen", "l25", 1e9, y=720),
]
OHNE_UT = ({("l03", 7), ("l03", 8), ("l04", 4), ("l06", 7), ("l08", 4), ("l08", 5), ("l10", 6), ("l10", 7), ("l11", 15), ("l16", 7), ("l17", 15), ("l21", 12), ("l25", 0)}
           | {("l19", k) for k in range(4)} | {("l24", k) for k in range(3, 10)} | {("l18", k) for k in range(11, 17)})     # steht schon groß im Bild


def _sekunden(e):
    """Anker in strom, feuer und handy durch Sekunden ersetzen."""
    if isinstance(e, dict):
        e = dict(e)
        for k in ("ab", "netz_weg"):
            if k in e:
                e[k] = zeit(e[k])
        for k in ("zuck", "meldungen"):
            if k in e:
                e[k] = tuple(zeit(q) for q in e[k])
        if "akku" in e:
            e["akku"] = (zeit(e["akku"][0]), e["akku"][1])
    return e


@functools.lru_cache(1)
def schnitte():
    S_ = []
    for s in SCHNITTE:
        t = 0.0 if not S_ else auf_beat(zeit(s["von"]) - .02)
        if S_ and t <= S_[-1]["t0"] + .30:                       # zu dicht am vorigen Schnitt: eine Achtel später
            t = S_[-1]["t0"] + ACHTEL * 2
        S_.append(dict(s, t0=round(round(t * 30) / 30, 6), **{k: _sekunden(s[k]) for k in ("strom", "feuer", "handy") if k in s}))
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
        if "dauer" in e and o["t0"] >= 0:                                     # der Endwert eines Zählers steht mindestens 0,45 s, egal wie schnell gesprochen wird
            ab = e.get("ab", 0)
            o["dauer"] = min(e["dauer"], max(.25, o["t1"] - o["t0"] - (ab if isinstance(ab, (int, float)) else 0) - .45))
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
STELLEN = (("l01.2", 1), ("l04.4", 2), ("l06.7", 2), ("l16.7", 2), ("l21.12", 1))     # Wort mit Einschlag, davor so viele Schläge Ruhe


def schluessel():
    """Einschläge: „Kein Strom.“, Aktentitel, „Feuer“, „Brandstiftung!“, „niemand.“."""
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
