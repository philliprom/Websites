"""SO HIGH kurz · „Papa aus dem Fenster geworfen“ (eigene Geschichte). Erscheint am 6. Januar 2027 abends (der Baum muss raus).

Der Weihnachtsbaum fliegt aus dem dritten Stock, nur hat Papa ihn noch festgehalten. Er landet weich auf zwanzig anderen Bäumen, dann kommt die
Müllabfuhr. „Wo ist denn Papa?“ „Der bringt den Müll raus.“ Zeichentrick-Slapstick, Papa passiert nichts.

Keine Drogen: „high“ kommt nur vom Schlafmangel. Keine echten Marken, Läden oder Personen.
"""
TITLE = "SO HIGH"
FOLGE = "BAUM RAUS"

FEST = {}
ENDE = 0.60
TEMPO = {"p02": 1.08}                                       # Zahl und Aufzählung flotter, Tonhöhe bleibt
FIGUREN = {"mama": "mama_f4"}

LINES = [
    dict(id="p01", who="erzaehler", sub="Du bist so fucking high, du hast gerade deinen Papa aus dem Fenster geworfen.",
         gelb=["fucking", "high", "Papa", "Fenster", "geworfen"], refrain=0),
    dict(id="p02", who="erzaehler", sub="Tag siebenunddreißig ohne Schlaf. Der Weihnachtsbaum muss raus. Dritter Stock, Fenster auf, und zack.",
         gelb=["siebenunddreißig", "Schlaf", "Weihnachtsbaum", "Dritter", "Stock", "zack"], schilder=[(1, "888 STUNDEN", "uhr")]),
    dict(id="p03", who="erzaehler", sub="Der Baum fliegt super. Nur hat Papa ihn noch festgehalten.",
         gelb=["fliegt", "super", "Papa", "festgehalten"]),
    dict(id="p04", who="erzaehler", sub="Ihm geht es gut. Er ist weich gelandet, auf zwanzig anderen Bäumen.",
         gelb=["gut", "weich", "zwanzig", "Bäumen"]),
    dict(id="p05", who="erzaehler", sub="Dann kommt die Müllabfuhr und nimmt alles mit. Auch den mit dem Schnurrbart.",
         gelb=["Müllabfuhr", "alles", "Schnurrbart"]),
    dict(id="m01", who="mama", sub="Wo ist denn Papa?",
         gelb=["Papa"], sprechblase=True),
    dict(id="p06", who="erzaehler", sub="Der bringt den Müll raus.",
         gelb=["Müll", "raus"]),
]
from story_regeln import fertig  # noqa: E402
fertig(LINES)
