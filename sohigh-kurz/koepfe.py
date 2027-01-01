"""Prüft, ob ein Untertitel einen Mund verdeckt oder ein Gesicht unter den TikTok-Knöpfen liegt.

  python3 koepfe.py <ordner mit gesicht_*.json> [ids,…]

Untertitel liegen auf y 1105 bis 1255 (1080×1920), die Knopfspalte beginnt bei x 920 (ab y 720)."""
import glob
import json
import os
import sys

ordner = sys.argv[1]
nur = sys.argv[2].split(",") if len(sys.argv) > 2 else None
for p in sorted(glob.glob(os.path.join(ordner, "gesicht_*.json"))):
    sid = os.path.basename(p)[8:-5]
    if nur and sid not in nur:
        continue
    d = json.load(open(p))
    zeilen = []
    for f, rec in d.items():
        for nm, (x, y, yo, ab, frei) in rec.items():
            px, py = x * 1080, y * 1920
            schlecht = []
            if frei and 1085 < py < 1262 and 120 < px < 960:
                schlecht.append(f"Mund y {py:.0f} im Untertitel")
            if frei and ab < 3 and px > 900 and py > 720:
                schlecht.append(f"Gesicht x {px:.0f} unter den Knöpfen")
            if schlecht:
                zeilen.append(f"  Bild {f} {nm}: " + ", ".join(schlecht) + f" (x {px:.0f}, Abstand {ab} m)")
    print(sid, "ok" if not zeilen else "PRÜFEN")
    print("\n".join(zeilen)) if zeilen else None
