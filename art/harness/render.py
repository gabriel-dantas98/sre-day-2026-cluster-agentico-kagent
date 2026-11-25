#!/usr/bin/env python3
"""Compose agents from YAML + part JSON and export sprites, animations, grids.

Usage:
  python3 catalog.py
  python3 render.py
  python3 render.py --hash
"""
from __future__ import annotations

import hashlib
import json
import math
import subprocess
import sys
from pathlib import Path

import yaml
from PIL import Image, ImageDraw, ImageFont

from common import (
    ART,
    C,
    COLORS,
    HARNESS,
    MEDABOTS,
    OUT,
    PARTS_DIR,
    SIZE,
    Canvas,
    apply_overlay,
    load_part,
)

AGENTS_DIR = HARNESS / "agents"
IDLE_FRAMES = 8
SWAP_FRAMES = 12
MEDAFORCE_FRAMES = 16
IDLE_MS = 120
SWAP_MS = 90
XFORM_MS = 90
SCALE = 4

AGENTS_ORDER = [
    ("bug-developer", "Bug-developer", "Fuso"),
    ("plantonista", "Plantonista", "Vigia"),
    ("sre-observability", "SRE Observability", "Grafos"),
    ("kagent-helpers", "kagent helpers", "Helm"),
    ("a2a-visitor", "A2A / ACP visitor", "Forasteiro"),
    ("sao-jeronimo", "São Jerônimo", "Jerônimo"),
]


def _find_part(kind: str, name: str):
    """kind is medals|tinpet|heads|arms_r|arms_l|legs|companions; name is file stem."""
    path = PARTS_DIR / kind / f"{name}.json"
    if not path.exists():
        raise FileNotFoundError(path)
    return load_part(path)


def load_agent(path: Path) -> dict:
    return yaml.safe_load(path.read_text())


def agent_parts(spec: dict) -> dict:
    parts = {
        "tinpet": _find_part("tinpet", spec["tinpet"]),
        "medal": _find_part("medals", spec["medal"]),
        "head": _find_part("heads", spec["head"]),
        "r_arm": _find_part("arms_r", spec["r_arm"]),
        "l_arm": _find_part("arms_l", spec["l_arm"]),
        "legs": _find_part("legs", spec["legs"]),
    }
    if spec.get("companion"):
        parts["companion"] = _find_part("companions", spec["companion"])
    return parts


# ---- layouts: assembled (idle) and exploded (GBA Models sheet language) ----

def layout_positions(spec: dict, mode: str = "assembled") -> dict:
    """Return world positions for each part anchor, 96x96, Medabots proportions."""
    hover = bool(spec.get("hover"))
    # slightly left if a lion sits on the right
    ox = -6 if spec.get("companion") == "lion" else 0
    if mode == "exploded":
        # GBA Models language: head up, arms out, tiny core, legs down, 4px gaps, all on-canvas
        return {
            "head": (48 + ox, 36),
            "tinpet": (48 + ox, 52),
            "l_arm": (16 + ox, 54),
            "r_arm": (80 + ox, 54),
            "legs": (48 + ox, 70),
            "companion": (80, 88),
        }
    # assembled: tight robot, ~2px socket gaps, head fully visible
    return {
        "head": (48 + ox, 42),
        "tinpet": (48 + ox, 50),
        "l_arm": (30 + ox, 50),
        "r_arm": (66 + ox, 50),
        "legs": (48 + ox, (64 if not hover else 68)),
        "companion": (76, 88),
    }


def blit_part(canvas: Canvas, part, world_xy, extra=(0, 0)) -> tuple[int, int]:
    wx, wy = world_xy
    ox = wx - part.anchor[0] + extra[0]
    oy = wy - part.anchor[1] + extra[1]
    canvas.blit(part, ox, oy)
    return ox, oy


def _slot_world(part, slot, origin) -> tuple[int, int] | None:
    if slot not in part.slots:
        return None
    s = part.slots[slot]
    return origin[0] + s[0], origin[1] + s[1]


