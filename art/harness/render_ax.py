#!/usr/bin/env python3
"""v3 AX-style side-view sprite harness.

3/4 side view, 4-5 tone volumetric ramps, dark outlines, 4 x 200ms idle.
Original designs; official AX sprites are style references only.
"""
from __future__ import annotations

import hashlib
import json
import math
import subprocess
from pathlib import Path
import unicodedata
import yaml

from PIL import Image, ImageDraw, ImageFont

HARNESS = Path(__file__).resolve().parent
ART = HARNESS.parent
OUT = ART / "pixel-ax"
REFS = ART / "refs" / "medabots-ax"
BOTS_DIR = HARNESS / "bots"
PALETTE_PATH = HARNESS / "palette-ax.json"

W, H = 96, 112
GROUND = 109
# Light from upper-left / slightly toward camera. ly is negative because y grows down.
LIGHT = (-0.40, -0.58, 0.71)
_ln = math.sqrt(sum(c * c for c in LIGHT))
LIGHT = (LIGHT[0] / _ln, LIGHT[1] / _ln, LIGHT[2] / _ln)

IDLE_FRAMES = 4
IDLE_MS = 200

AGENTS_ORDER = [
    ("bug-developer", "Bug-developer", "Fuso"),
    ("plantonista", "Plantonista", "Vigia"),
    ("sre-observability", "SRE Observability", "Grafos"),
    ("kagent-helpers", "kagent helpers", "Helm"),
    ("a2a-visitor", "A2A / ACP visitor", "Forasteiro"),
    ("sao-jeronimo", "São Jerônimo", "Jerônimo"),
]


def load_palette() -> dict[str, tuple[int, int, int]]:
    data = json.loads(PALETTE_PATH.read_text())
    return {k: tuple(v) for k, v in data["colors"].items()}


COLORS = load_palette()


def C(name: str, a: int = 255) -> tuple[int, int, int, int]:
    r, g, b = COLORS[name]
    return (r, g, b, a)


def ramp(*names: str) -> list[tuple[int, int, int, int]]:
    return [C(n) for n in names]


# material ramps, dark -> bright
R = {
    "yel": ramp("yel0", "yel1", "yel2", "yel3", "yel4"),
    "red": ramp("red0", "red1", "red2", "red3", "red4"),
    "navy": ramp("navy0", "navy1", "navy2", "navy3", "navy4"),
    "teal": ramp("teal0", "teal1", "teal2", "teal3", "teal4"),
    "blu": ramp("blu0", "blu1", "blu2", "blu3", "blu4"),
    "pur": ramp("pur0", "pur1", "pur2", "pur3", "pur4"),
    "min": ramp("min0", "min1", "min2", "min3"),
    "gld": ramp("gld0", "gld1", "gld2", "gld3", "gld4"),
    "ivo": ramp("ivo0", "ivo1", "ivo2", "ivo3"),
    "lio": ramp("lio0", "lio1", "lio2", "lio3"),
    "stl": ramp("stl0", "stl1", "stl2", "stl3", "stl4"),
    "tin": ramp("tin0", "tin1", "tin2", "tin3", "tin4"),
    "face": ramp("face0", "face1", "face2"),
    "vis": ramp("vis0", "vis1", "vis2", "vis3"),
    "md": ramp("md0", "md1", "md2", "md3"),
    "amb": ramp("amb0", "amb1", "amb2", "amb3"),
    "cof": ramp("cof0", "cof1", "cof2"),
    "mug": ramp("mug0", "mug1", "mug2"),
    "pap": ramp("pap0", "pap1"),
    "glw": ramp("glw0", "glw1"),
    "cl": ramp("cl0", "cl1", "cl2", "cl3", "cl4"),
    "cr": ramp("cr0", "cr1", "cr2", "cr3"),
    "k8": ramp("k80", "k81", "k82", "k83", "k84"),
    "oa": ramp("oa0", "oa1", "oa2", "oa3", "oa4"),
    "gf": ramp("gf0", "gf1", "gf2", "gf3", "gf4"),
    "pr": ramp("pr0", "pr1", "pr2", "pr3", "pr4"),
    "hm": ramp("hm0", "hm1", "hm2", "hm3", "hm4"),
    "cw": ramp("cw0", "cw1", "cw2", "cw3", "cw4"),
}


def shade(ndotl: float, tones: list) -> tuple:
    n = len(tones)
    if n == 2:
        return tones[1] if ndotl >= 0.15 else tones[0]
    if n == 3:
        if ndotl >= 0.55:
            return tones[2]
        if ndotl >= 0.0:
            return tones[1]
        return tones[0]
    if n == 4:
        if ndotl >= 0.72:
            return tones[3]
        if ndotl >= 0.28:
            return tones[2]
        if ndotl >= -0.15:
            return tones[1]
        return tones[0]
    # 5
    if ndotl >= 0.80:
        return tones[4]
    if ndotl >= 0.38:
        return tones[3]
    if ndotl >= 0.02:
        return tones[2]
    if ndotl >= -0.32:
        return tones[1]
    return tones[0]


