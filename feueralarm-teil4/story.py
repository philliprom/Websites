"""DER FEUERALARM · Teil 4 „Die Turnhalle“ (Zuschauer haben MIT BEN gewählt). Neu gebaut nach dem Rezept von Teil 1.

Catcher: „Mein Vater ist tot.“ / „Aber er steht vor mir.“ – die Gestalt dreht sich um: Papa. Das blaue Auto kommt,
alle flüchten in die dunkle Turnhalle. Fünf Regeln im 15–20-s-Takt (Noah liest sie vor, wie in Teil 1):
9 „Das ist NICHT dein Vater.“ – 10 „Frag ihn nach eurem Hund.“ – „Bruno.“ – 11 „Ihr hattet NIE einen Hund. LAUF.“ –
Sander über die Hallenlautsprecher – 12 „Geräteraum. Unter die Matten.“ – Lina liegt schon dort: „Gib mir dein Handy.“ –
13 „Gib Lina NICHT dein Handy.“ Entscheidung: HANDY GEBEN oder BEHALTEN.

Warum neu: Teil 1 (130 s, 5 Regeln, Schule, 7 Sprecher, 33 Einstellungen) hatte 12.800 Aufrufe, die Fortsetzungen wurden
jedes Mal halb so lang und dünner (Teil 4 alt: 27 s, 1 Regel, 1 Ort) und blieben bei ~1.000 hängen.
"""

TITLE = "DER FEUERALARM"
PART = "TEIL 4"
INTRO = "TEIL 4 · Ihr habt gewählt: MIT BEN"
CATCHER = [("Mein Vater ist tot.", (255, 255, 255)), ("Aber er steht vor mir.", (255, 59, 48))]

VOICES = {
    "noah": "A 15-year-old German teenage boy, voice recently broken but still young and light, medium pitch, slightly husky, "
            "natural and unpolished.",
    "ben": "A 14-year-old German boy with a bright, high, youthful voice, fast and expressive, a bit cheeky.",
    "lina": "A 14-year-old German girl with a clear, confident voice, quick and direct.",
    "sander": "A woman in her mid-forties with a low, smooth, controlled voice, polite on the surface but cold and menacing, "
              "speaking slowly and precisely like a strict teacher.",
    "papa": "A German man in his mid-forties with a warm, deep, slightly husky voice. He speaks quietly, slowly and "
            "urgently, like a father leaving a secret message for his son.",
}

REGEL_EMO = "He reads a text message quietly to himself, tense and hushed."

