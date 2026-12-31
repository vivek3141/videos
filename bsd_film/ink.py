"""Camera-independent drawing primitives for the BSD film. Coordinates are 1920 × 1080."""
from contextlib import contextmanager
from functools import lru_cache
from math import atan2, cos, sin, pi

import cairocffi as cairo
import numpy as np
from PIL import Image

WHITE, GREY, FAINT, BLACK = '#FAFAFA', '#ACB7C5', '#465263', '#000000'
BLUE, GOLD, PINK = '#80C4DC', '#FFEA91', '#F698AB'
GREEN, RED, TEAL, PURPLE = '#B3DE69', '#FB8072', '#8DD3C7', '#BEBADA'


def clamp(x):
    return min(1., max(0., x))


def ease(t, a=0, b=1):
    x = clamp((t-a)/(b-a))
    return (3-2*x)*x*x


def mix(a, b, t):
    return (1-t)*a+t*b


def lerp(p, q, t):
    return mix(p[0], q[0], t), mix(p[1], q[1], t)


@lru_cache(None)
def rgb(col):
    return tuple(int(col[i:i+2], 16)/255 for i in (1,3,5))


def paint(c, color, a):
    c.set_source_rgba(*rgb(color), clamp(a))


def line(c, p, q, color=WHITE, w=4, a=1, dash=None):
    if a <= 0 or w <= 0:
        return
    paint(c, color, a)
    c.set_line_width(w)
    if dash:
        c.set_dash(dash)
    c.move_to(*p)
    c.line_to(*q)
    c.stroke()
    if dash:
        c.set_dash([])


def path(c, pts, color=WHITE, w=4, a=1, progress=1):
    if a <= 0 or w <= 0 or progress <= 0 or len(pts) < 2:
        return
    paint(c, color, a)
    c.set_line_width(w)
    c.move_to(*pts[0])
    j = clamp(progress)*(len(pts)-1)
    k = int(j)
    for pt in pts[1:k+1]:
        c.line_to(*pt)
    if j > k:
        c.line_to(*lerp(pts[k], pts[k+1], j-k))
    c.stroke()


def dot(c, p, color=GOLD, r=11, a=1, halo=True):
    if a <= 0 or r <= 0:
        return
    if halo:
        paint(c, color, .13*a)
        c.arc(*p, 1.82*r, 0, 2*pi)
        c.fill()
        paint(c, BLACK, a)
        c.arc(*p, r+1.7, 0, 2*pi)
        c.fill()
    paint(c, color, a)
    c.arc(*p, r, 0, 2*pi)
    c.fill()


def ring(c, p, r, color=WHITE, w=3, a=1):
    if a <= 0 or r <= 0 or w <= 0:
        return
    paint(c, color, a)
    c.set_line_width(w)
    c.arc(*p, r, 0, 2*pi)
    c.stroke()


def arrow(c, p, q, color=WHITE, w=4, a=1, head=18):
    if a <= 0 or w <= 0:
        return
    x,y = q
    dx,dy = x-p[0],y-p[1]
    angle = atan2(dy,dx)
    head = min(head, .6*(dx**2+dy**2)**.5)
    line(c, p, (x-.62*head*cos(angle),y-.62*head*sin(angle)), color,w,a)
    c.move_to(x,y)
    for u in (angle-.45,angle+.45):
        c.line_to(x-head*cos(u),y-head*sin(u))
    c.close_path()
    c.fill()


@contextmanager
def layer(c, a):
    c.save()
    if a < .99999:
        c.push_group()
    try:
        yield
    finally:
        if a < .99999:
            c.pop_group_to_source()
            c.paint_with_alpha(clamp(a))
        c.restore()


@contextmanager
def clip(c, x, y, w, h):
    c.save()
    c.rectangle(x,y,w,h)
    c.clip()
    try:
        yield
    finally:
        c.restore()


@lru_cache(maxsize=1)
def _parser():
    import matplotlib as mpl
    from matplotlib.mathtext import MathTextParser
    mpl.rcParams.update({'mathtext.fontset':'cm', 'font.family':'cmr10'})
    return MathTextParser('agg')


@lru_cache(maxsize=1024)
def _mask(s, plain):
    from matplotlib.font_manager import FontProperties
    p = _parser()
    prop = FontProperties(family='cmr10',size=120)
    img = np.asarray(p.parse(s if plain else '$'+s+'$', dpi=72,prop=prop).image)
    yy,xx = np.nonzero(img)
    if len(yy):
        img = img[yy.min():yy.max()+1,xx.min():xx.max()+1]
    h,w = img.shape
    stride = cairo.ImageSurface.format_stride_for_width(cairo.FORMAT_A8, w)
    buf = np.zeros((h,stride),np.uint8)
    buf[:,:w] = img
    return cairo.ImageSurface.create_for_data(buf, cairo.FORMAT_A8, w,h,stride), w,h


def _draw_text(c, s, p, size, color, a, align, plain):
    s = str(s)
    if not s.strip():
        return 0.,0.
    mask, width,height = _mask(s,plain)
    f = size/120.
    w,h = width*f,height*f
    if a>0 and size>0:
        c.save()
        c.translate(p[0]-{'center':.5,'left':0,'right':1}[align]*w, p[1]-.5*h)
        c.scale(f,f)
        c.rectangle(-2,-2,width+4,height+4)
        c.clip()
        paint(c,color,a)
        c.mask_surface(mask,0,0)
        c.restore()
    return w,h


def tex(c,s,p,size=52,color=WHITE,a=1,align='center'):
    return _draw_text(c,s,p,size,color,a,align,False)


def label(c,s,p,size=44,color=WHITE,a=1,align='center'):
    return _draw_text(c,s,p,size,color,a,align,True)


def canvas(width):
    surface = cairo.ImageSurface(cairo.FORMAT_RGB24,width,width*9//16)
    c = cairo.Context(surface)
    c.scale(width/1920,width/1920)
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    c.set_line_join(cairo.LINE_JOIN_ROUND)
    return surface,c


def png(draw,i,t,filename,width=960):
    surface,c = canvas(width)
    draw(c,i,t)
    surface.write_to_png(str(filename))
