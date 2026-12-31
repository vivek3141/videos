"""The salon's bespoke engraved panels, frames and mathematical paintings.

All the curves in the paintings are parametrized from their real roots.
The central work has the same projection as the live construction it becomes.
The canvas, gilt relief, damask and architectural materials are made here.
"""
import random
from math import sqrt
from ink import *

BRASS = '#c39351'
GILT = '#ffe5a3'
SEPIA = '#6b3818'
OAK = '#281815'


def box(c,x,y,w,h,col,a=1):
    if isinstance(col,str):
        paint(c,col,a)
    else:
        c.set_source(col)
    c.rectangle(x,y,w,h)
    c.fill()


def grad(p,q,*colors):
    g=cairo.LinearGradient(*p,*q)
    for i,s in enumerate(colors):
        g.add_color_stop_rgb(i/(len(colors)-1),*rgb(s))
    return g


def light(c,x,y,w,h,col,a=1):
    if w<=0 or h<=0 or a<=0:
        return
    c.save()
    c.translate(x,y)
    c.scale(w,h)
    g=cairo.RadialGradient(0,0,0,0,0,1)
    for k,v in ((0,1),(.27,.71),(.64,.24),(1,0)):
        g.add_color_stop_rgba(k,*rgb(col),v*a)
    box(c,-1,-1,2,2,g)
    c.restore()


def polygon(c,pts,col,opacity=1):
    if isinstance(col,str):
        paint(c,col,opacity)
    else:
        c.set_source(col)
    c.move_to(*pts[0])
    for p in pts[1:]:
        c.line_to(*p)
    c.close_path()
    c.fill()


def gild(c,x,y,r):
    c.arc(x,y,r,0,2*pi)
    c.set_source(grad((x,y-r),(x,y+r),'#ffffdc','#d69341','#653316'))
    c.fill()
    dot(c,(x-r*.25,y-r*.25),GILT,r*.28,.8,False)


def rosette(c,x,y,r,petals=12):
    c.save()
    c.translate(x,y)
    for k in range(petals):
        c.rotate(2*pi/petals)
        polygon(c,[(0,0),(-r*.16,r*.56),(0,r),(.15*r,.56*r)],BRASS)
        line(c,(0,0),(0,r*.77),GILT,r*.055)
    gild(c,0,0,r*.35)
    c.restore()


def cornice(c,x,y,w,h):
    colors=('#190f0b','#895a33','#e7bc71','#ffaa45','#774823','#351a11',
            '#573324','#e8b474','#ffffce','#7e4729','#3e2618','#170d0d')
    box(c,x,y,w,h,grad((x,y),(x,y+h),*colors))


def rim(c,x,y,w,h,wide):
    # Cross section of an ogee frame, including the mitred corners.
    stops=('#140e0b','#53301b','#f6c774','#855736','#3b1e10','#b67e47',
           '#f1b65c','#ffffcb','#dca04b','#73401e','#2b170e','#71462c',
           '#bd8944','#e9ad63','#be8341','#61391c','#281308','#b5783b',
           '#fbd37b','#ffefb2','#855022','#462516','#fdda85','#3f200e')
    for i in range(4):
        c.save()
        c.translate((x,x+w,x+w,x)[i],(y,y,y+h,y+h)[i])
        c.rotate(pi*i/2)
        length=(w,h)[i%2]
        g=grad((0,0),(0,wide),*stops)
        polygon(c,[(0,0),(length,0),(length-wide,wide),(wide,wide)],g)
        if i in (0,1):
            polygon(c,[(0,0),(length,0),(length-wide,wide),(wide,wide)],BLACK,.16)
        for j in range(1,int((length-wide)/(.16*wide))):
            xx=wide*.415+j*.16*wide
            if xx<length-wide*.51:
                gild(c,xx,.51*wide,wide*.062)
        line(c,(0,0),(wide,wide),SEPIA,.8)
        c.restore()
    for px in (x+wide*.53,x+w-wide*.53):
        for py in (y+wide*.53,y+h-wide*.53):
            rosette(c,px,py,wide*.55)


def stars(c,w,h,rng,n):
    for j in range(n):
        x,y=rng.random()*w,rng.random()*h
        rad=.36+2.2*rng.random()**9
        col=rng.choice((WHITE,GILT,'#f8db95','#9faeb8'))
        dot(c,(x,y),col,rad,.32+.66*rng.random(),False)
        if rad>2.36:
            for a,b in [(3,0),(0,4)]:
                line(c,(x-a*rad,y-b*rad),(x+a*rad,y+b*rad),col,.88,.76)


def ornament(c,x,y,s):
    c.save()
    c.translate(x,y)
    c.scale(s,s)
    for i in range(4):
        c.rotate(pi/2)
        for sign in [-1,1]:
            c.save()
            c.scale(sign,1)
            for k in range(3):
                c.move_to(0,0)
                c.curve_to(7+6*k,19+8*k,43,31,31,17)
                c.curve_to(25,11,20,21,26,21)
                paint(c,BRASS,.68)
                c.set_line_width(1.5)
                c.stroke()
            c.restore()
        polygon(c,[(0,9),(-5,26),(0,44),(5,26)],BRASS,.81)
    rosette(c,0,0,12)
    c.restore()


