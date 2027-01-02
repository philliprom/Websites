"""SO HIGH kurz · „Mit dem Staubsauger Gassi“ (eigene Geschichte). Erscheint am 4. Januar 2027 abends.

Du führst den Saugroboter an der Leine aus und hältst ihn für den Dackel. Der echte Dackel sitzt zu Hause auf der Ladestation.

Keine Drogen: „high“ kommt nur vom Schlafmangel. Keine echten Marken, Läden oder Personen.
"""
TITLE = "SO HIGH"
FOLGE = "GASSI"

FEST = {}
TEMPO = {"p02": 1.07, "p03": 1.05}                      # diese zwei Zeilen etwas flotter, Tonhöhe bleibt
FIGUREN = {"frau": "radio", "mama": "mama_f4"}

LINES = [
    dict(id="p01", who="erzaehler", sub="Du bist so fucking high, du gehst gerade mit dem Staubsauger Gassi.",
         gelb=["fucking", "high", "Staubsauger", "Gassi"], refrain=0),
    dict(id="p02", who="erzaehler", sub="Tag fünfunddreißig ohne Schlaf. Dein Hund ist heute ganz flach. Und er brummt.",
         gelb=["fünfunddreißig", "Schlaf", "Hund", "flach", "brummt"], schilder=[(1, "840 STUNDEN", "uhr")]),
    dict(id="f01", who="frau", sub="Was ist das denn für eine Rasse?",
         gelb=["Rasse"], sprechblase=True),
    dict(id="p03", who="erzaehler", sub="Keine Ahnung, aber er frisst alles. Blätter, Böller, einen halben Handschuh.",
         gelb=["frisst", "alles", "Handschuh"]),
    dict(id="p04", who="erzaehler", sub="Er hat sogar ein Häufchen gemacht. Ganz grau. Du machst es weg, wie sich das gehört.",
         gelb=["Häufchen", "grau", "gehört"]),
    dict(id="p05", who="erzaehler", sub="Nur Bäume mag er nicht. Die rammt er.",
         gelb=["Bäume", "rammt"]),
    dict(id="m01", who="mama", sub="Wo ist denn der Hund?",
         gelb=["Hund"], sprechblase=True),
    dict(id="p06", who="erzaehler", sub="Der sitzt auf der Ladestation. Bei achtzig Prozent.",
         gelb=["Ladestation", "achtzig", "Prozent"]),
]
from story_regeln import fertig  # noqa: E402
fertig(LINES)
