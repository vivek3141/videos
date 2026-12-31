"""A point-counting experiment, analytic continuation and the order at 1.

All three real curves come from the continued L-functions in analytic_data.csv.
The Taylor coefficients are truncated, not rounded, before the ellipsis.
"""
from math import log
from pathlib import Path
from ink import *
from instruments import axle, rod
from paintings import light, gild, box, polygon, grad, BRASS, GILT
from residues import points, COLORS, EQUATIONS, window, fraction_on_axis

TABLE = np.loadtxt(Path(__file__).with_name('analytic_data.csv'),delimiter=',',skiprows=1)


def val(r,x):
    return np.interp(x,TABLE[:,0],TABLE[:,r+1])


def pulse(c,p,t,start,end,col=WHITE,r=13):
    if start<t<end:
        z=ease(t,start,end)
        ring(c,p,r+41*z,col,3.3,(1-z)*sin(pi*z)**.45)


def flight(c,u,v,z,col,a=1,bend=-86,r=12):
    def loc(t):
        x,y=lerp(u,v,t)
        return x,y+4*bend*t*(1-t)
    if 0<z<1:
        for j in range(8):
            f=z-.021*(8-j)
            if f>0:
                dot(c,loc(f),col,r*(j+2)/11,.42*a*(j+1)/8,False)
    dot(c,loc(z),col,r,a)


def rule(c,p,width,f,color=GREY,a=1):
    x,y=p
    if f>0:
        line(c,(x-width/2,y),(x-width/2+width*f,y),color,3.5,a)


def setting(c,p,r,col,a):
    """Glass counters on the abacus and on the measuring scales."""
    if a<=0:return
    x,y=p
    light(c,x,y,2.2*r,2.2*r,col,a*.25)
    field=cairo.RadialGradient(x-.36*r,y-.38*r,.08*r,x,y,r)
    for j,color in ((0,'#ffffff'),(.18,col),(.64,col),(1,'#152833')):
        field.add_color_stop_rgba(j,*rgb(color),a)
    c.arc(*p,r,0,2*pi)
    c.set_source(field)
    c.fill()
    ring(c,p,r,col,1.7,a*.9)
    dot(c,(x-.32*r,y-.34*r),WHITE,r*.19,.89*a,False)


def strip(c,x,y,w,col,a):
    if a<=0:return
    for offset,clr,power in [(4,BLACK,1),(2,col,.45),(0,col,1),(-2,WHITE,.9)]:
        line(c,(x,y+offset),(x+w,y+offset),clr,3.5,a*power)


def cabinet(c,a,flip):
    # The contact sheet actually turns about its centre as p changes.
    if a<=0:return
    sx=abs(cos(pi*flip))
    center=1455
    with layer(c,a):
        c.save()
        c.translate(center,496)
        c.scale(max(.012,sx),1)
        box(c,-362,-318,691,681,grad((-363,-284),(334,373),
            '#153544','#061523','#0c2129','#060c15'))
        for j,w in enumerate([0,8]):
            path(c,[(-362+w,-318+w),(329-w,-318+w),(329-w,363-w),
                    (-362+w,363-w),(-362+w,-318+w)],(BRASS,GILT)[j],3-j,.81)
        for x in (-344,311):
            for y in (-300,345):
                gild(c,x,y,6)
        c.restore()
        for sign in [-1,1]:
            y=496+(-322 if sign<0 else 368)
            axle(c,(1455,y),13,TEAL,pi*flip)


def prime_grid(c,n,a=1):
    side=550/(n-1)
    def at(x,y):return 1455+(x-(n-1)/2)*side,496-(y-(n-1)/2)*side
    if a:
        tex(c,rf'p={n}',(1455,78),60,GOLD,a)
        for j in range(n):
            line(c,at(j,0),at(j,n-1),FAINT,1.8,.62*a)
            line(c,at(0,j),at(n-1,j),FAINT,1.8,.62*a)
            tex(c,j,at(j,-50/side),36,GREY,a)
            tex(c,j,at(-50/side,j),36,GREY,a)
            for k in range(n):
                hit=(j,k) in points(n)
                dot(c,at(j,k),BLUE if hit else GREY,8.5 if hit else 4,a if hit else .58*a,False)
    return at


