"""Motive für das Profilbild rechnen (FLUX.2-klein-4B, Apache-2.0, quadratisch)

  WERKZEUG=<ordner mit models/klein> python motiv.py detektiv:1     -> $WERKZEUG/profil/roh/detektiv_1.png
"""
import os, sys, time
S = os.environ["WERKZEUG"]; os.makedirs(S + "/profil/roh", exist_ok=True)
import torch
from diffusers import Flux2KleinPipeline
torch.set_num_threads(4)
ST = " Photorealistic cinematic poster, dramatic low-key lighting, deep black background, strong rim light, high contrast, extremely detailed, sharp focus, perfectly centered square composition. No text, no letters, no logos."
P = {
 "detektiv": "Centered head-and-shoulders portrait of a human skull dressed as a 1940s detective, wearing a dark fedora hat and a trench coat with turned-up collar, a bony skeleton hand holds a big round magnifying glass in front of one eye socket, and through the lens one huge bulging living human eyeball stares straight into the camera, wicked wide grin, smoke curling behind the hat.",
 "auge": "One extremely wide open, crazy human eye staring through a big ragged round hole torn in the middle of an old yellowed paper file, torn paper edges curling outwards toward the camera, deep black shadow inside the hole around the eye, bright glowing iris, tiny blood vessels, hard side light on the paper fibres.",
 "kapuze": "Symmetrical head-and-shoulders front view of a mysterious figure in a heavy black hoodie, the hood frames a completely empty pitch-black oval void where the face should be, no face visible at all, coarse fabric texture, strong rim light on both edges of the hood, dark smoke behind.",
}
A = [q.split(":") for q in sys.argv[1:]]
f = S + "/profil/text.pt"
if not os.path.exists(f):
    t = time.time(); pipe = Flux2KleinPipeline.from_pretrained(S + "/models/klein", transformer=None, vae=None, torch_dtype=torch.bfloat16); out = {}
    for k, v in P.items():
        with torch.inference_mode(): out[k] = pipe.encode_prompt(prompt=v + ST, device="cpu", num_images_per_prompt=1, max_sequence_length=256)[0].clone()
    torch.save(out, f); del pipe; print("Text", round(time.time() - t), "s", flush=True)
T = torch.load(f); pipe = Flux2KleinPipeline.from_pretrained(S + "/models/klein", text_encoder=None, tokenizer=None, torch_dtype=torch.bfloat16); pipe.set_progress_bar_config(disable=True)
for n, s in A:
    p = f"{S}/profil/roh/{n}_{s}.png"
    if os.path.exists(p): continue
    t = time.time()
    with torch.inference_mode(): im = pipe(prompt_embeds=T[n], width=1024, height=1024, num_inference_steps=4, guidance_scale=1.0, generator=torch.Generator("cpu").manual_seed(int(s))).images[0]
    im.save(p); print(n, s, round(time.time() - t), "s", flush=True)
print("FERTIG", flush=True)
