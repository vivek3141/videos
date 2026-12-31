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



# The chart, the abstraction beside it, and a common baseline for comparing
# results. Keep these anchors even when the labels change their lengths.
LEFT, RIGHT, BASELINE = 520, 1450, 953
O, O_TEX = (139, 211), r'\mathcal{O}'


def ribbon(c,p,q,bend,t,col,a=1,r=10):
    """A copy travelling between representations has one visible trajectory."""
    if 0<t<1 and a>0:
        path(c,[orbit(p,q,bend,i/46) for i in range(47)],
             col,2.4,a*.44*sin(pi*t),t)
        carry(c,p,q,bend,t,col,a,r)


def nudge(c,pt,col,t,a=1):
    if 0<t<1:
        ring(c,pt,23+5*sin(pi*t),col,3.3,a*sin(pi*t))


def front(c,pts,v,col,w=4,a=1):
    if v<=0 or a<=0:
        return
    path(c,pts,col,w,a,v)
    if v<1:
        j=v*(len(pts)-1)
        dot(c,lerp(pts[int(j)],pts[int(j)+1],j-int(j)),col,w*.95,a)


def arch(c,p,q,h,v,col,alpha):
    if v<=0 or alpha<=0:
        return
    skip=min(.13,11/hypot(q[0]-p[0],q[1]-p[1]))
    pts=[orbit(p,q,h,skip+(1-2*skip)*v*j/30) for j in range(31)]
    path(c,pts,col,4,alpha)
    arrow(c,pts[-6],pts[-1],col,4,alpha*ease(v,.56,.91),21)
    if v<1:
        dot(c,pts[-1],col,7,alpha*(1-v*.8))


def anchored(c,x,y,expr,answer,col,a,reveal):
    """Reserve the complete width before appending the answer."""
    h=57
    lw=tex(c,expr,(0,0),h,WHITE,0)[0]
    rw=tex(c,answer,(0,0),h,col,0)[0]
    start=x-(lw+rw+87)/2
    tex(c,expr,(start,y),h,WHITE,a,'left')
    tex(c,'=',(start+lw+43,y),h,WHITE,a*reveal)
    tex(c,answer,(start+lw+87,y),h,col,a*reveal,'left')


@dataclass(frozen=True)
class Chart:
    formula: str
    A: int
    B: float
    roots: tuple
    origin: tuple
    sx: float
    sy: float

    def __call__(self, point):
        x,y=point
        return self.origin[0]+x*self.sx,self.origin[1]-y*self.sy

    @lru_cache(8)
    def branches(self):
        ends=self.roots+((980-self.origin[0])/self.sx,)
        curves=[]
        for left,right in zip(ends[::2],ends[1::2]):
            upper,lower=[],[]
            for j in range(145):
                x=mix(left,right,(1-cos(pi*j/144))/2)
                y=sqrt(max(0,x**3+self.A*x+self.B))
                upper.append(self((x,y)))
                lower.append(self((x,-y)))
            curves.append(upper[::-1]+lower[1:])
        return curves

    def show(self,c,progress=1,a=1,title=True):
        if a<=0:
            return
        if title:
            tex(c,self.formula,(LEFT,91),59,BLUE,a)
        ox,oy=self.origin
        with clip(c,71,153,902,744):
            k=a*ease(progress,0,.35)
            arrow(c,(71,oy),(971,oy),FAINT,2.7,k,14)
            arrow(c,(ox,896),(ox,154),FAINT,2.7,k,14)
            for j in range(-9,10):
                x,y=self((j,j))
                if j and 79<x<956:
                    line(c,(x,oy-7),(x,oy+7),GREY,2,k*.56)
                if j and 172<y<885:
                    line(c,(ox-7,y),(ox+7,y),GREY,2,k*.56)
            for branch in self.branches():
                front(c,branch,progress,BLUE,6.2,a)

    def sum(self,c,p,q,result,t,color=GREEN,a=1):
        """The third point appears only when the growing line reaches it."""
        if not (0<t<1) or a<=0:
            return
        x,y=p
        m=(q[1]-y)/(q[0]-x) if p!=q else (3*x*x+self.A)/(2*y)
        arrive=self(result)
        third=self((result[0],-result[1]))
        vx=lambda r:self((r,y+m*(r-x)))
        # Grow to include the three relevant abscissae, leaving breathing
        # room at the ends of the line even for horizontal chords.
        left,right=min(x,q[0],result[0]),max(x,q[0],result[0])
        pad=94/hypot(self.sx,m*self.sy)
        grow=ease(t,0,.407)
        full=a*(1-ease(t,.78,1))
        with clip(c,71,153,902,744):
            start,end=lerp(self(p),vx(left-pad),grow),lerp(self(p),vx(right+pad),grow)
            line(c,start,end,WHITE,3.65,full*.9)
            if grow<1:
                dot(c,end,WHITE,5.5,full)
                dot(c,start,WHITE,5.5,full)
            rise=ease(t,.458,.817)
            nudge(c,third,color,ease(t,.332,.619),a)
            if rise>0:
                line(c,third,lerp(third,arrive,rise),color,3.3,full,[8,7])
                ring(c,third,11,color,3,full)
                if rise>.15:
                    x0=self((result[0],0))
                    line(c,offset(x0,-13,0),offset(x0,13,0),color,4,full*.86)
            dot(c,lerp(third,arrive,rise),color,12,a*gate(t,.354,.42,.855,1))
        pulse(c,arrive,ease(t,.79,1),color,a)


E0=Chart(r"y^2=x^3-x",-1,0,(-1,0,1),(493,525),241,246)
E1=Chart(r"y^2=x^3-x+1",-1,1,(-1.324717957244746,),(395,525),165,64)
E2=Chart(r"y^2=x^3-4x+1",-4,1,(-2.114907541476756,.2541016883650524,1.860805853111703),
         (420,525),122,46)


def infinity(c,a,hot=0):
    if a>0:
        ring(c,O,12+hot*3,WHITE,4,a)
        tex(c,O_TEX,offset(O,0,52),47,WHITE,a)


def twice(c,p,u,a,col):
    if a<=0:
        return
    for sign in [-1,1]:
        q=offset(p,0,sign*334*ease(u,0,.51))
        if u>0:
            arrow(c,p,q,col,3.8,a,17)
    ribbon(c,offset(p,0,-334),O,-22,ease(u,.45,.93),col,a)
    pulse(c,O,ease(u,.89,1),col,a)


