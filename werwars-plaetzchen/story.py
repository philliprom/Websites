"""WER WAR'S? „Wer hat Omas Plätzchen gegessen?“ – ein Krimi zum Mitraten in 60 Sekunden (eigene Geschichte).

Neues Format im SO-HIGH-Stil (3D-Toon, derselbe Erzähler spricht dich an, Wort-für-Wort-Untertitel, ohne Musik),
aber KEINE Serie: Das Video versteht man ohne Vorwissen, keine Folgennummer, keine Tag-Zählung, keine Rückgriffe.

Aufbau:
- Sekunde 0: Oma mit der leeren Dose: „Meine Plätzchen!“ Dann die Gegenüberstellung: vier Verdächtige vor der
  Messlatte. „Einer von diesen vier hat sie gegessen. Die Lösung ist im Bild versteckt.“ (Rätsel ab Sekunde 1)
- Faire Fakten: Draußen schneit es seit Stunden (Fenster), vor zehn Minuten war die Dose noch voll.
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
Keine Drogen, kein Alkohol (das Wort „high“ kommt nicht vor).
"""

TITLE = "WER WAR'S?"
FOLGE = ""

# Stimmen: Erzähler = Klon erzaehler_11 (wie SO HIGH). Figuren: Klon einer vorhandenen Stimme oder Entwurf (VoiceDesign),
# Auswahl per Whisper (stimmen.py).
VOICES = {"erzaehler": "erzaehler", "oma": "oma", "bernd": "bernd", "gabi": "gabi", "lena": "lena", "nachbar": "nachbar"}

# Ein Abschnitt = ein TTS-Aufruf. gelb: Wörter, die im Untertitel gelb erscheinen;
# schilder: (ab Wort-Nr., Text, Art) kleine Schilder/Geräuschwörter.
ALLE = [
    dict(id="o01", who="oma", sub="Meine Plätzchen!", gelb=["Plätzchen"]),
    dict(id="p01", who="erzaehler", sub="Alle weg. Und einer von diesen vier hat sie gegessen.",
         gelb=["weg", "vier", "gegessen"]),
    dict(id="p02", who="erzaehler", sub="Pass genau auf. Die Lösung ist im Bild versteckt.",
         gelb=["genau", "Lösung", "versteckt"]),
    dict(id="p03", who="erzaehler", sub="Draußen schneit es seit Stunden.", gelb=["schneit", "Stunden"]),
    dict(id="p04", who="erzaehler", sub="Vor zehn Minuten war die Dose noch voll.", gelb=["zehn", "voll"],
         schilder=[(0, "10 MINUTEN VORHER", "zeit")]),
    dict(id="p05", who="erzaehler", sub="Verdächtiger Nummer eins: Bernd, Omas Schwiegersohn.",
         gelb=["eins", "Bernd"]),
    dict(id="b01", who="bernd", sub="Ich war die ganze Zeit draußen. Lichterkette aufhängen.",
         gelb=["draußen", "Lichterkette"]),
    dict(id="p06", who="erzaehler", sub="Nummer zwei: Gabi, ihre Tochter.", gelb=["zwei", "Gabi"]),
    dict(id="g01", who="gabi", sub="Ich hab in der Küche telefoniert. Mit Tante Inge.", gelb=["Küche", "telefoniert"]),
    dict(id="p07", who="erzaehler", sub="Nummer drei: Lena, acht Jahre. Schokolade im Gesicht.",
         gelb=["drei", "Lena", "Schokolade"]),
    dict(id="l01", who="lena", sub="Ich hab nur gemalt!", gelb=["gemalt"]),
    dict(id="p08", who="erzaehler", sub="Und Nummer vier: der Nachbar von oben.", gelb=["vier", "Nachbar"]),
    dict(id="n01", who="nachbar", sub="Ich hab geschlafen. Ganz tief.", gelb=["geschlafen", "tief"]),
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
    dict(id="p14", who="erzaehler", sub="Und der Nachbar? Hat auch gelogen. Der hat seit drei Tagen nicht geschlafen.",
         gelb=["gelogen", "drei", "Tagen", "geschlafen"]),
    dict(id="p15", who="erzaehler", sub="Und das allerletzte Plätzchen? Das hat der Dackel.",
         gelb=["allerletzte", "Plätzchen", "Dackel"]),
]

for _l in ALLE:
    _l.setdefault("kind", "zeile")
    _l.setdefault("say", _l["sub"].replace("…?", "?").replace("…!", "!").replace("… ", ", ").replace("…", ",")
                  .replace("„", "").replace("“", ""))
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
