#!/usr/bin/env python3
"""Pixel-art sprites and idle/transform animations for Cluster Agêntico com kagent.

96x96 sprites, shared limited palette, transparent background.
Idle loops (breath, blink, gear motion) as GIF + WebM.
One hero transform for São Jerônimo.
"""
from __future__ import annotations

import math
import os
import subprocess
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path("/workspace/sre-day-2026/art")
PIX = ROOT / "pixel"
G1 = ROOT / "g1"
SIZE = 96
IDLE_FRAMES = 8
TRANSFORM_FRAMES = 16
IDLE_MS = 120
XFORM_MS = 90
SCALE_STATIC = 6
SCALE_SHEET = 4

# Shared limited palette (RGB). Index 0 reserved for transparency in GIFs.
PALETTE = {
    "ink": (22, 18, 24),
    "ink2": (52, 46, 54),
    "steel": (92, 100, 112),
    "steel2": (132, 142, 154),
    "steelh": (196, 204, 212),
    "face": (245, 230, 200),
    "face2": (216, 196, 160),
    "visor": (48, 200, 255),
    "visor2": (24, 118, 196),
    "visorh": (186, 240, 255),
    "yel": (240, 188, 36),
    "yel2": (196, 136, 16),
    "yelh": (255, 230, 120),
    "red": (196, 44, 50),
    "red2": (132, 26, 36),
    "navy": (36, 56, 104),
    "navy2": (22, 34, 72),
    "amber": (255, 168, 28),
    "amberh": (255, 228, 90),
    "coffee": (92, 54, 28),
    "mug": (245, 236, 220),
    "teal": (42, 170, 172),
    "teal2": (24, 108, 118),
    "tealh": (128, 224, 214),
    "graphg": (80, 220, 80),
    "grapho": (240, 140, 40),
    "screen": (12, 22, 28),
    "white": (240, 244, 248),
    "white2": (200, 208, 216),
    "blue": (52, 112, 214),
    "blue2": (28, 68, 158),
    "blueh": (148, 190, 255),
    "purp": (90, 70, 176),
    "purp2": (54, 40, 120),
    "purph": (158, 136, 224),
    "mint": (80, 230, 200),
    "mint2": (36, 176, 156),
    "gold": (200, 160, 78),
    "gold2": (140, 104, 48),
    "goldh": (232, 208, 140),
    "ivory": (236, 222, 188),
    "ivory2": (198, 178, 140),
    "lion": (188, 140, 68),
    "lion2": (140, 94, 40),
    "glow": (130, 216, 234),
    "paper": (250, 244, 226),
    "shadow": (160, 150, 140),
}

AGENTS = [
    ("bug-developer", "Bug-developer", "Fuso"),
    ("plantonista", "Plantonista", "Vigia"),
    ("sre-observability", "SRE Observability", "Grafos"),
    ("kagent-helpers", "kagent helpers", "Helm"),
    ("a2a-visitor", "A2A / ACP visitor", "Forasteiro"),
    ("sao-jeronimo", "São Jerônimo", "Jerônimo"),
]


def C(name: str, a: int = 255) -> tuple:
    r, g, b = PALETTE[name]
    return (r, g, b, a)


class Canvas:
    def __init__(self, w: int = SIZE, h: int = SIZE):
        self.w, self.h = w, h
        self.im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        self.px = self.im.load()

    def p(self, x: int, y: int, c) -> None:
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
                if (x - cx) * (x - cx) + (y - cy) * (y - cy) <= r2:
                    self.p(x, y, fill)
        if ink:
            # outline
            for y in range(cy - r - 1, cy + r + 2):
                for x in range(cx - r - 1, cx + r + 2):
                    d2 = (x - cx) * (x - cx) + (y - cy) * (y - cy)
                    if r2 < d2 <= (r + 1) * (r + 1):
                        self.p(x, y, ink)

    def ellipse(self, cx, cy, rx, ry, fill, ink=None) -> None:
        for y in range(cy - ry, cy + ry + 1):
            for x in range(cx - rx, cx + rx + 1):
                if ((x - cx) / max(rx, 0.5)) ** 2 + ((y - cy) / max(ry, 0.5)) ** 2 <= 1:
                    self.p(x, y, fill)
        if ink:
            for y in range(cy - ry - 1, cy + ry + 2):
                for x in range(cx - rx - 1, cx + rx + 2):
                    d = ((x - cx) / max(rx, 0.5)) ** 2 + ((y - cy) / max(ry, 0.5)) ** 2
                    d2 = ((x - cx) / max(rx + 1, 0.5)) ** 2 + ((y - cy) / max(ry + 1, 0.5)) ** 2
                    if d > 1 and d2 <= 1:
                        self.p(x, y, ink)

    def blit(self, other: "Canvas", ox: int, oy: int) -> None:
        op = other.px
        for y in range(other.h):
            for x in range(other.w):
                r, g, b, a = op[x, y]
                if a:
                    self.p(ox + x, oy + y, (r, g, b, a))

    def shadow(self, cx, cy, rx, ry, a=90) -> None:
        col = (80, 72, 64, a)
        self.ellipse(cx, cy, rx, ry, col)


# ---------- shared parts ----------

