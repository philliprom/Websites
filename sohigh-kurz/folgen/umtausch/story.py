"""SO HIGH kurz · „Oma umgetauscht“ (eigene Geschichte). Erscheint am 2. Januar 2027 mittags (Samstag nach den Feiertagen: Umtauschtag).

Ein Gedanke, ein Ort, unter 30 Sekunden: Du wolltest den Kratzpullover von Weihnachten zurückgeben, aber Oma steckt noch drin. Die
Verkäuferin nimmt sie völlig ungerührt zurück. Oma landet reduziert im Regal, du kaufst sie billiger zurück und machst Gewinn.
Anfang und Ende passen aneinander (die Wiederholung läuft ohne Loch weiter).

Keine Drogen: „high“ kommt nur vom Schlafmangel. Keine echten Marken oder Läden. Oma nimmt es mit Humor und hat das letzte Wort.
"""
TITLE = "SO HIGH"
FOLGE = "OMA UMGETAUSCHT"

# Von Hand gewählt: p04 „Zack“ klar zu verstehen und „Hast du.“ als Antwort gesprochen (fällt ab), p06 Tonlage der Nachbarzeilen
FEST = {"p04": "p04_erzaehler_11_6", "p06": "p06_erzaehler_11_4"}
FIGUREN = {"verkaeuferin": "radio", "oma": "oma"}          # wer -> Stimmprobe in refs/

LINES = [
    dict(id="p01", who="erzaehler", sub="Du bist so fucking high, du hast gerade deine Oma umgetauscht.",
         gelb=["fucking", "high", "Oma", "umgetauscht"], refrain=0),
    dict(id="p02", who="erzaehler",
         sub="Tag dreiunddreißig ohne Schlaf. Du wolltest nur den Pullover zurückgeben. Den kratzigen, mit dem Rentier.",
         gelb=["dreiunddreißig", "Schlaf", "Pullover", "kratzigen", "Rentier"], schilder=[(1, "792 STUNDEN", "uhr")]),
    dict(id="v01", who="verkaeuferin", sub="Was stimmt denn damit nicht?", gelb=["nicht"], sprechblase=True),
    dict(id="p03", who="erzaehler", sub="Kratzt. Viel zu groß. Und redet die ganze Zeit.",
         gelb=["Kratzt", "groß", "redet"]),
    dict(id="o01", who="oma", sub="Ich kratze überhaupt nicht!", gelb=["kratze"], sprechblase=True),
    dict(id="v02", who="verkaeuferin", sub="Haben Sie den Kassenzettel?", gelb=["Kassenzettel"], sprechblase=True),
    dict(id="p04", who="erzaehler", sub="Hast du. Zack, vierzig Euro Gutschein.", gelb=["Zack", "vierzig", "Gutschein"]),
    dict(id="p05", who="erzaehler", sub="Du drehst dich um, da steht Oma im Regal. Dreißig Prozent reduziert.",
         gelb=["Oma", "Regal", "Dreißig", "Prozent", "reduziert"]),
    dict(id="p06", who="erzaehler", sub="Achtundzwanzig Euro? Du kaufst sie sofort zurück. Zwölf Euro Gewinn.",
         gelb=["Achtundzwanzig", "sofort", "Zwölf", "Gewinn"], schilder=[(8, "+12 €", "plus")]),
    dict(id="o02", who="oma", sub="Und Montag bringen wir Opa!", gelb=["Montag", "Opa"], sprechblase=True),
]
from story_regeln import fertig  # noqa: E402
fertig(LINES)
