#!/usr/bin/env python3
"""Draw every swappable part and write locked JSON/PNG under parts/.

Deterministic: no randomness, no time, only the locked palette.
"""
from __future__ import annotations

from pathlib import Path

from common import C, COLORS, PARTS_DIR, Part

# ---------------------------------------------------------------------------
# medals (14x14, anchor = center)
# ---------------------------------------------------------------------------

def _medal_base(icon_fn, pid: str) -> Part:
    p = Part(14, 14, anchor=(7, 7), slots={"center": (7, 7)}, pid=pid)
    p.disc(7, 7, 6, "medal", "ink")
    p.disc(7, 7, 5, "medal2", None)
    p.disc(7, 7, 4, "medal", None)
    p.p(5, 5, "medalh")
    p.p(4, 5, "medalh")
    p.p(5, 4, "medalh")
    icon_fn(p)
    return p


def medal_wrench():
    def icon(p):
        p.vline(7, 4, 10, "ink")
        p.p(6, 4, "ink"); p.p(8, 4, "ink")
        p.p(6, 10, "ink"); p.p(8, 10, "ink")
        p.p(5, 5, "ink"); p.p(9, 5, "ink")
    return _medal_base(icon, "medals/wrench")


def medal_bell():
    def icon(p):
        p.p(7, 4, "ink")
        p.hline(6, 8, 5, "ink")
        p.hline(5, 9, 6, "ink")
        p.hline(5, 9, 7, "ink")
        p.hline(6, 8, 8, "ink")
        p.p(7, 9, "ink")
        p.p(7, 10, "ink")
    return _medal_base(icon, "medals/bell")


def medal_graph():
    def icon(p):
        p.p(4, 9, "ink"); p.p(5, 8, "ink"); p.p(6, 9, "ink")
        p.p(7, 7, "ink"); p.p(8, 6, "ink"); p.p(9, 5, "ink")
        p.p(10, 7, "ink")
    return _medal_base(icon, "medals/graph")


def medal_helm():
    def icon(p):
        p.disc(7, 7, 3, "medal", "ink")
        p.p(7, 4, "ink"); p.p(7, 10, "ink")
        p.p(4, 7, "ink"); p.p(10, 7, "ink")
        p.p(5, 5, "ink"); p.p(9, 5, "ink")
        p.p(5, 9, "ink"); p.p(9, 9, "ink")
    return _medal_base(icon, "medals/helm")


def medal_link():
    def icon(p):
        p.disc(5, 7, 2, "medal", "ink")
        p.disc(9, 7, 2, "medal", "ink")
        p.hline(6, 8, 7, "ink")
    return _medal_base(icon, "medals/link")


def medal_book():
    def icon(p):
        p.box(4, 5, 10, 10, "paper", "ink")
        p.vline(7, 5, 10, "ink")
        p.p(5, 7, "ink"); p.p(9, 7, "ink")
    return _medal_base(icon, "medals/book")


# ---------------------------------------------------------------------------
# tinpets — tiny central cores, GBA style
# ---------------------------------------------------------------------------

def tinpet_standard():
    # small capsule torso with shoulder pegs and hip peg
    p = Part(16, 18, anchor=(8, 8),
             slots={"neck": (8, 1), "hip": (8, 16), "r_sh": (1, 6), "l_sh": (14, 6)},
             pid="tinpet/standard")
    p.ellipse(8, 9, 6, 7, "tin2", "ink")
    p.rect(5, 5, 11, 13, "tin")
    p.vline(6, 6, 12, "tinh")
    p.vline(10, 6, 12, "tinh")
    p.p(7, 6, "tinh")
    # neck peg
    p.box(6, 0, 10, 3, "tin", "ink")
    # hip peg
    p.box(5, 14, 11, 17, "tin", "ink")
    # shoulder balls
    p.disc(1, 6, 2, "tin", "ink")
    p.disc(14, 6, 2, "tin", "ink")
    return p


def tinpet_compact():
    p = Part(12, 12, anchor=(6, 6),
             slots={"neck": (6, 1), "hip": (6, 10), "r_sh": (1, 5), "l_sh": (10, 5)},
             pid="tinpet/compact")
    p.disc(6, 6, 4, "tin2", "ink")
    p.disc(6, 6, 2, "tin", None)
    p.p(5, 5, "tinh")
    p.disc(1, 5, 2, "tin", "ink")
    p.disc(10, 5, 2, "tin", "ink")
    p.box(4, 0, 8, 2, "tin", "ink")
    p.box(4, 9, 8, 11, "tin", "ink")
    return p


