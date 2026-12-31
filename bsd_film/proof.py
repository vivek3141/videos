"""A visual guide to the intersection-counting idea in the proposed proof.

The two functions in the model are restrictions of polynomials. Their
difference at the right crossing can vary while their left values agree.
The residue layers use actual affine solutions of E modulo 5, 7 and 11.
"""
from math import sin, cos, pi
from functools import lru_cache
from ink import *
from chord import View, P, Q, PPQ, EQ
from paintings import grad, polygon, light, gild, rim, ornament, box, stars, BRASS, GILT
import random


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


def plane(c, cam, w, h, nx, ny, height=0, a=1, draw=1):
    if a<=0:
        return
    p = lambda x,y: cam(x,y,height)
    for j in range(nx+1):
        x=w*(2*j/nx-1)
        v=ease(draw,.42*abs(x/w),.58+.42*abs(x/w))
        line(c,p(x,-h*v),p(x,h*v),FAINT,2,a*(1 if j in (0,nx) else .52))
    for j in range(ny+1):
        y=h*(2*j/ny-1)
        v=ease(draw,.42*abs(y/h),.58+.42*abs(y/h))
        line(c,p(-w*v,y),p(w*v,y),FAINT,2,a*(1 if j in (0,ny) else .52))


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


def gate(t,a,b,c,d):
    return ease(t,a,b)*(1-ease(t,c,d))


def extension(c,cam,t,a):
    """One actual extension of the two functions after the gap closes.

    Substituting y = ±.285(x²−R²) gives exactly section(x, ±1, 0).
    Agreement at the two crossings is a necessary condition in general.
    """
    if not a:
        return
    def surf(x,y):
        return cam(x,y,1.65+.123*x-.017*(x*x-R*R)+(.051/.285)*y)
    for j in range(-6,7):
        y=j/3
        u=ease(t,1.231+.007*abs(j),1.351+.009*abs(j))
        path(c,[surf(x,y) for x in np.linspace(-3.24*u,3.24*u,64)],TEAL,2,.47*a)
    for j in range(-10,11):
        x=j*.324
        u=ease(t,1.226+.003*abs(j),1.34+.005*abs(j))
        line(c,surf(x,-2*u),surf(x,2*u),TEAL,2,.47*a)


def pane(c,cam,x,y,z,a,amount):
    """A glass plate with a cut edge, retaining the exact coordinate map."""
    if a<=0 or amount<=0:return
    u=x*amount
    v=y*amount
    pts=[cam(xx,yy,z) for xx,yy in [(-u,v),(u,v),(u,-v),(-u,-v)]]
    with layer(c,a):
        c.save()
        c.move_to(*pts[0])
        for p in pts[1:]:c.line_to(*p)
        c.close_path()
        c.clip()
        fill=grad(pts[0],pts[2],'#182632','#0b1e27','#071219','#173441','#0a1523')
        box(c,0,0,1920,1080,fill)
        light(c,*cam(-.74*u,.28*v,z),330,123,'#3f8b9a',.2)
        c.restore()
        for j in [1,2]:
            l,r=pts[j:j+2]
            pts2=[l,r,(r[0],r[1]+8),(l[0],l[1]+8)]
            polygon(c,pts2,grad(l,r,'#17425a','#72a3b3','#224050','#477082','#183041'))
        path(c,pts+[pts[0]],'#8fc4ca',2.3,.83)
        for p in pts:
            dot(c,p,BLACK,7,1,False)
            gild(c,*p,5.7)


def gauze(c,cam,points,up,col,a):
    """A curtain of vertical fibres reveals which input owns each height."""
    if up<.001 or a<=0:return
    top=[cam(x,y,up*z) for x,y,z in points]
    foot=[cam(x,y) for x,y,z in points]
    polygon(c,top+foot[::-1],col,.10*a*up)
    for j in range(0,len(points)-4,4):
        u=lerp(top[j],foot[j],.8)
        line(c,top[j],u,col,2,.105*up*a)
    for i in [1,2,3]:
        path(c,[lerp(x,y,i*.25) for x,y in zip(top[::4],foot[::4])],col,1.2,.24*up*a)


