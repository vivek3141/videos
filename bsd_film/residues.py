"""The five-position clock, reduction of the equation, and Birch and
Swinnerton-Dyer's experiment.  The plots use actual counts (residues_data.gp).
"""
from csv import reader
from math import log, floor
from pathlib import Path

from ink import *

EQUATIONS = ("y^2=x^3-x", "y^2=x^3-x+1", "y^2=x^3-4x+1")
COLORS = (TEAL, GOLD, PINK)
PRIMES = (3, 5, 7, 11, 13, 17, 19, 23, 29)
CX, CY, RX = 510, 535, 1390


@lru_cache(None)
def points(p):
    return tuple((x, y) for x in range(p) for y in range(p)
                 if (y*y-x**3+4*x-1) % p == 0)


N = tuple(1 + len(points(p)) for p in PRIMES)


def window(t, a, b, c, d):
    return ease(t,a,b)*(1-ease(t,c,d))


def xy(x, y, p=5, d=142):
    return CX + (x-(p-1)/2)*d, CY + ((p-1)/2-y)*d


def clock(n, r=285):
    return CX + r*sin(n*2*pi/5), CY - r*cos(n*2*pi/5)


# A five-position astronomical clock. Only the mechanism behind the
# dial is decorative. The hand, the two arcs, and each illuminated stop
# all use the very same turn count. Orthographic views project the case
# (face, back and rim are separate planes) as it comes towards the viewer.
from grid import plaque, metal, oval, runner, jewel, BRASS, INKGLASS

PATINA=('#553B26','#A17842','#463019','#795935','#C69B52')
STEEL=('#14252D','#317182','#8CC9C7','#356478','#104458')


def disc(c,q,r,palette,a=1):
    x,y=q
    metal(c,(x-r,y-r),(x+r,y+r),palette,a)
    c.arc(x,y,r,0,2*pi)
    c.fill()


def polar(center,r,t):
    return center[0]+r*sin(t), center[1]-r*cos(t)


def trace_ring(c,q,r,size,palette,a=1):
    x,y=q
    metal(c,(x-.76*r,y-.76*r),(x+.76*r,y+.76*r),palette,a)
    c.set_line_width(size)
    c.arc(x,y,r,0,2*pi)
    c.stroke()


def fastener(c,p,r,angle):
    disc(c,p,r,BRASS)
    line(c,polar(p,.65*r,angle),polar(p,-.65*r,angle),BLACK,.24*r,.89)


def fixed_surface(draw,side):
    surface=cairo.ImageSurface(cairo.FORMAT_ARGB32,side,side)
    c=cairo.Context(surface)
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    c.set_line_join(cairo.LINE_JOIN_ROUND)
    c.translate(side/2,side/2)
    draw(c)
    surface.flush()
    return surface


def lay(c,s,q,rotation=0,a=1):
    c.save()
    c.translate(*q)
    if rotation:c.rotate(rotation)
    side=s.get_width()
    c.rectangle(-side/2,-side/2,side,side)
    c.clip()
    c.set_source_surface(s,-side/2,-side/2)
    c.paint_with_alpha(a)
    c.restore()


@lru_cache(4)
def clockface():
    """Pre-engrave the small dial marks so the picture remains steady."""
    def etch(c):
        q=(0,0)
        disc(c,q,441,BRASS)
        g=cairo.RadialGradient(-125,-167,41,-45,-75,509)
        for t,col in [(0,'#204059'),(.63,'#0B2436'),(1,'#03121D')]:
            g.add_color_stop_rgb(t,*rgb(col))
        c.arc(*q,426,0,2*pi)
        c.set_source(g)
        c.fill()
        for r,w,pal in [(440,4,PATINA),(435,3,BRASS),(426,5,BRASS[::-1]),
                        (414,1.5,BRASS),(403,3,BRASS),(397,1.5,PATINA),
                        (323,4,PATINA),(320,2,BRASS),(262,2,PATINA),
                        (254,4,BRASS),(249,3,PATINA)]:
            trace_ring(c,q,r,w,pal)
        for j in range(150):
            t=j*2*pi/150
            line(c,polar(q,404 if j%3==0 else 410,t),
                 polar(q,422,t),GOLD if not j%3 else WHITE,2,.82 if j%3==0 else .47)
        for j in range(5):
            t=2*pi*j/5
            p=polar(q,360,t)
            disc(c,p,39,BRASS)
            disc(c,p,35,INKGLASS)
            trace_ring(c,p,31,1.7,PATINA)
            for k in (-1,1):
                a=t+k*.23
                b=t+k*.45
                for r in (339,388):
                    pts=[polar(q,r+(361-r)*sin(h*pi/28),a+(b-a)*h/28) for h in range(29)]
                    path(c,pts,GOLD,1.7,.65)
                fastener(c,polar(q,360,t+k*.17),6.4,t-1.7*k)
            # Interlaced guilloché on the five spandrels.
            t+=pi/5
            fastener(c,polar(q,360,t),12,t+1.32)
            for sign in (-1,1):
                for r in (0,1,2):
                    path(c,[polar(q,360+sign*(r+1)*9*sin(h*pi/30),
                                  t+sign*(.044+.234*h/30)) for h in range(31)],
                         TEAL if r==1 else GOLD,1.4,.56)
            for n in range(-4,5):
                a=t+n*.056
                line(c,polar(q,241,a),polar(q,245,a),GOLD,2,.57)
        for j in range(60):
            t=j*pi/30
            line(c,polar(q,271 if j%12==0 else 277,t),polar(q,284,t),
                 GREY,2,.62)
        for j in range(5):
            p=polar(q,172.5,j*2*pi/5+pi/5)
            disc(c,p,68,INKGLASS)
            trace_ring(c,p,66,3,PATINA)
        for j in range(5):
            t=j*2*pi/5
            for r in (149,170,191,212):
                p=polar(q,r,t)
                jewel(c,p,TEAL,6 if r==170 else 3,.69)
            ring(c,polar(q,170,t),10,GOLD,1.1,.73)
    return fixed_surface(etch,892)


@lru_cache(3)
def gear(teeth):
    """Pitch circles have radius 5.75 × number of teeth. Satellites
    therefore turn twice backwards for each turn of the central wheel."""
    r=teeth*5.75
    def draw(c):
        q=(0,0)
        verts=[]
        for j in range(teeth):
            for w,b in [(-.40,-6),(-.256,-2),(-.176,6),(.176,6),(.256,-2),(.4,-6)]:
                verts.append(polar(q,r+b,2*pi*(j+w)/teeth))
        plaque(c,verts,(-r,r),(r,-r),PATINA)
        c.set_line_width(1.35)
        paint(c,GOLD,.74)
        c.move_to(*verts[0])
        for p in verts[1:]:
            c.line_to(*p)
        c.close_path()
        c.stroke()
        disc(c,q,r-12,INKGLASS)
        trace_ring(c,q,r-12,2,BRASS)
        for j in range(5):
            a=j*pi*.4
            u,v=(polar(q,7,a+i*.19) for i in [-1,1])
            x,y=(polar(q,r-11,a+i*.12) for i in [-1,1])
            plaque(c,[u,v,y,x],x,y,BRASS,.77)
        disc(c,q,17,BRASS)
        disc(c,q,13,INKGLASS)
        fastener(c,q,8,pi/4)
    return fixed_surface(draw,2*int(r+14))


