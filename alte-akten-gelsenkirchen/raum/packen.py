"""3D-Standbilder fürs Repo klein machen: raum/bild/<name>.png + .npy -> .jpg (Qualität 92) + .npz (Tiefe in Metern, float16)."""
import glob
import os

import numpy as np
from PIL import Image

HERE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "bild")
for p in sorted(glob.glob(os.path.join(HERE, "*.png"))):
    n = p[:-4]
    if os.path.exists(n + ".jpg") and os.path.getmtime(n + ".jpg") > os.path.getmtime(p):
        continue
    if not os.path.exists(n + ".npy"):
        continue
    Image.open(p).convert("RGB").save(n + ".jpg", quality=92)
    np.savez_compressed(n + ".npz", z=np.minimum(np.load(n + ".npy"), 200).astype(np.float16))
    print(os.path.basename(n), os.path.getsize(n + ".jpg") // 1024, "KB,", os.path.getsize(n + ".npz") // 1024, "KB")
