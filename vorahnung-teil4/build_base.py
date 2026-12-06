"""Baut die Grund-Szenen einmal und speichert sie als .blend (schnelles Laden je Einstellung).

  EGL_PLATFORM=surfaceless bl/bin/python build_base.py klasse|flur|keller <ausgabe.blend>

Unbewegtes (Raum, Mitschüler) wird zu einer Mesh verschmolzen, Hauptfiguren je Gelenk.
"""
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import bpy  # noqa: E402

import cast as C  # noqa: E402
import set_flur as F  # noqa: E402
import set_hof as HOF  # noqa: E402
import set_klasse as K  # noqa: E402
import toon as T  # noqa: E402

RIG_KEYS = ("root", "becken", "torso", "hals", "kopf", "mund", "schulter_l", "schulter_r", "ellbogen_l", "ellbogen_r",
            "hand_l", "hand_r", "huefte_l", "huefte_r", "knie_l", "knie_r")


def rig_names(R):
    out = {k: R[k].name for k in RIG_KEYS if k in R}
    out["augen"] = [o.name for o in R["augen"]]
    out["pupillen"] = [o.name for o in R["pupillen"]]
    out["brauen"] = [o.name for o in R["brauen"]]
    return out


def kids_klasse():
    T.QUALITY = 0.5
    k = 0
    for cx in K.COLS:
        for ry in K.ROWS:
            for sx in (-1, 1):
                x = cx + sx * K.SEAT_DX
                taken = [(K.NOAH, 0), (K.BEN, 0), (K.LINA, 0)] + [(f, 0) for f in K.FREI]
                if any(abs(x - p[0]) < 0.01 and abs(ry - p[1]) < 0.01 for p, _ in taken):
                    continue
                k += 1
                R = C.baue(f"kid{k}", f"kid{k}", pose="sitzen", loc=(x, ry, 0), rot=180, detail=False, line=0.006)
                # etwas Leben: Köpfe leicht unterschiedlich gedreht
                R["kopf"].rotation_euler[2] = math.radians(-25 + 50 * ((k * 37) % 11) / 10)
                R["kopf"].rotation_euler[0] = math.radians(-6 + 12 * ((k * 53) % 7) / 6)
    T.QUALITY = 1.0


def kids_nacht():
    """Stromausfall: alle Plätze besetzt außer Leon, Mo, Sophie und Jonas (dort sitzt der Schatten)."""
    T.QUALITY = 0.5
    k = 0
    frei = [K.NOAH, K.BEN, K.LINA, K.JONAS]
    for cx in K.COLS:
        for ry in K.ROWS:
            for sx in (-1, 1):
                x = cx + sx * K.SEAT_DX
                if any(abs(x - p[0]) < 0.01 and abs(ry - p[1]) < 0.01 for p in frei):
                    continue
                k += 1
                R = C.baue(f"kid{k}", f"kid{k}", pose="sitzen", loc=(x, ry, 0), rot=180, detail=False, line=0.006)
                R["kopf"].rotation_euler[2] = math.radians(-25 + 50 * ((k * 37) % 11) / 10)
                R["kopf"].rotation_euler[0] = math.radians(-6 + 12 * ((k * 53) % 7) / 6)
    T.QUALITY = 1.0
    return k


def _auto_getrennt(baue):
    """Set bauen; das blaue Auto bleibt beweglich (eigene Wurzel), Glas einzeln (für Innenansichten ausblendbar)."""
    vorher = set(bpy.data.objects)
    res = baue()
    root = bpy.data.objects["blaues_auto"]
    glas = [o for o in root.children_recursive if "_glas_" in o.name]
    halter = [o for o in root.children_recursive if o.name.endswith("_handyhalter")]
    for g in glas:  # Glas eigenständig, aber am Auto
        mw = g.matrix_world.copy()
        g.parent = root
        g.matrix_world = mw
    schilder = [o for o in root.children_recursive if "_kennzeichen_" in o.name]   # UV-Flächen nicht verbinden
    beweglich = [o for o in root.children if o.name.endswith(("_fenster_hr", "_flare_-1", "_flare_1"))]
    keep = set(glas) | set(halter) | set(halter[0].children_recursive if halter else []) | set(schilder)
    for b in beweglich:   # animierte Gruppen (Fenster, Lichthupe) bleiben einzeln
        keep |= {b} | set(b.children_recursive)
    for o in list(root.children):
        if o not in keep and o.type == "EMPTY":
            T.merge_children(o, recursive=True)
    T.merge_children(root, recursive=False, keep=list(keep))
    statisch = [o for o in bpy.data.objects if o not in vorher or True]
    # alles außer Auto zu einer Mesh
    for o in [o for o in bpy.context.scene.objects if o.type == "MESH" and o.parent is not None
              and o.parent != root and root not in getattr(o.parent, "children_recursive", []) and not _unter(o, root)]:
        mw = o.matrix_world.copy()
        o.parent = None
        o.matrix_world = mw
    T.merge_children(None, name="set_statisch")
    return res


