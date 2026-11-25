#!/usr/bin/env python3
"""T4-friendly SD 1.5 LoRA (~800 steps) + 4 Bugadeiro samples.

Trigger word: mdbax
Base: stable-diffusion-v1-5/stable-diffusion-v1-5
Writes /content/out/* and /content/result.tar, then JOB_DONE / JOB_EXIT.
"""
from __future__ import annotations

import json
import os
import subprocess
import sys
import tarfile
import time
import traceback
import zipfile
from itertools import cycle
from pathlib import Path

OUT = Path("/content/out")
LORA_DIR = OUT / "lora" / "mdbax-sd15"
SAMP_DIR = OUT / "samples"
DATA = Path("/content/data")
LOG_ALSO = OUT / "train.log"

STEPS = 800
RANK = 16
LR = 1e-4
RES = 512
BS = 1
MODEL_ID = "stable-diffusion-v1-5/stable-diffusion-v1-5"
PROMPTS = [
    "mdbax style, pixel art side-view battle sprite of a compact original robot called Bugadeiro, rounded shoulders, cyan visor, Claude orange #D97757 and cream armor, gold wrench medal on the forehead, magnifier in the rear hand, wrench in the front hand, 3/4 side view facing right, limited 16-color palette, dark outline, cel shading, white background, not a beetle",
    "mdbax style, pixel art side-view battle sprite of a compact beginner mechanic robot Bugadeiro, big round shoulders, visor, terracotta orange #D97757 and cream plates, short crouched legs, 3/4 side view facing right, limited 16-color palette, dark outline, cel shading, white background, original design",
    "mdbax style, pixel art side-view battle sprite, compact robot Bugadeiro, rounded pauldron shoulders, visor slit, Anthropic orange and cream, 3/4 side view facing right, chunky swappable arms, limited 16-color palette, dark outline, cel shading, white background",
    "mdbax style, pixel art side-view battle sprite of Bugadeiro the bug-developer robot, compact body, rounded shoulders, visor, orange #D97757 cream chest, side view facing right, limited 16-color palette, dark outline, cel shading, solid white background, not Metabee, not a beetle",
]
NEG = "front view, back view, photo, blurry, 3d render, realistic, text, watermark, logo, beetle, horns, wings, messy background, busy background"
SEEDS = [42, 77, 123, 256]


def log(msg: str) -> None:
    line = f"{time.strftime('%H:%M:%S')}  {msg}"
    print(line, flush=True)
    OUT.mkdir(parents=True, exist_ok=True)
    with LOG_ALSO.open("a") as f:
        f.write(line + "\n")


def pip_install() -> None:
    log("pip: diffusers accelerate peft transformers safetensors")
    subprocess.check_call(
        [sys.executable, "-m", "pip", "install", "-q", "-U",
         "diffusers", "accelerate", "peft", "transformers>=4.46", "safetensors"],
    )


def unzip_data() -> None:
    DATA.mkdir(parents=True, exist_ok=True)
    z = Path("/content/dataset.zip")
    if not z.exists():
        raise FileNotFoundError("/content/dataset.zip")
    with zipfile.ZipFile(z) as zf:
        zf.extractall(DATA)
    n = len(list(DATA.rglob("*.png")))
    log(f"dataset: {n} pngs under {DATA}")
    if n < 8:
        raise RuntimeError(f"too few images: {n}")


