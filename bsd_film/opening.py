"""Opening images and the transition from polynomial roots to rational points.

Rebuild the paper textures with Poppler and the cited rank preprint:
    python opening.py proposal.pdf /path/to/paper --strong strong.pdf
Use BSD_PAPER=/path/to/paper when rendering to include the paper montage.
"""
import argparse
from math import cos, pi, sin, sqrt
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
    parser.add_argument('--strong',type=Path,help='strong-conjecture preprint')
    options=parser.parse_args()
    pages(options.pdf,options.dest)
    if options.strong:
        run(['pdftoppm','-singlefile','-f','1','-l','1','-scale-to','2048',
             '-png',str(options.strong),str(options.dest/'strong')],check=True)


from chord import View, EQ, P, Q, PQ

from timeline import lead, leave_library, glow, poly


def reflection(c,v,start,end,z,a,col):
    """Two equal halves, each with the same little perpendicular tick."""
    p,q=v(start),v(end)
    if z:
        line(c,p,lerp(p,q,z),col,3,a,[9,9])
        ring(c,p,12,col,3,a*ease(z,0,.15))
        for k in [.25,.75]:
            u=lerp(p,q,k)
            line(c,offset(u,-11,0),offset(u,11,0),col,3,a*ease(z,k,k+.1))
    return lerp(p,q,z)


def finite_cloud(c,x,y,p,side,t,a):
    xy=lambda i,j:(x+(i/(p-1)-.5)*side,y+(.5-j/(p-1))*side)
    if a>0:
        for k in range(p):
            line(c,xy(k,0),xy(k,p-1),FAINT,1.8,a*.9)
            line(c,xy(0,k),xy(p-1,k),FAINT,1.8,a*.9)
        for i in range(p):
            for j in range(p):
                if (i**3-4*i+1-j*j)%p==0:
                    dot(c,xy(i,j),TEAL,8,a*ease(t,i/p,i/p+.13))
        tex(c,r"\mathrm{mod}\ "+str(p),(x,y+.5*side+58),40,TEAL,a)
    return xy(3%p,-4%p)


