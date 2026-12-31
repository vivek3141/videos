"""Typeset the film's own TeX snippets using the LaTeX and AMS fonts.

The nominal em is 120 pixels. Objects choose a display size in ink.py.
Only the renderer supplies snippets. No script text is read from a document.
"""
from functools import lru_cache
from hashlib import sha256
import os
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory, NamedTemporaryFile

from PIL import Image, ImageOps


PREAMBLE = r"""\documentclass[10pt,border=1pt,multi=shot]{standalone}
\usepackage{amsmath,amssymb}
\newenvironment{shot}{}{}
\begin{document}
"""
DPI = '867.24'  # 120 * 72.27 TeX points per inch / 10 points
CACHE = Path(os.getenv('BSD_TEX_CACHE', Path.home()/'.cache'/'bsd-film'/'tex'))


def _source(text, plain):
    if plain:
        return text
    return '$' + text + '$'


def _path(body):
    key = sha256((PREAMBLE + DPI + body).encode()).hexdigest()
    return CACHE / (key + '.png')


def prepare(items):
    """Compile cache misses together, one standalone box per PDF page."""
    pending = {}
    for s, plain in items:
        body = _source(str(s), plain)
        dest = _path(body)
        if not dest.is_file():
            pending[dest] = body
    if not pending:
        return
    CACHE.mkdir(exist_ok=True, parents=True)
    with TemporaryDirectory() as tmp:
        root = Path(tmp)
        pages = ''.join(r'\begin{shot}' + body + r'\end{shot}' + '\n'
                        for body in pending.values())
        (root/'labels.tex').write_text(PREAMBLE + pages + r'\end{document}', encoding='utf-8')
        result = subprocess.run(['pdflatex', '-no-shell-escape', '-halt-on-error',
                                 '-interaction=nonstopmode', 'labels.tex'],
                                cwd=root, capture_output=True, text=True)
        if result.returncode:
            raise RuntimeError('Could not typeset the film labels\n' + result.stdout[-1200:])
        subprocess.run(['pdftocairo', '-gray', '-png', '-r', DPI, 'labels.pdf', 'glyph'],
                       cwd=root, check=True)
        files = sorted(root.glob('glyph-*.png'), key=lambda p: int(p.stem.split('-')[-1]))
        for (dest, body), path in zip(pending.items(), files, strict=True):
            with Image.open(path) as page:
                mask = ImageOps.invert(page.convert('L'))
                bounds = mask.getbbox()
                if not bounds:
                    raise ValueError(f'Empty LaTeX box for {body!r}')
                with NamedTemporaryFile(dir=CACHE, delete=False) as f:
                    mask.crop(bounds).save(f, format='PNG')
                Path(f.name).replace(dest)


@lru_cache(maxsize=2048)
def glyphs(text, plain=False):
    path = _path(_source(text, plain))
    if not path.is_file():
        prepare([(text, plain)])
    with Image.open(path) as mask:
        return mask.copy()
