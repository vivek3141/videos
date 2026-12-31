"""From the third intersection to addition on y² = x³ - 4x + 1.

The chord, the two branches of the cubic, the coordinates used to plot
the third intersection and the reflection are all in the same chart.
"""
from math import cos, sin, pi, sqrt
from typing import NamedTuple
from ink import *
import instruments as tools

P, Q, R = (0, 1), (2, 1), (-2, 1)
PQ, PP, PPQ = (-2, -1), (4, 7), (3, -4)
EQ = r'y^2=x^3-4x+1'
L, M, H = -2.114907541476756, .2541016883650524, 1.860805853111703
MID, RAD = (M+L)/2, (M-L)/2


def oval(t):
    x = MID - RAD*cos(t)
    return x, RAD*sin(t)*sqrt(H-x)


def outer(t):
    x = H + t*t
    return x, t*sqrt((x-L)*(x-M))


# Regular parametrizations through the three places where the tangent is vertical.
CURVES = ([oval(j*pi/132) for j in range(265)],
          [outer(j/58) for j in range(-115, 116)])


def bump(t, start, end):
    return sin(pi*clamp((t-start)/(end-start)))**2


def between(a, b, u):
    return View(*(mix(x, y, u) for x, y in zip(a,b)))


class View(NamedTuple):
    x: float
    y: float
    sx: float
    sy: float
    l: float = 70
    r: float = 1090
    top: float = 135
    bottom: float = 935

    def __call__(self, pt):
        return self.x+pt[0]*self.sx, self.y-pt[1]*self.sy

    def offset(self, pt, dx, dy):
        x, y = self(pt)
        return x+dx, y+dy

    def graph(self, c, reveal=1, a=1):
        if a <= 0:
            return
        x, y = self.x, self.y
        with clip(c, self.l, self.top, self.r-self.l, self.bottom-self.top):
            axes = a*clamp(4*reveal)
            line(c, (self.l, y), (self.r, y), FAINT, 2, axes)
            line(c, (x, self.top), (x, self.bottom), FAINT, 2, axes)
            ticks = axes*.82
            for i in range(-9, 10):
                if not i:
                    continue
                xx, yy = self((i, i))
                if self.l < xx < self.r:
                    line(c, (xx, y-7), (xx, y+7), FAINT, 2, ticks)
                if self.top < yy < self.bottom:
                    line(c, (x-7, yy), (x+7, yy), FAINT, 2, ticks)
            for pts in CURVES:
                path(c, [self(pt) for pt in pts], BLUE, 6, a, reveal)

    def secant(self, c, p, q, a=1, draw=1, color=WHITE, w=4):
        """Travel from p through q, then out to both edges of the plot."""
        if a <= 0 or draw <= 0:
            return
        x, y = self(p)
        xx, yy = self(q)
        dx, dy = xx-x, yy-y
        lo, hi = -1e8, 1e8
        for low, high, pos, d in [(self.l, self.r, x, dx),
                                   (self.top, self.bottom, y, dy)]:
            if abs(d) > 1e-7:
                v, u = sorted(((low-pos)/d, (high-pos)/d))
                lo, hi = max(lo, v), min(hi, u)
        if hi <= lo:
            return
        one = min(hi, 1)
        begin = mix(0, lo, ease(draw, .32, 1))
        end = one*ease(draw, 0, .62) + (hi-one)*ease(draw, .41, 1)
        line(c, (x+dx*begin, y+dy*begin), (x+dx*end, y+dy*end), color, w, a)

    def mark(self, c, p, color, a=1, pulse=0, text='', dx=0, dy=0, size=48):
        if a <= 0:
            return
        if pulse > 0:
            ring(c, self(p), 20+13*pulse, color, 3, a*pulse)
        dot(c, self(p), color, 12+3*pulse, a)
        if text:
            tex(c, text, self.offset(p, dx, dy), size, color, a)

    def reflect(self, c, target, u, a=1, color=GREEN):
        if a <= 0:
            return
        start = self((target[0], -target[1]))
        end = self(target)
        pos = lerp(start, end, u)
        line(c, start, pos, color, 3, .83*a, [9, 10])
        ring(c, start, 12, color, 3, u*a)
        dot(c, pos, color, 12, a)
        if 0 < u < 1:
            ring(c, pos, 13+15*sin(pi*u), color, 3, a*sin(pi*u))


CLOSE = View(555, 550, 180, 156, 70, 1090, 182, 941)
WIDE = View(960, 545, 265, 158, 105, 1815, 172, 941)
SLOPE = View(500, 614, 165, 100, 70, 1090, 178, 935)
THREE = View(782, 524, 225, 86, 100, 1820)
FOUR = View(722, 526, 213, 50, 100, 1820)
MERGED = View(555, 539, 135, 49, 70, 1090, 175, 941)


def head(c, a=1):
    tex(c, EQ, (530, 90), 56, BLUE, a)


def pair(c, g, ap=1, aq=1, pp=0, pq=0, labels=1):
    g.mark(c, P, GOLD, ap, pp)
    g.mark(c, Q, PINK, aq, pq)
    tex(c, 'P', g.offset(P, 53, -55), 48, GOLD, ap*labels)
    tex(c, 'Q', g.offset(Q, -65, -55), 48, PINK, aq*labels)


def _window(t,i,j,k,l):
    return ease(t,i,j)*(1-ease(t,k,l))


def _travel(c,p,q,u,col,a=1):
    """Run a highlight along the actual segment, preserving its endpoints."""
    if a<=0 or u<=0 or u>=1:
        return
    for i in range(5,-1,-1):
        dot(c,lerp(p,q,max(0,u-i*.019)),col,9-i,
            a*(1-i/6)*min(1,sin(pi*u)*4),False)


def _shade(c,points,col,opacity):
    if opacity<=0:
        return
    paint(c,col,opacity)
    c.move_to(*points[0])
    for pt in points[1:]:
        c.line_to(*pt)
    c.close_path()
    c.fill()