# The same graduated brass and glass appear on the torsion dial,
# the integer carriage, and later on the remainder clock.
BRASS = ('#53321E','#C47E41','#FEDE96','#FFF7D6','#BB743A','#6E411F','#FAD391')
INKGLASS = ('#163044','#0A1F2D','#112837','#203847','#0D1820')


def metal(c,p,q,stops=BRASS,a=1):
    grad=cairo.LinearGradient(*p,*q)
    for i,col in enumerate(stops):
        grad.add_color_stop_rgba(i/(len(stops)-1),*rgb(col),clamp(a))
    c.set_source(grad)


def plaque(c,points,p,q,stops=BRASS,a=1):
    if a<=0:
        return
    metal(c,p,q,stops,a)
    c.move_to(*points[0])
    for v in points[1:]:
        c.line_to(*v)
    c.close_path()
    c.fill()


@lru_cache(50)
def jewel_glass(col):
    g=cairo.RadialGradient(-.33,-.44,.05,-.19,-.19,1.25)
    for i,f in ((0,1.2),(.19,1.09),(.5,.88),(.775,.32),(.89,.52),(1,.95)):
        g.add_color_stop_rgb(i,*[clamp(k*f) for k in rgb(col)])
    return g


def jewel(c,p,col,r,a):
    if a<=0 or r<=0:return
    c.save()
    c.translate(*p)
    c.scale(r,r)
    c.arc(0,0,1,0,2*pi)
    c.set_source(jewel_glass(col))
    if a<1:
        c.clip()
        c.paint_with_alpha(a)
    else:
        c.fill()
    dot(c,(-.34,-.49),WHITE,.17,.91*a,False)
    c.restore()


def oval(c,p,w,h,thick,a,gradient=BRASS):
    c.save()
    c.translate(*p)
    metal(c,(-w,-h),(w,h),gradient,a)
    c.save()
    c.scale(w,h)
    c.arc(0,0,1,0,2*pi)
    c.restore()
    c.set_line_width(thick)
    c.stroke()
    c.restore()


def rotor(c,z,a):
    """An exact half-turn each time T is added. The two sockets are fixed."""
    if not a:return
    center=RIGHT,527
    turn=sum(ease(z,s,s+(.091 if j<2 else .077))
             for j,s in enumerate((.678,.779,.877,.964)))
    # The ellipse is a circular brass flywheel tilted away from the camera.
    def pos(f,r=1):
        return offset(center,-r*231*cos(pi*f),-r*136*sin(pi*f))
    for r,h,k in ((1.11,14,.52),(1.11,0,1),(.911,0,.76)):
        oval(c,offset(center,0,h),231*r,136*r,7 if r>1 else 3,a*k)
    for j in range(60):
        col=WHITE if j%5==0 else GOLD
        line(c,pos(j/30,1.043 if j%5==0 else 1.071),
             pos(j/30,1.088),col,2.4 if j%5==0 else 1.8,.7*a)
    for j in range(6):
        f=turn+j/3
        u,v=pos(f-.053,.12),pos(f+.053,.12)
        w,x=pos(f+.022,.909),pos(f-.022,.909)
        plaque(c,[u,v,w,x],u,v,BRASS,.55*a)
    oval(c,center,50,29,5,a)
    jewel(c,center,GOLD,18,a)
    # A travelling spot makes the periodicity visible even with no formula.
    speed=sum(sin(pi*ease(z,s,s+(.091 if j<2 else .077))) for j,s in enumerate((.678,.779,.877,.964)))
    for j in range(14):
        f=turn-.013*(14-j)*speed
        if f>0:
            dot(c,pos(f),GOLD,3+j*.56,a*.58*(j+1)*speed/14,False)
    jewel(c,pos(turn),GOLD,17,a)


def runner(c,y,x1,x2,a,broad=False):
    if a<=0 or x2<=x1:return
    half=20 if broad else 11
    plaque(c,[(x1,y-half),(x2,y-half),(x2,y+half),(x1,y+half)],
           (x1,y-half),(x1,y+half),INKGLASS,.88*a)
    for sign in [-1,1]:
        yy=y+sign*half
        plaque(c,[(x1,yy-3),(x2,yy-3),(x2,yy+3),(x1,yy+3)],
               (x1,yy-3),(x1,yy+3),BRASS,.95*a)


def integer_machine(c,z,opening,a):
    """An indexed slide rule. One click is one addition of P."""
    if opening<=0 or a<=0:return
    x,y=index(0)
    l=397*opening
    runner(c,y,x-l,x+l,a,True)
    for n in range(-4,5):
        q=index(n)
        if abs(q[0]-x)>l-23: continue
        # Bronze wells alternate with the moving glass counters.
        dot(c,q,BLACK,17,a,False)
        oval(c,q,17,17,2.2,a)
        if n<4:
            for j in range(1,6):
                u=q[0]+j*14
                if u>x+l-3:continue
                line(c,(u,y+17),(u,y+9-(j==3)*5),GREY,1.7,.68*a)
    # Move one carriage through two consecutive displacements. On the
    # return pass the carriage stops only at the even-numbered wells.
    for start,stop,keys,col in [
            (4.237,4.622,[(4.284,4.417,2),(4.417,4.525,1)],GREEN),
            (5.034,5.344,[(5.061,5.191,2),(5.192,5.287,2)],GOLD),
            (5.459,5.88,[(5.452+.071*j,5.545+.071*j,1) for j in range(4)],TEAL)]:
        u=gate(z,start,start+.046,stop-.037,stop)
        if not u:continue
        v=sum(k*ease(z,t0,t1) for t0,t1,k in keys)
        cx,cy=index(v)
        tick=a*u
        for dx in [-1,1]:
            xx=cx+27*dx
            line(c,(xx,cy-26),(xx,cy+27),col,5.2,tick)
            dot(c,(xx,cy-28),WHITE,4,tick,False)
        line(c,(cx-27,cy+27),(cx+27,cy+27),col,3,tick)
        jewel(c,(cx,cy),col,14,tick)


def weave(c,z):
    """The correspondence is a path for each *same* integer."""
    for m in range(-4,5):
        s=4.576+.034*(m+4)
        a=gate(z,s,s+.054,s+.084,s+.151)
        if a:
            p,q=position(m),index(m)
            h=(1 if m>0 else -1)*(133+11*abs(m))
            pts=[orbit(p,q,h,i/40) for i in range(41)]
            path(c,pts,TEAL,2.5,.58*a)
            carry(c,p,q,h,ease(z,s,s+.135),TEAL,a,9)


