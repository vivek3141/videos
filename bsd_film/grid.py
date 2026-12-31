"""The geometry behind the integer indices in the Mordell–Weil theorem.

Each step drawing the lattice has a corresponding chord, tangent or reflection
on the actual cubic. The two coordinate systems intentionally stay separate.
"""
from dataclasses import dataclass
from functools import lru_cache
from math import cos, sin, pi, sqrt, hypot
from ink import *


def gate(t, a, b, c, d):
    return ease(t, a, b) * (1 - ease(t, c, d))


def offset(p, x, y):
    return p[0]+x, p[1]+y


def pulse(c, p, t, color, a=1):
    if 0 < t < 1:
        ring(c, p, 12+43*t, color, 4, a*(1-t)**1.4)


def orbit(p, q, bend, t):
    """Parabola with a prescribed deflection perpendicular to its chord."""
    dx, dy = q[0]-p[0], q[1]-p[1]
    k = 4*bend*t*(1-t) / max(1, hypot(dx,dy))
    return p[0]+dx*t+k*dy, p[1]+dy*t-k*dx


def carry(c, p, q, bend, t, color=WHITE, a=1, r=10):
    """Move a copy along the arch, leaving a short tapering wake."""
    if 0 < t < 1 and a:
        for j in range(5, 0, -1):
            v = t-.026*j
            if v > 0:
                dot(c, orbit(p,q,bend,v), color, r*(1-j*.13),
                    a*(1-j/6)*.48, False)
        dot(c, orbit(p,q,bend,t), color, r, a)


@dataclass(frozen=True)
class Chart:
    formula: str
    A: int
    B: int
    roots: tuple
    origin: tuple
    sx: float
    sy: float

    def __call__(self, point):
        x,y = point
        return self.origin[0] + x*self.sx, self.origin[1] - y*self.sy

    @lru_cache(None)
    def branches(self):
        ends = self.roots + ((1000-self.origin[0])/self.sx,)
        curves = []
        for left,right in zip(ends[::2], ends[1::2]):
            # Quadratic spacing at the vertical tangent(s) keeps them smooth.
            upper,lower = [],[]
            for j in range(151):
                x = mix(left,right,(1-cos(pi*j/150))/2)
                y = sqrt(max(0,x**3 + self.A*x + self.B))
                upper.append(self((x,y)))
                lower.append(self((x,-y)))
            curves.append(upper[::-1]+lower[1:])
        return curves

    def show(self, c, progress=1, a=1):
        if a<=0:
            return
        tex(c,self.formula,(530,86),56,WHITE,a)
        ox,oy = self.origin
        with clip(c,75,157,907,767):
            line(c,(75,oy),(982,oy),FAINT,2,a)
            line(c,(ox,157),(ox,924),FAINT,2,a)
            for k in range(-9,10):
                x,y = self((k,k))
                if k and 75<x<982:
                    line(c,(x,oy-8),(x,oy+8),FAINT,2,a)
                if k and 157<y<924:
                    line(c,(ox-8,y),(ox+8,y),FAINT,2,a)
            for branch in self.branches():
                path(c, branch, BLUE, 6, a, progress)

    def sum(self, c, p, q, result, t, color=GREEN, a=1):
        """Grow a chord from P through Q, then reflect the true intersection."""
        if not (0<t<1) or not a:
            return
        x,y = p
        m = ((q[1]-y)/(q[0]-x) if p!=q
             else (3*x*x+self.A)/(2*y))
        arrive = self(result)
        third = self((result[0],-result[1]))
        vx = lambda r: self((r, y+m*(r-x)))
        grow = ease(t,0,.47)
        full = a*(1-ease(t,.82,1))
        with clip(c,75,157,907,767):
            p1 = lerp(self(p),vx((75-self.origin[0])/self.sx),grow)
            p2 = lerp(self(p),vx((982-self.origin[0])/self.sx),grow)
            line(c,p1,p2,WHITE,3.7,full*.91)
            rise = ease(t,.49,.85)
            if rise>0:
                line(c,third,lerp(third,arrive,rise),color,3,full,[9,9])
                ring(c,third,10,color,3,full)
            dot(c,lerp(third,arrive,rise),color,12,
                a*gate(t,.36,.46,.84,.99))
        pulse(c,arrive,ease(t,.8,1),color,a)


