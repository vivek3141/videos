"""Small drafting instruments. All measurements are in the diagram's plane."""
from math import atan2, pi, hypot, cos, sin
from ink import cairo, paint, line, ring, dot, rgb, lerp, BLACK, WHITE, GOLD, BLUE, TEAL

BRASS = ('#6F3816','#C78840','#FFDE90','#FFF6C9','#E6BB64','#9E642A','#603012')
STEEL = ('#21333D','#89A1AB','#FCFBEC','#A0B4BA','#546975','#24323D')
ENAMEL = ('#051923','#11657A','#43ABC1','#227088','#082835','#04141F')


def tint(c, start, end, colors, a=1):
    pat=cairo.LinearGradient(*start,*end)
    for j,col in enumerate(colors):
        pat.add_color_stop_rgba(j/(len(colors)-1),*rgb(col),a)
    c.set_source(pat)


def panel(c, vertices, colors, start, end, stroke=1):
    c.move_to(*vertices[0])
    for p in vertices[1:]:
        c.line_to(*p)
    c.close_path()
    tint(c,start,end,colors)
    if stroke:
        c.fill_preserve()
        c.set_line_width(stroke)
        paint(c,'#120F0C',.85)
        c.stroke()
    else:
        c.fill()


def axle(c, center, r, top=TEAL, theta=0):
    """Concentric turned collars with a slotted screw or an enamel hub."""
    x,y=center
    dot(c,(x+2,y+4),BLACK,r+3,.76,False)
    for f,palette in ((1,BRASS),(.82,BRASS[::-1]),(.67,BRASS)):
        k=r*f
        c.arc(x,y,k,0,2*pi)
        tint(c,(x-.8*k,y-.54*k),(x+.72*k,y+.41*k),palette)
        c.fill()
    ring(c,center,.7*r,'#28140A',max(1,.045*r))
    if top:
        dot(c,center,BLACK,.53*r,1,False)
        dot(c,center,top,.41*r,1,False)
        dot(c,(x-.13*r,y-.16*r),WHITE,.116*r,.78,False)
        return
    dx=.43*r*cos(theta)
    dy=.43*r*sin(theta)
    line(c,(x-dx,y-dy),(x+dx,y+dy),BLACK,.112*r)


def moor(c,p,q):
    c.translate(*p)
    c.rotate(atan2(q[1]-p[1],q[0]-p[0]))
    return hypot(q[0]-p[0],q[1]-p[1])


def rod(c,p,q,w,metal=BRASS):
    """Turned cylinder with two fine grooves at the ends."""
    c.save()
    l=moor(c,p,q)
    c.rectangle(0,-w/2,l,w)
    tint(c,(0,-w/2),(0,w/2),metal)
    c.fill()
    for x in (3,6,l-6,l-3):
        if 0<x<l:
            line(c,(x,-w/2),(x,w/2),BLACK,1.2,.59)
    c.restore()


