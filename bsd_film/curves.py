"""One variable becomes two, then the remaining factor gains a degree.

The rational slope is also the intercept at x=0. That observation lets us
make the parametrization visible, by projecting dots from a line to the circle.
"""
from fractions import Fraction
from math import cos, sin, pi, sqrt

from ink import *
import instruments as tools
import conics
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


def trace(c,p,q,t,col,a=1):
    """A small moving copy links two points on a projection."""
    if a<=0 or t<=0 or t>=1:
        return
    for k in range(5,-1,-1):
        u=t-.034*k
        if u>0:
            dot(c,lerp(p,q,u),col,8-k,a*(1-k/6)*ease(t,.0,.09)*(1-ease(t,.87,1)),False)


def shade(c,pts,col,a):
    if a<=0:
        return
    paint(c,col,a)
    c.move_to(*pts[0])
    for p in pts[1:]:
        c.line_to(*p)
    c.close_path()
    c.fill()


def corner(c,p,dx,dy,a):
    x,y=p
    path(c,[(x+dx,y),(x+dx,y+dy),(x,y+dy)],WHITE,2,.8*a)


def graduations(c,p,q,n,a,col):
    """Cut a length into n equal subsegments, using perpendicular ticks."""
    if not a or not n:
        return
    x,y=q[0]-p[0],q[1]-p[1]
    r=max(1,sqrt(x*x+y*y))
    for j in range(n+1):
        u,v=lerp(p,q,j/n)
        size=min(10,r*.09)
        line(c,(u-y/r*size,v+x/r*size),(u+y/r*size,v-x/r*size),col,3,a)


def _linear_copy(c,t):
    """Slide the measured baseline under the chosen x coordinate.

    The upper edge is parallel to y=(1-x)/2. A traveller moves along
    that edge while the growing cyan stroke follows its position.
    """
    a=show(t,.068,.118,.242,.304)
    if not a:
        return
    slide=ease(t,.068,.123)
    a0=lerp((0,98),(0,0),slide)
    p,q=[(x+a0[0],y+a0[1]) for x,y in (screen(-1.36,1.18),screen(1.36,-.18))]
    hit=lerp(p,q,ease(t,.112,.26))
    with layer(c,a):
        tools.rule(c,p,q,47,80)
        tools.axle(c,hit,17,BLUE)


