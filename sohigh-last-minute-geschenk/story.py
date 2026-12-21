"""SO HIGH · „Das Last-Minute-Geschenk“ (eigene Geschichte). Erscheint am 21. Dezember 2026.

Warum dieses Thema (Trend-Recherche vom 20.12., siehe KANAELE.md):
- #lastminutegeschenk steigt in Deutschland bis Heiligabend (3,4 Mio. Aufrufe in 7 Tagen). Fast alle Top-Videos
  dazu sind Werbung, eine Geschichte gibt es kaum.
- Jeder kennt die Lage: kurz vor Weihnachten, kein Geschenk, nur die Tankstelle hat noch offen.
- Format wie zuletzt: Ein Erzähler spricht dich an, jeder Satz hat ein eigenes Bild, der Refrain kommt dreimal,
  am Ende steht eine Wendung, eine Kommentarfrage und ein Aufruf zum Folgen, gesprochen von Oma.
- Die Folge steht für sich: Man versteht alles ohne Vorwissen.

Ablauf: 23.12., kurz vor Mitternacht, nur die Tankstelle hat offen, und du hast noch kein Geschenk. Du kaufst mit
übermüdeter Logik ein: Scheibenwischwasser für Oma (damit sie klar sieht), einen Duftbaum für Mama (ein
Weihnachtsbaum, der nicht nadelt), ein Starthilfekabel für Papa (damit er morgens anspringt), eine Bockwurst für den
Dackel (die isst du selbst), ein Nackenkissen für dich (für die Schlange). An der Kasse steht die halbe Stadt, der
Bürgermeister kauft einen Adventskalender, ganz vorne zahlt Oma in Kleingeld. Weil es kein Geschenkpapier gibt,
wickelst du alles in Klebeband. Wendung an Heiligabend: Die ganze Familie war auch an der Tankstelle. Oma schenkt dir
Scheibenwischwasser, Mama einen Duftbaum, Papa ein Starthilfekabel, und keiner von euch hat ein Auto. Nur der Dackel
freut sich über die leere Klebebandrolle. Und du schläfst schon im Nackenkissen.
- Aufruf zum Folgen in der Geschichte: Oma fragt in die Kamera: „Und du? Was war dein schlimmstes Geschenk in letzter
  Minute? Und folg ihm, sonst kriegst du nächstes Jahr wieder Scheibenwischwasser.“ Dazu die FOLGEN-Pille.
- Refrain dreimal (Anfang, Klebeband, Schlaf im Nackenkissen) mit Ranzoom und gelbem HIGH.

Keine Drogen, kein Alkohol: „high“ kommt nur vom Schlafmangel. Keine Marken: Tankstelle, Kanister, Duftbaum,
Kabel, Wurst und Kasse sind ohne Namen. Kein Gesundheitsrisiko: Niemand trinkt oder isst etwas, das man nicht isst.
"""

TITLE = "SO HIGH"
FOLGE = "LAST-MINUTE-GESCHENK"
REFRAIN = "Du bist so fucking high."

# Erzähler: Klon der Stimme aus Staffel 1 (erzaehler_11). Oma: Klon refs/oma.wav.
VOICES = {"erzaehler": "erzaehler", "oma": "oma"}