def main() -> int:
    t0 = time.time()
    OUT.mkdir(parents=True, exist_ok=True)
    LORA_DIR.mkdir(parents=True, exist_ok=True)
    SAMP_DIR.mkdir(parents=True, exist_ok=True)
    pip_install()
    unzip_data()

    import torch
    from PIL import Image
    from torch.utils.data import DataLoader, Dataset
    from torchvision import transforms
    from diffusers import AutoencoderKL, DDPMScheduler, StableDiffusionPipeline, UNet2DConditionModel
    from transformers import CLIPTextModel, CLIPTokenizer
    from peft import LoraConfig

    device = "cuda"
    if not torch.cuda.is_available():
        log("NO_GPU")
        raise RuntimeError("CUDA not available")
    log(f"gpu: {torch.cuda.get_device_name(0)}  vram={torch.cuda.get_device_properties(0).total_memory/1e9:.1f}G")

    class CapDS(Dataset):
        def __init__(self, root: Path, size: int):
            self.items = []
            for p in sorted(root.rglob("*.png")):
                cap = p.with_suffix(".txt")
                text = cap.read_text().strip() if cap.exists() else "mdbax style, pixel art side-view battle sprite of a robot"
                self.items.append((p, text))
            self.tf = transforms.Compose([
                transforms.Resize(size, interpolation=transforms.InterpolationMode.BILINEAR),
                transforms.CenterCrop(size),
                transforms.ToTensor(),
                transforms.Normalize([0.5], [0.5]),
            ])

        def __len__(self):
            return len(self.items)

        def __getitem__(self, i):
            p, cap = self.items[i]
            img = Image.open(p).convert("RGB")
            return self.tf(img), cap

    ds = CapDS(DATA, RES)
    loader = DataLoader(ds, batch_size=BS, shuffle=True, drop_last=False, num_workers=0)
    log(f"images={len(ds)}  steps={STEPS}  rank={RANK}  res={RES}  lr={LR}")

    log(f"loading base {MODEL_ID}")
    dtype16 = torch.float16
    tokenizer = CLIPTokenizer.from_pretrained(MODEL_ID, subfolder="tokenizer")
    text_encoder = CLIPTextModel.from_pretrained(MODEL_ID, subfolder="text_encoder", torch_dtype=dtype16).to(device)
    vae = AutoencoderKL.from_pretrained(MODEL_ID, subfolder="vae", torch_dtype=dtype16).to(device)
    unet = UNet2DConditionModel.from_pretrained(MODEL_ID, subfolder="unet", torch_dtype=torch.float32).to(device)
    sched = DDPMScheduler.from_pretrained(MODEL_ID, subfolder="scheduler")
    text_encoder.requires_grad_(False)
    vae.requires_grad_(False)
    unet.requires_grad_(False)
    unet.enable_gradient_checkpointing()
    try:
        unet.enable_xformers_memory_efficient_attention()
        log("xformers on")
    except Exception as e:
        log(f"xformers skip: {e}")

    lora_cfg = LoraConfig(
        r=RANK,
        lora_alpha=RANK,
        init_lora_weights="gaussian",
        target_modules=["to_k", "to_q", "to_v", "to_out.0"],
    )
    unet.add_adapter(lora_cfg)
    params = [p for p in unet.parameters() if p.requires_grad]
    n_train = sum(p.numel() for p in params)
    log(f"trainable params: {n_train/1e6:.2f}M")
    opt = torch.optim.AdamW(params, lr=LR)

    unet.train()
    vae.eval()
    text_encoder.eval()
    scaler = torch.cuda.amp.GradScaler()
    data_iter = cycle(loader)
    last = time.time()

    for step in range(1, STEPS + 1):
        pixels, caps = next(data_iter)
        pixels = pixels.to(device, dtype=dtype16)
        caps = list(caps)
        with torch.no_grad():
            latents = vae.encode(pixels).latent_dist.sample() * vae.config.scaling_factor
            toks = tokenizer(
                caps, padding="max_length", truncation=True,
                max_length=tokenizer.model_max_length, return_tensors="pt",
            )
            enc = text_encoder(toks.input_ids.to(device))[0]
        noise = torch.randn_like(latents)
        t = torch.randint(0, sched.config.num_train_timesteps, (latents.shape[0],), device=device)
        noisy = sched.add_noise(latents, noise, t)
        with torch.cuda.amp.autocast(dtype=dtype16):
            # unet is fp32; autocast will run mixed
            pred = unet(noisy, t, encoder_hidden_states=enc).sample
            loss = torch.nn.functional.mse_loss(pred.float(), noise.float())
        scaler.scale(loss).backward()
        scaler.step(opt)
        scaler.update()
        opt.zero_grad(set_to_none=True)

        if step == 1 or step % 25 == 0 or step == STEPS:
            dt = time.time() - last
            last = time.time()
            log(f"step {step}/{STEPS}  loss={loss.item():.4f}  {dt:.1f}s")
        if step % 400 == 0:
            ck = OUT / "lora" / f"ckpt-{step}"
            ck.mkdir(parents=True, exist_ok=True)
            unet.save_pretrained(ck)
            log(f"checkpoint {ck}")

    unet.eval()
    log("saving LoRA")
    unet.save_pretrained(LORA_DIR)
    meta = {
        "base_model": MODEL_ID,
        "steps": STEPS,
        "rank": RANK,
        "lr": LR,
        "resolution": RES,
        "trigger": "mdbax",
        "gpu": torch.cuda.get_device_name(0),
        "trainable_params": n_train,
        "train_seconds": round(time.time() - t0, 1),
    }
    (LORA_DIR / "meta.json").write_text(json.dumps(meta, indent=2) + "\n")

    log("generating 4 Bugadeiro samples")
    pipe = StableDiffusionPipeline.from_pretrained(
        MODEL_ID, torch_dtype=dtype16, safety_checker=None, requires_safety_checker=False,
    )
    pipe.unet = unet
    pipe.to(device)
    pipe.set_progress_bar_config(disable=True)
    try:
        pipe.enable_xformers_memory_efficient_attention()
    except Exception:
        pass

    paths = []
    for i, (prompt, seed) in enumerate(zip(PROMPTS, SEEDS), start=1):
        g = torch.Generator(device).manual_seed(seed)
        img = pipe(
            prompt,
            negative_prompt=NEG,
            num_inference_steps=28,
            guidance_scale=7.5,
            generator=g,
            width=512,
            height=512,
        ).images[0]
        dest = SAMP_DIR / f"bugadeiro_{i}_s{seed}.png"
        img.save(dest)
        paths.append(str(dest))
        log(f"sample {dest.name}")

    meta["samples"] = paths
    meta["total_seconds"] = round(time.time() - t0, 1)
    (OUT / "meta.json").write_text(json.dumps(meta, indent=2) + "\n")
    (LORA_DIR / "meta.json").write_text(json.dumps(meta, indent=2) + "\n")

    tar_path = Path("/content/result.tar")
    with tarfile.open(tar_path, "w") as tar:
        tar.add(OUT, arcname="out")
    sz = tar_path.stat().st_size
    log(f"RESULT_TAR {sz}")
    log(f"JOB_DONE seconds={meta['total_seconds']}")
    print(f"RESULT_TAR {sz}", flush=True)
    print("JOB_DONE", flush=True)
    print("JOB_EXIT=0", flush=True)
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except Exception:
        traceback.print_exc()
        print("JOB_FAIL", flush=True)
        print("JOB_EXIT=1", flush=True)
        sys.exit(1)