def mechanism(c,n,opening,live,second):
    if live<=0:return
    if live<1:
        # The brass cylinder and dial fade as a single object. Otherwise
        # the hidden back of the case shows through the front.
        with clip(c,28,35,968,1000):
            with layer(c,live):
                mechanism(c,n,opening,1,second)
        return
    face=clockface()
    # Orthographic camera. As the instrument tips up, its polished
    # cylinder shows below the dial and its five numerals are revealed.
    pitch=1.19*(1-ease(opening,0,.61))
    depth=58*sin(pitch)
    c.save()
    c.translate(CX,CY-depth*.51+77*sin(pitch))
    c.rotate(-.18*sin(pitch))
    c.scale(1,cos(pitch))
    if depth:
        for j in range(7,0,-1):
            h=depth*j/7/cos(pitch)
            disc(c,(0,h),443,BRASS if j in (1,2,6) else PATINA,live)
    lay(c,face,(0,0),0,live)
    angle=n*2*pi/5
    lay(c,gear(20),(0,0),angle,live)
    for j in range(5):
        t=j*2*pi/5+pi/5
        lay(c,gear(10),polar((0,0),172.5,t),-2*angle+pi/10,live*.86)
    # The brass needle has momentum through one full turn. The central
    # window counts the total number of steps, including completed laps.
    c.save()
    c.rotate(angle)
    c.translate(0,-1)
    blade=[(-19,-64),(-8,-193),(-14,-207),(0,-272),(14,-207),(8,-193),(19,-64)]
    plaque(c,blade,(-16,0),(16,0),BRASS,live)
    line(c,(0,-85),(0,-238),BLACK,2,live*.69)
    jewel(c,(0,-207),TEAL,7.5,live)
    c.restore()
    cap=152 if second else 81
    disc(c,(0,0),cap+6,BRASS,live)
    disc(c,(0,0),cap,INKGLASS,live)
    seal=1-ease(opening,.52,.86)
    if second:seal=1-ease(n,0,.83)
    if seal:
        for k in range(5):
            t=2*pi*k/5
            p=polar((0,0),51,t)
            q=polar((0,0),51,t+4*pi/5)
            line(c,p,q,TEAL,2.8,.75*seal)
            jewel(c,p,GOLD,7,seal)
    c.restore()


def casework(c,p,d,a):
    if a<=0:return
    # A shallow brass rail on each side holds the square counting plate.
    # No extra row of sockets is introduced by the frame.
    margin=min(20,d*.29)
    h=(p-1)*d/2+margin
    l,r=CX-h,CX+h
    t,b=CY-h,CY+h
    corners=[(l,t),(r,t),(r,b),(l,b)]
    plaque(c,corners,(l,t),(r,b),INKGLASS,a*.66)
    c.move_to(*corners[0])
    for q in corners[1:]:c.line_to(*q)
    c.close_path()
    c.set_line_width(4.6 if d>=55 else 2.7)
    metal(c,(l,t),(r,b),BRASS,a*.91)
    c.stroke()
    if d>=55:
        for q in corners:
            jewel(c,q,GOLD,4.4,a)
    if d>=105:
        for j in range(p):
            for k in range(p):
                oval(c,xy(j,k,p,d),13,13,1.9,a*.68)


def grid(c, p=5, d=142, a=1, numbers=1, squares=0):
    if a <= 0:
        return
    casework(c,p,d,a)
    weight = max(1.1, 2.1-(p-5)/16)
    radius = min(5.8, d*.09)
    for j in range(p):
        line(c,xy(j,0,p,d),xy(j,p-1,p,d),FAINT,weight,.56*a)
        line(c,xy(0,j,p,d),xy(p-1,j,p,d),FAINT,weight,.56*a)
    # One path for all the possible pairs. Draw the solutions over this mesh.
    paint(c,GREY,.82*a)
    for x in range(p):
        for y in range(p):
            c.new_sub_path()
            c.arc(*xy(x,y,p,d),radius,0,2*pi)
    c.fill()
    if a*numbers <= 0:
        return
    size = min(50,max(34,d*.8))
    for j in range(p):
        if p > 11 and j not in (0,p-1) and (j % 4 or j+3 > p-1):
            continue
        x, bottom = xy(j,0,p,d)
        left, y = xy(0,j,p,d)
        tex(c,j,(x,bottom+60),size,GOLD,a*numbers)
        tex(c,j,(left-60,y),size,PINK,a*numbers)
        if squares:
            tex(c,j*j%p,(left-143,y),size,TEAL,squares*a*numbers)
    right, bottom = xy(p-1,0,p,d)
    left, top = xy(0,p-1,p,d)
    tex(c,'x',(right+82,bottom+60),52,GOLD,a*numbers)
    tex(c,'y',(left-60,top-80),52,PINK,a*numbers)
    tex(c,'y^2',(left-143,top-80),52,TEAL,squares*a*numbers)



def accent(c,p,color,t,radius=17,a=1):
    if 0<t<1:
        ring(c,p,radius+27*t,color,3.3,a*sin(pi*t))


def transfer(c,p,q,z,col,bend=-46,a=1,r=10):
    if 0<z<1 and a>0:
        pts=[(mix(p[0],q[0],t),mix(p[1],q[1],t)+4*bend*t*(1-t))
             for t in (z*j/36 for j in range(37))]
        path(c,pts,col,2.6,sin(pi*z)*a*.46)
        dot(c,pts[-1],col,r,a)