# ---------------------------------------------------------------------------
# heads — large rounded helmets, medal slot on forehead
# ---------------------------------------------------------------------------

def _head_shell(p: Part, mid, dark, hi, face_y=14):
    # big rounded helmet
    p.ellipse(18, 16, 16, 15, mid, "ink")
    p.rect(6, 10, 30, 24, mid)
    p.hline(6, 30, 10, mid)
    p.ellipse(18, 16, 15, 14, mid, None)
    p.highlight(12, 8, 3, hi)
    # ear caps
    p.ellipse(4, 16, 4, 5, dark, "ink")
    p.ellipse(32, 16, 4, 5, dark, "ink")
    # face plate
    p.box(8, face_y, 28, 26, "face", "ink")
    p.rect(9, face_y + 1, 14, face_y + 3, "face")
    # visor
    p.box(9, face_y + 2, 27, face_y + 8, "visor2", "ink")
    p.rect(10, face_y + 3, 26, face_y + 7, "visor")
    p.hline(10, 14, face_y + 3, "visorh")
    p.slots["visor"] = [9, face_y + 2, 27, face_y + 8]
    p.slots["medal"] = [18, 9]
    p.slots["neck"] = [18, 30]
    # blink overlay: closed visor
    blink = []
    for x in range(10, 27):
        blink.append([x, face_y + 5, "ink"])
        blink.append([x, face_y + 4, "visor2"])
    p.overlays["blink"] = blink


def head_apprentice():
    p = Part(36, 32, anchor=(18, 30), pid="heads/apprentice")
    _head_shell(p, "yel", "yel2", "yelh")
    return p


def head_sentry():
    p = Part(40, 34, anchor=(18, 32), pid="heads/sentry")
    _head_shell(p, "navy", "navy2", "red", face_y=16)
    # red helmet cap
    p.rect(8, 4, 22, 12, "navy")
    # siren on the right
    p.box(30, 2, 36, 10, "ink2", "ink")
    p.ellipse(33, 4, 4, 4, "amber", "ink")
    p.rect(31, 3, 35, 6, "amberh")
    p.slots["siren"] = [33, 4]
    p.slots["medal"] = [18, 10]
    return p


def head_observatory():
    p = Part(42, 34, anchor=(20, 32), pid="heads/observatory")
    _head_shell(p, "teal", "teal2", "tealh", face_y=16)
    # fin ears instead of default? add fins on top
    p.vline(10, 1, 8, "ink"); p.vline(11, 1, 8, "teal"); p.p(11, 0, "ink")
    p.vline(28, 1, 8, "ink"); p.vline(29, 1, 8, "teal"); p.p(29, 0, "ink")
    # monocular on left (viewer's left)
    p.box(0, 12, 8, 20, "steel", "ink")
    p.ellipse(2, 16, 4, 4, "steel2", "ink")
    p.disc(2, 16, 2, "visor", "ink")
    p.p(1, 15, "visorh")
    p.slots["medal"] = [20, 10]
    p.slots["dish"] = [2, 16]
    return p


def head_pilot():
    p = Part(36, 36, anchor=(18, 28), pid="heads/pilot")
    # rounder white helmet
    p.ellipse(18, 16, 16, 15, "white", "ink")
    p.highlight(12, 8, 4, "white")
    p.ellipse(4, 16, 4, 5, "blue", "ink")
    p.ellipse(32, 16, 4, 5, "blue", "ink")
    # wide visor
    p.box(7, 12, 29, 24, "visor", "ink")
    p.rect(8, 13, 14, 16, "visorh")
    p.slots["visor"] = [7, 12, 29, 24]
    p.slots["medal"] = [18, 8]
    p.slots["neck"] = [18, 28]
    # helm wheel behind/above
    import math
    cx, cy, R = 18, 6, 10
    for deg in range(0, 360, 6):
        a = math.radians(deg)
        p.p(int(round(cx + R * math.cos(a))), int(round(cy + R * math.sin(a))), "ink")
        p.p(int(round(cx + (R - 1) * math.cos(a))), int(round(cy + (R - 1) * math.sin(a))), "steel2")
    for i in range(6):
        a = math.radians(i * 60)
        for s in range(3, R):
            p.p(int(round(cx + s * math.cos(a))), int(round(cy + s * math.sin(a))), "steel")
        p.disc(int(round(cx + R * math.cos(a))), int(round(cy + R * math.sin(a))), 1, "blue", "ink")
    p.overlays["blink"] = [[x, 18, "ink"] for x in range(10, 27)]
    p.slots["wheel"] = [18, 6]
    return p