def visor(c: Canvas, x0, y0, x1, y1, blink: bool) -> None:
    if blink:
        c.rect(x0, y0 + 1, x1, y1, "ink")
        c.hline(x0 + 1, x1 - 1, (y0 + y1) // 2, "visor2")
    else:
        c.rect(x0, y0, x1, y1, "visor2")
        c.rect(x0 + 1, y0 + 1, x1 - 1, y1 - 1, "visor")
        c.hline(x0 + 1, x0 + 2, y0 + 1, "visorh")
        c.p(x0 + 1, y0 + 2, "visorh")
        c.hline(x0, x1, y0, "ink")
        c.hline(x0, x1, y1, "ink")
        c.vline(x0, y0, y1, "ink")
        c.vline(x1, y0, y1, "ink")


def joint(c: Canvas, x, y) -> None:
    c.p(x, y, "steelh")
    c.p(x - 1, y, "steel")
    c.p(x + 1, y, "steel")
    c.p(x, y - 1, "steel")
    c.p(x, y + 1, "steel")
    c.p(x - 1, y - 1, "ink")
    c.p(x + 1, y - 1, "ink")
    c.p(x - 1, y + 1, "ink")
    c.p(x + 1, y + 1, "ink")


def hex_glyph(c: Canvas, cx, cy, col="steelh") -> None:
    # tiny 5x5 six-dot hex, original mark
    c.p(cx, cy, col)
    for dx, dy in ((0, -2), (2, -1), (2, 1), (0, 2), (-2, 1), (-2, -1)):
        c.p(cx + dx, cy + dy, col)


# ---------- characters ----------

def draw_bugdev(t: int) -> Canvas:
    c = Canvas()
    bob = (0, 0, 1, 1, 0, 0, -1, 0)[t % 8]
    blink = t % 8 == 5
    wrench_dx = (0, 0, 1, 1, 0, 0, -1, 0)[t % 8]
    mag_dy = (0, -1, -1, 0, 0, 1, 1, 0)[t % 8]
    y = 6 + bob

    c.shadow(48, 90, 18, 4, 80)

    # feet
    c.box(30, 80 + bob // 2, 43, 88, "yel2", "ink")
    c.rect(31, 85, 43, 88, "ink2")
    c.box(52, 80 + bob // 2, 65, 88, "yel2", "ink")
    c.rect(53, 85, 65, 88, "ink2")
    # lower legs
    c.box(32, 66 + bob, 42, 80, "yel", "ink")
    c.rect(33, 67 + bob, 35, 72 + bob, "yelh")
    c.box(53, 66 + bob, 63, 80, "yel", "ink")
    c.rect(54, 67 + bob, 56, 72 + bob, "yelh")
    # vents on shins
    c.hline(35, 39, 74 + bob, "ink2")
    c.hline(35, 39, 76 + bob, "ink2")
    c.hline(56, 60, 74 + bob, "ink2")
    c.hline(56, 60, 76 + bob, "ink2")
    # hips / pelvis
    c.box(36, 58 + y - 6, 59, 67 + y - 6, "steel", "ink")
    joint(c, 37, 65 + bob)
    joint(c, 58, 65 + bob)

    # torso
    ty = 30 + bob
    c.box(34, ty, 61, ty + 28, "yel", "ink")
    c.rect(36, ty + 2, 42, ty + 10, "yelh")
    # chest darker plate
    c.box(40, ty + 8, 55, ty + 22, "yel2", "ink")
    c.rect(42, ty + 10, 44, ty + 14, "steel")
    hex_glyph(c, 48, ty + 15, "ink2")
    # abdomen
    c.box(40, ty + 22, 55, ty + 29, "steel", "ink")

    # tool pouch on left hip (viewer's right)
    c.box(58, ty + 24, 68, ty + 34, "coffee", "ink")
    c.vline(62, ty + 25, ty + 32, "steel")
    c.vline(65, ty + 25, ty + 32, "amber")

    # shoulders
    c.box(26, ty - 2, 36, ty + 10, "yel", "ink")
    c.rect(27, ty - 1, 30, ty + 3, "yelh")
    c.box(59, ty - 2, 69, ty + 10, "yel", "ink")
    c.rect(60, ty - 1, 63, ty + 3, "yelh")

    # right arm (viewer's left) holding wrench
    ax = 22 + wrench_dx
    c.box(ax, ty + 10, ax + 8, ty + 22, "yel", "ink")
    c.box(ax + 1, ty + 22, ax + 7, ty + 30, "steel", "ink")
    c.box(ax, ty + 30, ax + 9, ty + 38, "ink2", "ink")
    # wrench — classic open-ended silhouette, vertical beside the fist
    wx, wy = ax - 1, ty + 20
    # handle
    c.rect(wx, wy - 10, wx + 3, wy + 6, "steelh")
    c.vline(wx - 1, wy - 10, wy + 6, "ink")
    c.vline(wx + 4, wy - 10, wy + 6, "ink")
    # top jaw (C / open end)
    c.hline(wx - 4, wx + 6, wy - 17, "ink")
    c.hline(wx - 4, wx + 6, wy - 11, "ink")
    c.vline(wx - 4, wy - 17, wy - 11, "ink")
    c.vline(wx + 6, wy - 17, wy - 11, "ink")
    c.rect(wx - 3, wy - 16, wx - 2, wy - 12, "steel2")
    c.rect(wx + 4, wy - 16, wx + 5, wy - 12, "steel2")
    c.rect(wx - 3, wy - 16, wx + 5, wy - 15, "steel2")
    # bottom closed box end
    c.box(wx - 3, wy + 6, wx + 5, wy + 12, "steel2", "ink")
    c.p(wx, wy + 8, "ink2")
    c.p(wx + 1, wy + 8, "ink2")

    # left arm holding magnifier
    bx = 68
    c.box(bx, ty + 10, bx + 8, ty + 22, "yel", "ink")
    c.box(bx + 1, ty + 22, bx + 7, ty + 28, "steel", "ink")
    c.box(bx, ty + 28, bx + 9, ty + 36, "ink2", "ink")
    # magnifier
    mx, my = bx + 10, ty + 18 + mag_dy
    c.disc(mx, my, 6, C("visorh", 180), "ink")
    c.disc(mx, my, 4, C("visor", 80), None)
    c.p(mx - 2, my - 2, "visorh")
    # handle
    c.vline(mx, my + 6, my + 12, "ink")
    c.vline(mx + 1, my + 6, my + 12, "steel")
    c.box(mx - 1, my + 12, mx + 2, my + 15, "ink2", "ink")

    # neck
    c.box(44, ty - 5, 51, ty, "steel", "ink")

    # head / helmet
    hy = ty - 22
    c.box(38, hy, 57, ty - 5, "yel", "ink")
    c.rect(40, hy + 1, 46, hy + 5, "yelh")
    # ear caps
    c.box(33, hy + 6, 38, hy + 14, "steel", "ink")
    c.box(57, hy + 6, 62, hy + 14, "steel", "ink")
    # crown vent
    c.box(44, hy - 3, 51, hy, "steel", "ink")
    c.hline(45, 50, hy - 2, "ink2")
    # faceplate
    c.box(41, hy + 7, 54, ty - 6, "face", "ink")
    c.rect(42, hy + 8, 45, hy + 11, "face")
    visor(c, 42, hy + 9, 53, hy + 14, blink)
    return c


def draw_plantonista(t: int) -> Canvas:
    c = Canvas()
    bob = (0, 0, 1, 1, 0, 0, -1, 0)[t % 8]
    blink = t % 8 == 6
    siren_on = t % 4 < 2
    steam = t % 8
    y = bob

    c.shadow(48, 91, 20, 4, 85)

    # feet
    c.box(27, 82 + y // 2, 43, 90, "navy2", "ink")
    c.rect(28, 86, 43, 90, "red2")
    c.box(52, 82 + y // 2, 68, 90, "navy2", "ink")
    c.rect(53, 86, 68, 90, "red2")
    # legs
    c.box(29, 62 + y, 42, 83, "red", "ink")
    c.rect(30, 63 + y, 34, 70 + y, "red")
    c.rect(31, 72 + y, 39, 80, "navy")
    c.box(53, 62 + y, 66, 83, "red", "ink")
    c.rect(54, 63 + y, 58, 70 + y, "red")
    c.rect(55, 72 + y, 63, 80, "navy")
    # knee vents
    c.hline(32, 39, 74 + y, "ink2")
    c.hline(55, 62, 74 + y, "ink2")

    # pelvis / belt
    ty = 28 + y
    c.box(34, ty + 30, 61, ty + 36, "navy", "ink")
    c.box(33, ty + 33, 62, ty + 38, "ink2", "ink")
    # tools on belt
    c.box(35, ty + 30, 39, ty + 40, "ink2", "ink")  # radio
    c.p(37, ty + 31, "graphg")
    c.box(41, ty + 31, 45, ty + 40, "amber", "ink")  # flashlight
    c.box(56, ty + 30, 61, ty + 39, "navy2", "ink")  # pager 2
    c.p(58, ty + 32, "visor")

    # torso
    c.box(32, ty, 63, ty + 31, "red", "ink")
    c.rect(34, ty + 2, 42, ty + 10, "red")
    # navy abdomen / center
    c.box(40, ty + 14, 55, ty + 30, "navy", "ink")
    c.hline(42, 53, ty + 8, "ink2")
    c.hline(42, 53, ty + 10, "ink2")
    # chest pager
    pager_lit = t % 8 in (2, 3)
    c.box(50, ty + 4, 60, ty + 13, "ink2", "ink")
    c.rect(52, ty + 6, 58, ty + 10, "screen")
    c.p(54, ty + 7, "graphg" if pager_lit else "teal2")
    c.p(55, ty + 8, "graphg" if pager_lit else "teal2")
    c.p(56, ty + 7, "graphg" if pager_lit else "teal2")
    # hex on right shoulder area
    hex_glyph(c, 38, ty + 8, "steelh")

    # shoulders
    c.box(22, ty - 2, 34, ty + 12, "red", "ink")
    c.rect(23, ty - 1, 27, ty + 3, "red")
    c.box(61, ty - 2, 74, ty + 12, "red", "ink")
    # SIREN on left shoulder (viewer's left = character right? put on viewer's left / char right shoulder visually at x22)
    sx, sy = 26, ty - 10
    c.box(sx, sy + 6, sx + 8, sy + 10, "ink2", "ink")
    if siren_on:
        c.ellipse(sx + 4, sy + 3, 5, 5, "amberh", "ink")
        c.rect(sx + 2, sy, sx + 6, sy + 7, "amber")
        # glow rays
        c.p(sx + 4, sy - 2, "amberh")
        c.p(sx - 1, sy + 2, "amber")
        c.p(sx + 9, sy + 2, "amber")
    else:
        c.ellipse(sx + 4, sy + 3, 5, 5, "amber", "ink")
        c.rect(sx + 2, sy, sx + 6, sy + 7, "gold2")

    # right arm with coffee
    c.box(22, ty + 12, 31, ty + 24, "navy", "ink")
    c.box(21, ty + 24, 32, ty + 33, "red", "ink")
    c.box(20, ty + 33, 31, ty + 41, "ink2", "ink")
    # mug
    mx, my = 14, ty + 28
    c.box(mx, my, mx + 8, my + 9, "mug", "ink")
    c.rect(mx + 1, my + 1, mx + 7, my + 3, "coffee")
    c.p(mx + 8, my + 3, "ink")
    c.p(mx + 9, my + 4, "ink")
    c.p(mx + 9, my + 5, "ink")
    c.p(mx + 8, my + 6, "ink")
    # steam
    for i, ox in enumerate((1, 4, 6)):
        sy2 = my - 2 - ((steam + i * 2) % 5)
        c.p(mx + ox, sy2, C("steelh", 200))
        c.p(mx + ox + 1, sy2 - 1, C("white", 160))

    # left arm hanging
    c.box(65, ty + 12, 74, ty + 26, "navy", "ink")
    c.box(66, ty + 26, 74, ty + 36, "red", "ink")
    c.box(65, ty + 36, 75, ty + 44, "ink2", "ink")

    # neck + head
    c.box(43, ty - 5, 52, ty, "navy", "ink")
    hy = ty - 22
    c.box(37, hy, 58, ty - 5, "navy", "ink")
    c.rect(39, hy + 1, 46, hy + 4, "red")
    # red / navy helmet split
    c.rect(38, hy + 1, 47, hy + 8, "red")
    c.rect(48, hy + 1, 57, hy + 8, "navy")
    c.box(32, hy + 6, 37, hy + 14, "steel", "ink")
    c.box(58, hy + 6, 63, hy + 14, "steel", "ink")
    # amber ear light
    c.p(61, hy + 9, "amberh" if siren_on else "amber")
    c.box(40, hy + 8, 55, ty - 6, "face", "ink")
    visor(c, 41, hy + 9, 54, hy + 15, blink)
    if not blink:
        # temple LED
        c.p(54, hy + 8, "amberh" if pager_lit else "red2")
    return c


def draw_observability(t: int) -> Canvas:
    c = Canvas()
    bob = (0, 0, 1, 1, 0, 0, -1, 0)[t % 8]
    blink = t % 8 == 4
    phase = t % 8
    y = bob

    c.shadow(48, 91, 18, 4, 80)

    # feet
    c.box(30, 82 + y // 2, 44, 89, "teal2", "ink")
    c.rect(31, 85, 44, 89, "ink2")
    c.box(51, 82 + y // 2, 65, 89, "teal2", "ink")
    c.rect(52, 85, 65, 89, "ink2")
    # legs slim
    c.box(33, 62 + y, 43, 83, "teal", "ink")
    c.rect(34, 70 + y, 42, 80, "steel")
    c.box(52, 62 + y, 62, 83, "teal", "ink")
    c.rect(53, 70 + y, 61, 80, "steel")
    c.hline(35, 41, 74 + y, "ink2")
    c.hline(54, 60, 74 + y, "ink2")

    ty = 28 + y
    c.box(38, ty + 28, 57, ty + 36, "steel", "ink")

    # torso
    c.box(33, ty, 62, ty + 28, "teal", "ink")
    c.rect(35, ty + 1, 42, ty + 6, "tealh")
    hex_glyph(c, 58, ty + 6, "steelh")

    # CRT chest
    c.box(38, ty + 7, 57, ty + 24, "ink2", "ink")
    c.rect(40, ty + 9, 55, ty + 22, "screen")
    # scrolling graphs
    def plot_line(ybase, color, seed):
        prev = None
        for i in range(15):
            x = 40 + i
            wave = int(2 * math.sin((i + phase + seed) * 0.7))
            yy = ybase + wave
            c.p(x, yy, color)
            if prev is not None:
                # connect
                step = 1 if yy > prev else -1
                if yy != prev:
                    for k in range(prev, yy, step):
                        c.p(x, k, color)
            prev = yy

    plot_line(ty + 13, "graphg", 0)
    plot_line(ty + 17, "grapho", 3)
    # tiny bars
    for i, h in enumerate((2, 3, 1, 4, 2, 3)):
        hh = (h + (phase + i) % 3) % 5 + 1
        c.vline(41 + i * 2, ty + 22 - hh, ty + 21, "graphg" if i % 2 == 0 else "grapho")

    # shoulders
    c.box(25, ty, 34, ty + 11, "teal", "ink")
    c.box(61, ty, 70, ty + 11, "teal", "ink")

    # right arm + stylus
    c.box(24, ty + 11, 33, ty + 24, "steel", "ink")
    c.box(23, ty + 24, 32, ty + 34, "teal", "ink")
    c.box(22, ty + 34, 31, ty + 40, "ink2", "ink")
    c.vline(22, ty + 38, ty + 48, "steel")
    c.p(22, ty + 49, "ink")

    # left arm raised / pointing
    lift = -2 if t % 8 in (2, 3, 4) else 0
    c.box(63, ty + 8 + lift, 72, ty + 18 + lift, "steel", "ink")
    c.box(64, ty + 4 + lift, 73, ty + 10 + lift, "teal", "ink")
    c.box(66, ty - 4 + lift, 73, ty + 4 + lift, "ink2", "ink")
    # pointing finger
    c.vline(70, ty - 10 + lift, ty - 4 + lift, "steel")
    c.p(70, ty - 11 + lift, "steelh")

    # neck + head
    c.box(43, ty - 5, 52, ty, "steel", "ink")
    hy = ty - 22
    c.box(39, hy, 57, ty - 5, "teal", "ink")
    c.rect(41, hy + 1, 47, hy + 4, "tealh")
    # fin ears
    c.vline(40, hy - 6, hy + 2, "ink")
    c.vline(41, hy - 6, hy + 2, "teal")
    c.vline(42, hy - 5, hy + 2, "teal2")
    c.p(41, hy - 7, "ink")
    c.vline(54, hy - 6, hy + 2, "ink")
    c.vline(55, hy - 6, hy + 2, "teal")
    c.vline(56, hy - 5, hy + 2, "teal2")
    c.p(55, hy - 7, "ink")
    # ear caps
    c.box(34, hy + 6, 39, hy + 13, "steel", "ink")
    c.box(57, hy + 6, 62, hy + 13, "steel", "ink")
    # face
    c.box(42, hy + 7, 54, ty - 6, "face", "ink")
    # right visor eye (smaller)
    if blink:
        c.hline(43, 48, hy + 11, "ink")
    else:
        visor(c, 43, hy + 9, 49, hy + 14, False)
    # telescoping radar monocular on left eye
    dish_r = 5 + (1 if t % 8 in (1, 2, 5, 6) else 0)
    dx, dy = 59, hy + 10
    # tube
    c.box(53, hy + 8, 60, hy + 14, "steel", "ink")
    c.ellipse(dx, dy, dish_r, dish_r - 1, "steel2", "ink")
    c.ellipse(dx, dy, 2, 2, "visor" if not blink else "ink2", "ink")
    c.p(dx - 1, dy - 1, "visorh")
    return c


def draw_helpers(t: int) -> Canvas:
    c = Canvas()
    # hover bob more pronounced
    bob = (0, -1, -2, -1, 0, 1, 2, 1)[t % 8]
    blink = t % 8 == 3
    rot = t % 8
    y = 18 + bob

    # shadow shrinks as it rises
    rx = 14 - abs(bob)
    c.shadow(48, 88, rx, 3, 70)

    # little buddy behind / right
    by = y + 10 - bob
    c.ellipse(68, by + 8, 7, 7, "white", "ink")
    c.box(63, by + 12, 73, by + 20, "blue", "ink")
    c.rect(64, by + 4, 72, by + 10, "face")
    if blink:
        c.hline(65, 71, by + 7, "ink")
    else:
        c.p(66, by + 6, "ink")
        c.p(67, by + 6, "ink")
        c.p(70, by + 6, "ink")
        c.p(71, by + 6, "ink")
        c.p(66, by + 7, "ink")
        c.p(70, by + 7, "ink")
    c.box(64, by + 20, 68, by + 24, "steel", "ink")
    c.box(69, by + 20, 73, by + 24, "steel", "ink")

    # helm steering-wheel, sitting behind/above the head so the top rim stays visible
    hx, hy = 48, y + 2
    R = 13
    # outer rim
    for deg in range(0, 360, 3):
        a = math.radians(deg)
        c.p(int(round(hx + R * math.cos(a))), int(round(hy + R * math.sin(a))), "ink")
        c.p(int(round(hx + (R-1) * math.cos(a))), int(round(hy + (R-1) * math.sin(a))), "steel2")
    # spokes + knobs, rotating
    for i in range(6):
        ang = (i * 60 + rot * 7.5) * math.pi / 180
        for s in range(3, R):
            xx = int(round(hx + s * math.cos(ang)))
            yy = int(round(hy + s * math.sin(ang)))
            c.p(xx, yy, "steel")
        x2 = int(round(hx + R * math.cos(ang)))
        y2 = int(round(hy + R * math.sin(ang)))
        c.disc(x2, y2, 2, "blue", "ink")

    # body
    c.ellipse(48, y + 28, 16, 14, "white", "ink")
    c.rect(34, y + 28, 62, y + 40, "white")
    c.hline(34, 62, y + 40, "ink")
    c.vline(33, y + 24, y + 40, "ink")
    c.vline(63, y + 24, y + 40, "ink")
    # blue belly band
    c.rect(36, y + 32, 60, y + 38, "blue")
    c.hline(36, 60, y + 32, "ink")
    # hex on chest
    c.box(43, y + 22, 53, y + 32, "white", "ink")
    hex_glyph(c, 48, y + 27, "blue")

    # arms
    arm_swing = (0, 1, 1, 0, 0, -1, -1, 0)[t % 8]
    c.box(26, y + 24 + arm_swing, 34, y + 30 + arm_swing, "blue", "ink")
    c.box(22, y + 28 + arm_swing, 28, y + 34 + arm_swing, "steel", "ink")
    # claw
    c.p(21, y + 34 + arm_swing, "ink")
    c.p(20, y + 35 + arm_swing, "steel")
    c.box(62, y + 24 - arm_swing, 70, y + 30 - arm_swing, "blue", "ink")
    c.box(68, y + 28 - arm_swing, 74, y + 34 - arm_swing, "steel", "ink")
    c.p(75, y + 34 - arm_swing, "ink")
    c.p(76, y + 35 - arm_swing, "steel")

    # hover pads / feet
    c.box(36, y + 40, 44, y + 46, "blue", "ink")
    c.box(52, y + 40, 60, y + 46, "blue", "ink")
    c.ellipse(40, y + 47, 5, 2, "steelh", "ink")
    c.ellipse(56, y + 47, 5, 2, "steelh", "ink")
    # hover glow
    glow_a = 100 + 40 * (2 - abs(bob))
    c.ellipse(40, y + 50, 4, 2, C("blueh", glow_a))
    c.ellipse(56, y + 50, 4, 2, C("blueh", glow_a))

    # head (covers wheel center)
    c.ellipse(48, y + 14, 16, 13, "white", "ink")
    c.rect(34, y + 14, 62, y + 24, "white")
    c.hline(34, 62, y + 24, "ink")
    # blue ear bumps
    c.box(30, y + 10, 35, y + 18, "blue", "ink")
    c.box(61, y + 10, 66, y + 18, "blue", "ink")
    # face screen
    c.box(38, y + 8, 58, y + 20, "visor", "ink")
    c.rect(39, y + 9, 44, y + 12, "visorh")
    if blink:
        c.hline(42, 46, y + 14, "ink")
        c.hline(50, 54, y + 14, "ink")
    else:
        # happy closed-curve eyes (kawaii but still mechanical)
        c.p(43, y + 13, "ink")
        c.p(44, y + 14, "ink")
        c.p(45, y + 13, "ink")
        c.p(51, y + 13, "ink")
        c.p(52, y + 14, "ink")
        c.p(53, y + 13, "ink")
    return c


def draw_visitor(t: int) -> Canvas:
    c = Canvas()
    bob = (0, 0, 1, 1, 0, 0, -1, 0)[t % 8]
    blink = t % 8 == 5
    pulse = t % 8
    y = bob
    # slight walk offset
    step = (0, 1, 1, 0, 0, -1, -1, 0)[t % 8]

    c.shadow(48 + step, 91, 18, 4, 75)
    # portal ripples under feet
    pr = 16 + (pulse % 4)
    for r in (pr, pr - 5):
        if r > 4:
            c.ellipse(48 + step, 90, r, 3, C("mint", 50), None)
            # ring only
            for ang in range(0, 360, 12):
                a = math.radians(ang)
                c.p(int(48 + step + r * math.cos(a)), int(90 + 3 * math.sin(a)), C("mint2", 160))

    # feet / stride
    c.box(28 + step, 81, 43 + step, 89, "purp2", "ink")
    c.rect(29 + step, 85, 43 + step, 89, "ink2")
    c.box(52 - step, 81, 67 - step, 89, "purp2", "ink")
    c.rect(53 - step, 85, 67 - step, 89, "ink2")
    # mint toe trim
    c.hline(29 + step, 36 + step, 82, "mint2")
    c.hline(53 - step, 60 - step, 82, "mint2")

    # legs angular
    c.box(31 + step, 62 + y, 42 + step, 82, "purp", "ink")
    c.rect(32 + step, 70 + y, 41 + step, 80, "purp2")
    c.hline(33 + step, 40 + step, 68 + y, "mint2")
    c.box(53 - step, 62 + y, 64 - step, 82, "purp", "ink")
    c.rect(54 - step, 70 + y, 63 - step, 80, "purp2")
    c.hline(55 - step, 62 - step, 68 + y, "mint2")

    ty = 27 + y
    c.box(38, ty + 30, 57, ty + 36, "ink2", "ink")

    # torso angular
    c.box(34, ty, 61, ty + 30, "purp", "ink")
    c.rect(36, ty + 2, 44, ty + 8, "purph")
    # mint trim (horizontal only — not a cross)
    c.hline(38, 57, ty + 14, "mint2")
    c.hline(38, 44, ty + 20, "mint2")
    # visitor plate (plain rectangle, no logo)
    c.box(49, ty + 4, 58, ty + 11, "mint2", "ink")
    c.rect(50, ty + 5, 57, ty + 10, "ivory")

    # shoulders sharp
    c.box(24, ty - 1, 35, ty + 11, "purp", "ink")
    c.box(60, ty - 1, 72, ty + 11, "purp", "ink")
    c.p(24, ty - 2, "ink")
    c.p(72, ty - 2, "ink")

    # right arm
    c.box(23, ty + 11, 32, ty + 24, "purp2", "ink")
    c.box(22, ty + 24, 31, ty + 36, "purp", "ink")
    c.box(21, ty + 36, 32, ty + 43, "ink2", "ink")

    # left arm + portal ring
    c.box(64, ty + 11, 73, ty + 23, "purp2", "ink")
    c.box(65, ty + 23, 74, ty + 34, "purp", "ink")
    c.box(64, ty + 34, 75, ty + 42, "ink2", "ink")
    # glowing portal ring around hand
    cx, cy = 70, ty + 38
    rr = 8 + (1 if pulse in (2, 3, 6, 7) else 0)
    for ang in range(0, 360, 8):
        a = math.radians(ang)
        col = "mint" if (ang // 8 + pulse) % 3 else "mint2"
        c.p(int(cx + rr * math.cos(a)), int(cy + rr * math.sin(a)), col)
        c.p(int(cx + (rr - 1) * math.cos(a)), int(cy + (rr - 1) * math.sin(a)), "visorh")
    # sparks
    if pulse % 2 == 0:
        c.p(cx + rr + 2, cy - 3, "mint")
        c.p(cx - rr - 1, cy + 2, "mint")

    # neck + head
    c.box(43, ty - 5, 52, ty, "ink2", "ink")
    hy = ty - 21
    c.box(38, hy, 57, ty - 5, "purp", "ink")
    c.rect(40, hy + 1, 46, hy + 5, "purph")
    c.box(33, hy + 6, 38, hy + 13, "steel", "ink")
    c.box(57, hy + 6, 62, hy + 13, "steel", "ink")
    c.box(41, hy + 7, 54, ty - 6, "face", "ink")
    visor(c, 42, hy + 9, 53, hy + 14, blink)

    # antenna crown
    ants = [(-8, -7), (-4, -11), (0, -13), (4, -11), (8, -8), (11, -5)]
    for i, (ax, ay) in enumerate(ants):
        c.vline(47 + ax, hy + ay + 4, hy + 2, "ink2")
        c.vline(48 + ax, hy + ay + 4, hy + 2, "steel")
        lit = (pulse + i) % 4 == 0
        c.disc(47 + ax, hy + ay + 2, 1, "mint" if lit else "mint2", "ink")
    return c


def draw_jeronimo(t: int, mode: str = "idle") -> Canvas:
    """mode: idle | transform. For transform, t is 0..15."""
    c = Canvas()
    if mode == "idle":
        bob = (0, 0, 1, 1, 0, 0, -1, 0)[t % 8]
        blink = t % 8 == 7
        glow = 0
        open_chest = 0
        lion_stand = 0
        book_open = 1
        scrolls = 0
        power = 0
        phase = t % 8
    else:
        # transform timeline
        p = t / max(TRANSFORM_FRAMES - 1, 1)
        bob = 0 if t < 4 else -int(2 * min(1, (t - 4) / 4))
        blink = t in (1, 8)
        glow = 0 if t < 3 else min(1.0, (t - 3) / 5)
        open_chest = 0 if t < 5 else min(1.0, (t - 5) / 4)
        lion_stand = 0 if t < 8 else min(1.0, (t - 8) / 4)
        book_open = 1
        scrolls = 0 if t < 7 else min(1.0, (t - 7) / 5)
        power = 0 if t < 6 else min(1.0, (t - 6) / 6)
        phase = t

    y = bob
    # shift bot left to make room for lion
    ox = -6

    c.shadow(46 + ox, 91, 16, 4, 80)
    c.shadow(72, 91, 10, 3, 70)

    # ---- lion ----
    lx, ly = 70, 70 - int(8 * lion_stand)
    # body
    c.ellipse(lx, ly + 10, 10, 8, "lion", "ink")
    c.rect(lx - 8, ly + 8, lx + 10, ly + 18, "lion")
    c.hline(lx - 8, lx + 10, ly + 18, "ink")
    # legs
    if lion_stand < 0.5:
        c.box(lx - 8, ly + 16, lx - 3, ly + 22, "lion2", "ink")
        c.box(lx - 1, ly + 16, lx + 3, ly + 22, "lion2", "ink")
        c.box(lx + 5, ly + 16, lx + 10, ly + 22, "lion2", "ink")
        c.box(lx + 11, ly + 14, lx + 15, ly + 22, "lion2", "ink")
    else:
        c.box(lx - 8, ly + 14, lx - 3, ly + 22, "lion2", "ink")
        c.box(lx - 1, ly + 14, lx + 3, ly + 22, "lion2", "ink")
        c.box(lx + 6, ly + 14, lx + 11, ly + 22, "lion2", "ink")
        c.box(lx + 12, ly + 12, lx + 16, ly + 22, "lion2", "ink")
    # tail swish
    sw = int(2 * math.sin(phase * 0.8))
    c.p(lx + 12, ly + 8, "ink")
    c.p(lx + 13, ly + 7, "lion")
    c.p(lx + 14 + sw, ly + 6, "lion")
    c.p(lx + 15 + sw, ly + 8, "lion2")
    c.p(lx + 16 + sw, ly + 10, "ink")
    # mane
    c.ellipse(lx - 2, ly + 2, 8, 7, "gold2", "ink")
    if lion_stand > 0.4:
        for dx, dy in ((-9, 0), (-8, -4), (-4, -7), (0, -8), (3, -6), (5, -2)):
            c.p(lx + dx, ly + dy, "gold")
            c.p(lx + dx, ly + dy - 1, "ink")
    # face
    c.box(lx - 6, ly - 2, lx + 4, ly + 8, "goldh", "ink")
    c.p(lx - 4, ly + 1, "visor" if not (mode == "idle" and t % 8 == 6) else "ink")
    c.p(lx - 3, ly + 1, "visorh")
    c.p(lx + 1, ly + 1, "visor")
    c.p(lx + 2, ly + 1, "visorh")
    c.p(lx - 1, ly + 4, "ink")  # nose
    # ear
    c.p(lx - 6, ly - 3, "lion2")
    c.p(lx + 3, ly - 3, "lion2")

    # ---- feet / legs of jerome ----
    c.box(26 + ox, 82 + y // 2, 38 + ox, 90, "gold2", "ink")
    c.rect(27 + ox, 86, 38 + ox, 90, "ink2")
    c.box(42 + ox, 82 + y // 2, 54 + ox, 90, "gold2", "ink")
    c.rect(43 + ox, 86, 54 + ox, 90, "ink2")
    # legs under tabard
    c.box(28 + ox, 70 + y, 37 + ox, 83, "ink2", "ink")
    c.box(43 + ox, 70 + y, 52 + ox, 83, "ink2", "ink")

    ty = 30 + y
    # tabard / skirt armor
    c.box(24 + ox, ty + 28, 58 + ox, ty + 52, "ivory", "ink")
    c.rect(26 + ox, ty + 30, 32 + ox, ty + 48, "ivory2")
    c.vline(41 + ox, ty + 28, ty + 52, "gold2")
    c.rect(36 + ox, ty + 30, 46 + ox, ty + 50, "gold")
    # greek-ish trim (original geometric, not a cross)
    c.hline(26 + ox, 56 + ox, ty + 50, "gold2")

    # torso / chest library
    c.box(28 + ox, ty, 55 + ox, ty + 30, "gold", "ink")
    c.rect(30 + ox, ty + 2, 38 + ox, ty + 8, "goldh")
    # cape-plates
    c.box(20 + ox, ty - 2, 30 + ox, ty + 18, "ivory2", "ink")
    c.box(53 + ox, ty - 2, 64 + ox, ty + 18, "gold2", "ink")
    hex_glyph(c, 58 + ox, ty + 6, "goldh")

    # chest cabinet
    door = int(7 * open_chest)
    c.box(34 + ox, ty + 8, 49 + ox, ty + 24, "ink2", "ink")
    c.rect(35 + ox, ty + 9, 48 + ox, ty + 23, "screen")
    # swinging cabinet doors
    if door:
        c.box(34 + ox - door, ty + 8, 34 + ox, ty + 24, "gold2", "ink")
        c.box(49 + ox, ty + 8, 49 + ox + door, ty + 24, "gold2", "ink")
        c.p(34 + ox - door + 1, ty + 15, "goldh")
        c.p(49 + ox + door - 1, ty + 15, "goldh")
    # shelves
    c.hline(36 + ox - door, 47 + ox + door, ty + 13, "steel")
    c.hline(36 + ox - door, 47 + ox + door, ty + 18, "steel")
    # tablets
    c.box(37 + ox, ty + 9, 42 + ox, ty + 12, "glow", "ink")
    c.box(43 + ox, ty + 9, 47 + ox, ty + 12, "visor", "ink")
    # scrolls
    c.box(37 + ox, ty + 14, 47 + ox, ty + 17, "paper", "ink")
    c.box(37 + ox, ty + 19, 47 + ox, ty + 22, "paper", "ink")
    c.vline(38 + ox, ty + 14, ty + 17, "gold2")
    c.vline(46 + ox, ty + 19, ty + 22, "gold2")
    if glow > 0:
        ga = int(80 + 140 * glow)
        c.rect(35 + ox - door, ty + 9, 48 + ox + door, ty + 23, C("glow", ga // 3))
        c.box(37 + ox, ty + 9, 42 + ox, ty + 12, C("visorh", 200), "ink")

    # floating scrolls during transform
    if scrolls > 0:
        for i, (sx, sy0) in enumerate(((-18, 4), (16, -2), (2, -22), (-8, -14))):
            ang = phase * 0.6 + i * 1.7
            lift = int(6 * scrolls)
            fx = 42 + ox + sx + int(4 * math.cos(ang))
            fy = ty + sy0 - lift + int(3 * math.sin(ang))
            c.box(fx, fy, fx + 8, fy + 5, "paper", "ink")
            c.vline(fx + 1, fy, fy + 5, "gold2")
            c.hline(fx + 3, fx + 6, fy + 2, "ink2")
            if power > 0.4:
                c.p(fx + 4, fy - 1, "glow")
                c.p(fx + 9, fy + 1, "goldh")

    # left arm hanging
    c.box(62 + ox, ty + 8, 70 + ox, ty + 22, "ink2", "ink")
    c.box(63 + ox, ty + 22, 70 + ox, ty + 34, "gold2", "ink")
    c.box(62 + ox, ty + 34, 71 + ox, ty + 42, "ink2", "ink")

    # right arm holding book
    c.box(18 + ox, ty + 10, 27 + ox, ty + 22, "ink2", "ink")
    c.box(16 + ox, ty + 22, 27 + ox, ty + 32, "gold2", "ink")
    c.box(15 + ox, ty + 30, 26 + ox, ty + 38, "ink2", "ink")
    # book
    bx, by = 8 + ox, ty + 20
    # left page
    c.box(bx, by, bx + 8, by + 12, "paper", "ink")
    c.box(bx + 8, by, bx + 16, by + 12, "paper", "ink")
    c.vline(bx + 8, by, by + 12, "gold2")
    # glyph dots on pages
    for col in (2, 4, 6):
        c.p(bx + col, by + 3, "ink2")
        c.p(bx + col, by + 6, "ink2")
        c.p(bx + 9 + col, by + 3, "ink2")
        c.p(bx + 9 + col, by + 6, "ink2")
    if power > 0:
        c.p(bx + 4, by + 4, "glow")
        c.p(bx + 12, by + 5, "visorh")

    # neck + head
    c.box(38 + ox, ty - 5, 48 + ox, ty, "ink2", "ink")
    # cable beard
    for i, xx in enumerate(range(39 + ox, 48 + ox)):
        c.vline(xx, ty - 4, ty + 2 + (i % 3), "ink2")
        c.p(xx, ty + 3 + (i % 3), "steel")
    hy = ty - 22
    c.box(34 + ox, hy, 53 + ox, ty - 5, "ivory", "ink")
    c.rect(36 + ox, hy + 1, 42 + ox, hy + 5, "goldh")
    # helmet crest
    c.box(40 + ox, hy - 4, 47 + ox, hy, "gold", "ink")
    c.p(43 + ox, hy - 5, "goldh")
    c.box(29 + ox, hy + 6, 34 + ox, hy + 13, "gold2", "ink")
    c.box(53 + ox, hy + 6, 58 + ox, hy + 13, "gold2", "ink")
    c.box(37 + ox, hy + 7, 50 + ox, ty - 6, "face", "ink")
    visor(c, 38 + ox, hy + 9, 49 + ox, hy + 14, blink)

    # power aura
    if power > 0.3:
        for i in range(10):
            ang = math.radians(i * 36 + phase * 12)
            rad = 24 + int(4 * math.sin(phase * 0.5 + i))
            c.p(int(41 + ox + rad * math.cos(ang)), int(ty + 16 + int(rad * 1.1) * math.sin(ang)), C("goldh", 200))
            if power > 0.7:
                c.p(int(41 + ox + (rad-4) * math.cos(ang + 0.3)), int(ty + 16 + int((rad-4) * 1.1) * math.sin(ang + 0.3)), C("glow", 220))
    return c


DRAW = {
    "bug-developer": lambda t: draw_bugdev(t),
    "plantonista": lambda t: draw_plantonista(t),
    "sre-observability": lambda t: draw_observability(t),
    "kagent-helpers": lambda t: draw_helpers(t),
    "a2a-visitor": lambda t: draw_visitor(t),
    "sao-jeronimo": lambda t: draw_jeronimo(t, "idle"),
}


# ---------- export helpers ----------

def _palette_image() -> Image.Image:
    pal = Image.new("P", (1, 1))
    data = [0, 0, 0]  # index 0 = transparent key
    # unique colors
    seen = {(0, 0, 0)}
    for rgb in PALETTE.values():
        if rgb not in seen:
            data.extend(rgb)
            seen.add(rgb)
    # pad
    while len(data) < 768:
        data.extend([0, 0, 0])
    pal.putpalette(data[:768])
    return pal, len(seen)


PAL_IMG, PAL_N = _palette_image()


def to_indexed(im: Image.Image) -> Image.Image:
    """RGBA -> P with index 0 transparent, no dither."""
    alpha = im.split()[-1]
    rgb = im.convert("RGB")
    # punch transparent pixels to black (index 0)
    mask = alpha.point(lambda a: 255 if a < 16 else 0)
    rgb.paste((0, 0, 0), mask=mask)
    p = rgb.quantize(palette=PAL_IMG, dither=Image.Dither.NONE)
    # ensure transparent pixels are 0
    px = p.load()
    mx = mask.load()
    for y in range(p.height):
        for x in range(p.width):
            if mx[x, y]:
                px[x, y] = 0
    p.info["transparency"] = 0
    return p


def save_gif(frames: list[Image.Image], path: Path, duration: int) -> None:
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


def save_png(im: Image.Image, path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    im.save(path, "PNG")


def nn_scale(im: Image.Image, k: int) -> Image.Image:
    return im.resize((im.width * k, im.height * k), Image.Resampling.NEAREST)


def write_png_sequence(frames: list[Image.Image], folder: Path, prefix: str) -> list[Path]:
    folder.mkdir(parents=True, exist_ok=True)
    paths = []
    for i, fr in enumerate(frames):
        p = folder / f"{prefix}_{i:02d}.png"
        fr.save(p, "PNG")
        paths.append(p)
    return paths


def encode_webm(frame_paths: list[Path], out: Path, fps: float, scale: int = 4) -> None:
    # nearest-neighbor upscale, VP9 with alpha when the encoder allows it
    name = frame_paths[0].name
    prefix = name.rsplit("_", 1)[0]
    pattern = str(frame_paths[0].parent / f"{prefix}_%02d.png")
    vf = f"scale=iw*{scale}:ih*{scale}:flags=neighbor,format=yuva420p"
    cmd = [
        "ffmpeg", "-y",
        "-framerate", str(fps),
        "-i", pattern,
        "-vf", vf,
        "-c:v", "libvpx-vp9",
        "-pix_fmt", "yuva420p",
        "-auto-alt-ref", "0",
        "-metadata:s:v:0", "alpha_mode=1",
        "-b:v", "0",
        "-crf", "30",
        "-an",
        str(out),
    ]
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode != 0:
        # fallback without alpha
        cmd2 = [
            "ffmpeg", "-y",
            "-framerate", str(fps),
            "-i", pattern,
            "-vf", "scale=iw*4:ih*4:flags=neighbor",
            "-c:v", "libvpx-vp9",
            "-b:v", "0",
            "-crf", "30",
            "-an",
            str(out),
        ]
        r2 = subprocess.run(cmd2, capture_output=True, text=True)
        if r2.returncode != 0:
            raise RuntimeError(r.stderr + "\n" + r2.stderr)


def strip_frames(frames: list[Image.Image], scale: int = 3, gap: int = 2, bg=(28, 26, 32, 255)) -> Image.Image:
    w, h = frames[0].size
    sw, sh = w * scale, h * scale
    img = Image.new("RGBA", (len(frames) * (sw + gap) - gap + 8, sh + 8), bg)
    for i, fr in enumerate(frames):
        s = nn_scale(fr, scale)
        img.paste(s, (4 + i * (sw + gap), 4), s)
    return img


def fit_contain(im: Image.Image, box: tuple[int, int], bg=(244, 241, 234)) -> Image.Image:
    bw, bh = box
    canvas = Image.new("RGB", (bw, bh), bg)
    im = im.convert("RGB")
    scale = min(bw / im.width, bh / im.height)
    nw, nh = int(im.width * scale), int(im.height * scale)
    r = im.resize((nw, nh), Image.Resampling.LANCZOS)
    canvas.paste(r, ((bw - nw) // 2, (bh - nh) // 2))
    return canvas


def build_all() -> None:
    (PIX / "sprites").mkdir(parents=True, exist_ok=True)
    (PIX / "idle").mkdir(parents=True, exist_ok=True)
    (PIX / "transform").mkdir(parents=True, exist_ok=True)
    (PIX / "frames").mkdir(parents=True, exist_ok=True)
    (PIX / "strips").mkdir(parents=True, exist_ok=True)

    statics = {}
    idle_frames = {}
    idle_gifs = {}

    for key, title, callsign in AGENTS:
        frames = [DRAW[key](t).im for t in range(IDLE_FRAMES)]
        idle_frames[key] = frames
        static = frames[0]
        statics[key] = static
        save_png(static, PIX / "sprites" / f"{key}.png")
        save_png(nn_scale(static, SCALE_STATIC), PIX / "sprites" / f"{key}@6x.png")
        write_png_sequence(frames, PIX / "frames" / key, "idle")
        gif_path = PIX / "idle" / f"{key}.gif"
        save_gif(frames, gif_path, IDLE_MS)
        idle_gifs[key] = gif_path
        webm_path = PIX / "idle" / f"{key}.webm"
        encode_webm(list((PIX / "frames" / key).glob("idle_*.png")), webm_path, 1000 / IDLE_MS)
        strip = strip_frames(frames, scale=3)
        save_png(strip, PIX / "strips" / f"{key}-idle-strip.png")
        print("idle", key, "ok")

    # transform: São Jerônimo
    xframes = [draw_jeronimo(t, "transform").im for t in range(TRANSFORM_FRAMES)]
    write_png_sequence(xframes, PIX / "frames" / "sao-jeronimo-transform", "xform")
    save_gif(xframes, PIX / "transform" / "sao-jeronimo.gif", XFORM_MS)
    encode_webm(
        list((PIX / "frames" / "sao-jeronimo-transform").glob("xform_*.png")),
        PIX / "transform" / "sao-jeronimo.webm",
        1000 / XFORM_MS,
    )
    save_png(strip_frames(xframes, scale=3), PIX / "strips" / "sao-jeronimo-transform-strip.png")
    print("transform ok")

    # pixel contact sheet
    build_pixel_contact(statics, idle_frames, xframes)
    # g1 contact if files exist
    build_g1_contact()
    # comparison grid
    build_grid(statics, idle_frames)
    build_grid_gif(idle_frames)
    print("done")


def label(draw: ImageDraw.ImageDraw, text: str, xy, font, fill=(32, 28, 30), anchor="lt"):
    draw.text(xy, text, font=font, fill=fill, anchor=anchor)


def fonts():
    regular = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 18)
    small = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 14)
    bold = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 22)
    title = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 28)
    tiny = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 12)
    return title, bold, regular, small, tiny


def build_pixel_contact(statics, idle_frames, xframes) -> None:
    title, bold, regular, small, tiny = fonts()
    # 2 rows of 3 static @6x plus a strip row
    cell = SIZE * SCALE_SHEET
    pad = 24
    header = 90
    label_h = 48
    cols, rows = 3, 2
    w = pad * 2 + cols * cell + (cols - 1) * pad
    # extra row for transform strip
    strip_h = SIZE * 2 + 36
    h = header + rows * (cell + label_h) + pad + 56 + strip_h + pad
    bg = (28, 26, 32)
    img = Image.new("RGB", (w, h), bg)
    d = ImageDraw.Draw(img)
    d.text((pad, 24), "Cluster Agêntico  ·  pixel art  ·  96×96  ·  palette compartilhada", font=bold, fill=(240, 232, 210))
    d.text((pad, 54), "idle = respirar / piscar / ferramenta  ·  fundo transparente nos GIF e WebM", font=small, fill=(160, 152, 140))
    for i, (key, name, callsign) in enumerate(AGENTS):
        r, c = divmod(i, 3)
        x = pad + c * (cell + pad)
        y = header + r * (cell + label_h)
        # checker then sprite
        tile = Image.new("RGBA", (cell, cell), (0, 0, 0, 0))
        for yy in range(0, cell, 8):
            for xx in range(0, cell, 8):
                col = (48, 46, 54) if ((xx // 8) + (yy // 8)) % 2 == 0 else (36, 34, 42)
                ImageDraw.Draw(tile).rectangle((xx, yy, xx + 7, yy + 7), fill=col)
        spr = nn_scale(statics[key], SCALE_SHEET)
        tile.paste(spr, (0, 0), spr)
        img.paste(tile.convert("RGB"), (x, y))
        d.rectangle((x, y, x + cell - 1, y + cell - 1), outline=(90, 84, 80))
        d.text((x, y + cell + 6), f"{name}", font=regular, fill=(240, 232, 210))
        d.text((x, y + cell + 26), f"“{callsign}”", font=tiny, fill=(180, 160, 90))
    # transform strip at bottom
    sy = header + rows * (cell + label_h) + 8
    d.text((pad, sy), "Transform / power-up  ·  São Jerônimo (RAG abre a biblioteca, leão se ergue)", font=regular, fill=(232, 208, 140))
    strip = strip_frames(xframes, scale=2, gap=2, bg=(20, 18, 24, 255))
    # scale strip to width
    maxw = w - 2 * pad
    if strip.width > maxw:
        ratio = maxw / strip.width
        strip = strip.resize((maxw, int(strip.height * ratio)), Image.Resampling.NEAREST)
    img.paste(strip.convert("RGB"), (pad, sy + 28))
    path = PIX / "contact-sheet.png"
    img.save(path, "PNG")
    print("pixel contact", path, img.size)


def build_g1_contact() -> None:
    title, bold, regular, small, tiny = fonts()
    files = [(k, G1 / f"{k}.png") for k, _, _ in AGENTS]
    if not all(p.exists() for _, p in files):
        print("skip g1 contact, missing", [str(p) for _, p in files if not p.exists()])
        return
    cell_w, cell_h = 280, 374
    pad = 20
    header = 90
    cols = 3
    rows = 2
    lineup = G1 / "lineup.png"
    lineup_h = 280 if lineup.exists() else 0
    w = pad * 2 + cols * cell_w + (cols - 1) * pad
    h = header + rows * (cell_h + 44) + (lineup_h + 50 if lineup_h else 0) + pad
    bg = (244, 241, 234)
    img = Image.new("RGB", (w, h), bg)
    d = ImageDraw.Draw(img)
    d.text((pad, 22), "Cluster Agêntico com kagent  ·  ilustração G1 (anos 80)", font=bold, fill=(32, 28, 30))
    d.text((pad, 54), "Personagens originais  ·  sem logos de facção  ·  cada um com apetrecho próprio", font=small, fill=(90, 80, 70))
    names = {k: n for k, n, _ in AGENTS}
    calls = {k: c for k, _, c in AGENTS}
    for i, (key, path) in enumerate(files):
        r, c = divmod(i, 3)
        x = pad + c * (cell_w + pad)
        y = header + r * (cell_h + 44)
        fitted = fit_contain(Image.open(path), (cell_w, cell_h), bg)
        img.paste(fitted, (x, y))
        d.rectangle((x, y, x + cell_w - 1, y + cell_h - 1), outline=(200, 190, 175))
        d.text((x, y + cell_h + 6), f"{names[key]}  ·  “{calls[key]}”", font=small, fill=(40, 36, 34))
    if lineup.exists():
        ly = header + rows * (cell_h + 44) + 8
        d.text((pad, ly), "Lineup da equipe", font=regular, fill=(40, 36, 34))
        fitted = fit_contain(Image.open(lineup), (w - 2 * pad, lineup_h), bg)
        img.paste(fitted, (pad, ly + 26))
    path = G1 / "contact-sheet.png"
    img.save(path, "PNG")
    print("g1 contact", path, img.size)


def build_grid(statics, idle_frames) -> None:
    title, bold, regular, small, tiny = fonts()
    # rows = 6 agents, cols = G1 illustration | pixel sprite NN | animation strip
    col_labels = ["Ilustração G1", "Pixel (estático, nearest-neighbor)", "Faixa de frames do idle"]
    row_h = 220
    left_label = 200
    col_w = [260, 220, 520]
    pad = 16
    header = 128
    footer = 24
    w = left_label + sum(col_w) + pad * 5
    h = header + 6 * (row_h + pad) + footer
    bg = (246, 243, 236)
    img = Image.new("RGB", (w, h), bg)
    d = ImageDraw.Draw(img)
    d.text((pad * 2, 16), "Cluster Agêntico com kagent  ·  comparação de estilos", font=title, fill=(28, 24, 26))
    d.text((pad * 2, 52), "Mesmos 6 agentes  ·  G1 cartoon  vs  pixel art 96×96  ·  pensado para slides", font=small, fill=(90, 80, 70))
    # column headers sit fully below the subtitle
    x = left_label + pad
    for i, lab in enumerate(col_labels):
        d.rectangle((x, header - 30, x + col_w[i], header - 6), fill=(32, 28, 30))
        d.text((x + 10, header - 26), lab, font=small, fill=(240, 232, 210))
        x += col_w[i] + pad

    names = {k: n for k, n, _ in AGENTS}
    calls = {k: c for k, _, c in AGENTS}
    for r, (key, name, callsign) in enumerate(AGENTS):
        y = header + r * (row_h + pad)
        # row label
        d.rectangle((pad, y, left_label - 8, y + row_h), fill=(32, 28, 30))
        d.text((pad + 14, y + 70), name, font=regular, fill=(240, 232, 210))
        d.text((pad + 14, y + 98), f"“{callsign}”", font=small, fill=(212, 180, 90))
        x = left_label + pad
        # col 1: G1
        g1p = G1 / f"{key}.png"
        cell = Image.new("RGB", (col_w[0], row_h), (255, 252, 246))
        if g1p.exists():
            cell = fit_contain(Image.open(g1p), (col_w[0], row_h), (255, 252, 246))
        img.paste(cell, (x, y))
        d.rectangle((x, y, x + col_w[0] - 1, y + row_h - 1), outline=(200, 190, 175))
        x += col_w[0] + pad
        # col 2: pixel upscaled on checker
        cell = Image.new("RGBA", (col_w[1], row_h), (255, 252, 246, 255))
        chk = Image.new("RGBA", (col_w[1], row_h), (0, 0, 0, 0))
        cd = ImageDraw.Draw(chk)
        cd.rectangle((0, 0, col_w[1], row_h), fill=(255, 252, 246, 255))
        # checker center square
        spr = nn_scale(statics[key], 2)  # 192
        # actually want it large: 96*2=192, row is 220 so maybe 2x is small. Use as big as fits.
        k = min(col_w[1] // SIZE, row_h // SIZE)
        spr = nn_scale(statics[key], k)
        # checker behind sprite
        cx = (col_w[1] - spr.width) // 2
        cy = (row_h - spr.height) // 2
        for yy in range(cy, cy + spr.height, 8):
            for xx in range(cx, cx + spr.width, 8):
                col = (230, 226, 218) if ((xx // 8) + (yy // 8)) % 2 == 0 else (244, 241, 234)
                cd.rectangle((xx, yy, xx + 7, yy + 7), fill=col)
        chk.paste(spr, (cx, cy), spr)
        img.paste(chk.convert("RGB"), (x, y))
        d.rectangle((x, y, x + col_w[1] - 1, y + row_h - 1), outline=(200, 190, 175))
        x += col_w[1] + pad
        # col 3: strip
        strip = strip_frames(idle_frames[key], scale=2, gap=2, bg=(255, 252, 246, 255))
        cell = Image.new("RGB", (col_w[2], row_h), (255, 252, 246))
        # fit strip
        sc = min((col_w[2] - 12) / strip.width, (row_h - 12) / strip.height)
        nw, nh = int(strip.width * sc), int(strip.height * sc)
        # keep integer-ish nearest
        # strip already scaled; resize nearest if needed
        rs = strip.resize((nw, nh), Image.Resampling.NEAREST)
        cell.paste(rs.convert("RGB"), ((col_w[2] - nw) // 2, (row_h - nh) // 2))
        img.paste(cell, (x, y))
        d.rectangle((x, y, x + col_w[2] - 1, y + row_h - 1), outline=(200, 190, 175))

    path = ROOT / "grid.png"
    img.save(path, "PNG")
    print("grid", path, img.size)


def build_grid_gif(idle_frames) -> None:
    # 2x3 or 6-row animated grid of all idles together, transparent or dark bg
    scale = 3
    gap = 8
    label_h = 16
    cell = SIZE * scale
    cols, rows = 3, 2
    w = gap + cols * (cell + gap)
    h = gap + rows * (cell + label_h + gap)
    frames_out = []
    # labels baked in first, static
    font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 11)
    for t in range(IDLE_FRAMES):
        canvas = Image.new("RGBA", (w, h), (28, 26, 32, 255))
        d = ImageDraw.Draw(canvas)
        for i, (key, name, callsign) in enumerate(AGENTS):
            r, c = divmod(i, 3)
            x = gap + c * (cell + gap)
            y = gap + r * (cell + label_h + gap)
            # checker
            for yy in range(y, y + cell, 6):
                for xx in range(x, x + cell, 6):
                    col = (48, 46, 54, 255) if ((xx // 6) + (yy // 6)) % 2 == 0 else (36, 34, 42, 255)
                    d.rectangle((xx, yy, xx + 5, yy + 5), fill=col)
            spr = nn_scale(idle_frames[key][t], scale)
            canvas.paste(spr, (x, y), spr)
            d.text((x, y + cell + 2), f"{name}", font=font, fill=(230, 222, 200))
        frames_out.append(canvas)
    path = ROOT / "grid.gif"
    save_gif(frames_out, path, IDLE_MS)
    # also a webm of the grid
    tmp = PIX / "frames" / "grid"
    write_png_sequence(frames_out, tmp, "grid")
    try:
        encode_webm(list(tmp.glob("grid_*.png")), ROOT / "grid.webm", 1000 / IDLE_MS, scale=1)
    except Exception as e:
        print("grid webm failed", e)
    print("grid.gif", path)


if __name__ == "__main__":
    build_all()
