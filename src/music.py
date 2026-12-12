"""Borrowed Light: stereo performance of an original score, no samples.
   All times are in seconds. Pitch numbers follow MIDI, A4=69.
"""
import time, math, random, json
from math import sin,cos
from pathlib import Path
import numpy as np
from scipy import signal, ndimage
from scipy.io.wavfile import write
from functools import lru_cache
root=Path(__file__).resolve().parent.parent
work=root/'work';work.mkdir(exist_ok=True)
SR=48000
# Capture the note-on sample in the same clock used by put().
# This has no effect on the performance or the random-number streams.
events=[]
def mark(kind,at,note,g):
    events.append([round(at*SR),kind,round(note,5),round(float(g),6)])
from timeline import LENGTH, MEMORY, runtime
N=SR*LENGTH
clock=time.time()
rng=np.random.default_rng(4232);rand=random.Random(616)
U=rand.uniform
dry=np.zeros((2,N),'f4')
send=np.zeros((2,N),'f4')
TAU=2*np.pi
def axis(d):
    return np.arange(round(SR*d),dtype='f4')/SR
def env(t,a,b):
    w=np.clip((t-a)/(b-a),0,1)
    return w*w*(3.-2*w)
def noise(k):
    return rng.standard_normal(k,dtype='f4')
def filter_(x,low,high):
    sos=signal.butter(2,[low,high],btype='band',fs=SR,output='sos')
    return signal.sosfilt(sos,x).astype('f4')
def unit(x):
    return x/(np.std(x)+1e-6)
def put(at,x,g=1.,p=0.,wet=.33):
    start=round(SR*at)
    if start<0:x=x[-start:];start=0
    if start>=N:return
    n=min(N-start,len(x))
    L=x[:n]*(g*math.sqrt(.5-.5*p));R=x[:n]*(g*math.sqrt(.5+.5*p))
    dry[0,start:start+n]+=L;dry[1,start:start+n]+=R
    if wet:
        send[0,start:start+n]+=L*wet;send[1,start:start+n]+=R*wet
def hz(m):return 440.*2.**((m-69)/12)
def progress(tag):print(tag,round(time.time()-clock,1),flush=True)
# The key and its shadow. Felt attack, inharmonic overtones, paired strings.
@lru_cache(maxsize=112)
def stringnote(m,touch):
    freq=hz(m);decay=np.clip(440/freq,.59,1.64)
    t=axis(5.5*decay)
    wave=t*TAU*freq
    tone=np.zeros_like(t)
    for n,r in enumerate([1.,.44,.174,.105,.095,.027,.013,.018,.007],1):
        w=wave*(n*math.sqrt(1.+.00006*n*n))
        amp=np.exp(-t*(.87+.44*n)/decay)*r
        det=.00132
        tone+=amp*(.62*np.sin(w)+.38*np.sin(w*(1.+det)+.48))
    tone*=env(t,0.,.008)
    tone+=.031*unit(filter_(noise(len(t)),530,1800))*np.exp(-t*54)*env(t,0,.002)
    if touch:
        tone+=.22*np.sin(wave*2.002+.32)*np.exp(-t*4.2)*env(t,0,.003)
        tone+=.12*np.sin(wave*4.01)*np.exp(-t*7.7)*env(t,0,.004)
    return tone*env(t,t[-1],t[-1]-.18)
def key(at,m,g=.12,p=0.,wet=.57,touch=False):
    mark("key",at,m,g)
    put(at,stringnote(m,touch),g,p,wet)
def bell(at,m,g=.055,p=.1,wet=.7):
    mark("bell",at,m,g)
    f=hz(m);t=axis(4.2);x=TAU*f*t
    amp=(np.sin(x)*np.exp(-t*1.79)+.28*np.sin(x*2.003)*np.exp(-t*2.15)+.21*np.sin(x*2.765)*np.exp(-t*4)+.1*np.sin(x*5.48)*np.exp(-t*7))
    put(at,amp*env(t,0,.012),g,p,wet)
