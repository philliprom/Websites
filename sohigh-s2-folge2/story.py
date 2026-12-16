"""SO HIGH · Staffel 2, Folge 2: „Der Follower“ (eigene Geschichte). Tag = Datum: erscheint am 16. Dezember 2026.

Rezept wie Folge 1 („Der Tierarzt“) und „Die Hose“:
- Jede Folge steht für sich: Man versteht alles ohne Vorwissen.
- Der Witz geht auf dich: Ein Kontrolleur in Zivil kontrolliert dich im Bus, du hältst ihn für deinen ersten echten
  Fan. Jeder Schritt der Kontrolle (Dienstausweis, „Haben Sie was zum Vorzeigen?“, aussteigen, Ausweis, Name, Adresse,
  Unterschrift, sechzig Euro) passt für dich zu einem Superfan (Fankarte, Stream zeigen, privat treffen, Autogramm).
- Man darf es ahnen (der Ausweis, die Oma hält ihren Fahrschein hoch, das Prüfgerät); die Pointe sagt er selbst:
  „Junge… ich bin Kontrolleur.“ Danach der Schlusswitz („Der Bus ist gefahren.“) und die Wendung: Abends hat dein
  Stream acht Zuschauer, er ist geblieben.
- Neu: Aufruf zum Folgen in der Geschichte. Der Kontrolleur schaut zum Schluss in die Kamera: „Und Sie? Folgen Sie ihm
  schon? Ich kontrolliere das.“ Dazu im Bild ein FOLGEN-Pfeil zum Profilbild.
- Refrain viermal (Anfang, privat treffen, Fans sind Familie, acht Zuschauer) mit Zoom und gelbem HIGH.

Keine Drogen, kein Alkohol: „high“ kommt nur vom Schlafmangel und den Energydrinks.
"""

TITLE = "SO HIGH"
FOLGE = "STAFFEL 2 · FOLGE 2"
REFRAIN = "Du bist so fucking high."

# Erzähler: Klon der Stimme aus Staffel 1 (erzaehler_11). Kontrolleur: Klon refs/muellmann_f2.wav (rauer, trockener
# Mann; die Stimme von „Junge… deine Hose.“ aus Folge 3).
VOICES = {"erzaehler": "erzaehler", "kontrolleur": "kontrolleur"}

# Ein Abschnitt = ein TTS-Aufruf. gelb: Wörter, die im Untertitel gelb erscheinen;
# schilder: (ab Wort-Nr., Text, Art) kleine Schilder/Geräuschwörter.
ALLE = [
    dict(id="p01", who="erzaehler",
         sub="Du bist so fucking high. Tag sechzehn ohne Schlaf. Du streamst seit drei Jahren. "
             "Sieben Zuschauer. Einer davon ist Mama.",
         gelb=["fucking", "high", "sechzehn", "drei", "Sieben", "Mama"], refrain=0,
         schilder=[(5, "384 STUNDEN", "uhr"), (14, "7 ZUSCHAUER", "auge")]),
    dict(id="p02", who="erzaehler", sub="Heute im Bus kommt ein Mann direkt auf dich zu.",
         gelb=["Bus", "Mann", "dich"]),
    dict(id="p03", who="erzaehler", sub="Er zeigt dir seinen Fanausweis.", gelb=["Fanausweis"]),
    dict(id="p04", who="erzaehler",
         sub="Die Oma neben dir hält ihm einen Zettel hin. Auch ein Fan. Er will aber nur dich.",
         gelb=["Oma", "Zettel", "Fan", "dich"]),
    dict(id="k01", who="kontrolleur", sub="Haben Sie was zum Vorzeigen?", gelb=["Vorzeigen"]),
    dict(id="p05", who="erzaehler", sub="Du zeigst ihm deinen Stream. Er ist sprachlos.",
         gelb=["Stream", "sprachlos"]),
    dict(id="k02", who="kontrolleur", sub="Sie steigen jetzt mit mir aus.", gelb=["aus"]),
    dict(id="p06", who="erzaehler", sub="Er will dich privat treffen. Du bist so fucking high.",
         gelb=["privat", "fucking", "high"], refrain=5),
    dict(id="p07", who="erzaehler", sub="Er geht hinter dir her. Überallhin. Dein erster echter Follower.",
         gelb=["Überallhin", "Follower"], schilder=[(9, "1 FOLLOWER", "klein")]),
    dict(id="k03", who="kontrolleur", sub="Ausweis, bitte.", gelb=["Ausweis"]),
    dict(id="p08", who="erzaehler", sub="Er will sichergehen, dass du es wirklich bist.", gelb=["wirklich"]),
    dict(id="k04", who="kontrolleur", sub="Name?", gelb=["Name"]),
    dict(id="p09", who="erzaehler", sub="Nachtfalke 77. Er schreibt mit. Großer Fan.",
         say="Nachtfalke siebenundsiebzig. Er schreibt mit. Großer Fan.", gelb=["Nachtfalke", "77", "Fan"]),
    dict(id="k05", who="kontrolleur", sub="Adresse?", gelb=["Adresse"]),
    dict(id="p10", who="erzaehler", sub="Er will dich besuchen. Fans sind Familie. Du bist so fucking high.",
         gelb=["besuchen", "Familie", "fucking", "high"], refrain=7),
    dict(id="k06", who="kontrolleur", sub="Hier unterschreiben.", gelb=["unterschreiben"]),
    dict(id="p11", who="erzaehler", sub="Dein erstes Autogramm. Mit Herzchen.", gelb=["Autogramm", "Herzchen"]),
    dict(id="k07", who="kontrolleur", sub="Das macht sechzig Euro.", gelb=["sechzig", "Euro"]),
    dict(id="p12", who="erzaehler", sub="Er will dir sechzig Euro schenken. Nein. Für Fans ist alles gratis.",
         gelb=["schenken", "Nein", "gratis"]),
    dict(id="k08", who="kontrolleur", sub="Junge… ich bin Kontrolleur. Du bist schwarzgefahren.",
         gelb=["Kontrolleur", "schwarzgefahren"]),
    dict(id="p13", who="erzaehler", sub="Du bist doch gar nicht gefahren. Der Bus ist gefahren.",
         gelb=["gar", "nicht", "Bus"]),
    dict(id="p14", who="erzaehler",
         sub="Abends im Stream: Zuschauer Nummer acht. Er ist geblieben. Du bist so fucking high.",
         gelb=["acht", "geblieben", "fucking", "high"], refrain=9, schilder=[(5, "8 ZUSCHAUER", "auge")]),
    dict(id="k09", who="kontrolleur", sub="Und Sie? Folgen Sie ihm schon? Ich kontrolliere das.",
         gelb=["Folgen", "kontrolliere"]),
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
