"""One variable becomes two, then the remaining factor gains a degree.

The rational slope is also the intercept at x=0. That observation lets us
make the parametrization visible, by projecting dots from a line to the circle.
"""
from fractions import Fraction
from math import cos, sin, pi, sqrt

from ink import *
from chord import View, CLOSE, EQ, L, M, H, between

X, Y, S, RIGHT = 528, 542, 325, 1434
CIRCLE = 'x^2+y^2=1'
FIRST = (-1,0)


def show(t,a,b,d,e):
    return ease(t,a,b)*(1-ease(t,d,e))


def spot(c,q,col,t,a=1):
    if 0<t<1:
        ring(c,q,16+38*t,col,4,a*sin(pi*t)*(1-.6*t))


def fraction(z):
    if z.denominator==1:
        return str(int(z))
    sign='-' if z<0 else ''
    return sign+rf'\frac{{{abs(z.numerator)}}}{{{z.denominator}}}'


def screen(x,y,s=S):
    return X+x*s,Y-y*s


def axes(c,s=S,a=1,vertical=1):
    line(c,(70,Y),(993,Y),FAINT,2.8,a)
    line(c,(X,Y-432*vertical),(X,Y+432*vertical),FAINT,2.8,a)
    for j in [-2,-1,1,2]:
        if abs(j)*s<430:
            line(c,(X+j*s,Y-8),(X+j*s,Y+8),FAINT,3,a)
            if abs(j)*s<432*vertical:
                line(c,(X-8,Y+j*s),(X+8,Y+j*s),FAINT,3,a)


def disk(c,a=1,s=S,r=1,progress=1):
    if a>0:
        paint(c,BLUE,a)
        c.set_line_width(6)
        c.arc(X,Y,s*r,0,2*pi*progress)
        c.stroke()


def projection(c,x,y,a=1,horizontal=1):
    line(c,screen(x,0),screen(x,y),GOLD,3,a,[9,9])
    line(c,screen(0,y),screen(x,y),PINK,3,a*horizontal,[9,9])
    dot(c,screen(x,0),GOLD,8,a)
    dot(c,screen(0,y),PINK,8,a*horizontal)


def number_line(c,t):
    axes(c,a=ease(t,.004,.07),vertical=ease(t,.079,.157))
    tex(c,'x',(1006,Y+33),45,GOLD,show(t,.016,.075,.232,.31))
    tex(c,'y',(X+41,121),45,PINK,show(t,.11,.16,.232,.31))
    a=ease(t,.221,.366)
    path(c,[screen(-1.36,1.18),screen(1.36,-.18)],BLUE,6,1,a)
    tex(c,'x+2y=1',(RIGHT,218),83,BLUE,ease(t,.201,.34))
    tex(c,r'y=\frac{1-x}{2}',(RIGHT,419),82,WHITE,ease(t,.471,.594))
    choices=[Fraction(-1,2),Fraction(1),Fraction(1,3),Fraction(-1),Fraction(1,2)]
    prev=choices[0]
    for j,x in enumerate(choices):
        begin=[.402,.648,.716,.785,.861][j]
        end=[.648,.716,.785,.861,1.2][j]
        u=ease(t,begin,begin+.039)
        v=ease(t,.521,.614)
        y=(1-x)/2
        alpha=ease(u,.55,.986)*(1-ease(t,end-.014,end))
        if t>=begin and t<end:
            p=mix(float(prev),float(x),u)
            projection(c,p,.5*(1-p)*v,u,v)
            dot(c,screen(p,.5*(1-p)),TEAL,14,v)
        tex(c,'x='+fraction(x),(RIGHT-161,709),70,GOLD,alpha)
        tex(c,'y='+fraction(y),(RIGHT+164,709),70,PINK,alpha*v)
        arrow(c,(RIGHT-43,709),(RIGHT+45,709),GREY,3,alpha*v)
        prev=x
    # Adjoin one denominator at a time. Every surviving dot sits on the line.
    if t>.733:
        for d in range(2,10):
            for n in range(-d,d+1):
                x=n/d
                if Fraction(n,d).denominator!=d or x==.5:
                    continue
                a=ease(t,.73+d*.014,.777+d*.014)
                dot(c,screen(x,(1-x)/2),TEAL,6.8,a*.86,False)


