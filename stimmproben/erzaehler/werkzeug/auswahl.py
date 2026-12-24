import os
import json
H = os.environ["WERKZEUG"] + "/hoerproben"
T = "Hunderttausend Menschen. Kein Strom. Keine Heizung. Kein Internet. Eine Million Euro Belohnung. Und bis heute keine Festnahme. Stell dir das mal vor: Dein Handy hat noch zwanzig Prozent. Und jede Steckdose ist tot."
L = [(0, "wolfgang", "SO KLINGT ES JETZT", "stadt"), (1, "dunkel", "TIEF · DUNKEL", "strasse"), (2, "rodrigo", "KLAR · NATÜRLICH", "bruecke"), (3, "rau", "RAU · DÜSTER", "litfass"),
     (4, "jung", "SCHNELL · DRÄNGEND", "kreuzung"), (5, "cillian", "RUHIG · SACHLICH", "akte"), (6, "liesel", "FRAUENSTIMME", "laeden")]
json.dump({"text": T, "stimmen": [dict(nr=n, name=a, datei=f"{H}/fertig/{n}_{a}.wav", laut=f"{H}/fertig/{n}_{a}.wav", text=t, bild=f"raum/bild/{b}.jpg") for n, a, t, b in L]}, open(H + "/auswahl.json", "w", encoding="utf8"), ensure_ascii=False, indent=1)