def number_line(c,t):
    axes(c,a=ease(t,.001,.053),vertical=ease(t,.047,.117))
    tex(c,'x',(1006,Y+33),45,GOLD,show(t,.016,.075,.347,.459))
    tex(c,'y',(X+41,121),45,PINK,show(t,.093,.136,.347,.459))
    line(c,(70,Y),(993,Y),GOLD,3,show(t,.001,.04,.081,.207))
    v=ease(t,.047,.117)
    line(c,(X,Y-432*v),(X,Y+432*v),PINK,3,show(t,.047,.093,.117,.216))
    a=ease(t,.112,.26)
    path(c,[screen(-1.36,1.18),screen(1.36,-.18)],BLUE,6,1,a)
    tex(c,'x+2y=1',(RIGHT,218),83,BLUE,ease(t,.111,.212))
    tex(c,r'y=\frac{1-x}{2}',(RIGHT,419),82,WHITE,ease(t,.473,.616))
    _linear_copy(c,t)
    # Follow one point down to both axes, then reverse the procedure.
    x,y=-.5,.75
    foot=screen(x,0)
    pt=screen(x,y)
    side=screen(0,y)
    focus=show(t,.251,.319,.445,.521)
    dot(c,pt,TEAL,14,focus)
    spot(c,pt,TEAL,ease(t,.269,.38))
    for axis,col,lo in [(foot,GOLD,.287),(side,PINK,.336)]:
        f=ease(t,lo,lo+.068)
        line(c,pt,lerp(pt,axis,f),col,3,focus,[8,9])
        trace(c,pt,axis,f,col,focus)
        dot(c,axis,col,9,focus*f)
    tex(c,r'-\frac{1}{2}',screen(-.5,-.172),56,GOLD,show(t,.313,.378,.476,.545))
    tex(c,r'\frac{3}{4}',screen(.115,.75),56,PINK,show(t,.371,.422,.454,.5))
    for j,(q,sz,col) in enumerate([(foot,2,GOLD),(side,3,PINK)]):
        z=show(t,.325+.041*j,.414+.028*j,.46,.521)
        # Show the full unit, including the unselected cells.
        target=screen(-1,0) if j==0 else screen(0,1)
        n=(2,4)[j]
        for k in range(n):
            lo,hi=[lerp(screen(0,0),target,u/n) for u in [k+.024,k+.976]]
            f=ease(t,.34+.033*j+.013*k,.379+.033*j+.013*k)
            line(c,lo,lerp(lo,hi,f),col,8,z*f*(.91 if k<=(0,2)[j] else .25))
        graduations(c,screen(0,0),target,n,z,col)
    choices=[Fraction(-1,2),Fraction(1),Fraction(1,3),Fraction(-1),Fraction(1,2)]
    starts=(.481,.694,.755,.819,.897,1.1)
    for j,x in enumerate(choices):
        begin,end=starts[j:j+2]
        if not begin<=t<end:
            continue
        u=ease(t,begin,begin+.031)
        v=ease(t,.58,.706)
        y=(1-x)/2
        alpha=ease(u,.31,.91)*(1-ease(t,end-.014,end))
        p=mix(float(choices[max(0,j-1)]),float(x),u)
        q=.5*(1-p)
        if j==0:
            foot,pt,side=screen(p,0),screen(p,q),screen(0,q)
            to_pt=ease(t,.523,.61)
            to_y=ease(t,.605,.681)
            line(c,foot,lerp(foot,pt,to_pt),GOLD,3,u,[8,8])
            shade(c,[screen(0,0),foot,lerp(foot,pt,to_pt),lerp(screen(0,0),side,to_pt)],
                  TEAL,.067*to_y)
            line(c,pt,lerp(pt,side,to_y),PINK,3,to_y,[8,8])
            trace(c,foot,pt,to_pt,GOLD)
            trace(c,pt,side,to_y,PINK)
            dot(c,foot,GOLD,9,u)
            dot(c,side,PINK,9,to_y)
            dot(c,pt,TEAL,14,to_pt)
        else:
            # A single rectangular shuttle changes shape with x.
            shade(c,[screen(0,0),screen(p,0),screen(p,q),screen(0,q)],
                  TEAL,.073*(1-ease(t,.878,.95)))
            projection(c,p,q)
            dot(c,screen(p,q),TEAL,14)
        tex(c,'x='+fraction(x),(RIGHT-196,709),70,GOLD,alpha)
        tex(c,'y='+fraction(y),(RIGHT+196,709),70,PINK,alpha*v)
        arrow(c,(RIGHT-43,709),(RIGHT+45,709),GREY,3,alpha*v)
    if t>.808:
        # Copy a finite mesh of abscissae to their images on the line.
        for x,d in RATIONAL_X:
            u=ease(t,.815+d*.011,.919+d*.011)
            if u:
                pt=screen(x,(1-x)/2)
                base=screen(x,0)
                line(c,base,pt,TEAL,1.7,.25*sin(pi*u))
                dot(c,base,GOLD,4.2,.74*sin(pi*u),False)
                dot(c,lerp(base,pt,u),TEAL,6,u*.91,False)


RATIONAL_X=tuple((x/d,d) for d in range(1,8) for x in range(-d,d+1)
                 if Fraction(x,d).denominator==d and x/d!=.5)