def _fold(c,g,target,u,a=1,marks=1):
    """Mark the two equal distances either side of the x axis."""
    x,y=target
    end=g(target)
    mirror=g((x,-y))
    foot=g((x,0))
    h=a*marks
    line(c,mirror,end,GREEN,2,h*.34,[6,9])
    line(c,(foot[0]-41,foot[1]),(foot[0]+41,foot[1]),GREY,3,.86*h)
    for sign in (-1,1):
        px,py=g((x,sign*y*.5))
        line(c,(px-9,py+4),(px+9,py-4),GREEN,3,h)
    ring(c,end,12,GREEN,3,h*.6*(1-u))
    g.reflect(c,target,u,a)


def check(c,g,t):
    """Read a value off each axis before naming the resulting point."""
    first=ease(t,.211,.33)
    second=ease(t,.575,.708)
    both=ease(t,.786,.932)
    for k,(name,pt,col,start,rise) in enumerate(
            [('P',P,GOLD,.142,first),('Q',Q,PINK,.527,second)]):
        x=pt[0]
        y=237+343*k
        foot=g((x,0))
        p=g(pt)
        u=ease(t,start,start+.059)
        z=u*(1-ease(t,.796,.916))
        # Turning the square root into a height gives two choices. Keep
        # the negative root as a hollow ghost when we take the positive.
        mirror=g((x,-1))
        zz=z*_window(t,start+.06,start+.1,start+.235,start+.308)
        far=lerp(foot,mirror,rise)
        ring(c,far,12,col,3,.67*zz)
        line(c,foot,far,col,2,.53*zz,[8,8])
        for j in range(1,10):
            for sign in (-1,1):
                f=lerp(foot,p,sign*j/10)
                wide=10 if j==5 else 5
                line(c,(f[0]-wide,f[1]),(f[0]+wide,f[1]),col,2,
                     (z if sign>0 else .53*zz)*ease(rise,j/10-.1,j/10))
        dot(c,foot,col,8,z)
        line(c,foot,lerp(foot,p,rise),col,3,z,[8,8])
        _travel(c,foot,p,rise,col)
        tex(c,str(x),g.offset((x,0),43 if k else -34,43),39,col,z)
        if k:
            line(c,p,lerp(p,g(P),rise),PINK,3,z*.65,[8,11])
            _travel(c,p,g(P),rise,PINK)
        tex(c,rf'y^2={x}^3-4\cdot {x}+1',(1460,y),56,WHITE,u)
        tex(c,r'y^2=1',(1460,y+105),56,col,ease(t,start+.08,start+.156))
        tex(c,f'({x},1)',(1460+65*both,y+206),57,col,ease(t,start+.151,start+.228))
        tex(c,name+'=',(1460-72,y+206),55,col,ease(t,.877,.949))
    pair(c,g,first,second,bump(t,.29,.481)+bump(t,.781,.892),
         bump(t,.642,.804)+bump(t,.878,.998),both)


def same_line(c, i, t):
    k = 0 if i == 0 else ease(t,.012,.195)
    g = between(CLOSE,WIDE,k)
    # Continue from the identical cubic at the end of curves.smooth.
    head(c,1-k)
    g.graph(c)
    if i==0:
        check(c,g,t)
        return
    if k<.266:
        with layer(c,1-ease(k,0,.266)):
            check(c,g,1)
    # Shift the two guide pins by one point-spacing, then redraft
    # the line from those anchors. The rule spans all three intersections.
    for repeat,begin,end in [(False,.118,.456),(True,.564,.911)]:
        w=_window(t,begin,begin+.077,end,end+.07)
        if w>0:
            p,q=(R,P) if repeat else (P,Q)
            low,high=(-3,2.5) if repeat else (-2.5,3)
            y=g(p)[1]
            with clip(c,85,180,1750,680),layer(c,w):
                dy=64*(1-w)
                tools.rule(c,(g((low,1))[0],y+dy),(g((high,1))[0],y+dy),49,110,not repeat)
                for loc,col in [(p,GREEN if repeat else GOLD),(q,GOLD if repeat else PINK)]:
                    tools.axle(c,(g(loc)[0],y+dy+34),17,col)
    # Keep pen and drawn endpoint together on each stroke.
    y=g(P)[1]
    for repeat in (False,True):
        start,turn,end=(.633,.783,.924) if repeat else (.174,.316,.416)
        if t<=start:
            continue
        alpha=_window(t,.595,.728,.874,.995) if repeat else 1-.69*bump(t,.548,.919)
        color=GOLD if repeat else WHITE
        strokes=((R,P),(P,Q)) if repeat else ((P,Q),(P,R))
        for j,(p,q) in enumerate(strokes):
            u=ease(t,start,turn) if j==0 else ease(t,turn,end)
            if not u:
                continue
            tip=lerp(g(p),g(q),u)
            if q==Q or q==R:
                at=end if j else turn
                edge=g.r if q==Q else g.l
                tip=lerp(tip,(edge,y),ease(t,at,at+.032))
            line(c,g(p),tip,color,5 if repeat else 4,alpha)
            _travel(c,g(p),g(q),u,color)
    pair(c,g,ease(k,0,.266),ease(k,0,.266)*(1-.75*bump(t,.554,.896)),
         bump(t,.72,.859),bump(t,.849,.983)+bump(t,.285,.391))
    g.mark(c,R,GREEN,ease(t,.39,.431),bump(t,.395,.546)+bump(t,.58,.713))
    tex(c,'(-2,1)',g.offset(R,-107,-61),50,GREEN,ease(t,.392,.49))
    tex(c,'y=1',(965,90),56,WHITE,ease(t,.21,.33))