def pinboard(c,z):
    """Each observation locks a glass pin to its own pair of coordinates."""
    for n,begin in enumerate((2.126,2.389,2.518,2.66),1):
        grow=ease(z,begin-.03,begin+.09)
        a=gate(z,begin-.037,begin+.035,2.939,3.046)
        if not a:continue
        p=position(n)
        x,y=p
        u=gate(z,begin,begin+.039,begin+.091,begin+.162)
        with clip(c,73,153,899,745):
            for q in ((395,y),(x,525)):
                line(c,p,lerp(p,q,grow),GOLD,2.5,u*.8,[5,8])
            ring(c,p,20,GOLD,2.8,.54*a)
        dst=(1211,243+n*123)
        k=ease(z,begin,begin+.132)
        ribbon(c,p,dst,-74 if n%2 else 86,k,GOLD,a,10)
        if k>.73:
            jewel(c,dst,GOLD,13,ease(k,.73,1)*a)


def tilefield(c,g,xs,ys,opacity,depth=0):
    """The grid is a continuous plane. The tiles are its unit squares."""
    if opacity<=0:return
    for j in ys:
        for i in xs:
            d=.035
            corners=[g(i+d,j+d),g(i+1-d,j+d),g(i+1-d,j+1-d),g(i+d,j+1-d)]
            # A single bevel on each top edge catches the skylight.
            c.move_to(*corners[0])
            for p in corners[1:]:
                c.line_to(*p)
            c.close_path()
            paint(c,'#205065' if (i+j)%2 else '#276880',opacity*(.4+.06*(i+3)/6))
            c.fill()
            line(c,corners[2],corners[3],BLUE,1.8,.39*opacity)
            if depth:
                line(c,corners[0],corners[1],BLUE,depth,.16*opacity)


def perspective_lattice(c,z,step,cx,alpha):
    """World coordinates are the integer indices m and n. Lower the camera,
    pan and dolly out so the finite patch first unfolds, then extends."""
    reveal=gate(z,7.143,7.411,7.682,7.986)
    pull=gate(z,8.512,8.755,8.97,9.197)
    pitch=.923*reveal+1.113*pull
    turn=-.269*reveal+.364*pull
    focus=step*(1-.117*reveal-.28*pull)
    distance=1810
    def g(m,n):
        u,v=m*cos(turn)-n*sin(turn),n*cos(turn)+m*sin(turn)
        k=distance/(distance+focus*v*sin(pitch))
        return cx+focus*k*u,531-focus*k*v*cos(pitch)
    for n,start in [(1,7.204),(2,7.297),(-1,7.367),(-2,7.416)]:
        u=ease(z,start,start+.095)
        if u and alpha:
            row=n-1 if n>0 else n
            tilefield(c,g,range(-3,3),[row],alpha*u,4*reveal)
    if pull>0:
        with clip(c,55,165,1810,712):
            # Diminish the continuation with distance instead of framing it
            # at an arbitrary maximum value of either coordinate.
            def flank(i,j):
                p=g(i,j)
                u=clamp(.54*(max(0,abs(i)-3)+max(0,abs(j)-2))/6)
                inside=min((p[0]-64)/192,(1856-p[0])/192,(p[1]-178)/102,(870-p[1])/102)
                return p,alpha*ease(pull,.83*u,.47+.53*u)*(1-.77*u)*ease(inside)
            for j in range(-5,10):
                for i in range(-10,11):
                    if abs(i)<=3 and abs(j)<=2:continue
                    p,a=flank(i,j)
                    if not a:continue
                    col=GOLD if not j else PINK if not i else GREY
                    dot(c,p,col,max(3,6-.33*j),a*.78,False)
                    # Draw to both inside boundaries so the near edge and
                    # far edge are connected to the same infinite lattice.
                    for m,n in ((i-1,j),(i,j+1),(i+1,j),(i,j-1)):
                        inner=abs(m)<=3 and abs(n)<=2
                        if not inner and (m>i or n<j):continue
                        q,b=flank(m,n)
                        b=1 if inner else b
                        if not b:continue
                        line(c,p,q,BLUE,1.9,min(a,b)*.38)
    return g


def exchange(c,z,alpha):
    """Pair up the nine corresponding torsion sockets before they turn."""
    k=ease(z,.464,.549)
    if not k:return
    for i in (-1,1):
        runner(c,622+120*i*k,293,1627,alpha*k)
    for n in range(-4,5):
        x=960+n*143
        t=ease(z,.533+.009*abs(n),.653+.009*abs(n))
        if 0<t<1:
            oval(c,(x,622),44,120,2,.65*alpha*sin(pi*t))
            p=orbit((x,502),(x,742),44,t)
            q=orbit((x,742),(x,502),44,t)
            line(c,p,q,GREY,2.4,alpha*.65*sin(pi*t))
            jewel(c,(x,622),WHITE,6.8,alpha*sin(pi*t))


def fork(c,z,g):
    """Hinge the second carrier away from the first. Once open, mark
    the common pivot before the audience reads mP = nQ."""
    t=ease(z,6.299,6.488)
    a=gate(z,6.177,6.298,7.019,7.147)
    if not a:return
    x,y=g(0,0)
    for j in range(2):
        u=a*(gate(z,6.294,6.373,7.019,7.147) if j else 1)
        if not u: continue
        length=(262 if j else 365)*ease(z,6.164,6.323)
        c.save()
        c.translate(x,y)
        if j:c.rotate(-pi*t/2)
        runner(c,0,-length,length,u)
        for m in range(1,3 if j else 4):
            for side in [-1,1]:
                q=(side*m*107,0)
                if m*107>length-17:continue
                oval(c,q,16,16,2.6,u)
        c.restore()
    if t:
        # Two curved braces serve as an angle scale as the rails open.
        for sign in [-1,1]:
            pts=[(x+sign*75*cos(j*pi*t/60),y-sign*75*sin(j*pi*t/60)) for j in range(31)]
            path(c,pts,TEAL,2.5,a*.87)
        for j in range(1,9):
            if j>t*9:break
            dx,dy=cos(j*pi/18),-sin(j*pi/18)
            line(c,(x+66*dx,y+66*dy),(x+74*dx,y+74*dy),TEAL,2.7,a)
    oval(c,(x,y),21,21,5,a)


