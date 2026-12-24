"""Deutsche Sprache mit Higgs TTS 2 (transformers, ohne Fremdcode), mehrere Fassungen gleichzeitig.
Aufruf: higgs.py auftrag.json… ; auftrag: {"samen","temp","top_p","top_k","max","stapel":[{"szene":[…],"text","vorlage":wav|null,"vorlagentext","ziel"}…]}; {TEXT} steht für den Text aus probetext.py"""
import os, sys, json, time
import numpy as np, torch, soundfile as sf
from pathlib import Path
from transformers import AutoTokenizer, HiggsAudioV2ForConditionalGeneration, HiggsAudioV2Processor, HiggsAudioV2TokenizerModel, DacFeatureExtractor, LogitsProcessor, StoppingCriteria
from probetext import TEXT
S = Path(os.environ["WERKZEUG"]); M = S / "models/higgs2"; T = S / "models/higgs2_ton"; torch.set_num_threads(int(os.environ.get("FAEDEN", "4")))
ton = HiggsAudioV2TokenizerModel.from_pretrained(T, dtype=torch.float32).eval()
proz = HiggsAudioV2Processor(DacFeatureExtractor(feature_size=1, hop_length=1, sampling_rate=24000), AutoTokenizer.from_pretrained(M), ton, chat_template=open(M / "chat_template.jinja").read())
modell = HiggsAudioV2ForConditionalGeneration.from_pretrained(M, dtype=torch.bfloat16).eval()
class Uhr(StoppingCriteria):                                            # nur Fortschritt anzeigen
    def __init__(s): s.n, s.t = 0, time.time()
    def __call__(s, ids, scores, **k):
        s.n += 1
        if s.n in (1, 5, 25) or s.n % 100 == 0: print(f"   Schritt {s.n}: {time.time() - s.t:.0f} s", flush=True)
        return torch.zeros(ids.shape[0], dtype=torch.bool)
for datei in sys.argv[1:]:
    A = json.load(open(datei)); t0 = time.time(); torch.manual_seed(A["samen"]); G = []
    for a in A["stapel"]:
        g = [{"role": "system", "content": [{"type": "text", "text": a.get("system", "Generate audio following instruction.")}]}, {"role": "scene", "content": [{"type": "text", "text": z} for z in a["szene"]]}]
        if a.get("vorlage"): g += [{"role": "user", "content": [{"type": "text", "text": a["vorlagentext"]}]}, {"role": "assistant", "content": [{"type": "audio", "path": a["vorlage"]}]}]
        G.append(g + [{"role": "user", "content": [{"type": "text", "text": a["text"].replace("{TEXT}", TEXT)}]}])
    ein = proz.apply_chat_template(G, add_generation_prompt=True, tokenize=True, return_dict=True, sampling_rate=24000, return_tensors="pt", padding=True)
    with torch.no_grad(): r = modell.generate(**ein, max_new_tokens=A.get("max", 700), do_sample=True, temperature=A.get("temp", .7), top_p=A.get("top_p", .95), top_k=A.get("top_k", 50), stopping_criteria=[Uhr()])
    d = time.time() - t0
    for a, w in zip(A["stapel"], proz.batch_decode(r)):
        w = w.float().numpy().reshape(-1); sf.write(a["ziel"], w, 24000, subtype="FLOAT"); print(f"{os.path.basename(a['ziel'])}: {len(w) / 24000:.1f} s", flush=True)
    print(f"Stapel {datei}: {d:.0f} s", flush=True)
