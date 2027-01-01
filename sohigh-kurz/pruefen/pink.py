"""Sucht in allen gerechneten Bildern nach dem Pink fehlender Texturen.   FOLGE=x python3 -B pruefen/pink.py [-a]"""
import glob
import json
import os
import sys
from multiprocessing import Pool

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from PIL import Image

import pfad


def eins(p):
    im = Image.open(p)
    im.draft("RGB", (270, 480))
    a = np.asarray(im.convert("RGB")).astype(int)
    m = (a[..., 0] > 200) & (a[..., 2] > 200) & (a[..., 1] < 45)
    return p, float(m.mean() * 100)


if __name__ == "__main__":
    ps = sorted(glob.glob(os.path.join(pfad.BUILD, "frames", "f_*.jpg")))
    with Pool(4) as po:
        r = po.map(eins, ps, 32)
    ab = [(round(s["t0"] * 30) + 1, s["id"]) for s in json.load(open(os.path.join(pfad.BUILD, "shots.json")))]
    je = {}
    for p, m in r:
        i = ([k for a, k in ab if a <= int(p[-9:-4])] or ["?"])[-1]
        e = je.setdefault(i, [0, 0, 0.0])
        e[0] += 1
        e[1] += m > 0.03
        e[2] = max(e[2], m)
    for i, (n, k, mx) in je.items():
        if k or "-a" in sys.argv:
            print(f"{i:20s} {k:3d}/{n:3d} Bilder mit Pink, höchstens {mx:.2f} %")
    print(len(ps), "Bilder geprüft,", sum(k for _, k, _ in je.values()), "auffällig")
