import numpy as np,sys,math
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"src"))
import film
from cursor_path import cursor_at, vanishing, sash, REPLIES, LINES, BEATS, origins
from timeline import LENGTH, FPS, camera, runtime
from math import sin
advances=tuple(tuple((film.font(82).getlength(ch)+3.)/1608. for ch in line) for line in REPLIES)
def check(now):
    t=camera(now)
    s=lambda a,b:film.S(a,b,t)
    horizon=.126+.063*sin(t*.29) if t<70 else -.106
    if t>180:horizon=.121-.183*s(191,206)-.052*s(209,224)
    if 180.<t<195.:horizon=film.mix(.066+.064*sin((t-168.)*.15),horizon,s(188.,192.))
    return np.array(cursor_at(t,horizon,now,advances))
p=np.stack([check(t/FPS) for t in range(LENGTH*FPS)])
assert np.all(np.isfinite(p))
assert np.all(np.abs(p[:,:2]) < [.68,.40])
diff=np.linalg.norm(np.diff(p[:,:2],axis=0),axis=1)*804
for t1,t2 in [(0,86),(86,102),(102,141),(141,183),(183,210),(210,247),(247,252),(252,265),(265,291)]:
    key=t1*FPS+np.argmax(diff[t1*FPS:t2*FPS])
    print(t1,t2,'peak shift',round(diff[key],2),'px/frame at',round(key/FPS,3))
for frame0,frame1,tag in [(2441,2496,'storm'),(5927,5928,'silhouette'),(273*FPS+11,289*FPS,'echo')]:
    d=np.linalg.norm(p[frame0,:2]-p[frame1,:2])*804
    assert d<.05,tag
    print(tag,'discrepancy px',round(d,4))
for k in [18.,56.,76.,86.55,101.75,104.,120.,164.,192.,234.]:
    a=runtime(k)
    shift=804*np.linalg.norm(check(a-.00001)[:2]-check(a)[:2])
    assert shift<.03,(k,shift)
for line,time in enumerate(BEATS):
    for n,beat in enumerate(time):
        target=np.array(origins(line))+[sum(advances[line][:n+1]),0]
        assert np.linalg.norm(check(beat)[:2]-target)<1.e-6
print('All positions continuous. 16 letters and punctuation in sync.')

from light import WAITS
from score_sync import beat_phase,SR,DOWNBEATS,TAPS
level=p[:,3]
def ix(a,b):return level[round(a*24):round(b*24)]
for n in DOWNBEATS+TAPS:
    assert beat_phase(n*FPS//SR)==0.
stops=np.zeros(len(p),bool)
for start,stop in WAITS:
    for i in range(start,stop):
        assert list(ix(i,i+1))==[1.]*12+[0.]*12
        stops[i*24+12:(i+1)*24]=True
for a,b in [(101.75,104.),(149.,178.+1/24),(208.5,211.5+1/24),(273.917,289),(290,291)]:
    stops[round(a*24):round(b*24)]=True
assert np.array_equal(level==0,stops),np.flatnonzero((level==0)!=stops)[:30]
for a,b in [(8,13),(18,22),(40,55),(107,118),(187,198),(249,255),(256,268)]:
    for j in range(a,b):
        v=ix(j,j+1)
        assert v.min()>=.29 and v.max()-v.min()>.19 and v[0]==v.max(),(j,v)
for a,b in [(23,25.45),(28,36),(59,74),(88,100.9),(124,138),(214,247)]:
    assert np.ptp(ix(a,b))<1e-5,(a,b)
for a,b in [(7.46,8),(104.47,105),(105.47,106),(106.46,107),(247.47,248),(248.47,249),(255.47,256)]:
    assert np.linalg.norm(p[round(a*24),:2]-p[round(b*24),:2])<1e-6
assert np.linalg.norm(p[round(25.625*24),:2]-[0,-.117])<1e-5
assert np.max(abs(p[5927,:3]-p[5928,:3]))<1.e-5
assert ix(101.5,101.75).min()>1 and len(ix(101.75,104))==54
print('6,984 frames checked. Hard cycles',sum(b-a for a,b in WAITS),'seconds. Moving pen, orbit and silhouette never drop out.')
