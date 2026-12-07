"""SO HIGH · Folge 3: „Die Hose“ (eigene Geschichte; Format wie Folge 1 und 2: Du-Erzähler mit Refrain,
Wort-für-Wort-Untertitel, schnelle Schnitte).

Was wir aus dem Vorbild gelernt haben (Neuanalyse vor dieser Folge):
  * Versteckte Wendung statt Ironie: Der Zuschauer erlebt alles aus seiner Sicht und glaubt mit ihm, dass ihn alle
    erkennen. Faire Hinweise („komisch frisch… untenrum“, „ist dir nicht kalt?“, Blick nach unten), aber die Beine sind
    bis zur Auflösung nie im Bild. Pointe am Ende: „Junge… deine Hose.“
  * Alltag (kurz zum Kiosk) statt Spezialfall, jeder Satz ein Gag mit konkretem, absurdem Detail.
  * Fluchwort in fast jedem Satz, Refrain „Du bist so fucking high.“ dreimal (Anfang, Mitte, Ende), Sprechtext „hai“.
  * Übertriebene Gesichter (Grinsen, Schock-Mund), ca. 60 s.
Geschichte: Tag sieben ohne Schlaf, die letzte Dose ist leer. Er muss zum Kiosk, aber inkognito (er ist Streamer, mit
sieben Zuschauern): Hoodie an, Kapuze auf, Sonnenbrille. Draußen minus drei Grad, komisch frisch untenrum. Trotzdem
erkennt ihn jeder: Eine Oma bekreuzigt sich und hält ihrem Dackel die Augen zu, Kinder lachen, ein Typ fotografiert
mit Blitz. Er hält das für Fans, winkt wie die Queen, gibt einem Kind ein Autogramm auf die Stirn; die Mutter ruft die
Polizei. Der Kassierer: „Junge… ist dir nicht kalt?“ – Kalt? Er hat doch einen Hoodie an. Rabatt, wenn er sofort
geht. Draußen wartet die Polizei (Personenschutz, endlich), die Beamten gucken an ihm runter. Der Müllmann tippt ihm
auf die Schulter und lächelt zum ersten Mal nicht: „Junge… deine Hose.“ Herzchen-Boxershorts, Tennissocken,
Badelatschen. Das Blitz-Foto hat zwei Millionen Aufrufe: Jetzt ist er wirklich ein Star.
Keine Drogen: „high“ kommt nur vom Schlafmangel und den Energydrinks.
"""

TITLE = "SO HIGH"
FOLGE = "FOLGE 3"
REFRAIN = "Du bist so fucking high."

# Erzähler: Klon der Stimme aus Folge 1/2 (erzaehler_11). Kassierer: VoiceDesign wie in Folge 1.
# Müllmann: Klon der Nikolaus-Stimme aus Folge 2 (er war der Nikolaus), Ersatz VoiceDesign.
VOICES = {"erzaehler": "erzaehler", "kassierer": "kassierer", "muellmann": "muellmann"}

