"""SO HIGH · Folge 6: „Der Weihnachtsmarkt“ (eigene Geschichte; Rezept von Folge 3–5: Du-Erzähler mit Refrain,
versteckte Wendung, faire Hinweise, Pointe zuletzt, Gag in jedem Satz). Tag = Datum: Folge 6 ist Tag 11 (11. Dezember).

Geschichte: Tag elf ohne Schlaf. Heute geht er unter Menschen, auf den Weihnachtsmarkt. Der Baum von gestern steht noch
im Zimmer und klopft nicht mehr (Rückgriff auf Folge 5). Mütze, Geweih, Lichterkette, Hose dreimal kontrolliert. Auf dem
Markt vor dem Kiosk steht der Kassierer jetzt am Punschstand, mit Tannennadeln im Bart (er hing ja eine Nacht im Baum).
Er guckt sofort auf die Hose: alles da. Er bestellt den größten Punsch. Kassierer: „Den größten? Für dich… mache ich ihn
mit allem.“ Drei Schlucke, ihm wird warm, er ist sich sicher: so fucking drunk. Er umarmt die Oma (sie bekreuzigt sich),
tanzt mit ihrem Dackel (der Dackel führt), fährt elf Runden Kinderkarussell, dirigiert den Kinderchor (Refrain). Nach
Hause will er, findet aber den Ausgang nicht: Der Markt hat vier Buden. Dann hält ihm der Kassierer sein Handy hin: er
und der Dackel, hunderttausend Aufrufe. Kassierer: „Und Junge… das war Kinderpunsch.“ Null Prozent, mit Sahne und
Streuseln. Du bist nicht drunk. Du bist so fucking high.
Versteckte Wendung mit fairen Hinweisen: Schild KINDERPUNSCH am Topf, Becher mit Rentiergesicht, Sahne und Streuseln,
„mit allem“, Kinderkarussell, Kinderchor; der Kassierer hat ab dem Becher immer sein Handy hoch (er filmt).
Kein Alkohol und keine Drogen: „drunk“ glaubt er nur, „high“ kommt vom Schlafmangel und den Energydrinks.
"""

TITLE = "SO HIGH"
FOLGE = "FOLGE 6"
REFRAIN = "Du bist so fucking high."

# Erzähler: Klon der Stimme aus Folge 1–4 (erzaehler_11). Kassierer: Klon seines Satzes aus Folge 3.
VOICES = {"erzaehler": "erzaehler", "kassierer": "kassierer"}

# Ein Abschnitt = ein TTS-Aufruf. gelb: Wörter, die im Untertitel gelb erscheinen;
# schilder: (ab Wort-Nr., Text, Art) kleine Schilder/Geräuschwörter.
ALLE = [
    dict(id="p01", who="erzaehler",
         sub="Du bist so fucking high. Tag elf ohne Schlaf. Heute: Weihnachtsmarkt. Unter Menschen.",
         gelb=["fucking", "high", "elf", "Weihnachtsmarkt", "Menschen"], refrain=0,
         schilder=[(5, "264 STUNDEN", "uhr")]),
    dict(id="p02", who="erzaehler",
         sub="Der Baum von gestern steht noch im Zimmer. Er klopft nicht mehr. Gutes Zeichen.",
         gelb=["Baum", "gestern", "klopft", "nicht", "mehr", "Gutes", "Zeichen"]),
    dict(id="p03", who="erzaehler", sub="Mütze. Geweih. Lichterkette. Hose? Dreimal kontrolliert.",
         gelb=["Mütze", "Geweih", "Lichterkette", "Hose", "Dreimal"],
         schilder=[(0, "FLUPP", "geraeusch"), (4, "HOSE AN", "haken")]),
    dict(id="p04", who="erzaehler",
         sub="Auf dem Markt steht der Kassierer jetzt am Punschstand. Er hat noch Nadeln im Bart.",
         say="Auf dem Markt steht der Kassierer jetzt am Punsch-Stand. Er hat noch Nadeln im Bart.",
         gelb=["Kassierer", "Punschstand", "Nadeln", "Bart"]),
    dict(id="p05", who="erzaehler",
         sub="Er guckt sofort auf deine Hose. Alles da. Du bestellst einen Punsch. Den größten.",
         gelb=["Hose", "Alles", "da", "Punsch", "größten"]),
    dict(id="k01", who="kassierer", sub="Den größten? Für dich… mache ich ihn mit allem.",
         gelb=["größten", "allem"], sprechblase=True),
    dict(id="p06", who="erzaehler",
         sub="Drei Schlucke. Dir wird warm. Du bist dir sicher: Du bist so fucking drunk.",
         gelb=["Drei", "Schlucke", "warm", "sicher", "fucking", "drunk"],
         schilder=[(2, "HICKS", "geraeusch")]),
    dict(id="p07", who="erzaehler",
         sub="Du umarmst die Oma. Sie bekreuzigt sich. Du tanzt mit ihrem Dackel. Der Dackel führt.",
         gelb=["umarmst", "Oma", "bekreuzigt", "tanzt", "Dackel", "führt"]),
    dict(id="p08", who="erzaehler", sub="Du fährst Kinderkarussell. Elf Runden. Eine für jeden Tag ohne Schlaf.",
         gelb=["Kinderkarussell", "Elf", "Runden", "Tag", "Schlaf"], schilder=[(3, "11 RUNDEN", "klein")]),
    dict(id="p09", who="erzaehler", sub="Du dirigierst den Kinderchor. Laut. Falsch. Du bist so fucking high.",
         gelb=["dirigierst", "Kinderchor", "Laut", "Falsch", "fucking", "high"], refrain=6,
         schilder=[(4, "LA LA LAAA", "geraeusch")]),
    dict(id="p10", who="erzaehler",
         sub="Du willst nach Hause. Aber du findest den Ausgang nicht. Der Markt hat vier Buden.",
         gelb=["Hause", "Ausgang", "nicht", "vier", "Buden"], schilder=[(13, "4 BUDEN", "klein")]),
    dict(id="p11", who="erzaehler",
         sub="Da hält dir der Kassierer sein Handy hin. Darauf: du. Mit dem Dackel. Hunderttausend Aufrufe.",
         gelb=["Handy", "du", "Dackel", "Hunderttausend", "Aufrufe"]),
    dict(id="k02", who="kassierer", sub="Und Junge… das war Kinderpunsch.", gelb=["Kinderpunsch"], sprechblase=True),
    dict(id="p12", who="erzaehler",
         sub="Null Prozent. Mit Sahne und Streuseln. Du bist nicht drunk. Du bist so fucking high.",
         gelb=["Null", "Prozent", "Sahne", "Streuseln", "nicht", "drunk", "fucking", "high"], refrain=10,
         schilder=[(0, "0,0 %", "rot")]),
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
    print(len(LINES), "Abschnitte,", n, "Wörter (Folge 5: 17 Abschnitte, 206 Wörter, 70,6 s)")
