"""DER FEUERALARM · Teil 3 (Zuschauer haben FENSTER gewählt).

Die Ampel springt auf Grün: Noah hechtet durchs offene Fenster, Ben hinterher, der Fahrer verfolgt sie. Versteck hinter
einem Altglascontainer, der Fahrer telefoniert direkt neben ihnen („Ich weiß, wo sie hinwollen“). Regel 8: „Komm ALLEIN.
Sag Ben nichts.“ Hinter der Turnhalle wartet eine Gestalt mit dem Rücken zu ihnen. Entscheidung: ALLEIN oder MIT BEN.

Lehren aus Teil 2 (deutlich schwächerer Start als Teil 1): sofort Action, die ersten Sekunden auch ohne Vorwissen
verständlich (Regel-Banner erklärt die Lage), Hinweis „Ihr habt gewählt“ kleiner und später, ca. 50 s, Beschreibung
mit „POV:“.
"""

TITLE = "DER FEUERALARM"
PART = "TEIL 3"
INTRO = "TEIL 3 · Ihr habt gewählt: FENSTER"

VOICES = {
    "noah": "A 15-year-old German teenage boy, voice recently broken but still young and light, medium pitch, slightly husky, "
            "natural and unpolished.",
    "ben": "A 14-year-old German boy with a bright, high, youthful voice, fast and expressive, a bit cheeky.",
    "sander": "A woman in her mid-forties with a low, smooth, controlled voice, polite on the surface but cold and menacing, "
              "speaking slowly and precisely like a strict teacher.",
    "pohl": "A man around sixty, the school caretaker, with a deep, raspy, warm and worn voice.",
    "papa": "A German man in his mid-forties with a warm, deep, slightly husky voice. He speaks quietly, slowly and "
            "urgently, like a father leaving a secret message for his son.",
    "fahrer": "A German man in his late thirties with a calm, deep, smooth voice. He sounds friendly and reassuring at first, "
              "but there is something cold and controlled underneath.",
}

LINES = [
    # Rückblick: Ende von Regel 7 (Papas Stimme aus Teil 2, geschnitten), Ampel springt auf Grün
    dict(id="r7", who="papa", kind="regel", n=7,
         sub="An der Ampel. Fenster hinten rechts geht auf. Raus, wenn es grün wird.",
         say="Raus, wenn es grün wird.", rot=[], emo="He speaks quietly and urgently, very clearly."),
    dict(id="t01", who="ben", sub="Grün! Noah, JETZT!", say="Grün! Noah, jetzt!", rot=["JETZT"],
         emo="He shouts in panic, urgently."),
    dict(id="t02", who="fahrer", sub="Hey! Stehen bleiben!", rot=["Stehen bleiben"],
         emo="He shouts angrily."),
    dict(id="t03", who="ben", sub="Da lang! Schnell!", rot=[],
         emo="He shouts while running, out of breath."),
    dict(id="t04", who="noah", sub="Er kommt hinterher!", rot=["hinterher"],
         emo="He shouts in panic while running, out of breath."),
    dict(id="t05", who="ben", sub="Da rein! Runter!", rot=[],
         emo="He whispers urgently, out of breath."),
    # Versteck: der Fahrer telefoniert direkt neben dem Container
    dict(id="t06", who="fahrer", sub="Sie sind weg. Keine Sorge. Ich weiß, wo sie hinwollen.", rot=["Ich weiß"],
         emo="He speaks quietly and coldly into his phone."),
    dict(id="t07", who="ben", sub="Woher weiß er das?", rot=[],
         emo="He whispers, scared."),
    dict(id="r8", who="papa", kind="regel", n=8,
         sub="Turnhalle. Hintereingang. Komm ALLEIN. Sag Ben NICHTS.",
         say="Turnhalle. Hintereingang. Komm allein. Sag Ben nichts.", rot=["ALLEIN"],
         emo="He speaks quietly and urgently."),
    dict(id="t08", who="ben", sub="Was schreibt er? Noah?", rot=[],
         emo="He whispers, suspicious."),
    dict(id="t09", who="noah", sub="Nichts. Komm, weiter.", rot=["Nichts"],
         emo="He lies quietly, nervous."),
    # Hinter der Turnhalle
    dict(id="t10", who="ben", sub="Noah… da steht jemand.", rot=["jemand"],
         emo="He whispers, frightened."),
    dict(id="t11", who="noah", sub="Papa…?", say="Papa?", rot=["Papa"],
         emo="He whispers, hopeful and scared."),
]

for _l in LINES:
    _l.setdefault("kind", "zeile")
    _l.setdefault("say", _l["sub"].replace("…?", "?").replace("…!", "!").replace("… ", ", ").replace("…", ","))

ENDKARTE = dict(frage="WAS TUST DU?",
                a=("ALLEIN HINGEHEN", "Regel 8 folgen"),
                b=("MIT BEN", "Regel 8 brechen"),
                teil2="Teil 4 entscheidet ihr.")

if __name__ == "__main__":
    for l in LINES:
        print(f'{l["id"]:4} {l["who"]:8} {l["say"]}')
    print(len(LINES), "Zeilen,", sum(len(l["say"].split()) for l in LINES), "Wörter")
