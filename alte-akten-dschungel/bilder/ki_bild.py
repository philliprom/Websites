"""Bilder rechnen (FLUX.2-klein-4B): ki_bild.py <seed> <name>:<W|N|Q> … -> $BILDER/roh/<name>_<seed>.png (überspringt vorhandene)
W = weite Szene 832×1472, N = Nahaufnahme 704×1248, Q = Quadrat (Blätterdach von oben).
Reihenfolge der Namen = Wichtigkeit. Datei bilder/HALT anlegen: hört nach dem laufenden Bild auf."""
import os, sys, time
S = os.environ["WERKZEUG"]                              # Ordner mit models/ und bilder/
B = os.environ.get("BILDER", S + "/bilder")
import torch
from diffusers import Flux2KleinPipeline
torch.set_num_threads(int(os.environ.get("THREADS", 4)))
seed, namen = int(sys.argv[1]), sys.argv[2:]
GR = {"W": (832, 1472), "N": (704, 1248), "Q": (1024, 1024)}
T = torch.load(B + "/text.pt")
pipe = Flux2KleinPipeline.from_pretrained(S + "/models/klein", text_encoder=None, tokenizer=None, torch_dtype=torch.bfloat16)
pipe.set_progress_bar_config(disable=True)
os.makedirs(B + "/roh", exist_ok=True)
for n, g in (q.split(":") for q in namen):
    b, h = GR[g]
    p = f"{B}/roh/{n}_{seed}.png"
    if os.path.exists(p): continue
    if os.path.exists(B + "/HALT"): print("angehalten"); break
    t = time.time(); schritte = []
    with torch.inference_mode():
        im = pipe(prompt_embeds=T[n], width=b, height=h, num_inference_steps=4, guidance_scale=1.0,
                  generator=torch.Generator("cpu").manual_seed(seed),
                  callback_on_step_end=lambda q, i, tt, k: (schritte.append(time.time() - t), k)[1]).images[0]
    im.save(p); print(f"{n}_{seed} {b}x{h} {time.time()-t:.0f} s (Schritte bis {schritte[-1]:.0f} s)", flush=True)
print("FERTIG", flush=True)
