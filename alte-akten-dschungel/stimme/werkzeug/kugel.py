"""Deutsche Sprache mit KugelAudio-0-Open (MIT-Lizenz, 7B): eigene schlanke Umsetzung des veröffentlichten Ablaufs für die CPU.
Gewichte bleiben in bf16 auf der Platte eingeblendet (nur was gebraucht wird, landet im Speicher), mehrere Fassungen laufen im Stapel.
Stimmen: die mitgelieferten des Modells (voices/*.pt), null = das Modell wählt selbst, oder eine so entstandene künstliche Stimme (stimme_merken.py).
Kein Klonen echter Aufnahmen: das ist in der offenen Fassung nicht vorgesehen. Aufruf: kugel.py auftrag.json…
auftrag: {"samen","schritte","cfg","max","vorspann":{"datei","von","bis"},"stapel":[{"stimme","text","ziel"}…]}; schreibt <ziel>.pt (Klanglatenten) und danach die WAV.
vorspann (neu): schon gesprochene Rahmen derselben künstlichen Stimme aus <datei>.pt. Der Text beginnt mit denselben Worten, das Modell spricht direkt dahinter weiter.
So bleiben Klang und Tonfall über lange Texte gleich; am Stück bricht es nach rund 55 s ab. Die WAV enthält den Vorspann, die .pt nur das Neue.
NUR=ton wandelt nur vorhandene .pt in Ton um; KUGEL=<ordner in models/> nimmt dafür einen Auszug mit dem Tonteil allein (0,7 statt 18,7 GB)."""
import json, os, sys, time
from pathlib import Path
import numpy as np, soundfile as sf, torch
from diffusers import DPMSolverMultistepScheduler
from safetensors import safe_open
from transformers import AutoTokenizer, DynamicCache, Qwen2Config, Qwen2Model
from transformers.models.qwen2.modeling_qwen2 import Qwen2RotaryEmbedding
from transformers.models.vibevoice.configuration_vibevoice import VibeVoiceDiffusionHeadConfig
from transformers.models.vibevoice.convert_vibevoice_to_hf import map_old_key_to_new
from transformers.models.vibevoice.modeling_vibevoice import VibeVoiceDiffusionHead, VibeVoiceDiffusionHeadSinusoidalEmbedding, VibeVoiceMultiModalProjector
from transformers.models.vibevoice_acoustic_tokenizer.configuration_vibevoice_acoustic_tokenizer import VibeVoiceAcousticTokenizerConfig
from transformers.models.vibevoice_acoustic_tokenizer.modeling_vibevoice_acoustic_tokenizer import VibeVoiceAcousticTokenizerDecoderModel

S = Path(os.environ["WERKZEUG"]); M = S / "models" / os.environ.get("KUGEL", "kugel"); V = S / "models/kugel_stimmen"; B16 = torch.bfloat16; torch.set_num_threads(int(os.environ.get("FAEDEN", "4")))
START, ENDE, TON, EOS = 151652, 151653, 151654, 151643
KARTE = json.load(open(M / "model.safetensors.index.json"))["weight_map"]; OFFEN = {}
def datei(k):
    f = KARTE[k]
    if f not in OFFEN: OFFEN[f] = safe_open(M / f, "pt")
    return OFFEN[f]
def hole(vor): return {k[len(vor):]: datei(k).get_tensor(k) for k in KARTE if k.startswith(vor)}
def setze(modul, sd):
    fehlt, zuviel = modul.load_state_dict(sd, strict=False, assign=True); assert not zuviel, zuviel[:5]
    fehlt = [k for k in fehlt if "rotary" not in k and "freq" not in k]; assert not fehlt, fehlt[:5]
    return modul.eval()

class Kompakt(torch.nn.Module):
    """Lineare Schicht mit 8-Bit-Gewichten je Zeile (spart Speicher; nur für die Rechenblöcke weniger mittlerer Schichten)."""
    def __init__(s, w):
        super().__init__(); f = w.float(); m = f.abs().amax(1, keepdim=True).clamp(min=1e-8) / 127; s.register_buffer("w", (f / m).round().clamp(-127, 127).to(torch.int8), persistent=False); s.register_buffer("m", m[:, 0].to(B16), persistent=False); s.gross = [w]          # Original bleibt auf der Platte eingeblendet, für das Einlesen langer Texte
    def forward(s, x):
        if x.numel() // x.shape[-1] > 64: return torch.nn.functional.linear(x, s.gross[0])
        return torch._weight_int8pack_mm(x.reshape(-1, x.shape[-1]).contiguous(), s.w, s.m).view(*x.shape[:-1], -1)

