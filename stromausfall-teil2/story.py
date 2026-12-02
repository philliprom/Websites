"""DER STROMAUSFALL · Teil 2 (Abstimmung unter Teil 1: TÜR AUFMACHEN / ZU LASSEN).

Zwei Fassungen (VARIANTE=A: TÜR AUFMACHEN, VARIANTE=B: ZU LASSEN). Nur der Block nach dem Einstieg unterscheidet sich
(gleich lang gemacht in timeline.py), alles danach ist identisch und wird einmal gerendert.

Einstieg (Haken, beide Fassungen): Blitz, Mos Gesicht im Türfenster („Leon! Mach endlich auf!“) – gleichzeitig klopft es
im Nebenraum hinter dem Pult („Leon… ich bin hier drin…“). Sophie: „Wenn Mo da draußen ist… wer ist dann da drin?!“
A: Leon öffnet, „Mo“ kommt rein, Kramer ist weg, Regel 6 „Zu spät. Er ist drin.“, weiße Augen: „Danke fürs Reinlassen.“
B: Tür bleibt zu, Mo bettelt, dann Stille, Regel 6 „Gut gemacht. Aber er kennt noch einen Weg rein.“, weiße Augen im
Fenster: „Schade, Leon.“ Danach (gemeinsam): Blitz, schwarz – im Nebenraum fleht der echte Mo. Regel 7: Frage, die nur
Mo kennt (Taschenrechner aus Mathe). Tür auf: „Er hat mein Gesicht genommen.“ Regel 8: „Er weiß alles, was ihr wisst.
Er ist einer von euch zweien.“ Mo gegen Sophie. „Leon… wem glaubst du?“ → Endkarte MO / SOPHIE.
"""
import os

VARIANTE = os.environ.get("VARIANTE", "A").upper()
TITLE = "DER STROMAUSFALL"
PART = "TEIL 2"
WAHL = {"A": "TÜR AUFMACHEN", "B": "ZU LASSEN"}[VARIANTE]
INTRO = f"TEIL 2 · Ihr habt gewählt: {WAHL}"
CATCHER = [("Mo steht vor der Tür.", (255, 255, 255)), ("Wer ist dann da drin?", (255, 59, 48))]

VOICES = {
    "leon": "A 15-year-old German teenage boy, voice recently broken, slightly husky, natural.",
    "mo": "A 14-year-old German boy with a bright, high, youthful voice, fast and expressive, a bit cheeky.",
    "sophie": "A 14-year-old German girl with a clear, confident voice, quick and direct.",
}

REGEL_EMO = "He reads a text message quietly to himself, tense and hushed."

ANFANG = [
    dict(id="c01", who="mo", sub="Leon! Mach endlich auf!", rot=["Mach endlich auf"],
         emo="He shouts in panic through a closed door, banging on it."),
    dict(id="c02", who="mo", sub="Leon… ich bin hier drin…", say="Leon, ich bin hier drin.", rot=["hier drin"],
         emo="He calls weakly from behind a closed door, scared."),
    dict(id="c03", who="sophie", sub="Wenn Mo da draußen ist… wer ist dann da drin?!",
         say="Wenn Mo da draußen ist, wer ist dann da drin?", rot=["da drin"], emo="She whispers in shock."),
]

ZWEIG = {
    "A": [   # TÜR AUFMACHEN
        dict(id="xa1", who="leon", sub="Er ist mein bester Freund. Ich mach auf.", rot=["Ich mach auf"],
             emo="He says it determined but scared."),
        dict(id="xa2", who="mo", sub="Danke… Danke, Leon!", say="Danke! Danke, Leon!", rot=[],
             emo="He says it out of breath, relieved."),
        dict(id="xa3", who="leon", sub="Und wo ist Herr Kramer?", rot=["Kramer"],
             emo="He whispers, confused, looking into a dark corridor."),
        dict(id="r6a", who="leon", kind="regel", n=6, sub="Zu spät. Er ist drin.",
             say="Regel sechs. Zu spät. Er ist drin.", rot=["Er ist drin"], emo=REGEL_EMO),
        dict(id="xa4", who="mo", fake=True, sub="Danke fürs Reinlassen, Leon.", rot=["Reinlassen"],
             emo="He says it slowly and calmly, cold and creepy."),
    ],
    "B": [   # ZU LASSEN
        dict(id="xb1", who="leon", sub="Nein. Die Tür bleibt zu. Regel fünf.", rot=["bleibt zu"],
             emo="He says it firmly, scared."),
        dict(id="xb2", who="mo", sub="Leon, bitte! Er kommt!", rot=["Er kommt"],
             emo="He begs in panic through a closed door."),
        dict(id="xb3", who="sophie", sub="Warum ist er auf einmal so still?", rot=["still"],
             emo="She whispers, scared."),
        dict(id="r6b", who="leon", kind="regel", n=6, sub="Gut gemacht. Aber er kennt noch einen Weg rein.",
             say="Regel sechs. Gut gemacht. Aber er kennt noch einen Weg rein.", rot=["einen Weg rein"], emo=REGEL_EMO),
        dict(id="xb4", who="mo", fake=True, sub="Schade, Leon.", say="Schade. Schade, Leon.", rot=["Schade"],
             emo="He says it slowly and coldly, creepy."),
    ],
}

