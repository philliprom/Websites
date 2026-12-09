"""SO HIGH · Folge 5: „Der Baum“ (eigene Geschichte; Rezept von Folge 3, die mit fast 60.000 Aufrufen unser bestes
Video ist: Du-Erzähler mit Refrain, versteckte Wendung, faire Hinweise, Pointe zuletzt, Gag in jedem Satz).

Geschichte: Tag zehn ohne Schlaf, und immer noch kein Weihnachtsbaum. Letztes Jahr: ein Kaktus mit Lametta. Dieses
Jahr soll es der größte Baum der Stadt sein. Outfit an (Mütze, Geweih, Lichterkette), Hose zweimal kontrolliert
(Rückgriff auf Folge 3). Vor dem Kiosk verkauft der Kassierer jetzt Bäume und guckt sofort auf seine Hose. Er zeigt auf
den Riesen (8 Meter). Kassierer: „Der? Moment… ich mach nur schnell das Netz drum.“ Er wartet zehn Sekunden, viel zu
lang, legt fünfzig Euro hin und nimmt den Baum einfach mit. Der Baum ist komisch schwer. Die Oma bekreuzigt sich, ihr
Dackel bellt den Baum an. Ein Kind winkt dem Baum, der Baum winkt zurück („du solltest echt mal schlafen“). Der Baum
ruft Hilfe, er singt einfach lauter. Zu Hause passt er nicht durch die Tür, der Baum flucht. Spitze unter die Decke
gebogen, geschmückt mit Dosen, Socken und dem Lametta vom Kaktus. Dann klopft es: im Baum. Der Kassierer, im Netz:
„Junge… ich wollte nur das Netz drummachen.“ Er hing den ganzen Weg im Baum und will noch fünf Euro fürs Netz.
Versteckte Wendung: Der Zuschauer schiebt alles Komische auf den Schlafmangel. Der Kassierer ist nach seinem Satz nie
mehr ganz im Bild, bis er im Zimmer aus dem Baum schaut (vorher nur die winkende Hand).
Keine Drogen: „high“ kommt nur vom Schlafmangel und den Energydrinks.
"""

TITLE = "SO HIGH"
FOLGE = "FOLGE 5"
REFRAIN = "Du bist so fucking high."

# Erzähler: Klon der Stimme aus Folge 1–4 (erzaehler_11). Kassierer: Klon seines Satzes aus Folge 3.
VOICES = {"erzaehler": "erzaehler", "kassierer": "kassierer"}

# Ein Abschnitt = ein TTS-Aufruf. gelb: Wörter, die im Untertitel gelb erscheinen;
# schilder: (ab Wort-Nr., Text, Art) kleine Schilder/Geräuschwörter.
ALLE = [
    dict(id="p01", who="erzaehler",
         sub="Du bist so fucking high. Tag zehn ohne Schlaf. Und du hast immer noch keinen Weihnachtsbaum.",
         gelb=["fucking", "high", "zehn", "keinen", "Weihnachtsbaum"], refrain=0,
         schilder=[(5, "240 STUNDEN", "uhr"), (14, "0 BÄUME", "rot")]),
    dict(id="p02", who="erzaehler",
         sub="Letztes Jahr: ein Kaktus mit Lametta. Dieses Jahr: der größte Baum der Stadt.",
         gelb=["Kaktus", "Lametta", "größte", "Baum", "Stadt"]),
    dict(id="p03", who="erzaehler", sub="Mütze. Geweih. Lichterkette. Hose? Zweimal kontrolliert.",
         gelb=["Mütze", "Geweih", "Lichterkette", "Hose", "Zweimal"],
         schilder=[(0, "FLUPP", "geraeusch"), (4, "HOSE AN", "haken")]),
    dict(id="p04", who="erzaehler",
         sub="Vor dem Kiosk verkauft der Kassierer jetzt Bäume. Er guckt sofort auf deine Hose. Alles da.",
         gelb=["Kassierer", "Bäume", "sofort", "Hose", "Alles", "da"]),
    dict(id="p05", who="erzaehler", sub="Du zeigst ganz nach oben. Auf den Riesen. Acht fucking Meter.",
         gelb=["oben", "Riesen", "Acht", "fucking", "Meter"], schilder=[(8, "8 METER", "klein")]),
    dict(id="k01", who="kassierer", sub="Der? Moment… ich mach nur schnell das Netz drum.",
         gelb=["Moment", "Netz"], sprechblase=True),
    dict(id="p06", who="erzaehler",
         sub="Du wartest. Zehn Sekunden. Viel zu lang. Du legst fünfzig Euro hin und nimmst ihn einfach mit.",
         gelb=["Zehn", "Sekunden", "lang", "fünfzig", "Euro", "einfach", "mit"],
         schilder=[(2, "10 SEKUNDEN", "uhr")]),
    dict(id="p07", who="erzaehler", sub="Der Baum ist komisch schwer. Egal. Noch eine Dose.",
         gelb=["komisch", "schwer", "Egal", "Dose"], schilder=[(6, "ZISCH", "geraeusch")]),
    dict(id="p08", who="erzaehler", sub="Die Oma bekreuzigt sich. Schon wieder. Ihr Dackel bellt den Baum an.",
         gelb=["Oma", "bekreuzigt", "Schon", "wieder", "Dackel", "bellt"], schilder=[(8, "WAU WAU", "geraeusch")]),
    dict(id="p09", who="erzaehler",
         sub="Ein Kind winkt dem Baum. Der Baum winkt zurück. Okay. Du solltest echt mal schlafen.",
         gelb=["Kind", "winkt", "zurück", "Okay", "schlafen"]),
    dict(id="k02", who="kassierer", sub="Hilfe! Hilfe!", gelb=["Hilfe"], sprechblase=True),
    dict(id="p10", who="erzaehler", sub="Der Baum ruft Hilfe. Du singst einfach lauter. Du bist so fucking high.",
         gelb=["Hilfe", "singst", "lauter", "fucking", "high"], refrain=8,
         schilder=[(5, "LA LA LAAA", "geraeusch")]),
    dict(id="p11", who="erzaehler", sub="Zu Hause passt er nicht durch die Tür. Du drückst. Der Baum flucht.",
         gelb=["passt", "nicht", "Tür", "drückst", "flucht"], schilder=[(12, "#@!%!", "geraeusch")]),
    dict(id="p12", who="erzaehler",
         sub="Egal. Du biegst die Spitze unter die Decke. Und schmückst ihn: Dosen, Socken, Lametta vom Kaktus.",
         gelb=["biegst", "Spitze", "Decke", "Dosen", "Socken", "Lametta", "Kaktus"]),
    dict(id="p13", who="erzaehler", sub="Perfekt. Dann klopft es. Nicht an der Tür. Im Baum.",
         gelb=["Perfekt", "klopft", "Nicht", "Tür", "Baum"], schilder=[(2, "KLOPF KLOPF", "geraeusch")]),
    dict(id="k03", who="kassierer", sub="Junge… ich wollte nur das Netz drummachen.",
         say="Junge, ich wollte nur das Netz drum machen.", gelb=["Netz", "drummachen"], sprechblase=True),
    dict(id="p14", who="erzaehler",
         sub="Er hing den ganzen Weg in deinem Baum. Und will noch fünf Euro. Fürs Netz. Du bist so fucking high.",
         gelb=["ganzen", "Weg", "Baum", "fünf", "Euro", "Netz", "fucking", "high"], refrain=15,
         schilder=[(11, "+5 €", "rot")]),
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
    print(len(LINES), "Abschnitte,", n, "Wörter (Folge 4: 17 Abschnitte, 73,7 s)")