def tick(at,g=.048,f=902.,p=.0):
    mark("tick",at,f,g)
    t=axis(.18);x=TAU*(t*f+.38*(1.-np.exp(-t*85.)))
    y=np.exp(-50*t)*(np.sin(x)+.27*np.sin(2.1*x))+.12*noise(len(t))*np.exp(-230*t)
    put(at,y*env(t,0,.001),g,p,.24)
def rise(at,m,g=.085,dur=2.):
    y=stringnote(m,True)[:round(SR*dur)][::-1]
    put(at-len(y)/SR,y,g,U(-.3,.3),.8)
def pads(at,dur,chord,g=.13,att=1.1,rel=1.7,br=.45):
    for j,m in enumerate(chord):
        freq=hz(m)
        tail=U(.9,1.14)*rel
        t=axis(dur+tail)
        en=env(t,0.,att*U(.71,1.21))*env(t,t[-1],dur-.25)
        for k in range(3):
            phase=U(0.,TAU);pan=U(-.18,.18)+(k-1)*.54
            cents=U(-1.8,1.8)+(k-1)*4.2
            vib=(.28+.72*env(t,0,.97))*np.sin(TAU*U(4.36,5.23)*t+phase)
            w=TAU*((2**(cents/1200)*freq)*t+.025*np.sin(TAU*U(.18,.45)*t+phase)+vib*.000139*freq)+phase
            tone=np.sin(w)
            # bow overtones and moving formants
            maxharm=min(10,int(4500/freq))
            for harmonic in range(2,maxharm+1):
                tone+=np.sin(w*harmonic+phase)*br*(.85+U(.07,.55))/harmonic**1.18
            weight=(.68+.65/(1.+m*.014))*(1.12 if j==0 else 1.)
            trem=.84+.17*np.sin(t*U(1.24,2.2)+phase)
            put(at+U(0.,.027),tone*trem*en,g*(.69/math.sqrt(len(chord)))*weight,pan,.46)
def solo(at,dur,m,g=.113,pan=-.12):
    mark("solo",at,m,g)
    t=axis(dur+.65)
    ph=t*TAU*hz(m)+env(t,0.,.51)*.22*np.sin(5.15*t*TAU)+.25*np.sin(2.9*t)
    x=np.sin(ph)+.39*np.sin(2*ph-.65)+.167*np.sin(3*ph)+.104*np.sin(4*ph+.4)+.053*np.sin(5*ph)
    put(at,x*env(t,0,.22)*env(t,dur+.65,dur-.1),g,pan,.63)
def hit(at,m,g=.25):
    mark("hit",at,m,g)
    t=axis(3.8);w=TAU*(t*hz(m)+1.83*(1.-np.exp(-t*16.)))
    x=(np.sin(w)+.32*np.sin(2*w)*np.exp(-5*t))*np.exp(-t*2.7)*env(t,0,.008)
    put(at,x,g,.0,.33)
    put(at,unit(filter_(noise(len(t)),53,350))*np.exp(-t*6)*env(t,0,.009),g*.13,0.,.57)
def wind(at,dur,low,high,g,attack=.5,pan=0.,wet=.25):
    t=axis(dur)
    x=unit(filter_(noise(len(t)),low,high))
    put(at,x*env(t,0,max(.002,dur*attack))*env(t,dur,dur*attack),g,pan,wet)
def birds(at,p=.6,g=.012):
    for j in range(rand.randint(2,4)):
        t=axis(.23)
        x=TAU*(t*U(1620,2320)+t*t*U(1820,4960)-t*t*t*U(8700,15700))
        put(at+j*.14,np.sin(x)*env(t,0,.03)*env(t,.19,.074),g*U(.6,1.),p,.52)
def sea(start,end,g):
    for c in [-.8,.8]:
        t=start+U(-1.,.3)
        while t<end:
            period=U(4.2,8.5)
            wind(t,period,82,450,g*U(.6,1.),.38,c,.16)
            wind(t+.8,period*.82,525,4210,g*U(.21,.38),.34,c+.1,.28)
            t+=period*U(.42,.79)
