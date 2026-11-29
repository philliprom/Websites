"""DER FEUERALARM · Teil 5 „Zwei Nachrichten“ (Zuschauer haben BEHALTEN gewählt). Vorletzte Folge.

Catcher: „Er sieht aus wie Papa.“ / „Und er sucht mich.“ – Noah liegt hinter der Matte im Geräteraum, Lina will das
Handy, Noah behält es. Das Handy vibriert laut (Regel 14: Notausgang), der falsche Papa reißt die Matte weg. Flucht durch
den Notausgang zurück in die leere Schule (Flur mit Alarm-Blitzlichtern wie in Teil 1). Regel 15: „Sie liest alles mit.“
– deshalb wussten die immer, wo sie sind. Sander tritt aus Raum 205: „Du bist zu spät zum Unterricht.“ Lina gesteht, dass
Sander ihre Mama bedroht. Regel 16 schickt Noah und Ben in Raum 204 (Klassenzimmer aus Teil 1): Schlüssel K3 unter dem
Pult. Durchsage von Pohl: „Ich hab deinen Vater gefunden.“ Dann kommen ZWEI Nachrichten gleichzeitig: Regel 17 „Geh zu
Pohl.“ und Regel 17 „Geh NICHT zu Pohl. Ich bin's. Papa.“ Sander rüttelt an der Tür. Entscheidung fürs Finale.

Hinweis zum Mitraten: Die Fallen haben immer mit „Papa“ unterschrieben (Teil 1 Regel 5, Teil 3 Regel 8, jetzt 17 b).
"""

TITLE = "DER FEUERALARM"
PART = "TEIL 5"
INTRO = "TEIL 5 · Ihr habt gewählt: BEHALTEN"
CATCHER = [("Er sieht aus wie Papa.", (255, 255, 255)), ("Und er sucht mich.", (255, 59, 48))]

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

