"""SO HIGH · Folge 8: „Der dritte Advent“ (eigene Geschichte). Tag = Datum: Folge 8 ist Tag 13 (13. Dezember 2026,
dritter Advent).

Rezept aus der Auswertung von Folge 3–7:
- Die ersten 20 Sekunden versteht man ohne Vorwissen; Rückgriffe auf frühere Folgen nur als Bonus.
- Der Witz geht auf dich: Du blamierst dich, alle reagieren, du deutest jede Reaktion falsch (wie „Die Hose“).
- Alltag: Adventskaffee bei Oma am dritten Advent, genau an dem Sonntag, an dem die Folge erscheint.
- Man darf es ahnen (Hausnummer 31 auf dem Handy, 13 an der Tür, neue Gesichter, „Wer sind Sie denn?“), die
  Auflösung kommt erst mit Mamas Anruf, danach eine zweite Pointe (Tante Gabi hat die Polizei gerufen) und der
  Schlusswitz (noch ein Stück Kuchen für den Weg).
- Erstes Bild ist das stärkste Bild: er mit roten Augen und Geweih an einer fremden Kaffeetafel, alle starren ihn an.

Geschichte: Tag dreizehn ohne Schlaf, dritter Advent: Kaffee und Kuchen bei Oma. Mama hat geschrieben: 15 Uhr,
Hausnummer 31. Du bist pünktlich (zum ersten Mal), an der Tür steht 13. Eine Frau macht auf, „Tante Gabi“: Sie freut
sich so, sie kriegt kein Wort raus. Du drückst sie, sie wird steif: gerührt. Am Tisch die Kleinen: gewachsen, mit neuen
Gesichtern. „Onkel Bernd“ fragt: „Wer sind Sie denn?“ Jedes Jahr derselbe Witz. Auf den Familienfotos bist du nicht
mehr drauf: enterbt. Oma hat sich einen Dackel geholt, der knurrt. Tante Gabi telefoniert leise und guckt dich an,
bestimmt mit Mama. Dann ruft Mama dich an: „Schatz… wo bleibst du denn? Wir sitzen alle bei Oma.“ Du sitzt doch bei
Oma, sie bringt gerade den Kaffee. „Schatz… Oma sitzt neben mir.“ Oma wohnt in der 31, du bist in der 13, und Tante
Gabi hat nicht mit Mama telefoniert (Blaulicht). Du nimmst noch ein Stück, für den Weg. Du bist so fucking high.
Bonus für alle, die die Serie kennen: Die fremde Oma mit dem Dackel ist die Oma, die sich immer bekreuzigt.
Keine Drogen, kein Alkohol: „high“ kommt nur vom Schlafmangel und den Energydrinks.
"""

TITLE = "SO HIGH"
FOLGE = "FOLGE 8"
REFRAIN = "Du bist so fucking high."

# Erzähler: Klon der Stimme aus Folge 1–7 (erzaehler_11). Mama: Klon ihres Satzes aus Folge 4 (refs/mama_f4.wav).
VOICES = {"erzaehler": "erzaehler", "mama": "mama"}

