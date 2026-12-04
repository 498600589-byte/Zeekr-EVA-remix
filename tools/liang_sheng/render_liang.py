"""Liang Sheng fan-parody animation. Original generated art, 60 fps previews.

render_entry(entry, t) accepts normalized [0, 1] phase and returns 448x384 RGB.
Offline only: never communicates with the EVA robot.
"""
from __future__ import annotations
from concurrent.futures import ProcessPoolExecutor, as_completed
from functools import lru_cache
from hashlib import sha256
import argparse
import json
import math
from pathlib import Path
import subprocess
import time

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from atmosphere import add_atmosphere

ROOT = Path(__file__).resolve().parent
WIDTH, HEIGHT, SIZE, FPS = 448, 384, 352, 60
FACES = ['neutral','smirk','eyebrow','shush','laugh','angry','sad','surprised','sleep','think','love','proud']
cv2.setNumThreads(1)

def ease(x):
    x = max(0., min(1., x))
    return x*x*(3-2*x)

def envelope(t, attack=.12, peak=.37, release=.68, end=.96):
    return ease((t-attack)/(peak-attack))*(1-ease((t-release)/(end-release)))

def load_tiles(path, cols, rows):
    image = Image.open(path).convert('RGB')
    w,h=image.size
    return [np.array(image.crop((round(c*w/cols),round(r*h/rows),round((c+1)*w/cols),round((r+1)*h/rows))).resize((SIZE,SIZE),Image.Resampling.LANCZOS))
            for r in range(rows) for c in range(cols)]

@lru_cache(maxsize=1)
def artwork():
    return load_tiles(ROOT/'assets/liang-expression-atlas.png',4,3),load_tiles(ROOT/'assets/liang-signature-atlas.png',3,2)

@lru_cache(maxsize=16)
def face_pair(name):
    common, features = artwork()
    if name in ('shush','eyebrow','smirk'):
        k={'shush':0,'eyebrow':1,'smirk':2}[name]
        a,b=features[k],features[k+3]
    elif name=='blink':
        a,b=common[0],common[8]
    elif name=='neutral':
        a,b=common[0],common[11]
    else:
        a,b=common[0],common[FACES.index(name)]
    grayA,grayB=[cv2.cvtColor(x,cv2.COLOR_RGB2GRAY) for x in (a,b)]
    f=cv2.calcOpticalFlowFarneback(grayA,grayB,None,.5,5,29,5,7,1.5,0)
    g=cv2.calcOpticalFlowFarneback(grayB,grayA,None,.5,5,29,5,7,1.5,0)
    yy,xx=np.indices((SIZE,SIZE),dtype=np.float32)
    return a,b,f,g,xx,yy

def face_frame(name, strength, mouth=0.):
    a,b,f,g,x,y=face_pair(name)
    if strength<.001: out=a
    elif strength>.999: out=b
    else:
        left=cv2.remap(a,x-f[:,:,0]*strength,y-f[:,:,1]*strength,cv2.INTER_LINEAR,borderMode=cv2.BORDER_CONSTANT)
        right=cv2.remap(b,x-g[:,:,0]*(1-strength),y-g[:,:,1]*(1-strength),cv2.INTER_LINEAR,borderMode=cv2.BORDER_CONSTANT)
        out=cv2.addWeighted(left,1-strength,right,strength,0)
    if name=='blink':
        # Localize the generated closed-eye pose; keep the jaw and mouth still.
        mask=np.exp(-((y-SIZE*.435)/(SIZE*.072))**6)*np.exp(-((x-SIZE*.5)/(SIZE*.32))**6)
        out=(out*mask[:,:,None]+a*(1-mask[:,:,None])).astype(np.uint8)
    if abs(mouth)>.001:
        mask=np.exp(-((x-SIZE*.5)/(SIZE*.13))**4-((y-SIZE*.625)/(SIZE*.075))**4)
        out=cv2.remap(out,x,y+mouth*(y-SIZE*.625)*mask,cv2.INTER_LINEAR,borderMode=cv2.BORDER_CONSTANT)
    return out

