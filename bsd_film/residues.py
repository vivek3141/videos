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


def grid(c, p=5, d=142, a=1, numbers=1, squares=0):
    if a <= 0:
        return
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


def dial(c, n, opening, morph=0, second=False):
    """Unroll the same five labels onto the two coordinate axes."""
    live = opening*(1-ease(morph,0,.26))
    ring(c,(CX,CY),285,FAINT,5,live)
    if live and n > 0:
        path(c,[clock(5*j/100) for j in range(101)], TEAL,6,live*.74,n/5)
        if n>5:
            path(c,[clock(2*j/40,309) for j in range(41)],GOLD,6,live,(n-5)/2)
    angle = (1-morph)*2*pi/5
    length = 360*angle+morph*142
    def shift(k):
        h=(k-2)*angle/2
        off=(k-2)*length*(sin(h)/h if h else 1)
        return off*cos(2*angle+h), off*sin(2*angle+h)
    min_y, max_y = (f(shift(j)[1] for j in range(5)) for f in (min,max))
    x,y = lerp(clock(2,360),(CX,CY+344),morph)
    x += 140*sin(morph*pi)
    y = min(max(y-400*sin(morph*pi),100-min_y),946-max_y)
    if 0 < morph < 1:
        guide=[]
        for j in range(81):
            dx,dy=shift(j/20)
            guide.append((x+dx,y+dy))
        a=window(morph,0,.15,.72,.91)
        path(c,guide,FAINT,3,a)
        for q in guide[::20]:
            dot(c,q,BLACK,29,a,False)
    for k in range(5):
        alpha = ease(opening,k*.15,k*.15+.39)
        dot(c,clock(k),WHITE,10,live,False)
        # Open an arc into a straight row without the labels crossing.
        dx,dy=shift(k)
        tex(c,k,(x+dx,y+dy),mix(61,50,morph),GOLD if morph else WHITE,
            alpha*(1-ease(morph,.96,1)))
    if live:
        dot(c,clock(n,285+24*ease(n,5,5.14)),GOLD,16,live)
        if second:
            dot(c,clock(3),TEAL,13,live*ease(n,2.98,3.06))
    grid(c,a=ease(morph,.69,.96),numbers=ease(morph,.96,1))


def equation(c, a=1):
    tex(c,EQUATIONS[2],(RX,161),65,BLUE,a)


def wrap(c,t):
    # Walk to the fifth tick and revisit zero. The gold arc records the excess.
    n = 0
    for k in range(7):
        n += ease(t,.19+k*.067,.19+k*.067+.049)
    morph = ease(t,.745,.99)
    dial(c,n,ease(t,.01,.255),morph)
    equation(c,ease(t,0,.047))
    k = floor(n+.5)
    tex(c,k,(CX,CY),103,GOLD,window(t,.16,.22,.73,.82))
    tex(c,r'7=5+2',(RX,438),85,WHITE,window(t,.42,.49,.755,.84))
    tex(c,r'7\equiv 2\; (\mathrm{mod}\;5)',(RX,637),71,TEAL,
        window(t,.61,.68,.755,.84))
    tex(c,r'5\times5',(RX,512),102,WHITE,ease(t,.86,.98))


def guide_pair(c, a):
    pt=xy(4,2)
    line(c,xy(4,0),pt,GOLD,5,a)
    line(c,xy(0,2),pt,PINK,5,a)
    dot(c,pt,TEAL,16,a)
    ring(c,pt,31,TEAL,3,a)


def copies(c,zoom,top,all_tiles=0,fold=0):
    """Reveal a periodic extension and physically superimpose nine copies."""
    d = mix(142,55,zoom)
    alpha = 1-ease(fold,.62,.99)
    for ix in (-1,0,1):
        for iy in (-1,0,1):
            if ix == 0 and iy == 0:
                continue
            a = (top if (ix,iy)==(0,1) else all_tiles)*alpha
            if a:
                u,v = ix*5*d*(1-fold),-iy*5*d*(1-fold)
                c.save()
                c.translate(u,v)
                grid(c,5,d,.61*a,0)
                c.restore()
    grid(c,5,d,1,1-ease(zoom,.05,.47))
    center = xy(4,2,5,d)
    x,y=center
    if top:
        arrow(c,(x+33,y-5*d+10),(x+33,y-7),GOLD,3.5,top*(1-all_tiles))
    for ix in (-1,0,1):
        for iy in (-1,0,1):
            if ix == 0 and iy == 0:
                continue
            a = (top if (ix,iy)==(0,1) else all_tiles)*(1-ease(fold,.85,.99))
            u,v = ix*5*d*(1-fold),-iy*5*d*(1-fold)
            dot(c,(x+u,y+v),TEAL,12,a)
    dot(c,center,TEAL,mix(16,12,zoom))
    ring(c,center,mix(31,22,zoom),TEAL,2.8)
    for y0,txt,a in [(2,'(4,2)',1),(7,'(4,7)',top),(-3,'(4,-3)',all_tiles)]:
        tex(c,txt,(x-109,y-(y0-2)*d-26),42,WHITE,
            a*ease(zoom,.78,1)*(1-ease(fold,0,.24)))