def draw_myth(c,w,h,seed):
    """Seven painted night skies crossed by luminous algebraic loci."""
    rng=random.Random(500+seed)
    palettes=[
        ('#071324','#193b54','#d59456','#71e4ff'),
        ('#150d20','#52243e','#c6876c','#ffdc8f'),
        ('#06191d','#104448','#95a783','#92f3d4'),
        ('#0d1029','#404582','#d27354','#ffabbd'),
        ('#150e12','#613940','#efa449','#fff2c5'),
        ('#0a1728','#264275','#9a7163','#b9d9ff'),
        ('#201029','#633558','#eb9e59','#ffb9de')]
    bg,cloud,bronze,hue=palettes[seed%len(palettes)]
    box(c,0,0,w,h,grad((0,0),(w*.32,h),bg,cloud,bg))
    light(c,w*.44,h*.43,w*.48,h*.72,BLACK,.64)
    for k in range(220):
        x=rng.uniform(0,w)
        y=h*(.38+.13*sin(8*x/w+seed)+rng.gauss(0,.16))
        rr=w*rng.uniform(.008,.12)
        light(c,x,y,rr*1.56,rr,rng.choice((bronze,cloud,cloud,BLACK)),rng.uniform(.035,.25))
    stars(c,w,h,rng,int(w*h/1050))
    # Hand-engraved arcs, index marks, and a miniature astronomical dial.
    x,y=w*.495,h*.52
    radius=min(w*.46,h*.43)
    for s in (.637,.655,.93,.967,1.,1.04,1.23):
        ring(c,(x,y),s*radius,bronze,1.4,.52)
    for i in range(180):
        theta=pi*i/90
        def loc(r):return (x+radius*r*cos(theta),y+radius*r*sin(theta))
        line(c,loc(1.),loc(.957 if i%5==0 else .986),GILT,1.8 if i%5==0 else .9,.6)
        if i%15==0:
            gild(c,*loc(1.04),min(w,h)*.004)
    for i in range(7):
        c.save()
        c.translate(x,y)
        c.rotate(.68+seed*.79+.043*i)
        c.scale(1,.29+.03*i)
        ring(c,(0,0),radius*1.64,bronze,1.6,.42)
        c.restore()
    moon=(w*.205,h*.262) if not seed else (w*.73,h*.195)
    light(c,*moon,radius*.44,radius*.44,bronze,.53)
    gild(c,*moon,radius*.089)
    for k in [1.27,1.5]:
        ring(c,moon,radius*.089*k,GILT,1.5,.65)
    # Layered, hand-hatched crags and contour lines.
    for k in range(5):
        terrain=[]
        for i in range(460):
            z=i/459
            v=.81+.042*k-.17*(2*z-1)**4+.033*sin(15*z+4*k+seed)
            v+=.012*sin(43*z+3*k)+.005*sin(113*z)+rng.uniform(-.006,.006)
            terrain.append((z*w,h*v))
        polygon(c,terrain+[(w,h),(0,h)],bg,.72)
        path(c,terrain,bronze,2,.69)
        for i in range(0,452,2):
            X,Y=terrain[i]
            line(c,(X,Y+5),(X-25,Y+rng.random()*60+9),bronze,1.2,.27)
    if seed==0:
        from chord import L,M,H
        roots=(L,M,H)
        ox,oy,sx,sy=877,579,264,162
    else:
        roots=((-1.4,-.2,1.6),(-1,0,1),(-1.7,.48,1.22),(-1.36,-.54,1.9),
               (-1.26,-.03,1.29),(-1.56,.66,.9))[seed-1]
        ox,oy,sx,sy=.44*w,.5*h,.21*w,.15*h
    l,m,r=roots
    mid,half=.5*(l+m),.5*(m-l)
    trans=lambda x,y:(ox+sx*x,oy-sy*y)
    paths=[[],[]]
    for j in range(641):
        z=j*pi/320
        x=mid-half*cos(z)
        paths[0].append(trans(x,half*sin(z)*sqrt(r-x)))
        t=(j-320)/205
        x=r+t*t
        paths[1].append(trans(x,t*sqrt((x-l)*(x-m))))
    for pts in paths:
        for d,a in [(62,.035),(36,.09),(22,.16),(12,.37),(7.5,1)]:
            path(c,pts,hue,d,a)
        path(c,pts,'#fffde1',2.4,.94)
        for k,pt in enumerate(pts):
            dx,dy=rng.gauss(0,14),rng.gauss(0,15)
            dot(c,(pt[0]+dx,pt[1]+dy),GILT,rng.uniform(.35,1.9),rng.random()*.83,False)
        for j in range(6,639,109):
            px,py=pts[j]
            light(c,px,py,32,32,hue,.94)
            gild(c,px,py,5)
    for j in range(4):
        c.save()
        c.translate((25,w-25,w-25,25)[j],(25,25,h-25,h-25)[j])
        c.rotate(j*pi/2)
        for step in [0,7,13]:
            path(c,[(step,104),(step,step),(104,step)],GILT,1.8,.81)
        ornament(c,51,51,.91)
        c.restore()


