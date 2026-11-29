"""DER FEUERALARM · Teil 4 (Zuschauer haben MIT BEN gewählt).

Catcher: „Mein Vater ist tot.“ / „Aber er steht vor mir.“ – die Gestalt dreht sich um: Papa. Er ist wütend, weil Ben
dabei ist, und behauptet, Ben gehöre zu Sander. Dann kommt Regel 9 von der unbekannten Nummer: „Das ist NICHT dein
Vater. LAUF.“ – während Papas Handy unberührt in seiner Hand liegt. Das blaue Auto biegt in die Einfahrt.
Entscheidung: PAPA (mitgehen) oder REGEL 9 (mit Ben weglaufen).

Lehren aus Teil 2/3 (bleiben bei ca. 1.000 Aufrufen hängen, Engagement der Zuschauer aber gut): Catcher in den ersten
3 Sekunden, der ohne Vorwissen funktioniert (großer Text + Auflösung des Cliffhangers), „Ihr habt gewählt“ erst danach.
"""

TITLE = "DER FEUERALARM"
PART = "TEIL 4"
INTRO = "TEIL 4 · Ihr habt gewählt: MIT BEN"
CATCHER = [("Mein Vater ist tot.", (255, 255, 255)), ("Aber er steht vor mir.", (255, 59, 48))]

VOICES = {
    "noah": "A 15-year-old German teenage boy, voice recently broken but still young and light, medium pitch, slightly husky, "
            "natural and unpolished.",
    "ben": "A 14-year-old German boy with a bright, high, youthful voice, fast and expressive, a bit cheeky.",
    "papa": "A German man in his mid-forties with a warm, deep, slightly husky voice. He speaks quietly, slowly and "
            "urgently, like a father leaving a secret message for his son.",
}

LINES = [
    dict(id="n01", who="noah", sub="Papa…?", say="Papa?", rot=["Papa"],
         emo="He whispers, stunned, his voice breaking."),
    dict(id="n02", who="noah", sub="Du… du lebst noch?!", say="Du lebst noch?", rot=["lebst"],
         emo="He whispers in disbelief, close to tears."),
    dict(id="p01", who="papa", sub="Noah. Ich hab gesagt: ALLEIN.", say="Noah. Ich hab gesagt, allein.", rot=["ALLEIN"],
         emo="He speaks quietly, cold and disappointed."),
    dict(id="b01", who="ben", sub="Noah… dein Vater ist tot. Das ist er nicht!", rot=["tot"],
         emo="He whispers in panic, scared."),
    dict(id="p02", who="papa", sub="Er gehört zu Sander. Komm mit mir. Schnell.", rot=["Sander"],
         emo="He speaks quietly and urgently, reaching out his hand."),
    dict(id="r9", who="papa", kind="regel", n=9,
         sub="Das ist NICHT dein Vater. LAUF.",
         say="Das ist nicht dein Vater. Lauf.", rot=["NICHT"],
         emo="He speaks quietly and urgently."),
    dict(id="n03", who="noah", sub="Wer… schreibt mir dann?", say="Wer schreibt mir dann?", rot=["Wer"],
         emo="He whispers, terrified and confused."),
    dict(id="p03", who="papa", sub="Komm jetzt, Noah! SCHNELL!", say="Komm jetzt, Noah! Schnell!", rot=["SCHNELL"],
         emo="He calls out urgently, loud but clear."),
    dict(id="b02", who="ben", sub="Lauf! Lauf!", rot=["Lauf"],
         emo="He shouts in panic."),
]

for _l in LINES:
    _l.setdefault("kind", "zeile")
    _l.setdefault("say", _l["sub"].replace("…?", "?").replace("…!", "!").replace("… ", ", ").replace("…", ","))

ENDKARTE = dict(frage="WEM GLAUBST DU?",
                a=("PAPA", "mit ihm gehen"),
                b=("REGEL 9", "mit Ben weglaufen"),
                teil2="Teil 5 entscheidet ihr.")

if __name__ == "__main__":
    for l in LINES:
        print(f'{l["id"]:4} {l["who"]:8} {l["say"]}')
    print(len(LINES), "Zeilen,", sum(len(l["say"].split()) for l in LINES), "Wörter")