def compare(c,t):
    equation(c)
    tex(c,r'5\times5',(RX,512),102,WHITE,1-ease(t,.01,.10))
    zoom=ease(t,.66,.79)
    if zoom == 0:
        grid(c)
        guide_pair(c,ease(t,.06,.155))
    else:
        copies(c,zoom,ease(t,.785,.865))
        guide_pair(c,1-ease(zoom,0,.19))
    tex(c,'(4,2)',(RX,321),74,TEAL,window(t,.08,.16,.65,.73))
    a=window(t,.19,.25,.63,.74)
    b=window(t,.25,.34,.63,.74)
    tex(c,r'2^2',(RX-205,488),64,PINK,a)
    tex(c,r'4^3-4\cdot4+1',(RX+157,488),55,GOLD,b)
    tex(c,r'4',(RX-205,634),80,PINK,a)
    tex(c,r'49',(RX+157,634),80,GOLD,b)
    tex(c,r'\ne',(RX-31,632),68,WHITE,window(t,.345,.39,.45,.51))
    tex(c,r'\equiv',(RX-31,632),68,TEAL,window(t,.45,.51,.63,.74))
    tex(c,r'49=9\cdot5+4',(RX,817),62,TEAL,window(t,.46,.54,.63,.74))
    tex(c,r'7^2=49',(RX,420),76,WHITE,ease(t,.70,.79))
    tex(c,r'(4,7)\ \rightarrow\ (4,2)',(RX,602),70,TEAL,ease(t,.79,.88))
    tex(c,r'\mathrm{mod}\;5',(RX,735),49,GREY,ease(t,.85,.92))


def fractions(c,t):
    equation(c)
    old=1-ease(t,.385,.49)
    if t < .49:
        with layer(c,old):
            copies(c,1,1,ease(t,.02,.17),ease(t,.24,.45))
        tex(c,r'7^2=49',(RX,420),76,WHITE,1-ease(t,.025,.125))
        tex(c,r'(4,-3)\ \rightarrow\ (4,2)',(RX,420),70,TEAL,ease(t,.055,.16)*old)
        tex(c,r'(4,7)\ \rightarrow\ (4,2)',(RX,602),70,TEAL,old)
        tex(c,r'\mathrm{mod}\;5',(RX,735),49,GREY,old)
    a=1-ease(t,.874,.914)
    n = 3*ease(t,.608,.711)+3*ease(t,.734,.841)
    dial(c,n,ease(t,.434,.576),ease(t,.885,.999),True)
    tex(c,r'\frac{1}{2}\;\equiv\;?',(RX,352),95,WHITE,ease(t,.44,.55)*(1-ease(t,.8,.85)))
    tex(c,r'\frac{1}{2}\;\equiv\;3',(RX,352),95,TEAL,ease(t,.8,.85)*a)
    tex(c,r'2\cdot\,?\;\equiv\;1',(RX,551),70,WHITE,ease(t,.53,.615)*(1-ease(t,.67,.735)))
    tex(c,r'2\cdot 3\;=\;6\;\equiv\;1',(RX,551),68,GOLD,ease(t,.67,.766)*a)
    tex(c,r'\mathrm{mod}\;5',(RX,733),49,GREY,ease(t,.524,.609)*a)
    tex(c,'+3',(CX-76,CY),68,TEAL,ease(t,.604,.694)*a)
    tex(c,'+3',(CX+70,CY),68,GOLD,ease(t,.74,.82)*a)


def sweep(c,p,progress,a=1):
    d=568/(p-1)
    grid(c,p,d,a)
    for x,y in points(p):
        u=ease(progress-.83*x/p,0,.16)
        dot(c,xy(x,y,p,d),TEAL,min(16,d*.32)*u,u*a)
    x=226+568*clamp(progress/.83)
    line(c,(x,217),(x,853),GOLD,4,a*window(progress,0,.06,.83,.99))
    over=ease(progress,.835,.99)
    ring(c,(868,166),42,TEAL,3,over*a)
    tex(c,r'\mathcal{O}',(868,166),54,TEAL,over*a)


