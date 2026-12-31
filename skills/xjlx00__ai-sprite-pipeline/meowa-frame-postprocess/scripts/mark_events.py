"""Visual event review for saved selections; changes only markers and revision."""
import argparse
import copy
import hashlib
import json
import sys
from datetime import datetime
from pathlib import Path
from uuid import uuid4

from PIL import Image, ImageDraw, ImageFont

# 本文件位于 <仓库>/skills/meowa-frame-postprocess/scripts/，帧图工具在 <仓库>/frame_tool/。
ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / 'frame_tool'))
from library import Library, library_root, validate_markers, validate_ranged_attack, validate_attack_motion

SCHEMA = 'meowa-selected-event-review-v1'
EVENTS = {'attack': 'contact', 'faint': 'landing'}

def read(path):
    return json.loads(Path(path).read_text(encoding='utf-8'))

def write(path, data):
    path = Path(path)
    tmp = path.with_suffix(path.suffix + '.tmp')
    tmp.write_text(json.dumps(data, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    tmp.replace(path)

def artifact(path):
    """计划与回执所在的任务目录（任意位置，解析为绝对路径）。"""
    return Path(path).resolve()

def plan_library(plan):
    return Library(plan['pending'],plan['official'])

def board_font(size):
    """图板用的中文字体：依次试 Windows、macOS、Linux 常见字体，都没有就用 Pillow 自带字体（中文可能显示为方框）。"""
    for candidate in ("C:/Windows/Fonts/msyh.ttc", "C:/Windows/Fonts/simhei.ttf",
                      "/System/Library/Fonts/PingFang.ttc", "/System/Library/Fonts/Hiragino Sans GB.ttc",
                      "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc",
                      "/usr/share/fonts/noto-cjk/NotoSansCJK-Regular.ttc",
                      "/usr/share/fonts/truetype/wqy/wqy-microhei.ttc"):
        try:
            return ImageFont.truetype(candidate, size)
        except OSError:
            continue
    try:
        return ImageFont.load_default(size)
    except TypeError:  # Pillow 10.0 没有 size 参数
        return ImageFont.load_default()


def skip_reason(lib, data):
    current = lib.current(data)
    if current and current['id'] == data['id']:
        return '已确认为正式资产'
    if data.get('markers'):
        return '已有事件标记'
    if data['action'] not in EVENTS:
        return '本轮只补攻击命中与昏迷落地'
    if data.get('ranged_attack'):
        return '远程攻击只允许发射标记，本轮不更改远程属性或新增发射'
    if not data.get('frames'):
        return '须先保存PNG与选帧结果，不对原WebP重抽帧'
    return None

def media_hashes(folder):
    return {p.relative_to(folder).as_posix(): hashlib.sha256(p.read_bytes()).hexdigest()
            for p in folder.rglob('*') if p.is_file() and p.name != 'asset.json'}

def board(folder, data, out):
    images = []
    for row in data['frames']:
        with Image.open(folder / row['file']) as image:
            images.append(image.convert('RGBA').copy())
    boxes = [im.getbbox() for im in images if im.getbbox()]
    bounds = (max(0,min(b[0] for b in boxes)-16), max(0,min(b[1] for b in boxes)-16),
              min(images[0].width,max(b[2] for b in boxes)+16), min(images[0].height,max(b[3] for b in boxes)+16)) if boxes else (0,0,*images[0].size)
    font = board_font(15)
    pages, timeline, time = [], [], 0
    for start in range(0,len(images),16):
        subset = images[start:start+16]
        canvas = Image.new('RGB',(1024,52+((len(subset)+3)//4)*238),'#eeeeee')
        draw = ImageDraw.Draw(canvas)
        draw.text((8,5),data['name'],font=font,fill='black')
        draw.text((8,27),data['id'],font=font,fill='black')
        for j,im in enumerate(subset):
            i = start+j; row=data['frames'][i]; x=(j%4)*256; y=52+(j//4)*238
            thumb=im.crop(bounds); thumb.thumbnail((246,206))
            canvas.paste(thumb,(x+(256-thumb.width)//2,y+(206-thumb.height)//2),thumb)
            draw.text((x+4,y+208),f'P{i+1} F{row.get("source_number",i+1)} {row["duration_ms"]}ms t={time}',font=font,fill='black')
            timeline.append({'playback_frame':i+1,'source_frame':row.get('source_number',i+1),'start_ms':time,'duration_ms':row['duration_ms']})
            time += row['duration_ms']
        name=f'{data["creature_id"]}-{data["action"]}-{data["id"][:8]}-{start//16+1}.jpg'
        canvas.save(out/name,quality=94)
        pages.append(name)
    return pages,timeline

def prepare(lib, ids, out):
    if len(ids) != len(set(ids)): raise ValueError('资产ID重复。')
    out=artifact(out); out.mkdir(parents=True,exist_ok=True)
    if (out/'plan.json').exists():
        raise ValueError('已有计划，不覆盖；来源变化请用新的任务目录。')
    plan={'schema':SCHEMA,'plan_id':uuid4().hex,'pending':str(lib.pending.resolve()),'official':str(lib.official.resolve()),'targets':[]}
    with lib.lock:
        packages,errors=lib.scan_packages()
        if errors: raise ValueError(errors)
        index={d['id']:(f,d) for f,d in packages}
        for asset_id in ids:
            row={'id':asset_id}
            if asset_id not in index:
                row.update(skip='版本已不在库');plan['targets'].append(row);continue
            folder,data=index[asset_id]
            row.update(name=data['name'],action=data['action'],revision=lib.revision(data))
            reason=skip_reason(lib,data)
            if reason: row.update(skip=reason)
            else:
                pages,timeline=board(folder,data,out)
                row.update(fingerprint=lib.fingerprint(folder,data),event=EVENTS[data['action']],pages=pages,timeline=timeline,
                           source_metadata=data,media_hashes=media_hashes(folder))
            plan['targets'].append(row)
    write(out/'plan.json',plan)
    write(out/'review.json',{'schema':SCHEMA,'plan_id':plan['plan_id'],'targets':[
        {'id':t['id'],'status':'pending','frame':None,'reason':''} for t in plan['targets'] if not t.get('skip')]})
    return plan

def apply(plan_path,review_path):
    plan_path=artifact(plan_path);out=plan_path.parent;plan=read(plan_path);review=read(artifact(review_path))
    if plan['schema']!=SCHEMA or review.get('schema')!=SCHEMA or review.get('plan_id')!=plan['plan_id']:
        raise ValueError('事件审阅身份不一致。')
    if (out/'results.json').exists(): raise ValueError('已有执行回执，不盲目重复写入；请先verify。')
    reviews={r['id']:r for r in review['targets']}
    expected={t['id'] for t in plan['targets'] if not t.get('skip')}
    if len(reviews)!=len(review['targets']) or set(reviews)!=expected: raise ValueError('审阅范围不一致。')
    for row in reviews.values():
        if row['status'] not in ('ready','needs_review','no_event') or not row.get('reason'):
            raise ValueError('所有条目必须实际看图并说明理由；pending不可执行。')
    lib=plan_library(plan);results=[];ready=[]
    with lib.lock:
        for target in plan['targets']:
            if target.get('skip'):
                results.append({'id':target['id'],'status':'skipped','reason':target['skip']});continue
            _,data=lib.find(target['id']);reason=skip_reason(lib,data)
            if reason:
                results.append({'id':target['id'],'status':'skipped','reason':reason});continue
            row=reviews[target['id']]
            if row['status']!='ready':
                results.append({'id':target['id'],'status':row['status'],'reason':row['reason']});continue
            folder,data=lib.checked_source(target['id'],target['revision'],target['fingerprint'])
            frame=row['frame']
            if type(frame) is not int or not 1<=frame<=data['frame_count']: raise ValueError('标记必须指向已选播放序列P号。')
            markers=validate_markers({target['event']:frame-1},data['frame_count'],data['action'])
            validate_ranged_attack(data.get('ranged_attack',False),data['action'],markers)
            validate_attack_motion(data.get('attack_motion',{}),data['action'],data['frame_count'],markers,data.get('ranged_attack',False))
            ready.append((target,row,folder,data,markers))
        write(out/'results.json',{'plan_id':plan['plan_id'],'targets':results})
        for target,row,folder,data,markers in ready:
            write(out/(data['id']+'-before.json'),data)
            updated=copy.deepcopy(data);updated.update(markers=markers,revision=uuid4().hex,updated_at=datetime.now().astimezone().isoformat())
            write(folder/'asset.json',updated)
            results.append({'id':data['id'],'name':data['name'],'status':'saved','markers':markers,
                            'frame':row['frame'],'source_frame':target['timeline'][row['frame']-1]['source_frame'],
                            'start_ms':target['timeline'][row['frame']-1]['start_ms'],'reason':row['reason']})
            write(out/'results.json',{'plan_id':plan['plan_id'],'targets':results})
    return verify(plan_path)

def verify(plan_path):
    plan_path=artifact(plan_path);out=plan_path.parent;plan=read(plan_path);results=read(out/'results.json')['targets']
    if len(results)!=len(plan['targets']): raise ValueError('执行未完成，先检查回执，不重跑。')
    lib=plan_library(plan);index={t['id']:t for t in plan['targets']};checks=0
    with lib.lock:
        for row in results:
            if row['status']!='saved': continue
            target=index[row['id']];folder,current=lib.find(row['id'])
            before=read(out/(row['id']+'-before.json'));rest=copy.deepcopy(current)
            if rest.pop('markers')!=row['markers']: raise ValueError('标记已变化。')
            rest.pop('updated_at');rest.pop('revision')
            for key in ('markers','updated_at','revision'): before.pop(key,None)
            if rest!=before: raise ValueError('标记以外内容被改变。')
            if media_hashes(folder)!=target['media_hashes']: raise ValueError('帧图或原始媒体已变化。')
            checks+=3
    report={'saved':sum(r['status']=='saved' for r in results),'skipped':sum(r['status']=='skipped' for r in results),
            'needs_review':sum(r['status']=='needs_review' for r in results),'no_event':sum(r['status']=='no_event' for r in results),'passed':checks,'failed':0}
    write(out/'verification.json',report);return report

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__);sub=parser.add_subparsers(dest='command',required=True)
    p=sub.add_parser('prepare');p.add_argument('--ids',nargs='+',required=True);p.add_argument('--out',required=True)
    p.add_argument('--library',help='动画库根目录；默认环境变量 FRAME_TOOL_LIBRARY，再默认仓库下的 library/')
    p=sub.add_parser('apply');p.add_argument('--plan',required=True);p.add_argument('--review',required=True)
    p=sub.add_parser('verify');p.add_argument('--plan',required=True)
    args=parser.parse_args()
    if args.command=='prepare':
        root=library_root(args.library);plan=prepare(Library(root/'pending',root/'official'),args.ids,args.out);value={'targets':len(plan['targets']),'review':sum(not t.get('skip') for t in plan['targets'])}
    elif args.command=='apply': value=apply(args.plan,args.review)
    else: value=verify(args.plan)
    print(json.dumps(value,ensure_ascii=False))
