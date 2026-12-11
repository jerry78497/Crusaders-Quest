"""Transparent, click-through, topmost window over the Vysor client area for drawing markers."""
import itertools
import math
import queue
import threading
import time
import tkinter as tk

import win32con
import win32gui

from core import window

KEY_COLOR = "#010203"  # pixels in this color become transparent
RADIUS = 22
RING_STYLE = [("black", 6), ("magenta", 3)]  # black outline, then magenta: visible on any button color
POLL_MS = 30
COUNTDOWN_MARGIN = 16  # px from the top-right corner of the client area

_commands = queue.Queue()
_ready = threading.Event()


def _run():
    left, top, width, height = window.client_rect(window.hwnd)
    root = tk.Tk()
    root.overrideredirect(True)
    root.geometry(f"{width}x{height}+{left}+{top}")
    root.attributes("-topmost", True)
    root.attributes("-transparentcolor", KEY_COLOR)
    canvas = tk.Canvas(root, bg=KEY_COLOR, highlightthickness=0)
    canvas.pack(fill="both", expand=True)

    # WS_EX_TRANSPARENT lets clicks fall through even on drawn pixels
    root.update_idletasks()
    hwnd = win32gui.GetParent(root.winfo_id())
    ex_style = win32gui.GetWindowLong(hwnd, win32con.GWL_EXSTYLE)
    win32gui.SetWindowLong(hwnd, win32con.GWL_EXSTYLE, ex_style | win32con.WS_EX_LAYERED
        | win32con.WS_EX_TRANSPARENT | win32con.WS_EX_TOOLWINDOW | win32con.WS_EX_NOACTIVATE)

    def poll():
        while not _commands.empty():
            command, xys = _commands.get()
            if command == "mark":
                canvas.delete("mark")
                for (x, y), (color, thickness) in itertools.product(xys, RING_STYLE):
                    canvas.create_oval(x - RADIUS, y - RADIUS, x + RADIUS, y + RADIUS, outline=color, width=thickness,
                                       tags="mark")
            elif command == "text":
                canvas.delete("countdown")  # countdown ticks must not erase the rings
                canvas.create_text(width - COUNTDOWN_MARGIN, COUNTDOWN_MARGIN, text=xys, anchor="ne",
                                   fill="yellow", font=("Arial", 28, "bold"), tags="countdown")
            elif command == "clear":
                canvas.delete("all")
                canvas.update_idletasks()  # repaint now so the caller's next screen grab is clean
                xys.set()
        root.after(POLL_MS, poll)

    poll()
    _ready.set()
    root.mainloop()


def _ensure_started():
    if _ready.is_set():
        return
    if window.hwnd is None:
        raise RuntimeError("window.attach() must run before using the overlay")
    # daemon: esc's os._exit and normal exit must not wait for the tk loop
    threading.Thread(target=_run, daemon=True).start()
    _ready.wait()


def mark(xys):
    """Draw a ring at each client (x, y) until the next command."""
    _ensure_started()
    _commands.put(("mark", [(int(x), int(y)) for x, y in xys]))


def clear():
    """Erase everything and block until the overlay has repainted."""
    _ensure_started()
    done = threading.Event()
    _commands.put(("clear", done))
    done.wait()


def countdown(seconds):
    """Wait exactly seconds while showing the remaining whole seconds in the top-right corner."""
    _ensure_started()
    end = time.monotonic() + seconds
    while (remaining := end - time.monotonic()) > 0:
        shown = math.ceil(remaining)
        _commands.put(("text", str(shown)))
        time.sleep(remaining - (shown - 1))  # until the displayed number goes stale
    clear()
