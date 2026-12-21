"""Karten je Zeile: Hintergrund, Kamerafahrt, Schrift, Stempel, Symbole. Zeitanker = Wortnummer in der Zeile (0 = Anfang).

Felder einer Karte:
  bild    Szene aus szenen.py           kb      (zoom0, zoom1, fx0, fy0, fx1, fy1) Kamerafahrt über das 16:9-Bild
  layout  links | mitte | titel | dokument | ende
  gross / klein / mini / ueber  (Text, Wort)   zahl  dict(ziel, fmt, wort, dauer)   label (Text, Wort) unter der Zahl
  stempel (Text, Wort, x, y, Drehung[, Stil])   icons [(name, Wort, x, y, Größe)]   schild (Text) auf dem Amtsschild
  ab      Wort, ab dem die Karte beginnt (für eine zweite Karte in derselben Zeile)
x, y in Pixeln im 16:9-Feld (1080×608).
"""

KARTEN = {
    "l01": [dict(bild="gasse", kb=(1.18, 1.05, .485, .52, .485, .5), gross=("EIN SCHUSTER.", 0),
                 stempel=("VORBESTRAFT", 2, 760, 430, -7), klein=("OHNE GELD. OHNE PAPIERE.", 3))],
    "l02": [dict(bild="rathaus", kb=(1.0, 1.08, .5, .45, .5, .5), layout="mitte",
                 zahl=dict(ziel=1, fmt="{} TAG", wort=0, dauer=0.0), label=("EIN GANZES RATHAUS", 9))],
    "l03": [dict(bild="troedler", kb=(1.0, 1.1, .5, .45, .5, .42), gross=("SEINE WAFFE:", 0),
                 klein=("EINE UNIFORM", 2), stempel=("VOM TRÖDLER", 4, 790, 420, 6))],
    "l04": [dict(bild="mappe", kb=(1.0, 1.06, .5, .5, .5, .5), layout="titel", gross=("ALTE AKTEN · FALL 01", 0),
                 stempel=("KÖPENICK", 4, 540, 330, -4, "rahmen"))],
    "l05": [dict(bild="gasse", kb=(1.55, 1.42, .47, .5, .5, .5), gross=("BERLIN, 1906", 0),
                 klein=("WILHELM VOIGT, 57", 2), mini=("SCHUHMACHER · VIELFACH VORBESTRAFT", 5),
                 icons=[("kopf", 2, 900, 608, 560)])],
    "l06": [dict(bild="gitter", kb=(1.0, 1.1, .6, .3, .55, .35), layout="mitte", ueber=("FÜR EINEN EINBRUCH", 1),
                 zahl=dict(ziel=15, fmt="{} JAHRE", wort=5, dauer=0.55), label=("ZUCHTHAUS", 8))],
    "l07": [dict(bild="tor", kb=(1.0, 1.12, .5, .55, .52, .6), gross=("FREI.", 3), klein=("UND JETZT?", 4))],
    "l08": [dict(bild="amt", kb=(1.0, 1.08, .5, .45, .5, .4), gross=("KEINE PAPIERE?", 1),
                 klein=("KEINE ARBEIT.", 5), icons=[("schleife", 7, 860, 420, 230)],
                 stempel=("ABGELEHNT", 11, 560, 440, -8))],
    "l09": [dict(bild="troedler", kb=(1.35, 1.2, .5, .5, .5, .5), gross=("STÜCK FÜR STÜCK", 9),
                 klein=("EINE HAUPTMANNSUNIFORM", 6),
                 icons=[("muetze", 7, 520, 455, 150), ("mantel", 8, 690, 455, 150), ("saebel", 9, 850, 455, 150)])],
    "l10": [dict(bild="soldaten", kb=(1.0, 1.12, .5, .55, .5, .6), gross=("16. OKTOBER 1906", 0),
                 klein=("EIN TRUPP SOLDATEN", 7))],
    "l11": [dict(bild="soldaten", kb=(1.4, 1.6, .5, .6, .5, .62), gross=("ER BEFIEHLT.", 1),
                 stempel=("SIE GEHORCHEN", 6, 760, 450, -5))],
    "l12": [dict(bild="uniform", kb=(1.0, 1.15, .5, .4, .5, .5), gross=("KEINER FRAGT NACH.", 0),
                 klein=("ER TRÄGT JA UNIFORM.", 3))],
    "l13": [dict(bild="zug", kb=(1.0, 1.1, .4, .5, .45, .5), gross=("NACH KÖPENICK", 0), mini=("MIT DER EISENBAHN", 2)),
            dict(ab=4, bild="rathaus", kb=(1.15, 1.3, .5, .7, .5, .75), gross=("RATHAUS KÖPENICK", 4),
                 stempel=("BESETZT", 5, 780, 420, -6))],
    "l14": [dict(bild="buero", kb=(1.0, 1.1, .45, .5, .5, .55), gross=("DER BÜRGERMEISTER:", 0),
                 stempel=("VERHAFTET", 4, 760, 400, 5))],
    "l15": [dict(bild="kasse", kb=(1.0, 1.12, .5, .5, .5, .55), layout="mitte", ueber=("DIE STADTKASSE", 3),
                 stempel=("BESCHLAGNAHMT", 1, 800, 500, -6),
                 zahl=dict(ziel=3500, fmt="ÜBER {} MARK", wort=5, dauer=0.9))],
    "l16": [dict(bild="quittung", kb=(1.25, 1.3, .35, .3, .55, .62), layout="dokument",
                 stempel=("FALSCHER NAME", 6, 330, 482, -9))],
    "l17": [dict(bild="amt", schild="PASSAMT", kb=(1.0, 1.08, .5, .5, .5, .45), gross=("SEIN ZIEL:", 3),
                 klein=("EIN PASS.", 7), icons=[("pass", 8, 900, 470, 190)])],
    "l18": [dict(bild="amt", schild="PASSAMT", kb=(1.6, 2.3, .58, .3, .58, .2), gross=("IN KÖPENICK?", 1),
                 stempel=("GIBT ES NICHT", 5, 600, 372, -7))],
    "l19": [dict(bild="gasse", kb=(1.3, 1.5, .5, .55, .48, .52), gross=("10 TAGE SPÄTER", 0),
                 stempel=("GEFASST", 5, 760, 430, -6), icons=[("handschellen", 5, 300, 470, 200)])],
    "l20": [dict(bild="gericht", kb=(1.0, 1.1, .5, .5, .5, .45), layout="mitte", ueber=("DAS URTEIL", 1),
                 zahl=dict(ziel=4, fmt="{} JAHRE", wort=2, dauer=0.35), label=("GEFÄNGNIS", 4),
                 mini=("LANDGERICHT BERLIN II · 1. DEZEMBER 1906", 4))],
    "l21": [dict(bild="zeitung", kb=(1.0, 1.15, .45, .45, .5, .5), gross=("DIE WELT LACHT.", 2),
                 klein=("ÜBER BLINDEN GEHORSAM", 7))],
    "l22": [dict(bild="tor", kb=(1.2, 1.05, .5, .5, .5, .5), gross=("1908:", 0), stempel=("BEGNADIGT", 7, 760, 330, -6),
                 klein=("VOM KAISER.", 8), icons=[("krone", 9, 860, 500, 150)])],
    "l23": [dict(bild="denkmal", kb=(1.0, 1.15, .5, .6, .5, .65), gross=("HEUTE:", 0), klein=("EIN DENKMAL", 4),
                 mini=("VOR DEM RATHAUS KÖPENICK · SEIT 1996", 7))],
    "l24": [dict(bild="lexikon", kb=(1.0, 1.3, .5, .5, .42, .3), layout="dokument",
                 stempel=("AKTE GESCHLOSSEN", 8, 640, 528, -6))],
    "l25": [dict(bild="mappe", kb=(1.0, 1.06, .5, .5, .5, .5), layout="ende", gross=("MEHR ALTE AKTEN?", 0),
                 folgen=4)],
}
