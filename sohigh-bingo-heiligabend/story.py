"""SO HIGH · Weihnachts-Special: „Heiligabend-Bingo“ (eigene Geschichte). Erscheint am 20. Dezember 2026 (4. Advent).

Warum dieses Format (Auswertung vom 19.12., siehe KANAELE.md):
- Die drei erfolgreichsten Folgen des Kanals spielen an Weihnachten mit der Familie (Heiligabend 152.600 Aufrufe).
- Fast niemand kommentiert. Das Bingo gibt einen Grund dazu: „Wie viele Felder hattest du?“
- Jede Folge steht für sich: Man versteht alles ohne Vorwissen.

Ablauf: Heiligabend bei Oma, Tag 24 ohne Schlaf. Im ersten Bild steht die Bingo-Karte mit neun Feldern, das Feld in
der Mitte ist verdeckt („???“). Jedes Feld ist ein bekannter Heiligabend-Moment mit einem Witz auf dich:
Freundin-Frage („Sie heißt Konsole.“), „Iss noch was“ (+100 HP), Papa in der Lichterkette (du steckst sie ein, Papa
leuchtet), Opa schläft in zehn Sekunden ein (das schaffst du seit 24 Tagen nicht), Socken (Handschuhe zum Zocken),
Onkel Bernd wirft das Brettspiel um (endlich einer, der dich versteht), Kartoffelsalat mit Mayo oder Essig (du sagst:
Ketchup), „Nächstes Jahr schenken wir uns nichts“ (du hast schon damit angefangen). Das letzte Feld bist du: Du schläfst
ein, mit dem Gesicht im Kartoffelsalat. Volle Karte, Bingo.
- Aufruf zum Folgen in der Geschichte: Oma deckt dich zu und fragt in die Kamera: „Und du? Wie viele Felder hattest
  du? Und folg ihm, sonst gibt's nächstes Jahr wieder Socken.“ Dazu die FOLGEN-Pille.
- Refrain viermal (Anfang, Opa, Ketchup, Bingo) mit Zoom und gelbem HIGH.

Keine Drogen, kein Alkohol (keine Flaschen auf dem Tisch): „high“ kommt nur vom Schlafmangel und den Energydrinks.
Keine Marken: Konsole, Brettspiel und Ketchup-Flasche ohne Namen.
"""

TITLE = "SO HIGH"
FOLGE = "WEIHNACHTS-SPECIAL"
REFRAIN = "Du bist so fucking high."

# Erzähler: Klon der Stimme aus Staffel 1 (erzaehler_11). Oma: Klon refs/oma.wav. Mama: Klon refs/mama_f4.wav (ihre
# Stimme aus „Heiligabend“). Papa: Klon refs/papa.wav.
VOICES = {"erzaehler": "erzaehler", "oma": "oma", "mama": "mama", "papa": "papa"}