E0 = Chart(r"y^2=x^3-x",-1,0,(-1,0,1),(498,540),245,253)
E1 = Chart(r"y^2=x^3-x+1",-1,1,(-1.324717957244746,),(395,540),165,63)
E2 = Chart(r"y^2=x^3-4x+1",-4,1,(-2.114907541476756,.2541016883650524,1.860805853111703),
           (421,540),124,46)
O = (148,218)
O_TEX = r"\mathcal{O}"


def infinity(c,a,hot=0):
    if not a:
        return
    ring(c,O,11+hot*3,WHITE,4,a)
    tex(c,O_TEX,offset(O,0,53),47,WHITE,a)


def twice(c,p,u,a):
    # A vertical tangent touches the root twice. The other intersection is O.
    if a>0:
        for sign in [-1,1]:
            q = offset(p,0,sign*350*ease(u,0,.51))
            if u>0:
                arrow(c,p,q,WHITE,3,a,16)
        if u>.45:
            carry(c,offset(p,0,-350),O,-34,ease(u,.45,.93),WHITE,a)
        pulse(c,O,ease(u,.9,1),WHITE,a)


def cycle(c,u,a):
    left,right = (1246,530),(1694,530)
    if a<=0:
        return
    for idx,(p,q,color,name) in enumerate([(left,right,WHITE,O_TEX),
                                          (right,left,GOLD,"T")]):
        dot(c,p,color,13,a)
        tex(c,name,offset(p,-60 if idx==0 else 60,0),53,color,a)
        k = ease(u,.1+.43*idx,.44+.43*idx)
        if k:
            pts = [orbit(p,q,145,.04+.92*j/48) for j in range(49)]
            path(c,pts,GOLD,4,.74*a,k)
            if k>.97:
                arrow(c,pts[-4],pts[-1],GOLD,4,a,22)
            tex(c,"+T",(1470,333+394*idx),48,GOLD,a*k)
    for j in range(4):
        t=ease(u,.09+j*.43,.48+j*.43)
        p,q = (left,right) if j%2==0 else (right,left)
        carry(c,p,q,145,t,GOLD,a,13)
        pulse(c,q,ease(u,.43+j*.43,.61+j*.43),GOLD,a)


def finite(c,z):
    a=gate(z,0,.12,1.87,2)
    tpoint = E0((1,0))
    E0.show(c,ease(z,0,.2),a)
    ta=gate(z,.13,.21,1.87,2)
    oa=gate(z,.41,.52,1.87,2)
    pulse(c,tpoint,ease(z,.21,.27),GOLD)
    twice(c,tpoint,ease(z,.27,.52),gate(z,.25,.31,.54,.64))
    infinity(c,oa)
    dot(c,tpoint,GOLD,13,ta)
    tex(c,"T",offset(tpoint,-53,-56),48,GOLD,ta)
    tex(c,"T=(1,0)",(1470,526),63,GOLD,gate(z,.16,.25,.45,.54))
    tex(c,r"T+T=\mathcal{O}",(1470,176),59,WHITE,gate(z,.4,.51,1,1.12))
    cycle(c,(z-.53)*3.75,gate(z,.53,.62,1,1.12))
    if z<1:
        return
    # The colored markers are the whole point set in this example.
    items=[(O,WHITE,O_TEX), (E0((-1,0)),PINK,"(-1,0)"),
           (E0((0,0)),TEAL,"(0,0)"),(tpoint,GOLD,"(1,0)")]
    right=(1725,513)
    for j,(p,col,name) in enumerate(items):
        if j in (1,2):
            show=gate(z,1.02+j*.051,1.13+j*.051,1.87,2)
            twice(c,p,ease(z,1.28+j*.032,1.52+j*.032),
                  gate(z,1.27,1.37,1.6,1.7))
            dot(c,p,col,12,show)
        if j==3:
            twice(c,p,ease(z,1.38,1.62),gate(z,1.34,1.42,1.6,1.7))
            dot(c,p,col,13,a)
        start=1.08+.044*j
        v=ease(z,start,start+.17)
        q=(1334,283+j*153)
        carry(c,p,q,35,v,col,a)
        if v>.9:
            alpha=ease(v,.90,1)*a
            dot(c,q,col,11,alpha)
            tex(c,name,(1207,q[1]),47,col,alpha)
        b = ease(z,1.4+.035*j,1.57+.035*j)
        if b:
            end = lerp(q,right,b)
            line(c,q,end,col,3,.62*a)
            carry(c,q,right,0,b,col,a,11)
            pulse(c,right,ease(z,1.56+j*.035,1.66+j*.035),col,a)
    tex(c,r"\times\,2",(1512,250),53,WHITE,ease(z,1.32,1.45)*a)
    b=ease(z,1.5,1.58)*a
    dot(c,right,WHITE,12,b)
    tex(c,O_TEX,(1789,513),53,WHITE,b)



