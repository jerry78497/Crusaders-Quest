"""Battle screen reading: block row colors, lord/goddess gauges, goddess TOUCH!!; pure functions of a frame."""
import functools
import re
from collections import Counter
from itertools import product

import cv2
import numpy as np

from core import vision


BORDER_BAND = (slice(406, 413), slice(130, 870))  # y, x: top border line of the whole block row
BORDER_HUES = {"orange": (5, 22), "green": (40, 85), "blue": (100, 130), "purple": (135, 170)}  # OpenCV hue 0~180
BLOCK_PITCH = 78.6  # px between block left edges
BLOCK0_RIGHT = 826  # block0 border right edge when settled
MIN_SEAM = 11  # blank columns between blocks are 13~15 px; gaps inside a border (icon overlap) are <= 10 px
BLOCK_WIDTH = 64
SQUARE_FILL = 0.85  # colored share of the top border: square >= 0.9, round special block's dashed ring 0.1~0.4
CORNER_DX, CORNER_ROW = 28, 410 - 406  # top corners of a block, x from its center and row inside BORDER_BAND
DARK_CORNER = 90  # V: a square border covers its corners (112~200), a round block shows the brown floor (50~58)
LORD_GAUGE_END = (slice(377, 383), slice(635, 659))  # y, x: right end of the lord gauge, yellow while charging, red when full
TOUCH_SHIFT = 2  # px the text may sit off the template
# share of the template's white letters and dark outline found; 476 frames: no TOUCH <= 0.28, TOUCH >= 0.40
TOUCH_MIN_SCORE = 0.35


def touch_masks(bgr):
    """(white letter, dark outline) pixel masks of a TOUCH band."""
    hsv = cv2.cvtColor(bgr, cv2.COLOR_BGR2HSV)
    return (hsv[..., 1] < 70) & (hsv[..., 2] > 200), hsv[..., 2] < 60


@functools.cache
def touch_template():
    """Masks of the TOUCH!! text on the goddess gauge, and where it sits."""
    bgr, _, r = vision.template("goddess_touch")
    return touch_masks(bgr), (slice(r["y"], r["y"] + r["h"]), slice(r["x"], r["x"] + r["w"]))


def touch_shown(frame):
    """True if the goddess gauge shows TOUCH!!: only then a tap uses her (a full blue gauge in cooldown does not)."""
    (white_t, dark_t), band = touch_template()
    white, dark = touch_masks(frame[band])
    shifts = range(-TOUCH_SHIFT, TOUCH_SHIFT + 1)
    # both features: a full gauge has no dark outline, an empty one no white letters
    return max(min(np.roll(white, (dy, dx), (0, 1))[white_t].mean(), np.roll(dark, (dy, dx), (0, 1))[dark_t].mean())
               for dy in shifts for dx in shifts) >= TOUCH_MIN_SCORE


def read_gauges(frame):
    """(goddess ready, lord ready): TOUCH!! text on the goddess gauge, red end of the lord gauge."""
    lord = cv2.cvtColor(frame[LORD_GAUGE_END], cv2.COLOR_BGR2HSV)
    lord_red = (lord[..., 0] <= 12) & (lord[..., 1] > 150) & (lord[..., 2] > 150)
    return touch_shown(frame), lord_red.mean() > 0.5


def read_blocks(frame, block0_right=BLOCK0_RIGHT):
    """Border colors of block0, block1, ... (right to left); 's' = round special block, '?' = unreadable, '.' = empty."""
    hsv = cv2.cvtColor(frame[BORDER_BAND], cv2.COLOR_BGR2HSV).astype(int)
    score = hsv[..., 1] * hsv[..., 2] * (hsv[..., 2] >= 120)  # skip the dark saturated shadow under the border
    h, s, v = hsv[score.argmax(axis=0), np.arange(hsv.shape[1])].T
    corner_v = hsv[CORNER_ROW, :, 2]
    white = ((hsv[..., 1] < 60) & (hsv[..., 2] > 200)).any(axis=0)  # white dashes of round special blocks
    columns = [next((c[0] for c, (lo, hi) in BORDER_HUES.items() if lo <= hh <= hi), ".") if ss >= 90 and vv >= 120
               else "w" if ww else "." for hh, ss, vv, ww in zip(h, s, v, white)]
    line = "".join(columns)
    x0 = BORDER_BAND[1].start
    blocks, right = [], block0_right - x0 + 1
    for m in reversed(list(re.finditer(r"[^.]+(?:\.{1,%d}[^.]+)*" % (MIN_SEAM - 1), line))):
        a, b = m.span()
        n = round((b - a + 14) / BLOCK_PITCH)  # merged/glowing neighbours form one piece n blocks wide
        if n == 0 or b - a < 12:  # particles
            continue
        # a whole blank slot: empty if nothing is right of it, else a white-glowing or vanished block
        blocks += ["?" if blocks else "."] * round((right - b) / BLOCK_PITCH)
        right = a
        for k in reversed(range(n)):
            pa, pb = a + (b - a) * k // n, a + (b - a) * (k + 1) // n
            part = line[pa:pb].replace(".", "").replace("w", "")
            if len(part) >= SQUARE_FILL * BLOCK_WIDTH:
                blocks.append(Counter(part).most_common(1)[0][0])
                continue
            # dashed or glowing border: round special block if both top corners show the floor
            cx = (pa + pb) // 2
            corners = [corner_v[x] for x in (cx - CORNER_DX, cx + CORNER_DX) if 0 <= x < len(corner_v)]
            blocks.append("s" if max(corners) < DARK_CORNER else "?")
    return "".join(blocks)


def pick_target(blocks, leader):
    """Block index to click, or None when an unreadable '?' decides the answer."""
    # all three white = a freshly merged chain flashing; any block of it fires the whole chain
    if blocks == "???":
        return 0
    # try each '?' as leader and as non-leader; a leader trio (no target) fires from any block
    targets = {next((k for k, c in enumerate(combo) if c != leader), None)
               for combo in product(*[(leader, "x") if c == "?" else c for c in blocks])}
    targets.discard(None)
    if not targets:
        return 0
    return targets.pop() if len(targets) == 1 else None
