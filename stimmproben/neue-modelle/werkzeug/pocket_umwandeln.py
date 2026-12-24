"""Wandelt das deutsche Kyutai-Modell (24 Lagen, frei zugängliche Fassung ohne Stimmklonen) in das transformers-Format um.
Benutzt die Umwandlungsfunktionen der installierten Bibliothek; ergänzt nur die deutschen Einstellungen aus german_24l.yaml."""
import os, sys, glob
from pathlib import Path
import torch
from safetensors.torch import load_file, save_file
import transformers.models.pocket_tts.convert_pocket_tts_to_hf as U
from transformers import GenerationConfig, PocketTTSAudioTokenizerModel, PocketTTSFeatureExtractor, PocketTTSForConditionalGeneration, PocketTTSProcessor

S = Path(os.environ["WERKZEUG"]); ROH = S / "models/pocket_roh"; ZIEL = S / "models/pocket_de"; ZIEL.mkdir(parents=True, exist_ok=True); (ZIEL / "voices").mkdir(exist_ok=True); (ZIEL / "codec").mkdir(exist_ok=True)
ERSATZ = {'"': '', '“': '', '”': '', '„': '', '«': '', '»': '', '’': "'", '‘': "'", '(': '', ')': '', '[': '', ']': '', '–': ',', '—': ','}
CK = {"tokenizer": ("lokal", "tokenizer.json", None), "num_hidden_layers": 24, "flow_type": "lsd", "text": {"replace_characters": ERSATZ, "remove_semicolons": True}}
U.hf_hub_download = lambda repo, datei, revision=None: str(ROH / "tokenizer.json")   # Tokenizer liegt schon hier


def stimmen(cfg):
    for f in sorted(glob.glob(str(ROH / "stimmen/*.safetensors"))):
        ziel = ZIEL / "voices" / os.path.basename(f)
        if ziel.exists(): continue
        st, neu = load_file(f), {}
        for i in range(cfg.num_hidden_layers):
            p = f"transformer.layers.{i}.self_attn/"; c = st[p + "cache"].float()
            n = int(st[p + "offset"]) if p + "offset" in st else c.shape[2]
            assert int(st.get(p + "pad", torch.zeros(1))) == 0 and n == c.shape[2], (f, i, n, c.shape)
            k, v = c[0].transpose(1, 2), c[1].transpose(1, 2); d = k.shape[-1]
            neu[f"layers.{i}.keys"] = k.unflatten(-1, (d // 2, 2)).transpose(-1, -2).flatten(-2).contiguous(); neu[f"layers.{i}.values"] = v.contiguous()
        save_file(neu, ziel); print("Stimme", ziel.stem, "Rahmen", n, f"= {n / 12.5:.1f} s Vorlage", flush=True)


cfg = U.build_config(CK)
if not (ZIEL / "model.safetensors").exists():
    acfg = U.build_audio_tokenizer_config(); roh = load_file(ROH / "model.safetensors")
    sd, asd = U.convert_state_dict(roh, cfg, acfg); del roh
    m = PocketTTSForConditionalGeneration(cfg); fehlt, zuviel = m.load_state_dict(sd, strict=False)
    import re
    fehlt = [k for k in fehlt if not any(re.search(p, k) for p in m._keys_to_ignore_on_load_missing)]
    print("Modell: fehlt", fehlt, "zu viel", zuviel); assert not fehlt and not zuviel
    m.save_pretrained(ZIEL)
    a = PocketTTSAudioTokenizerModel(acfg); fehlt, zuviel = a.load_state_dict(asd, strict=False)
    print("Tonteil: fehlt", fehlt[:5], len(fehlt), "zu viel", zuviel); assert not zuviel and not [k for k in fehlt if "decoder" in k or "latent_proj" in k]
    print("nicht endliche Werte im Tonteil:", [k for k, v in a.state_dict().items() if not torch.isfinite(v).all()][:5])
    a.eval(); a.save_pretrained(ZIEL / "codec"); a.name_or_path = str(ZIEL / "codec")
    tok = U.convert_tokenizer(CK, ZIEL)
    PocketTTSProcessor(PocketTTSFeatureExtractor(), tok, audio_tokenizer=a, chat_template=U.CHAT_TEMPLATE.strip() + "\n").save_pretrained(ZIEL)
    GenerationConfig(return_dict_in_generate=True, do_sample=True, temperature=0.3, pad_token_id=cfg.pad_token_id, num_flow_steps=1, eos_threshold=-4.0, min_frames_before_eos=6).save_pretrained(ZIEL)
stimmen(cfg)
print("fertig")
