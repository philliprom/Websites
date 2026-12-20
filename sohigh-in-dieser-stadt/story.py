"""SO HIGH · „In dieser Stadt schläft keiner“ (eigene Geschichte). Erscheint am 21. Dezember 2026.

Warum dieses Format (Trend-Recherche vom 20.12., siehe KANAELE.md):
- „In this town …“ ist die größte Geschichten-Welle auf TikTok: 3D-animierte Regel-Geschichten mit Erzähler,
  60–110 s. In Deutschland 208 Mio. Aufrufe in 90 Tagen, die Kurve stand am 18.12. noch oben.
- Auf Deutsch gibt es das kaum: #inthistown 496.000 Videos, #indieserstadt 7.416.
- Aufbau der erfolgreichen Clips: absurde Regel im ersten Satz, eine Kette, die eskaliert, „du“ bist die Ausnahme,
  eine Wendung am Schluss, dann Kommentarfrage und Aufruf zum Folgen. Format und Stil übernommen, Geschichte,
  Figuren und Bilder sind eigen (keine fremden Meme-Figuren oder -Wörter).
- Jede Folge steht für sich: Man versteht alles ohne Vorwissen.

Ablauf: Die Regel der Stadt: Niemand darf schlafen, solange noch einer online ist. Und du bist immer online. Die Kette
der Übermüdeten (Kioskmann, Kontrolleur, Tierarzt, Oma, Dackel, Bürgermeister), dann will die Stadt dich offline
kriegen (Stecker, Internet, Schlaflied), du hast jedes Mal eine Antwort. Um fünf gehst du offline, die ganze Stadt
schläft in derselben Sekunde ein, Licht für Licht. Nur du liegst wach.
- Aufruf zum Folgen in der Geschichte: Oma wacht in ihrer Wolle auf und fragt in die Kamera: „Und du? Wie lange warst
  du am längsten wach? Und folg ihm, sonst muss die ganze Stadt wieder wach bleiben.“ Dazu die FOLGEN-Pille.
- Refrain viermal (Anfang, Hotspot, nur du wach) mit Zoom und gelbem HIGH.

Keine Drogen, kein Alkohol: „high“ kommt nur vom Schlafmangel. Keine Marken: Konsole, Handy, Powerbank ohne Namen.
"""

TITLE = "SO HIGH"
FOLGE = "IN DIESER STADT"
REFRAIN = "Du bist so fucking high."

# Erzähler: Klon der Stimme aus Staffel 1 (erzaehler_11). Oma: Klon refs/oma.wav.
VOICES = {"erzaehler": "erzaehler", "oma": "oma"}

# Ein Abschnitt = ein TTS-Aufruf. gelb: Wörter, die im Untertitel gelb erscheinen;
# schilder: (ab Wort-Nr., Text, Art) kleine Schilder/Geräuschwörter.
ALLE = [
    dict(id="p01", who="erzaehler",
         sub="In dieser Stadt darf niemand schlafen, solange noch einer online ist.",
         gelb=["dieser", "Stadt", "niemand", "schlafen", "online"], schilder=[(4, "3:12 UHR", "uhr")]),
    dict(id="p02", who="erzaehler", sub="Und du bist immer online. Du bist so fucking high.",
         gelb=["immer", "online", "fucking", "high"], refrain=5),
    dict(id="p03", who="erzaehler", sub="Der Kioskmann schnarcht im Stehen.",
         gelb=["Kioskmann", "schnarcht", "Stehen"], schilder=[(2, "ZZZ", "geraeusch")]),
    dict(id="p04", who="erzaehler", sub="Der Kontrolleur kontrolliert sein eigenes Ticket. Dreimal.",
         gelb=["Kontrolleur", "eigenes", "Ticket", "Dreimal"]),
    dict(id="p05", who="erzaehler", sub="Der Tierarzt hört ein Kuscheltier ab.",
         gelb=["Tierarzt", "Kuscheltier"]),
    dict(id="p06", who="erzaehler", sub="Oma strickt um vier Uhr morgens den vierzigsten Schal.",
         gelb=["Oma", "strickt", "vier", "vierzigsten", "Schal"], schilder=[(7, "SCHAL NR. 40", "klein")]),
    dict(id="p07", who="erzaehler", sub="Sogar der Dackel hat Augenringe.",
         gelb=["Dackel", "Augenringe"]),
    dict(id="p08", who="erzaehler", sub="Und der Bürgermeister hält seine Rede im Bademantel.",
         gelb=["Bürgermeister", "Rede", "Bademantel"]),
    dict(id="p09", who="erzaehler", sub="Die ganze Stadt beschließt: Du musst offline.",
         gelb=["ganze", "Stadt", "offline"]),
    dict(id="p10", who="erzaehler", sub="Oma zieht den Stecker. Du hast eine Powerbank.",
         gelb=["Stecker", "Powerbank"]),
    dict(id="p11", who="erzaehler",
         sub="Der Bürgermeister schaltet das Internet ab. Du machst einen Hotspot. Du bist so fucking high.",
         gelb=["Internet", "ab", "Hotspot", "fucking", "high"], refrain=10,
         schilder=[(4, "INTERNET: AUS", "rot")]),
    dict(id="p12", who="erzaehler", sub="Die Nachbarn singen unter deinem Fenster ein Schlaflied. Du drehst lauter.",
         gelb=["Nachbarn", "Schlaflied", "lauter"]),
    dict(id="p13", who="erzaehler", sub="Um fünf Uhr morgens gehst du endlich offline.",
         gelb=["fünf", "offline"], schilder=[(1, "5:00 UHR", "uhr")]),
    dict(id="p14", who="erzaehler", sub="Und in derselben Sekunde schläft die ganze Stadt ein. Licht für Licht.",
         gelb=["derselben", "Sekunde", "ganze", "Stadt", "Licht"]),
    dict(id="p15", who="erzaehler", sub="Der Kioskmann auf der Kasse. Der Kontrolleur im Gang. Oma in der Wolle.",
         gelb=["Kasse", "Gang", "Wolle"]),
    dict(id="p16", who="erzaehler", sub="Nur einer liegt noch wach. Du. Du bist so fucking high.",
         gelb=["einer", "wach", "Du", "fucking", "high"], refrain=6),
    dict(id="o01", who="oma",
         sub="Und du? Wie lange warst du am längsten wach? Und folg ihm, sonst muss die ganze Stadt wieder wach "
             "bleiben.",
         gelb=["längsten", "wach", "folg", "Stadt"]),
]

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
    print(len(LINES), "Abschnitte,", n, "Wörter (Bingo: 19 Abschnitte, 182 Wörter, 73,1 s)")