# Recover the integer labeling by following each of the initial additions.
POWERS = {1:(1,1), 2:(-1,1), 3:(0,-1), 4:(3,-5)}
COORDS = ["", "(1,1)", "(-1,1)", "(0,-1)", "(3,-5)"]
TAG = {1:(40,-61), 2:(-56,-61), 3:(68,66), 4:(-82,24),
       -1:(68,68), -2:(-62,61), -3:(-79,-68), -4:(-97,-20)}


def position(n):
    if n==0:
        return O
    x,y=POWERS[abs(n)]
    return E1((x,y if n>0 else -y))


def index(n):
    return 1450+n*84,540


def integer_line(c, v, alpha):
    middle=index(0)
    for k in [-1,1]:
        arrow(c,middle,lerp(middle,index(k*4.88),v),GREY,2.7,alpha,17)


def arch(c,p,q,h,v,col,alpha):
    if v<=0 or alpha<=0:
        return
    pts=[orbit(p,q,h,.07+.86*v*j/30) for j in range(31)]
    path(c,pts,col,4,alpha)
    if v>.93:
        arrow(c,pts[-6],pts[-1],col,4,alpha,20)
    if v<1:
        dot(c,pts[-1],col,7,alpha)


def one(c,z):
    a=gate(z,2,2.1,5.85,6)
    E1.show(c,ease(z,2,2.16),a)
    if z<3.12:
        for n in range(1,5):
            start=2.14+(n-1)*.223
            if n>1:
                E1.sum(c,POWERS[n-1],POWERS[1],POWERS[n],
                       ease(z,start-.133,start+.078),GOLD)
            fade=gate(z,start,start+.092,2.952,3.085)
            text = ("P" if n==1 else f"{n}P")+"="+COORDS[n]
            tex(c,text,(1460,194+n*137),56,GOLD if n==1 else WHITE,fade)
            pulse(c,position(n),ease(z,start+.027,start+.18),GOLD)
    # Keep the geometric computation and its integer counterpart in view.
    demonstration=gate(z,4.09,4.23,4.69,4.84)
    evens=gate(z,5.01,5.17,5.62,5.85)
    if demonstration:
        E1.sum(c,POWERS[2],POWERS[1],POWERS[3],ease(z,4.27,4.66))
        for n in [2,1]:
            pulse(c,position(n),ease(z,4.06+.1*(2-n),4.27+.1*(2-n)),GOLD)
        arch(c,index(0),index(2),91,ease(z,4.11,4.32),GOLD,demonstration)
        arch(c,index(2),index(3),65,ease(z,4.32,4.56),GREEN,demonstration)
    infinity(c,gate(z,3.04,3.13,5.85,6))
    integer_line(c,ease(z,3.02,3.22),a)
    for n in [0,1,2,3,4,-1,-2,-3,-4]:
        j=abs(n)
        k=position(n)
        q=index(n)
        if n>=0:
            strength=gate(z,2.145+(j-1)*.223,2.225+(j-1)*.223,5.85,6)
            start=3.04+.077*j
        else:
            start=3.56+.062*(j-1)
            v=ease(z,start-.1,start+.02)
            src=position(j)
            line(c,src,lerp(src,k,v),GOLD,2.5,gate(z,start-.1,start-.05,start+.05,start+.15)*.6,[7,9])
            if 0<v<1:
                dot(c,lerp(src,k,v),GOLD,9)
            strength=gate(z,start-.02,start+.025,5.85,6)
        v=ease(z,start,start+.138)
        # Point colors persist as copies cross the gap.
        col=WHITE if n==0 else GOLD
        if n==3 and 4.55<z<4.85:
            col=GREEN
        hot=gate(z,4.538,4.603,4.69,4.84) if n==3 else 0
        if n not in [0,1,2,3]:
            strength*=1-.84*demonstration
        if n%2:
            strength*=1-.83*evens
        if n:
            dot(c,k,col,11+4*hot,strength)
            name = ("-" if n<0 else "")+("" if j==1 else str(j))+"P"
            text_alpha=strength*(1-.9*gate(z,3.9,4.09,4.64,4.77)
                                if n not in [1,2,3] else 1)
            tex(c,name,offset(k,*TAG[n]),45,col,text_alpha)
        carry(c,k,q,(-1 if n<0 else 1)*(78+j*15),v,col,a)
        if v>.88:
            f=ease(v,.88,1)*(strength if n else a)
            dot(c,q,col,10+hot*4,f)
            tex(c,str(n),offset(q,0,61),43,col,f)
            pulse(c,q,ease(z,start+.126,start+.235),col,a)
    if z<3:
        return
    tex(c,r"\mathbb{Z}",(1450,220),73,WHITE,gate(z,3.15,3.35,3.97,4.1))
    if demonstration:
        tex(c,"2+1",(1450,236),60,WHITE,demonstration*(1-ease(z,4.49,4.57)))
        tex(c,"2P+P",(518,982),57,WHITE,demonstration*(1-ease(z,4.49,4.57)))
        tex(c,"2+1=3",(1450,236),60,GREEN,demonstration*ease(z,4.54,4.61))
        tex(c,"2P+P=3P",(518,982),57,GREEN,demonstration*ease(z,4.54,4.61))
        pulse(c,index(3),ease(z,4.54,4.72),GREEN)
    iso=gate(z,4.65,4.81,5.04,5.16)
    tex(c,r"E(\mathbb{Q})\cong\mathbb{Z}",(1450,860),59,WHITE,iso)
    # The same scan touches both members of each pair simultaneously.
    for n in range(-4,5):
        v=ease(z,4.65+.036*(n+4),4.79+.036*(n+4))
        pulse(c,position(n),v,TEAL)
        pulse(c,index(n),v,TEAL)
    if z<5:
        return
    for k in [-1,1]:
        for j in range(2):
            v=ease(z,5.09+j*.13,5.26+j*.13)
            arch(c,index(2*j*k),index(2*(j+1)*k),91*k,v,GOLD,evens)
            pulse(c,index(2*(j+1)*k),ease(z,5.236+j*.13,5.338+j*.13),GOLD,a)
    for j in [-3,-1,1,3]:
        ring(c,index(j),18,PINK,3,gate(z,5.36,5.46,5.6,5.76))
    tex(c,r"2\mathbb{Z}",(1450,220),63,GOLD,evens)
    tex(c,r"P+P=2P",(1450,850),54,WHITE,gate(z,5.41,5.54,5.64,5.75))
    tex(c,r"\mathrm{rank}=1",(1450,850),57,GOLD,gate(z,5.69,5.8,5.87,6))


