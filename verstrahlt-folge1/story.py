"""SO HIGH · Folge 1: „Die Sonne“ (eigene Geschichte; Format: Du-Erzähler mit Refrain, Wort-für-Wort-Untertitel).

Format (Stil wie kurze 3D-Comedy-Geschichten auf TikTok, Geschichte und Figuren eigen):
  * Ein Erzähler spricht in der Du-Form, schnell, trocken; fast jeder Satz hat einen Fluch-Verstärker
    (fucking / scheiß / Kack- / Drecks-), Dreierreihen und Wiederholungen („leer… leer… leer“, „Niemand.“).
  * Refrain der Serie: „Du bist so fucking high.“ (Wunsch des Nutzers, wie im Vorbild) – viermal, jedes Mal mit
    Ranzoom aufs Gesicht, großem gelbem HIGH und eigenem Ton. Sprechtext „hai“, damit es englisch klingt (nicht „hich“).
    Nur Schlafmangel und Energydrinks, keine Drogen im Bild.
  * Jedes Wort erscheint groß in der Bildmitte (Schlüsselwörter gelb), dazu kleine Schilder und Geräuschwörter.
  * Harte, schnelle Schnitte (etwa ein Bild je Satz), Wendung in den letzten Sekunden, Ende führt zum Anfang zurück.
Geschichte: Nach drei Tagen Zocken muss er raus. Draußen hält er alles für die Apokalypse: den gelben Feuerball am
Himmel, die schreienden Vögel, den lächelnden Müllmann, die gut gelaunten Leute im Kiosk. Er ruft Mama an.
Wendung: „Schatz… das ist die Sonne.“ Er geht wieder rein: Rollladen runter, Tag vier (Ende läuft in den Anfang).
"""

TITLE = "SO HIGH"
FOLGE = "FOLGE 1"
REFRAIN = "Du bist so fucking high."

# Erzähler: eigene Stimme (VoiceDesign -> Referenz -> Klon); Kassierer und Mama nur je ein Satz
VOICES = {"erzaehler": "erzaehler", "kassierer": "kassierer", "mama": "mama"}

