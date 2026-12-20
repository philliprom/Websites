"""Gratis-Test: KI-Videoclip lokal auf der CPU mit FastWan2.2-TI2V-5B (Apache 2.0, 3 DMD-Schritte).

Drei Stufen, jede in einem eigenen Prozess, damit der Speicher (15 GB) reicht:
  text   <modell> <arbeitsordner> <prompt>                 -> prompt.pt
  gen    <modell> <arbeitsordner> <h> <w> <frames> <seed> [startbild.png]  -> latents.pt
  decode <modell> <arbeitsordner> <out.mp4>                -> mp4 (24 fps, ohne Ton)

Sampler wie FastVideo (DmdDenoisingStage): Zeitschritte 1000, 757, 522; sigma = t/1000;
x0 = x - sigma * v; danach mit frischem Rauschen auf den nächsten Schritt.
Bild-zu-Video wie diffusers WanImageToVideoPipeline mit expand_timesteps (Wan 2.2 5B):
das erste Latent-Bild ist das Startbild und hat Zeitschritt 0.
"""
import gc
import os
import subprocess
import sys
import time

# diffusers 0.35.2 liegt getrennt von der Stimmen-Umgebung (pip install --target <ordner>), Pfad über VIDLIB
if os.environ.get("VIDLIB"):
    sys.path.insert(0, os.environ["VIDLIB"])
import numpy as np  # noqa: E402
import torch  # noqa: E402

torch.set_num_threads(4)
DT = torch.bfloat16
SCHRITTE = [1000, 757, 522]


def log(*a):
    print(time.strftime("%H:%M:%S"), *a, flush=True)


def stufe_text(modell, ordner, prompt):
    import ftfy
    from transformers import AutoTokenizer, UMT5EncoderModel
    tok = AutoTokenizer.from_pretrained(os.path.join(modell, "tokenizer"))
    enc = UMT5EncoderModel.from_pretrained(os.path.join(modell, "text_encoder"), torch_dtype=DT,
                                           low_cpu_mem_usage=True).eval()
    prompt = " ".join(ftfy.fix_text(prompt).split())
    t = tok([prompt], padding="max_length", max_length=512, truncation=True, add_special_tokens=True,
            return_attention_mask=True, return_tensors="pt")
    n = int(t.attention_mask.sum())
    with torch.no_grad():
        e = enc(t.input_ids, t.attention_mask).last_hidden_state[0, :n]
    e = torch.cat([e, e.new_zeros(512 - n, e.shape[1])])[None]
    torch.save({"emb": e, "prompt": prompt}, os.path.join(ordner, "prompt.pt"))
    log("Text kodiert,", n, "Token")


def vae_laden(modell, dtype=torch.float32):
    from diffusers import AutoencoderKLWan
    vae = AutoencoderKLWan.from_pretrained(os.path.join(modell, "vae"), torch_dtype=dtype,
                                           low_cpu_mem_usage=True).eval()
    mean = torch.tensor(vae.config.latents_mean).view(1, vae.config.z_dim, 1, 1, 1)
    std = torch.tensor(vae.config.latents_std).view(1, vae.config.z_dim, 1, 1, 1)
    return vae, mean, std


