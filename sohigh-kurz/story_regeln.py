"""Ergänzt die Zeilen einer Kurzfolge: Sprechtext (say) aus dem Anzeigetext (sub), leere Listen, Zählung."""


def fertig(lines):
    for l in lines:
        l.setdefault("kind", "zeile")
        l.setdefault("say", l["sub"].replace("…?", "?").replace("…!", "!").replace("… ", ", ").replace("…", ",")
                     .replace("„", "").replace("“", ""))
        l["say"] = l["say"].replace("high", "hai")          # englisches „high“ (das Sprachmodell liest sonst „hich“)
        l.setdefault("gelb", [])
        l.setdefault("schilder", [])
        l.setdefault("farbe", {})


def zaehlen(lines):
    n = sum(len(l["say"].split()) for l in lines)
    for l in lines:
        print(f'{l["id"]:4} {l["who"]:13} {l["say"]}')
    print(len(lines), "Abschnitte,", n, "Wörter (Erfahrung: rund 3 Wörter je Sekunde)")