def circle(c,t):
    old=1-ease(t,0,.103)
    if old:
        with layer(c,old):
            number_line(c,1)
    axes(c,a=1-old)
    disk(c,progress=ease(t,.046,.286))
    tex(c,CIRCLE,(RIGHT,218),78,BLUE,ease(t,.066,.168))
    x=.5
    y=sqrt(3)/2
    u=ease(t,.366,.513)
    v=ease(t,.429,.574)
    tex(c,r'x=\frac{1}{2}',(RIGHT,405),83,GOLD,ease(t,.363,.467))
    line(c,screen(x,-1.18*u),screen(x,1.18*u),GOLD,3,u,[10,10])
    dot(c,screen(x,0),GOLD,9,ease(t,.332,.417))
    for q in (-y,y):
        line(c,screen(x,q),screen(x-x*v,q),PINK,3,v,[9,9])
        dot(c,screen(0,q),PINK,8,v)
        dot(c,screen(x,q),PINK,13,v)
        spot(c,screen(x,q),PINK,ease(t,.8,.976))
    tex(c,r'y^2=1-\frac{1}{4}=\frac{3}{4}',(RIGHT,581),68,WHITE,ease(t,.435,.546))
    tex(c,r'y=\pm\frac{\sqrt{3}}{2}',(RIGHT-78,789),79,PINK,ease(t,.572,.71))
    tex(c,r'\notin\ \mathbb{Q}',(RIGHT+155,789),68,PINK,ease(t,.785,.916))


def param(m):
    return (1-m*m)/(1+m*m),2*m/(1+m*m)


def fixed(c,a=1,tag=1):
    dot(c,screen(*FIRST),GOLD,14,a)
    tex(c,'(-1,0)',(X-S-72,Y-69),43,GOLD,a*tag)


def through(c,m,u=1,a=1,mark=1):
    pt=screen(*param(m))
    l=screen(-1,0)
    with clip(c,68,98,932,883):
        line(c,screen(-1-.396*ease(u,.45,1),-.396*m*ease(u,.45,1)),
             lerp(l,screen(1.43,2.43*m),u),WHITE,4,a)
    dot(c,pt,PINK,14,a*mark)
    return pt


def triangle(c,m,a,half=0):
    line(c,screen(-1,0),screen(0,0),GOLD,4,a)
    line(c,screen(0,0),screen(0,m),TEAL,4,a)
    tex(c,'1',screen(-.5,-.13),46,GOLD,a)
    tex(c,'m',screen(.107,m*.5),49,TEAL,a*(1-ease(half,0,.45)))
    tex(c,r'\frac{1}{2}',screen(.115,m*.5),53,TEAL,a*ease(half,.53,1))
    dot(c,screen(0,m),TEAL,10,a)


def slope(c,t):
    old=1-ease(t,.014,.162)
    if old:
        with layer(c,old):
            circle(c,1)
    axes(c,a=1-old)
    disk(c,a=1-old)
    tex(c,CIRCLE,(RIGHT,218),78,BLUE,1-old)
    m0=1/sqrt(3)
    z=ease(t,.724,.932)
    # Keep the upper intersection, then pivot around the point on the left.
    q=param(m0)
    projection(c,*q,show(t,.014,.166,.406,.597))
    dot(c,screen(*q),PINK,14,show(t,.014,.166,.63,.727))
    a=ease(t,.145,.246)
    m=mix(m0,.5,z)+.275*sin(pi*z)
    through(c,m,ease(t,.5,.703),ease(t,.511,.601),ease(t,.626,.706))
    triangle(c,m,ease(t,.669,.792),z)
    fixed(c,a)
    spot(c,screen(*FIRST),GOLD,ease(t,.18,.314))
    tex(c,'(-1)^2+0^2=1',(RIGHT,427),62,GOLD,show(t,.166,.274,.495,.584))
    tex(c,r'x=\frac{1}{2}',(RIGHT,614),77,GOLD,show(t,.36,.42,.501,.56))
    tex(c,'y=m(x+1)',(RIGHT,427),66,WHITE,ease(t,.569,.727))
    tex(c,r'm=\frac{1}{2}',(RIGHT,658),84,TEAL,ease(t,.828,.937))


