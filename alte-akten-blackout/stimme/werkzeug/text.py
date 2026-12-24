"""Sprechtext für zonos.py, direkt aus story.py.

  G    der ganze Text in EINER Aufnahme + „Schluss.“ (der Nachsatz wird in zeit.py abgeschnitten; so klingt „Akte“ voll aus)
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
import story as ST  # noqa: E402

ABS = {"G": " ".join(ST.SAY[i] for i in ST.IDS) + " Schluss."}
