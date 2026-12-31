"""From the individual counts to a zero of the continued L-function.

All graphs for the three elliptic curves are slices through PARI's continued
L-function. The grid folds modulo p. The three zooms change the horizontal
and vertical units together so that changes in slope retain their meaning.
"""
from pathlib import Path
from ink import *
from residues import points, COLORS, EQUATIONS, window

TABLE = np.loadtxt(Path(__file__).with_name('analytic_data.csv'),delimiter=',',skiprows=1)
def val(r,x):
    return np.interp(x,TABLE[:,0],TABLE[:,r+1])


def trace(c,p,q,z,col=WHITE,a=1,bend=-86):
    at = lambda u: (mix(p[0],q[0],u),mix(p[1],q[1],u)+4*bend*u*(1-u))
    if 0<z<1:
        for j in range(7):
            u=z-(7-j)*.023
            if u>0:
                dot(c,at(u),col,j+3,a*(j+1)*.068,False)
    dot(c,at(z),col,13,a)


def collapse(c,t):
    from chord import View, R, PPQ
    g=View(475,510,158,82,60,970,100,946)
    u=ease(t,.12,.27)
    w=ease(t,.661,.772)
    hide=1-ease(t,.83,.954)
    p=5 if t<.672 else 7
    g.graph(c,a=1-.74*ease(t,.75,.96))
    tex(c,EQUATIONS[2],(502,89),55,BLUE)
    for pt,color,offs in [(R,GREEN,(-3,-60)),(PPQ,PINK,(-45,81))]:
        dot(c,g(pt),color,13,u)
        tex(c,str(pt),g.offset(pt,*offs),51,color,u)
    def where(j,k,n):
        return 1440+(j-(n-1)/2)*585/(n-1),515-(k-(n-1)/2)*585/(n-1)
    for n,alpha in [(5,1-w),(7,w)]:
        a=alpha*ease(t,.07,.22)
        if a>0:
            tex(c,rf'p={n}',(1438,95),54,GOLD,a)
            for j in range(n):
                for k in range(n):
                    dot(c,where(j,k,n),GREY,5,.65*a*hide,False)
            for pt in points(n):
                dot(c,where(*pt,n),BLUE,10,.8*a*hide,False)
            tex(c,rf'N_{n}={len(points(n))+1}',(1437,935-389*(1-hide)),68,TEAL,a*ease(t,.796,.924))
    for j,(pt,col) in enumerate([(R,GREEN),(PPQ,PINK)]):
        target=lerp(where(pt[0]%5,pt[1]%5,5),where(pt[0]%7,pt[1]%7,7),w)
        trace(c,g(pt),target,ease(t,.355+.071*j,.54+.071*j),col,hide*u,-135 if j==0 else 112)
    ring(c,where(3,1,5),24,GREEN,5,window(t,.535,.58,.662,.699))
    for pt,col in [(R,GREEN),(PPQ,PINK)]:
        xy=where(pt[0]%7,pt[1]%7,7)
        ring(c,xy,28,col,4,w*hide)


def factor(c,t):
    # Keep the numerator, the discrepancy, and the two denominators on
    # different baselines while the substitution s -> 1 is being made.
    a=ease(t,.162,.292)
    b=ease(t,.35,.49)
    d=ease(t,.553,.685)
    e=ease(t,.71,.828)
    f=ease(t,.862,.97)
    for k in range(9):
        x=636+k*81
        y=188-22*sin(pi*a) if k>=6 else 188
        color=BLUE if k<5 else WHITE if k==5 else GOLD
        dot(c,(x+(0 if k<5 else 45 if k==5 else 90)*a-45*a,y),
            color,20,ease(t,.03+k*.016,.102+k*.016))
    tex(c,r'\frac{9}{5}',(mix(960,438,b),457),106,TEAL,ease(t,.033,.14))
    tex(c,'9=5+1+3',(960,308),62,WHITE,a*(1-ease(t,.59,.72)))
    tex(c,'=',(576,462),75,WHITE,b*(1-ease(t,.508,.551)))
    tex(c,r'\longrightarrow',(563,462),52,WHITE,ease(t,.558,.632))
    tex(c,'1+', (734,460),73,WHITE,b)
    for x,old,new,z,col in [(942,r'\frac{3}{5}',r'\frac{3}{5^s}',d,GOLD),
                             (1287,r'\frac{1}{5}',r'\frac{5}{5^{2s}}',e,BLUE)]:
        tex(c,old,(x,462-42*z),104,col,b*(1-z))
        tex(c,new,(x,504-42*z),104,col,z)
    tex(c,'+',(1095,460),73,WHITE,b)
    tex(c,'s=1',(956,726),69,PINK,f)
    tex(c,r'1+\frac{3}{5}+\frac{5}{25}=\frac{9}{5}',(964,891),71,WHITE,f)


