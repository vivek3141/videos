"""The sliding calendar in the opening. Distances are in the same units as
the engraved desk. Each leaf and dial turns about its own hinge, then the
camera projects the actual corners and dial coordinates into the picture.
"""
from functools import lru_cache
from math import cos, sin, pi, floor, ceil, exp, atan2, hypot, sqrt
import os
from pathlib import Path

import ink
from ink import *

PAPER = Path(os.getenv('BSD_PAPER', Path(__file__).resolve().parent/'paper'))
CREAM = '#FFF0CA'
BRASS = '#D8AB6A'
GILT = '#FCE0A2'
BRONZE = '#744629'
VELVET = '#0C1724'
INK = '#182F3D'
SEAL = '#903F30'


def poly(c, pts, paint_or_pattern, a=1):
    if a<=0:return
    if isinstance(paint_or_pattern,str):
        paint(c,paint_or_pattern,a)
    else:
        c.set_source(paint_or_pattern)
    c.move_to(*pts[0])
    for p in pts[1:]:
        c.line_to(*p)
    c.close_path()
    c.fill()


def linear(p, q, colors, alpha=1):
    g=cairo.LinearGradient(*p,*q)
    for j,col in enumerate(colors):
        g.add_color_stop_rgba(j/(len(colors)-1),*rgb(col),alpha)
    return g


def glow(c,p,r,col,a,stretch=1):
    if a<=0:return
    c.save()
    c.translate(*p)
    c.scale(r,r*stretch)
    g=cairo.RadialGradient(0,0,0,0,0,1)
    for u,w in ((0,1),(.15,.73),(.5,.23),(.81,.033),(1,0)):
        g.add_color_stop_rgba(u,*rgb(col),a*w)
    c.set_source(g)
    c.rectangle(-1,-1,2,2)
    c.fill()
    c.restore()


@lru_cache(None)
def _engraving(s, size, tracking, resolution):
    """Set a whole inscription as a single TeX box, including the word gaps."""
    if tracking:
        # Explicit word spaces preserve the wide gaps on the brass fascia.
        letters = {' ': r'\kern.333em', '·': r'\textperiodcentered{}'}
        spacing = rf'\kern{tracking/size:.6f}em'
        s = spacing.join(letters.get(ch,ch) for ch in s)
    mask = ink._glyphs(r'\textrm{' + s + '}', True)
    dims = tuple(round(d*size*resolution/120) for d in mask.size)
    return ink._a8(mask.resize(dims, Image.Resampling.LANCZOS))


def inscription(c,s,x,y,size,col,tracking=0,a=1):
    """Center the TeX ink on the original baseline, even on a turning dial."""
    if a<=0 or size<2:return
    # Match the print resolution of each surface, including the 2x plates.
    resolution = max(1,round(hypot(*c.user_to_device_distance(1,0))))
    mask = _engraving(s,size,tracking,resolution)
    c.save()
    c.translate(x,y-size*(.66 if s.isdigit() else .69))
    c.scale(1/resolution,1/resolution)
    c.rectangle(-mask.get_width()/2-1,-1,mask.get_width()+2,mask.get_height()+2)
    c.clip()
    paint(c,col,a)
    c.mask_surface(mask,-mask.get_width()/2,0)
    c.restore()


def ornamental(c,x,y,scale,col,a=1):
    c.save()
    c.translate(x,y)
    c.scale(scale,scale)
    for j in (-1,1):
        line(c,(22*j,0),(194*j,0),col,1.8,a)
        line(c,(32*j,5),(127*j,5),col,1,.7*a)
        dot(c,(203*j,0),col,2.8,a,False)
        dot(c,(22*j,0),col,3,a,False)
    poly(c,[(0,-9),(9,0),(0,9),(-9,0)],col,a)
    c.restore()


