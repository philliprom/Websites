"""Das gerahmte Foto von dir (Büro, Küche, Nachrichten, Bundestag): build/tex/foto.png

  EGL_PLATFORM=surfaceless <Blender-Python> foto.py"""
import os

import bpy

import bau as B
import cast as C
import kulissen as Q
from bau import mat

if __name__ == "__main__":
    B.leeren(); B.einrichten(480, 24, int(os.environ.get("FAEDEN", 2))); s = bpy.context.scene; s.render.resolution_y = 600; Q.wand("w", -2, 2, 0, 3, .9, mat("#7fb0d8", .9, .1), 1.); f = C.figur("du", sitz=True)
    f.pose(ort=(0, 0, 0), kopf=(-2, 0, -4), lid=.16, braue=.5, blick=(0, .02), mund=dict(b=.074, o=.030, k=.030, zahn=True, z=-.112))
    B.lampe("a", "AREA", (-1.2, -1.6, 2.2), 60, "#fff1dc", 1., (0, 0, 1.1)); B.lampe("b", "AREA", (1.4, -1.2, 1.5), 22, "#cfe2ff", 1., (0, 0, 1.1)); B.welt("#dfe9f5", .5); B.kamera((0, -1.55, 1.16), (0, 0, 1.13), 62); s.render.image_settings.file_format = "PNG"; s.render.filepath = os.path.dirname(os.path.abspath(__file__)) + "/build/tex/foto.png"; bpy.ops.render.render(write_still=True)