def scan(c,t):
    equation(c)
    grid(c,squares=window(t,.026,.08,.72,.85))
    hx=(1067,1353,1666)
    head=window(t,.02,.09,.69,.764)
    for x,txt,col in zip(hx,('x','x^3-4x+1','y'),(GOLD,TEAL,PINK)):
        tex(c,txt,(x,280),52,col,head)
    line(c,(1002,330),(1779,330),GREY,2,head*.74)
    row_y=(1,3,1,1,4)
    tex(c,r'4\equiv -1',(RX,625),62,PINK,window(t,.14,.151,.171,.186))
    for j in range(5):
        k=t-(.056+j*.13)
        y=379+j*83
        u=window(k,0,.03,.118,.14)
        q=ease(k,.04,.082)
        line(c,(1002,y+33),(1779,y+33),GOLD,3,u*.78)
        line(c,xy(j,0),xy(j,4),GOLD,5,u)
        for x,txt,col,alpha in zip(hx,[j,row_y[j],['1,4',r'\varnothing','1,4','1,4','2,3'][j]],
                                    [GOLD,TEAL,PINK],[ease(k,0,.023),ease(k,.017,.043),q]):
            tex(c,txt,(x,y),49,col,alpha*(1-ease(t,.69,.764)))
        for y0 in range(5):
            if (j,y0) in points(5):
                line(c,(201,xy(0,y0)[1]),xy(j,y0),TEAL,3,u*q)
                dot(c,xy(j,y0),TEAL,16*q,q)
                ring(c,xy(j,y0),17+30*q,TEAL,3,window(k,.04,.077,.089,.125))
    ring(c,(868,166),42,TEAL,3,ease(t,.814,.89))
    tex(c,r'\mathcal{O}',(868,166),54,TEAL,ease(t,.814,.89))
    # Recount the eight dots by taking them off the grid, one copy at a time.
    for j,(x,y) in enumerate(points(5)):
        z=ease(t,.736+j*.009,.804+j*.009)
        dot(c,lerp(xy(x,y),(RX-242+57*j,453),z),TEAL,13,
            ease(z,0,.1)*(1-ease(t,.91,.98)))
    z=ease(t,.864,.925)
    dot(c,lerp((868,166),(RX+239,453),z),WHITE,13,
        ease(z,0,.1)*(1-ease(t,.94,.99)))
    tex(c,'8',(RX-46,630),78,TEAL,window(t,.754,.826,.91,.97))
    tex(c,'+1',(RX+213,630),78,WHITE,window(t,.858,.907,.921,.965))
    tex(c,'N_5=9',(RX,547),83,TEAL,ease(t,.928,.996))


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
        end = base+n*w*z
        tex(c,p,(base-82,y),49,GOLD,z*op)
        line(c,(base,y),(end,y),TEAL,14-5*dim*(1-high),z*op)
        dot(c,(end,y),TEAL,10,z*op,False)
        for r in range(1,n):
            x=base+r*w
            if x<end and w>11.8:
                line(c,(x,y-7),(x,y+7),BLACK,2,z*op*.8*(1-ease(ratio,0,.42)))
        v=base+(p+1)*w
        line(c,(v,y-21),(v,y+21),WHITE,5,z*op*baseline)
        alpha=ease(z,.77,1)*op
        tex(c,n,(end+45,y),51,WHITE,alpha*(1-ease(ratio,.01,.27)))
        tex(c,f'{n}/{p}',(base+588,y),47,WHITE,alpha*ease(ratio,.32,1))
    if ratio:
        line(c,(base+204,top-44),(base+204,top+727),WHITE,3,ratio*a*.79,[6,9])
        tex(c,'1',(base+204,top+771),49,WHITE,ratio*a)


def primes(c,t):
    tex(c,EQUATIONS[2],(RX,mix(161,85,ease(t,0,.12))),65,BLUE)
    tex(c,'N_5=9',(RX,547),83,TEAL,1-ease(t,.01,.11))
    transitions=(0,)+tuple(s for s,d,j in STOPS)
    for j,(start,end) in enumerate(zip(transitions,transitions[1:]+(1.1,))):
        if t<start-.04 or t>end:
            continue
        a=(ease(t,start-.036,start) if j else 1)*(1-ease(t,end-.036,end))
        u=clamp((t-start)/STOPS[j-1][1]) if j else 1
        sweep(c,PRIMES[j+1],u,a)
        tex(c,f'p={PRIMES[j+1]}',(CX,131),67,GOLD,a*ease(t,.055,.115))
    bars(c,t)


