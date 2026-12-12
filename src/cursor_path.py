"""The single cursor, from the RGB screen to the last keystroke.
Coordinates are measured in picture heights from the optical centre, y up.
t follows the camera. now is the time of the audio and the text.
"""
from math import cos, sin, exp, pi, log
from timeline import FPS

def ease(a,b,t):
    u=min(1.,max(0.,(t-a)/(b-a)))
    return u*u*(3.-2.*u)
def mix(a,b,u):
    return a+(b-a)*u

REPLIES=('没有。','但我见过你们看见它的样子。')
from score_sync import BEATS
from light import light
TEXT_X=703
LINES=(313,529)
OFFSET=.005
def origins(line):
    # The text texture is a 2500 x 708 oversampled plate.
    return ((TEXT_X-1250+9)/1608.,OFFSET+(354-LINES[line]+30.5)/1608.)

def writing(now,advances):
    s=lambda a,b:ease(a,b,now)
    def pen(line):
        x,y=origins(line)
        for tm,dx in zip(BEATS[line],advances[line]):
            x+=dx*s(tm-.124,tm)
        return x,y
    rise=s(249.87,252.31)
    x0,y0=pen(0)
    x1,y1=pen(1)
    # Step down to the next empty line first, clear of both languages.
    end=x0
    x=mix(0.,x0,rise)
    y=mix(-.081,y0,rise)+.024*sin(pi*rise)
    if now>=256.40:
        x=mix(end,x1,s(256.94,257.80))
        y=mix(y0,y1,s(256.4,257.18))
    travel=s(272.53,273.44)
    x*=1.-travel
    y*=1.-travel
    h=mix(.03,.0226,rise)*(1.-.83*s(272.35,273.44))
    if now>=274.:
        x=y=0.
        h=.031
    return x,y,h

def eye(t):
    # The camera keeps moving until the last audible frame. At 104 s the
    # isolated tap returns to that exact point without extrapolating.
    t=min(t,101.75-1./FPS)
    u=ease(86.55,89.96,t)
    return .14*sin(t*1.14)*u,mix(-.141,.09*sin(t*1.4),u)

def sash(t):
    # Project the intersection of the two wooden muntins using windowLight().
    u=ease(145.2,146.9,t)
    k=mix(1.,.879,ease(155.,162.,t))
    oldx=.44+(.028*(t-141.)-.46*.198)/.99
    newx=.48+.04*sin(t*.35)/k
    return mix(oldx,newx,u),mix(.075+.198/.99,.07+.198/k,u)

def vanishing(t):
    return .26*cos(.17*(t-168.))*(1.-ease(184.,189.8,t))

def cursor_at(t,horizon,now,advances):
    f=round(now*FPS)
    return (*geometry(t,horizon,now,advances),light(f))

def geometry(t,horizon,now,advances):
    s=lambda a,b:ease(a,b,t)
    if t<18.:
        # The number of lit pixels is fixed. Only their projected size changes.
        h=62.*exp(log(.034/62.)*(.5-.5*cos(pi*min(1.,t/8.86))))
        y=-.108*s(8.,9.)
        return 0.,y,h
    if t<56.:
        # Hit the water at (0,-.117). Stay at the centre of the ripples
        # throughout the title. The side current begins when the sea appears.
        lift=s(18.,23.)
        drift=s(36.3,45.4)
        x=-.056*sin(pi*lift)+(-.51+.28*s(38.,56.))*drift
        y=-.108+.255*lift-.264*s(23.,25.625)
        y=mix(y,-.07+.036*sin(t*1.26),s(36.35,41.8))
        h=.034-.026*s(18.,25.7)
        h=mix(h,.027+.007*sin(.38*t),s(36.4,41.2))
        return x,y,h
    if t<76.:
        x=-.23+.62*s(56.,71.)-.39*s(71.,76.)
        y=-.07-.141*s(56.,61.)+mix(.036*sin(t*1.26),.025*sin(t*1.28),s(56.,59.))*(1.-s(71.,76.))
        h=mix(.027+.007*sin(t*.38),.024,s(56.,59.))
        return x,y,h
    if t<86.55:
        return 0.,-.211+.07*s(76.,84.),.024
    if t<101.75:
        # The tunnel and its near particle rings are bound to this same point.
        x,y=eye(t)
        h=.024+.051*s(86.9,88.07)-.059*s(88.07,90.22)+.457*s(100.90,101.75)
        return x,y,h
    if t<120.:
        x,y=eye(t)
        if now<104.:return x,y,.021
        x=mix(x,.08*sin(.36*t),s(107.,113.))*(1.-s(115.,120.))
        y=mix(y,.057+.72*.252*.28,s(107.,119.8))
        h=.021-.013*s(107.,116.)+.0025*s(117.,120.)
        return x,y,h
    if t<164.:
        # Top of the orrery, one circuit on the gold track, then the
        # intersection of the window frame. Hide behind the wood, not in air.
        r=.252*(.28+.72*s(120.,124.))*(1.-.97*s(132.5,137.))
        phase=2*pi*s(120.,134.)
        u=s(134.14,138.85)
        px,py=sash(t)
        x=1.31*r*sin(phase)
        y=.057+.72*r*cos(phase)+.18*x
        x=mix(x,px,u)
        y=mix(y,py,u)-.037*sin(pi*u)
        h=mix(.0105,.0058,u)
        return x,y,h
    if t<192.:
        # Follow the mullion down and out with the falling letters. The centre
        # of the ten shadows becomes the point where the sun will rise.
        px,py=sash(t)
        x=mix(px,vanishing(t),s(165.2,168.75))
        ground=mix(.066+.064*sin((t-168.)*.15),horizon,s(187.,188.))
        y=mix(py,ground-.23*(1.-s(171.,189.95)),s(164.,168.74))
        h=.0058+.0192*s(164.93,169.4)-.021*s(169.4,189.8)
        return x,y,h
    if t<234.:
        # The reflection advances from the same spot towards the foreground.
        # The foreground light is occluded as the sun passes behind it.
        u=s(192.7,200.16)
        x=-.175*u*(1.-s(200.16,215.))
        y=mix(horizon-.196*u,-.081,s(201.,215.))
        y+=.009*sin(.83*t)*u*(1.-s(202.,212.))
        h=.004+.026*s(193.,200.)+.004*sin(t*.53)*u*(1.-s(209.,216.))
        return x,y,h
    return writing(now,advances)