class Layer:
    def __init__(self, w: int = W, h: int = H):
        self.w, self.h = w, h
        self.im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        self.px = self.im.load()

    def p(self, x: int, y: int, c) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            if isinstance(c, str):
                c = C(c)
            self.px[x, y] = c

    def get(self, x, y):
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.px[x, y]
        return (0, 0, 0, 0)

    def ellipsoid(self, cx, cy, rx, ry, tones, light=LIGHT) -> None:
        rx, ry = max(float(rx), 0.6), max(float(ry), 0.6)
        x0, x1 = int(math.floor(cx - rx)), int(math.ceil(cx + rx))
        y0, y1 = int(math.floor(cy - ry)), int(math.ceil(cy + ry))
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                nx = (x - cx) / rx
                ny = (y - cy) / ry
                r2 = nx * nx + ny * ny
                if r2 <= 1.0:
                    nz = math.sqrt(max(0.0, 1.0 - r2))
                    nd = nx * light[0] + ny * light[1] + nz * light[2]
                    self.p(x, y, shade(nd, tones))

    def sphere(self, cx, cy, r, tones, light=LIGHT) -> None:
        self.ellipsoid(cx, cy, r, r, tones, light)

    def capsule(self, x0, y0, x1, y1, rad, tones, light=LIGHT) -> None:
        rad = max(float(rad), 0.6)
        dx, dy = x1 - x0, y1 - y0
        length = math.hypot(dx, dy)
        if length < 0.01:
            self.sphere(x0, y0, rad, tones, light)
            return
        ux, uy = dx / length, dy / length
        pad = int(math.ceil(rad)) + 1
        xmin = int(math.floor(min(x0, x1) - pad))
        xmax = int(math.ceil(max(x0, x1) + pad))
        ymin = int(math.floor(min(y0, y1) - pad))
        ymax = int(math.ceil(max(y0, y1) + pad))
        for y in range(ymin, ymax + 1):
            for x in range(xmin, xmax + 1):
                vx, vy = x - x0, y - y0
                t = vx * ux + vy * uy
                if t < 0:
                    px, py, kind = x0, y0, "cap"
                elif t > length:
                    px, py, kind = x1, y1, "cap"
                else:
                    px, py, kind = x0 + ux * t, y0 + uy * t, "cyl"
                ddx, ddy = x - px, y - py
                d = math.hypot(ddx, ddy)
                if d <= rad:
                    if kind == "cap":
                        nx, ny = (x - px) / rad, (y - py) / rad
                        r2 = nx * nx + ny * ny
                        nz = math.sqrt(max(0.0, 1.0 - r2))
                    else:
                        nx, ny = ddx / rad, ddy / rad
                        nz = math.sqrt(max(0.0, 1.0 - (d / rad) ** 2))
                    nd = nx * light[0] + ny * light[1] + nz * light[2]
                    self.p(x, y, shade(nd, tones))

    def torus(self, cx, cy, Rmaj, rmin, tones, light=LIGHT, start=0.0, end=2 * math.pi) -> None:
        # ring in the image plane (portal / wheel rim)
        pad = int(math.ceil(Rmaj + rmin)) + 1
        for y in range(int(cy) - pad, int(cy) + pad + 1):
            for x in range(int(cx) - pad, int(cx) + pad + 1):
                dx, dy = x - cx, y - cy
                ang = math.atan2(dy, dx)
                # wrap into [start, end] if a partial arc is requested
                if end - start < 2 * math.pi - 1e-6:
                    a = ang if ang >= 0 else ang + 2 * math.pi
                    s = start % (2 * math.pi)
                    e = end % (2 * math.pi)
                    if s < e:
                        ok = s <= a <= e
                    else:
                        ok = a >= s or a <= e
                    if not ok:
                        continue
                dist = math.hypot(dx, dy)
                if dist < 0.2:
                    continue
                # nearest point on major circle
                mx, my = cx + (dx / dist) * Rmaj, cy + (dy / dist) * Rmaj
                ddx, ddy = x - mx, y - my
                d = math.hypot(ddx, ddy)
                if d <= rmin:
                    nx, ny = ddx / rmin, ddy / rmin
                    r2 = nx * nx + ny * ny
                    nz = math.sqrt(max(0.0, 1.0 - r2))
                    nd = nx * light[0] + ny * light[1] + nz * light[2]
                    self.p(x, y, shade(nd, tones))

    def flat(self, cx, cy, rx, ry, color) -> None:
        rx, ry = max(float(rx), 0.5), max(float(ry), 0.5)
        for y in range(int(cy - ry), int(cy + ry) + 1):
            for x in range(int(cx - rx), int(cx + rx) + 1):
                if ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1.0:
                    self.p(x, y, color)

    def rect(self, x0, y0, x1, y1, color) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(int(y0), int(y1) + 1):
            for x in range(int(x0), int(x1) + 1):
                self.p(x, y, color)


    def ring_ellipse(self, cx, cy, rx, ry, thick, tones, light=LIGHT) -> None:
        """Elliptical rim (wheel, halo) with 3D-ish shading."""
        rx, ry = max(float(rx), 1.0), max(float(ry), 1.0)
        thick = max(float(thick), 0.8)
        pad = int(math.ceil(max(rx, ry) + 1)) + 1
        for y in range(int(cy) - pad, int(cy) + pad + 1):
            for x in range(int(cx) - pad, int(cx) + pad + 1):
                enx, eny = (x - cx) / rx, (y - cy) / ry
                e2 = enx * enx + eny * eny
                irx, iry = max(rx - thick, 0.4), max(ry - thick, 0.4)
                inx, iny = (x - cx) / irx, (y - cy) / iry
                i2 = inx * inx + iny * iny
                if e2 <= 1.0 and i2 >= 1.0:
                    nd = (-enx) * light[0] + (-eny) * light[1] + 0.35
                    self.p(x, y, shade(nd, tones))

    def rrect(self, x0, y0, x1, y1, rad, tones, light=LIGHT, axis="x") -> None:
        """Rounded rectangle with cylindrical-ish shading along axis."""
        if x0 > x1:
            x0, x1 = x1, x0
        if y0 > y1:
            y0, y1 = y1, y0
        rad = max(int(rad), 0)
        for y in range(int(y0), int(y1) + 1):
            for x in range(int(x0), int(x1) + 1):
                # corner clip
                cx = min(max(x, x0 + rad), x1 - rad)
                cy = min(max(y, y0 + rad), y1 - rad)
                if (x - cx) ** 2 + (y - cy) ** 2 > rad * rad and rad > 0:
                    # outside rounded corner — skip if in a corner zone
                    if (x < x0 + rad or x > x1 - rad) and (y < y0 + rad or y > y1 - rad):
                        continue
                if axis == "x":
                    # light on left
                    t = 0 if x1 == x0 else (x - x0) / (x1 - x0)
                    # also lift top
                    t -= 0.25 * (0 if y1 == y0 else (y - y0) / (y1 - y0))
                    nd = 0.55 - t * 1.15
                else:
                    t = 0 if y1 == y0 else (y - y0) / (y1 - y0)
                    t -= 0.25 * (0 if x1 == x0 else 1 - (x - x0) / (x1 - x0))
                    nd = 0.55 - t * 1.15
                self.p(x, y, shade(nd, tones))

    def stamp(self, ox, oy, pattern, mapping) -> None:
        """pattern: rows of characters; mapping char -> color name or RGBA."""
        for j, row in enumerate(pattern):
            for i, ch in enumerate(row):
                if ch in (" ", "."):
                    continue
                col = mapping[ch]
                self.p(ox + i, oy + j, col)

    def outline(self, ink="ink", conn=8) -> "Layer":
        inkc = C(ink) if isinstance(ink, str) else ink
        dirs = [(-1, -1), (0, -1), (1, -1), (-1, 0), (1, 0), (-1, 1), (0, 1), (1, 1)]
        if conn == 4:
            dirs = [(0, -1), (-1, 0), (1, 0), (0, 1)]
        src = self.im.copy()
        sp = src.load()
        out = Layer(self.w, self.h)
        out.im = src.copy()
        out.px = out.im.load()
        for y in range(self.h):
            for x in range(self.w):
                if sp[x, y][3] == 0:
                    hit = False
                    for dx, dy in dirs:
                        nx, ny = x + dx, y + dy
                        if 0 <= nx < self.w and 0 <= ny < self.h and sp[nx, ny][3] > 0:
                            hit = True
                            break
                    if hit:
                        out.px[x, y] = inkc
        return out

    def shift(self, dx, dy) -> "Layer":
        out = Layer(self.w, self.h)
        if dx == 0 and dy == 0:
            out.im = self.im.copy()
            out.px = out.im.load()
            return out
        out.im.paste(self.im, (int(dx), int(dy)))
        out.px = out.im.load()
        return out

    def merge(self, other: "Layer") -> None:
        self.im.alpha_composite(other.im)
        self.px = self.im.load()