def head_antenna():
    p = Part(36, 36, anchor=(18, 34), pid="heads/antenna")
    _head_shell(p, "purp", "purp2", "purph", face_y=16)
    # antenna stubs
    ants = [(-8, -6), (-4, -10), (0, -12), (4, -10), (8, -6)]
    for i, (ax, ay) in enumerate(ants):
        p.vline(18 + ax, 4 + ay, 8, "ink2")
        p.disc(18 + ax, 3 + ay, 1, "mint", "ink")
    p.slots["medal"] = [18, 10]
    p.slots["antennas"] = [18, 2]
    return p


def head_scholar():
    p = Part(36, 34, anchor=(18, 32), pid="heads/scholar")
    _head_shell(p, "ivory", "ivory2", "goldh", face_y=16)
    # gold crest
    p.box(15, 1, 21, 5, "gold", "ink")
    p.p(18, 0, "goldh")
    # cable beard
    for i, x in enumerate(range(13, 24)):
        p.vline(x, 26, 30 + (i % 3), "ink2")
        p.p(x, 31 + (i % 3), "tin")
    p.slots["medal"] = [18, 10]
    return p


# ---------------------------------------------------------------------------
# arms — chunky, unique tools, anchor = shoulder socket
# ---------------------------------------------------------------------------

def _arm_limb(p: Part, x, y, mid, dark, length=14, left=False):
    # upper + forearm as rounded boxes hanging down (or out)
    p.box(x, y, x + 8, y + 8, mid, "ink")
    p.rect(x + 1, y + 1, x + 3, y + 3, mid if mid != dark else mid)
    p.box(x + 1, y + 8, x + 7, y + length, dark, "ink")
    p.disc(x + 4, y + 8, 2, "tin", "ink")  # elbow joint


def arm_wrench():
    p = Part(16, 32, anchor=(8, 2), pid="arms_r/wrench")
    p.ellipse(8, 3, 5, 4, "yel", "ink")
    p.highlight(6, 2, 1, "yelh")
    p.box(5, 6, 11, 16, "yel2", "ink")
    p.disc(8, 16, 2, "tin", "ink")
    # wrench hand
    p.box(4, 18, 12, 22, "steel2", "ink")
    p.vline(7, 22, 30, "ink")
    p.vline(8, 22, 30, "steelh")
    p.vline(9, 22, 30, "ink")
    p.box(3, 28, 13, 31, "steel2", "ink")
    p.p(7, 29, "tin2"); p.p(8, 29, "tin2")  # jaw opening
    return p


def arm_magnifier():
    p = Part(18, 30, anchor=(8, 2), pid="arms_l/magnifier")
    p.ellipse(8, 3, 5, 4, "yel", "ink")
    p.highlight(6, 2, 1, "yelh")
    p.box(5, 6, 11, 16, "yel2", "ink")
    p.disc(8, 16, 2, "tin", "ink")
    # glass
    p.disc(10, 23, 6, "visorh", "ink")
    p.disc(10, 23, 4, "visor", None)
    p.p(8, 21, "visorh")
    p.vline(10, 16, 18, "steel")
    return p


def arm_coffee():
    p = Part(16, 30, anchor=(8, 2), pid="arms_r/coffee")
    p.ellipse(8, 3, 5, 4, "red", "ink")
    p.box(5, 6, 11, 16, "navy", "ink")
    p.disc(8, 16, 2, "tin", "ink")
    p.box(4, 17, 13, 22, "ink2", "ink")
    # mug
    p.box(4, 20, 13, 28, "mug", "ink")
    p.rect(5, 21, 12, 23, "coffee")
    p.p(13, 23, "ink"); p.p(14, 24, "ink"); p.p(14, 25, "ink"); p.p(13, 26, "ink")
    p.slots["steam"] = [8, 19]
    return p


