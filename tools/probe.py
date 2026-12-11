"""Check points against a screen.

python -m tools.probe                  all points, live screen
python -m tools.probe home             all points, data/screens/home.png
python -m tools.probe home --hit       only points that hit
python -m tools.probe home --xy 120,45 color at one coordinate
"""
import argparse

from core import vision, window


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("screen", nargs="?", help="screenshot name in data/screens; omit for live")
    parser.add_argument("--hit", action="store_true", help="list only points that hit")
    parser.add_argument("--xy", help="print the color at x,y instead of checking points")
    args = parser.parse_args()

    if args.screen:
        frame = vision.load(args.screen)
    else:
        window.attach()
        frame = vision.grab()

    if args.xy:
        x, y = map(int, args.xy.split(","))
        print(f"({x}, {y}) rgb={list(vision.color(frame, x, y))}")
    else:
        for name, point in vision.points().items():
            score = vision.similarity(frame, point)
            hit = score > point["tolerance"]
            if args.hit and not hit:
                continue
            actual = list(vision.color(frame, point["x"], point["y"]))
            print(f"{'HIT ' if hit else '    '} {name:40s} {score:.3f}/{point['tolerance']}  "
                  f"actual={actual} target={point['target_rgb']}  {point.get('comment', '')}")