def lantern(c,cam,t,a):
    """Colour a single-valued surface with a travelling section of light."""
    if a<=0:return
    def loc(x,y):
        return cam(x,y,1.65+.123*x-.017*(x*x-R*R)+(.051/.285)*y)
    f=ease(t,1.223,1.369)
    x0=mix(-3.24,3.24,ease(t,1.269,1.437))
    left,right=-3.24*f,3.24*f
    for i in range(44):
        x=mix(left,right,i/44)
        y=mix(left,right,(i+1)/44)
        v=max(0,1-abs(x-x0)/.88)
        polygon(c,[loc(x,-2*f),loc(x,2*f),loc(y+.008,2*f),loc(y+.008,-2*f)],
                TEAL,(.075+.18*v)*a)
    if left<x0<right:
        p,q=loc(x0,-2*f),loc(x0,2*f)
        line(c,p,q,GILT,2,.82*a)
        for j in range(11):
            dot(c,lerp(p,q,j/10),WHITE,3.4,.68*a,False)


def space(c,t):
    """Rotate the input plane while leaving the two vertical fibres fixed."""
    orbit=.11*ease(t,.388,.579)+.89*ease(t,.764,.96)
    yaw=(-.209+.35*ease(t,.904,1.427))*orbit
    cam=Camera((960,540+71*orbit),192-23*orbit,yaw,1.14*orbit)
    up=ease(t,.401,.607)
    a=1-ease(t,1.423,1.524)
    pane(c,cam,3.54,2,0,.87*a,ease(t,-.043,.143))
    plane(c,cam,3.54,2.00,14,8,a=a*ease(t,0,.056),draw=ease(t,-.043,.143))
    root=ease(t,.39,.438)*a
    mismatch=1.04*(1-ease(t,1.127,1.245))
    sections=[(side,col,[section(3*k/96,side,mismatch) for k in range(-96,97)])
              for side,col in [(1,BLUE),(-1,GOLD)]]
    # Keep both shadows behind both graphs when the curves cross in projection.
    if up:
        for side,col,pts in sections:
            gauze(c,cam,pts,up,col,a*(1-.48*orbit))
            path(c,[cam(x,y) for x,y,z in pts],col,4,a*up*(.68-.29*orbit))
            for x,y,z in pts[::8]:
                line(c,cam(x,y),cam(x,y,up*z),col,2,.19*a*up)
    lantern(c,cam,t,gate(t,1.236,1.322,1.441,1.496))
    extension(c,cam,t,gate(t,1.236,1.315,1.423,1.504))
    for j,(side,col,pts) in enumerate(sections):
        reveal=ease(t,.132+j*.082,.349+j*.049)
        curve=[cam(x,y,up*z) for x,y,z in pts]
        path(c,curve,col,13,.115*a,reveal)
        path(c,curve,col,6.5,a,reveal)
        # Trace a sample along each restricted graph. Its projection stays on
        # the corresponding input curve throughout the tilt.
        if 0<reveal<1:
            tip=section(mix(-3,3,reveal),side,mismatch)
            dot(c,cam(tip[0],tip[1]),col,8,gate(reveal,0,.08,.92,1))
        sweep=gate(t,.424+j*.052,.499+j*.052,.77,.868)
        if sweep:
            x,y,z=section(mix(-2.91,2.91,ease(t,.435+j*.048,.807+j*.018)),side,mismatch)
            line(c,cam(x,y),cam(x,y,up*z),col,4,sweep)
            dot(c,cam(x,y),col,7,.74*sweep)
            dot(c,cam(x,y,up*z),col,11,sweep)
        tex(c,'f' if side>0 else 'g',(curve[0][0]-54,curve[0][1]),50,col,
            gate(t,.411+.072*j,.478+.072*j,1.415,1.496))
    for j,x in enumerate((-R,R)):
        origin=cam(x,0)
        corr=cam(x,0,up*section(x,1,mismatch)[2])
        other=cam(x,0,up*section(x,-1,mismatch)[2])
        ok=1 if not j else ease(t,1.216,1.248)
        line(c,origin,other,WHITE,3,.78*root*up,[8,9])
        dot(c,origin,WHITE,11,root)
        pulse(c,origin,WHITE,t,.397+j*.063,.476+j*.063,root)
        pulse(c,origin,WHITE,t,1.284-.268*j,1.356-.268*j,root)
        if not j:
            dot(c,corr,GREEN,13,up*root)
            pulse(c,corr,GREEN,t,1.277,1.381,root)
        else:
            gap=up*root*(1-ok)
            if gap:
                light(c,*lerp(other,corr,.5),77,106,RED,.20*gap)
                for v in (corr,other):
                    line(c,(v[0]-14,v[1]),(v[0]+19,v[1]),RED,2.7,.92*gap)
            line(c,other,corr,RED,4,gap,[8,8])
            dot(c,other,GOLD,12,gap)
            dot(c,corr,BLUE,12,gap)
            pulse(c,corr,RED,t,.951,1.055,gap)
            pulse(c,other,RED,t,1.009,1.112,gap)
            dot(c,corr,GREEN,13,up*root*ok)
            pulse(c,corr,GREEN,t,1.214,1.31,root)
        # Bring each constraint in on its own spoken cue.
        eq=(960+(-1 if not j else 1)*330,940)
        reveal=ease(t,.919,.987) if j else ease(t,1.251,1.317)
        xp="z'" if j else 'z'
        tex(c,xp,(origin[0],origin[1]+51),45,WHITE,reveal*a)
        tex(c,rf'f({xp})=g({xp})',eq,57,GREEN,reveal*a*ease(ok,.49,1))
        if j:
            tex(c,rf'f({xp})\ne g({xp})',eq,57,RED,reveal*a*(1-ease(ok,0,.49)))