def factor(c,t):
    axes(c)
    disk(c)
    through(c,.5)
    triangle(c,.5,1-ease(t,.071,.18),1)
    fixed(c)
    tex(c,CIRCLE,(RIGHT,mix(218,135,ease(t,.01,.19))),mix(78,64,ease(t,.01,.19)),BLUE)
    tex(c,'y=m(x+1)',(RIGHT,427),66,WHITE,1-ease(t,.019,.1))
    tex(c,r'm=\frac{1}{2}',(RIGHT,658),84,TEAL,1-ease(t,.004,.094))
    tex(c,r'y=\frac{1}{2}(x+1)',(RIGHT,284),68,TEAL,ease(t,.07,.187))
    tex(c,r'x^2+\frac{1}{4}(x+1)^2=1',(RIGHT,432),60,WHITE,ease(t,.186,.274))
    tex(c,r'5x^2+2x-3=0',(RIGHT,567),63,WHITE,ease(t,.267,.348))
    a=ease(t,.412,.528)
    spot(c,screen(*FIRST),GOLD,ease(t,.445,.616))
    tex(c,'x=-1',(RIGHT-192,717),59,GOLD,a*(1-ease(t,.548,.607)))
    tex(c,'(x+1)',(RIGHT-195,717),64,GOLD,ease(t,.607,.675))
    tex(c,'(5x-3)',(RIGHT+39,717),64,PINK,ease(t,.638,.736))
    tex(c,'=0',(RIGHT+231,717),63,WHITE,ease(t,.659,.745))
    x,y=param(.5)
    u,v=ease(t,.776,.869),ease(t,.872,.961)
    projection(c,x,y,u,v)
    dot(c,screen(x,y),PINK,14)
    tex(c,r'x=\frac{3}{5}',(RIGHT-154,882),77,PINK,u)
    tex(c,r'y=\frac{4}{5}',(RIGHT+147,882),77,PINK,v)
    spot(c,screen(x,y),PINK,ease(t,.86,.994))


def slopes(c,t):
    a=1-ease(t,.014,.1)
    if a:
        with layer(c,a):
            factor(c,1)
    axes(c,a=1-a)
    disk(c,a=1-a)
    tex(c,CIRCLE,(RIGHT,135),64,BLUE,1-a)
    # Fractions on the y axis and their images have the same color.
    # Reverse direction in the second half, tracing each ray backwards.
    m=.5
    stops=[(.107,.207,1),(.247,.344,1/3),(.365,.476,-.5),(.532,.625,-1),
           (.656,.749,.75),(.793,.911,.5)]
    for first,last,next_m in stops:
        m=mix(m,next_m,ease(t,first,last))
    a=ease(t,.018,.084)
    tex(c,'y=m(x+1)',(RIGHT,284),65,TEAL,a)
    tex(c,r'(x+1)((1+m^2)x+m^2-1)=0',
        (RIGHT,432),49,WHITE,show(t,.129,.231,.483,.553))
    tex(c,r'x=\frac{1-m^2}{1+m^2}',(RIGHT-163,634),67,PINK,ease(t,.261,.351))
    tex(c,r'y=\frac{2m}{1+m^2}',(RIGHT+167,634),67,PINK,ease(t,.335,.436))
    tex(c,r'm=\frac{y}{x+1}',(RIGHT,432),69,TEAL,ease(t,.55,.63))
    q=param(m)
    through(c,m,1,a)
    fixed(c,a,1-ease(t,.263,.347))
    dot(c,screen(0,m),TEAL,12,a)
    tag = show(t,.545,.611,.713,.792)
    line(c,screen(-1,0),screen(q[0],0),GOLD,3,tag)
    line(c,screen(q[0],0),screen(*q),PINK,3,tag)
    dot(c,screen(*q),PINK,14,a)
    # Highlight the universal correspondence with a fan of rational secants.
    for j,n in enumerate(range(-9,10)):
        u=ease(t,.743+j*.009,.811+j*.009)
        if u:
            x,y=param(n/8)
            start=screen(0,n/8)
            end=screen(x,y)
            line(c,screen(-1,0),end,GREY,1.7,u*.51)
            dot(c,start,TEAL,6,u,False)
            dot(c,lerp(start,end,u),PINK,7,u,False)
    tex(c,r'm\in\mathbb{Q}',(RIGHT-170,863),56,TEAL,ease(t,.771,.845))
    tex(c,r'\longleftrightarrow',(RIGHT-13,863),58,WHITE,ease(t,.822,.911))
    tex(c,r'(x,y)',(RIGHT+155,863),56,PINK,ease(t,.837,.929))


