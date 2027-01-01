"""SO HIGH kurz · „Einem Fremden das Leben gerettet“ (eigene Geschichte). Erscheint am 2. Januar 2027 abends.

Ein Gedanke, zwei Orte, unter 30 Sekunden: Der „Fremde“ im Garten ist ein Schneemann. Du trägst ihn ins Warme, er „weint vor Glück“,
dann ist er weg, der Teppich ist nass und seine Nase schmeckt nach Möhre. Der Zuschauer weiß vom ersten Bild an, was los ist, du nicht.
Dann steht das Nachbarskind in der Tür.

Keine Drogen: „high“ kommt nur vom Schlafmangel. Der Schneemann ist ein ganz normaler Schneemann mit Zylinder, keine bekannte Filmfigur.
"""
TITLE = "SO HIGH"
FOLGE = "LEBEN GERETTET"

# Von Hand gewählt: Erzählstimme überall zwischen 167 und 184 Hz (eine Stimmfarbe), „dreiunddreißig ohne Schlaf“ ohne Hänger
FEST = {"p01": "p01_erzaehler_11_3", "p02": "p02_erzaehler_11_3", "p03": "p03_erzaehler_11_1", "p04": "p04_erzaehler_11_3",
        "p05": "p05_erzaehler_11_2", "p06": "p06_erzaehler_11_4", "p07": "p07_erzaehler_11_2", "p08": "p08_erzaehler_11_1",
        "k01": "k01_lina_2"}
FIGUREN = {"kind": "lina"}

LINES = [
    dict(id="p01", who="erzaehler", sub="Du bist so fucking high, du hast gerade einem Fremden das Leben gerettet.",
         gelb=["fucking", "high", "Fremden", "Leben", "gerettet"], refrain=0),
    dict(id="p02", who="erzaehler",
         sub="Tag dreiunddreißig ohne Schlaf. Da steht einer im Garten. Minus acht Grad, ganz blass, sagt kein Wort.",
         gelb=["dreiunddreißig", "Schlaf", "Garten", "acht", "blass", "Wort"],
         schilder=[(1, "792 STUNDEN", "uhr"), (10, "−8 °C", "thermo")]),
    dict(id="p03", who="erzaehler", sub="Du trägst ihn rein, direkt an die Heizung. Decke drum, heißer Tee.",
         gelb=["rein", "Heizung", "Decke", "Tee"]),
    dict(id="p04", who="erzaehler", sub="Und dann weint er. Vor Glück.", gelb=["weint", "Glück"]),
    dict(id="p05", who="erzaehler", sub="Du holst ihm noch einen Keks. Kommst zurück, und er ist weg.",
         gelb=["Keks", "weg"]),
    dict(id="p06", who="erzaehler", sub="Kein Danke, nix. Und auf den Teppich gepinkelt hat er auch.",
         gelb=["Danke", "nix", "Teppich", "gepinkelt"]),
    dict(id="p07", who="erzaehler", sub="Nur seine Nase hat er vergessen. Schmeckt nach Möhre.",
         gelb=["Nase", "vergessen", "Möhre"]),
    dict(id="k01", who="kind", sub="Hast du unseren Schneemann gesehen?", gelb=["Schneemann"], sprechblase=True),
    dict(id="p08", who="erzaehler", sub="Du kaust langsamer.", gelb=["langsamer"]),
]
from story_regeln import fertig  # noqa: E402
fertig(LINES)
