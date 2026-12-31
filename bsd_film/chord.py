"""From the third intersection to addition on y² = x³ - 4x + 1.

The chord, the two branches of the cubic, the coordinates used to plot
the third intersection and the reflection are all in the same chart.
"""
from math import cos, sin, pi, sqrt
from typing import NamedTuple
from ink import *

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


CLOSE = View(555, 525, 180, 165)
WIDE = View(960, 525, 265, 162, 105, 1815)
SLOPE = View(500, 610, 165, 103)
THREE = View(782, 524, 225, 86, 100, 1820)
FOUR = View(722, 526, 213, 50, 100, 1820)
MERGED = View(555, 528, 135, 49)


def head(c, a=1):
    tex(c, EQ, (530, 90), 56, BLUE, a)


def pair(c, g, ap=1, aq=1, pp=0, pq=0, labels=1):
    g.mark(c, P, GOLD, ap, pp)
    g.mark(c, Q, PINK, aq, pq)
    tex(c, 'P', g.offset(P, 53, -55), 48, GOLD, ap*labels)
    tex(c, 'Q', g.offset(Q, -65, -55), 48, PINK, aq*labels)


def check(c, g, t):
    """A substitution next to the two points placed on the curve."""
    ap, aq = ease(t,.16,.24), ease(t,.47,.55)
    pair(c,g,ap,aq,bump(t,.17,.46),bump(t,.48,.78))
    for name, pt, col, at in [('P',P,GOLD,.2),('Q',Q,PINK,.51)]:
        x = pt[0]
        y = 310 if name == 'P' else 626
        loc = lerp(g(pt), (1460,y), ease(t,at,at+.088))
        tex(c,f'{name}=({x},1)', loc, 55, col, ease(t,at+.026,at+.089))
        tex(c,rf'1^2={x}^3-4\cdot {x}+1', (1460,y+106), 52, WHITE,
            ease(t,at+.09,at+.16))
        u = bump(t,at+.15,at+.26)+bump(t,.80,.995)
        line(c,(1268,y+156),(1652,y+156),col,3,u)


def same_line(c, i, t):
    k = 0 if i == 0 else ease(t,.012,.195)
    h = 0 if i == 0 else ease(t,.12,.405)
    g = between(CLOSE,WIDE,k)
    head(c, ease(t,0,.09) if i == 0 else 1-k)
    g.graph(c,ease(t,0,.214) if i==0 else 1)
    if i==0:
        check(c,g,t)
        return
    if k < .266:
        with layer(c,1-ease(k,0,.266)):
            check(c,g,1)
    again = ease(t,.62,.89)
    # The same line must be recovered by selecting any two of the three dots.
    g.secant(c,P,Q,1-.68*bump(t,.545,.9),h)
    g.secant(c,R,P,bump(t,.625,.963),again,GOLD,5)
    pair(c,g,ease(k,0,.266),ease(k,0,.266)*(1-.75*bump(t,.554,.896)),bump(t,.57,.75),bump(t,.813,.983))
    g.mark(c,R,GREEN,ease(t,.334,.42),bump(t,.347,.555)+bump(t,.579,.72))
    tex(c,'(-2,1)',g.offset(R,-107,-61),50,GREEN,ease(t,.392,.49))
    tex(c,'y=1',(965,90),56,WHITE,ease(t,.16,.30))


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
    # A slope triangle whose legs come from the original coordinates.
    p, q, foot = g(A), g(B), g((3,1))
    v, u = ease(t,.56,.655), ease(t,.642,.739)
    line(c,p,lerp(p,foot,u),GREEN,3,u*a,[10,10])
    line(c,foot,lerp(foot,q,v),PINK,3,v*a,[10,10])
    tex(c,'3-(-2)',g.offset((1.04,1),0,49),43,GREEN,u*a)
    tex(c,'4-1',g.offset((3,2.5),68,0),43,PINK,v*a)
    tex(c,'(-2,1)',g.offset(A,87,68),48,GREEN,a)
    tex(c,'(3,4)',g.offset(B,-109,-57),48,PINK,a)
    x = 1470
    tex(c,r'm=\frac{4-1}{3-(-2)}', (x-55,357),56,WHITE,a*ease(t,.615,.744))
    tex(c,r'=\frac{3}{5}', (x+167,357),56,GOLD,a*ease(t,.738,.814))
    tex(c,r'1=\frac{3}{5}(-2)+b', (x,555),55,WHITE,a*ease(t,.798,.872))
    tex(c,r'b=\frac{11}{5}', (x,751),56,GOLD,a*ease(t,.87,.963))
    g.mark(c,(0,11/5),WHITE,a*ease(t,.873,.938),bump(t,.868,.998))


