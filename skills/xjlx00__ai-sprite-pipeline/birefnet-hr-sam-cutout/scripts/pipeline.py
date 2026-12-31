"""实验变体：BiRefNet-HR 之后用 SAM 参考主体、原片描边补回被漏抠的身体，再做局部 Closed-Form 精修。

SAM 阶段只在 Windows 上测试过（用 PDH 计数器记录显存、用 GPU 锁串行化）。需要 PyTorch、segment-anything、
PyMatting、psutil 和 SAM ViT-B 权重；权重位置用环境变量 SAM_CHECKPOINT 或 <ComfyUI>/models/sams/。
"""
import argparse
import json
import os
from pathlib import Path
import shutil
import sys
import time
sys.dont_write_bytecode=True
import hr_base as hr
from sam_recovery import prompts,select_mask


def reuse(args):
    prepared, profile, workflow=hr.context(args.work)
    manifest=hr.read(args.work/'source_manifest.json'); identities=[]
    for action in prepared['actions']:
        old=Path(manifest['reuse_hr_work'][action]).resolve()
        previous,old_profile,old_workflow=hr.context(old)
        for key in ['crop_box','size','square_size','square_offset']:
            hr.require(prepared[key]==previous[key],'Incompatible HR reuse geometry')
        hr.require(workflow['2']==old_workflow['2'],'Incompatible HR reuse model parameters')
        directory=args.work/action
        inputs=hr.read(directory/'inputs.json'); old_inputs=hr.read(old/action/'inputs.json')
        hr.require(inputs['source_sha256']==old_inputs['source_sha256'],'HR reuse is not the same original')
        jobs=hr.read(old/action/'submission.json');hr.require(len(jobs)==len(inputs['frames']),'HR frame count differs')
        for frame,of,j in zip(inputs['frames'],old_inputs['frames'],jobs):
            hr.require(frame['sha256']==of['sha256'] and frame['full_source_sha256']==of['full_source_sha256'],'HR reuse input differs')
            source=old/action/'output'/f'{action}_{frame["index"]:03}.png'
            hr.require(j['status']=='success' and hr.sha(source)==j['sha256'],'Unverified reused HR model PNG')
            target=directory/'output'/source.name
            hr.require(not target.exists(),'Refuse overwriting existing inference output')
            shutil.copy2(source,target)
        hr.save(directory/'submission.json',jobs)
        identity=hr.read(old/'model_identity.json');identities.append(identity)
    hr.require(all(i==identities[0] for i in identities),'HR reuse models differ')
    hr.require(identities[0]['model']=='BiRefNet-HR' and identities[0]['process_res']==2048,'Not the expected HR2048 model')
    hr.require(hr.sha(Path(identities[0]['path']))==identities[0]['sha256'],'Live HR weight differs from reused evidence')
    hr.save(args.work/'model_identity.json',identities[0])
    hr.save(args.work/'hr_reuse.json',{'verified':True,'from':manifest['reuse_hr_work'],'new_hr_jobs':0,'model_identity':identities[0]})