LINES = [
    # Geräteraum, hinter der schrägen Matte (Catcher: Noah flüstert ab Sekunde 0)
    dict(id="c01", who="noah", kind="catcher", sub="Er sieht aus wie Papa.", rot=[],
         emo="He whispers to himself, terrified, very quietly."),
    dict(id="c02", who="noah", kind="catcher", sub="Und er sucht mich.", rot=[],
         emo="He whispers, his voice trembling."),
    dict(id="p01", who="papa", sub="Noah… ich weiß, dass du hier bist.", say="Noah, ich weiß, dass du hier bist.",
         rot=["ich weiß"], emo="He calls softly and sweetly, creepy, searching the room."),
    dict(id="l01", who="lina", sub="Gib mir das Handy! Schnell!", rot=["Gib mir das Handy"],
         emo="She whispers urgently and desperately."),
    dict(id="n01", who="noah", sub="Nein. Niemals.", rot=["Niemals"],
         emo="He whispers firmly."),
    dict(id="r14", who="noah", kind="regel", n=14,
         sub="Notausgang links. Ich hab ihn geöffnet.",
         say="Regel vierzehn. Notausgang links. Ich hab ihn geöffnet.", rot=["Notausgang"], emo=REGEL_EMO),
    dict(id="p02", who="papa", sub="Da bist du ja.", rot=[],
         emo="He says it calmly and coldly, almost amused, right in front of them."),
    dict(id="b01", who="ben", sub="Weg hier, Noah! Los!", rot=[],
         emo="He shouts in panic."),
    # Zurück im Schulflur (2. Stock, Alarm-Blitzlichter wie in Teil 1, alle sind draußen)
    dict(id="b02", who="ben", sub="Wir sind wieder in der Schule!", rot=["Schule"],
         emo="He says it out of breath, surprised."),
    dict(id="r15", who="noah", kind="regel", n=15,
         sub="Sie liest ALLES mit, was ich dir schreibe.",
         say="Regel fünfzehn. Sie liest alles mit, was ich dir schreibe.", rot=["ALLES"], emo=REGEL_EMO),
    dict(id="b03", who="ben", sub="Deshalb wussten die immer, wo wir sind!", rot=["immer"],
         emo="He whispers in shock, realizing it."),
    dict(id="s01", who="sander", sub="Noah. Du bist zu spät zum Unterricht.", rot=["zu spät"],
         emo="She says it slowly and coldly, like a strict teacher, from the end of the corridor."),
    dict(id="l02", who="lina", sub="Es tut mir leid, Noah! Sie hat gesagt, sonst passiert meiner Mama was!",
         rot=["meiner Mama"], emo="She says it in tears, scared and guilty."),
    dict(id="s02", who="sander", sub="Lina. Du hattest nur eine Aufgabe.", rot=["eine Aufgabe"],
         emo="She says it coldly and disappointed, like a strict teacher."),
    dict(id="r16", who="noah", kind="regel", n=16,
         sub="Raum 204. Unter dem Pult liegt ein Schlüssel.",
         say="Regel sechzehn. Raum zwei null vier. Unter dem Pult liegt ein Schlüssel.", rot=["Schlüssel"], emo=REGEL_EMO),
    dict(id="b04", who="ben", sub="Unser Klassenzimmer?!", say="Unser Klassenzimmer?", rot=["Klassenzimmer"],
         emo="He asks in shock while starting to run."),
    # Raum 204 (leer, alle stehen draußen auf dem Sammelplatz)
    dict(id="b05", who="ben", sub="Stuhl unter die Klinke! Schnell!", rot=[],
         emo="He says it fast and out of breath, panicking."),
    dict(id="n02", who="noah", sub="Hier! Ein Schlüssel. K3.", say="Hier! Ein Schlüssel. Ka drei.", rot=["K3"],
         emo="He says it out of breath, excited."),
    dict(id="b06", who="ben", sub="K3? Das ist Pohls Raum im Keller!", say="Ka drei? Das ist Pohls Raum im Keller!",
         rot=["Pohls Raum"], emo="He says it surprised and fast."),
    dict(id="d01", who="pohl", sub="Noah. Hier spricht Herr Pohl, der Hausmeister. Komm in den Keller. Ich hab deinen Vater gefunden.",
         rot=["deinen Vater"], emo="He speaks over a school loudspeaker, calm, urgent and warm."),
    dict(id="r17a", who="noah", kind="regel", n=17,
         sub="Geh zu Pohl. Er ist auf deiner Seite.",
         say="Regel siebzehn. Geh zu Pohl. Er ist auf deiner Seite.", rot=[], emo=REGEL_EMO),
    dict(id="r17b", who="noah", kind="regel", n=17,
         sub="Geh NICHT zu Pohl. Ich bin's. Papa.",
         say="Noch eine Regel siebzehn. Geh nicht zu Pohl. Ich bin's. Papa.", rot=["NICHT"],
         emo="He reads a second message, confused and shocked."),
    dict(id="b07", who="ben", sub="Zweimal Regel 17?! Da schreiben zwei Leute!",
         say="Zweimal Regel siebzehn? Da schreiben zwei Leute!", rot=["zwei Leute"],
         emo="He whispers in shock, realizing it."),
    dict(id="n03", who="noah", sub="Und einer davon lügt.", rot=["lügt"],
         emo="He whispers, scared and serious."),
    dict(id="s03", who="sander", sub="Noah? Mach auf. Ich will doch nur reden.", rot=["nur reden"],
         emo="She speaks sweetly and softly through a closed door, menacing."),
]

for _l in LINES:
    _l.setdefault("kind", "zeile")
    _l.setdefault("say", _l["sub"].replace("…?", "?").replace("…!", "!").replace("… ", ", ").replace("…", ","))

ENDKARTE = dict(frage="WEM GLAUBST DU?",
                a=("ZU POHL", "1. Nachricht glauben"),
                b=("NICHT ZU POHL", "2. Nachricht glauben"),
                teil2="Das FINALE entscheidet ihr.")

if __name__ == "__main__":
    for l in LINES:
        print(f'{l["id"]:5} {l["who"]:7} {l["say"]}')
    print(len(LINES), "Zeilen,", sum(len(l["say"].split()) for l in LINES), "Wörter")
