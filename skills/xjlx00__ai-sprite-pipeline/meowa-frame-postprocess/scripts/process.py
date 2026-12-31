"""MEOWA帧动画后处理：先去泛白，再审阅轮廓／受击起点，保存完整选帧；不新建对照。"""
from __future__ import annotations
import argparse, base64, hashlib, json, shutil, sys
from pathlib import Path
from urllib.request import urlopen
from urllib.parse import urlparse
from uuid import uuid4

import pipeline as shared
ROOT = shared.ROOT
from auto_tune import load_frames, browser_thumbnail
from library import Library
from white_frames import detect_white_frames
import contour_frames as contour

read, write, contained = shared.read, shared.write, shared.contained
SCHEMA = "meowa-contour-postprocess-v1"


def algorithm():
    digest = hashlib.sha256()
    for path in (Path(__file__), Path(shared.__file__), ROOT/'frame_tool/contour_frames.py',
                 ROOT/'frame_tool/auto_tune.py', ROOT/'frame_tool/frame_hashes.py',
                 ROOT/'frame_tool/white_frames.py', ROOT/'frame_tool/library.py'):
        digest.update(path.read_bytes())
    return digest.hexdigest()


def plan_digest(plan):
    return hashlib.sha256(json.dumps({k:v for k,v in plan.items() if k!='plan_digest'},
                                     sort_keys=True).encode()).hexdigest()


def evidence(data):
    if data['name'].endswith('_抽帧前对照') or '_抽帧前对照_' in data['name']:
        return '用户保留的抽帧前对照'
    if 'editor_frames' in data:
        return '已有完整选帧／整理记录'
    if data.get('source_id') and data.get('frames'):
        numbers=[row.get('source_number',i+1) for i,row in enumerate(data['frames'])]
        if numbers!=list(range(1,len(numbers)+1)):
            return '已有明确来源号选帧记录，保留现有人工选择；缺失事件另补'
    return shared.done_evidence(data)


def inventory(lib, species):
    rows, errors = lib.scan_packages()
    return {'targets':[{'id':d['id'],'name':d['name'],'species':d['creature_id'],'action':d['action'],
                       'frame_count':d['frame_count'],'duration_ms':d['duration_ms'],
                       'processed_evidence':evidence(d)} for _,d in rows if not species or int(d['creature_id']) in species],
            'errors':errors}


def named(source, suffix):
    name = source['name'] + suffix
    if len(name)>80:
        name=source['name'][:80-len(suffix)-9]+suffix+'_'+source['id'][:8]
    return name


def prepare(lib, ids, out, settings, mode):
    out=contained(out)
    if (out/'plan.json').exists():
        raise ValueError('工作目录已有计划，不能覆盖；请复用或另选任务目录。')
    if len(ids)!=len(set(ids)):
        raise ValueError('来源ID重复。')
    settings=contour.validate_settings(settings)
    targets=[]
    out.mkdir(parents=True,exist_ok=True)
    for asset_id in ids:
        with lib.lock:
            folder,data=lib.find(asset_id)
            current=lib.current(data)
            skip=evidence(data)
            if data['action'] not in contour.ACTIONS:
                skip='本规则仅四类动作，施法不猜测'
            if current and current['id']==data['id']:
                skip='正式版本不自动覆盖；明确授权后另行安排'
            target={'id':asset_id,'name':data['name'],'species':data['creature_id'],'action':data['action'],
                    'revision':lib.revision(data),'fingerprint':lib.fingerprint(folder,data),
                    'markers':data.get('markers',{}),'skip_reason':skip,
                    'output_name':data['name'] if mode=='original' else named(data,'_后处理')}
            if skip:
                targets.append(target)
                continue
            rows=load_frames(folder,data)
            lib.checked_source(asset_id,target['revision'],target['fingerprint'])
        pages=shared.draw_sequence(out,target,rows)
        target['review_pages']=pages
        target['frames']=[{'frame':i+1,'source_number':r[2],'duration_ms':r[1],
                          'sha256':hashlib.sha256(r[0]).hexdigest()} for i,r in enumerate(rows)]
        white=detect_white_frames([browser_thumbnail(r[0]) for r in rows])
        protected={n+1 for n in target['markers'].values()}
        eligible=[n for n in range(1,len(rows)+1) if n not in {i+1 for i in white['indices']}-protected]
        metrics=contour.measure([r[0] for r in rows],eligible,settings)
        target['white_analysis']=white
        target['proposed_groups']=contour.propose(data['action'],eligible,metrics,settings)
        target['contour_metrics']=metrics
        targets.append(target)
    plan={'schema':SCHEMA,'plan_id':uuid4().hex,'algorithm':algorithm(),'settings':settings,'save_mode':mode,
          'create_comparison':False,
          'pending':str(lib.pending.resolve()),'official':str(lib.official.resolve()),'targets':targets}
    plan['plan_digest']=plan_digest(plan)
    review={'schema':SCHEMA,'plan_id':plan['plan_id'],'targets':[{'id':t['id'],
            'status':'skip' if t['skip_reason'] else 'pending','reason':t['skip_reason'],
            'white_frames':[i+1 for i in t.get('white_analysis',{}).get('indices',[])],
            'same_groups':t.get('proposed_groups',[]),'hit_start':None} for t in targets]}
    write(out/'plan.json',plan);write(out/'review.json',review)
    return {'plan':str(out/'plan.json'),'review':str(out/'review.json'),'targets':len(targets),
            'skipped':sum(bool(t['skip_reason']) for t in targets)}