def circle(c,t):
    old=1-ease(t,.0,.107)
    if old:
        with layer(c,old):
            number_line(c,1)
    axes(c,a=1-old)
    disk(c,progress=ease(t,.041,.288))
    tex(c,CIRCLE,(RIGHT,218),78,BLUE,ease(t,.123,.242))
    origin=screen(0,0)
    # The same radius used to draw the circle lands at the two solutions.
    radius=ease(t,.041,.288)
    a=show(t,.015,.065,.267,.331)
    if a:
        with layer(c,a):
            tools.compass(c,origin,S,2*pi*radius)
    if 0<radius<1:
        p=screen(cos(2*pi*radius),-sin(2*pi*radius))
        line(c,origin,p,BLUE,2.6,show(t,.041,.062,.242,.288),[6,10])
        dot(c,p,BLUE,10,show(t,.041,.062,.248,.288))
    x=.5
    y=sqrt(3)/2
    u=ease(t,.399,.544)
    foot=screen(x,0)
    tex(c,r'x=\dfrac{1}{2}',(RIGHT,405),60,GOLD,ease(t,.363,.46))
    line(c,screen(x,-1.18*u),screen(x,1.18*u),GOLD,3,u,[10,10])
    dot(c,foot,GOLD,9,ease(t,.332,.417))
    line(c,origin,foot,GOLD,5,show(t,.331,.405,.732,.866))
    graduations(c,origin,screen(1,0),2,show(t,.334,.418,.485,.574),GOLD)
    for j,q in enumerate((y,-y)):
        p=screen(x,q)
        v=ease(t,.495+j*.034,.597+j*.034)
        h=show(t,.478+j*.05,.573+j*.05,.758,.896)
        shade(c,[origin,foot,p],BLUE,.105*h)
        line(c,origin,lerp(origin,p,v),BLUE,4,h)
        line(c,foot,p,PINK,4,h)
        corner(c,foot,-17,17 if q<0 else -17,h)
        line(c,p,lerp(p,screen(0,q),v),PINK,3,v,[9,9])
        trace(c,p,screen(0,q),v,PINK)
        dot(c,screen(0,q),PINK,8,v)
        dot(c,p,PINK,13,ease(t,.49,.538))
        spot(c,p,PINK,ease(t,.756+j*.069,.916+j*.069))
    tex(c,'1',screen(.132,.48),45,BLUE,show(t,.556,.605,.724,.783))
    tex(c,r'y^2=1-\dfrac{1}{4}=\dfrac{3}{4}',(RIGHT,593),60,WHITE,ease(t,.464,.571))
    tools.formula(c,r'y=\pm\dfrac{\sqrt{3}}{2}\notin\mathbb{Q}',(RIGHT,790),60,
                  (74,),(PINK,PINK),(ease(t,.572,.71),ease(t,.785,.916)))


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
    shade(c,[screen(-1,0),screen(0,0),screen(0,m)],TEAL,.123*a)
    corner(c,screen(0,0),-22,-22,a)
    line(c,screen(-1,0),screen(0,0),GOLD,4,a)
    line(c,screen(0,0),screen(0,m),TEAL,4,a)
    tex(c,'1',screen(-.5,-.13),46,GOLD,a)
    tex(c,'m',screen(.107,m*.5),49,TEAL,a*(1-ease(half,0,.45)))
    tex(c,r'\frac{1}{2}',screen(.115,m*.5),53,TEAL,a*ease(half,.53,1))
    dot(c,screen(0,m),TEAL,10,a)
    if a:
        paint(c,GOLD,.88*a)
        c.set_line_width(3)
        c.arc(X-S,Y,78,-atan2(m,1),0)
        c.stroke()


def _protractor(c,m,a,u):
    base=screen(*FIRST)
    r=202
    angle=atan2(m,1)
    def tip(d,theta):
        return base[0]+d*cos(theta),base[1]-d*sin(theta)
    with layer(c,a):
        # This way the engraved scale uses angles and the moving index
        # follows arctan(m), never a linear interpolation of the scale.
        for d,col,w in [(0,'#8A5428',29),(0,'#DAB76D',24),
                        (10,'#FCEACE',2),(-10,'#754619',2)]:
            c.arc_negative(*base,r+d,0,-pi*u/3)
            paint(c,col,1)
            c.set_line_width(w)
            c.stroke()
        for j in range(1,int(60*u)+1):
            theta=pi*j/180
            h=19 if j%10==0 else 13 if j%5==0 else 7
            line(c,tip(r+10,theta),tip(r+10-h,theta),BLACK,2 if j%5==0 else 1.2)
        if u>.62:
            back=screen(*FIRST)
            line(c,back,tip(r+17,angle),BLACK,11)
            line(c,back,tip(r+17,angle),TEAL,7)