P,Q=(0,1),(2,1)
PP,PQ,PPQ=(4,7),(-2,-1),(3,-4)


def lattice(c,z):
    """Map the basis vectors onto a lattice, not onto Euclidean x and y."""
    zoom=ease(z,8.01,8.18)
    alpha=gate(z,6.22,6.37,9.045,9.16)
    step=mix(108,132,zoom)
    g=lambda m,n: (mix(1450,960,zoom)+step*m,540-step*n)
    for sign in [-1,1]:
        arrow(c,g(0,0),g(sign*3.78*ease(z,6.24,6.46),0),GOLD,3.8,alpha*.77,18)
        v=gate(z,6.46,6.62,6.96,7.15)+ease(z,7.16,7.45)
        arrow(c,g(0,0),g(0,sign*2.8*v),PINK,3.8,alpha*.77,18)
    for n in range(-2,3):
        # The new rows are literal copies translated by a generator.
        start={1:7.215,2:7.333,-1:7.404,-2:7.445,0:6.23}[n]
        u=ease(z,start,start+.1)
        from_n = n-(1 if n>0 else -1 if n<0 else 0)
        if n:
            line(c,g(-3.5,n),g(3.5,n),FAINT,2.5,u*alpha*.77)
        for m in range(-3,4):
            q=g(m,n)
            if n==0:
                if m:
                    line(c,g(m,-2.5),g(m,2.5),FAINT,2.5,alpha*.77*ease(z,7.44,7.56))
                f=ease(z,6.23+.039*abs(m),6.36+.039*abs(m))
                dot(c,q,GOLD if m else WHITE,10 if m else 13,alpha*f)
                if m:
                    tex(c,("-" if m<0 else "")+("" if abs(m)==1 else str(abs(m)))+"P",
                        offset(q,0,55),41,GOLD,gate(z,6.29+.02*abs(m),6.47,7.15,7.245))
            elif m==0:
                v=gate(z,6.43+.028*abs(n),6.62+.02*abs(n),6.96,7.15)
                dot(c,q,PINK,10,alpha*max(u,v))
                tex(c,("-" if n<0 else "")+("" if abs(n)==1 else str(abs(n)))+"Q",
                    offset(q,64,0),41,PINK,v)
            else:
                dot(c,q,GREY,8,alpha*u*.8)
            if n and 0<u<1:
                line(c,g(m,from_n),g(m,mix(from_n,n,u)),PINK,3,1-u,[7,7])
                dot(c,g(m,mix(from_n,n,u)),PINK,10)
    ring(c,g(0,0),27,WHITE,3,gate(z,6.66,6.78,6.97,7.12))
    return g


