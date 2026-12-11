"""Save a screenshot of the Vysor client area: python -m tools.snap <name>"""
import sys

import cv2

from core import vision, window


if __name__ == "__main__":
    name = sys.argv[1] if len(sys.argv) > 1 else "snap"
    window.attach()
    frame = vision.grab()
    vision.SCREENS_DIR.mkdir(parents=True, exist_ok=True)
    out = vision.SCREENS_DIR / f"{name}.png"
    cv2.imwrite(str(out), frame)
    print(f"Saved {out} ({frame.shape[1]}x{frame.shape[0]})")
