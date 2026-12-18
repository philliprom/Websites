"""SO HIGH · Staffel 2, Folge 4: „Der Aufzug“ (eigene Geschichte). Tag = Datum: erscheint am 18. Dezember 2026.

Rezept wie Folge 1–3 („Der Tierarzt“, „Der Follower“, „Das Casting“):
- Jede Folge steht für sich: Man versteht alles ohne Vorwissen.
- Der Witz geht auf dich: Der Aufzug bleibt stecken, mit dir ein Mann im Anzug und eine Oma mit Plätzchen. Du hältst
  es für einen Escape Room und spielst ihn durch: die Prüfplakette ist der Code, der Notrufknopf der Hinweis-Knopf
  (kostet Punkte), kein Netz wie im Horrorspiel, ein Plätzchen gibt fünfzig Leben, die Luke in der Decke ist bestimmt
  ein Bezahl-Level.
- Man weiß es sofort (Aufzug, Zettel der Hausverwaltung „Wartung heute“); die Pointe sagt der Techniker:
  „Junge… das war kein Escape Room. Der Aufzug war kaputt.“ Danach der Schlusswitz: fünf Sterne, und du fährst gleich
  nochmal (Level zwei).
- Aufruf zum Folgen in der Geschichte: Der Techniker schaut zum Schluss in die Kamera: „Und ihr? Folgt ihm. Aber nehmt
  die Treppe.“ Dazu im Bild ein FOLGEN-Pfeil zum Profilbild.
- Refrain viermal (Anfang, Code, Plätzchen, Level zwei) mit Zoom und gelbem HIGH.

Keine Drogen, kein Alkohol: „high“ kommt nur vom Schlafmangel und den Energydrinks. Niemand ist in Gefahr: Der Aufzug
hängt nur zwischen zwei Stockwerken, die Zentrale schickt den Techniker.
"""

TITLE = "SO HIGH"
FOLGE = "STAFFEL 2 · FOLGE 4"
REFRAIN = "Du bist so fucking high."

# Erzähler: Klon der Stimme aus Staffel 1 (erzaehler_11). Mann im Anzug: Klon refs/kramer.wav (tiefer Mann).
# Oma: Klon refs/oma.wav. Notruf-Zentrale (aus dem Lautsprecher): Klon refs/radio.wav. Techniker: Klon
# refs/muellmann_f2.wav (die Stimme von „Junge… deine Hose.“).
VOICES = {"erzaehler": "erzaehler", "anzug": "anzug", "oma": "oma", "zentrale": "zentrale", "techniker": "techniker"}

# Ein Abschnitt = ein TTS-Aufruf. gelb: Wörter, die im Untertitel gelb erscheinen;
# schilder: (ab Wort-Nr., Text, Art) kleine Schilder/Geräuschwörter.
ALLE = [
    dict(id="p01", who="erzaehler",
         sub="Du bist so fucking high. Tag achtzehn ohne Schlaf. Du willst nur Energydrinks holen. "
             "Der Aufzug bleibt stecken.",
         gelb=["fucking", "high", "achtzehn", "Energydrinks", "Aufzug", "stecken"], refrain=0,
         schilder=[(5, "432 STUNDEN", "uhr"), (17, "RUMMS", "geraeusch")]),
    dict(id="p02", who="erzaehler", sub="Mit drin: ein Mann im Anzug und eine Oma mit Plätzchen.",
         gelb=["Anzug", "Oma", "Plätzchen"]),
    dict(id="p03", who="erzaehler", sub="Endlich mal wieder Escape Room. Ohne Eintritt.",
         gelb=["Escape", "Room", "Eintritt"]),
    dict(id="a01", who="anzug", sub="Wir stecken fest!", gelb=["fest"]),
    dict(id="p04", who="erzaehler", sub="Du suchst Hinweise. Auf der Plakette steht zwanzig neunzehn. Der Code!",
         gelb=["Hinweise", "Plakette", "zwanzig", "neunzehn", "Code"]),
    dict(id="p05", who="erzaehler", sub="Du tippst ihn ein. Nichts passiert. Starkes Rätsel. Du bist so fucking high.",
         gelb=["tippst", "Nichts", "Rätsel", "fucking", "high"], refrain=8),
    dict(id="p06", who="erzaehler", sub="Der Mann drückt den Notrufknopf. Anfänger. Hinweise kosten Punkte.",
         gelb=["Notrufknopf", "Anfänger", "Punkte"], schilder=[(8, "-500 PUNKTE", "minus")]),
    dict(id="z01", who="zentrale", sub="Der Techniker ist in zwei Stunden da.", gelb=["zwei", "Stunden"]),
    dict(id="p07", who="erzaehler", sub="Zwei Stunden Zeitlimit. Du brauchst höchstens zehn Minuten.",
         gelb=["Zeitlimit", "zehn", "Minuten"], schilder=[(0, "2:00:00", "uhr")]),
    dict(id="p08", who="erzaehler", sub="Sein Handy hat kein Netz. Wie in jedem Horrorspiel.",
         gelb=["Handy", "Netz", "Horrorspiel"]),
    dict(id="o01", who="oma", sub="Möchtest du ein Plätzchen, Junge?", gelb=["Plätzchen"]),
    dict(id="p09", who="erzaehler", sub="Plus fünfzig Leben. Du nimmst alle. Du bist so fucking high.",
         gelb=["fünfzig", "Leben", "alle", "fucking", "high"], refrain=6, schilder=[(0, "+50 HP", "plus")]),
    dict(id="p10", who="erzaehler",
         sub="Du steigst auf seinen Koffer. In der Decke: eine Luke. Abgeschlossen. Kostet bestimmt extra.",
         gelb=["Koffer", "Luke", "Abgeschlossen", "extra"]),
    dict(id="p11", who="erzaehler",
         sub="Nach zwei Stunden geht die Tür auf. Knapp geschafft. Du fragst nach der Bestenliste.",
         gelb=["zwei", "Stunden", "Knapp", "Bestenliste"]),
    dict(id="t01", who="techniker", sub="Junge… das war kein Escape Room. Der Aufzug war kaputt.",
         gelb=["kein", "Escape", "Room", "kaputt"]),
    dict(id="p12", who="erzaehler",
         sub="Du gibst trotzdem fünf Sterne. Und fährst nochmal. Level zwei. Du bist so fucking high.",
         gelb=["fünf", "Sterne", "nochmal", "Level", "zwei", "fucking", "high"], refrain=10,
         schilder=[(3, "★★★★★", "sterne")]),
    dict(id="t02", who="techniker", sub="Und ihr? Folgt ihm. Aber nehmt die Treppe.", gelb=["Folgt", "Treppe"]),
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
    print(len(LINES), "Abschnitte,", n, "Wörter (Folge 3: 19 Abschnitte, 169 Wörter, 62,6 s)")
