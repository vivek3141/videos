"""A visual guide to the intersection-counting idea in the proposed proof.

The two functions in the model are restrictions of polynomials. Their
difference at the right crossing can vary while their left values agree.
The residue layers use actual affine solutions of E modulo 5, 7 and 11.
"""
from math import sin, cos, pi
from functools import lru_cache
from ink import *
from chord import View, P, Q, PPQ, EQ, bump


class Camera:
    """Yaw about world z followed by tilt about the observer's x-axis."""
    def __init__(self, center, scale, yaw, tilt):
        self.center = center
        self.s = scale
        self.a, self.b = cos(yaw), sin(yaw)
        self.d, self.e = cos(tilt), sin(tilt)

    def __call__(self, x, y, z=0):
        xx = self.a*x - self.b*y
        yy = self.d*(self.b*x + self.a*y) + self.e*z
        return self.center[0] + self.s*xx, self.center[1] - self.s*yy


def plane(c, cam, w, h, nx, ny, height=0, a=1):
    if a<=0:
        return
    p = lambda x,y: cam(x,y,height)
    for j in range(nx+1):
        x=w*(2*j/nx-1)
        line(c,p(x,-h),p(x,h),FAINT,2,a*(1 if j in (0,nx) else .52))
    for j in range(ny+1):
        y=h*(2*j/ny-1)
        line(c,p(-w,y),p(w,y),FAINT,2,a*(1 if j in (0,ny) else .52))


def pulse(c, pos, col, t, start, end, a=1):
    u=ease(t,start,end)
    ring(c,pos,17+38*u,col,4,a*sin(pi*u))


R = 1.7


def section(x, side, mismatch):
    p = x*x-R*R
    y = .285*side*p
    # At x = −R both heights agree. At x = R, their difference is
    # mismatch. When mismatch = 0 they agree at both crossings.
    z = 1.65+.123*x+.034*p
    if side<0:
        z -= .102*p + mismatch*(x+R)/(2*R)
    return x,y,z


def space(c, t):
    """Lift a curve on the base up to the graph of a function on that curve."""
    orbit=ease(t,.335,.734)
    yaw=(-.24+.401*ease(t,.637,1.489))*orbit
    cam=Camera((960,512+103*orbit),206-28*orbit,yaw,1.12*orbit)
    up=ease(t,.415,.702)
    a=1-ease(t,1.399,1.542)
    plane(c,cam,3.54,2.00,14,8,a=a*ease(t,0,.110))
    root=ease(t,.269,.358)*a
    mismatch=1.04*(1-ease(t,1.026,1.208))
    # Base curves remain visible as shadows while their graphs lift.
    for j,(side,col) in enumerate([(1,BLUE),(-1,GOLD)]):
        pts=[section(3*k/98,side,mismatch) for k in range(-98,99)]
        reveal=ease(t,.041+j*.089,.29+j*.089)
        if up>0:
            path(c,[cam(x,y) for x,y,z in pts],col,4,a*(.65-.28*up))
            for x,y,z in pts[2::12]:
                line(c,cam(x,y),cam(x,y,up*z),col,2,.21*a*up)
        curve=[cam(x,y,up*z) for x,y,z in pts]
        path(c,curve,col,12,.09*a,reveal)
        path(c,curve,col,6.5,a,reveal)

    for j,x in enumerate((-R,R)):
        origin=cam(x,0)
        corr=cam(x,0,up*section(x,1,mismatch)[2])
        other=cam(x,0,up*section(x,-1,mismatch)[2])
        ok=1 if not j else ease(t,1.159,1.209)
        line(c,origin,other,WHITE,3,.64*root*up,[8,9])
        dot(c,origin,WHITE,11,root)
        pulse(c,origin,WHITE,t,.337+j*.031,.392+j*.031,root)
        if not j:
            dot(c,corr,GREEN,13,up*root)
            pulse(c,corr,GREEN,t,1.223,1.354,root)
            pulse(c,corr,GREEN,t,.634,.792,root)
        else:
            gap=up*root*(1-ok)
            line(c,other,corr,RED,4,gap,[8,8])
            dot(c,other,GOLD,12,gap)
            dot(c,corr,BLUE,12,gap)
            pulse(c,corr,RED,t,.773,.925,gap)
            pulse(c,other,RED,t,.813,.968,gap)
            dot(c,corr,GREEN,13,up*root*ok)
            pulse(c,corr,GREEN,t,1.176,1.324,root)
        # A pair of alignment marks in the same order as the crossings.
        eq=(600+720*j,904)
        reveal=ease(t,.626+.148*j,.733+.148*j)*a
        xp="z'" if j else 'z'
        tex(c,xp,(origin[0],origin[1]+53),45,WHITE,reveal)
        tex(c,rf'f({xp})=g({xp})',eq,53,GREEN,reveal*(ease(ok,.5,1) if j else 1))
        if j:
            tex(c,rf'f({xp})\ne g({xp})',eq,53,RED,reveal*(1-ease(ok,0,.5)))


