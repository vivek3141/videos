"""Move the conic under a fixed secant, then use the known root.

With u measured from the gold point, k u² + y² = 2u passes through it
for every k. The secant y = 3u/2 meets all the shapes used here twice.
The last ellipse tilts so that the missing vertical secant actually gets
a second affine point. Its equation after translation is
x² + xy + y² = 2x + y.
"""
from math import atan, cos, sin, sqrt, pi

import cairocffi as cairo
import numpy as np

from instruments import formula
from ink import (BLUE, FAINT, GOLD, GREY, PINK, TEAL, WHITE, clip, dot, ease,
                 layer, lerp, line, mix, paint, path, ring, tex)


GENERAL = r'Ax^2+Bxy+Cy^2+Dx+Ey+F=0'
REDUCED = r'Ax^2+Bxy+Cy^2+Dx+Ey=0'
EXAMPLE = r'x^2+xy+y^2-2x-y=0'
# (base x, base y, scale, left, right, top, bottom)
START = (203, 542, 325, 68, 1000, 98, 981)
WIDE = (842, 590, 163, 88, 1832, 102, 996)
PANELS = ((104, 576, 110, 62, 607, 241, 930),
          (751, 576, 108, 695, 1227, 241, 930),
          (1670, 576, 76, 1313, 1865, 241, 930))
PLOT = (224, 550, 292, 68, 953, 100, 997)
RIGHT = 1427


def ramp(t, a, b, c, d):
    return ease(t,a,b)*(1-ease(t,c,d))


def move(v, w, u):
    return tuple(mix(a,b,u) for a,b in zip(v,w))


def at(view, x, y):
    return view[0]+x*view[2], view[1]-y*view[2]


def axes(c, view, shift=1, opacity=1):
    px,py,s,l,r,top,bottom = view
    ox = px + shift*s
    line(c,(l,py),(r,py),FAINT,2.7,opacity)
    line(c,(ox,top),(ox,bottom),FAINT,2.7,opacity)
    for j in range(-8,9):
        if j == 0:
            continue
        x,y = ox+j*s, py-j*s
        if l+10<x<r-10:
            line(c,(x,py-7),(x,py+7),FAINT,2.5,opacity)
        if top+10<y<bottom-10:
            line(c,(ox-7,y),(ox+7,y),FAINT,2.5,opacity)


def pulse(c, pos, color, phase):
    if 0<phase<1:
        ring(c,pos,20+33*phase,color,3.3,sin(pi*phase))


def beam(c, view, angle, point, weight=1):
    px,py,s,l,r,top,bottom = view
    u,v = cos(angle),-sin(angle)
    with clip(c,l,top,r-l,bottom-top):
        back = mix(470,42,ease(s,194,292))
        line(c,(px-back*u,py-back*v),(px+2400*u,py+2400*v),WHITE,3.8,.94*weight)
        line(c,(px,py),point,WHITE,4.8,weight)
    dot(c,(px,py),GOLD,14,weight)
    dot(c,point,PINK,14,weight)


def branches(c, view, k, tilt=0, opacity=1):
    """Trace both branches separately. Parameterize by y near k=0
    so the far vertex can go to infinity without a change in sampling."""
    px,py,s,l,r,top,bottom = view
    with clip(c,l,top,r-l,bottom-top):
        if k>.015:
            # Tilt only the unit circle. This exact linear map preserves
            # the gold point and sends the unit circle to the final ellipse.
            c.save()
            c.translate(px+s/k,py)
            skew = tilt/sqrt(3)
            height = (1+tilt*(2/sqrt(3)-1))*sqrt(k)
            c.transform(cairo.Matrix(1,0,skew*k,height,0,0))
            # Draw a path in local coordinates but stroke in film coordinates.
            c.arc(0,0,s/k,0,2*pi)
            c.restore()
            paint(c,BLUE,opacity)
            c.set_line_width(5.9)
            c.stroke()
        else:
            reach = max(py-top,bottom-py)/s+.06
            y = np.linspace(-reach,reach,340)
            root = np.sqrt(1-k*y*y)
            x = y*y/(1+root)
            path(c,list(zip(px+s*x,py-s*y)),BLUE,5.9,opacity)
            if k<0 and px+s*2/k>=l-8:
                path(c,list(zip(px+s*(1+root)/k,py-s*y)),BLUE,5.9,opacity)