# Ein Abschnitt = ein TTS-Aufruf. gelb: Wörter, die im Untertitel gelb erscheinen;
# schilder: (ab Wort-Nr., Text, Art) kleine Schilder/Geräuschwörter.
ALLE = [
    dict(id="p01", who="erzaehler",
         sub="Du bist so fucking high. Tag dreizehn ohne Schlaf. Dritter Advent: Kaffee und Kuchen bei Oma.",
         gelb=["fucking", "high", "dreizehn", "Dritter", "Advent", "Oma"], refrain=0,
         schilder=[(5, "312 STUNDEN", "uhr")]),
    dict(id="p02", who="erzaehler",
         sub="Mama hat geschrieben: 15 Uhr, Hausnummer 31. Du bist pünktlich. Zum ersten Mal.",
         say="Mama hat geschrieben: fünfzehn Uhr, Hausnummer einunddreißig. Du bist pünktlich. Zum ersten Mal.",
         gelb=["Mama", "31", "pünktlich", "ersten"]),
    dict(id="p03", who="erzaehler", sub="Eine Frau macht auf. Tante Gabi. Sie freut sich so, sie kriegt kein Wort raus.",
         gelb=["Tante", "Gabi", "freut", "Wort"]),
    dict(id="p04", who="erzaehler", sub="Du drückst sie ganz fest. Sie wird ganz steif. Gerührt.",
         gelb=["drückst", "fest", "steif", "Gerührt"]),
    dict(id="p05", who="erzaehler",
         sub="Am Tisch: die Kleinen. Echt gewachsen. Und irgendwie neue Gesichter.",
         gelb=["Kleinen", "gewachsen", "neue", "Gesichter"]),
    dict(id="p06", who="erzaehler",
         sub="Onkel Bernd fragt: Wer sind Sie denn? Jedes Jahr derselbe Witz. Du lachst. Er nicht.",
         gelb=["Onkel", "Bernd", "Wer", "Witz", "lachst", "nicht"]),
    dict(id="p07", who="erzaehler",
         sub="An der Wand: Familienfotos. Du bist auf keinem mehr drauf. Enterbt. Du bist so fucking high.",
         gelb=["Familienfotos", "keinem", "Enterbt", "fucking", "high"], refrain=11),
    dict(id="p08", who="erzaehler", sub="Oma hat sich einen Dackel geholt. Der knurrt dich an.",
         gelb=["Dackel", "knurrt"], schilder=[(7, "GRRR", "geraeusch")]),
    dict(id="p09", who="erzaehler",
         sub="Tante Gabi telefoniert ganz leise und guckt dich an. Bestimmt mit Mama. "
             "Dann klingelt dein Handy: Mama.",
         gelb=["telefoniert", "leise", "Mama", "Handy"], schilder=[(13, "MAMA", "handy")]),
    dict(id="k01", who="mama", sub="Schatz… wo bleibst du denn? Wir sitzen alle bei Oma.",
         gelb=["Schatz", "alle", "Oma"]),
    dict(id="p10", who="erzaehler", sub="Du sagst: Ich sitz doch bei Oma. Sie bringt gerade den Kaffee.",
         gelb=["doch", "Oma", "Kaffee"]),
    dict(id="k02", who="mama", sub="Schatz… Oma sitzt neben mir.", gelb=["neben", "mir"]),
    dict(id="p11", who="erzaehler",
         sub="Oma wohnt in der 31. Du bist in der 13. Und Tante Gabi hat nicht mit Mama telefoniert.",
         say="Oma wohnt in der Einunddreißig. Du bist in der Dreizehn. Und Tante Gabi hat nicht mit Mama telefoniert.",
         gelb=["31", "13", "nicht", "Mama"], schilder=[(10, "TATÜTATA", "geraeusch")]),
    dict(id="p12", who="erzaehler", sub="Du nimmst noch ein Stück. Für den Weg. Du bist so fucking high.",
         gelb=["Stück", "Weg", "fucking", "high"], refrain=8),
]

for _l in ALLE:
    _l.setdefault("kind", "zeile")
    _l.setdefault("say", _l["sub"].replace("…?", "?").replace("…!", "!").replace("… ", ", ").replace("…", ",")
                  .replace("„", "").replace("“", ""))
    _l["say"] = _l["say"].replace("high", "hai")   # englisches „high“ (Qwen liest sonst „hich“)
    _l.setdefault("gelb", [])
    _l.setdefault("schilder", [])
    _l.setdefault("farbe", {})

LINES = ALLE

if __name__ == "__main__":
    n = 0
    for l in LINES:
        n += len(l["say"].split())
        print(f'{l["id"]:4} {l["who"]:10} {l["say"]}')
    print(len(LINES), "Abschnitte,", n, "Wörter (Folge 7: 14 Abschnitte, 177 Wörter, 61,9 s)")
