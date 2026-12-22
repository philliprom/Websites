"""3D-Standbilder fürs Repo klein machen: raum/bild/<name>.png + .npy -> .jpg (Qualität 92) + .npz (Tiefe in Metern, float16)."""
import glob
import os

import numpy as np
from PIL import Image

import unterwasser

HERE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "bild")
LUFT = {"wrack3d": unterwasser.wasser, "meeresgrund": unterwasser.wasser, "dschungel3d": unterwasser.nebel}       # Wasser und Nebel erst hier, nach der Tiefe
for p in sorted(glob.glob(os.path.join(HERE, "*.png"))):
    n = p[:-4]
    if os.path.exists(n + ".jpg") and os.path.getmtime(n + ".jpg") > os.path.getmtime(p):
        continue
    im = Image.open(p).convert("RGB")
    if os.path.basename(n) in LUFT:
        L = LUFT[os.path.basename(n)](np.asarray(im.convert("L")).astype(np.float32) / 255, np.load(n + ".npy"))
        im = Image.fromarray((L * 255 + np.random.default_rng(2).uniform(0, 1, L.shape)).clip(0, 255).astype(np.uint8)).convert("RGB")
    im.save(n + ".jpg", quality=92)
    if not os.path.exists(n + ".npy"):                                  # Draufsichten und Karten brauchen keine Tiefe
        print(os.path.basename(n), "ohne Tiefe")
        continue
    np.savez_compressed(n + ".npz", z=np.minimum(np.load(n + ".npy"), 400).astype(np.float16))
    print(os.path.basename(n), os.path.getsize(n + ".jpg") // 1024, "KB,", os.path.getsize(n + ".npz") // 1024, "KB")
