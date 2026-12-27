"""Kulissen ansehen: schau.py <kulisse> <bild.jpg> x,y,z  x,y,z  mm [breite]"""
import os
import sys
import time

import bpy

import bau as B
import kulissen as Q  # noqa: F401
import orte as O

if __name__ == "__main__":
    t = time.time(); n, ziel = sys.argv[1:3]; o, z = (tuple(map(float, a.split(","))) for a in sys.argv[3:5]); mm = float(sys.argv[5]); br = int(sys.argv[6]) if len(sys.argv) > 6 else 405; B.leeren(); B.einrichten(br, 8, int(os.environ.get("FAEDEN", 2)))
    R = O.platz(n == "morgen") if n in ("platz", "morgen") else getattr(O, n)()
    if n == "platz": O.volk(R); [setattr(m[0], "hide_render", False) for m in R["volk"]]
    print("gebaut", round(time.time() - t, 1)); B.kamera(o, z, mm); B.bild(ziel); print("fertig", round(time.time() - t, 1), len(bpy.data.objects))
