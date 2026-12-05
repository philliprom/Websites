"""DIE VORAHNUNG · Teil 3 (eigene Geschichte im Stil von Vorahnungs-Horror; Format „Unbekannte Nummer“).

Abstimmung zu Teil 2: ZU LARA RENNEN (Zweig A) oder STEHEN BLEIBEN (Zweig B). Beide Zweige sind vorbereitet; der
Zweig wird mit der Umgebungsvariable ZWEIG=A|B gewählt (ZWEIG=alle: alle Zeilen, nur für die Stimmen).

Sekunde 0 (Vision, für beide Zweige gleich): Zug 2 bremst mit Funken durch den Bahnübergang, der Stromabnehmer reißt
den Fahrdraht ab: Lichtbogen, der Draht peitscht herunter auf die Schranke – Emil hält sich mit beiden Händen daran
fest. Funken laufen über den Schrankenbaum – weiß. Catcher: „Lara hat überlebt… aber jetzt ist Emil dran.“
Wirklichkeit, Ende von Teil 2: Lara steckt im Gleis, Zug 2 kommt.
  A: Finn bricht Regel 8, rennt los und ruft ihren Namen, reißt ihren Fuß aus dem Schuh, beide werfen sich zurück auf
     die Straßenseite. Regel 9: „Du hast Regel 8 gebrochen. Dafür zahlt Emil.“
  B: Finn bleibt stehen („Ich darf nicht zu ihr…“), Emil rennt an ihm vorbei („Dann geh ich!“) und rettet Lara.
     Regel 9: „Emil hat für dich die Regel gebrochen. Jetzt ist er dran.“
Gemeinsam: Der Zug kommt hinter dem Übergang zum Stehen, der beschädigte Fahrdraht knistert und hängt durch. Emil
lehnt erschöpft mit beiden Händen auf der Schranke. Finn erkennt die Vision. Regel 10: „Wenn der Draht reißt: Fass
NICHTS aus Metall an.“ Der Draht reißt, Finn reißt Emil an der Kapuze zurück, der Draht schlägt auf die Schranke
(Funken, die Lampen platzen) und liegt quer über Wolffs Motorhaube: „Bleiben Sie im Auto!“. Regel 11: „Emil ist
übersprungen. Jetzt bist DU dran.“ Dann klingelt Finns Handy: UNBEKANNTE NUMMER ruft an.
Entscheidung fürs Finale: RANGEHEN oder WEGDRÜCKEN. Kein Blut: Die Vision wird vor der Berührung weiß geschnitten.
"""
import os

TITLE = "DIE VORAHNUNG"
PART = "TEIL 3"
ZWEIG = os.environ.get("ZWEIG", "A").strip() or "A"
WAHL = {"A": "ZU LARA RENNEN", "B": "STEHEN BLEIBEN"}
INTRO = f"TEIL 3 · Ihr habt gewählt: {WAHL.get(ZWEIG, WAHL['A'])}"
CATCHER = [("Lara hat überlebt…", (255, 255, 255)), ("…aber jetzt ist Emil dran.", (255, 59, 48))]

VOICES = {"finn": "leon", "emil": "ben", "lara": "lina", "wolff": "kramer"}   # Referenzen (refs/) wie Teil 1 und 2

REGEL_EMO = "He reads a text message quietly to himself, tense and hushed."
UHR = {"bahn": "08:22", "danach": "08:23"}   # Teil 2 endet um 08:22