def dial(c,n,opening,morph=0,second=False):
    """One clock cycle separates the quotient from the next two steps.

    The five labels unfurl along the bottom edge. A rigid quarter-turn
    then copies this row into the second axis, retaining the order.
    """
    unroll=ease(morph,0,.664)
    live=opening*(1-ease(unroll,0,.268))
    mechanism(c,n,opening,ease(opening,0,.194)*(1-ease(unroll,0,.268)),second)
    live*=ease(opening,.47,.726)
    ring(c,(CX,CY),285,FAINT,5,live)
    if live>0:
        for j in range(25):
            m=j/5
            line(c,clock(m,262 if j%5==0 else 272),clock(m,285),
                 WHITE if j%5==0 else GREY,3 if j%5==0 else 2,live*.77)
        for k in range(5):
            dot(c,clock(k),WHITE,10,live,False)
        # For 1/2 we need two equal steps of three, not a full turn and one.
        legs=[(0,3,285,TEAL),(3,6,309,GOLD)] if second else [
              (0,5,285,TEAL),(5,7,309,GOLD)]
        for start,stop,r,col in legs:
            k=clamp((n-start)/(stop-start))
            if k>0:
                pts=[clock(mix(start,stop,j/90),r) for j in range(91)]
                path(c,pts,col,7,live*.91,k)
                if k>.99:
                    arrow(c,pts[-5],pts[-1],col,4,live,17)
        pivot=3 if second else 5
        dot(c,clock(n,285+24*ease(n,pivot,pivot+.19)),GOLD,15,live)
        dot(c,clock(pivot),TEAL,12,live*ease(n,pivot-.13,pivot+.21))


    # Equidistant arc → line. The continuous tangent at m=1 remains finite.
    angle=(1-unroll)*2*pi/5
    length=mix(360*2*pi/5,142,unroll)

    def shift(k):
        h=(k-2)*angle/2
        dist=(k-2)*length*(sin(h)/h if h else 1)
        return dist*cos(2*angle+h),dist*sin(2*angle+h)

    x,y=lerp(clock(2,360),(CX,CY+344),unroll)
    x+=140*sin(unroll*pi)
    ys=[shift(j)[1] for j in range(5)]
    y=min(max(y-400*sin(unroll*pi),100-min(ys)),946-max(ys))
    if 0<unroll<1:
        guide=[]
        for j in range(81):
            dx,dy=shift(j/20)
            guide.append((x+dx,y+dy))
        path(c,guide,FAINT,3,window(unroll,0,.15,.72,.91))
        for q in guide[::20]:
            dot(c,q,BLACK,29,1,False)
    turn=ease(morph,.643,1)
    # Both copies pivot at a point one label spacing below and left of (0,0).
    for k in range(5):
        alpha=ease(opening,.469+k*.088,.638+k*.088)
        dx,dy=shift(k)
        tex(c,k,(x+dx,y+dy),mix(58,50,unroll),GOLD,alpha)
        if turn:
            u=(60+142*k)*cos(pi*.5*turn)
            v=(60+142*k)*sin(pi*.5*turn)
            tex(c,k,(166+u,879-v),50,PINK,ease(turn,.31,.58))
    grid(c,a=ease(turn,.308,1),numbers=0)
    tex(c,'x',(876,879),52,GOLD,ease(turn,.514,.897))
    tex(c,'y',(166,171),52,PINK,ease(turn,.514,.897))


def slide(c,x,y,along_x,a):
    """The cross slide travels an exact whole number of tick spacings."""
    if a<=0:return
    c.save()
    c.translate(x,y)
    if along_x:c.rotate(-pi/2)
    plaque(c,[(-10,-17),(10,-17),(10,7),(0,18),(-10,7)],
           (-10,0),(10,0),BRASS,a)
    jewel(c,(0,-5),GOLD if along_x else PINK,5,a)
    c.restore()


def cross_slide(c,t):
    """Read the abscissa across the lower edge and ordinate on the left."""
    a=window(t,.03,.085,.62,.695)
    if not a:return
    x=4*ease(t,.025,.146)
    y=2*ease(t,.094,.195)
    X,Y=xy(x,y)
    l,b=xy(0,0)
    for p,q,col in [((l,Y),(X,Y),PINK),((X,b),(X,Y),GOLD)]:
        line(c,p,q,col,3.5,a*.94)
    slide(c,X,b+20,False,a)
    slide(c,l-20,Y,True,a)
    if t<.19:
        jewel(c,(X,Y),TEAL,11,a)
    ring(c,xy(4,2),31,TEAL,3,a*ease(t,.151,.204))


def carriage(c,x,top,bottom,a):
    """A narrow enamel carriage scans each prime plate vertically."""
    if a<=0:return
    w=18
    plaque(c,[(x-w,top),(x+w,top),(x+w,bottom),(x-w,bottom)],
           (x-w,top),(x+w,top),BRASS,.21*a)
    for sign in [-1,1]:
        xx=x+sign*w
        line(c,(xx,top),(xx,bottom),GOLD,2,a*.47)
    for y in [top,bottom]:
        plaque(c,[(x-21,y-7),(x+21,y-7),(x+21,y+7),(x-21,y+7)],
               (x,y-7),(x,y+7),BRASS,a)
        jewel(c,(x,y),TEAL,7,a)


def abacus(c,base,y,n,w,z,op,ratio,dim):
    """Unroll n individual counters before the axis is rescaled."""
    if op<=0 or z<=0:return
    rail=op*(1-ease(ratio,.031,.54))
    if rail>0:
        span=534
        line(c,(base-6,y),(base+span,y),GREY,2.6,rail*.36)
        for x in [base-8,base+span+1]:
            line(c,(x,y-9),(x,y+9),GOLD,3.1,.61*rail)
        for k in range(n):
            v=clamp(n*z-k)
            if v<=0:break
            x=base+(k+.5)*w
            jewel(c,(x,y),TEAL,8.7,v*rail)
    f=ease(ratio,.028,.47)
    if f:
        end=base+n*w*z
        line(c,(base,y),(end,y),TEAL,14-5*dim,f*z*op)
        jewel(c,(end,y),TEAL,10,f*z*op)


def blackboard(c,r,a):
    """A movable decade rule. Mark the nine unequal logarithmic
    subdivisions at the correct position within each equal large step."""
    if not a:return
    x0=chart_x(10)
    x1=chart_x(1e6)
    y=467
    runner(c,y,x0,x1,a,True)
    for k in range(1,6):
        for factor in range(1,10):
            x=chart_x(factor*10**k)
            top=y-18 if factor==1 else y-8 if factor==5 else y+4
            line(c,(x,top),(x,y+17),GOLD if factor==1 else WHITE,2.3,a*.81)
    x=mix(XMIN,XMAX,r)
    if x>x0:
        f=min(1,(x-x0)/36)
        for sign in (-1,1):
            X=x+20*sign
            line(c,(X,y-28),(X,y+28),GOLD,4,a*f)
        line(c,(x-20,y+28),(x+20,y+28),GOLD,4,a*f)
        jewel(c,(x,y),GOLD,10,a*f)
        line(c,(x,y+28),(x,595),GOLD,2.6,a*f*.61,[6,8])


def equal_counts(c,t):
    """The two 7×7 grids agree on the count but not the locations.
    Lay their tokens in two equal rows, with O always the last token."""
    if t<.922:return
    for r in (1,2):
        lo=YBASE[r]
        points7=[(x,y) for x in range(7) for y in range(7)
                 if (y*y-x**3+(1 if r==1 else 4)*x-1)%7==0]
        assert len(points7)==11
        for j,pt in enumerate(points7+[None]):
            src=(100+22*pt[0],lo-4-22*pt[1]) if pt else (277,lo-125)
            end=(96+29*j,lo+29)
            z=ease(t,.921+j*.0029,.956+j*.0029)
            if z:
                # Pass beneath the written count on the way to the last sockets.
                transfer(c,src,end,z,COLORS[r],48 if j>=7 else -18,a=.56,r=5)
                jewel(c,end,COLORS[r] if pt else WHITE,8,ease(z,.82,1))
        x,y=96,lo+29
        b=ease(t,.969,1)
        line(c,(x-9,y+14),(x-9+338*b,y+14),GREY,2.4,b)


def links(c,p,q,u,col):
    """Measure the vertical change from the previous partial product."""
    if u<=0:return
    x,y=q
    l=p[1]
    line(c,(x-9,l),(x+9,l),col,2.6,u)
    line(c,(x,l),(x,y),col,6,u)
    dot(c,(x,y),col,8,u)


def equation(c,a=1):
    tex(c,EQUATIONS[2],(RX,145),63,BLUE,a)