def slope(c,t):
    old=1-ease(t,.014,.123)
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
    m=mix(m0,.5,z)+.245*sin(pi*z)
    # Keep a faint record of the first, irrational point. The projection
    # visibly changes from a vertical slice to a pivot at (-1,0).
    a0=show(t,.38,.47,.635,.709)
    line(c,screen(q[0],0),screen(*q),GOLD,5,a0)
    trace(c,screen(q[0],0),screen(*q),ease(t,.414,.503),GOLD)
    if 0<z<1:
        m_arc = [mix(m0,.5,u)+.245*sin(pi*u) for u in np.linspace(0,z,34)]
        path(c,[screen(*param(k)) for k in m_arc],PINK,8,.8*sin(pi*z))
        ring(c,screen(*q),15,PINK,3,sin(pi*z))
    # The sloping line pivots on an actual graduated sector. The needle
    # reads the angle, and its intersection with x=0 reads the slope.
    dial=show(t,.482,.602,.9,.991)
    if dial:
        _protractor(c,m,dial,ease(t,.516,.617))
    trace(c,screen(*FIRST),screen(*q),ease(t,.503,.674),WHITE)
    through(c,m,ease(t,.5,.703),ease(t,.511,.601),ease(t,.626,.706))
    triangle(c,m,ease(t,.65,.747),z)
    trace(c,screen(*FIRST),screen(0,0),ease(t,.671,.746),GOLD)
    trace(c,screen(0,0),screen(0,m),ease(t,.748,.851),TEAL)
    fixed(c,a)
    if dial:
        with layer(c,dial):
            tools.axle(c,screen(*FIRST),21,GOLD)
    spot(c,screen(*FIRST),GOLD,ease(t,.18,.314))
    tex(c,'(-1)^2+0^2=1',(RIGHT,427),62,GOLD,show(t,.166,.274,.495,.584))
    tex(c,r'x=\frac{1}{2}',(RIGHT,614),77,GOLD,show(t,.36,.42,.501,.56))
    tex(c,'y=m(x+1)',(RIGHT,427),66,WHITE,ease(t,.569,.727))
    tex(c,r'm=\frac{1}{2}',(RIGHT,658),84,TEAL,ease(t,.828,.937))


def _squares(c,triangle,t):
    """Build 9, 16 and 25 equal area tiles on the three sides.

    The hypotenuse is a radius. The length of a tile edge, including
    those on the rotated square, is therefore one fifth of a unit.
    """
    for j,(p,q,n,col) in enumerate(zip(triangle,triangle[1:]+triangle[:1],
                                      (3,4,5),(GOLD,PINK,BLUE))):
        vx,vy=(q[0]-p[0])/n,(q[1]-p[1])/n
        def at(x,y):
            return p[0]+x*vx-y*vy,p[1]+x*vy+y*vx
        for row in range(n):
            for i in range(n):
                b=.805+j*.038+.004*row+.0025*i
                f=ease(t,b,b+.041)
                if not f:
                    continue
                # Hinges open along the measured edge.
                vertices=[at(x,y) for x,y in ((i,row),(i+1,row),(i+1,row+f),
                                              (i,row+f))]
                shade(c,vertices,col,(.13+.08*((row+i)%2)+.14*sin(pi*f))*f)
                # The same nine gold tiles reappear in the middle. The
                # surrounding ring has exactly as many tiles as the pink side.
                if j==2:
                    inside=1<=row<=3 and 1<=i<=3
                    onset=.923 if inside else .951
                    light=ease(t,onset+.002*(row+i),onset+.024+.002*(row+i))
                    shade(c,vertices,GOLD if inside else PINK,.37*light)
                path(c,vertices+[vertices[0]],col,1.8,.66*f)
        f=ease(t,.887+j*.033,.94+j*.026)
        if f:
            border=[at(x,y) for x,y in ((0,0),(n,0),(n,n),(0,n),(0,0))]
            path(c,border,col,3.2,.93*f)
            dot(c,border[2],col,4.5,.93*f,False)