def secant(c, view, k, slope=1.5, tilt=0, axis=1, opacity=1, flash=0):
    if opacity<=0:
        return
    with layer(c,opacity):
        axes(c,view,axis,.84)
        branches(c,view,k,tilt)
        if tilt:
            # Unit circle coordinates (u,v) = (x+h*y, y/b).
            b = 1+tilt*(2/sqrt(3)-1)
            h = tilt/(sqrt(3)*b)
            x = 2*(1+h*slope)/((1+h*slope)**2+(slope/b)**2)
        else:
            x = 2/(k+slope*slope)
        q = at(view,x,slope*x)
        beam(c,view,atan(slope),q)
        pulse(c,q,PINK,flash)


def family(c,t):
    """Keep the line and point locked while the second intersection slides."""
    from curves import slopes
    fade = ease(t,0,.071)
    if fade<1:
        with layer(c,1-fade):
            slopes(c,1)
    u = ease(t,.034,.214)
    k = (1-.5*ease(t,.285,.381)-.5*ease(t,.421,.500)
         -ease(t,.529,.610))
    # Slide the hyperbola into the last panel before revealing the two
    # earlier examples. Their axes never cut through the general equation.
    split = ease(t,.64,.768)
    view = move(move(START,WIDE,u),PANELS[2],split)
    flash = sum(ease(t,a,a+.069) for a in (.38,.5,.61))
    secant(c,view,k,.5+u,opacity=fade,flash=flash%1)
    pulse(c,view[:2],GOLD,ease(t,.186,.286))
    secant(c,PANELS[0],.5,opacity=ease(t,.714,.781),flash=ease(t,.807,.906))
    secant(c,PANELS[1],0,opacity=ease(t,.765,.824),flash=ease(t,.841,.94))
    pulse(c,at(PANELS[2],1.6,2.4),PINK,ease(t,.875,.975))
    tex(c,GENERAL,(960,111),62,BLUE,ease(t,.751,.825))


def general_solution(c,t,labels=1):
    """Translate the axes. The vanished constant makes the origin a factor."""
    u=ease(t,.053,.179)
    retire = 1-ease(t,0,.061)
    if retire:
        secant(c,PANELS[1],0,opacity=retire)
        secant(c,PANELS[2],-1,opacity=retire)
        tex(c,GENERAL,(960,111),62,BLUE,retire)
    tilt=ease(t,.18,.265)
    shift=1-ease(t,.233,.370)
    # Keep the entire ellipse within the viewport during the close-up.
    view = move(PANELS[0],PLOT,u)
    secant(c,view,.5+.5*u,tilt=tilt,axis=shift)
    pulse(c,PLOT[:2],GOLD,ease(t,.245,.388))
    tex(c,'(0,0)',(117,643),48,GOLD,ease(t,.369,.421))
    tex(c,GENERAL,(RIGHT,117),51,BLUE,ramp(t,.11,.19,.465,.523))
    tex(c,'F=0',(RIGHT,276),58,GOLD,ramp(t,.36,.413,.487,.552))
    tex(c,REDUCED,(RIGHT,117),54,BLUE,labels*ease(t,.529,.582))
    tex(c,'y=mx',(RIGHT,276),61,TEAL,labels*ease(t,.555,.618))
    # The two x factors glow together before one becomes the known root.
    # Cuts are in whitespace of the complete TeX masks at 49 and 45 px.
    w = ramp(t,.61,.665,.756,.785)
    accent = GOLD if t>=.685 else WHITE
    formula(c,r'(A+Bm+Cm^2)x^2+(D+Em)x=0',(RIGHT,440),49,
            (-37,18,294,331),(WHITE,accent,WHITE,accent,WHITE),(w,)*5)
    w = labels*ease(t,.79,.834)
    formula(c,r'x\bigl((A+Bm+Cm^2)x+D+Em\bigr)=0',(RIGHT,440),45,
            (-346,296),(GOLD,WHITE,WHITE),(w,)*3)
    tex(c,r'x=0',(RIGHT,591),56,GOLD,labels*ease(t,.815,.874))
    pulse(c,PLOT[:2],GOLD,ease(t,.804,.891))
    tex(c,r'x=-\dfrac{D+Em}{A+Bm+Cm^2},\qquad y=mx',
        (RIGHT,806),56,PINK,labels*ease(t,.867,.963))
    pulse(c,at(PLOT,14/19,21/19),PINK,ease(t,.886,.992))


