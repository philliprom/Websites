"""Baut das Bühnenbild einer Kurzfolge einmal und speichert es als .blend (schnelles Laden je Einstellung).

  FOLGE=<name> EGL_PLATFORM=surfaceless bl/bin/python build_base.py <set> <folge>/build/<set>.blend

Was in ein Set gehört, steht in kulisse.py der Folge: SETS = {set: dict(modul=…, figuren=[(Name, Besetzung, Pose), …])}, dazu
BESETZUNG (Figuren, die es nur in dieser Folge gibt). modul.anziehen(name, besetzung, R) darf eine Figur nach dem Bau ergänzen.
Unbewegtes wird zu einer Mesh verschmolzen (Flächen mit Textur bleiben einzeln), Bewegliches je Drehpunkt eine Mesh,
Figuren je Gelenk. Daneben <ausgabe>.json mit den Namen der Gelenke je Figur.
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import pfad  # noqa: E402,F401
import bpy  # noqa: E402

import cast as C  # noqa: E402
import kulisse as K  # noqa: E402
import toon as T  # noqa: E402
from figur import _uv_leer  # noqa: E402

RIG_KEYS = ("root", "becken", "torso", "hals", "kopf", "mund", "schulter_l", "schulter_r", "ellbogen_l", "ellbogen_r",
            "hand_l", "hand_r", "huefte_l", "huefte_r", "knie_l", "knie_r", "bart", "mund_grinsen", "mund_schock",
            "kapuze", "kapuze_unten", "brille", "kritzel", "muetze", "stacheln", "geweih", "lichter", "lichter_a",
            "lichter_b", "gurke_l", "gurke_r", "umhang")
ANIM = ("kopf", "hals", "torso", "mund", "augen", "pupillen", "brauen", "schulter_l", "schulter_r", "ellbogen_l",
        "ellbogen_r", "hand_l", "hand_r", "huefte_l", "huefte_r", "knie_l", "knie_r", "becken", "lider", "bart",
        "mund_grinsen", "mund_schock", "kapuze", "kapuze_unten", "brille", "kritzel", "muetze", "stacheln", "geweih",
        "lichter", "lichter_a", "lichter_b", "gurke_l", "gurke_r", "umhang")


def rig_names(R):
    out = {k: R[k].name for k in RIG_KEYS if k in R}
    for k in ("augen", "pupillen", "brauen", "lider"):
        out[k] = [o.name for o in R.get(k, [])]
    return out


def figuren(liste, modul):
    rigs = {}
    for nm, key, pose in liste:
        R = C.baue(nm, key, pose=pose)
        if hasattr(modul, "anziehen"):
            modul.anziehen(nm, key, R)
            _uv_leer(R["root"])
        T.merge_rig(R, animated=ANIM)
        rigs[nm] = rig_names(R)
    return rigs


def schattenlos(anf):
    """Wände und Decken (Namensanfänge OHNE_SCHATTEN des Sets) werfen keinen Schatten: So fällt Licht ins Zimmer, und Möbel und Figuren
    werfen sichtbare Schatten auf den Boden. Diese Teile werden gesondert zu einer Mesh verschmolzen."""
    bpy.context.view_layer.update()                          # sonst gelten frisch gebaute Teile noch als „am Ursprung“
    teile = [o for o in bpy.context.scene.objects if o.type == "MESH" and o.name.startswith(tuple(anf)) and not o.data.uv_layers]
    himmel = [o for o in bpy.context.scene.objects if o.type == "MESH" and o.name.startswith("himmel") and o.data.uv_layers]      # bleibt eigenes Teil
    for o in teile + himmel:
        mw = o.matrix_world.copy()
        o.parent = None
        o.matrix_world = mw
        for col in list(o.users_collection):
            col.objects.unlink(o)
    T.flatten_static()
    for o in himmel:
        bpy.context.scene.collection.objects.link(o)
        o.display.show_shadows = False
    piv = T.empty("ohne_schatten")
    for o in teile:
        bpy.context.scene.collection.objects.link(o)
        o.parent = piv
    bpy.context.view_layer.update()
    ob = T.merge_children(piv, name="set_ohne_schatten") if teile else None
    if ob is not None:
        ob.display.show_shadows = False


def main():
    which, out = sys.argv[-2], sys.argv[-1]
    T.reset()
    T.setup(res=(720, 1280), aa="FXAA")
    if which not in K.SETS:
        raise SystemExit(f"unbekanntes Set {which}, vorhanden: {sorted(K.SETS)}")
    C.EXTRA.update(getattr(K, "BESETZUNG", {}))
    S, figs = K.SETS[which]["modul"], K.SETS[which]["figuren"]
    S.bauen()
    schattenlos(getattr(S, "OHNE_SCHATTEN", ("ohne_schatten_",)))
    bew = S.beweglich()
    for piv in bew:   # Teile mit Bildtextur behalten ihre UVs nur, wenn alle Teile eine UV-Ebene haben
        for o in piv.children_recursive:
            if o.type == "MESH" and not o.data.uv_layers:
                o.data.uv_layers.new(name="UVMap")
    for piv in bew:   # bewegliche Unter-Drehpunkte (Elch-Kopf, Flammen) bleiben eigene Teile
        T.merge_children(piv, recursive=True, keep=[q for q in bew if q is not piv])
    rigs = figuren(figs, S)
    T.camera(lens=35)
    for o in [o for o in bpy.data.objects if o.hide_render and o.type == "MESH"]:
        bpy.data.objects.remove(o, do_unlink=True)
    if hasattr(bpy.ops.outliner, "orphans_purge"):
        bpy.ops.outliner.orphans_purge(do_recursive=True)
    json.dump(rigs, open(out.replace(".blend", ".json"), "w"), indent=1)
    json.dump([p.name for p in bew if p.parent is None], open(out.replace(".blend", "_beweglich.json"), "w"))
    bpy.context.preferences.filepaths.save_version = 0   # keine .blend1-Sicherungen (Platz)
    bpy.ops.wm.save_as_mainfile(filepath=out, compress=True)
    print("gespeichert", out, len(bpy.data.objects), "Objekte")


if __name__ == "__main__":
    main()