def doubled(c,p,q,b,col,alpha):
    """Lift each tracer onto the right-hand strand, then send both
    copies of this torsion point to exactly the same destination."""
    if b<=0:return
    for sign in (-1,1):
        v=0 if b==1 else 26*sign*(1-b)
        pts=[orbit(p,q,v,j/26) for j in range(27)]
        path(c,pts,col,2.3,.46*alpha,b)
        if b<1:
            jewel(c,orbit(p,q,v,b),col,9.5,alpha)
    t=ease(b,.69,1)
    ring(c,p,20,col,2.5,.72*alpha*t)


def cycle(c,z,tpoint):
    """The two legs of a single orbit connect the identity and T."""
    left,right=(RIGHT-231,527),(RIGHT+231,527)
    a=gate(z,.633,.706,1.028,1.155)
    if not a:
        return
    rotor(c,z,a)
    # The present point is O after two additions. Start by returning to T.
    for j,(p,q,col,s) in enumerate([(left,right,WHITE,O_TEX),(right,left,GOLD,'T')]):
        jewel(c,p,col,13,a)
        tex(c,s,offset(p,-91 if not j else 91,0),53,col,a)
        v=ease(z,.678+.101*j,.761+.097*j)
        f=j
        pts=[(RIGHT-231*cos(pi*(f+m/50)),527-136*sin(pi*(f+m/50))) for m in range(51)]
        path(c,pts,GOLD,3.8,a*.95,v)
        arrow(c,pts[41],pts[43],GOLD,3.5,a*ease(v,.867,1),21)
        tex(c,'+T',(RIGHT,308+438*j),48,GOLD,a*v)
    for j,start in enumerate((.678,.779,.877,.964)):
        end=start+(.091 if j<2 else .077)
        q=right if not j%2 else left
        k=ease(z,end-.024,end+.054)
        pulse(c,q,k,GOLD,a)
        pulse(c,tpoint if not j%2 else O,k,GOLD,a)
        label_alpha=gate(z,start+.022,end-.008,end+.02,end+.044)
        tex(c,str(j+3)+r'T='+(O_TEX if j%2 else 'T'),
            (RIGHT,854),52,WHITE,a*label_alpha)


def finite(c,z):
    E0.show(c,ease(z,.0,.163))
    if z<.633:
        k=gate(z,.349,.393,.456,.512)
        for col,sg in [(PINK,1),(GOLD,-1)]:
            if k:
                v=ease(z,.337,.52)
                pts=[(RIGHT-151+302*i/48,512+sg*(1-v)*121*sin(i*pi/48)) for i in range(49)]
                path(c,pts,col,3,k*.58)
                jewel(c,pts[24],col,9,k)
    tpoint=E0((1,0))
    ta=ease(z,.185,.278)
    oa=ease(z,.564,.644)
    pulse(c,tpoint,ease(z,.252,.331),GOLD)
    # Only T stays put under reflection. Approach it from two actual
    # branches, joined at all times by a vertical mirror line.
    u=ease(z,.361,.542)
    k=gate(z,.309,.363,.495,.553)
    x=1+.373*(1-u)**2
    y=sqrt(max(0,x**3-x))
    p,q=E0((x,y)),E0((x,-y))
    line(c,p,q,GREY,3,.77*k,[7,7])
    line(c,offset(tpoint,-168,0),offset(tpoint,164,0),GOLD,4,k*.51)
    for location,col in [(p,BLUE),(q,PINK)]:
        dot(c,location,col,11,k)
    tex(c,"T=(1,0)",(RIGHT,mix(518,326,ease(z,.28,.382))),64,GOLD,gate(z,.181,.274,.548,.607))
    tex(c,"-T=(1,0)",(RIGHT,699),59,PINK,gate(z,.326,.404,.459,.502))
    line(c,(RIGHT-199,512),(RIGHT+199,512),FAINT,2.5,gate(z,.316,.366,.447,.513),[7,8])
    arrow(c,(RIGHT+180,397),(RIGHT+180,397+231*ease(z,.315,.42)),PINK,3,gate(z,.309,.353,.446,.513))
    tex(c,"-T=T",(RIGHT,699),59,PINK,gate(z,.509,.535,.564,.615))
    twice(c,tpoint,ease(z,.531,.676),gate(z,.519,.558,.681,.735),WHITE)
    infinity(c,oa)
    dot(c,tpoint,GOLD,13,ta)
    tex(c,'T',offset(tpoint,-55,-52),49,GOLD,ta)
    tex(c,r'T+T=\mathcal{O}',(RIGHT,167),60,WHITE,gate(z,.569,.648,1.059,1.149))
    cycle(c,z,tpoint)
    if z<1:
        return
    # Keep each of the four inputs as a distinct object after doubling.
    # The common output is a single copy of O.
    items=[(O,WHITE,O_TEX), (E0((-1,0)),PINK,'(-1,0)'),
           (E0((0,0)),TEAL,'(0,0)'),(tpoint,GOLD,'(1,0)')]
    right=(1711,524)
    a=1-ease(z,1.899,2)
    for j,(p,col,s) in enumerate(items):
        start=(1.426,1.36,1.282,1.125)[j]
        v=ease(z,start,start+.126)
        if j in (1,2):
            dot(c,p,col,13,ease(z,start-.025,start+.034))
            pulse(c,p,ease(z,start-.01,start+.097),col)
        if j:
            when=1.481+.031*j
            twice(c,p,ease(z,when,when+.171),gate(z,when-.017,when+.038,1.743,1.827),col)
        q=(1334,289+j*157)
        ribbon(c,p,q,(-1)**(j+1)*54,v,col,a)
        alpha=ease(v,.82,1)*a
        b=ease(z,1.499+.036*j,1.663+.036*j)
        if b:
            doubled(c,q,right,b,col,a)
            pulse(c,right,ease(z,1.63+j*.036,1.723+j*.036),col,a)
        jewel(c,q,col,13,alpha)
        tex(c,s,(1272,q[1]),49,col,alpha,'right')
        tick=ease(z,1.725+.036*j,1.834+.036*j)
        nudge(c,q,col,tick,a)
        nudge(c,p,col,tick,a)
    tex(c,r'\times\,2',(1535,218),55,WHITE,ease(z,1.373,1.5)*a)
    b=ease(z,1.583,1.665)*a
    ring(c,right,22,WHITE,2.3,b*.8)
    jewel(c,right,WHITE,13,b)
    tex(c,O_TEX,(1781,524),53,WHITE,b)