def route(c,g,z,via_q,a):
    """Compute 2P+Q on both sides in lockstep, first horizontally then vertically."""
    if a<=0:
        return
    start = 7.697 if via_q else 7.522
    points=[(0,0),(0,1),(1,1),(2,1)] if via_q else [(0,0),(1,0),(2,0),(2,1)]
    hits = [Q,PQ,PPQ] if via_q else [P,PP,PPQ]
    for j in range(3):
        p0,p1=g(*points[j]),g(*points[j+1])
        col=PINK if p0[0]==p1[0] else GOLD
        when=start+j*.053
        u=ease(z,when,when+.057)
        if u<=0:
            continue
        arrow(c,p0,lerp(p0,p1,u),col,6,a,22)
        if u<1:
            dot(c,lerp(p0,p1,u),col,8,a)
        else:
            dot(c,p1,col,8,a)
        if j>0:
            operand=Q if col==PINK else P
            E2.sum(c,hits[j-1],operand,hits[j],u,GREEN if j==2 else col,a)
        pulse(c,E2(hits[j]),ease(z,when+.04,when+.095),col,a)
        pulse(c,p1,ease(z,when+.04,when+.095),col,a)
    hit=PQ if via_q else PP
    va=gate(z,start+.096,start+.108,start+.143,start+.187)*a
    dot(c,E2(hit),GOLD,12,va)
    tex(c,"P+Q" if via_q else "2P",offset(E2(hit),37,72) if via_q else
        offset(E2(hit),-85,-9),44,GOLD,va)