def sam(args):
    import importlib.util
    for dependency in ['torch','segment_anything','pymatting','cv2','numpy','PIL','psutil']:
        hr.require(importlib.util.find_spec(dependency) is not None,f'Missing local dependency: {dependency}; no automatic install')
    import numpy as np
    from PIL import Image
    from edges import animation_bg_color
    from resource_monitor import ResourceMonitor
    prepared,profile,_=hr.context(args.work);cfg=hr.read(args.work/'sam_profile.json')
    hr.require(hr.sha(args.work/'sam_profile.json')==prepared['sam_profile_sha256'],'SAM profile changed')
    checkpoint=Path(cfg['sam_checkpoint']);hr.require(checkpoint.is_file(),'Local SAM checkpoint missing; no automatic download')
    hr.require(cfg['model_type']=='vit_b' and cfg['precision']=='FP32','Unsupported SAM model or precision')
    hr.require(hr.sha(checkpoint)==prepared['sam_checkpoint_sha256'],'Frozen SAM weight changed')
    # Use the same exclusive GPU lock and queue preflight as existing HR jobs.
    from metrics import Metrics
    guard=Metrics(args.work,'infer',profile['resources'],args.base,hr.request)
    try:
        guard.preflight(2048)
        if args.check_only:
            print('SAM local weight/dependencies/queue preflight passed; no inference');return
        # Queue is empty and this task owns the GPU lock. Release resident Comfy
        # models before loading SAM, rather than relying on shared system RAM.
        import urllib.request
        unload=urllib.request.Request(args.base+'/free',data=json.dumps({'unload_models':True,'free_memory':True}).encode(),headers={'Content-Type':'application/json'})
        with hr.OPENER.open(unload,timeout=30) as response:
            hr.require(200<=response.status<300,'Comfy model unload failed')
        import torch
        from segment_anything import sam_model_registry,SamPredictor
        torch.set_num_threads(cfg['cpu_threads'])
        with ResourceMonitor(args.work/f'sam_resources_{time.time_ns()}.json',comfy_base=args.base) as monitor:
            with monitor.stage('sam_load'):
                hr.require(torch.cuda.is_available(),'SAM GPU is unavailable; no silent CPU fallback')
                model=sam_model_registry[cfg['model_type']]()
                model.load_state_dict(torch.load(checkpoint,map_location='cpu',weights_only=True))
                model.eval().to('cuda');predictor=SamPredictor(model)
                model_hash=hr.sha(checkpoint)
            for action in prepared['actions']:
                directory=args.work/action;inputs=hr.read(directory/'inputs.json')
                dest=directory/'sam';dest.mkdir(exist_ok=True)
                hr.require(not (dest/'receipt.json').exists(),'SAM already completed; use a new work directory')
                rgbs=[Image.open(f['full_source_path']).convert('RGB') for f in inputs['frames']]
                bg=animation_bg_color(rgbs);records=[]
                for f,rgb_image in zip(inputs['frames'],rgbs):
                    index=f['index']; name=f'{action}_{index:03}.png'
                    raw=directory/'output'/name
                    job=next(j for j in hr.read(directory/'submission.json') if j['index']==index)
                    hr.require(hr.sha(raw)==job['sha256'],'HR output changed before SAM')
                    rgb=np.asarray(rgb_image);square=np.asarray(Image.open(raw))[:,:,3]
                    x0,y0,x1,y1=prepared['crop_box'];px,py=prepared['square_offset']
                    a=np.zeros(rgb.shape[:2],np.uint8);a[y0:y1,x0:x1]=square[py:py+y1-y0,px:px+x1-x0]
                    restored=directory/'restored'/name
                    Image.fromarray(np.dstack((rgb,a))).save(restored)
                    with monitor.stage(f'{action}_sam_inference'):
                        try:
                            points,labels,box=prompts(rgb,a,bg,cfg)
                        except ValueError as error:
                            if str(error) not in ['Insufficient reliable HR foreground for automatic SAM prompts','No reliable positive SAM point in thin HR foreground']:
                                raise
                            records.append({'index':index,'selected':None,'candidates':[],'candidate_files':[],
                                'points':[],'labels':[],'box':None,'seconds':0.0,'skipped':str(error),
                                'source_sha256':hr.sha(directory/'source'/name),'hr_restored_sha256':hr.sha(restored),
                                'mask_path':None,'mask_sha256':None})
                            print(f'{action} SAM {index}: kept HR; {error}',flush=True)
                            continue
                        start=time.perf_counter()
                        with torch.inference_mode():
                            predictor.set_image(rgb)
                            masks,scores,logits=predictor.predict(point_coords=points,point_labels=labels,box=box,multimask_output=True)
                        torch.cuda.synchronize();seconds=time.perf_counter()-start
                        chosen,selection=select_mask(masks,scores,a,rgb,bg,cfg)
                        mask_path=dest/name
                        if chosen is not None:Image.fromarray(masks[chosen].astype(np.uint8)*255).save(mask_path)
                        candidate_files=[]
                        for j,m in enumerate(masks):
                            candidate_file=dest/f'{action}_{index:03}_candidate{j}.png'
                            Image.fromarray(m.astype(np.uint8)*255).save(candidate_file)
                            candidate_files.append({'path':str(candidate_file),'sha256':hr.sha(candidate_file)})
                    records.append({'index':index,'selected':chosen,'candidates':selection,'points':points.tolist(),
                        'labels':labels.tolist(),'box':box.tolist(),'seconds':seconds,
                        'source_sha256':hr.sha(directory/'source'/name),'hr_restored_sha256':hr.sha(restored),
                        'mask_path':str(mask_path) if chosen is not None else None,
                        'mask_sha256':hr.sha(mask_path) if chosen is not None else None,'candidate_files':candidate_files})
                    print(f'{action} SAM {index}/{len(rgbs)}: candidate {chosen}, {seconds:.2f}s',flush=True)
                hr.save(dest/'receipt.json',{'model':cfg['model_type'],'checkpoint':str(checkpoint),'checkpoint_sha256':model_hash,
                    'config_sha256':hr.sha(args.work/'sam_profile.json'),'code_sha256':hr.sha(Path(__file__).with_name('sam_recovery.py')),
                    'device':str(next(model.parameters()).device),'precision':cfg['precision'],'frames':records})
            hr.require(hr.sha(checkpoint)==model_hash,'SAM checkpoint changed during inference')
            del predictor,model;torch.cuda.empty_cache()
        guard.check()
    finally:guard.close()