def load_plan(path):
    path=contained(path);plan=read(path)
    if plan.get('schema')!=SCHEMA or not plan.get('targets'):
        raise ValueError('这不是当前轮廓后处理计划；不能消费旧智能抽帧计划。')
    if plan.get('plan_digest')!=plan_digest(plan):
        raise ValueError('准备计划的来源、设置或输出已改变，请重新准备；只编辑review。')
    lib=Library(contained(plan['pending']),contained(plan['official']))
    return path,plan,lib


def prepared_rows(out,target):
    folder=out/Path(target['review_pages'][0]).parent
    rows=[]
    for frame in target['frames']:
        png=(folder/f"frame_{frame['frame']:03}.png").read_bytes()
        if hashlib.sha256(png).hexdigest()!=frame['sha256']:
            raise ValueError('准备帧发生变化，请重新准备，不接受被改过的源图。')
        rows.append((png,frame['duration_ms'],frame['source_number']))
    return rows


def decisions(plan,review,out):
    if review.get('schema')!=SCHEMA or review.get('plan_id')!=plan['plan_id']:
        raise ValueError('审阅与当前计划不匹配。')
    entries=review.get('targets',[])
    by_id={r['id']:r for r in entries}
    if len(by_id)!=len(entries) or set(by_id)!={t['id'] for t in plan['targets']}:
        raise ValueError('审阅须与计划逐条对应，不得重复或遗漏。')
    result={}
    for target in plan['targets']:
        row=by_id[target['id']]
        if row.get('status') not in ('ready','skip') or not isinstance(row.get('reason'),str) or not row['reason'].strip():
            raise ValueError('须实际看图，填ready或skip及理由；pending不执行。')
        if target['skip_reason'] and row['status']!='skip':
            raise ValueError('已有整理、对照或正式版本不能由此流程重做。')
        if row['status']=='skip':
            result[target['id']]=None
            continue
        whites=row.get('white_frames')
        candidates={i+1 for i in target['white_analysis']['indices']}
        if not isinstance(whites,list) or any(type(i) is not int for i in whites) or len(whites)!=len(set(whites)) or not set(whites)<=candidates:
            raise ValueError('去泛白只可取消已检测的候选；保留疑似误判帧，不猜其它删除。')
        rows=prepared_rows(out,target)
        protected={i+1 for i in target['markers'].values()}
        eligible=[i for i in range(1,len(rows)+1) if i not in set(whites)-protected]
        metrics=contour.measure([r[0] for r in rows],eligible,plan['settings'])
        groups=row.get('same_groups')
        if not isinstance(groups,list):
            raise ValueError('审阅须填写实际核对的重复组。')
        result[target['id']]=contour.selection(target['action'],[r[1] for r in rows],whites,groups,
                                               row.get('hit_start'),protected,metrics,plan['settings'])
    return result