def tilt(c, u, dot_a=1):
    """Rotate the line around (-2, 1). The remaining two dots follow E."""
    g = between(WIDE,SLOPE,u)
    x = 2+u
    y = sqrt(x**3-4*x+1)
    m = (y-1)/(x+2)
    z = m*m + 2-x
    x3 = (z, 1+m*(z+2))
    g.graph(c)
    g.secant(c,R,(x,y))
    g.mark(c,R,GREEN)
    g.mark(c,(x,y),PINK)
    g.mark(c,x3,GOLD,dot_a)
    tex(c,'(-2,1)',g.offset(R,-107,-61),50,GREEN,1-ease(u,0,.45))
    tex(c,'P',g.offset(x3,53,-55),48,GOLD,1-ease(u,0,.32))
    tex(c,'Q',g.offset((x,y),-65,-55),48,PINK,1-ease(u,0,.32))
    tex(c,'y=1',(965,90),56,WHITE,1-ease(u,0,.42))
    return g


A, B, C = R, (3,4), (-16/25,227/125)


def rational_line(c,g,t,a):
    g.mark(c,C,GOLD,a,bump(t,.32,.52))
    # Count the three vertical and the five horizontal unit intervals.
    p,q,foot=g(A),g(B),g((3,1))
    v,u=ease(t,.555,.657),ease(t,.645,.745)
    _shade(c,[p,foot,q],TEAL,.066*u*a)
    # Each of the five steps has exactly the same rise/run as the
    # original triangle. The intercept occurs after precisely two steps.
    for j in range(5):
        frac=ease(t,.707+.014*j,.758+.014*j)
        low,high=lerp(p,q,j/5),lerp(p,q,(j+1)/5)
        knee=(high[0],low[1])
        op=a*frac
        _shade(c,[low,knee,high],TEAL,.19*op)
        line(c,low,knee,GREEN,2.8,.82*op)
        line(c,knee,high,PINK,2.8,.82*op)
        dot(c,high,WHITE,4,.88*op,False)
    for n,start,end,col,phase in [(3,q,foot,PINK,v),(5,p,foot,GREEN,u)]:
        line(c,start,lerp(start,end,phase),col,3,phase*a)
        _travel(c,start,end,phase,col,a)
        for j in range(1,n):
            x,y=lerp(start,end,j/n)
            dx,dy=(8,0) if n==3 else (0,8)
            line(c,(x-dx,y-dy),(x+dx,y+dy),col,3,a*ease(phase,j/n-.05,j/n+.05))
    x,y=foot
    path(c,[(x-19,y),(x-19,y-19),(x,y-19)],WHITE,3,.72*u*a)
    tex(c,'3-(-2)',g.offset((.77,1),0,49),43,GREEN,u*a)
    tex(c,'4-1',g.offset((3,2.5),68,0),43,PINK,v*a)
    tex(c,'(-2,1)',g.offset(A,100,61),48,GREEN,a)
    tex(c,'(3,4)',g.offset(B,-109,-57),48,PINK,a)
    x=1470
    tools.formula(c,r'm=\dfrac{4-1}{3-(-2)}=\dfrac{3}{5}',(x,329),56,
                  (125,),(WHITE,GOLD),(a*ease(t,.615,.744),a*ease(t,.738,.814)))
    tex(c,r'1=\dfrac{3}{5}(-2)+b',(x,540),56,WHITE,a*ease(t,.798,.872))
    tex(c,r'b=\dfrac{11}{5}',(x,751),56,GOLD,a*ease(t,.87,.963))
    # Trace the intercept from the very point substituted in the equation.
    e=ease(t,.812,.932)
    base=(0,11/5)
    _travel(c,p,g(base),e,WHITE,a)
    line(c,g((0,0)),lerp(g((0,0)),g(base),e),WHITE,3,.64*e*a,[7,9])
    g.mark(c,base,WHITE,a*ease(t,.873,.938),bump(t,.868,.998))


def _coefficient(c,t,a):
    """Select one constant and two x's. There are three possible products."""
    x=1470
    show=a*_window(t,.306,.372,.556,.594)
    if show<=0:
        return
    # The factors stay fixed as the chosen terms change. Brackets are
    # separate from the terms, so neither the spacing nor the baseline jumps.
    # Each product is collected from three pieces. Send the constant
    # to the left of the two x's, then release the next choice.
    for i,ink in enumerate((GREEN,PINK,GOLD)):
        begin=.382+i*.05
        w=show*_window(t,begin,begin+.011,begin+.041,begin+.054)
        if not w:
            continue
        dest=x+172*(i-1)-42
        for k in range(3):
            start=x+172*(k-1)-42+(24 if i==k else -41)
            stop=dest+(-24 if i==k else 24)
            pts=[]
            for n in range(33):
                f=n/32
                pts.append((mix(start,stop,ease(f)),521+95*f))
            shade=ink if i==k else WHITE
            length=ease(t,begin,begin+.025)
            path(c,pts,shade,2.6,w*.57,length)
            dot(c,(mix(start,stop,ease(length)),521+95*length),shade,5,w,False)
    tools.formula(c,r'(x-x_1)(x-x_2)(x-x_3)=0',(x,469),48,(-252,-171,-79,0,93,173),
                  (WHITE,GREEN,WHITE,PINK,WHITE,GOLD,WHITE),(show,)*7)
    for j,col in enumerate((GREEN,PINK,GOLD)):
        mid=x+172*(j-1)-42
        on=_window(t,.382+j*.05,.394+j*.05,.43+j*.05,.439+j*.05)
        w=ease(t,.37,.393)*(1-ease(t,.524,.553))
        line(c,(mid-57,511),(mid-25,511),WHITE,3,show*w*(1-on))
        line(c,(mid-19,511),(mid+64,511),col,4,show*on)
        tex(c,rf'-x_{j+1}x^2',(mid,662),47,col,
            show*ease(t,.387+j*.05,.41+j*.05))