@lru_cache(None)
def certificate(k):
    """Original engraved citation plates. The source PDF is never simulated."""
    surf=cairo.ImageSurface(cairo.FORMAT_RGB24,1140,1440)
    c=cairo.Context(surf)
    c.scale(2,2)
    c.set_source(linear((0,0),(570,720),['#E6CE9F','#FFFAE9','#FDF1D4','#FAEBCD','#D6BA84']))
    c.paint()
    for inset,stroke,color in [(16,2,SEAL),(21,1,SEAL),(28,1,'#B78C55')]:
        c.rectangle(inset,inset,570-2*inset,720-2*inset)
        paint(c,color,.8)
        c.set_line_width(stroke)
        c.stroke()
    for x in [28,542]:
        for y in [28,692]:
            for radius,w in [(14,1.3),(10,.9)]:
                ring(c,(x,y),radius,SEAL,w,.85)
            dot(c,(x,y),SEAL,4,.87,False)
    inscription(c,['FEBRUARY   2025','JUNE   2025','19   DECEMBER   2026','DECEMBER   2026'][k],285,81,20,SEAL,4)
    ornamental(c,285,108,.85,SEAL)
    lines = ([('Kakeya',64),('in three dimensions',42)],
             [('AlphaEvolve',58),('Matrix multiplication',41)],
             [('Birch and',53),('Swinnerton-Dyer',46)],
             [('The strong',52),('BSD conjecture',48)])[k]
    for j,(title,size) in enumerate(lines):
        inscription(c,title,285,200+j*69,size,INK)
    inscription(c,('Hong Wang   ·   Joshua Zahl','Novikov et al.','OpenAI','OpenAI')[k],
                285,348,26,SEAL,1)
    c.save()
    c.translate(285,487)
    if k==0:
        # A miniature ruled hyperboloid, drawn on two families of lines.
        for sign in [-1,1]:
            for j in range(33):
                u=2*pi*j/33
                def rul(v):
                    x,y=cos(u)+sign*v*sin(u),sin(u)-sign*v*cos(u)
                    return 70*x,13*y+61*v
                line(c,rul(-1.5),rul(1.5),SEAL if sign==1 else INK,1,.68)
        for v in [-1.5,1.5]:
            path(c,[(70*sqrt(1+v*v)*cos(j*pi/80),61*v+13*sqrt(1+v*v)*sin(j*pi/80)) for j in range(161)],INK,2)
    elif k==1:
        def p(x,y,z):
            return ((x-y)*25,(x+y)*12.5-z*25)
        for j in range(-2,3):
            for i in range(-2,3):
                a,b=i,j
                for f in [lambda t:p(a,b,t),lambda t:p(a,t,b),lambda t:p(t,a,b)]:
                    line(c,f(-2),f(2),INK,1,.45)
                for t in range(-2,3):
                    dot(c,p(a,b,t),SEAL if a==0 else INK,2.1,.85,False)
        for j in range(-2,3):
            line(c,p(0,j,-2),p(0,j,2),SEAL,1.5)
    else:
        from chord import CURVES
        for curve in CURVES:
            path(c,[(x*54-34,y*21) for x,y in curve if abs(y)<=5.1],INK,2.5)
        line(c,(-161,-21),(160,-21),SEAL,1.6)
    c.restore()
    ornamental(c,285,621,.85,SEAL)
    if k<2:
        inscription(c,'arXiv  '+('2502.17655','2506.13131')[k],285,664,22,INK,2)
    return Image.frombytes('RGB',(1140,1440),bytes(surf.get_data()),'raw','BGRX')


@lru_cache(None)
def page(name):
    if isinstance(name,int):
        return certificate(name)
    file=PAPER/(name+'.png')
    if not file.is_file():
        return certificate(2 if name=='p0' else 3)
    with Image.open(file) as src:
        return src.convert('L')


@lru_cache(maxsize=32)
def levels(name,index):
    im=page(name)
    if index:
        im=im.resize((im.width>>index,im.height>>index),Image.Resampling.LANCZOS)
    return im