def formula(c,t):
    z=ease(t,.055,.198)
    tex(c,'a_p=p+1-N_p',(960,158),73,WHITE,z)
    tex(c,'a_5=5+1-9=-3',(960,318),66,GOLD,ease(t,.21,.35))
    tex(c,r'1+\frac{3}{5^s}+\frac{5}{5^{2s}}',(960,541),94,BLUE,1-ease(t,.372,.461))
    tex(c,r'\left(1-\frac{a_p}{p^s}+\frac{p}{p^{2s}}\right)^{-1}',(960,544),86,BLUE,ease(t,.461,.539))
    q=ease(t,.55,.675)
    tex(c,r'\prod_{p\ \mathrm{good}}',(463,552),77,WHITE,q)
    tex(c,r'\prod_{p\ \mathrm{bad}}\left(1-\frac{a_p}{p^s}\right)^{-1}',(1583,545),58,GREY,ease(t,.729,.859))
    tex(c,r'L(E,s)',(960,875),99,TEAL,ease(t,.864,.974))


def convergence(c,t):
    u=ease(t,.163,.38)
    v=ease(t,.437,.73)
    tex(c,r'L(E,s)',(960,127),80,TEAL)
    line(c,(199,448),(1733,448),FAINT,4)
    line(c,(955,448),(1709,448),TEAL,9,u)
    ring(c,(955,448),10,TEAL,4,u)
    for k,s in enumerate([.5,1,1.5,2,2.5]):
        x=285+335*k
        tex(c,[r'\frac{1}{2}',r'1',r'\frac{3}{2}',r'2',r'\frac{5}{2}'][k],(x,539),60,WHITE)
        line(c,(x,433),(x,463),GREY,3)
    x=620+860*u*(1-v)
    dot(c,(x,448),GOLD,14)
    tex(c,'s',(x,375),60,GOLD)
    tex(c,r's>\frac{3}{2}',(1340,286),68,TEAL,u*(1-v))
    center=547
    tex(c,r'\prod_{p\leq X,\ \mathrm{good}}\frac{N_p}{p}',(center,801),80,BLUE,v)
    from residues import data
    samples=data()
    u2=ease(t,.71,.98)
    path(c,[(954+631*np.log(row[0]/3)/np.log(1e6/3),929-row[3]*.465) for row in samples],
         PINK,3,v,u2)
    line(c,(954,929),(1614,929),FAINT,3,v)
    line(c,(954,930),(954,622),FAINT,3,v)
    tex(c,r'\log X',(1695,929),44,WHITE,v)


