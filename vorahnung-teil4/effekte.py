"""Teil 3 in Blender: fallender Fahrdraht, Funken und Lichtbögen je Bild setzen (Schlüsselbilder), Lichtscheine melden.

Die Rechnung steckt in draht.py und funken.py (ohne bpy); hier werden nur die Objekte aus set_bahn.effekte() bewegt:
  fahrdraht_fall  Kurve mit zwei Splines (links, rechts), Punkte je Bild
  funke_000..     Kästchen, entlang der Flugrichtung gestreckt, eigenes Material je Funke (Farbe nach Alter)
  bogen_0..3      Zickzack-Kurven, nur sichtbar, solange ein Lichtbogen brennt
"""
import bpy
from mathutils import Vector

import funken as FU

BLINK_AN = (1.0, 0.07, 0.04)
LAMPE_KAPUTT = (0.045, 0.04, 0.04)
WEG = Vector((0.0, 0.0, -60.0))
X = Vector((1.0, 0.0, 0.0))
DICKE = 0.0062          # Funken: Querschnitt (m)
FPS = 30


def einrichten(c, D, F):
    O = bpy.data.objects
    kurve = O.get("fahrdraht_fall")
    funken = [O.get(f"funke_{k:03d}") for k in range(FU.POOL)]
    mats = [bpy.data.materials.get(f"Funke_{k:03d}") for k in range(FU.POOL)]
    boegen = [o for o in (O.get(f"bogen_{k}") for k in range(8)) if o is not None]
    plaetze = None

    def benutzte(t0, t1):
        s = set()
        f = int(t0 * FPS) - 1
        while f / FPS <= t1 + 1.0 / FPS:
            s.update(F.bild(f / FPS).keys())
            f += 1
        return sorted(k for k in s if k < len(funken) and funken[k] is not None)

    def je_bild(t, f):
        nonlocal plaetze
        if plaetze is None:
            plaetze = benutzte(c.t0, c.t1)
        # Draht
        if kurve is not None:
            pl, pr = D.punkte(t)
            for sp, pts in zip(kurve.data.splines, (pl, pr)):
                for i, p in enumerate(pts):
                    sp.points[i].co = (float(p[0]), float(p[1]), float(p[2]), 1.0)
                    sp.points[i].keyframe_insert("co", frame=f)
        # Funken
        b = F.bild(t)
        for k in plaetze:
            o = funken[k]
            if k in b:
                p, v, alter = b[k]
                v = Vector((float(v[0]), float(v[1]), float(v[2])))
                sp = v.length
                d = v.normalized() if sp > 1e-4 else Vector((0.0, 0.0, -1.0))
                lang = min(0.2, max(0.012, sp * 0.45 / FPS)) * (1.0 - 0.5 * alter)
                dick = DICKE * (1.0 - 0.6 * alter)
                o.location = Vector((float(p[0]), float(p[1]), float(p[2]))) - d * (0.5 * lang)
                o.rotation_quaternion = X.rotation_difference(d)
                o.scale = (lang, dick, dick)
                mats[k].diffuse_color = (*FU.farbe(alter), 1.0)
            else:
                o.location = WEG
                o.scale = (0.001, 0.001, 0.001)
            o.keyframe_insert("location", frame=f)
            o.keyframe_insert("rotation_quaternion", frame=f)
            o.keyframe_insert("scale", frame=f)
            mats[k].keyframe_insert("diffuse_color", frame=f)
        # Lichtbögen
        bl = F.boegen(t)
        for k, ob in enumerate(boegen):
            an = k < len(bl)
            ob.hide_render = not an
            ob.keyframe_insert("hide_render", frame=f)
            sp = ob.data.splines[0]
            if an:
                pts, dicke = bl[k]
                ob.data.bevel_depth = dicke
                for i, p in enumerate(pts[:len(sp.points)]):
                    sp.points[i].co = (float(p[0]), float(p[1]), float(p[2]), 1.0)
            ob.data.keyframe_insert("bevel_depth", frame=f)
            for pnt in sp.points:
                pnt.keyframe_insert("co", frame=f)

    c.jeder_frame.append(je_bild)

    def leuchten(t):
        out = list(F.leuchten(t))
        jung = sorted(((alter, p) for p, _v, alter in F.bild(t).values() if alter < 0.8), key=lambda x: x[0])
        for alter, p in jung[:140]:                # Funken glühen, junge heller
            out.append((p, "funkchen", 0.6 * (1.0 - alter / 0.8) + 0.12))
        return out
    c.leuchten = leuchten
