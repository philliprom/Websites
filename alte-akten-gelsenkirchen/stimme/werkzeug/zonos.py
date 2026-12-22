"""ZONOS3-Mini: zonos.py <stimme> <tempo|-> <seed> <absatz>... -> $ZIEL/<stimme>_<tempo>_<seed>_<absatz>.wav"""
import sys, time, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import torch
from safetensors.torch import load_file
from transformers import AutoProcessor, Zonos3MiniForConditionalGeneration, set_seed
from text import ABS
M = os.environ["WERKZEUG"] + "/models/Zonos3"
Z = os.environ.get("ZIEL", "../takes")
torch.set_num_threads(int(os.environ.get("THREADS", 4)))
t = time.time()
P = AutoProcessor.from_pretrained(M)
m = Zonos3MiniForConditionalGeneration.from_pretrained(M, dtype=torch.float32 if os.environ.get("FP32") else "auto").eval()
print("geladen", round(time.time() - t, 1), next(m.parameters()).dtype, flush=True)
stimme, tempo, seed, absaetze = sys.argv[1], sys.argv[2], int(sys.argv[3]), sys.argv[4:]
v = load_file(f"{M}/voices/{stimme}.safetensors")
for seed, a in [(s_, a_) for s_ in ([seed] + [int(q) for q in os.environ.get("SEEDS", "").split(",") if q]) for a_ in absaetze]:
    kw = {"language": "de"}
    if os.environ.get("EMB"): kw["speaker_embeddings"] = v["embedding"][None]
    else: kw["speaker_audio_codes"] = [v["codes"]]
    if tempo != "-": kw["condition_values"] = {"speaking_rate": float(tempo), "loudness": -20.0, "fmax": 20000.0}
    conv = [{"role": "user", "content": [{"type": "audio"}, {"type": "text", "text": ABS.get(a, a)}]}]
    x = P.apply_chat_template(conv, tokenize=True, return_dict=True, processor_kwargs=kw)
    set_seed(seed); t = time.time()
    with torch.inference_mode():
        o = m.generate(**x, return_dict_in_generate=True)
        w = P.decode(o.audio_sequences, o.sequences)
    p = f"{Z}/{stimme}_{tempo}_{seed}_{a[:12]}.wav"
    P.save_audio(w, p)
    import soundfile as sf
    d = sf.info(p)
    print(os.path.basename(p), f"{d.duration:.1f} s Ton in {time.time()-t:.0f} s, {d.samplerate} Hz", flush=True)
