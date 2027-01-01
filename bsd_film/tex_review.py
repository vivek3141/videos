"""Build a review MKV with switchable, pre-typeset LaTeX captions.

    python bsd_film/tex_review.py export

Inputs: BSD-Reel.mp4 (1920×1080, 30 fps) and BSD-Review.srt in export/.
Uses pdfLaTeX, Latin Modern, pdftocairo, FFmpeg, NumPy and Pillow.
The original video and any audio streams are copied without re-encoding.
"""
from argparse import ArgumentParser
from pathlib import Path
import re
from struct import pack
import subprocess
import sys
from tempfile import TemporaryDirectory

import numpy as np
from PIL import Image, ImageFilter

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from bsd_sync import require, subtitles


# Four pixels per PostScript point. Lock the baseline at y=1044 and keep
# the full line, including ascenders and descenders, inside the lower margin.
WIDTH, HEIGHT = 1920, 1080
TOP, BAND = 988, 80
CLOCK = 90000 // 30
PREAMBLE = r"""\documentclass[10pt]{article}
\usepackage[T1]{fontenc}
\usepackage{lmodern,graphicx,amsmath,amssymb}
\hoffset=-1in
\voffset=-1in
\pagestyle{empty}
\newcommand{\cue}[1]{%
  \setbox0=\hbox{\fontsize{11bp}{13bp}\selectfont\frenchspacing #1}%
  \ifdim\wd0>450bp
    \setbox0=\hbox{\resizebox{450bp}{!}{\box0}}%
  \fi
  \shipout\vbox{\offinterlineskip\vskip\dimexpr14bp-\ht0\relax
    \hbox to\pdfpagewidth{\hss\box0\hss}}}
\begin{document}
\pdfpagewidth=480bp
\pdfpageheight=20bp
"""
# Recognize notation inside otherwise verbatim prose. The conversion is
# a whitelist: never interpolate caption text as arbitrary TeX commands.
SUPERSCRIPTS = dict(zip('⁰¹²³⁴⁵⁶⁷⁸⁹⁻⁺ⁿˢʳ', '0123456789-+nsr'))
SUBSCRIPTS = dict(zip('₀₁₂₃₄₅₆₇₈₉ₚₙₘₓₖᵣᵢ', '0123456789pnmxkri'))
SYMBOLS = {
    '−': '-', '×': r'\times ', '÷': r'\div ', '·': r'\cdot ',
    '≡': r'\equiv ', '±': r'\pm ', '≠': r'\ne ', '≈': r'\approx ',
    '⇒': r'\Rightarrow ', '→': r'\to ', '↔': r'\leftrightarrow ',
    '…': r'\cdots ', 'ℚ': r'\mathbb{Q}', 'ℤ': r'\mathbb{Z}', 'ℝ': r'\mathbb{R}',
    'ℂ': r'\mathbb{C}', '≅': r'\cong ', '∈': r'\in ',
    '≤': r'\le ', '≥': r'\ge ', '∞': r'\infty ', '∏': r'\prod ',
    '∑': r'\sum ', '½': r'\tfrac{1}{2}', '¼': r'\tfrac{1}{4}',
    '¾': r'\tfrac{3}{4}', 'O': r'\mathcal{O}', 'π': r'\pi ',
    'α': r'\alpha ', 'β': r'\beta ', 'γ': r'\gamma ', 'θ': r'\theta ',
}
ESCAPE = {
    **{ch: '\\'+ch for ch in '#$%&_{}'},
    '\\': r'\textbackslash{}', '~': r'\textasciitilde{}', '^': r'\textasciicircum{}',
    '…': r'\ldots{}', '’': "'",
}
SUP = '['+''.join(SUPERSCRIPTS)+']+'
SUB = '['+''.join(SUBSCRIPTS)+']+'
# In prose, a, I and A are generally words. In a clause of the form
# "a = 1" or "a and b" they can also be mathematical variables.
ATOM = (r"(?:\d*(?:ax|bx|mx|by|[mn][PQ]|[A-Za-zℚℤℝℂπθαβγ])|\d+(?:\.\d+)?|[½¼¾∞])"
        rf"(?:{SUP}|{SUB})*")
TERM = rf"(?:√?{ATOM})"
TOKEN = re.compile(
    rf"(?<![\w’'])(?:{TERM}\b|[½¼¾∞])|\d+(?=[⁰¹²³⁴⁵⁶⁷⁸⁹])"
    rf"|(?<= )-(?= )|(?<=[+×] )…|\(mod (?:\d+|p)\)|\|[a-zA-Z]\||log(?= X\b)|[()+,=<>−×÷·≡±≠≈⇒→↔≅∈≤≥∏∑/]|{SUP}|{SUB}")