def roots(c,g,t,a):
    """Align the x coordinates, the factors and the x² coefficient."""
    for j,(pt,col) in enumerate([(A,GREEN),(B,PINK),(C,GOLD)]):
        u=ease(t,.174+j*.038,.256+j*.038)
        foot=g((pt[0],0))
        line(c,g(pt),lerp(g(pt),foot,u),col,3,a*u,[7,9])
        _travel(c,g(pt),foot,u,col,a)
        dot(c,foot,col,7,a*u)
        # The oval crosses directly below A. Keep this label to its right.
        dx=53 if j==0 else 0
        tex(c,f'x_{j+1}',(foot[0]+dx,foot[1]+51),49,col,a*u)
        g.mark(c,pt,col,a,bump(t,.393+j*.05,.433+j*.05))
    x=1470
    clear=1-ease(t,.659,.712)
    given=ease(t,.713,.758)
    tex(c,r'(mx+b)^2=x^3-4x+1',(x,228),53,WHITE,a*ease(t,.058,.164)*clear)
    tex(c,r'm=\dfrac{3}{5},\quad b=\dfrac{11}{5}',(x,248),58,WHITE,a*given)
    tex(c,'-2',g.offset((A[0],0),77,122),41,GREEN,a*given)
    tex(c,'3',g.offset((B[0],0),0,122),41,PINK,a*given)
    tex(c,r'x^3-m^2x^2-(4+2mb)x+1-b^2=0',(x,348),43,WHITE,a*ease(t,.165,.265)*clear)
    _coefficient(c,t,a)
    tex(c,r'x^3-(x_1+x_2+x_3)x^2+\cdots=0',(x,494),46,WHITE,
        a*ease(t,.592,.635)*clear)
    line(c,(1177,391),(1272,391),GOLD,4,a*_window(t,.38,.428,.668,.709))
    line(c,(1231,539),(1545,539),GOLD,4,a*_window(t,.594,.634,.668,.71))
    tex(c,r'x_1+x_2+x_3=m^2',(x,mix(664,428,ease(t,.68,.757))),56,GOLD,
        a*ease(t,.62,.672))
    tex(c,r'x_3=\dfrac{9}{25}-(-2)-3=-\dfrac{16}{25}',(x,618),55,GOLD,a*ease(t,.731,.844))
    tex(c,r'y_3=mx_3+b=\dfrac{227}{125}',(x,824),55,GOLD,a*ease(t,.83,.944))
    _travel(c,g((C[0],0)),g(C),ease(t,.79,.872),GOLD,a)
    u=ease(t,.874,.952)
    line(c,g(C),lerp(g(C),g((0,C[1])),u),GOLD,3,a*u,[6,7])
    dot(c,g((0,C[1])),GOLD,7,a*u)
    g.mark(c,C,GOLD,a,bump(t,.79,1))


def algebra(c,i,t):
    # Let the arithmetic clear before the camera travels back across it.
    u=ease(t,.015,.222) if i==2 else 1 if i==3 else 1-ease(t,.066,.164)
    g=tilt(c,u)
    a=ease(u,.6,1)*(1-ease(t,0,.063) if i==4 else 1)
    head(c,a)
    tex(c,'y=mx+b',(1470,100),56,WHITE,a)
    if i==2 or (i==3 and t<.065):
        rational_line(c,g,t if i==2 else 1,a*(1 if i==2 else 1-ease(t,0,.065)))
    if i>=3:
        roots(c,g,t if i==3 else 1,a)


def _hinge(c,g,t):
    """Fold the whole upper branch around the x axis, in parallel
    projection. At the end each reflected point sits on the lower branch."""
    turn=ease(t,.164,.324)
    a=_window(t,.164,.188,.311,.368)
    if not a:
        return
    def project(x,y,theta):
        return g((x+.21*y*sin(theta),y*cos(theta)))
    with clip(c,g.l,g.top,g.r-g.l,g.bottom-g.top):
        line(c,(g.l,g.y),(g.r,g.y),TEAL,3,.68*a)
        for pts in CURVES:
            upper=[p for p in pts if p[1]>=-1.e-10]
            moved=[project(*p,pi*turn) for p in upper]
            base=[g((upper[-1][0],0)),g((upper[0][0],0))]
            _shade(c,moved+base,TEAL,.13*a)
            path(c,moved,TEAL,5,a)
        for x,col in [(0,GOLD),(2,PINK),(-1.06,TEAL),(-1.64,TEAL),(2.22,TEAL)]:
            y=sqrt(x**3-4*x+1)
            sweep=[project(x,y,pi*k/64) for k in range(65)]
            path(c,sweep,col,2,.52*a,turn)
            dot(c,project(x,y,turn*pi),col,9 if col!=TEAL else 5,a,False)


def reflect(c,t):
    if t<.164:
        algebra(c,4,t)
        return
    g=WIDE
    u=ease(t,.331,.458)
    replace=ease(t,.21,.37)
    g.graph(c)
    _hinge(c,g,t)
    g.secant(c,P,Q,1-.67*replace)
    # Before reflecting the third point, let the viewer see that the
    # same rule would work for *either* of the two points we started with.
    f=(1-cos(pi*ease(t,.164,.324)))/2
    h=_window(t,.164,.20,.309,.386)
    for point,col in ((P,GOLD),(Q,PINK)):
        image=g((point[0],-point[1]))
        p=g(point)
        line(c,p,lerp(p,image,f),col,3,h*.72,[7,9])
        ring(c,image,12,col,3,h*f)
    pair(c,g,pp=bump(t,.462,.553),pq=bump(t,.49,.578))
    tex(c,'(-2,1)',g.offset(R,-107,-61),50,GREEN,1-replace)
    tex(c,'y=1',(965,90),56,WHITE,1-replace)
    _fold(c,g,PQ,u,marks=_window(t,.256,.335,.602,.728))
    tex(c,'(-2,-1)',g.offset(PQ,-130,65),48,GREEN,ease(t,.404,.481))
    tex(c,'P+Q',g.offset(PQ,121,64),50,GREEN,ease(t,.474,.549))
    if .546<t<.702:
        g.mark(c,PQ,GREEN,1,bump(t,.546,.702))
    # Move a copy of P horizontally to Q's x coordinate, then translate
    # the height by 1. Contrast the off-curve sum with the true y value.
    v=ease(t,.703,.808)
    fade=1-ease(t,.89,.993)
    pt=g((2,2))
    pos=lerp(g(Q),pt,v)
    _travel(c,g(P),g(Q),ease(t,.628,.716),GOLD)
    line(c,g(Q),pos,RED,3,v*fade,[7,10])
    ring(c,pos,14,RED,4,v*fade)
    gap=ease(t,.811,.882)*fade
    good=g(((1+sqrt(13))/2,2))
    line(c,pt,good,RED,3,gap,[5,7])
    ring(c,good,8,BLUE,3,gap)
    tex(c,'(2,2)',g.offset((2,2),-99,-47),47,RED,v*fade)
    tex(c,r'2^2\ne 2^3-4\cdot 2+1',(970,94),52,RED,ease(t,.792,.867)*fade)


