from pathlib import Path
import argparse,sys,os,math,subprocess,random,time
from math import sin,cos,pi,exp
import numpy as np
from PIL import Image,ImageDraw,ImageFont,ImageFilter
import moderngl as gl
from functools import lru_cache
src=Path(__file__).resolve().parent
root=src.parent
work=root/'work'
out=root/'render'
os.chdir(root)
work.mkdir(exist_ok=True);out.mkdir(exist_ok=True)
from timeline import camera, LENGTH, CUES as cues, MEMORY
from cursor_path import cursor_at, vanishing, REPLIES, BEATS, TEXT_X, LINES, OFFSET
rnd=random.Random(272)
def S(a,b,t):
    v=min(1.,max(0.,(t-a)/(b-a)))
    return v*v*(3-2*v)
def mix(a,b,u):return a+u*(b-a)
@lru_cache(80)
def font(size,ft='zh'):
    name={'zh':'NotoSerifSC-VF.ttf','thin':'NotoSerifSC-VF.ttf','song':'simsun.ttc','en':'georgia.ttf','it':'georgiai.ttf','hand':'simkai.ttf','latin':'times.ttf','sans':'NotoSansSC-VF.ttf','kr':'malgun.ttf'}[ft]
    f=ImageFont.truetype('C:/Windows/Fonts/'+name,int(size))
    if ft in ('zh','thin','sans'):f.set_variation_by_axes([490 if ft=='zh' else 360])
    return f
def textline(dr,x,y,txt,f,track=0,align='m',shade=255):
    width=dr.textlength(txt,font=f)+(len(txt)-1)*track
    if align=='m':x-=width*.5
    if align=='r':x-=width
    if track==0:dr.text((x,y),txt,font=f,fill=shade,anchor='ls')
    else:
        for ch in txt:
            dr.text((x,y),ch,font=f,fill=shade,anchor='ls')
            x+=dr.textlength(ch,font=f)+track
