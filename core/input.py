import functools
import itertools
import json
import random
import time
from pathlib import Path

import cv2
import win32api
import win32con
import win32gui

from core import overlay, vision, window

COORDS_PATH = Path("data/coords.json")
RUNS_DIR = Path("runs")
JITTER = 5  # px of random offset per click
DRAG_STEPS = 50
RETRY_AFTER = 3.0  # s without a reaction before click_until clicks again; panels open within ~1 s
RETRY_TRIES = 8  # covers the ~10 s town settle with margin
COUNT_READS = 3  # a correct 5 once read as empty (2026-12-29); a wrong count still fails every read
MARK_STYLE = [((0, 0, 0), 5), ((255, 0, 255), 2)]  # black outline, then magenta: visible on any button color

modes = set()  # subset of {"record", "step", "show"}; set by main.py from CLI flags
_run_dir = None
_count = 0


@functools.cache
def coords():
    with open(COORDS_PATH, encoding="utf-8") as f:
        return json.load(f)


def _send(msg, wparam, x, y):
    if window.hwnd is None:
        raise RuntimeError("window.attach() must run before sending input")
    win32gui.SendMessage(window.hwnd, msg, wparam, win32api.MAKELONG(int(x), int(y)))


def _jitter(v):
    return v + random.uniform(-JITTER, JITTER)


def wait(seconds):
    """Sleep seconds; show mode counts down on Vysor (sub-second waits stay silent)."""
    if "show" in modes and seconds >= 1:
        overlay.countdown(seconds)
    else:
        time.sleep(seconds)


def mark_frame(frame, xys):
    """Draw a crosshair at each (x, y) on frame in place."""
    for (x, y), (color, thickness) in itertools.product(xys, MARK_STYLE):
        cv2.drawMarker(frame, (int(x), int(y)), color, cv2.MARKER_CROSS, 24, thickness)


def save_frame(prefix, frame):
    """Save frame to runs/<prefix>-<time>.png for later debugging; return the path."""
    path = RUNS_DIR / time.strftime(f"{prefix}-%Y%m%d-%H%M%S.png")
    path.parent.mkdir(exist_ok=True)
    cv2.imwrite(str(path), frame)
    return path


def _checkpoint(label, *xys):
    """Before a click: record/step save a marked screenshot, show rings the spot, step waits for Enter/s/q."""
    global _run_dir, _count
    if not modes:
        return True
    _count += 1
    # grab before the overlay ring appears so the screenshot stays clean
    if modes & {"record", "step"}:
        if _run_dir is None:
            _run_dir = RUNS_DIR / time.strftime("%Y%m%d-%H%M%S")
            _run_dir.mkdir(parents=True)
        frame = vision.grab()
        mark_frame(frame, xys)
        cv2.imwrite(str(_run_dir / f"{_count:03d}_{label}.png"), frame)
    if "show" in modes:
        overlay.mark(xys)  # no delay: the ring stays up through the step prompt or the next countdown
    answer = input(f"[{_count:03d} {label}] Enter=send  s=skip  q=quit: ").strip().lower() if "step" in modes else ""
    if "show" in modes and "step" in modes:
        overlay.clear()
    if answer == "q":
        raise SystemExit(f"quit at step {_count:03d} {label}")
    if answer == "s":
        print(f"skipped {label}")
        return False
    return True


def click(name, dx=0):
    """Background-click the named coordinate from coords.json, shifted dx px right."""
    x, y = int(_jitter(coords()[name]["x"] + dx)), int(_jitter(coords()[name]["y"]))
    if not _checkpoint(name, (x, y)):
        return
    _send(win32con.WM_LBUTTONDOWN, win32con.MK_LBUTTON, x, y)
    _send(win32con.WM_LBUTTONUP, 0, x, y)
    print(f"click {name} at ({x}, {y})", end='\r')


def click_until(name, *ready):
    """Click name until every ready point hits; return that frame. For town buttons, which ignore clicks for ~10 s after returning to town."""
    vision.wait_ready()  # click gap + no spinner: a click lost to loading would pass the spinner check below
    for _ in range(RETRY_TRIES):
        click(name)
        try:
            return vision.wait_ready(*ready, timeout=RETRY_AFTER)
        except TimeoutError:
            # a spinner means the click took: clicking again would land on the next screen
            if vision.is_loading(vision.grab()):
                return vision.wait_ready(*ready)
            print(f"{name} 沒反應，再點一次")
    raise TimeoutError(f"{name} 點了 {RETRY_TRIES} 次，{ready} 都沒出現")


def set_count(name, count):
    """In a dialog that opens at 1: click <name>_plus up to count, then check the number shown in region <name>_count."""
    for _ in range(count - 1):
        click(f"{name}_plus")
        wait(vision.MIN_CLICK_GAP)
    # a dropped click or too little of the resource would set a smaller number without any error
    for _ in range(COUNT_READS):
        frame = vision.grab()
        shown = vision.read_text(frame, f"{name}_count", "eng", vision.DIGITS_CONFIG)
        if shown == str(count):
            return
        print(f"{name} 次數讀到 {shown!r}，應為 {count}，截圖 {save_frame('count_misread', frame)}")
        wait(vision.MIN_CLICK_GAP)
    raise RuntimeError(f"{name} 次數要 {count}，畫面是 {shown!r}（資源不夠或點擊被吞）")


def click_xy(x, y):
    """Background-click a client coordinate with a short human-like press."""
    x, y = _jitter(x), _jitter(y)
    if not _checkpoint(f"xy_{int(x)}_{int(y)}", (x, y)):
        return
    _send(win32con.WM_LBUTTONDOWN, win32con.MK_LBUTTON, x, y)
    time.sleep(random.uniform(0.05, 0.1))
    _send(win32con.WM_LBUTTONUP, 0, x, y)
    print(f"click ({int(x)}, {int(y)})", end='\r')


def press(x, y):
    _send(win32con.WM_LBUTTONDOWN, win32con.MK_LBUTTON, x, y)


def release(x, y):
    _send(win32con.WM_LBUTTONUP, 0, x, y)


def drag(x1, y1, x2, y2, duration, hold=0.0, press_hold=0.05):
    """Background-drag from (x1, y1) to (x2, y2) over duration seconds: wait press_hold before moving, hold before release (kills list inertia)."""
    if not _checkpoint("drag", (x1, y1), (x2, y2)):
        return
    press(x1, y1)
    time.sleep(press_hold)
    for i in range(DRAG_STEPS + 1):
        xi = x1 + (x2 - x1) * i / DRAG_STEPS
        yi = y1 + (y2 - y1) * i / DRAG_STEPS
        _send(win32con.WM_MOUSEMOVE, win32con.MK_LBUTTON, xi, yi)
        time.sleep(duration / DRAG_STEPS)
    time.sleep(hold)
    release(x2, y2)
    print(f"drag ({x1},{y1}) -> ({x2},{y2})")