ALLE = [
    # Vision: der Fahrdraht reißt und fällt auf die Schranke, an der Emil sich festhält
    dict(id="v01", who="lara", sub="Emil! Der Draht!", rot=["Draht"], emo="She screams in pure terror, shrill and desperate."),
    dict(id="v02", who="emil", sub="Finn! Hilf mir!", rot=["Hilf mir"], emo="He screams in sheer panic, very loud and shrill."),
    dict(id="v03", who="finn", sub="Emil! Nein!", rot=["Nein"],
         emo="He screams at the top of his lungs, desperate, his voice breaking."),
    # Wirklichkeit: Ende von Teil 2, Zug 2 kommt auf Lara zu
    dict(id="a01", zweig="A", who="finn", sub="Lara! Halt still! Ich komme!", rot=["Ich komme"],
         emo="He screams while sprinting, desperate and out of breath."),
    dict(id="b01", zweig="B", who="finn", sub="Ich darf nicht… ich darf nicht zu ihr…",
         say="Ich darf nicht. Ich darf nicht zu ihr.", rot=["nicht zu ihr"],
         emo="He whispers in agony, frozen, close to tears."),
    dict(id="b02", zweig="B", who="emil", sub="Dann geh ich!", rot=["geh ich"],
         emo="He shouts with fierce determination, already running."),
    dict(id="w00", who="lara", sub="Mein Fuß steckt fest!", rot=["steckt fest"],
         emo="She screams in panic, pulling at her stuck foot."),
    dict(id="a02", zweig="A", who="finn", sub="Raus aus dem Schuh! Jetzt!", rot=["Jetzt"],
         emo="He screams, pulling with all his strength, desperate."),
    dict(id="b03", zweig="B", who="emil", sub="Raus aus dem Schuh! Jetzt!", rot=["Jetzt"],
         emo="He screams, pulling with all his strength, desperate."),
    dict(id="a03", zweig="A", who="finn", kind="regel", n=9, sub="Du hast Regel 8 gebrochen. Dafür zahlt Emil.",
         say="Regel neun. Du hast Regel acht gebrochen. Dafür zahlt Emil.", rot=["Emil"], emo=REGEL_EMO),
    dict(id="b04", zweig="B", who="finn", kind="regel", n=9, sub="Emil hat für dich die Regel gebrochen. Jetzt ist er dran.",
         say="Regel neun. Emil hat für dich die Regel gebrochen. Jetzt ist er dran.", rot=["Jetzt ist er dran"],
         emo=REGEL_EMO),
    # gemeinsam: der Zug steht, der Fahrdraht knistert über der Schranke
    dict(id="w01", who="lara", sub="Ich lebe noch…", rot=["lebe noch"],
         emo="She sobs in shock, shaking, barely able to speak."),
    dict(id="w02", who="finn", sub="Der Draht… genau das hab ich gesehen!", say="Der Draht. Genau das hab ich gesehen!",
         rot=["gesehen"], emo="He realizes it in horror, staring up, his voice trembling."),
    dict(id="r10", who="finn", kind="regel", n=10, sub="Wenn der Draht reißt: Fass NICHTS aus Metall an.",
         say="Regel zehn. Wenn der Draht reißt, fass nichts aus Metall an.", rot=["NICHTS aus Metall"], emo=REGEL_EMO),
    dict(id="w03", who="finn", sub="Emil! Lass die Schranke los!", rot=["Lass die Schranke los"],
         emo="He screams in panic at the top of his lungs."),
    dict(id="w04", who="emil", sub="Was ist los?", rot=[], emo="He asks confused and out of breath."),
    dict(id="w05", who="emil", sub="Alter… das war knapp.", say="Alter, das war knapp.", rot=["knapp"],
         emo="He gasps, completely shaken, half laughing in shock."),
    dict(id="w06", who="wolff", sub="Kinder! Seid ihr verletzt?", rot=["verletzt"],
         emo="He shouts in panic, worried, opening the car door."),
    dict(id="w07", who="finn", sub="Bleiben Sie im Auto! Der Draht liegt auf der Haube!", rot=["Bleiben Sie im Auto"],
         emo="He screams urgently, commanding and desperate."),
    dict(id="r11", who="finn", kind="regel", n=11, sub="Emil ist übersprungen. Jetzt bist DU dran.",
         say="Regel elf. Emil ist übersprungen. Jetzt bist du dran.", rot=["DU"], emo=REGEL_EMO),
    dict(id="w08", who="emil", sub="Finn… die Nummer ruft dich an.", rot=["ruft dich an"],
         emo="He whispers, terrified, staring at the phone."),
]

for _l in ALLE:
    _l.setdefault("kind", "zeile")
    _l.setdefault("say", _l["sub"].replace("…?", "?").replace("…!", "!").replace("… ", ", ").replace("…", ","))

LINES = ALLE if ZWEIG == "alle" else [l for l in ALLE if l.get("zweig") in (None, ZWEIG)]

ENDKARTE = dict(frage="WAS TUST DU?",
                a=("RANGEHEN", "Anruf annehmen"),
                b=("WEGDRÜCKEN", "Anruf ablehnen"),
                teil2="Das Finale entscheidet ihr.",
                cta="Schreib's in die Kommentare!")

if __name__ == "__main__":
    for l in LINES:
        print(f'{l["id"]:4} {l.get("zweig", "-"):2} {l["who"]:7} {l["say"]}')
    print(len(LINES), "Zeilen,", sum(len(l["say"].split()) for l in LINES), "Wörter, Zweig", ZWEIG)