def wrap(c,t):
    equation(c,ease(t,0,.056))
    n=sum(ease(t,.19+k*.067,.19+k*.067+.049) for k in range(7))
    morph=ease(t,.734,1)
    dial(c,n,ease(t,.006,.219),morph)
    # The quotient and remainder are physically separate runs of five and two.
    a=window(t,.156,.223,.729,.797)

    tex(c,floor(n+.5),(CX,CY),98,GOLD,a)
    for j in range(7):
        col=TEAL if j<5 else GOLD
        x=RX+(j-3)*78+(-26 if j<5 else 26)
        p=(x,341)
        alpha=window(t,.091,.169,.743,.794)
        ring(c,p,12,col,3,alpha*.75)
        z=ease(n,j+.12,j+.995)
        dot(c,p,col,11,alpha*z)
        accent(c,p,col,z,18)
    a=window(t,.512,.57,.748,.807)
    tex(c,'7=5+2',(RX,507),77,WHITE,a)
    for x1,x2,col,u in [(RX-260,RX+52,TEAL,a),
                         (RX+182,RX+260,GOLD,window(t,.621,.669,.737,.801))]:
        line(c,(x1-8,392),(x2+8,392),col,4,u)
    tex(c,r'7\equiv 2\;(\mathrm{mod}\;5)',(RX,697),68,TEAL,
        window(t,.61,.68,.755,.822))
    tex(c,r'5\times5',(RX,512),102,WHITE,ease(t,.852,.956))


def guide_pair(c,a):
    p=xy(4,2)
    for src,col in [(xy(4,0),GOLD),(xy(0,2),PINK)]:
        line(c,src,p,col,5,a)
    dot(c,p,TEAL,16,a)
    ring(c,p,31,TEAL,3,a)


def copies(c,zoom,top,all_tiles=0,fold=0):
    """Every selected copy has the same relative position in its 5×5 tile."""
    d=mix(142,55,zoom)
    x,y=xy(4,2,5,d)
    for ix in (-1,0,1):
        for iy in (-1,0,1):
            if (ix,iy)==(0,0):
                continue
            a=(top if (ix,iy)==(0,1) else all_tiles)*(1-ease(fold,.87,.988))
            if ix:
                a*=1-ease(fold,.457,.634)
            if a<=0:
                continue
            # First close the three columns, then the three rows. Each plate
            # rotates briefly as it is lifted from its mounting. The
            # registered points remain in the same sockets throughout.
            fu=ease(fold,0,.633)
            fv=ease(fold,.371,1)
            u,v=ix*5*d*(1-fu),-iy*5*d*(1-fv)
            tilt_x=.783*abs(ix)*sin(pi*fu)
            tilt_y=.747*abs(iy)*sin(pi*fv)
            c.save()
            c.translate(CX+u,CY+v)
            c.scale(cos(tilt_x),cos(tilt_y))
            c.translate(-CX,-CY)
            grid(c,5,d,.66*a,0)
            c.restore()
            moved=(CX+u+(x-CX)*cos(tilt_x),CY+v)
            dot(c,moved,TEAL,12,a)
            if fold:
                line(c,moved,(x+ix*5*d,y-iy*5*d),TEAL,2.4,.69*a,[6,6])
    grid(c,5,d,1,1-ease(zoom,.058,.457))
    if top:
        arrow(c,(x+34,y-5*d+9),(x+34,y-9),GOLD,3.5,top*(1-all_tiles),17)
    q=2.47*d
    if zoom:
        c.rectangle(CX-q,CY-q,2*q,2*q)
        c.set_line_width(2.8)
        paint(c,BLUE,.72*ease(zoom,.645,1))
        c.stroke()
    dot(c,(x,y),TEAL,mix(16,12,zoom))
    ring(c,(x,y),mix(31,22,zoom),TEAL,3.1)
    accent(c,(x,y),TEAL,ease(fold,.664,.984),30)
    for y0,txt,a in [(2,'(4,2)',1),(7,'(4,7)',top),(-3,'(4,-3)',all_tiles)]:
        tex(c,txt,(x-117,y-(y0-2)*d-26),41,WHITE,
            a*ease(zoom,.78,1)*(1-ease(fold,0,.229)))


def remainders(c,t):
    """Nine groups of five leave exactly the four dots in the left column."""
    a=window(t,.276,.354,.636,.694)
    if not a:
        return
    compact=ease(t,.356,.478)
    # Ten columns of five dots on the right. The last has a single vacancy.
    for j in range(4):
        dot(c,(RX-261+22*j,739),PINK,6.9,a,False)
    for k in range(10):
        if k<9:
            x=RX-43+31*k
            f=ease(t,.333+k*.009,.389+k*.009)
            line(c,(x,824),(x,824-125*f),TEAL,20,a*.35*f*(1-ease(t,.411,.521)))
        for j in range(4 if k==9 else 5):
            x=RX-43+31*k
            y=812-j*24
            col=GOLD if k==9 else GREY
            if k<9:
                f=ease(t,.358+k*.009,.439+k*.009)

                alpha=a*(1-.997*f)
            else:
                x,y=lerp((x,y),(RX+136+22*j,739),compact)
                alpha=a
            dot(c,(x,y),col,6.7 if k==9 else 4.7,alpha,False)
    tex(c,r'49=9\cdot5+4',(RX,914),57,TEAL,window(t,.427,.51,.63,.704))


def compare(c,t):
    equation(c)
    tex(c,r'5\times5',(RX,512),102,WHITE,1-ease(t,.01,.097))
    zoom=ease(t,.654,.8)
    if zoom:
        copies(c,zoom,ease(t,.796,.87))
    else:
        grid(c)
        cross_slide(c,t)
        dot(c,xy(4,2),TEAL,16,ease(t,.148,.195))
    if zoom:
        guide_pair(c,1-ease(zoom,0,.085))
    k=window(t,.113,.168,.626,.701)
    tex(c,'(4,2)',(RX,283),70,TEAL,k)
    a=window(t,.173,.235,.621,.691)
    b=window(t,.237,.321,.621,.691)
    tex(c,r'2^2',(RX-228,414),67,PINK,a)
    tex(c,r'4^3-4\cdot4+1',(RX+169,414),57,GOLD,b)
    for x,col,v in ((RX-228,PINK,a),(RX+169,GOLD,b)):
        line(c,(x-132,487),(x+132,487),col,2.7,v*.55)
    tex(c,'4',(RX-228,574),84,PINK,a)
    tex(c,'49',(RX+169,574),84,GOLD,b)
    tex(c,r'\ne',(RX-28,574),72,WHITE,window(t,.321,.354,.411,.446))
    tex(c,r'\equiv',(RX-28,574),72,TEAL,window(t,.453,.49,.621,.691))
    remainders(c,t)
    tex(c,r'7^2=49',(RX,420),75,WHITE,ease(t,.713,.799))
    tex(c,r'(4,7)\ \rightarrow\ (4,2)',(RX,602),70,TEAL,ease(t,.788,.885))
    tex(c,r'\mathrm{mod}\;5',(RX,735),48,GREY,ease(t,.836,.919))



@lru_cache(None)
def _fraction_axis(expression):
    """Locate the widest horizontal stroke in the tight LaTeX mask.
    Numerators and denominators have different heights.  Registering the
    bar, rather than the image centre, keeps all fractions on the same axis.
    """
    from ink import _glyphs
    image = _glyphs(expression, False)
    rows = np.asarray(image).sum(axis=1)
    bar = np.flatnonzero(rows > .88 * rows.max())
    return (image.height - bar[0] - bar[-1] - 1) / 240.


