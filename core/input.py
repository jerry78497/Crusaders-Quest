import functools
import json
import random
import time
from pathlib import Path

import win32api
import win32con
import win32gui

from core import window

COORDS_PATH = Path("data/coords.json")
JITTER = 5  # px of random offset per click
DRAG_STEPS = 50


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


def click(name):
    """Background-click the named coordinate from coords.json."""
    x, y = int(_jitter(coords()[name]["x"])), int(_jitter(coords()[name]["y"]))
    _send(win32con.WM_LBUTTONDOWN, win32con.MK_LBUTTON, x, y)
    _send(win32con.WM_LBUTTONUP, 0, x, y)
    print(f"click {name} at ({x}, {y})", end='\r')


def click_xy(x, y):
    """Background-click a client coordinate with a short human-like press."""
    x, y = _jitter(x), _jitter(y)
    _send(win32con.WM_LBUTTONDOWN, win32con.MK_LBUTTON, x, y)
    time.sleep(random.uniform(0.05, 0.1))
    _send(win32con.WM_LBUTTONUP, 0, x, y)
    print(f"click ({int(x)}, {int(y)})", end='\r')


def press(x, y):
    _send(win32con.WM_LBUTTONDOWN, win32con.MK_LBUTTON, x, y)


def release(x, y):
    _send(win32con.WM_LBUTTONUP, 0, x, y)


def drag(x1, y1, x2, y2, duration):
    """Background-drag from (x1, y1) to (x2, y2) over duration seconds."""
    press(x1, y1)
    time.sleep(0.05)
    for i in range(DRAG_STEPS + 1):
        xi = x1 + (x2 - x1) * i / DRAG_STEPS
        yi = y1 + (y2 - y1) * i / DRAG_STEPS
        _send(win32con.WM_MOUSEMOVE, win32con.MK_LBUTTON, xi, yi)
        time.sleep(duration / DRAG_STEPS)
    release(x2, y2)
    print(f"drag ({x1},{y1}) -> ({x2},{y2})")