# Ein Abschnitt = ein TTS-Aufruf (mehrere Sätze am Stück klingen flüssiger als Einzelsätze).
# gelb: Wörter, die im Untertitel gelb erscheinen; schilder: (ab Wort-Nr., Text, Art) kleine Schilder/Geräuschwörter.
ALLE = [
    dict(id="p01", who="erzaehler", sub="Du bist so fucking high. Drei Tage durchgezockt, null Schlaf.",
         gelb=["fucking", "high", "Drei", "Tage", "null"], refrain=0,
         schilder=[(5, "72 STUNDEN", "uhr")]),
    dict(id="p02", who="erzaehler", sub="Dein Energy ist leer. Dein scheiß Kühlschrank ist leer. Dein Kopf ist leer.",
         gelb=["leer", "scheiß"], schilder=[(3, "LEER.", "klein"), (8, "LEER.", "klein"), (12, "LEER.", "klein")]),
    dict(id="p03", who="erzaehler", sub="Du musst raus. Zum ersten Mal seit fucking Montag.",
         gelb=["raus", "fucking", "Montag"], schilder=[(8, "MO", "kalender")]),
    dict(id="p04", who="erzaehler",
         sub="Du machst die Haustür auf, und da hängt er: ein riesiger, gelber Feuerball am Himmel.",
         gelb=["Haustür", "riesiger", "gelber", "Feuerball"], schilder=[(4, "KNARZ", "geraeusch"), (12, "FEUERBALL", "zeiger")]),
    dict(id="p05", who="erzaehler",
         sub="Er brennt dir die fucking Augen raus. Atomunfall. Hundert Prozent. Du bist so fucking high.",
         gelb=["fucking", "Augen", "Atomunfall", "Hundert", "high"], refrain=10,
         schilder=[(5, "TSSS!", "geraeusch"), (8, "100 %", "klein")]),
    dict(id="p06", who="erzaehler",
         sub="Und dann die Kackvögel. Hunderte. Die schreien alle gleichzeitig. "
             "Das ist kein Gesang, das ist ein scheiß Angriff.",
         gelb=["Kackvögel", "Hunderte", "schreien", "scheiß", "Angriff"],
         schilder=[(4, "PIEP!", "geraeusch"), (6, "KRÄÄH!", "geraeusch"), (8, "PIEP!", "geraeusch"),
                   (17, "ANGRIFF!", "rot")]),
    dict(id="p07", who="erzaehler",
         sub="Ein Typ in Neonweste kommt auf dich zu. Und er lächelt. Niemand lächelt in der Apokalypse. Niemand.",
         gelb=["Neonweste", "lächelt", "Niemand", "Apokalypse"], schilder=[(3, "NEONWESTE", "zeiger"), (10, ":)", "klein")]),
    dict(id="p08", who="erzaehler", sub="Du rennst. In Socken. Mit Headset. Du bist so fucking high.",
         gelb=["rennst", "Socken", "Headset", "fucking", "high"], refrain=6,
         schilder=[(3, "SOCKEN", "zeiger"), (5, "HEADSET", "zeiger")]),
    dict(id="p09", who="erzaehler", sub="Du rettest dich in den Kiosk. Drinnen sind alle gut drauf, wie eine Drecks-Sekte.",
         gelb=["Kiosk", "gut", "drauf", "Drecks-Sekte"], schilder=[(6, "KLING!", "geraeusch"), (13, "SEKTE?!", "rot")]),
    dict(id="p10", who="erzaehler", sub="Der Typ an der Kasse sagt:", gelb=["Kasse"]),
    dict(id="k01", who="kassierer", sub="Guten Morgen!", gelb=["Morgen"], sprechblase=True),
    dict(id="p11", who="erzaehler", sub="Morgen? MORGEN?! Du bist so fucking high.",
         gelb=["Morgen", "MORGEN", "fucking", "high"], refrain=2),
    dict(id="p12", who="erzaehler", sub="Du kaufst zwölf Energy. Für den Bunker.",
         gelb=["zwölf", "Bunker"], schilder=[(2, "12×", "klein")]),
    dict(id="p13", who="erzaehler", sub="Draußen ist der Drecks-Feuerball höher. Er verfolgt dich.",
         gelb=["Drecks-Feuerball", "höher", "verfolgt"], schilder=[(4, "HÖHER?!", "rot")]),
    dict(id="p14", who="erzaehler",
         sub="Du rufst Mama an und flüsterst: Mama, am Himmel ist was Gelbes. Es geht nicht weg.",
         gelb=["Mama", "flüsterst", "Gelbes", "nicht", "weg"], schilder=[(2, "MAMA", "handy")]),
    dict(id="p15", who="erzaehler", sub="Mama ist still. Drei fucking Sekunden lang.",
         gelb=["still", "fucking", "Sekunden"], schilder=[(3, "…", "klein")]),
    dict(id="m01", who="mama", sub="Schatz… das ist die Sonne.", say="Schatz, das ist die Sonne.", gelb=["Sonne"],
         sprechblase=True),
    dict(id="p16", who="erzaehler", sub="Du gehst wieder rein. Rollladen runter. Tag vier.",
         gelb=["Rollladen", "runter", "Tag", "vier"], schilder=[(5, "RATTATATA", "geraeusch"), (6, "TAG 4", "gross")]),
]

for _l in ALLE:
    _l.setdefault("kind", "zeile")
    _l.setdefault("say", _l["sub"].replace("…?", "?").replace("…!", "!").replace("… ", ", ").replace("…", ",")
                  .replace("high", "hai"))   # englisches „high“ (Qwen liest sonst deutsch „hich“)
    _l.setdefault("gelb", [])
    _l.setdefault("schilder", [])

LINES = ALLE

if __name__ == "__main__":
    n = 0
    for l in LINES:
        n += len(l["say"].split())
        print(f'{l["id"]:4} {l["who"]:10} {l["say"]}')
    print(len(LINES), "Abschnitte,", n, "Wörter (Vorbild: 207 Wörter in 62 s = 3,3 Wörter/s)")