def _auto_bahn(root):
    """Teil 2 (Vorahnung): Wolffs Auto nach T.flatten_static() zusammenfassen. Glas einzeln (ausblendbar), bewegliche
    Gruppen (Hintertür rechts mit Scheibe, Handbremse mit Finns Hand, Duftbaum) je eine Mesh an ihrem Drehpunkt,
    Uhr-Display und Kennzeichen (UV) einzeln, Rest eine Mesh an der Wurzel."""
    O = bpy.data.objects
    nm = root.name
    tuer, hb, hand, db = O[f"{nm}_tuer_hr"], O[f"{nm}_handbremse"], O[f"{nm}_finnhand"], O[f"{nm}_duftbaum"]
    for o in [o for o in root.children_recursive if "_glanz_-1_0_" in o.name]:   # Teil 3: Fahrerscheibe offen
        O.remove(o, do_unlink=True)
    for h in [o for o in root.children_recursive if o.name.endswith("_handyhalter")]:   # kein Fahrerhandy
        for k in list(h.children_recursive) + [h]:
            O.remove(k, do_unlink=True)
    glas = [o for o in root.children_recursive if "_glas_" in o.name]
    for g in glas:
        if g.parent != tuer:
            mw = g.matrix_world.copy()
            g.parent = root
            g.matrix_world = mw
    uv = [o for o in root.children_recursive if o.type == "MESH" and o.data.uv_layers]
    T.merge_children(tuer, recursive=True, keep=[g for g in glas if g.parent == tuer])
    T.merge_children(hand, recursive=True)
    T.merge_children(hb, recursive=True, keep=[hand])
    T.merge_children(db, recursive=True)
    keep = set(glas) | set(uv) | {tuer, hb, db}
    for o in list(root.children):
        if o not in keep and o.type == "EMPTY":
            T.merge_children(o, recursive=True)
    T.merge_children(root, recursive=False, keep=list(keep))


def _unter(o, root):
    p = o.parent
    while p is not None:
        if p == root:
            return True
        p = p.parent
    return False


