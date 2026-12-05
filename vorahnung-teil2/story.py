"""DIE VORAHNUNG · Teil 2 (eigene Geschichte im Stil von Vorahnungs-Horror; Format „Unbekannte Nummer“).

Abstimmung zu Teil 1: LISTE ZEIGEN hat gewonnen.

Sekunde 0 (Vision): Finn sitzt vorn in Herrn Wolffs Auto. Das Auto steht auf dem Bahnübergang Kreuzbach, vorn blockiert
ein gelber Kieslaster, die Schranke knallt auf die Motorhaube, hinten steht ein Transporter. Rückwärts: Rumms. Von links
kommt ein Zug – weiß. Wirklichkeit: Finn steht noch vor der Schule, Lara will das Handy sehen (letzte Zeile aus Teil 1).
Finn zeigt allen die Liste (Abstimmung). Regel 4: Herr Wolff stirbt um 8:21 – in 15 Minuten. Wolff will die drei
heimfahren. Regel 5: Setz dich nach vorn (Lara muss nach hinten, ihr wird schlecht). Im Radio: Talbrücke gesperrt,
Umleitung über Kreuzbach – der Bahnübergang. Davor der gelbe Laster aus der Vision. Regel 6: Wenn einer hupt:
Handbremse. Der Transporter hupt, Wolff rollt an, die Lichter blinken, Finn reißt die Handbremse hoch – die Schranke
senkt sich direkt vor der Motorhaube, der Zug donnert vorbei. 8:21. Regel 7: Herr Wolff ist übersprungen, jetzt ist
Lara die Erste. Lara rennt in Panik los, unter der Schranke durch auf die Gleise. Die Schranke bleibt unten: Ein zweiter
Zug kommt von rechts. Regel 8: „Lauf NICHT zu ihr. Ruf NICHT ihren Namen.“ Entscheidung: zu Lara rennen (Regel brechen)
oder stehen bleiben (Regel befolgen). Kein Blut: der Aufprall in der Vision wird weiß geschnitten.
"""

TITLE = "DIE VORAHNUNG"
PART = "TEIL 2"
INTRO = "TEIL 2 · Ihr habt gewählt: LISTE ZEIGEN"
CATCHER = [("Er stirbt um 8:21…", (255, 255, 255)), ("…und ich weiß, wie.", (255, 59, 48))]

VOICES = {"finn": "leon", "emil": "ben", "lara": "lina", "wolff": "kramer", "radio": "radio"}   # Referenzen (refs/)

REGEL_EMO = "He reads a text message quietly to himself, tense and hushed."
UHR = {"schule": "08:06", "auto": "08:18", "bahn": "08:20", "zug": "08:21", "danach": "08:22"}   # wie Teil 1: morgens

