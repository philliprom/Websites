"""Karten je Zeile: Hintergrund, Kamerafahrt, Schrift, Stempel, Symbole. Zeitanker = Wortnummer in der Zeile (0 = Anfang).

Felder einer Karte:
  bild    Szene aus szenen.py           kb      (zoom0, zoom1, fx0, fy0, fx1, fy1) Kamerafahrt über das 16:9-Bild
  layout  links | mitte | titel | dokument | kurve | ende
  gross / klein / mini / ueber  (Text, Wort)   zahl  dict(ziel, fmt, wort, dauer)   label (Text, Wort) unter der Zahl
  sofort  Zahl schon im ersten Bild (Einstieg)
  balken  [(Text, Wort)] schwarze Kästen mit heller Schrift   balken_xy (x, y)   balken_gr Schriftgröße
  ziel    (x, y, r, Wort) Fadenkreuz           kurve   dict(wort, dauer) Verlauf der Todesfälle
  stempel (Text, Wort, x, y, Drehung[, Stil])   icons [(name, Wort, x, y_unten, Größe)]   folgen Wort
  ab      Wort, ab dem die Karte beginnt (für eine zweite Karte in derselben Zeile)
  schnitte  [(Bild|None, fx, fy, Zoom)] eigene Nah-Ausschnitte statt plan.NAH, False = kein Schnitt in der Karte
  ziel_fest  Fadenkreuz sitzt auf einem Bilddetail: vorher nah, ab dem Einrasten die Originalfahrt
  wort    riesiges, halb durchsichtiges Hintergrundwort hinter der Schrift (zieht langsam zur Seite)
x, y in Pixeln im 16:9-Feld (1080×608); Schrift rechts höchstens bis x 905 (TikToks Knöpfe).
"""