def math_tex(s):
    s = re.sub(r'\(mod (\d+|p)\)', lambda m: r'\pmod{'+m[1]+'}', s)
    s = re.sub(r'\|([a-zA-Z])\|', lambda m: r'\lvert '+m[1]+r'\rvert ', s)
    s = s.replace('log X', r'\log X')
    s = re.sub(r'√(\d+|.)', lambda m: r'\sqrt{'+m[1]+'}', s)
    for regex, marks, op in [(SUP, SUPERSCRIPTS, '^'), (SUB, SUBSCRIPTS, '_')]:
        def script(m):
            base = '{}' if not m.start() or s[m.start()-1]==' ' else ''
            return base+op+'{'+''.join(marks[c] for c in m[0])+'}'
        s = re.sub(regex, script, s)
    return ''.join(SYMBOLS.get(ch, ch) for ch in s)


def latex(text):
    def literal(s):
        return ''.join(ESCAPE.get(ch, ch) for ch in s)
    # Merge adjacent tokens into one expression so TeX handles relation
    # spacing, the extents of roots, negative signs and paired delimiters.
    pieces, pos, pending = [], 0, []
    def flush():
        nonlocal pos
        while pending and pending[-1][0] == ',':
            pending.pop()
        if pending:
            a, b = pending[0].start(), pending[-1].end()
            expr = text[a:b]
            if expr not in ('(', ')'):
                pieces.extend((literal(text[pos:a]), '$'+math_tex(expr)+'$'))
                pos = b
            pending.clear()
    for m in TOKEN.finditer(text):
        if pending and text[pending[-1].end():m.start()].strip():
            flush()
        if m[0] == 'by' and not (pending and pending[-1][0] in ('+', '−', '=')):
            # In ax + by + c, b and y are variables. Elsewhere, by is prose.
            flush()
            continue
        if m[0] in ('I', 'A', 'a'):
            before = text[:m.start()].rstrip()
            after = text[m.end():].lstrip()
            operators = '=<>+−×÷±≈≡∈≠/'
            if not ((before and before[-1] in operators) or
                    (after and after[0] in operators) or
                    (m[0] == 'a' and (after.startswith(('sub ', 'and b ')) or
                                      before.endswith('this')))):
                flush()
                continue
        if not pending and m[0] == ',':
            continue
        pending.append(m)
    flush()
    return ''.join(pieces)+literal(text[pos:])


def pages(cues, tmp):
    source = PREAMBLE + ''.join(r'\cue{'+latex(text)+'}\n' for _, _, text in cues)
    (tmp/'track.tex').write_text(source+r'\end{document}', encoding='utf-8')
    result = subprocess.run(['pdflatex', '-no-shell-escape', '-halt-on-error',
                    '-interaction=nonstopmode', 'track.tex'], cwd=tmp,
                   stdout=subprocess.PIPE)
    require(not result.returncode, result.stdout.decode(errors='replace')[-1200:])
    log = (tmp/'track.log').read_text(errors='replace')
    require('Missing character:' not in log, 'Missing LaTeX caption glyph')
    subprocess.run(['pdftocairo', '-r', '288', '-png', '-gray', 'track.pdf', 'cue'],
                   cwd=tmp, check=True)
    files = sorted(tmp.glob('cue-*.png'), key=lambda p: int(p.stem.split('-')[-1]))
    require(len(files) == len(cues), 'Wrong LaTeX page count')
    return files


