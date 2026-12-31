"""Generic body recovery. No anatomical coordinates, species IDs or hole fill."""
import hashlib
import json
from pathlib import Path
import time
import cv2
import numpy as np
from PIL import Image


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def background_evidence(rgb, bg, cfg):
    difference = np.max(np.abs(rgb.astype(np.float32)-bg), axis=2)
    exact = difference <= cfg['exact_background_distance']
    n, labels = cv2.connectedComponents(exact.astype(np.uint8), 8)
    exterior = np.zeros(n, bool)
    exterior[np.unique(np.r_[labels[0], labels[-1], labels[:, 0], labels[:, -1]])] = True
    exterior[0] = False
    return difference, exact, exterior[labels]


def prompts(rgb, alpha, bg, cfg):
    trusted = alpha >= cfg['positive_alpha_min']
    if trusted.sum() < 64:
        raise ValueError('Insufficient reliable HR foreground for automatic SAM prompts')
    difference, exact, exterior = background_evidence(rgb, bg, cfg)
    distance = cv2.distanceTransform(trusted.astype(np.uint8), cv2.DIST_L2, 5)
    work = distance.copy(); positive = []
    # First seed each sizeable component; then farthest interior points.
    n, labels, stats, _ = cv2.connectedComponentsWithStats(trusted.astype(np.uint8), 8)
    for label in np.argsort(stats[1:, cv2.CC_STAT_AREA])[::-1]+1:
        if stats[label, cv2.CC_STAT_AREA] < 64 or len(positive) >= cfg['positive_count']:
            continue
        values = np.where(labels == label, work, 0)
        y, x = np.unravel_index(values.argmax(), values.shape)
        if values[y, x] < cfg['positive_distance_min_px']:
            continue
        positive.append([float(x), float(y)])
        cv2.circle(work, (int(x), int(y)), cfg['positive_spacing_px'], 0, -1)
    while len(positive) < cfg['positive_count']:
        y, x = np.unravel_index(work.argmax(), work.shape)
        if work[y, x] < cfg['positive_distance_min_px']:
            break
        positive.append([float(x), float(y)])
        cv2.circle(work, (int(x), int(y)), cfg['positive_spacing_px'], 0, -1)
    if not positive:
        raise ValueError('No reliable positive SAM point in thin HR foreground')
    # Color only enlarges the box for components touching trustworthy HR.
    n, labels = cv2.connectedComponents((difference > cfg['exact_background_distance']).astype(np.uint8), 8)
    body_labels = np.unique(labels[trusted]); body_labels = body_labels[body_labels != 0]
    domain = np.isin(labels, body_labels) | trusted
    y, x = np.where(domain); pad = cfg['box_padding_px']; h, w = alpha.shape
    box = np.array([max(0, x.min()-pad), max(0, y.min()-pad), min(w-1, x.max()+pad), min(h-1, y.max()+pad)], np.float32)
    negative = []
    far = cv2.distanceTransform((~trusted).astype(np.uint8), cv2.DIST_L2, 5)
    for x, y in [(0, 0), (w-1, 0), (0, h-1), (w-1, h-1),
                 (int(box[0]), int(box[1])), (int(box[2]), int(box[1])),
                 (int(box[0]), int(box[3])), (int(box[2]), int(box[3]))]:
        if exterior[y, x] and far[y, x] >= 12:
            negative.append([float(x), float(y)])
    return np.asarray(positive+negative, np.float32), np.asarray([1]*len(positive)+[0]*len(negative), np.int32), box


def select_mask(masks, scores, alpha, rgb, bg, cfg):
    trusted = alpha >= cfg['positive_alpha_min']
    _, exact, exterior = background_evidence(rgb, bg, cfg)
    records = []
    for i, (mask, score) in enumerate(zip(masks, scores)):
        coverage = float((mask & trusted).sum()/trusted.sum())
        contamination = float((mask & exact).sum()/max(1, mask.sum()))
        # Reject clearly unrelated masks; no forced fallback.
        accepted = coverage >= cfg['minimum_hr_coverage'] and contamination <= cfg['maximum_background_fraction']
        rank = float(score) + coverage - contamination*cfg['selection_background_penalty']
        records.append(dict(index=i, score=float(score), hr_coverage=coverage, background_fraction=contamination,
                            area=int(mask.sum()), eligible=accepted, rank=rank))
    eligible = [r for r in records if r['eligible']]
    if not eligible:
        return None, records
    chosen = max(eligible, key=lambda r:r['rank'])['index']
    return chosen, records


