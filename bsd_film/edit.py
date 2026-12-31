"""Time a fresh one-tab recording DOCX against the renders, then mux the cut."""
from argparse import ArgumentParser
import csv
import json
from pathlib import Path
import re
import subprocess
import sys
from xml.etree import ElementTree
from zipfile import ZipFile

BASE = Path(__file__).resolve().parent
sys.path.insert(0, str(BASE.parent))
from bsd_sync import EXCERPTS, recording, require


def paragraph_text(docx):
    """A spoken paragraph corresponds to a single draw() index."""
    with ZipFile(docx) as doc:
        root = ElementTree.fromstring(doc.read("word/document.xml"))
    texts = [''.join(t.text or '' for t in p.findall('.//{*}t')).strip()
             for p in root.findall('.//{*}p')]
    return [t for t in texts if t][3:]


def weight(words):
    return sum(1 + .48 * bool(re.search(r'\d',w)) + .16*(w[-1] in ',—')
               + .55*(w[-1] in '?.!') for w in words)


# Prefer a clause boundary to splitting a number, name or noun phrase.
# All cue text comes from the recording copy. Only line and cue breaks move.
ATTACHED = set("a an the this these those our my your its by of it’s to for at or and in into".split())
PHRASES = {
    "birch and", "and swinnerton-dyer", "swinnerton-dyer conjecture",
    "rational point", "rational points", "rational number", "rational numbers",
    "elliptic curve", "elliptic curves", "group law", "finite group",
    "prime number", "point at", "at infinity", "order of", "of vanishing",
    "s equals", "s minus", "minus 1", "plus 1", "sub p", "modulo p",
    "integer multiples", "x coordinate", "y coordinate", "partial sums",
    "taylor series", "analytic continuation", "unit circle", "negative 1",
    "negative 2", "nonzero coefficient", "infinitely many", "finitely many",
    "independent points", "independent directions", "right hand", "left hand",
    "good primes", "bad primes", "third point", "third intersection",
}


# Do not leave a relation, a binary operation or its operand dangling
# across two cues, even when the expression contains ordinary spaces.
MATH_LINKS = set("+ = − × ≡ ≠ ≈ ≅ < > ≤ ≥ ⇒ ÷".split())


def break_cost(words, i):
    if i == len(words):
        return 0
    prev, nxt = words[i-1].lower(), words[i].lower().rstrip(".,!?")
    if prev in MATH_LINKS or nxt in MATH_LINKS or nxt == "(mod":
        return 1000
    if prev[-1] in ".,!?…":
        return 0
    if prev + " " + nxt in PHRASES or prev in {"sub", "negative", "modulo"}:
        return 9
    if prev in ATTACHED:
        return 5
    if prev in {"plus", "minus", "over", "equals", "times", "divided", "that", "as", "with"}:
        return 2.5
    return 0


def partition(words):
    """Minimize orphaned words, overlong cues and breaks in number pairs."""
    best = {len(words): (0, [])}
    for i in reversed(range(len(words))):
        choices = []
        for j in range(i+1, min(len(words), i+16)+1):
            chunk = words[i:j]
            if len(' '.join(chunk)) > 86 or j not in best or break_cost(words,j) >= 1000:
                continue
            if ' '.join(chunk).count('(') != ' '.join(chunk).count(')'):
                continue
            cuts = []
            if len(' '.join(chunk)) <= 42:
                cuts.append((0, ' '.join(chunk)))
            for k in range(1,len(chunk)):
                a,b=' '.join(chunk[:k]),' '.join(chunk[k:])
                if (len(a)>44 or len(b)>44 or a.count('(')!=a.count(')')
                        or break_cost(chunk,k)>=1000):
                    continue
                line_cost = (abs(len(a)-len(b))*.10 - 1.8*(a[-1] in ',.!?')
                             + break_cost(chunk,k))
                cuts.append((line_cost, a+'\n'+b))
            if not cuts:
                continue
            split_cost, text = min(cuts)
            w = weight(chunk)
            penalty = (.13*(w-11.4)**2 + 1.3*max(0,6-w)**2
                       + (0 if text[-1] in '.!?…' else 2 if text[-1]==',' else 4)
                       + 5.0*sum(word[-1] in '.!?' for word in chunk[:-1])
                       + 1.6*break_cost(words,j) + split_cost)
            choices.append((best[j][0]+penalty,[(text,w)]+best[j][1]))
        if choices:
            best[i] = min(choices)
    return best[0][1]