@lru_cache(None)
def picture(seed):
    w,h=(1920,1080) if not seed else (1000,1240)
    surf=cairo.ImageSurface(cairo.FORMAT_RGB24,w,h)
    c=cairo.Context(surf)
    draw_myth(c,w,h,seed)
    # The canvas weave remains at rest on the physical surface as we move.
    surf.flush()
    data=np.frombuffer(surf.get_data(),np.uint8).reshape(h,w,4)
    rng=np.random.default_rng(seed)
    for j in range(0,h,64):
        v=data[j:j+64,:,:3]
        grain=rng.normal(0,3.25,v.shape[:2]).astype(np.int16)
        grain[::3]+=1
        v[:]=np.clip(v+grain[:,:,None],0,255)
    surf.mark_dirty()
    return surf


def place(c,s,x,y,w,h):
    c.save()
    c.translate(x,y)
    c.scale(w/s.get_width(),h/s.get_height())
    c.set_source_surface(s,0,0)
    c.get_source().set_filter(cairo.FILTER_GOOD)
    c.rectangle(0,0,s.get_width(),s.get_height())
    c.fill()
    c.restore()


def exhibit(c,x,y,w,h,seed):
    a=x-w/2
    b=y-h/2
    light(c,x,y-h*.4,w*.85,h*.91,'#f3d69a',.40)
    for i in range(1,21):
        box(c,a-i,b+9-i,w+2*i,h+2*i,BLACK,.095)
    width=min(w,h)*.083
    rim(c,a,b,w,h,width)
    for px in [a+width*.65,a+w-width*.65]:
        for py in [b+width*.65,b+h-width*.65]:
            ornament(c,px,py,width*.012)
    place(c,picture(seed),a+width,b+width,w-2*width,h-2*width)
    # Spotlamp and brass inventory tablet.
    box(c,x-5,b-54,10,45,'#573522')
    cornice(c,x-w*.251,b-42,w*.502,17)
    light(c,x,b-26,w*.46,64,'#ffcd7f',.38)
    box(c,x-37,y+h/2+19,74,22,OAK)
    box(c,x-34,y+h/2+21,68,18,grad((x-36,y),(x+36,y),BRASS,GILT,BRASS))
    for j in [-1,1]:
        line(c,(x-16,y+h/2+30+3*j),(x+16,y+h/2+30+3*j),SEPIA,1.3)


def pilaster(c,x,y,h,w):
    light(c,x,y+h*.45,w*1.6,h*.8,BLACK,.65)
    box(c,x-w/2,y,w,h,grad((x-w/2,y),(x+w/2,y),
        '#100c0e','#5a3521','#d89f59','#8e5c30','#402212','#170e11'))
    for t in range(-4,5):
        xx=x+t*w/10
        line(c,(xx,y+56),(xx,y+h-64),BLACK,w*.05,.54)
        line(c,(xx+w*.027,y+57),(xx+w*.027,y+h-64),GILT,1,.58)
    for a in [0,21,39,h-59,h-41,h-20]:
        cornice(c,x-w*.7,y+a,w*1.4,20)
    rosette(c,x,y+21,21)


@lru_cache(None)
def woodwork(side=0):
    # Wall dimensions are in units of 1/200 m. The central canvas is
    # separate, for its relief frame and the final registration to the plot.
    w,h=(3000,1360)
    s=cairo.ImageSurface(cairo.FORMAT_RGB24,w,h)
    c=cairo.Context(s)
    box(c,0,0,w,h,grad((0,0),(0,h),'#0b1118','#224044','#173336','#0e2026','#332018'))
    for j in range(1,15):
        for k in range(36):
            xx=k*87+(j%2)*43.5
            yy=j*72
            polygon(c,[(xx-32,yy),(xx,yy-28),(xx+32,yy),(xx,yy+28)],GILT,.025)
            for l in (0,1,2,3):
                ring(c,(xx+8*cos(l*pi/2),yy+8*sin(l*pi/2)),6,BRASS,1,.24)
    for base,depth in ((0,57),(58,20),(91,13),(1085,32),(1136,10),(1308,10),(1329,31)):
        cornice(c,0,base,w,depth)
    for i in range(16):
        a=i*187.5+13
        box(c,a,1160,161,131,grad((a,1160),(a,1291),OAK,'#563528','#37241f'))
        rim(c,a,1160,161,131,8)
    if not side:
        for x in [46,857,2143,2954]:
            pilaster(c,x,40,1080,70)
        for x,k in [(449,1),(2551,2)]:
            exhibit(c,x,632,557,690,k)
        light(c,1500,425,749,709,'#ebbf7a',.34)
        for x in [1155,1845]:
            ornament(c,x,177,1)
        for x in [1282,1718]:
            ornament(c,x,177,.57)
        for j in range(2):
            line(c,(1335,175+6*j),(1665,175+6*j),BRASS,2)
    else:
        for j in range(4):
            pilaster(c,375+750*j,42,1080,58)
        for j in range(5):
            x=j*750
            exhibit(c,x,629,518,697,3+((j+side*2)%4))
    return s