LINES = [
    # Hinter der Turnhalle (Catcher): Noah flüstert den Catcher-Text selbst – Stimme ab der ersten Sekunde
    dict(id="c01", who="noah", kind="catcher", sub="Mein Vater ist tot.", rot=[],
         emo="He whispers to himself in shock, slowly, his voice trembling."),
    dict(id="c02", who="noah", kind="catcher", sub="Aber er steht vor mir.", rot=[],
         emo="He whispers in disbelief, almost breaking."),
    dict(id="n02", who="noah", sub="Du… du lebst noch?!", say="Du lebst noch?", rot=["lebst"],
         emo="He whispers in disbelief, close to tears."),
    dict(id="p01", who="papa", sub="Noah. Ich hab gesagt: ALLEIN.", say="Noah. Ich hab gesagt, allein.", rot=["ALLEIN"],
         emo="He speaks quietly, cold and disappointed."),
    dict(id="b01", who="ben", sub="Noah… dein Vater ist tot. Das ist er nicht!", rot=["tot"],
         emo="He whispers in panic, scared."),
    dict(id="p02", who="papa", sub="Sie haben uns gefunden. Rein da! Schnell!", rot=["gefunden"],
         emo="He speaks urgently and fast, pushing them inside."),
    # In der dunklen Turnhalle
    dict(id="p03", who="papa", sub="Hier drin sind wir sicher. Für ein paar Minuten.", rot=[],
         emo="He speaks out of breath, calm again, reassuring."),
    dict(id="r9", who="noah", kind="regel", n=9,
         sub="Das ist NICHT dein Vater. Bleib weg von ihm.",
         say="Regel neun. Das ist nicht dein Vater. Bleib weg von ihm.", rot=["NICHT"], emo=REGEL_EMO),
    dict(id="b02", who="ben", sub="Was steht da? Zeig her.", rot=[],
         emo="He whispers urgently."),
    dict(id="b03", who="ben", sub="Nicht dein Vater?! Ich hab's dir doch gesagt!", rot=["Nicht dein Vater"],
         emo="He whispers, angry and scared."),
    dict(id="p04", who="papa", sub="Wer schreibt dir da, Noah? Gib mir dein Handy.", rot=["Gib mir dein Handy"],
         emo="He asks calmly but firmly, reaching out his hand."),
    dict(id="n03", who="noah", sub="Gleich. Ich muss erst was wissen.", rot=[],
         emo="He answers nervously, stalling for time."),
    dict(id="r10", who="noah", kind="regel", n=10,
         sub="Frag ihn nach eurem Hund.",
         say="Regel zehn. Frag ihn nach eurem Hund.", rot=["Hund"], emo=REGEL_EMO),
    dict(id="n04", who="noah", sub="Papa… wie hieß unser Hund?", say="Papa, wie hieß unser Hund?", rot=["Hund"],
         emo="He asks quietly, testing him, his voice shaking."),
    dict(id="p05", who="papa", sub="Bruno. Warum fragst du?", rot=["Bruno"],
         emo="He answers warmly and smiling, without hesitation."),
    dict(id="r11", who="noah", kind="regel", n=11,
         sub="Ihr hattet NIE einen Hund. LAUF.",
         say="Regel elf. Ihr hattet nie einen Hund. Lauf.", rot=["NIE"], emo=REGEL_EMO),
    dict(id="p06", who="papa", sub="Schade. Du warst fast so weit.", rot=["Schade"],
         emo="He says it slowly, cold and menacing, the warmth is gone."),
    dict(id="b05", who="ben", sub="Lauf! Lauf!", rot=["Lauf"],
         emo="He shouts in panic."),
    dict(id="s01", who="sander", sub="Noah. Alle Türen sind abgeschlossen. Du kommst hier nicht raus.",
         rot=["abgeschlossen"], emo="She speaks calmly and coldly over a loudspeaker."),
    dict(id="r12", who="noah", kind="regel", n=12,
         sub="Geräteraum. Unter die Matten. Kein Laut.",
         say="Regel zwölf. Geräteraum. Unter die Matten. Kein Laut.", rot=["Kein Laut"], emo=REGEL_EMO),
    # Unter den Matten im Geräteraum
    dict(id="p07", who="papa", sub="Noah… komm raus. Papa ist doch da.", say="Noah, komm raus. Papa ist doch da.",
         rot=["Papa ist doch da"], emo="He calls softly and sweetly, like luring a child, creepy."),
    dict(id="l01", who="lina", sub="Psst! Nicht bewegen.", rot=[],
         emo="She whispers very quietly and urgently."),
    dict(id="b06", who="ben", sub="Lina?! Was machst du hier?", rot=["Lina"],
         emo="He whispers in shock."),
    dict(id="l02", who="lina", sub="Gib mir dein Handy, Noah. Sonst findet er uns.", rot=["findet er uns"],
         emo="She whispers urgently and convincingly."),
    dict(id="r13", who="noah", kind="regel", n=13,
         sub="Gib Lina auf KEINEN Fall dein Handy.",
         say="Regel dreizehn. Gib Lina auf keinen Fall dein Handy.", rot=["KEINEN"], emo=REGEL_EMO),
]

for _l in LINES:
    _l.setdefault("kind", "zeile")
    _l.setdefault("say", _l["sub"].replace("…?", "?").replace("…!", "!").replace("… ", ", ").replace("…", ","))

ENDKARTE = dict(frage="WAS TUST DU?",
                a=("HANDY GEBEN", "Lina vertrauen"),
                b=("BEHALTEN", "Regel 13 folgen"),
                teil2="Teil 5 entscheidet ihr.")

if __name__ == "__main__":
    for l in LINES:
        print(f'{l["id"]:4} {l["who"]:8} {l["say"]}')
    print(len(LINES), "Zeilen,", sum(len(l["say"].split()) for l in LINES), "Wörter")
