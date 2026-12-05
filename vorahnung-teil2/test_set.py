"""Testbilder eines Grund-Sets ohne Zeitleiste (Kamera frei setzen, Objekte verschieben/drehen).

  EGL_PLATFORM=surfaceless bl/bin/python test_set.py <set.blend> <ausgabe.png> <ansichten.json> [breite]

ansichten.json: [{"name": "a", "pos": [x,y,z], "ziel": [x,y,z], "lens": 30,
                  "setze": {"objekt": {"loc": [..], "rot": [grad x, y, z], "scale": [..], "hide": true}},
                  "farbe": {"Material": "#rrggbb"}, "glas_aus": true}, ...]
Alle Ansichten werden nebeneinander zu einem Kontaktbogen zusammengesetzt (PIL).
"""
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import bpy  # noqa: E402
from mathutils import Vector  # noqa: E402

import toon as T  # noqa: E402

LOOK = {"bahn": dict(bg="#a9cbe8", light=(0.45, -0.5, 0.72), shadow=0.35, cavity=True),
        "schule": dict(bg="#a9cbe8", light=(-0.5, -0.4, 0.75), shadow=0.35, cavity=True)}


def main():
    blend, out, views = sys.argv[-3:] if not sys.argv[-1].isdigit() else sys.argv[-4:-1]
    breite = int(sys.argv[-1]) if sys.argv[-1].isdigit() else 540
    vs = json.load(open(views))
    bilder = []
    for k, v in enumerate(vs):
        bpy.ops.wm.open_mainfile(filepath=blend)
        set_name = os.path.basename(blend).replace(".blend", "")
        lk = LOOK.get(set_name, LOOK["bahn"])
        sc = T.setup(res=(breite, int(breite * 16 / 9)), aa="FXAA", bg=lk["bg"], shadow=lk["shadow"], light=lk["light"],
                     cavity=lk["cavity"])
        cam = sc.camera
        cam.data.clip_end = 4000.0
        cam.location = Vector(v["pos"])
        cam.data.lens = v.get("lens", 24)
        T.look_at(cam, v["ziel"], roll=v.get("roll", 0.0))
        O = bpy.data.objects
        rig = O.get("pov_rig")
        if rig is not None:
            rig.location = (0, -0.6 if not v.get("handy") else 0.0, 0)
        for nm, d in v.get("setze", {}).items():
            o = O.get(nm)
            if o is None:
                print("fehlt:", nm)
                continue
            if "loc" in d:
                o.location = Vector(d["loc"])
            if "rot" in d:
                o.rotation_euler = [math.radians(a) for a in d["rot"]]
            if "scale" in d:
                o.scale = d["scale"]
            if d.get("hide"):
                o.hide_render = True
        for mn, col in v.get("farbe", {}).items():
            m = bpy.data.materials.get(mn)
            if m is not None:
                m.diffuse_color = (*T.srgb(col)[:3], 1.0)
        if v.get("glas_aus"):
            for o in O:
                if "_glas_" in o.name and o.name.startswith("blaues_auto"):
                    o.hide_render = True
        # unbenutzte Figuren weg
        for nm in ("Wolff_s", "Emil_s", "Lara_s", "Emil", "Lara", "Wolff"):
            r = O.get(f"{nm}_root")
            if r is not None and nm not in v.get("figuren", {}):
                r.location = (0, -80, -40)
        for nm, (pos, rot) in v.get("figuren", {}).items():
            r = O.get(f"{nm}_root")
            if r is not None:
                r.location = Vector(pos)
                r.rotation_euler = (0, 0, math.radians(rot))
        p = os.path.join(os.path.dirname(out), f"_t{k}.png")
        sc.render.filepath = p
        sc.render.image_settings.file_format = "PNG"
        bpy.ops.render.render(write_still=True)
        bilder.append((v.get("name", str(k)), p))
    import subprocess
    subprocess.run(["python3", os.path.join(HERE, "kontakt.py"), out] + [f"{nm}={p}" for nm, p in bilder], check=True)
    for _, p in bilder:
        os.remove(p)
    print("Kontaktbogen", out)


if __name__ == "__main__":
    main()