def collapse(c,t):
    from chord import View, R, PPQ, P, Q, PP
    g=View(456,495,151,78,52,1016,157,929)
    expand=ease(t,.665,.764)
    hide=ease(t,.866,.986)
    a=1-hide
    g.graph(c,a=1-.67*hide)
    tex(c,EQUATIONS[2],(506,78),56,BLUE,1-.45*hide)
    anchors=(R,PPQ)
    cols=(GREEN,PINK)
    # Replay how we got both points before throwing away their coordinates.
    ab=window(t,.023,.122,.239,.305)
    if ab:
        for q in (P,Q,PP,(-2,-1),(3,4),(-2,1),PPQ):
            dot(c,g(q),TEAL,10,ab)
    cabinet(c,a,expand)
    for n,opacity in [(5,1-expand),(7,expand)]:
        c.save()
        c.translate(1455,496)
        c.scale(max(.012,abs(cos(pi*expand))),1)
        c.translate(-1455,-496)
        at=prime_grid(c,n,a*ease(opacity,.493,1))
        c.restore()
        for j,(x,y) in enumerate(anchors):
            if n==5 and j:continue
            guide=window(t,.571,.61,.666,.707) if n==5 else window(t,.729,.761,.804,.856)
            if guide:
                target=at(x%n,y%n)
                for edge in (at(x%n,0),at(0,y%n)):
                    line(c,target,edge,cols[j] if n==7 else WHITE,3,.73*guide,[8,9])
    center5=prime_grid(c,5,0)(3,1)
    zoom=ease(t,.075,.266)
    for pt in (P,Q,(-2,-1),(3,4),PPQ):
        x,y=pt
        if zoom<1 and zoom>0:
            bend=24 if pt==(3,4) else -42
            flight(c,g(pt),prime_grid(c,5,0)(x%5,y%5),zoom,TEAL,ab,bend,9)
    r1=window(t,.297,.387,.475,.542)
    r2=window(t,.432,.501,.554,.606)
    if r1:
        g.secant(c,P,Q,.86*r1,ease(t,.29,.389))
        for q in (P,Q):dot(c,g(q),WHITE,8,r1)
    if r2:
        # 2P=(4,7) lies above this crop. Confine the moving line and
        # its markers to the same rectangle as the visible graph.
        with clip(c,g.l,g.top,g.r-g.l,g.bottom-g.top):
            g.secant(c,PP,Q,.8*r2,ease(t,.425,.494))
            for q in (PP,Q,(3,4)):dot(c,g(q),WHITE,8,r2)
        line(c,g((3,4)),lerp(g((3,4)),g(PPQ),ease(t,.481,.545)),PINK,3,r2,[8,7])
    for j,(pt,col) in enumerate(zip(anchors,cols)):
        f=ease(t,.306+.14*j,.384+.138*j)
        x,y=pt
        dot(c,g(pt),col,13,f)
        delta=(-5,-144) if j==0 else (-98,82)
        tex(c,str(pt),g.offset(pt,*delta),52,col,f)
        to7=prime_grid(c,7,0)(x%7,y%7)
        z=ease(t,.493+.061*j,.612+.046*j)
        if z>0:
            dest=lerp(center5,to7,expand)
            flight(c,g(pt),dest,z,col,a,111 if j else -138)
            pulse(c,dest,t,.6+.054*j,.72+.066*j,col)
    ring(c,center5,23,GREEN,5,window(t,.608,.651,.67,.707))
    tex(c,'(3,1)',(1455,935),54,WHITE,window(t,.572,.642,.667,.714))
    for j,(tx,label) in enumerate(((1640,'(5,1)'),(1269,'(3,3)'))):
        tex(c,label,(tx,935),49,cols[j],window(t,.708,.762,.819,.886))
    # Collect the eleven affine solutions plus the identity, in order.
    q=ease(t,.794,.945)
    if q:
        tex(c,r'\mathcal{O}',(1834,111),48,TEAL,
            window(t,.773,.819,.892,.937))
        for r in (418,506):
            strip(c,1175,r,560,BRASS,ease(t,.895,.982))
        for j,pt in enumerate(list(points(7))+[None]):
            source=prime_grid(c,7,0)(*pt) if pt else (1834,111)
            end=(1215+96*(j%6),418+88*(j//6))
            v=ease(t,.817+.006*j,.920+.006*j)
            flight(c,source,end,v,TEAL if pt else WHITE,q,0,11)
            setting(c,end,16,TEAL if pt else WHITE,ease(v,.89,1))
    tex(c,r'N_7=12',(1455,662),72,TEAL,ease(t,.944,.987))


def nine(c,z,alpha=1,phase=0):
    # The one white marker is the point at infinity.
    strip(c,446,245,1028,BRASS,alpha)
    for j in [0,1]:
        x=464+992*j
        line(c,(x,209),(x,280),BRASS,11,alpha)
        line(c,(x-2,209),(x-2,280),GILT,3,alpha)
        if alpha:
            with layer(c,alpha):
                axle(c,(x,245),21,TEAL)
    for j in range(9):
        k=0 if j<5 else 1 if j==5 else 2
        x=632+j*82+(k-1)*74*z
        y=245
        col=(BLUE,WHITE,GOLD)[k]
        land=ease(phase,.019*j,.08+.019*j)
        setting(c,(x,y-78*(1-land)),28,col,alpha*land)
    for j,(a,b,col,s) in enumerate(((0,4,BLUE,'5'),(5,5,WHITE,'1'),(6,8,GOLD,'3'))):
        x=632+41*(a+b)+(j-1)*74*z
        rule(c,(x,303),82*(b-a)+47,z,col,z*alpha)
        tex(c,s,(x,368),54,col,z*alpha)


def factor(c,t):
    z=ease(t,.273,.402)
    fade=1-ease(t,.733,.913)
    nine(c,z,fade,ease(t,.04,.294))
    q=ease(t,.294,.407)
    g=ease(t,.541,.609)
    # Register every bar to the same mathematical axis. The last frame
    # uses the exact spacing of the unbroken expression in formula().
    axis = mix(561, 541, g)
    em = 88
    fraction_on_axis(c,9,5,mix(960,583,q),axis,em,TEAL,ease(t,.193,.268)*(1-g))
    tex(c,'=',(711,axis),em,WHITE,ease(t,.385,.416)*(1-g))
    centers = [mix(a,b,g) for a,b in [(838,734),(1066,915),(1303,1142)]]
    for j,(n,col,x) in enumerate(zip((5,3,1),(BLUE,GOLD,WHITE),centers)):
        cue=(.462,.6585,.7835)[j]
        swap=ease(t,cue-.009,cue+.009)
        active=ease(t,.352+j*.024,.395+j*.024)
        # Turn the tile about its bar. Only one face is ever visible,
        # so a new exponent cannot ghost through the previous digit.
        c.save()
        c.translate(0,axis)
        c.scale(1,max(.028,abs(cos(pi*swap))))
        c.translate(0,-axis)
        if swap<.5:
            fraction_on_axis(c,n,5,x,axis,em,col,active)
        elif j==0:
            tex(c,'1',(x,axis-7),em,col,active)
        else:
            num,den = (3,'5^s') if j==1 else (5,'5^{2s}')
            fraction_on_axis(c,num,den,x,axis,em,col,active)
        c.restore()
        if j<2:
            plus=mix((952,1184)[j],(810,1020)[j],g)
            tex(c,'+',(plus,axis),em,WHITE,active)
    for x,at,col,w in [(915,.588,GOLD,98),(1142,.719,WHITE,134)]:
        rule(c,(x,654),w,ease(t,at,at+.066),col,window(t,at,at+.043,at+.094,at+.148))
    u=ease(t,.836,.916)
    tex(c,'s=1',(960,311),67,PINK,u)
    tex(c,r'1+\dfrac{3}{5}+\dfrac{5}{25}',(881,823),76,WHITE,u)
    tex(c,r'=\dfrac{9}{5}',(1157,823),76,TEAL,ease(t,.914,.983))


def formula(c,t):
    # Keep the p=5 example above its generalisation. The two product signs,
    # minus signs and equality sit on one mathematical axis.
    a=ease(t,.022,.156)
    b=ease(t,.196,.32)
    v=ease(t,.673,.85)
    end=ease(t,.850,.965)
    tex(c,r'a_p=p+1-N_p',(960,139),72,WHITE,a)
    tex(c,r'a_5=5+1-9=-3',(960,270),65,GOLD,b)
    tex(c,r'1+\dfrac{3}{5^s}+\dfrac{5}{5^{2s}}',(960,535),88,TEAL,
        1-ease(t,.27,.333))
    tex(c,r'1-\dfrac{a_p}{p^s}+\dfrac{p}{p^{2s}}',(960,553),86,BLUE,
        window(t,.331,.373,.392,.435))
    tex(c,r'\dfrac{1}{1-\frac{a_p}{p^s}+\frac{p}{p^{2s}}}',(960,570),86,BLUE,
        window(t,.434,.487,.51,.559))
    flip=window(t,.303,.36,.541,.583)
    if flip:
        # The rail rotates the input factor through half a turn while
        # its reciprocal appears on the opposite side.
        z=ease(t,.385,.53)
        for sign in [-1,1]:
            pivot=960+sign*413
            x,y=pivot,555
            ring(c,(x,y),60,BRASS,3.2,flip)
            for j in range(24):
                u=j*pi/12
                def tick(radius):return x+radius*cos(u),y+radius*sin(u)
                line(c,tick(49),tick(59),GILT,2,flip)
            angle=-pi/2+sign*z*pi
            with layer(c,flip):
                rod(c,(x,y),(x+43*cos(angle),y+43*sin(angle)),10)
                axle(c,(x,y),21,BLUE,angle)
    # Keep the product anchor separate from both pivots. The ink boxes
    # include lower limits and raised exponents. Their TeX axes all sit
    # on y=575 at 69 px/em (+31 px for lower limits, -8 for powers).
    prod=ease(t,.551,.608)
    anchor=960+100*ease(t,.59,.666)-275*v+155*end
    tex(c,r'\left(1-\dfrac{a_p}{p^s}+\dfrac{p}{p^{2s}}\right)^{-1}',
        (anchor,567),69,BLUE,prod)
    tex(c,r'\displaystyle\prod_{p\ \mathrm{good}}',
        (anchor-404,606),69,WHITE,ease(t,.58,.649))
    tex(c,r'\displaystyle\prod_{p\ \mathrm{bad}}',(anchor+400,606),69,WHITE,v)
    tex(c,r'\left(1-\dfrac{a_p}{p^s}\right)^{-1}',(anchor+683,567),69,GREY,v)
    tex(c,r'a_p\in\{-1,0,1\}',(1485,882),50,GREY,window(t,.741,.785,.851,.917))
    tex(c,'L(E,s)=',(269,575),69,TEAL,ease(t,.935,.99))
    rule(c,(234,644),222,ease(t,.935,.99),TEAL,end)
    for j,s in enumerate(('3','5','7','11','13',r'\ldots')):
        f=window(t,.565+.016*j,.616+.016*j,.69,.757)
        ring(c,(695+106*j,876),42,BRASS,2,f)
        tex(c,s,(695+106*j,876),43,WHITE,f)


@lru_cache(None)
def running():
    """Products before reciprocation, one convergent case and one at 1."""
    data=np.loadtxt(Path(__file__).with_name('residues_data.csv'),
                    delimiter=',',skiprows=1)
    # For small primes the file contains every step, recovering N_p and a_p.
    s3=1.
    prev=1
    sample=[]
    for p,_,_,value in data[:14]:
        n=round(value/prev*p)
        ap=p+1-n
        s3*=1-ap/p**3+p/p**6
        sample.append((p,s3))
        prev=value
    # Abscissa of the actual cumulative product is log X.
    product=tuple((317+1295*log(p/3)/log(1e6/3),871-0.55*y)
                  for p,_,_,y in data)
    return sample, product


def convergence(c,t):
    large=ease(t,.221,.359)
    back=ease(t,.449,.614)
    tex(c,r'L(E,s)',(960,97),73,TEAL)
    strip(c,185,323,1554,BRASS,1)
    for j in range(51):
        u=270+j*27.5
        line(c,(u,324),(u,334+6*(j%5==0)),GILT,1.9,.75)
    line(c,(820,323),(1700,323),TEAL,9,large)
    ring(c,(820,323),10,TEAL,4,large)
    for k in range(6):
        x=270+k*275
        if k%2:
            tex(c,(k+1)//2,(x,406),47,WHITE)
        else:
            fraction_on_axis(c,k+1,2,x,410,47,WHITE,1)
        line(c,(x,308),(x,338),GREY,3)
    # The threshold is halfway between 1 and 2.
    x=545+1100*large*(1-back)
    polygon(c,[(x-19,283),(x+19,283),(x+9,304),(x-9,304)],BRASS)
    axle(c,(x,323),21,GOLD,x/96)
    tex(c,'s',(x,245),55,GOLD)
    tex(c,r's>\dfrac{3}{2}',(1209,174),49,TEAL,large*(1-back))
    pulse(c,(545,323),t,.061,.185,GOLD)
    pulse(c,(545,323),t,.588,.724,GOLD)
    samples,path1=running()
    show=window(t,.166,.297,.479,.603)
    if show>0:
        tex(c,r'1-\dfrac{a_p}{p^3}+\dfrac{p}{p^{6}}',(962,578),65,WHITE,show)
        # The differences decay on both sides of 1.
        rule(c,(959,827),1410,1,GREY,.8*show)
        for j, (p,f) in enumerate(samples[:9]):
            x=326+j*157
            y=827-1330*(f/(samples[j-1][1] if j else 1)-1)
            a=ease(t,.259+.021*j,.301+.021*j)*show
            line(c,(x,827),(x,mix(827,y,a)),TEAL,4,a)
            setting(c,(x,mix(827,y,a)),9,TEAL,a)
            tex(c,int(p),(x,941),41,GREY,a)
        tex(c,'1',(201,828),44,GREY,show)
        tex(c,'p',(202,941),43,GOLD,show)
    reveal=ease(t,.571,.716)
    if reveal>0:
        tex(c,r'\displaystyle\prod_{p\leq X,\ \mathrm{good}}\frac{N_p}{p}',
            (562,599),59,BLUE,reveal)
        line(c,(317,880),(1640,880),FAINT,3,reveal)
        line(c,(317,880),(317,532),FAINT,3,reveal)
        for j in range(1,7):
            x=317+1295*log((10**j)/3)/log(1e6/3)
            tex(c,rf'10^{j}',(x,939),42,GREY,reveal)
        tex(c,'X',(1710,886),47,GREY,reveal)
        f=ease(t,.697,.96)
        # Slide along the shape measured in log X, including the small drops.
        path(c,path1,PINK,4,reveal,f)
        k=f*(len(path1)-1)
        pt=lerp(path1[int(k)],path1[min(int(k)+1,len(path1)-1)],k%1)
        line(c,pt,(pt[0],880),PINK,2.6,.54*reveal,[6,6])
        setting(c,pt,11,PINK,reveal)


def geometric(c,t):
    plus=window(t,.102,.194,.283,.333)
    minus=window(t,.294,.345,.591,.664)
    formula=ease(t,.649,.736)
    extend=ease(t,.804,.93)
    tex(c,r'1+x+x^2+x^3+\cdots',(960,103),71,WHITE)
    pt=lambda x,y:(684+232*x,673-127*y)
    axis=ease(t,.036,.146)
    with clip(c,69,204,946,757):
        line(c,pt(-2.72,0),pt(1.44,0),FAINT,3,axis)
        line(c,pt(0,-3),pt(0,4),FAINT,3,axis)
        path(c,[pt(x,1/(1-x)) for x in np.linspace(-1,.76,210)],TEAL,6,
             axis,ease(t,.066,.197))
        path(c,[pt(x,1/(1-x)) for x in np.linspace(-1,-2.52,175)],TEAL,6,1,extend)
        for x in [-1,1]:
            line(c,pt(x,-2),pt(x,-.79),GREY,2,formula,[9,10])
            line(c,pt(x,-.14),pt(x,3.38),GREY,2,formula,[9,10])
        if plus:
            line(c,pt(.5,0),pt(.5,2),GOLD,3,plus,[8,8])
            dot(c,pt(.5,2),GOLD,12,plus)
    tex(c,r'\dfrac{1}{2}',pt(.5,-.53),43,GOLD,plus)
    for x in [-2,-1,1]:
        tex(c,str(x),pt(x,-.45),45,WHITE,ease(t,.287,.333) if x==-2 else formula)
    tex(c,r'x=\dfrac{1}{2}',(1440,295),69,GOLD,plus)
    tex(c,r'1+\dfrac{1}{2}+\dfrac{1}{4}+\cdots=2',(1440,513),65,GOLD,plus)
    if plus:
        # Stack lengths 1, 1/2, 1/4, ... until they reach exactly 2.
        for k in range(8):
            a0=1130+618*(1-2**(-k))
            a1=1130+618*(1-2**(-k-1))
            f=ease(t,.124+.018*k,.184+.018*k)
            col=GOLD if k%2==0 else TEAL
            if f>0:
                # Each new tile spans half the unoccupied interval.
                yy=738-92*(1-f)
                ww=a1-a0
                polygon(c,[(a0,yy),(a1,yy),(a1+12,yy-19),(a0+12,yy-19)],col,.89*f*plus)
                box(c,a0,yy,ww,17,col,.52*f*plus)
                line(c,(a0,yy),(a1,yy),WHITE,2.4,f*plus)
                line(c,(a1,yy-1),(a1,yy+17),BLACK,2,f*plus)
        for x,num in [(1130,'0'),(1439,'1'),(1748,'2')]:
            line(c,(x,705),(x,769),GREY,3,plus)
            tex(c,num,(x,824),44,GREY,plus)
    tex(c,'x=-2',(1450,284),69,PINK,ease(t,.291,.334))
    tex(c,'1-2+4-8+16-32+\\cdots',(1450,442),54,PINK,minus)
    if minus:
        vals=(1,-1,3,-5,11,-21,43,-85)
        for j,n in enumerate(vals):
            x=1137+j*86
            y=703-2.8*n
            f=ease(t,.329+.032*j,.365+.032*j)
            box(c,x-13,min(703,y),26,abs(703-y),PINK,.20*minus*f)
        line(c,(1090,703),(1784,703),FAINT,3,minus)
        for j,n in enumerate(vals):
            x=1137+j*86
            y=703-2.8*n
            f=ease(t,.329+.032*j,.365+.032*j)
            if j:
                pt0=(x-86,703-2.8*vals[j-1])
                line(c,pt0,lerp(pt0,(x,y),f),PINK,4,minus*f)
            dot(c,(x,y),PINK,8.5,minus*f)
            tex(c,n,(x,y-60*(1 if n>0 else -1)),36,WHITE,minus*f)
    tex(c,r'\dfrac{1}{1-x}',(1440,545),82,WHITE,formula)
    tex(c,'|x|<1',(683,900),48,TEAL,formula*(1-extend))
    tex(c,r'\dfrac{1}{1-(-2)}=\dfrac{1}{3}',(1440,836),73,TEAL,extend)
    line(c,pt(-2,0),pt(-2,1/3),GREY,3,extend)
    dot(c,pt(-2,1/3),TEAL,12,ease(t,.881,.936))
    pulse(c,pt(-2,1/3),t,.906,1,TEAL)


def complex_field(c,centers,unit,pole,y,alpha):
    """Contours of 1/(1-z), shared verbatim by all three expansions.

    Circles about the pole give constant modulus, rays constant phase.
    The clip is a union so the pattern never doubles in an overlap.
    """
    if not centers:return
    with clip(c,0,0,1920,1080):
        for cx,cy,r in centers:
            c.new_sub_path()
            c.arc(cx,cy,r,0,2*pi)
        c.clip()
        for i in range(1,23):
            ring(c,(pole,y),unit*i/6,GILT,1.6 if i%3 else 2.4,.25*alpha)
        for i in range(-14,15):
            theta=i*pi/28
            end=(pole-unit*4*cos(theta),y-unit*4*sin(theta))
            line(c,(pole,y),end,'#85c9cf',1.8,.22*alpha)
        for i in range(-7,8):
            for j in (1,2,3,4,5,6):
                theta=i*pi/14
                x0=pole-unit*.5*j*cos(theta)
                y0=y-unit*.5*j*sin(theta)
                if abs(y-y0)>42:
                    dot(c,(x0,y0),GILT,3.2,.76*alpha,False)


def continuation(c,t):
    # D0 is the disk of convergence of the original series. D1 and D2
    # show smaller subdisks of the new series, avoiding the pole at 1.
    a=ease(t,.013,.12)
    l=ease(t,.246,.362)
    x,y=1256,536
    unit=380
    tex(c,r'\dfrac{1}{1-x}',(1646,153),69,TEAL,1-ease(t,.632,.728))
    line(c,(120,y),(1775,y),FAINT,3,a)
    line(c,(x,100),(x,963),FAINT,3,a*l)
    for k in [-2,-1,0,1]:
        tex(c,str(k),(x+unit*k,y+66),48,WHITE,a)
    dot(c,(x+unit,y),RED,11,a)
    dot(c,(x-2*unit,y),TEAL,11,a)
    tex(c,r'\dfrac{1}{3}',(x-2*unit,y-85),53,TEAL,a)
    mid=ease(t,.407,.512)
    ends=ease(t,.636,.739)
    centers=[]
    lenses=((0,1,l,TEAL),(-.72,.935,mid,BLUE),(-1.43,.84,ends,PURPLE))
    complex_field(c,[(x+unit*k,y,r*z*unit) for k,r,z,col in lenses if z>0],
                  unit,x+unit,y,l)
    for j,(k,r,z,col) in enumerate(lenses):
        if z<=0:continue
        cx=x+unit*k
        centers.append((cx,y))
        rr=r*z*unit
        dot(c,(cx,y),col,rr,.11,False)
        ring(c,(cx,y),rr,col,4,.94)
        ring(c,(cx,y),rr+6,col,1.5,.44*z)
        for k0 in range(0,96,2):
            theta=k0*pi/48
            pos=lambda r:(cx+r*cos(theta),y+r*sin(theta))
            line(c,pos(rr),pos(rr-(13 if not k0%8 else 8)),col,2.1,.68*z)
        dot(c,(cx,y),col,9,z)
        if j:
            before=centers[-2]
            f=mid if j==1 else ends
            flight(c,before,(cx,y),f,col,1,-94,9)
            arc=window(t,.522,.552,.631,.684) if j==1 else window(t,.71,.733,.763,.792)
            if arc:
                # A shared patch on the two disks is picked out by matched dots.
                with clip(c,0,0,1920,1080):
                    c.arc(*before,(1 if j==1 else .935)*unit,0,2*pi)
                    c.clip()
                    c.arc(cx,y,rr,0,2*pi)
                    c.clip()
                    paint(c,GOLD,.144*arc)
                    c.paint()
                    # A single travelling glint crosses the shared chart.
                    phase=ease(t,.518,.675) if j==1 else ease(t,.703,.785)
                    theta=(phase-.5)*.96
                    radius=x+unit-(cx+before[0])/2
                    contact=(x+unit-radius*cos(theta),y+radius*sin(theta))
                    light(c,*contact,106,106,GOLD,.40*arc)
                    dot(c,contact,GOLD,9,arc)
    ux=window(t,.386,.451,.628,.705)
    tex(c,r'x-x_0',(388,242),60,BLUE,ux)
    arrow(c,(511,261),(x-.72*unit-27,y-21),BLUE,3,ux,14)
    f=ease(t,.764,.864)
    if f>0:
        paint(c,BLACK,f)
        c.paint()
        tex(c,'L(E,s)',(960,303),93,TEAL,f)
        line(c,(265,582),(1658,582),FAINT,3,f)
        line(c,(1144,582),(1618,582),TEAL,9,f)
        z=ease(t,.814,.975)
        line(c,(1144,582),(1144-829*z,582),BLUE,8,f)
        tex(c,r'\dfrac{3}{2}',(1144,674),61,WHITE,f)
        tex(c,'1',(778,674),61,WHITE,f)
        dot(c,(778,582),GOLD,14,ease(t,.888,.93))
        pulse(c,(778,582),t,.904,1,GOLD)


def chart(c,r,x,y,scl=1,zoom=1,reveal=1,a=1,center=0,labels=1,
          yscale=1,left_inset=0):
    col=COLORS[r]
    xy=lambda s,z:(x+scl*zoom*327*(s-1),y-scl*zoom*335*z*yscale)
    w=268*scl
    top=min(328*scl,y-228)
    bottom=144*scl
    if a<=0:return xy
    with clip(c,x-w+left_inset,y-top,w*2-left_inset,top+bottom):
        line(c,(x-w,y),(x+w,y),GREY,2.5,.75*a)
        line(c,(x,y-top),(x,y+bottom),GREY,2,.73*a,[6,9])
        for j in (-2,-1,1,2):
            u=x+327*scl*zoom*.25*j
            line(c,(u,y-7),(u,y+7),FAINT,2,a)
        ss=np.linspace(1-.84/zoom,1+.84/zoom,241)
        pts=[xy(s,z) for s,z in zip(ss,val(r,ss))]
        path(c,pts,col,6,a,reveal)
        if 0<reveal<1:
            ix=reveal*(len(pts)-1)
            dot(c,lerp(pts[int(ix)],pts[int(ix)+1],ix%1),col,8,a)
        base=xy(1,val(r,1))
        if center:
            if r==0:line(c,(x,y),base,col,4,center*a)
            dot(c,base,WHITE,10,center*a)
    tex(c,'1',(x+24,y+52),42,GREY,a*labels)
    tex(c,'s',(x+w+22,y-6),40,GREY,a*labels)
    return xy


def triples(c,t):
    # All three vertical rulers travel together to the same abscissa.
    u=ease(t,.238,.495)
    for r in range(3):
        x=339+610*r
        col=COLORS[r]
        visible=ease(t,.01+r*.052,.12+r*.052)
        read=ease(t,.396+.17*r,.51+.17*r)
        tex(c,EQUATIONS[r],(x,138),55,col,visible)
        xy=chart(c,r,x,606,.973,1,ease(t,.009+.047*r,.254+.047*r),visible,read)
        s=.26+.74*u
        v=val(r,s)
        loc=xy(s,v)
        pos=xy(s,0)
        f=window(t,.26,.349,.51,.557)
        if f:
            line(c,(pos[0],291),(pos[0],724),WHITE,3,.65*f)
            polygon(c,[(pos[0]-10,273),(pos[0]+10,273),(pos[0],291)],GILT,f)
            setting(c,loc,13,col,f)
        pulse(c,loc,t,.433+r*.177,.55+r*.177,col)
        tex(c,[r'L(E,1)\approx0.66',r'L(E,1)=0',r'L(E,1)=0'][r],(x,880),55,col,read)
        if r:
            rule(c,(x,947),232,ease(t,.872,.96),col,.81)


def compare(c,t):
    # Keep the horizontal and vertical units locked across the two panels.
    slide=ease(t,.014,.158)
    leave=1-ease(t,.0,.069)
    if leave:
        chart(c,0,339,606,.973,center=1,a=leave)
        tex(c,EQUATIONS[0],(339,138),55,TEAL,leave)
        tex(c,r'L(E,1)\approx0.66',(339,880),55,TEAL,leave)
    z=1+2.6*ease(t,.097,.302)
    for r in (1,2):
        x=mix(339+610*r,(554,1468)[r-1],slide)
        y=mix(606,546,slide)
        col=COLORS[r]
        size=mix(.973,1.37,slide)
        tex(c,EQUATIONS[r],(x,138),55,col)
        # Local curvature is visible at this scale, without altering the
        # aspect ratio or changing the vertical unit of the right panel.
        xy=chart(c,r,x,y,size,z,center=1,labels=1-ease(t,.281,.39),
                 left_inset=134*ease(t,.195,.337))
        tex(c,r'L(E,1)=0',(x,880),55,col,leave)
        slope=.703357 if r==1 else 0
        tan=window(t,.099+.107*(r-1),.186+.116*(r-1),.34,.414)
        if tan:
            a,b=xy(.835,-.165*slope),xy(1.165,.165*slope)
            line(c,a,b,WHITE,3.8,tan,[9,8])
            pulse(c,(x,y),t,.161+.119*(r-1),.293+.118*(r-1),col)
        h=mix(.189,.135,ease(t,.702,.891))
        H=val(r,1+h)
        h2=val(r,1+h/2)
        ratio=h2/H
        on=ease(t,.302+.043*(r-1),.427+.026*(r-1))
        half=ease(t,.423+.105*(r-1),.572+.112*(r-1))
        if on>0:
            A=xy(1+h,H)
            B=xy(1+h/2,h2)
            line(c,(A[0],y),A,col,5,on)
            line(c,(x,A[1]),A,col,2.4,on*.71,[7,8])
            dot(c,A,col,10,on)
            # Moving measurement point remains on the actual function.
            pos=h*(1-half*.5)
            mid=xy(1+pos,val(r,1+pos))
            line(c,(mid[0],y),mid,WHITE,4,half)
            line(c,(x,mid[1]),mid,WHITE,2,half*.72,[6,8])
            dot(c,mid,WHITE,9,half)
            for j,(pt,a) in enumerate(((A,on),(B,half))):
                ty=y+53+j*52
                line(c,(x,ty),(pt[0],ty),col if not j else WHITE,3,a)
                for xx in (x,pt[0]):line(c,(xx,ty-8),(xx,ty+8),WHITE,2.5,a)
                tex(c,'h' if j==0 else r'h/2',(pt[0]+53,ty),41,col if not j else WHITE,a)
            # Copy the observed heights to common rulers to the left.
            for j,(pt,f) in enumerate(((A,on),(B,half))):
                base=(x-440+121*j,y-47)
                top=(base[0],base[1]-(260 if j==0 else 260*ratio))
                height=lerp(base,top,f)
                line(c,base,height,col if j==0 else WHITE,16,f)
                line(c,(base[0]-21,base[1]),(base[0]-21,base[1]-260),BRASS,2.6,f)
                line(c,(base[0]+21,base[1]),(base[0]+21,base[1]-260),BRASS,2.6,f)
                strip(c,height[0]-24,height[1],48,BRASS,f)
                for k in range(5):
                    yy=base[1]-65*k
                    line(c,(base[0]-17,yy),(base[0]+17,yy),GREY,2,.65*f)
                tex(c,'h' if j==0 else r'h/2',(base[0],base[1]+49),41,
                    col if j==0 else WHITE,f)
                if 0<f<1:
                    loc=lerp(pt,top,f)
                    dot(c,loc,col if j==0 else WHITE,7,sin(pi*f))
            tex(c,r'\approx\,\dfrac{1}{2}' if r==1 else r'\approx\,\dfrac{1}{4}',
                (x-379,761),65,col,ease(t,.517+.127*(r-1),.624+.127*(r-1)))
            tex(c,r'L(E,1+h)\ \sim\ '+(r'0.703\ldots\,h' if r==1 else r'1.597\ldots\,h^2'),
                (x,956),51,col,ease(t,.801,.947))


def expansion(c,t):
    fade=1-ease(t,.004,.084)
    if fade>0:
        for j in (1,2):
            tex(c,r'L(E,1+h)\ \sim\ '+(r'0.703\ldots\,h' if j==1 else r'1.597\ldots\,h^2'),
                ((554,1468)[j-1],956),51,COLORS[j],fade)
    tex(c,'L(E,s)=',(244,167),65,WHITE,ease(t,.0,.12))
    xs=[591,950,1368]
    for j,s in enumerate(('c_0',r'+\ c_1(s-1)',r'+\ c_2(s-1)^2',r'+\cdots')):
        tex(c,s,((xs+[1722])[j],167+(7,0,-3,0)[j]),63,WHITE,ease(t,.051+.073*j,.156+.073*j))
    for j,x in enumerate(xs):
        q=ease(t,.268+.042*j,.378+.042*j)
        for start,stop in ((262,337),(479,566),(708,795)):
            end=min(stop,262+663*q)
            if end>start:
                line(c,(x,start),(x,end),FAINT,2,.72*q,[7,9])
    for r,col in enumerate(COLORS):
        y=401+229*r
        a=ease(t,.34+.063*r,.46+.063*r)
        grow=ease(t,.589+.092*r,.717+.092*r)
        tex(c,EQUATIONS[r],(279,y),49,col,a)
        scan=ease(t,.514+.089*r,.672+.09*r)
        if scan>0:
            # The search stops at the first occupied coefficient.
            location=mix(481,xs[r],scan)
            right=location+mix(55,[136,193,203][r],scan)
            left=2*location-right
            for u,sign in [(left,1),(right,-1)]:
                for v in [-1,1]:
                    path(c,[(u+22*sign,y+v*65),(u,y+v*65),(u,y+v*43)],
                         col,3.3,.77*sin(pi*scan))
        for j in range(r+1):
            x=xs[j]
            if j<r:
                tex(c,'0',(x,y-4),51,GREY,a*(1-.55*grow))
            else:
                expr=[r'0.655\ldots',r'0.703\ldots\,(s-1)',r'1.597\ldots\,(s-1)^2'][j]
                tex(c,expr,(x,y+(-4,0,-2)[j]),49,col,a)
                w=[88,169,180][j]
                rule(c,(x,y+54),w*2,grow,col)
                tex(c,r'+\cdots',(x+w+63,y),42,GREY,a)
                if 0<grow<1:
                    dot(c,(x-w+2*w*grow,y+54),col,7,sin(pi*grow))
        tex(c,rf'r={r}',(1778,y),60,col,grow)
        pulse(c,(1778,y),t,.709+.09*r,.814+.09*r,col,62)


def rank_picture(c,t):
    a=ease(t,.0,.159)
    tex(c,r'\mathrm{rank}\ E(\mathbb{Q})',(533,154),70,BLUE,a)
    tex(c,r'=',(960,154),70,WHITE,a)
    tex(c,r'\mathrm{ord}_{s=1}\ L(E,s)',(1408,154),70,PINK,a)
    x0,y0=513,589
    b=ease(t,.15,.321)
    xy=lambda x,y:(x0+x*84,y0-y*84)
    p=ease(t,.296,.449)
    q=ease(t,.432,.627)
    for i in range(-4,5):
        line(c,xy(i,-3*q),xy(i,3*q),FAINT,2,.70*q)
    for j in range(-3,4):
        alpha=ease(q,.198*abs(j),.198*abs(j)+.33) if j else p
        line(c,xy(-4*p,j),xy(4*p,j),FAINT,2,.74*alpha)
        for i in range(-4,5):
            z=ease(t,.274+.035*abs(i)+.056*abs(j),.375+.035*abs(i)+.056*abs(j))
            dot(c,xy(i,j),GREY,6,.83*z,False)
    for u,v,col,s,offset in [(1,0,GOLD,'P',(37,42)),(0,1,PINK,'Q',(-39,-42))]:
        dst=xy(u,v)
        z=ease(t,.345+.115*v,.438+.115*v)
        arrow(c,xy(0,0),lerp(xy(0,0),dst,z),col,6,z,22)
        tex(c,s,(dst[0]+offset[0],dst[1]+offset[1]),46,col,z)
        pulse(c,dst,t,.433+.107*v,.53+.107*v,col)
    # A prospective third generator lives on the grid we already had.
    h=window(t,.557,.638,.756,.874)
    if h:
        pos=(xy(0,0),xy(2,0),xy(2,1))
        for j,(src,dst) in enumerate(zip(pos,pos[1:])):
            z=ease(t,.564+j*.059,.624+j*.062)
            line(c,src,lerp(src,dst,z),GOLD if not j else PINK,4,h*z,[6,7])
        dot(c,pos[-1],GREEN,11,h)
        tex(c,r'2P+Q',(pos[-1][0]+73,pos[-1][1]-48),43,GREEN,h)
    dot(c,xy(0,0),WHITE,9,b)
    chart(c,2,1420,713,1.29,1,ease(t,.085,.374),b,center=b)
    tex(c,'2',(515,950),79,PINK,ease(t,.521,.663))
    # The typeset quadratic is 424 px wide. Reserve its final 27 px for
    # the exponent and approach it from above the last parenthesis.
    show=ease(t,.708,.811)
    f=ease(t,.747,.955)
    end=(1623,933)
    def travel(u):
        v=ease(u,0,.844)
        return mix(515,end[0],v),mix(950,end[1],u)-126*sin(pi*u)
    if f<1:
        tex(c,r'1.597\ldots\,(s-1)',(1407,953),59,PINK,show)
        if f>0:
            for j in range(18):
                stage=f-j*.009
                if stage<=0:continue
                dot(c,travel(stage),PINK,5*(1-j/18),.75*sin(pi*f),False)
            light(c,*travel(f),102,91,PINK,.32*sin(pi*f))
        tex(c,'2',travel(f),mix(79,42,f),PINK,ease(t,.778,.803))
    else:
        # Settle into a single TeX box for the entire hold and dissolve.
        tex(c,r'1.597\ldots\,(s-1)^2',(1420,951),59,PINK,show)
    pulse(c,end,t,.939,1,PINK,20)


def coefficient(c,t):
    if t<.197:
        rank_picture(c,1)
        paint(c,BLACK,ease(t,.007,.191))
        c.paint()
    a=window(t,.19,.273,.41,.53)
    if a>0:
        tex(c,r'L(E,s)=',(593,482),76,WHITE,a)
        light(c,919,476,223,118,GOLD,.21*a)
        tex(c,r'1.597\ldots',(919,476),76,GOLD,a)
        tex(c,r'(s-1)^2+\cdots',(1289,479),76,PINK,a)
        rule(c,(919,555),268,ease(t,.213,.374),GOLD,a)
        tex(c,EQUATIONS[2],(960,278),61,BLUE,a)
    for r,col in enumerate(COLORS):
        x=339+610*r
        b=ease(t,.512+.044*r,.61+.044*r)
        chart(c,r,x,515,.93,1,b,b,center=b)
        tex(c,EQUATIONS[r],(x,118),52,col,b)
        tex(c,'L(E,1)'+(r'\ne 0' if r==0 else '=0'),(x,724),53,col,b)
        d=ease(t,.612+.087*r,.757+.087*r)
        pulse(c,(x,515-.93*335*val(r,1)),t,.608+.086*r,.761+.086*r,col)
        if r==0:
            for k in range(4):dot(c,(x+(k-1.5)*61,902),col,9,d)
        else:
            for k in range(-4,5):
                for j in range(-r+1,r):
                    n=ease(d,.1*abs(k)+.096*abs(j),.509+.088*abs(k)+.091*abs(j))
                    dot(c,(x+55*k,901+52*j),col,7.6,n)
            for side in (-1,1):arrow(c,(x+side*229,901),(x+side*273,901),col,3.5,d,14)


def draw(c,i,t):
    (collapse,factor,formula,convergence,geometric,continuation,triples,
     compare,expansion,rank_picture,coefficient)[i](c,t)
