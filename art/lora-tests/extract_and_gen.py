#!/usr/bin/env python3
"""Extract compact LoRA from the fat UNet save, then generate 4 Bugadeiro samples in fp16."""
from __future__ import annotations

import json, sys, tarfile, time, traceback
from pathlib import Path

import torch
from diffusers import StableDiffusionPipeline, UNet2DConditionModel
from peft import LoraConfig
from safetensors import safe_open
from safetensors.torch import save_file

MODEL_ID = "stable-diffusion-v1-5/stable-diffusion-v1-5"
FAT = Path("/content/out/lora/mdbax-sd15")
ADAPTER = Path("/content/out/lora/mdbax-sd15-adapter")
SAMP = Path("/content/out/samples")
OUT = Path("/content/out")
RANK = 16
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


def extract_lora_tensors(path: Path) -> dict:
    st = path / "diffusion_pytorch_model.safetensors"
    out = {}
    with safe_open(str(st), framework="pt", device="cpu") as f:
        for k in f.keys():
            if "lora_" in k.lower():
                out[k] = f.get_tensor(k)
    log(f"extracted {len(out)} LoRA tensors from {st}")
    return out


def main():
    SAMP.mkdir(parents=True, exist_ok=True)
    ADAPTER.mkdir(parents=True, exist_ok=True)

    lora_src = extract_lora_tensors(FAT)
    # compact save of raw peft-named tensors (fp16)
    compact = {k: v.to(torch.float16).contiguous() for k, v in lora_src.items()}
    save_file(compact, str(ADAPTER / "adapter_model.safetensors"))
    meta_src = json.loads((FAT / "meta.json").read_text()) if (FAT / "meta.json").exists() else {}
    adapter_cfg = {
        "peft_type": "LORA",
        "base_model_name_or_path": MODEL_ID,
        "revision": None,
        "task_type": None,
        "inference_mode": True,
        "r": RANK,
        "lora_alpha": RANK,
        "lora_dropout": 0.0,
        "target_modules": ["to_k", "to_q", "to_v", "to_out.0"],
        "init_lora_weights": "gaussian",
        "use_rslora": False,
        "bias": "none",
    }
    (ADAPTER / "adapter_config.json").write_text(json.dumps(adapter_cfg, indent=2) + "\n")
    (ADAPTER / "meta.json").write_text(json.dumps(meta_src, indent=2) + "\n")
    sz = (ADAPTER / "adapter_model.safetensors").stat().st_size
    log(f"wrote compact adapter {sz} bytes -> {ADAPTER}")

    log("loading base UNet fp16")
    unet = UNet2DConditionModel.from_pretrained(
        MODEL_ID, subfolder="unet", torch_dtype=torch.float16
    )
    lora_cfg = LoraConfig(
        r=RANK,
        lora_alpha=RANK,
        init_lora_weights="gaussian",
        target_modules=["to_k", "to_q", "to_v", "to_out.0"],
    )
    unet.add_adapter(lora_cfg)
    curr = unet.state_dict()
    lora_dst_keys = [k for k in curr if "lora_" in k.lower()]
    log(f"unet adapter slots: {len(lora_dst_keys)}")
    loaded, missing, unused = 0, [], []
    new_sd = {}
    src_keys = set(lora_src)
    for k in lora_dst_keys:
        if k in lora_src:
            new_sd[k] = lora_src[k].to(dtype=curr[k].dtype)
            loaded += 1
        else:
            missing.append(k)
    unused = sorted(src_keys - set(lora_dst_keys))
    log(f"load matched={loaded} missing={len(missing)} unused={len(unused)}")
    if missing[:5]:
        log(f"missing sample: {missing[:5]}")
    if unused[:5]:
        log(f"unused sample: {unused[:5]}")
    if loaded == 0:
        raise RuntimeError("no LoRA tensors matched UNet adapter keys")
    incompat = unet.load_state_dict(new_sd, strict=False)
    log(f"load_state_dict unexpected={len(incompat.unexpected_keys)} missing_total={len(incompat.missing_keys)}")

    log(f"loading pipeline {MODEL_ID}")
    pipe = StableDiffusionPipeline.from_pretrained(
        MODEL_ID, torch_dtype=torch.float16,
        safety_checker=None, requires_safety_checker=False,
    )
    pipe.unet = unet
    pipe.to("cuda", torch.float16)
    # belt and suspenders: everything fp16
    pipe.unet.to(dtype=torch.float16)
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
        log(f"sample {dest.name} {dest.stat().st_size} bytes")

    meta = dict(meta_src)
    meta["samples"] = paths
    meta["gen_ok"] = True
    meta["adapter_bytes"] = sz
    meta["lora_tensors_loaded"] = loaded
    (OUT / "meta.json").write_text(json.dumps(meta, indent=2) + "\n")
    (ADAPTER / "meta.json").write_text(json.dumps(meta, indent=2) + "\n")

    tar_path = Path("/content/result.tar")
    with tarfile.open(tar_path, "w") as tar:
        tar.add(ADAPTER, arcname="out/lora/mdbax-sd15-adapter")
        tar.add(SAMP, arcname="out/samples")
        if (OUT / "meta.json").exists():
            tar.add(OUT / "meta.json", arcname="out/meta.json")
        if (OUT / "train.log").exists():
            tar.add(OUT / "train.log", arcname="out/train.log")
        if (FAT / "meta.json").exists():
            tar.add(FAT / "meta.json", arcname="out/lora/mdbax-sd15/meta.json")
    tsz = tar_path.stat().st_size
    log(f"RESULT_TAR {tsz}")
    print(f"RESULT_TAR {tsz}", flush=True)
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