def reuse_sam(args):
    """Reuse verified masks after postprocess-only changes, checking prompts again."""
    import numpy as np
    from PIL import Image
    from edges import animation_bg_color
    hr.require(args.sam_cache is not None,'reuse-sam requires --sam-cache')
    cache=args.sam_cache.resolve();prepared,_,_=hr.context(args.work);old_prepared,_,_=hr.context(cache)
    cfg=hr.read(args.work/'sam_profile.json')
    hr.require(hr.sha(args.work/'sam_profile.json')==hr.sha(cache/'sam_profile.json')==prepared['sam_profile_sha256'],'SAM cached configuration differs')
    hr.require(hr.sha(Path(cfg['sam_checkpoint']))==prepared['sam_checkpoint_sha256'],'SAM cached weight changed')
    for key in ['size','crop_box','square_size','square_offset']:
        hr.require(prepared[key]==old_prepared[key],'SAM cached canvas differs')
    for action in prepared['actions']:
        directory=args.work/action;old=cache/action/'sam/receipt.json';receipt=hr.read(old)
        hr.require(receipt['config_sha256']==prepared['sam_profile_sha256'] and receipt['checkpoint_sha256']==prepared['sam_checkpoint_sha256'],'SAM cache evidence differs')
        inputs=hr.read(directory/'inputs.json');dest=directory/'sam';dest.mkdir(exist_ok=True)
        hr.require(not (dest/'receipt.json').exists(),'Refuse overwriting completed SAM evidence')
        hr.require(len(receipt['frames'])==len(inputs['frames']),'SAM cache frame count differs')
        rgbs=[Image.open(f['full_source_path']).convert('RGB') for f in inputs['frames']];bg=animation_bg_color(rgbs)
        for f,rgb_image,record in zip(inputs['frames'],rgbs,receipt['frames']):
            hr.require(f['index']==record['index'],'SAM cache frame order differs')
            name=f'{action}_{f["index"]:03}.png';rgb=np.asarray(rgb_image)
            square=np.asarray(Image.open(directory/'output'/name))[:,:,3]
            x0,y0,x1,y1=prepared['crop_box'];px,py=prepared['square_offset']
            alpha=np.zeros(rgb.shape[:2],np.uint8);alpha[y0:y1,x0:x1]=square[py:py+y1-y0,px:px+x1-x0]
            Image.fromarray(np.dstack((rgb,alpha))).save(directory/'restored'/name)
            hr.require(hr.sha(directory/'source'/name)==record['source_sha256'] and hr.sha(directory/'restored'/name)==record['hr_restored_sha256'],'SAM cache original or HR Alpha differs')
            if record.get('skipped'):
                try:
                    prompts(rgb,alpha,bg,cfg)
                except ValueError as error:
                    hr.require(str(error)==record['skipped'],'SAM cached prompt rejection differs')
                else:
                    raise ValueError('SAM cached prompt rejection no longer applies')
                continue
            points,labels,box=prompts(rgb,alpha,bg,cfg)
            hr.require(points.tolist()==record['points'] and labels.tolist()==record['labels'] and box.tolist()==record['box'],'SAM cache automatic prompts differ')
            masks=[];candidates=[]
            for entry in record['candidate_files']:
                source=Path(entry['path']);hr.require(hr.sha(source)==entry['sha256'],'SAM cached candidate changed')
                target=dest/source.name;shutil.copy2(source,target);candidates.append({'path':str(target),'sha256':hr.sha(target)})
                masks.append(np.asarray(Image.open(target))>0)
            selected,ranking=select_mask(np.asarray(masks),[r['score'] for r in record['candidates']],alpha,rgb,bg,cfg)
            hr.require(selected==record['selected'],'SAM cache selection differs')
            record['candidate_files']=candidates
            if selected is not None:
                target=dest/name;shutil.copy2(candidates[selected]['path'],target)
                record['mask_path']=str(target);record['mask_sha256']=hr.sha(target)
        receipt['reused_from_receipt']=str(old);receipt['reused_from_receipt_sha256']=hr.sha(old)
        receipt['inference_code_sha256_at_original_run']=receipt.get('inference_code_sha256_at_original_run',receipt['code_sha256'])
        receipt['code_sha256']=hr.sha(Path(__file__).with_name('sam_recovery.py'))
        receipt['cache_validation']='same frozen model/config/source/HR canvas; exact automatic prompts and candidate hashes/selection rechecked'
        hr.save(dest/'receipt.json',receipt)
    hr.save(args.work/'sam_reuse.json',{'cache':str(cache),'new_sam_inferences':0,'verified':True})


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('stage',choices=['prepare','infer','reuse-hr','sam','reuse-sam','finish'])
    parser.add_argument('--work',required=True,type=Path)
    parser.add_argument('--manifest',type=Path)
    parser.add_argument('--base',default=os.environ.get('COMFYUI_URL','http://127.0.0.1:8188'))
    parser.add_argument('--comfy-root',type=Path,default=Path(os.environ['COMFYUI_ROOT']) if os.environ.get('COMFYUI_ROOT') else None)
    parser.add_argument('--check-only',action='store_true')
    parser.add_argument('--save-flows',action='store_true',help='Save diagnostic flow/flows.npz during finish; default keeps flows in memory only')
    parser.add_argument('--sam-cache',type=Path)
    args,unknown=parser.parse_known_args();args.work=args.work.resolve()
    hr.require(not unknown or args.stage in ['prepare','infer','finish'],'Unsupported arguments for this stage')
    hr.require(not args.check_only or args.stage in ['infer','sam'],'check-only applies only to infer/sam')
    hr.require(not args.save_flows or args.stage=='finish','--save-flows applies only to finish')
    if args.stage in ['prepare','infer','finish']:
        hr.require(not (args.stage=='finish' and any(not (args.work/a/'sam/receipt.json').exists() for a in hr.context(args.work)[0]['actions'])),'Run SAM before finish')
        forwarded=[args.stage,'--work',str(args.work),'--base',args.base]+unknown
        if args.comfy_root:forwarded+=['--comfy-root',str(args.comfy_root)]
        if args.manifest:forwarded+=['--manifest',str(args.manifest)]
        if args.check_only:forwarded+=['--check-only']
        if args.save_flows:forwarded+=['--save-flows']
        sys.argv=[sys.argv[0]]+forwarded
        hr.main(default_preset='birefnet_hr')
        if args.stage=='prepare':
            # 冻结前把 SAM 权重解析成绝对路径：SAM_CHECKPOINT 优先，否则按 ComfyUI 目录下的相对路径。
            cfg=hr.read(hr.SKILL/'references/sam_profile.json')
            checkpoint=os.environ.get('SAM_CHECKPOINT') or cfg['sam_checkpoint']
            if not Path(checkpoint).is_absolute():
                hr.require(args.comfy_root is not None,'Set SAM_CHECKPOINT, or --comfy-root/COMFYUI_ROOT to find models/sams/')
                checkpoint=str(args.comfy_root/checkpoint)
            hr.require(Path(checkpoint).is_file(),f'Local SAM checkpoint missing: {checkpoint}; no automatic download')
            cfg['sam_checkpoint']=str(Path(checkpoint).resolve())
            hr.save(args.work/'sam_profile.json',cfg)
            prepared=hr.read(args.work/'prepared.json');prepared['sam_profile_sha256']=hr.sha(args.work/'sam_profile.json')
            cfg=hr.read(args.work/'sam_profile.json');prepared['sam_checkpoint_sha256']=hr.sha(Path(cfg['sam_checkpoint']))
            shutil.copy2(hr.SKILL/'references/source_profile.json',args.work/'source_profile.json')
            prepared['source_profile_sha256']=hr.sha(args.work/'source_profile.json')
            prepared['source_recovery_code_sha256']=hr.sha(hr.SKILL/'scripts/source_recovery.py')
            hr.save(args.work/'prepared.json',prepared)
    elif args.stage=='reuse-hr':reuse(args)
    elif args.stage=='reuse-sam':reuse_sam(args)
    else:sam(args)


if __name__=='__main__':main()
