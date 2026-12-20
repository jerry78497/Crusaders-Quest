import functools
import json
import time
from pathlib import Path

import cv2
import mss
import numpy as np
import pytesseract

from core import window

POINTS_PATH = Path("data/points.json")
REGIONS_PATH = Path("data/regions.json")
TEMPLATES_DIR = Path("data/img")
SCREENS_DIR = Path("data/screens")
TESSERACT_PATH = r"C:/Program Files/Tesseract-OCR/tesseract.exe"
OCR_SCALE = 3  # upscale the pixel font before OCR
TEMPLATE_THRESHOLD = 0.01  # TM_SQDIFF_NORMED: lower is better
LOADING_BOX = (slice(225, 295), slice(445, 515))  # y, x: center spinner box
LOADING_MIN_GREEN = 200  # spinner frames have ~520 green px, other screens 0
READY_TIMEOUT = 60  # claiming many rewards shows one popup each
MIN_CLICK_GAP = 1.0  # non-battle screens may ignore a click sent too soon after the last

pytesseract.pytesseract.tesseract_cmd = TESSERACT_PATH


@functools.cache
def points():
    with open(POINTS_PATH, encoding="utf-8") as f:
        return json.load(f)


@functools.cache
def regions():
    with open(REGIONS_PATH, encoding="utf-8") as f:
        return json.load(f)


@functools.cache
def template(name):
    """Return (bgr, alpha_mask, region) for a template in data/img."""
    img = cv2.imread(str(TEMPLATES_DIR / f"{name}.png"), cv2.IMREAD_UNCHANGED)
    return cv2.cvtColor(img, cv2.COLOR_BGRA2BGR), cv2.extractChannel(img, 3), regions()[name]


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


def is_loading(frame):
    """True if the green loading spinner shows at screen center."""
    b, g, r = (frame[LOADING_BOX][..., i].astype(int) for i in range(3))
    return int(((g > r + 60) & (g > b + 20)).sum()) > LOADING_MIN_GREEN


def _poll(check, label):
    """Wait MIN_CLICK_GAP, then poll until check(frame) is truthy with no spinner showing; return (result, frame)."""
    from core import input as inp  # local import: core.input imports this module
    inp.wait(MIN_CLICK_GAP)
    deadline = time.time() + READY_TIMEOUT
    while time.time() < deadline:
        frame = grab()
        result = not is_loading(frame) and check(frame)
        if result:
            return result, frame
        time.sleep(0.1)
    raise TimeoutError(f"{label} not ready after {READY_TIMEOUT}s")


def wait_ready(*names):
    """Wait until every named point hits with no spinner showing; return that frame."""
    return _poll(lambda frame: match(frame, *names), f"wait_ready {names}")[1]


def wait_any(*names):
    """Wait until any named point hits with no spinner showing; return the first name that hits."""
    return _poll(lambda frame: next((n for n in names if match(frame, n)), None), f"wait_any {names}")[0]


def locate_template(frame, name, blur=False):
    """Return the (x, y) center of the template inside its region on frame, or None if it is not there.

    blur=True compares 3x3-blurred images: scaled pixel text shifts by half a pixel between screen positions."""
    tmpl, mask, r = template(name)
    roi = frame[r["y"]:r["y"] + r["h"], r["x"]:r["x"] + r["w"]]
    if blur:
        roi, tmpl = cv2.GaussianBlur(roi, (3, 3), 0), cv2.GaussianBlur(tmpl, (3, 3), 0)
    result = cv2.matchTemplate(roi, tmpl, cv2.TM_SQDIFF_NORMED, mask=mask)
    min_val, _, min_loc, _ = cv2.minMaxLoc(result)
    if min_val >= TEMPLATE_THRESHOLD:
        return None
    x, y = min_loc[0] + r["x"], min_loc[1] + r["y"]
    print(f"found {name} score={min_val:.4f} at ({x}, {y})")
    return x + tmpl.shape[1] // 2, y + tmpl.shape[0] // 2


def find_template(frame, name):
    """True if the template appears inside its region on frame."""
    return locate_template(frame, name) is not None


def read_text(frame, region_name, lang="chi_tra", config="--psm 6", threshold=None):
    """OCR the named region from regions.json; return its text with all whitespace removed.

    threshold keeps only grey levels below it, e.g. to drop a lighter text shadow."""
    r = regions()[region_name]
    roi = frame[r["y"]:r["y"] + r["h"], r["x"]:r["x"] + r["w"]]
    roi = cv2.resize(roi, None, fx=OCR_SCALE, fy=OCR_SCALE, interpolation=cv2.INTER_CUBIC)
    if threshold:
        roi = cv2.threshold(cv2.cvtColor(roi, cv2.COLOR_BGR2GRAY), threshold, 255, cv2.THRESH_BINARY)[1]
    return "".join(pytesseract.image_to_string(roi, lang=lang, config=config).split())
