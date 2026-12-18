"""Kontaktbogen aus Einzelbildern: python3 kontakt.py <ausgabe.png> name=bild.png ..."""
import sys

from PIL import Image, ImageDraw

out = sys.argv[1]
bilder = [a.split("=", 1) for a in sys.argv[2:]]
ims = [Image.open(p).convert("RGB") for _, p in bilder]
w, h = ims[0].size
cols = min(len(ims), 4)
rows = (len(ims) + cols - 1) // cols
sheet = Image.new("RGB", (cols * w, rows * h), (0, 0, 0))
for i, (im, (nm, _)) in enumerate(zip(ims, bilder)):
    sheet.paste(im, ((i % cols) * w, (i // cols) * h))
    ImageDraw.Draw(sheet).text(((i % cols) * w + 8, (i // cols) * h + 8), nm, fill=(255, 255, 0))
sheet.save(out)
