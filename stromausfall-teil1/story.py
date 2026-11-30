"""DER STROMAUSFALL · Teil 1 (neue Serie im Format „Unbekannte Nummer“).

Rezept aus Feueralarm Teil 1 (18.000 Aufrufe, Haken in der ersten Sekunde) und der Analyse eines erfolgreichen Kanals mit
demselben Format: Sekunde 0 mitten in der Lage mit einem Ausruf (kein Titel, kein Catcher-Text), Regel 1 nach ~6 s,
viele kurze Sätze ohne lange Pausen, alle 5–10 s eine neue Wendung, 5 Regeln, die Entscheidungsfrage stellt eine Figur.

Gewitter, letzte Stunde, Klasse 8b. Der Strom fällt aus, Herr Kramer schließt ab und holt Taschenlampen. Regel 1:
„Ihr seid 24. Gerade sitzen 25 im Raum.“ Mo zählt mit der Handylampe: 25 – auf dem Platz des kranken Jonas sitzt jemand
ohne Gesicht. Regel 2: „Sprich ihn NICHT an.“ Mo tut es trotzdem – alle Handys gehen aus – Licht: Mo ist weg, der Platz
auch leer. Regel 3: „Zähl noch mal.“ – 24, ohne Mo. Regel 4: „Er sieht jetzt aus wie einer von euch.“ Es klopft:
Kramer und Mo vor der Tür („Ich bin hier draußen!“). Regel 5: „Mach NICHT auf. Das ist nicht Mo.“
Entscheidung: TÜR AUFMACHEN oder ZU LASSEN.
"""

TITLE = "DER STROMAUSFALL"
PART = "TEIL 1"
INTRO = None          # Teil 1: kein Hinweis-Pille, keine Catcher-Schrift – die Szene selbst ist der Haken
CATCHER = []

VOICES = {   # Stimmen-Referenzen in tts_cache/refs/ (Leon = Noah, Mo = Ben, Sophie = Lina, Kramer = Fahrer)
    "leon": "A 15-year-old German teenage boy, voice recently broken, slightly husky, natural.",
    "mo": "A 14-year-old German boy with a bright, high, youthful voice, fast and expressive, a bit cheeky.",
    "sophie": "A 14-year-old German girl with a clear, confident voice, quick and direct.",
    "kramer": "A German man in his late thirties, a teacher, calm, deep voice.",
}

REGEL_EMO = "He reads a text message quietly to himself, tense and hushed."