def arm_radio_light():
    p = Part(16, 32, anchor=(8, 2), pid="arms_l/radio-light")
    p.ellipse(8, 3, 5, 4, "red", "ink")
    p.box(5, 6, 11, 14, "navy", "ink")
    p.disc(8, 14, 2, "tin", "ink")
    # radio
    p.box(3, 16, 12, 24, "ink2", "ink")
    p.vline(5, 12, 16, "steel")
    p.p(5, 11, "ink")
    p.p(6, 18, "graphg")
    # flashlight
    p.box(4, 24, 11, 30, "amber", "ink")
    p.rect(5, 25, 10, 27, "amberh")
    return p


def arm_stylus():
    p = Part(14, 32, anchor=(7, 2), pid="arms_r/stylus")
    p.ellipse(7, 3, 5, 4, "teal", "ink")
    p.highlight(5, 2, 1, "tealh")
    p.box(4, 6, 10, 16, "teal2", "ink")
    p.disc(7, 16, 2, "tin", "ink")
    p.box(4, 17, 10, 22, "ink2", "ink")
    p.vline(7, 22, 30, "steel")
    p.p(7, 31, "ink")
    return p


def arm_pointer():
    p = Part(16, 24, anchor=(8, 2), pid="arms_l/pointer")
    p.ellipse(8, 3, 5, 4, "teal", "ink")
    p.box(5, 6, 11, 12, "teal2", "ink")
    # raised forearm
    p.box(6, 8, 14, 14, "teal", "ink")
    p.box(10, 4, 15, 10, "ink2", "ink")
    p.vline(13, 0, 4, "steel")
    p.p(13, 0, "steelh")
    return p


def arm_claw():
    p = Part(16, 26, anchor=(8, 2), pid="arms_r/claw")
    p.ellipse(8, 3, 5, 4, "blue", "ink")
    p.box(5, 6, 11, 14, "white", "ink")
    p.disc(8, 14, 2, "tin", "ink")
    p.box(4, 15, 12, 19, "white2", "ink")
    # claw fingers
    p.p(4, 20, "steel"); p.p(3, 21, "steelh"); p.p(2, 22, "ink")
    p.p(8, 20, "steel"); p.p(8, 21, "steelh"); p.p(8, 22, "ink")
    p.p(12, 20, "steel"); p.p(13, 21, "steelh"); p.p(14, 22, "ink")
    return p


def arm_claw_left():
    p = Part(16, 26, anchor=(8, 2), pid="arms_l/claw-left")
    p.ellipse(8, 3, 5, 4, "blue", "ink")
    p.box(5, 6, 11, 14, "white", "ink")
    p.disc(8, 14, 2, "tin", "ink")
    p.box(4, 15, 12, 19, "white2", "ink")
    p.p(4, 20, "steel"); p.p(3, 21, "steelh"); p.p(2, 22, "ink")
    p.p(8, 20, "steel"); p.p(8, 22, "ink")
    p.p(12, 20, "steel"); p.p(13, 21, "ink")
    return p


def arm_portal():
    p = Part(20, 28, anchor=(8, 2), pid="arms_r/portal")
    p.ellipse(8, 3, 5, 4, "purp", "ink")
    p.highlight(6, 2, 1, "purph")
    p.box(5, 6, 11, 16, "purp2", "ink")
    p.disc(8, 16, 2, "tin", "ink")
    p.box(5, 16, 13, 22, "ink2", "ink")
    # mint ring around the hand
    import math
    cx, cy, R = 10, 20, 7
    for deg in range(0, 360, 10):
        a = math.radians(deg)
        p.p(int(cx + R * math.cos(a)), int(cy + R * math.sin(a)), "mint")
        p.p(int(cx + (R - 1) * math.cos(a)), int(cy + (R - 1) * math.sin(a)), "visorh")
    p.slots["ring"] = [10, 20]
    return p


def arm_plain():
    p = Part(14, 26, anchor=(7, 2), pid="arms_l/plain")
    p.ellipse(7, 3, 5, 4, "purp", "ink")
    p.box(4, 6, 10, 16, "purp2", "ink")
    p.disc(7, 16, 2, "tin", "ink")
    p.box(3, 17, 11, 24, "ink2", "ink")
    return p