def compose(spec: dict, parts: dict, *, mode="assembled", t=0, anim="idle",
            swap_part=None, swap_t=0) -> Canvas:
    c = Canvas(SIZE, SIZE)
    pos = layout_positions(spec, mode)
    extras = (spec.get("idle") or {}).get("extras") or []
    blink = False
    bob = 0
    gleam = False

    if anim == "idle":
        amp = int((spec.get("idle") or {}).get("bob") or 1)
        bob = (0, 0, 1, 1, 0, 0, -1, 0)[t % 8] * amp
        blink_f = int((spec.get("idle") or {}).get("blink_frame") or 5)
        blink = (t % 8) == blink_f
        gleam = t % 8 in (1, 2)
    elif anim == "medaforce":
        # slight rise then settle, like the GBA leap/kick energy
        if t < 6:
            bob = -int(t * 0.7)
        else:
            bob = -max(0, 4 - (t - 6))
        gleam = True
        if t > 4:
            mode = "assembled"
    elif anim == "swap":
        # 0-3 assemble, 4-6 explode, 7-8 swap, 9-11 reassemble
        if swap_t <= 3:
            mode = "assembled"
        elif swap_t <= 8:
            mode = "exploded"
            # parts float a little further
            k = min(1.0, (swap_t - 3) / 3)
            pos = layout_positions(spec, "exploded")
            pos["head"] = (pos["head"][0], pos["head"][1] - int(4 * k))
            pos["l_arm"] = (pos["l_arm"][0] - int(6 * k), pos["l_arm"][1])
            pos["r_arm"] = (pos["r_arm"][0] + int(6 * k), pos["r_arm"][1])
            pos["legs"] = (pos["legs"][0], pos["legs"][1] + int(4 * k))
        else:
            mode = "assembled"
        pos = pos if swap_t > 3 else layout_positions(spec, mode)
        gleam = 4 <= swap_t <= 9

    pos = layout_positions(spec, mode) if anim != "swap" or swap_t <= 3 or swap_t > 8 else pos

    # hover bob is already in bob
    body = (0, bob)
    head_off = (0, bob)
    arm_off = (0, bob)
    # unique idle wiggles
    wrench_dx = (0, 0, 1, 1, 0, 0, -1, 0)[t % 8] if "wrench_wiggle" in extras and anim == "idle" else 0
    mag_dy = (0, -1, -1, 0, 0, 1, 1, 0)[t % 8] if "mag_tilt" in extras and anim == "idle" else 0

    # shadow
    if spec.get("hover"):
        rx = 14 - abs(bob)
        c.ellipse(48, 90, rx, 3, C("shadow", 80))
    else:
        c.ellipse(48 + ( -6 if spec.get("companion") == "lion" else 0), 91, 16, 3, C("shadow", 90))

    # medaforce aura behind
    if anim == "medaforce" and t >= 3:
        tint = spec.get("medaforce", {}).get("tint") or spec.get("accent") or "medalh"
        rad = 10 + t
        for i in range(10):
            ang = math.radians(i * 36 + t * 14)
            c.p(int(48 + rad * math.cos(ang)), int(50 + rad * 1.1 * math.sin(ang)), C(tint, 200))

    # draw order: companion behind? no — companion to the side in front of shadow
    # GBA order: legs, tinpet, arms, head, medal
    # companion after legs (sits beside)

    # legs
    lox, loy = blit_part(c, parts["legs"], pos["legs"], (0, bob if not spec.get("hover") else 0))
    # tinpet
    tox, toy = blit_part(c, parts["tinpet"], pos["tinpet"], body)
    # r_arm (drawn first = slightly behind)
    r_part = parts["r_arm"]
    if anim == "swap" and (spec.get("swap") or {}).get("slot") == "r_arm" and swap_t >= 7 and swap_part is not None:
        r_part = swap_part
    rox, roy = blit_part(c, r_part, pos["r_arm"], (wrench_dx if r_part.pid.endswith("wrench") else 0, bob))
    # l_arm
    l_part = parts["l_arm"]
    if anim == "swap" and (spec.get("swap") or {}).get("slot") == "l_arm" and swap_t >= 7 and swap_part is not None:
        l_part = swap_part
    lox2, loy2 = blit_part(c, l_part, pos["l_arm"], (0, bob + mag_dy))
    # head
    hox, hoy = blit_part(c, parts["head"], pos["head"], head_off)
    if blink and "blink" in parts["head"].overlays:
        apply_overlay(c, parts["head"].overlays["blink"], hox, hoy)
    # medal on forehead
    medal_local = parts["head"].slots.get("medal", parts["head"].anchor)
    mx = hox + medal_local[0]
    my = hoy + medal_local[1]
    blit_part(c, parts["medal"], (mx, my), (0, 0))
    if gleam:
        c.p(mx - 2, my - 2, "medalh")
        c.p(mx - 3, my - 1, "medalh")

    # extras painted on top
    _paint_extras(c, spec, parts, extras, t, anim, {
        "legs": (lox, loy), "head": (hox, hoy), "r_arm": (rox, roy), "l_arm": (lox2, loy2),
    })

    # companion
    if "companion" in parts:
        cox, coy = blit_part(c, parts["companion"], pos["companion"], (0, 0 if anim != "medaforce" else -int(min(t, 6))))
        if "lion_tail" in extras and anim == "idle":
            tw = int(1.5 * math.sin(t * 0.9))
            tail = parts["companion"].slots.get("tail")
            if tail:
                c.p(cox + tail[0] + tw, coy + tail[1] - 1, "lion")
                c.p(cox + tail[0] + tw + 1, coy + tail[1], "lion2")

    # medaforce library burst
    if anim == "medaforce" and spec.get("medaforce", {}).get("library") and t >= 6:
        for i, (sx, sy) in enumerate(((-14, -8), (12, -6), (0, -16))):
            ang = t * 0.5 + i
            fx = 42 + sx + int(3 * math.cos(ang))
            fy = 44 + sy + int(2 * math.sin(ang))
            c.box(fx, fy, fx + 7, fy + 4, "paper", "ink")
            c.vline(fx + 1, fy, fy + 4, "gold2")

    return c


