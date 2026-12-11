"""SO HIGH · Folge 7: „Die Schlange“ (eigene Geschichte). Tag = Datum: Folge 7 ist Tag 12 (12. Dezember).

Rezept aus der Auswertung von Folge 3–6:
- Die ersten 20 Sekunden versteht man ohne Vorwissen; Rückgriffe auf frühere Folgen nur am Ende als Bonus.
- Der Witz geht auf dich: Du blamierst dich in der Öffentlichkeit, alle reagieren, du deutest alles falsch.
- Alltag: lange Schlange im Advent, „wo eine Schlange ist, gibt's was Gutes“.
- Man darf es früh ahnen, SEHEN tut man es erst am Schluss (Weihnachtsmann erst ab p09 im Bild), danach eine
  zweite Pointe (Lieferzeit).
- Erstes Bild ist das stärkste Bild: er ragt mit roten Augen und Geweih aus einer Schlange voller Kinder.

Geschichte: Tag zwölf ohne Schlaf. Du stehst in der längsten Schlange der Stadt. Wofür, weißt du nicht, aber so lang
ist eine Schlange nur, wenn es die neue Konsole gibt. Vor dir nur Kinder: die Konkurrenz wird jedes Jahr jünger. Alle
haben Wunschzettel: Vorbestellungen. Du schreibst auch einen: Konsole, zwei Controller, Schlaf. Die Mütter ziehen
ihre Kinder zu sich, du zwinkerst. Eine Oma flüstert: „Der ist doch viel zu alt dafür.“ Du: „Für Konsolen ist man nie
zu alt.“ Vorne: „Ho! Ho! Ho!“ – der Verkäufer hat gute Laune, jedes Kind kommt mit einem Lolli zurück (gratis). Dann
bist du dran: roter Mantel, weißer Bart, er klopft auf sein Knie. Komische Kasse. Du setzt dich drauf, wie alle.
Weihnachtsmann (der Kassierer, Bonus für alle, die ihn kennen): „Junge… was wünschst du dir denn?“ Eine Konsole. Er
bringt sie dir an Heiligabend. Zwölf Tage Lieferzeit. Frechheit. Du bist so fucking high.
Faire Hinweise: lauter Kinder, „Lieber Weihnachtsmann“ auf den Zetteln, die Oma, „Ho! Ho! Ho!“, die Lollis.
Keine Drogen, kein Alkohol: „high“ kommt nur vom Schlafmangel und den Energydrinks.
"""

TITLE = "SO HIGH"
FOLGE = "FOLGE 7"
REFRAIN = "Du bist so fucking high."

# Erzähler: Klon der Stimme aus Folge 1–6 (erzaehler_11). Kassierer (als Weihnachtsmann): Klon seines Satzes aus Folge 3.
VOICES = {"erzaehler": "erzaehler", "kassierer": "kassierer"}

# Ein Abschnitt = ein TTS-Aufruf. gelb: Wörter, die im Untertitel gelb erscheinen;
# schilder: (ab Wort-Nr., Text, Art) kleine Schilder/Geräuschwörter.
ALLE = [
    dict(id="p01", who="erzaehler",
         sub="Du bist so fucking high. Tag zwölf ohne Schlaf. Und du stehst in der längsten Schlange der Stadt.",
         gelb=["fucking", "high", "zwölf", "längsten", "Schlange"], refrain=0,
         schilder=[(5, "288 STUNDEN", "uhr")]),
    dict(id="p02", who="erzaehler",
         sub="Wofür? Keine Ahnung. Aber so lang ist eine Schlange nur, wenn es die neue Konsole gibt.",
         gelb=["Wofür", "Ahnung", "neue", "Konsole"], schilder=[(13, "NEUE KONSOLE", "haken")]),
    dict(id="p03", who="erzaehler", sub="Vor dir: nur Kinder. Die Konkurrenz wird jedes Jahr jünger.",
         gelb=["Kinder", "Konkurrenz", "jünger"]),
    dict(id="p04", who="erzaehler",
         sub="Alle haben einen Zettel mit ihren Wünschen. Vorbestellungen. Die sind so fucking vorbereitet.",
         gelb=["Zettel", "Wünschen", "Vorbestellungen", "fucking", "vorbereitet"]),
    dict(id="p05", who="erzaehler", sub="Du schreibst auch einen. Konsole. Zwei Controller. Und Schlaf.",
         gelb=["Konsole", "Zwei", "Controller", "Schlaf"]),
    dict(id="p06", who="erzaehler",
         sub="Die Mütter gucken dich an. Du zwinkerst. Sie ziehen ihre Kinder ganz nah zu sich.",
         gelb=["Mütter", "zwinkerst", "Kinder", "nah"]),
    dict(id="p07", who="erzaehler",
         sub="Eine Oma flüstert: Der ist doch viel zu alt dafür. Du flüsterst zurück: Für Konsolen ist man nie zu alt.",
         gelb=["Oma", "alt", "Konsolen", "nie"]),
    dict(id="k01", who="kassierer", sub="Ho! Ho! Ho!", gelb=["Ho"], ruf=True),
    dict(id="p08", who="erzaehler",
         sub="Der Verkäufer hat richtig gute Laune. Jedes Kind kommt mit einem Lolli zurück. Gratis. "
             "Du bist so fucking high.",
         gelb=["Verkäufer", "gute", "Laune", "Lolli", "Gratis", "fucking", "high"], refrain=14,
         schilder=[(13, "GRATIS", "klein")]),
    dict(id="p09", who="erzaehler",
         sub="Dann bist du dran. Der Verkäufer: roter Mantel. Weißer Bart. Er klopft auf sein Knie.",
         gelb=["dran", "roter", "Mantel", "Weißer", "Bart", "Knie"],
         schilder=[(11, "KLOPF KLOPF", "geraeusch")]),
    dict(id="p10", who="erzaehler", sub="Komische Kasse. Egal. Du setzt dich drauf. Wie alle.",
         gelb=["Komische", "Kasse", "setzt", "drauf", "alle"]),
    dict(id="k02", who="kassierer", sub="Junge… was wünschst du dir denn?", gelb=["Junge", "wünschst"],
         sprechblase=True),
    dict(id="p11", who="erzaehler", sub="Du sagst: eine Konsole. Er sagt, die bringt er dir an Heiligabend.",
         gelb=["Konsole", "Heiligabend"]),
    dict(id="p12", who="erzaehler", sub="Zwölf Tage Lieferzeit. Frechheit. Du bist so fucking high.",
         gelb=["Zwölf", "Tage", "Lieferzeit", "Frechheit", "fucking", "high"], refrain=4,
         schilder=[(0, "LIEFERZEIT: 12 TAGE", "rot")]),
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
    print(len(LINES), "Abschnitte,", n, "Wörter (Folge 5: 17 Abschnitte, 206 Wörter, 70,6 s)")