def indexed(page):
    # PGS has a single indexed palette. Allocate 32 levels to a thin
    # antialiased black border and 192 to the antialiased glyph interiors.
    with Image.open(page) as im:
        require(im.size == (WIDTH, BAND), f'Unexpected page size {im.size}')
        ink = im.convert('L').point(lambda v: 255-v)
    bounds = ink.getbbox()
    require(bounds and bounds[0] >= 48 and bounds[2] <= WIDTH-48
            and bounds[1] >= 4 and bounds[3] <= BAND-4, f'Caption outside margin: {page}')
    # A separable 7×7 dilation gives a three-pixel outline.
    border = np.asarray(ink).copy()
    for axis in (0, 1):
        for shift in (1, 2):
            border = np.maximum(border, np.maximum(np.roll(border, shift, axis),
                                                   np.roll(border, -shift, axis)))
    border = Image.fromarray(border).filter(ImageFilter.GaussianBlur(.65))
    glyphs = np.asarray(ink, dtype=np.uint16)
    edge = np.asarray(border, dtype=np.uint16)
    return np.where(glyphs, 32+(glyphs*191+127)//255, (edge*31+127)//255).astype('uint8')


def palette():
    # HDMV palettes store Y, Cr, Cb and opacity. Transparent index zero
    # lets the plot show through everywhere outside the letter outlines.
    entries = bytearray([0, 0])
    for i in range(32):
        entries.extend((i, 16, 128, 128, round(249*i/31)))
    for i in range(192):
        luma = 16 + round(215*i/191)
        entries.extend((32+i, luma, 127, 129, 255))
    return bytes(entries)


def rle(bitmap):
    """HDMV run codes. Two zero bytes terminate every scan line."""
    data = bytearray()
    for row in bitmap:
        ends = np.flatnonzero(row[:-1] != row[1:])+1
        ends = [*ends.tolist(), len(row)]
        x = 0
        for end in ends:
            value, n = int(row[x]), end-x
            x = end
            if value and n <= 2:
                data.append(value)
                if n == 2:
                    data.append(value)
                continue
            flags = 0x80 if value else 0
            if n < 64:
                data.extend((0, flags | n))
            else:
                data.extend((0, flags | 0x40 | (n >> 8), n & 255))
            if value:
                data.append(value)
        data.extend((0, 0))
    return bytes(data)


def display(stream, frame, number, bitmap=None):
    """One independently decodable PGS display set, or an explicit erase."""
    pts = frame*CLOCK

    def segment(kind, data=b''):
        stream.write(pack('>2sIIBH', b'PG', pts, pts, kind, len(data)))
        stream.write(data)

    # 0x50 is 30 fps. Start a fresh epoch at every cue so seeking doesn't
    # depend on a previous palette or bitmap. An empty composition clears it.
    clear = bitmap is None
    pcs = pack('>HHBHBBBB', WIDTH, HEIGHT, 0x50, number, 0 if clear else 0x80,
               0, 0, 0 if clear else 1)
    if not clear:
        pcs += pack('>HBBHH', 0, 0, 0, 0, TOP)
    segment(0x16, pcs)
    segment(0x17, pack('>BBHHHH', 1, 0, 0, TOP, WIDTH, BAND))
    if not clear:
        segment(0x14, palette())
        image = rle(bitmap)
        # Only the first fragment carries object length and dimensions.
        head = (len(image)+4).to_bytes(3, 'big') + pack('>HH', WIDTH, BAND)
        for pos in range(0, len(image), 65000):
            part = image[pos:pos+65000]
            flags = (0x80 if pos == 0 else 0) | (0x40 if pos+len(part) == len(image) else 0)
            segment(0x15, pack('>HBB', 0, 0, flags)+(head if not pos else b'')+part)
    segment(0x80)


def write_track(srt, tmp):
    cues = subtitles(srt.read_text(encoding='utf-8-sig'))
    require(cues and all(t for _, _, t in cues), 'Empty caption')
    track = tmp/'track.sup'
    files = pages(cues, tmp)
    number = 0
    with track.open('wb') as stream:
        for i, ((start, stop, _), page) in enumerate(zip(cues, files)):
            display(stream, start, number, indexed(page))
            number += 1
            if i+1 == len(cues) or stop < cues[i+1][0]:
                display(stream, stop, number)
                number += 1
    return track


def mux(out, track):
    reel = out/'BSD-Reel.mp4'
    dest = out/'BSD-Review.mkv'
    with TemporaryDirectory(dir=out) as folder:
        tmp = Path(folder)
        subprocess.run([
            'ffmpeg', '-nostdin', '-v', 'error', '-i', reel, '-i', track,
            '-map', '0:v:0', '-map', '0:a?', '-map', '1:s:0', '-c', 'copy',
            '-metadata:s:s:0', 'language=eng', '-metadata:s:s:0', 'title=Recording script',
            '-disposition:s:0', 'default', tmp/dest.name], check=True)
        (tmp/dest.name).replace(dest)


def build(out):
    with TemporaryDirectory() as tmp:
        track = write_track(out/'BSD-Review.srt', Path(tmp))
        mux(out, track)


if __name__ == '__main__':
    cli = ArgumentParser(description=__doc__)
    cli.add_argument('out', type=Path)
    build(cli.parse_args().out)
