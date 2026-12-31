"""A walk along the gallery and through a painting into its live cubic.

The camera looks along the negative z axis. Vertical lines are kept parallel
by shifting the film plane, as on an architectural camera. Room units are m.
"""
from math import ceil
from pathlib import Path
import os
from paintings import *
from ink import *

WALL=7.5
HEIGHT=6.8
FOCUS=1170
DEPTH=.225
EYE=3.64
DIST=DEPTH+4.8*FOCUS/1920


@lru_cache(None)
def material(name):
    # Optional local baking cache. All surfaces are generated from source.
    root=os.getenv('BSD_SALON_CACHE')
    if root:
        destination=Path(root)/(name+'.png')
        if destination.is_file():
            return cairo.ImageSurface.create_from_png(str(destination))
    if name=='hero':
        surface=picture(0)
    elif name=='trim':
        surface=cairo.ImageSurface(cairo.FORMAT_ARGB32,1220,824)
        c=cairo.Context(surface)
        for i in range(1,37):
            box(c,70-i,92-i,1080+2*i,660+2*i,BLACK,.046)
        rim(c,70,82,1080,660,60)
        for x in [100,1120]:
            for y in [112,712]:
                ornament(c,x,y,.85)
        for x in [100,1120]:
            rosette(c,x,412,25)
        for x in [440,780]:
            box(c,x-4,18,8,72,'#492617')
        cornice(c,377,14,466,24)
        light(c,610,44,395,82,'#ffd779',.29)
        box(c,557,767,106,33,OAK)
        box(c,559,769,102,29,grad((559,764),(661,793),BRASS,GILT,BRASS))
        for i in [-1,0,1]:
            line(c,(590,784+5*i),(630,784+5*i),SEPIA,1.5)
    else:
        surface=woodwork(int(name[-1]))
    if root:
        destination.parent.mkdir(parents=True,exist_ok=True)
        surface.write_to_png(str(destination))
    return surface


class Lens:
    def __init__(self,f):
        self.x=2.32*(1-ease(f,0,.71))-.28*sin(pi*f)**2
        self.y=1.69+(EYE-1.69)*ease(f,.12,.88)
        self.z=DIST+11.26*(1-f)**1.26
        self.horizon=540+137*(1-ease(f,.11,.72))
        self.f=f

    def xy(self,x,y,z=0):
        k=FOCUS/(self.z-z)
        return (960+(x-self.x)*k,self.horizon+(self.y-y)*k)

    def scale(self,z=0):
        return FOCUS/(self.z-z)


def background(c,g):
    px,py=g.xy(-WALL,HEIGHT)
    right,base=g.xy(WALL,0)
    sz=g.scale(DEPTH)*4.8
    x,y=g.xy(-2.4,EYE+1.35,DEPTH)
    if g.f<.998:
        if py>0 or base<1080:
            box(c,0,0,1920,1080,'#0c1019')
        place(c,material('wall0'),px,py,right-px,base-py)
        for xx in (-3.22,3.22):
            sconce(c,g.xy(xx,3.58,.17),g.scale(.17))
        place(c,material('trim'),x-sz*130/960,y-sz*142/960,sz*1220/960,sz*824/960)
    place(c,material('hero'),x,y,sz,sz*9/16)
    # Highlights on the exact locus of the central piece.
    for X,Y in ((877,417),(1405,417),(349,417)):
        u=ease(g.f,.41,.78)
        if u:
            p=x+sz*X/1920,y+sz*Y/1920
            light(c,*p,sz*.032,sz*.032,GILT,.72*u)
            dot(c,p,GILT,.004*sz,u,False)


def sconce(c,p,k):
    x,y=p
    light(c,x,y-.15*k,k*.77,k*1.12,'#ffbd5c',.58)
    line(c,(x,y-.25*k),(x,y+.36*k),SEPIA,.078*k)
    line(c,(x,y-.25*k),(x,y+.36*k),GILT,.014*k)
    gild(c,x,y+.36*k,k*.046)
    for i in [-1,0,1]:
        xx=x+.165*k*i
        yy=y-k*(.17+.20*(i==0))
        path(c,[(x,y+.12*k),(xx,y-.06*k),(xx,yy)],BRASS,k*.03)
        gild(c,xx,yy,k*.059)
        line(c,(xx,yy-.025*k),(xx,yy-.16*k),GILT,.055*k)
        light(c,xx,yy-.17*k,k*.21,k*.27,'#ffac40',.89)
        dot(c,(xx,yy-.17*k),'#fffdcd',k*.043,1,False)


