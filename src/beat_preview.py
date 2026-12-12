"""View the cue in context, with a six-frame pickup to each excerpt."""
from pathlib import Path
import subprocess
out=Path(__file__).resolve().parents[1]/'render'
master=out/'Borrowed-Light-HD.mp4'
# From a held question to a water drop, the cut and three replies,
# the uninterrupted orbit, and a match cut from the shadow into writing.
clips=((16.75,10),(99.75,12),(126.75,7),(242.75,23))
def render():
    cmd=['ffmpeg','-nostdin','-loglevel','error','-y']
    g=[]
    for i,(start,duration) in enumerate(clips):
        cmd+=['-ss',str(start),'-t',str(duration),'-i',str(master)]
        g.append(f'[{i}:v]trim=end_frame={24*duration},setpts=PTS-STARTPTS,scale=1280:536:flags=lanczos,setsar=1[v{i}]')
        g.append(f'[{i}:a]atrim=end_sample={48000*duration},asetpts=PTS-STARTPTS,afade=t=in:st=0:d=0.16,afade=t=out:st={duration-.28}:d=0.28[a{i}]')
    g.append(''.join(f'[v{i}][a{i}]' for i in range(len(clips)))+f'concat=n={len(clips)}:v=1:a=1[v][a]')
    cmd+=['-filter_complex',';'.join(g),'-map','[v]','-map','[a]','-metadata','title=借光 · 光标的四段旅程 · HD','-map_chapters','-1','-c:v','libx264','-crf','17','-preset','fast','-threads','10','-pix_fmt','yuv420p','-c:a','aac','-b:a','256k','-movflags','+faststart',str(out/'Borrowed-Light-HD-Preview.mp4')]
    subprocess.run(cmd,check=True)
if __name__=='__main__':render()
