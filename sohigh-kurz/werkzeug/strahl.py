import bpy, sys
from mathutils import Vector
bpy.ops.wm.open_mainfile(filepath=sys.argv[-1])
sc = bpy.context.scene; dg = bpy.context.evaluated_depsgraph_get()
L = Vector((0.45, -0.5, 0.75)).normalized()
for p in ((-1.0, 5.9, 2.6), (1.5, 5.9, 2.6), (0.0, 5.9, 1.2), (3.3, 5.9, 2.8), (0, 3, 0.02), (-3.9, 1, 2.8)):
    q = Vector(p); out = []
    for _ in range(6):
        hit, loc, n, i, ob, m = sc.ray_cast(dg, q + L * 0.02, L, distance=80)
        if not hit: break
        out.append((ob.name, tuple(round(v, 2) for v in loc), ob.display.show_shadows)); q = loc
    print("PUNKT", p, out)