KARTEN = {
    "l01": [dict(wort="TOTE", bild="nebel", kb=(1.3, 1.12, .5, .5, .5, .5), layout="mitte", sofort=True,
                 zahl=dict(ziel=12000, fmt="{} TOTE", wort=0, dauer=0.0))],
    "l02": [dict(bild="skyline", kb=(1.0, 1.1, .5, .55, .5, .5), balken_gr=80, balken_xy=(44, 46),
                 balken=[("KEINE BOMBE.", 0), ("KEIN KRIEG.", 2), ("KEINE SEUCHE.", 4)])],
    "l03": [dict(wort="NEBEL", bild="nebel", kb=(1.0, 1.15, .45, .5, .6, .5), gross=("DER TÄTER:", 0),
                 ziel=(660, 385, 125, 1), stempel=("NEBEL", 3, 660, 385, -6))],
    "l04": [dict(bild="mappe", kb=(1.0, 1.06, .5, .5, .5, .5), layout="titel", gross=("ALTE AKTEN · FALL 02", 0),
                 stempel=("LONDON 1952", 4, 540, 330, -4, "rahmen"))],
    "l05": [dict(wort="TÖTEN", bild="skyline_dicht", kb=(1.0, 1.12, .5, .5, .5, .45), gross=("WIE KANN NEBEL", 1),
                 klein=("TÖTEN?", 4))],
    "l06": [dict(wort="1952", bild="skyline", kb=(1.15, 1.0, .5, .5, .5, .5), gross=("DEZEMBER 1952", 0), klein=("LONDON:", 3),
                 balken=[("BITTERKALT", 6)],
                 icons=[("schneeflocke", 5, 640, 470, 110), ("thermometer", 6, 800, 540, 170)])],
    "l07": [dict(wort="KOHLE", bild="schornsteine", kb=(1.0, 1.12, .5, .6, .5, .5), gross=("HEIZEN MIT KOHLE", 1),
                 balken=[("MEHR ALS SONST", 6)], icons=[("kohle", 5, 770, 560, 180)])],
    "l08": [dict(bild="kraftwerk", kb=(1.0, 1.1, .5, .55, .5, .45), gross=("DAZU:", 0),
                 klein=("KRAFTWERKE UND FABRIKEN", 5))],
    "l09": [dict(bild="deckel", kb=(1.0, 1.05, .5, .5, .5, .5), gross=("5. DEZEMBER", 1), balken=[("KEIN WIND", 3)],
                 stempel=("WIE EIN DECKEL", 10, 520, 505, -5))],
    "l10": [dict(bild="deckel_nah", kb=(1.35, 1.6, .45, .42, .45, .38), gross=("DER RAUCH", 0),
                 stempel=("GEFANGEN", 4, 640, 400, -6))],
    "l11": [dict(wort="SMOG", bild="nebel", kb=(1.1, 1.3, .5, .5, .5, .5), layout="mitte", ueber=("NEBEL + RAUCH", 1),
                 gross=("= SMOG", 3))],
    "l12": [dict(wort="SICHT", bild="skyline_dicht", kb=(1.2, 1.0, .5, .55, .5, .5), layout="mitte", ueber=("SICHT:", 1),
                 zahl=dict(ziel=5, fmt="KAUM {} METER", wort=2, dauer=0.0), label=("FÜSSE: UNSICHTBAR", 10))],
    "l13": [dict(wort="STILLSTAND", bild="strasse", kb=(1.0, 1.12, .5, .5, .5, .55), gross=("STILLSTAND.", 3),
                 balken=[("NUR DIE U-BAHN FÄHRT", 5)])],
    "l14": [dict(bild="polizei", kb=(1.3, 1.36, .40, .38, .40, .38), gross=("POLIZISTEN", 0),
                 klein=("MIT FACKELN", 4), ziel=(596, 328, 85, 5), ziel_fest=True)],
    "l15": [dict(bild="zimmer", kb=(1.0, 1.1, .4, .5, .45, .5), gross=("SOGAR IN DIE HÄUSER", 3))],
    "l16": [dict(bild="theater", kb=(1.0, 1.12, .5, .5, .5, .45), gross=("IM THEATER:", 2),
                 mini=("LA TRAVIATA · SADLER'S WELLS", 4), stempel=("ABGEBROCHEN", 6, 700, 430, -7))],
    "l17": [dict(wort="HUSTEN", bild="menge", kb=(1.0, 1.1, .5, .55, .5, .5), gross=("ÜBERALL:", 1), klein=("HUSTEN.", 2),
                 icons=[("lunge", 2, 790, 340, 150)])],
    "l18": [dict(bild="klar", kb=(1.0, 1.1, .5, .5, .6, .45), gross=("9. DEZEMBER", 1),
                 klein=("DER SMOG ZIEHT AB.", 7))],
    "l19": [dict(wort="4.000", bild="menge", kb=(1.25, 1.1, .5, .6, .5, .6), layout="mitte", ueber=("BIS DAHIN:", 0),
                 zahl=dict(ziel=4000, fmt="{} TOTE", wort=4, dauer=0.6))],
    "l20": [dict(bild="raster", kb=(1.0, 1.04, .5, .5, .5, .5), layout="kurve", gross=("TODESFÄLLE IN LONDON", 0),
                 mini=("PRO TAG · VERLAUF VEREINFACHT", 1), kurve=dict(wort=0, dauer=1.4))],
    "l21": [dict(bild="bericht", kb=(1.0, 1.2, .5, .5, .56, .6), layout="dokument",
                 schnitte=[(None, .42, .24, 1.6), (None, .72, .62, 2.1)],
                 stempel=("WIRKLICH?", 9, 330, 470, -8))],
    "l22": [dict(wort="12.000", bild="raster", kb=(1.1, 1.25, .5, .5, .5, .5), layout="mitte",
                 ueber=("SPÄTER RECHNEN FORSCHER NACH", 2), zahl=dict(ziel=12000, fmt="RUND {}", wort=7, dauer=0.7),
                 label=("TOTE", 8))],
    "l23": [dict(bild="labor", kb=(1.0, 1.12, .5, .5, .5, .55), gross=("ERST 2016:", 1),
                 klein=("EINE STUDIE KLÄRT ES", 3))],
    "l24": [dict(wort="SÄURE", bild="tropfen", kb=(1.0, 1.2, .5, .5, .55, .5), gross=("IN DEN NEBELTROPFEN:", 0),
                 ziel=(700, 300, 100, 2), ziel_fest=True, stempel=("SCHWEFELSÄURE", 5, 520, 475, -6))],
    "l25": [dict(bild="parlament", kb=(1.0, 1.1, .5, .5, .5, .45), gross=("1956:", 0),
                 schnitte=[(None, .52, .30, 1.5), (None, .50, .62, 1.6)],
                 klein=("GESETZ FÜR SAUBERE LUFT", 8), mini=("CLEAN AIR ACT", 10),
                 icons=[("paragraph", 8, 760, 330, 150)])],
    "l26": [dict(wort="BIS HEUTE", bild="skyline", kb=(1.0, 1.15, .5, .5, .45, .55), gross=("BIS HEUTE:", 0),
                 klein=("DIE SCHLIMMSTE LUFTVERSCHMUTZUNG", 5), mini=("IN GROSSBRITANNIEN", 7),
                 stempel=("AKTE GESCHLOSSEN", 11, 640, 480, -6))],
    "l27": [dict(bild="mappe", kb=(1.0, 1.06, .5, .5, .5, .5), layout="ende", gross=("MEHR ALTE AKTEN?", 0),
                 folgen=4)],
}