def _paint_extras(c, spec, parts, extras, t, anim, origins):
    # siren flash
    if "siren" in extras and parts["head"].slots.get("siren"):
        sx, sy = origins["head"][0] + parts["head"].slots["siren"][0], origins["head"][1] + parts["head"].slots["siren"][1]
        if t % 4 < 2 or anim == "medaforce":
            c.p(sx, sy - 5, "amberh")
            c.p(sx - 4, sy - 2, "amber")
            c.p(sx + 4, sy - 2, "amber")
    # coffee steam
    if "steam" in extras and parts["r_arm"].slots.get("steam"):
        sx, sy = origins["r_arm"][0] + parts["r_arm"].slots["steam"][0], origins["r_arm"][1] + parts["r_arm"].slots["steam"][1]
        for i, ox in enumerate((0, 2, -1)):
            c.p(sx + ox, sy - 2 - ((t + i * 2) % 5), C("steelh", 200))
    # pager
    if "pager_blink" in extras and parts["legs"].slots.get("pager"):
        px, py = origins["legs"][0] + parts["legs"].slots["pager"][0], origins["legs"][1] + parts["legs"].slots["pager"][1]
        c.p(px, py, "graphg" if t % 8 in (2, 3) or anim == "medaforce" else "teal2")
    # graph scroll on chest screen
    if ("graph_scroll" in extras or anim == "medaforce") and parts["legs"].slots.get("screen"):
        sc = parts["legs"].slots["screen"]
        x0, y0 = origins["legs"][0] + sc[0], origins["legs"][1] + sc[1]
        x1, y1 = origins["legs"][0] + sc[2], origins["legs"][1] + sc[3]
        c.rect(x0, y0, x1, y1, "screen")
        prev = None
        for i in range(x1 - x0 + 1):
            yy = y0 + 3 + int(2 * math.sin((i + t) * 0.7))
            c.p(x0 + i, yy, "graphg")
            if prev is not None and yy != prev:
                step = 1 if yy > prev else -1
                for k in range(prev, yy, step):
                    c.p(x0 + i, k, "graphg")
            prev = yy
        prev = None
        for i in range(x1 - x0 + 1):
            yy = y0 + 6 + int(2 * math.sin((i + t + 3) * 0.6))
            c.p(x0 + i, min(yy, y1), "grapho")
            prev = yy
    # portal pulse
    if "portal_pulse" in extras and parts["r_arm"].slots.get("ring"):
        cx = origins["r_arm"][0] + parts["r_arm"].slots["ring"][0]
        cy = origins["r_arm"][1] + parts["r_arm"].slots["ring"][1]
        rr = 7 + (1 if t % 8 in (2, 3, 6, 7) else 0)
        for deg in range(0, 360, 12):
            a = math.radians(deg)
            c.p(int(cx + rr * math.cos(a)), int(cy + rr * math.sin(a)), "mint" if (deg // 12 + t) % 2 else "mint2")
    # antenna blink
    if "antenna_blink" in extras and parts["head"].slots.get("antennas"):
        ax, ay = origins["head"][0] + parts["head"].slots["antennas"][0], origins["head"][1] + parts["head"].slots["antennas"][1]
        c.p(ax + (t % 5) - 2, ay, "mint")
    # hover glow
    if "hover_glow" in extras:
        for slot in ("glow_l", "glow_r"):
            if slot in parts["legs"].slots:
                gx, gy = origins["legs"][0] + parts["legs"].slots[slot][0], origins["legs"][1] + parts["legs"].slots[slot][1]
                c.ellipse(gx, gy + 1, 5, 2, C("blueh", 120 + 40 * (t % 3)))


# ---- export helpers ----

def rgba_hash(im: Image.Image) -> str:
    return hashlib.sha256(im.tobytes()).hexdigest()


def to_indexed(im: Image.Image) -> Image.Image:
    pal = Image.new("P", (1, 1))
    data = [0, 0, 0]
    seen = {(0, 0, 0)}
    for rgb in COLORS.values():
        if rgb not in seen:
            data.extend(rgb)
            seen.add(rgb)
    while len(data) < 768:
        data.extend([0, 0, 0])
    pal.putpalette(data[:768])
    alpha = im.split()[-1]
    rgb = im.convert("RGB")
    mask = alpha.point(lambda a: 255 if a < 16 else 0)
    rgb.paste((0, 0, 0), mask=mask)
    p = rgb.quantize(palette=pal, dither=Image.Dither.NONE)
    px, mx = p.load(), mask.load()
    for y in range(p.height):
        for x in range(p.width):
            if mx[x, y]:
                px[x, y] = 0
    p.info["transparency"] = 0
    return p


def save_gif(frames, path: Path, duration: int) -> None:
    indexed = [to_indexed(f) for f in frames]
    indexed[0].save(path, save_all=True, append_images=indexed[1:], duration=duration,
                    loop=0, disposal=2, transparency=0, optimize=False)


def nn(im, k):
    return im.resize((im.width * k, im.height * k), Image.Resampling.NEAREST)


def write_frames(frames, folder: Path, prefix: str):
    folder.mkdir(parents=True, exist_ok=True)
    paths = []
    for i, fr in enumerate(frames):
        p = folder / f"{prefix}_{i:02d}.png"
        fr.save(p, "PNG")
        paths.append(p)
    return paths


def encode_webm(folder: Path, prefix: str, out: Path, fps: float, scale: int = 4) -> None:
    pattern = str(folder / f"{prefix}_%02d.png")
    cmd = [
        "ffmpeg", "-y", "-framerate", str(fps), "-i", pattern,
        "-vf", f"scale=iw*{scale}:ih*{scale}:flags=neighbor,format=yuva420p",
        "-c:v", "libvpx-vp9", "-pix_fmt", "yuva420p", "-auto-alt-ref", "0",
        "-metadata:s:v:0", "alpha_mode=1", "-b:v", "0", "-crf", "30", "-an", str(out),
    ]
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode != 0:
        raise RuntimeError(r.stderr[-2000:])


def strip_frames(frames, scale=3, gap=2, bg=(28, 26, 32, 255)):
    w, h = frames[0].size
    sw, sh = w * scale, h * scale
    img = Image.new("RGBA", (len(frames) * (sw + gap) - gap + 8, sh + 8), bg)
    for i, fr in enumerate(frames):
        img.paste(nn(fr, scale), (4 + i * (sw + gap), 4), nn(fr, scale))
    return img


def fonts():
    return (
        ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 26),
        ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 20),
        ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 16),
        ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 13),
        ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 11),
    )


