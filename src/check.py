from pathlib import Path
import sys,math
from PIL import Image,ImageDraw
secs=list(map(float,sys.argv[1].split(',')))
w=int(sys.argv[2]) if len(sys.argv)>2 else 480
h=round(w*804/1920)
N=int(sys.argv[3]) if len(sys.argv)>3 else 3
res=Image.new('RGB',(N*w,math.ceil(len(secs)/N)*(h+17)),(32,32,32))
for i,t in enumerate(secs):
    im=Image.open('work/f%07.2f.jpg'%t);im=im.resize((w,h),Image.Resampling.LANCZOS)
    x,y=i%N*w,(i//N)*(h+17)
    res.paste(im,(x,y));ImageDraw.Draw(res).text((x+11,y+h),str(t))
res.save('work/overview.jpg',quality=94)