def apply(path,review_path):
    path,plan,lib=load_plan(path);out=path.parent
    review=read(contained(review_path))
    if plan['algorithm']!=algorithm():
        raise ValueError('算法已变，须重新准备并看图。')
    digest=hashlib.sha256(json.dumps(review,sort_keys=True).encode()).hexdigest()
    receipt_path=out/'results.json'
    if receipt_path.exists():
        receipt=read(receipt_path)
        if receipt['review_digest']!=digest:
            raise ValueError('已有执行回执且审阅已变，不得重做；重新准备。')
        if (receipt.get('plan_id')!=plan['plan_id'] or
            [r.get('id') for r in receipt['targets']]!=[t['id'] for t in plan['targets']] or
            any(r.get('status') not in ('saved','skipped') for r in receipt['targets'])):
            raise ValueError('已有失败或未完成回执；须核对已保存项、对照与备份，不自动重试覆盖。')
        for row in receipt['targets']:
            if row['status']=='saved':
                folder,data=lib.find(row['output_id'])
                if lib.fingerprint(folder,data)!=row['output_fingerprint']:
                    raise ValueError('上次输出已被修改，不重试覆盖用户编辑。')
        verify(path,None)
        return receipt
    selected=decisions(plan,review,out)
    # Validate every source before the first library mutation.
    for t in plan['targets']:
        _,source=lib.checked_source(t['id'],t['revision'],t['fingerprint'])
        if (t['name']!=source['name'] or t['species']!=source['creature_id'] or
            t['action']!=source['action'] or t['markers']!=source.get('markers',{})):
            raise ValueError('计划身份或人工标记与来源不一致，请重新准备。')
    receipt={'schema':SCHEMA,'plan_id':plan['plan_id'],'review_digest':digest,'targets':[]}
    write(receipt_path,receipt)
    for target in plan['targets']:
        row={'id':target['id'],'name':target['name']}
        decision=selected[target['id']]
        if decision is None:
            row.update(status='skipped',reason=next(r['reason'] for r in review['targets'] if r['id']==target['id']))
        else:
            try:
                rows=prepared_rows(out,target)
                backup=out/'original_packages'/target['name']
                with lib.lock:
                    folder,data=lib.checked_source(target['id'],target['revision'],target['fingerprint'])
                    current=lib.current(data)
                    if current and current['id']==data['id']:
                        row.update(status='skipped',reason='准备后已确认为正式资产，保持不动')
                        receipt['targets'].append(row);write(receipt_path,receipt)
                        continue
                    if not backup.exists():
                        backup.parent.mkdir(parents=True,exist_ok=True);shutil.copytree(folder,backup)
                    elif lib.fingerprint(backup,read(backup/'asset.json'))!=target['fingerprint']:
                        raise ValueError('已有备份不匹配，不覆盖。')
                    selected_numbers=decision['selected']
                    markers={key:selected_numbers.index(index+1) for key,index in target['markers'].items()}
                    payload=[{'png':base64.b64encode(png).decode(),'source_number':number,
                              'duration_ms':decision['durations'][i-1],'selected':i in selected_numbers}
                             for i,(png,ms,number) in enumerate(rows,1)]
                    processing={'algorithm':'white-first-contour-v1','settings':plan['settings'],
                                'source_indices':[i-1 for i in selected_numbers],'white_dropped':decision['white_dropped'],
                                'groups':decision['groups'],'name_color':'yellow',
                                'comparison_created':False}
                    output=lib.save_as(target['id'],target['output_name'],payload,overwrite=plan['save_mode']=='original',
                        expected_revision=target['revision'],expected_fingerprint=target['fingerprint'],markers=markers,
                        processing=processing)
                folder,data=lib.find(output['id'])
                row.update(status='saved',output_id=data['id'],output_name=data['name'],
                           output_fingerprint=lib.fingerprint(folder,data),**decision)
            except (ValueError,OSError,KeyError) as error:
                row.update(status='failed',error=str(error))
        receipt['targets'].append(row);write(receipt_path,receipt)
    return receipt