def reuse(c,t):
    u=ease(t,0,.231)
    g=between(WIDE,THREE,u)
    g.graph(c)
    g.secant(c,P,Q,.33*(1-ease(t,.205,.421)))
    g.reflect(c,PQ,1,1-u)
    tex(c,'(-2,-1)',g.offset(PQ,-130,65),48,GREEN,1-u)
    g.mark(c,PQ,GREEN,1,bump(t,.061,.235))
    tex(c,'P+Q',g.offset(PQ,121,64),50,GREEN,1-ease(u,0,.27))
    tex(c,'P+Q',g.offset(PQ,-97,118),50,GREEN,ease(u,.68,1))
    # Preserve the common pivot, moving from the old chord to the new one.
    f=ease(t,.137,.265)
    # A hinged arm swings through P. Its end is the projection of
    # the old left intersection sliding down to its reflected point.
    intensity=_window(t,.103,.164,.258,.365)
    if intensity:
        hand=g((-2,1-2*f))
        with clip(c,g.l,g.top,g.r-g.l,g.bottom-g.top),layer(c,intensity):
            _shade(c,[g(P),g(R),hand],GOLD,.125)
            # Sliding steel insert compensates for the changing length.
            sliding=lerp(g(P),hand,.83*g.sx/(g.sx**2+(f*g.sy)**2)**.5)
            tools.rod(c,g(P),hand,12,tools.STEEL)
            tools.rod(c,g(P),sliding,18)
            tools.axle(c,g(P),26,GOLD)
            tools.axle(c,hand,19,GREEN)
    if 0<f<1:
        paint(c,GOLD,.8*sin(pi*f))
        c.set_line_width(3)
        c.arc_negative(*g(P),114,pi,pi-atan2(f*g.sy,g.sx))
        c.stroke()
    g.secant(c,PQ,P,1-.68*ease(t,.64,.839),ease(t,.265,.483))
    pair(c,g,1,1-u,bump(t,.091,.264))
    _travel(c,g(PQ),g(P),ease(t,.265,.377),WHITE)
    _travel(c,g(P),g((3,4)),ease(t,.377,.478),WHITE)
    v=ease(t,.63,.843)
    _fold(c,g,PPQ,v,ease(t,.426,.51),_window(t,.535,.626,.817,.933))
    tex(c,'(3,4)',g.offset((3,4),-112,-45),47,GREEN,
        ease(t,.495,.566)*(1-ease(t,.63,.712)))
    tex(c,'(3,-4)',g.offset(PPQ,-126,53),49,GREEN,ease(t,.78,.88))
    tex(c,'P+(P+Q)',(960,90),55,WHITE,ease(t,.154,.295))
    if t>.849:
        g.mark(c,PPQ,GREEN,1,bump(t,.849,1))


def _lens(c,g,s,m,t):
    """Magnify the actual cubic near P with the moving secant, including
    the second intersection S as it enters the field of view."""
    a=_window(t,.306,.423,.667,.755)
    if not a:
        return
    center=(390,821)
    radius=158
    cx,cy=g(P)
    # The ellipse on the main chart maps to a circle under the lens.
    mag=mix(242,592,ease(t,.433,.512))
    def zoom(pt):
        return center[0]+mag*pt[0],center[1]-mag*(pt[1]-1)
    with layer(c,a):
        c.save()
        c.translate(cx,cy)
        c.scale(1,g.sy/g.sx)
        ring(c,(0,0),g.sx*radius/mag,GREY,3,.72)
        c.restore()
        # Connect the two actual rims along their line of centers.
        dx,dy=center[0]-cx,center[1]-cy
        far=radius/(dx*dx+dy*dy)**.5
        near=(radius/mag)/((dx/g.sx)**2+(dy/g.sy)**2)**.5
        line(c,lerp((cx,cy),center,near),lerp(center,(cx,cy),far),GREY,2,.55,[6,8])
        c.save()
        c.arc(*center,radius,0,2*pi)
        c.clip()
        # As the secant settles, compare it to three of its earlier positions.
        for x in (-.6,-.33,-.16):
            y=sqrt(x**3-4*x+1)
            if s[0]>=x:
                k=(x*x-4)/(y+1)
                line(c,zoom((-.5,1-.5*k)),zoom((.5,1+.5*k)),GREY,2.5,
                     .49*ease(s[0],x,x+.06)*(1-ease(t,.543,.628)))
        curve=[zoom((x,sqrt(x**3-4*x+1))) for x in np.linspace(-.72,.25,181)]
        path(c,curve,BLUE,5)
        line(c,zoom((-.5,1-.5*m)),zoom((.5,1+.5*m)),WHITE,3.7)
        dot(c,zoom(s),PINK,11,1-ease(s[0],-.025,-.003))
        dot(c,zoom(P),GOLD,11)
        c.restore()
        tools.bezel(c,center,radius)
        # Subdivide the tiny angular gap between the secant and its
        # limiting tangent. The radial indices coincide as S reaches P.
        p=atan2(2,1)
        v=atan2(-m,1)
        def radial(angle,r):
            return center[0]+r*cos(angle),center[1]+r*sin(angle)
        for k in range(13):
            angle=p-k*.04
            line(c,radial(angle,radius-12),radial(angle,radius-(26 if k%3==0 else 20)),
                 GREY,2,.74)
        for angle,col in ((p,GOLD),(v,PINK)):
            line(c,radial(angle,radius-34),radial(angle,radius-9),col,4)