def arm_tome():
    p = Part(20, 28, anchor=(10, 2), pid="arms_r/tome")
    p.ellipse(10, 3, 5, 4, "gold", "ink")
    p.highlight(8, 2, 1, "goldh")
    p.box(7, 6, 13, 14, "gold2", "ink")
    p.disc(10, 14, 2, "tin", "ink")
    p.box(6, 15, 14, 20, "ink2", "ink")
    # open book
    p.box(1, 16, 9, 26, "paper", "ink")
    p.box(9, 16, 17, 26, "paper", "ink")
    p.vline(9, 16, 26, "gold2")
    for y in (18, 20, 22):
        p.hline(3, 7, y, "ink2")
        p.hline(11, 15, y, "ink2")
    p.slots["book"] = [9, 21]
    return p


def arm_plain_gold():
    p = Part(14, 26, anchor=(7, 2), pid="arms_l/plain-gold")
    p.ellipse(7, 3, 5, 4, "gold", "ink")
    p.box(4, 6, 10, 16, "gold2", "ink")
    p.disc(7, 16, 2, "tin", "ink")
    p.box(3, 17, 11, 24, "ink2", "ink")
    return p


# ---------------------------------------------------------------------------
# legs — include waist / short chest plate (classic 4-part model)
# ---------------------------------------------------------------------------

def _legs_base(p: Part, mid, dark, foot, chest_fn=None):
    # waist
    p.box(8, 0, 24, 6, "tin", "ink")
    if chest_fn:
        chest_fn(p)
    # thighs
    p.box(6, 6, 14, 16, mid, "ink")
    p.box(18, 6, 26, 16, mid, "ink")
    p.highlight(8, 7, 1, mid)
    # shins
    p.box(6, 16, 14, 24, dark, "ink")
    p.box(18, 16, 26, 24, dark, "ink")
    # feet
    p.box(4, 24, 16, 30, foot, "ink")
    p.box(16, 24, 28, 30, foot, "ink")
    p.rect(5, 27, 16, 30, "ink2")
    p.rect(17, 27, 27, 30, "ink2")
    p.slots["hip"] = [16, 0]


def legs_starter():
    p = Part(32, 32, anchor=(16, 0), pid="legs/starter")
    _legs_base(p, "yel", "yel2", "yel2")
    return p


def legs_heavy():
    p = Part(34, 34, anchor=(17, 0), pid="legs/heavy-duty")
    def chest(p):
        p.box(8, 0, 26, 8, "navy", "ink")
        # pager
        p.box(18, 1, 25, 6, "ink2", "ink")
        p.p(20, 3, "graphg")
        p.slots["pager"] = [21, 3]
    _legs_base(p, "red", "red2", "navy2", chest)
    return p


def legs_monitor():
    p = Part(32, 34, anchor=(16, 0), pid="legs/monitor")
    def chest(p):
        p.box(8, 0, 24, 12, "teal", "ink")
        p.box(10, 1, 22, 11, "ink2", "ink")
        p.rect(11, 2, 21, 10, "screen")
        p.slots["screen"] = [11, 2, 21, 10]
    _legs_base(p, "teal", "teal2", "teal2", chest)
    return p


def legs_hover():
    p = Part(36, 20, anchor=(18, 0), pid="legs/hover-pads")
    p.box(10, 0, 26, 4, "tin", "ink")
    # two hover pads
    p.box(2, 6, 16, 16, "blue", "ink")
    p.rect(3, 7, 15, 10, "white")
    p.box(20, 6, 34, 16, "blue", "ink")
    p.rect(21, 7, 33, 10, "white")
    p.ellipse(9, 17, 6, 2, "blueh", None)
    p.ellipse(27, 17, 6, 2, "blueh", None)
    p.slots["hip"] = [18, 0]
    p.slots["glow_l"] = [9, 17]
    p.slots["glow_r"] = [27, 17]
    return p


def legs_visitor():
    p = Part(32, 32, anchor=(16, 0), pid="legs/visitor")
    def chest(p):
        p.box(8, 0, 24, 8, "purp", "ink")
        # blank visitor plate
        p.box(12, 2, 20, 6, "mint2", "ink")
        p.rect(13, 3, 19, 5, "ivory")
        p.hline(9, 14, 7, "mint2")
    _legs_base(p, "purp", "purp2", "purp2", chest)
    return p


