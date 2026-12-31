"""Render the continuous Birch and Swinnerton-Dyer film.

    python bsd.py movies
    python bsd.py movies chord grid --width 1280 --step 2
    python bsd.py frames --stills

Run with --help for the other options. The prior ManimGL production remains
in bsd_manim.py. This cut uses parametric geometry on a Cairo canvas.
"""
from argparse import ArgumentParser
from importlib import import_module
import json
from pathlib import Path
import sys

BASE = Path(__file__).resolve().parent / "bsd_film"
SCENES_IN_ORDER = tuple(json.loads((BASE / "timing.json").read_text()))


def main():
    ap = ArgumentParser(description=__doc__)
    ap.add_argument("out", type=Path, help="destination for MP4 or PNG files")
    ap.add_argument("names", nargs="*", help=" ".join(SCENES_IN_ORDER))
    ap.add_argument("--width", type=int, default=1920, help="16:9, in pixels")
    ap.add_argument("--step", type=int, default=1, help="draw every Nth tick at 30 Hz")
    ap.add_argument("--stills", action="store_true", help="render recording illustrations")
    ap.add_argument("--timing", type=Path, default=BASE / "timing.json")
    ap.add_argument("--figures", type=Path, default=BASE / "figures.json")
    args = ap.parse_args()
    if args.width < 32 or args.width % 32 or not 1 <= args.step <= 30:
        ap.error("width must be a positive multiple of 32 and step must be 1–30")
    names = args.names or list(SCENES_IN_ORDER)
    for name in names:
        if name not in SCENES_IN_ORDER:
            ap.error(f"unknown shot sequence {name!r}")
    timings = json.loads(args.timing.read_text())
    figures = json.loads(args.figures.read_text())
    sys.path.insert(0, str(BASE))
    from ink import png
    from render import render

    args.out.mkdir(parents=True, exist_ok=True)
    for name in names:
        if args.stills:
            draw = import_module(name).draw
            for idx, phase in figures[name].items():
                png(draw, int(idx), phase, args.out / f"{name}{idx}.png", args.width)
        else:
            render(name, timings[name], args.out, args.width, step=args.step)


if __name__ == "__main__":
    main()
