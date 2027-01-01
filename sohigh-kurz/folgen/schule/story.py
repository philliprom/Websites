"""SO HIGH kurz · „In die Schule eingebrochen“ (eigene Geschichte). Erscheint am 3. Januar 2027 mittags (Sonntag in den Ferien).

Ein Irrtum, den man vor dir durchschaut: Die Schule ist zu, du brichst ein, um pünktlich zu sein. Die Alarmanlage hältst du für die Schulklingel.
Der Hausmeister im Schlafanzug sagt es dir in drei Schlägen: Sonntag, Ferien, Abschluss seit zwei Jahren. „Du bleibst sitzen.“

Keine Drogen: „high“ kommt nur vom Schlafmangel. Keine echten Marken, Läden oder Personen.
"""
TITLE = "SO HIGH"
FOLGE = "EINGEBROCHEN"

FEST = {}
FIGUREN = {"hausmeister": "muellmann_f2"}

LINES = [
    dict(id="p01", who="erzaehler", sub="Du bist so fucking high, du bist gerade in deine Schule eingebrochen.",
         gelb=["fucking", "high", "Schule", "eingebrochen"], refrain=0),
    dict(id="p02", who="erzaehler", sub="Tag vierunddreißig ohne Schlaf. Acht Uhr, erste Stunde Mathe, und die Tür ist zu. Also nimmst du das Fenster.",
         gelb=["vierunddreißig", "Schlaf", "Mathe", "zu", "Fenster"], schilder=[(1, "816 STUNDEN", "uhr")]),
    dict(id="p03", who="erzaehler", sub="Es klingelt sogar schon.",
         gelb=["klingelt"]),
    dict(id="p04", who="erzaehler", sub="Aber keiner da. Kein Lehrer, keine Klasse. Alle schwänzen, nur du bist pünktlich. Zum ersten Mal.",
         gelb=["keiner", "schwänzen", "pünktlich", "ersten", "Mal"]),
    dict(id="p05", who="erzaehler", sub="Du schreibst dir selbst eine Eins. Mit Sternchen.",
         gelb=["Eins", "Sternchen"]),
    dict(id="h01", who="hausmeister", sub="Junge, es ist Sonntag.",
         gelb=["Sonntag"], sprechblase=True),
    dict(id="h02", who="hausmeister", sub="Und es sind Ferien.",
         gelb=["Ferien"], sprechblase=True),
    dict(id="h03", who="hausmeister", sub="Und deinen Abschluss hast du seit zwei Jahren.",
         gelb=["Abschluss", "zwei", "Jahren"], sprechblase=True),
    dict(id="p06", who="erzaehler", sub="Egal. Du bleibst sitzen.",
         gelb=["sitzen"]),
]
from story_regeln import fertig  # noqa: E402
fertig(LINES)
