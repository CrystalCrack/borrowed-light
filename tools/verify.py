"""Decode all frames. Verify scope by default or pass --bilibili for full 16:9."""
from pathlib import Path
import subprocess as sp
import numpy as np
import argparse,hashlib,json
root=Path(__file__).resolve().parents[1]
parser=argparse.ArgumentParser()
parser.add_argument('film',nargs='?',type=Path)
parser.add_argument('mix',nargs='?',type=Path,help='Optional reference AAC file')
parser.add_argument('--bilibili',action='store_true')
parser.add_argument('--hd',action='store_true')
parser.add_argument('--reference',type=Path,help='Optional matched scope samples in 640x360 gray, one frame per second (+6f)')
args=parser.parse_args()
film=args.film or root.parent/('Borrowed-Light-Bilibili-4K.mp4' if args.bilibili else 'Borrowed-Light-4K.mp4')
approved=root/'assets'/'Borrowed-Light-Score.m4a'
mix=args.mix or (approved if approved.is_file() else root/'work'/'score.m4a')
if not mix.is_file():
    raise SystemExit('Run build.ps1 to synthesize the score or pass the reference AAC file after the video path.')
size=(1920,1080) if args.hd else (3840,2160)
def ff(*args):return sp.check_output(['ffmpeg','-v','error','-nostdin','-xerror',*args])
def audio_hash(item):
    return ff('-i',item,'-map','0:a:0','-c:a','copy','-f','hash','-hash','sha256','-').decode().split('=')[-1].strip()
info=json.loads(sp.check_output(['ffprobe','-v','error','-of','json','-show_streams','-show_format',film]))
v,a=info['streams']
print(v['codec_name'],v['profile'],v['level'],v['width'],v['height'],v['pix_fmt'],v['avg_frame_rate'],v['nb_frames'],v['color_space'],v['duration'],flush=True)
print(a['codec_name'],a['sample_rate'],a['channels'],a['duration'],flush=True)
assert v['codec_name']=='h264' and v['pix_fmt']=='yuv420p'
assert (v['width'],v['height'],v['sample_aspect_ratio'])==(*size,'1:1')
assert v['avg_frame_rate']==v['r_frame_rate']=='24/1' and int(v['nb_frames'])==6984
assert v['color_space']==v['color_primaries']==v['color_transfer']=='bt709'
assert v['start_time']==a['start_time']=='0.000000' and float(v['duration'])==float(a['duration'])==291.
assert a['codec_name']=='aac' and int(a['sample_rate'])==48000 and a['channels']==2
assert audio_hash(film)==audio_hash(mix)
print('AAC matched the approved stereo track',audio_hash(mix),flush=True)
pts=sp.check_output(['ffprobe','-v','error','-select_streams','v:0','-show_entries','packet=pts','-of','csv=p=0',film])
values=sorted(int(x) for x in pts.splitlines() if x.strip())
tb=v['time_base'].split('/')
assert len(values)==6984 and all(t*24*int(tb[0])==int(tb[1])*k for k,t in enumerate(values))
with sp.Popen(['ffmpeg','-nostdin','-v','error','-xerror','-i',film,'-map','0:v:0','-an','-vf','scale=640:360:flags=area,format=gray','-fps_mode','passthrough','-f','rawvideo','-'],stdout=sp.PIPE) as p:
    val=[]; bands=[]; centre=[]; comparisons=[]
    if args.reference:
        samples=np.memmap(args.reference,'u1','r',shape=(291,360,640))
        assert max(samples[:,:44].max(),samples[:,-44:].max())<6
    for i in range(6984):
        frame=np.frombuffer(p.stdout.read(640*360),dtype=np.uint8).reshape(360,640)
        bands.append((int(frame[0:42].max()),int(frame[-42:].max())))
        if args.reference and i%24==6:
            n=i//24
            # The centre strip excludes the relocated upper and lower subtitles.
            # In memory scenes the two-line lettering is on the left.
            if 26<=n<100 or 108<=n<139 or 143<=n<247:
                x0=335 if 143<=n<181 else 0
                a0=frame[110:246,x0:].astype('f4')
                a1=samples[n,110:246,x0:].astype('f4')
                comparisons.append((n,float(abs(a0-a1).mean())))
        val.append(int(frame[46:-46].max()))
        centre.append(int(frame[177:228,306:334].max()))
    assert p.stdout.read()==b'' and p.wait()==0
bands=np.array(bands)
print('Decoded',len(val),'frames. Cut',val[2441],max(val[2442:2496]),val[2496],flush=True)
assert val[2441]>140 and max(val[2442:2496])<4 and val[2496]>130
if args.bilibili:
    for start,end in ((39,54),(60,70),(89,101),(111,121),(151,179),(187,203),(215,247)):
        band=bands[start*24:end*24]
        print('Extended scene',start,end,'top and bottom',np.median(band,axis=0).tolist(),flush=True)
        assert np.all(np.median(band,axis=0)>6)
    if comparisons:
        print('Composition matches',len(comparisons),'mean error',np.mean([v for _,v in comparisons]),'largest',sorted(comparisons,key=lambda pair:-pair[1])[:4])
        assert np.median([v for _,v in comparisons])<5
else:
    assert bands.max()<6
for start in (104,105,106):
    base=start*24
    assert min(val[base:base+12])>120 and max(val[base+12:base+24])<85
assert centre[5928]>175 and max(centre[5940:5952])<20
audio=np.frombuffer(ff('-i',film,'-vn','-ar','24000','-ac','1','-f','f32le','pipe:1'),dtype=np.float32)
assert np.max(abs(audio[int(101.78*24000):int(103.96*24000)]))<.0001
with film.open('rb') as handle: h=hashlib.file_digest(handle,'sha256').hexdigest()
print('PASS',film.stat().st_size,'bytes',h,flush=True)