def recover_frame(rgb, original_alpha, sam_mask, bg, cfg):
    """Recover only connected substantial omissions; CF runs in bounded local tiles."""
    from pymatting import estimate_alpha_cf
    alpha = original_alpha.copy()
    difference, exact, exterior = background_evidence(rgb, bg, cfg)
    trusted = original_alpha >= cfg['positive_alpha_min']
    # Exact-color exterior is certain background; internal same-color body is
    # ambiguous and cannot be punched out just because its RGB matches gray.
    body = sam_mask & ~exterior
    n, labels = cv2.connectedComponents(body.astype(np.uint8), 8)
    touched = np.unique(labels[trusted]); touched = touched[touched != 0]
    body &= np.isin(labels, touched)
    distance = cv2.distanceTransform(body.astype(np.uint8), cv2.DIST_L2, 5)
    seed = body & (original_alpha < 128) & (distance >= cfg['sam_core_distance_px']) & (difference >= cfg['minimum_body_color_distance'])
    n, labels, stats, _ = cv2.connectedComponentsWithStats(seed.astype(np.uint8), 8)
    eligible = np.zeros(n, bool)
    eligible[1:] = stats[1:, cv2.CC_STAT_AREA] >= cfg['minimum_recovery_pixels']
    recovery = eligible[labels]
    trimap = np.full(alpha.shape, 128, np.uint8)
    receipt = {'seed_pixels':int(recovery.sum()), 'tiles':[], 'pymatting_seconds':0.0}
    if not recovery.any():
        return alpha, trimap, receipt
    band = cfg['local_unknown_band_px']; pad = cfg['local_roi_padding_px']
    region = cv2.dilate(recovery.astype(np.uint8), np.ones((2*(band+2)+1,)*2, np.uint8)) > 0
    # Tiles bound solver RAM without reducing source resolution.
    step = int(np.sqrt(cfg['local_roi_max_pixels']))-2*pad
    yy, xx = np.where(region); h, w = alpha.shape
    for y in range(int(yy.min()), int(yy.max())+1, step):
        for x in range(int(xx.min()), int(xx.max())+1, step):
            central = region[y:min(y+step,h), x:min(x+step,w)]
            if not central.any(): continue
            x0,x1=max(0,x-pad),min(w,x+step+pad); y0,y1=max(0,y-pad),min(h,y+step+pad)
            local_body=body[y0:y1,x0:x1]; local_distance=distance[y0:y1,x0:x1]
            local_region=region[y0:y1,x0:x1]; local_trusted=trusted[y0:y1,x0:x1]
            t=np.full(local_body.shape, .5, np.float64)
            t[(~local_body) | exact[y0:y1,x0:x1]]=0
            t[(local_distance >= band+1) | local_trusted]=1
            # The unchanged HR field is not recomputed or copied through this trimap.
            if not np.any(t==0) or not np.any(t==1):
                raise ValueError('Local matting tile lacks foreground/background seeds')
            start=time.perf_counter()
            skipped = not np.any(t == .5)
            if skipped:
                estimate = t.copy()
            else:
                estimate=estimate_alpha_cf(rgb[y0:y1,x0:x1].astype(np.float64)/255, t,
                    laplacian_kwargs={'epsilon':cfg['closed_form_epsilon']},
                    cg_kwargs={'maxiter':cfg['pcg_max_iterations']})
            elapsed=time.perf_counter()-start; receipt['pymatting_seconds']+=elapsed
            estimate=np.rint(np.clip(estimate,0,1)*255).astype(np.uint8)
            target=alpha[y0:y1,x0:x1]
            # Do not overlap tile central domains, protecting equivalent order.
            active=np.zeros(t.shape,bool)
            active[y-y0:min(y+step,h)-y0, x-x0:min(x+step,w)-x0]=central
            allowed=active & local_body
            target[allowed]=np.maximum(target[allowed],estimate[allowed])
            core=allowed & (t==1) & (target>original_alpha[y0:y1,x0:x1])
            trimap[y0:y1,x0:x1][core]=255
            receipt['tiles'].append({'box':[x0,y0,x1,y1],'foreground':int((t==1).sum()),
                'background':int((t==0).sum()), 'unknown':int((t==.5).sum()),'seconds':elapsed,
                'solver_skipped':'no_unknown_pixels' if skipped else None})
    if not np.all(alpha>=original_alpha):
        raise ValueError('Recovery reduced original HR Alpha')
    if not np.array_equal(alpha[~body], original_alpha[~body]):
        raise ValueError('Recovery filled pixels outside supported SAM body')
    receipt.update(recovered_pixels=int((alpha>original_alpha).sum()),
        recovered_opaque_pixels=int(((alpha>=245)&(original_alpha<128)).sum()),
        protected_core_pixels=int((trimap==255).sum()), original_hr_alpha_preserved=True)
    return alpha, trimap, receipt


