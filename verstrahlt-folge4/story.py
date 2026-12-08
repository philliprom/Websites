"""SO HIGH · Folge 4: „Heiligabend“ (eigene Geschichte; Rezept von Folge 3, die mit 26.400 Aufrufen in 6 h lief:
Du-Erzähler mit Refrain, versteckte Wendung, faire Hinweise, Pointe zuletzt, Gag in jedem Satz).

Geschichte: Tag neun ohne Schlaf. Er hat nachgerechnet: Heute ist Heiligabend. Und er hat kein einziges Geschenk.
Mission Weihnachten: Mütze, Rentiergeweih, Lichterkette, und diesmal mit Hose (Rückgriff auf Folge 3). Draußen ist
niemand im Stress, Kinder gehen zur Schule („an Heiligabend, krasse Streber“). Im Kiosk kauft er alles, was blinkt; der
Kassierer aus Folge 3 erkennt ihn und guckt als Erstes auf seine Hose, dann bietet er einen Adventskalender an („der
Typ ist so verpeilt“). Ein Kind öffnet Türchen Nummer neun („so im Rückstand“) und schenkt ihm aus Mitleid seine
Schokolade. Bei den Eltern singt er „Stille Nacht“, alle Strophen. Mama macht auf: Bademantel, Gurken im Gesicht. Kein
Baum, kein Essen, Papa mit Chips auf dem Sofa. Er nimmt Mama fest in den Arm, die Armen haben Weihnachten vergessen.
Mama: „Schatz… Heiligabend ist in zwei Wochen.“ Er geht heim, schläft endlich, und wacht am 27. Dezember auf.
Weihnachten verpennt.
Versteckte Wendung: Das Datum ist nie im Bild (Handy leer), bis Mama es sagt. Hinweise: alle entspannt, Schulkinder,
Adventskalender, Türchen 9, Adventskranz mit zwei Kerzen, Mama im Bademantel, kein Baum.
Keine Drogen: „high“ kommt nur vom Schlafmangel und den Energydrinks.
"""

TITLE = "SO HIGH"
FOLGE = "FOLGE 4"
REFRAIN = "Du bist so fucking high."

# Erzähler: Klon der Stimme aus Folge 1–3 (erzaehler_11). Kassierer: Klon seines Satzes aus Folge 3.
# Mama: neu per VoiceDesign.
VOICES = {"erzaehler": "erzaehler", "kassierer": "kassierer", "mama": "mama"}