@lru_cache(None)
def affine(p):
    return [(x,y) for x in range(p) for y in range(p)
            if (y*y-x**3+4*x-1)%p==0]


def arc(c,start,end,t,bend,color,a,r=11):
    if a<=0 or not 0<t<1:
        return
    for j in range(4,-1,-1):
        k=t-.021*j
        if k>=0:
            x,y=lerp(start,end,k)
            dot(c,(x,y-bend*4*k*(1-k)),color,r*(1-.137*j),a*(1-j/5),j==0)


def layers(c,t):
    """Count on each grid, then pick out three reductions of one point."""
    cam=Camera((586,535),182,-.217+.103*ease(t,1.515,2.07),1.288)
    fall=1-ease(t,2.032,2.146)
    hot=[]
    for j,p in enumerate([5,7,11]):
        # Leave a clear gap between successive tilted planes.
        z=(1-j)*1.72
        start=1.492+.073*j
        a=ease(t,start,start+.063)*fall
        if a<=0:
            continue
        w=2.08
        pane(c,cam,w,w,z,a,ease(t,start,start+.061))
        plane(c,cam,w,w,p-1,p-1,z,a)
        q=lambda x,y: cam(w*(2*x/(p-1)-1),w*(2*y/(p-1)-1),z)
        interesting=(PPQ[0]%p,PPQ[1]%p)
        show=ease(t,1.788+.03*j,1.856+.03*j)
        for k,pt in enumerate(affine(p)):
            step=start+.023+.057*k/len(affine(p))
            progress=ease(t,step,step+.039)
            pos=q(*pt)
            dot(c,pos,BLUE,10,a*progress*(1-.49*show))
            pulse(c,pos,BLUE,t,step+.02,step+.064,a*.6)
        # Sweep the light parallel to one input axis and make the holes
        # in each sheet line up with the retained solutions.
        sweep=ease(t,start+.019,start+.104)
        lit=sin(pi*sweep)
        if lit>0:
            line(c,q((p-1)*sweep,0),q((p-1)*sweep,p-1),GILT,3,a*lit)
        target=q(*interesting)
        if show:
            ring(c,target,21,GILT,2,a*show)
            light(c,*target,72,31,GREEN,.30*show*a)
        dot(c,target,GREEN,13,a*show)
        pulse(c,target,GREEN,t,1.813+.03*j,1.936+.03*j,a)
        hot.append(target)
        y=cam(0,0,z)[1]
        # The displayed array is the affine chart. Account separately
        # for the shared point at infinity when counting projective points.
        n=len(affine(p))
        simplify=ease(t,1.758+.03*j,1.823+.03*j)
        tex(c,rf'N_{{{p}}}=',(1274,y),58,TEAL,a,'right')
        tex(c,rf'{n}+1=',(1294,y),58,WHITE,a*ease(t,start+.075,start+.113)*(1-ease(simplify,0,.3)),'left')
        tex(c,str(n+1),(mix(1498 if n<10 else 1530,1294,ease(simplify,.26,1)),y),58,TEAL,
            a*ease(t,start+.092,start+.137),'left')
        tex(c,str(interesting),(1642,y),56,GREEN,a*show)
    if len(hot)==3:
        for p,q in zip(hot,hot[1:]):
            z=ease(t,1.882,1.981)
            line(c,lerp(p,q,.11),lerp(p,q,.11+.78*z),GREEN,2.8,z*fall*.7,[8,9])
        for j,start in enumerate(hot):
            arc(c,start,TARGET,ease(t,2.018+.009*j,2.186+.009*j),148-j*75,GREEN,1,13)

