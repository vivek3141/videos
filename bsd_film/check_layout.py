"""Sample the animated label bounds, including intermediate poses.

    python bsd_film/check_layout.py
    python bsd_film/check_layout.py chord grid --samples 121

This checks text against other text and the four outer edges. Inspect the
footage separately for line crossings, marker placement and visual balance.
"""
from argparse import ArgumentParser
from collections import defaultdict
from importlib import import_module
from itertools import combinations
import json
from pathlib import Path
from unittest.mock import patch

import cairocffi as cairo
import ink

TIMING = json.loads(Path(__file__).with_name('timing.json').read_text())
WIDTH, HEIGHT = 1920, 1080
MARGIN, GAP = 22, 4


def bounds(items):
    def measure(c, s, p, size, color, a, align, plain):
        s = str(s)
        if not s.strip():
            return 0., 0.
        w, h = (v * size / 120 for v in ink._glyphs(s, plain).size)
        if a < .38 or size < 12:
            return w, h
        x = p[0] - {'center': .5, 'left': 0, 'right': 1}[align] * w
        y = p[1] - h / 2
        x0, y0, x1, y1 = c.clip_extents()
        if x + w < x0 or x > x1 or y + h < y0 or y > y1:
            return w, h
        xs, ys = zip(*(c.user_to_device(u, v)
                       for u in (x, x + w) for v in (y, y + h)))
        items.append((min(xs), min(ys), max(xs), max(ys), s, a))
        return w, h
    return measure


def conflicts(items):
    for x, y, right, bottom, s, _ in items:
        if min(x, y, WIDTH - right, HEIGHT - bottom) < MARGIN:
            yield 'edge', s
    for first, second in combinations(items, 2):
        x, y, r, b, s, a = first
        u, v, p, q, t, alpha = second
        if min(r, p) + GAP <= max(x, u) or min(b, q) + GAP <= max(y, v):
            continue
        # A continuing label can be present on both sides of a dissolve.
        if s == t and max(abs(x-u), abs(y-v), abs(r-p), abs(b-q)) < 1:
            continue
        if a * alpha > .216:
            yield s, t


def inspect(name, count):
    draw = import_module(name).draw
    results = defaultdict(list)
    items = []
    with patch.object(ink, '_draw_text', bounds(items)):
        for i, frames in enumerate(TIMING[name]):
            for j in range(count):
                items.clear()
                phase = round(j * (frames - 1) / (count - 1)) / (frames - 1)
                surface = cairo.RecordingSurface(cairo.CONTENT_COLOR_ALPHA,
                                                 (0, 0, WIDTH, HEIGHT))
                draw(cairo.Context(surface), i, phase)
                for a, b in conflicts(items):
                    results[i, a, b].append(phase)
                surface.finish()
    for (i, a, b), phases in results.items():
        print(f'{name}[{i}] {min(phases):.3f}–{max(phases):.3f}   {a} / {b}')
    print(f'{name}   {len(TIMING[name]) * count} poses   {len(results)} flags', flush=True)
    return len(results)


if __name__ == '__main__':
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('modules', nargs='*')
    parser.add_argument('--samples', type=int, default=61)
    args = parser.parse_args()
    if args.samples < 2:
        parser.error('Use at least two samples per beat')
    names = args.modules or list(TIMING)
    if set(names) - TIMING.keys():
        parser.error('Available modules are ' + ', '.join(TIMING))
    raise SystemExit(int(sum(inspect(n, args.samples) for n in names) > 0))
