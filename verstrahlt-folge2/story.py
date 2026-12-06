"""SO HIGH · Folge 2: „Der Nikolaus“ (eigene Geschichte; Format wie Folge 1: Du-Erzähler mit Refrain,
Wort-für-Wort-Untertitel, schnelle Schnitte).

Format (wie Folge 1):
  * Ein Erzähler spricht in der Du-Form, schnell, trocken; Fluch-Verstärker (fucking / scheiß / Drecks-),
    Dreierreihen und Wiederholungen („Niemand.“, „Rot. Grün. Rot. Grün.“, dreimal „Schon wieder.“).
  * Refrain der Serie: „Du bist so fucking high.“ – viermal, jedes Mal Ranzoom aufs Gesicht, großes gelbes HIGH,
    Drop im Beat. Sprechtext „hai“, damit es englisch klingt. Nur Schlafmangel und Energydrinks, keine Drogen.
  * Jedes Wort groß in der Bildmitte (Schlüsselwörter gelb), dazu Schilder und Geräuschwörter.
Geschichte: Tag fünf ohne Schlaf. Draußen ist es um halb fünf dunkel („Die Sonne hat aufgegeben“, Rückgriff auf
Folge 1). Es klopft, vor der Tür steht ein Stiefel voller Schokolade: eine Falle. Ein alter Mann in Rot mit Bart und
Sack schleicht von Haus zu Haus und lässt Sachen da: der Endgegner. Barrikade aus 40 leeren Dosen, gegenüber senden
Lichter Signale. Es klingelt: „Na, warst du dieses Jahr auch brav?“ – Brav? BRAV?! Der Bart rutscht: der Müllmann
aus Folge 1. Und er lächelt. Schon wieder. Mama seufzt. Schon wieder. „Schatz… heute ist Nikolaus.“
Ende: Stiefel leer essen, Rollladen runter, Tag sechs (läuft in den Anfang zurück).
"""

TITLE = "SO HIGH"
FOLGE = "FOLGE 2"
REFRAIN = "Du bist so fucking high."

# Erzähler: Klon der Stimme aus Folge 1 (erzaehler_11); Nikolaus per VoiceDesign; Mama als Klon ihres Satzes
# aus Folge 1 (gleiche Stimme wie dort).
VOICES = {"erzaehler": "erzaehler", "nikolaus": "nikolaus", "mama": "mama"}