def imprint(c,name,points):
    """Solve the inverse projective texture map on the four visible corners.
    A source pyramid avoids aliasing as the camera pulls off the small type.
    """
    if isinstance(c.get_target(),cairo.RecordingSurface):return
    im=page(name)
    if im is None:return
    p=np.array([c.user_to_device(*xy) for xy in points])
    left,top=np.maximum(0,np.floor(p.min(axis=0))).astype(int)
    W,H=c.get_target().get_width(),c.get_target().get_height()
    right,bottom=np.minimum((W,H),np.ceil(p.max(axis=0))).astype(int)
    if right-left<2 or bottom-top<2:return
    w=round(max(np.linalg.norm(p[1]-p[0]),np.linalg.norm(p[2]-p[3])))
    if w<3:return
    n=min(3,max(0,int(np.log2(im.width/w)+.25)))
    im=levels(name,n)
    out=(right-left,bottom-top)
    M=[]
    for x,y in p-(left,top):
        u,v=((0,0),(im.width,0),(im.width,im.height),(0,im.height))[len(M)//2]
        M.extend([[x,y,1,0,0,0,-u*x,-u*y],[0,0,0,x,y,1,-v*x,-v*y]])
    try:
        coeff=np.linalg.solve(M,[0,0,im.width,0,im.width,im.height,0,im.height])
    except np.linalg.LinAlgError:
        return
    result=im.transform(out,Image.Transform.PERSPECTIVE,coeff,Image.Resampling.BILINEAR,fillcolor=255 if im.mode=='L' else (246,223,178))
    c.save()
    c.identity_matrix()
    c.move_to(*p[0])
    for pt in p[1:]:c.line_to(*pt)
    c.close_path()
    c.clip()
    if im.mode=='L':
        # Paint pale stock with dark graphite ink.
        c.set_source_rgb(.065,.09,.109)
        c.paint()
        c.set_source_rgb(.995,.978,.924)
        c.mask_surface(ink._a8(result),left,top)
    else:
        buf=bytearray(result.tobytes('raw','BGRX'))
        src=cairo.ImageSurface.create_for_data(buf,cairo.FORMAT_RGB24,*out)
        c.set_source_surface(src,left,top)
        c.paint()
    c.restore()


class Camera:
    def __init__(self,x,h,distance,yaw,pitch):
        self.x,self.h,self.d=x,h,distance
        self.cy,self.sy=cos(yaw),sin(yaw)
        self.cp,self.sp=cos(pitch),sin(pitch)

    def __call__(self,x,y,z=0):
        dx,dy=x-self.x,y-self.h
        x,z=self.cy*dx+self.sy*z,self.cy*z-self.sy*dx
        y,z=self.cp*dy-self.sp*z,self.sp*dy+self.cp*z
        mag=1710/max(150,self.d-z)
        return 960+x*mag,540-y*mag


@lru_cache(None)
def backdrop():
    surf,c=canvas(1920)
    c.set_source(linear((0,0),(0,1080),['#03070F','#0B1B2A','#0A1A26','#03060B']))
    c.paint()
    glow(c,(830,420),1080,'#164659',.52,.81)
    glow(c,(1680,320),720,'#694437',.21)
    # Fine mottling in the blue enamel, fixed in screen space.
    data=np.frombuffer(surf.get_data(),np.uint8).reshape(1080,1920,4)
    rng=np.random.default_rng(2539)
    grain=rng.normal(0,1.03,(1080,1920,1)).astype(np.int16)
    data[:,:,:3]=np.clip(data[:,:,:3]+grain,0,255)
    surf.mark_dirty()
    return surf


def background(c,cam,t):
    c.set_source_surface(backdrop(),0,0)
    c.paint()
    # Parallax between the engraved arcs and the lit brass mechanism.
    for j in range(2):
        center=(160+1625*j-.021*cam.x,385+196*j)
        for k in range(6):
            c.save()
            c.translate(*center)
            c.rotate(.14*t+1.14*j+.077*k)
            c.scale(1,.52+.021*k)
            ring(c,(0,0),643+11*k,BRASS if j else BLUE,1.4,.099+.04*(k==0))
            c.restore()
    for j in range(68):
        f=j*.71398
        x=(j*329.7-cam.x*(.045+.011*sin(j)))%2000-40
        y=340+328*sin(1.15+j*6.13)
        dot(c,(x,y),GILT if j%3 else BLUE,1.3+.7*cos(f),
            .235+.176*sin(t*1.6+j),False)


def dial(c,at,r,angle,tint,face,a=1):
    """Timepiece with individually projected minute markings and clipped hands."""
    def pt(z,theta):
        return at(z*cos(theta),z*sin(theta))
    center=at(0,0)
    if face:
        rim=[pt(r,pi*k/72) for k in range(145)]
        poly(c,rim,VELVET,.85*a)
    for k,w,col,b in [(1.023,2,BRASS,.79),(1,3,GILT,.68),(.954,1,BRASS,.45),(.835,1,tint,.33)]:
        pts=[pt(r*k,j*pi/72) for j in range(145)]
        path(c,pts,col,w,a*b)
    paint(c,GILT,.75*a)
    c.set_line_width(1.55)
    for j in range(96):
        h=j*pi/48+angle
        c.move_to(*pt(r*(.852 if j%8==0 else .899 if j%4==0 else .927),h))
        c.line_to(*pt(.955*r,h))
    c.stroke()
    for j in range(12):
        h=j*pi/6+angle
        dot(c,pt(r*.868,h),tint if j%3==0 else GILT,3.4 if j%3==0 else 1.8,a,False)
    for h in (angle,-angle+pi):
        p=pt(r*1.023,h)
        dot(c,p,tint,4.7,a)
        glow(c,p,27,tint,.42*a)


def year(c,cam,x,stamp,t):
    def pt(u,v):return cam(x+u,372+v,-96)
    mx,my=pt(0,0)
    if mx<-610 or mx>2530:return
    ax,ay=pt(290,0)
    bx,by=pt(-290,0)
    unit=hypot(ax-bx,ay-by)/580
    if unit>1.5:return
    glow(c,(mx,my),460*unit,BRASS,.15)
    dial(c,pt,342,.088*t,TEAL,False)
    for j in range(7):
        c.save()
        c.translate(mx,my)
        c.rotate(.21*j+.16*t)
        c.scale(1,.43)
        ring(c,(0,0),245*unit,BLUE,1.2,.22)
        c.restore()
    c.save()
    c.translate(mx,my)
    c.rotate(atan2(ay-by,ax-bx))
    c.scale(unit,unit)
    inscription(c,stamp,0,67,208,CREAM,7)
    ornamental(c,0,106,.82,GILT)
    ornamental(c,0,-105,.82,GILT)
    c.restore()


def rail(c,cam,needle,t):
    """The calendar is built in the horizontal XZ plane, facing the viewer."""
    at=lambda x,z:cam(x,0,z)
    lo=cam.x-2100
    hi=cam.x+2700
    for z0,z1,colors in [
        (-128,-97,['#34291F','#BC874F','#F6D69E','#694528']),
        (-97,201,['#142935','#274754','#0A1723','#1D2D38']),
        (201,232,['#966238','#FFE5B1','#70402B']),
    ]:
        g=linear(at(cam.x,z0),at(cam.x,z1),colors)
        poly(c,[at(lo,z0),at(hi,z0),at(hi,z1),at(lo,z1)],g)
        line(c,at(lo,z1),at(hi,z1),BRASS,2,.84)
    for z in [-92,-52,45,139,171,193,220,252,275]:
        line(c,at(lo,z),at(hi,z),GILT if z!=45 else WHITE,1.35,.4)
    for j in range(floor(lo/27),ceil(hi/27)):
        x=j*27
        if not -20<at(x,130)[0]<1940:continue
        lit=clamp(.54+.44*(1-abs(needle-x)/422))
        if j%10==0:
            line(c,at(x,65),at(x,198),CREAM,3,lit)
            dot(c,at(x,-55),BRASS,4.1,.94,False)
        else:
            line(c,at(x,128 if j%5 else 97),at(x,184),GILT,1.7,lit)
    line(c,at(lo,45),at(hi,45),'#142631',15)
    line(c,at(lo,45),at(hi,45),BRASS,2.2,.56)
    line(c,at(lo,45),at(needle,45),GILT,4,.86)
    x,y=at(needle,45)
    for k in range(1,5):
        line(c,at(needle-71*k,45),at(needle,45),GOLD,8+k*3,.07*(5-k))
    glow(c,(x,y),124,GOLD,.44,.64)
    glow(c,(x,y),180,GOLD,.29,.08)
    dot(c,(x,y),GOLD,10)
    dot(c,(x,y),WHITE,6,1,False)
    poly(c,[at(needle-14,167),at(needle+14,167),at(needle,79)],GOLD)


def study(c,at,k,age,radius):
    """Hand-built moving exhibits for the four plates."""
    R=radius
    u=.42+age*.95
    if k==0:
        # Thin equal-length segments in space. The tip of the white segment
        # sweeps two angles, followed by the last several orientations.
        def segment(t):
            az,el=t*2.21,.95*sin(t*1.87)
            dx=R*.76*cos(el)*cos(az)
            dy=R*.76*sin(el)
            dz=R*.76*cos(el)*sin(az)
            x=.18*R*cos(1.7*t)
            y=.19*R*sin(2.3*t)
            return at(x-dx,y-dy,-dz),at(x+dx,y+dy,dz)
        for j in range(83,0,-1):
            p,q=segment(u-j*.028)
            f=(84-j)/84
            line(c,p,q,BLUE if j>44 else TEAL if j>21 else GOLD,1.7+.87*f,
                 .15+.61*f)
        p,q=segment(u)
        line(c,p,q,CREAM,4)
        for point in (p,q):dot(c,point,GOLD,7)
    elif k==1:
        # Walk a row of A along a column of B. The four inner products
        # illuminate the four cells of C, at the front of the cube.
        row,col=divmod(int(4*age)%4,2)
        phase=(4*age)%1
        unit=106
        a=.63+.34*sin(u)
        def iso(i,j,k):
            x,y,z=(v*unit for v in (i,j,k))
            X,Z=x*cos(a)+z*sin(a),z*cos(a)-x*sin(a)
            Y,Z=y*.826-Z*.564,Z*.826+y*.564
            return at(X,Y,Z)
        for axis,colr in [(0,GOLD),(1,PINK),(2,TEAL)]:
            def face(x,y):
                return iso(*[(x,1,y),(-1,x,y),(x,y,1)][axis])
            for ix in range(2):
                for iy in range(2):
                    active=(ix==col,ix==row,iy==row and ix==col)[axis]
                    pts=[face(ix-1+x,iy-1+y) for x,y in ((.04,.04),(.96,.04),(.96,.96),(.04,.96))]
                    poly(c,pts,colr,.50 if active else .095)
                    path(c,pts+[pts[0]],colr,2.3,.93 if active else .62)
        target=iso(col-.5,row-.5,1)
        for j in (0,1):
            p,q=iso(col-.5,1,j-.5),iso(-1,row-.5,j-.5)
            for start,colr in [(p,GOLD),(q,PINK)]:
                dot(c,start,colr,6)
                path(c,[start,target],colr,1.9,.6,ease(phase,0,.66))
                dot(c,lerp(start,target,ease(phase,0,.66)),colr,4.5)
        dot(c,target,WHITE,7+5*sin(pi*phase)**2)
    elif k==2:
        from chord import CURVES
        def pt(x,y):return at(x*76-43,38*y)
        for y in (-2,0,2):
            line(c,pt(-2.36,y),pt(3.22,y),BLUE,1.6,.33 if not y else .11)
        line(c,pt(0,5.6),pt(0,-5.6),BLUE,1.6,.35)
        for curve in CURVES:
            pts=[pt(x,y) for x,y in curve if abs(y)<=5.60]
            path(c,pts,BLUE,4.3,.98)
        # The two moving abscissas are the roots left after dividing by x.
        m=.44*cos(2.31*age)
        D=sqrt(m**4+8*m+16)
        line(c,pt(-2.30,1-2.30*m),pt(3.44,1+3.44*m),CREAM,2.9)
        for x,col in ((0,GOLD),((m*m+D)/2,PINK),((m*m-D)/2,GREEN)):
            dot(c,pt(x,1+m*x),col,8.4)
    else:
        # The first nonzero term for the same rank-two curve.
        def xy(x):return at(208*x,-109+231*x*x)
        line(c,at(-222,-109),at(222,-109),GREY,2,.68)
        line(c,at(0,-159),at(0,218),GREY,1.6,.51,[6,7])
        path(c,[xy(j/100) for j in range(-101,102)],PINK,5)
        x=.63+.30*cos(3*age)
        line(c,xy(x),xy(-x),GOLD,2.8,.96,[8,7])
        for p in (xy(x),xy(-x)):dot(c,p,GOLD,7)
        dot(c,xy(0),WHITE,9.5)


def leaf(c,cam,x,k,angle,age):
    """A bound leaf with gilt edges and two brass bearings on the axle."""
    sa,ca=sin(angle),cos(angle)
    insert=ease(age,-1.18,-.74)
    name=[0,1,'p0','strong'][k]
    if page(name) is None:return
    def p(u,v,z=0):
        return cam(x+u*insert,29*insert+v*sa+z*ca*insert,-93-v*ca*insert+z*sa)
    ratio=page(name).width/page(name).height
    w=324*ratio
    def corners(extra,depth):
        a=w+extra
        return [p(-a,665+extra,depth),p(a,665+extra,depth),
                p(a,17-extra,depth),p(-a,17-extra,depth)]
    front=corners(21,0)
    back=corners(21,-30)
    if max(pt[0] for pt in front)<-60 or min(pt[0] for pt in front)>1980:return
    glow(c,p(0,342,-32),min(540,hypot(front[0][0]-front[1][0],front[0][1]-front[1][1])),
         '#DAA866',.20)
    poly(c,back,'#211A16')
    for j in range(4):
        a=front[j-1]
        b=back[j-1]
        poly(c,[a,front[j],back[j],b],linear(a,b,
            [BRONZE,GILT,'#967047','#D1B37A','#6A4434',BRASS,'#241F1C']))
    poly(c,front,'#283739')
    for pad,col,width in ((20,BRASS,3),(16,'#4F3926',1.4),(13,GILT,1.7),(3,BRONZE,3)):
        pts=corners(pad,0)
        path(c,pts+[pts[0]],col,width)
    pts=corners(0,1)
    imprint(c,name,pts)
    shade=.44*(1-sa)
    poly(c,pts,linear(pts[0],pts[3],['#173237','#6D4B39',BLACK],shade))
    if k>=2 and (PAPER/(name+'.png')).exists():
        # Gold leaf on one phrase, applied in the page's local coordinates.
        # Both sources share the same text block, but the stronger title
        # occupies two lines.
        start=1.97 if k==2 else 1.48
        length=ease(age,start,start+.52)
        intensity=ease(age,start,start+.13)*(1-ease(age,start+1.06,start+1.62))
        if intensity:
            L,R=(-139,53) if k==2 else (-101,123)
            M=mix(L,R,length)
            poly(c,[p(L,596),p(M,596),p(M,583),p(L,583)],'#EAAE40',.27*intensity)
            line(c,p(L,583),p(M,583),'#955723',2.8,.8*intensity)
    # Small corner pieces slot the paper into the leather backing.
    for u,i in ((-w,1),(w,-1)):
        for v,j in ((17,1),(665,-1)):
            pp=[p(u-6*i,v-6*j),p(u+27*i,v-6*j),p(u-6*i,v+27*j)]
            poly(c,pp,linear(pp[1],pp[2],[BRONZE,BRASS,GILT,BRASS,BRONZE]))
            dot(c,p(u+3*i,v+3*j),GILT,2,.91,False)
        lo=p(u*.74-61,2,12)
        hi=p(u*.74+61,2,12)
        line(c,lo,hi,'#111016',14)
        line(c,lo,hi,BRASS,10)
        line(c,offset2(lo,0,-2),offset2(hi,0,-2),CREAM,2,.87)
        for point in [lo,hi]:
            dot(c,point,GILT,5*insert,.9,False)


def offset2(pt,x,y):
    return pt[0]+x,pt[1]+y


def vitrine(c,cam,x,k,t,arrive):
    if abs(x-cam.x)>2260:return
    age=t-arrive
    if age<-1.18:return
    a=ease(age,-.79,.036)
    b=ease(age,-.56,.16)
    alpha=pi*.5*a+.072*sin(pi*a)**3
    # Slide the closed objects out of the brass slot before opening them.
    # Their arrival is visible even if the camera sees the station in advance.
    leaf(c,cam,x-346,k,alpha,age)
    if b>0:
        sa,ca=sin(b*pi*.5),cos(b*pi*.5)
        def at(u,v,d=0):
            scale=ease(b,0,.37)
            return cam(x+325+u*scale,43*scale+(v+327)*sa+d*ca*scale,
                       -97-(v+327)*ca*scale+d*sa)
        if -571<at(0,0)[0]<2491:
            line(c,cam(x+325,8,-88),at(0,-250),GILT,7)
            center=at(0,0)
            glow(c,center,437,TEAL if k%2==0 else PINK,.16)
            dial(c,at,314,.126*age,TEAL,True)
            if b>.36:
                with layer(c,ease(b,.36,.79)):
                    study(c,at,k,age,314)
    # Calendar legends are engraved on the front fascia of the tray.
    x1,y1=cam(x,-112,151)
    if 62<x1<1858 and y1<1046:
        title=('FEBRUARY   2025','JUNE   2025','19   DECEMBER   2026','DECEMBER   2026')[k]
        # Fade complete words before either end of a date reaches the crop.
        clearance=min(x1,1920-x1)-_engraving(title,45,6,1).get_width()/2
        a=ease(age,-.48,-.14)*ease(clearance,24,248)*(1-ease(y1,1007,1046))
        inscription(c,title,x1,y1,45,CREAM,6,a=a)


def positions(t):
    # Seconds in the recording take. The camera coasts at each feature
    # while a separate pointer continues counting the finer tick marks.
    # x, height, distance, yaw, elevation, all in desk coordinates.
    keys=[
        (0, -187, 315, 1537,.39,.26),
        (.73, 0, 290, 1650,.29,.20),
        (1.84,1458,283,1778,.20,.21),
        (3.03,1552,293,1683,.07,.144),
        (4.07,3078,283,1760,.21,.226),
        (5.29,3136,288,1698,.064,.166),
        (6.32,4590,287,1711,.17,.22),
        (6.81,4683,282,1740,.16,.23),
        (7.95,6102,283,1740,.163,.156),
        (9.17,6036,307,1604,.068,.125),
        (10.21,5756,569,284,0,0),
        (11.54,5756,551,290,0,0),
        (12.52,6201,290,1794,.163,.229),
        (13.38,7776,286,1757,.157,.152),
        (14.04,7659,301,1527,.121,.13),
        (15.07,7430,570,273,0,0),
        (16.01,7430,556,293,0,0),
        (16.64,7760,272,1781,-.076,.236),
        (17.60,6102,276,1750,-.157,.203),
        (18.41,5756,368,1393,0,0),
    ]
    for i,pt in enumerate(keys[1:],1):
        if pt[0]>=t:break
    prev=keys[i-1]
    f=ease(t,prev[0],pt[0])
    x,h,d,yaw,pitch=[mix(u,v,f) for u,v in zip(prev[1:],pt[1:])]
    # The perceived size of a leaf changes linearly in log focal distance.
    d=prev[3]*(pt[3]/prev[3])**f
    return Camera(x,h,d,yaw,pitch)


def exhibition(c,t):
    cam=positions(t)
    background(c,cam,t)
    close=1-ease(cam.d,420,1170)
    if close<1:
        # The motion of the pin remains distinct from the lens moving in.
        pin=cam.x+close*(346.0)+56*sin(2.17*t)
        rail(c,cam,pin,t)
        year(c,cam,0,'2025',t)
        year(c,cam,4590,'2026',t)
    for j,(x,when) in enumerate([(1458,1.89),(3078,4.095),(6102,8.04),(7776,13.37)]):
        if close and abs(cam.x-x)>1110:continue
        vitrine(c,cam,x,j,t,when)
    # Soft vignette on the distant edge. Keep the paper title clean.
    if close<.999:
        fade=cairo.LinearGradient(0,0,1920,0)
        for x,a in [(0,.88),(.14,0),(.86,0),(1,.88)]:
            fade.add_color_stop_rgba(x,.008,.022,.041,a*(1-close))
        c.set_source(fade)
        c.paint()


@lru_cache(20)
def stock(name):
    """Pre-toned paper surfaces for the fan and page mosaic."""
    with Image.open(PAPER/(name+'.png')) as src:
        u=src.convert('L')
        if name!='all':
            u.thumbnail((710,916),Image.Resampling.LANCZOS)
    if name=='all':
        u=u.resize((3356,1646),Image.Resampling.LANCZOS)
    pix=np.asarray(u)
    b=np.empty((u.height,u.width,4),np.uint8)
    b[:,:,3]=255
    for j,level in enumerate((.922,.978,.996)):
        b[:,:,j]=pix*level
    return cairo.ImageSurface.create_for_data(b,cairo.FORMAT_RGB24,u.width,u.height)


def fan(c,t):
    """A perspective match cut from the first manuscript to the folio.
    Its open leaves turn into columns of the atlas, ordered left to right.
    """
    spread=ease(t,18.41,19.65)
    fold=ease(t,19.76,21.24)
    if fold>=1:return
    scale=(1-.38*spread)*exp(-3.02*fold)
    width=577*scale
    for j in list(range(7,0,-1))+[0]:
        if j>0 and spread==0:continue
        for sign in ([-1,1] if j else [0]):
            n=2*j-int(sign==1)
            name=f'p{n}'
            if not (PAPER/(name+'.png')).exists():continue
            img=stock(name)
            turn=ease(t,18.41+(7-j)*.063,19.28+(7-j)*.069)*(1-fold)
            angle=.156*j*turn*sign
            h=width*img.get_height()/img.get_width()
            x=960+29*j*sign*turn
            y=538+225*spread*(1-fold)+h*.5*(1-spread)+31*turn
            c.save()
            c.translate(x,y)
            c.rotate(angle)
            c.translate(-width/2,-h)
            c.scale(width/img.get_width(),width/img.get_width())
            w,H=img.get_width(),img.get_height()
            c.rectangle(-4,-4,w+8,H+8)
            paint(c,'#3A2817',1)
            c.fill()
            c.rectangle(0,0,w,H)
            c.clip()
            c.set_source_surface(img,0,0)
            c.paint()
            # Include the falloff of the shadow cast by the next page.
            if j:
                g=cairo.LinearGradient(0,0,w,0)
                for u,shade in ((0,.06),(.11,.09),(.28,.29),(.46,.39),(1,.46)):
                    g.add_color_stop_rgba(1-u if sign>0 else u,.04,.03,.02,shade*turn)
                c.set_source(g)
                c.paint()
            c.restore()


def mosaic(c,t):
    """Physically place all 896 different paper thumbnails, in page order."""
    if t<20.43 or not (PAPER/'all.png').exists():return
    atlas=stock('all')
    sx=30.0
    sy=atlas.get_height()*56*sx/(16*atlas.get_width())
    X=960-28*sx
    Y=488-8*sy
    if t<22.98:
        # The stacks slide out from the middle, far stacks first.
        for col in [j for pair in range(28) for j in (pair,55-pair)]:
            side=1 if col>=28 else -1
            dist=abs(col-27.5)
            start=20.43+.066*(27.5-dist)
            f=ease(t,start,start+.758)
            if not f:continue
            x=960+side*dist*sx*f
            y=Y+26*(1-f)
            c.save()
            c.translate(x,y)
            c.scale(max(.03,f),1+.08*(1-f))
            c.translate(-sx*.5,0)
            c.rectangle(0,0,sx,sy*16)
            c.clip()
            c.translate(-col*sx,0)
            c.scale(56*sx/atlas.get_width(),16*sy/atlas.get_height())
            c.set_source_surface(atlas,0,0)
            c.paint()
            c.restore()
    else:
        c.save()
        c.translate(X,Y)
        c.scale(56*sx/atlas.get_width(),16*sy/atlas.get_height())
        c.rectangle(0,0,atlas.get_width(),atlas.get_height())
        c.clip()
        c.set_source_surface(atlas,0,0)
        c.paint()
        c.restore()
    # Two hairline dimension marks record the exact dimensions of the wall.
    a=ease(t,22.69,23.48)
    if a:
        line(c,(X,Y-21),(X+56*sx*a,Y-21),BRASS,1.9,a)
        line(c,(X-22,Y),(X-22,Y+16*sy*a),BRASS,1.9,a)
        for j in range(57):
            x=X+j*sx
            line(c,(x,Y-21),(x,Y-21-7-7*(j%8==0)),GILT,1.75,a)
        for j in range(17):
            y=Y+j*sy
            line(c,(X-22,y),(X-22-8-7*(j%4==0),y),GILT,1.75,a)
        for x,y in [(X,Y-21),(X+56*sx,Y-21),(X-22,Y),(X-22,Y+16*sy)]:
            dot(c,(x,y),GILT,4,a,False)
        for sign in [-1,1]:
            ornamental(c,960+sign*475,979,1.01,GILT,a)
        tex(c,r'56\times 16=896',(960,977),66,CREAM,ease(t,23.17,23.87))


def lead(c,t):
    """Normalized 763-frame opening, with the cut into the next paragraph."""
    seconds=25.4*t
    if seconds<=18.41:
        exhibition(c,seconds)
        return
    if not (PAPER/'all.png').exists():
        # A checkout without the separate paper texture pack can still
        # preview the geometry and timing of the introduction.
        tex(c,r'56\times16=896',(960,496),95,CREAM)
        ornamental(c,960,603,1.3,GILT)
        return
    a=ease(seconds,18.41,18.94)
    if a<1:
        exhibition(c,18.41)
    if a>0:
        c.set_source_surface(backdrop(),0,0)
        c.paint_with_alpha(a)
    mosaic(c,seconds)
    fan(c,seconds)


def leave_library(c,t):
    """A handful of page centers survive, becoming the first coordinate dots."""
    if t>=.23:return
    f=ease(t,0,.078)
    if f<1:
        c.set_source_surface(backdrop(),0,0)
        c.paint()
        if (PAPER/'all.png').exists():
            mosaic(c,25.4)
        else:
            tex(c,r'56\times16=896',(960,496),95,CREAM)
            ornamental(c,960,603,1.3,GILT)
        paint(c,BLACK,f)
        c.paint()
    if 0<t<.23:
        # The white thumbnails with a common row or column become a tiny
        # horizontal and vertical basis at the two ends of the rank formula.
        combine=ease(t,.006,.084)
        a=ease(t,.003,.024)*(1-ease(t,.176,.225))
        for i in range(-5,6):
            for j in range(-4,5):
                x,y=960+30*i-15,488-51.51*j+25.755
                for sign,color in ((-1,GOLD),(1,PINK)):
                    p=lerp((x+456*sign,y),(960+sign*780+20*i,540-20*j),combine)
                    hot=(j==0 or i==0) if sign<0 else abs(j-i*i*.25)<.4
                    dot(c,p,color if hot else GREY,4.4 if hot else 2.4,
                        a*(.98 if hot else .48),False)