def shift_curve(c,u):
    """Follow the actual family y²=x³−x+B while the y intercept changes."""
    from math import acos,acosh,cosh
    s=3*sqrt(3)*u/2
    k=2/sqrt(3)
    if s<1:
        roots=tuple(sorted(k*cos((acos(-s)+j*2*pi)/3) for j in range(3)))
    else:
        roots=(-k*cosh(acosh(s)/3),)
    chart=Chart('',-1,u,roots,lerp(E0.origin,E1.origin,u),
                mix(E0.sx,E1.sx,u),mix(E0.sy,E1.sy,u))
    chart.show(c,title=False)
    a=1-ease(u,.76,1)
    d=(tex(c,E1.formula,(0,0),59,BLUE,0)[0]-tex(c,E0.formula,(0,0),59,BLUE,0)[0])/2
    if u<.672:
        tex(c,E0.formula,(LEFT-d*ease(u,0,.672),91),59,BLUE)
    else:
        # Wipe the +1 into the newly opened slot in the very same baseline.
        with clip(c,165,38,459+111*ease(u,.672,1),105):
            tex(c,E1.formula,(LEFT,91),59,BLUE)
    # Move the two simple roots up the cross-section at x=1.
    for sign in (-1,1):
        p=chart((1,sign*sqrt(u)))
        line(c,chart((1,0)),p,GREY,2.6,a,[6,7])
        dot(c,p,GOLD,13,a if sign<0 else 1)
    for root,col in ((-1,PINK),(0,TEAL)):
        dot(c,E0((root,0)),col,13,1-ease(u,0,.05))
    infinity(c,1-ease(u,0,.13))
    tex(c,'T',offset(E0((1,0)),-55,-52),49,GOLD,1-ease(u,0,.064))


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
    return RIGHT+n*84,525


def integer_line(c,v,alpha):
    middle=index(0)
    for k in [-1,1]:
        arrow(c,middle,lerp(middle,index(k*4.82),v),GREY,3,alpha,17)


def mult(n,s='P'):
    return (('-' if n<0 else '')+('' if abs(n)==1 else str(abs(n)))+s) if n else O_TEX


def table(c,z,a):
    for n,begin in enumerate((2.126,2.389,2.518,2.66),1):
        if n>1:
            u=ease(z,begin-.114,begin+.043)
            E1.sum(c,POWERS[n-1],POWERS[1],POWERS[n],u,GOLD)
            nudge(c,position(n-1),GOLD,ease(u,0,.613))
            if n>2:
                nudge(c,position(1),GOLD,ease(u,0,.613))
        appear=ease(z,begin,begin+.063)*a
        color=GOLD if n==1 else WHITE
        y=243+n*123
        tex(c,mult(n),(RIGHT-64,y),55,color,appear,'right')
        tex(c,'=',(RIGHT-8,y),55,color,appear)
        tex(c,COORDS[n],(RIGHT+53,y),55,color,appear,'left')
        pulse(c,position(n),ease(z,begin+.015,begin+.136),GOLD,a)
        # Once the initial family is visible, review the four pairings
        # without any of the labels or equations shifting sideways.
        focus=ease(z,2.755+.042*n,2.834+.042*n)
        if 0<focus<1:
            dot(c,(RIGHT-194,y),GOLD,7,sin(pi*focus))
            nudge(c,position(n),GOLD,focus,a)


