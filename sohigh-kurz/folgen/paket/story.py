"""SO HIGH kurz · „Selbst verschickt“ (eigene Geschichte). Erscheint am 5. Januar 2027 mittags.

Der Zug zu Oma kostet 140 Euro, ein Paket 6,99. Also verschickst du dich selbst. Oma ist nicht da, der Nachbar nimmt dich an. Und rückt dich
nicht mehr raus: Sein Flur ist voll mit den Paketen vom ganzen Haus.

Keine Drogen: „high“ kommt nur vom Schlafmangel. Keine echten Marken, Läden oder Personen.
"""
TITLE = "SO HIGH"
FOLGE = "SELBST VERSCHICKT"

FEST = {"p05": "p05_erzaehler_11_1"}                      # „nimmt dich“ deutlicher gesprochen als in Aufnahme 4
ENDE = 0.95                                                # nach „Nö.“ kommt die Paketlawine
TEMPO = {"p02": 1.08, "p04": 1.04, "p05": 1.05}                      # Zahlen und Aufzählung flotter, Tonhöhe bleibt
FIGUREN = {"oma": "oma", "nachbar": "kassierer_f3"}

LINES = [
    dict(id="p01", who="erzaehler", sub="Du bist so fucking high, du hast dich gerade selbst verschickt.",
         gelb=["fucking", "high", "selbst", "verschickt"], refrain=0),
    dict(id="p02", who="erzaehler", sub="Tag sechsunddreißig ohne Schlaf. Mit dem Zug zu Oma: hundertvierzig Euro. Als Paket: sechs Euro neunundneunzig.",
         gelb=["sechsunddreißig", "Schlaf", "Oma", "hundertvierzig", "Paket", "sechs", "neunundneunzig"], schilder=[(1, "864 STUNDEN", "uhr")]),
    dict(id="p03", who="erzaehler", sub="Also Deckel zu, Aufkleber drauf.",
         gelb=["Deckel", "Aufkleber"]),
    dict(id="p04", who="erzaehler", sub="Förderband, Rutsche, Freiflug. Auf dir steht zerbrechlich, also werfen sie dich ganz vorsichtig.",
         gelb=["Förderband", "Rutsche", "Freiflug", "zerbrechlich", "vorsichtig"]),
    dict(id="p05", who="erzaehler", sub="Dann klingelt es. Aber Oma ist nicht da. Also nimmt dich der Nachbar an.",
         gelb=["klingelt", "Oma", "nicht", "Nachbar"]),
    dict(id="o01", who="oma", sub="Haben Sie ein Paket für mich?",
         gelb=["Paket"], sprechblase=True),
    dict(id="n01", who="nachbar", sub="Nö.",
         gelb=["Nö"], sprechblase=True),
]
from story_regeln import fertig  # noqa: E402
fertig(LINES)