def second(angle):
    """Intersect (x,y) = h(cos θ, sin θ) with the translated ellipse.
    Directions remain well-conditioned all the way to the vertical."""
    u,v=cos(angle),sin(angle)
    h=(2*u+v)/(1+u*v)
    return h*u,h*v


def sweep(c,t):
    from curves import slopes
    if t < .046:
        general_solution(c,1,1-ease(t,0,.046))
        return
    fade=ease(t,.958,1)
    if fade:
        with layer(c,fade):
            slopes(c,1)
    if fade>=1:
        return
    labels=ease(t,.046,.096)*(1-ease(t,.889,.929))
    with layer(c,1-fade):
        view=PLOT
        axes(c,view,ease(t,.909,.971),.84)
        branches(c,view,1,1)
        tex(c,'(0,0)',(117,643),48,GOLD,1-ease(t,.878,.915))
        stops=[(.062,.122,1),(.147,.192,.5),(.215,.264,0),
               (.281,.335,-.5),(.368,.474,1)]
        angle=atan(1.5)
        for beg,end,m in stops:
            angle=mix(angle,atan(m),ease(t,beg,end))
        turn=ease(t,.635,.75)
        angle=mix(angle,pi/2,turn)
        q=at(view,*second(angle))
        # Each arriving ray stays tied to its second point.
        for j,m in enumerate((1.5,1,.5,0,-.5)):
            when=stops[j][0]
            alpha=ramp(t,when,when+.03,.396,.472)
            target=at(view,*second(atan(m)))
            line(c,view[:2],target,TEAL,2.6,.52*alpha)
            dot(c,target,PINK,8,alpha,False)
        beam(c,view,angle,q)
        tex(c,EXAMPLE,(RIGHT,129),57,BLUE,labels)
        tex(c,r'y=mx',(RIGHT,294),61,TEAL,labels*(1-ease(t,.6,.652)))
        tex(c,r'x=\dfrac{2+m}{1+m+m^2},\qquad y=mx',
            (RIGHT,513),59,PINK,labels*(1-ease(t,.345,.416)))
        for beg,end,token in [(.078,.124,'1'),(.141,.191,r'\tfrac12'),
                              (.209,.263,'0'),(.28,.332,r'-\tfrac12')]:
            tex(c,'m='+token,(RIGHT,738),53,TEAL,ramp(t,end-.018,end,beg+.071,beg+.091))
        read=ramp(t,.442,.487,.595,.635)
        p=at(view,1,1)
        foot=at(view,1,0)
        line(c,p,foot,PINK,3,read,[9,8])
        line(c,view[:2],foot,TEAL,4,read)
        tex(c,'(1,1)',(674,251),48,PINK,read)
        tex(c,'1',(370,597),46,TEAL,read)
        tex(c,'1',(555,405),46,PINK,read)
        tex(c,r'm=\dfrac{y}{x}=\dfrac{1}{1}=1',(RIGHT,525),65,WHITE,
            ramp(t,.492,.544,.604,.637))
        pulse(c,p,PINK,ease(t,.471,.546))
        tex(c,'x=0',(RIGHT,300),62,TEAL,labels*ease(t,.673,.736))
        tex(c,r'y^2-y=0',(RIGHT,467),60,WHITE,labels*ease(t,.73,.78))
        tex(c,'y(y-1)=0',(RIGHT,625),59,WHITE,labels*ease(t,.781,.818))
        tex(c,'(0,1)',(111,184),48,PINK,labels*ease(t,.76,.811))
        tex(c,r'(0,0),\quad(0,1)',(RIGHT,805),59,PINK,labels*ease(t,.809,.851))
        pulse(c,at(view,0,1),PINK,ease(t,.79,.877))