def factor(c,t):
    reveal=ease(t,.798,.92)
    axes(c,a=1-.46*reveal)
    disk(c,1-.55*reveal)
    through(c,.5,a=1-.76*reveal)
    triangle(c,.5,1-ease(t,.071,.18),1)
    fixed(c)
    tex(c,CIRCLE,(RIGHT,mix(218,135,ease(t,.01,.19))),mix(78,64,ease(t,.01,.19)),BLUE)
    tex(c,'y=m(x+1)',(RIGHT,427),66,WHITE,1-ease(t,.019,.1))
    tex(c,r'm=\frac{1}{2}',(RIGHT,658),84,TEAL,1-ease(t,.004,.094))
    tex(c,r'y=\dfrac{1}{2}(x+1)',(RIGHT,284),56,TEAL,ease(t,.07,.187))
    tex(c,r'x^2+\dfrac{1}{4}(x+1)^2=1',(RIGHT,444),56,WHITE,ease(t,.186,.274))
    tex(c,r'5x^2+2x-3=0',(RIGHT,584),60,WHITE,ease(t,.267,.348))
    # Align the two known roots with the two factors. A 3:4:5 triangle
    # grows on the unit radius as the second factor is solved.
    trace(c,(RIGHT,354),(RIGHT-30,375),ease(t,.163,.242),TEAL)
    a=ease(t,.412,.528)
    spot(c,screen(*FIRST),GOLD,ease(t,.445,.616))
    tex(c,'x=-1',(RIGHT-192,717),59,GOLD,a*(1-ease(t,.548,.607)))
    tools.formula(c,'(x+1)(5x-3)=0',(RIGHT,717),60,(-72,150),
                  (GOLD,PINK,WHITE),(ease(t,.607,.675),ease(t,.638,.736),ease(t,.659,.745)))
    x,y=param(.5)
    u,v=ease(t,.776,.869),ease(t,.872,.961)
    k=show(t,.674,.724,.817,.868)
    line(c,(RIGHT-48,763),(RIGHT-48+183*ease(t,.685,.749),763),PINK,4,k)
    start,foot,pt=screen(0,0),screen(x,0),screen(x,y)
    if t>.805:
        _squares(c,[start,foot,pt],t)
    shade(c,[start,foot,pt],PINK,.096*u)
    line(c,start,pt,BLUE,4,u)
    line(c,start,lerp(start,foot,u),GOLD,5,u)
    line(c,foot,lerp(foot,pt,v),PINK,5,v)
    for aa,bb,n,col,phase in [(start,foot,3,GOLD,u),(foot,pt,4,PINK,v),(start,pt,5,BLUE,v)]:
        graduations(c,aa,bb,n,phase,col)
    trace(c,pt,foot,u,GOLD)
    trace(c,foot,pt,v,PINK)
    corner(c,foot,-20,-20,v)
    fade=1-ease(t,.924,.996)
    line(c,pt,lerp(pt,screen(0,y),v),PINK,3,v*fade,[9,9])
    dot(c,screen(0,y),PINK,8,v*fade)
    dot(c,foot,GOLD,8,u)
    dot(c,screen(x,y),PINK,14)
    tex(c,r'x=\dfrac{3}{5}',(RIGHT-145,887),60,GOLD,u)
    tex(c,r'y=\dfrac{4}{5}',(RIGHT+145,887),60,PINK,v)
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
    tex(c,'y=m(x+1)',(RIGHT,284),65,TEAL,ease(t,.101,.159))
    tex(c,r'(x+1)((1+m^2)x+m^2-1)=0',
        (RIGHT,432),49,WHITE,show(t,.129,.231,.418,.495))
    tex(c,r'x=\dfrac{1-m^2}{1+m^2}',(RIGHT-184,656),56,PINK,ease(t,.261,.351))
    tex(c,r'y=\dfrac{2m}{1+m^2}',(RIGHT+184,656),56,PINK,ease(t,.335,.436))
    tex(c,r'm=\frac{y}{x+1}',(RIGHT,432),69,TEAL,ease(t,.55,.63))
    q=param(m)
    # Discrete stops on the m-axis carry matching points. The pilot dot
    # runs in reverse in the second half to read m back off a given point.
    for start,end,stop in stops[:5]:
        fade=show(t,end-.018,end+.015,.745,.922)
        if fade:
            pt=screen(*param(stop))
            line(c,screen(*FIRST),pt,TEAL,2,.29*fade)
            dot(c,pt,PINK,7,fade,False)
            dot(c,screen(0,stop),TEAL,6,fade,False)
    through(c,m,1,a)
    fixed(c,a,1-ease(t,.263,.347))
    dot(c,screen(0,m),TEAL,12,a)
    for start,end,stop in stops:
        if start<=t<end:
            source=screen(0,m)
            target=screen(*q)
            if start>.5:
                source,target=target,source
            trace(c,source,target,ease(t,start,end),TEAL)
    tag = show(t,.49,.55,.68,.759)
    shade(c,[screen(*FIRST),screen(q[0],0),screen(*q)],TEAL,.11*tag)
    line(c,screen(-1,0),screen(q[0],0),GOLD,3,tag)
    line(c,screen(q[0],0),screen(*q),PINK,3,tag)
    dot(c,screen(*q),PINK,14,a)
    rev=show(t,.71,.774,.839,.906)
    trace(c,screen(*q),screen(0,m),ease(t,.71,.806),PINK,rev)
    # A set of equally spaced slope intervals maps to a fan on the circle.
    # The changing spacing of the rim points is the effect of projection.
    fan=ease(t,.725,.829)
    if fan:
        for j in range(-8,8):
            f=ease(t,.74+(j+8)*.009,.815+(j+8)*.009)
            if not f:
                continue
            arc=[screen(*param((j+n/6)/8)) for n in range(7)]
            col=BLUE if j%2 else TEAL
            shade(c,[screen(*FIRST)]+arc,col,fan*f*(.104 if j%2 else .039))
            stem=screen(0,(j+.5)/8)
            end=screen(*param((j+.5)/8))
            dot(c,lerp(stem,end,f),col,7,fan*sin(pi*f),False)
            path(c,arc,col,6,fan*f)
    # Highlight the universal correspondence with a fan of rational secants.
    for j,n in enumerate(range(-9,10)):
        u=ease(t,.743+j*.009,.811+j*.009)
        if u:
            x,y=param(n/8)
            start=screen(0,n/8)
            end=screen(x,y)
            line(c,screen(-1,0),end,GREY,1.7,u*.42)
            dot(c,start,TEAL,6,u,False)
            dot(c,lerp(start,end,u),PINK,7,u,False)
    fixed(c,ease(t,.76,.85),0)
    tex(c,r'm\in\mathbb{Q}',(RIGHT-170,863),56,TEAL,ease(t,.771,.845))
    tex(c,r'\longleftrightarrow',(RIGHT-13,863),58,WHITE,ease(t,.822,.911))
    tex(c,r'(x,y)',(RIGHT+155,863),56,PINK,ease(t,.837,.929))


