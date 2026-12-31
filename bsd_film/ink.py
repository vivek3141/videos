"""Camera-independent drawing primitives for the BSD film. Coordinates are 1920 × 1080."""
from contextlib import contextmanager
from functools import lru_cache
from math import atan2, cos, sin, pi

import cairocffi as cairo
import numpy as np
from PIL import Image, ImageFilter

WHITE, GREY, FAINT, BLACK = '#F8FBFC', '#BBC6D4', '#516174', '#000000'
BLUE, GOLD, PINK = '#79CBE7', '#FFE486', '#FFA1B4'
GREEN, RED, TEAL, PURPLE = '#B8E677', '#FF857B', '#83DFCF', '#C4B6FF'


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


@lru_cache(maxsize=64)
def _bloom(color):
    pattern = cairo.RadialGradient(0,0,.90,0,0,2.35)
    for stop,strength in ((0,.48),(.23,.24),(.55,.08),(1,0)):
        pattern.add_color_stop_rgba(stop,*rgb(color),strength)
    return pattern


def _faint_bloom(c, a):
    c.clip()
    c.paint_with_alpha(a)


def dot(c, p, color=GOLD, r=11, a=1, halo=True):
    if a <= 0 or r <= 0:
        return
    if halo:
        # Isolate the marker from the construction under it. The soft
        # perimeter preserves the warm/cool cue even on a crossing of lines.
        c.save()
        c.translate(*p)
        c.scale(r,r)
        c.set_source(_bloom(color))
        c.arc(0,0,2.35,0,2*pi)
        if a >= 1:
            c.fill()
        else:
            _faint_bloom(c, a)
        c.restore()
        paint(c, BLACK, a)
        c.arc(*p, r+min(2.1,.25*r), 0, 2*pi)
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
def _glyphs(s, plain):
    from matplotlib.font_manager import FontProperties
    p = _parser()
    prop = FontProperties(family='cmr10',size=120)
    img = np.asarray(p.parse(s if plain else '$'+s+'$', dpi=72,prop=prop).image)
    yy,xx = np.nonzero(img)
    if len(yy):
        img = img[yy.min():yy.max()+1,xx.min():xx.max()+1]
    return Image.fromarray(np.ascontiguousarray(img))


def _a8(im):
    w, h = im.size
    stride = cairo.ImageSurface.format_stride_for_width(cairo.FORMAT_A8, w)
    buf = np.zeros((h, stride),np.uint8)
    buf[:,:w] = im
    return cairo.ImageSurface.create_for_data(buf, cairo.FORMAT_A8, w,h,stride)


@lru_cache(maxsize=1024)
def _lettering(s, plain, w, h):
    # Cache at the actual pixel size. A two-pixel knockout protects thin
    # glyphs from underlying construction lines without adding label boxes.
    source = _glyphs(s, plain)
    ink = source.resize((w,h), Image.Resampling.LANCZOS)
    im = Image.new('L',(w+8,h+8))
    im.paste(ink,(4,4))
    edge = im.filter(ImageFilter.MaxFilter(5)).filter(ImageFilter.GaussianBlur(.63))
    return _a8(im), _a8(edge)


def _draw_text(c, s, p, size, color, a, align, plain):
    s = str(s)
    if not s.strip():
        return 0.,0.
    width,height = _glyphs(s,plain).size
    f = size/120.
    w,h = width*f,height*f
    if a>0 and size>0:
        c.save()
        x = p[0]-{'center':.5,'left':0,'right':1}[align]*w
        y = p[1]-.5*h
        sx,sy = c.user_to_device_distance(1,0)
        ux,uy = c.user_to_device_distance(0,1)
        if sy == ux == 0 and sx>0 and uy>0:
            left,top = c.user_to_device(x,y)
            ww,hh = max(1, round(w*sx)),max(1,round(h*uy))
            c.identity_matrix()
            c.translate(round(left)-4,round(top)-4)
        else:
            ww,hh = max(1, round(w)),max(1,round(h))
            c.translate(x-4,y-4)
        mask,edge = _lettering(s,plain,ww,hh)
        c.rectangle(0,0,ww+8,hh+8)
        c.clip()
        paint(c,BLACK,.92*a)
        c.mask_surface(edge,0,0)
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
