"""DER FEUERALARM · Teil 6 – DAS FINALE.

Zwei Fassungen, weil die Abstimmung unter Teil 5 noch läuft (VARIANTE=A: ZU POHL, VARIANTE=B: NICHT ZU POHL).
Nur der Block direkt nach „Eins.“ unterscheidet sich (gleich lang gemacht, siehe timeline.py FIX_SHARED), alles danach
ist in beiden Fassungen identisch und wird einmal gerendert.

Raum 204: Sander zählt durch die Tür bis drei. A: Noah glaubt der ersten Nachricht, Regel 18 zeigt den Weg (Tür hinter
dem Pult, wie in Teil 1). B: Noah glaubt der „Papa“-Nachricht – Regel 18 verlangt „Mach die Tür auf. Ich bin's. Papa.“,
Ben erkennt die Falle. Beide fliehen durch die Tür hinter dem Pult in Pohls Keller K3. Dort: Pohl und der ECHTE Vater,
der den Hunde-Test aus Teil 4 besteht („Wir hatten nie einen Hund.“). Auflösung: Sander hat sein Handy gehackt, jede
Nachricht mit „Papa“ war eine Falle (Teil 1 Regel 5, Teil 3 Regel 8, Teil 5 Regel 17 b). Pohl hat den Alarm gedrückt,
Ben hatte recht. Noah gibt das Handy nicht her (Abstimmung Teil 4), Lina bringt die Polizei. Letzte Nachricht: Absender
nicht mehr „Unbekannte Nummer“, sondern „PAPA“.
"""
import os

VARIANTE = os.environ.get("VARIANTE", "A").upper()
TITLE = "DER FEUERALARM"
PART = "FINALE"
WAHL = {"A": "ZU POHL", "B": "NICHT ZU POHL"}[VARIANTE]
INTRO = f"FINALE · Ihr habt gewählt: {WAHL}"
CATCHER = [("Einer lügt mich an.", (255, 255, 255)), ("Heute weiß ich, wer.", (255, 59, 48))]

VOICES = {
    "noah": "A 15-year-old German teenage boy, voice recently broken but still young and light, medium pitch, slightly husky, "
            "natural and unpolished.",
    "ben": "A 14-year-old German boy with a bright, high, youthful voice, fast and expressive, a bit cheeky.",
    "lina": "A 14-year-old German girl with a clear, confident voice, quick and direct.",
    "sander": "A woman in her mid-forties with a low, smooth, controlled voice, polite on the surface but cold and menacing, "
              "speaking slowly and precisely like a strict teacher.",
    "pohl": "A man around sixty, the school caretaker, with a deep, raspy, warm and worn voice.",
    "papa": "A German man in his mid-forties with a warm, deep, slightly husky voice. He speaks quietly, slowly and "
            "urgently, like a father leaving a secret message for his son.",
}

REGEL_EMO = "He reads a text message quietly to himself, tense and hushed."

ANFANG = [
    # Raum 204, Sanders Gesicht im Türfenster (Ende Teil 5). Catcher: Noah flüstert ab Sekunde 0.
    dict(id="c01", who="noah", kind="catcher", sub="Einer lügt mich an.", rot=[],
         emo="He whispers to himself, scared, very quietly."),
    dict(id="c02", who="noah", kind="catcher", sub="Heute weiß ich, wer.", rot=[],
         emo="He whispers, determined."),
    dict(id="s01", who="sander", sub="Noah. Ich zähle bis drei. Eins.", rot=["Eins"],
         emo="She speaks slowly and coldly through a closed door, counting."),
]

ZWEIG = {
    "A": [   # ZU POHL: Noah glaubt der ersten Nachricht
        dict(id="x1a", who="noah", sub="Wir gehen zu Pohl. Ich glaub der ersten Nachricht.", rot=["Pohl"],
             emo="He whispers, determined."),
        dict(id="x2a", who="ben", sub="Und wie? Sie steht direkt vor der Tür!", rot=["vor der Tür"],
             emo="He whispers in panic."),
        dict(id="r18a", who="noah", kind="regel", n=18,
             sub="Die Tür hinter dem Pult. Dann in den Keller.",
             say="Regel achtzehn. Die Tür hinter dem Pult. Dann in den Keller.", rot=["Keller"], emo=REGEL_EMO),
        dict(id="x4a", who="ben", sub="Wie beim ersten Mal. Los!", rot=["Los"],
             emo="He whispers urgently."),
    ],
    "B": [   # NICHT ZU POHL: Noah glaubt der „Papa“-Nachricht – und sie entlarvt sich
        dict(id="x1b", who="noah", sub="Ich glaube der zweiten Nachricht. Da steht Papa.", rot=["Papa"],
             emo="He whispers, hopeful."),
        dict(id="r18b", who="noah", kind="regel", n=18,
             sub="Mach die Tür auf. Ich bin's. Papa.",
             say="Regel achtzehn. Mach die Tür auf. Ich bin's. Papa.", rot=["Tür auf"], emo=REGEL_EMO),
        dict(id="x3b", who="ben", sub="Aufmachen?! Da steht SIE! Das ist eine Falle!", say="Aufmachen? Da steht sie! Das ist eine Falle!",
             rot=["Falle"], emo="He whispers in panic, shocked."),
        dict(id="x4b", who="noah", sub="Du hast recht. Dann zu Pohl. Hinter dem Pult!", rot=["Pohl"],
             emo="He whispers, realizing it, determined."),
    ],
}

