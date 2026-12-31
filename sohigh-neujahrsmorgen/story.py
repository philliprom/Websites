"""SO HIGH · „Neujahrsmorgen“ (eigene Geschichte). Erscheint am 1. Januar 2027.

Warum diese Folge (Zahlen und Vergleich siehe KANAELE.md, „Zurück zur Serie SO HIGH?“):
- Die vier Ausreißer des Kanals (14.900 bis 152.600 Aufrufe) hatten alle dasselbe Rezept: Refrain in Sekunde 0,
  „Tag N ohne Schlaf“, EIN großes Missverständnis, das der Zuschauer vor der Figur durchschaut, ein Tagesthema,
  das gerade jeder erlebt, feste Nebenfiguren, Auflösung mit „Junge…“, absurder letzter Satz.
- Dieses Rezept bekommt hier das Thema, das nur am 1. Januar passt.

Ablauf: Tag 32 ohne Schlaf. Du hast die Silvesternacht für den Weltuntergang gehalten. Draußen: Stille, Qualm, rote
Fetzen (Böllerpapier), am dunklen Kiosk hängt „GUTEN RUTSCH!“. Du bist der letzte Mensch der Welt, mit genau einer
Dose. Du rettest einen Dackel (seine Leine ist angebunden, Oma steht hinten in der Tür: Du klaust ihn). Dann kommen
blasse Gestalten im Bademantel aus dem Qualm, strecken die Arme aus und stöhnen „Frohes Neueees…“: die übernächtigten
Nachbarn. Einer drückt dich und gähnt, du gähnst mit: infiziert. Mama im Videoanruf trägt eine grüne Gesichtsmaske.
Hinter dir sprintet eine Oma. In der Sackgasse fegt der Müllmann und löst auf: „Junge… heute ist Neujahr. Und das ist
ihr Hund.“ Handtasche. Letzter Schlag: Feiertag, Kiosk zu, Dose leer. JETZT ist die Welt untergegangen.
- Refrain dreimal (Anfang, „letzter Mensch“, Schluss). Kein „Folgt ihm“: Folgen ohne Aufruf wurden doppelt so oft
  geteilt (10,6 bis 17,2 statt 3,7 bis 9,7 je 1.000 Aufrufe).

Keine Drogen, kein Alkohol: „high“ kommt nur vom Schlafmangel, auf der Straße liegen keine Flaschen. Keine Marken.
Bademäntel sind zu. Niemand wird verletzt (Handtasche wie im Zeichentrick), niemand zündet Feuerwerk.
"""

TITLE = "SO HIGH"
FOLGE = "NEUJAHRSMORGEN"
REFRAIN = "Du bist so fucking high."

# Erzähler: Klon der Stimme aus Staffel 1 (erzaehler_11). Figuren: eigene Entwurfsstimmen aus refs/ (stimmen.py).
VOICES = {"erzaehler": "erzaehler", "nachbar": "nachbar", "chor": "chor", "mama": "mama", "muellmann": "muellmann",
          "oma": "oma"}

