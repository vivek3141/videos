"""Measure clearance between specific LaTeX headings and the artwork below.

Use this in addition to check_layout.py. A label can be perfectly clear
of other text and nearly touch an axis tip. Sample at half HD resolution
with the text suppressed to measure the underlying drawing independently.
"""
from importlib import import_module
from unittest.mock import patch

import numpy as np
from PIL import Image

import ink


# Sequence, beat, pose, exact heading, minimum clear distance at 1080p.
EQ = 'y^2=x^3-4x+1'
CHECKS = [
    ('opening', 1, .548, EQ, 34),
    ('curves', 5, .831, 'Ax^2+Bxy+Cy^2+Dx+Ey+F=0', 64),
    ('curves', 9, .748, EQ, 52),
    ('curves', 10, .980, EQ, 52),
    ('chord', 0, .750, EQ, 52),
    ('chord', 1, .530, 'y=1', 48),
    ('chord', 2, .736, EQ, 52),
    ('chord', 3, .440, EQ, 52),
    ('chord', 7, .562, r'\bigl(P+P\bigr)+Q', 46),
    ('chord', 8, .562, EQ, 52),
    ('chord', 9, .021, EQ, 52),
    ('grid', 0, .840, 'y^2=x^3-x', 50),
    ('grid', 3, .890, 'y^2=x^3-x+1', 50),
    ('grid', 7, .470, EQ, 50),
    ('analysis_plot', 0, .201, 'p=5', 45),
    ('analysis_plot', 7, .330, EQ, 48),
    ('proof', 2, .500, EQ, 54),
]


def clearance(name, beat, pose, heading):
    draw = import_module(name).draw
    image, context = ink.canvas(960)
    bounds = []

    def measure(c, s, p, size, color, alpha, align, plain):
        if not str(s).strip():
            return 0, 0
        w, h = (d*size/120 for d in ink._glyphs(str(s), plain).size)
        if c is context and alpha > .4 and s == heading:
            left = p[0] - w*{'center': .5, 'left': 0, 'right': 1}[align]
            x, y = c.user_to_device(left, p[1]-h/2)
            right, bottom = c.user_to_device(left+w, p[1]+h/2)
            bounds.append((x, y, right, bottom))
        return w, h

    with patch.object(ink, '_draw_text', measure):
        draw(context, beat, pose)
    if not bounds:
        raise ValueError(f'Check the pose for {name}[{beat}] and {heading}')
    image.flush()
    frame = Image.frombytes('RGB', (960, 540), bytes(image.get_data()), 'raw', 'BGRX')
    light = np.asarray(frame.convert('L'))
    gaps = []
    for x, y, right, bottom in bounds:
        # Include the lettering itself to catch objects drawn through it.
        start = max(0, int(y))
        area = light[start:, max(0, int(x)-6):int(right)+7]
        hits = np.flatnonzero((area > 32).any(axis=1))
        gaps.append(round(2*(start+hits[0]-bottom)) if len(hits) else float('inf'))
    return min(gaps)


if __name__ == '__main__':
    failed = False
    for name, beat, pose, heading, minimum in CHECKS:
        gap = clearance(name, beat, pose, heading)
        print(f'{name}[{beat}] at {pose:.3f}   {gap} px   {heading}')
        failed |= gap < minimum
    raise SystemExit(int(failed))
