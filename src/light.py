"""Cursor exposure and intentional absences, in presentation time.
The camera can change speed. The percussion clock cannot.
"""
from timeline import FPS
from score_sync import drum_on,beat_phase

# The full on/off treatment belongs to the exposed caret and its short waits.
# In each interval, the second half of the beat really is empty.
WAITS=((7,8), (13,18), (104,107), (247,249), (255,256), (268,271), (289,290))

def smooth(a,b,x):
    u=min(1.,max(0.,(x-a)/(b-a)))
    return u*u*(3.-2.*u)

def light(f):
    n=f/FPS
    if any(a<=n<b for a,b in WAITS):
        return float(drum_on(f))
    s=lambda a,b:smooth(a,b,n)
    def window(a,b,c,d):
        return s(a,b)*(1.-s(c,d))
    def interpolate(a,b,x):
        return a+(b-a)*x

    # Smooth the shoulders only in the continuous shots. The peak still
    # coincides with the acoustic transient. The dim core remains trackable.
    u=beat_phase(f)
    beat=1.-smooth(.055,.58,u)+smooth(.86,1.,u)
    def pulse(lo,hi):
        return interpolate(lo,hi,beat)

    # The macro shot resolves uninterrupted. Follow the move into the
    # answer line and let the typing have the foreground.
    if n<7.:return 1.
    if n<13.:return pulse(.32,1.)
    if n<23.:
        return interpolate(pulse(.37,1.),.84,s(21.,22.9))
    # One descending drop, then one reaction at contact. Nothing competes
    # with the title while the rings spread.
    if n<36.:
        return .84-.41*s(25.63,27.6)+1.18*window(25.50,25.625,25.67,26.32)
    if n<82.:
        # The water catches the beat. The forest keeps an even pilot light.
        sea=interpolate(.43,pulse(.43,.90),s(36.,39.6))
        trees=interpolate(sea,.64,s(55.,58.))
        return interpolate(trees,.73,s(75.,78.))
    if n<88.:
        # The word 'sun' has failed to light the sky.
        ember=interpolate(.73,pulse(.17,.62),s(82.,82.91))
        return interpolate(ember,1.,s(86.,87.65))
    if n<101.75:
        # Keep the eye of the vortex legible up to the actual cut.
        return 1.+.29*s(100.90,101.71)
    if n<104.:return 0.
    if n<124.:
        return interpolate(pulse(.30,1.),.86,s(118.,123.8))
    if n<138.:
        return .86
    if n<149.:
        # Glide from the orbit to the wooden intersection, lose the star
        # behind the frame as the first recollection takes over.
        return (.86-.13*s(142.,146.))*(1.-s(146.35,149.))
    if n<178.:return 0.
    if n<185.:
        return .87*s(178.,179.57)
    if n<208.5:
        # Walk into the light. The point merges into the existing glow.
        strength=window(185.,186.5,198.,201.75)
        return interpolate(.87,pulse(.36,.98),strength)*(1.-s(206.,208.5))
    if n<211.5:return 0.
    if n<247.:
        # No flashing of the figure, its shadow or the water beneath it.
        return s(211.5,214.)
    if n<268.:
        # Keep the nib on the page all the way through the carriage return.
        return pulse(.44,1.)
    if n<274.:
        # Last mark retreats to centre. Its single exit belongs to the cut.
        return 1.-s(273.44,273.90)
    return 0.