@lru_cache(None)
def affine(p):
    return [(x,y) for x in range(p) for y in range(p)
            if (y*y-x**3+4*x-1)%p==0]


def arc(c, start, end, t, bend, color, a, r=11):
    if a<=0 or t<=0:
        return
    x,y=lerp(start,end,t)
    dot(c,(x,y-bend*4*t*(1-t)),color,r,a)


def layers(c,t):
    """Stack affine residue grids in parallel planes and track one reduction."""
    cam=Camera((660,510),178,-.232+.119*ease(t,1.412,2.056),1.286)
    fall=1-ease(t,2.011,2.179)
    show=ease(t,1.791,1.939)
    hot=[]
    for j,p in enumerate([5,7,11]):
        z=(1-j)*1.64*ease(t,1.414,1.704)
        a=ease(t,1.396+.100*j,1.491+.102*j)*fall
        if a<=0:
            continue
        w=1.99
        plane(c,cam,w,w,p-1,p-1,z,a)
        q=lambda x,y: cam(w*(2*x/(p-1)-1),w*(2*y/(p-1)-1),z)
        interesting=(PPQ[0]%p,PPQ[1]%p)
        for k,pt in enumerate(affine(p)):
            progress=ease(t,1.447+j*.094+.006*k,1.555+j*.094+.006*k)
            dot(c,q(*pt),BLUE,9,a*progress*(1-.44*show))
        target=q(*interesting)
        dot(c,target,GREEN,13,a*show)
        pulse(c,target,GREEN,t,1.779+.029*j,1.937+.029*j,a)
        hot.append(target)
        y=cam(0,0,z)[1]
        tex(c,rf'p={p}',(1228,y),54,WHITE,a*ease(t,1.509,1.597))
        tex(c,str(interesting),(1560,y),55,GREEN,a*show)
    if len(hot)==3:
        for p,q in zip(hot,hot[1:]):
            x,y=lerp(p,q,.11)
            line(c,(x,y),lerp(p,q,.89),GREEN,2.6,show*fall*.66,[8,9])
        for j,start in enumerate(hot):
            arc(c,start,CHART(PPQ),ease(t,2.018,2.175),152-j*80,GREEN,1)


CHART=View(434,510,152,68,58,1030,152,905)
TARGET=CHART(PPQ)


def show_pencil(c,t):
    """Dual viewpoints: a point on the cubic and the lines that contain it."""
    alpha=ease(t,2.146,2.264)
    fade=1-ease(t,3.038,3.251)
    g=CHART
    g.graph(c,ease(t,2.107,2.303))
    tex(c,EQ,(528,86),54,BLUE,alpha*(1-ease(t,3.157,3.291)))
    speak=ease(t,2.253,2.355)
    hide=1-ease(t,2.603,2.697)
    return_pt=ease(t,2.889,2.947)
    emphasis=max(hide,return_pt)*(1-ease(t,3.285,3.428))
    mark=ease(t,2.162,2.213)*emphasis
    # First the inclined line. The remaining members of the pencil pivot
    # around precisely the same position, whatever their slope.
    one=ease(t,2.354,2.501)
    all_lines=ease(t,2.682,2.863)
    first=(PPQ[0]-.86,PPQ[1]-1.15)
    g.secant(c,first,PPQ,fade*(1-.68*all_lines),one,WHITE,4)
    for k in range(12):
        u=ease(t,2.665+.0123*k,2.741+.0123*k)
        if u<=0:
            continue
        angle=k*pi/12
        point=(3+cos(angle),-4+sin(angle)*g.sx/g.sy)
        col=GOLD if k==0 else PINK if k==6 else GREY
        opacity=1 if k in (0,6) else .51*(1-.70*return_pt)
        g.secant(c,PPQ,point,fade*opacity,u,col,4 if k in (0,6) else 2.5)
    dot(c,TARGET,GREEN,13,mark)
    at=g.offset(PPQ,-256,86)
    # Keep the point label legible within the fan of lines.
    paint(c,BLACK,emphasis*speak*.96)
    c.rectangle(at[0]-106,at[1]-34,212,68)
    c.fill()
    tex(c,'(3,-4)',at,52,GREEN,speak*emphasis)
    pulse(c,TARGET,GREEN,t,2.181,2.357)
    pulse(c,TARGET,GREEN,t,2.864,3.027)
    tex(c,'ax+by+c=0',(1460,357),62,WHITE,one*fade)
    # A copy of the point supplies the two coefficients in the restriction.
    u=ease(t,2.547,2.676)
    pos=lerp(TARGET,(1460,584),u)
    tex(c,'3a-4b+c=0',(pos[0],pos[1]-131*sin(pi*u)),61,GREEN,fade*ease(u,.3,1))
    if 0<u<1:
        arc(c,TARGET,(1460,584),u,112,GREEN,1-u)
    tex(c,'x=3',(1460-137,803),51,PINK,fade*ease(t,2.819,2.914))
    tex(c,'y=-4',(1460+116,803),51,GOLD,fade*ease(t,2.849,2.944))


