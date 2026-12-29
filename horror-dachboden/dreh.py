"""Rechnet die Bilder.  probe: python dreh.py probe <kulisse> <s01,s02|alle> <anteile> <ordner> [breite]
film: python dreh.py film <kulisse> <ordner> [breite]   (jedes Bild wird vor dem Rechnen gesperrt, mehrere Prozesse teilen sich die Arbeit)"""
import json
import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
import cv2

import bau as B
import comic as K
import regie as R

HIER = os.path.dirname(os.path.abspath(__file__)); art, welt = sys.argv[1:3]; F = int(os.environ.get("FAEDEN", 4)); PR = int(os.environ.get("PROBEN", 4)); t0 = time.time(); EXR = f"/dev/shm/dach_{os.getpid()}.exr"; ZIELB = int(os.environ.get("ZIELB", 1080))


def stelle(W, sid, t, u, T):
    W.T = T; hasattr(R, "s31_zurueck") and W.name == "haus" and R.s31_zurueck(W); R.grund(W); return getattr(R, sid)(W, t, u, T) or {}


def rechne(W, sid, t, u, T, nr, ziel, groesse):
    look = {"schnee": T + 4., **stelle(W, sid, t, u, T)}; S = K.rechnen(EXR); P = K.panel(S, look, nr, groesse); cv2.imwrite(ziel, P[..., ::-1], [1, 95])


cv2.setNumThreads(F); B.leeren()
if art == "probe":
    ids, ant, ordner = sys.argv[3:6]; br = int(sys.argv[6]) if len(sys.argv) > 6 else 405; os.makedirs(ordner, exist_ok=True); K.einrichten(br, PR, F); W = R.WELTEN[welt](); print(welt, "gebaut", round(time.time() - t0, 1), flush=True); L = [p[0] for p in R.PLAN if p[1] == welt] if ids == "alle" else ids.split(","); D = json.load(open(HIER + "/build/plan.json")) if os.path.exists(HIER + "/build/plan.json") else {}
    for sid in L:
        d, a = D.get("dauer", {}).get(sid, 1.6), D.get("start", {}).get(sid, 0.)
        for u in map(float, ant.split(",")):
            t1 = time.time()
            try: rechne(W, sid, u * d, u, a + u * d, 1, f"{ordner}/{sid}_{int(u * 100):03d}.jpg", ZIELB); print(sid, u, round(time.time() - t1, 1), flush=True)
            except Exception: import traceback; print("FEHLER", sid, u, traceback.format_exc().splitlines()[-4:], flush=True)
else:
    ordner = sys.argv[3]; br = int(sys.argv[4]) if len(sys.argv) > 4 else 810; os.makedirs(ordner, exist_ok=True); P = json.load(open(HIER + "/build/plan.json")); fps = P["fps"]; nur = [q for q in os.environ.get("NUR", "").split(",") if q]; A = [(sid, i, a, e) for sid, w, a, e in P["bilder"] if w == welt and (not nur or sid in nur) for i in range(a, e, 2)]; neu = 0
    if os.environ.get("RUECK"): A = A[::-1]
    if not any(not os.path.exists(f"{ordner}/f_{q[1]:05d}.jpg") and not os.path.exists(f"{ordner}/f_{q[1]:05d}.jpg.sperre") for q in A): print("nichts offen:", welt); sys.exit()
    K.einrichten(br, PR, F); W = R.WELTEN[welt]()
    for z, (sid, i, a, e) in enumerate(A):
        ziel = f"{ordner}/f_{i:05d}.jpg"
        if os.path.exists(ziel): continue
        try: os.close(os.open(ziel + ".sperre", os.O_CREAT | os.O_EXCL))
        except FileExistsError: continue
        rechne(W, sid, (i - a) / fps, (i - a) / max(1, e - a - 2), i / fps, i, ziel + ".neu.jpg", ZIELB); os.replace(ziel + ".neu.jpg", ziel); os.path.exists(ziel + ".sperre") and os.remove(ziel + ".sperre"); neu += 1
        if neu % 10 == 1: print(sid, i, f"{z + 1}/{len(A)}", round((time.time() - t0) / max(1, neu), 2), "s je Bild", flush=True)
print("FERTIG", welt, round(time.time() - t0), "s", flush=True)