def fraction_on_axis(c, numerator, denominator, x, y, size, color, opacity):
    if opacity <= 0:
        return
    expression = rf'\dfrac{{{numerator}}}{{{denominator}}}'
    tex(c, expression, (x, y + size*_fraction_axis(expression)), size, color, opacity)


def fractions(c,t):
    equation(c)
    old=1-ease(t,.358,.454)
    if old>0:
        with layer(c,old):
            copies(c,1,1,ease(t,.019,.162),ease(t,.203,.426))
        tex(c,r'7^2=49',(RX,420),75,WHITE,1-ease(t,.008,.068))
        tex(c,r'(4,-3)\ \rightarrow\ (4,2)',(RX,420),70,TEAL,ease(t,.077,.162)*old)
        tex(c,r'(4,7)\ \rightarrow\ (4,2)',(RX,602),70,TEAL,old)
        tex(c,r'\mathrm{mod}\;5',(RX,735),48,GREY,old)
    a=1-ease(t,.863,.901)
    n=3*ease(t,.597,.706)+3*ease(t,.713,.82)
    dial(c,n,ease(t,.429,.546),ease(t,.881,.998),True)
    tex(c,r'\dfrac{1}{2}\equiv',(RX-39,339),72,WHITE,ease(t,.46,.541)*a)
    tex(c,'?',(RX+84,338),72,WHITE,window(t,.472,.546,.798,.825))
    tex(c,'3',(RX+84,340),72,TEAL,window(t,.826,.847,.879,.932))
    tex(c,r'2\cdot\,?\;\equiv\;1',(RX,551),68,WHITE,window(t,.53,.611,.66,.706))
    tex(c,r'2\cdot3=6\equiv1',(RX,551),68,GOLD,ease(t,.715,.779)*a)
    tex(c,r'\mathrm{mod}\;5',(RX,735),49,GREY,ease(t,.524,.609)*a)

    tex(c,'+3',(CX-76,CY),66,TEAL,ease(t,.604,.694)*a)
    tex(c,'+3',(CX+70,CY),66,GOLD,ease(t,.74,.82)*a)
    accent(c,clock(1),TEAL,ease(t,.795,.879),33)


def sweep(c,p,progress,a=1):
    """Match the scanner's position to the exact column being revealed."""
    d=568/(p-1)
    grid(c,p,d,a)
    x=226+568*clamp(progress/.81)
    alpha=a*window(progress,0,.05,.819,.95)
    carriage(c,x,231,839,alpha)
    line(c,(x,233),(x,837),GOLD,3,.7*alpha)
    for j,y in points(p):
        k=progress-.81*j/(p-1)
        u=ease(k,0,.08)
        pos=xy(j,y,p,d)
        dot(c,pos,TEAL,min(16,d*.36)*u,u*a)
        accent(c,pos,TEAL,ease(k,.01,.147),min(18,d*.4),alpha*.71)
    over=ease(progress,.834,.98)
    ring(c,(868,166),42,TEAL,3,over*a)
    tex(c,r'\mathcal{O}',(868,166),54,TEAL,over*a)


def scan(c,t):
    equation(c)
    grid(c,squares=window(t,.026,.08,.69,.757))
    hx=(1067,1353,1666)
    head=window(t,.02,.09,.691,.741)
    for x,txt,col in zip(hx,('x','x^3-4x+1','y'),(GOLD,TEAL,PINK)):
        tex(c,txt,(x,280),52,col,head)
    line(c,(1002,330),(1779,330),GREY,2,head*.74)
    # Read across from the square column to each candidate y, then record
    # the matches in a single row. A grey cross is one failed substitution.
    tex(c,r'4\equiv -1\ \mathrm{(mod\ }5\mathrm{)}',(RX,625),58,PINK,
        window(t,.134,.149,.172,.19))
    for j in range(5):
        k=t-(.056+j*.13)
        y=379+j*83
        u=window(k,0,.022,.117,.133)
        hits=[m for m in range(5) if (j,m) in points(5)]
        rhs=(j**3-4*j+1)%5
        line(c,(1002,y+33),(1779,y+33),GOLD,3,u*.7)
        carriage(c,xy(j,0)[0],231,839,u)
        line(c,xy(j,0),xy(j,4),GOLD,4,u*.55)
        tex(c,j,(hx[0],y),49,GOLD,ease(k,0,.022)*head)
        tex(c,rhs,(hx[1],y),49,TEAL,ease(k,.012,.038)*head)
        if not hits:
            tex(c,r'\varnothing',(hx[2],y),48,PINK,ease(k,.083,.109)*head)
        for m in range(5):
            x0,y0=xy(j,m)
            delay=.032+.011*m
            q=ease(k,delay,delay+.024)
            if m in hits:
                h=hits.index(m)
                ring(c,(83,y0),28,TEAL,3,u*q)
                line(c,(200,y0),(x0,y0),TEAL,3,u*q)
                dot(c,(x0,y0),TEAL,16*q,q)
                accent(c,(x0,y0),TEAL,ease(k,delay+.009,delay+.065),19)
                tex(c,m,(hx[2]+(2*h-1)*23,y),49,PINK,q*head)
                if h:
                    tex(c,',',(hx[2],y+15),48,PINK,q*head)
            else:
                for s in (-1,1):
                    line(c,(x0-11,y0+s*11),(x0+11,y0-s*11),GREY,3,u*q*.87)
        if not j:
            ring(c,xy(0,4),33,PINK,3.6,window(t,.135,.145,.172,.186))
    extra=ease(t,.822,.877)
    ring(c,(868,166),42,TEAL,3,extra)
    tex(c,r'\mathcal{O}',(868,166),54,TEAL,extra)
    # Count a copy of every actual point, keeping the original on the grid.
    # The point at infinity is a ninth token in its own group.
    vis=1-ease(t,.925,.963)
    if vis>0:
        runner(c,453,RX-312,RX+143,vis*ease(t,.723,.793),True)
        runner(c,453,RX+217,RX+279,vis*ease(t,.823,.883),True)
    for j,(x,y) in enumerate(points(5)):
        z=ease(t,.724+j*.008,.791+j*.008)
        dst=(RX-286+58*j,453)
        transfer(c,xy(x,y),dst,z,TEAL,-88,vis,13)
        jewel(c,dst,TEAL,14,vis*ease(z,.91,1))
    z=ease(t,.853,.902)
    dst=(RX+248,453)
    transfer(c,(868,166),dst,z,WHITE,-62,vis,13)
    jewel(c,dst,WHITE,14,vis*ease(z,.91,1))
    line(c,(RX-301,506),(RX+135,506),TEAL,3,vis*ease(t,.798,.847))
    line(c,(RX+219,506),(RX+277,506),WHITE,3,vis*ease(z,.75,1))
    tex(c,'8',(RX-83,601),78,TEAL,vis*ease(t,.777,.824))
    tex(c,'+',(RX+177,601),69,WHITE,vis*ease(t,.843,.879))
    tex(c,'1',(RX+248,601),78,WHITE,vis*ease(t,.872,.905))
    tex(c,'N_5=9',(RX,547),83,TEAL,ease(t,.963,.998))


