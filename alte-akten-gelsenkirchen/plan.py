"""Schnittplan: welches Bild bei welchem Wort, welche Einblendung, Untertitel, Beat-Aussetzer. Zeiten kommen aus timeline.json.

Anker: "l07.4" = Beginn des 5. Wortes in Zeile l07, "l07.4e" = Ende, "+0.2"/"-0.1" dahinter verschiebt.
Bildschnitte rasten auf Achteln des Beats ein (158 BPM), am liebsten auf ganzen Schlägen.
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

# ---------------------------------------------------------------- Bilder
_3D = "3D-MODELL"
BILDER = {}
for _n, _l in (("zu", 19), ("auf", 19), ("nah_zu", 38), ("nah_auf", 32), ("boden", 22), ("ende", 20), ("loch", 26), ("oben", 45)):
    BILDER[_n] = dict(datei=f"raum/bild/{_n}.jpg", tiefe=f"raum/bild/{_n}.npz", linse=_l, skala=1.2, marke=_3D)
BILDER["haus"] = dict(datei="raum/bild/haus.jpg", skala=1.5, marke="3D-MODELL · SCHEMA", mitte=.13)
BILDER["zu"]["mitte"] = .20
BILDER["auf"]["mitte"] = .22
BILDER["ende"]["mitte"] = .10
BILDER["loch"]["mitte"] = .15
BILDER["welle"] = dict(datei="raum/film/welle_%04d.png", folge=True, fps=15, n=40, marke=_3D, gamma=.80)
BILDER["flug"] = dict(datei="raum/film/flug_%04d.png", folge=True, fps=30, n=51, marke=_3D, gamma=.80)
KI = ("geld taeter_flur maske handschellen akte weihnachten bank_zu garage_taeter tuer melder bohrer monitore sirene feuerwehr vorraum versteck haende_fach "
      "treppenhaus kombi auto_masken loch_ki menge bargeld gold erbstuecke oma gutachten ermittler spuren fotos gurte baum fach_leer").split()
for _n in KI:
    BILDER[_n] = dict(datei=f"bilder/fertig/{_n}.jpg", tiefe=f"bilder/fertig/{_n}_t.png")
BILDER["gurte"]["rotmaske"] = True                    # graues Bild, nur die Gurte bleiben rot
BILDER["treppenhaus"]["mitte"] = .22
BILDER["melder"]["mitte"] = .13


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
    """Nächste Achtel; ganze Schläge gewinnen, wenn sie kaum weiter weg sind."""
    v = round(t / BEAT) * BEAT
    return v if abs(v - t) <= .115 else round(t / ACHTEL) * ACHTEL


def f(z=(1.0, 1.12), x=.5, y=.5, **k):
    return dict(z=z, x=x, y=y, **k)


def S(von, bild, fahrt=None, **k):
    return dict(von=von, bild=bild, fahrt=fahrt or f(), **k)


# ---------------------------------------------------------------- Einstellungen
SCHNITTE = [
    S("l01", "geld", f((1.30, 1.06), .5, .52, px=(-40, 40), pz=(.0, .12)), fx=dict(staub=.5)),
    S("l01.1", "zu", f((1.0, 1.04), .5, .5, pz=(0, 1.25)), fx=dict(staub=.35)),
    S("l01.3", "auf", f((1.0, 1.05), .5, .5, pz=(.15, 1.0)), fx=dict(staub=.6)),
    S("l02", "taeter_flur", f((1.04, 1.20), .5, .47, px=(-30, 30), pz=(0, .18)), fx=dict(dunst=.16, staub=.4)),
    S("l02.2", "maske", f((1.05, 1.18), .5, .46, px=(-34, 34)), fx=dict(staub=.4)),
    S("l02.4", "handschellen", f((1.22, 1.05), .5, .5, px=(36, -36)), fx=dict(staub=.5)),
    S("l02.7-0.05", "handschellen", f((1.95, 1.75), (.42, .54), .46, px=(-24, 24)), fx=dict(staub=.5)),
    S("l03", "akte", f((1.02, 1.10), .5, .5, px=(-24, 24), dreh=(-1.2, .6)), fx=dict(staub=.4), dunkel=.62),
    S("l04", "weihnachten", f((1.0, 1.12), .5, .5, px=(-46, 46), pz=(0, .2)), fx=dict(schnee=.9)),
    S("l04.4", "weihnachten", f((1.75, 1.5), (.42, .58), .42, px=(40, -20)), fx=dict(schnee=.9)),
    S("l04.7", "bank_zu", f((1.22, 1.04), .5, .5, px=(-36, 36)), fx=dict(schnee=.9)),
    S("l05", "garage_taeter", f((1.02, 1.18), .5, .5, px=(-40, 40), pz=(0, .22)), fx=dict(roehre=3, staub=.4)),
    S("l05.3", "haus", f((1.95, 1.80), (.30, .56), (.742, .700)), fx=dict(staub=.25), lauf="weich"),
    S("l06", "tuer", f((1.05, 1.22), .5, .5, px=(-38, 38)), fx=dict(staub=.5, lampe=dict(weg=[(0, .25, .35), (.6, .5, .5), (1, .55, .52)], r=.48, dunkel=.35))),
    S("l06.4", "melder", f((1.24, 1.04), .5, .5, px=(32, -32)), fx=dict(staub=.4, lampe=dict(weg=[(0, .25, .30), (.4, .5, .5), (1, .48, .48)], r=.60, dunkel=.40, stark=.62))),
    S("l06.7-0.05", "melder", f((1.42, 1.52), .5, .5, px=(20, -20)), fx=dict(staub=.4, lampe=dict(weg=[(0, .5, .5), (1, .48, .48)], r=.60, dunkel=.40, stark=.62))),
    S("l07", "bohrer", f((1.04, 1.16), .5, .48, px=(-30, 30)), beben=1.0, fx=dict(funken=(.5, .45), staub=1.0, dunst=.16)),
    S("l07.4", "bohrer", f((1.75, 1.62), .52, .44, px=(20, -20)), beben=1.5, fx=dict(funken=(.5, .5), staub=1.0)),
    S("l07.8", "loch", f((1.10, 1.16), .5, .60, pz=(0, .22)), fx=dict(staub=.9, dunst=.10, lampe=dict(weg=[(0, .22, .30), (.35, .5, .385), (1, .5, .385)], r=.40, dunkel=.30))),
    S("l08", "flug", f((1.0, 1.0)), fx=dict(staub=.4)),
    S("l09", "monitore", f((1.18, 1.04), .5, .5, px=(-34, 34)), fx=dict(staub=.3)),
    S("l09.2", "bank_zu", f((1.55, 1.40), (.42, .55), .42, px=(24, -24)), fx=dict(schnee=.8)),
    S("l09.4", "sirene", f((1.02, 1.24), .5, .46, px=(-26, 26)), fx=dict(rundum=.76, dunst=.18), flacker=1.25),
    S("l10", "feuerwehr", f((1.02, 1.2), .5, .5, px=(-36, 36), pz=(0, .22)), fx=dict(dunst=.16, staub=.5)),
    S("l10.2", "vorraum", f((1.24, 1.08), .5, .5, px=(36, -36)), fx=dict(dunst=.10, staub=.5)),
    S("l10.5", "vorraum", f((1.5, 1.68), .5, (.44, .40), px=(-24, 24)), fx=dict(staub=.6, lampe=dict(weg=[(0, .2, .42), (.5, .8, .38), (1, .4, .55)], r=.36, dunkel=.30))),
    S("l10.9", "feuerwehr", f((1.62, 1.46), .5, .42, px=(30, -30)), fx=dict(dunst=.14), dunkel=.8),
    S("l11", "haus", f((1.66, 1.92), (.66, .69), .586), fx=dict(staub=.25)),
    S("l11.7", "versteck", f((1.06, 1.22), .5, .46, px=(-30, 30)), fx=dict(staub=.5)),
    S("l12", "nah_zu", f((1.0, 1.05), .5, .5, px=(-.10, .06), pz=(0, .12)), fx=dict(staub=.5)),
    S("l12.4", "haende_fach", f((1.08, 1.26), .5, .5, px=(-28, 28)), beben=.4, fx=dict(funken=(.52, .52), staub=.6)),
    S("l12.9", "nah_auf", f((1.0, 1.06), .5, .5, px=(.10, -.08), pz=(0, .14)), fx=dict(staub=.6)),
    S("l13", "welle", f((1.0, 1.05)), fx=dict(staub=.5), beben=.35),
    S("l13.8", "haende_fach", f((1.65, 1.45), .52, .5, px=(24, -24)), beben=.4, fx=dict(funken=(.5, .5), staub=.6), dunkel=.55),
    S("l14", "boden", f((1.0, 1.08), .5, .5, px=(-.14, .14), pz=(0, .20)), fx=dict(staub=.7)),
    S("l14.6", "oben", f((1.0, 1.10), .5, .5, dreh=(-2, 3)), fx=dict(staub=.4)),
    S("l15", "treppenhaus", f((1.02, 1.12), .5, .5, px=(-34, 34)), fx=dict(roehre=5, staub=.4)),
    S("l15.4", "treppenhaus", f((1.72, 1.5), (.45, .55), .55, px=(26, -26)), fx=dict(roehre=6, staub=.4)),
    S("l15.7", "taeter_flur", f((2.35, 2.1), (.38, .35), (.665, .655), px=(-24, 24)), fx=dict(dunst=.10, staub=.4)),
    S("l15.9", "treppenhaus", f((1.45, 1.25), (.56, .5), (.62, .55), px=(-26, 26)), fx=dict(roehre=6, staub=.4)),
    S("l16", "kombi", f((1.0, 1.14), .5, .52, px=(-24, 24), pz=(0, .3)), fx=dict(dunst=.18, staub=.5)),
    S("l16.4", "kombi", f((1.95, 1.75), (.36, .60), .52, px=(24, -24)), fx=dict(dunst=.14, staub=.4)),
    S("l16.6", "kombi", f((1.16, 1.34), .5, .54, px=(20, -20), pz=(.1, .4)), fx=dict(dunst=.18, staub=.5)),
    S("l16.9", "auto_masken", f((1.06, 1.22), .5, .47, px=(-32, 32)), fx=dict(staub=.4)),
    S("l16.12", "kombi", f((1.95, 2.25), .5, .60, px=(18, -18)), fx=dict(dunst=.12)),
    S("l17", "sirene", f((1.6, 1.3), .5, .45, px=(26, -26)), fx=dict(rundum=.76, dunst=.16)),
    S("l17.6", "loch_ki", f((1.55, 1.38), (.34, .37), (.47, .49), px=(-30, 30), pz=(0, .15)), fx=dict(staub=.9, dunst=.14)),
    S("l18", "menge", f((1.0, 1.14), .5, .5, px=(-40, 40), pz=(0, .16)), fx=dict(schnee=.55, dunst=.12)),
    S("l18.4", "menge", f((1.75, 1.55), (.40, .60), .5, px=(30, -30)), fx=dict(schnee=.55)),
    S("l18.6", "bargeld", f((1.05, 1.2), .5, .5, px=(-34, 34)), fx=dict(staub=.4)),
    S("l18.7", "gold", f((1.2, 1.05), .5, .5, px=(34, -34)), fx=dict(staub=.6)),
    S("l18.8", "erbstuecke", f((1.05, 1.18), .5, .5, px=(-30, 30)), fx=dict(staub=.4)),
    S("l18.9", "oma", f((1.22, 1.06), .5, .46, px=(-26, 26)), fx=dict(staub=.5)),
    S("l19", "nah_auf", f((1.32, 1.18), (.4, .55), .5, px=(-.06, .06), pz=(.1, .1)), dunkel=.42, fx=dict(staub=.6)),
    S("l19.7", "oma", f((1.5, 1.7), .5, .40, px=(20, -20)), dunkel=.46, fx=dict(staub=.5)),
    S("l20", "gutachten", f((1.24, 1.06), .5, .5, px=(-32, 32)), fx=dict(staub=.4)),
    S("l20.3", "zu", f((1.35, 1.12), .5, (.36, .46), pz=(1.3, .5)), fx=dict(staub=.4, lampe=dict(weg=[(0, .25, .24), (.45, .74, .30), (1, .5, .40)], r=.44, dunkel=.32))),
    S("l20.8", "monitore", f((1.45, 1.6), .5, .44, px=(24, -24)), fx=dict(staub=.3)),
    S("l21", "bank_zu", f((1.4, 1.55), .5, .5, px=(26, -26)), fx=dict(schnee=.8), dunkel=.7),
    S("l21.5", "nah_zu", f((1.28, 1.12), .5, .5, px=(.08, -.08)), fx=dict(staub=.5, lampe=dict(weg=[(0, .2, .25), (1, .75, .5)], r=.44, dunkel=.30)), dunkel=.75),
    S("l22", "ermittler", f((1.02, 1.16), .5, .48, px=(-34, 34)), fx=dict(staub=.5)),
    S("l22.2", "spuren", f((1.05, 1.18), .5, .5, px=(32, -32)), fx=dict(staub=.4, blitz=[.0, .42, .80])),
    S("l22.4", "handschellen", f((1.05, 1.24), .5, .5, px=(-30, 30)), fx=dict(staub=.5), dunkel=.62),
    S("l23", "fotos", f((1.05, 1.18), .5, .5, px=(-30, 30), dreh=(-1.5, 1)), fx=dict(staub=.4)),
    S("l23.6", "ermittler", f((1.7, 1.5), (.42, .56), .42, px=(26, -26)), fx=dict(staub=.4)),
    S("l23.8", "gurte", f((1.04, 1.2), .5, .5, px=(-34, 34)), fx=dict(staub=.4)),
    S("l23.11", "gurte", f((1.66, 1.46), (.31, .37), (.50, .52), px=(26, -26)), fx=dict(staub=.3)),
    S("l24", "maske", f((1.45, 1.7), .5, .42, px=(26, -26)), fx=dict(staub=.4)),
    S("l24.3", "baum", f((1.02, 1.14), .5, .5, px=(-40, 40), pz=(0, .15)), fx=dict(schnee=.35, staub=.4)),
    S("l24.6", "baum", f((1.6, 1.42), .5, (.66, .58), px=(30, -30)), fx=dict(staub=.4)),
    S("l25", "ende", f((1.0, 1.06), .5, .5, pz=(0, 1.3)), fx=dict(staub=.7, roehre=9)),
    S("l26", "akte", f((1.10, 1.02), .5, .5, px=(24, -24), dreh=(1, -1)), fx=dict(staub=.4), dunkel=.60),
    S("l26.3", "akte", f((1.62, 1.44), (.44, .54), .48, px=(-20, 20), dreh=(-1, 1)), fx=dict(staub=.4), dunkel=.52),
]


def E(art, a0, a1, **k):
    return dict(art=art, a0=a0, a1=a1, **k)


# ---------------------------------------------------------------- Einblendungen
TEXTE = [
    E("hook", "l01-1", "l01.3-0.02", text="150 MIO. €", klein="laut Polizei womöglich sogar mehr", y=600, nach=.55),
    E("stempel", "l01.3-0.03", "l02", text="WEG!", y=640, gr=250, dreh=-8, x=540, wucht=34),
    E("balken", "l02", "l03", text=["KEIN SCHUSS", "KEINE GEISELN", "KEINE FESTNAHME"], zeiten=["l02", "l02.2", "l02.7"], y=420, gr=112, rot=2),
    E("akte", "l03", "l04", zeilen=[("AKTE NR. 03", 62), ("Gelsenkirchen", 92), ("Tatzeit: 27. bis 29.12.2025", 46), ("Ziel: 3.256 Schließfächer", 46)], y=470),
    E("stempel", "l03.4", "l04", text="UNGELÖST", y=905, gr=104, dreh=-6),
    E("gross", "l04", "l04.7", text="WEIHNACHTEN 2025", y=470, gr=134),
    E("balken", "l04.8", "l05", text=["BANK GESCHLOSSEN"], y=430, gr=92),
    E("hud", "l05", "l05.3", text="TIEFGARAGE"),
    E("weg", "l05.3", "l06", dauer=1.05, teil=(0, .52), ab=.05, gr=52,
      orte=[("garage", .16, "TIEFGARAGE", 40, -170), ("tuer", .50, "TÜR", -210, -90)]),
    E("balken", "l06.1", "l06.4", text=["TÜR MANIPULIERT"], y=440, gr=98),
    E("ziel", "l06.7-0.15", "l07", ort=(.49, .50), r=160, text="BEWEGUNGSMELDER ABGEKLEBT", ty=-420, gr=78),
    E("balken", "l07.1", "l07.8", text=["KERNBOHRUNG", "DURCH BETON"], y=420, gr=98, zeiten=["l07.1", "l07.4"]),
    E("mass", "l07.8", "l08", text="40 CM"),
    E("balken", "l08.3-0.1", "l09", text=["TRESORRAUM", "3.256 SCHLIESSFÄCHER"], y=420, gr=100, rot=0),
    E("uhr", "l09", "l09.4-0.02", zeit="6:09", label="SAMSTAG · 27.12.2025", y=560, gr=190, x=540),
    E("stempel", "l09.4-0.03", "l10", text="FEUERALARM", y=600, gr=176, dreh=-5, x=540, wucht=30),
    E("balken", "l10", "l10.5", text=["FEUERWEHR", "+ POLIZEI"], zeiten=["l10", "l10.2"], y=420, gr=100),
    E("haken", "l10.5", "l10.9", text=["RAUCH", "FEUER"], zeiten=["l10.6", "l10.8"], y=430),
    E("stempel", "l10.10-0.04", "l11", text="FEHLALARM", y=600, gr=176, dreh=-7, x=540),
    E("leute", "l11", "l11.7", gruppen=[("melder", 3, 1, "EINSATZKRÄFTE", -250, 190), ("archiv", 4, 0, "TÄTER", -330, -170)], gr=60),
    E("balken", "l11.7", "l12", text=["DIREKT NEBENAN"], y=430, gr=104, rot=0),
    E("uhr", "l12", "l12.9", zeit="10:45", label="ERSTES FACH OFFEN", y=520, gr=170, x=540),
    E("uhr", "l12.9", "l13", zeit="14:44", label="LETZTES FACH OFFEN", y=520, gr=170, x=540),
    E("uhr", "l13", "l13.8", zeit="10:45", bis="14:44", dauer=2.0, ab=.10, label="SAMSTAG", y=450, gr=112, x=540),
    E("zaehler", "l13", "l13.8", ziel=3256, dauer=2.0, ab=.10, label="FÄCHER", y=900),
    E("ring", "l13.8", "l14", text="4,5", klein="SEKUNDEN", unten="PRO SCHLIESSFACH", y=620),
    E("zahl", "l14.6", "l15", ziel=500000, dauer=.7, label="GEGENSTÄNDE AUF DEM BODEN", y=520),
    E("hud", "l15", "l16", text="PARKHAUS · NACHT AUF SONNTAG"),
    E("ziel", "l15.7", "l15.9", ort=(.377, .645), r=150, text="GROSSE TASCHEN", tx=120, ty=-330, gr=84),
    E("hud", "l16", "l16.9", text="AUSFAHRT · MONTAG FRÜH"),
    E("balken", "l16.10", "l16.12", text=["INSASSEN MASKIERT"], y=430, gr=96),
    E("stempel", "l16.14-0.05", "l17", text="KENNZEICHEN FALSCH", y=560, gr=120, dreh=-6, x=540),
    E("uhr", "l17", "l17.6", zeit="3:58", label="MONTAG · 29.12.2025", y=520, gr=180, x=540),
    E("balken", "l17.8", "l18", text=["LOCH ENTDECKT"], y=430, gr=112, rot=0),
    E("zahl", "l18.4-0.1", "l18.6", ziel=200, dauer=.35, label="MENSCHEN VOR DER BANK", y=500),
    E("aufzaehlung", "l18.6", "l19", text=["BARGELD", "GOLD", "ERBSTÜCKE"], zeiten=["l18.6", "l18.7", "l18.8"], streich="l18.10", y=470, gr=140),
    E("diagramm", "l19", "l20", werte=[("VERSICHERT JE FACH", 10300, 0), ("SCHADEN IM SCHNITT*", 46000, 1)], zeiten=["l19", "l19.6"], y=480,
      fuss="*150 Mio. € geteilt durch 3.256 Fächer"),
    E("karte", "l20", "l21", kopf="GUTACHTEN ZUM TRESORRAUM", zeilen=[("SCHLIESSFÄCHER", "3.256"), ("EIGENER EINBRUCHALARM", "KEINER")], zeiten=["l20.2", "l20.6"], y=430, breite=900),
    E("zitat", "l21", "l22", text=["AUSREICHEND", "GESICHERT"], wer="SO SIEHT ES DIE BANK", y=520),
    E("zahl", "l22", "l22.2", ziel=650, dauer=.4, label="HINWEISE", y=500, gr=260),
    E("zahl", "l22.2", "l22.4", ziel=300, dauer=.35, label="SPUREN", y=500, gr=260),
    E("zahl", "l22.5-0.03", "l23", ziel=0, label="FESTNAHMEN", y=580, gr=420),
    E("balken", "l23", "l23.8", text=["NEUE FOTOS", "9. DEZEMBER 2026"], zeiten=["l23.3", "l23.6"], y=430, gr=96),
    E("ziel", "l23.11", "l24", ort=(.214, .48), r=150, text="KNALLROTE GURTE", tx=190, ty=-330, gr=80),
    E("gross", "l24", "l24.3", text="WO SIND SIE?", y=480, gr=170),
    E("gross", "l25", "l26", text=["KRIEGT MAN", "SIE NOCH?"], y=430, gr=170),
    E("antwort", "l25", "l26", zeiten=["l25.3"], y=850),
    E("gross", "l26", 1e9, text=["NÄCHSTE AKTE?"], y=470, gr=160),
    E("folgen", "l26", 1e9, y=720),
]
OHNE_UT = {("l01", k) for k in range(4)} | {("l02", k) for k in range(9)} | {("l09", 4), ("l22", 5), ("l26", 0)}     # steht schon groß im Bild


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
        if "streich" in e:
            o["streich"] = zeit(e["streich"])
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
STELLEN = (("l01.3", 1), ("l03", 2), ("l09.4", 2), ("l11.3", 3), ("l22.5", 1))     # Wort mit Einschlag, davor so viele Schläge Ruhe


def schluessel():
    """Einschläge: „Weg!“, Aktentitel, „Feueralarm!“, „Die Täter (sind nebenan)“, „null“."""
    return [auf_beat(zeit(a)) for a, _ in STELLEN]


def aussetzer():
    return [(t - BEAT * n, t) for t, (_, n) in zip(schluessel(), STELLEN)]


@functools.lru_cache(1)
def _kicks():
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
    eins = round(tk / BEAT) % 4 == 0
    return (1.0 if eins else .72) * math.exp(-(t - tk) / .11)


def kick_bild(t):
    """0/1/2 = Bilder seit der Kick auf der Eins jedes Takts (leichtes Aufflackern zwischen den Schnitten)."""
    tk = _letzte_kick(t)
    if tk is None or round(tk / BEAT) % 2:
        return None
    k = int(math.floor((t - tk) * 30 + 1e-4))
    return k if k <= 2 else None


@functools.lru_cache(None)
def punkte(name):
    p = os.path.join(HERE, "raum", "bild", name + ".json")
    if os.environ.get("PROBE") and not os.path.exists(p):
        p = os.path.join(os.environ["PROBE"], name + ".json")
    return json.load(open(p))
