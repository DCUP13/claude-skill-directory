"""Extract display-oriented frames and calculate reviewed 2D motion metrics."""
from pathlib import Path
import argparse, csv, json, math
import numpy as np
import cv2 as cv
from check import probe,run
cv.setNumThreads(2)

def read(work,i):
    a=cv.imdecode(np.fromfile(work/'frames'/f'{i:06}.jpg',np.uint8),cv.IMREAD_COLOR)
    if a is None: raise ValueError(f'Unreadable frame {i}')
    return a
def write(path,a):
    cv.imencode('.jpg',a,[1,93])[1].tofile(path)
def dump(path,x):
    path.write_text(json.dumps(x,ensure_ascii=False,indent=2,allow_nan=False),encoding='utf8')
def load(path):
    return json.loads(path.read_text(encoding='utf-8-sig'))
def sheet(work,ids,prefix,pts=None,grid=False):
    for offset in range(0,len(ids),12):
        tiles=[]
        for i in ids[offset:offset+12]:
            frame=read(work,i);h,w=frame.shape[:2]
            if grid:
                for y in range(100,h,100):
                    cv.line(frame,(0,y),(w,y),(132,135,142),1)
                    cv.putText(frame,str(y),(1,y-4),0,.65,(110,255,255),2)
                for x in range(100,w,100):
                    cv.line(frame,(x,0),(x,h),(132,135,142),1)
                    cv.putText(frame,str(x),(x+2,35),0,.65,(110,255,255),2)
                write(work/f'grid-{i}.jpg',frame)
            if pts is not None:
                for p,c in zip(pts[i],[(30,230,255),(90,255,90)]):
                    cv.circle(frame,tuple(np.rint(p).astype(int)),max(5,w//95),c,4,cv.LINE_AA)
            r=min(512/w,388/h);tile=np.full((430,520,3),19,np.uint8)
            small=cv.resize(frame,None,fx=r,fy=r,interpolation=cv.INTER_AREA)
            th,tw=small.shape[:2];tile[0:th,(520-tw)//2:(520-tw)//2+tw]=small
            cv.putText(tile,f'F{i}    +{i/30:.3f}s',(12,418),0,.8,(255,255,255),2,cv.LINE_AA)
            tiles.append(tile)
        tiles.extend([np.zeros_like(tiles[0])]*(-len(tiles)%3))
        write(work/f'{prefix}-{offset//12:02}.jpg',np.vstack([np.hstack(tiles[t:t+3]) for t in range(0,len(tiles),3)]))
def extract(source,work,start,seconds):
    src=source.resolve(strict=True)
    info=probe(src);v=next(x for x in info['streams'] if x['codec_type']=='video')
    if v.get('color_transfer') in ('smpte2084','arib-std-b67'):
        raise ValueError('Prepare an SDR analysis copy of HDR footage first')
    work.mkdir(parents=True,exist_ok=False)
    (work/'frames').mkdir()
    run('-n','-ss',start,'-i',src,*(['-t',seconds] if seconds else []),'-map','0:v:0','-vf',
        'fps=30,scale=trunc(iw*sar/2)*2:ih,setsar=1','-start_number',0,'-q:v',2,work/'frames'/'%06d.jpg')
    n=len(list((work/'frames').glob('*.jpg')))
    if n==0: raise ValueError('No frames in requested window')
    prev=None;diff=[]
    for i in range(n):
        frame=read(work,i)
        sample=cv.resize(frame,(88,56)).astype(np.float32)
        if i:diff.append((float(np.mean(np.abs(sample-prev))),i))
        prev=sample
    h,w=frame.shape[:2]
    dump(work/'info.json',dict(source=str(src),offset=start,n=n,width=w,height=h,source_fps=v.get('avg_frame_rate'),fps=30,largest_changes=sorted(diff,reverse=True)[:10]))
    sheet(work,np.linspace(0,n-1,min(n,24),dtype=int).tolist(),'overview')
    print('Frames',n,w,h,'largest adj. differences',sorted(diff,reverse=True)[:5])
def joint(a,b,c):
    u,v=np.subtract(a,b),np.subtract(c,b)
    if min(np.linalg.norm(u),np.linalg.norm(v))<2:raise ValueError('Degenerate joint')
    return math.degrees(math.atan2(abs(u[0]*v[1]-u[1]*v[0]),float(u@v)))
def track(work,info,cfg):
    n=info['n'];key={int(i):np.array(p,float).reshape(-1,2) for i,p in cfg['keys'].items()}
    lo,hi=min(key),max(key)
    if not 0<=lo<hi<n:raise ValueError('Bad key frames')
    count=len(key[lo])
    if count not in (1,2) or any(len(s)!=count or not np.isfinite(s).all() or (s<0).any() or (s>=[info['width'],info['height']]).any() for s in key.values()):
        raise ValueError('Each key needs matching visible subject [x,y] and optional background [x,y]')
    full=np.full((n,count,2),np.nan);full[lo]=key[lo];warnings=[]
    prev=cv.cvtColor(read(work,lo),cv.COLOR_BGR2GRAY)
    last=lo;window=int(cfg.get('window',49))
    if not 5<=window<=201:raise ValueError('Bad tracking window')
    def flow(a,b,p):
        return cv.calcOpticalFlowPyrLK(a,b,p.astype(np.float32),None,winSize=(window,window),maxLevel=3)
    for i in range(lo+1,hi+1):
        nxt=cv.cvtColor(read(work,i),cv.COLOR_BGR2GRAY)
        xy,status,_=flow(prev,nxt,full[i-1])
        reverse,ok,_=flow(nxt,prev,xy)
        if (not status.all() or not ok.all() or np.max(np.linalg.norm(reverse-full[i-1],axis=1))>3) and i not in key:
            warnings.append([i,'tracking uncertain'])
        full[i]=xy
        if i in key:
            delta=key[i]-xy
            if i-last>1 and np.max(np.linalg.norm(delta,axis=1))>window*.45:warnings.append([last,i,'large correction; inspect intermediate frames'])
            full[last+1:i+1]+=np.linspace(0,1,i-last+1)[1:,None,None]*delta
            full[i]=key[i];last=i
        prev=nxt
    return full,lo,hi,warnings
def measure(work,cfg_path):
    cfg=load(cfg_path);info=load(work/'info.json')
    if not cfg.get('keys'):
        if cfg.get('reps'):raise ValueError('Need reviewed tracking keys to score cycles')
        angles={i:joint(*p) for i,p in cfg.get('joints',{}).items()}
        (work/'track.csv').write_text('frame,source_sec,x,y,corrected_x,corrected_y,axis_px\n',encoding='utf8')
        dump(work/'metrics.json',dict(rows=[],summary={},angles=angles,warnings=[]))
        dump(work/'config.json',cfg)
        print('Qualitative review only. Angles:',angles)
        return
    pts,lo,hi,warnings=track(work,info,cfg)
    xy=pts[:,0].copy()
    if pts.shape[1]==2:xy-=pts[:,1]-pts[lo,1]
    axis=np.array(cfg['axis'],float)
    if axis.shape!=(2,) or not np.isfinite(axis).all() or np.linalg.norm(axis)==0:raise ValueError('Bad axis')
    axis/=np.linalg.norm(axis)
    u=xy@axis;v=xy@np.array([-axis[1],axis[0]])
    if not np.isfinite(xy[lo:hi+1]).all():raise ValueError('Invalid track')
    with (work/'track.csv').open('w',encoding='utf8',newline='') as fp:
        w=csv.writer(fp);w.writerow(['frame','source_sec','x','y','corrected_x','corrected_y','axis_px'])
        for i in range(lo,hi+1):w.writerow([i,info['offset']+i/30,*pts[i,0],*xy[i],u[i]])
    rows=[];last=lo
    for num,a,b,c in cfg.get('reps',[]):
        if not last<=a<b<c<=hi:raise ValueError('Cycles must be ordered and complete')
        last=c;d=u[b]-u[a]
        if d<=1:raise ValueError('Check axis direction or turning points')
        if np.nanmax(u[a:c+1])>u[b]+.05*d:warnings.append([a,b,c,'check turning point'])
        left=right=b;threshold=u[b]-.05*d
        while left>a and u[left-1]>=threshold:left-=1
        while right<c and u[right+1]>=threshold:right+=1
        band=None
        if left>a and right<c:
            t0=left-1+(threshold-u[left-1])/(u[left]-u[left-1])
            t1=right+(threshold-u[right])/(u[right+1]-u[right])
            band=(t1-t0)/30
        rows.append(dict(rep=num,frames=[a,b,c],effort=(b-a)/30,release=(c-b)/30,total=(c-a)/30,travel=float(d),cross_pct=100*float(np.ptp(v[a:b+1]))/d,end_zone=band))
    summary={}
    if rows:
        for k in ('effort','release','total','travel','cross_pct','end_zone'):
            vals=[r[k] for r in rows if r[k] is not None]
            if len(vals)==len(rows):summary[k]=float(np.mean(vals))
        for row in rows:row['relative']=100*row['travel']/summary['travel']
        if len(rows)>1:
            travel=[r['travel'] for r in rows]
            summary['travel_cv_pct']=100*np.std(travel)/summary['travel']
            summary['travel_range_pct']=100*np.ptp(travel)/summary['travel']
    angles={}
    for i,p in cfg.get('joints',{}).items():
        if not 0<=int(i)<info['n']: raise ValueError('Invalid joint frame')
        angles[i]=joint(*p)
    dump(work/'metrics.json',dict(rows=rows,summary=summary,angles=angles,warnings=warnings))
    dump(work/'config.json',cfg)
    ids=sorted(set(range(lo,hi+1,max(1,(hi-lo)//34)))|set(map(int,cfg['keys']))|{i for r in rows for i in r['frames']})
    sheet(work,ids,'points',pts)
    print(summary,'angles',angles,'review warnings',warnings[:10])
if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    subs=cli.add_subparsers(dest='mode',required=True)
    e=subs.add_parser('extract');e.add_argument('source',type=Path);e.add_argument('work',type=Path)
    e.add_argument('--start',type=float,default=0);e.add_argument('--seconds',type=float)
    g=subs.add_parser('grid');g.add_argument('work',type=Path);g.add_argument('frames',nargs='+',type=int)
    m=subs.add_parser('measure');m.add_argument('work',type=Path);m.add_argument('annotation',type=Path)
    a=cli.parse_args()
    if a.mode=='extract':extract(a.source,a.work,a.start,a.seconds)
    elif a.mode=='grid':sheet(a.work,a.frames,'detail',grid=True)
    else:measure(a.work,a.annotation)