def compose(layers: list[Layer]) -> Layer:
    out = Layer()
    for L in layers:
        if L is not None:
            out.merge(L)
    return out


def outlined(draw_fn, ink="ink") -> Layer:
    L = Layer()
    draw_fn(L)
    return L.outline(ink)


# ---- small icons (medal + tools), 1 = ink will be applied by outline ----

def medal(layer: Layer, cx, cy, icon: str, tones=None) -> None:
    """Gold (or brand) disc with a few-pixel icon."""
    layer.ellipsoid(cx, cy, 5.6, 5.6, tones or R["md"])
    _stamp_icon(layer, cx, cy, icon, "md0")


def badge(layer: Layer, cx, cy, kind: str) -> None:
    """Tiny shoulder/chest brand emblem. A few pixels, AX-shaded plate."""
    # plate behind the mark
    plates = {
        "claude": ("cr", "cl0"),
        "k8s": ("k8", "oa4"),
        "openai": ("oa", "oa0"),
        "grafana": ("gf", "oa0"),
        "prometheus": ("pr", "oa4"),
        "helm": ("hm", "gld3"),
        "cursor": ("cw", "oa4"),
        "mcp": ("gld", "gld0"),
    }
    ramp_name, ink = plates[kind]
    layer.ellipsoid(cx, cy, 5.2, 4.6, R[ramp_name])
    _stamp_icon(layer, cx, cy, kind, ink)


