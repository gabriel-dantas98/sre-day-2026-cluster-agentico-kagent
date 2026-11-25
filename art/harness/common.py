#!/usr/bin/env python3
"""Shared canvas, locked palette, and part I/O for the Medabots harness."""
from __future__ import annotations

import json
from pathlib import Path

from PIL import Image

HARNESS = Path(__file__).resolve().parent
PALETTE_PATH = HARNESS / "palette.json"
PARTS_DIR = HARNESS / "parts"
ART = HARNESS.parent
OUT = ART / "pixel-medabots"
MEDABOTS = ART / "medabots"


def load_palette() -> dict:
    data = json.loads(PALETTE_PATH.read_text())
    colors = {k: tuple(v) for k, v in data["colors"].items()}
    return {"size": int(data["size"]), "colors": colors}


PAL = load_palette()
COLORS = PAL["colors"]
SIZE = PAL["size"]


def C(name: str, a: int = 255) -> tuple:
    r, g, b = COLORS[name]
    return (r, g, b, a)


def name_of(rgb: tuple) -> str:
    for n, c in COLORS.items():
        if tuple(c) == tuple(rgb[:3]):
            return n
    raise ValueError(f"pixel {rgb} is not in the locked palette")


class Canvas:
    def __init__(self, w: int, h: int):
        self.w, self.h = w, h
        self.im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        self.px = self.im.load()

    def p(self, x, y, c) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            if isinstance(c, str):
                c = C(c)
            self.px[x, y] = c

    def rect(self, x0, y0, x1, y1, c) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.p(x, y, c)

    def hline(self, x0, x1, y, c) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        for x in range(x0, x1 + 1):
            self.p(x, y, c)

    def vline(self, x, y0, y1, c) -> None:
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            self.p(x, y, c)

    def box(self, x0, y0, x1, y1, fill, ink="ink") -> None:
        self.rect(x0, y0, x1, y1, fill)
        self.hline(x0, x1, y0, ink)
        self.hline(x0, x1, y1, ink)
        self.vline(x0, y0, y1, ink)
        self.vline(x1, y0, y1, ink)

    def disc(self, cx, cy, r, fill, ink=None) -> None:
        r2 = r * r
        for y in range(cy - r, cy + r + 1):
            for x in range(cx - r, cx + r + 1):
                if (x - cx) ** 2 + (y - cy) ** 2 <= r2:
                    self.p(x, y, fill)
        if ink:
            for y in range(cy - r - 1, cy + r + 2):
                for x in range(cx - r - 1, cx + r + 2):
                    d2 = (x - cx) ** 2 + (y - cy) ** 2
                    if r2 < d2 <= (r + 1) ** 2:
                        self.p(x, y, ink)

    def ellipse(self, cx, cy, rx, ry, fill, ink=None) -> None:
        rx, ry = max(rx, 0.5), max(ry, 0.5)
        for y in range(int(cy - ry), int(cy + ry) + 1):
            for x in range(int(cx - rx), int(cx + rx) + 1):
                if ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1.0:
                    self.p(x, y, fill)
        if ink:
            for y in range(int(cy - ry) - 1, int(cy + ry) + 2):
                for x in range(int(cx - rx) - 1, int(cx + rx) + 2):
                    d = ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2
                    d2 = ((x - cx) / (rx + 1)) ** 2 + ((y - cy) / (ry + 1)) ** 2
                    if d > 1 and d2 <= 1:
                        self.p(x, y, ink)

    def blit(self, other: "Canvas", ox: int, oy: int) -> None:
        op = other.px
        for y in range(other.h):
            for x in range(other.w):
                pix = op[x, y]
                if pix[3]:
                    self.p(ox + x, oy + y, pix)

    def highlight(self, cx, cy, r, color="steelh") -> None:
        """Soft 3D-style highlight blob."""
        for y in range(cy - r, cy + 1):
            for x in range(cx - r, cx + 1):
                if (x - cx) ** 2 + (y - cy) ** 2 <= r * r:
                    self.p(x, y, color)


class Part(Canvas):
    def __init__(self, w, h, anchor, slots=None, pid=""):
        super().__init__(w, h)
        self.anchor = [int(anchor[0]), int(anchor[1])]
        self.slots = {k: [int(v[0]), int(v[1])] if len(v) == 2 else [int(x) for x in v] for k, v in (slots or {}).items()}
        self.pid = pid
        self.overlays: dict[str, list] = {}

    def to_dict(self) -> dict:
        pixels = []
        for y in range(self.h):
            for x in range(self.w):
                r, g, b, a = self.px[x, y]
                if a:
                    pixels.append([x, y, name_of((r, g, b)), int(a)])
        pixels.sort()
        return {
            "id": self.pid,
            "w": self.w,
            "h": self.h,
            "anchor": self.anchor,
            "slots": self.slots,
            "pixels": pixels,
            "overlays": {k: sorted(v) for k, v in self.overlays.items()},
        }

    def save(self, folder: Path) -> Path:
        folder.mkdir(parents=True, exist_ok=True)
        data = self.to_dict()
        jp = folder / f"{Path(self.pid).name}.json"
        jp.write_text(json.dumps(data, indent=2, sort_keys=True) + "\n")
        self.im.save(folder / f"{Path(self.pid).name}.png", "PNG")
        return jp


def part_from_dict(d: dict) -> Part:
    p = Part(d["w"], d["h"], d["anchor"], d.get("slots") or {}, d["id"])
    for item in d["pixels"]:
        x, y, name, *rest = item
        a = int(rest[0]) if rest else 255
        p.p(x, y, C(name, a))
    p.overlays = {k: [list(t) for t in v] for k, v in (d.get("overlays") or {}).items()}
    return p


def load_part(path: Path) -> Part:
    return part_from_dict(json.loads(path.read_text()))


def apply_overlay(canvas: Canvas, overlay: list, ox: int, oy: int) -> None:
    for item in overlay:
        x, y, name, *rest = item
        a = int(rest[0]) if rest else 255
        canvas.p(ox + x, oy + y, C(name, a))