# Start time, duration, and prime index for the scans in paragraph 4.
STOPS=((.094,.276,2),(.394,.158,3),(.559,.117,4),(.684,.096,5),
       (.786,.080,6),(.865,.074,7),(.935,.064,8))


def bars(c,t,move=0,baseline=0,ratio=0,focus=None,dim=0,a=1):
    """Each colored line is as many pixels long as its count, up to a
    common scale. White ticks are the p+1 comparison. After division each
    row has its own unit and the vertical dotted line marks one."""
    base = 1122-870*move
    top = 264-62*move
    tex(c,'p',(base-82,top-85),53,GOLD,ease(t,.06,.192)*a)
    tex(c,'N_p',(base+287,top-85),56,TEAL,ease(t,.06,.192)*(1-ease(ratio,0,.47))*a)
    tex(c,r'N_p/p',(base+287,top-85),56,TEAL,ease(ratio,.47,.97)*a)
    for j,(p,n) in enumerate(zip(PRIMES,N)):
        y=top+86*j
        z = ease(t,.36,.465) if j==0 else ease(t,.03,.16) if j==1 else (
            ease(t,STOPS[j-2][0],sum(STOPS[j-2][:2])))
        if z<=0: continue
        high = 1 if focus is None else max(0.,1-abs(j-focus))
        op = a*(1-dim*(1-high))
        w = mix(17.6,204/p,ratio)
        tex(c,p,(base-82,y),49,GOLD,z*op)
        abacus(c,base,y,n,w,z,op,ratio,dim*(1-high))
        v=base+(p+1)*w
        line(c,(v,y-21),(v,y+21),WHITE,5,z*op*baseline)
        alpha=ease(z,.77,1)*op
        tex(c,n,(base+588,y),51,WHITE,alpha*(1-ease(ratio,.01,.27)))
        tex(c,f'{n}/{p}',(base+588,y),47,WHITE,alpha*ease(ratio,.32,1))
    if ratio:
        line(c,(base+204,top-44),(base+204,top+727),WHITE,3,ratio*a*.79,[6,9])
        tex(c,'1',(base+204,top+771),49,WHITE,ratio*a)


def primes(c,t):
    tex(c,EQUATIONS[2],(RX,mix(145,85,ease(t,0,.128))),63,BLUE)
    tex(c,'N_5=9',(RX,547),83,TEAL,1-ease(t,.007,.074))
    transitions=(0,)+tuple(s for s,d,j in STOPS)
    for j,(start,end) in enumerate(zip(transitions,transitions[1:]+(1.1,))):
        if not start<=t<end:
            continue
        # Remove the old axes before the next numbers occupy their places.
        a=(ease(t,start,start+.012) if j else 1)*(1-ease(t,end-.012,end))
        u=clamp((t-start)/(STOPS[j-1][1]*.81)) if j else 1
        sweep(c,PRIMES[j+1],u,a)
        tex(c,f'p={PRIMES[j+1]}',(CX,131),67,GOLD,a*ease(t,.01,.056))
        ring(c,(1040,264+86*(j+1)),38,GOLD,3,a*window(u,.12,.36,.78,1))
    bars(c,t)


def normalize(c,t):
    # Move the count chart only after the previous coordinate labels clear.
    old=1-ease(t,0,.078)
    if old:
        sweep(c,29,1,old)
        tex(c,'p=29',(CX,131),67,GOLD,old)
    move=ease(t,.071,.209)
    tex(c,EQUATIONS[2],(RX,mix(85,148,ease(move,.59,1))),63,BLUE,
        1-ease(t,.551,.606))
    ratio=ease(t,.458,.606)
    bars(c,1,move,window(t,.299,.349,.421,.456),ratio)

    # Show the two roots as a pair joined by a vertical segment. The empty
    # column still has five candidates, but all five remain dark.
    a=window(t,.17,.205,.286,.315)
    if a:
        for j in range(5):
            left=RX+114*(j-2)
            u=ease(t,.183+.013*j,.214+.013*j)
            ys=[m for m in range(5) if (j,m) in points(5)]
            if ys:
                oval(c,(left,621-38.5*sum(ys)),22,38.5*(ys[1]-ys[0])+16,2,a*u,STEEL)
                line(c,(left,621-77*ys[0]),(left,621-77*ys[1]),TEAL,4,a*u*.72)
            for m in range(5):
                good=m in ys
                dot(c,(left,621-77*m),FAINT,7,a,False)
                if good:
                    jewel(c,(left,621-77*m),TEAL,15,a*u)
            tex(c,len(ys),(left,715),61,TEAL if ys else GREY,a*u)
    b=window(t,.313,.352,.415,.449)
    tex(c,'p+1',(RX,405),90,WHITE,b)
    for j in range(5):
        dot(c,(RX-210+75*j,540),TEAL,13,b)
    tex(c,'+',(RX+155,540),55,WHITE,b)
    ring(c,(RX+248,540),40,TEAL,3,b)
    tex(c,r'\mathcal{O}',(RX+248,540),50,TEAL,b)
    tex(c,r'\dfrac{N_p}{p}',(RX,436),87,TEAL,window(t,.453,.511,.552,.616))
    # Raise a new factor from its source row. Each travels horizontally,
    # then drops into its own slot without crossing any settled fraction.
    for j,(p,n) in enumerate(zip(PRIMES[:3],N[:3])):
        u=t-.592-j*.105
        z=ease(u,0,.139)
        x=RX-198+j*198
        y=202+86*j
        x1=mix(938,x,ease(u,0,.077))
        y1=mix(y,541,ease(u,.057,.139))
        line(c,(920,y),(x1,y),GOLD,2.4,window(u,0,.036,.058,.099)*.55,[5,9])
        fraction_on_axis(c,n,p,x1,y1,mix(45,81,z),WHITE,ease(z,0,.27))


@lru_cache(None)
def data():
    with Path(__file__).with_name('residues_data.csv').open() as src:
        records=reader(src)
        next(records)
        rows=tuple(tuple(map(float,row)) for row in records)
    assert rows[-1][0]==999983
    for j,(p,n) in enumerate(zip(PRIMES,N)):
        assert rows[j][0] == p
        assert abs(rows[j][3]/(rows[j-1][3] if j else 1)-n/p) < 1.e-8
    return rows


def prefix(c,t):
    for j,(p,n) in enumerate(zip(PRIMES[:3],N[:3])):
        x=RX-198+198*j
        y=mix(541,138,ease(t,.208,.341))
        opacity=1-ease(t,.329,.402)
        fraction_on_axis(c,n,p,x,y,mix(81,56,ease(t,.224,.336)),WHITE,opacity)
        if j:
            tex(c,r'\cdot',(x-99,y),92,GOLD,opacity*ease(t,.071*j,.071*j+.046))
    tex(c,'=7.2',(RX,728),75,PINK,window(t,.19,.225,.242,.286))