def _stamp_icon(layer: Layer, cx, cy, icon: str, color) -> None:
    # Simplified few-pixel marks (not official vector logos).
    icons = {
        # role tools (legacy medal marks)
        "wrench": [
            "  ## ",
            " #  #",
            " #  #",
            "  ## ",
            "  #  ",
            "  #  ",
            "  ## ",
        ],
        "bell": [
            "  #  ",
            " # # ",
            "#   #",
            "#   #",
            "#####",
            "  #  ",
        ],
        "graph": [
            "#   #",
            "## # ",
            " # # ",
            "  ## ",
            "   # ",
        ],
        "helm": [
            "  #  ",
            "# # #",
            " ### ",
            "# # #",
            "  #  ",
        ],
        "link": [
            " ##  ",
            "#  # ",
            " ##  ",
            "  ## ",
            " #  #",
            "  ## ",
        ],
        "book": [
            " ### ",
            " # # ",
            " # # ",
            " # # ",
            " ### ",
        ],
        # brand marks
        "claude": [          # Anthropic spark / asterisk, 7x7
            "  #  ",
            "# # #",
            "  #  ",
            "#   #",
            "  #  ",
            "# # #",
            "  #  ",
        ],
        "k8s": [             # hex + wheel, Kubernetes-ish
            "  #  ",
            " # # ",
            "# # #",
            " # # ",
            "  #  ",
        ],
        "openai": [          # 6-petal blossom, black/white
            " # # ",
            "#   #",
            "  #  ",
            "#   #",
            " # # ",
        ],
        "grafana": [         # G-like swirl
            " ### ",
            "#   #",
            "#  ##",
            "#    ",
            " ### ",
        ],
        "prometheus": [      # torch / flame
            "  #  ",
            " # # ",
            "# # #",
            " ### ",
            "  #  ",
        ],
        "cursor": [          # pointer chevron
            "#    ",
            "##   ",
            "# #  ",
            "#  # ",
            "## # ",
            "  #  ",
        ],
        "mcp": [             # three-port protocol plug
            "# # #",
            "# # #",
            " ### ",
            "  #  ",
        ],
    }
    pat = icons[icon]
    h = len(pat)
    w = max(len(row) for row in pat)
    ox, oy = int(round(cx - w / 2)), int(round(cy - h / 2))
    for j, row in enumerate(pat):
        for i, ch in enumerate(row):
            if ch == "#":
                layer.p(ox + i, oy + j, color)


def rgba_hash(im: Image.Image) -> str:
    return hashlib.sha256(im.tobytes()).hexdigest()


def to_indexed(im: Image.Image) -> Image.Image:
    pal = Image.new("P", (1, 1))
    data = [0, 0, 0]
    seen = {(0, 0, 0)}
    # ink first after reserved transparent index 0 (black)
    for name in ["ink", "inkw", "inkc"] + [n for n in COLORS if n not in ("ink", "inkw", "inkc", "inkn")]:
        rgb = COLORS[name]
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
    indexed[0].save(
        path,
        save_all=True,
        append_images=indexed[1:],
        duration=duration,
        loop=0,
        disposal=2,
        transparency=0,
        optimize=False,
    )


def nn(im, k):
    return im.resize((im.width * k, im.height * k), Image.Resampling.NEAREST)


def write_frames(frames, folder: Path, prefix: str):
    folder.mkdir(parents=True, exist_ok=True)
    for i, fr in enumerate(frames):
        fr.save(folder / f"{prefix}_{i:02d}.png", "PNG")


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


def tight_bbox(im: Image.Image, pad: int = 1):
    a = im.split()[-1]
    box = a.getbbox()
    if not box:
        return im
    x0, y0, x1, y1 = box
    x0, y0 = max(0, x0 - pad), max(0, y0 - pad)
    x1, y1 = min(im.width, x1 + pad), min(im.height, y1 + pad)
    return im.crop((x0, y0, x1, y1))



# =============================================================================
# Character drawers. Each returns a dict of named layers (pre-outlined).
# Pose keys: bob, arm_f, arm_r, head, extra, companion (pixel offsets, y up = negative)
# =============================================================================

def _ink_for(name: str) -> str:
    return {"plantonista": "inkc", "sao-jeronimo": "inkw", "a2a-visitor": "inkc"}.get(name, "ink")



# =============================================================================
# Pure spec renderer: YAML bot -> layers. No randomness.
# =============================================================================

def _norm(s: str) -> str:
    s = unicodedata.normalize("NFKD", str(s))
    s = "".join(ch for ch in s if not unicodedata.combining(ch))
    return s.strip().lower()


def load_bot(name: str) -> dict:
    """Resolve a callsign, id, or filename stem to a bot spec."""
    want = _norm(name)
    for path in sorted(BOTS_DIR.glob("*.yaml")):
        if path.name == "index.yaml":
            continue
        spec = yaml.safe_load(path.read_text())
        spec["_stem"] = path.stem
        spec["_path"] = str(path)
        keys = {_norm(path.stem), _norm(spec.get("callsign", "")), _norm(spec.get("id", ""))}
        if want in keys:
            return spec
    known = []
    for path in sorted(BOTS_DIR.glob("*.yaml")):
        if path.name == "index.yaml":
            continue
        d = yaml.safe_load(path.read_text())
        known.append(f"{path.stem} ({d.get('callsign')}, {d.get('id')})")
    raise SystemExit(f"unknown bot {name!r}. Try: " + ", ".join(known))