LINES = [
    # Dunkles Klassenzimmer, Blitz – Sekunde 0
    dict(id="a01", who="mo", sub="Alter! Was ist mit dem Licht?!", say="Alter! Was ist mit dem Licht?", rot=["Licht"],
         emo="He shouts in shock as the lights go out."),
    dict(id="a02", who="sophie", sub="Der Strom ist weg! Überall!", rot=["Strom"],
         emo="She says it loudly and scared."),
    dict(id="a03", who="kramer", sub="Ruhe! Alle sitzen bleiben. Ich bin gleich zurück.", rot=["sitzen bleiben"],
         emo="He says it firmly from the door, leaving."),
    dict(id="a04", who="mo", sub="Hat der gerade abgeschlossen?!", say="Hat der gerade abgeschlossen?", rot=["abgeschlossen"],
         emo="He whispers in disbelief."),
    dict(id="r1", who="leon", kind="regel", n=1,
         sub="Ihr seid 24. Gerade sitzen 25 im Raum.",
         say="Regel eins. Ihr seid vierundzwanzig. Gerade sitzen fünfundzwanzig im Raum.", rot=["25"], emo=REGEL_EMO),
    dict(id="a05", who="mo", sub="Hä? Wer schreibt dir sowas?", say="Hä? Wer schreibt dir so was?", rot=[],
         emo="He whispers, confused."),
    dict(id="a06", who="leon", sub="Keine Ahnung. Unbekannte Nummer.", rot=["Unbekannte Nummer"],
         emo="He whispers, tense."),
    dict(id="a07", who="sophie", sub="Hör auf mit dem Quatsch. Zähl doch nach!", rot=["Zähl"],
         emo="She whispers, annoyed but nervous."),
    dict(id="a08", who="mo", sub="21… 22… 23… 24…", say="Einundzwanzig. Zweiundzwanzig. Dreiundzwanzig. Vierundzwanzig.",
         rot=[], emo="He counts slowly in a whisper, pointing with a phone light."),
    dict(id="a09", who="mo", sub="…25. Ganz hinten.", say="Fünfundzwanzig. Ganz hinten.", rot=["25"],
         emo="He whispers it, terrified."),
    dict(id="a10", who="sophie", sub="Das ist Jonas' Platz. Jonas ist krank!", say="Das ist der Platz von Jonas. Jonas ist krank!",
         rot=["krank"], emo="She whispers in panic."),
    dict(id="a11", who="leon", sub="Der war gerade noch leer.", rot=["leer"],
         emo="He whispers, scared."),
    dict(id="a12", who="mo", sub="Der bewegt sich nicht mal.", rot=[],
         emo="He whispers, frightened."),
    dict(id="r2", who="leon", kind="regel", n=2,
         sub="Sprich ihn NICHT an. Er weiß noch nicht, dass ihr ihn seht.",
         say="Regel zwei. Sprich ihn nicht an. Er weiß noch nicht, dass ihr ihn seht.", rot=["NICHT"], emo=REGEL_EMO),
    dict(id="a13", who="mo", sub="Ach was. Ich frag ihn einfach.", rot=[],
         emo="He whispers, trying to be brave."),
    dict(id="a14", who="leon", sub="Mo, nicht!", say="Mo, nein, nicht!", rot=["nicht"],
         emo="He whispers urgently."),
    dict(id="a15", who="mo", sub="Ey, du da hinten! Wer bist du?!", say="Ey, du da hinten! Wer bist du?", rot=["Wer bist du"],
         emo="He calls out loudly."),
    # Alle Handys gehen aus – Schwarz – Licht kommt zurück: Mo ist weg
    dict(id="a16", who="sophie", sub="Mo?! Wo ist Mo?!", say="Mo? Wo ist Mo?", rot=["Mo"],
         emo="She screams in panic."),
    dict(id="a17", who="leon", sub="Sein Platz ist leer! Und hinten auch!", rot=["leer"],
         emo="He says it in panic, out of breath."),
    dict(id="r3", who="leon", kind="regel", n=3,
         sub="Zähl noch mal.", say="Regel drei. Zähl noch mal.", rot=[], emo=REGEL_EMO),
    dict(id="a18", who="sophie", sub="…22, 23, 24.", say="Zweiundzwanzig. Dreiundzwanzig. Vierundzwanzig.", rot=[],
         emo="She counts fast in a trembling whisper."),
    dict(id="a19", who="sophie", sub="24. Ohne Mo.", say="Vierundzwanzig. Ohne Mo.", rot=["Ohne Mo"],
         emo="She whispers, horrified."),
    dict(id="a20", who="leon", sub="Dann ist er immer noch hier.", rot=["immer noch hier"],
         emo="He whispers, terrified."),
    dict(id="r4", who="leon", kind="regel", n=4,
         sub="Er sieht jetzt aus wie einer von euch.", say="Regel vier. Er sieht jetzt aus wie einer von euch.",
         rot=["einer von euch"], emo=REGEL_EMO),
    dict(id="a21", who="sophie", sub="Leon… warum guckst du mich so an?", say="Leon, warum guckst du mich so an?", rot=[],
         emo="She whispers, unsettled."),
    # Es klopft
    dict(id="a22", who="kramer", sub="Leute! Macht auf! Ich hab die Taschenlampen!", rot=["Macht auf"],
         emo="He calls through a closed door, knocking."),
    dict(id="a23", who="leon", sub="Er hat doch selbst abgeschlossen…", say="Er hat doch selbst abgeschlossen.", rot=["selbst"],
         emo="He whispers, suspicious."),
    dict(id="a24", who="mo", sub="Leon! Mach auf! Ich bin's, Mo! Ich bin hier draußen!",
         say="Leon! Mach auf! Ich bin's, Mo! Ich bin hier draußen!", rot=["hier draußen"],
         emo="He shouts through a closed door, panicking."),
    dict(id="a25", who="sophie", sub="Das ist Mo! Wie kommt der da raus?!", say="Das ist Mo! Wie kommt der da raus?",
         rot=["Wie kommt der da raus"], emo="She says it in shock."),
    dict(id="r5", who="leon", kind="regel", n=5,
         sub="Mach NICHT auf. Das ist nicht Mo.", say="Regel fünf. Mach nicht auf. Das ist nicht Mo.", rot=["NICHT"],
         emo=REGEL_EMO),
    dict(id="a26", who="mo", sub="Leon, bitte! Er ist direkt hinter mir!", rot=["hinter mir"],
         emo="He begs through a closed door, terrified."),
    dict(id="a27", who="sophie", sub="Leon… wem glaubst du?", say="Leon, wem glaubst du?", rot=["wem glaubst du"],
         emo="She whispers, scared."),
]

for _l in LINES:
    _l.setdefault("kind", "zeile")
    _l.setdefault("say", _l["sub"].replace("…?", "?").replace("…!", "!").replace("… ", ", ").replace("…", ","))

ENDKARTE = dict(frage="WAS TUST DU?",
                a=("TÜR AUFMACHEN", "Mo retten"),
                b=("ZU LASSEN", "Regel 5 folgen"),
                teil2="Teil 2 entscheidet ihr.")

if __name__ == "__main__":
    for l in LINES:
        print(f'{l["id"]:4} {l["who"]:7} {l["say"]}')
    print(len(LINES), "Zeilen,", sum(len(l["say"].split()) for l in LINES), "Wörter")