def two(c,z):
    left=gate(z,6,6.1,7.99,8.10)
    if left:
        E2.show(c,ease(z,6,6.16),left)
        pa=ease(z,6.06,6.17)*left
        qa=ease(z,6.125,6.21)*left
        dot(c,E2(P),GOLD,13,pa)
        tex(c,"P",offset(E2(P),34,-64),48,GOLD,pa)
        dot(c,E2(Q),PINK,13,qa)
        tex(c,"Q",offset(E2(Q),-52,-54),48,PINK,qa)
        infinity(c,gate(z,6.55,6.69,7.31,7.45)*left)
    g=lattice(c,z)
    if z<7.3:
        carry(c,E2(P),g(1,0),117,ease(z,6.18,6.34),GOLD)
        carry(c,E2(Q),g(0,1),124,ease(z,6.4,6.57),PINK)
        carry(c,O,g(0,0),-133,ease(z,6.56,6.74),WHITE)
        tex(c,"mP=nQ",(1450,112),58,WHITE,gate(z,6.49,6.64,7,7.15))
        tex(c,"m=n=0",(1450,962),55,WHITE,gate(z,6.72,6.81,7,7.15))
        pulse(c,g(0,0),ease(z,6.68,6.86),WHITE)
        pulse(c,O,ease(z,6.68,6.86),WHITE)
    if z<7:
        return
    if z<8.2:
        route(c,g,z,False,gate(z,7.51,7.56,7.694,7.748)+.25*gate(z,7.75,7.84,8.04,8.15))
        route(c,g,z,True,gate(z,7.69,7.73,8.04,8.15))
        mark=max(gate(z,7.67,7.68,7.7,7.75)*.86,gate(z,7.83,7.86,8,8.1))
        dot(c,E2(PPQ),GREEN,13,mark)
        tex(c,"2P+Q",offset(E2(PPQ),-73,77),46,GREEN,mark)
        tex(c,"(3,-4)",(530,987),56,GREEN,gate(z,7.845,7.899,8,8.105))
        tex(c,"(2,1)",(1450,987),56,GREEN,gate(z,7.89,7.957,8,8.105))
    keep=gate(z,7.67,7.69,8.48,8.61)
    dot(c,g(2,1),GREEN,13,keep)
    if z<8:
        return
    if z<8.77:
        # The same displacement is first drawn from the origin, then translated.
        first=g(2,1)
        base=g(0,0)
        move=ease(z,8.22,8.36)
        v=ease(z,8.30,8.43)
        va=gate(z,8.14,8.2,8.51,8.63)
        col=TEAL
        origin=lerp(base,first,move)
        end=lerp(g(-1,1),g(1,2),move)
        arrow(c,base,first,GREEN,5,va,19)
        arrow(c,base,g(-1,1),col,5,va*(1-.7*move),18)
        arrow(c,origin,end,col,5,va,18)
        line(c,first,lerp(first,g(1,1),v),GOLD,4,va,[7,8])
        line(c,g(1,1),lerp(g(1,1),g(1,2),ease(z,8.4,8.49)),PINK,4,va,[7,8])
        dot(c,first,GREEN,13,va)
        dot(c,g(1,2),col,13,va*v)
        pulse(c,g(1,2),ease(z,8.46,8.62),col)
        tex(c,"(2,1)",offset(first,96,58),48,GREEN,va)
        tex(c,"(-1,1)",offset(g(-1,1),-92,-54),48,col,va)
        tex(c,"(1,2)",offset(g(1,2),85,-58),48,col,va*v)
        tex(c,"(2,1)+(-1,1)=(1,2)",(960,964),53,WHITE,gate(z,8.41,8.5,8.64,8.74))
    for m in range(-3,4):
        for n in range(-2,3):
            when=8.49+.02*(m+3)+.009*(n+2)
            pulse(c,g(m,n),ease(z,when,when+.106),TEAL)
    tex(c,r"E(\mathbb{Q})\cong\mathbb{Z}\times\mathbb{Z}",(960,97),
        61,WHITE,gate(z,8.61,8.71,9,9.115))
    tex(c,r"\mathrm{rank}=2",(960,962),57,PINK,gate(z,8.816,8.89,9,9.115))