# Ein Abschnitt = ein TTS-Aufruf. gelb: Wörter, die im Untertitel gelb erscheinen;
# schilder: (ab Wort-Nr., Text, Art) kleine Schilder/Geräuschwörter.
ALLE = [
    dict(id="p01", who="erzaehler",
         sub="Du bist so fucking high. Tag neun ohne Schlaf. Du hast nachgerechnet: Heute ist Heiligabend.",
         gelb=["fucking", "high", "neun", "nachgerechnet", "Heiligabend"], refrain=0,
         schilder=[(5, "216 STUNDEN", "uhr"), (12, "HEUTE: 24.12.", "haken")]),
    dict(id="p02", who="erzaehler", sub="Und du hast kein einziges fucking Geschenk. Nicht mal für Oma.",
         gelb=["kein", "einziges", "fucking", "Geschenk", "Oma"], schilder=[(6, "0 GESCHENKE", "rot")]),
    dict(id="p03", who="erzaehler",
         sub="Mission Weihnachten: Mütze. Rentiergeweih. Lichterkette. Und diesmal: mit Hose.",
         gelb=["Mission", "Weihnachten", "Mütze", "Rentiergeweih", "Lichterkette", "Hose"],
         schilder=[(2, "FLUPP", "geraeusch"), (7, "MIT HOSE", "haken")]),
    dict(id="p04", who="erzaehler", sub="Draußen: Weihnachtsstress? Fehlanzeige. Alle sind so fucking entspannt.",
         gelb=["Weihnachtsstress", "Fehlanzeige", "fucking", "entspannt"]),
    dict(id="p05", who="erzaehler", sub="Die Kinder gehen zur Schule. An Heiligabend. Krasse fucking Streber.",
         gelb=["Schule", "Heiligabend", "Krasse", "fucking", "Streber"]),
    dict(id="p06", who="erzaehler",
         sub="Im Kiosk kaufst du alles, was blinkt. Einen singenden Elch. Und einen Duftbaum für Papa.",
         gelb=["Kiosk", "blinkt", "singenden", "Elch", "Duftbaum", "Papa"],
         schilder=[(0, "KLING!", "geraeusch"), (8, "DÜDELDÜ", "geraeusch")]),
    dict(id="p07", who="erzaehler", sub="Der Kassierer erkennt dich sofort. Und guckt als Erstes auf deine Hose.",
         gelb=["erkennt", "sofort", "Erstes", "Hose"]),
    dict(id="k01", who="kassierer", sub="Willst du noch einen Adventskalender?", gelb=["Adventskalender"],
         sprechblase=True),
    dict(id="p08", who="erzaehler", sub="Einen Adventskalender? An Heiligabend? Der Typ ist so fucking verpeilt.",
         gelb=["Adventskalender", "Heiligabend", "fucking", "verpeilt"]),
    dict(id="p09", who="erzaehler",
         sub="Draußen öffnet ein Kind gerade Türchen Nummer neun. Der Kleine ist so im Rückstand.",
         gelb=["Türchen", "neun", "Rückstand"], schilder=[(6, "TÜRCHEN 9", "klein")]),
    dict(id="p10", who="erzaehler", sub="Er schenkt dir seine Schokolade. Aus Mitleid. Du bist so fucking high.",
         gelb=["schenkt", "Schokolade", "Mitleid", "fucking", "high"], refrain=7),
    dict(id="p11", who="erzaehler",
         sub="Du sprintest zu deinen Eltern. Klingelst. Und singst „Stille Nacht“. Alle Strophen.",
         gelb=["Eltern", "Klingelst", "Stille", "Nacht", "Alle", "Strophen"],
         schilder=[(5, "DING DONG", "geraeusch"), (8, "LA LA LAAA", "geraeusch")]),
    dict(id="p12", who="erzaehler", sub="Mama macht auf. Im Bademantel. Mit Gurken im Gesicht.",
         gelb=["Mama", "Bademantel", "Gurken", "Gesicht"]),
    dict(id="p13", who="erzaehler", sub="Kein Baum. Kein Essen. Papa liegt auf dem Sofa. Mit Chips.",
         gelb=["Kein", "Baum", "Essen", "Papa", "Sofa", "Chips"], schilder=[(10, "KNISTER", "geraeusch")]),
    dict(id="p14", who="erzaehler",
         sub="Oh nein. Die haben Weihnachten vergessen. Du nimmst Mama ganz fest in den Arm.",
         gelb=["vergessen", "Mama", "fest", "Arm"]),
    dict(id="m01", who="mama", sub="Schatz… Heiligabend ist in zwei Wochen.", gelb=["zwei", "Wochen"],
         sprechblase=True),
    dict(id="p15", who="erzaehler",
         sub="Du gehst heim. Und schläfst. Endlich. Du wachst auf: am siebenundzwanzigsten Dezember. "
             "Weihnachten? Verpennt. Du bist so fucking high.",
         gelb=["schläfst", "Endlich", "siebenundzwanzigsten", "Dezember", "Verpennt", "fucking", "high"],
         refrain=14, schilder=[(9, "27.12.", "rot")]),
]

for _l in ALLE:
    _l.setdefault("kind", "zeile")
    _l.setdefault("say", _l["sub"].replace("…?", "?").replace("…!", "!").replace("… ", ", ").replace("…", ",")
                  .replace("„", "").replace("“", "").replace("high", "hai"))   # englisches „high“ (Qwen liest sonst „hich“)
    _l.setdefault("gelb", [])
    _l.setdefault("schilder", [])
    _l.setdefault("farbe", {})

LINES = ALLE

if __name__ == "__main__":
    n = 0
    for l in LINES:
        n += len(l["say"].split())
        print(f'{l["id"]:4} {l["who"]:10} {l["say"]}')
    print(len(LINES), "Abschnitte,", n, "Wörter (Folge 3: 20 Abschnitte, 74,7 s)")