CHART=View(434,510,152,68,58,1030,152,905)
TARGET=CHART(PPQ)


def condition(c,t):
    """Keep like terms in the same columns as x and y are replaced."""
    a=gate(t,2.409,2.491,3.154,3.222)
    source=(1200,1297,1392,1489,1571,1659,1745)
    for k,s in enumerate(('ax','+','by','+','c','=','0')):
        tex(c,s,(source[k],335),63,WHITE,a)
    for k,s in enumerate(('3a','-','4b','+','c','=','0')):
        start=2.52+.02*k
        col=PINK if k==0 else GOLD if k in (1,2) else WHITE
        tex(c,s,(source[k],549),63,col,a*ease(t,start,start+.036))
    # Project the same coordinates that were just picked off the two axes
    # to the terms which survive evaluation at this point.
    for j,(start,col) in enumerate([((890,510),PINK),((434,782),GOLD)]):
        arc(c,start,(source[2*j],503),ease(t,2.441+.03*j,2.533+.03*j),
            96 if not j else -118,col,a,9)
    drop=gate(t,2.475,2.537,2.666,2.721)
    for k in [0,2]:
        arrow(c,(source[k],405),(source[k],482),PINK if not k else GOLD,3.5,drop,15)
    tex(c,'x=3',(1321,778),56,PINK,gate(t,2.838,2.891,3.035,3.089))
    tex(c,'y=-4',(1613,778),56,GOLD,gate(t,2.792,2.851,3.035,3.089))
    # Once the point is imposed the constant is fixed by the other two.
    tex(c,'c=4b-3a',(1473,778),61,GREEN,gate(t,3.09,3.142,3.174,3.225))


def show_pencil(c,t):
    """One point determines a family of lines. Two of them suffice to find it."""
    g=CHART
    alpha=gate(t,2.135,2.25,3.153,3.225)
    graph=gate(t,2.112,2.208,3.578,3.636)+ease(t,3.791,3.862)
    g.graph(c,ease(t,2.073,2.25),graph)
    tex(c,EQ,(528,86),54,BLUE,alpha)
    fade=1-ease(t,3.119,3.192)
    # Pull the coordinates off the two axes before using them algebraically.
    for j,(point,dx,dy,name,col) in enumerate([((3,0),0,-56,'3',PINK),((0,-4),-64,0,'-4',GOLD)]):
        p=g(point)
        u=ease(t,2.216+.029*j,2.29+.029*j)
        k=gate(t,2.216+.029*j,2.249+.029*j,2.598,2.671)
        line(c,TARGET,lerp(TARGET,p,u),col,3,k,[9,9])
        dot(c,p,col,9,k*u)
        tex(c,name,(p[0]+dx,p[1]+dy),49,col,k*u)
    # Each successive line is a true rotation about the unknown point.
    one=ease(t,2.359,2.456)
    pivot=ease(t,3.041,3.176)
    angle=.705+1.575*pivot
    first=(3-.78*cos(angle),-4-.78*sin(angle)*g.sx/g.sy)
    g.secant(c,first,PPQ,fade*(1-gate(t,2.698,2.799,3.009,3.057)),one,WHITE,4)
    wheel=gate(t,2.647,2.709,2.86,2.932)
    if wheel:
        # A direction dial. Opposite notches specify the same line.
        ring(c,TARGET,89,BRASS,2.5,wheel)
        ring(c,TARGET,104,BRASS,1.6,.7*wheel)
        for j in range(72):
            ang=j*pi/36
            pos=lambda d:(TARGET[0]+d*cos(ang),TARGET[1]+d*sin(ang))
            line(c,pos(90),pos(103 if j%3==0 else 96),GILT,2,wheel*.92)
        u=ease(t,2.681,2.841)
        for j in (-1,1):
            z=-pi*11/12*u
            pt=(TARGET[0]+j*90*cos(z),TARGET[1]+j*90*sin(z))
            dot(c,pt,GILT,5,wheel)
    for k in range(12):
        u=ease(t,2.676+.0112*k,2.739+.0112*k)
        if u<=0:
            continue
        angle=k*pi/12
        point=(3+cos(angle),-4+sin(angle)*g.sx/g.sy)
        col=GOLD if k==0 else PINK if k==6 else GREY
        opacity=1 if k in (0,6) else .58*(1-ease(t,2.823,2.932))
        g.secant(c,PPQ,point,fade*opacity,u,col,4 if k in (0,6) else 2.5)
    mark=gate(t,2.166,2.216,2.642,2.704)+gate(t,2.868,2.923,3.132,3.213)
    dot(c,TARGET,GREEN,14,mark)
    label=gate(t,2.248,2.302,2.619,2.671)+gate(t,2.912,2.955,3.013,3.058)
    tex(c,'(3,-4)',g.offset(PPQ,-283,115),54,GREEN,label)
    pulse(c,TARGET,GREEN,t,2.181,2.317)
    pulse(c,TARGET,GREEN,t,2.864,3.012)
    condition(c,t)


