"""Baut die Grund-Szenen von SO HIGH einmal und speichert sie als .blend (schnelles Laden je Einstellung).

  EGL_PLATFORM=surfaceless bl/bin/python build_base.py zimmer|strasse|kiosk <ausgabe.blend>

Unbewegtes wird zu einer Mesh verschmolzen (Flächen mit Textur bleiben einzeln), Bewegliches je Drehpunkt eine Mesh,
Figuren je Gelenk. Daneben <ausgabe>.json mit den Namen der Gelenke je Figur.
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import bpy  # noqa: E402

import cast as C  # noqa: E402
import toon as T  # noqa: E402

RIG_KEYS = ("root", "becken", "torso", "hals", "kopf", "mund", "schulter_l", "schulter_r", "ellbogen_l", "ellbogen_r",
            "hand_l", "hand_r", "huefte_l", "huefte_r", "knie_l", "knie_r", "bart", "mund_grinsen", "mund_schock",
            "kapuze", "kapuze_unten", "brille", "kritzel")
ANIM = ("kopf", "hals", "torso", "mund", "augen", "pupillen", "brauen", "schulter_l", "schulter_r", "ellbogen_l",
        "ellbogen_r", "hand_l", "hand_r", "huefte_l", "huefte_r", "knie_l", "knie_r", "becken", "lider", "bart",
        "mund_grinsen", "mund_schock", "kapuze", "kapuze_unten", "brille", "kritzel")


def rig_names(R):
    out = {k: R[k].name for k in RIG_KEYS if k in R}
    for k in ("augen", "pupillen", "brauen", "lider"):
        out[k] = [o.name for o in R.get(k, [])]
    return out


def figuren(liste):
    rigs = {}
    for nm, key, pose in liste:
        R = C.baue(nm, key, pose=pose)
        T.merge_rig(R, animated=ANIM)
        rigs[nm] = rig_names(R)
    return rigs


def main():
    which, out = sys.argv[-2], sys.argv[-1]
    T.reset()
    T.setup(res=(720, 1280), aa="FXAA")
    if which == "zimmer":
        import set_zimmer as S
        figs = [("Gamer_s", "gamer3_s", "sitzen"), ("Gamer", "gamer3", "stehen")]
    elif which == "strasse":
        import set_strasse as S
        figs = [("Gamer", "gamer3", "stehen"), ("Oma", "oma3", "stehen"), ("Kind1", "kind1", "stehen"),
                ("Kind2", "kind2", "stehen"), ("Mutter", "mutter", "stehen"), ("Typ", "typ", "stehen"),
                ("Polizist", "polizist", "stehen"), ("Polizistin", "polizistin", "stehen"),
                ("Muellmann", "muellmann3", "stehen")]
    elif which == "kiosk":
        import set_kiosk as S
        figs = [("Gamer", "gamer3", "stehen"), ("Kassierer", "kassierer3", "stehen")]
    elif which == "flur":
        import set_flur as S
        figs = [("Gamer", "gamer", "stehen")]
    else:
        raise SystemExit(f"unbekanntes Set {which}")
    S.bauen()
    T.flatten_static()
    for piv in S.beweglich():
        T.merge_children(piv, recursive=True)
    rigs = figuren(figs)
    T.camera(lens=35)
    for o in [o for o in bpy.data.objects if o.hide_render and o.type == "MESH"]:
        bpy.data.objects.remove(o, do_unlink=True)
    if hasattr(bpy.ops.outliner, "orphans_purge"):
        bpy.ops.outliner.orphans_purge(do_recursive=True)
    json.dump(rigs, open(out.replace(".blend", ".json"), "w"), indent=1)
    bpy.ops.wm.save_as_mainfile(filepath=out, compress=True)
    print("gespeichert", out, len(bpy.data.objects), "Objekte")


if __name__ == "__main__":
    main()
