"""Director for new, annotated exercise films. Only the explicit --voice mode uses a network service."""
import argparse, asyncio, csv, hashlib, json, math, os, subprocess as sp, sys, wave
from functools import lru_cache
from pathlib import Path
import numpy as np
from PIL import Image,ImageDraw
from analyze import load,read,joint,dump
from check import deliver
import row_layout as ui
import coach
import movekit
from row_layout import txt,bar,rect,dot,tag,stroke,BASE,GREEN,ORG,WHITE,ICE,GREY,MUTE,CARD
from muscles import make_back

def fit(x,y,s,w,size,col=WHITE,b=660,align='l'):
    while ui.mask(s,size,b).width>w and size>23:size-=1
    if ui.mask(s,size,b).width>w:raise ValueError('Split the line: '+s)
    txt(x,y,s,size,col,b,align)

def exercise_card(x,span,row,evidence):
    tags=movekit.labels(row)
    fit(x,179,'MOVEKIT   /   '+row['id'],span,27,ICE,720)
    fit(x,248,row['zh'],span,54,WHITE,800)
    fit(x,309,'  ·  '.join(tags['equipment']+tags['movementPattern']),span,30,MUTE)
    rect(x,367,x+span,602,CARD,18)
    fit(x+25,409,'主练标签',span-50,27,MUTE)
    fit(x+25,466,'、'.join(tags['primaryMuscles']),span-50,48,GREEN,780)
    bar(x+25,511,x+span-25,511,GREY)
    fit(x+25,554,'协同标签    '+('、'.join(tags['secondaryMuscles']) or '未标注'),span-50,32,ORG)
    fit(x,661,'画面依据',span,28,ICE)
    fit(x,721,evidence,span,36,WHITE,680)
    bar(x,787,x+span,787,GREY)
    fit(x,831,'动作标签摘编自 MoveKit  ·  movekit.com  ·  CC BY 4.0',span,26,MUTE,520)
    fit(x,879,'creativecommons.org/licenses/by/4.0/',span,24,MUTE,480)

def speech(sc,voice,work,rate=1.0,voice_id=coach.VOICE):
    sc.pop('timed_captions',None)
    if sc.get('audio'):
        path=(work/sc['audio']).resolve(strict=True)
        if sc.get('srt'):
            sc['timed_captions']=coach.caption_frames(work/sc['srt'],rate)
    elif voice=='minimax':
        path=coach.synthesize(work,voice_id,sc.get('spoken',sc['say']))
        if sc.get('auto_captions'):
            sc['timed_captions']=coach.caption_frames(path.with_suffix('.srt'),rate)
    elif voice=='local':
        name=hashlib.sha256(('local|'+sc['say']).encode()).hexdigest()[:18]
        path=work/f'local-{name}.wav'
        if not path.exists():
            script=Path(__file__).resolve().with_name('speak.ps1')
            tmp=path.with_suffix('.part.wav')
            sp.run(['powershell.exe','-NoProfile','-NonInteractive','-File',str(script),str(tmp)],input=sc['say'].encode('utf8'),check=True,timeout=45)
            tmp.replace(path)
    elif voice:
        import edge_tts
        name=hashlib.sha256((voice+'|'+sc['say']).encode()).hexdigest()[:18]
        path=work/f'tts-{name}.mp3'
        if not path.exists():
            tmp=path.with_suffix('.part')
            asyncio.run(edge_tts.Communicate(sc['say'],voice,connect_timeout=12,receive_timeout=35).save(str(tmp)))
            if tmp.stat().st_size<500: raise RuntimeError('Incomplete narration')
            tmp.replace(path)
    else:return np.array([],dtype=np.float32)
    raw=sp.check_output(['ffmpeg','-v','error','-i',str(path),'-vn','-af',f'atempo={rate}' if rate!=1 else 'anull','-ar','48000','-ac','1','-f','f32le','-'])
    a=np.frombuffer(raw,dtype='<f4')
    if not len(a) or max(abs(a))<.0001:raise ValueError('Missing speech')
    return a*(.72/np.max(abs(a)))