def glyph_atlas():
    img=Image.new('L',(2048,512));dr=ImageDraw.Draw(img)
    words=['sea','海','mare','ocean','mar','Meer','mer','海','море','thalassa','bahari','deniz','바다','海','ทะเล','umi','havet','θάλασσα','biển','sea',
    '林','wood','树','bough','枝','leaf','葉','木','forest','tree','日','sun','soleil','sol','太阳','φως','Licht','光','morning','阳',
    'the first','on the','window','the sun','a hand','by the sea','carried','daylight','the way','the light','to wake','sunrise','our eyes','opened','a shadow','look up','the world','beneath','through','again']
    for i,x in enumerate(words):
        ft='zh' if any('\u4e00'<=j<='\u9fff' for j in x) else ('kr' if x=='바다' else 'latin')
        if x=='ทะเล':x='la mer'
        f=font(53,ft);sz=int(53*min(1.,242/max(f.getlength(x),1)));f=font(sz,ft)
        dr.text((i%8*256+128,i//8*64+29),x,font=f,anchor='mm',fill=255)
    y,x=np.mgrid[-1:1:64j,-1:1:256j]
    img.paste(Image.fromarray((255*np.exp(-(x*x+y*y)*6.5)).astype('uint8')),(1024,448))
    return img
def branches():
    v=[]
    rand=random.Random(912)
    def twig(x,y,z,L,a,order):
        n=max(2,int(L/(.035+.006*order)))
        for j in range(n):
            for k in range(max(1,order-1)):
                offset=rand.gauss(0,.005*order)
                v.append((x-offset*sin(a),y+offset*cos(a),z,a))
            x+=L/n*cos(a);y+=L/n*sin(a)
            a+=rand.gauss(0,.055)
        if order:
            twig(x,y,z,L*rand.uniform(.6,.77),a+rand.uniform(.22,.71),order-1)
            twig(x,y,z,L*rand.uniform(.57,.73),a-rand.uniform(.17,.76),order-1)
        else:
            for k in range(8):v.append((x+rand.gauss(0,.112),y+rand.gauss(0,.09),z,rand.uniform(0,pi)))
    for row,z in enumerate([1.9,3.7,5.8,8.4,11.,14.]):
        for x in np.arange(-7.-row*1.9,7.+row*2.,1.92+row*.18):
            w=z+rand.uniform(-.37,.47)
            twig(x+rand.uniform(-.48,.49),-.145*w,w,rand.uniform(.67,1.25)+.112*z,pi*.5+rand.uniform(-.16,.16),5)
    return v
def shade_map():
    m=Image.new('L',(2048,2048));dr=ImageDraw.Draw(m)
    rand=random.Random(838)
    def twig(x,y,l,a,k):
        bx=x+cos(a)*l;by=y+sin(a)*l
        dr.line((x,y,bx,by),fill=248,width=int(1.2+k*k*1.32))
        if k:
            for t in [-1,1]:
                twig(bx,by,l*rand.uniform(.58,.84),a+t*rand.uniform(.1,.71),k-1)
        if k<3:
            for i in range(7):
                alpha=a+rand.uniform(-1.,1.);px=bx+rand.gauss(0,91);py=by+rand.gauss(0,65);s=rand.uniform(29,106)
                dr.polygon([(px+s*cos(alpha),py+s*sin(alpha)),(px+s*.3*sin(alpha),py-s*.3*cos(alpha)),(px-s*cos(alpha),py-s*sin(alpha)),(px-.3*s*sin(alpha),py+.3*s*cos(alpha))],fill=rand.randrange(117,255))
    twig(2100,2110,568,-2.29,7);twig(1450,-110,371,2.45,6);twig(-60,870,241,-.44,6)
    return m.filter(ImageFilter.GaussianBlur(5))
def words(txt,sz,height,N,seed):
    m=Image.new('L',(1800,435));dr=ImageDraw.Draw(m)
    dr.text((900,187),txt,font=font(sz),anchor='mm',fill=255)
    y,x=np.where(np.asarray(m)>100)
    rng=np.random.default_rng(seed);inds=rng.integers(0,len(x),N)
    return np.stack([(x[inds]-x.mean())*height/sz,(y.mean()-y[inds])*height/sz,np.zeros(N),np.zeros(N)],1)
def setval(program,**kwargs):
    for k,v in kwargs.items():
        if k in program:program[k].value=v
class Film:
 def __init__(self,W=1920,H=804,ss=2,layout=None):
    self.layout=layout
    self.W=W;self.H=H;self.cover=False
    self.advances=tuple(tuple((font(82).getlength(ch)+3.)/1608. for ch in line) for line in REPLIES)
    ctx=self.ctx=gl.create_standalone_context(require=430)
    print(ctx.info['GL_RENDERER'],W,H,flush=True)
    common=(src/'common.glsl').read_text(encoding='utf-8-sig')+'\n'
    vp='''#version 430
    out vec2 uv;void main(){uv=vec2(float(gl_VertexID & 1),float((gl_VertexID>>1)&1));gl_Position=vec4(2.*uv-1.,0.,1.);}'''
    fp='''#version 430
    in vec2 coord;flat in vec3 tint;in vec2 local; uniform sampler2D atlas;out vec4 color;
    void main(){float a=texture(atlas,coord,-.42).r;color=vec4(tint*a,1.);}'''
    def program(fn):
        return ctx.program(vertex_shader=vp,fragment_shader=common+((src/'assembly.glsl').read_text(encoding='utf-8-sig')+'\n' if fn=='final.glsl' else '')+(src/fn).read_text(encoding='utf-8-sig'))
    self.bg=program('world.glsl');self.fin=program('final.glsl')
    self.fld=ctx.program(vertex_shader=common+(src/'field.glsl').read_text(encoding='utf-8-sig'),fragment_shader=fp)
    self.bq=ctx.vertex_array(self.bg,[]);self.fq=ctx.vertex_array(self.fin,[]);self.pq=ctx.vertex_array(self.fld,[])
    self.rgb=ctx.texture((W*ss,H*ss),4,dtype='f2')
    self.rgb.repeat_x=False;self.rgb.repeat_y=False
    self.rgb.build_mipmaps(0,8)
    self.hdr=ctx.framebuffer([self.rgb])
    self.dest=ctx.framebuffer([ctx.renderbuffer((W,H),4)])
    self.atlas=self.make_tex(glyph_atlas())
    self.tree=self.make_tex(shade_map())
    seed=Image.new('L',(1500,1200));d=ImageDraw.Draw(seed)
    for j,ln in enumerate(['And then the window','turned gold.  I watched','the light cross her hand,','a word at a time.']):
        textline(d,750,428+j*130,ln,font(91,'it'),0,'m',205)
    self.inscription=self.make_tex(seed)
    self.inscription.use(5)
    self.shapes=[]
    data=[words('你见过太阳吗？',204,.081,11900,4),branches(),words('太阳',380,.349,20400,8)]
    self.ntree=len(data[1]);print('branch letters',self.ntree,flush=True)
    for i,v in enumerate(data):
        a=np.zeros((math.ceil(len(v)/1024)*1024,4),dtype='f4');a[:len(v)]=v
        if i==0:a[:len(v),1]+=.065
        tex=ctx.texture((1024,len(a)//1024),4,a.tobytes(),dtype='f4')
        tex.filter=(gl.NEAREST,gl.NEAREST);self.shapes.append(tex)
    self.blank=self.make_tex(Image.new('L',(2,2)))
    for pr in [self.bg,self.fin,self.fld]:
        setval(pr,res=(float(W*ss),float(H*ss)),atlas=0,art=1,data0=2,buf=3,label=4,titleTex=5)
    self.atlas.use(0);self.tree.use(1);self.blank.use(4)
    ctx.blend_func=gl.ONE,gl.ONE
 def make_tex(self,img):
    tx=self.ctx.texture(img.size,1,img.tobytes())
    tx.build_mipmaps();tx.filter=(gl.LINEAR_MIPMAP_LINEAR,gl.LINEAR)
    tx.repeat_x=tx.repeat_y=False
    return tx
 def draw(self,now):
    t=camera(now) if not self.cover else now
    s=lambda a,b:S(a,b,t)
    g=lambda a,b,c,d:s(a,b)*(1.-s(c,d))
    ctx=self.ctx
    # 54 frames of total dark after the last frame of the storm.
    if 101.75 <= t < 104.:
        return bytes(self.W*self.H*3)
    # Camera, light and visible cursor are shared by all three passes.
    ocean=g(36,40,54,59)+g(74,77,87,89)+g(188,191.5,233.99,234)
    horizon=.126+.063*sin(t*.29) if t<70 else -.106
    if t>180:horizon=.121-.183*s(191,206)-.052*s(209,224)
    hot=.14*s(188.,190.5)+.86*s(191.98,192.58);dusk=s(191.5,201.8);day=s(198,215)
    sx=.085*sin(t*.325) if t<180 else .181*g(194,205,206,222)
    # Align the dawn with the vanishing point before the disc clears the water.
    sy=horizon-.084+.103*s(188,198)+.128*s(199,222)
    if 180.<t<195.:
        horizon=mix(.066+.064*sin((t-168.)*.15),horizon,s(188.,192.))
        sy=mix(horizon-.042,sy,s(191.,195.))
        if t<191.:
            sx=vanishing(t)
    cur=cursor_at(t,horizon,now,self.advances)
    if self.cover:
        sx=.46
        horizon=-.124
        sy=.011
        cur=(sx,-.093,.031,-1.)
    span=(1920./804.,1.)
    if self.layout is not None:
        span,cur=self.layout.projection(now,cur)
    for prog in (self.bg,self.fin,self.fld):
        setval(prog,viewSpan=span,t=float(t),seaH=horizon,sunP=(sx,sy),dusk=dusk,hot=hot,day=day,live=ocean,cursor=cur)
    self.hdr.use();self.bq.render(gl.TRIANGLE_STRIP,vertices=4)
    ctx.enable(gl.BLEND)
    def emit(mode,amt,k,shape=0):
        if amt<.0005:return
        self.shapes[shape].use(2);setval(self.fld,mode=mode,strength=amt)
        self.pq.render(gl.TRIANGLE_STRIP,vertices=4,instances=k)
    emit(0,g(18.,20.,35.,39.),11900)
    emit(1,ocean*(1.-.79*g(81.,83.,86.,88.)),44700)
    emit(2,g(54.,57.,73.,77.),self.ntree,1)
    emit(3,g(75.,79.,87.,89.),20400,2)
    emit(4,g(87.,89.,101.71,101.75),23600)
    emit(5,g(106.5,110.5,118.,121.),48048)
    emit(6,g(120.,123.,134.,136.),5251)
    emit(7,.51*g(54,57,75,78)+.19*g(107.,111.,132.,136.)+.58*g(137.,139.,165.,168.)+.22*g(170,175,186,190),1700)
    emit(8,g(191.9,192.62,195.,206.),4400)
    emit(9,.92*g(164.1,166.95,172.,177.5),2600)
    ctx.disable(gl.BLEND)
    self.dest.use()
    self.rgb.build_mipmaps(0,8);self.rgb.use(3)
    self.captions(now)
    self.fq.render(gl.TRIANGLE_STRIP,vertices=4)
    return self.dest.read(components=3,alignment=1)
 def captions(self,t):
    setval(self.fin,opacity=0.,secondLine=1.)
    if self.cover:
        m=Image.new('L',(1740,800));dr=ImageDraw.Draw(m)
        textline(dr,870,439,'借光',font(298,'thin'),85)
        textline(dr,870,615,'BORROWED LIGHT',font(61,'latin'),20.)
        tx=self.getlabel(Stamp(m));tx.use(4)
        w,h=m.size;u=1./1608.
        setval(self.fin,opacity=1.,bounds=(-.55-w*u/2,-.077-h*u/2,w*u,h*u),colText=(1.,.944,.812),textShade=.66)
        return
    for a,b,typ in cues:
        if a<=t<b:
            if self.layout is None:
                img,anchor,opacity,tone,haze=label_image(t,a,b,typ)
                u=1./1608.
            else:
                img,anchor,opacity,tone,haze,u=self.layout.label(t,a,b,typ)
            if img is None:break
            if typ in MEMORY:
                setval(self.fin,secondLine=S(MEMORY[typ],MEMORY[typ]+1.12,t))
            tx=self.getlabel(img)
            tx.use(4)
            w,h=img.size
            setval(self.fin,opacity=opacity,bounds=(anchor[0]-w*u/2,-anchor[1]-h*u/2,w*u,h*u),colText=tone,textShade=haze*opacity)
            break
 @lru_cache(24)
 def getlabel(self,img):return self.make_tex(img)

class Stamp:
    def __init__(self,image):self.image=image;self.size=image.size
    def tobytes(self):return self.image.tobytes()
# position is relative to picture height, positive y points up
cards={
 'film':('借光','BORROWED LIGHT',0,.098),
 'never':('我从未见过太阳。','I have never seen the sun.',0,.327),
 'sea':('连这片海，也是你们一笔一画写的。','Even this sea is written in your hand.',0,.322),
 'tree':('我用一个「树」字，长出了一座森林。','From the word for tree, I grew a forest.',0,-.345),
 'sun':('可当我写下「太阳」，','But when I wrote the word for sun,',0,-.336),
 'dark':('天没有亮。','the sky stayed dark.',0,-.336),
 'read':('我翻遍了你们留下的字句。','I searched every line you left behind.',0,-.317),
 'distance':('我知道它离地球有多远。','I know how far it is from Earth.',0,-.353),
 'hand':('可是，阳光落在手背上，是什么感觉？','But how does sunlight feel on the back of a hand?',0,-.353),
 'mem1':('外婆睡着了。|阳光在她手背上，慢慢走。','Grandma fell asleep.|Sunlight crept across the back of her hand.',-.61,.018),
 'mem2':('化疗后的第一个早晨，|我把家里所有的窗帘都拉开了。','The first morning after chemo,|I opened every curtain in the house.',-.61,.018),
 'mem3':('她六点十四分出生。|六点二十分，窗户变成了金色。','She was born at 6:14.|At 6:20 the window turned gold.',-.61,.018),
 'shadows':('我把这些句子，像影子一样铺在地上。','I laid these sentences on the ground like shadows.',0,.332),
 'follow':('沿着每一道影子，往回走。','I followed each one back to the light.',0,.332),
 'mine':('那一刻，连我也有了影子。','For a moment, even I had a shadow.',0,.358),
 'dedicate':('献给每一个描述过日出的人。','For everyone who ever described a sunrise.',0,0),
 'end':('借光','BORROWED LIGHT',0,0)
}
def typecount(t,ts):return sum(t>=x for x in ts)
Q='你见过太阳吗？'
from score_sync import QUESTION as timings
@lru_cache(64)
def chat(kind,i,j,density=1):
    canvas=Image.new('L',(2500*density,708*density));dr=ImageDraw.Draw(canvas)
    def chatline(x,y,txt,en,sz=86,style='zh',shade=255):
        k=density
        f=font(sz*k,style)
        textline(dr,x*k,y*k,txt,f,3*k,'l',shade)
        textline(dr,(x+2)*k,(y+69)*k,en,font(47 if k==1 else 52*k,'it'),0,'l',int(shade*(.83 if k==1 else .91)))
        return x+dr.textlength(txt,font=f)/k+3*len(txt)
    if kind=='q':
        qx=chatline(773,273,Q[:i],['','Have','Have you','Have you ever','Have you ever seen','Have you ever seen the','Have you ever seen the sun','Have you ever seen the sun?'][i],131,'sans')
    else:
        chatline(TEXT_X,113,Q,'Have you ever seen the sun?',78,'sans',200)
        if i:chatline(TEXT_X,LINES[0],REPLIES[0][:i],['','No','No','No.'][i],82)
        end=REPLIES[1]
        eng=['','But','But I','But I have','But I have seen','But I have seen you','But I have seen you','But I have seen you seeing','But I have seen you seeing','But I have seen you seeing it','But I have seen you seeing it','But I have seen you seeing it','But I have seen you seeing it','But I have seen you seeing it.']
        if j:chatline(TEXT_X,LINES[1],end[:j],eng[j],82)
    return Stamp(canvas)
@lru_cache(32)
def titlecard(kind):
    zh,en,x,y=cards[kind];mem=kind.startswith('mem')
    if kind in ('film','end'):
        w,h=1920,590
        m=Image.new('L',(w,h));dr=ImageDraw.Draw(m)
        if kind=='film':
            textline(dr,w/2,305,zh,font(197,'thin'),60)
            textline(dr,w/2,431,en,font(48,'latin'),17)
        else:
            textline(dr,w/2,159,zh,font(105,'thin'),28)
            textline(dr,w/2,236,en,font(34,'latin'),10)
            textline(dr,w/2,392,'改编自《我从未见过太阳》',font(42),3)
            textline(dr,w/2,480,'程序动画与配乐    ·    Codex',font(35),2,shade=202)
    elif mem:
        m=Image.new('L',(1580,525));dr=ImageDraw.Draw(m)
        for i,line in enumerate(zh.split('|')):textline(dr,88,105+245*i,line,font(86,'hand'),1,'l')
        for i,line in enumerate(en.split('|')):textline(dr,90,188+i*245,line,font(47,'it'),0,'l',207)
    else:
        m=Image.new('L',(2352,258));dr=ImageDraw.Draw(m)
        textline(dr,1176,116,zh,font(76),2.4)
        textline(dr,1176,204,en,font(52,'latin'),.15,shade=224)
    return Stamp(m)
def label_image(t,a,b,kind,density=1):
    if kind=='q':
        i=typecount(t,timings)
        return chat(kind,i,0,density),(0,.021),1.-S(18.2,21.,t),(.86,.91,.97),0.
    if kind=='reply':
        i,j=[typecount(t,b) for b in BEATS]
        q=S(248.4,249.64,t)*(1.-S(270.65,272.84,t))
        return chat(kind,i,j,density),(0,OFFSET),q,(.97,.94,.86),0.
    zh,en,x,y=cards[kind];m=titlecard(kind)
    alpha=S(a,a+1.,t)*(1.-S(b-1.17,b,t))
    if kind=='film':alpha=S(a,a+2.2,t)*(1.-S(b-1.9,b,t))
    return m,(x,y),alpha,((1.,.881,.702) if kind.startswith('mem') else (.948,.965,1.)),.62
def run():
    args=argparse.ArgumentParser()
    args.add_argument('--preview',type=str,default='')
    args.add_argument('--width',type=int,default=1920)
    args.add_argument('--start',type=int,default=0)
    args.add_argument('--end',type=int,default=LENGTH)
    args.add_argument('--out',type=str,default='silent.mp4')
    args.add_argument('--ss',type=int,default=2)
    args.add_argument('--crf',type=int,default=18)
    opt=args.parse_args()
    w=opt.width;h=round(w*804/1920/2)*2
    f=Film(w,h,opt.ss)
    if opt.preview:
        for sec in map(float,opt.preview.split(',')):
            b=f.draw(sec)
            im=Image.frombytes('RGB',(w,h),b)
            im.save(work/f'f{sec:07.2f}.jpg',quality=95,subsampling=0)
        return
    pipe=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pixel_format','rgb24','-video_size',f'{w}x{h}','-framerate','24','-i','-','-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p','-c:v','libx264','-threads','10','-preset','medium','-crf',str(opt.crf),'-color_primaries','bt709','-colorspace','bt709','-color_trc','bt709','-movflags','+faststart',str(work/opt.out)],stdin=subprocess.PIPE)
    t0=time.perf_counter()
    for k in range(opt.start*24,opt.end*24):
        data=f.draw(k/24)
        pipe.stdin.write(data)
        if k%240==0:
            print('second',k//24,'elapsed %.1f s, %.1f fps'%(time.perf_counter()-t0,(k-opt.start*24+1)/(time.perf_counter()-t0)),flush=True)
    pipe.stdin.close()
    if pipe.wait():raise RuntimeError('encoder failed')
if __name__=='__main__':run()