def local_counts(c,t):
    """Match the three views in the earlier stack, looking straight down."""
    for j,p in enumerate([5,7,11]):
        a=gate(t,3.627+.021*j,3.679+.021*j,3.755+.013*j,3.814+.008*j)
        x=222+301*j
        q=lambda u,v:(x+212*(u/(p-1)-.5),522-212*(v/(p-1)-.5))
        hit=q(PPQ[0]%p,PPQ[1]%p)
        if a:
            for k in range(p):
                line(c,q(k,0),q(k,p-1),FAINT,1.9,a)
                line(c,q(0,k),q(p-1,k),FAINT,1.9,a)
            for u,v in affine(p):
                dot(c,q(u,v),TEAL,7.5,a)
            tex(c,rf'N_{{{p}}}={len(affine(p))+1}',(x,714),48,TEAL,a)
            dot(c,hit,GREEN,10,a*ease(t,3.696+.017*j,3.739+.017*j))
            pulse(c,hit,GREEN,t,3.718+.014*j,3.787+.014*j,a)
        arc(c,hit,TARGET,ease(t,3.764+.012*j,3.863+.012*j),99-84*j,GREEN,1,10)


def order(c,t,center):
    # The same quadratic Taylor approximation as in the opening. Its
    # horizontal tangent becomes the first axis of the integer lattice.
    a=gate(t,3.217,3.269,3.326,3.386)
    if not a:
        return
    g=lambda x:(center[0]+2970*x,center[1]-19000*1.59754815*x*x)
    line(c,g(0),(1847,center[1]),GREY,3,a)
    line(c,g(0),(1052,center[1]),GREY,3,a)
    tex(c,'1',(center[0],center[1]+63),47,WHITE,a)
    tex(c,'s',(1842,center[1]+53),45,WHITE,a)
    path(c,[g(w) for w in np.linspace(-.106,.106,161)],PINK,6,a,ease(t,3.209,3.279))
    tex(c,r'L(E,s)\approx1.60\,(s-1)^2',(center[0],806),55,PINK,a)
    w=.094*(1-ease(t,3.264,3.335))
    line(c,g(-w),g(w),GOLD,3.5,a*ease(t,3.259,3.281),[10,9])
    for sign in (-1,1):
        dot(c,g(sign*w),GOLD,10,a*ease(t,3.266,3.286))
    pulse(c,center,GOLD,t,3.323,3.391)