def new_circle(c,t):
    a=1-ease(t,0,.109)
    if a:
        with layer(c,a):
            slopes(c,1)
    # Pull out before the radius changes. The old base point remains
    # pinned at x=-1 in the chart even as the circle leaves it behind.
    k=ease(t,.126,.306)
    u=ease(t,.292,.471)
    s=mix(S,211,k)
    axes(c,s,1-a)
    disk(c,1-a,s,sqrt(1+2*u))
    p=screen(-1,0,s)
    z=(1-a)*(1-ease(t,.434,.538))
    dot(c,p,GOLD,14,z)
    spot(c,p,GOLD,ease(t,.135,.259))
    tex(c,CIRCLE,(RIGHT,mix(135,279,k)),mix(64,75,k),BLUE,(1-a)*(1-ease(t,.28,.319)))
    tex(c,'x^2+y^2=3',(RIGHT,279),75,BLUE,ease(t,.319,.377))
    tex(c,'(-1,0)',(RIGHT,493),65,GOLD,show(t,.095,.181,.378,.476))
    # Finite inspections are a visualization only, not a proof. The
    # common-denominator grid makes both rational coordinates visible.
    for j,d in enumerate([1,2,3,4,5,6,8,10,12]):
        start=.471+j*.05
        op=show(t,start,start+.025,start+.05,start+.075)
        if op:
            for i in range(-2*d,2*d+1):
                for v in range(-2*d,2*d+1):
                    dist=abs(sqrt(i*i+v*v)/d-sqrt(3))
                    bright=max(0,1-dist*d*2)
                    dot(c,screen(i/d,v/d,s),GOLD if bright else GREY,
                        max(2.3,7-d*.4)+1.8*bright,op*(.28+.67*bright),False)
    tex(c,r'(x,y)\in\mathbb{Q}^2\;?',(RIGHT,531),64,TEAL,ease(t,.458,.579))
    tex(c,r'\varnothing',(RIGHT,723),99,PINK,ease(t,.54,.661))


def cubic(c,t):
    a=1-ease(t,.004,.093)
    if a:
        with layer(c,a):
            new_circle(c,1)
    g=CLOSE
    g.graph(c,ease(t,.039,.152),1-a)
    tex(c,EQ,(530,90),56,BLUE,ease(t,.038,.113))
    # A line through (0,1) meets this cubic in two more points. Keep
    # those intersections *on* the moving line even between easy slopes.
    m=-.5*ease(t,.119,.247)*(1-ease(t,.809,.946))
    disc=sqrt(m**4+8*m+16)
    p=(0,1)
    r,s=((m*m+sign*disc)/2 for sign in (-1,1))
    g.secant(c,p,(s,1+m*s),1,ease(t,.09,.176))
    g.mark(c,p,GOLD,ease(t,.081,.135))
    for x in (r,s):
        g.mark(c,(x,1+m*x),PINK,ease(t,.132,.198))
    z=1-ease(t,.765,.832)
    tex(c,r'y=1-\frac{x}{2}',(RIGHT,195),72,WHITE,ease(t,.21,.268)*z)
    tex(c,r'\left(1-\frac{x}{2}\right)^2=x^3-4x+1',
        (RIGHT,352),57,WHITE,ease(t,.263,.342)*z)
    tex(c,r'x^3-\frac{x^2}{4}-3x=0',(RIGHT,499),61,WHITE,ease(t,.338,.399)*z)
    spot(c,g(p),GOLD,ease(t,.38,.51))
    tex(c,'x',(RIGHT-197,663),70,GOLD,ease(t,.432,.492)*z)
    tex(c,r'\left(x^2-\frac{x}{4}-3\right)',(RIGHT-7,663),64,PINK,ease(t,.479,.549)*z)
    tex(c,'=0',(RIGHT+202,663),61,WHITE,ease(t,.49,.555)*z)
    tex(c,r'x=\frac{1\pm\sqrt{193}}{8}',(RIGHT,839),73,PINK,ease(t,.623,.736)*z)
    z=ease(t,.907,.969)
    tex(c,r'y=1',(RIGHT,352),70,WHITE,z)
    tex(c,'x(x-2)(x+2)=0',(RIGHT,529),68,WHITE,z)
    spot(c,g((0,1)),GOLD,ease(t,.827,.939))
    spot(c,g((s,1+m*s)),PINK,ease(t,.925,.999))


