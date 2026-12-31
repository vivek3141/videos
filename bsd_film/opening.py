"""Opening images and the transition from polynomial roots to rational points.

Rebuild the paper textures with Poppler and the cited rank preprint:
    python opening.py proposal.pdf /path/to/paper
Use BSD_PAPER=/path/to/paper when rendering to include the paper montage.
"""
import argparse
from functools import lru_cache
from math import cos, exp, pi, sin, sqrt
import os
from pathlib import Path
from subprocess import run
from tempfile import TemporaryDirectory

from ink import *
from grid import gate, offset, pulse, carry


def pages(pdf, dest):
    dest.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory() as tmp:
        base=Path(tmp)/'sheet'
        for first,last,size in [(1,15,920),(1,1,2048),(1,896,78)]:
            run(['pdftoppm','-f',str(first),'-l',str(last),'-scale-to',str(size),
                 '-gray',str(pdf),str(base)],check=True)
            # Use the paper's own page ordering. All 56 × 16 tiles are distinct.
            files=sorted(base.parent.glob('*.pgm'))
            if len(files)!=last:
                raise ValueError('The expected 896-page paper is required')
            wall=Image.new('RGB',(56*67,16*115)) if last==896 else None
            for i,file in enumerate(files):
                with Image.open(file) as im:
                    if wall is None:
                        im.convert('RGB').save(dest/f'p{i}.png')
                    else:
                        wall.paste(im,((i%56)*67+3,(i//56)*115+18))
                file.unlink()
            if wall is not None:
                wall.save(dest/'all.png')


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('pdf',type=Path)
    parser.add_argument('dest',type=Path)
    options=parser.parse_args()
    pages(options.pdf,options.dest)


from chord import View, EQ, P, Q, PQ

_ASSETS=Path(os.getenv('BSD_PAPER',Path(__file__).resolve().parent/'paper'))


@lru_cache(None)
def image_page(file):
    return cairo.ImageSurface.create_from_png(str(_ASSETS/(file+'.png')))


def project(c,file,center,w,rot=0,a=1):
    if a<=0:
        return
    surf=image_page(file)
    W,H=surf.get_width(),surf.get_height()
    c.save()
    c.translate(*center)
    c.rotate(rot)
    c.scale(w/W,w/W)
    c.translate(-W/2,-H/2)
    if file!='all':
        c.rectangle(-2,-2,W+4,H+4)
        paint(c,BLACK,.96*a)
        c.fill()
    c.rectangle(0,0,W,H)
    c.clip()
    c.set_source_surface(surf,0,0)
    c.paint_with_alpha(a)
    c.restore()


def paper(c,t):
    if t<.312 or t>1.102:
        return
    a=ease(t,.312,.403)
    slide=ease(t,.488,.659)
    spread=ease(t,.57,.782)
    retreat=ease(t,.718,.899)
    w=mix(1910,606,slide)*exp(-2.94*retreat)
    y=mix(1183,540,slide)
    if (_ASSETS/'all.png').exists():
        if retreat<1:
            n=7 if spread>0 else 0
            for j in range(n,0,-1):
                for sign in [-1,1]:
                    k=sign*j
                    pos=(960+w*k*.141*spread,y+w*j*j*.0026*spread)
                    project(c,'p'+str(2*j-(sign==1)),pos,w,
                            k*.052*spread,a*(1-.032*j))
            project(c,'p0',(960,y),w,a=a*(1-ease(retreat,.84,1)))
        if t>.73:
            project(c,'all',(960,540),1852*exp(2.4*(1-retreat)),
                    a=.76*gate(t,.758,.87,.991,1.103))
    else:
        # Geometry-only mode for environments without a copy of the paper.
        tex(c,r"\mathrm{rank}\,E(\mathbb{Q})=\mathrm{ord}_{s=1}L(E,s)",
            (960,540),80,WHITE,a*(1-ease(t,.9,1)))


def secant(c,t,v,a,delay=.08):
    if a<=0:
        return
    v.graph(c,min(1,.26+ease(t,0,.13)),a)
    # y = mx + 1 goes through P. Compute the other two intersections
    # analytically so that a travelling line never separates from the points.
    m=.53*(1-ease(t,.17,.78))-.76*sin(pi*ease(t,.22,.772))
    d=sqrt(m**4+8*m+16)
    x1=(m*m+d)/2
    x2=(m*m-d)/2
    q=v((x1,1+m*x1))
    r=v((x2,1+m*x2))
    u=ease(t,delay,.38)
    xlo=mix(0,(v.l-v.x)/v.sx,u)
    xhi=mix(0,(v.r-v.x)/v.sx,u)
    with clip(c,v.l,v.top,v.r-v.l,v.bottom-v.top):
        line(c,v((xlo,1+m*xlo)),v((xhi,1+m*xhi)),WHITE,4,a*.84)
    dot(c,v(P),GOLD,14,a*ease(t,.04,.14))
    dot(c,q,PINK,14,a*ease(t,.123,.237))
    z=ease(t,.756,.943)
    y=v((x2,-1-m*x2))
    line(c,r,lerp(r,y,z),GREEN,3,a,[9,9])
    ring(c,r,12,GREEN,3,a*z)
    dot(c,lerp(r,y,z),GREEN,14,a*ease(t,.252,.397))
    pulse(c,y,ease(t,.924,1),GREEN,a)


def lead(c,t):
    if t<.41:
        v=View(881,538,270,164,90,1830,56,1024)
        secant(c,clamp(t/.315),v,1-ease(t,.31,.4))
    paper(c,t)


def finite_cloud(c,x,y,p,side,t,a):
    if a<=0:
        return
    xy=lambda i,j:(x+(i/(p-1)-.5)*side,y+(.5-j/(p-1))*side)
    for k in range(p):
        line(c,xy(k,0),xy(k,p-1),FAINT,1.8,a*.9)
        line(c,xy(0,k),xy(p-1,k),FAINT,1.8,a*.9)
    for i in range(p):
        for j in range(p):
            if (i**3-4*i+1-j*j)%p==0:
                dot(c,xy(i,j),TEAL,9,a*ease(t,i/p,i/p+.13))
    tex(c,r"\mathrm{mod}\ "+str(p),(x,y+.5*side+58),40,TEAL,a)


def anticipation(c,t):
    if t<.07:
        paper(c,1+1.7*t)
    # The first encounter with the conjecture. Its two halves will later
    # be put back in exactly these places.
    for s,p,col,start in [(r"\mathrm{rank}\,E(\mathbb{Q})", (640,526),GOLD,.028),
                         ("=",(938,527),WHITE,.074),
                         (r"\mathrm{ord}_{s=1}L(E,s)",(1311,535),PINK,.087)]:
        tex(c,s,p,98,col,gate(t,start,start+.062,.188,.259))
    if t<.181:
        return
    move=ease(t,.568,.645)
    show=gate(t,.197,.266,.72,.79)
    v=View(mix(883,470,move),542,mix(259,144,move),mix(138,94,ease(t,.428,.509)),
           68,mix(1832,933,move),148,951)
    if show:
        tex(c,EQ,(mix(960,503,move),83),57,WHITE,show)
        z=clamp((t-.21)/.24)
        secant(c,z,v,show*(1-ease(t,.452,.493)))
        # Now reuse the point just produced to construct P + (P + Q).
        after=gate(t,.452,.493,.72,.79)
        if after:
            v.graph(c,1,after)
            if t<.608:
                with clip(c,v.l,v.top,v.r-v.l,v.bottom-v.top):
                    lo=mix(0,-5,ease(t,.458,.522))
                    hi=mix(0,5,ease(t,.458,.522))
                    line(c,v((lo,1+lo)),v((hi,1+hi)),WHITE,4,after*(1-ease(t,.57,.605)))
            for pp,col in [(P,GOLD),(PQ,GREEN)]:
                dot(c,v(pp),col,13,after)
            s=ease(t,.521,.574)
            q=lerp(v((3,4)),v((3,-4)),s)
            line(c,v((3,4)),q,PINK,3,after*(1-ease(t,.57,.617)),[8,9])
            dot(c,q,PINK,13,after*ease(t,.507,.528))
    for j,p in enumerate([5,7,11,13]):
        start=.593+.011*j
        a=gate(t,start,start+.038,.711,.758)
        x,y=1190+(j%2)*397,293+(j//2)*436
        finite_cloud(c,x,y,p,273,(t-start)*22,a)
        if .67<t<.743:
            carry(c,(x,y),v(P),52-35*j,ease(t,.667+.006*j,.725+.006*j),TEAL,.82)
    if t<.721:
        return
    a=gate(t,.721,.775,.965,.995)
    g=lambda i,j:(520+i*107,524-j*107)
    for j in range(-2,3):
        line(c,g(-3.4,j),g(3.4,j),FAINT,2.5,a)
        for i in range(-3,4):
            if j==0:
                line(c,g(i,-2.52),g(i,2.52),FAINT,2.5,a)
            hot=ease(t,.726+.007*(abs(i)+abs(j)),.778+.007*(abs(i)+abs(j)))
            dot(c,g(i,j),GREY,8,a*hot)
    for i,j,col,start in [(1,0,GOLD,.771),(0,1,PINK,.804)]:
        z=ease(t,start,start+.03)
        arrow(c,g(0,0),g(i*z,j*z),col,6,a,24)
        dot(c,g(i,j),col,12,a*z)
    a2=gate(t,.778,.833,.965,.995)
    tip=(1421,767)
    arrow(c,(1040,767),(1825,767),GREY,2.5,a2)
    tex(c,"1",(tip[0],824),51,WHITE,a2)
    tex(c,"s",(1834,814),48,WHITE,a2)
    # Local Taylor model with L''(E,1)/2 approximated for this very curve.
    parabola=[(1421+2800*w,767-17800*1.59754815*w*w) for w in (np.arange(-120,121)/1000)]
    path(c,parabola,PINK,6,a2,ease(t,.796,.862))
    dot(c,tip,PINK,12,a2*ease(t,.819,.842))
    pulse(c,tip,ease(t,.828,.894),PINK,a2)
    tex(c,r"\mathrm{rank}\,E(\mathbb{Q})=2",(518,128),59,GOLD,a*ease(t,.779,.825))
    tex(c,r"L(E,s)\approx 1.60(s-1)^2",(1421,128),58,PINK,a2*ease(t,.834,.875))
    for j,p in enumerate([g(1,0),g(0,1)]):
        carry(c,p,tip,123+92*j,ease(t,.841+.017*j,.916+.017*j),GOLD if j==0 else PINK)
        pulse(c,tip,ease(t,.91+.017*j,.963+.017*j),PINK)


def bracket(c,x,y,a):
    for side in [-1,1]:
        path(c,[(x+side*124,y-139),(x+side*161,y-139),
                (x+side*161,y+139),(x+side*124,y+139)],WHITE,5,a)


def product(c,t,a):
    # Every output entry is accumulated from its highlighted row and column.
    X=((1,2),(3,1))
    Y=((2,1),(1,3))
    u=clamp((t-.5)/.23)*4
    idx=min(3,int(u))
    row,col=divmod(idx,2)
    for x in [452,885,1468]:
        bracket(c,x,511,a)
    tex(c,"=",(1170,511),80,WHITE,a)
    for i in range(2):
        for j in range(2):
            pos=lambda x:(x+(j-.5)*132,511+(i-.5)*133)
            tex(c,str(X[i][j]),pos(452),69,GOLD if i==row else WHITE,a)
            tex(c,str(Y[i][j]),pos(885),69,PINK if j==col else WHITE,a)
            m=2*i+j
            s=sum(X[i][k]*Y[k][j] for k in [0,1])
            tex(c,str(s),pos(1468),69,GREEN if idx==m else WHITE,
                a*ease(u,m+.44,m+.83))
            if m==idx:
                pulse(c,pos(1468),ease(u,m+.44,m+.99),GREEN,a)
                e=f"{X[i][0]}\\cdot {Y[0][j]} + {X[i][1]}\\cdot {Y[1][j]}={s}"
                tex(c,e,(960,806),59,WHITE,a*gate(u,m-.01,m+.18,m+.86,m+1))


def wire(c,t,alpha,torus=False):
    """Perspective projection of a rotating surface of revolution.

    Dim the rear meridians, then trace helices on the toroidal surface.
    """
    if alpha<=0:
        return
    tilt=.53+.18*sin(4*t)
    theta=.37+1.74*t

    def project_mesh(u,v):
        radius=369+142*np.cos(v) if torus else 350*np.cos(v)
        x,y=radius*np.cos(u+theta),radius*np.sin(u+theta)
        z=(142 if torus else 350)*np.sin(v)
        h=y*sin(tilt)+z*cos(tilt)
        depth=y*cos(tilt)-z*sin(tilt)
        mag=1900/(1900-depth)
        return np.column_stack((960+x*mag,520-h*mag,depth))
    theta_range=np.linspace(0,2*pi,81)
    lat=np.linspace(-pi,pi,51) if torus else np.linspace(-pi/2,pi/2,51)
    lines=[project_mesh(theta_range,v) for v in lat[::3]]
    lines.extend(project_mesh(u,lat) for u in theta_range[:-1:4])
    for xyz in lines:
        xy=xyz[:,:2].tolist()
        for j in range(0,len(xy)-1,10):
            strength=clamp(.55+xyz[j+4,2]/862)
            path(c,xy[j:j+11],BLUE,1.3+1.65*strength,alpha*strength)
    if torus:
        for k,col in enumerate([GOLD,PINK,TEAL]):
            u=np.linspace(0,4*pi*ease(t,0,.46),249)
            pts=project_mesh(u,2.5*u+k*2*pi/3+5*t)
            for j in range(0,len(u)-1,8):
                bright=clamp(.65+pts[j+3,2]/900)
                path(c,pts[j:j+9,:2].tolist(),col,4,alpha*bright)
            dot(c,pts[-1,:2],col,9,alpha)
    else:
        eq=project_mesh(theta_range,0)
        path(c,eq[:,:2].tolist(),GOLD,4,alpha)


def applications(c,t):
    a=gate(t,0,.094,.42,.506)
    if a:
        p=lambda x,y:(551+329*x,547-329*y)
        line(c,p(-1.45,0),p(1.45,0),FAINT,3,a)
        line(c,p(0,-1.45),p(0,1.45),FAINT,3,a)
        path(c,[p(cos(k*pi/120),sin(k*pi/120)) for k in range(241)],BLUE,6,a,ease(t,.018,.167))
        tex(c,"x^2+y^2=1",(1410,381),77,WHITE,a)
        z=ease(t,.117,.265)
        # Parameterize the unit circle by the slope of a line through (-1,0).
        m=z/2
        x,y=(1-m*m)/(1+m*m),2*m/(1+m*m)
        q=p(x,y)
        path(c,[p(0,0),p(x,0),q],GOLD,4,a*z)
        line(c,p(0,0),q,WHITE,4,a*z)
        dot(c,q,GOLD,13,a*z)
        b=a*ease(t,.191,.28)
        tex(c,r"\frac{3}{5}",offset(p(.3,0),0,63),58,GOLD,b)
        tex(c,r"\frac{4}{5}",offset(p(.6,.4),68,0),58,GOLD,b)
        tex(c,r"\left(\frac{3}{5}\right)^2+\left(\frac{4}{5}\right)^2=1",
            (1410,621),66,GOLD,b)
    if .422<t<.78:
        product(c,t,gate(t,.423,.502,.718,.779))
    wire(c,(t-.728)*6,gate(t,.728,.77,.804,.865))
    wire(c,(t-.813)*5.5,gate(t,.821,.873,.953,1),True)


def roots(c,t):
    a=gate(t,0,.085,.269,.372)
    g=lambda x,y:(519+204*x,584-134*y)
    # The quadratic and cubic share a set of axes.
    axes=gate(t,0,.087,.916,1)
    line(c,(77,584),(961,584),FAINT,3,axes)
    line(c,(519,124),(519,945),FAINT,3,axes)
    if a:
        pts=[g(x,x*x-1) for x in np.linspace(-2.095,2.095,181)]
        path(c,pts,BLUE,6,a,ease(t,.008,.132))
        tex(c,"ax^2+bx+c=0",(1410,400),67,WHITE,a)
        tex(c,r"x=\frac{-b\pm\sqrt{b^2-4ac}}{2a}",(1410,626),65,WHITE,
            a*ease(t,.116,.196))
        for j in [-1,1]:
            p=g(j,0)
            dot(c,p,GOLD,13,a*ease(t,.15+.029*j,.223+.029*j))
            tex(c,str(j),offset(p,0,62),47,GOLD,a*ease(t,.168,.251))
    b=gate(t,.289,.388,.92,1)
    if b<=0:
        return
    f=lambda x:(2*x-1)*(x*x+1)
    path(c,[g(x,f(x)) for x in np.linspace(-.56,1.21,177)],
         BLUE,6,b,ease(t,.288,.393))
    tex(c,r"2x^3-x^2+2x-1=0",(1410,266),61,WHITE,b)
    # Mark the two coefficients used by the rational root test.
    for x in [1138,1582]:
        line(c,(x-21,315),(x+21,315),GOLD,4,gate(t,.388,.464,.618,.692))
    nums=[(-1,"-1"),(-.5,r"-\frac{1}{2}"),(1,"1"),(.5,r"\frac{1}{2}")]
    for j,(x,s) in enumerate(nums):
        q=(1128+184*j,530)
        enter=gate(t,.426+.032*j,.498+.032*j,.899,1)
        v=ease(t,.584+.06*j,.655+.06*j)
        col=(GREEN if j==3 else RED) if v>.74 else GOLD
        tex(c,s,q,58,col,enter)
        if not v:
            continue
        p=g(x,0)
        if j<3:
            line(c,offset(q,-42,50),offset(q,42,-50),RED,4,enter*v)
            # Keep the off-screen candidate -1 visibly headed downwards.
            z=g(x,max(-2.55,f(x)))
            arrow(c,p,lerp(p,z,v),RED,3.5,enter*gate(v,0,.15,.69,1),15)
            dot(c,p,RED,9,enter*(1-v))
        else:
            carry(c,q,p,-111,v,GREEN)
            dot(c,p,GREEN,14,b*v)
            pulse(c,p,ease(t,.824,.936),GREEN,b)
            tex(c,r"\frac{1}{2}",offset(p,43,69),56,GREEN,b*v)
    tex(c,"(2x-1)(x^2+1)=0",(1410,782),58,WHITE,b*ease(t,.717,.792))


def draw(c,i,t):
    (lead,anticipation,applications,roots)[i](c,t)
