"""DIE VORAHNUNG · Teil 1 (neue Serie, eigene Geschichte im Stil von Vorahnungs-Horror; Format „Unbekannte Nummer“).

Klassenfahrt. Sekunde 0: Finn (POV) sitzt vorn im fahrenden Reisebus auf einer hohen Brücke. Beim Laster vor ihnen reißt
ein Gurt, Rohre rollen auf die Fahrbahn, der Bus durchbricht das Geländer – schwarz. Finn wacht auf: Der Bus steht noch
vor der Schule, „ABFAHRT IN 0:45“, Lara sagt denselben Satz wie in der Vision. Regel 1 (unbekannte Nummer): „Steig aus.
Bevor die Türen zugehen.“ Finn rastet aus, fliegt raus, Emil, Lara und Herr Wolff steigen mit aus, der Bus fährt ohne
sie. 12 Minuten später: Der Bus ist von der Brücke gestürzt. Regel 2: „Ihr hättet heute sterben sollen. Jetzt holt er
euch. In der richtigen Reihenfolge.“ Regel 3: „Erst Herr Wolff. Dann Lara. Dann Emil. Dann du.“
Entscheidung: LISTE ZEIGEN oder GEHEIM HALTEN. Kein Blut: der Absturz wird schwarz geschnitten.
"""

TITLE = "DIE VORAHNUNG"
PART = "TEIL 1"
INTRO = None
CATCHER = []

VOICES = {"finn": "leon", "emil": "ben", "lara": "lina", "wolff": "kramer", "fahrer": "fahrer"}   # Referenzen (refs/)

REGEL_EMO = "He reads a text message quietly to himself, tense and hushed."

LINES = [
    # Vision: Bus auf der Brücke
    dict(id="v01", who="emil", sub="Alter, guck mal runter! Das sind locker 50 Meter!",
         say="Alter, guck mal runter! Das sind locker fünfzig Meter!", rot=["50 Meter"], emo="He says it excited, loud."),
    dict(id="v02", who="lara", sub="Hör auf! Mir ist eh schon schlecht.", rot=["schlecht"],
         emo="She says it annoyed and a bit sick."),
    dict(id="v03", who="emil", sub="Guck mal, beim Laster da vorne ist ein Gurt locker.", rot=["Gurt locker"],
         emo="He says it curiously, pointing ahead."),
    dict(id="v04", who="fahrer", sub="Festhalten! Alle festhalten!", rot=["Festhalten"],
         emo="He shouts in panic, braking hard."),
    dict(id="v05", who="lara", sub="Finn! Nein! Nein!", rot=["Nein"], emo="She screams in panic."),
    # Wirklichkeit: der Bus steht noch vor der Schule
    dict(id="w01", who="emil", sub="Finn? Alter, alles okay? Du hast geschrien.", rot=["geschrien"],
         emo="He asks worried, quietly."),
    dict(id="w02", who="finn", sub="Ich hab gesehen, wie wir von der Brücke stürzen.", rot=["Brücke"],
         emo="He whispers, out of breath and shocked."),
    dict(id="w03", who="lara", sub="Hör auf! Mir ist eh schon schlecht.", rot=["schlecht"],
         emo="She says it annoyed and a bit sick."),
    dict(id="r1", who="finn", kind="regel", n=1, sub="Steig aus. Bevor die Türen zugehen.",
         say="Regel eins. Steig aus. Bevor die Türen zugehen.", rot=["Steig aus"], emo=REGEL_EMO),
    dict(id="w04", who="finn", sub="Alle raus hier! Der Bus stürzt von der Brücke!", rot=["Alle raus"],
         emo="He shouts in panic, standing up."),
    dict(id="w05", who="wolff", sub="Finn! Setz dich sofort hin!", rot=["sofort"], emo="He says it strictly and loudly."),
    dict(id="w06", who="finn", sub="Bitte! Der Laster, der Gurt, die Brücke! Ich hab's gesehen!", rot=["Ich hab's gesehen"],
         emo="He begs desperately."),
    dict(id="w07", who="wolff", sub="Raus. Wir zwei klären das draußen. Der Rest fährt.", rot=["Raus"],
         emo="He says it firmly and annoyed."),
    dict(id="w08", who="emil", sub="Ich lass dich nicht allein, Alter.", rot=["nicht allein"], emo="He says it loyally."),
    dict(id="w09", who="lara", sub="Ich komm auch mit. Mir ist eh schlecht.", rot=[], emo="She says it quietly."),
    dict(id="w10", who="emil", sub="Super. Jetzt sind wir die Idioten.", rot=["Idioten"],
         emo="He says it sarcastically, watching the bus leave."),
    # 12 Minuten später
    dict(id="w11", who="wolff", sub="Was? Der Bus ist… von der Brücke gestürzt?", say="Was? Der Bus ist von der Brücke gestürzt?",
         rot=["von der Brücke gestürzt"], emo="He says it into his phone, shocked, his voice breaking."),
    dict(id="w12", who="lara", sub="Finn… woher wusstest du das?", say="Finn, woher wusstest du das?", rot=["woher"],
         emo="She whispers, scared."),
    dict(id="r2", who="finn", kind="regel", n=2, sub="Ihr hättet heute sterben sollen. Jetzt holt er euch. In der richtigen Reihenfolge.",
         say="Regel zwei. Ihr hättet heute sterben sollen. Jetzt holt er euch. In der richtigen Reihenfolge.",
         rot=["sterben", "Reihenfolge"], emo=REGEL_EMO),
    dict(id="w13", who="emil", sub="Wer ist „er“? Und welche Reihenfolge?", say="Wer ist er? Und welche Reihenfolge?",
         rot=["welche Reihenfolge"], emo="He asks nervously."),
    dict(id="r3", who="finn", kind="regel", n=3, sub="Erst Herr Wolff. Dann Lara. Dann Emil. Dann du.",
         say="Regel drei. Erst Herr Wolff. Dann Lara. Dann Emil. Dann du.", rot=["Herr Wolff"], emo=REGEL_EMO),
    dict(id="w14", who="lara", sub="Finn… was steht da? Zeig her!", say="Finn, was steht da? Zeig her!", rot=["Zeig her"],
         emo="She says it scared, reaching for the phone."),
]

for _l in LINES:
    _l.setdefault("kind", "zeile")
    _l.setdefault("say", _l["sub"].replace("…?", "?").replace("…!", "!").replace("… ", ", ").replace("…", ","))

ENDKARTE = dict(frage="WAS TUST DU?",
                a=("LISTE ZEIGEN", "alle warnen"),
                b=("GEHEIM HALTEN", "keine Panik machen"),
                teil2="Teil 2 entscheidet ihr.",
                cta="Schreib's in die Kommentare!")

if __name__ == "__main__":
    for l in LINES:
        print(f'{l["id"]:4} {l["who"]:7} {l["say"]}')
    print(len(LINES), "Zeilen,", sum(len(l["say"].split()) for l in LINES), "Wörter")