def geometric(c,t):
    a=ease(t,.125,.24)
    b=ease(t,.25,.36)
    d=ease(t,.59,.737)
    e=ease(t,.793,.915)
    tex(c,r'1+x+x^2+x^3+\cdots',(960,114),73,WHITE)
    ox,oy=655,633
    pt=lambda x,y:(ox+224*x,oy-107*y)
    with clip(c,70,250,951,708):
        line(c,(74,oy),(1021,oy),FAINT,3)
        line(c,(ox,242),(ox,946),FAINT,3)
        seq=np.linspace(-2.55,.854,349)
        path(c,[pt(x,1/(1-x)) for x in seq if -1<x<1],TEAL,6,1,ease(t,0,.18))
        path(c,[pt(x,1/(1-x)) for x in seq[::-1] if x<=-.99],TEAL,6,1,e)
        line(c,pt(-1,-3),pt(-1,3.7),GREY,2,d,[9,10])
        line(c,pt(1,-3),pt(1,3.7),GREY,2,d,[9,10])
        line(c,pt(.5,0),pt(.5,2*a),GOLD,3,a*(1-b),[8,8])
        dot(c,pt(.5,2),GOLD,12,a*(1-b))
    for x in [-2,-1,1]:
        tex(c,str(x),pt(x,-.43),46,GREY,b if x==-2 else d)
    tex(c,r'x=\frac{1}{2}',(1452,304),71,GOLD,a*(1-b))
    tex(c,r'1+\frac{1}{2}+\frac{1}{4}+\cdots=2',(1452,518),63,GOLD,a*(1-b))
    tex(c,r'x=-2',(1450,308),66,PINK,b)
    tex(c,'1-2+4-8+16-32+\\cdots',(1452,478),57,PINK,b*(1-d))
    vals=[1,-1,3,-5,11,-21,43,-85]
    for j,n in enumerate(vals):
        pos=(1139+j*87,740-3*n)
        scale=window(t,.317+.03*j,.350+.03*j,.587,.656)
        if j:
            prev=(1139+(j-1)*87,740-3*vals[j-1])
            line(c,prev,lerp(prev,pos,scale),PINK,4,scale)
        dot(c,pos,PINK,10,scale)
    tex(c,r'\frac{1}{1-x}',(1448,550),103,WHITE,d)
    tex(c,r'\frac{1}{1-(-2)}=\frac{1}{3}',(1450,811),74,TEAL,e)
    dot(c,pt(-2,1/3),TEAL,13,ease(t,.876,.931))


def continuation(c,t):
    # The disks represent overlapping regions on which a power series
    # for 1/(1-z) represents the same function. No disk contains z=1.
    x,y=1234,529
    u=ease(t,.03,.224)
    tex(c,r'\frac{1}{1-z}',(1651,148),92,TEAL)
    line(c,(175,y),(1730,y),FAINT,3,u)
    line(c,(x,120),(x,944),FAINT,3,u)
    for k in [-2,-1,0,1]:
        tex(c,str(k),(x+390*k,y+63),47,WHITE,u)
    for j,(s,r) in enumerate([(0,1),(-.715,.84),(-1.4,.95)]):
        f=ease(t,.075+j*.19,.235+j*.19)
        p=(x+s*390,y)
        col=[TEAL,BLUE,PURPLE][j]
        if f>0:
            dot(c,p,col,390*r*f,.10,False)
            ring(c,p,390*r*f,col,4,.87*f)
            dot(c,p,col,7,f)
    dot(c,(x+390,y),RED,12,u)
    dot(c,(x-780,y),TEAL,13,ease(t,.505,.617))
    tex(c,r'\frac{1}{3}',(x-780,y-82),73,TEAL,ease(t,.551,.621))
    v=ease(t,.693,.889)
    if v>0:
        paint(c,BLACK,v)
        c.paint()
        tex(c,'L(E,s)',(960,334),93,TEAL,v)
        line(c,(300,621),(1622,621),FAINT,3,v)
        line(c,(1144,621),(1618,621),TEAL,9,v)
        line(c,(1144,621),(1144-815*ease(t,.842,.999),621),BLUE,8,v)
        tex(c,r'\frac{3}{2}',(1144,700),72,WHITE,v)
        tex(c,'1',(778,700),54,WHITE,v)
        dot(c,(778,621),GOLD,14,ease(t,.89,.951))