def main():
    which, out = sys.argv[-2], sys.argv[-1]
    T.reset()
    T.setup(res=(720, 1280), aa="FXAA")
    rigs = {}
    if which == "klasse":
        K.build(outside=True)
        kids_klasse()
        T.flatten_static()
        for nm, key, pose in (("Ben", "ben", "sitzen"), ("Lina", "lina", "sitzen"), ("Sander", "sander", "stehen")):
            R = C.baue(nm, key, pose=pose)
            T.merge_rig(R)
            rigs[nm] = rig_names(R)
    elif which == "flur":
        F.flur()
        T.flatten_static()
        for nm, key in (("Ben", "ben"), ("Sander", "sander")):
            R = C.baue(nm, key)
            T.merge_rig(R)
            rigs[nm] = rig_names(R)
    elif which == "keller":
        F.keller()
        T.flatten_static()
        for nm, key in (("Ben", "ben"), ("Pohl", "pohl")):
            R = C.baue(nm, key)
            T.merge_rig(R)
            rigs[nm] = rig_names(R)
    elif which == "hof":
        _auto_getrennt(HOF.hof)
        for nm, key, pose in (("Ben", "ben", "stehen"), ("Fahrer", "fahrer", "stehen"), ("Sander", "sander", "stehen"),
                              ("Pohl", "pohl", "stehen")):
            R = C.baue(nm, key, pose=pose)
            T.merge_rig(R)
            rigs[nm] = rig_names(R)
    elif which == "strasse":   # Teil 3: draußen an der Ampel, Figuren stehend, blaues Auto steht mit offenem Fenster
        HOF.strasse()
        T.flatten_static()
        _auto_getrennt(lambda: HOF.auto("blaues_auto", loc=(HOF.SPUR_X, HOF.STOP_Y, 0), rot=0, innen=True, glas=True,
                                        fenster_hr=True))
        for nm, key, pose in (("Ben", "ben", "stehen"), ("Fahrer", "fahrer", "stehen")):
            R = C.baue(nm, key, pose=pose)
            T.merge_rig(R)
            rigs[nm] = rig_names(R)
    elif which == "turnhalle":  # Teil 3/4: hinter der Turnhalle; Teil 4: blaues Auto kommt durch die Einfahrt
        def baue():
            HOF.turnhalle_hinten()
            return HOF.auto("blaues_auto", loc=(-30.0, -4.3, 0), rot=-90, innen=False, glas=True, lichter=True)
        _auto_getrennt(baue)
        for nm, key, pose in (("Ben", "ben", "stehen"), ("Gestalt", "gestalt", "stehen")):
            R = C.baue(nm, key, pose=pose)
            T.merge_rig(R)
            rigs[nm] = rig_names(R)
    elif which == "halle":   # Teil 4 (neu): dunkle Turnhalle von innen + Geräteraum
        HOF.turnhalle_innen()
        T.flatten_static()
        for nm, key, pose in (("Ben", "ben", "stehen"), ("Gestalt", "gestalt", "stehen"), ("Lina", "lina", "stehen")):
            R = C.baue(nm, key, pose=pose)
            T.merge_rig(R)
            rigs[nm] = rig_names(R)
    elif which == "geraete":   # Teil 5: Geräteraum mit beweglicher Matte und Notausgangstür
        HOF.turnhalle_innen(teil5=True)
        T.flatten_static()
        for piv in HOF.geraete_beweglich():
            T.merge_children(piv, recursive=True)
        for nm, key, pose in (("Ben", "ben", "stehen"), ("Gestalt", "gestalt", "stehen"), ("Lina", "lina", "stehen")):
            R = C.baue(nm, key, pose=pose)
            T.merge_rig(R)
            rigs[nm] = rig_names(R)
    elif which == "flur5":     # Teil 5: Flur (Raum 204 näher an der Treppe), Treppenhaustür beweglich
        F.flur(teil5=True)
        T.flatten_static()
        T.merge_children(F.flur_beweglich(), recursive=True)
        for nm, key in (("Ben", "ben"), ("Lina", "lina"), ("Sander", "sander")):
            R = C.baue(nm, key)
            T.merge_rig(R)
            rigs[nm] = rig_names(R)
    elif which == "klasse5":   # Teil 5: leeres Klassenzimmer 204, Tür/Stuhl beweglich, Schlüssel unter dem Pult
        K.build(outside=True, leer=True)
        K.flur_attrappe()
        K.schluessel()
        T.flatten_static()
        T.merge_children(K.flurtuer_beweglich(), recursive=True)
        T.merge_children(K.stuhl_keil(), recursive=True)
        for nm, key, pose in (("Ben", "ben", "stehen"), ("Sander", "sander", "stehen")):
            R = C.baue(nm, key, pose=pose)
            T.merge_rig(R)
            rigs[nm] = rig_names(R)
    elif which == "nacht":   # DER STROMAUSFALL: Klasse 8b bei Gewitter, Tür beweglich, Flur-Attrappe dahinter
        K.build(outside=True, tuer_beweglich=True)
        n = kids_nacht()
        print("Mitschüler:", n)
        K.flur_attrappe()
        T.flatten_static()
        T.merge_children(K.flurtuer_beweglich(), recursive=True)
        for nm, key, pose, loc in (("Mo", "mo", "sitzen", None), ("Sophie", "sophie", "sitzen", None),
                                   ("Kramer", "kramer", "stehen", None), ("Schatten", "schatten", "sitzen", None)):
            R = C.baue(nm, key, pose=pose)
            T.merge_rig(R)
            rigs[nm] = rig_names(R)
    elif which == "bus":   # DIE VORAHNUNG: Reisebus, Brücke (bewegliche Welt), Laster mit Rohren, Schule mit Haltestelle
        import set_bus as B
        T.box("horizont_dummy", (0.1, 0.1, 0.1), T.mat("Dummy", "#a9cbe8"), loc=(0, 0, -900), line=0)
        T.flatten_static()
        B.bauen()
        for nm, key, pose in (("Emil", "emil", "sitzen"), ("Lara", "lara", "sitzen"), ("Fahrer", "fahrer", "sitzen"),
                              ("Emil2", "emil", "stehen"), ("Lara2", "lara", "stehen"), ("Wolff", "wolff", "stehen")):
            R = C.baue(nm, key, pose=pose)
            T.merge_rig(R)
            rigs[nm] = rig_names(R)
    elif which == "bahn":    # DIE VORAHNUNG Teil 2: Bahnübergang Kreuzbach, Wolffs Auto, Laster, Transporter, zwei Züge
        import set_bahn as BA
        BA.bauen()
        T.flatten_static()
        BA.bewegliches()
        BA.effekte()                    # Teil 3: fallender Fahrdraht, Funken, Lichtbögen, Laras Schuh im Gleis
        root, _g, _h, _u = BA.wolffs_auto((BA.SPUR_X, BA.WARTE_Y, 0.0))
        _auto_bahn(root)
        for nm, key, pose in (("Wolff_s", "wolff", "sitzen"), ("Emil_s", "emil", "sitzen"), ("Lara_s", "lara", "sitzen"),
                              ("Emil", "emil", "stehen"), ("Lara", "lara", "stehen"), ("LaraS", "lara", "stehen")):
            R = C.baue(nm, key, pose=pose)
            if nm in ("Lara_s", "LaraS"):   # Teil 3: der linke Schuh steckt noch im Gleis – nur Socke
                O = bpy.data.objects
                schuh = O.get(f"{nm}_schuh_l")
                if schuh is not None:
                    schuh.data.materials.clear()
                    schuh.data.materials.append(T.mat("SockeLara", "#f2f0ec"))
                    schuh.data.materials.append(T.black())
                    schuh.scale = (0.82, 0.78, 0.8)
                sohle = O.get(f"{nm}_sohle_l")
                if sohle is not None:
                    O.remove(sohle, do_unlink=True)
            T.merge_rig(R)
            rigs[nm] = rig_names(R)
    elif which == "schule":  # DIE VORAHNUNG Teil 2: vor der Schule (wie Ende Teil 1), Wolffs Auto parkt am Rand
        import set_bus as B
        import set_bahn as BA
        T.merge_children(B.schule(), recursive=True)
        for k, (x, y, farbe) in enumerate(((0.45, 26.0, "#b23a3a"), (0.45, -9.5, "#e8e6df"), (0.45, 33.5, "#3c4a3e"))):
            piv = HOF.auto(f"parker{k}", farbe=farbe, loc=(x, y, 0.0), rot=0.0, innen=False, glas=True)[0]
            T.merge_children(piv, recursive=True)
        T.flatten_static()
        root, _g, _h, _u = BA.wolffs_auto((0.45, 15.0, 0.0))
        _auto_bahn(root)
        for nm, key, pose in (("Emil", "emil", "stehen"), ("Lara", "lara", "stehen"), ("Wolff", "wolff", "stehen")):
            R = C.baue(nm, key, pose=pose)
            T.merge_rig(R)
            rigs[nm] = rig_names(R)
    elif which == "auto":
        HOF.strasse()
        T.flatten_static()
        _auto_getrennt(lambda: HOF.auto("blaues_auto", loc=(HOF.SPUR_X, 0, 0), rot=0, innen=True, glas=True,
                                        fenster_hr=True))
        for nm, key, pose in (("Ben", "ben", "sitzen"), ("Fahrer", "fahrer", "sitzen")):
            R = C.baue(nm, key, pose=pose)
            T.merge_rig(R)
            rigs[nm] = rig_names(R)
    cam = T.camera(lens=15)
    H = C.pov_haende(cam)
    for k, v in list(H.items()):
        if hasattr(v, "name"):
            H[k] = v.name
    rigs["_pov"] = {k: v for k, v in H.items() if isinstance(v, str)}
    hand_rig = bpy.data.objects["pov_rig"]
    T.merge_children(bpy.data.objects["pov_hand_r"], recursive=True)
    hand_rig.hide_render = False
    # versteckte (zusammengeführte) Originale endgültig entfernen, Datei klein halten
    for o in [o for o in bpy.data.objects if o.hide_render and o.type == "MESH"]:
        bpy.data.objects.remove(o, do_unlink=True)
    bpy.ops.outliner.orphans_purge(do_recursive=True) if hasattr(bpy.ops.outliner, "orphans_purge") else None
    json.dump(rigs, open(out.replace(".blend", ".json"), "w"), indent=1)
    bpy.ops.wm.save_as_mainfile(filepath=out, compress=True)
    print("gespeichert", out, len(bpy.data.objects), "Objekte")


if __name__ == "__main__":
    main()