@lru_cache(None)
def side_surface(side):
    s=material('wall'+str(side))
    s.flush()
    im=Image.frombytes('RGB',(3000,1360),bytes(s.get_data()),'raw','BGRX')
    return im.resize((1500,680),Image.Resampling.LANCZOS).convert('RGBA')


def wing(c,g,sign):
    # Inverse projection of the side wall. At each pixel the ray parameter
    # is (wall_x - eye_x) / horizontal offset, so the columns have depth.
    d=WALL-sign*g.x
    edge=d*g.scale()
    if edge>960:return
    res=c.get_matrix().xx
    n=int(ceil((960-edge+1)*res))
    h=int(round(1080*res))
    a=edge-1
    b=g.z*100
    k=100*d
    v=100*(HEIGHT-g.y)
    coeffs=(b/(a*res),0,b-k*FOCUS/a,
            v/(a*res),k/(a*res),v-k*g.horizon/a,1/(a*res),0)
    im=side_surface(1 if sign==1 else 2).transform((n,h),Image.Transform.PERSPECTIVE,
        coeffs,resample=Image.Resampling.BILINEAR)
    buf=bytearray(im.tobytes('raw','BGRA'))
    image=cairo.ImageSurface.create_for_data(buf,cairo.FORMAT_ARGB32,n,h)
    c.save()
    c.translate(960+sign*a,0)
    c.scale(sign/res,1/res)
    c.set_source_surface(image,0,0)
    c.paint()
    c.restore()


def skylight(c,g):
    # A glazed barrel vault. Ribs are real semicircular sections in depth.
    if g.xy(0,HEIGHT)[1] <= 0:return
    horizon=g.xy(0,HEIGHT)[1]
    box(c,0,0,1920,horizon+1,grad((0,0),(0,horizon),'#799daa','#46576a','#172534'))
    def at(a,z):return g.xy(WALL*sin(a),HEIGHT+3.1*cos(a),z)
    left,right=at(-pi/2,0),at(pi/2,0)
    for j in range(27):
        a=-pi/2+j*pi/26
        far=at(a,0)
        near=at(a,g.z-.35)
        line(c,far,near,'#1e1719',4.5)
        line(c,far,near,BRASS,1.6,.68)
        line(c,((left[0]+right[0])/2,horizon),far,BRASS,2,.83)
    for depth in np.arange(0,g.z-.6,1.95):
        sc=g.scale(depth)
        pts=[at(a,depth) for a in np.linspace(-pi/2,pi/2,73)]
        path(c,pts,'#201e25',sc*.11)
        path(c,pts,BRASS,sc*.045)
        path(c,pts,'#4f3c28',sc*.018)
    for f in [.31,.72,.87]:
        pts=[lerp(((left[0]+right[0])/2,horizon),at(a,0),f) for a in np.linspace(-pi/2,pi/2,64)]
        path(c,pts,GILT,2.3,.82)


def marble(c,g):
    y=g.xy(0,0)[1]
    if y>1079:return
    # Tiled marble, inlaid brass lines and reflections.
    box(c,0,y,1920,1081-y,grad((0,y),(0,1080),'#130e14','#32252a','#171720'))
    with clip(c,0,y,1920,1081-y):
        for j in range(12):
            z=j*1.24
            if z>g.z-1.26 or g.xy(0,0,z)[1]>1080:break
            for i in range(-7,7):
                a,b=i*1.24,(i+1)*1.24
                points=[g.xy(a,0,z),g.xy(b,0,z),g.xy(b,0,z+1.24),g.xy(a,0,z+1.24)]
                tone='#836e56' if (i+j)%2 else '#23242c'
                polygon(c,points,tone,.73)
                path(c,points+[points[0]],'#211719',1.75)
                path(c,points[:3],GILT,1.05,.48)
                p=g.xy(a,0,z)
                size=g.scale(z)*.08
                polygon(c,[(p[0]-size,p[1]),(p[0],p[1]-.36*size),
                           (p[0]+size,p[1]),(p[0],p[1]+.36*size)],BRASS)
        for x in [-3.64,-3.55,3.55,3.64]:
            line(c,g.xy(x,0),g.xy(x,0,g.z-.2),BRASS,2.7,.68)
        for x in [-5.23,-3.2,0,3.2,5.23]:
            px,py=g.xy(x,0)
            light(c,px,py+95,1.3*g.scale(),330,'#f7c271',.26 if x else .11)


