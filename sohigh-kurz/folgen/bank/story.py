"""SO HIGH kurz · „Aus Versehen eine Bank überfallen“ (eigene Geschichte). Erscheint am 5. Januar 2027 abends.

Es ist kalt, also setzt du die ganz warme Strickmütze auf (mit Bommel, übers ganze Gesicht) und willst nur zehn Euro abheben. Alle legen sich hin, du legst dich dazu. Die Million ist dir zu
groß („auch kleiner?“), und draußen wartet schon dein Taxi. Mit Blaulicht. Keine Waffen, niemand wird bedroht.

Keine Drogen: „high“ kommt nur vom Schlafmangel. Keine echten Marken, Läden oder Personen.
"""
TITLE = "SO HIGH"
FOLGE = "BANK ÜBERFALLEN"

FEST = {}
TEMPO = {"p02": 1.07}
PAUSE_NACH = {"p06": [(6, 0.14)]}                          # kurzer Halt vor „Mit Blaulicht“
FIGUREN = {"bankfrau": "radio"}

LINES = [
    dict(id="p01", who="erzaehler", sub="Du bist so fucking high, du hast gerade eine Bank überfallen. Aus Versehen.",
         gelb=["fucking", "high", "Bank", "überfallen", "Versehen"], refrain=0),
    dict(id="p02", who="erzaehler", sub="Tag sechsunddreißig ohne Schlaf. Minus zwölf Grad, also nimmst du die warme Mütze. Die ganz warme.",
         gelb=["sechsunddreißig", "Schlaf", "zwölf", "Mütze", "ganz", "warme"], schilder=[(1, "864 STUNDEN", "uhr")]),
    dict(id="p03", who="erzaehler", sub="Du willst nur zehn Euro abheben, da legen sich alle auf den Boden.",
         gelb=["zehn", "Euro", "alle", "Boden"]),
    dict(id="p04", who="erzaehler", sub="Gute Idee, denkst du, und legst dich dazu.",
         gelb=["Idee", "dazu"]),
    dict(id="b01", who="bankfrau", sub="Hier, nehmen Sie alles!",
         gelb=["alles"], sprechblase=True),
    dict(id="p05", who="erzaehler", sub="Eine Million. In einem Sack. Du fragst, ob sie es auch kleiner hat.",
         gelb=["Million", "Sack", "kleiner"]),
    dict(id="p06", who="erzaehler", sub="Und draußen wartet sogar schon dein Taxi. Mit Blaulicht.",
         gelb=["Taxi", "Blaulicht"]),
]
from story_regeln import fertig  # noqa: E402
fertig(LINES)