roh = json.load(open(M / "config.json"))
def sprachkern():
    c = Qwen2Config(**{k: v for k, v in roh["decoder_config"].items() if k not in ("torch_dtype", "model_type", "use_mrope", "rope_scaling")}); c._attn_implementation = "sdpa"
    with torch.device("meta"): m = Qwen2Model(c)
    FEST = int(os.environ.get("FEST", "25")); KOMP = range(8, 8 + int(os.environ.get("KOMP", "12"))); sd = {}
    for k in sorted(KARTE):
        if k.startswith("model.language_model."):
            n = k[len("model.language_model."):]; v = datei(k).get_tensor(k); sd[n] = v.clone() if n.startswith("layers.") and int(n.split(".")[1]) < FEST and not (".mlp." in n and int(n.split(".")[1]) in KOMP) else v
    emb = sd["embed_tokens.weight"]; setze(m, sd)
    for i in KOMP:
        for n in ("gate_proj", "up_proj", "down_proj"): setattr(m.layers[i].mlp, n, Kompakt(getattr(m.layers[i].mlp, n).weight.data))
    m.rotary_emb = Qwen2RotaryEmbedding(c); return m, emb
def klangkopf():
    d = roh["diffusion_head_config"]; c = VibeVoiceDiffusionHeadConfig(hidden_size=d["hidden_size"], latent_size=d["latent_size"], num_hidden_layers=d["head_layers"], intermediate_size=int(d["head_ffn_ratio"] * d["hidden_size"]), rms_norm_eps=d["rms_norm_eps"])
    with torch.device("meta"): m = VibeVoiceDiffusionHead(c)
    sd = {map_old_key_to_new("model.prediction_head." + k).replace("model.diffusion_head.", ""): v for k, v in hole("model.prediction_head.").items()}
    setze(m, {k: v.clone() for k, v in sd.items()}); m.timestep_embedding = VibeVoiceDiffusionHeadSinusoidalEmbedding(c); return m
def bruecke():
    with torch.device("meta"): m = VibeVoiceMultiModalProjector(roh["acoustic_vae_dim"], roh["decoder_config"]["hidden_size"])
    return setze(m, {map_old_key_to_new("acoustic_connector." + k).replace("multi_modal_projector.", ""): v for k, v in hole("model.acoustic_connector.").items()})
def tonteil():
    c = VibeVoiceAcousticTokenizerConfig(rms_norm_eps=roh["acoustic_tokenizer_config"]["layernorm_eps"]).decoder_config; m = VibeVoiceAcousticTokenizerDecoderModel(c)
    sd = {map_old_key_to_new("acoustic_tokenizer.decoder." + k).replace("audio_tower.decoder.", ""): v.float() for k, v in hole("model.acoustic_tokenizer.decoder.").items()}
    return setze(m, sd)
skala, versatz = (datei(k).get_tensor(k).float() for k in ("model.speech_scaling_factor", "model.speech_bias_factor"))


def vorspann(A):
    v = A.get("vorspann"); return torch.load(v["datei"], weights_only=True)[v["von"]:v["bis"]] if v else None