def finish_recovery(directory, originals, alphas, bg, cfg):
    receipt=json.loads((directory/'sam/receipt.json').read_text(encoding='utf8'))
    if len(receipt['frames'])!=len(alphas):raise ValueError('Incomplete SAM sequence')
    out=[]; trimaps=[]; checks=[]
    source_cfg=None
    prepared=json.loads((directory.parent/'prepared.json').read_text(encoding='utf8'))
    has_source_snapshot='source_profile_sha256' in prepared or 'source_recovery_code_sha256' in prepared
    if has_source_snapshot:
        if not (directory.parent/'source_profile.json').is_file():
            raise ValueError('Frozen source recovery profile is missing')
        if sha(directory.parent/'source_profile.json')!=prepared['source_profile_sha256']:
            raise ValueError('Frozen source recovery profile changed')
        if sha(Path(__file__).with_name('source_recovery.py'))!=prepared['source_recovery_code_sha256']:
            raise ValueError('Source recovery code changed after prepare')
        source_cfg=json.loads((directory.parent/'source_profile.json').read_text(encoding='utf8'))
    elif (directory.parent/'source_profile.json').exists():
        raise ValueError('Source recovery profile was not frozen by prepare')
    (directory/'recovered').mkdir(exist_ok=True); (directory/'recovery_trimaps').mkdir(exist_ok=True)
    for i,(rgb,alpha,check) in enumerate(zip(originals,alphas,receipt['frames'])):
        name=f'{directory.name}_{i+1:03}.png'
        if sha(directory/'restored'/name)!=check['hr_restored_sha256'] or sha(directory/'source'/name)!=check['source_sha256']:
            raise ValueError('SAM source or HR mask changed')
        if check['selected'] is None:
            recovered=alpha.copy();trimap=np.full(alpha.shape,128,np.uint8);r={'skipped':'no eligible SAM candidate'}
        else:
            path=Path(check['mask_path'])
            if sha(path)!=check['mask_sha256']:raise ValueError('SAM mask changed')
            sam_mask=np.asarray(Image.open(path))>0
            source_report=None
            if source_cfg and source_cfg['enabled']:
                from source_recovery import recover_source_frame
                recovered,trimap,source_report=recover_source_frame(np.asarray(rgb),alpha,sam_mask,bg,source_cfg)
            else:
                recovered=None
            if recovered is None:
                recovered,trimap,r=recover_frame(np.asarray(rgb),alpha,sam_mask,bg,cfg)
                if source_report is not None:r['source_fallback']=source_report
            else:
                r=source_report
        Image.fromarray(np.dstack((np.asarray(rgb),recovered))).save(directory/'recovered'/name)
        Image.fromarray(trimap).save(directory/'recovery_trimaps'/name)
        out.append(recovered);trimaps.append(trimap);checks.append({'index':i+1,**r})
        print(f'{directory.name} recovery {i+1}/{len(alphas)}: {r.get("recovered_opaque_pixels",0)} opaque pixels',flush=True)
    report={'frames':checks,'config':cfg,'source_config':source_cfg,
            'source_sam_receipt_sha256':sha(directory/'sam/receipt.json')}
    (directory/'recovery.json').write_text(json.dumps(report,indent=2),encoding='utf8')
    return out,trimaps,report
