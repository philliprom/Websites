"""Nach einer Änderung der Pausen: fertig gerechnete Bilder an ihre neue Stelle umbenennen, Einstellungen mit neuer Länge löschen (werden neu gerechnet).
  python3 umziehen.py <alter plan.json> [ordner=build/roh]"""
import json
import os
import sys

HIER = os.path.dirname(os.path.abspath(__file__)); alt = {b[0]: b[2:] for b in json.load(open(sys.argv[1]))["bilder"]}; neu = {b[0]: b[2:] for b in json.load(open(os.path.join(HIER, "build", "plan.json")))["bilder"]}; R = sys.argv[2] if len(sys.argv) > 2 else os.path.join(HIER, "build", "roh")
um, weg = [], []
for s, (a, e) in alt.items():
    da = [i for i in range(a, e) if os.path.exists(f"{R}/f_{i:05d}.jpg")]
    if s in neu and neu[s][1] - neu[s][0] == e - a and (neu[s][0] - a) % 2 == 0: um += [(i, i + neu[s][0] - a) for i in da]
    else: weg.append(s); [os.remove(f"{R}/f_{i:05d}.jpg") for i in da]
for i, _ in um: os.rename(f"{R}/f_{i:05d}.jpg", f"{R}/x_{i:05d}.jpg")
for i, j in um: os.rename(f"{R}/x_{i:05d}.jpg", f"{R}/f_{j:05d}.jpg")
print(len(um), "Bilder an der neuen Stelle; neue Länge:", " ".join(f"{s} {alt[s][1] - alt[s][0]}→{neu[s][1] - neu[s][0]}" for s in weg) or "keine", "; Verschiebung am Ende", list(neu.values())[-1][0] - list(alt.values())[-1][0])
