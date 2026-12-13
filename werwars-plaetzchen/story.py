"""WER WAR'S? „Wer hat Omas Plätzchen gegessen?“ – ein Krimi zum Mitraten in 60 Sekunden (eigene Geschichte).

Neues Format im SO-HIGH-Stil (3D-Toon, derselbe Erzähler spricht dich an, Wort-für-Wort-Untertitel, ohne Musik),
aber KEINE Serie: Das Video versteht man ohne Vorwissen, keine Folgennummer, keine Tag-Zählung, keine Rückgriffe.

Aufbau:
- Sekunde 0: Oma mit der leeren Dose: „Meine Plätzchen!“ Dann die Gegenüberstellung: vier Verdächtige vor der
  Messlatte. „Einer von diesen vier hat sie gegessen. Die Lösung ist im Bild versteckt.“ (Rätsel ab Sekunde 1)
- Fairer Fakt: Draußen schneit es seit Stunden (Fenster). (Die Rückblende „Vor zehn Minuten war die Dose noch voll.“
  ist beim Umbau mit Refrain rausgeflogen, damit das Video unter 65 s bleibt.)
- Vier Aussagen, je ein Satz: Bernd (Mütze, Schal: „Ich war die ganze Zeit draußen. Lichterkette aufhängen.“),
  Gabi (Handy: Küche, Tante Inge), Lena (Schokolade im Gesicht: „Ich hab nur gemalt!“), der Nachbar von oben
  (rote Augen, Energydose: „Ich hab geschlafen. Ganz tief.“).
- Countdown, dann die Auflösung mit Rückspulen und rotem Kreis: Bernd. Auf seiner Mütze liegt keine einzige Flocke,
  hinter ihm schneit es, und die Lichterkette liegt noch im Karton auf der Fensterbank.
- Falsche Fährten werden fair aufgelöst: Lenas Schokolade ist vom Schoko-Nikolaus (Goldpapier in der Hand).
- Vor dem Countdown: „Schreib's in die Kommentare.“ (Tipp abgeben, bevor die Lösung kommt.)
- Gabi hat die Wahrheit gesagt: Sie telefoniert immer noch mit Tante Inge.
- Zweite Pointe: Der Nachbar hat auch gelogen – der hat seit drei Tagen nicht geschlafen. Zum Schluss: „Und das
  allerletzte Plätzchen? Das hat der Dackel.“ (er sitzt unter dem Couchtisch und kaut)
Keine Drogen, kein Alkohol.

Umbau nach Rückmeldung („Wir brauchen wieder den Catch mit dem so high“): Der vierte Verdächtige ist jetzt DU,
der SO-HIGH-Typ (rote Augen, Headset, Energydose), mit dem Refrain „Du bist so fucking high.“ zweimal (nach deiner
Aussage und als letzter Satz). Haken: „Und einer davon bist du.“ Täter bleibt Bernd (faires Rätsel), der Witz geht
auf dich: Du hast nicht geschlafen, sondern drei Tage durchgezockt, und am Ende hast du dem Dackel das letzte
Plätzchen abgenommen („Das hat der Dackel.“ – „Hatte.“). „high“ kommt nur vom Schlafmangel und den Energydrinks.
"""

TITLE = "WER WAR'S?"
FOLGE = ""

# Stimmen: Erzähler = Klon erzaehler_11 (wie SO HIGH). Figuren: Klon einer vorhandenen Stimme oder Entwurf (VoiceDesign),
# Auswahl per Whisper (stimmen.py).
VOICES = {"erzaehler": "erzaehler", "oma": "oma", "bernd": "bernd", "gabi": "gabi", "lena": "lena"}
REFRAIN = "Du bist so fucking high."