def compass(c, origin, r, angle):
    """Compasses with a geared head, steel needle and cyan lining pencil.

    Local coordinates keep the stylus exactly at (r,0). The entire tool
    revolves about its steel point, so the sweep has a constant radius.
    """
    c.save()
    c.translate(*origin)
    c.rotate(angle)
    k=r/325
    c.scale(k,k)
    center=(162.5,-223)
    tips=((0,0),(325,0))
    for tip in tips:
        line(c,center,tip,BLACK,36,.64)
    for i,tip in enumerate(tips):
        c.save()
        n=moor(c,center,tip)
        shoulder=n-66
        panel(c,[(0,-18),(40,-17),(128,-12),(shoulder,-10),(shoulder,10),
                 (128,12),(40,17),(0,18)],BRASS,(0,-15),(0,14),2)
        panel(c,[(40,-5),(62,-6),(171,-3),(193,0),(171,3),(62,6),(40,5)],
              ENAMEL,(0,-6),(0,6))
        for x in range(46,176,7):
            h=7 if (x-46)%28==0 else 3
            line(c,(x,11),(x,11-h),'#62471E',1.6,.76)
        if i:
            rod(c,(shoulder-4,0),(n-37,0),21,ENAMEL)
            panel(c,[(n-39,-10),(n-12,-3),(n-12,3),(n-39,10)],
                  STEEL,(0,-10),(0,10))
            line(c,(n-12,0),(n,0),BLUE,6)
        else:
            panel(c,[(shoulder,-8),(n,0),(shoulder,8)],
                  STEEL,(0,-6),(0,6))
        rod(c,(shoulder-16,0),(shoulder+9,0),29)
        axle(c,(shoulder-4,0),9,None,angle)
        c.restore()
    # Adjusting screw joins the arms at the same fractional distance.
    y=-120
    rod(c,(68,y),(257,y),9,STEEL)
    for x in range(78,252,5):
        line(c,(x,y-4),(x-3,y+4),BLACK,1.2,.78)
    for x in [87.5,237.5]:
        axle(c,(x,y),13,None,-.6)
    rod(c,(151,y),(174,y),39)
    for x in range(154,174,4):
        line(c,(x,y-18),(x,y+18),BLACK,1.4,.57)
    rod(c,center,(162.5,-302),19)
    rod(c,(162.5,-264),(162.5,-309),30,ENAMEL)
    for y in [-267,-275,-294,-305]:
        line(c,(148,y),(177,y),GOLD,2,.79)
    axle(c,center,34,None,angle+.72)
    c.restore()


def rule(c,p,q,depth=42,n=50,brass=True):
    """A straightedge with its zero engraved at p, calibrated through q."""
    c.save()
    length=moor(c,p,q)
    # Leave a narrow black separation from the line being drawn.
    c.translate(0,9)
    line(c,(1,depth*.6),(length+4,depth*.6),BLACK,depth+6,.76)
    panel(c,[(-10,0),(length+10,0),(length+10,depth*.76),
             (length+2,depth),(-2,depth),(-10,depth*.76)],
          BRASS if brass else STEEL,(0,-depth*.19),(0,depth*1.22),2)
    line(c,(-8,2),(length+8,2),WHITE,1.7,.75)
    line(c,(-4,depth*.8),(length+4,depth*.8),'#482913',1.7,.65)
    for j in range(n+1):
        x=j*length/n
        h=.61 if j%10==0 else .46 if j%5==0 else .25
        line(c,(x,1),(x,depth*h),BLACK,2 if j%5==0 else 1.1,.85)
    c.restore()


def bezel(c,center,r):
    """Lens with a beveled rim and four orientation marks."""
    x,y=center
    g=cairo.RadialGradient(x-.23*r,y-.33*r,.07*r,x,y,r)
    for f,a in [(0,.125),(.31,.07),(.65,.012),(.86,.019),(1,.14)]:
        g.add_color_stop_rgba(f,.65,.9,1,a)
    c.arc(x,y,r,0,2*pi)
    c.set_source(g)
    c.fill()
    for i in (-1,1):
        ring(c,center,r+7*i,'#A16D3A',2)
    c.arc(x,y,r,0,2*pi)
    tint(c,(x-r,y-.3*r),(x+r,y+.3*r),BRASS)
    c.set_line_width(10)
    c.stroke()
    for j in range(4):
        angle=pi*j/2
        def pt(d):
            return x+d*cos(angle),y+d*sin(angle)
        line(c,pt(r-13),pt(r-22),WHITE,2,.74)
    paint(c,WHITE,.37)
    c.set_line_width(4)
    c.arc(x,y,r-14,-2.73,-2.01)
    c.stroke()


def formula(c, source, xy, size, cuts, colors, opacities):
    """Color successive terms of *one* complete LaTeX setting.

    Vertical cuts in the spaces between terms are measured relative to
    the center. All terms retain TeX's original kerning and baseline.
    """
    from ink import clip, tex
    x,y=xy
    widths=[-960,*cuts,960]
    for lo,hi,col,a in zip(widths[:-1],widths[1:],colors,opacities,strict=True):
        if a>0:
            with clip(c,x+lo,y-240,hi-lo,480):
                tex(c,source,xy,size,col,a)