def lattice(c,t):
    """Order two, two independent steps, and the same point found two ways."""
    center=(1450,538)
    g=lambda m,n:(center[0]+106*m,center[1]-106*n)
    order(c,t,center)
    for j,(s,x,color,start) in enumerate([(r'\mathrm{rank}\,E(\mathbb{Q})',685,GOLD,3.349),
                                          ('=',943,WHITE,3.317),
                                          (r'\mathrm{ord}_{s=1}\,L(E,s)',1272,PINK,3.233)]):
        tex(c,s,(x,92+5*(j==2)),74,color,ease(t,start,start+.063))
    for sign in (-1,1):
        for start,dx,dy,col in [(3.332,3.77,0,GOLD),(3.39,0,2.8,PINK)]:
            v=ease(t,start,start+.085)
            if v:
                arrow(c,center,g(sign*dx*v,sign*dy*v),col,4,.78*v,18)
    for i in range(-3,4):
        u=ease(t,3.751+.022*abs(i),3.867+.017*abs(i))
        if i:
            line(c,g(i,-2.56*u),g(i,2.56*u),FAINT,2.5,.8*u)
    for j in (-2,-1,1,2):
        u=ease(t,3.769+.022*abs(j),3.887+.017*abs(j))
        line(c,g(-3.5*u,j),g(3.5*u,j),FAINT,2.5,.8*u)
    for i in range(-3,4):
        for j in range(-2,3):
            if i and j:
                start=3.738+.019*(abs(i)+abs(j))
                phase=ease(t,start,start+.086)
                dot(c,g(i,j*phase),GREY,8,.86*phase)
            else:
                start=3.325+.023*abs(i) if i else 3.381+.024*abs(j)
                if not i and not j:
                    start=3.319
                col=GOLD if i else PINK if j else WHITE
                dot(c,g(i,j),col,10 if i or j else 13,ease(t,start,start+.046))
    chart=1-ease(t,3.573,3.625)+ease(t,3.817,3.874)
    for pt,m,n,col,name,start,dx in [(P,1,0,GOLD,'P',3.371,48),(Q,0,1,PINK,'Q',3.424,-64)]:
        u=ease(t,start,start+.079)
        pulse(c,g(m,n),col,t,start,start+.087)
        arc(c,g(m,n),CHART(pt),u,132+(51 if n else 0),col,1)
        dot(c,CHART(pt),col,13,u*chart)
        tex(c,name,CHART.offset(pt,dx,-63),48,col,ease(u,.85,1)*chart)
    # A proposed extra direction is already a combination of the first two.
    k=gate(t,3.492,3.545,3.583,3.63)
    arrow(c,g(0,0),lerp(g(0,0),g(2,1),ease(t,3.492,3.538)),GREEN,4,k,20)
    for start in [3.535,3.805]:
        a=gate(t,3.535,3.555,3.595,3.645) if start<3.6 else 1
        for j,(p,q) in enumerate([((0,0),(1,0)),((1,0),(2,0)),((2,0),(2,1))]):
            u=ease(t,start+.019*j,start+.019*j+.021)
            if u:
                col=PINK if j==2 else GOLD
                arrow(c,g(*p),lerp(g(*p),g(*q),u),col,6,a,22)
                dot(c,lerp(g(*p),g(*q),u),col,8,a)
    local_counts(c,t)
    u=ease(t,3.855,3.936)
    glow=gate(t,3.52,3.558,3.613,3.667)+ease(t,3.844,3.875)
    dot(c,g(2,1),GREEN,13,glow)
    pulse(c,g(2,1),GREEN,t,3.847,3.952)
    arc(c,g(2,1),TARGET,u,89,GREEN,1)
    dot(c,TARGET,GREEN,14,ease(t,3.854,3.887))
    tex(c,'(3,-4)',CHART.offset(PPQ,-283,115),54,GREEN,ease(t,3.875,3.935))
    tex(c,'2P+Q',(1450,913),57,GREEN,glow)
    pulse(c,TARGET,GREEN,t,3.916,3.989)


@lru_cache(None)
def epilogue():
    """The last object on the wall is the finished correspondence itself."""
    im=cairo.ImageSurface(cairo.FORMAT_RGB24,1920,1080)
    c=cairo.Context(im)
    box(c,0,0,1920,1080,grad((0,0),(380,1080),'#060f19','#112232','#050d17'))
    light(c,980,510,816,510,BLACK,.91)
    light(c,245,1001,614,315,'#eead52',.11)
    stars(c,1920,1080,random.Random(33),620)
    rim(c,9,9,1902,1062,27)
    for x in [63,1857]:
        for y in [62,1018]:
            ornament(c,x,y,.57)
    return im


def draw(c,i,t):
    clock=i+t
    end=ease(clock,3.793,3.948)
    if end:
        c.set_source_surface(epilogue(),0,0)
        c.paint_with_alpha(end)
        c.save()
        c.translate(960,540)
        c.scale(1-.084*end,1-.084*end)
        c.translate(-960,-540)
    if clock<1.53:
        space(c,clock)
    if 1.488<clock<2.21:
        layers(c,clock)
    if clock>=2:
        show_pencil(c,clock)
    if clock>3.208:
        lattice(c,clock)
    if end:
        c.restore()
