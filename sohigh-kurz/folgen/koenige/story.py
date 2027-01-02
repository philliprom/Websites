"""SO HIGH kurz · „Drei Könige ausgeraubt“ (eigene Geschichte). Erscheint am 6. Januar 2027 mittags (Heilige Drei Könige).

Sternsinger an der Tür. Du hältst die Spendendose für ein Geschenk. Als du zeigst, wie dein Konto aussieht, legen die Kinder noch etwas drauf.
Den Segen an der Tür hältst du für das WLAN-Passwort. Die Kinder sind einfach verkleidet (Kronen, Umhänge, Stern), keine Gesichtsbemalung.

Keine Drogen: „high“ kommt nur vom Schlafmangel. Keine echten Marken, Läden oder Personen.
"""
TITLE = "SO HIGH"
FOLGE = "DREI KÖNIGE"

FEST = {}
ENDE = 0.60                                                 # Jubel nach dem letzten Wort
TEMPO = {"p02": 1.07}                                       # Zahl und Aufzählung flotter, Tonhöhe bleibt
WORTZEIT = {"p02": {11: (4.20, 4.34), 12: (4.36, 4.76), 13: (4.84, 5.24), 14: (5.36, 5.51), 15: (5.53, 5.76)}}      # „Mit Krone, Stern und einer“ nach der Lautstärkekurve
FIGUREN = {"kind": "lina"}

LINES = [
    dict(id="p01", who="erzaehler", sub="Du bist so fucking high, du hast gerade drei Könige ausgeraubt.",
         gelb=["fucking", "high", "drei", "Könige", "ausgeraubt"], refrain=0),
    dict(id="p02", who="erzaehler", sub="Tag siebenunddreißig ohne Schlaf. Es klingelt, und da stehen drei Könige. Mit Krone, Stern und einer Kasse.",
         gelb=["siebenunddreißig", "Schlaf", "Könige", "Krone", "Stern", "Kasse"], schilder=[(1, "888 STUNDEN", "uhr")]),
    dict(id="p03", who="erzaehler", sub="Erst singen sie. Dann halten sie dir die Kasse hin. Voll nett. Du nimmst dir zwanzig Euro.",
         gelb=["singen", "Kasse", "nett", "zwanzig"]),
    dict(id="k01", who="kind", sub="Das ist für arme Kinder!",
         gelb=["arme", "Kinder"], sprechblase=True),
    dict(id="p04", who="erzaehler", sub="Also zeigst du ihnen deinen Kontostand.",
         gelb=["Kontostand"]),
    dict(id="p05", who="erzaehler", sub="Jetzt weinen alle drei und legen noch was drauf.",
         gelb=["weinen", "drauf"]),
    dict(id="p06", who="erzaehler", sub="Und an die Tür haben sie dir sogar das WLAN-Passwort geschrieben.",
         gelb=["Tür", "WLAN-Passwort"]),
]
from story_regeln import fertig  # noqa: E402
fertig(LINES)