WIDE=View(877,579,264,162,118,1819,166,985)
DETAIL=View(804,565,304,184,115,1815,169,983)


def family(c,g,lo,mid,hi):
    """y²=(x-lo)(x-mid)(x-hi). All three roots always sum to zero,
    including the triple root at the cusp and double root at the node."""
    with clip(c,g.l,g.top,g.r-g.l,g.bottom-g.top):
        line(c,(g.l,g.y),(g.r,g.y),FAINT,2)
        line(c,(g.x,g.top),(g.x,g.bottom),FAINT,2)
        for i in range(-6,7):
            if i:
                x,y=g((i,i))
                line(c,(x,g.y-7),(x,g.y+7),FAINT,2,.82)
                line(c,(g.x-7,y),(g.x+7,y),FAINT,2,.82)
        if mid>lo:
            u,v=(lo+mid)/2,(mid-lo)/2
            arc=[]
            for j in range(265):
                z=j*pi/132
                x=u-v*cos(z)
                arc.append(g((x,v*sin(z)*sqrt(max(0,hi-x)))))
            path(c,arc,BLUE,6)
        right=[]
        for j in range(-115,116):
            z=j/58
            x=hi+z*z
            right.append(g((x,z*sqrt(max(0,(x-lo)*(x-mid))))))
        path(c,right,BLUE,6)


def smooth(c,t):
    old=1-ease(t,.006,.108)
    if old:
        with layer(c,old):
            cubic(c,1)
    if t<=.006:
        return
    v=ease(t,.044,.154)
    u=ease(t,.331,.492)
    w=ease(t,.5,.619)
    h=ease(t,.687,.812)
    k=ease(t,.821,.967)
    g=between(between(between(CLOSE,WIDE,v),DETAIL,u),CLOSE,k)
    # Scale the three roots to zero together to make a cusp. The cusp
    # splits into a single root and a double root. Separate the double
    # root to resolve the node and recover the initial smooth cubic.
    d=w*(1-h)
    z=1-u+h
    if old:
        with layer(c,1-old):
            family(c,g,L*z-2*d,M*z+d,H*z+d)
    else:
        family(c,g,L*z-2*d,M*z+d,H*z+d)
    heading=(mix(959,530,k),90)
    tex(c,r'y^2=x^3+ax+b',heading,65,BLUE,ease(t,.05,.141)*(1-ease(t,.774,.851)))
    tex(c,r'a,b\in\mathbb{Q}',(1527,91),55,WHITE,show(t,.18,.259,.336,.413))
    tex(c,EQ,heading,mix(65,56,k),BLUE,ease(t,.855,.946))
    for x,start,finish in [(0,.418,.538),(1,.568,.735)]:
        a=show(t,start,start+.041,finish-.034,finish)
        if a:
            spot(c,g((x,0)),PINK,ease(t,start,finish))
            ring(c,g((x,0)),42,PINK,3,a)
    # Indicate the tangent directions without drawing an extra graph.
    a=show(t,.442,.481,.497,.531)
    if a:
        line(c,g((-.44,0)),g((.44,0)),PINK,3,a,[6,8])
    a=show(t,.574,.618,.676,.708)
    if a:
        for sign in (-1,1):
            line(c,g((1-.32,-.32*sign*sqrt(3))),g((1+.32,.32*sign*sqrt(3))),
                 PINK,3,a,[6,8])


def draw(c,i,t):
    (number_line,circle,slope,factor,slopes,new_circle,cubic,smooth)[i](c,t)
