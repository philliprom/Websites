"""SO HIGH · Staffel 2, Folge 1: „Der Tierarzt“ (eigene Geschichte). Tag = Datum: erscheint am 15. Dezember 2026.

Neue Staffel nach dem Krimi-Versuch (zu langweilig): zurück zum Rezept von „Die Hose“ (Folge 3, 113.000 Aufrufe).
- Jede Folge steht für sich: Man versteht alles ohne Vorwissen, Rückgriffe nur als Bonus (die Oma bekreuzigt sich).
- Der Witz geht auf dich: Du deutest jede Reaktion falsch, alle anderen haben es längst verstanden.
- Alltag: Arzttermin, weil die Augen so rot sind. Du landest beim Tierarzt und merkst es als Einziger nicht.
- Man darf es ahnen (Tiere im Wartezimmer, halb zugeschneites Schild, Fragen am Empfang); die Pointe sagt der
  Tierarzt: „Junge… ich bin Tierarzt.“ (wie „Junge… deine Hose.“), danach der Schlusswitz mit dem Zeckenhalsband.
- In fast jedem Satz ein Gag, der Refrain viermal (Anfang, Mitte, Leckerli, Schluss) mit Zoom und gelbem HIGH.
- Erstes Bild ist das stärkste Bild: du mit roten Augen im Wartezimmer zwischen Dackel und Katzenbox.

Keine Drogen, kein Alkohol: „high“ kommt nur vom Schlafmangel und den Energydrinks.
"""

TITLE = "SO HIGH"
FOLGE = "STAFFEL 2 · FOLGE 1"
REFRAIN = "Du bist so fucking high."

# Erzähler: Klon der Stimme aus Staffel 1 (erzaehler_11). Empfang: Klon refs/radio.wav (ruhige Frauenstimme).
# Tierarzt: Klon refs/kramer.wav (tiefe, ruhige Männerstimme). Beide kamen in SO HIGH noch nicht vor.
VOICES = {"erzaehler": "erzaehler", "empfang": "empfang", "tierarzt": "tierarzt"}

# Ein Abschnitt = ein TTS-Aufruf. gelb: Wörter, die im Untertitel gelb erscheinen;
# schilder: (ab Wort-Nr., Text, Art) kleine Schilder/Geräuschwörter.
ALLE = [
    dict(id="p01", who="erzaehler",
         sub="Du bist so fucking high. Tag fünfzehn ohne Schlaf. "
             "Deine Augen sind so rot, Mama hat dir einen Arzttermin gemacht.",
         gelb=["fucking", "high", "fünfzehn", "rot", "Arzttermin"], refrain=0,
         schilder=[(5, "360 STUNDEN", "uhr")]),
    dict(id="p02", who="erzaehler", sub="Doktor Krause. Das Schild war halb zugeschneit. Egal. Arzt ist Arzt.",
         gelb=["Krause", "zugeschneit", "Arzt"]),
    dict(id="p03", who="erzaehler",
         sub="Im Wartezimmer riecht es nach nassem Hund. Du riechst an deinem Hoodie. Könnte hinkommen.",
         gelb=["nassem", "Hund", "Hoodie", "hinkommen"], schilder=[(8, "SNIFF", "geraeusch")]),
    dict(id="p04", who="erzaehler",
         sub="Eine Oma hat eine Box mit Luftlöchern dabei. Die Box miaut. Du miaust zurück. Sie bekreuzigt sich.",
         gelb=["Luftlöchern", "miaut", "zurück", "bekreuzigt"],
         schilder=[(10, "MIAU", "geraeusch"), (12, "MIAU!", "geraeusch")]),
    dict(id="s00", who="empfang", sub="Bello, bitte!", gelb=["Bello"]),
    dict(id="p05", who="erzaehler", sub="Ein Typ steht auf. Der heißt Bello. Krasse fucking Eltern.",
         gelb=["Typ", "Bello", "fucking", "Eltern"]),
    dict(id="p06", who="erzaehler", sub="Dann du. Sie guckt nicht mal hoch.", gelb=["du", "hoch"]),
    dict(id="s01", who="empfang", sub="Wie alt ist er denn?", gelb=["alt"]),
    dict(id="p07", who="erzaehler", sub="Sechsundzwanzig.", gelb=["Sechsundzwanzig"]),
    dict(id="s02", who="empfang", sub="Ist er geimpft?", gelb=["geimpft"]),
    dict(id="p08", who="erzaehler", sub="Gegen alles.", gelb=["alles"]),
    dict(id="s03", who="empfang", sub="Ist er stubenrein?", gelb=["stubenrein"]),
    dict(id="p09", who="erzaehler", sub="Meistens. Du bist so fucking high.",
         gelb=["Meistens", "fucking", "high"], refrain=1),
    dict(id="p10", who="erzaehler",
         sub="Im Behandlungszimmer hängen Poster. Zecken. Flöhe. Würmer. Krasse scheiß Praxis.",
         gelb=["Zecken", "Flöhe", "Würmer", "scheiß"]),
    dict(id="p11", who="erzaehler", sub="Der Doktor guckt dich an. Sehr lange. Dann sagt er:",
         gelb=["Doktor", "lange"]),
    dict(id="t01", who="tierarzt", sub="Sitz.", gelb=["Sitz"]),
    dict(id="p12", who="erzaehler", sub="Du sitzt.", gelb=["sitzt"]),
    dict(id="t02", who="tierarzt", sub="Braver Junge.", gelb=["Braver", "Junge"]),
    dict(id="p13", who="erzaehler",
         sub="Er gibt dir ein Leckerli. Schmeckt nach Rind. Du bist so fucking high.",
         gelb=["Leckerli", "Rind", "fucking", "high"], refrain=8, schilder=[(5, "MAMPF", "geraeusch")]),
    dict(id="t03", who="tierarzt", sub="Und… wo ist denn der Hund?", gelb=["Hund"]),
    dict(id="p14", who="erzaehler", sub="Du hast keinen Hund.", gelb=["keinen", "Hund"]),
    dict(id="t04", who="tierarzt", sub="Junge… ich bin Tierarzt.", gelb=["Tierarzt"]),
    dict(id="p15", who="erzaehler",
         sub="Du gehst heim. Mit Halsband. Gegen Zecken. Hält sechs Monate. Du bist so fucking high.",
         gelb=["Halsband", "Zecken", "sechs", "Monate", "fucking", "high"], refrain=10),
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
