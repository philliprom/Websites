"""Bildbeschreibungen einmal mit dem Textteil (Qwen3-4B) kodieren -> bilder/text.pt; danach wird der Textteil nicht mehr gebraucht."""
import os, sys, time
S = os.environ["WERKZEUG"]; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import torch
from diffusers import Flux2KleinPipeline
from prompts import P, STIL
torch.set_num_threads(4)
t = time.time()
pipe = Flux2KleinPipeline.from_pretrained(S + "/models/klein", transformer=None, vae=None, torch_dtype=torch.bfloat16)
print("geladen", round(time.time() - t), "s", flush=True)
out = {}
for k, v in P.items():
    t = time.time()
    with torch.inference_mode():
        e, ids = pipe.encode_prompt(prompt=v + STIL, device="cpu", num_images_per_prompt=1, max_sequence_length=256)
    out[k] = e.clone()
    print(k, tuple(e.shape), round(time.time() - t, 1), "s", flush=True)
torch.save(out, os.environ.get("BILDER", S + "/bilder") + "/text.pt"); print("FERTIG")