def graph(c,r,x,y,scale=1,zoom=1,reveal=1,a=1,h=None,number=False):
    col=COLORS[r]
    map_xy=lambda s,z:(x+scale*zoom*323*(s-1),y-scale*zoom*316*z)
    w=273*scale
    top=319*scale
    bottom=134*scale
    with clip(c,x-w,y-top,w*2,top+bottom):
        line(c,(x-w,y),(x+w,y),GREY,2.6,a)
        line(c,(x,y-top),(x,y+bottom),GREY,2,a,[6,9])
        near=.848/zoom
        ss=np.linspace(1-near,1+near,170)
        path(c,[map_xy(s,z) for s,z in zip(ss,val(r,ss))],col,6,a,reveal)
        if h is not None:
            # A pair of coupled struts shows one and two powers of h.
            for j,q in enumerate((h,h/2)):
                p=map_xy(1+q,0)
                z=map_xy(1+q,val(r,1+q))
                line(c,p,z,col,6,a*(1 if j else .47))
                line(c,(x,z[1]),z,col,2.5,a*(1 if j else .67),[7,7])
                dot(c,z,col,8,a)
    if number:
        z0=map_xy(1,val(r,1.))
        dot(c,z0,WHITE,12,a)
    tex(c,'1',(x+23,y+46),42,GREY,a)
    tex(c,'s',(x+w+20,y+9),39,GREY,a)


def graphs(c,t):
    for r in range(3):
        x=350+610*r
        onset=ease(t,.012+r*.053,.11+r*.054)
        number=ease(t,.384+.163*r,.507+.163*r)
        tex(c,EQUATIONS[r],(x,130),52,COLORS[r],onset)
        graph(c,r,x,601,.97,reveal=ease(t,.013+.048*r,.33+.048*r),a=onset)
        p=(x,601-val(r,1)*316*.97)
        dot(c,p,WHITE,11,number)
        ring(c,p,17+48*number,WHITE,3,4*number*(1-number))
        tex(c,[r'L(E,1)\approx 0.66','L(E,1)=0','L(E,1)=0'][r],(x,886),53,COLORS[r],number)


def compare(c,t):
    u=ease(t,.043,.215)
    z=1+4*u
    if u<1:
        graph(c,0,350-500*u,601,.97,a=1-u,number=True)
        tex(c,EQUATIONS[0],(350-500*u,130),52,COLORS[0],1-u)
    for r in (1,2):
        x=mix(350+610*r,508+899*(r-1),u)
        y=mix(601,675,u)
        size=mix(.97,1.35,u)
        col=COLORS[r]
        tex(c,EQUATIONS[r],(x,130),52,col)
        graph(c,r,x,y,size,z,number=True)
        # Compare heights by magnifying the two bars with the same scale
        # within each plot. A changing h makes the limiting ratios visible.
        d=ease(t,.304+.154*(r-1),.448+.154*(r-1))
        if d>0:
            h=mix(.114,.022,ease(t,.673,.907))
            ratio=val(r,1+h/2)/val(r,1+h)
            ps=[(x+size*z*323*q,y-size*z*316*val(r,1+q)) for q in (h,h/2)]
            w=ease(t,.59+.047*(r-1),.735+.045*(r-1))
            for j,q in enumerate((h,h/2)):
                p=ps[j]
                line(c,(p[0],y),p,col,5,d)
                dot(c,p,col,9,d)
                f=d if j==0 else w
                base=(x-280+130*j,y-150)
                top=(base[0],base[1]-269*(1 if not j else ratio))
                line(c,base,top,col,15,f)
                tex(c,'h' if not j else 'h/2',(base[0],base[1]+42),41,WHITE,f)
                line(c,top,p,col,2,.49*f,[6,8])
            tex(c,r'\times\frac{1}{2}' if r==1 else r'\times\frac{1}{4}',
                (x,938),72,col,ease(t,.555+.151*(r-1),.676+.151*(r-1)))


def expansion(c,t):
    tex(c,'L(E,s)=',(287,172),64,WHITE,ease(t,.0,.115))
    for j,s in enumerate(('c_0',r'+\ c_1(s-1)',r'+\ c_2(s-1)^2',r'+\cdots')):
        tex(c,s,([564,902,1341,1690][j],172),63,WHITE,ease(t,.04+.061*j,.131+.061*j))
    for r,col in enumerate(COLORS):
        y=388+237*r
        a=ease(t,.275+.079*r,.412+.079*r)
        grow=ease(t,.641+.081*r,.768+.081*r)
        tex(c,EQUATIONS[r],(296,y),47,col,a)
        for j in range(3):
            x=[564,902,1341][j]
            if j<r:
                tex(c,'0',(x,y),52,GREY,a*(1-.64*grow))
            if j==r:
                tex(c,[r'0.655\ldots',r'0.703\ldots\,(s-1)',r'1.597\ldots\,(s-1)^2'][j],
                    (x,y),[48,49,49][j],col,a)
                w=[107,173,199][j]
                line(c,(x-w,y+52),(x-w+2*w*grow,y+52),col,3,grow)
                tex(c,r'+\cdots',(x+w+74,y),43,GREY,a)
        tex(c,rf'r={r}',(1750,y),62,col,grow)


