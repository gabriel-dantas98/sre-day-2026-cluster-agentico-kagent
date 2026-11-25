#!/usr/bin/env python3
"""Downscale a generated sprite to AX size, quantize, outline, export @1x and @6x."""
from __future__ import annotations

import argparse
from pathlib import Path

import libimgquant
from PIL import Image

# Typical AX median; height will be computed from content aspect, clamped.
MAX_W, MAX_H = 96, 112
MIN_H = 86


def tight(im: Image.Image, pad: int = 1) -> Image.Image:
    a = im.split()[-1]
    box = a.getbbox()
    if not box:
        return im
    x0, y0, x1, y1 = box
    x0, y0 = max(0, x0 - pad), max(0, y0 - pad)
    x1, y1 = min(im.width, x1 + pad), min(im.height, y1 + pad)
    return im.crop((x0, y0, x1, y1))


def chroma_or_keep_alpha(im: Image.Image) -> Image.Image:
    im = im.convert("RGBA")
    # If already has useful alpha, keep it. Else punch near-white / near-magenta bg.
    extrema = im.getextrema()
    a_min, a_max = extrema[3]
    if a_max - a_min > 40 and a_min < 16:
        return im
    px = im.load()
    # sample corners for bg
    corners = [px[0, 0], px[im.width - 1, 0], px[0, im.height - 1], px[im.width - 1, im.height - 1]]
    # average corner
    br = sum(c[0] for c in corners) // 4
    bg = sum(c[1] for c in corners) // 4
    bb = sum(c[2] for c in corners) // 4
    out = im.copy()
    op = out.load()
    for y in range(im.height):
        for x in range(im.width):
            r, g, b, a = px[x, y]
            if abs(r - br) + abs(g - bg) + abs(b - bb) < 48:
                op[x, y] = (r, g, b, 0)
    return out


def downscale(im: Image.Image) -> Image.Image:
    im = tight(im, pad=2)
    w, h = im.size
    scale = min(MAX_W / w, MAX_H / h)
    # if already in range, still shrink so long edge ~ median 100 tall or 68 wide
    if h > MAX_H or w > MAX_W:
        nw, nh = max(1, int(round(w * scale))), max(1, int(round(h * scale)))
    else:
        nw, nh = w, h
    if nh < MIN_H and h > MIN_H:
        # generated image was large; after scale we should be in band
        pass
    return im.resize((nw, nh), Image.Resampling.LANCZOS)


def quantize(im: Image.Image, max_colors: int = 15) -> Image.Image:
    """libimgquant: max_colors includes any translucent entries."""
    raw = im.tobytes()
    result = libimgquant.quantize(raw, im.width, im.height, max_colors=max_colors)
    pal = result.palette  # list of (r,g,b,a)
    idx = result.indices
    out = Image.new("RGBA", im.size)
    px = out.load()
    i = 0
    for y in range(im.height):
        for x in range(im.width):
            px[x, y] = pal[idx[i]]
            i += 1
    return out


def snap8(im: Image.Image) -> Image.Image:
    """Snap opaque RGB channels to GBA-like multiples of 8."""
    out = im.copy()
    px = out.load()
    for y in range(out.height):
        for x in range(out.width):
            r, g, b, a = px[x, y]
            if a < 16:
                px[x, y] = (0, 0, 0, 0)
                continue
            def s(v):
                return max(0, min(248, int(round(v / 8) * 8)))
            px[x, y] = (s(r), s(g), s(b), 255)
    return out


def outline(im: Image.Image, ink=(16, 16, 16, 255)) -> Image.Image:
    src = im.copy()
    sp = src.load()
    out = im.copy()
    op = out.load()
    w, h = im.size
    dirs = [(-1, 0), (1, 0), (0, -1), (0, 1), (-1, -1), (1, -1), (-1, 1), (1, 1)]
    for y in range(h):
        for x in range(w):
            if sp[x, y][3] == 0:
                hit = False
                for dx, dy in dirs:
                    nx, ny = x + dx, y + dy
                    if 0 <= nx < w and 0 <= ny < h and sp[nx, ny][3] > 0:
                        hit = True
                        break
                if hit:
                    op[x, y] = ink
    return out


def process(src: Path, dest: Path, max_colors: int = 15) -> Image.Image:
    im = Image.open(src).convert("RGBA")
    im = chroma_or_keep_alpha(im)
    im = downscale(im)
    im = snap8(im)
    im = quantize(im, max_colors=max_colors)
    im = outline(im)
    im = tight(im, pad=1)
    dest.parent.mkdir(parents=True, exist_ok=True)
    im.save(dest)
    im.resize((im.width * 6, im.height * 6), Image.Resampling.NEAREST).save(
        dest.with_name(dest.stem + "@6x.png")
    )
    # report
    colors = {(p[0], p[1], p[2]) for p in im.getdata() if p[3] > 0}
    print(f"wrote {dest} {im.size} colors={len(colors)}")
    print(f"wrote {dest.with_name(dest.stem + '@6x.png')}")
    return im


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("src")
    ap.add_argument("dest")
    ap.add_argument("--colors", type=int, default=15)
    args = ap.parse_args()
    process(Path(args.src), Path(args.dest), max_colors=args.colors)


if __name__ == "__main__":
    main()
