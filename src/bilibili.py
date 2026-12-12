"""Full-height 16:9 edition. Open the camera gate above and below the scope frame.
No post scale, matte, reflection fill or crop of the location shots.
"""
from functools import lru_cache
from PIL import Image,ImageDraw
from film import Film, cards, textline, font, Stamp, S, mix, label_image, MEMORY
WIDTH=3840
HEIGHT=2160
BASE=1608.
LIFT=HEIGHT/BASE

def projection(now,cur):
    x,y,h,level=cur
    # Keep the same full field across all landscapes. The two dark screen
    # scenes have their own scale so the type and the caret remain together.
    zoom=1.+(LIFT-1.)*S(4.05,8.3,now)*(1.-S(20.7,25.62,now))
    if now>=247.:
        zoom=LIFT
        # Keep the match cut pixel-aligned. Ease into the larger typesetting
        # scale only while travelling to the first line.
        factor=mix(1./LIFT,1.,S(249.87,252.31,now))
        x*=factor
        y*=factor
        h*=factor
    if 100.9<=now<101.75:
        # Retain the sudden near-frame-filling punctuation at the sound cut.
        h*=1.+(LIFT-1.)*S(100.9,101.75,now)
    if 104<=now<114.:
        h*=1.+.22*(1.-S(107.,114.,now))
    return (WIDTH/BASE/zoom,LIFT/zoom),(x,y,h,level)

@lru_cache(32)
def wide_card(kind):
    zh,en,_,_=cards[kind]
    if kind in MEMORY:
        m=Image.new('L',(1960,690))
        dr=ImageDraw.Draw(m)
        for i,line in enumerate(zh.split('|')):
            textline(dr,82,148+i*311,line,font(109,'hand'),1,'l')
        for i,line in enumerate(en.split('|')):
            textline(dr,85,249+i*311,line,font(61,'it'),0,'l',226)
    elif kind=='film':
        m=Image.new('L',(2512,800));dr=ImageDraw.Draw(m)
        textline(dr,1256,412,zh,font(261,'thin'),79)
        textline(dr,1256,584,en,font(67,'latin'),21)
    elif kind=='end':
        m=Image.new('L',(2560,828));dr=ImageDraw.Draw(m)
        textline(dr,1280,210,zh,font(143,'thin'),37)
        textline(dr,1280,319,en,font(50,'latin'),13)
        textline(dr,1280,547,'改编自《我从未见过太阳》',font(60),4)
        textline(dr,1280,679,'程序动画与配乐    ·    Codex',font(54),3,shade=214)
    else:
        m=Image.new('L',(2440,356));dr=ImageDraw.Draw(m)
        textline(dr,1220,160,zh,font(105),3.2)
        textline(dr,1220,282,en,font(71,'latin'),.22,shade=235)
    return Stamp(m)

def label(t,a,b,kind):
    img,anchor,alpha,tone,haze=label_image(t,a,b,kind,2)
    if kind in ('q','reply'):
        return img,anchor,alpha,tone,haze,1./(BASE*2.)
    if kind in MEMORY:
        anchor=(-.465,.018)
    elif kind=='film':
        anchor=(0.,.123)
    else:
        anchor=(anchor[0],anchor[1]*1.17)
    return wide_card(kind),anchor,alpha,tone,(.69 if kind not in ('film','end','dedicate') else haze),1./BASE

def make(width=3840,ss=2):
    import sys
    if width%16: raise ValueError('width must be divisible by 16')
    return Film(width,width*9//16,ss,layout=sys.modules[__name__])

def preview():
    from film import work
    times=(3.25,14.,32.,52.,63.,84.,96.,104.,112.,129.,151.,163.,178.,198.,238.,265.)
    renderer=make(1920)
    sheet=Image.new('RGB',(4*480,4*292),'#17191d')
    draw=ImageDraw.Draw(sheet)
    for i,t in enumerate(times):
        frame=Image.frombytes('RGB',(1920,1080),renderer.draw(t))
        x,y=(i%4)*480,(i//4)*292
        sheet.paste(frame.resize((480,270),Image.Resampling.LANCZOS),(x,y))
        draw.text((x+8,y+273),f'{int(t)//60}:{int(t)%60:02}',fill='#f2e6d4')
    sheet.save(work/'bilibili-preview.jpg',quality=95,subsampling=0)
    print(work/'bilibili-preview.jpg')

if __name__=='__main__':
    import sys
    if sys.argv[1:]==['--preview']:
        preview()
    else:
        from uhd import render
        render(widescreen=True)