def fit_contain(im, box, bg=(244, 241, 234)):
    bw, bh = box
    canvas = Image.new("RGB", (bw, bh), bg)
    im = im.convert("RGB")
    s = min(bw / im.width, bh / im.height)
    nw, nh = int(im.width * s), int(im.height * s)
    r = im.resize((nw, nh), Image.Resampling.LANCZOS)
    canvas.paste(r, ((bw - nw) // 2, (bh - nh) // 2))
    return canvas


def resolve_swap(spec) -> "Part | None":
    sw = spec.get("swap") or {}
    if not sw.get("to"):
        return None
    name = sw["to"]
    # allow swapping in a part from any slot folder (e.g. a left-arm tool onto the right arm)
    for folder in ("arms_r", "arms_l", "heads", "legs", "medals", "companions"):
        cand = PARTS_DIR / folder / f"{name}.json"
        if cand.exists():
            return load_part(cand)
    raise FileNotFoundError(f"swap target not found: {name}")


def build_all(do_hash=False) -> dict:
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "sprites").mkdir(exist_ok=True)
    (OUT / "exploded").mkdir(exist_ok=True)
    (OUT / "idle").mkdir(exist_ok=True)
    (OUT / "swap").mkdir(exist_ok=True)
    (OUT / "medaforce").mkdir(exist_ok=True)
    (OUT / "strips").mkdir(exist_ok=True)
    (OUT / "frames").mkdir(exist_ok=True)

    hashes = {}
    statics = {}
    exploded = {}
    idle_map = {}

    for key, title, callsign in AGENTS_ORDER:
        spec = load_agent(AGENTS_DIR / f"{key}.yaml")
        parts = agent_parts(spec)
        assembled = compose(spec, parts, mode="assembled", t=0, anim="idle").im
        expl = compose(spec, parts, mode="exploded", t=0, anim="idle").im
        statics[key] = assembled
        exploded[key] = expl
        assembled.save(OUT / "sprites" / f"{key}.png")
        nn(assembled, 6).save(OUT / "sprites" / f"{key}@6x.png")
        expl.save(OUT / "exploded" / f"{key}.png")
        nn(expl, 6).save(OUT / "exploded" / f"{key}@6x.png")
        hashes[f"{key}/assembled"] = rgba_hash(assembled)
        hashes[f"{key}/exploded"] = rgba_hash(expl)

        idle = [compose(spec, parts, mode="assembled", t=t, anim="idle").im for t in range(IDLE_FRAMES)]
        idle_map[key] = idle
        write_frames(idle, OUT / "frames" / key / "idle", "idle")
        save_gif(idle, OUT / "idle" / f"{key}.gif", IDLE_MS)
        encode_webm(OUT / "frames" / key / "idle", "idle", OUT / "idle" / f"{key}.webm", 1000 / IDLE_MS, scale=4)
        strip_frames(idle, scale=3).save(OUT / "strips" / f"{key}-idle-strip.png")

        swap_part = resolve_swap(spec)
        nswap = int((spec.get("swap") or {}).get("frames") or SWAP_FRAMES)
        swap_fr = [compose(spec, parts, t=t, anim="swap", swap_part=swap_part, swap_t=t).im for t in range(nswap)]
        write_frames(swap_fr, OUT / "frames" / key / "swap", "swap")
        save_gif(swap_fr, OUT / "swap" / f"{key}.gif", SWAP_MS)
        encode_webm(OUT / "frames" / key / "swap", "swap", OUT / "swap" / f"{key}.webm", 1000 / SWAP_MS, scale=4)
        strip_frames(swap_fr, scale=2).save(OUT / "strips" / f"{key}-swap-strip.png")

        nx = int((spec.get("medaforce") or {}).get("frames") or MEDAFORCE_FRAMES)
        mf = [compose(spec, parts, mode="assembled", t=t, anim="medaforce").im for t in range(nx)]
        write_frames(mf, OUT / "frames" / key / "medaforce", "mf")
        save_gif(mf, OUT / "medaforce" / f"{key}.gif", XFORM_MS)
        encode_webm(OUT / "frames" / key / "medaforce", "mf", OUT / "medaforce" / f"{key}.webm", 1000 / XFORM_MS, scale=4)
        strip_frames(mf, scale=2).save(OUT / "strips" / f"{key}-medaforce-strip.png")
        print("ok", key)

    build_pixel_contact(statics, exploded, idle_map)
    build_medabots_contact()
    build_grid_v2(statics, exploded, idle_map)
    build_grid_v2_gif(idle_map)

    hash_path = OUT / "RGBA-HASHES.txt"
    lines = [f"{k}  {v}" for k, v in sorted(hashes.items())]
    hash_path.write_text("\n".join(lines) + "\n")
    if do_hash:
        print(hash_path.read_text())
    return hashes


def build_pixel_contact(statics, exploded, idle_map):
    title, bold, regular, small, tiny = fonts()
    cell = SIZE * 4
    pad = 20
    header = 88
    cols, rows = 3, 2
    w = pad * 2 + cols * (cell * 2 + 12) + (cols - 1) * pad
    h = header + rows * (cell + 52) + pad
    img = Image.new("RGB", (w, h), (28, 26, 32))
    d = ImageDraw.Draw(img)
    d.text((pad, 18), "Cluster Agêntico  ·  pixel-medabots harness  ·  96×96", font=bold, fill=(240, 232, 210))
    d.text((pad, 50), "esquerda = montado   ·   direita = peças explodidas (layout GBA Models)   ·   paleta trancada", font=small, fill=(160, 152, 140))
    for i, (key, name, callsign) in enumerate(AGENTS_ORDER):
        r, cidx = divmod(i, 3)
        x = pad + cidx * (cell * 2 + 12 + pad)
        y = header + r * (cell + 52)
        pair = Image.new("RGBA", (cell * 2 + 12, cell), (0, 0, 0, 0))
        for xx in range(0, cell * 2 + 12, 8):
            for yy in range(0, cell, 8):
                col = (48, 46, 54) if ((xx // 8) + (yy // 8)) % 2 == 0 else (36, 34, 42)
                ImageDraw.Draw(pair).rectangle((xx, yy, xx + 7, yy + 7), fill=col)
        a = nn(statics[key], 4)
        e = nn(exploded[key], 4)
        pair.paste(a, (0, 0), a)
        pair.paste(e, (cell + 12, 0), e)
        img.paste(pair.convert("RGB"), (x, y))
        d.rectangle((x, y, x + cell * 2 + 11, y + cell - 1), outline=(90, 84, 80))
        d.text((x, y + cell + 6), f"{name}  ·  “{callsign}”", font=regular, fill=(240, 232, 210))
    path = OUT / "contact-sheet.png"
    img.save(path, "PNG")
    print("pixel contact", path, img.size)


def build_medabots_contact():
    title, bold, regular, small, tiny = fonts()
    files = [(k, MEDABOTS / f"{k}.png") for k, _, _ in AGENTS_ORDER]
    if not all(p.exists() for _, p in files):
        print("skip medabots contact")
        return
    cell_w, cell_h = 280, 374
    pad, header, cols, rows = 20, 90, 3, 2
    lineup = MEDABOTS / "lineup.png"
    lineup_h = 280 if lineup.exists() else 0
    w = pad * 2 + cols * cell_w + (cols - 1) * pad
    h = header + rows * (cell_h + 44) + (lineup_h + 50 if lineup_h else 0) + pad
    img = Image.new("RGB", (w, h), (244, 241, 234))
    d = ImageDraw.Draw(img)
    d.text((pad, 22), "Cluster Agêntico com kagent  ·  ilustração Medabots", font=bold, fill=(32, 28, 30))
    d.text((pad, 54), "Personagens originais  ·  Medalha na testa  ·  peças trocáveis  ·  cores da v1", font=small, fill=(90, 80, 70))
    names = {k: n for k, n, _ in AGENTS_ORDER}
    calls = {k: c for k, _, c in AGENTS_ORDER}
    for i, (key, path) in enumerate(files):
        r, c = divmod(i, 3)
        x = pad + c * (cell_w + pad)
        y = header + r * (cell_h + 44)
        img.paste(fit_contain(Image.open(path), (cell_w, cell_h)), (x, y))
        d.rectangle((x, y, x + cell_w - 1, y + cell_h - 1), outline=(200, 190, 175))
        d.text((x, y + cell_h + 6), f"{names[key]}  ·  “{calls[key]}”", font=small, fill=(40, 36, 34))
    if lineup.exists():
        ly = header + rows * (cell_h + 44) + 8
        d.text((pad, ly), "Lineup da equipe", font=regular, fill=(40, 36, 34))
        img.paste(fit_contain(Image.open(lineup), (w - 2 * pad, lineup_h)), (pad, ly + 26))
    path = MEDABOTS / "contact-sheet.png"
    img.save(path, "PNG")
    print("medabots contact", path, img.size)


def build_grid_v2(statics, exploded, idle_map):
    title, bold, regular, small, tiny = fonts()
    # rows = agents; cols = Medabots illustration | harness sprite (exploded, NN) | idle strip
    col_labels = ["Ilustração Medabots", "Harness (explodido, NN)", "Faixa de frames do idle"]
    row_h = 220
    left_label = 200
    col_w = [260, 240, 500]
    pad = 16
    header = 128
    footer = 24
    w = left_label + sum(col_w) + pad * 5
    h = header + 6 * (row_h + pad) + footer
    img = Image.new("RGB", (w, h), (246, 243, 236))
    d = ImageDraw.Draw(img)
    d.text((pad * 2, 16), "Cluster Agêntico com kagent  ·  grid v2  ·  Medabots", font=title, fill=(28, 24, 26))
    d.text((pad * 2, 52), "Ilustração  ·  sprite do harness (layout explodido GBA)  ·  idle montado  ·  callsigns iguais", font=small, fill=(90, 80, 70))
    x = left_label + pad
    for i, lab in enumerate(col_labels):
        d.rectangle((x, header - 30, x + col_w[i], header - 6), fill=(32, 28, 30))
        d.text((x + 8, header - 26), lab, font=tiny, fill=(240, 232, 210))
        x += col_w[i] + pad
    for r, (key, name, callsign) in enumerate(AGENTS_ORDER):
        y = header + r * (row_h + pad)
        d.rectangle((pad, y, left_label - 8, y + row_h), fill=(32, 28, 30))
        d.text((pad + 14, y + 70), name, font=regular, fill=(240, 232, 210))
        d.text((pad + 14, y + 98), f"“{callsign}”", font=small, fill=(212, 180, 90))
        x = left_label + pad
        # col 1 illustration
        g = MEDABOTS / f"{key}.png"
        cell = fit_contain(Image.open(g), (col_w[0], row_h), (255, 252, 246)) if g.exists() else Image.new("RGB", (col_w[0], row_h), (255, 252, 246))
        img.paste(cell, (x, y))
        d.rectangle((x, y, x + col_w[0] - 1, y + row_h - 1), outline=(200, 190, 175))
        x += col_w[0] + pad
        # col 2 exploded sprite NN
        cell = Image.new("RGB", (col_w[1], row_h), (255, 252, 246))
        k = min(col_w[1] // SIZE, row_h // SIZE)
        spr = nn(exploded[key], k)
        cx, cy = (col_w[1] - spr.width) // 2, (row_h - spr.height) // 2
        cd = ImageDraw.Draw(cell)
        for yy in range(cy, cy + spr.height, 8):
            for xx in range(cx, cx + spr.width, 8):
                col = (230, 226, 218) if ((xx // 8) + (yy // 8)) % 2 == 0 else (244, 241, 234)
                cd.rectangle((xx, yy, xx + 7, yy + 7), fill=col)
        cell.paste(spr, (cx, cy), spr)
        img.paste(cell, (x, y))
        d.rectangle((x, y, x + col_w[1] - 1, y + row_h - 1), outline=(200, 190, 175))
        x += col_w[1] + pad
        # col 3 idle strip
        strip = strip_frames(idle_map[key], scale=2, gap=2, bg=(255, 252, 246, 255))
        cell = Image.new("RGB", (col_w[2], row_h), (255, 252, 246))
        sc = min((col_w[2] - 12) / strip.width, (row_h - 12) / strip.height)
        nw, nh = int(strip.width * sc), int(strip.height * sc)
        rs = strip.resize((nw, nh), Image.Resampling.NEAREST)
        cell.paste(rs.convert("RGB"), ((col_w[2] - nw) // 2, (row_h - nh) // 2))
        img.paste(cell, (x, y))
        d.rectangle((x, y, x + col_w[2] - 1, y + row_h - 1), outline=(200, 190, 175))
    path = ART / "grid-v2.png"
    img.save(path, "PNG")
    print("grid-v2", path, img.size)


def build_grid_v2_gif(idle_map):
    scale, gap, label_h = 3, 8, 16
    cell = SIZE * scale
    cols, rows = 3, 2
    w = gap + cols * (cell + gap)
    h = gap + rows * (cell + label_h + gap)
    font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 11)
    frames = []
    for t in range(IDLE_FRAMES):
        canvas = Image.new("RGBA", (w, h), (28, 26, 32, 255))
        d = ImageDraw.Draw(canvas)
        for i, (key, name, callsign) in enumerate(AGENTS_ORDER):
            r, c = divmod(i, 3)
            x = gap + c * (cell + gap)
            y = gap + r * (cell + label_h + gap)
            for yy in range(y, y + cell, 6):
                for xx in range(x, x + cell, 6):
                    col = (48, 46, 54, 255) if ((xx // 6) + (yy // 6)) % 2 == 0 else (36, 34, 42, 255)
                    d.rectangle((xx, yy, xx + 5, yy + 5), fill=col)
            spr = nn(idle_map[key][t], scale)
            canvas.paste(spr, (x, y), spr)
            d.text((x, y + cell + 2), name, font=font, fill=(230, 222, 200))
        frames.append(canvas)
    path = ART / "grid-v2.gif"
    save_gif(frames, path, IDLE_MS)
    tmp = OUT / "frames" / "grid-v2"
    write_frames(frames, tmp, "grid")
    try:
        encode_webm(tmp, "grid", ART / "grid-v2.webm", 1000 / IDLE_MS, scale=1)
    except Exception as e:
        print("grid-v2 webm failed", e)
    print("grid-v2.gif", path)


if __name__ == "__main__":
    build_all(do_hash="--hash" in sys.argv)
