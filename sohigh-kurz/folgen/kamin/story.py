"""SO HIGH kurz · „Familie aus den Flammen gerettet“ (eigene Geschichte). Erscheint am 3. Januar 2027 abends (Sonntag, Kaminabend).

Das Feuer ist ein Kaminvideo im Fernseher, das sieht man vom ersten Bild an. Du rettest alle, Papa schläft dabei im Sessel einfach weiter. Die
Feuerwehr setzt das Wohnzimmer unter Wasser, nur das Feuer brennt weiter. Erst als der Fernseher ausgeht, wacht Papa auf: „Ich guck das noch!“

Keine Drogen: „high“ kommt nur vom Schlafmangel. Keine echten Marken, Läden oder Personen.
"""
TITLE = "SO HIGH"
FOLGE = "FAMILIE GERETTET"

FEST = {"p02": "p02_erzaehler_11_2"}                     # Aufnahme 4 klang bei „schläft“ unsauber
TEMPO = {"p02": 1.06}
FIGUREN = {"papa": "papa"}

LINES = [
    dict(id="p01", who="erzaehler", sub="Du bist so fucking high, du hast gerade deine Familie aus den Flammen gerettet.",
         gelb=["fucking", "high", "Familie", "Flammen", "gerettet"], refrain=0),
    dict(id="p02", who="erzaehler", sub="Tag vierunddreißig ohne Schlaf. Im Wohnzimmer brennt es, und Papa schläft direkt davor.",
         gelb=["vierunddreißig", "Schlaf", "brennt", "Papa"], schilder=[(1, "816 STUNDEN", "uhr")]),
    dict(id="p03", who="erzaehler", sub="Also Papa raus, mit Sessel. Oma raus, Dackel raus, alle in den Schnee.",
         gelb=["Papa", "Sessel", "Oma", "Dackel", "Schnee"]),
    dict(id="p04", who="erzaehler", sub="Dann kommt die Feuerwehr. Durchs Fenster, mit zwölf Mann und drei Schläuchen.",
         gelb=["Feuerwehr", "Fenster", "zwölf", "drei", "Schläuchen"]),
    dict(id="p05", who="erzaehler", sub="Alles steht unter Wasser. Nur das Feuer, das brennt einfach weiter.",
         gelb=["Wasser", "Feuer", "weiter"]),
    dict(id="p06", who="erzaehler", sub="Da nimmt der Chef die Fernbedienung und macht den Fernseher aus.",
         gelb=["Fernbedienung", "Fernseher", "aus"]),
    dict(id="v01", who="papa", sub="Hey! Ich guck das noch!",
         gelb=["guck", "noch"], sprechblase=True),
]
from story_regeln import fertig  # noqa: E402
fertig(LINES)