def reflect(c,g):
    # Reflect the end wall about its floor line, with a distance fade.
    y=g.xy(0,0)[1]
    if y>1079:return
    px,py=g.xy(-WALL,HEIGHT)
    right=g.xy(WALL,0)[0]
    c.save()
    c.translate(0,2*y)
    c.scale(1,-1)
    c.push_group()
    place(c,material('wall0'),px,py,right-px,y-py)
    x,z=g.xy(-2.4,EYE+1.35,DEPTH)
    width=g.scale(DEPTH)*4.8
    place(c,material('trim'),x-width*130/960,z-width*142/960,width*1220/960,width*824/960)
    place(c,material('hero'),x,z,width,width*.5625)
    c.pop_group_to_source()
    m=cairo.LinearGradient(0,y,0,y-355)
    m.add_color_stop_rgba(0,0,0,0,.41)
    m.add_color_stop_rgba(1,0,0,0,.08)
    c.mask(m)
    c.restore()


def orrery(c,g,z):
    """A hanging kinetic sculpture with inclined brass orbits."""
    if g.z-z<2:return
    k=g.scale(z)
    x,y=g.xy(0,5.92,z)
    if y+k<0:return
    for i in (-1,0,1):
        line(c,(x+i*.3*k,0),(x,y-.56*k),BRASS,k*.014)
    light(c,x,y,k*1.7,k*1.6,'#ffc358',.33)
    for j in range(3):
        r=.53+j*.228
        a=.47*(j-1)+g.f*.5
        def pt(t):
            v=r*cos(t)
            w=.26*r*sin(t)
            return g.xy(v*cos(a)+w*sin(a),5.92+v*sin(a)-w*cos(a),z+.86*r*sin(t))
        pts=[pt(t) for t in np.linspace(0,2*pi,77)]
        path(c,pts,SEPIA,k*.036)
        path(c,pts,GILT,k*.014)
        p=pt(j*2.09+g.f*3.6)
        gild(c,*p,k*(.05+.017*j))
    gild(c,x,y,.185*k)
    light(c,x,y,k*.4,k*.4,'#ffca57',.91)
    dot(c,(x,y),'#ffebbb',.113*k,1,False)
    line(c,(x,y+.38*k),(x,y+.71*k),BRASS,2.6)
    gild(c,x,y+.74*k,.045*k)


def rail(c,g,z,left,right,n):
    if z>=g.z-.85 or g.xy(0,1.2,z)[1]>1110:return
    k=g.scale(z)
    for j in range(n+1):
        xx=mix(left,right,j/n)
        x,y=g.xy(xx,0,z)
        if j<n:
            pts=[]
            for t in np.linspace(0,1,28):
                height=.895-.184*4*t*(1-t)
                pts.append(g.xy(xx+t*(right-left)/n,height,z))
            path(c,pts,'#220d14',k*.062)
            path(c,pts,'#9c2333',k*.041)
            path(c,[(x0,y0-.016*k) for x0,y0 in pts],'#ff9e86',k*.008,.79)
        if not -40<x<1960:continue
        light(c,x,y,k*.28,k*.063,BLACK,.78)
        box(c,x-.024*k,y-.93*k,.048*k,.9*k,
            grad((x-.024*k,y),(x+.024*k,y),SEPIA,GILT,BRASS,OAK))
        for wid,offset,thick in ((.29,.048,.055),(.19,.096,.058),(.081,.835,.049),(.105,.912,.045)):
            cornice(c,x-.5*wid*k,y-offset*k,wid*k,thick*k)
        gild(c,x,y-.976*k,k*.073)