def score(plan,work,voice,rate=1.0,voice_id=coach.VOICE):
    chunks=[];start=0
    for sc in plan['scenes']:
        if sc.get('mode')=='drill':
            if sc.get('audio'):raise ValueError('Place spoken instructions before the drill')
            speed=sc.get('tempo',[1,.5,2])
            a,b,c=[round(q*30) for q in speed]
            if min(a,c)<1 or b<0:raise ValueError('Invalid tempo')
            sc['counts']=[a,b,c];n=a+b+c
            audio=np.zeros(n*1600,np.float32)
            for f,hz in [(0,523),(a,784),(a+b,392)]:
                k=f*1600;t=np.arange(min(14500,len(audio)-k))/48000
                audio[k:k+len(t)]+=.12*np.sin(t*2*np.pi*hz)*np.exp(-14*t)*np.minimum(1,t*100)
        else:
            wave_data=speech(sc,voice,work,rate,voice_id)
            minimum=.45+len(wave_data)/48000 if len(wave_data) else len(sc['say'])/5.5
            n=math.ceil(max(sc.get('seconds',3),minimum)*30)
            if sc.get('realtime'):
                n=sc['frames'][-1]-sc['frames'][0]+1
                if len(wave_data) and n*1600 < 8000+len(wave_data):
                    raise ValueError('Shorten narration for real-time scene: '+sc['title'])
            audio=np.zeros(n*1600,np.float32);audio[8000:8000+len(wave_data)]=wave_data
        if sc.get('mode')=='dual' and n<3:raise ValueError('Need at least three frames for phase alignment')
        sc.update(n=n,src=start)
        start+=n;chunks.append(audio)
    with wave.open(str(work/'mix.wav'),'wb') as w:
        w.setnchannels(1);w.setsampwidth(2);w.setframerate(48000)
        for a in chunks:w.writeframes((a*31800).astype('<i2').tobytes())
    dump(work/'edl.json',plan)
    return start

