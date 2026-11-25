#!/usr/bin/env python3
"""Deterministic 6-frame idle GIFs from front pixel sprites. No image gen."""
from __future__ import annotations

import math
from pathlib import Path

from PIL import Image, ImageChops, ImageDraw, ImageFont

ROOT = Path("/workspace/sre-day-2026/art/codex-tests")
OUT = ROOT / "gifs"
SCALE = 6
NFRAMES = 6
DURATION_MS = 150
BOB = [0, 1, 2, 1, 0, 1]  # 1-2px up at 1x
BLINK_FRAME = 3
PAD = 8  # 1x padding for bob + rotation
BG = (11, 13, 18, 255)
DARK = (16, 16, 16, 255)
MP4_LOOPS = 4

BOTS = [
    # slug, label, src 1x, trait
    ("bugadeiro", "Bugadeiro", ROOT / "bugadeiro-front/bugadeiro-front-v2.png", "gear"),
    ("vigia", "Vigia", ROOT / "vigia-front/vigia-front-v1.png", "siren"),
    ("grafos", "Grafos", ROOT / "grafos-front/grafos-front-v1.png", "sparkline"),
    ("helm", "Helm", ROOT / "helm-front/helm-front-v1.png", "wheel"),
    ("forasteiro", "Forasteiro", ROOT / "forasteiro-front/forasteiro-front-v1.png", "portal"),
    ("jeronimo", "Jerônimo", ROOT / "jeronimo-front/jeronimo-front-v1.png", "book"),
]


def load_sprite(path: Path) -> Image.Image:
    im = Image.open(path).convert("RGBA")
    # punch leftover zero-alpha junk and near-zero alpha
    px = im.load()
    for y in range(im.height):
        for x in range(im.width):
            r, g, b, a = px[x, y]
            if a < 16:
                px[x, y] = (0, 0, 0, 0)
    return im


def visor_pixels(im: Image.Image, slug: str) -> list[tuple[int, int, tuple]]:
    """Tight cyan visor, plus Jerônimo's quantized indigo window."""
    out = []
    w, h = im.size
    px = im.load()
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a < 200:
                continue
            cyan = b >= 160 and g >= 140 and b > r + 30 and g > r + 20
            # Jerônimo 1x visor after 15-color quantize
            indigo = slug == "jeronimo" and (r, g, b) == (74, 81, 122)
            # Vigia/Helm sometimes have a mid-blue rim; keep only bright cyan
            if cyan or indigo:
                # skip mid-blue false positives (Vigia chest / armor)
                if g < 140 and b < 200 and not indigo:
                    continue
                out.append((x, y, (r, g, b, a)))
    if not out:
        return out
    # Jerônimo's visor is a unique indigo, possibly with small row gaps.
    if slug == "jeronimo":
        return out
    # Keep only the topmost compact cluster so a cyan tool lens
    # (Bugadeiro's magnifier) is not treated as the face visor.
    ys = sorted(set(p[1] for p in out))
    cut = ys[0]
    prev = ys[0]
    for y in ys:
        if y - prev > 4:
            break
        cut = y
        prev = y
    return [p for p in out if p[1] <= cut]


def bbox(pts) -> tuple[int, int, int, int] | None:
    if not pts:
        return None
    xs = [p[0] for p in pts]
    ys = [p[1] for p in pts]
    return min(xs), min(ys), max(xs), max(ys)


def opaque_bbox(im: Image.Image) -> tuple[int, int, int, int]:
    """Inclusive (x0, y0, x1, y1) of opaque pixels."""
    a = im.split()[-1]
    box = a.getbbox()
    if not box:
        return (0, 0, im.width - 1, im.height - 1)
    l, u, r, b = box  # r,b exclusive
    return l, u, max(l, r - 1), max(u, b - 1)


def apply_blink(im: Image.Image, slug: str) -> Image.Image:
    vis = visor_pixels(im, slug)
    box = bbox(vis)
    if not box:
        return im
    out = im.copy()
    px = out.load()
    x0, y0, x1, y1 = box
    cy = (y0 + y1) // 2
    # keep a 1-2px slit at the vertical center; fill the rest with dark ink
    for x, y, col in vis:
        if abs(y - cy) <= 1:
            px[x, y] = col
        else:
            px[x, y] = DARK
    # if the slit is empty somehow, draw a 1px line in a mid visor color
    slit = [p for p in vis if abs(p[1] - cy) <= 1]
    if not slit:
        color = vis[0][2]
        for x in range(x0, x1 + 1):
            if 0 <= cy < im.height:
                r, g, b, a = px[x, cy]
                if a > 0:
                    px[x, cy] = color
    return out