def double(c,t):
    u=ease(t,.005,.232)
    g=between(THREE,FOUR,u)
    g.graph(c)
    g.secant(c,PQ,P,.32*(1-u))
    g.reflect(c,PPQ,1,1-u)
    g.mark(c,PQ,GREEN,1-u,0,'P+Q',-97,118,50)
    tex(c,'(3,-4)',g.offset(PPQ,-126,53),49,GREEN,1-u)
    tex(c,'P+(P+Q)',(960,90),55,WHITE,1-ease(u,0,.35))
    tex(c,'P+P',(960,90),55,WHITE,ease(u,.46,1)*(1-ease(t,.74,.823)))
    # Rationalizing the difference quotient keeps the interpolated slope
    # well-conditioned, even in the last frame when the two points coincide.
    v=ease(t,.238,.539)
    x=-1+v
    y=sqrt(x**3-4*x+1)
    m=(x*x-4)/(y+1)
    z=m*m-x
    s=(x,y)
    a=ease(t,.09,.22)
    g.secant(c,(-1,1-m),P,(1-.66*ease(t,.735,.926))*a,ease(t,.116,.26))
    g.mark(c,s,PINK,a*(1-ease(v,.82,.995)),bump(t,.109,.25))
    tex(c,'S',g.offset(s,-45,-64),47,PINK,a*(1-ease(v,.71,.97)))
    g.mark(c,P,GOLD,1,bump(t,.518,.65),'P',53,-55)
    _lens(c,g,s,m,t)
    w=ease(t,.77,.921)
    _fold(c,g,(z,-m*z-1),w,ease(t,.207,.285),_window(t,.71,.775,.883,.969))
    _travel(c,g(P),g((4,-7)),ease(t,.604,.73),WHITE)
    if .66<t<.782:
        g.mark(c,(z,1+m*z),GREEN,1,bump(t,.66,.782))
    tex(c,'(4,-7)',g.offset((4,-7),-128,34),49,GREEN,
        ease(t,.667,.732)*(1-ease(t,.762,.814)))
    tex(c,'2P=(4,7)',(960,90),55,GREEN,ease(t,.822,.918))


def half(c, right, split, reunite, t):
    """Each camera arrives at x = 3 exactly on the seam between the two halves."""
    j = 1 if right else 0
    each = View(355+959*j,549,124,49,54+959*j,908+959*j,174,941)
    enter=View(2281,528,124,49,1974,2828) if right else FOUR
    g = between(between(enter,each,split),MERGED,reunite)
    x = 480+960*j
    first = PP if right else PQ
    x1 = (-1,3) if right else P
    x2 = P if right else Q
    second = Q if right else P
    key = r'\bigl(P+P\bigr)+Q' if right else r'P+\bigl(P+Q\bigr)'
    tex(c,key,(x,83),55,WHITE,ease(split,.65,1)*(1-ease(reunite,0,.36)))
    # Mark the pair that is evaluated first on each side.
    active=_window(t,.392,.455,.498,.548) if right else _window(t,.178,.232,.311,.37)
    dx=-54 if right else 54
    line(c,(x+dx-101,135),(x+dx+101,135),GREEN,3.6,active)
    # Let the right chart recede as the two coordinate markers align.
    # Clipping at the middle would cut through the moving branches.
    with clip(c,0,125,1920,830):
        g.graph(c,a=(1-ease(reunite,0,.61)) if right else 1)
        if split < 1 and not right:
            g.secant(c,(-1,3),P,.34*(1-split))
            g.reflect(c,PP,1,1-split)
        # Replay the two constructions in the order in which they are spoken.
        z=ease(t,.406,.637) if right else ease(t,.19,.447)
        u=ease(z,.218,.39)
        v=ease(z,.735,.982)
        disappear=1-ease(z,.368,.585)
        fading=1-ease(t,.634,.719)
        g.secant(c,x1,x2,disappear,ease(z,0,.218))
        _fold(c,g,first,u,ease(z,.128,.218)*disappear,.69)
        _travel(c,g(x2),g((first[0],-first[1])),ease(z,.072,.222),WHITE)
        g.mark(c,first,GREEN,ease(z,.39,.441)*fading,bump(z,.391,.563))
        tex(c,'2P' if right else 'P+Q',
            g.offset(first,-99 if right else 99,10 if right else 115),
            43,GREEN,ease(z,.351,.451)*fading)
        g.secant(c,first,second,fading,ease(z,.431,.732))
        _travel(c,g(first),g((3,4)),ease(z,.441,.729),WHITE)
        _fold(c,g,PPQ,v,ease(z,.684,.746)*fading,.69)
        ap=(1-ease(z,.346,.504)) if right else fading
        aq=fading if right else 1-ease(z,.346,.5)
        g.mark(c,P,GOLD,ap,bump(z,0,.234))
        # Allow the moving chart to enter before revealing its labels.
        plabel=g.offset(P,53,-55)
        qlabel=g.offset(Q,-65,-60)
        tex(c,'P',plabel,48,GOLD,ap*ease(1870-plabel[0],0,110))
        g.mark(c,Q,PINK,aq*split,bump(z,.406,.632) if right else bump(z,0,.234))
        tex(c,'Q',qlabel,44,PINK,aq*split*ease(1870-qlabel[0],0,110))
        g.mark(c,PPQ,GREEN,ease(z,.982,1),bump(t,.616,.701)+bump(t,.805,.94))
        # Retain the coordinates on both axes as the cameras register.
        opacity=ease(z,.885,1)*_window(t,.602,.669,.86,.936)
        for p in [(0,-4),(3,0)]:
            line(c,g(PPQ),g(p),GREEN,2.4,.65*opacity,[7,9])
            dot(c,g(p),GREEN,6,.8*opacity,False)
        tex(c,'(3,-4)',g.offset(PPQ,-99,47),46,GREEN,ease(z,.90,1)*(1-ease(t,.64,.704)))