# Ein Abschnitt = ein TTS-Aufruf. gelb: Wörter, die im Untertitel gelb erscheinen;
# schilder: (ab Wort-Nr., Text, Art) kleine Schilder/Geräuschwörter.
ALLE = [
    dict(id="p01", who="erzaehler",
         sub="Dreiundzwanzigster Dezember, kurz vor Mitternacht. Nur noch die Tankstelle hat offen.",
         gelb=["Dreiundzwanzigster", "Mitternacht", "Tankstelle", "offen"], schilder=[(2, "23:41 UHR", "uhr")]),
    dict(id="p02", who="erzaehler",
         sub="Du bist seit drei Tagen wach. Und hast noch kein einziges Geschenk. Du bist so fucking high.",
         gelb=["drei", "Tagen", "wach", "einziges", "Geschenk", "fucking", "high"], refrain=12),
    dict(id="p03", who="erzaehler", sub="Für Oma nimmst du Scheibenwischwasser. Damit sie endlich wieder klar sieht.",
         gelb=["Oma", "Scheibenwischwasser", "klar", "sieht"]),
    dict(id="p04", who="erzaehler", sub="Für Mama einen Duftbaum. Ein Weihnachtsbaum, der nicht nadelt.",
         gelb=["Mama", "Duftbaum", "Weihnachtsbaum", "nadelt"]),
    dict(id="p05", who="erzaehler", sub="Für Papa ein Starthilfekabel. Damit er morgens endlich anspringt.",
         gelb=["Papa", "Starthilfekabel", "morgens", "anspringt"]),
    dict(id="p06", who="erzaehler", sub="Für den Dackel eine Bockwurst. Die isst du auf dem Heimweg.",
         gelb=["Dackel", "Bockwurst", "isst", "Heimweg"]),
    dict(id="p07", who="erzaehler", sub="Und für dich ein Nackenkissen. Für die Schlange.",
         gelb=["dich", "Nackenkissen", "Schlange"]),
    dict(id="p08", who="erzaehler", sub="Denn an der Kasse steht die halbe Stadt.",
         gelb=["Kasse", "halbe", "Stadt"]),
    dict(id="p09", who="erzaehler", sub="Der Bürgermeister kauft einen Adventskalender. Am dreiundzwanzigsten.",
         gelb=["Bürgermeister", "Adventskalender", "dreiundzwanzigsten"],
         schilder=[(5, "NOCH 1 TÜRCHEN", "klein")]),
    dict(id="p10", who="erzaehler", sub="Und ganz vorne zahlt Oma. Alles in Kleingeld.",
         gelb=["Oma", "Kleingeld"], schilder=[(6, "KLIMPER", "geraeusch")]),
    dict(id="p11", who="erzaehler",
         sub="Geschenkpapier gibt es nicht. Also wickelst du alles in Klebeband. Du bist so fucking high.",
         gelb=["Geschenkpapier", "nicht", "alles", "Klebeband", "fucking", "high"], refrain=10),
    dict(id="p12", who="erzaehler", sub="Heiligabend. Alle packen aus.",
         gelb=["Heiligabend", "packen", "aus"]),
    dict(id="p13", who="erzaehler", sub="Oma kriegt Scheibenwischwasser. Und schenkt dir: Scheibenwischwasser.",
         gelb=["Oma", "Scheibenwischwasser", "dir"]),
    dict(id="p14", who="erzaehler", sub="Mama schenkt dir einen Duftbaum. Papa ein Starthilfekabel.",
         gelb=["Mama", "Duftbaum", "Papa", "Starthilfekabel"]),
    dict(id="p15", who="erzaehler",
         sub="Die ganze Familie war auch an der Tankstelle. Und keiner von euch hat ein Auto.",
         gelb=["ganze", "Familie", "Tankstelle", "keiner", "Auto"], schilder=[(13, "AUTOS: 0", "rot")]),
    dict(id="p16", who="erzaehler", sub="Nur der Dackel freut sich. Über die leere Klebebandrolle.",
         gelb=["Dackel", "freut", "leere", "Klebebandrolle"]),
    dict(id="p17", who="erzaehler", sub="Und du schläfst schon. Im Nackenkissen. Du bist so fucking high.",
         gelb=["schläfst", "Nackenkissen", "fucking", "high"], refrain=6),
    dict(id="o01", who="oma",
         sub="Und du? Was war dein schlimmstes Geschenk in letzter Minute? Und folg ihm, sonst kriegst du nächstes "
             "Jahr wieder Scheibenwischwasser.",
         gelb=["schlimmstes", "Geschenk", "letzter", "Minute", "folg", "Scheibenwischwasser"]),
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
    print(len(LINES), "Abschnitte,", n, "Wörter (In dieser Stadt: 17 Abschnitte, 174 Wörter, 62,3 s)")