# The first nine steps are individually timed to match the visible factors.
def product(c,t):
    z=ease(t,.249,.394)
    focus=(ease(t,.058,.124)+ease(t,.146,.224)
           +5*ease(t,.508,.721)+ease(t,.780,.849))
    bars(c,1,1,ratio=1,focus=focus,dim=.66*ease(t,0,.045))
    prefix(c,t)
    if t<.249:
        return
    # The good-prime condition is shown only while discussing the exclusions.
    a=window(t,.406,.444,.493,.538)
    tex(c,r'p\ne 2,229',(RX,144),63,GREY,a)
    j=floor(focus)
    u=focus-j
    x0,y0,w,h=1020,855,739,573
    point=lambda p,v: (x0+w*p/31,y0-h*v/40)
    small_axes(c,z)
    pts=[point(0,1)]
    last=1
    for k in range(j+1):
        p,value=data()[k][0],data()[k][3]
        pts.extend([point(p,last),point(p,value)])
        last=value
    if j+1<len(PRIMES):
        p=PRIMES[j+1]
        value=data()[j+1][3]
        pts.append(point(mix(PRIMES[j],p,ease(u,0,.514)),last))
        if u>.514:
            pts.append(point(p,mix(last,value,ease(u,.514,1))))
    elif t>.872:
        pts.append(point(mix(29,30,ease(t,.872,.99)),last))
    # The first three factors become the first three jumps. Keep the tip
    # on the actual trace until the staircase catches up with the numbers.
    k=z*(len(pts)-1)
    tip=lerp(pts[int(k)],pts[min(len(pts)-1,int(k)+1)],k-int(k))
    path(c,pts,PINK,6,z,z)
    dot(c,tip,PINK,13,ease(z,.12,.45))
    active=window(t,.504,.546,.917,.987)
    line(c,tip,(tip[0],y0),GOLD,2.9,active*.7,[7,9])
    dot(c,(tip[0],y0),GOLD,7,active)
    if active:
        for k in range(1,len(PRIMES)):
            delta=focus-k
            alpha=window(delta,-.51,.05,.14,.57)
            if not alpha:continue
            p=PRIMES[k]
            prev=point(p,data()[k-1][3])
            nxt=point(p,data()[k][3])
            u=ease(delta,-.486,0)
            links(c,prev,lerp(prev,nxt,u),alpha*active,GOLD)
    # A bar over one contributes an upward jump, one under it a drop.
    # The matching gold segment begins at exactly the unit reference.
    for m,(p,n) in enumerate(zip(PRIMES,N)):
        a=active*max(0,1-abs(focus-m))
        y=202+86*m
        line(c,(456,y),(252+204*n/p,y),GOLD,11,a)
        dot(c,(252+204*n/p,y),GOLD,10,a)
    for k in range(j):
        dot(c,point(PRIMES[k],data()[k][3]),PINK,6,ease(z,(2*k+1)/6,(2*k+2)/6) if k<3 else 1,False)
    if t>.504:
        a=window(t,.546,.577,.918,.986)
        # No integer cutoff represents a partly drawn jump.
        if j==7:
            a*=1-ease(u,.522,.85)
        q=j
        # The lower limit adds 15 pixels to the cropped product centre.
        # Line up the approximate sign with its fraction bar at y=135.
        tex(c,rf'\displaystyle\prod_{{p\leq {PRIMES[q]}}}\frac{{N_p}}{{p}}',
            (RX-121,150),62,GOLD,a)
        tex(c,rf'\approx {data()[q][3]:.2f}',(RX+121,131),62,PINK,a)
    if t>.749:
        # The tick at one now lies to the right of the new factor.
        a=window(t,.749,.819,.92,.994)
        line(c,(456,873),(456,907),GOLD,4,a)
        line(c,(408,873),(408,907),GOLD,4,a)
        line(c,(771,925),(909,925),GOLD,3.5,a)
        x,y=point(29,data()[7][3])
        v=point(29,data()[8][3])[1]
        arrow(c,(x+29,y),(x+29,v),GOLD,4,a*ease(u if j==7 else 1,.51,1))


def small_axes(c,a):
    if a<=0: return
    x0,y0,w,h=1020,855,739,573
    line(c,(x0,y0),(x0+w,y0),GREY,3,a)
    line(c,(x0,y0),(x0,y0-h),GREY,3,a)
    for v in [0,10,20,30,40]:
        tex(c,v,(x0-30,y0-v*h/40),39,GREY,a,'right')
        if v:
            line(c,(x0,y0-v*h/40),(x0+w,y0-v*h/40),FAINT,1.7,a*.83,[6,10])
    for p in [3,7,13,23,29]:
        tex(c,p,(x0+w*p/31,y0+57),40,GREY,a)
    tex(c,'X',(x0+w+47,y0),55,GOLD,a)


LEVELS=(3.25,64,620)
TICKS=(3,60,600)
XMIN, XMAX=634,1775
YBASE=(329,615,901)
HEIGHT=209
LIMIT=log(1.e6)


def chart_x(x):
    return XMIN+(XMAX-XMIN)*(log(x)/LIMIT)


def chart_y(r,v):
    return YBASE[r]-HEIGHT*v/LEVELS[r]


@lru_cache(None)
def trace(r):
    # No interpolation between the individual early prime jumps. Later
    # values sample the running product on a log-spaced horizontal grid.
    pts=[(XMIN,chart_y(r,1))]
    for row in data():
        x=chart_x(row[0])
        if row[0] <= 500:
            pts.append((x,pts[-1][1]))
        pts.append((x,chart_y(r,row[r+1])))
    return pts+[(XMAX,pts[-1][1])]


def intro_plot(c,t):
    """Reproject the initial linear staircase onto its log-X position."""
    k=ease(t,.062,.281)
    if k==1:
        return
    a=1-ease(t,0,.113)
    if a:
        bars(c,1,1,ratio=1,focus=8,dim=.66,a=a)
    small_axes(c,1-ease(k,0,.26))
    last=1
    x0,y0,w,h=1020,855,739,573
    def place(p,v):
        return lerp((x0+w*p/31,y0-h*v/40),
                    (chart_x(max(p,1)),chart_y(2,v)),k)
    pts=[place(0,1)]
    for j,p in enumerate(PRIMES):
        pts.append(place(p,last))
        last=data()[j][3]
        pts.append(place(p,last))
    pts.append(place(30,last))
    if k:
        ox,oy=place(0,0)
        line(c,(ox,oy),(mix(x0+w,XMAX,k),oy),GREY,3,
            window(k,0,.25,.65,.99))
        line(c,(ox,oy),(ox,mix(y0-h,YBASE[2]-HEIGHT,k)),GREY,3,
            window(k,0,.25,.65,.99))
    path(c,pts,PINK,mix(6,3.7,k))
    for j,p in enumerate(PRIMES):
        dot(c,place(p,data()[j][3]),PINK,6,1-k,False)
    dot(c,pts[-1],PINK,mix(13,9,k))