def associate(c,t):
    u=ease(t,0,.131)
    v=ease(t,.68,.86)
    tex(c,'2P=(4,7)',(960,90),55,GREEN,1-ease(u,0,.46))
    # Register the two results along the same horizontal film line.
    # The cameras move independently, but the two crosshairs lock.
    z=_window(t,.612,.669,.825,.89)
    if z:
        y=MERGED(PPQ)[1]
        left=mix(727,960,v)
        right=mix(1686,960,v)
        line(c,(left,y),(right,y),GREEN,2,.61*z,[7,9])
        for x,sign in [(left,-1),(right,1)]:
            paint(c,GREEN,.85*z)
            c.set_line_width(3)
            angle=pi if sign<0 else 0
            c.arc(x,y,39,angle-pi*.45,angle+pi*.45)
            c.stroke()
            for k in (-1,1):
                line(c,(x,y+k*32),(x,y+k*48),GREEN,3,.66*z)
    half(c,False,u,v,t)
    half(c,True,u,v,t)
    tex(c,'P+(P+Q)=(P+P)+Q',(960,90),54,WHITE,ease(v,.48,1))
    tex(c,'(3,-4)',MERGED.offset(PPQ,-128,58),50,GREEN,ease(v,.925,1))


def infinite(c,g,visible=1,pulse=0):
    for s in (-1,1):
        y = g.top if s == 1 else g.bottom
        arrow(c,(g.x,g.y-s*g.sy),(g.x,y),WHITE,4,visible,26+10*pulse)
    line(c,g(P),g((0,-1)),WHITE,4,visible)
    g.mark(c,P,GOLD,visible,pulse,'P',53,-55)
    g.mark(c,(0,-1),PINK,visible,pulse,'-P',76,56)


_RAYS=(-1.84,-1.14,-.53,0,1.95,2.28)


def _horizon(c,t):
    """Compactify a second copy of the upper part of the plot.

    Write q=y+5/2 for the distance from its lower edge. A change of
    projective chart (x,q) -> (x,q)/(1+h*q/5) sends each upward ray to
    the same point at h=1. No bending or approximation of the lines.
    """
    a=_window(t,.397,.477,.627,.691)
    if a<=0:
        return
    h=ease(t,.459,.563)
    cx,base,height=1460,847,565
    apex=(cx,base-height)
    def project(pt):
        x,y=pt
        q=(y+2.5)/5
        scale=1/(1+h*q)
        return cx+125*x*scale,base-height*q*scale
    with clip(c,1125,base-height,670,height):
        # Draw paper rulings in the *same* projective chart as the
        # curve. The transverse lines get closer as the page tips away.
        for j in range(13):
            x=(j-6)*.42
            foot=project((x,-2.5))
            tip=(cx+(foot[0]-cx)*(1-h),apex[1])
            line(c,foot,tip,BLUE,1.8,a*(.45 if j in (0,12) else .23))
        for j in range(52):
            y=-2.5+.5*j
            left,right=project((-2.52,y)),project((2.52,y))
            line(c,left,right,BLUE,1.8,a*(.52 if j%5==0 else .24))
            if j%10<5:
                _shade(c,[left,right,project((2.52,y+.5)),project((-2.52,y+.5))],
                       BLUE,.063*a)
        # A second image of the same elliptic curve locates the verticals.
        for j,points in enumerate(CURVES):
            arc=[project(p) for p in points if p[1]>=-2.58]
            # The positive branch itself runs all the way to O. Sample
            # the reciprocal parameter uniformly to resolve the limit.
            if j and h>.66:
                arc.extend(project(outer(2*128/k)) for k in range(128,0,-1))
            path(c,arc,BLUE,4,.71*a)
        for x in _RAYS:
            low=project((x,-2.5))
            high=(cx+(low[0]-cx)*(1-h),apex[1])
            col=GOLD if x==0 else WHITE
            line(c,low,high,col,3,a*(.95 if x==0 else .51))
            y=sqrt(x**3-4*x+1)
            for sign in (-1,1):
                dot(c,project((x,sign*y)),col,6.5,a,False)
            _travel(c,project((x,y)),high,ease(t,.504,.604),col,a)
    u=ease(t,.543,.578)
    dot(c,apex,WHITE,13,a*u)
    ring(c,apex,17+24*ease(t,.56,.643),WHITE,3,a*bump(t,.56,.643))
    tex(c,r'\mathcal{O}',(cx,apex[1]-79),71,WHITE,a*ease(t,.446,.52))


def identity(c,t):
    u=ease(t,.0,.092)
    v=ease(t,.098,.263)
    # As the second point approaches -P, the third intersection recedes
    # along the unbounded component. Use a direction vector without division.
    g=between(MERGED,CLOSE,ease(t,.17,.329))
    g.graph(c)
    tex(c,'P+(P+Q)=(P+P)+Q',(960,90),54,WHITE,1-u)
    tex(c,'(3,-4)',MERGED.offset(PPQ,-128,58),50,GREEN,1-u)
    g.mark(c,PPQ,GREEN,1-u)
    head(c,ease(t,.342,.482))
    x=-2+2*v
    y=-sqrt(x**3-4*x+1)
    if v < 1:
        g.secant(c,(x,y),P,u)
        g.mark(c,P,GOLD,u,0,'P',53,-55)
        g.mark(c,(x,y),PINK,u)
        if x < -.2:
            m=(y-1)/x
            z=m*m-x
            third=(z,1+m*z)
            g.mark(c,third,GREEN,u*ease(g(third)[1],g.top,g.top+50))
    else:
        infinite(c,g,1,bump(t,.4,.64))
    rays=_window(t,.406,.482,.615,.68)
    for x in _RAYS:
        if x==0:
            continue
        y=sqrt(x**3-4*x+1)
        xx,_=g((x,0))
        line(c,(xx,g.top),(xx,g.bottom),GREY,3,.69*rays,[9,11])
        arrow(c,(xx,g.top+52),(xx,g.top),WHITE,3,rays,18)
        for yy in (-y,y):
            dot(c,g((x,yy)),WHITE,8,rays)
        _travel(c,g((x,y)),(xx,g.top),ease(t,.48,.574),WHITE,rays)
    _horizon(c,t)
    _travel(c,g((0,-1)),(g.x,g.top),ease(t,.677,.758),WHITE)
    _travel(c,(g.x,g.top),g((0,-1)),ease(t,.776,.865),WHITE)
    tex(c,r'P+(-P)=\mathcal{O}',(1460,377),61,WHITE,ease(t,.69,.769))
    tex(c,r'P+\mathcal{O}=P',(1460,637),61,WHITE,ease(t,.85,.964))
    if t>.784:
        u=ease(t,.883,.975)
        if u<1:
            dot(c,lerp(g((0,-1)),g(P),u),GOLD,12,bump(t,.879,.984))
        g.mark(c,(0,-1),PINK,1,bump(t,.788,.899))
        g.mark(c,P,GOLD,1,bump(t,.902,1))


