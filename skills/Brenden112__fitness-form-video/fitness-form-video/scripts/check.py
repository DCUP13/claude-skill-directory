"""Shared mux and verification functions. Never replace an existing delivery."""
import json, subprocess as sp
from pathlib import Path
def probe(path):
    return json.loads(sp.check_output(['ffprobe','-v','error','-show_streams','-show_format','-show_chapters','-of','json',str(path)]))
def run(*args):
    sp.run(['ffmpeg','-hide_banner','-loglevel','error','-xerror',*map(str,args)],check=True)
def metadata(s):
    return ''.join(('\\' if c in '=;#\\' else '')+c for c in s.replace('\n',' '))
def deliver(work,out,visual,audio,edl,title,comment=''):
    out=Path(out).resolve()
    if out.exists(): raise FileExistsError(out)
    out.parent.mkdir(parents=True,exist_ok=True)
    meta=[';FFMETADATA1','title='+metadata(title),'comment='+metadata(comment)]
    for c in edl:
        meta+=['[CHAPTER]','TIMEBASE=1/30',f"START={c['src']}",f"END={c['src']+c['n']}",'title='+metadata(c['title'])]
    chapters=work/'chapters.ffmeta'
    chapters.write_text('\n'.join(meta)+'\n',encoding='utf8')
    n=sum(c['n'] for c in edl)
    run('-n','-i',visual,'-i',audio,'-f','ffmetadata','-i',chapters,'-map','0:v:0','-map','1:a:0',
        '-map_metadata','2','-map_chapters','2','-c:v','copy','-c:a','aac','-ar','48000','-ac','2','-b:a','192k',
        '-metadata:s:a:0','language=zho','-af','apad','-t',f'{n/30:.8f}','-movflags','+faststart',out)
    report=probe(out)
    v=next(x for x in report['streams'] if x['codec_type']=='video')
    a=next(x for x in report['streams'] if x['codec_type']=='audio')
    if (v['codec_name'],v['width'],v['height'],int(v['nb_frames']),a['codec_name'],len(report['chapters']))!=('h264',1920,1080,n,'aac',len(edl)):
        raise RuntimeError('Unexpected video format or chapter count')
    if abs(float(v['duration'])-float(a['duration']))>.04: raise RuntimeError('Audio duration mismatch')
    run('-i',out,'-map','0:v:0','-map','0:a:0','-f','null','-')
    for page in range(0,len(edl),12):
        sel='+'.join("eq(n,%d)"%(c['src']+c['n']//2) for c in edl[page:page+12])
        run('-y','-i',out,'-vf',f"select='{sel}',scale=512:288,tile=3x4",'-frames:v',1,'-q:v',2,work/f'qc-{page//12}.jpg')
    (work/'probe.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf8')
    print(out,n,'frames',round(n/30,2),'s',len(edl),'chapters; full decode OK')