def verify(path,url):
    path,plan,lib=load_plan(path);out=path.parent;receipt=read(out/'results.json')
    if len(receipt['targets'])!=len(plan['targets']) or any(r['status']=='failed' for r in receipt['targets']):
        raise ValueError('有失败或未执行项目，不能记为通过。')
    checks=0;report=['# MEOWA帧动画后处理回执','','| 动画 | 结果 | 播放帧／全帧 | 时长 | 对照 |','|---|---|---|---|---|']
    live=None
    if url:
        parsed=urlparse(url)
        if parsed.scheme!='http' or parsed.hostname not in ('127.0.0.1','localhost'):
            raise ValueError('可见性核对只访问本机HTTP工具。')
        live={r['id']:r for r in json.loads(urlopen(url.rstrip('/')+'/animations.json',timeout=10).read())}
    for target,row in zip(plan['targets'],receipt['targets']):
        if target['id']!=row['id']:
            raise ValueError('回执次序／身份不匹配。')
        if row['status']=='skipped':
            lib.checked_source(target['id'],target['revision'],target['fingerprint']);checks+=1
            report.append(f"| {target['name']} | 跳过：{row['reason']} | 保持 | 保持 | 保持 |")
            continue
        folder,data=lib.find(row['output_id'])
        if lib.fingerprint(folder,data)!=row['output_fingerprint']:
            raise ValueError('输出已变，按当前事实报告，不沿用旧通过。')
        source=prepared_rows(out,target)
        backup=out/'original_packages'/target['name']
        assert lib.fingerprint(backup,read(backup/'asset.json'))==target['fingerprint'];checks+=1
        editor=data['editor_frames']
        assert len(editor)==len(source)
        for number,(frame,original) in enumerate(zip(editor,source),1):
            assert (folder/frame['file']).read_bytes()==original[0]
            assert frame['source_number']==original[2] and frame['duration_ms']==row['durations'][number-1]
            assert frame['selected']==(number in row['selected']);checks+=3
        assert data['frame_count']==len(row['selected']) and data['duration_ms']==sum(row['durations'][i-1] for i in row['selected']);checks+=2
        expected={key:row['selected'].index(index+1) for key,index in target['markers'].items()}
        assert data['markers']==expected;checks+=1
        if row.get('comparison_id'):  # Historical receipts remain readable.
            before_folder,before=lib.find(row['comparison_id'])
            assert load_frames(before_folder,before)==source and before.get('markers',{})==target['markers'];checks+=2
        else:
            assert plan.get('create_comparison') is False and data['processing']['comparison_created'] is False;checks+=1
        if live is not None:
            assert row['output_id'] in live;checks+=1
            if row.get('comparison_id'):
                assert row['comparison_id'] in live;checks+=1
        report.append(f"| {data['name']} | 已保存；泛白取消{row['white_dropped']}；警告{row['warnings']} | {data['frame_count']}／{len(editor)} | {data['duration_ms']}ms | {row.get('comparison_name','未生成；保留原包备份')} |")
    result={'passed':checks,'failed':0,'targets':len(receipt['targets'])}
    write(out/'verification.json',result);(out/'report.md').write_text('\n'.join(report)+'\n',encoding='utf-8')
    return result


def main():
    parser=argparse.ArgumentParser(description=__doc__);sub=parser.add_subparsers(dest='command',required=True)
    for command in ('inventory','prepare'):
        p=sub.add_parser(command);p.add_argument('--library',help='动画库根目录；默认环境变量 FRAME_TOOL_LIBRARY，再默认仓库下的 library/')
        p.add_argument('--pending');p.add_argument('--official')
        if command=='inventory':p.add_argument('--species',nargs='+',type=int)
        else:
            p.add_argument('--ids',nargs='+',required=True);p.add_argument('--out',required=True)
            p.add_argument('--settings');p.add_argument('--save-mode',choices=('original','candidate'),default='original')
    p=sub.add_parser('apply');p.add_argument('--plan',required=True);p.add_argument('--review',required=True)
    p=sub.add_parser('verify');p.add_argument('--plan',required=True);p.add_argument('--url')
    args=parser.parse_args()
    try:
        if args.command=='inventory':result=inventory(shared.library(args),args.species)
        elif args.command=='prepare':result=prepare(shared.library(args),args.ids,args.out,read(contained(args.settings)) if args.settings else contour.DEFAULTS,args.save_mode)
        elif args.command=='apply':result=apply(args.plan,args.review)
        else:result=verify(args.plan,args.url)
        print(json.dumps(result,ensure_ascii=False,indent=2))
        return int(args.command=='apply' and any(r['status']=='failed' for r in result['targets']))
    except (ValueError,OSError,KeyError,AssertionError) as error:
        print(json.dumps({'error':str(error)},ensure_ascii=False));return 1


if __name__=='__main__':
    raise SystemExit(main())