def summary(c,t):
    # Play the construction next to each law. The completed laws stay
    # legible while attention passes from one line to the next.
    mid=_window(t,.30,.373,.444,.521)
    g=between(CLOSE,MERGED,mid)
    head(c)
    g.graph(c)
    out=1-ease(t,.0,.084)
    tex(c,r'P+(-P)=\mathcal{O}',(1460,377),61,WHITE,out)
    tex(c,r'P+\mathcal{O}=P',(1460,637),61,WHITE,out)
    a=ease(t,.045,.114)
    swap=ease(t,.152,.225)
    close=1-ease(t,.242,.326)
    g.secant(c,P,Q,close*(1-swap),ease(t,.049,.136))
    g.secant(c,Q,P,close*swap,ease(t,.145,.222))
    infinite(c,g,out)
    pair(c,g,a*close,a*close,bump(t,.14,.201),bump(t,.161,.218))
    g.reflect(c,PQ,ease(t,.111,.158),close*ease(t,.091,.13))
    g.mark(c,PQ,GREEN,close*ease(t,.175,.241),bump(t,.195,.257))
    _travel(c,g(P),g(Q),ease(t,.064,.113),GOLD)
    _travel(c,g(Q),g(P),ease(t,.166,.211),PINK)
    _travel(c,g(P),g(R),ease(t,.211,.248),WHITE)
    if mid>0:
        with clip(c,70,130,1020,807):
            # The two colored secants meet precisely at (3,4).
            for pt,q,col,start in [(PQ,P,GOLD,.29),(PP,Q,PINK,.338)]:
                g.secant(c,pt,q,.86*mid,ease(t,start,start+.076),col)
                _travel(c,g(pt),g((3,4)),ease(t,start+.023,start+.078),col,mid)
            for pt,col in [(P,GOLD),(Q,PINK),(PP,GREEN),(PQ,GREEN)]:
                g.mark(c,pt,col,mid)
            _fold(c,g,PPQ,ease(t,.403,.46),mid*ease(t,.363,.406),.82)
    b=_window(t,.5,.553,.689,.75)
    infinite(c,g,b,bump(t,.567,.681))
    _travel(c,(g.x,g.top),g((0,-1)),ease(t,.503,.553),WHITE)
    _travel(c,g((0,-1)),g(P),ease(t,.553,.588),GOLD)
    _travel(c,g((0,-1)),(g.x,g.top),ease(t,.595,.665),PINK)
    laws=[('P+Q=Q+P',52,.137,.222,.312),
          ('P+(P+Q)=(P+P)+Q',49,.305,.413,.49),
          (r'P+\mathcal{O}=P',52,.46,.545,.59),
          (r'P+(-P)=\mathcal{O}',52,.55,.651,.703)]
    for j,(law,size,start,end,release) in enumerate(laws):
        y=254+145*j
        on=1-ease(t,release-.022,release+.033)
        focus=max(on,ease(t,.72,.792)*(1-.36*(j>0)*bump(t,.84,1)))
        width,_=tex(c,law,(1460,y),size,WHITE,ease(t,start,end)*(.54+.46*focus))
        if j==0:
            # Track the same symbols from the left sum to the right
            # sum. The inner arc and outer arc have different radii.
            for k,col in [(0,GOLD),(1,PINK)]:
                span=width*.5-17-100*k
                travel=max(ease(t,.14+.035*k,.211+.035*k)*(1-ease(t,.277,.321)),
                           ease(t,.811+.042*k,.905+.042*k))
                w=max(_window(t,.145,.203,.272,.312),_window(t,.802,.872,.97,1))
                def arc(u):
                    return 1460-span*cos(pi*u),y+38+(64-40*k)*sin(pi*u)
                if w:
                    path(c,[arc(n/72) for n in range(73)],col,3,.89*w,travel)
                    dot(c,arc(travel),col,6,w,False)
    tex(c,r'E(\mathbb{Q})',(1460,880),62,BLUE,ease(t,.7,.813))
    z=ease(t,.75,.81)
    finale=_window(t,.806,.86,.955,1)
    g.secant(c,P,Q,.78*finale)
    _travel(c,g(P),g(Q),ease(t,.812,.867),GOLD)
    _travel(c,g(Q),g(P),ease(t,.874,.927),PINK)
    _travel(c,g(P),g(R),ease(t,.927,.966),WHITE)
    g.mark(c,R,GREEN,finale*ease(t,.899,.949))
    pair(c,g,z,z,bump(t,.813,.933),bump(t,.865,.986))


def draw(c,i,t):
    if i < 2:
        same_line(c,i,t)
    elif i < 4:
        algebra(c,i,t)
    else:
        (reflect,reuse,double,associate,identity,summary)[i-4](c,t)
