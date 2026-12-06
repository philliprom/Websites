"""DIE VORAHNUNG · Teil 4 · FINALE (eigene Geschichte im Stil von Vorahnungs-Horror; Format „Unbekannte Nummer“).

Abstimmung zu Teil 3: RANGEHEN (Zweig A) oder WEGDRÜCKEN (Zweig B). Beide Zweige sind vorbereitet; der Zweig wird mit
der Umgebungsvariable ZWEIG=A|B gewählt (ZWEIG=alle: alle Zeilen, nur für die Stimmen). Letzte Folge: alles wird
aufgelöst, am Ende steht ENDE statt einer neuen Abstimmung.

Sekunde 0 (Vision, für beide Zweige gleich): Der Fahrdraht rutscht von Wolffs Motorhaube auf die Straße. Blitz, Funken
kriechen über den Asphalt auf Finn zu. Lara schreit „Finn! Lauf! Lauf!“, Finn rennt – ein Bogen springt vom Boden
hoch – weiß. Catcher: „Emil hat überlebt…“ / „…jetzt bin ICH dran.“
Wirklichkeit, Ende von Teil 3: Finns Handy klingelt, UNBEKANNTE NUMMER.
  A (RANGEHEN): Finn nimmt ab (Lautsprecher). Am anderen Ende: seine eigene Stimme. „Hör zu, Finn. Gleich rutscht der
     Draht runter.“ Regel 12 kommt gesprochen. Lara: „Wer war das?“ – Finn: „Das… war meine Stimme.“
  B (WEGDRÜCKEN): Finn drückt weg. Sofort kommt Regel 12 als Nachricht („Wegdrücken bringt nichts.“).
     Emil: „Wer schreibt dir das?“ – Finn: „Ich weiß es nicht…“
Gemeinsam: Der Draht rutscht wirklich (Emil ruft denselben Satz wie in der Vision), schlägt auf den Asphalt, Funken
kriechen über die Straße. Lara: „Finn! Lauf! Lauf!“ – genau wie in der Vision. Finn: „Nein! Keiner rennt! Kleine
Schritte!“ Alle schieben sich mit kleinen Schritten weg (Schrittspannung: so verhält man sich wirklich bei einer
heruntergefallenen Leitung). Dann ist der Strom weg. Wolff: „Der Strom ist weg! Es ist vorbei!“
Auflösung: Regel 13: „Alle leben. Jetzt schick Regel 1 ab.“ Absender ist Finns eigene Nummer. Lara: „Finn… das ist deine
Nummer.“ Finn: „Ich war das. Die ganze Zeit.“ Er tippt Regel 1 aus Teil 1 („Steig aus. Bevor die Türen zugehen.“) und
schickt sie ab – zugestellt um 07:42, an sich selbst, vor der Busfahrt. Schwarz. ENDE.
Kein Blut: Die Vision wird vor der Berührung weiß geschnitten.
"""
import os

TITLE = "DIE VORAHNUNG"
PART = "TEIL 4 · FINALE"
ZWEIG = os.environ.get("ZWEIG", "A").strip() or "A"
WAHL = {"A": "RANGEHEN", "B": "WEGDRÜCKEN"}
INTRO = f"FINALE · Ihr habt gewählt: {WAHL.get(ZWEIG, WAHL['A'])}"
CATCHER = [("Emil hat überlebt…", (255, 255, 255)), ("…jetzt bin ICH dran.", (255, 59, 48))]

# Referenzen (tts_cache/refs/) wie Teil 1–3; „ich“ ist Finns eigene Stimme am Telefon (Zweig A)
VOICES = {"finn": "leon", "emil": "ben", "lara": "lina", "wolff": "kramer", "ich": "leon"}

REGEL_EMO = "He reads a text message quietly to himself, tense and hushed."
UHR = {"anruf": "08:23", "r12": "08:24", "r13": "08:25", "r1": "07:42"}   # Teil 3 endet um 08:23; Regel 1 kam um 07:42

