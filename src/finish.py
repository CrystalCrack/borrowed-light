"""Mux the 1920-wide theatrical film, stereo mix, and optional compact copy."""
from pathlib import Path
import sys,subprocess
root=Path(__file__).resolve().parent.parent
work=root/'work';out=root/'render'
out.mkdir(exist_ok=True)
def ff(*args):
    subprocess.run(['ffmpeg','-hide_banner','-loglevel','error','-y',*args],check=True)
title='借光 · Borrowed Light · HD'
movie=out/'Borrowed-Light-HD.mp4'
ff('-i',work/'picture.mp4','-i',work/'score.wav','-map','0:v:0','-map','1:a:0','-metadata','title='+title,'-metadata','comment=取意自《我从未见过太阳》 · A variation on I Have Never Seen the Sun','-c:v','copy','-af','volume=-1.35dB','-c:a','aac','-b:a','256k','-ar','48000','-movflags','+faststart',movie)
ff('-i',work/'score.wav','-af','volume=-1.35dB','-c:a','aac','-b:a','256k','-metadata','title=Borrowed Light — Stereo Score',out/'Borrowed-Light-HD-Score.m4a')
ff('-ss','94','-i',movie,'-t','23','-map','0:v:0','-map','0:a:0','-metadata','title=借光 · 风暴过后 · 01:34–01:57','-vf','scale=1280:536:flags=lanczos,format=yuv420p','-c:v','libx264','-crf','17','-maxrate','11000k','-bufsize','16500k','-threads','10','-preset','medium','-c:a','aac','-b:a','256k','-movflags','+faststart',out/'Borrowed-Light-HD-Transition.mp4')
ff('-i',movie,'-t','17','-map','0:v:0','-map','0:a:0','-metadata','title=借光 · 屏幕 · HD','-c:v','libx264','-crf','15','-preset','fast','-threads','10','-af','afade=t=out:st=16:d=1','-c:a','aac','-b:a','256k','-movflags','+faststart',out/'Borrowed-Light-HD-Opening.mp4')
ff('-ss','243','-i',movie,'-t','31','-map','0:v:0','-map','0:a:0','-metadata','title=借光 · 回答 · 04:03–04:34','-c:v','libx264','-crf','17','-threads','10','-preset','fast','-af','afade=t=in:st=0:d=0.3,afade=t=out:st=30.6:d=0.4','-c:a','aac','-b:a','256k','-movflags','+faststart',out/'Borrowed-Light-HD-Reply.mp4')
if '--compact' in sys.argv:
    ff('-i',movie,'-vf','scale=1280:536:flags=lanczos,format=yuv420p','-threads','10','-c:v','libx264','-preset','fast','-crf','20','-maxrate','5500k','-bufsize','11000k','-c:a','aac','-b:a','160k','-movflags','+faststart',out/'Borrowed-Light-HD-Compact.mp4')