def arpeggio(at,ns,dt,g=.085):
    for k,m in enumerate(ns):key(at+k*dt+U(-.014,.014),m,g*U(.65,1.08),U(-.55,.55),.67)
def breath(at,dur,g):
    for pan in [-.75,.75]:
        wind(at,dur,42,156,g,.57,pan,.25)
        wind(at,dur,197,839,g*.36,.70,pan,.56)
        wind(at+dur*.36,dur*.64,1100,8700,g*.21,.52,pan,.72)
def statement(t0,reply=False):
    notes=[69,74,72,69,67,64] if not reply else [69,74,73,69,67,62]
    for i,(dt,m) in enumerate(zip([0,.5,1.2,1.75,2.5,3.],notes)):
        key(t0+dt,m,.151+i*.004,(-.24+.07*i),.5,True)
        key(t0+dt+.005,m-12,.064,.17-.052*i,.64)
    for k in range(2):
        tick(t0+3.67+k*.087,.072,476.+k*316.)
    if reply:
        for j,dt in enumerate([3.55,4.,4.5,5.,5.5,6.,6.75]):
            tick(t0+dt,.057,258.+j*7,.09)
progress('instrument setup')
# 00  From a dark screen
for sec in range(2,26):
    tick(sec,(.075 if sec<9 or sec>13 else .025),878.,0.)
breath(.1,6.91,.012)
pads(1.,9.,[33,45],.028,3.,3.,.19)
statement(9.)
pads(14.,10.4,[38,45,52,57],.041,3.,1.7,.31)
for j in range(44):
    tt=18.1+6.97*math.sqrt(j/44)
    bell(tt,rand.choice([74,76,79,81,86,88]),.004+j*.00052,U(-.88,.88))
breath(19.,6.68,.069)
rise(25.62,62,.147,3.8)
hit(25.62,26,.25)
t=axis(.81);put(25.61,np.sin(TAU*(325*t+678*t*t))*np.exp(-t*16.)*env(t,0,.006),.14,0.,.95)
bell(25.63,86,.082)
progress('shore')
# 26  Tidal basin, 60 BPM
sea(28.,55.,.018)
for j,(a,ch) in enumerate([
(26,[38,45,53,60,64]),(32,[34,41,50,57,60]),(38,[41,48,57,60,67]),
(44,[36,43,55,62,64]),(50,[31,43,53,58,62]),(55,[33,45,52,62,64])]):
    pads(a,5.8,ch,.068+.006*j,1.85,2.24,.35)
    key(a+.15,ch[0]+12,.092,-.15)
    key(a+1.,ch[2]+12,.094,.27)
    key(a+2.46,ch[3]+12,.078,-.26)
    if j%2:
        bell(a+3.,ch[-1]+12,.041,.51)
        key(a+3.75,ch[-2],.077,-.31)
        key(a+4.5,ch[2],.087,-.28)
for i in (29.,37.,46.,51.):tick(i,.039,878.)
for x in [(30.,3.2,69),(33.,2.,72),(35.,2.8,69),(38.,4.6,65),(47.,3.,67),(50.,4.,65)]:
    solo(*x,.037,.38)
# 56  Canopy. Audible space between clusters of leaves.
for a in (56.2,61.1,68.7,72.9):
    birds(a,U(-.83,.83),.006)
for i,(t,d,level,pan) in enumerate([(56.6,1.65,.006,-.6),(58.14,.72,.004,-.39),(61.53,2.1,.004,.08),(66.7,1.55,.006,.42),(70.15,2.46,.005,.69),(73.85,2.7,.006,.23)]):
    wind(t,d,220+23*i,2010+125*i,level,.22+.09*(i%3),pan)
    if i!=4:tick(t+.08,.023,612+rand.choice([0,201,91]),pan)