def render_entry(entry, t):
    t=max(0.,min(1.,float(t)))
    motion,face=entry['motion'],entry['face']
    screen_state=entry.get('screen_state')
    phase=math.tau*t
    section=entry.get('phase','full')
    blend=(ease(t/.83) if section=='enter' else
           1-ease((t-.12)/.88) if section=='exit' else
           .82+.18*(1-math.cos(phase))/2 if section=='loop' else envelope(t))
    if face=='neutral': blend*=.14
    elif face=='sleep': blend=.88+.12*(1-math.cos(phase))/2
    elif motion in ('speak','chew','blow'): blend*=.7+.3*(.5+.5*math.sin(phase*3))
    elif motion=='laugh': blend*=.88+.12*math.cos(phase*4)
    elif motion=='eyebrow': blend=envelope(t,.10,.29,.60,.94)
    elif motion=='shush': blend=envelope(t,.18,.39,.68,.92)
    if motion=='blink':
        face='blink'
        blend=math.exp(-((t-.30)/.045)**2)+.72*math.exp(-((t-.68)/.035)**2)
        blend=min(1.,blend)
    if screen_state=='startup':
        blend=ease((t-.27)/.45)
    elif screen_state=='idle':
        blend=.08+.25*(1-math.cos(phase))/2
        if face=='neutral':
            face='blink'
            blend=math.exp(-((t-.64)/.018)**2)
    mouth=0.
    if motion in ('speak','chew','laugh','blow'):
        mouth=blend*{'speak':.15,'chew':.08,'laugh':.07,'blow':-.10}[motion]*math.sin(phase*(3 if motion!='chew' else 5))
    sprite=face_frame(face,blend,mouth)
    # Movement has anticipation and recovery; all loops return to their first pose.
    dx,dy,tilt,scale=0.,math.sin(phase)*.8,0.,1.
    e=(1. if section=='loop' else ease(t/.8) if section=='enter' else
       1-ease((t-.1)/.9) if section=='exit' else envelope(t,.03,.25,.73,.99))
    if motion in ('peek','scan'):
        dx=math.sin(phase)*(-5 if str(entry['cue']).endswith('left') else 5)
        tilt=math.sin(phase)*1.1
    elif motion in ('lean','sway'):
        tilt=math.sin(phase)*(2.4 if motion=='sway' else 1.6)
        dx=math.sin(phase)*2.2
    elif motion in ('laugh','bounce'):
        dy=-abs(math.sin(phase*3))*3.4*e
        tilt=math.sin(phase*2)*1.25*e
    elif motion=='nod': dy=math.sin(phase*2)*2.4*e
    elif motion=='recoil':
        dy=-4.5*e
        scale=1+.025*e
    elif motion=='shake': dx=math.sin(phase*6)*2.4*e
    elif motion=='sigh': dy=3.2*e
    elif motion=='rub': tilt=math.sin(phase*3)*.9*e
    elif motion=='tap': dy=math.sin(phase*4)*1.7*e
    elif motion=='breathe': scale=1+.009*(1-math.cos(phase))
    elif motion=='pop': scale=1+.025*e
    if screen_state=='startup':
        rise=ease((t-.09)/.61)
        scale=.91+.09*rise+.025*math.sin(math.pi*rise)
        dy=19*(1-rise)
    elif screen_state=='idle':
        scale=1+.008*(1-math.cos(phase))
        dy=1.9*math.sin(phase)
    if entry['cue'] in ('listen-left','speech-left','wave-left'): dx-=3*e; tilt-=1.5*e
    if entry['cue'] in ('listen-right','speech-right','wave-right'): dx+=3*e; tilt+=1.5*e
    if entry['id'] in (8,11):
        direction=-1 if entry['id']==8 else 1
        dx+=direction*4*e
        tilt+=direction*1.8*e
    if entry['id']==90:
        dx+=5*e
        tilt+=2.1*e
    if entry['id']==115:
        dx-=4*e
        tilt+=1.6*e
    # Large screen-safe face, room at both sides and below for clearly drawn cues.
    matrix=cv2.getRotationMatrix2D((SIZE/2,SIZE/2),tilt,scale)
    matrix[0,2]+=(WIDTH-SIZE)/2+dx
    matrix[1,2]+=7+dy
    frame=Image.fromarray(cv2.warpAffine(sprite,matrix,(WIDTH,HEIGHT),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_CONSTANT))
    if screen_state=='startup':
        visibility=ease((t-.08)/.42)
        frame=frame.point(lambda value: round(value*visibility))
    frame=add_atmosphere(frame,entry,t,blend)
    from scene_cues import decorate
    return decorate(frame,entry,t)

def encode_one(entry):
    identifier=str(entry['id'])
    path=ROOT/'motions'/f'{identifier}.mp4'
    (ROOT/'motions').mkdir(exist_ok=True)
    (ROOT/'stills').mkdir(exist_ok=True)
    frames=max(2,round(float(entry['duration'])*FPS))
    args=['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{WIDTH}x{HEIGHT}',
          '-r',str(FPS),'-i','-','-an','-c:v','libx264','-threads','1','-preset','fast','-crf','18',
          '-pix_fmt','yuv420p','-movflags','+faststart',str(path)]
    process=subprocess.Popen(args,stdin=subprocess.PIPE,stderr=subprocess.PIPE)
    distinct=set()
    try:
        for i in range(frames):
            im=render_entry(entry,i/frames)
            process.stdin.write(im.tobytes())
            if i%max(1,frames//12)==0: distinct.add(sha256(im.tobytes()).hexdigest())
        process.stdin.close()
        error=process.stderr.read().decode(errors='replace')
        if process.wait(): raise RuntimeError(error)
    except BaseException:
        process.kill()
        raise
    render_entry(entry,.46).save(ROOT/'stills'/f'{identifier}.png',optimize=True)
    return {'id':entry['id'],'name':entry['name'],'frames':frames,'fps':FPS,'duration':frames/FPS,
            'width':WIDTH,'height':HEIGHT,'sampled_unique_frames':len(distinct),'bytes':path.stat().st_size,
            'sha256':sha256(path.read_bytes()).hexdigest()}

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--ids',default='')
    parser.add_argument('--workers',type=int,default=6)
    parser.add_argument('--stills-only',action='store_true')
    args=parser.parse_args()
    entries=json.loads((ROOT/'catalog.json').read_text(encoding='utf-8'))['entries']
    if args.ids: entries=[e for e in entries if str(e['id']) in args.ids.split(',')]
    if args.stills_only:
        (ROOT/'stills').mkdir(exist_ok=True)
        for e in entries: render_entry(e,.46).save(ROOT/'stills'/f"{e['id']}.png")
        return
    started=time.time(); results=[]
    with ProcessPoolExecutor(max_workers=args.workers) as pool:
        work={pool.submit(encode_one,e):e for e in entries}
        for future in as_completed(work):
            result=future.result(); results.append(result)
            print(f"{len(results)}/{len(entries)} {result['id']} {result['name']} {result['frames']} frames, {result['bytes']} bytes",flush=True)
    report={'preview_only':True,'physical_device_tested':False,'render_seconds':round(time.time()-started,1),'entries':results}
    report_name='render-report.json' if not args.ids else 'render-sample-report.json'
    (ROOT/report_name).write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
    print('DONE',report['render_seconds'],flush=True)

if __name__=='__main__': main()