# Ein Abschnitt = ein TTS-Aufruf. gelb: Wörter, die im Untertitel gelb erscheinen;
# schilder: (ab Wort-Nr., Text, Art) kleine Schilder/Geräuschwörter.
ALLE = [
    dict(id="p01", who="erzaehler",
         sub="Du bist so fucking high. Tag zweiunddreißig ohne Schlaf. Und draußen ist die Welt untergegangen.",
         gelb=["fucking", "high", "zweiunddreißig", "Schlaf", "Welt", "untergegangen"], refrain=0,
         schilder=[(5, "768 STUNDEN", "uhr")]),
    dict(id="p02", who="erzaehler",
         sub="Um Mitternacht haben alle rückwärts gezählt. Dann hat der Himmel gebrannt.",
         gelb=["Mitternacht", "rückwärts", "Himmel", "gebrannt"]),
    dict(id="p03", who="erzaehler",
         sub="Jetzt ist kein Mensch mehr da. Nur Qualm. Und überall rote Fetzen. Du willst nicht wissen, von wem.",
         gelb=["Mensch", "Qualm", "rote", "Fetzen", "wem"], schilder=[(3, "MENSCHEN: 0", "minus")]),
    dict(id="p04", who="erzaehler",
         sub="Am Kiosk hängt ihre letzte Nachricht: Guten Rutsch. Wohin sind die alle gerutscht?",
         gelb=["letzte", "Nachricht", "Guten", "Rutsch", "gerutscht"]),
    dict(id="p05", who="erzaehler",
         sub="Du bist der letzte Mensch der Welt. Mit genau einer Dose. Du bist so fucking high.",
         gelb=["letzte", "Mensch", "Welt", "einer", "Dose", "fucking", "high"], refrain=11,
         schilder=[(3, "MENSCHEN: 1", "plus")]),
    dict(id="p06", who="erzaehler",
         sub="Da! Ein Dackel. Er lebt! Du nimmst ihn mit, für die neue Zivilisation.",
         gelb=["Dackel", "lebt", "neue", "Zivilisation"], schilder=[(5, "+1 DACKEL", "plus")]),
    dict(id="p07", who="erzaehler",
         sub="Dann bewegt sich was im Qualm. Es ist blass. Es trägt Bademantel. Und es streckt die Arme aus.",
         gelb=["bewegt", "Qualm", "blass", "Bademantel", "Arme"]),
    dict(id="n01", who="nachbar", sub="Frohes Neueees…", say="Frohes Neueees.", gelb=["Neueees"], sprechblase=True),
    dict(id="p08", who="erzaehler", sub="Zombies. Fucking Zombies.", gelb=["Zombies", "Fucking"]),
    dict(id="p09", who="erzaehler", sub="Du rennst. Aus jeder Haustür kommt noch einer.",
         gelb=["rennst", "jeder", "Haustür", "einer"]),
    dict(id="n02", who="chor", sub="Frohes Neueees…", say="Frohes Neueees.", gelb=["Neueees"], sprechblase=True),
    dict(id="p10", who="erzaehler", sub="Einer kriegt dich. Er beißt nicht. Er drückt dich. Und dann gähnt er.",
         gelb=["kriegt", "beißt", "drückt", "gähnt"]),
    dict(id="p11", who="erzaehler", sub="Jetzt gähnst du auch. Scheiße. So überträgt sich das also.",
         gelb=["gähnst", "auch", "Scheiße", "überträgt"], schilder=[(3, "INFIZIERT", "minus")]),
    dict(id="p12", who="erzaehler", sub="Du rufst Mama an. Sie muss sofort die Stadt verlassen.",
         gelb=["Mama", "sofort", "Stadt", "verlassen"]),
    dict(id="m01", who="mama", sub="Frohes Neues, Schatz!", gelb=["Neues", "Schatz"], sprechblase=True),
    dict(id="p13", who="erzaehler", sub="Oh nein. Die haben Mama.", gelb=["nein", "Mama"]),
    dict(id="p14", who="erzaehler",
         sub="Und hinter dir kommt die Schlimmste. Eine Oma. Die schlurft nicht. Die sprintet.",
         gelb=["Schlimmste", "Oma", "schlurft", "sprintet"]),
    dict(id="p15", who="erzaehler", sub="Sackgasse. Da steht der Müllmann und fegt, als wär nix.",
         gelb=["Sackgasse", "Müllmann", "fegt", "nix"]),
    dict(id="u01", who="muellmann", sub="Junge… heute ist Neujahr. Und das ist ihr Hund.",
         gelb=["Junge", "Neujahr", "ihr", "Hund"], sprechblase=True),
    dict(id="o01", who="oma", sub="Frohes Neues, du Hundedieb!", gelb=["Neues", "Hundedieb"], sprechblase=True),
    dict(id="p16", who="erzaehler", sub="Neujahr also. Feiertag. Der Kiosk hat den ganzen Tag zu.",
         gelb=["Neujahr", "Feiertag", "Kiosk", "zu"]),
    dict(id="p17", who="erzaehler",
         sub="Du schüttelst deine Dose. Leer. Jetzt ist die Welt untergegangen. Du bist so fucking high.",
         gelb=["Dose", "Leer", "Jetzt", "Welt", "untergegangen", "fucking", "high"], refrain=10),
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
    print(len(LINES), "Abschnitte,", n, "Wörter (zum Vergleich: Folge 5 hatte 205 Wörter auf 70,6 s)")