def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('work',type=Path);ap.add_argument('plan',type=Path)
    ap.add_argument('--voice',help='local (Windows), minimax (online mmx), or an online Edge TTS voice ID')
    ap.add_argument('--voice-id',default=coach.VOICE,help='MiniMax speaker ID')
    ap.add_argument('--speech-rate',type=float,help='Local tempo multiplier, 1.10 for MiniMax and 1 otherwise')
    ap.add_argument('--second-work',type=Path,help='Independently extracted and measured second view')
    ap.add_argument('--out',type=Path,help='Skip for previews only')
    args=ap.parse_args()
    if args.out and args.out.exists():ap.error('Select a new output file')
    rate=args.speech_rate
    if rate is None:rate=1.10 if args.voice=='minimax' else 1.0
    if not 0.5<=rate<=2:ap.error('Use a speech rate between 0.5 and 2')
    work=args.work.resolve();plan=load(args.plan)
    try:
        exercise=movekit.reviewed(plan)
    except ValueError as exc:
        ap.error(str(exc))
    views={}
    for key,folder in enumerate([work,args.second_work],1):
        if folder is None:continue
        folder=folder.resolve()
        cfg=load(folder/'config.json');info=load(folder/'info.json')
        metric=load(folder/'metrics.json')
        with (folder/'track.csv').open(encoding='utf8') as fp:
            track={int(q['frame']):np.array([float(q[x]) for x in ['x','y','corrected_x','corrected_y','axis_px']]) for q in csv.DictReader(fp)}
        views[key]=(folder,cfg,info,metric,track)
        flag='reviewed_warnings' if key==1 else 'second_reviewed_warnings'
        if args.out and metric['warnings'] and not plan.get(flag):
            ap.error(f'Review tracking warnings for view {key} before export')
    if not plan['scenes']:ap.error('Empty timeline')
    # Validate both frame ranges before starting any online synthesis.
    for sc in plan['scenes']:
        mode=sc.get('mode','clip')
        if mode not in ('clip','muscle','plot','pair','table','dual','drill','exercise'):ap.error('Unknown scene mode')
        if mode=='exercise' and (len(sc['frames'])!=2 or sc['frames'][0]>sc['frames'][1]):
            ap.error('Exercise card needs an ordered frame pair')
        if sc.get('realtime') and (mode!='clip' or len(sc['frames'])!=2 or sc['frames'][1]<sc['frames'][0]):
            ap.error('Real-time playback needs a forward clip')
        if mode in ('dual','pair') and len(sc.get('labels',[]))!=2:ap.error('Supply two labels')
        if mode=='pair' and len(sc['frames'])!=2:ap.error('Supply two frames')
        if mode=='dual' and sc.get('view',1)!=1:ap.error('Dual scenes start with view 1')
        sources=[(sc.get('view',1),sc['frames'])]
        if mode=='dual':sources.append((2,sc.get('second_frames',[])))
        for key,frames in sources:
            if key not in views:ap.error('Missing view. Supply --second-work for view 2')
            _,_,info,_,track=views[key]
            if sc.get('track') and not track:ap.error('Missing tracking evidence')
            if mode in ('drill','dual') and (len(frames)!=3 or not frames[0]<frames[1]<frames[2]):
                ap.error('Each cycle needs start, turn and finish in order')
            if not frames or any(not 0<=i<info['n'] for i in frames):ap.error('Scene outside extracted window')
        if len(sc.get('points',[]))>3:ap.error('Use up to three coaching notes')
    total=score(plan,work,args.voice,rate,args.voice_id)
    @lru_cache(maxsize=6)
    def img(view,i):
        folder,_,info,_,_=views[view]
        if not 0<=i<info['n']:raise IndexError(i)
        return Image.fromarray(read(folder,i)[:,:,::-1])
    @lru_cache(maxsize=10)
    def crop(view,i,w,h,box):
        info=views[view][2]
        l,t,r,b=box
        if not (0<=l<r<=info['width'] and 0<=t<b<=info['height']):raise ValueError('Invalid crop')
        k=min(w/(r-l),h/(b-t))
        size=(round(k*(r-l)),round(k*(b-t)))
        return img(view,i).crop(box).resize(size,Image.Resampling.BILINEAR),k
    @lru_cache(maxsize=5)
    def art(key):
        stages={'seated-row':2,'lateral-raise':-1}
        a=make_back(stages[key]) if key in stages else Image.open(work/key).convert('RGBA')
        a.thumbnail((560,428),Image.Resampling.LANCZOS)
        return a
    def picture(i,x,y,w,h,sc,mode,view=None):
        view=view or sc.get('view',1)
        _,cfg,info,metric,track=views[view]
        rows=metric['rows']
        default=plan.get('crop' if view==1 else 'second_crop',[0,0,info['width'],info['height']])
        box=tuple(sc.get('second_crop' if mode=='dual' and view==2 else 'crop',default))
        pic,k=crop(view,i,w,h,box);left=x+(w-pic.width)//2;up=y+(h-pic.height)//2
        ui.im.paste(pic,(left,up))
        def pos(q):
            point=(left+(q[0]-box[0])*k,up+(q[1]-box[1])*k)
            if not (box[0]<=q[0]<box[2] and box[1]<=q[1]<box[3]):
                raise ValueError(f'Point out of crop at frame {i} of view {view}')
            return point
        if mode=='pair':
            joint_points=cfg.get('joints',{}).get(str(i))
            if joint_points:
                a,b,c=[np.array(pos(pt)) for pt in joint_points]
                stroke([a,b],GREEN,6);stroke([b,c],WHITE,5)
                start=math.atan2(*(a-b)[::-1]);end=math.atan2(*(c-b)[::-1])
                step=(end-start+math.pi)%(2*math.pi)-math.pi
                rad=min(72,np.linalg.norm(b-a)*.49,np.linalg.norm(b-c)*.49)
                stroke([b+rad*np.array([math.cos(z),math.sin(z)]) for z in np.linspace(start,start+step,48)],ORG,4)
                for p in [a,b,c]:dot(p,ORG,10)
                tag(x+37,y+h-82,f'约 {5*round(joint(*joint_points)/5)}°',ORG,38)
            for line in sc.get('lines',{}).get(str(i),[]):
                pts=[pos(z) for z in line]
                stroke(pts,ICE,5);dot(pts[0],ICE);dot(pts[-1],ICE)
        if sc.get('track',False) and i in track:
            q=track[i];delta=q[:2]-q[2:4]
            row=next((r for r in rows if r['frames'][0]<=i<=r['frames'][2]),None)
            if row:
                a,b,c=row['frames']
                for lo,hi,col in [(a,b,GREEN),(b,c,ORG)]:
                    if lo<i:stroke([pos(track[z][2:4]+delta) for z in range(lo,min(hi,i)+1)],col,5)
            dot(pos(q[:2]),GREEN,13)
        tag(x+15,y+15,f"原片  {info['offset']+i/30:.2f} s",WHITE,25)
    def render(sc,j):
        ui.im=Image.new('RGB',(1920,1080),BASE);ui.d=ImageDraw.Draw(ui.im)
        frames=sc['frames'];t=j/max(sc['n']-1,1);mode=sc.get('mode','clip')
        _,_,_,metric,track=views[sc.get('view',1)]
        rows=metric['rows']
        if mode=='drill':
            a,b,c=sc['counts'];i=round(np.interp(j,[0,a,a+b,a+b+c], [frames[0],frames[1],frames[1],frames[2]]))
            stage=0 if j<a else 1 if j<a+b else 2
            note='变速跟练 · 节拍示范'
        else:
            i=round(frames[0]+t*(frames[-1]-frames[0]))
            note={'pair':'关键帧对比','table':'逐次对比','plot':'位移曲线'}.get(mode,'定格' if frames[0]==frames[-1] else f'回放  {(frames[-1]-frames[0]+1)/sc["n"]:.2f} 倍速')
            if mode in ('table','plot') and frames[0]!=frames[-1]:
                note+=f'  /  回放 {(frames[-1]-frames[0]+1)/sc["n"]:.2f} 倍速'
        if mode=='dual':note='按阶段对齐 · 两段录像独立计时'
        elif sc.get('realtime'):note='原速回放'
        if sc.get('note'):note+='  /  '+sc['note']
        rect(58,47,69,103,GREEN)
        fit(93,75,sc['title'],1020,53,WHITE,800)
        fit(1860,71,note,681,30,MUTE,540,'r')
        if mode=='dual':
            # Map both turns to the same output frame, even for unequal phase lengths.
            turn=sc['n']//2
            for m,cycle in enumerate((frames,sc['second_frames'])):
                fr=round(np.interp(j,[0,turn,sc['n']-1],cycle))
                x=60+914*m
                picture(fr,x,140,886,633,sc,mode,m+1)
                fit(x+443,851,sc['labels'][m],862,38,[GREEN,ORG][m],670,'c')
        elif mode=='pair':
            for m,fr in enumerate(frames):
                x=60+914*m
                picture(fr,x,140,886,633,sc,mode)
                fit(x+444,851,sc['labels'][m],862,38,[GREEN,ORG][m],670,'c')
        else:
            w=826 if mode in ['table','plot'] else 1050
            picture(i,60,150,w,760,sc,mode)
            x=w+113;right=1850;span=right-x
            if mode=='exercise':
                exercise_card(x,span,exercise,plan['movekit']['evidence'])
            elif mode=='muscle':
                fit(x,202,sc['focus'],span,53,GREEN,800)
                if sc.get('art'):
                    diagram=art(sc['art'])
                    ui.im.paste(diagram,(x+(span-diagram.width)//2,264),diagram)
                for num,line in enumerate(sc['points']):
                    fit(x,739+num*64 if sc.get('art') else 365+num*142,line,span,33,[GREEN,ORG,MUTE][num])
            elif mode in ['table','plot']:
                sub=rows[sc.get('first',0):sc.get('first',0)+6]
                if not sub:raise ValueError('Need at least one complete rep')
                if mode=='table':
                    cols=[x+55,x+225,x+415,x+602,x+799]
                    for cx,s in zip(cols,['次数',*plan['phases'],'总秒数','相对行程']):fit(cx,219,s,170,30,MUTE,580,'c')
                    for r,row in enumerate(sub):
                        a,b,c=row['frames'];y=317+76*r
                        if a<=i<c:rect(x,y-31,right,y+31,CARD)
                        for cx,s,color in zip(cols,[str(row['rep']),f"{row['effort']:.2f}",f"{row['release']:.2f}",f"{row['total']:.2f}",f"{row['relative']:.1f}%"],[WHITE,GREEN,ORG,WHITE,ICE]):
                            txt(cx,y,s,34,color,1,'c')
                    fit(x,812,'单位为秒，行程以全部完整重复的均值为 100%',span,27,MUTE)
                else:
                    fit(x,198,'沿动作轴的画面位置',span,34,WHITE)
                    lo=sub[0]['frames'][0];hi=sub[-1]['frames'][2]
                    v=np.array([track[z][4] for z in range(lo,hi+1)])
                    def loc(z):return (x+span*(z-lo)/(hi-lo),637-300*(v[z-lo]-v.min())/np.ptp(v))
                    for row in sub:
                        a,b,c=row['frames']
                        for l,r,col in [(a,b,GREEN),(b,c,ORG)]:stroke([loc(z) for z in range(l,r+1)],col,5,0)
                        dot(loc(b),WHITE,7)
                    if lo<=i<=hi:dot(loc(i),WHITE,14)
                    fit(x,709,'绿色为'+plan['phases'][0]+'，橙色为'+plan['phases'][1],span,29,MUTE)
                    if 'travel_cv_pct' in metric['summary']:fit(x,797,f"行程变异系数约 {metric['summary']['travel_cv_pct']:.1f}%",span,36,GREEN)
                fit(x,889,sc['focus'],span,34,WHITE,700)
            elif mode=='drill':
                labels=[plan['phases'][0],'停住',plan['phases'][1]]
                fit(x,285,labels[stage],span,78,GREEN,830)
                for num,(s,n) in enumerate(zip(labels,[a,b,c])):
                    y=475+num*138
                    fit(x,y,s,span-180,42,GREEN if stage==num else MUTE)
                    txt(right,y,f'{n/30:g} 秒',35,WHITE,600,'r')
                    bar(x,y+53,right,y+53,GREY,7)
                    start=[0,a,a+b][num]
                    if j>start:bar(x,y+53,x+span*min(1,(j-start)/max(n,1)),y+53,GREEN,7)
            else:
                fit(x,252,sc['focus'],span,55,GREEN,790)
                for num,line in enumerate(sc['points']):
                    y=427+num*157;bar(x,y-68,right,y-68,GREY)
                    txt(x,y,f'{num+1:02}',29,ORG,1)
                    fit(x+71,y,line,span-74,37)
        bar(60,947,1860,947,GREY)
        lines=sc.get('timed_captions')
        caption=sc['say'] if not lines else next((line for at,line in reversed(lines) if j>=at),lines[0][1])
        fit(960,994,caption,1776,43,WHITE,620,'c')
        rect(60,1050,1860,1057,GREY)
        rect(60,1050,60+1800*(sc['src']+j+1)/total,1057,GREEN)
        return ui.im
    for idx,sc in enumerate(plan['scenes']):
        for at,_ in sc.get('timed_captions',[]):
            if at>=sc['n']:raise ValueError('Subtitle falls outside narration')
            render(sc,at)
        for label,j in zip(('start','middle','end'),(0,sc['n']//2,sc['n']-1)):
            render(sc,j).resize((1024,576)).save(work/f'proof-{idx:02}-{label}.jpg',quality=93)
    if args.out:
        ui.cut=plan['scenes']
        for k,s in enumerate(ui.cut):s['i']=k
        ui.encode(str(work/'overlay.mp4'),render,0,len(ui.cut))
        deliver(work,args.out,work/'overlay.mp4',work/'mix.wav',ui.cut,plan['title'],movekit.comment(plan,exercise))
if __name__=='__main__':main()