def lattice(c,t):
    """Bring the two independent steps back to the integer grid from earlier."""
    center=(1450,540)
    g=lambda m,n:(center[0]+108*m,center[1]-108*n)
    xstep=ease(t,3.304,3.409)
    ystep=ease(t,3.387,3.493)
    a=ease(t,3.262,3.361)
    for sign in (-1,1):
        for v,dx,dy,col in [(xstep,3.77,0,GOLD),(ystep,0,2.8,PINK)]:
            if v>0:
                arrow(c,center,g(sign*dx*v,sign*dy*v),col,4,a*.77,18)
    for i in range(-3,4):
        u=ease(t,3.624+.025*abs(i),3.782+.025*abs(i))
        if i:
            line(c,g(i,-2.50*u),g(i,2.50*u),FAINT,2.5,.76*u)
        for j in range(-2,3):
            if i and j:
                phase=ease(t,3.602+.028*abs(j)+.012*abs(i),3.732+.032*abs(j)+.021*abs(i))
                dot(c,g(i,j*phase),GREY,8,.86*phase)
            else:
                v=ease(t,3.30+.031*abs(i),3.385+.031*abs(i)) if i else (
                    ease(t,3.391+.032*abs(j),3.455+.032*abs(j)) if j else a)
                dot(c,g(i,j),GOLD if i else PINK if j else WHITE,10 if i or j else 13,v)
    for j in (-2,-1,1,2):
        u=ease(t,3.61+.028*abs(j),3.834+.017*abs(j))
        line(c,g(-3.5*u,j),g(3.5*u,j),FAINT,2,.71*u)
    for pt,m,n,col,name,start,dx in [(P,1,0,GOLD,'P',3.342,48),(Q,0,1,PINK,'Q',3.421,-57)]:
        u=ease(t,start,start+.112)
        pulse(c,g(m,n),col,t,start,start+.12)
        if u<1:
            arc(c,g(m,n),CHART(pt),u,132+(51 if n else 0),col,1)
        dot(c,CHART(pt),col,13,u)
        tex(c,name,CHART.offset(pt,dx,-63),48,col,u)
    # Take the two horizontal steps and the one vertical step on the grid.
    for j,(p,q) in enumerate([((0,0),(1,0)),((1,0),(2,0)),((2,0),(2,1))]):
        u=ease(t,3.688+.039*j,3.727+.039*j)
        if u:
            col=PINK if j==2 else GOLD
            arrow(c,g(*p),lerp(g(*p),g(*q),u),col,6,1,22)
            dot(c,lerp(g(*p),g(*q),u),col,8)
    u=ease(t,3.802,3.90)
    dot(c,g(2,1),GREEN,13,ease(t,3.783,3.832))
    pulse(c,g(2,1),GREEN,t,3.794,3.908)
    if 0<u<1:
        arc(c,g(2,1),TARGET,u,146,GREEN,1)
    dot(c,TARGET,GREEN,13,u)
    tex(c,'(3,-4)',CHART.offset(PPQ,-256,86),52,GREEN,u)
    tex(c,'2P+Q',(1450,905),54,GREEN,ease(t,3.754,3.868))
    tex(c,r'\mathrm{rank}\,E(\mathbb{Q})=\mathrm{ord}_{s=1}\,L(E,s)',
        (960,90),60,WHITE,ease(t,3.279,3.415))
    pulse(c,TARGET,GREEN,t,3.868,3.986)
    line(c,(545,145),(831,145),GOLD,4,bump(t,3.554,3.667))
    line(c,(1006,145),(1376,145),GOLD,4,bump(t,3.307,3.457))


def draw(c,i,t):
    clock=i+t
    if clock<1.62:
        # The opening asks the viewer to tilt the picture near the end
        # of the sentence. The mismatch remains visible into the next.
        stops=[(0,.025),(.235,.116),(.49,.374),(.765,.41),(.973,.808),
               (1,.844),(1.144,1.015),(1.248,1.209),(1.37,1.33),(1.594,1.528),(2,2)]
        for (a,v),(b,w) in zip(stops,stops[1:]):
            if clock<=b:
                space(c,mix(v,w,clamp((clock-a)/(b-a))))
                break
    if 1.442<clock<2.185:
        layers(c,mix(1.389,2,clamp((clock-1.442)/.558)) if clock<2 else clock)
    if clock>=2:
        show_pencil(c,clock)
    if clock>3.245:
        lattice(c,clock)
