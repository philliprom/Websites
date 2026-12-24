"""Hörproben: sprechen.py <stimme[:e] | Name=Vorlage.wav>... ; :e = nur Klangfarbe der Stimme (ohne Sprechweise der Vorlage, damit weniger Akzent durchkommt). SEEDS=1,2 TEMPO=20 ZIEL=…"""
import os, sys, time
import torch, soundfile as sf
from safetensors.torch import load_file
from transformers import AutoProcessor, Zonos3MiniForConditionalGeneration, set_seed
S = os.environ["WERKZEUG"]; M = S + "/models/Zonos3"; Z = os.environ.get("ZIEL", S + "/hoerproben/roh"); TEMPO = float(os.environ.get("TEMPO", 20))
TEXT = os.environ.get("TEXT") or ("Hunderttausend Menschen. Kein Strom. Keine Heizung. Kein Internet. Eine Million Euro Belohnung. Und bis heute keine Festnahme. "
        "Stell dir das mal vor: Dein Handy hat noch zwanzig Prozent. Und jede Steckdose ist tot. Doch wer sagt die Wahrheit?")
torch.set_num_threads(int(os.environ.get("THREADS", 1)))
P = AutoProcessor.from_pretrained(M); m = Zonos3MiniForConditionalGeneration.from_pretrained(M, dtype="auto").eval(); print("geladen", flush=True)
for a in sys.argv[1:]:
    if "=" in a:                                                                     # Name=Datei.wav : eigene, frei nutzbare Vorlage
        name, _, datei = a.partition("="); art = ""; r, sr = sf.read(datei, dtype="float32"); r = r.mean(1) if r.ndim > 1 else r
        from math import gcd
        from scipy.signal import resample_poly
        g = gcd(sr, 44100); r = resample_poly(r, 44100 // g, sr // g).astype("float32") if sr != 44100 else r; r = r / (abs(r).max() + 1e-9) * .8
        v = {"codes": P._process_audio([r], sampling_rate=44100)[0]}; print(name, "Vorlage", round(len(r) / 44100, 1), "s", tuple(v["codes"].shape), flush=True)
    else:
        name, _, art = a.partition(":"); v = load_file(f"{M}/voices/{name}.safetensors")
    for seed in [int(q) for q in os.environ.get("SEEDS", "1").split(",")]:
        p = f"{Z}/{name}{'_e' if art else ''}_{seed}.wav"
        if os.path.exists(p): continue
        kw = {"language": "de", "condition_values": {"speaking_rate": TEMPO, "loudness": -20.0, "fmax": 20000.0}}
        if art: kw["speaker_embeddings"] = v["embedding"][None]
        else: kw["speaker_audio_codes"] = [v["codes"]]
        x = P.apply_chat_template([{"role": "user", "content": [{"type": "audio"}, {"type": "text", "text": TEXT}]}], tokenize=True, return_dict=True, processor_kwargs=kw)
        set_seed(seed); t = time.time()
        with torch.inference_mode(): o = m.generate(**x, return_dict_in_generate=True); w = P.decode(o.audio_sequences, o.sequences)
        P.save_audio(w, p + ".tmp.wav"); os.rename(p + ".tmp.wav", p); print(os.path.basename(p), f"{sf.info(p).duration:.1f} s Ton in {time.time() - t:.0f} s", flush=True)
print("fertig", flush=True)