def general(c,t):
    title=gate(t,.08,.165,.71,.798)
    label(c,"Mordell-Weil",(960,95),56,WHITE,title)
    tex(c,r"E(\mathbb{Q})\cong\mathbb{Z}^{r}\times\mathcal{T}",(960,244),72,WHITE,
        gate(t,.21,.31,.715,.79))
    a=gate(t,.25,.40,.7,.799)
    copy=ease(t,.464,.565)
    if a:
        for j in range(2):
            y=622+(-1 if j==0 else 1)*120*copy
            col=GOLD if j==0 else TEAL
            alpha=a*(copy if j==1 else 1)
            for sign in [1,-1]:
                arrow(c,(960,y),(960+sign*663*ease(t,.278,.43),y),col,3,alpha*.7,18)
            for n in range(-4,5):
                p=(960+n*141,y)
                f=alpha*ease(t,.295+.019*abs(n),.346+.019*abs(n))
                dot(c,p,col,12,f)
                if abs(n)<=1:
                    name=["-P",O_TEX,"P"][n+1] if j==0 else ["-P+T","T","P+T"][n+1]
                    tex(c,name,offset(p,0,-64 if j==0 else 64),42,col,f)
        for n in range(-4,5):
            u=ease(t,.55+.008*abs(n),.674+.008*abs(n))
            top=(960+n*141,502)
            bottom=(960+n*141,742)
            carry(c,top,bottom,41,u,GOLD,a,13)
            carry(c,bottom,top,41,u,TEAL,a,13)
            if .01<u<.99:
                for p,q,col in [(top,bottom,GOLD),(bottom,top,TEAL)]:
                    path(c,[orbit(p,q,41,j/30) for j in range(31)],col,3,
                         a*.48*sin(pi*u),u)
        tex(c,"+T",(1697,622),54,WHITE,gate(t,.53,.588,.68,.73))
    # In miniature, keep the three shapes visible together at the end.
    end=gate(t,.76,.849,.975,1)
    if end<=0:
        return
    for j,(x,col,form) in enumerate([(360,TEAL,"r=0"),(960,GOLD,"r=1"),(1560,PINK,"r=2")]):
        u=ease(t,.764+.012*j,.849+.012*j)
        tex(c,form,(x,280),62,col,end)
        if j==0:
            for m in [-1,1]:
                for n in [-1,1]:
                    dot(c,(x+63*m*u,566+63*n*u),col,13,end)
        else:
            for n in range(-2 if j==2 else 0,3 if j==2 else 1):
                line(c,(x-230*u,566+76*n),(x+230*u,566+76*n),col,2,end*.55)
                for m in range(-2,3):
                    if n==0 and j==2:
                        line(c,(x+76*m,566-227*u),(x+76*m,566+227*u),col,2,end*.55)
                    dot(c,(x+76*m*u,566+76*n*u),col,10,end)
            for sign in [1,-1]:
                arrow(c,(x+201*sign*u,566),(x+240*sign*u,566),col,3,end,16)
        b=ease(t,.832+.031*j,.914+.03*j)
        tex(c,r"|\mathcal{T}|" if j==0 else r"\infty",(x,913),61,col,end*b)


def retime(t,stops):
    """Piecewise linear retiming keeps landmarks aligned to spoken phrases."""
    previous,out=0,0
    for nxt,end in (*stops,(1,1)):
        if t<=nxt:
            return mix(out,end,(t-previous)/(nxt-previous))
        previous,out=nxt,end
    return 1


BEATS = [
    [(0.31,.20),(.55,.26),(.67,.515),(.78,.70)],
    [(.26,.075),(.49,.43),(.76,.706)],
    [(.25,.213),(.476,.441),(.596,.669),(.723,.897)],
    [(.235,.059),(.34,.2),(.5,.418),(.663,.664),(.81,.916)],
    [(.19,.16),(.287,.325),(.42,.56),(.51,.654),(.752,.84)],
    [(.17,.2),(.32,.39),(.524,.52),(.714,.693),(.85,.799)]
]


def draw(c,i,t):
    z=i+(retime(t,BEATS[i]) if i<6 else t)
    if z<2:
        finite(c,z)
    elif z<6:
        one(c,z)
    elif z<9.16:
        two(c,z)
    if z>=9:
        general(c,z-9)