def one(c,z):
    a=1-ease(z,5.939,6)
    if z<2.116:
        shift_curve(c,ease(z,2,2.116))
    else:
        E1.show(c)
    if z<3.049:
        pinboard(c,z)
        table(c,z,1-ease(z,2.974,3.049))
    demo=gate(z,4.092,4.19,4.588,4.704)
    evens=gate(z,5.035,5.171,5.621,5.762)
    if demo:
        # The tangent in the previous scene and the new chord share the
        # same reflection mechanism. Here we show the two addends first.
        for n in [2,1]:
            k=ease(z,4.031+.055*(2-n),4.197+.055*(2-n))
            for where in (position,index):
                nudge(c,where(n),GOLD,k)
        E1.sum(c,POWERS[2],POWERS[1],POWERS[3],ease(z,4.184,4.41))
        arch(c,index(0),index(2),96,ease(z,4.284,4.417),GOLD,demo)
        arch(c,index(2),index(3),63,ease(z,4.417,4.525),GREEN,demo)
    infinity(c,gate(z,3.016,3.091,5.939,6))
    weave(c,z)
    integer_machine(c,z,ease(z,3.068,3.235),a)
    integer_line(c,ease(z,3.068,3.235),a*.46)
    for n in [0,1,2,3,4,-1,-2,-3,-4]:
        j=abs(n)
        p,q=position(n),index(n)
        if n>=0:
            start=(3.094,3.239,3.324,3.411,3.491)[j]
            begin=(3.024,2.117,2.392,2.519,2.661)[j]
            strength=ease(z,begin,begin+.04)*a
        else:
            start=3.625+.042*(j-1)
            # Negative indices visibly originate at the reflection, not at O.
            src=position(j)
            v=ease(z,start-.103,start+.006)
            line(c,src,lerp(src,p,v),GOLD,2.5,.75*gate(z,start-.105,start-.051,start+.015,start+.11),[7,8])
            if 0<v<1:
                dot(c,lerp(src,p,v),GOLD,9)
            strength=ease(z,start-.009,start+.025)*a
        v=ease(z,start,start+.118)
        hot=gate(z,4.338,4.402,4.592,4.702) if n==3 else 0
        if n not in [0,1,2,3]:
            strength*=1-.85*demo
        if n%2:
            strength*=1-.824*evens
        col=WHITE if n==0 else GOLD
        neg=gate(z,3.578,3.644,3.821,3.919) if n<0 else 0
        if n:
            dot(c,p,col,12,strength)
            dot(c,p,TEAL,12,strength*neg,False)
            dot(c,p,GREEN,14,hot)
            tex(c,mult(n),offset(p,*TAG[n]),44,col,strength)
        ribbon(c,p,q,(-1 if n<0 else 1)*(73+j*13),v,col,a)
        if v>.86:
            f=ease(v,.86,1)*strength
            jewel(c,q,col,13,f)
            dot(c,q,TEAL,11,neg*f,False)
            dot(c,q,GREEN,14,hot*ease(z,4.457,4.516))
            tex(c,str(n),offset(q,0,61),43,col,f)
            pulse(c,q,ease(z,start+.104,start+.185),col,a)
            nudge(c,p,col,ease(z,start-.031,start+.124),a)
        if z<4.1:
            # Show the integer meaning of the current point as it lands.
            if n in (0,1,2,3,-1):
                until={0:3.274,1:3.355,2:3.439,3:3.594,-1:3.897}[n]
                f=gate(z,start+.044,start+.072,until-.026,until)
                tex(c,mult(n)+r'\longleftrightarrow '+str(n),(RIGHT,818),54,col,f)
        if z>=5 and n%2:
            f=gate(z,5.277,5.389,5.472,5.546)
            ring(c,q,18,PINK,3.4,f)
            ring(c,p,18,PINK,3.4,f)
    if z<3:
        return
    tex(c,r'\mathbb{Z}',(RIGHT,228),72,WHITE,gate(z,3.19,3.32,3.964,4.055))
    if demo:
        anchored(c,LEFT,BASELINE,'2P+P','3P',GREEN,demo,ease(z,4.334,4.413))
        anchored(c,RIGHT,BASELINE,'2+1','3',GREEN,demo,ease(z,4.451,4.53))
        tex(c,r'\longleftrightarrow',(975,BASELINE),56,TEAL,demo*ease(z,4.507,4.578))
        pulse(c,index(3),ease(z,4.484,4.625),GREEN)
    iso=gate(z,4.691,4.802,5.008,5.102)
    tex(c,r'E(\mathbb{Q})\cong\mathbb{Z}',(RIGHT,840),64,WHITE,iso)
    # A scan in integer order illuminates pairs simultaneously, including O.
    for n in range(-4,5):
        v=ease(z,4.576+.034*(n+4),4.712+.034*(n+4))
        nudge(c,position(n),TEAL,v)
        nudge(c,index(n),TEAL,v)
    if z<5:
        return
    for k in [-1,1]:
        for j in range(2):
            v=ease(z,5.061+j*.096,5.191+j*.096)
            arch(c,index(2*j*k),index(2*(j+1)*k),91*k,v,GOLD,evens)
            for where in (position,index):
                pulse(c,where(2*(j+1)*k),ease(z,5.162+j*.096,5.273+j*.096),GOLD,a)
    tex(c,r'2\mathbb{Z}',(RIGHT,216),61,GOLD,evens)
    # Replace one jump of size 2 by two jumps of size 1.
    v=gate(z,5.447,5.551,5.824,5.916)
    for j in range(4):
        arch(c,index(j),index(j+1),61,ease(z,5.452+.071*j,5.545+.071*j),TEAL,v)
        nudge(c,position(j+1),TEAL,ease(z,5.511+.071*j,5.631+.071*j))
    anchored(c,RIGHT,831,'P+P','2P',TEAL,gate(z,5.411,5.494,5.61,5.67),ease(z,5.548,5.608))
    tex(c,r'\mathrm{rank}=1',(RIGHT,836),62,GOLD,gate(z,5.807,5.892,5.951,6))


P,Q=(0,1),(2,1)
PP,PQ,PPQ=(4,7),(-2,-1),(3,-4)


def lattice(c,z):
    """The axis expands one component at a time, before both rows are copied."""
    zoom=ease(z,8.034,8.165)
    alpha=gate(z,6.152,6.298,9.099,9.212)
    step=mix(107,136,zoom)
    g=perspective_lattice(c,z,step,mix(RIGHT,960,zoom),alpha)
    fork(c,z,g)
    for sign in [-1,1]:
        arrow(c,g(0,0),g(sign*3.78*ease(z,6.164,6.323),0),GOLD,3.8,alpha*.77,18)
        v=gate(z,6.366,6.54,7,7.117)+ease(z,7.164,7.406)
        arrow(c,g(0,0),g(0,sign*2.69*v),PINK,3.8,alpha*.77,18)
    for n in range(-2,3):
        start={1:7.204,2:7.297,-1:7.367,-2:7.416,0:6.207}[n]
        u=ease(z,start,start+.096)
        from_n=n-(1 if n>0 else -1 if n<0 else 0)
        if n:
            line(c,g(-3.44,n),g(3.44,n),FAINT,2.7,u*alpha*.79)
        for m in range(-3,4):
            q=g(m,n)
            if n==0:
                if m:
                    line(c,g(m,-2.5),g(m,2.5),FAINT,2.7,alpha*.76*ease(z,7.405,7.499))
                f=ease(z,6.159+.042*abs(m),6.252+.044*abs(m))
                jewel(c,q,GOLD if m else WHITE,12 if m else 15,alpha*f)
                if m:
                    tex(c,mult(m),offset(q,0,54),42,GOLD,gate(z,6.213+.023*abs(m),6.348,7.117,7.207))
                    nudge(c,q,GOLD,ease(z,6.223+.033*abs(m),6.32+.04*abs(m)))
            elif m==0:
                v=gate(z,6.388+.026*abs(n),6.507+.024*abs(n),7,7.117)
                jewel(c,q,PINK,12,alpha*max(u,v))
                tex(c,mult(n,'Q'),offset(q,-65 if n<0 else 63,0),42,PINK,v)
            else:
                jewel(c,q,GREY,9,alpha*u)
            if n and 0<u<1:
                dest=g(m,mix(from_n,n,u))
                line(c,g(m,from_n),dest,PINK,3,1-u,[7,7])
                dot(c,dest,PINK,11)
            if n:
                nudge(c,q,PINK,ease(z,start+.068,start+.127))
        if n and 0<u<1:
            tex(c,'+Q' if n>0 else '-Q',g(-3.58,from_n+(n-from_n)*.5),
                40,PINK,sin(pi*u))
    ring(c,g(0,0),27,WHITE,3,gate(z,6.653,6.748,7.021,7.115))
    return g