def load_all_bots() -> list[dict]:
    order = yaml.safe_load((BOTS_DIR / "index.yaml").read_text())["order"]
    return [load_bot(stem) for stem in order]


def agents_order() -> list[tuple[str, str, str]]:
    """(id, role, callsign) in grid order."""
    return [(b["id"], b["role"], b["callsign"]) for b in load_all_bots()]


def pose_from_spec(spec: dict, t: int) -> dict:
    channels = (spec.get("idle") or {}).get("channels") or {}
    pose = {}
    for k, v in channels.items():
        if isinstance(v, list):
            pose[k] = v[t % len(v)]
        else:
            pose[k] = v
    return pose


def _token(name, pose: dict, motion: dict) -> int:
    if isinstance(name, (int, float)):
        return int(name)
    name = str(name)
    sign = 1
    if name.startswith("-"):
        sign = -1
        name = name[1:]
    if name == "lift":
        return sign * int((motion or {}).get("lift") or 0)
    return sign * int(pose.get(name, 0))


def _sum(val, pose, motion) -> int:
    if val is None:
        return 0
    if isinstance(val, (int, float)):
        return int(val)
    if isinstance(val, str):
        return _token(val, pose, motion)
    return sum(_token(t, pose, motion) for t in val)


def _axis(shape: dict, pose: dict, motion: dict, key: str) -> int:
    if key not in shape or shape[key] is None:
        return 0
    raw = _sum(shape[key], pose, motion)
    if key == "pose_x" and shape.get("pose_x_mod"):
        raw = raw % int(shape["pose_x_mod"])
    scale_key = "pose_y_scale" if key.endswith("y") or key.endswith("_y") else "pose_x_scale"
    # prefer a dedicated scale on this key, else the generic one
    scale = shape.get(key + "_scale", shape.get(scale_key, 1))
    if scale != 1:
        return int(raw * float(scale))
    return int(raw)


def _pt(xy, shape, pose, motion, prefix: str | None = None) -> tuple[int, int]:
    x, y = int(xy[0]), int(xy[1])
    x += _axis(shape, pose, motion, "pose_x")
    y += _axis(shape, pose, motion, "pose_y")
    if prefix:
        x += _axis(shape, pose, motion, f"{prefix}_pose_x")
        y += _axis(shape, pose, motion, f"{prefix}_pose_y")
    return x, y


def _color_name(name: str, spec: dict):
    """Follow palette aliases. May return a str or a list of color names."""
    aliases = spec.get("palette") or {}
    seen = set()
    while isinstance(name, str) and name in aliases and name not in seen:
        seen.add(name)
        name = aliases[name]
    return name


def resolve_ramp(name, spec: dict) -> list:
    if name is None:
        raise ValueError("missing ramp/color")
    name = _color_name(name, spec) if isinstance(name, str) else name
    if isinstance(name, list):
        tones = []
        for n in name:
            n = _color_name(n, spec) if isinstance(n, str) else n
            if isinstance(n, list):
                tones.extend(resolve_ramp(n, spec))
            elif isinstance(n, str) and n in R:
                tones.extend(R[n])
            elif isinstance(n, str):
                tones.append(C(n))
            else:
                tones.append(tuple(n) if len(n) == 4 else (n[0], n[1], n[2], 255))
        return tones
    if isinstance(name, str) and name in R:
        return R[name]
    if isinstance(name, str) and name in COLORS:
        return [C(name)]
    raise ValueError(f"unknown ramp/color {name!r} in {spec.get('callsign')}")


