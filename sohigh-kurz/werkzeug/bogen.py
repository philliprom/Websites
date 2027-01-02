"""bogen.py <folge> [ids,…] [breite]: Probebilder als Kontaktbögen zu je 9 Einstellungen -> z34/<folge>_0.jpg …"""
import glob, json, sys
from PIL import Image, ImageDraw
F = sys.argv[1]; B = f'/home/user/Websites/sohigh-kurz/folgen/{F}/build/'
ids = [s['id'] for s in json.load(open(B + 'shots.json'))]
if len(sys.argv) > 2 and sys.argv[2] != 'alle': ids = [i for i in ids if i in sys.argv[2].split(',')]
w = int(sys.argv[3]) if len(sys.argv) > 3 else 250
h = w * 16 // 9; je = 2250 // w
for teil in range((len(ids) + je - 1) // je):
    sub = ids[teil * je:teil * je + je]
    im = Image.new('RGB', (w * len(sub), h * 3 + 18), (30, 30, 30)); d = ImageDraw.Draw(im)
    for i, s in enumerate(sub):
        fs = sorted(glob.glob(B + f'test/test_{s}_*.png'))
        d.text((i * w + 4, 2), s, fill=(255, 255, 0))
        for j, f in enumerate(fs[:3]): im.paste(Image.open(f).convert('RGB').resize((w, h)), (i * w, 18 + j * h))
    im.save(f'/tmp/claude-0/s/893064892206/scratchpad/z34/{F}_{teil}.jpg', quality=86); print(f'{F}_{teil}.jpg', im.size)
