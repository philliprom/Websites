"""Baut die Grund-Szenen von SO HIGH einmal und speichert sie als .blend (schnelles Laden je Einstellung).

  EGL_PLATFORM=surfaceless bl/bin/python build_base.py zimmer|strasse|markt|schlange|kiosk|eltern|nachbarn|praxis|bus|zimmer2|casting|aufzug|heiligabend <ausgabe.blend>
  „In dieser Stadt“: stadt|zimmer|kiosknacht|busnacht|praxisnacht|omanacht
  „Das Last-Minute-Geschenk“: tanke|zimmerpack|bescherung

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
            "kapuze", "kapuze_unten", "brille", "kritzel", "muetze", "stacheln", "geweih", "lichter", "lichter_a",
            "lichter_b", "gurke_l", "gurke_r")
ANIM = ("kopf", "hals", "torso", "mund", "augen", "pupillen", "brauen", "schulter_l", "schulter_r", "ellbogen_l",
        "ellbogen_r", "hand_l", "hand_r", "huefte_l", "huefte_r", "knie_l", "knie_r", "becken", "lider", "bart",
        "mund_grinsen", "mund_schock", "kapuze", "kapuze_unten", "brille", "kritzel", "muetze", "stacheln", "geweih",
        "lichter", "lichter_a", "lichter_b", "gurke_l", "gurke_r")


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
        figs = [("Gamer_s", "gamer4_s", "sitzen"), ("Gamer", "gamer4", "stehen"), ("Kassierer", "kassierer4", "stehen")]
    elif which == "strasse":
        import set_strasse as S
        figs = [("Gamer", "gamer4", "stehen"), ("Kassierer", "kassierer4", "stehen"), ("Oma", "oma4", "stehen"),
                ("Kind1", "kind1r", "stehen"), ("Kind2", "kind2r", "stehen")]
    elif which == "markt":   # Folge 6: Weihnachtsmarkt (Straßen-Set mit Buden und Karussell)
        import set_strasse as S
        S.MARKT = True
        figs = [("Gamer", "gamer4", "stehen"), ("Gamerk_s", "gamer4", "sitzen"), ("Kassierer", "kassierer4", "stehen"),
                ("Oma", "oma4", "stehen"), ("Kind1", "kind1", "stehen"), ("Kind2", "kind2", "stehen"),
                ("Kind3", "kind3", "stehen"), ("Kind4", "kind4", "stehen")]
    elif which == "schlange":   # Folge 7: Weihnachtsmarkt mit Weihnachtsmann-Hütte und Schlange
        import set_strasse as S
        S.MARKT = True
        S.SCHLANGE = True
        figs = [("Gamer", "gamer4", "stehen"), ("Gamerk_s", "gamer4", "sitzen"), ("WM_s", "weihnachtsmann", "sitzen"),
                ("Oma", "oma4", "stehen"), ("Mutter1", "mutter", "stehen"), ("Mutter2", "mutter2", "stehen")] + \
               [(f"Kind{k}", f"kind{k}", "stehen") for k in range(1, 8)]
    elif which == "kiosk":
        import set_kiosk as S
        figs = [("Gamer", "gamer4", "stehen"), ("Kassierer", "kassierer4", "stehen")]
    elif which == "eltern":
        import set_eltern as S
        figs = [("Gamer", "gamer4", "stehen"), ("Mama", "mama", "stehen"), ("Papa", "papa", "sitzen")]
    elif which == "nachbarn":   # Folge 8: Nachbarhaus Nr. 13 (Elternhaus-Grundriss), Kaffeetafel am dritten Advent
        import set_eltern as S
        S.NACHBARN = True
        figs = [("Gamer", "gamer4", "stehen"), ("Gamer_s", "gamer4", "sitzen"), ("Gabi", "gabi", "stehen"),
                ("Bernd_s", "bernd", "sitzen"), ("Oma", "oma8", "stehen"), ("Kind1_s", "kind1", "sitzen"),
                ("Kind2_s", "kind3", "sitzen"), ("Kind3_s", "kind5", "sitzen")]
    elif which == "praxis":   # Staffel 2, Folge 1: Tierarztpraxis (Wartezimmer, Behandlungszimmer, draußen)
        import set_praxis as S
        figs = [("Gamer", "gamer_s2", "stehen"), ("Gamer_s", "gamer_s2", "sitzen"), ("Oma_s", "oma_s2", "sitzen"),
                ("Typ_s", "typ_s2", "sitzen"), ("Typ", "typ_s2", "stehen"), ("Empfang", "empfang", "stehen"),
                ("Tierarzt", "tierarzt", "stehen")]
    elif which == "bus":   # Staffel 2, Folge 2: im Bus und an der Haltestelle
        import set_bus as S
        figs = [("Gamer", "gamer_s2", "stehen"), ("Gamer_s", "gamer_s2", "sitzen"), ("Oma_s", "oma_s2", "sitzen"),
                ("Kontrolleur", "kontrolleur", "stehen"), ("Typ_s", "typ_s2", "sitzen"),
                ("Mutter_s", "mutter_s2", "sitzen")]
    elif which == "zimmer2":   # Staffel 2, Folge 2: abends im Zimmer, der Kontrolleur sitzt auf dem Bett
        import set_zimmer as S
        S.BILD_MONI = ("bildschirm_spiel.png", "bildschirm_stream8.png")
        figs = [("Gamer_s", "gamer_s2", "sitzen"), ("Kontrolleur_s", "kontrolleur", "sitzen")]
    elif which == "casting":   # Staffel 2, Folge 3: Warteraum mit Maske und Casting-Raum
        import set_casting as S
        figs = [("Gamer", "gamer_s2", "stehen"), ("Gamer_s", "gamer_s2", "sitzen"), ("Maske", "maske", "stehen"),
                ("Regie", "regisseur", "stehen"), ("Regie_s", "regisseur", "sitzen")] + \
               [(f"Zombie{k}", f"zombie{k}", "stehen") for k in range(1, 5)] + \
               [(f"Zombie{k}_s", f"zombie{k}", "sitzen") for k in range(1, 5)]
    elif which == "aufzug":   # Staffel 2, Folge 4: Aufzugskabine und Hausflur
        import set_aufzug as S
        figs = [("Gamer", "gamer_s2", "stehen"), ("Oma", "oma_s2", "stehen"), ("Anzug", "anzug", "stehen"),
                ("Anzug_s", "anzug", "sitzen"), ("Techniker", "techniker", "stehen")]
    elif which == "heiligabend":   # Weihnachts-Special: Omas Wohnzimmer an Heiligabend (Grundriss wie Folge 8)
        import set_eltern as S
        S.HEILIGABEND = True
        figs = [("Gamer", "gamer_hl", "stehen"), ("Gamer_s", "gamer_hl", "sitzen"), ("Oma", "oma8", "stehen"),
                ("Opa_s", "opa", "sitzen"), ("Mama", "mama_hl", "stehen"), ("Papa", "papa_hl", "stehen"),
                ("Bernd_s", "bernd", "sitzen"), ("Gabi_s", "gabi", "sitzen")]
    elif which == "stadt":   # „In dieser Stadt“: die Straße bei Nacht, alle Fenster erleuchtet, Rednerpult
        import set_strasse as S
        S.TAG = False
        S.STADT = True
        figs = [("Oma", "oma_m", "stehen"), ("Kassierer", "kassierer_m", "stehen"),
                ("Kontrolleur", "kontrolleur_m", "stehen"), ("Tierarzt", "tierarzt_m", "stehen"),
                ("Buerger", "buergermeister", "stehen"), ("Gabi", "gabi_m", "stehen"), ("Bernd", "bernd_m", "stehen"),
                ("Mutter", "mutter_m", "stehen"), ("Kind1", "kind1_m", "stehen"), ("Kind2", "kind3_m", "stehen"),
                ("Kind3", "kind5_m", "stehen")]
    elif which == "zimmernacht":   # „In dieser Stadt“: dein Zimmer nachts (Monitore abschaltbar), Oma zieht den Stecker
        import set_zimmer as S
        S.STADT = True
        S.BILD_MONI = ("bildschirm_spiel.png", "bildschirm_chat.png")
        figs = [("Gamer_s", "gamer_s2", "sitzen"), ("Gamer", "gamer_s2", "stehen"), ("Oma", "oma_m", "stehen")]
    elif which == "kiosknacht":
        import set_kiosk as S
        figs = [("Kassierer", "kassierer_m", "stehen")]
    elif which == "busnacht":
        import set_bus as S
        figs = [("Kontrolleur", "kontrolleur_m", "stehen")]
    elif which == "praxisnacht":
        import set_praxis as S
        S.TEDDY = True
        figs = [("Tierarzt", "tierarzt_m", "stehen")]
    elif which == "omanacht":   # „In dieser Stadt“: Oma strickt um vier Uhr morgens auf dem Sofa, Dackel mit Augenringen
        import set_eltern as S
        import props as P_
        S.HEILIGABEND = True
        S.STRICK = True
        P_.DACKEL_RINGE = "#4a3a55"
        figs = [("Oma_s", "oma_m", "sitzen")]
    elif which == "tanke":   # „Das Last-Minute-Geschenk“: Tankstelle am 23.12. kurz vor Mitternacht (innen und außen)
        import set_tanke as S
        figs = [("Gamer", "gamer_hl", "stehen"), ("Kassierer", "kassierer3", "stehen"),
                ("Buerger", "buergermeister", "stehen"), ("Oma", "oma8", "stehen"), ("Mama", "mama_hl", "stehen"),
                ("Papa", "papa_hl", "stehen"), ("Kontrolleur", "kontrolleur", "stehen"),
                ("Tierarzt", "tierarzt", "stehen"), ("Gabi", "gabi", "stehen"), ("Bernd", "bernd", "stehen"),
                ("Mutter", "mutter2", "stehen"), ("Kind1", "kind1", "stehen")]
    elif which == "zimmerpack":   # „Das Last-Minute-Geschenk“: nachts im Zimmer, du wickelst alles in Klebeband
        import set_zimmer as S
        S.STADT = True
        S.BILD_MONI = ("bildschirm_spiel.png", "bildschirm_chat.png")
        figs = [("Gamer_s", "gamer_hl", "sitzen")]
    elif which == "bescherung":   # „Das Last-Minute-Geschenk“: Bescherung an Heiligabend in Omas Wohnzimmer
        import set_eltern as S
        S.HEILIGABEND = True
        S.TAPE = True
        figs = [("Gamer_s", "gamer_hl", "sitzen"), ("Gamer", "gamer_hl", "stehen"), ("Oma", "oma8", "stehen"),
                ("Mama", "mama_hl", "stehen"), ("Papa", "papa_hl", "stehen"), ("Opa_s", "opa", "sitzen")]
    elif which == "flur":
        import set_flur as S
        figs = [("Gamer", "gamer", "stehen")]
    else:
        raise SystemExit(f"unbekanntes Set {which}")
    S.bauen()
    T.flatten_static()
    bew = S.beweglich()
    for piv in bew:   # Teile mit Bildtextur behalten ihre UVs nur, wenn alle Teile eine UV-Ebene haben
        for o in piv.children_recursive:
            if o.type == "MESH" and not o.data.uv_layers:
                o.data.uv_layers.new(name="UVMap")
    for piv in bew:   # bewegliche Unter-Drehpunkte (Elch-Kopf, Flammen) bleiben eigene Teile
        T.merge_children(piv, recursive=True, keep=[q for q in bew if q is not piv])
    rigs = figuren(figs)
    T.camera(lens=35)
    for o in [o for o in bpy.data.objects if o.hide_render and o.type == "MESH"]:
        bpy.data.objects.remove(o, do_unlink=True)
    if hasattr(bpy.ops.outliner, "orphans_purge"):
        bpy.ops.outliner.orphans_purge(do_recursive=True)
    json.dump(rigs, open(out.replace(".blend", ".json"), "w"), indent=1)
    bpy.context.preferences.filepaths.save_version = 0   # keine .blend1-Sicherungen (Platz)
    bpy.ops.wm.save_as_mainfile(filepath=out, compress=True)
    print("gespeichert", out, len(bpy.data.objects), "Objekte")


if __name__ == "__main__":
    main()
