"""Record manual clicks on Vysor: python -m tools.trace   (Ctrl+C stops)

Each left click on the client area saves NNN.png (clean), NNN_mark.png (crosshair)
and a row n,x,y,dt in trace.csv (dt = seconds since the previous click).
"""
import csv
import time

import cv2
import win32api
import win32con
import win32gui

from core import input as inp
from core import vision, window

POLL = 0.01  # s; a tap holds the button far longer than 10 ms, so none is missed


def client_xy():
    """Return the cursor in client coordinates, or None if it is not on Vysor's client area."""
    cx, cy = win32api.GetCursorPos()
    # another window on top of Vysor's area must not count
    if win32gui.GetAncestor(win32gui.WindowFromPoint((cx, cy)), win32con.GA_ROOT) != window.hwnd:
        return None
    left, top, width, height = window.client_rect(window.hwnd)
    x, y = cx - left, cy - top
    return (x, y) if 0 <= x < width and 0 <= y < height else None


if __name__ == "__main__":
    window.attach()
    out_dir = inp.RUNS_DIR / time.strftime("trace-%Y%m%d-%H%M%S")
    out_dir.mkdir(parents=True)
    print(f"Tracing clicks to {out_dir}  (Ctrl+C stops)")
    n, last_time, was_down = 0, None, False
    with open(out_dir / "trace.csv", "w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["n", "x", "y", "dt"])
        try:
            while True:
                down = win32api.GetAsyncKeyState(win32con.VK_LBUTTON) < 0
                xy = client_xy() if down and not was_down else None
                was_down = down
                if xy is None:
                    time.sleep(POLL)
                    continue
                # grab at press time: the frame shows the screen being clicked, before the game reacts
                frame = vision.grab()
                now = time.perf_counter()
                n += 1
                dt = "" if last_time is None else f"{now - last_time:.2f}"
                last_time = now
                cv2.imwrite(str(out_dir / f"{n:03d}.png"), frame)
                inp.mark_frame(frame, [xy])
                cv2.imwrite(str(out_dir / f"{n:03d}_mark.png"), frame)
                writer.writerow([n, *xy, dt])
                f.flush()
                print(f"{n:03d}  ({xy[0]}, {xy[1]})  dt={dt or '-'}")
        except KeyboardInterrupt:
            print(f"Stopped: {n} clicks in {out_dir}")
