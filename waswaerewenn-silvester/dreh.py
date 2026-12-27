"""Rendern. probe: python dreh.py probe <welt> <ids|alle> <anteile> <ordner> [breite]   film: python dreh.py film <welt> <ordner> [breite] [teil/teile]"""
import json, os, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
import bau as B, regie as R
HIER = os.path.dirname(os.path.abspath(__file__)); art, welt = sys.argv[1:3]; F = int(os.environ.get("FAEDEN", 4)); t0 = time.time()


def punkt(p):
    """Weltpunkt → Bildkoordinaten 0…1 (oben links)"""
    from bpy_extras.object_utils import world_to_camera_view
    bpy.context.view_layer.update(); q = world_to_camera_view(bpy.context.scene, bpy.context.scene.camera, p); return [round(q.x, 4), round(1 - q.y, 4)]


def stelle(W, sid, t, u, T):
    W.T = T; R.grund(W); r = getattr(R, sid)(W, t, u, T)
    a, b = getattr(R, "HUB", {}).get(sid, (0, 0)); bpy.context.scene.camera.data.shift_y = -(a + (b - a) * min(1., max(0., u)) ** .7) / 1920
    if W.name in ("buero", "kueche", "haustuer", "platz", "wohn") and "schnee" in W.R: R.Q.schneit(W.R["schnee"], T + (0 if W.name == "wohn" else 2), linse=bpy.context.scene.camera.location)
    if hasattr(W, "konf"):                                                       # Konfetti nicht direkt vor der Linse
        c = bpy.context.scene.camera.matrix_world.translation
        for o, *_ in W.konf:
            if not o.hide_render and (o.location - c).length < .75: o.hide_render = True
    return r


B.leeren()
if art == "probe":
    ids, ant, ordner = sys.argv[3:6]; br = int(sys.argv[6]) if len(sys.argv) > 6 else 360; os.makedirs(ordner, exist_ok=True); B.einrichten(br, int(os.environ.get("PROBEN", 8)), F); W = R.WELTEN[welt](); print(welt, "gebaut", round(time.time() - t0, 1), flush=True)
    L = [p[0] for p in R.PLAN if p[1] == welt] if ids == "alle" else ids.split(","); D = json.load(open(HIER + "/build/plan.json")) if os.path.exists(HIER + "/build/plan.json") else {}
    for sid in L:
        d, a = D.get("dauer", {}).get(sid, 1.3), D.get("start", {}).get(sid, 0.)
        for u in map(float, ant.split(",")):
            t1 = time.time()
            try:
                r = stelle(W, sid, u * d, u, a + u * d)
                if r: json.dump({round((a + u * d) * 30): {q: punkt(v) for q, v in r.items()}}, open(f"{ordner}/punkte_{sid}_{int(u * 100):03d}.json", "w"))
                B.bild(f"{ordner}/{sid}_{int(u * 100):03d}.jpg"); print(sid, u, round(time.time() - t1, 1), flush=True)
            except Exception as e:
                import traceback; print("FEHLER", sid, u, traceback.format_exc().splitlines()[-3:], flush=True)
elif art == "punkte":
    # python dreh.py punkte <welt> <ordner>: Bildkoordinaten für Verpixelung und Beschriftung aller Bilder, ohne zu rechnen
    B.einrichten(64, 1, F); W = R.WELTEN[welt](); P = json.load(open(HIER + "/build/plan.json")); pk = {}
    for sid, w, a, e in P["bilder"]:
        for i in range(a, e) if w == welt else ():
            r = stelle(W, sid, (i - a) / P["fps"], (i - a) / max(1, e - a - 1), i / P["fps"])
            if not r: break
            pk[i] = {q: punkt(v) for q, v in r.items()}
    json.dump(pk, open(f"{sys.argv[3]}/punkte_{welt}_alle.json", "w")); print(len(pk), "Bilder mit Punkten", flush=True)
else:
    # SCHRITT=2 VERSATZ=0 rechnet nur jedes zweite Bild (15 je Sekunde), VERSATZ=1 danach die Zwischenbilder; NUR=e01,e04 beschränkt auf diese Bilder
    ordner = sys.argv[3]; br = int(sys.argv[4]) if len(sys.argv) > 4 else 810; k, n = map(int, (sys.argv[5] if len(sys.argv) > 5 else "0/1").split("/")); os.makedirs(ordner, exist_ok=True); P = json.load(open(HIER + "/build/plan.json")); fps = P["fps"]
    st, ve, nur = int(os.environ.get("SCHRITT", 2)), int(os.environ.get("VERSATZ", 0)), [q for q in os.environ.get("NUR", "").split(",") if q]
    pf = f"{ordner}/punkte_{welt}_{ve}_{k}{os.environ.get('SPUR', '')}.json"; pk = {int(q): v for q, v in json.load(open(pf)).items()} if os.path.exists(pf) else {}     # frühere Punkte behalten, wenn nur einzelne Bilder neu gerechnet werden
    A = [(sid, i, a, e) for sid, w, a, e in P["bilder"] if w == welt and (not nur or sid in nur) for i in range(a + ve, e, st)]; A = A[len(A) * k // n:len(A) * (k + 1) // n][::-1 if os.environ.get("RUECK") else 1]; neu = 0
    if os.environ.get("MITTE"): m = {q[0]: q[2] + (q[3] - q[2]) // 2 // st * st + ve for q in A}; A = [q for q in A if q[1] == m[q[0]]]     # erst ein Bild je Einstellung, zum Prüfen in voller Größe
    if not any(not os.path.exists(f"{ordner}/f_{q[1]:05d}.jpg") and not os.path.exists(f"{ordner}/f_{q[1]:05d}.jpg.sperre") for q in A): print("nichts offen:", welt); sys.exit()     # Kulisse gar nicht erst aufbauen
    B.einrichten(br, int(os.environ.get("PROBEN", 6)), F); W = R.WELTEN[welt]()
    for z, (sid, i, a, e) in enumerate(A):
        ziel = f"{ordner}/f_{i:05d}.jpg"; t = (i - a) / fps; da = os.path.exists(ziel) and os.path.getsize(ziel) > 5000
        if da: continue
        try: os.close(os.open(ziel + ".sperre", os.O_CREAT | os.O_EXCL))     # mehrere Spuren dürfen dieselbe Kulisse rechnen: Wer das Bild zuerst sperrt, rechnet es
        except FileExistsError: continue
        r = stelle(W, sid, t, (i - a) / max(1, e - a - 1), i / fps)
        if r: pk[i] = {q: punkt(v) for q, v in r.items()}; json.dump(pk, open(pf, "w"))
        B.bild(ziel + ".neu.jpg"); os.replace(ziel + ".neu.jpg", ziel); os.path.exists(ziel + ".sperre") and os.remove(ziel + ".sperre"); neu += 1
        if z % 10 == 0: print(sid, i, f"{z + 1}/{len(A)}", round((time.time() - t0) / max(1, neu), 2), "s je Bild", flush=True)
print("FERTIG", welt, round(time.time() - t0), "s", flush=True)