def roots(c,g,t,a):
    """Show which x belongs to which root before using the x² coefficient."""
    for j,(pt,col) in enumerate([(A,GREEN),(B,PINK),(C,GOLD)]):
        u = ease(t,.195+j*.045,.315+j*.045)
        foot = g((pt[0],0))
        line(c,g(pt),lerp(g(pt),foot,u),col,3,a*u,[7,9])
        dot(c,foot,col,7,a*u)
        tex(c,f'x_{j+1}',(foot[0]+(32 if j==0 else 0),foot[1]+51),49,col,a*u)
    x = 1470
    clear=1-ease(t,.647,.680)
    given=ease(t,.685,.732)
    tex(c,r'(mx+b)^2=x^3-4x+1',(x,238),50,WHITE,a*ease(t,.05,.18)*clear)
    tex(c,r'm=\frac{3}{5},\quad b=\frac{11}{5}',(x,238),52,WHITE,a*given)
    tex(c,'-2',g.offset((A[0],0),60,122),41,GREEN,a*given)
    tex(c,'3',g.offset((B[0],0),0,122),41,PINK,a*given)
    tex(c,r'x^3-m^2x^2-(4+2mb)x+1-b^2=0',(x,355),41,WHITE,a*ease(t,.208,.306)*clear)
    v = ease(t,.31,.392)
    tex(c,r'(x-x_1)(x-x_2)(x-x_3)=0',(x,473),46,WHITE,a*v*(1-ease(t,.453,.489)))
    u = ease(t,.569,.637)
    tex(c,r'x^3-(x_1+x_2+x_3)x^2+\cdots=0',(x,473),42,WHITE,
        a*ease(t,.492,.567)*clear)
    line(c,(1194,512),(1518,512),GOLD,4,a*bump(t,.504,.732))
    tex(c,r'(x-x_1)(x-x_2)(x-x_3)=0',(x,386),46,WHITE,a*given)
    line(c,(1190,399),(1280,399),GOLD,4,a*bump(t,.391,.726))
    tex(c,r'x_1+x_2+x_3=m^2',(x,592-77*(1-clear)),52,GOLD,a*u)
    tex(c,r'x_3=\frac{9}{25}-(-2)-3=-\frac{16}{25}',(x,681),49,GOLD,a*ease(t,.731,.848))
    tex(c,r'y_3=mx_3+b=\frac{227}{125}',(x,853),48,GOLD,a*ease(t,.827,.945))
    g.mark(c,C,GOLD,a,bump(t,.79,1))


def algebra(c,i,t):
    u = ease(t,.015,.222) if i==2 else 1 if i==3 else 1-ease(t,.005,.164)
    g = tilt(c,u)
    a = ease(u,.6,1)
    head(c,a)
    tex(c,'y=mx+b',(1470,100),56,WHITE,a)
    if i==2 or (i==3 and t<.08):
        rational_line(c,g,t if i==2 else 1,a*(1 if i==2 else 1-ease(t,0,.08)))
    if i>=3:
        roots(c,g,t if i==3 else 1,a if i==3 else 1-ease(t,0,.079))


def reflect(c,t):
    if t < .164:
        algebra(c,4,t)
        return
    g=WIDE
    u=ease(t,.212,.422)
    replace=ease(t,.21,.36)
    g.graph(c)
    g.secant(c,P,Q,1-.67*replace)
    pair(c,g,pp=bump(t,.445,.584),pq=bump(t,.468,.609))
    tex(c,'(-2,1)',g.offset(R,-107,-61),50,GREEN,1-replace)
    tex(c,'y=1',(965,90),56,WHITE,1-replace)
    g.reflect(c,PQ,u)
    tex(c,'(-2,-1)',g.offset(PQ,-130,65),48,GREEN,ease(t,.348,.446))
    tex(c,'P+Q',g.offset(PQ,117,60),50,GREEN,ease(t,.435,.539))
    a=bump(t,.575,.722)
    if a>0:
        g.mark(c,PQ,GREEN,1,a)
    # The putative coordinate sum travels upward from Q, missing the cubic.
    v=ease(t,.665,.776)
    fade=1-ease(t,.887,.991)
    pt=g((2,2))
    pos=lerp(g(Q),pt,v)
    line(c,g(Q),pos,RED,3,v*fade,[7,10])
    ring(c,pos,14,RED,4,v*fade)
    tex(c,'(2,2)',g.offset((2,2),-99,-47),47,RED,v*fade)
    tex(c,r'2^2\ne 2^3-4\cdot 2+1',(970,94),52,RED,ease(t,.773,.843)*fade)


