"""Deutsche Sprache mit Pocket TTS 24 Lagen. Aufruf: sprich.py auftrag.json
auftrag: [{"stimme","temp","schritte","samen","text","ziel"}…]; Absätze (\n) im Text = eigene Stücke, wie im Original je Stück ein neuer Start von der Stimme."""
import os, sys, json, time
import numpy as np, torch, soundfile as sf
from pathlib import Path
from transformers import PocketTTSForConditionalGeneration, PocketTTSProcessor
from transformers.models.pocket_tts.convert_pocket_tts_to_hf import load_voice

S = Path(os.environ["WERKZEUG"]); M = S / "models/pocket_de"; torch.set_num_threads(int(os.environ.get("FAEDEN", "2")))
t0 = time.time(); modell = PocketTTSForConditionalGeneration.from_pretrained(M, dtype=torch.float32).eval(); proz = PocketTTSProcessor.from_pretrained(M); tok = proz.tokenizer
print(f"geladen in {time.time() - t0:.1f} s", flush=True)


def stuecke(text, grenze):
    """Sätze zu Stücken bis zur Token-Grenze zusammenfassen; Absätze trennen immer."""
    import re
    raus = []
    for absatz in text.split("\n"):
        saetze = [s for s in re.split(r"(?<=[.!?…])\s+", absatz.strip()) if s]; akt = ""
        for s in saetze:
            neu = (akt + " " + s).strip()
            if akt and torch.as_tensor(tok(neu)["input_ids"]).numel() > grenze: raus.append(akt); akt = s
            else: akt = neu
        if akt: raus.append(akt)
    return raus


for a in json.load(open(sys.argv[1])):
    t0 = time.time(); teile = []
    for i, st in enumerate(stuecke(a["text"], a.get("grenze", 50))):
        torch.manual_seed(a["samen"] * 1000 + i); stimme = load_voice(M / "voices" / f"{a['stimme']}.safetensors", modell.config)
        ein = proz.apply_chat_template([{"role": "user", "content": [{"type": "text", "text": st}]}], tokenize=True, return_dict=True, add_generation_prompt=True)
        with torch.no_grad():
            r = modell.generate(**ein, cache=stimme, do_sample=True, temperature=a.get("temp", 0.3), num_flow_steps=a.get("schritte", 1))
            n = int(r.audio_latents_mask[0].sum()); w = proz.decode(r.audio_latents[0, :n])
        w = w[0] if isinstance(w, (list, tuple)) else w; teile.append(np.asarray(torch.as_tensor(w).float()).reshape(-1))
    ton = np.concatenate(teile); sf.write(a["ziel"], ton, 24000, subtype="FLOAT")
    print(f"{os.path.basename(a['ziel'])}: {len(ton) / 24000:.1f} s Ton in {time.time() - t0:.1f} s, {len(teile)} Stück(e), Spitze {np.abs(ton).max():.2f}", flush=True)
