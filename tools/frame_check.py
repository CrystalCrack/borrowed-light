import sys, pathlib
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parents[1]/'src'))
import film,bilibili, numpy as np
from timeline import CUES,LENGTH,FPS,camera
from cursor_path import cursor_at,REPLIES,BEATS,origins
from light import light
from math import sin
from PIL import Image
adv=tuple(tuple((film.font(82).getlength(ch)+3.)/1608. for ch in line) for line in REPLIES)
def transform(frame):
    now=frame/24
    t=camera(now)
    s=lambda a,b:film.S(a,b,t)
    horizon=.126+.063*sin(t*.29) if t<70 else -.106
    if t>180:horizon=.121-.183*s(191,206)-.052*s(209,224)
    if 180.<t<195.:horizon=film.mix(.066+.064*sin((t-168.)*.15),horizon,s(188.,192.))
    cur=cursor_at(t,horizon,now,adv)
    span,(x,y,h,l)=bilibili.projection(now,cur)
    assert abs(span[0]/span[1]-16/9)<1e-6
    assert l==cur[3]==light(frame)
    if 25.625<=now<247:
        assert np.isclose(span[0]*1608,3840)
        np.testing.assert_allclose(np.multiply([x,y],1608.),np.multiply(cur[:2],1608.))
    return 1920+3840*x/span[0],1080-2160*y/span[1],2160*h/span[1],l
p=np.stack([transform(f) for f in range(24*291)])
for x,y,check_h in [(2441,2496,False),(5927,5928,True),(6563,6936,False)]:
    fields=3 if check_h else 2
    print('match',x,y,p[x,:fields],p[y,:fields])
    assert np.max(abs(p[x,:fields]-p[y,:fields]))<1.e-3
all_bounds=[];bitmaps={}
for a,b,kind in CUES:
    bbox=[]
    for i in range(int(a*FPS)+1,int(b*FPS)):
        plate,(x,y),alpha,_,_,u=bilibili.label(i/FPS,a,b,kind)
        if alpha<.001:continue
        if plate not in bitmaps:bitmaps[plate]=plate.image.getbbox()
        bb=bitmaps[plate]
        if bb is None:continue
        left,top,right,bottom=bb
        w,h=plate.size
        assert 0<left<right<w and 0<top<bottom<h,(kind,bb,w,h)
        span,_=bilibili.projection(i/FPS,(0,0,0,0))
        s=3840/span[0]
        bbox.append([1920+(x+(left-w/2)*u)*s,1080+(-y+(top-h/2)*u)*s,1920+(x+(right-w/2)*u)*s,1080+(-y+(bottom-h/2)*u)*s])
    a=np.array(bbox)
    mins=a[:,:2].min(axis=0)
    margins=np.hstack([mins,np.array([3840,2160])-a[:,2:].max(axis=0)])
    all_bounds.append(margins)
    print(kind,'margins %',np.round(margins/[38.4,21.6,38.4,21.6],2))
mins=np.stack(all_bounds).min(axis=0)/[38.4,21.6,38.4,21.6]
print("worst-case % L/T/R/B",mins)
assert (mins>[5.,10.,5.,10.]).all()
print('PASS',len(p),'frames',len(all_bounds),'caption blocks',len(bitmaps),'distinct caption states')