# Ein Abschnitt = ein TTS-Aufruf. gelb: Wörter, die im Untertitel gelb erscheinen;
# schilder: (ab Wort-Nr., Text, Art) kleine Schilder/Geräuschwörter.
ALLE = [
    dict(id="p01", who="erzaehler",
         sub="Du bist so fucking high. Tag vierundzwanzig ohne Schlaf. Heiligabend bei Oma. Und heute spielst du Bingo.",
         gelb=["fucking", "high", "vierundzwanzig", "Heiligabend", "Oma", "Bingo"], refrain=0,
         schilder=[(5, "576 STUNDEN", "uhr")]),
    dict(id="p02", who="erzaehler", sub="Neun Felder. Spiel mit.", gelb=["Neun", "Felder", "Spiel", "mit"]),
    dict(id="o01", who="oma", sub="Und, Junge? Hast du endlich eine Freundin?", gelb=["Freundin"]),
    dict(id="p03", who="erzaehler", sub="Klar. Sie heißt Konsole.", gelb=["Konsole"]),
    dict(id="o02", who="oma", sub="Ach, was für ein schöner Name!", gelb=["schöner", "Name"]),
    dict(id="o03", who="oma", sub="Nimm dir noch was! Du bist so dünn!", gelb=["Nimm", "dünn"]),
    dict(id="p04", who="erzaehler", sub="Du isst vier Teller. Plus hundert Leben.",
         gelb=["vier", "Teller", "hundert", "Leben"], schilder=[(4, "+100 HP", "plus")]),
    dict(id="p05", who="erzaehler",
         sub="Papa kämpft mit der Lichterkette. Du hilfst. Du steckst sie ein. Jetzt leuchtet Papa.",
         gelb=["Lichterkette", "hilfst", "steckst", "leuchtet", "Papa."]),
    dict(id="p06", who="erzaehler",
         sub="Opa schläft auf dem Sofa ein. In zehn Sekunden. Das schaffst du seit vierundzwanzig Tagen nicht. "
             "Du bist so fucking high.",
         gelb=["Opa", "schläft", "zehn", "Sekunden", "vierundzwanzig", "fucking", "high"], refrain=16),
    dict(id="p07", who="erzaehler", sub="Bescherung. Du packst aus: Socken. Endlich Handschuhe zum Zocken.",
         gelb=["Bescherung", "Socken", "Handschuhe", "Zocken"]),
    dict(id="p08", who="erzaehler",
         sub="Onkel Bernd verliert beim Brettspiel und wirft alles um. Endlich einer, der dich versteht.",
         gelb=["Brettspiel", "wirft", "alles", "versteht"]),
    dict(id="m01", who="mama", sub="Kartoffelsalat mit Essig!", gelb=["Essig"]),
    dict(id="v01", who="papa", sub="Nein! Mit Mayo!", gelb=["Mayo"]),
    dict(id="p09", who="erzaehler", sub="Du sagst: mit Ketchup. Stille. Du bist so fucking high.",
         gelb=["Ketchup", "Stille", "fucking", "high"], refrain=5),
    dict(id="m02", who="mama", sub="Nächstes Jahr schenken wir uns aber nichts!", gelb=["nichts"]),
    dict(id="p10", who="erzaehler", sub="Du hast dieses Jahr schon damit angefangen.",
         gelb=["dieses", "Jahr", "angefangen"]),
    dict(id="p11", who="erzaehler",
         sub="Fehlt nur noch ein Feld. Und dann passiert es: Du schläfst ein. Mit dem Gesicht im Kartoffelsalat.",
         gelb=["Feld", "schläfst", "ein.", "Gesicht", "Kartoffelsalat"]),
    dict(id="p12", who="erzaehler", sub="Volle Karte. Bingo! Du bist so fucking high.",
         gelb=["Volle", "Karte", "Bingo", "fucking", "high"], refrain=3),
    dict(id="o04", who="oma",
         sub="Und du? Wie viele Felder hattest du? Und folg ihm, sonst gibt's nächstes Jahr wieder Socken.",
         gelb=["Felder", "folg", "Socken"], say="Und du? Wie viele Felder hattest du? Und folg ihm, sonst gibts "
                                                   "nächstes Jahr wieder Socken."),
]

# Die Bingo-Karte (3 × 3, zeilenweise). Feld 4 (Mitte) ist bis zum Schluss verdeckt.
# nach = (Abschnitt, Wort-Nr.): der Stempel kommt am Ende dieses Wortes (None = am Ende des Abschnitts).
FELDER = ["FREUNDIN?", "NIMM NOCH WAS!", "LICHTER-KETTE", "OPA PENNT", "DU PENNST", "SOCKEN", "SPIELE-STREIT",
          "MAYO ODER ESSIG?", "NÄCHSTES JAHR NIX!"]
VERDECKT = {4: "???"}
STEMPEL = [(0, "o02", None), (1, "p04", None), (2, "p05", None), (3, "p06", 8), (5, "p07", None), (6, "p08", None),
           (7, "v01", None), (8, "p10", None), (4, "p11", None)]
BINGO_WORT = ("p12", 2)        # „Bingo!“: Karte groß, BINGO-Schriftzug

for _l in ALLE:
    _l.setdefault("kind", "zeile")
    _l.setdefault("say", _l["sub"].replace("…?", "?").replace("…!", "!").replace("… ", ", ").replace("…", ",")
                  .replace("„", "").replace("“", ""))
    _l["say"] = _l["say"].replace("high", "hai")   # englisches „high“ (Qwen liest sonst „hich“)
    _l.setdefault("gelb", [])
    _l.setdefault("schilder", [])
    _l.setdefault("farbe", {})

LINES = ALLE

if __name__ == "__main__":
    n = 0
    for l in LINES:
        n += len(l["say"].split())
        print(f'{l["id"]:4} {l["who"]:10} {l["say"]}')
    print(len(LINES), "Abschnitte,", n, "Wörter (S2F4: 17 Abschnitte, 63,9 s)")