# Ein Abschnitt = ein TTS-Aufruf. gelb: Wörter, die im Untertitel gelb erscheinen;
# schilder: (ab Wort-Nr., Text, Art) kleine Schilder/Geräuschwörter.
ALLE = [
    dict(id="p01", who="erzaehler", sub="Du bist so fucking high. Tag sieben ohne Schlaf. Und die letzte scheiß Dose ist leer.",
         gelb=["fucking", "high", "sieben", "scheiß", "leer"], refrain=0,
         schilder=[(5, "168 STUNDEN", "uhr"), (15, "LEER.", "klein")]),
    dict(id="p02", who="erzaehler",
         sub="Du musst zum Kiosk. Aber inkognito. Du bist schließlich Streamer. Mit sieben fucking Zuschauern.",
         gelb=["Kiosk", "inkognito", "Streamer", "sieben", "fucking"], schilder=[(11, "7 ZUSCHAUER", "klein")]),
    dict(id="p03", who="erzaehler", sub="Hoodie an. Kapuze auf. Sonnenbrille. Keiner wird dich erkennen.",
         gelb=["Hoodie", "Kapuze", "Sonnenbrille", "Keiner"],
         schilder=[(2, "FLUPP", "geraeusch"), (6, "100 % INKOGNITO", "klein")]),
    dict(id="p04", who="erzaehler", sub="Draußen: minus drei fucking Grad. Komisch frisch. Untenrum.",
         gelb=["minus", "drei", "fucking", "Grad", "frisch", "Untenrum"],
         schilder=[(1, "-3 °C", "kalt"), (7, "BRRR", "geraeusch")]),
    dict(id="p05", who="erzaehler",
         sub="Trotzdem erkennt dich jeder. Eine Oma bekreuzigt sich. Und hält ihrem Dackel die Augen zu.",
         gelb=["jeder", "Oma", "bekreuzigt", "Dackel", "Augen"]),
    dict(id="p06", who="erzaehler", sub="Zwei Kinder zeigen auf dich und lachen sich fucking tot.",
         gelb=["Kinder", "zeigen", "lachen", "fucking", "tot"], schilder=[(6, "HAHAHA", "geraeusch")]),
    dict(id="p07", who="erzaehler", sub="Ein Typ macht ein Foto. Mit fucking Blitz.",
         gelb=["Foto", "fucking", "Blitz"], schilder=[(4, "KLICK!", "geraeusch")]),
    dict(id="p08", who="erzaehler", sub="Klar. Das sind Fans. Du bist ein fucking Star.",
         gelb=["Fans", "fucking", "Star"]),
    dict(id="p09", who="erzaehler",
         sub="Du winkst wie die Queen. Und gibst einem Kind ein Autogramm. Auf die Stirn.",
         gelb=["winkst", "Queen", "Autogramm", "Stirn"], schilder=[(12, "QUIETSCH", "geraeusch")]),
    dict(id="p10", who="erzaehler", sub="Die Mutter ruft die fucking Polizei. Du bist so fucking high.",
         gelb=["Mutter", "fucking", "Polizei", "high"], refrain=6, schilder=[(2, "110", "handy")]),
    dict(id="p11", who="erzaehler", sub="Im Kiosk glotzt dich der Kassierer an. Lange. Sehr lange.",
         gelb=["Kiosk", "glotzt", "Lange", "Sehr", "lange"], schilder=[(0, "KLING!", "geraeusch")]),
    dict(id="k01", who="kassierer", sub="Junge… ist dir nicht kalt?", say="Junge, ist dir nicht kalt?", gelb=["kalt"],
         sprechblase=True),
    dict(id="p12", who="erzaehler", sub="Kalt? Du hast doch einen Hoodie an. Idiot.",
         gelb=["Kalt", "Hoodie", "Idiot"]),
    dict(id="p13", who="erzaehler", sub="Du kaufst zwölf Dosen. Er gibt dir Rabatt, wenn du sofort gehst.",
         gelb=["zwölf", "Rabatt", "sofort"], schilder=[(2, "12×", "klein"), (7, "-50 %", "rot")]),
    dict(id="p14", who="erzaehler", sub="Draußen wartet schon die Polizei. Personenschutz. Endlich.",
         gelb=["Polizei", "Personenschutz", "Endlich"], schilder=[(5, "VIP", "klein")]),
    dict(id="p15", who="erzaehler", sub="Die gucken dich an. Dann runter. Dann langsam wieder hoch.",
         gelb=["runter", "langsam", "hoch"]),
    dict(id="p16", who="erzaehler",
         sub="Dann tippt dir der Müllmann auf die Schulter. Er lächelt nicht. Zum ersten fucking Mal.",
         gelb=["Müllmann", "Schulter", "nicht", "ersten", "fucking"], schilder=[(1, "TIPP TIPP", "geraeusch")]),
    dict(id="m01", who="muellmann", sub="Junge… deine Hose.", say="Junge, deine Hose.", gelb=["Hose"], sprechblase=True),
    dict(id="p17", who="erzaehler", sub="Du guckst runter. Herzchen-Boxershorts. Tennissocken. Badelatschen.",
         gelb=["Herzchen-Boxershorts", "Tennissocken", "Badelatschen"]),
    dict(id="p18", who="erzaehler",
         sub="Das Foto mit Blitz? Zwei Millionen Aufrufe. Jetzt bist du wirklich ein fucking Star. "
             "Du bist so fucking high.",
         gelb=["Blitz", "Zwei", "Millionen", "wirklich", "Star", "fucking", "high"], refrain=14),
]

for _l in ALLE:
    _l.setdefault("kind", "zeile")
    _l.setdefault("say", _l["sub"].replace("…?", "?").replace("…!", "!").replace("… ", ", ").replace("…", ",")
                  .replace("high", "hai"))   # englisches „high“ (Qwen liest sonst deutsch „hich“)
    _l.setdefault("gelb", [])
    _l.setdefault("schilder", [])
    _l.setdefault("farbe", {})

LINES = ALLE

if __name__ == "__main__":
    n = 0
    for l in LINES:
        n += len(l["say"].split())
        print(f'{l["id"]:4} {l["who"]:10} {l["say"]}')
    print(len(LINES), "Abschnitte,", n, "Wörter (Folge 1: 207 Wörter in 65 s)")