def stamp(tick):
    seconds, ms = divmod(round(tick*1000/30),1000)
    minutes,s = divmod(seconds,60)
    return f'{minutes//60:02d}:{minutes%60:02d}:{s:02d},{ms:03d}'


def srt(p,cues,base=0):
    p.write_text(''.join(f'{i}\n{stamp(a-base)} --> {stamp(b-base)}\n{text}\n\n'
                         for i,(a,b,text) in enumerate(cues,1)),encoding='utf-8')


def time_script(paragraphs, timings, out):
    require(sum(map(len,timings.values()))==len(paragraphs),
            'Recording paragraph count differs from the timing map')
    cues, bounds = [], {}
    current, n = 0, 0
    for name,beats in timings.items():
        start = current
        for length in beats:
            bits = partition(paragraphs[n].split())
            n += 1
            total = sum(w for _,w in bits)
            cursor, previous = 0, current
            for chunk,w in bits:
                cursor += w
                end = current+round(length*cursor/total)
                cues.append((previous,end,chunk))
                previous=end
            current+=length
        bounds[name]=(start,current)
    with (out/'scene-index.csv').open('w',newline='') as f:
        writer = csv.writer(f)
        writer.writerow(['Scene','Start','End','Review start tick','Review end tick (exclusive)'])
        for key,(a,b) in bounds.items():
            writer.writerow([key,stamp(a),stamp(b),a,b])
    srt(out/'BSD-Review.srt',cues)
    for clip,(first,last) in EXCERPTS.items():
        lo,hi=bounds[first][0],bounds[last][1]
        srt(out/f'BSD-{clip}.srt',[(a,b,t) for a,b,t in cues if lo<=a<hi],lo)
    print(f'{n} paragraphs, {len(cues)} captions, ending {stamp(current)}')
    return bounds


def ffmpeg(*args):
    subprocess.run(['ffmpeg','-y','-nostdin','-v','error',*args],check=True)


def mux(src,dest):
    ffmpeg('-i',src,'-i',dest.with_suffix('.srt'),'-map','0:v','-map','1:s',
           '-c:v','copy','-c:s','mov_text','-metadata:s:s:0','language=eng',
           '-metadata:s:s:0','handler_name=Recording script',
           '-disposition:s:0','default','-movflags','+faststart',dest)


def assemble(movies, bounds, out):
    lines=[]
    for name,(a,b) in bounds.items():
        clip=(movies/(name+'.mp4')).resolve(strict=True)
        seconds=float(subprocess.check_output(
            ['ffprobe','-v','error','-select_streams','v:0','-show_entries',
             'stream=duration','-of','csv=p=0',clip],text=True))
        require(abs(seconds-(b-a)/30)<.001, f'Wrong timing for {name}: {seconds}')
        quoted=str(clip).replace("'","'\\''")
        lines.append(f"file '{quoted}'\nduration {(b-a)/30:.10f}\n")
    listing=out/'join.ffconcat'
    listing.write_text(''.join(lines))
    reel=out/'BSD-Reel.mp4'
    ffmpeg('-f','concat','-safe','0','-i',listing,'-map','0:v','-c','copy',
           '-movflags','+faststart',reel)
    listing.unlink()
    mux(reel,out/'BSD-Review.mp4')
    for title,(first,last) in EXCERPTS.items():
        require(first==last,'Preview requires a single sequence')
        mux(movies/(first+'.mp4'),out/f'BSD-{title}.mp4')


if __name__=='__main__':
    ap=ArgumentParser(description=__doc__)
    ap.add_argument('docx',type=Path)
    ap.add_argument('movies',type=Path)
    ap.add_argument('out',type=Path)
    ap.add_argument('--timing',type=Path,default=BASE/'timing.json')
    ap.add_argument('--captions-only',action='store_true')
    args=ap.parse_args()
    args.out.mkdir(exist_ok=True,parents=True)
    speech=paragraph_text(args.docx)
    require(' '.join(speech).split()==recording(args.docx)[0],'Check the first three lines')
    intervals=time_script(speech,json.loads(args.timing.read_text()),args.out)
    if not args.captions_only:
        assemble(args.movies,intervals,args.out)