def reuse(c,t):
    u=ease(t,0,.231)
    g=between(WIDE,THREE,u)
    g.graph(c)
    g.secant(c,P,Q,.33*(1-u))
    g.reflect(c,PQ,1,1-u)
    tex(c,'(-2,-1)',g.offset(PQ,-130,65),48,GREEN,1-u)
    g.mark(c,PQ,GREEN,1,bump(t,.061,.235))
    tex(c,'P+Q',g.offset(PQ,117-214*u,60+58*u),50,GREEN,1-bump(t,0,.23))
    g.secant(c,PQ,P,1-.68*ease(t,.64,.839),ease(t,.215,.498))
    pair(c,g,1,1-u,bump(t,.091,.264))
    v=ease(t,.63,.843)
    g.reflect(c,PPQ,v,ease(t,.421,.509))
    tex(c,'(3,4)',g.offset((3,4),-112,-45),47,GREEN,
        ease(t,.495,.566)*(1-ease(t,.63,.712)))
    tex(c,'(3,-4)',g.offset(PPQ,-126,53),49,GREEN,ease(t,.78,.88))
    tex(c,'P+(P+Q)',(960,90),55,WHITE,ease(t,.154,.295))
    if t>.849:
        g.mark(c,PPQ,GREEN,1,bump(t,.849,1))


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
    # Start at (-1,2) on the left component. Rationalizing the secant
    # slope avoids subtracting nearly equal y coordinates as x tends to 0.
    v=ease(t,.265,.61)
    x=-1+v
    y=sqrt(x**3-4*x+1)
    m=(x*x-4)/(y+1)
    z=m*m-x
    s=(x,y)
    a=ease(t,.09,.22)
    g.secant(c,(-1,1-m),P,(1-.66*ease(t,.735,.926))*a,ease(t,.116,.26))
    g.mark(c,s,PINK,a*(1-ease(v,.83,1)),bump(t,.109,.25))
    tex(c,'S',g.offset(s,-45,-64),47,PINK,a*(1-ease(v,.71,.97)))
    g.mark(c,P,GOLD,1,bump(t,.511,.673),'P',53,-55)
    w=ease(t,.735,.928)
    g.reflect(c,(z,-m*z-1),w,ease(t,.207,.285))
    if .60<t<.735:
        g.mark(c,(z,1+m*z),GREEN,1,bump(t,.60,.735))
    tex(c,'(4,-7)',g.offset((4,-7),-128,20),49,GREEN,
        ease(t,.576,.655)*(1-ease(t,.734,.814)))
    tex(c,'2P=(4,7)',(960,90),55,GREEN,ease(t,.822,.918))