@torch.no_grad()
def erzeugen(A, lm, emb, kopf, br, tok):
    torch.manual_seed(A["samen"]); cfg, n_schritt = A.get("cfg", 3.0), A.get("schritte", 20); zahl = lambda t: tok.encode(t, add_special_tokens=False)
    P = []; Z = [torch.Generator().manual_seed(a.get("samen", A["samen"] * 1000 + i)) for i, a in enumerate(A["stapel"])]
    vor = vorspann(A); m2 = 1 + (0 if vor is None else len(vor)); start = emb[START][None].to(B16) if vor is None else torch.cat([emb[START][None].to(B16), br(vor.to(B16))])
    for g, a in zip(Z, A["stapel"]):
        anfang = zahl(" Transform the text provided by various speakers into speech output, utilizing the distinct voice of each respective speaker.\n"); ende = zahl(" Text input:\n") + zahl(f" Speaker 0: {a['text'].strip()}\n") + zahl(" Speech output:\n") + [START]
        if not a.get("stimme"): P.append(emb[torch.tensor(anfang + ende)]); continue          # ohne Stimmvorgabe (im Original vorgesehen): das Modell wählt selbst eine
        v = torch.load(V / f"{a['stimme']}.pt", map_location="cpu", weights_only=True); m = v["acoustic_mean"].float()[0]; m = (m + float(v["acoustic_std"]) * torch.randn(m.shape, generator=g) + versatz) * skala
        kopfteil = anfang + zahl(" Voice input:\n") + zahl(" Speaker 0:")
        rest = zahl("\n") + zahl(" Text input:\n") + zahl(f" Speaker 0: {a['text'].strip()}\n") + zahl(" Speech output:\n") + [START]
        P.append(torch.cat([emb[torch.tensor(kopfteil)], br(m.to(B16)), emb[torch.tensor(rest)]]))
    P = [torch.cat([p, start[1:]]) for p in P]                                         # Vorspann gehört schon zur Sprachausgabe
    nb, n = len(P), max(len(p) for p in P); X = torch.zeros(nb, n, P[0].shape[1], dtype=B16); mask = torch.zeros(2 * nb, n, dtype=torch.long)
    for i, p in enumerate(P): X[i, n - len(p):] = p; mask[i, n - len(p):] = 1; mask[nb + i, -m2:] = 1
    pos = (mask.cumsum(1) - 1).clamp(min=0); t1 = time.time()
    # Einlesen getrennt: oben die Texte, unten nur das Startzeichen (für die Gegenprobe), danach beide Gedächtnisse zusammenlegen
    ca, cb = DynamicCache(config=lm.config), DynamicCache(config=lm.config)
    h1 = lm(inputs_embeds=X, attention_mask=mask[:nb], position_ids=pos[:nb], cache=ca, use_cache=True).last_hidden_state[:, -1]
    h2 = lm(inputs_embeds=start[None], cache=cb, use_cache=True).last_hidden_state[:, -1]
    cache = DynamicCache(config=lm.config)
    for i in range(lm.config.num_hidden_layers):
        k1, v1, k2, v2 = ca.layers[i].keys, ca.layers[i].values, cb.layers[i].keys, cb.layers[i].values; f = lambda u: torch.cat([u.new_zeros(nb, u.shape[1], n - m2, u.shape[3]), u.expand(nb, -1, -1, -1)], 2)
        cache.update(torch.cat([k1, f(k2)]), torch.cat([v1, f(v2)]), i)
    del ca, cb; h0 = torch.cat([h1, h2.expand(nb, -1)]); print(f"   Text eingelesen ({n} Zeichen je Fassung): {time.time() - t1:.0f} s", flush=True); W = torch.stack([datei("lm_head.weight").get_slice("lm_head.weight")[i] for i in (START, ENDE, TON, EOS)]).float()
    plan = DPMSolverMultistepScheduler(num_train_timesteps=1000, beta_schedule="squaredcos_cap_v2", prediction_type="v_prediction", algorithm_type="sde-dpmsolver++", solver_order=2)
    lebt = list(range(nb)); L = [[] for _ in range(nb)]; t0 = time.time(); tl = td = 0.0
    for s in range(A.get("max", 260)):
        t1 = time.time(); h = h0 if s == 0 else lm(inputs_embeds=X, attention_mask=mask, position_ids=pos, cache=cache, use_cache=True).last_hidden_state[:, -1]; tl += time.time() - t1
        k = len(lebt); wahl = (h[:k].float() @ W.T).argmax(-1).tolist(); bleib = [i for i in range(k) if wahl[i] in (0, 2)]
        if len(bleib) < k:
            for i in range(k):
                if i not in bleib: print(f"   {os.path.basename(A['stapel'][lebt[i]]['ziel'])}: Ende nach {len(L[lebt[i]]) / 7.5:.1f} s", flush=True)
            if not bleib: break
            z = torch.tensor(bleib + [k + i for i in bleib]); h, mask, pos = h[z], mask[z], pos[z]; cache.batch_select_indices(z); lebt = [lebt[i] for i in bleib]; wahl = [wahl[i] for i in bleib]; k = len(lebt)
        t1 = time.time(); plan.set_timesteps(n_schritt); wuerfel = lambda: torch.stack([torch.randn(64, generator=Z[j]) for j in lebt]); x = wuerfel()
        for t in plan.timesteps:
            e = kopf(torch.cat([x, x]).to(B16), t.repeat(2 * k).to(B16), condition=h).float(); x = plan.step(e[k:] + cfg * (e[:k] - e[k:]), t, x, variance_noise=wuerfel()).prev_sample
        td += time.time() - t1; nxt = br(x.to(B16))
        for i in range(k):
            if wahl[i] == 2: L[lebt[i]].append(x[i].clone())
            else: nxt[i] = emb[START]
        X = torch.cat([nxt, nxt])[:, None]; mask = torch.cat([mask, torch.ones(2 * k, 1, dtype=torch.long)], 1); pos = pos[:, -1:] + 1
        if s in (0, 4, 19) or (s + 1) % 50 == 0: print(f"   Rahmen {s + 1} ({(s + 1) / 7.5:.1f} s Ton je Fassung): {time.time() - t0:.0f} s, Sprachkern {tl:.0f}, Klang {td:.0f}", flush=True)
    for a, l in zip(A["stapel"], L): torch.save(torch.stack(l), a["ziel"] + ".pt")


@torch.no_grad()
def vertonen(A, dec):
    for a in A["stapel"]:
        l = torch.load(a["ziel"] + ".pt", weights_only=True); v = vorspann(A); l = l if v is None else torch.cat([v, l]); w = dec((l / skala - versatz).T[None]).audio.reshape(-1).numpy(); m = np.abs(w).max(); w = w * (.95 / m) if m > 1 else w
        sf.write(a["ziel"], w, 24000, subtype="FLOAT"); print(f"{os.path.basename(a['ziel'])}: {len(w) / 24000:.1f} s", flush=True)


if __name__ == "__main__":
    A = [json.load(open(f, encoding="utf8")) for f in sys.argv[1:]]
    if os.environ.get("NUR") != "ton":
        tok = AutoTokenizer.from_pretrained(M / "tok"); lm, emb = sprachkern(); kopf, br = klangkopf(), bruecke(); print("geladen", flush=True)
        for a in A: erzeugen(a, lm, emb, kopf, br, tok)
        del lm, emb, kopf, br
    dec = tonteil()
    for a in A: vertonen(a, dec)