def seat(c,g,x,z):
    if z+1.1>g.z or g.xy(x,.9,z)[1]>1110:return
    k=g.scale(z)
    w=1.38
    if g.xy(x+w,0,z)[0]<0 or g.xy(x-w,0,z)[0]>1920:return
    X,Y=g.xy(x,0,z+.36)
    light(c,X,Y,w*k*1.45,k*.34,BLACK,.9)
    for zz in [z,z+.7]:
        for xx in (x-w+.11,x+w-.11):
            px,py=g.xy(xx,0,zz)
            line(c,(px,py),(px,py-.63*k),OAK,.09*k)
            gild(c,px,py-.07*k,.055*k)
    for hi,lo,col in [(.53,.38,'#633521'),(.74,.52,'#6d1e2a')]:
        for a,b in [((x-w,z),(x+w,z)),((x+w,z),(x+w,z+.7)),((x-w,z),(x-w,z+.7)),((x-w,z+.7),(x+w,z+.7))]:
            p=lambda t,h:g.xy(t[0],h,t[1])
            polygon(c,[p(a,hi),p(b,hi),p(b,lo),p(a,lo)],col)
            line(c,p(a,lo),p(b,lo),BRASS,.018*k)
    quad=[g.xy(x+dx,.74,z+dz) for dx,dz in [(-w,0),(w,0),(w,.7),(-w,.7)]]
    polygon(c,quad,grad(quad[0],quad[-1],'#6e162a','#cd4651'))
    path(c,quad+[quad[0]],'#ffb471',k*.015)
    for j in range(8):
        for h in range(3):
            dot(c,g.xy(x-w+.21+.325*j,.74,z+.15+h*.19),OAK,k*.019,.75,False)


def draw_room(c,f):
    g=Lens(f)
    background(c,g)
    if f>=.999:return
    skylight(c,g)
    for sign in (-1,1):
        wing(c,g,sign)
    marble(c,g)
    reflect(c,g)
    rail(c,g,1.43,-6.42,6.42,6)
    for z in [2.6,6.55,10.46]:
        orrery(c,g,z)
        for side in [-1,1]:
            seat(c,g,side*4.58,z+.85)
    # Dim the outer periphery with the same lens through the tracking shot.
    strength=.59*(1-ease(f,.65,.985))
    if strength:
        m=cairo.RadialGradient(960,540,528,960,540,1182)
        m.add_color_stop_rgba(0,0,0,0,0)
        m.add_color_stop_rgba(1,.008,.005,.017,strength)
        box(c,0,0,1920,1080,m)
        for i in range(73):
            z=(i*5.873)%14
            if z>g.z-1.3:continue
            x,y=g.xy((i*7.129)%14-7+.044*sin(i+f*8),i*.301%6+.235*f,z)
            if 0<x<1920 and 0<y<1080:
                dot(c,(x,y),GILT,min(2.5,g.scale(z)*.009),strength*.66,False)


def visit(c,t,graph):
    # The frame disappears beyond the field of view. The astronomical
    # drawing then dissolves onto exactly the same mathematical curve.
    f=ease(t,-.012,.284)
    a=ease(t,.0,.042)
    b=ease(t,.288,.344)
    if a<1:
        graph(c,t)
    if a<1:
        with layer(c,a):
            draw_room(c,f)
    elif b==0:
        draw_room(c,f)
    else:
        draw_room(c,1)
    on=ease(t,.119,.181)
    if on:
        lens=Lens(f)
        x,y=lens.xy(-2.4,EYE+1.35,DEPTH)
        scale=lens.scale(DEPTH)*4.8/1920
        c.save()
        c.translate(x,y)
        c.scale(scale,scale)
        if b<1:
            light(c,960,100,536,105,BLACK,.92*on)
        tex(c,r'y^2=x^3+ax+b',(959,90),65,WHITE,on)
        tex(c,r'a,b\in\mathbb{Q}',(1346,91),55,WHITE,ease(t,.226,.263)*on)
        c.restore()
    if b:
        with layer(c,b):
            paint(c,BLACK,1)
            c.paint()
            graph(c,t)