# Ein Abschnitt = ein TTS-Aufruf. gelb: Wörter, die im Untertitel gelb erscheinen;
# schilder: (ab Wort-Nr., Text, Art) kleine Schilder/Geräuschwörter.
ALLE = [
    dict(id="o01", who="oma", sub="Meine Plätzchen!", gelb=["Plätzchen"]),
    dict(id="p01", who="erzaehler", sub="Alle weg. Einer von diesen vier hat sie gegessen. Und einer davon bist du.",
         gelb=["weg", "vier", "gegessen", "du"]),
    dict(id="p02", who="erzaehler", sub="Pass genau auf. Die Lösung ist im Bild versteckt.",
         gelb=["genau", "Lösung", "versteckt"]),
    dict(id="p03", who="erzaehler", sub="Draußen schneit es seit Stunden.", gelb=["schneit", "Stunden"]),
    dict(id="p05", who="erzaehler", sub="Verdächtiger Nummer eins: Bernd, Omas Schwiegersohn.",
         gelb=["eins", "Bernd"]),
    dict(id="b01", who="bernd", sub="Ich war die ganze Zeit draußen. Lichterkette aufhängen.",
         gelb=["draußen", "Lichterkette"]),
    dict(id="p06", who="erzaehler", sub="Nummer zwei: Gabi, ihre Tochter.", gelb=["zwei", "Gabi"]),
    dict(id="g01", who="gabi", sub="Ich hab in der Küche telefoniert. Mit Tante Inge.", gelb=["Küche", "telefoniert"]),
    dict(id="p07", who="erzaehler", sub="Nummer drei: Lena, acht Jahre. Schokolade im Gesicht.",
         gelb=["drei", "Lena", "Schokolade"]),
    dict(id="l01", who="lena", sub="Ich hab nur gemalt!", gelb=["gemalt"]),
    dict(id="p08", who="erzaehler", sub="Und Nummer vier: du.", gelb=["vier", "du"]),
    dict(id="p08b", who="erzaehler", sub="Du sagst: Ich hab geschlafen. Ganz tief.", gelb=["geschlafen", "tief"]),
    dict(id="p08c", who="erzaehler", sub="Drei Tage durchgezockt. Null Schlaf. Du bist so fucking high.",
         gelb=["durchgezockt", "Null", "Schlaf", "fucking", "high"], refrain=5),
    dict(id="p09", who="erzaehler", sub="Na? Wer war's? Schreib's in die Kommentare. Drei. Zwei. Eins.",
         gelb=["Wer", "Kommentare", "Drei", "Zwei", "Eins"]),
    dict(id="p10", who="erzaehler", sub="Es war Bernd.", gelb=["Bernd"]),
    dict(id="p11", who="erzaehler", sub="Die ganze Zeit im Schnee? Auf seiner Mütze liegt keine einzige Flocke.",
         gelb=["Schnee", "keine", "Flocke"]),
    dict(id="p12", who="erzaehler", sub="Und die Lichterkette liegt noch im Karton.", gelb=["Lichterkette", "Karton"]),
    dict(id="b02", who="bernd", sub="Die waren halt so lecker.", gelb=["lecker"]),
    dict(id="p13", who="erzaehler", sub="Und Lena? Die Schokolade ist vom Nikolaus. Das Papier hat sie noch in der Hand.",
         gelb=["Nikolaus", "Papier", "Hand"]),
    dict(id="p13b", who="erzaehler", sub="Und Gabi? Telefoniert immer noch mit Tante Inge.",
         gelb=["Gabi", "immer", "noch", "Inge"]),
    dict(id="p15", who="erzaehler", sub="Und das allerletzte Plätzchen? Das hat der Dackel.",
         gelb=["allerletzte", "Plätzchen", "Dackel"]),
    dict(id="p16", who="erzaehler", sub="Hatte. Du bist so fucking high.", gelb=["Hatte", "fucking", "high"], refrain=1,
         schilder=[(0, "GRRR", "geraeusch")]),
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
    print(len(LINES), "Abschnitte,", n, "Wörter (SO HIGH Folge 7: 14 Abschnitte, 177 Wörter, 61,9 s)")
