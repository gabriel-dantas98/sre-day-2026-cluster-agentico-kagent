#!/usr/bin/env python3
"""Generate 4 Bugadeiro samples from the already-trained LoRA (fp16)."""
from __future__ import annotations

import json, sys, tarfile, time, traceback
from pathlib import Path

import torch
from diffusers import StableDiffusionPipeline

MODEL_ID = "stable-diffusion-v1-5/stable-diffusion-v1-5"
LORA = Path("/content/out/lora/mdbax-sd15")
SAMP = Path("/content/out/samples")
OUT = Path("/content/out")
PROMPTS = [
    "mdbax style, pixel art side-view battle sprite of a compact original robot called Bugadeiro, rounded shoulders, cyan visor, Claude orange #D97757 and cream armor, gold wrench medal on the forehead, magnifier in the rear hand, wrench in the front hand, 3/4 side view facing right, limited 16-color palette, dark outline, cel shading, white background, not a beetle",
    "mdbax style, pixel art side-view battle sprite of a compact beginner mechanic robot Bugadeiro, big round shoulders, visor, terracotta orange #D97757 and cream plates, short crouched legs, 3/4 side view facing right, limited 16-color palette, dark outline, cel shading, white background, original design",
    "mdbax style, pixel art side-view battle sprite, compact robot Bugadeiro, rounded pauldron shoulders, visor slit, Anthropic orange and cream, 3/4 side view facing right, chunky swappable arms, limited 16-color palette, dark outline, cel shading, white background",
    "mdbax style, pixel art side-view battle sprite of Bugadeiro the bug-developer robot, compact body, rounded shoulders, visor, orange #D97757 cream chest, side view facing right, limited 16-color palette, dark outline, cel shading, solid white background, not Metabee, not a beetle",
]
NEG = "front view, back view, photo, blurry, 3d render, realistic, text, watermark, logo, beetle, horns, wings, messy background, busy background"
SEEDS = [42, 77, 123, 256]


def log(m):
    print(time.strftime("%H:%M:%S"), m, flush=True)


def main():
    SAMP.mkdir(parents=True, exist_ok=True)
    log(f"loading pipeline {MODEL_ID}")
    pipe = StableDiffusionPipeline.from_pretrained(
        MODEL_ID, torch_dtype=torch.float16,
        safety_checker=None, requires_safety_checker=False,
    )
    log(f"loading LoRA {LORA}")
    # PEFT adapter dir from unet.save_pretrained
    try:
        pipe.load_lora_weights(str(LORA))
        log("load_lora_weights ok")
    except Exception as e:
        log(f"load_lora_weights failed: {e}; trying PeftModel")
        from peft import PeftModel
        pipe.unet = PeftModel.from_pretrained(pipe.unet, str(LORA))
        log("PeftModel.from_pretrained ok")
    pipe.to("cuda")
    pipe.set_progress_bar_config(disable=True)
    paths = []
    for i, (prompt, seed) in enumerate(zip(PROMPTS, SEEDS), start=1):
        g = torch.Generator("cuda").manual_seed(seed)
        img = pipe(
            prompt, negative_prompt=NEG,
            num_inference_steps=28, guidance_scale=7.5,
            generator=g, width=512, height=512,
        ).images[0]
        dest = SAMP / f"bugadeiro_{i}_s{seed}.png"
        img.save(dest)
        paths.append(str(dest))
        log(f"sample {dest.name}")
    meta_path = OUT / "meta.json"
    meta = json.loads(meta_path.read_text()) if meta_path.exists() else {}
    meta["samples"] = paths
    meta["gen_ok"] = True
    meta_path.write_text(json.dumps(meta, indent=2) + "\n")
    tar_path = Path("/content/result.tar")
    with tarfile.open(tar_path, "w") as tar:
        tar.add(OUT, arcname="out")
    sz = tar_path.stat().st_size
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
