"""Bilder rechnen (FLUX.2-klein-4B): ki_bild.py <seed> <name>:<W|N|Q> … -> $BILDER/roh/<name>_<seed>.png (überspringt vorhandene)
W = weite Szene 832×1472, N = Nahaufnahme 704×1248, Q = Quadrat (Blätterdach von oben).
Bilder aus prompts.AUS entstehen aus einem fertigen Bild: Ausgangsbild ist roh/<quelle>_<seed>.png, sonst die neueste Fassung davon
(oder QUELLE="haus=12,leiter=11"). Ein Bild bekommt dann genau dessen Größe.
Reihenfolge der Namen = Wichtigkeit. Datei bilder/HALT anlegen: hört nach dem laufenden Bild auf."""
import glob, os, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
S = os.environ["WERKZEUG"]                              # Ordner mit models/ und bilder/
B = os.environ.get("BILDER", S + "/bilder")
import torch
from diffusers import Flux2KleinPipeline
from PIL import Image
from prompts import AUS
torch.set_num_threads(int(os.environ.get("THREADS", 4)))
seed, namen = int(sys.argv[1]), sys.argv[2:]
GR = {"W": (832, 1472), "N": (704, 1248), "Q": (1024, 1024)}
T = torch.load(B + "/text.pt")
pipe = Flux2KleinPipeline.from_pretrained(S + "/models/klein", text_encoder=None, tokenizer=None, torch_dtype=torch.bfloat16)
pipe.set_progress_bar_config(disable=True)
os.makedirs(B + "/roh", exist_ok=True)
QU = dict(q.split("=") for q in os.environ.get("QUELLE", "").split(",") if q)


def ausgangsbild(n):
    a = AUS[n]
    k = [f"{B}/roh/{a}_{QU[a]}.png"] if a in QU else [f"{B}/roh/{a}_{seed}.png"] + sorted(glob.glob(f"{B}/roh/{a}_*.png"), key=os.path.getmtime)[::-1]
    return Image.open(next(p for p in k if os.path.exists(p))).convert("RGB")


for n, g in (q.split(":") for q in namen):
    b, h = GR[g]
    p = f"{B}/roh/{n}_{seed}.png"
    if os.path.exists(p): continue
    if os.path.exists(B + "/HALT"): print("angehalten"); break
    t = time.time(); schritte = []; mit = {}
    if n in AUS:
        mit = dict(image=[ausgangsbild(n)]); b, h = mit["image"][0].size
    with torch.inference_mode():
        im = pipe(**mit, prompt_embeds=T[n], width=b, height=h, num_inference_steps=4, guidance_scale=1.0,
                  generator=torch.Generator("cpu").manual_seed(seed),
                  callback_on_step_end=lambda q, i, tt, k: (schritte.append(time.time() - t), k)[1]).images[0]
    im.save(p); print(f"{n}_{seed} {b}x{h} {time.time()-t:.0f} s (Schritte bis {schritte[-1]:.0f} s)", flush=True)
print("FERTIG", flush=True)