def anticipation(c,t):
    leave_library(c,t)
    # Separate the two sides before posing the same equality visually.
    for s,p,col,start in [(r"\mathrm{rank}\,E(\mathbb{Q})", (631,526),GOLD,.055),
                         ("=",(933,527),WHITE,.083),
                         (r"\mathrm{ord}_{s=1}L(E,s)",(1307,535),PINK,.104)]:
        tex(c,s,p,98,col,gate(t,start,start+.05,.193,.23))
    if t<.219:
        return
    move=ease(t,.57,.639)
    show=gate(t,.223,.272,.728,.756)
    pull=ease(t,.412,.494)
    v=View(mix(847,455,move),554,mix(mix(272,242,pull),139,move),mix(151,88,pull),
           68,mix(1832,945,move),151,960)
    if show:
        tex(c,EQ,(mix(960,490,move),84),57,WHITE,show)
        v.graph(c,ease(t,.212,.308),show)
        # Reprise the needle dial. A moving pencil of secants leaves just
        # the horizontal line through P. Every light is an actual root.
        fan=gate(t,.264,.291,.319,.362)
        if fan:
            for j in range(-7,8):
                m=.062*j*(1-ease(t,.31,.364))
                D=sqrt(m**4+8*m+16)
                x1,x2=(m*m-D)/2,(m*m+D)/2
                p=v((x1,1+m*x1))
                q=v((x2,1+m*x2))
                w=fan*ease(t,.265+.004*abs(j),.294+.004*abs(j))
                if j:
                    line(c,p,q,TEAL,1.8,.32*w)
                    for dotpos in (p,q):
                        dot(c,dotpos,TEAL,4.9,.8*w,False)
            glow(c,v(P),74,GOLD,.34*fan)
        # Pick up the horizontal line from the first shot, then pivot
        # around P to send the reflected point through the construction again.
        swing=ease(t,.427,.508)
        v.secant(c,P,Q,show*.87*(1-ease(t,.393,.437)),ease(t,.29,.35))
        dot(c,v(Q),PINK,13,show*gate(t,.285,.311,.399,.432))
        z=ease(t,.36,.399)
        dest=reflection(c,v,(-2,1),PQ,z,show*(1-swing),GREEN)
        dot(c,dest,GREEN,14,show*ease(t,.341,.36))
        pulse(c,v(PQ),ease(t,.398,.434),GREEN,show)
        v.secant(c,P,PQ,show*gate(t,.423,.464,.56,.606),swing)
        dot(c,v(P),GOLD,14,show*ease(t,.272,.29))
        z=ease(t,.524,.569)
        result=reflection(c,v,(3,4),(3,-4),z,show*(1-ease(t,.568,.611)),PINK)
        dot(c,result,PINK,14,show*ease(t,.498,.516))
        pulse(c,result,ease(t,.564,.599),PINK,show)
    for j,p in enumerate([5,7,11,13]):
        start=.621+.007*j
        a=gate(t,start,start+.024,.723,.759)
        x,y=1195+(j%2)*395,272+(j//2)*445
        # Locate exactly the same rational point (3, -4) on each grid.
        src=finite_cloud(c,x,y,p,273,(t-start)*33,a)
        land=.664+.008*j
        dot(c,src,PINK,10,a*ease(t,land-.027,land-.012))
        pulse(c,src,ease(t,land-.013,land+.013),PINK,a)
        if .65<t<.741:
            carry(c,src,v((3,-4)),44-28*j,ease(t,land,land+.046),PINK,a)
            pulse(c,v((3,-4)),ease(t,land+.044,land+.061),PINK,a)
    if t<.748:
        return
    a=gate(t,.748,.781,.96,.997)
    g=lambda i,j:(516+i*107,533-j*107)
    for j in range(-2,3):
        line(c,g(-3.4,j),g(3.4,j),FAINT,2.5,a)
        for i in range(-3,4):
            if j==0:
                line(c,g(i,-2.52),g(i,2.52),FAINT,2.5,a)
            hot=ease(t,.748+.008*(abs(i)+abs(j)),.782+.008*(abs(i)+abs(j)))
            dot(c,g(i,j),GREY,8,a*hot)
    for i,j,col,start in [(1,0,GOLD,.766),(0,1,PINK,.791)]:
        z=ease(t,start,start+.025)
        arrow(c,g(0,0),g(i*z,j*z),col,6,a*z,24)
        dot(c,g(i,j),col,12,a*z)
    a2=gate(t,.793,.827,.96,.997)
    tip=(1421,790)
    arrow(c,(1040,790),(1825,790),GREY,2.5,a2)
    tex(c,"1",(tip[0],849),51,WHITE,a2)
    tex(c,"s",(1834,839),48,WHITE,a2)
    # Local Taylor model with L''(E,1)/2 approximated for this very curve.
    model=lambda w:(1421+2800*w,790-20800*1.59754815*w*w)
    parabola=[model(w) for w in np.arange(-120,121)/1000]
    path(c,parabola,PINK,6,a2,ease(t,.8,.849))
    dot(c,tip,PINK,12,a2*ease(t,.823,.843))
    pulse(c,tip,ease(t,.829,.868),PINK,a2)
    tex(c,r"\mathrm{rank}\,E(\mathbb{Q})=2",(516,139),59,GOLD,a*ease(t,.789,.827))
    tex(c,r"L(E,s)\approx 1.60(s-1)^2",(1421,139),58,PINK,a2*ease(t,.837,.872))
    # The added point on the oval-and-branch plot has address (2,1)
    # here. Show it by tracing the two components of its route.
    route=gate(t,.896,.924,.952,.99)
    if route:
        step=ease(t,.892,.931)*3
        z=g(min(2,step),max(0,step-2))
        line(c,g(0,0),g(min(2,step),0),GOLD,5,route)
        if step>2:
            line(c,g(2,0),z,PINK,5,route)
        dot(c,z,GREEN,11.5,route)
        pulse(c,g(2,1),ease(t,.928,.961),GREEN,route)
    # Demonstrate the two independent steps. Two symmetric values converge
    # to a level tangent at the zero. The chord is horizontal by symmetry.
    for i,j,col,start in [(1,0,GOLD,.847),(0,1,PINK,.874)]:
        z=ease(t,start,start+.034)
        for sign in [-1,1]:
            path(c,[g(0,0),g(3*i*sign,2*j*sign)],col,4,a*.85,z)
            for k in range(1,(3 if i else 2)+1):
                dot(c,g(i*sign*k,j*sign*k),col,10,a*ease(z,k/(3 if i else 2)-.2,k/(3 if i else 2)))
    w=.105*(1-ease(t,.859,.931))
    k=gate(t,.845,.862,.927,.95)
    line(c,model(-w),model(w),GOLD,3,k,[10,9])
    for sign in [-1,1]:
        dot(c,model(w*sign),GOLD,11,k)
    pulse(c,tip,ease(t,.926,.964),PINK,a2)

def bracket(c,x,y,a):
    for side in [-1,1]:
        path(c,[(x+side*124,y-139),(x+side*161,y-139),
                (x+side*161,y+139),(x+side*124,y+139)],WHITE,5,a)


def product(c,t,a):
    """Move a row and a column to the arithmetic they contribute."""
    X=((1,2),(3,1))
    Y=((2,1),(1,3))
    u=clamp((t-.473)/.214)*4
    idx=min(3,int(u))
    row,col=divmod(idx,2)
    z=u-idx
    # Reuse the three colors of the AlphaEvolve study. The selected row
    # and column are precisely the two strips that meet on the output cell.
    for x in [452,885,1468]:
        bracket(c,x,511,a)
    tex(c,"=",(1170,511),80,WHITE,a)
    pos=lambda x,i,j:(x+(j-.5)*132,511+(i-.5)*133)
    hot=a*gate(z,0,.13,.86,1)
    for x,y,w,h,colr in [(452,pos(452,row,0)[1],238,96,GOLD),
                           (pos(885,0,col)[0],511,96,238,PINK)]:
        f=hot*(.29+.71*sin(pi*z))
        paint(c,colr,.137*f)
        c.rectangle(x-w*.5,y-h*.5,w,h)
        c.fill()
        for sx in [-1,1]:
            for sy in [-1,1]:
                pt=(x+sx*w*.5,y+sy*h*.5)
                path(c,[offset(pt,-sx*16,0),pt,offset(pt,0,-sy*16)],colr,2.5,.8*f)
    for i in range(2):
        for j in range(2):
            tex(c,str(X[i][j]),pos(452,i,j),69,GOLD if i==row else WHITE,a)
            tex(c,str(Y[i][j]),pos(885,i,j),69,PINK if j==col else WHITE,a)
            m=2*i+j
            s=sum(X[i][k]*Y[k][j] for k in [0,1])
            dest=pos(1468,i,j)
            tex(c,str(s),dest,69,GREEN if idx==m else WHITE,a*ease(u,m+.58,m+.79))
            if m==idx:
                pulse(c,dest,ease(z,.58,.98),GREEN,a)
                for k in range(2):
                    x=688+k*270
                    tex(c,str(X[i][k]),(x,823),65,GOLD,hot)
                    tex(c,r"\cdot",(x+78,822),65,WHITE,hot)
                    tex(c,str(Y[k][j]),(x+156,823),65,PINK,hot)
                tex(c,"+",(901,823),56,WHITE,hot)
                tex(c,"=",(1202,823),56,WHITE,hot)
                tex(c,str(s),(1293,823),65,GREEN,hot*ease(z,.23,.40))
                carry(c,(1293,781),offset(dest,-15,40),35,ease(z,.38,.71),GREEN,hot,8)
    for k in range(2):
        p=pos(452,row,k)
        q=pos(885,k,col)
        line(c,offset(p,-39,49),offset(p,39,49),GOLD,4,hot)
        line(c,offset(q,44,-36),offset(q,44,36),PINK,4,hot)


def wire(c,t,alpha):
    """A single rotating parametric mesh, from sphere to torus.

    The outside of a spindle torus limits to a sphere at R=0. Constrain the
    tube angle so its radius never goes negative as the hole opens up.
    """
    if alpha<=0:
        return
    opening=ease(t,.738,.847)
    R=378*opening
    r=mix(357,142,opening)
    lat_max=np.arccos(-min(1,R/r))
    tilt=.40+.32*ease(t,.717,.906)-.165*ease(t,.91,1)
    theta=.29+5.6*(t-.66)
    ct,st=cos(tilt),sin(tilt)

    def project_mesh(u,v):
        radius=R+r*np.cos(v)
        x,y=radius*np.cos(u+theta),radius*np.sin(u+theta)
        z=r*np.sin(v)
        h=y*st+z*ct
        depth=y*ct-z*st
        mag=2020/(2020-depth)
        # A rear-facing normal is attenuated independently of its depth.
        normal=np.cos(v)*np.sin(u+theta)*ct-np.sin(v)*st
        strength=np.clip(.46+depth/1550+.48*normal,.095,1)
        return np.column_stack((960+x*mag,566-h*mag,strength))

    def trace(points,col,w,a=1):
        for j in range(0,len(points)-1,5):
            strength=points[j+2,2]
            path(c,points[j:j+6,:2].tolist(),col,w*(.63+.49*strength),
                 alpha*a*strength)
    # Emissive bands on the near side of the plasma. Unlike a projected
    # disk, the bands leave the central aperture unlit as the torus opens.
    if opening:
        us=np.linspace(0,2*pi,61)
        core=project_mesh(us,np.zeros_like(us))
        for k in range(0,60,2):
            p=core[k]
            glow(c,p[:2],154,TEAL,.090*opening*alpha*p[2],.75)
    theta_range=np.linspace(0,2*pi,121)
    lat=np.linspace(-lat_max,lat_max,81)
    for k in range(-11,12):
        v=k*lat_max/12
        trace(project_mesh(theta_range,v),GOLD if not k else BLUE,4 if not k else 2.8)
    for u in theta_range[:-1:4]:
        trace(project_mesh(u,lat),BLUE,2.8)
    if t>.814:
        for k,col in enumerate([GOLD,PINK,TEAL]):
            v=ease(t,.814+.009*k,.943+.009*k)
            u=np.linspace(0,4*pi*v,301)
            pts=project_mesh(u,2.5*u+k*2*pi/3+5*t)
            trace(pts,col,5,ease(v,0,.01))
            dot(c,pts[-1,:2],col,9,alpha*ease(v,0,.01)*(.42+.58*pts[-1,2]))
            if v>.24:
                # Six travelling charges and their fading wakes, occluded
                # by the back half of the projected field.
                u=(np.arange(6)*2*pi/3+39*t)%(4*pi)
                q=u[u<v*4*pi]
                for l in range(5,-1,-1):
                    angle=q-.019*l
                    probes=project_mesh(angle,2.5*angle+k*2*pi/3+5*t)
                    for x,y,lum in probes:
                        dot(c,(x,y),WHITE if not l else col,6-l*.85,
                            alpha*lum*ease(v,.24,.35)*(1-l/6),False)


def applications(c,t):
    a=gate(t,0,.068,.413,.46)
    if a:
        p=lambda x,y:(531+342*x,546-342*y)
        line(c,p(-1.35,0),p(1.35,0),FAINT,3,a)
        line(c,p(0,-1.35),p(0,1.35),FAINT,3,a)
        path(c,[p(cos(k*pi/120),sin(k*pi/120)) for k in range(241)],BLUE,6,a,ease(t,.016,.15))
        tex(c,"x^2+y^2=1",(1427,396),77,WHITE,a)
        # A rational slope through (-1, 0) gives a second rational point.
        z=ease(t,.095,.223)
        m=z/2
        x,y=(1-m*m)/(1+m*m),2*m/(1+m*m)
        q=p(x,y)
        chord=gate(t,.08,.116,.216,.26)
        line(c,p(-1,0),q,GREY,3,chord,[11,9])
        dot(c,p(-1,0),GREY,9,chord)
        tri=a*ease(t,.164,.22)
        paint(c,GOLD,.085*tri)
        c.move_to(*p(0,0))
        c.line_to(*p(x,0))
        c.line_to(*q)
        c.fill()
        path(c,[p(0,0),p(x,0),q],GOLD,4,tri)
        path(c,[p(x-.07,0),p(x-.07,.07),p(x,.07)],GOLD,3,tri)
        line(c,p(0,0),q,WHITE,4,tri)
        dot(c,q,GOLD,13,a*ease(t,.094,.127))
        b=a*gate(t,.207,.251,.303,.334)
        tex(c,r"\frac{3}{5}",offset(p(.3,0),0,69),61,GOLD,b)
        tex(c,r"\frac{4}{5}",offset(p(.6,.29),55,0),61,GOLD,b)
        tex(c,r"\left(\frac{3}{5}\right)^2+\left(\frac{4}{5}\right)^2=1",
            (1427,649),65,GOLD,a*ease(t,.264,.301))
        # Copy the right triangle around the unit circle. The reflected
        # triangles exchange their short and long sides at each step.
        corners=[(3,4),(4,3),(4,-3),(3,-4),(-3,-4),(-4,-3),(-4,3),(-3,4)]
        for j,(u,v) in enumerate(corners):
            f=a*gate(t,.306+.011*j,.324+.011*j,.424,.455)
            p0,p1=p(u/5,v/5),p(u/5,0) if j%2==0 else p(0,v/5)
            poly(c,[p(0,0),p1,p0],TEAL,.05*f)
            line(c,p(0,0),p0,TEAL,2,.65*f)
            line(c,p1,p0,TEAL,2,.5*f,[6,6])
            w,z=corners[(j+1)%8]
            line(c,p0,p(w/5,z/5),TEAL,2.2,.69*f)
        # Symmetry gives seven other rational points for free.
        for j,(i,k) in enumerate([(4,3),(4,-3),(3,-4),(-3,-4),(-4,-3),(-4,3),(-3,4)]):
            step=.309+.012*j
            pt=p(i/5,k/5)
            dot(c,pt,TEAL,10,a*ease(t,step,step+.018))
            pulse(c,pt,ease(t,step+.006,step+.035),TEAL,a)
    if .455<t<.718:
        product(c,t,gate(t,.455,.478,.676,.716))
    wire(c,t,gate(t,.712,.749,.967,1))


def roots(c,t):
    """Keep one pair of axes while changing the polynomial being tested."""
    axes=gate(t,0,.068,.926,1)
    z=ease(t,.273,.376)
    sy=mix(137,72,z)
    ox,oy=509,mix(600,478,z)
    g=lambda x,y:(ox+242*x,oy-sy*y)
    line(c,(73,oy),(944,oy),FAINT,3,axes)
    line(c,(ox,103),(ox,973),FAINT,3,axes)
    for x in (-1,-.5,.5,1):
        line(c,g(x,-8/sy),g(x,8/sy),FAINT,3,axes)
    f=lambda x:(2*x-1)*(x*x+1)
    with clip(c,73,103,871,870):
        path(c,[g(x,mix(x*x-1,f(x),z)) for x in np.linspace(-1.88,1.88,309)],
             BLUE,6,axes,ease(t,0,.107))
    a=gate(t,0,.061,.25,.286)
    if a:
        tex(c,"ax^2+bx+c=0",(1408,355),67,WHITE,a)
        tex(c,r"x=\frac{-b\pm\sqrt{b^2-4ac}}{2a}",(1408,612),65,WHITE,
            a*ease(t,.104,.167))
        for j in [-1,1]:
            p=g(j,0)
            # Trace each branch down to its intersection. The horizontal
            # slice leaves two tracks that land on exactly the same axis.
            u=ease(t,.069,.169)
            qx=sqrt(1+2.26*(1-u))
            h=gate(t,.073,.099,.17,.235)
            point=g(j*qx,2.26*(1-u))
            dot(c,point,GOLD,10,h)
            line(c,point,g(0,2.26*(1-u)),GOLD,3,.65*h,[8,8])
            start=.169+.022*j
            dot(c,p,GOLD,13,a*ease(t,start,start+.026))
            pulse(c,p,ease(t,start+.014,start+.06),GOLD,a)
            tex(c,str(j),offset(p,-26*j,-55),47,GOLD,a*ease(t,start+.01,start+.043))
    b=gate(t,.285,.348,.926,1)
    if b<=0:
        return
    # Measure the actual glyphs. The numerator must divide -1, and the
    # denominator must divide 2. Follow each coefficient to the fraction.
    center=1408
    width,_=tex(c,r"2x^3-x^2+2x-1=0",(center,205),64,WHITE,b)
    mark=gate(t,.349,.394,.587,.624)
    leads=(center-width/2+15,257)
    rhs=tex(c,r"1=0",(0,0),64,a=0)[0]
    constant=(center+width/2-rhs-22,257)
    for pt,width,col in [(leads,19,PINK),(constant,49,GOLD)]:
        line(c,offset(pt,-width,0),offset(pt,width,0),col,4,mark)
    left,right=(1232,371),(1584,371)
    tex(c,r"q\mid 2",left,53,PINK,mark*ease(t,.381,.425))
    tex(c,r"p\mid -1",right,53,GOLD,mark*ease(t,.381,.425))
    for pt,dest,col in [(leads,left,PINK),(constant,right,GOLD)]:
        carry(c,offset(pt,0,4),offset(dest,0,-41),0,ease(t,.36,.409),col,mark,7)
    frac=(center,372)
    tex(c,r"\frac{p}{q}",frac,57,WHITE,mark*ease(t,.397,.444))
    nums=[(-1,"-1"),(-.5,r"-\frac{1}{2}"),(1,"1"),(.5,r"\frac{1}{2}")]
    # An initially dark set of four test positions is printed directly
    # on the number line. Each algebraic candidate travels to its own mark.
    for j,(x,s) in enumerate(nums):
        q=(center+176*(j-1.5),556)
        enter=b*ease(t,.437+.025*j,.488+.025*j)
        u=clamp((t-.562-.071*j)/.071)
        verdict=ease(u,.64,.86)
        col=(GREEN if j==3 else RED) if verdict>.5 else GOLD
        tex(c,s,q,58,col,enter)
        p=g(x,0)
        ring(c,p,9,GOLD,2.5,enter*(1-verdict))
        if not u:
            continue
        flight=ease(u,0,.22)
        if j<3 and flight<1:
            carry(c,offset(q,-27,-46),p,93,flight,GOLD,enter,7.3)
        if j<3:
            # Draw the full signed residual, including f(-1)=-6.
            dest=g(x,f(x))
            glow=b*gate(u,0,.13,.82,1)
            v=ease(u,.19,.58)
            line(c,p,lerp(p,dest,v),RED,3.5,glow,[8,7])
            dot(c,p,GOLD,10,glow)
            dot(c,lerp(p,dest,v),RED,10,glow*v)
            dot(c,dest,RED,7,b*verdict*.55)
            # Keep the failed trials as faint signed distances. The only
            # candidate with no gap from its curve point is the last one.
            line(c,p,dest,RED,2.4,.43*verdict*b,[6,8])
            for pos in (p,dest):
                line(c,offset(pos,-11,0),offset(pos,11,0),RED,2.5,.78*verdict*b)
            line(c,offset(q,-42,51),offset(q,-42+84*verdict,51-102*verdict),RED,4,enter*verdict)
        else:
            carry(c,offset(q,-48,-55),p,126,ease(u,0,.72),GREEN,b)
            dot(c,p,GREEN,14,b*verdict)
            pulse(c,p,ease(t,.817,.902),GREEN,b)
            tex(c,r"\frac{1}{2}",offset(p,48,70),56,GREEN,b*verdict)
    tex(c,"(2x-1)(x^2+1)=0",(center,799),62,WHITE,b*ease(t,.75,.824))


def draw(c,i,t):
    (lead,anticipation,applications,roots)[i](c,t)