def plot(c,r,a=1,end=1,guide=0,rank=0,same=0):
    if not a: return
    col=COLORS[r]
    lo=YBASE[r]
    tick=chart_y(r,TICKS[r])
    line(c,(XMIN,lo),(XMAX,lo),GREY,2.8,a)
    line(c,(XMIN,lo),(XMIN,lo-HEIGHT),GREY,2.8,a)
    line(c,(XMIN,tick),(XMAX,tick),FAINT,1.65,a*.78,[6,10])
    tex(c,TICKS[r],(XMIN-20,tick),44,GREY,a,'right')
    tex(c,'0',(XMIN-20,lo),38,GREY,a,'right')
    for k in range(1,7):
        x=chart_x(10**k)
        line(c,(x,lo+2),(x,lo-HEIGHT),FAINT,1.75,a*.47)
    if r==2:
        for k in range(7):
            txt = ('1','10')[k] if k<2 else rf'10^{{{k}}}'
            tex(c,txt,(chart_x(10**k),lo+50),45,GREY,a)
        tex(c,'X',(XMAX+61,lo),56,GOLD,a)
    tex(c,EQUATIONS[r],(313,lo-135-70*ease(same,0,.6)),53,col,a)
    tex(c,rf'\mathrm{{rank}}\;{r}',(313,lo-49),51,WHITE,rank*a*(1-ease(same,0,.47)))
    cap=XMIN+end*(XMAX-XMIN)
    track=trace(r)
    x,y=track[0]
    if end<1:
        # Slice where the moving right edge intersects the plotted polyline.
        j=1
        while j<len(track) and track[j][0] <= cap:
            j+=1
        x,y=track[j-1]
        xx,yy=track[j]
        y=mix(y,yy,clamp((cap-x)/max(.00001,xx-x)))
        x=cap
        track=track[:j]+[(x,y)]
    else:
        x,y=track[-1]
    path(c,track,col,3.7,a*(1-.31*guide))
    dot(c,(x,y),col,9,a*(1-.8*guide))
    if guide:
        # Reference fits are visual guides, not computed asymptotic constants.
        points=[(mix(XMIN,XMAX,q/100),chart_y(r,(2.12,3.8,2.88)[r]*
                 (LIMIT*q/100)**r)) for q in range(101)]
        c.save()
        c.set_dash([14,10])
        path(c,points,WHITE,4,guide*a,guide)
        c.restore()
    if same:
        # Mod 7 gives different point sets. Show both of them: the same
        # number of points needn't mean the same point-by-point picture.
        x=chart_x(7)
        y=chart_y(r,data()[2][r+1])
        line(c,(x,lo-HEIGHT),(x,lo),WHITE,2.5,same*a*.65,[6,9])
        ring(c,(x,y),24,WHITE,3,same*a)
        dot(c,(x,y),col,9,same*a)
        b=ease(same,.425,.79)*a
        for j in range(7):
            for m in range(7):
                good=(m*m-j**3+(1 if r==1 else 4)*j-1)%7==0
                q=(100+22*j,lo-4-22*m)
                dot(c,q,FAINT,3.6,b,False)
                if good:
                    dot(c,q,col,6.9,ease(same,.46+.035*j,.78+.035*j)*a,False)
        ring(c,(277,lo-125),20,col,2.4,b)
        tex(c,r'\mathcal{O}',(277,lo-125),27,col,b)
        tex(c,r'N_7=12',(404,lo-68),53,WHITE,ease(same,.74,1)*a)


def investigate(c,t):
    intro_plot(c,t)
    # The last prime included above is 29. Place the initial right edge
    # at 30, before the prime at 31 can change the product again.
    start=log(30)/LIMIT
    a=ease(t,.190,.279)
    end=mix(start,1,ease(t,.281,.649))
    if a:
        plot(c,2,a,end)
    if t>.28:
        x=mix(XMIN,XMAX,end)
        alpha=window(t,.294,.369,.612,.663)
        line(c,(x,901),(x,592),GOLD,3,alpha*.71,[9,13])
        dot(c,(x,901),GOLD,8,alpha)
    for r in [0,1]:
        a=ease(t,.652+r*.045,.78+r*.041)
        if a:
            plot(c,r,a,ease(t,.665+r*.041,.86+r*.041))
    tex(c,r'\displaystyle\prod_{p\leq X}\frac{N_p}{p}',(318,323),86,WHITE,
        window(t,.113,.202,.546,.638))
    # One constant horizontal step equals an entire decade of X. Tie each
    # end of an arrow to the two actual tick marks; leave a faint ruler.
    rail=1-ease(t,.631,.69)
    blackboard(c,end,window(t,.264,.321,.618,.676))
    for k in range(1,6):
        # Trace, decade ruler and bright band all share one coordinate.
        decade=6*end-k
        u=clamp(decade)*ease(t,.278,.329)
        a=window(decade,-.16,.2,.83,1.23)*rail*ease(t,.278,.314)
        l,h=chart_x(10**k),chart_x(10**(k+1))
        if a:
            paint(c,GOLD,a*.068)
            c.rectangle(l,424,(h-l)*u,477)
            c.fill()
        arrow(c,(l+5,402),(mix(l+5,h-5,u),402),GOLD,4,(.49*rail+.51*a)*u)
        tex(c,r'\times 10',((l+h)/2,323),54,GOLD,.63*rail*u+.37*a)
        for x in (l,h):
            line(c,(x,415),(x,903),GOLD,2.6,.62*a,[6,10])
            dot(c,(x,901),GOLD,7,a,False)
    for r in range(3):
        v=window(t,.849+.026*r,.879+.026*r,.951+.012*r,.975+.012*r)
        y=chart_y(r,TICKS[r])
        line(c,(XMIN-9,y),(XMIN+78,y),COLORS[r],5,v)
        line(c,(XMIN-100,y+26),(XMIN-20,y+26),COLORS[r],3.2,v)


def powers(c,t):
    for r in range(3):
        t0=.018+.142*r
        fit=ease(t,t0,t0+.138)
        rank=ease(t,.509+.042*r,.55+.042*r)
        same=ease(t,.832,.946) if r else 0
        plot(c,r,guide=fit,rank=rank,same=same)
        # Put each growth law in the spot its rank will occupy next.
        law=('C',r'C\log X',r'C(\log X)^2')[r]
        b=window(t,t0+.036,t0+.106,.462+.042*r,.505+.042*r)
        tex(c,law,(313,YBASE[r]-49),52,WHITE,b)
    equal_counts(c,t)
    tex(c,r'C\,(\log X)^r',(1194,60),58,WHITE,window(t,.485,.62,.798,.891))


def draw(c,i,t):
    # Most time is spent explaining the first column of the grid. The next
    # four columns run faster, with identical geometry but less repetition.
    beats = {
      0: ((.12,.047),(.45,.204),(.678,.538),(.774,.653),(.813,.744)),
      1: ((.086,.147),(.271,.246),(.379,.338),(.497,.520),(.764,.676),(.875,.790)),
      2: ((.217,.051),(.318,.143),(.432,.394),(.467,.451),(.658,.588),(.845,.826)),
      3: ((.12,.058),(.266,.134),(.419,.170),(.531,.206),(.624,.302),(.769,.689),(.89,.885)),
      4: ((.170,.09),(.430,.375),(.541,.55),(.662,.68)),
      5: ((.13,.149),(.253,.192),(.434,.280),(.564,.345),(.674,.432),(.846,.588),(.945,.83))
    }
    if i in beats:
        p,q = zip(*(((0,0),)+beats[i]+((1,1),)))
        t=float(np.interp(t,p,q))
    (wrap,compare,fractions,scan,primes,normalize,product,investigate,powers)[i](c,t)