def stufe_gen(modell, ordner, h, w, frames, seed, startbild=None):
    from diffusers import WanTransformer3DModel
    emb = torch.load(os.path.join(ordner, "prompt.pt"))["emb"].to(DT)
    lt, lh, lw = (frames - 1) // 4 + 1, h // 16, w // 16
    gen = torch.Generator().manual_seed(seed)
    form = (1, 48, lt, lh, lw)
    bedingung = maske = None
    if startbild:
        from PIL import Image
        vae, mean, std = vae_laden(modell)
        bild = Image.open(startbild).convert("RGB").resize((w, h), Image.LANCZOS)
        x = torch.from_numpy(np.asarray(bild)).float().permute(2, 0, 1)[None, :, None] / 127.5 - 1.0
        with torch.no_grad():
            z = vae.encode(x).latent_dist.mode()
        z = (z - mean) / std
        bedingung = torch.zeros(form)
        bedingung[:, :, :1] = z
        maske = torch.ones(form)
        maske[:, :, 0] = 0
        del vae
        gc.collect()
        log("Startbild kodiert")
    tr = WanTransformer3DModel.from_pretrained(os.path.join(modell, "transformer"), torch_dtype=DT,
                                               low_cpu_mem_usage=True).eval()
    log("Transformer geladen, Latent", form, "Token", lt * (lh // 2) * (lw // 2))
    x = torch.randn(form, generator=gen)
    for i, t in enumerate(SCHRITTE):
        t0 = time.time()
        if maske is not None:
            x = (1 - maske) * bedingung + maske * x
            ts = (maske[0, 0][:, ::2, ::2] * t).flatten()[None]
        else:
            ts = torch.tensor([float(t)])
        with torch.no_grad():
            v = tr(hidden_states=x.to(DT), timestep=ts, encoder_hidden_states=emb, return_dict=False)[0].float()
        sigma = t / 1000.0
        x0 = x - sigma * v
        if i < len(SCHRITTE) - 1:
            s2 = SCHRITTE[i + 1] / 1000.0
            x = (1 - s2) * x0 + s2 * torch.randn(form, generator=gen)
        else:
            x = x0
        log(f"Schritt {i + 1}/{len(SCHRITTE)} (t={t}) {time.time() - t0:.0f} s")
    if maske is not None:
        x = (1 - maske) * bedingung + maske * x
    torch.save({"lat": x, "h": h, "w": w}, os.path.join(ordner, "latents.pt"))


def stufe_decode(modell, ordner, out):
    """Dekodiert Latent-Bild für Latent-Bild (wie diffusers _decode, ohne Tiling) in bf16 und schreibt
    jedes Stück sofort an ffmpeg. bf16 nutzt die AMX-Einheit, fp32-Faltungen sind hier sehr langsam."""
    from diffusers.models.autoencoders.autoencoder_kl_wan import unpatchify
    d = torch.load(os.path.join(ordner, "latents.pt"))
    vae, mean, std = vae_laden(modell, DT)
    for m in vae.modules():  # channels_last_3d: Faltungen rund 25 % schneller auf der CPU
        if isinstance(m, torch.nn.Conv3d):
            m.weight.data = m.weight.data.contiguous(memory_format=torch.channels_last_3d)
    z = (d["lat"] * std + mean).to(DT)
    _, _, n, lh, lw = z.shape
    hh, ww = lh * 16, lw * 16
    p = subprocess.Popen(["ffmpeg", "-nostdin", "-loglevel", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24",
                          "-s", f"{ww}x{hh}", "-r", "24", "-i", "-", "-c:v", "libx264", "-crf", "16",
                          "-pix_fmt", "yuv420p", out], stdin=subprocess.PIPE)
    with torch.no_grad():
        vae.clear_cache()
        x = vae.post_quant_conv(z)
        for i in range(n):
            t0 = time.time()
            vae._conv_idx = [0]
            xi = x[:, :, i:i + 1].contiguous(memory_format=torch.channels_last_3d)
            o = vae.decoder(xi, feat_cache=vae._feat_map, feat_idx=vae._conv_idx, first_chunk=(i == 0))
            if vae.config.patch_size is not None:
                o = unpatchify(o, patch_size=vae.config.patch_size)
            o = ((o[0].float().clamp(-1, 1) + 1) * 127.5).round().byte().permute(1, 2, 3, 0).contiguous().numpy()
            p.stdin.write(o.tobytes())
            log(f"Latent-Bild {i + 1}/{n} -> {o.shape[0]} Bilder, {time.time() - t0:.0f} s")
        vae.clear_cache()
    p.stdin.close()
    p.wait()
    log("geschrieben", out)


if __name__ == "__main__":
    st, modell, ordner = sys.argv[1], sys.argv[2], sys.argv[3]
    os.makedirs(ordner, exist_ok=True)
    t_start = time.time()
    if st == "text":
        stufe_text(modell, ordner, sys.argv[4])
    elif st == "gen":
        stufe_gen(modell, ordner, int(sys.argv[4]), int(sys.argv[5]), int(sys.argv[6]), int(sys.argv[7]),
                  sys.argv[8] if len(sys.argv) > 8 else None)
    elif st == "decode":
        stufe_decode(modell, ordner, sys.argv[4])
    log(f"Stufe {st} fertig in {time.time() - t_start:.0f} s")
