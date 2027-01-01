"""Wo liegt die Folge? Alle Werkzeuge in diesem Ordner gelten für jede Kurzfolge; was nur eine Folge betrifft (Drehbuch, Einstellungen,
Bühnenbild, Schnittplan, Geräusche, Ausgabe), liegt in folgen/<name>/. Welche Folge gemeint ist, steht in der Umgebungsvariable FOLGE.

  FOLGE=umtausch <python> timeline.py
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
FOLGE = os.environ.get("FOLGE", "")
EP = os.path.join(HERE, "folgen", FOLGE)
if not FOLGE or not os.path.isdir(EP):
    sys.exit("Bitte FOLGE=<name> angeben, vorhanden: " + ", ".join(sorted(os.listdir(os.path.join(HERE, "folgen")))))
for _p in (HERE, EP):                 # die Dateien der Folge gehen vor
    if _p in sys.path:
        sys.path.remove(_p)
    sys.path.insert(0, _p)
BUILD, OUT = os.path.join(EP, "build"), os.path.join(EP, "out")
os.makedirs(BUILD, exist_ok=True)


def asset(name):
    """Textur der Folge, sonst die gemeinsame."""
    p = os.path.join(EP, "assets", name)
    return p if os.path.exists(p) else os.path.join(HERE, "assets", name)