def legs_tabard():
    p = Part(32, 36, anchor=(16, 0), pid="legs/tabard")
    def chest(p):
        p.box(8, 0, 24, 12, "gold", "ink")
        # library cabinet
        p.box(11, 1, 21, 11, "ink2", "ink")
        p.rect(12, 2, 20, 10, "screen")
        p.hline(12, 20, 5, "steel")
        p.box(13, 2, 16, 4, "glow", "ink")
        p.box(13, 6, 20, 8, "paper", "ink")
        p.box(13, 9, 20, 10, "paper", "ink")
        p.slots["library"] = [16, 6]
    _legs_base(p, "ivory", "ivory2", "gold2", chest)
    # tabard skirt
    p.rect(10, 18, 22, 32, "ivory")
    p.vline(16, 18, 32, "gold2")
    p.hline(10, 22, 32, "ink")
    return p


# ---------------------------------------------------------------------------
# companions
# ---------------------------------------------------------------------------

def companion_buddy():
    p = Part(16, 18, anchor=(8, 16), pid="companions/buddy")
    p.ellipse(8, 6, 6, 6, "white", "ink")
    p.box(4, 8, 12, 14, "blue", "ink")
    p.rect(5, 5, 11, 9, "visor")
    p.p(6, 7, "ink"); p.p(10, 7, "ink")
    p.disc(8, 2, 2, "medal", "ink")
    return p


def companion_lion():
    p = Part(22, 20, anchor=(10, 18), pid="companions/lion")
    p.ellipse(10, 12, 8, 6, "lion", "ink")
    p.box(4, 10, 18, 16, "lion")
    p.hline(4, 18, 16, "ink")
    # legs
    for x in (4, 8, 13, 17):
        p.box(x, 15, x + 3, 19, "lion2", "ink")
    # mane
    p.ellipse(8, 6, 7, 6, "gold2", "ink")
    p.box(4, 4, 13, 10, "goldh", "ink")
    p.p(6, 6, "visor"); p.p(10, 6, "visor")
    p.p(8, 8, "ink")
    # tail
    p.p(18, 10, "lion"); p.p(19, 9, "lion"); p.p(20, 10, "lion2")
    p.slots["tail"] = [20, 10]
    return p


CATALOG = {
    "medals/wrench": medal_wrench,
    "medals/bell": medal_bell,
    "medals/graph": medal_graph,
    "medals/helm": medal_helm,
    "medals/link": medal_link,
    "medals/book": medal_book,
    "tinpet/standard": tinpet_standard,
    "tinpet/compact": tinpet_compact,
    "heads/apprentice": head_apprentice,
    "heads/sentry": head_sentry,
    "heads/observatory": head_observatory,
    "heads/pilot": head_pilot,
    "heads/antenna": head_antenna,
    "heads/scholar": head_scholar,
    "arms_r/wrench": arm_wrench,
    "arms_r/coffee": arm_coffee,
    "arms_r/stylus": arm_stylus,
    "arms_r/claw": arm_claw,
    "arms_r/portal": arm_portal,
    "arms_r/tome": arm_tome,
    "arms_l/magnifier": arm_magnifier,
    "arms_l/radio-light": arm_radio_light,
    "arms_l/pointer": arm_pointer,
    "arms_l/claw-left": arm_claw_left,
    "arms_l/plain": arm_plain,
    "arms_l/plain-gold": arm_plain_gold,
    "legs/starter": legs_starter,
    "legs/heavy-duty": legs_heavy,
    "legs/monitor": legs_monitor,
    "legs/hover-pads": legs_hover,
    "legs/visitor": legs_visitor,
    "legs/tabard": legs_tabard,
    "companions/buddy": companion_buddy,
    "companions/lion": companion_lion,
}

SLOT_DIR = {
    "medals": "medals",
    "tinpet": "tinpet",
    "heads": "heads",
    "arms_r": "arms_r",
    "arms_l": "arms_l",
    "legs": "legs",
    "companions": "companions",
}


def write_all() -> list[Path]:
    written = []
    for pid, fn in CATALOG.items():
        part = fn()
        folder = PARTS_DIR / pid.split("/")[0]
        path = part.save(folder)
        written.append(path)
        print("wrote", path.relative_to(PARTS_DIR.parent))
    return written


if __name__ == "__main__":
    write_all()