GEMEINSAM = [
    # Flucht durch die Tür hinter dem Pult, Sander zählt weiter
    dict(id="s02", who="sander", sub="Zwei. Ich warte, Noah.", rot=["Zwei"],
         emo="She says it slowly and coldly through a closed door."),
    dict(id="s03", who="sander", sub="Drei. Ich komme rein.", rot=["Drei"],
         emo="She says it loudly and coldly, then breaks the door."),
    # Keller, Raum K3
    dict(id="p01", who="pohl", sub="Noah! Gott sei Dank. Schnell, rein!", rot=["Gott sei Dank"],
         emo="He says it relieved and urgently, opening a door."),
    dict(id="b02", who="ben", sub="Wer ist das da hinten?", rot=[],
         emo="He whispers, scared."),
    dict(id="v01", who="papa", sub="Hallo, Noah.", rot=[],
         emo="He says it softly and warmly, moved."),
    dict(id="b03", who="ben", sub="Noch einer?! Noah, pass auf!", say="Noch einer? Noah, pass auf!", rot=["Noch einer"],
         emo="He whispers in panic."),
    dict(id="n03", who="noah", sub="Wie hieß unser Hund?", rot=["Hund"],
         emo="He asks quietly, testing him, his voice shaking."),
    dict(id="v02", who="papa", sub="Wir hatten nie einen Hund. Du wolltest immer einen. Jedes Jahr zum Geburtstag.",
         rot=["nie einen Hund"], emo="He answers softly, smiling sadly."),
    dict(id="n04", who="noah", sub="Papa… du bist es wirklich.", say="Papa, du bist es wirklich.", rot=["wirklich"],
         emo="He says it close to tears, breaking."),
    dict(id="v03", who="papa", sub="Es tut mir so leid. Ich musste verschwinden. Sie durften nicht wissen, dass ich lebe.",
         rot=["dass ich lebe"], emo="He says it quietly, holding back tears."),
    dict(id="b04", who="ben", sub="Und wer hat die Regeln geschickt?", rot=["Regeln"],
         emo="He asks, confused."),
    dict(id="v04", who="papa", sub="Ich. Aber sie hat mein Handy gehackt. Jede Nachricht mit „Papa“ war von ihr.",
         say="Ich. Aber sie hat mein Handy gehackt. Jede Nachricht mit Papa war von ihr.", rot=["Papa", "von ihr"],
         emo="He explains seriously and calmly."),
    dict(id="b05", who="ben", sub="Ich hab's dir doch gesagt!", rot=["gesagt"],
         emo="He says it, half relieved, half proud."),
    dict(id="p02", who="pohl", sub="Ich habe sie sofort erkannt. Deshalb habe ich den Feueralarm gedrückt.",
         rot=["Feueralarm"], emo="He says it calmly and warmly."),
    dict(id="s04", who="sander", sub="Noah. Gib mir das Handy. Dann passiert keinem was.", rot=["Gib mir das Handy"],
         emo="She speaks sweetly and coldly through a closed door."),
    dict(id="n05", who="noah", sub="Nein. Da ist alles drauf. Jede einzelne Nachricht.", rot=["Nein"],
         emo="He says it firmly and loudly, brave."),
    dict(id="l01", who="lina", sub="Hier unten! Sie ist hier unten!", rot=["Hier unten"],
         emo="She shouts loudly from far away, calling the police."),
    dict(id="s05", who="sander", sub="Das ist noch nicht vorbei, Noah.", rot=["nicht vorbei"],
         emo="She hisses it angrily and quietly, then runs away."),
    dict(id="l02", who="lina", sub="Ich hab die Polizei gerufen. Meine Mama ist in Sicherheit.", rot=["Polizei"],
         emo="She says it out of breath, relieved."),
    dict(id="b06", who="ben", sub="Lina… du bist ja doch okay.", say="Lina, du bist ja doch okay.", rot=[],
         emo="He says it warmly, a bit embarrassed."),
    dict(id="r19", who="noah", kind="regel", n=19, absender="PAPA", titel="LETZTE NACHRICHT",
         sub="Keine Regeln mehr. Ab heute bin ich einfach da.",
         say="Keine Regeln mehr. Ab heute bin ich einfach da.", rot=[],
         emo="He reads a text message quietly, moved, almost smiling."),
]

ALLE = ANFANG + ZWEIG["A"] + ZWEIG["B"] + GEMEINSAM
LINES = ANFANG + ZWEIG[VARIANTE] + GEMEINSAM
for _l in ALLE:
    _l.setdefault("kind", "zeile")
    _l.setdefault("say", _l["sub"].replace("…?", "?").replace("…!", "!").replace("… ", ", ").replace("…", ","))

ENDKARTE = dict(typ="ende", titel="ENDE", text="Danke, dass ihr mitentschieden habt!",
                pille="Neue Serie ab Mittwoch", fuss="DER FEUERALARM · FINALE")

if __name__ == "__main__":
    for l in LINES:
        print(f'{l["id"]:5} {l["who"]:7} {l["say"]}')
    print(VARIANTE, len(LINES), "Zeilen,", sum(len(l["say"].split()) for l in LINES), "Wörter")
