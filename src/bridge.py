"""Orchestration at the entrance of the reading room.
Keep the three 878 Hz cursor taps. Let the last tap ring just long enough
to hand its pitch to the first soft piano note an octave lower.
"""
from math import pi
import numpy as np

def opening(dry,send,alone,early,sr):
    first=106
    stop=114
    region=slice(first*sr,stop*sr)
    t=np.arange(sr*(stop-first),dtype=float)/sr
    def ease(u,a,b):
        z=np.clip((u-a)/(b-a),0.,1.)
        return z*z*(3.-2.*z)
    # Hold back the former opening swell. The full original string voicing
    # arrives behind the piano after its third note.
    bring=ease(t,2.94,7.55)
    weight=bring[None,:]
    for dst,click in ((dry,alone),(send,early)):
        dst[:,region]=click+weight*(dst[:,region]-click)
    def felt(start,f,a,life,attack,pan,room,partials):
        s=np.maximum(0.,t-start)
        fade=ease(s,0.,attack)*np.exp(-s/life)*(1.-ease(t,6.32,7.88))
        theta=2*pi*f*s
        y=np.zeros_like(t)
        for j,level in enumerate(partials,1):
            phase=theta*j*np.sqrt(1.+.000039*j*j)
            y+=level*np.exp(-.43*(j-1)*s/life)*(.68*np.sin(phase)+.32*np.sin(1.0016*phase+.29))
        y=y*a*fade
        for k,sig in enumerate((-1.,1.)):
            voice=y*np.sqrt(.5+.5*pan*sig)
            dry[k,region]+=voice
            send[k,region]+=voice*room

    # No additional percussion or new melody. An A at the display's pitch
    # hands over to A4, then the three notes of the incoming F chord.
    felt(.036,878.,.014,.251,.048,0.,.29,(1.,.066))
    felt(.051,439.5,.017,.52,.156,-.02,.58,(1.,.16,.026))
    velvet=(1.,.348,.11,.048,.022,.008)
    felt(1.,440.,.041,1.17,.026,.09,.74,velvet)
    felt(1.01,220.,.020,1.72,.32,-.18,.68,(1.,.192,.074))
    felt(2.,261.6256,.048,1.77,.036,-.13,.72,velvet)
    felt(2.02,440.,.020,2.05,.49,.21,.71,(1.,.28,.04))
    felt(3.,174.6141,.065,2.04,.042,-.11,.65,velvet)
    felt(3.012,87.3071,.061,2.40,.37,.03,.53,(1.,.218,.086))
    felt(4.,220.,.038,1.45,.052,.12,.59,velvet)
    felt(4.05,329.6276,.016,1.64,.5,-.12,.72,(1.,.107))