LINES = [
    # Vision: das Auto steht auf dem Bahnübergang
    dict(id="v01", who="wolff", sub="Der Laster muss weiter! Wir stehen auf den Gleisen!", rot=["Gleisen"],
         emo="He shouts in panic, honking the horn, desperate and loud."),
    dict(id="v02", who="emil", sub="Zurück! Fahren Sie zurück! Schnell!", rot=["Zurück"],
         emo="He screams in panic, high and desperate."),
    dict(id="v03", who="lara", sub="Herr Wolff! Da kommt ein Zug!", rot=["Zug"], emo="She screams in pure terror."),
    # Wirklichkeit: vor der Schule, direkt nach Teil 1
    dict(id="w00", who="lara", sub="Finn… was steht da? Zeig her!", say="Finn, was steht da? Zeig her!", rot=["Zeig her"],
         emo="She says it scared, reaching for the phone.", reuse="../vorahnung-teil1/tts_cache/w14.wav"),
    dict(id="w01", who="finn", sub="Hier. Wir stehen alle auf der Liste. Herr Wolff zuerst.", rot=["Herr Wolff zuerst"],
         emo="He says it quietly and shaken, holding out his phone."),
    dict(id="w02", who="wolff", sub="Was soll der Mist? Hast du das geschrieben?", rot=["geschrieben"],
         emo="He says it angrily and suspiciously, but shaken."),
    dict(id="w03", who="emil", sub="Die Nummer wusste das mit dem Bus. Vorher!", rot=["Vorher"],
         emo="He says it urgently, defending his friend."),
    dict(id="r4", who="finn", kind="regel", n=4, sub="Herr Wolff stirbt um 8:21.",
         say="Regel vier. Herr Wolff stirbt um acht Uhr einundzwanzig.", rot=["8:21"], emo=REGEL_EMO),
    dict(id="w04", who="lara", sub="Das ist in fünfzehn Minuten!", rot=["fünfzehn Minuten"],
         emo="She says it shocked, staring at her phone."),
    dict(id="w05", who="wolff", sub="Schluss jetzt. Ins Auto. Ich bring euch nach Hause.", rot=["Ins Auto"],
         emo="He says it firmly, trying to stay in control, his voice tense."),
    dict(id="w06", who="finn", sub="Nein! Ich hab gesehen, wie Sie sterben!", rot=["sterben"],
         emo="He shouts desperately, his voice cracking."),
    dict(id="r5", who="finn", kind="regel", n=5, sub="Setz dich nach vorn. Neben ihn.",
         say="Regel fünf. Setz dich nach vorn. Neben ihn.", rot=["nach vorn"], emo=REGEL_EMO),
    dict(id="w07", who="lara", sub="Ich sitz vorne! Hinten wird mir schlecht!", rot=["schlecht"],
         emo="She protests, annoyed and a bit sick."),
    dict(id="w08", who="finn", sub="Heute nicht, Lara. Bitte.", rot=[], emo="He says it quietly but firmly."),
    # im Auto: Umleitung über Kreuzbach
    dict(id="f01", who="radio", kind="radio", sub="Nach dem Busunglück bleibt die Talbrücke gesperrt. Umleitung über Kreuzbach.",
         rot=["Kreuzbach"], emo="She reads the traffic news on the radio, calm and professional."),
    dict(id="w09", who="finn", sub="Kreuzbach… da ist der Bahnübergang!", say="Kreuzbach. Da ist der Bahnübergang!",
         rot=["Bahnübergang"], emo="He realizes it in horror."),
    dict(id="w10", who="wolff", sub="Es gibt keinen anderen Weg, Finn!", rot=["keinen anderen Weg"],
         emo="He says it sharply and tense, gripping the wheel."),
    dict(id="w11", who="finn", sub="Der gelbe Laster! Den hab ich gesehen!", rot=["gelbe Laster"],
         emo="He says it in growing panic, pointing ahead."),
    dict(id="r6", who="finn", kind="regel", n=6, sub="Wenn einer hupt: Handbremse.",
         say="Regel sechs. Wenn einer hupt, Handbremse.", rot=["Handbremse"], emo=REGEL_EMO),
    dict(id="w12", who="wolff", sub="Der drängelt! Ich fahr jetzt rüber!", rot=["rüber"],
         emo="He says it stressed and annoyed, starting to drive."),
    dict(id="w13", who="finn", sub="Nein! Die Schranke geht runter!", rot=["Schranke"],
         emo="He screams in panic, pulling the handbrake."),
    dict(id="w14", who="wolff", sub="Finn… du hattest recht.", say="Finn. Du hattest recht.", rot=["recht"],
         emo="He says it breathless and shaken, almost whispering."),
    dict(id="r7", who="finn", kind="regel", n=7, sub="Herr Wolff ist übersprungen. Jetzt ist Lara die Erste.",
         say="Regel sieben. Herr Wolff ist übersprungen. Jetzt ist Lara die Erste.", rot=["Lara"], emo=REGEL_EMO),
    dict(id="w15", who="lara", sub="Nein! Ich bleib nicht in diesem Auto!", rot=["nicht in diesem Auto"],
         emo="She panics, close to tears, pushing the door open."),
    dict(id="w16", who="emil", sub="Lara! Warte! Die Schranke ist noch unten!", rot=["noch unten"],
         emo="He shouts after her, alarmed."),
    dict(id="w17", who="finn", sub="Warum geht die Schranke nicht hoch?", rot=["nicht hoch"],
         emo="He asks it with growing dread."),
    dict(id="w18", who="emil", sub="Da kommt noch ein Zug! Von rechts!", rot=["noch ein Zug"],
         emo="He screams in panic."),
    dict(id="r8", who="finn", kind="regel", n=8, sub="Lauf NICHT zu ihr. Ruf NICHT ihren Namen.",
         say="Regel acht. Lauf nicht zu ihr. Ruf nicht ihren Namen.", rot=["NICHT"], emo=REGEL_EMO),
    dict(id="w19", who="emil", sub="Finn! Mach was! Der Zug kommt!", rot=["Mach was"], emo="He screams desperately."),
]

for _l in LINES:
    _l.setdefault("kind", "zeile")
    _l.setdefault("say", _l["sub"].replace("…?", "?").replace("…!", "!").replace("… ", ", ").replace("…", ","))

ENDKARTE = dict(frage="WAS TUST DU?",
                a=("ZU LARA RENNEN", "Regel brechen"),
                b=("STEHEN BLEIBEN", "Regel befolgen"),
                teil2="Teil 3 entscheidet ihr.",
                cta="Schreib's in die Kommentare!")

if __name__ == "__main__":
    for l in LINES:
        print(f'{l["id"]:4} {l["who"]:7} {l["say"]}')
    print(len(LINES), "Zeilen,", sum(len(l["say"].split()) for l in LINES), "Wörter")
