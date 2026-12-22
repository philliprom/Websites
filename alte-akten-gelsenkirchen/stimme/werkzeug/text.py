"""Sprechtext der vier Abschnitte für zonos.py, direkt aus story.py.

  Ae … De  Abschnitt + „Ende.“ (der Nachsatz wird in zeit.py abgeschnitten; so klingt das letzte Wort voll aus)
  Af … Df  dasselbe mit Bindestrichen, die einen neuen Stimmeinsatz erzwingen („Feuer-Alarm“ statt „Feueralarm“ in einem Rutsch)
  t04, t15, t20 kurze Neuaufnahmen einzelner Zeilen mit Nachbarsätzen (die Nachbarn geben den Tonfall, verwendet wird nur die Zeile)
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
ABS["t04"] = " ".join(ST.SAY[i] for i in ("l03", "l04", "l05")) + " Ende."
ABS["t15"] = " ".join(ST.SAY[i] for i in ("l15", "l16")) + " Ende."
ABS["t20"] = " ".join(ST.SAY[i] for i in ("l19", "l20", "l21")) + " Ende."
