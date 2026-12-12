"""Re-render the final composition to a 4K UHD master, 24 fps."""
import argparse
import subprocess as sp
import time,sys
from pathlib import Path
from film import Film, root, work
from timeline import FPS, LENGTH
from PIL import Image
def render(widescreen=False):
    title='借光 · Borrowed Light · 4K UHD'
    stem='Borrowed-Light-4K'
    if widescreen:
        title+=' · 16:9'
        stem='Borrowed-Light-Bilibili-4K'
    parser=argparse.ArgumentParser()
    parser.add_argument('--output',type=Path,default=root.parent/(stem+'.mp4'))
    parser.add_argument('--mix',type=Path,default=root/'assets'/'Borrowed-Light-Score.m4a')
    parser.add_argument('--save-checks',action='store_true')
    opt=parser.parse_args()
    final=opt.output.resolve()
    if final.exists():raise FileExistsError(final)
    if not opt.mix.is_file():raise FileNotFoundError(opt.mix)
    tmp=work/('bilibili.inprogress.mp4' if widescreen else 'master.inprogress.mp4')
    if tmp.exists():raise FileExistsError(tmp)
    if widescreen:
        import bilibili
        w,h=3840,2160
        f=bilibili.make(w,2)
        framing=''
    else:
        w,h=3840,1608
        f=Film(w,h,2)
        framing='pad=3840:2160:0:276:color=black,'
    cmd=['ffmpeg','-hide_banner','-nostdin','-v','error','-n','-f','rawvideo',
         '-pixel_format','rgb24','-video_size',f'{w}x{h}','-framerate',str(FPS),'-i','pipe:0',
         '-i',str(opt.mix),'-map','0:v:0','-map','1:a:0','-map_metadata','-1','-map_chapters','-1',
         '-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p,'+framing+'setsar=1,setparams=range=limited:color_primaries=bt709:color_trc=bt709:colorspace=bt709',
         '-c:v','libx264','-profile:v','high','-level:v','5.1','-threads','16','-preset','medium',
         '-crf','16','-maxrate','112M','-bufsize','148M','-g','96','-x264-params','aq-mode=3:aq-strength=0.88:colorprim=bt709:transfer=bt709:colormatrix=bt709',
         '-color_primaries','bt709','-colorspace','bt709','-color_trc','bt709','-color_range','tv',
         '-c:a','copy','-metadata','title='+title,'-metadata','comment=取意自《我从未见过太阳》',
         '-movflags','+write_colr+faststart',str(tmp)]
    t=time.monotonic()
    pipe=sp.Popen(cmd,stdin=sp.PIPE)
    try:
        for k in range(FPS*LENGTH):
            pixels=f.draw(k/FPS)
            pipe.stdin.write(pixels)
            if opt.save_checks and k in (72,288,768,1200,1536,2100,2388,2441,2496,2718,3168,3840,4368,4860,5484,5700,5927,5928,6360,6600,6936):
                Image.frombytes('RGB',(w,h),pixels).save(work/f'check-{k}.png',compress_level=1)
            if k%(FPS*5)==0:
                elapsed=time.monotonic()-t
                print(f'{k//FPS:3} s / {LENGTH} s    frame {k:4}    {elapsed:.1f} s elapsed    {(k+1)/elapsed:.1f} fps',flush=True)
    finally:
        pipe.stdin.close()
        rc=pipe.wait()
    if rc:raise RuntimeError(f'ffmpeg returned {rc}')
    if final.exists():raise FileExistsError(final)
    tmp.rename(final)
    print(final,final.stat().st_size,round(time.monotonic()-t,1),'s',flush=True)
if __name__=='__main__':render()
