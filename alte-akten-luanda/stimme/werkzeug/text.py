"""Sprechtext der vier Abschnitte für zonos.py, direkt aus story.py.

  Ae … De  Abschnitt + „Ende.“ (der Nachsatz wird in zeit.py abgeschnitten; so klingt das letzte Wort voll aus)
  Dg       mit „Schluss.“ statt „Ende.“: „Akte. Ende.“ verschluckte in Fall 03 das letzte e in „Akte“
  Dh       wie Dg mit l20 als Vorlauf (wird abgeschnitten)
  Cf, Cg   andere Schreibweisen für FBI und CIA, falls die Abkürzungen falsch gelesen werden
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
import story as ST  # noqa: E402

ABS = {}
for k in "ABCD":
    ABS[k + "e"] = " ".join(ST.SAY[i] for i in ST.abschnitt(k)) + " Ende."
ABS["Dg"] = ABS["De"].replace(" Ende.", " Schluss.")
ABS["Dh"] = ST.SAY["l20"] + " " + ABS["Dg"]                                  # Vorlauf l20: „Theorie“ am Anfang wurde englisch gelesen
ABS["Cf"] = ABS["Ce"].replace("FBI", "Eff-Bi-Ei").replace("CIA", "Zi-Ei-Ei")
ABS["Cg"] = ABS["Ce"].replace("FBI", "F.B.I.").replace("CIA", "C.I.A.")