def route(c,g,z,via_q,a):
    """Compute 2P+Q in lockstep. Both orders visit the same final cell."""
    if a<=0:
        return
    start=7.669 if via_q else 7.498
    cells=[(0,0),(0,1),(1,1),(2,1)] if via_q else [(0,0),(1,0),(2,0),(2,1)]
    hits=[Q,PQ,PPQ] if via_q else [P,PP,PPQ]
    for j in range(3):
        p0,p1=g(*cells[j]),g(*cells[j+1])
        col=PINK if cells[j][0]==cells[j+1][0] else GOLD
        when=start+j*.052
        u=ease(z,when,when+.054)
        if not u:
            continue
        arrow(c,lerp(p0,p1,.071),lerp(p0,p1,.071+.807*u),col,6,a,22)
        dot(c,lerp(p0,p1,u),col,9,a)
        if j:
            operand=Q if col==PINK else P
            E2.sum(c,hits[j-1],operand,hits[j],u,GREEN if j==2 else col,a)
        pulse(c,E2(hits[j]),ease(z,when+.04,when+.085),col,a)
        pulse(c,p1,ease(z,when+.04,when+.085),col,a)
    hit=PQ if via_q else PP
    va=gate(z,start+.086,start+.104,start+.146,start+.179)*a
    dot(c,E2(hit),GOLD,12,va)
    tex(c,'P+Q' if via_q else '2P',offset(E2(hit),17,83) if via_q else
        offset(E2(hit),-96,-8),44,GOLD,va)


def enter_two(c,z):
    """Keep the y intercept fixed as the x term changes from -x to -4x."""
    from math import acos,acosh,cosh
    u=ease(z,6,6.124)
    v=1+3*u
    k=2*sqrt(v/3)
    s=4/k**3
    if s<1:
        roots=tuple(sorted(k*cos((acos(-s)+j*2*pi)/3) for j in range(3)))
    else:
        roots=(-k*cosh(acosh(s)/3),)
    chart=Chart('',-v,1,roots,lerp(E1.origin,E2.origin,u),
                mix(E1.sx,E2.sx,u),mix(E1.sy,E2.sy,u))
    chart.show(c,title=False)
    tex(c,E1.formula,(LEFT,91),59,BLUE,1-ease(u,.03,.394))
    tex(c,E2.formula,(LEFT,91),59,BLUE,ease(u,.559,.961))
    nudge(c,chart(P),GOLD,u)


def address(c,z):
    """Color the two step counts by generator and the actual point by sum."""
    a=gate(z,7.821,7.892,8.017,8.106)
    tex(c,'(3,-4)',(LEFT,BASELINE),56,GREEN,a)
    tex(c,r'\longleftrightarrow',(974,BASELINE),54,TEAL,a)
    tex(c,'2P+Q',(RIGHT-104,BASELINE),57,GREEN,a)
    tex(c,r'\longleftrightarrow',(RIGHT+61,BASELINE),53,TEAL,a*ease(z,7.865,7.923))
    k=gate(z,7.883,7.951,8.017,8.106)
    tex(c,'(2,1)',(RIGHT+215,BASELINE),56,WHITE,k)
    for j,col in enumerate((GOLD,PINK)):
        x=RIGHT+190+51*j
        line(c,(x-14,998),(x+14,998),col,4,k)


def translated(c,g,z):
    base=g(0,0)
    first=g(2,1)
    move=ease(z,8.23,8.357)
    v=ease(z,8.291,8.369)
    w=ease(z,8.371,8.448)
    a=gate(z,8.16,8.209,8.543,8.633)
    if not a:
        return
    origin=lerp(base,first,move)
    end=lerp(g(-1,1),g(1,2),move)
    col=TEAL
    if move:
        paint(c,col,.089*a)
        c.move_to(*base)
        for p in (origin,end,g(-1,1)):
            c.line_to(*p)
        c.close_path()
        c.fill()
    arrow(c,base,first,GREEN,5,a,20)
    line(c,g(-1,1),end,GREEN,3,.7*a,[7,8])
    arrow(c,base,g(-1,1),col,5,a*(1-.64*move),19)
    arrow(c,origin,end,col,5,a,19)
    # A gold unit left and a pink unit up resolve the translated arrow.
    for p,q,t,r in [(first,g(1,1),v,GOLD),(g(1,1),g(1,2),w,PINK)]:
        arrow(c,lerp(p,q,.07),lerp(p,q,.07+.82*t),r,4.8,a*ease(t,0,.39),18)
        if 0<t<1:
            dot(c,lerp(p,q,t),r,10,a)
    dot(c,first,GREEN,13,a)
    dot(c,g(1,2),col,13,a*w)
    pulse(c,g(1,2),ease(z,8.429,8.563),col)
    tex(c,'(2,1)',offset(first,83,59),47,GREEN,a)
    tex(c,'(-1,1)',offset(g(-1,1),-78,-56),47,col,a)
    tex(c,'(1,2)',offset(g(1,2),83,-57),47,col,a*w)


def two(c,z):
    left=1-ease(z,8.001,8.117)
    if z<6.124:
        enter_two(c,z)
    elif left:
        E2.show(c,a=left)
    if left:
        pa=ease(z,6.061,6.142)*left
        qa=ease(z,6.11,6.191)*left
        dot(c,E2(P),GOLD,13,pa)
        tex(c,'P',offset(E2(P),37,-68),49,GOLD,pa)
        dot(c,E2(Q),PINK,13,qa)
        tex(c,'Q',offset(E2(Q),-65,-51),49,PINK,qa*(1-.89*gate(z,7.703,7.741,7.835,7.87)))
        infinity(c,gate(z,6.515,6.625,7.154,7.263)*left)
    g=lattice(c,z)
    if z<7.3:
        ribbon(c,E2(P),g(1,0),116,ease(z,6.144,6.259),GOLD)
        ribbon(c,E2(Q),g(0,1),124,ease(z,6.339,6.47),PINK)
        ribbon(c,O,g(0,0),-113,ease(z,6.541,6.688),WHITE)
        tex(c,'mP=nQ',(RIGHT,108),59,WHITE,gate(z,6.459,6.587,7,7.115))
        tex(c,'m=n=0',(RIGHT,BASELINE),57,WHITE,gate(z,6.685,6.782,7,7.115))
        for p in (O,g(0,0)):
            pulse(c,p,ease(z,6.664,6.859),WHITE)
        # A second comparison of both axes leaves just the shared origin.
        for sign in (-1,1):
            for j in (2,1):
                u=ease(z,6.816-.052*j,6.969-.052*j)
                nudge(c,g(j*sign,0),GOLD,u)
                nudge(c,g(0,j*sign),PINK,u)
        nudge(c,g(0,0),WHITE,ease(z,6.916,7.077))
    if z<7:
        return
    if z<8.18:
        route(c,g,z,False,gate(z,7.49,7.529,7.663,7.72)+.37*gate(z,7.732,7.82,8.013,8.117))
        route(c,g,z,True,gate(z,7.661,7.697,8.004,8.117))
        mark=max(gate(z,7.638,7.657,7.677,7.72),gate(z,7.807,7.829,8.001,8.109))
        dot(c,E2(PPQ),GREEN,14,mark)
        tex(c,'2P+Q',offset(E2(PPQ),-99,76),46,GREEN,mark)
        address(c,z)
        for p in (E2(PPQ),g(2,1)):
            nudge(c,p,GREEN,ease(z,7.83,7.96))
    keep=gate(z,7.64,7.667,8.509,8.632)
    dot(c,g(2,1),GREEN,13,keep)
    if z<8:
        return
    translated(c,g,z)
    anchored(c,960,BASELINE,'(2,1)+(-1,1)','(1,2)',TEAL,gate(z,8.239,8.343,8.622,8.714),ease(z,8.425,8.48))
    for m in range(-3,4):
        for n in range(-2,3):
            when=8.506+.018*(m+3)+.009*(n+2)
            nudge(c,g(m,n),ease_color(m,n),ease(z,when,when+.108))
    tex(c,r'E(\mathbb{Q})\cong\mathbb{Z}\times\mathbb{Z}',(960,107),
        61,WHITE,gate(z,8.623,8.71,9,9.081))
    for dx,dy,col,begin in [(1,0,GOLD,8.713),(0,1,PINK,8.795)]:
        u=ease(z,begin,begin+.113)
        arrow(c,g(.1*dx,.1*dy),g((.1+.772*u)*dx,(.1+.772*u)*dy),col,6,u*(1-ease(z,9.101,9.204)),23)
        nudge(c,g(dx,dy),col,u)
    tex(c,r'\mathrm{rank}=2',(960,BASELINE),61,PINK,gate(z,8.851,8.92,9,9.113))