# Ein Abschnitt = ein TTS-Aufruf. gelb: Wörter, die im Untertitel gelb erscheinen;
# schilder: (ab Wort-Nr., Text, Art) kleine Schilder/Geräuschwörter; farbe: Wörter in eigener Farbe (Rot/Grün).
ALLE = [
    dict(id="p01", who="erzaehler", sub="Du bist so fucking high. Tag fünf. Immer noch null Schlaf.",
         gelb=["fucking", "high", "fünf", "null"], refrain=0,
         schilder=[(5, "120 STUNDEN", "uhr")]),
    dict(id="p02", who="erzaehler", sub="Draußen ist es dunkel. Um halb fünf. Die Drecks-Sonne hat endlich aufgegeben.",
         gelb=["dunkel", "halb", "Drecks-Sonne", "aufgegeben"], schilder=[(4, "16:30", "uhr"), (11, "GG", "klein")]),
    dict(id="p03", who="erzaehler", sub="Dann klopft es. Dreimal. Vor deiner Tür steht ein fucking Stiefel.",
         gelb=["klopft", "Dreimal", "fucking", "Stiefel"],
         schilder=[(1, "KLOPF!", "geraeusch"), (3, "KLOPF! KLOPF!", "geraeusch"), (10, "STIEFEL", "zeiger")]),
    dict(id="p04", who="erzaehler", sub="Voll mit Schokolade. Niemand schenkt dir was. Niemand. Das ist eine Falle.",
         gelb=["Schokolade", "Niemand", "Falle"], schilder=[(11, "FALLE!", "rot")]),
    dict(id="p05", who="erzaehler", sub="Du hältst dein Ohr dran. Er tickt nicht. Noch nicht. Du bist so fucking high.",
         gelb=["Ohr", "tickt", "Noch", "fucking", "high"], refrain=10, schilder=[(6, "TICK…?", "klein")]),
    dict(id="p06", who="erzaehler",
         sub="Auf der Straße schleicht ein alter Mann von Haus zu Haus. In Rot. Mit Bart. Mit einem riesigen Sack.",
         gelb=["schleicht", "Rot", "Bart", "riesigen", "Sack"], schilder=[(17, "SACK", "zeiger")]),
    dict(id="p07", who="erzaehler",
         sub="Er nimmt nichts mit. Er lässt was da. Das ist kein Einbrecher. Das ist der fucking Endgegner.",
         gelb=["nichts", "lässt", "Einbrecher", "fucking", "Endgegner"], schilder=[(16, "ENDGEGNER", "boss")]),
    dict(id="p08", who="erzaehler", sub="Du baust eine Barrikade. Aus vierzig leeren Energiedosen. Du bist so fucking high.",
         gelb=["Barrikade", "vierzig", "fucking", "high"], refrain=8, schilder=[(5, "40×", "klein")]),
    dict(id="p09", who="erzaehler",
         sub="Gegenüber blinken scheiß Lichter. Rot. Grün. Rot. Grün. Die senden Signale. An den Endgegner.",
         gelb=["blinken", "scheiß", "Signale", "Endgegner"], farbe={4: "rot", 5: "gruen", 6: "rot", 7: "gruen"},
         schilder=[(10, "SIGNALE?!", "rot")]),
    dict(id="p10", who="erzaehler", sub="Dann klingelt es. Du schaust durch den Türspion.",
         gelb=["klingelt", "Türspion"], schilder=[(1, "DING DONG!", "geraeusch")]),
    dict(id="k01", who="nikolaus", sub="Na, warst du dieses Jahr auch brav?", gelb=["brav"], sprechblase=True),
    dict(id="p11", who="erzaehler", sub="Brav? BRAV?! Du bist so fucking high.", say="Brav? Brav?! Du bist so fucking hai.",
         gelb=["Brav", "BRAV", "fucking", "high"], refrain=2),
    dict(id="p12", who="erzaehler", sub="Du schreist durch die Tür: Nimm alles! Aber nicht das Headset!",
         gelb=["schreist", "alles", "nicht", "Headset"], schilder=[(10, "HEADSET", "zeiger")]),
    dict(id="p13", who="erzaehler", sub="Da rutscht ihm der Bart runter. Und darunter: der fucking Müllmann.",
         say="Da rutscht ihm der Bart. Runter. Und darunter: der fucking Müllmann.",   # sonst „Bad“
         gelb=["rutscht", "Bart", "fucking", "Müllmann"], schilder=[(10, "MÜLLMANN?!", "rot")]),
    dict(id="p14", who="erzaehler", sub="Und er lächelt. Schon wieder.", gelb=["lächelt", "Schon", "wieder"],
         schilder=[(2, ":)", "klein")]),
    dict(id="p15", who="erzaehler",
         sub="Du rufst Mama an und flüsterst: Mama, der Müllmann verteilt Schokolade. An alle. Freiwillig.",
         gelb=["Mama", "flüsterst", "Schokolade", "alle", "Freiwillig"], schilder=[(2, "MAMA", "handy")]),
    dict(id="p16", who="erzaehler", sub="Mama seufzt. Schon wieder.", gelb=["seufzt", "Schon", "wieder"],
         schilder=[(1, "SEUFZ", "klein")]),
    dict(id="m01", who="mama", sub="Schatz… heute ist Nikolaus.", say="Schatz, heute ist Nikolaus.", gelb=["Nikolaus"],
         sprechblase=True),
    dict(id="p17", who="erzaehler", sub="Du isst den Stiefel leer. Rollladen runter. Schon wieder. Tag sechs.",
         gelb=["Stiefel", "leer", "Rollladen", "Schon", "wieder", "Tag", "sechs"],
         schilder=[(6, "RATTATATA", "geraeusch"), (9, "TAG 6", "gross")]),
]

for _l in ALLE:
    _l.setdefault("kind", "zeile")
    _l.setdefault("say", _l["sub"].replace("…?", "?").replace("…!", "!").replace("… ", ", ").replace("…", ",")
                  .replace("high", "hai"))   # englisches „high“ (Qwen liest sonst deutsch „hich“)
    _l.setdefault("gelb", [])
    _l.setdefault("schilder", [])
    _l.setdefault("farbe", {})

LINES = ALLE

if __name__ == "__main__":
    n = 0
    for l in LINES:
        n += len(l["say"].split())
        print(f'{l["id"]:4} {l["who"]:10} {l["say"]}')
    print(len(LINES), "Abschnitte,", n, "Wörter (Folge 1: 207 Wörter in 65 s)")