def normalize(c,t):
    # On the five-by-five example, a column contributes zero or two.
    # A single solution y=0 is possible for other primes.
    a=window(t,.166,.207,.286,.325)
    if a:
        for j in range(5):
            left=RX+118*(j-2)
            for m in range(5):
                u=ease(t,.169+.013*j,.208+.013*j)
                good=(j,m) in points(5)
                dot(c,(left,621-77*m),TEAL if good else FAINT,6+9*u*good,a,good)
            tex(c,2 if j!=1 else 0,(left,715),61,WHITE,a*u)

    move=ease(t,.018,.244)
    if move<1:
        sweep(c,29,1,1-ease(t,0,.136))
        tex(c,'p=29',(CX,131),67,GOLD,1-ease(t,0,.136))
    tex(c,EQUATIONS[2],(RX,mix(85,161,move)),65,BLUE,1-ease(t,.615,.73))
    ratio=ease(t,.46,.649)
    bars(c,1,move,window(t,.302,.36,.436,.511),ratio)
    tex(c,'p+1',(RX,386),90,WHITE,window(t,.306,.36,.436,.512))
    tex(c,r'\frac{N_p}{p}',(RX,mix(413,284,ease(t,.68,.771))),117,TEAL,
        window(t,.449,.537,.882,.987))
    for j,(p,n) in enumerate(zip(PRIMES[:3],N[:3])):
        z=ease(t,.616+j*.09,.707+j*.09)
        dst=(RX-198+j*198,541)
        src=(840,202+86*j)
        tex(c,rf'\frac{{{n}}}{{{p}}}',lerp(src,dst,z),mix(50,111,z),
            WHITE,ease(z,0,.5))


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
        tex(c,rf'\frac{{{n}}}{{{p}}}',(x,y),mix(111,81,ease(t,.224,.336)),
            WHITE,opacity)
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
        pts.append(point(mix(29,31,ease(t,.872,.99)),last))
    path(c,pts,PINK,6,z,z)
    dot(c,pts[-1],PINK,13,ease(z,.88,1))
    for k in range(j):
        dot(c,point(PRIMES[k],data()[k][3]),PINK,6,z,False)
    if t>.504:
        a=window(t,.546,.577,.918,.986)
        q=j+int(u>=.51)
        tex(c,rf'\prod_{{p\leq {PRIMES[q]}}}\frac{{N_p}}{{p}}',(RX-147,150),68,GOLD,a)
        tex(c,rf'\approx {data()[q][3]:.2f}',(RX+149,153),64,PINK,a)
    if t>.749:
        # The tick at one now lies to the right of the new factor.
        a=window(t,.749,.819,.92,.994)
        arrow(c,(456,848),(456,881),GOLD,4,a)
        ring(c,(840,890),68,GOLD,3,a)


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
    pts.append(place(31,last))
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
    tex(c,EQUATIONS[r],(313,lo-135),53,col,a)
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
        tex(c,r'N_7=12',(313,lo-49),55,WHITE,ease(same,.49,1)*a)
        x=chart_x(7)
        y=chart_y(r,data()[2][r+1])
        ring(c,(x,y),25,WHITE,3,same*a)
        dot(c,(x,y),col,9,same*a)


def investigate(c,t):
    intro_plot(c,t)
    # Start from the last step already shown (X=31). Each equally spaced
    # vertical guideline corresponds to a tenfold change in the cutoff.
    start=log(31)/LIMIT
    a=ease(t,.190,.279)
    end=mix(start,1,ease(t,.281,.744))
    if a:
        plot(c,2,a,end)
    if t>.28:
        x=mix(XMIN,XMAX,end)
        alpha=window(t,.294,.369,.646,.731)
        line(c,(x,901),(x,317),GOLD,3,alpha*.71,[9,13])
    for r in [0,1]:
        a=ease(t,.637+r*.051,.767+r*.047)
        if a:
            plot(c,r,a,ease(t,.64+r*.047,.852+r*.051))
    tex(c,r'\prod_{p\leq X}\frac{N_p}{p}',(318,323),92,WHITE,
        window(t,.113,.202,.539,.638))
    for k in range(1,6):
        a=window(t,.304+k*.043,.334+k*.043,.398+k*.043,.433+k*.043)
        l,u=chart_x(10**k),chart_x(10**(k+1))
        arrow(c,(l+5,501),(u-5,501),GOLD,3.5,a)
        tex(c,r'\times 10',((l+u)/2,441),44,GOLD,a)


def powers(c,t):
    for r in range(3):
        plot(c,r,guide=ease(t,.016+.142*r,.160+.142*r),
             rank=ease(t,.493+.043*r,.546+.043*r),
             same=ease(t,.841,.924) if r else 0)
    tex(c,r'C\,(\log X)^r',(1194,57),58,WHITE,window(t,.485,.62,.798,.891))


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