GEMEINSAM = [
    dict(id="g01", who="sophie", sub="Hörst du das? Es kommt von da drin!", rot=["da drin"],
         emo="She whispers in panic."),
    dict(id="g02", who="mo", sub="Leon, bitte. Mach auf. Ich bin's wirklich.", rot=["wirklich"],
         emo="He begs weakly from behind a closed door."),
    dict(id="r7", who="leon", kind="regel", n=7, sub="Stell ihm eine Frage, die nur Mo kennt.",
         say="Regel sieben. Stell ihm eine Frage, die nur Mo kennt.", rot=["nur Mo"], emo=REGEL_EMO),
    dict(id="g03", who="leon", sub="Was hab ich dir gestern in Mathe geliehen?", rot=["Mathe"],
         emo="He asks quietly, testing him, his voice shaking."),
    dict(id="g04", who="mo", sub="Deinen Taschenrechner. Und du willst ihn immer noch zurück.", rot=["Taschenrechner"],
         emo="He answers quickly from behind a door, almost laughing with relief."),
    dict(id="g05", who="leon", sub="Das ist er. Das ist Mo.", rot=["Das ist Mo"],
         emo="He whispers, relieved."),
    dict(id="g06", who="mo", sub="Er hat mich hier reingezogen. Er hat mein Gesicht genommen.", rot=["mein Gesicht"],
         emo="He says it shaking and scared, out of breath."),
    dict(id="g07", who="sophie", sub="Und wo ist er jetzt?", rot=["wo"], emo="She whispers, terrified."),
    dict(id="r8", who="leon", kind="regel", n=8, sub="Er weiß alles, was ihr wisst. Er ist einer von euch zweien.",
         say="Regel acht. Er weiß alles, was ihr wisst. Er ist einer von euch zweien.", rot=["einer von euch zweien"],
         emo=REGEL_EMO),
    dict(id="g08", who="mo", sub="Leon… sie hat dich die ganze Zeit so komisch angeguckt!",
         say="Leon, sie hat dich die ganze Zeit so komisch angeguckt!", rot=["komisch angeguckt"],
         emo="He says it suspiciously, pointing at her."),
    dict(id="g09", who="sophie", sub="Ich?! Er kam gerade aus dem dunklen Nebenraum, Leon!",
         say="Ich? Er kam gerade aus dem dunklen Nebenraum, Leon!", rot=["Nebenraum"], emo="She says it upset and scared."),
    dict(id="g10", who="sophie", sub="Leon… wem glaubst du?", say="Leon, wem glaubst du?", rot=["wem glaubst du"],
         emo="She whispers, scared."),
]

ALLE = ANFANG + ZWEIG["A"] + ZWEIG["B"] + GEMEINSAM
LINES = ANFANG + ZWEIG[VARIANTE] + GEMEINSAM
for _l in ALLE:
    _l.setdefault("kind", "zeile")
    _l.setdefault("say", _l["sub"].replace("…?", "?").replace("…!", "!").replace("… ", ", ").replace("…", ","))

ENDKARTE = dict(frage="WEM GLAUBST DU?",
                a=("MO", "kam aus dem Nebenraum"),
                b=("SOPHIE", "hat dich angestarrt"),
                teil2="Teil 3 entscheidet ihr.",
                cta="Schreib's in die Kommentare!")

if __name__ == "__main__":
    for l in LINES:
        print(f'{l["id"]:4} {l["who"]:7} {l["say"]}')
    print(VARIANTE, len(LINES), "Zeilen,", sum(len(l["say"].split()) for l in LINES), "Wörter")