def _examine(c,s,d,alpha):
    """An optical inset. Its field and magnification stay fixed so the
    difference between the sample at 7/4 and the circle remains visible."""
    if alpha<=0:
        return
    origin=(X,Y)
    r=133
    mag=s*12
    cx=1.75
    def at(x,y):
        return X+(x-cx)*mag,Y-y*mag
    with layer(c,alpha):
        # Both tangent rays start at the rim of the same small inspected disk.
        source=screen(cx,0,s)
        for sign in (-1,1):
            line(c,(X+45,Y+sign*124),(source[0],Y+sign*r/12),GREY,2,.71,[5,7])
        ring(c,source,r/12,GOLD,2.8)
        c.save()
        c.arc(X,Y,r,0,2*pi)
        c.clip()
        paint(c,BLACK,.976)
        c.paint()
        line(c,(X-r,Y),(X+r,Y),FAINT,2)
        c.arc(*at(0,0),sqrt(3)*mag,-.074,.074)
        paint(c,BLUE,6/7)
        c.set_line_width(5)
        c.stroke()
        k=round(d*cx)
        # Mark the actual separation of the abscissae. Even the
        # closest sample (19/11) is visibly to the left of the rim.
        for x,col in ((k/d,GOLD),(sqrt(3),BLUE)):
            p=at(x,0)
            line(c,p,(p[0],p[1]+42),col,2,.6,[4,6])
            line(c,(p[0],p[1]+42),(p[0],p[1]+56),col,3)
            dot(c,p,col,7 if col==GOLD else 4)
        line(c,at(k/d,-49/mag),at(sqrt(3),-49/mag),WHITE,2,.9)
        for j in (k-1,k+1):
            dot(c,at(j/d,0),GREY,6)
        c.restore()
        tools.bezel(c,origin,r)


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
    col_radius=sqrt(1+2*u)
    end=screen(-col_radius,0,s)
    guide=show(t,.177,.234,.454,.557)
    line(c,p,screen(0,0,s),GOLD,4,guide)
    line(c,p,end,PINK,5,guide)
    if u:
        ring(c,end,13,PINK,3,guide)
        ring(c,(X,Y),s,GREY,2,guide*.34)
    dot(c,p,GOLD,14,z)
    spot(c,p,GOLD,ease(t,.135,.259))
    tex(c,CIRCLE,(RIGHT,mix(135,279,k)),mix(64,75,k),BLUE,(1-a)*(1-ease(t,.28,.319)))
    tex(c,'x^2+y^2=3',(RIGHT,279),75,BLUE,ease(t,.319,.377))
    tex(c,'(-1,0)',(RIGHT,493),65,GOLD,show(t,.095,.181,.378,.476))
    # Finite inspections are a visualization only, not a proof. The
    # common-denominator grid makes both rational coordinates visible.
    # A fixed denominator d gives the square lattice (a/d,b/d).
    # Leave a static fraction in place while only the grid changes.
    tex(c,r'\left(\frac{a}{d},\frac{b}{d}\right)',(RIGHT,487),71,TEAL,
        show(t,.482,.545,.881,.944))
    # Select grids with a visible near miss along the positive x-axis.
    dens=[1,2,3,4,7,8,9,11,12]
    for j,d in enumerate(dens):
        start=.471+j*.05
        op=show(t,start,start+.025,start+.05,start+.075)
        if op:
            for i in range(-2*d,2*d+1):
                for v in range(-2*d,2*d+1):
                    dist=abs(sqrt(i*i+v*v)/d-sqrt(3))
                    bright=max(0,1-dist*d*2)
                    dot(c,screen(i/d,v/d,s),GOLD if bright else GREY,
                        max(2.3,7-d*.4)+1.8*bright,op*(.28+.67*bright),False)
    if t>.603:
        d=dens[min(8,max(0,int((t-.481)/.05)))]
        _examine(c,s,d,show(t,.604,.657,.911,.957))
    tex(c,r'(x,y)\in\mathbb{Q}^2\;?',(RIGHT,487),64,TEAL,ease(t,.944,.994))
    tex(c,r'\varnothing',(RIGHT,723),99,PINK,ease(t,.573,.696))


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
    # Project the intersections onto a separate abscissa strip. One
    # known (gold) root leaves two independent unknown slots. A second
    # chosen point turns the middle quadratic into two linear factors.
    board=show(t,.253,.365,.971,1)
    if board:
        at=lambda x:(g((x,0))[0],957)
        line(c,at(-2.4),at(2.4),FAINT,2.5,board)
        for k in range(-10,11):
            x,y=at(k/4)
            h=12 if k%4==0 else 4
            line(c,(x,y-h),(x,y+h),GREY,2,board*(.8 if h==12 else .39))
        for k,x in enumerate((0,r,s)):
            first=.315+k*.062
            u=ease(t,first,first+.094)
            col=GOLD if k==0 else PINK
            pt=at(x)
            path(c,[g((x,0)),pt],col,2,board*u*.46,u)
            trace(c,g((x,0)),pt,u,col,board)
            if u:
                ring(c,pt,19,col,3,board*u)
                dot(c,pt,col,9,board*u)
                if k==2:
                    ring(c,pt,19,GOLD,3,board*ease(t,.901,.94))
                    dot(c,pt,GOLD,9,board*ease(t,.901,.94))
                flash=show(t,.465,.499,.558,.596) if not k else show(t,.521,.584,.685,.786)
                if flash:
                    ring(c,pt,30,col,3,flash)
                    ring(c,g((x,1+m*x)),25,col,3,flash)
    g.secant(c,p,(s,1+m*s),1,ease(t,.09,.176))
    g.mark(c,p,GOLD,ease(t,.081,.135))
    for j,x in enumerate((r,s)):
        start=g((x,1+m*x))
        foot=g((x,0))
        guide=show(t,.347+j*.046,.438+j*.046,.804,.884)
        line(c,start,lerp(start,foot,guide),PINK,3,guide,[9,9])
        dot(c,foot,PINK,8,guide)
        g.mark(c,(x,1+m*x),PINK,ease(t,.132,.198))
        spot(c,start,PINK,ease(t,.599+j*.079,.716+j*.079))
    line(c,g(p),g((0,0)),GOLD,4,show(t,.363,.438,.535,.629),[9,9])
    dot(c,g((0,0)),GOLD,8,show(t,.363,.438,.535,.629))
    # One em size and a common vertical rhythm through substitution,
    # expansion and factoring. Give the radical and the powers full size.
    z=1-ease(t,.765,.832)
    tex(c,r'y=1-\dfrac{x}{2}',(RIGHT,167),56,WHITE,ease(t,.21,.268)*z)
    tex(c,r'\left(1-\dfrac{x}{2}\right)^2=x^3-4x+1',
        (RIGHT,350),56,WHITE,ease(t,.263,.342)*z)
    tex(c,r'x^3-\dfrac{x^2}{4}-3x=0',(RIGHT,533),56,WHITE,ease(t,.338,.399)*z)
    spot(c,g(p),GOLD,ease(t,.38,.51))
    spot(c,(RIGHT-223,716),GOLD,ease(t,.465,.571))
    tools.formula(c,r'x\left(x^2-\dfrac{x}{4}-3\right)=0',(RIGHT,716),56,
                  (-198,141),(GOLD,PINK,WHITE),
                  (ease(t,.432,.492)*z,ease(t,.479,.549)*z,ease(t,.49,.555)*z))
    line(c,(RIGHT-167,785),(RIGHT-167+274*ease(t,.516,.58),785),
         PINK,3,show(t,.516,.582,.71,.762))
    tex(c,r'x=\dfrac{1\pm\sqrt{193}}{8}',(RIGHT,899),56,PINK,ease(t,.623,.736)*z)
    z=ease(t,.907,.969)
    tex(c,r'y=1',(RIGHT,352),70,WHITE,z)
    tex(c,'x(x-2)(x+2)=0',(RIGHT,529),68,WHITE,z)
    spot(c,g((0,1)),GOLD,ease(t,.827,.939))
    select=ease(t,.901,.94)
    if select:
        g.mark(c,(s,1+m*s),GOLD,select)
    spot(c,g((s,1+m*s)),GOLD,ease(t,.925,.999))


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
    v=ease(t,.088,.19)
    u=ease(t,.337,.464)
    w=ease(t,.53,.622)
    h=ease(t,.702,.821)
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
    # The three x-intercepts visibly coalesce, separate and coalesce
    # again. At the cusp all three meet, at the node only two do.
    phase=show(t,.213,.295,.773,.857)
    for x,col in [(L*z-2*d,TEAL),(M*z+d,GOLD),(H*z+d,PINK)]:
        dot(c,g((x,0)),col,9,phase)
    heading=(mix(959,530,k),90)
    tex(c,r'y^2=x^3+ax+b',heading,65,BLUE,ease(t,.108,.174)*(1-ease(t,.774,.851)))
    tex(c,r'a,b\in\mathbb{Q}',(1346,91),55,WHITE,show(t,.18,.259,.336,.413))
    tex(c,EQ,heading,mix(65,56,k),BLUE,ease(t,.855,.946))
    for x,start,finish in [(0,.456,.543),(1,.617,.714)]:
        a=show(t,start,start+.041,finish-.034,finish)
        if a:
            spot(c,g((x,0)),PINK,ease(t,start,finish))
            ring(c,g((x,0)),42,PINK,3,a)
    # A shrinking pair of samples makes the local failure visible.
    for h0,h1,node in [(.462,.531,False),(.619,.703,True)]:
        if h0<t<h1:
            f=ease(t,h0,h1)
            if node:
                for sign in [-1,1]:
                    x=1+sign*.65*(1-f)
                    for branch in [-1,1]:
                        dot(c,g((x,branch*(x-1)*sqrt(x+2))),GOLD,9,sin(pi*f))
            else:
                for sign in [-1,1]:
                    x=(1-f)*.82
                    dot(c,g((x,sign*x**1.5)),GOLD,9,sin(pi*f))
    # Distinguish the one limiting tangent from the two crossing directions.
    a=show(t,.46,.478,.518,.535)
    if a:
        line(c,g((-.44,0)),g((.44,0)),PINK,3,a,[6,8])
    a=show(t,.617,.646,.683,.708)
    if a:
        for sign in (-1,1):
            line(c,g((1-.32,-.32*sign*sqrt(3))),g((1+.32,.32*sign*sqrt(3))),
                 PINK,3,a,[6,8])


def draw(c,i,t):
    if i==10 and t<.344:
        from salon import visit
        visit(c,t,smooth)
        return
    (number_line,circle,slope,factor,slopes,conics.family,
     conics.general_solution,conics.sweep,new_circle,cubic,smooth)[i](c,t)