wind(55.4,19.6,82,607,.012,.36,-.6)
wind(61.2,15.,1020,3174,.0038,.34,.45)
for j,ch in enumerate([[50,57,65,69],[48,55,64,69],[46,53,62,69],[43,50,58,65]]):
    a=58.+4.*j
    pads(a,4.5,ch,.047,.93,1.69,.25)
    arpeggio(a+.16,[ch[0],ch[-1],ch[-2],ch[1],ch[2]+12],.66,.061)
    bell(a+3.15,ch[-1]+12,.026,-.61+.26*j)
progress('storm')
for a,ch in [(74,[38,45,53,60,65]),(78,[34,41,50,57,65]),(82,[33,45,52,58,64]),(86,[33,45,52,61,67])]:
    pads(a,4.,ch,[.114,.108,.029,.053][(a-74)//4],1.26,1.48,.51)
    key(a,ch[0]+12,.146 if a<82 else .064)
for i,m in enumerate([57,62,60,57,55,52]):solo(74.6+1.3*i,1.31,m,.085,.04)
for i in (83,84,85,86,87):tick(i,.031+(i-83)*.005)
breath(85.55,3.89,.085);hit(88.,26,.32)
for i in range(28):
    at=88.+i*.5
    if i%4==0:pads(at,2.2,[[38,45,52,53,69],[34,41,50,57,64],[31,38,50,58,64],[33,40,52,58,67]][i//4%4],.18,.48,.9,.91)
    if i%3==0 or i%8==0:hit(at,26 if i%8==0 else 33,.184)
    for sub in range(2):
        m=[50,57,62,64,65,64,62,57][(i*2+sub)%8]+(i//8)*3
        key(at+sub*.25,m,.109+.0005*i,U(-.62,.62),.58,True)
    wind(at,.31,480,5440,.013,.21,.63*cos(i))
    if i%2==1:wind(at-.17,1.34,91,560,.064,.5,sin(i)*.8)
breath(91.,9.81,.066);breath(97.7,4.9,.139)
rise(101.76,64,.22,2.2)
# 54 frames. Erase all pending tails before adding the return of the cursor.
dry[:,int(101.75*SR):]=0.
send[:,int(101.75*SR):]=0.
progress('library')
for i in range(104,125):
    level={104:.076,105:.056,106:.048,107:.05}.get(i,.063-i%3*.009)
    tick(i,level*(1.-.7*max(0.,(i-119)/5.)),878.,.09*sin(i))
    if i in (110,115,118):tick(i+.292,.013,660.,.56*cos(i))
# Keep an untouched stem of the cursor so the music can join it gradually.
taps=dry[:,106*SR:114*SR].copy()
tap_room=send[:,106*SR:114*SR].copy()
for a,d,ch,g in [(106,3.,[31,43,50,57],.046),(109,6.,[29,41,48,57],.062),
                 (115,4.,[28,40,47,55,62],.071),(119,6.,[33,40,52,57,64],.054)]:
    pads(a,d,ch,g,2.64 if a==106 else 2.2,1.58,.38)
for a,d,pan in [(108.1,.9,-.31),(111.6,1.64,.6),(116.23,.56,.47),(117.6,1.19,-.38),(121.03,1.97,-.62)]:
    wind(a,d,763,4018,.0019 if a<114 else .0044,.38,pan)
for a,m,w in [(108,65,.48),(109,69,.74),(111,72,.92),(115.6,76,.61),(118.,69,.89),(120.75,74,1.),(123.2,76,.91)]:
    rise(a,m,.057*w,1.3);bell(a,m,.043*w,.57)
from bridge import opening
opening(dry,send,taps,tap_room,SR)
del taps, tap_room
breath(117.,8.,.035)
for i in range(13):
    bell(125.1+i*.096,57+2*i,.026+.005*i/12,cos(i*.36)*.65)
pads(125.,14.3,[45,57,64,71,76],.031,2.,2.7,.1)
for i in range(7):
    bell(127.+i*1.7,[81,76,74,72,69,65,62][i],.031,.65*cos(i))
for i in range(5):tick(136+i,.043-.004*i,878.)
rise(142.94,62,.067,2.85)
# 143  Window. Changes of harmony follow the events in each memory.
progress('window')
for j,(a,d,ch) in enumerate([
 (143,6,[38,45,53,57,64]),(149,6,[36,43,52,55,62]),(155,6.5,[34,41,50,57,60]),
 (161.5,6.5,[41,48,53,60,69]),(168,7.24,[31,43,50,59,62]),
 (MEMORY['mem3'],5.76,[35,42,50,57,66]),(181,4.,[33,45,52,62,64])]):
    pads(a,d,ch,[.052,.049,.043,.059,.038,.060,.055][j],1.9,2.16,.26)
    key(a+.056,ch[0]+12,.098,-.28)
    if j in (0,3,5):
        arpeggio(a+.24,[ch[2],ch[3],ch[4],ch[2]+12],.42,.066)
    else:
        key(a+.51,ch[2],.076,.05)
        key(a+1.36,ch[3],.063,.27)
    if j in (1,2,4,6):key(a+2.7,ch[-1]+12,.049,.3)
    if j in (1,3,5):key(a+4.27,ch[3]+12,.058,-.19)
for a,d,m,v in [(143.88,2.42,69,.037),(146.75,1.22,67,.033),(MEMORY['mem1']+.17,3.5,64,.040),
                (MEMORY['mem2']-.3,3.62,72,.046),(163.9,1.15,69,.044),(165.08,2.02,67,.037)]:
    solo(a,d,m,v)
wind(157.9,4.75,165,1431,.0088,.55,.36)
wind(159.6,3.2,927,2200,.0029,.46,-.36)
birds(163.41,.48,.0054);birds(164.33,.57,.003)
for j,(t,m) in enumerate([(168.81,86),(170.11,81),(171.24,78),(172.94,83),(175.24,86),(176.3,90),(177.75,88),(179.46,81),(180.68,78)]):
    bell(t,m,.021+.002*(j%4)+.017*(j==4),.33+.3*sin(j*.75),.55)
breath(179.45,6.1,.038)
progress('shadows')
# The pulses follow the actual position of the shadows on the retimed camera.
for j,ch in enumerate([[38,45,52,54,69],[35,42,50,57,66],[31,38,50,59,66],[33,40,52,62,69],[35,42,54,62,69],[33,45,52,61,64,71]]):
    a=185.+4*j
    pads(a,4.1,ch,.078+j*.016,1.29,1.2,.59)
    arpeggio(a,[ch[0]+12,ch[2],ch[3],ch[4],ch[2],ch[3],ch[4],ch[-1]+12],.5,.042+j*.009)
    hit(a,26 if j%2==0 else 33,.088+j*.019)
    if j>=3:solo(a,3.7,[66,71,73][j-3],.073,.18)
for j in range(10):
    tick(runtime(168.+.48*j),.071,570.+26.*j,-.53+.12*j)
    bell(193.+j*.76,[66,69,71,74,76,78,81,83,85,88][j],.061,(1-2*(j%2))*.56)
    rise(193.+j*.76,[54,57,59,62,64][j%5],.051,1.7)
for k in range(6):wind(199.+k,3.6,161.,2167.,.011,.6,.8*cos(k))
breath(204.,5.61,.082)
dry[:,int(208.5*SR):]=0.
send[:,int(208.5*SR):]=0.
progress('sunrise')
# 210  Seven bars. The last wave outlives the cut to the question.
hit(210.,26,.43)
sea(210.,242.,.021)
wind(240.,9.,88,397,.012,.4,-.39,.12)
wind(242.6,6.4,510,2960,.0037,.27,.47,.17)
for j,(a,ch) in enumerate([
(210,[26,38,45,54,57,64,69]),(215,[33,40,45,52,61,64,69]),
(220,[35,42,50,54,62,66,74]),(225,[31,38,50,55,59,66,71]),
(230,[38,45,50,57,62,66,69]),(235,[33,45,52,57,62,64,69]),
(240,[38,45,50,54,64,69,74])]):
    pads(a,5.,ch,[.232,.17,.205,.172,.169,.131,.098][j],.19 if j==0 else 1.12,2.36,.69 if j<5 else .48)
    key(a+.04,ch[1],.136-.006*j,-.28)
    if j<=4:
        arpeggio(a,[ch[2],ch[3],ch[4],ch[5],ch[2]+12,ch[3]+12,ch[4]+12,ch[5]+12],.625,.081)
    else:bell(a+.15,ch[4]+12,.041,.3)
    if j<5:hit(a,ch[0],.18)
for j,(a,d,m) in enumerate([(210.,2.3,69),(212.5,2.5,74),(215.,1.8,73),(217.,2.8,69),(220.,1.65,66),
 (221.87,1.7,69),(223.5,1.33,71),(225.,2.37,74),(227.5,2.41,78),(230.,2.3,76),(232.5,2.43,74),
 (235.,2.4,69),(237.5,2.24,64),(240.,4.43,62)]):
    level=.099 if j<11 else .08-.007*(j-11)
    solo(a,d,m,level,.25);solo(a+.055,d,m-12,level,-.37)
for a in [225.4,228.72,233.24,234.85]:birds(a,-.74+.12*(a-225.),.007)
for i in range(16):tick(231.+i,.029+i*.001,878.)
# 247  Same cursor, consecutive breaths before each of the two replies.
for i in range(247,272):
    if i<253 or i>=255:tick(i,.029 if 258<=i<266 else .057,878.)
key(253.,50,.188,-.08);key(253.57,57,.151,.11)
tick(254.29,.082,354.)
statement(258.,True)
pads(265.,6.,[38,50,54,64],.024,2.,1.76,.29)
sea(265.,277.,.0052)
pads(273.8,6.5,[38,45,50,54,62,69],.077,1.36,3.,.36)
arpeggio(274.2,[50,57,62,66,69,74],.51,.047)
bell(280.88,74,.046,-.2)
tick(289.,.091,878.)
progress('space')
for ch in range(2):
    t=axis(4.8)
    ir=noise(len(t))*env(t,.029,.161)*np.exp(-t*1.88)
    ir=filter_(ir,78,6470)
    ir/=np.linalg.norm(ir)
    for pos,vol in [(.041,.22),(.087,.18),(.14,.12),(.271,.08),(.433,.045)]:
        ir[int(SR*(pos+U(.0,.014)))]+=vol
    wet=signal.oaconvolve(send[ch]*.78+send[1-ch]*.32,ir,mode='full')[:N]
    wet[round(101.75*SR):106*SR]=0.
    for start,release in [(106.,1.9),(208.5,2.2)]:
        ii=round(SR*start);ff=round(SR*release)
        wet[ii:ii+ff]*=env(axis(release),0.,release)
    dry[ch]+=wet*.59
del send
# A breath before the light and the graphic cuts.
for start,end,fadein,fadeout in [(101.75,104.,.005,0.),(208.5,209.999,.12,.003),(287.32,288.97,1.23,.03),(290.93,291.,.65,.0)]:
    ix=round(SR*start);jx=round(SR*end)
    f=round(SR*fadein);g=round(SR*fadeout)
    dry[:,ix-f:ix]*=np.linspace(1.,0.,f)**2
    dry[:,ix:jx]=0.
    if g:dry[:,jx:jx+g]*=np.linspace(0.,1.,g)**2
for ch in range(2):dry[ch]=filter_(dry[ch],28.,18000.)
dry[:,round(101.75*SR):104*SR]=0.
# gentle gain riding
track=np.max(np.abs(dry.reshape(2,-1,480)),axis=(0,2))
eff=ndimage.maximum_filter1d(track,121)
gains=np.minimum(1.51,.67/(.245+eff*.73))
gains=ndimage.gaussian_filter1d(gains,36)
dry*=np.repeat(gains,480)
dry=np.tanh(dry*1.17)
dry*=.865/np.max(np.abs(dry))
write(work/'score.wav',SR,(dry.T*32767).astype('int16'))
(work/'score_cues.json').write_text(json.dumps(dict(sr=SR,events=sorted(events)),separators=(',',':')),encoding='utf-8')
progress('done')
