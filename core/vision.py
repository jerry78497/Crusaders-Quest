import functools
import json
from pathlib import Path

import cv2
import mss
import numpy as np

from core import window

POINTS_PATH = Path("data/points.json")
REGIONS_PATH = Path("data/regions.json")
TEMPLATES_DIR = Path("data/img")
SCREENS_DIR = Path("data/screens")
TEMPLATE_THRESHOLD = 0.01  # TM_SQDIFF_NORMED: lower is better


@functools.cache
def points():
    with open(POINTS_PATH, encoding="utf-8") as f:
        return json.load(f)


@functools.cache
def template(name):
    """Return (bgr, alpha_mask, region) for a template in data/img."""
    img = cv2.imread(str(TEMPLATES_DIR / f"{name}.png"), cv2.IMREAD_UNCHANGED)
    with open(REGIONS_PATH, encoding="utf-8") as f:
        region = json.load(f)[name]
    return cv2.cvtColor(img, cv2.COLOR_BGRA2BGR), cv2.extractChannel(img, 3), region


def grab():
    """Capture the Vysor client area as a BGR frame in client coordinates."""
    left, top, width, height = window.client_rect(window.hwnd)
    with mss.mss() as sct:
        img = np.array(sct.grab({"left": left, "top": top, "width": width, "height": height}))
    return cv2.cvtColor(img, cv2.COLOR_BGRA2BGR)


def load(screen_name):
    """Load a saved screenshot from data/screens as a BGR frame."""
    path = SCREENS_DIR / f"{screen_name}.png"
    frame = cv2.imread(str(path))
    if frame is None:
        raise FileNotFoundError(path)
    return frame


def color(frame, x, y):
    """Return the (r, g, b) at client coordinate (x, y)."""
    b, g, r = frame[y, x]
    return int(r), int(g), int(b)


def similarity(frame, point):
    """Mean per-channel similarity (0~1) between the pixel and point's target_rgb."""
    diff = np.abs(np.array(color(frame, point["x"], point["y"])) - np.array(point["target_rgb"]))
    return float(np.mean(1 - diff / 255))


def hit(frame, point):
    return similarity(frame, point) > point["tolerance"]


def match(frame, *names):
    """True if every named point in points.json hits on frame."""
    return all(hit(frame, points()[name]) for name in names)


def see(*names):
    """Grab the live screen once and check that every named point hits."""
    return match(grab(), *names)


def find_template(frame, name):
    """True if the template appears inside its region on frame."""
    tmpl, mask, r = template(name)
    roi = frame[r["y"]:r["y"] + r["h"], r["x"]:r["x"] + r["w"]]
    result = cv2.matchTemplate(roi, tmpl, cv2.TM_SQDIFF_NORMED, mask=mask)
    min_val, _, min_loc, _ = cv2.minMaxLoc(result)
    if min_val < TEMPLATE_THRESHOLD:
        print(f"found {name} score={min_val:.4f} at ({min_loc[0] + r['x']}, {min_loc[1] + r['y']})")
        return True
    return False
