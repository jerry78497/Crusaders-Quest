"""Mark positions on Vysor without clicking: python -m tools.show <name|x,y> [...]   (Enter closes)"""
import sys

from core import input as inp
from core import overlay, window


if __name__ == "__main__":
    coords = inp.coords()
    xys = []
    for arg in sys.argv[1:]:
        if arg not in coords and "," not in arg:
            raise SystemExit(f"unknown coord name: {arg} (not in {inp.COORDS_PATH})")
        x, y = (coords[arg]["x"], coords[arg]["y"]) if arg in coords else map(int, arg.split(","))
        print(f"{arg}: ({x}, {y})")
        xys.append((x, y))
    window.attach()
    overlay.mark(xys)
    input("Enter to close: ")