def head_cutoff_y(im: Image.Image, vis: list) -> int:
    """Last 1x row that still belongs to the head (gear/wheel), not the shoulders."""
    x0, y0, x1, y1 = opaque_bbox(im)
    vb = bbox(vis)
    visor_bottom = vb[3] if vb else (y0 + (y1 - y0) // 3)
    widths = []
    px = im.load()
    for y in range(y0, y1 + 1):
        xs = [x for x in range(x0, x1 + 1) if px[x, y][3] > 16]
        widths.append((y, (max(xs) - min(xs) + 1) if xs else 0))
    # typical head width = median of the first rows down to visor_bottom + 4
    head_rows = [w for y, w in widths if y <= visor_bottom + 4 and w > 0]
    if not head_rows:
        return min(y1, visor_bottom + 8)
    typ = max(head_rows)  # full gear/helm width, not the narrow tip
    cutoff = visor_bottom
    for y, w in widths:
        if y <= visor_bottom:
            cutoff = y
            continue
        # shoulders: clearly wider than the head
        if w >= typ + 5:
            break
        cutoff = y
        # include the chin of the head / lower gear teeth
        if y >= visor_bottom + max(12, (y1 - y0) // 4):
            break
    return cutoff


def rotate_head(im: Image.Image, angle: float, vis: list) -> Image.Image:
    """Rotate only the head/gear/wheel pixels around the visor (or head) center."""
    if abs(angle) < 0.05:
        return im
    x0, y0, x1, y1 = opaque_bbox(im)
    hy = head_cutoff_y(im, vis)
    vb = bbox(vis)
    if vb:
        cx = (vb[0] + vb[2]) / 2.0
        cy = (vb[1] + vb[3]) / 2.0
    else:
        cx = (x0 + x1) / 2.0
        cy = (y0 + hy) / 2.0
    # extract head pixels only
    layer = Image.new("RGBA", im.size, (0, 0, 0, 0))
    lp = layer.load()
    sp = im.load()
    count = 0
    for y in range(y0, hy + 1):
        for x in range(x0, x1 + 1):
            col = sp[x, y]
            if col[3] > 16:
                lp[x, y] = col
                count += 1
    if count < 8:
        return im
    # rotate around (cx,cy): pad, rotate, paste back
    pad = max(im.width, im.height) // 3 + 4
    canvas = Image.new("RGBA", (im.width + pad * 2, im.height + pad * 2), (0, 0, 0, 0))
    canvas.paste(layer, (pad, pad), layer)
    rot = canvas.rotate(angle, resample=Image.Resampling.NEAREST, center=(cx + pad, cy + pad), expand=False, fillcolor=(0, 0, 0, 0))
    out = im.copy()
    op = out.load()
    # clear original head pixels
    for y in range(y0, hy + 1):
        for x in range(x0, x1 + 1):
            if lp[x, y][3] > 16:
                op[x, y] = (0, 0, 0, 0)
    dest = Image.new("RGBA", im.size, (0, 0, 0, 0))
    dest.paste(rot, (-pad, -pad), rot)
    return Image.alpha_composite(out, dest)


def flash_siren(im: Image.Image, amount: float) -> Image.Image:
    """Brighten red/orange helmet pixels toward yellow-white."""
    if amount <= 0:
        return im
    out = im.copy()
    px = out.load()
    x0, y0, x1, y1 = opaque_bbox(im)
    hy1 = y0 + int((y1 - y0 + 1) * 0.52)
    for y in range(y0, hy1 + 1):
        for x in range(x0, x1 + 1):
            r, g, b, a = px[x, y]
            if a < 200:
                continue
            if r >= 140 and r > g + 20 and r > b + 20:
                nr = min(255, int(r + (255 - r) * amount))
                ng = min(255, int(g + (240 - g) * amount))
                nb = min(255, int(b + (80 - b) * amount * 0.5))
                px[x, y] = (nr, ng, nb, a)
    return out


def wiggle_sparkline(im: Image.Image, dx: int) -> Image.Image:
    if dx == 0:
        return im
    x0, y0, x1, y1 = opaque_bbox(im)
    # chest band
    cy0 = y0 + int((y1 - y0 + 1) * 0.38)
    cy1 = y0 + int((y1 - y0 + 1) * 0.78)
    # screen: dark pixels in the chest
    px = im.load()
    dark = []
    orange = []
    for y in range(cy0, cy1 + 1):
        for x in range(x0, x1 + 1):
            r, g, b, a = px[x, y]
            if a < 200:
                continue
            luma = 0.3 * r + 0.59 * g + 0.11 * b
            if luma <= 55:
                dark.append((x, y))
            elif r >= 160 and 60 <= g <= 200 and b <= 90 and r > b + 80:
                orange.append((x, y, (r, g, b, a)))
    if not dark or not orange:
        return im
    sx0, sy0, sx1, sy1 = bbox([(x, y, None) for x, y, *_ in orange] + [(x, y, None) for x, y in dark])
    out = im.copy()
    op = out.load()
    # clear original sparkline (restore to nearby dark)
    dark_col = (16, 16, 24, 255)
    if dark:
        # median-ish dark
        dark_col = px[dark[len(dark) // 2][0], dark[len(dark) // 2][1]]
    for x, y, _ in orange:
        op[x, y] = dark_col
    for x, y, col in orange:
        nx = x + dx
        if sx0 <= nx <= sx1 and sy0 <= y <= sy1:
            op[nx, y] = col
        else:
            op[x, y] = col
    return out


def pulse_portal(im: Image.Image, amount: float) -> Image.Image:
    if amount <= 0:
        return im
    out = im.copy()
    px = out.load()
    x0, y0, x1, y1 = opaque_bbox(im)
    hy1 = y0 + int((y1 - y0 + 1) * 0.52)
    for y in range(y0, hy1 + 1):
        for x in range(x0, x1 + 1):
            r, g, b, a = px[x, y]
            if a < 200:
                continue
            if min(r, g, b) >= 160:
                nr = min(255, int(r + (255 - r) * amount))
                ng = min(255, int(g + (255 - g) * amount))
                nb = min(255, int(b + (255 - b) * amount))
                # slight cyan on the peak
                if amount > 0.2:
                    ng = min(255, ng + 8)
                    nb = min(255, nb + 16)
                px[x, y] = (nr, ng, nb, a)
    return out


def flutter_book(im: Image.Image, dx: int) -> Image.Image:
    if dx == 0:
        return im
    out = im.copy()
    x0, y0, x1, y1 = opaque_bbox(im)
    hy1 = y0 + int((y1 - y0 + 1) * 0.58)
    mx = (x0 + x1) // 2
    # ivory/cream page colors (Jerônimo quantized pages)
    page = {
        (248, 240, 214),
        (234, 220, 190),
        (213, 189, 155),
        (245, 226, 130),
        (180, 158, 128),
    }
    src = im
    sp = src.load()
    op = out.load()
    # first clear page pixels in the head, then shift outward
    moved = []
    for y in range(y0, hy1 + 1):
        for x in range(x0, x1 + 1):
            r, g, b, a = sp[x, y]
            if a < 200:
                continue
            if (r, g, b) in page:
                moved.append((x, y, (r, g, b, a)))
                op[x, y] = (0, 0, 0, 0)
    # composite remaining (non-page) already in out except we zeroed pages
    # rebuild from src then apply shift is safer
    out = im.copy()
    op = out.load()
    for x, y, col in moved:
        op[x, y] = (0, 0, 0, 0)
    for x, y, col in moved:
        shift = -dx if x < mx else dx
        nx = x + shift
        if 0 <= nx < im.width:
            # don't overwrite ink/gold if already filled; pages go first
            op[nx, y] = col
        else:
            op[x, y] = col
    return out


def apply_trait(im: Image.Image, trait: str, frame: int) -> Image.Image:
    if trait in ("gear", "wheel"):
        angles = [-8, -4, 0, 4, 8, 0]
        vis = visor_pixels(im, "helm" if trait == "wheel" else "bugadeiro")
        return rotate_head(im, angles[frame], vis)
    if trait == "siren":
        amounts = [0.0, 0.45, 0.1, 0.75, 0.15, 0.35]
        return flash_siren(im, amounts[frame])
    if trait == "sparkline":
        dxs = [0, 1, 2, 1, 0, -1]
        return wiggle_sparkline(im, dxs[frame])
    if trait == "portal":
        amounts = [0.0, 0.25, 0.5, 0.25, 0.0, 0.15]
        return pulse_portal(im, amounts[frame])
    if trait == "book":
        dxs = [0, 1, 2, 1, 0, 1]
        return flutter_book(im, dxs[frame])
    return im


def make_frames(im: Image.Image, slug: str, trait: str, phase: int = 0) -> list[Image.Image]:
    w, h = im.size
    cw, ch = w + PAD * 2, h + PAD * 2 + 2
    frames = []
    for i in range(NFRAMES):
        fi = (i + phase) % NFRAMES
        work = im.copy()
        work = apply_trait(work, trait, fi)
        if fi == BLINK_FRAME:
            work = apply_blink(work, slug)
        canvas = Image.new("RGBA", (cw, ch), BG)
        bob = BOB[fi]
        # bob up: smaller y
        canvas.paste(work, (PAD, PAD + 2 - bob), work)
        # flatten on dark bg
        flat = Image.new("RGBA", canvas.size, BG)
        frame = Image.alpha_composite(flat, canvas)
        up = frame.resize((frame.width * SCALE, frame.height * SCALE), Image.Resampling.NEAREST)
        frames.append(up.convert("RGBA"))
    return frames


def gif_palette_frames(frames: list[Image.Image]) -> list[Image.Image]:
    """Quantize to a shared palette for a cleaner GIF (dark bg, no transparency)."""
    # use first frame+others adaptive pal
    base = frames[0].convert("RGB").quantize(colors=48, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE)
    pal = base
    out = [base]
    for fr in frames[1:]:
        q = fr.convert("RGB").quantize(colors=48, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE, palette=pal)
        out.append(q)
    return out


def save_gif(frames: list[Image.Image], dest: Path) -> None:
    q = gif_palette_frames(frames)
    dest.parent.mkdir(parents=True, exist_ok=True)
    q[0].save(
        dest,
        save_all=True,
        append_images=q[1:],
        duration=DURATION_MS,
        loop=0,
        disposal=2,
        optimize=False,
    )
    print(f"wrote {dest} {frames[0].size} frames={len(frames)} bytes={dest.stat().st_size}")


def font(size: int) -> ImageFont.ImageFont:
    for fp in (
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
        "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
    ):
        if Path(fp).exists():
            return ImageFont.truetype(fp, size)
    return ImageFont.load_default()


def make_lineup(all_frames: list[tuple[str, list[Image.Image]]]) -> list[Image.Image]:
    # all_frames already at x6, may differ in size; align to a common cell
    n = len(all_frames)
    max_w = max(fr[0].width for _, fr in all_frames)
    max_h = max(fr[0].height for _, fr in all_frames)
    label_h = 48
    gap = 18
    side = 28
    cell_w = max_w
    cell_h = max_h + label_h
    W = side * 2 + n * cell_w + (n - 1) * gap
    H = side * 2 + cell_h
    # even dims for yuv420p
    if W % 2:
        W += 1
    if H % 2:
        H += 1
    fnt = font(26)
    frames = []
    for i in range(NFRAMES):
        canvas = Image.new("RGB", (W, H), BG[:3])
        draw = ImageDraw.Draw(canvas)
        for c, (name, frs) in enumerate(all_frames):
            fr = frs[i].convert("RGBA")
            x0 = side + c * (cell_w + gap)
            y0 = side
            sx = x0 + (cell_w - fr.width) // 2
            sy = y0 + (max_h - fr.height)
            # composite onto dark
            tmp = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
            tmp.paste(fr, (sx, sy), fr)
            canvas = Image.alpha_composite(canvas.convert("RGBA"), tmp).convert("RGB")
            draw = ImageDraw.Draw(canvas)
            bbox = draw.textbbox((0, 0), name, font=fnt)
            tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]
            tx = x0 + (cell_w - tw) // 2
            ty = y0 + max_h + (label_h - th) // 2 - 2
            draw.text((tx, ty), name, fill=(230, 228, 222), font=fnt)
        frames.append(canvas.convert("RGBA"))
    return frames


def write_mp4(frames: list[Image.Image], dest: Path, loops: int = MP4_LOOPS) -> None:
    import shutil
    import subprocess
    import tempfile

    tmp = Path(tempfile.mkdtemp(prefix="lineup-mp4-"))
    try:
        seq = frames * loops
        for i, fr in enumerate(seq):
            rgb = fr.convert("RGB")
            w, h = rgb.size
            if w % 2 or h % 2:
                rgb = rgb.crop((0, 0, w - w % 2, h - h % 2))
            rgb.save(tmp / f"f{i:03d}.png")
        cmd = [
            "ffmpeg", "-y",
            "-framerate", "20/3",  # 150ms
            "-i", str(tmp / "f%03d.png"),
            "-c:v", "libx264",
            "-pix_fmt", "yuv420p",
            "-crf", "18",
            "-movflags", "+faststart",
            "-an",
            str(dest),
        ]
        subprocess.run(cmd, check=True, capture_output=True, text=True)
        print(f"wrote {dest} bytes={dest.stat().st_size}")
    except subprocess.CalledProcessError as e:
        print("ffmpeg stderr:", e.stderr[-2000:])
        raise
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    per_bot = []
    for i, (slug, label, src, trait) in enumerate(BOTS):
        im = load_sprite(src)
        print(f"{slug}: src {im.size} visor={len(visor_pixels(im, slug))} trait={trait}")
        # slight phase so the lineup isn't a perfectly synced chorus line
        phase = i % 3
        frames = make_frames(im, slug, trait, phase=0)  # individuals in sync with themselves
        dest = OUT / f"{slug}-idle.gif"
        save_gif(frames, dest)
        per_bot.append((label, frames))
    lineup = make_lineup(per_bot)
    save_gif(lineup, OUT / "lineup-idle.gif")
    write_mp4(lineup, OUT / "lineup-idle.mp4")


if __name__ == "__main__":
    main()