def rank_picture(c,t):
    a=ease(t,0,.14)
    tex(c,r'\mathrm{rank}\ E(\mathbb{Q})',(525,154),70,BLUE,a)
    tex(c,r'=',(960,154),69,WHITE,a)
    tex(c,r'\mathrm{ord}_{s=1}\ L(E,s)',(1399,160),70,PINK,a)
    x0,y0=500,615
    b=ease(t,.15,.321)
    k=ease(t,.277,.501)
    def xy(x,y):
        return (x0+x*84,y0-y*84)
    for i in range(-4,5):
        line(c,xy(i,-3),xy(i,3),FAINT,2,.65*k)
    for j in range(-3,4):
        line(c,xy(-4,j),xy(4,j),FAINT,2,.65*(k if j else b))
        for i in range(-4,5):
            z=ease(t,.101+.032*abs(i)+.052*abs(j),.203+.032*abs(i)+.052*abs(j))
            dot(c,xy(i,j),GREY,6,.79*z,False)
    for u,v,col,s,offset in [(1,0,GOLD,'P',(5,52)),(0,1,PINK,'Q',(-49,0))]:
        p=xy(u,v)
        z=ease(t,.383+.124*v,.51+.124*v)
        arrow(c,xy(0,0),lerp(xy(0,0),p,z),col,6,z,22)
        tex(c,s,(p[0]+offset[0],p[1]+offset[1]),46,col,z)
    dot(c,xy(0,0),WHITE,9,b)
    graph(c,2,1426,718,1.32,1,ease(t,.13,.41),b,number=True)
    tex(c,'2',(515,962),79,PINK,ease(t,.543,.657))
    tex(c,r'1.597\ldots\,(s-1)',(1388,962),59,PINK,ease(t,.695,.809))
    f=ease(t,.741,.943)
    pos=lerp((514,963),(1579,933),f)
    tex(c,'2',(pos[0],pos[1]-153*sin(pi*f)),mix(79,45,f),PINK,ease(t,.71,.769))


def coefficient(c,t):
    if t<.249:
        rank_picture(c,1)
        paint(c,BLACK,ease(t,.014,.246))
        c.paint()
    a=window(t,.061,.194,.461,.576)
    if a>0:
        tex(c,r'L(E,s)=',(488,470),73,WHITE,a)
        tex(c,r'1.597\ldots',(863,470),76,GOLD,a)
        tex(c,r'(s-1)^2+\cdots',(1329,470),74,PINK,a)
        line(c,(706,542),(706+318*ease(t,.214,.323),542),GOLD,4,a)
        tex(c,EQUATIONS[2],(960,279),60,BLUE,a)
    for r,col in enumerate(COLORS):
        x=350+610*r
        b=ease(t,.456+.043*r,.571+.043*r)
        graph(c,r,x,522,.935,1,1,b,number=True)
        tex(c,'L(E,1)'+(r'\ne 0' if r==0 else '=0'),(x,728),52,col,b)
        d=ease(t,.653+.064*r,.754+.064*r)
        for k in range(-4,5):
            if r==2:
                for j in range(-1,2):
                    dot(c,(x+55*k,902+48*j),col,8,d)
            elif r==1 or -2<=k<2:
                dot(c,(x+55*(k if r else k+.5),902),col,8,d)
        if r:
            arrow(c,(x+233,902),(x+271,902),col,3,d)
            arrow(c,(x-233,902),(x-271,902),col,3,d)


def draw(c,i,t):
    (collapse,factor,formula,convergence,geometric,continuation,graphs,
     compare,expansion,rank_picture,coefficient)[i](c,t)
