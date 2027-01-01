"""SO HIGH kurz · „Chef gefeuert“ (eigene Geschichte). Erscheint am 4. Januar 2027 mittags (erster Arbeitstag im neuen Jahr).

Erster Arbeitstag: Du setzt dich auf den Chefsessel und feuerst den Chef. Alle feiern dich. Nur arbeitest du da gar nicht.

Keine Drogen: „high“ kommt nur vom Schlafmangel. Keine echten Marken, Läden oder Personen.
"""
TITLE = "SO HIGH"
FOLGE = "CHEF GEFEUERT"

FEST = {}
FIGUREN = {"chef": "kramer", "kollegin": "radio"}

LINES = [
    dict(id="p01", who="erzaehler", sub="Du bist so fucking high, du hast gerade deinen Chef gefeuert.",
         gelb=["fucking", "high", "Chef", "gefeuert"], refrain=0),
    dict(id="p02", who="erzaehler", sub="Tag fünfunddreißig ohne Schlaf, erster Arbeitstag. Du setzt dich auf den dicksten Stuhl, den du findest.",
         gelb=["fünfunddreißig", "Schlaf", "Arbeitstag", "dicksten", "Stuhl"], schilder=[(1, "840 STUNDEN", "uhr")]),
    dict(id="c01", who="chef", sub="Sie sind zu spät!",
         gelb=["spät"], sprechblase=True),
    dict(id="p03", who="erzaehler", sub="Und du sagst: Sie sind gefeuert.",
         gelb=["gefeuert"]),
    dict(id="p04", who="erzaehler", sub="Er nimmt seine Pflanze und geht. Und das ganze Büro fängt an zu klatschen.",
         gelb=["Pflanze", "geht", "klatschen"]),
    dict(id="p05", who="erzaehler", sub="Du gibst allen Urlaub, mehr Geld und jeden Tag Pizza. Sie tragen dich durch die ganze Firma.",
         gelb=["Urlaub", "Geld", "Pizza", "tragen", "Firma"]),
    dict(id="k01", who="kollegin", sub="Wer ist das eigentlich?",
         gelb=["Wer"], sprechblase=True),
    dict(id="p06", who="erzaehler", sub="Gute Frage. Du arbeitest hier gar nicht. Du wolltest nur aufs Klo.",
         gelb=["arbeitest", "nicht", "Klo"]),
]
from story_regeln import fertig  # noqa: E402
fertig(LINES)