def ease_color(x,y):
    return (GOLD if x else WHITE) if not y else (PINK if not x else TEAL)


def swap(c,t,a):
    """Translate by T. Each moving counter finishes in the other row."""
    exchange(c,t,a)
    shift=ease(t,.464,.549)
    for j in range(2):
        y=622+(-1 if not j else 1)*120*shift
        col=GOLD if not j else TEAL
        alpha=a*(shift if j else 1)
        for sign in (1,-1):
            arrow(c,(960,y),(960+sign*673*ease(t,.236,.417),y),col,3,alpha*.68,19)
        for n in range(-4,5):
            p=(960+n*143,y)
            f=alpha*ease(t,.231+.022*abs(n),.298+.022*abs(n))
            if not f:
                continue
            # No copies are left behind when the two layers permute.
            u=ease(t,.533+.009*abs(n),.653+.009*abs(n))
            q=(p[0],1244-y)
            ring(c,p,12,col,2.8,f*.67)
            if 0<u<1:
                path(c,[orbit(p,q,44,k/35) for k in range(36)],col,3.2,
                     f*.62*sin(pi*u),u)
            jewel(c,orbit(p,q,44,u),col,14,f)
            if abs(n)<=1:
                name=['-P',O_TEX,'P'][n+1] if not j else ['-P+T','T','P+T'][n+1]
                tex(c,name,offset(p,0,-66 if not j else 66),43,col,f)
    tex(c,'+T',(1707,622),54,WHITE,gate(t,.496,.544,.68,.745))


def general(c,t):
    title=gate(t,.089,.168,.71,.787)
    label(c,"Mordell-Weil",(960,95),56,WHITE,title)
    tex(c,r"E(\mathbb{Q})\cong\mathbb{Z}^{r}\times\mathcal{T}",(960,244),72,WHITE,
        gate(t,.164,.244,.715,.79))
    a=gate(t,.224,.345,.7,.799)
    if a:
        swap(c,t,a)
    # In miniature, keep the three shapes visible together at the end.
    end=ease(t,.773,.858)
    if end<=0:
        return
    for j,(x,col,form) in enumerate([(360,TEAL,"r=0"),(960,GOLD,"r=1"),(1560,PINK,"r=2")]):
        u=ease(t,.764+.012*j,.849+.012*j)
        tex(c,form,(x,280),62,col,end)
        if j==0:
            # Pull the y²=x³−x example back into the final comparison.
            # Its four sockets display the group, not a new axis.
            for sign in (-1,1):
                for u0,v0 in ((126,0),(0,126)):
                    p=(x-63*u if u0 else x+63*sign*u,566-63*u if v0 else 566+63*sign*u)
                    q=offset(p,u0*u,v0*u)
                    line(c,p,q,col,2.8,end*.74)
            for m in [-1,1]:
                for n in [-1,1]:
                    p=(x+63*m*u,566+63*n*u)
                    oval(c,p,20,20,3,end)
                    jewel(c,p,{(-1,1):PINK, (1,-1):GOLD, (1,1):TEAL, (-1,-1):WHITE}[m,n],13,end)
        else:
            if j==1:
                runner(c,566,x-209*u,x+209*u,end)
            else:
                tilefield(c,lambda i,n:(x+76*i*u,566-76*n*u),range(-2,2),range(-2,2),end)
            for n in range(-2 if j==2 else 0,3 if j==2 else 1):
                line(c,(x-230*u,566+76*n),(x+230*u,566+76*n),col,2,end*.55)
                for m in range(-2,3):
                    if n==0 and j==2:
                        line(c,(x+76*m,566-227*u),(x+76*m,566+227*u),col,2,end*.55)
                    jewel(c,(x+76*m*u,566+76*n*u),col,11,end)
            for sign in [1,-1]:
                arrow(c,(x+201*sign*u,566),(x+240*sign*u,566),col,3,end,16)
        if j==2:
            for sign in (-1,1):
                arrow(c,(x,566+187*sign*u),(x,566+228*sign*u),col,3,end,16)
        b=ease(t,.834+.031*j,.906+.028*j)
        if j:
            for k in range(-2,3):
                v=ease(t,.844+.015*abs(k),.924+.028*abs(k))
                nudge(c,(x+76*k,566),col,v)
                if j==2 and k:
                    nudge(c,(x,566+76*k),col,v)
        tex(c,r"|\mathcal{T}|" if j==0 else r"\infty",(x,913),61,col,end*b)



def draw(c,i,t):
    z=i+t
    if i<2:
        finite(c,z)
    elif i<6:
        one(c,z)
    elif i<9 or z<9.212:
        two(c,z)
    if i==9:
        general(c,t)