ALLE = [
    # Vision: der Draht rutscht von der Motorhaube auf die Straße, Finn rennt
    dict(id="v01", who="emil", sub="Der Draht rutscht runter!", rot=["rutscht runter"], stil="schrei",
         emo="He screams in panic, pointing at the car."),
    dict(id="v02", who="lara", sub="Finn! Lauf! Lauf!", rot=["Lauf"], stil="schrei",
         emo="She screams in pure terror, shrill and desperate."),
    # A: rangehen – am Telefon ist Finns eigene Stimme
    dict(id="a01", zweig="A", who="finn", sub="Hallo…?", say="Hallo?", rot=[], stil="leise",
         emo="He answers the phone in a shaky whisper."),
    dict(id="a02", zweig="A", who="ich", sub="Hör zu, Finn. Gleich rutscht der Draht runter.", rot=["Draht"],
         stil="dringend", emo="He speaks fast and urgently over the phone, out of breath."),
    dict(id="a03", zweig="A", who="ich", kind="regel", n=12,
         sub="Wenn der Draht den Boden berührt: NICHT rennen. Kleine Schritte.",
         say="Regel zwölf. Wenn der Draht den Boden berührt, nicht rennen. Kleine Schritte.", rot=["Kleine Schritte"],
         stil="dringend", emo="He speaks fast and urgently over the phone, out of breath."),
    dict(id="a04", zweig="A", who="lara", sub="Wer war das?", rot=[], stil="leise",
         emo="She asks, scared and confused."),
    dict(id="a05", zweig="A", who="finn", sub="Das… war meine Stimme.", say="Das war meine Stimme.",
         rot=["meine Stimme"], stil="leise", emo="He whispers in shock, trembling."),
    # B: wegdrücken – die Regel kommt trotzdem
    dict(id="b01", zweig="B", who="finn", sub="Nein. Ich geh nicht ran.", rot=["nicht ran"], stil="leise",
         emo="He whispers firmly, scared but determined."),
    dict(id="b02", zweig="B", who="finn", kind="regel", n=12,
         sub="Wenn der Draht den Boden berührt: NICHT rennen. Kleine Schritte.",
         say="Regel zwölf. Wenn der Draht den Boden berührt, nicht rennen. Kleine Schritte.", rot=["Kleine Schritte"],
         stil="regel", emo=REGEL_EMO),
    dict(id="b03", zweig="B", who="emil", sub="Wer schreibt dir das?", rot=[], stil="leise",
         emo="He asks, scared and confused."),
    dict(id="b04", zweig="B", who="finn", sub="Ich weiß es nicht…", say="Ich weiß es nicht.", rot=[], stil="leise",
         emo="He whispers, scared."),
    # gemeinsam: der Draht rutscht wirklich
    dict(id="c01", who="emil", sub="Der Draht rutscht runter!", rot=["rutscht runter"], stil="schrei",
         emo="He screams in panic, pointing at the car."),
    dict(id="c02", who="lara", sub="Finn! Lauf! Lauf!", rot=["Lauf"], stil="schrei",
         emo="She screams in pure terror, shrill and desperate."),
    dict(id="c03", who="finn", sub="Nein! Keiner rennt! Kleine Schritte!", rot=["Keiner rennt"], stil="schrei",
         emo="He shouts urgently and commanding, his voice shaking."),
    dict(id="c04", who="finn", sub="Füße zusammen… kleine Schritte…", say="Füße zusammen. Kleine Schritte.",
         rot=["Füße zusammen"], stil="leise", emo="He whispers to himself, breathing hard, concentrating."),
    dict(id="c05", who="wolff", sub="Der Strom ist weg! Es ist vorbei!", rot=["vorbei"], stil="schrei",
         emo="He shouts with relief from inside the car."),
    dict(id="r13", who="finn", kind="regel", n=13, sub="Alle leben. Jetzt schick Regel 1 ab.",
         say="Regel dreizehn. Alle leben. Jetzt schick Regel eins ab.", rot=["Regel 1"], stil="regel", emo=REGEL_EMO),
    dict(id="c06", who="lara", sub="Finn… das ist deine Nummer.", say="Finn, das ist deine Nummer.",
         rot=["deine Nummer"], stil="leise", emo="She whispers in disbelief, staring at the phone."),
    dict(id="c07", who="finn", sub="Ich war das. Die ganze Zeit.", rot=["Ich war das"], stil="leise",
         emo="He whispers, realizing it, stunned."),
    dict(id="r1", who="finn", kind="regel", n=1, sub="Steig aus. Bevor die Türen zugehen.",
         say="Regel eins. Steig aus. Bevor die Türen zugehen.", rot=["Steig aus"], stil="regel", emo=REGEL_EMO),
]

for _l in ALLE:
    _l.setdefault("kind", "zeile")
    _l.setdefault("say", _l["sub"].replace("…?", "?").replace("…!", "!").replace("… ", ", ").replace("…", ","))

LINES = ALLE if ZWEIG == "alle" else [l for l in ALLE if l.get("zweig") in (None, ZWEIG)]

ENDKARTE = dict(typ="ende", titel="ENDE", text="Danke, dass ihr mitentschieden habt!",
                pille="Hattet ihr eine Vorahnung?", fuss="DIE VORAHNUNG · FINALE")

if __name__ == "__main__":
    for l in LINES:
        print(f'{l["id"]:4} {l.get("zweig", "-"):2} {l["who"]:7} {l["say"]}')
    print(len(LINES), "Zeilen,", sum(len(l["say"].split()) for l in LINES), "Wörter, Zweig", ZWEIG)