def half(c, right, split, reunite, t):
    """Each camera arrives at x = 3 exactly on the seam between the two halves."""
    j = 1 if right else 0
    each = View(355+959*j,528,124,49,54+959*j,908+959*j)
    enter=View(2281,528,124,49,1974,2828) if right else FOUR
    g = between(between(enter,each,split),MERGED,reunite)
    x = 480+960*j
    first = PP if right else PQ
    x1 = (-1,3) if right else P
    x2 = P if right else Q
    second = Q if right else P
    key = '(P+P)+Q' if right else 'P+(P+Q)'
    tex(c,key,(x,90),51,WHITE,split*(1-ease(reunite,0,.36)))
    # Reveal the two copies outwards from a common plot, then bring the
    # matching graph windows into registration with clipping at x=960.
    with clip(c,960*j,125,1920-960*split if not j else 960,830):
        g.graph(c)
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
        g.reflect(c,first,u,ease(z,.128,.218)*disappear)
        g.mark(c,first,GREEN,ease(z,.39,.441)*fading,bump(z,.391,.563))
        tex(c,'2P' if right else 'P+Q',
            g.offset(first,-70 if right else 99,10 if right else 83),
            43,GREEN,ease(z,.351,.451)*fading)
        g.secant(c,first,second,fading,ease(z,.431,.732))
        g.reflect(c,PPQ,v,ease(z,.684,.746)*fading)
        ap=(1-ease(z,.346,.504)) if right else fading
        aq=fading if right else 1-ease(z,.346,.5)
        g.mark(c,P,GOLD,ap,bump(z,0,.234))
        tex(c,'P',g.offset(P,53,-55),48,GOLD,ap)
        g.mark(c,Q,PINK,aq*split,bump(z,.406,.632) if right else bump(z,0,.234))
        tex(c,'Q',g.offset(Q,-65,-60),44,PINK,aq*split)
        g.mark(c,PPQ,GREEN,ease(z,.982,1),bump(t,.805,.94))
        tex(c,'(3,-4)',g.offset(PPQ,-99,47),46,GREEN,ease(z,.90,1)*(1-ease(t,.64,.704)))


def associate(c,t):
    u=ease(t,0,.131)
    v=ease(t,.68,.86)
    tex(c,'2P=(4,7)',(960,90),55,GREEN,1-u)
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
    rays=bump(t,.44,.693)
    for x in (-1.8,-1.12,-.52,2,2.31):
        y=sqrt(x**3-4*x+1)
        xx,_=g((x,0))
        line(c,(xx,g.top),(xx,g.bottom),GREY,3,.69*rays,[9,11])
        arrow(c,(xx,g.top+52),(xx,g.top),WHITE,3,rays,18)
        for yy in (-y,y):
            dot(c,g((x,yy)),WHITE,8,rays)
    tex(c,r'\mathcal{O}',(1460,377),77,WHITE,ease(t,.381,.494)*(1-ease(t,.62,.683)))
    tex(c,r'P+(-P)=\mathcal{O}',(1460,377),61,WHITE,ease(t,.69,.769))
    tex(c,r'P+\mathcal{O}=P',(1460,637),61,WHITE,ease(t,.85,.964))
    if t>.784:
        u=ease(t,.883,.975)
        if u<1:
            dot(c,lerp(g((0,-1)),g(P),u),GOLD,12,bump(t,.879,.984))
        g.mark(c,(0,-1),PINK,1,bump(t,.788,.899))
        g.mark(c,P,GOLD,1,bump(t,.902,1))


def summary(c,t):
    # Revisit each operation on the same dots, alongside its own equation.
    mid=ease(t,.30,.373)*(1-ease(t,.444,.521))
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
    tex(c,'P+Q=Q+P',(1460,254),52,WHITE,ease(t,.137,.222))
    gv=g
    if mid>0:
        with clip(c,70,130,1020,807):
            gv.secant(c,P,PQ,.74*mid,ease(t,.287,.366),GOLD)
            gv.secant(c,Q,PP,.74*mid,ease(t,.345,.421),PINK)
            for pt,col in [(P,GOLD),(Q,PINK),(PP,GREEN),(PQ,GREEN)]:
                gv.mark(c,pt,col,mid)
            gv.reflect(c,PPQ,ease(t,.387,.451),mid*ease(t,.358,.403))
    tex(c,'P+(P+Q)=(P+P)+Q',(1460,399),49,WHITE,ease(t,.305,.413))
    b=ease(t,.5,.553)*(1-ease(t,.689,.79))
    infinite(c,g,b,bump(t,.567,.681))
    tex(c,r'P+\mathcal{O}=P',(1460,546),52,WHITE,ease(t,.46,.545))
    tex(c,r'P+(-P)=\mathcal{O}',(1460,691),52,WHITE,ease(t,.55,.651))
    tex(c,r'E(\mathbb{Q})',(1460,880),59,BLUE,ease(t,.7,.813))
    z=ease(t,.69,.79)
    pair(c,g,z,z,bump(t,.813,.933),bump(t,.865,.986))
    line(c,(1256,310),(1663,310),BLUE,4,bump(t,.81,1))


def draw(c,i,t):
    if i < 2:
        same_line(c,i,t)
    elif i < 4:
        algebra(c,i,t)
    else:
        (reflect,reuse,double,associate,identity,summary)[i-4](c,t)
