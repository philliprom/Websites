"""Sprechtext der vier Abschnitte für zonos.py, direkt aus story.py.

  Ae … De  Abschnitt + „Ende.“ (der Nachsatz wird in zeit.py abgeschnitten; so klingt das letzte Wort voll aus)
  Af … Df  dasselbe mit Bindestrichen, die einen neuen Stimmeinsatz erzwingen („Feuer-Alarm“ statt „Feueralarm“ in einem Rutsch)
  Dg       mit „Schluss.“ statt „Ende.“: „Akte. Ende.“ verschluckte das letzte e in „Akte“
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
import story as ST  # noqa: E402

ABS = {}
for k in "ABCD":
    ABS[k + "e"] = " ".join(ST.SAY[i] for i in ST.abschnitt(k)) + " Ende."
    ABS[k + "f"] = ABS[k + "e"].replace("Feueralarm", "Feuer-Alarm").replace("Fehlalarm", "Fehl-Alarm")
ABS["Dg"] = ABS["De"].replace(" Ende.", " Schluss.")