def resolve_color(name, spec: dict):
    name = _color_name(name, spec)
    if name in COLORS:
        return C(name)
    if name in R:
        return R[name][len(R[name]) // 2]
    raise ValueError(f"unknown color {name!r}")


def pick_ramp(shape: dict, pose: dict, spec: dict) -> list:
    key = "ramp" if "ramp" in shape else "color"
    tones = resolve_ramp(shape[key], spec) if key in shape else None
    alt = shape.get("ramp_alt", shape.get("color_alt"))
    when = shape.get("alt")
    if alt is not None and when:
        odd = int(pose.get("extra", 0)) % 2 == 1
        use_alt = (when == "extra_odd" and odd) or (when == "extra_even" and not odd)
        if use_alt:
            tones = resolve_ramp(alt, spec)
    if tones is None:
        raise ValueError(f"shape has no ramp/color: {shape}")
    return tones


def draw_shape(L: Layer, shape: dict, pose: dict, motion: dict, spec: dict) -> None:
    typ = shape["type"]
    if typ == "ellipsoid":
        cx, cy = _pt(shape["c"], shape, pose, motion)
        L.ellipsoid(cx, cy, shape["rx"], shape["ry"], pick_ramp(shape, pose, spec))
    elif typ == "sphere":
        cx, cy = _pt(shape["c"], shape, pose, motion)
        L.sphere(cx, cy, shape["r"], pick_ramp(shape, pose, spec))
    elif typ == "capsule":
        a = _pt(shape["a"], shape, pose, motion, "a")
        b = _pt(shape["b"], shape, pose, motion, "b")
        L.capsule(a[0], a[1], b[0], b[1], shape["r"], pick_ramp(shape, pose, spec))
    elif typ == "rrect":
        x0, y0, x1, y1 = shape["box"]
        dx, dy = _axis(shape, pose, motion, "pose_x"), _axis(shape, pose, motion, "pose_y")
        L.rrect(x0 + dx, y0 + dy, x1 + dx, y1 + dy, shape.get("rad", 0), pick_ramp(shape, pose, spec), axis=shape.get("axis", "x"))
    elif typ == "rect":
        x0, y0, x1, y1 = shape["box"]
        dx, dy = _axis(shape, pose, motion, "pose_x"), _axis(shape, pose, motion, "pose_y")
        L.rect(x0 + dx, y0 + dy, x1 + dx, y1 + dy, resolve_color(shape["color"], spec))
    elif typ == "ring":
        cx, cy = _pt(shape["c"], shape, pose, motion)
        L.ring_ellipse(cx, cy, shape["rx"], shape["ry"], shape["thick"], pick_ramp(shape, pose, spec))
    elif typ == "torus":
        cx, cy = _pt(shape["c"], shape, pose, motion)
        L.torus(cx, cy, shape["R"], shape["r"], pick_ramp(shape, pose, spec))
    elif typ == "flat":
        cx, cy = _pt(shape["c"], shape, pose, motion)
        L.flat(cx, cy, shape["rx"], shape["ry"], resolve_color(shape.get("color") or shape.get("ramp"), spec))
    elif typ == "pixel":
        # support color / color_alt
        col = shape.get("color")
        alt = shape.get("color_alt")
        when = shape.get("alt")
        if alt and when:
            odd = int(pose.get("extra", 0)) % 2 == 1
            use_alt = (when == "extra_odd" and odd) or (when == "extra_even" and not odd)
            if use_alt:
                col = alt
        x, y = _pt(shape["at"], shape, pose, motion)
        L.p(x, y, resolve_color(col, spec))
    elif typ == "stamp":
        ox, oy = _pt(shape["at"], shape, pose, motion)
        mapping = {k: resolve_color(v, spec) if isinstance(v, str) else v for k, v in (shape.get("map") or {}).items()}
        L.stamp(ox, oy, shape["pattern"], mapping)
    elif typ == "pixels":
        for item in shape["pts"]:
            if len(item) == 3:
                x, y, col = item
            else:
                x, y = item
                col = shape["color"]
            sx, sy = _pt([x, y], shape, pose, motion)
            L.p(sx, sy, resolve_color(col, spec))
    elif typ == "badge":
        cx, cy = _pt(shape["c"], shape, pose, motion)
        badge(L, cx, cy, shape["kind"])
    elif typ == "medal":
        cx, cy = _pt(shape["c"], shape, pose, motion)
        tones = resolve_ramp(shape["ramp"], spec) if shape.get("ramp") else None
        medal(L, cx, cy, shape["icon"], tones=tones)
    elif typ == "spokes":
        cx, cy = _pt(shape["c"], shape, pose, motion)
        spin_ch = shape.get("spin", "extra")
        ang0 = int(pose.get(spin_ch, 0)) * float(shape.get("step", math.pi / 4))
        n = int(shape.get("n", 6))
        rx, ry = float(shape["rx"]), float(shape["ry"])
        rad = float(shape.get("r", 1.1))
        tones = pick_ramp(shape, pose, spec)
        for i in range(n):
            a = ang0 + i * (2 * math.pi / n)
            x1, y1 = cx + math.cos(a) * rx, cy + math.sin(a) * ry
            L.capsule(cx, cy, x1, y1, rad, tones)
    else:
        raise ValueError(f"unknown shape type {typ!r}")


def render_part(part: dict, pose: dict, motion: dict, spec: dict) -> Layer:
    L = Layer()
    for shape in part.get("shapes") or []:
        draw_shape(L, shape, pose, motion, spec)
    ink = part.get("outline", spec.get("ink", "ink"))
    if ink not in (False, None, "false"):
        L = L.outline(ink)
    dx = _sum(part.get("pose_x"), pose, motion)
    dy = _sum(part.get("pose_y"), pose, motion)
    if dx or dy:
        L = L.shift(dx, dy)
    return L


def render_spec(spec: dict, t: int = 0) -> Layer:
    pose = pose_from_spec(spec, t)
    motion = spec.get("motion") or {}
    out = Layer()
    for part in spec["parts"]:
        out.merge(render_part(part, pose, motion, spec))
    return out


def render_agent(key: str, t: int = 0) -> Layer:
    """key may be id, callsign, or stem."""
    return render_spec(load_bot(key), t)


def unique_colors(im: Image.Image) -> int:
    px = im.convert("RGBA").getdata()
    return len({c[:3] for c in px if c[3] > 0})


def build_all(do_hash: bool = False, only: str | None = None) -> dict:
    OUT.mkdir(parents=True, exist_ok=True)
    for sub in ("sprites", "idle", "strips", "frames"):
        (OUT / sub).mkdir(exist_ok=True)

    hashes = {}
    statics = {}
    idle_map = {}
    counts = {}

    order = agents_order()
    specs = {b["id"]: b for b in load_all_bots()}
    only_id = None
    if only:
        only_id = load_bot(only)["id"]

    for key, title, callsign in order:
        spec = specs[key]
        nframes = int((spec.get("idle") or {}).get("frames") or IDLE_FRAMES)
        ms = int((spec.get("idle") or {}).get("ms") or IDLE_MS)
        must = only_id is None or key == only_id
        still = render_spec(spec, t=0).im
        statics[key] = still
        hashes[f"{key}/side"] = rgba_hash(still)
        counts[key] = unique_colors(still)
        if must:
            still.save(OUT / "sprites" / f"{key}.png")
            nn(still, 6).save(OUT / "sprites" / f"{key}@6x.png")
            idle = [render_spec(spec, t=t).im for t in range(nframes)]
            idle_map[key] = idle
            write_frames(idle, OUT / "frames" / key / "idle", "idle")
            save_gif(idle, OUT / "idle" / f"{key}.gif", ms)
            encode_webm(OUT / "frames" / key / "idle", "idle", OUT / "idle" / f"{key}.webm", 1000 / ms, scale=4)
            strip_frames(idle, scale=3).save(OUT / "strips" / f"{key}-idle-strip.png")
            print(f"  {callsign:12}  {still.size}  colors={counts[key]:2}  hash={hashes[f'{key}/side'][:12]}")
        else:
            # reuse frames already on disk for the grid; re-render in memory if missing
            idle_dir = OUT / "frames" / key / "idle"
            idle = []
            if idle_dir.exists():
                paths = sorted(idle_dir.glob("idle_*.png"))
                idle = [Image.open(p).convert("RGBA") for p in paths]
            if len(idle) < nframes:
                idle = [render_spec(spec, t=t).im for t in range(nframes)]
            idle_map[key] = idle
            print(f"  {callsign:12}  (cached for grid)")

    # contact sheet of 6x sprites
    cell = 96 * 6 + 24
    label_h = 48
    sheet = Image.new("RGB", (3 * cell + 20, 2 * (cell + label_h) + 20), (24, 22, 28))
    draw = ImageDraw.Draw(sheet)
    _, b, *rest = fonts()
    small = rest[-1] if rest else b
    for i, (key, title, callsign) in enumerate(agents_order()):
        r, c = divmod(i, 3)
        x, y = 10 + c * cell, 10 + r * (cell + label_h)
        sprite = nn(statics[key], 6)
        # bottom-align in cell
        px = x + (cell - sprite.width) // 2
        py = y + (cell - sprite.height) - 4
        sheet.paste(sprite.convert("RGB"), (px, py), sprite)
        draw.text((x + 12, y + cell - 4), f"{callsign}  ·  {title}", font=b, fill=(236, 232, 220))
    sheet.save(OUT / "contact-sheet.png")

    build_grid(statics, idle_map)
    build_compare(statics)
    (OUT / "RGBA-HASHES.txt").write_text(
        "\n".join(f"{k}  {v}" for k, v in hashes.items()) + "\n"
    )
    print("unique colors:", counts)
    if do_hash:
        # second pass must match
        again = {f"{k}/side": rgba_hash(render_agent(k, 0).im) for k, _, _ in agents_order()}
        if again != hashes:
            bad = {k for k in hashes if hashes[k] != again.get(k)}
            raise SystemExit(f"hash mismatch: {bad}")
        print("repro OK")
    return hashes


def build_grid(statics, idle_map) -> None:
    """Rows = agents; cols = AX-style side sprite (NN) | idle strip."""
    title_h, row_label = 72, 0
    # scale sprites so height ~ 112*4 = 448, keep room for strip
    scale = 4
    sw, sh = W * scale, H * scale
    strip_scale = 3
    # idle strip width
    gap = 8
    sample_strip = strip_frames(idle_map[agents_order()[0][0]], scale=strip_scale, gap=2, bg=(0, 0, 0, 0))
    strip_w, strip_h = sample_strip.size
    left_w = 220
    col1 = sw + 24
    col2 = strip_w + 24
    width = left_w + col1 + col2 + 40
    height = title_h + 6 * (max(sh, strip_h) + 28) + 40
    bg = (36, 32, 40)
    img = Image.new("RGB", (width, height), bg)
    d = ImageDraw.Draw(img)
    big, bid, mid, sm, tiny = fonts()
    d.text((24, 16), "Cluster Agêntico  ·  v3 AX-style side sprites", font=big, fill=(240, 232, 210))
    d.text((24, 48), "3/4 side  ·  4–5 tone ramps  ·  original designs  ·  4×200 ms idle", font=sm, fill=(180, 172, 160))
    # column headers
    y0 = title_h
    d.text((left_w + 8, y0 - 22), "Side sprite  (4× NN)", font=sm, fill=(200, 196, 180))
    d.text((left_w + col1 + 8, y0 - 22), "Idle  (4 frames × 200 ms)", font=sm, fill=(200, 196, 180))
    row_h = max(sh, strip_h) + 28
    for i, (key, title, callsign) in enumerate(agents_order()):
        y = y0 + i * row_h
        # divider
        d.line((16, y, width - 16, y), fill=(70, 64, 72), width=1)
        d.text((24, y + 20), callsign, font=bid, fill=(248, 236, 200))
        d.text((24, y + 48), title, font=sm, fill=(168, 160, 150))
        spr = nn(statics[key], scale)
        # bottom align
        img.paste(spr.convert("RGB"), (left_w + 8, y + row_h - spr.height - 10), spr)
        st = strip_frames(idle_map[key], scale=strip_scale, gap=2, bg=(28, 26, 32, 255))
        img.paste(st.convert("RGB"), (left_w + col1 + 8, y + row_h - st.height - 10), st.convert("RGBA"))
    img.save(ART / "grid-v3.png")
    # animated grid: same layout, swapping the sprite column? or just the strip is already the animation.
    # Build a GIF where each agent's sprite column plays the idle (all in sync).
    frames = []
    for t in range(IDLE_FRAMES):
        fr = img.copy()
        for i, (key, title, callsign) in enumerate(agents_order()):
            y = y0 + i * row_h
            spr = nn(idle_map[key][t], scale)
            # cover previous with bg rect then paste
            box = (left_w + 8, y + row_h - sh - 10, left_w + 8 + sw, y + row_h - 10)
            d2 = ImageDraw.Draw(fr)
            d2.rectangle(box, fill=bg)
            fr.paste(spr.convert("RGB"), (left_w + 8, y + row_h - spr.height - 10), spr)
        frames.append(fr)
    # save as GIF (no transparency needed, opaque bg)
    frames[0].save(
        ART / "grid-v3.gif",
        save_all=True,
        append_images=frames[1:],
        duration=IDLE_MS,
        loop=0,
        optimize=False,
        disposal=2,
    )
    # also webm
    tmp = OUT / "frames" / "_grid"
    tmp.mkdir(parents=True, exist_ok=True)
    for i, fr in enumerate(frames):
        fr.save(tmp / f"grid_{i:02d}.png")
    encode_webm(tmp, "grid", ART / "grid-v3.webm", 1000 / IDLE_MS, scale=1)
    print("grid-v3", img.size)


def build_compare(statics) -> None:
    """Side-by-side style comparison: official AX still (labeled STYLE REF) vs our sprite."""
    pairs = [
        ("AX-Metabee-Side.gif", "bug-developer", "Fuso", "Primity Baby / Tinpet-M  (not a beetle)"),
        ("AX-Knight_Armor-Side.gif", "plantonista", "Vigia", "Knight Armor / Keithturtle mass"),
        ("AX-Shoot_Spider-Side.gif", "sre-observability", "Grafos", "Shoot Spider / Saintnurse mass"),
        ("AX-Sailor-Multi-Side.gif", "kagent-helpers", "Helm", "Sailor-Multi scale"),
        ("AX-NinNinja-Side.gif", "a2a-visitor", "Forasteiro", "NinNinja / Le Villain stance"),
        ("AX-God_Emperor-Side.gif", "sao-jeronimo", "Jerônimo", "God Emperor / DonDoguu dignity"),
    ]
    scale = 6
    col_w, row_h = 96 * scale + 40, 112 * scale + 80
    header = 90
    img = Image.new("RGB", (2 * col_w + 80, header + 6 * row_h + 20), (20, 18, 22))
    d = ImageDraw.Draw(img)
    big, bid, mid, sm, tiny = fonts()
    d.text((24, 16), "v3 style check  ·  official AX stills are STYLE REFERENCES only", font=bid, fill=(240, 220, 180))
    d.text((24, 48), "Do not redistribute the left column. Our characters (right) are original.", font=sm, fill=(180, 170, 150))
    d.text((40, header - 22), "AX ref  (copyrighted)", font=sm, fill=(220, 120, 120))
    d.text((col_w + 60, header - 22), "Our agent  (original)", font=sm, fill=(140, 210, 160))
    for i, (ref_name, key, callsign, note) in enumerate(pairs):
        y = header + i * row_h
        d.line((16, y, img.width - 16, y), fill=(60, 54, 64), width=1)
        ref = Image.open(REFS / ref_name).convert("RGBA")
        ref6 = nn(ref, scale)
        our = nn(statics[key], scale)
        # bottom-align both
        rx = 40 + (col_w - ref6.width) // 2
        ry = y + row_h - ref6.height - 36
        ox = col_w + 50 + (col_w - our.width) // 2
        oy = y + row_h - our.height - 36
        img.paste(ref6.convert("RGB"), (rx, ry), ref6)
        img.paste(our.convert("RGB"), (ox, oy), our)
        d.text((40, y + 8), ref_name.replace(".gif", ""), font=tiny, fill=(200, 160, 160))
        d.text((col_w + 50, y + 8), f"{callsign}  —  {note}", font=sm, fill=(200, 200, 180))
    img.save(OUT / "compare-v3-ax-refs.png")
    print("compare", img.size)


def main():
    import argparse
    ap = argparse.ArgumentParser(
        description="v3 AX-style side renderer. Pure: bot YAML -> PNG/GIF, no randomness."
    )
    ap.add_argument("target", nargs="?", help="callsign or id (Fuso, fuso, bug-developer). Omit with --all.")
    ap.add_argument("--all", action="store_true", help="render every bot and rebuild the grid")
    ap.add_argument("--hash", action="store_true", help="render (all) and verify RGBA hashes are stable")
    args = ap.parse_args()
    print("v3 AX-style side renderer")
    if args.target and args.all:
        raise SystemExit("pass a callsign or --all, not both")
    if args.target:
        build_all(do_hash=args.hash, only=args.target)
    else:
        build_all(do_hash=args.hash, only=None)


if __name__ == "__main__":
    main()
