"""SO HIGH · Staffel 2, Folge 3: „Das Casting“ (eigene Geschichte). Tag = Datum: erscheint am 17. Dezember 2026.

Rezept wie Folge 1 („Der Tierarzt“) und Folge 2 („Der Follower“):
- Jede Folge steht für sich: Man versteht alles ohne Vorwissen.
- Der Witz geht auf dich: Du gehst zu einem Casting für die Hauptrolle. Es ist ein Zombiefilm. Alle anderen brauchen
  zwei Stunden Maske, du nicht. Jede Probe (Gang, Hunger, Geräusch) spielst du perfekt, weil du seit siebzehn Tagen
  nicht geschlafen hast, und du hältst jedes Lob für Talent („Natürliche Schönheit. Sagt Mama auch immer.“).
- Man darf es ahnen (Filmplakat „DIE UNTOTEN“, das Kleingedruckte auf deinem Zettel, die Leute im Warteraum); die
  Pointe sagt der Regisseur: „Junge… du bist unser bester Zombie.“ Danach der Schlusswitz („Du bist doch gar nicht
  geschminkt.“) und die Wendung: Drehbeginn morgen um fünf, kein Problem, du bist eh noch wach.
- Aufruf zum Folgen in der Geschichte: Der Regisseur schaut zum Schluss in die Kamera: „Und ihr? Folgt ihm. Jeder
  Zombie braucht eine Horde.“ Dazu im Bild ein FOLGEN-Pfeil zum Profilbild.
- Refrain viermal (Anfang, Mama, siebzehn Tage, eh noch wach) mit Zoom und gelbem HIGH.

Keine Drogen, kein Alkohol: „high“ kommt nur vom Schlafmangel und den Energydrinks. Die Zombies sind geschminkte
Komparsen (graugrüne Haut, Augenringe, zerrissene Hemden), kein Blut.
"""

TITLE = "SO HIGH"
FOLGE = "STAFFEL 2 · FOLGE 3"
REFRAIN = "Du bist so fucking high."

# Erzähler: Klon der Stimme aus Staffel 1 (erzaehler_11). Maskenbildnerin: Klon refs/radio.wav (ruhige Frauenstimme).
# Regisseur: Klon refs/papa.wav (warme, dringliche Männerstimme).
VOICES = {"erzaehler": "erzaehler", "maske": "maske", "regie": "regie"}

# Ein Abschnitt = ein TTS-Aufruf. gelb: Wörter, die im Untertitel gelb erscheinen;
# schilder: (ab Wort-Nr., Text, Art) kleine Schilder/Geräuschwörter.
ALLE = [
    dict(id="p01", who="erzaehler",
         sub="Du bist so fucking high. Tag siebzehn ohne Schlaf. Heute hast du ein Casting. Für die Hauptrolle. "
             "Keine Erfahrung nötig.",
         gelb=["fucking", "high", "siebzehn", "Casting", "Hauptrolle", "Erfahrung"], refrain=0,
         schilder=[(5, "408 STUNDEN", "uhr")]),
    dict(id="p02", who="erzaehler",
         sub="Im Warteraum sitzen nur Leute wie du. Graue Haut. Rote Augen. Alle humpeln. Endlich deine Leute.",
         gelb=["Leute", "Graue", "Rote", "humpeln", "deine"]),
    dict(id="p03", who="erzaehler", sub="Die Maskenbildnerin braucht für jeden zwei Stunden. Dann bist du dran.",
         gelb=["Maskenbildnerin", "zwei", "Stunden", "dran"], schilder=[(5, "2 STUNDEN", "uhr")]),
    dict(id="m01", who="maske", sub="Bei dir brauche ich nix.", gelb=["nix"]),
    dict(id="p04", who="erzaehler", sub="Natürliche Schönheit. Sagt Mama auch immer. Du bist so fucking high.",
         gelb=["Natürliche", "Schönheit", "Mama", "fucking", "high"], refrain=6),
    dict(id="p05", who="erzaehler", sub="Der Regisseur trägt Sonnenbrille. Drinnen. Im Dezember. Wichtiger Mann.",
         gelb=["Regisseur", "Sonnenbrille", "Drinnen", "Dezember", "Wichtiger"]),
    dict(id="r01", who="regie", sub="Zeig mir mal deinen Gang.", gelb=["Gang"]),
    dict(id="p06", who="erzaehler", sub="Du gehst ganz normal. Er fängt an zu weinen.", gelb=["normal", "weinen"]),
    dict(id="r02", who="regie", sub="Das kann man nicht lernen.", gelb=["lernen"]),
    dict(id="r03", who="regie", sub="Und jetzt: Du hast Hunger.", gelb=["Hunger"]),
    dict(id="p07", who="erzaehler",
         sub="Seit gestern nur Energydrinks. Du starrst auf sein Brötchen. Er versteckt sich hinter der Kamera.",
         gelb=["Energydrinks", "Brötchen", "versteckt", "Kamera"]),
    dict(id="r04", who="regie", sub="Und jetzt ein Geräusch!", gelb=["Geräusch"]),
    dict(id="p08", who="erzaehler", sub="Du gähnst. Zwei Zombies rennen raus.",
         gelb=["gähnst", "Zwei", "Zombies", "raus"], schilder=[(1, "GÄÄÄHN", "geraeusch")]),
    dict(id="r05", who="regie", sub="Wie lange hast du dafür geübt?", gelb=["geübt"]),
    dict(id="p09", who="erzaehler", sub="Siebzehn Tage. Ohne Pause. Du bist so fucking high.",
         gelb=["Siebzehn", "Pause", "fucking", "high"], refrain=4),
    dict(id="r06", who="regie", sub="Junge… du bist unser bester Zombie.", gelb=["bester", "Zombie"]),
    dict(id="p10", who="erzaehler", sub="Zombie? Du bist doch gar nicht geschminkt.",
         gelb=["Zombie", "gar", "nicht", "geschminkt"]),
    dict(id="p11", who="erzaehler",
         sub="Drehbeginn morgen früh um fünf. Kein Problem. Du bist eh noch wach. Du bist so fucking high.",
         gelb=["Drehbeginn", "fünf", "Problem", "wach", "fucking", "high"], refrain=12,
         schilder=[(4, "5:00 UHR", "uhr")]),
    dict(id="r07", who="regie", sub="Und ihr? Folgt ihm. Jeder Zombie braucht eine Horde.",
         gelb=["Folgt", "Horde"]),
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
    print(len(LINES), "Abschnitte,", n, "Wörter (Folge 2: 23 Abschnitte, 185 Wörter, 65,6 s)")
