import cv2
import numpy as np


def maps(flow):
    h, w = flow.shape[:2]
    yy, xx = np.mgrid[:h, :w].astype(np.float32)
    return xx + flow[..., 0], yy + flow[..., 1]


def aligned_neighbor(gray, other_gray, alpha, other_alpha, forward, reverse, cfg):
    mx, my = maps(forward)
    h, w = alpha.shape
    sample = lambda a: cv2.remap(a, mx, my, cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT)
    warped_alpha = sample(other_alpha.astype(np.float32) / 255)
    fb = np.linalg.norm(forward + sample(reverse), axis=2)
    photo = np.abs(gray.astype(np.float32) - sample(other_gray.astype(np.float32)))
    current = alpha.astype(np.float32) / 255
    edge = (current > cfg['edge_alpha_lo']) & (current < cfg['edge_alpha_hi'])
    valid = (mx >= 0) & (my >= 0) & (mx <= w - 1) & (my <= h - 1)
    valid &= (fb <= cfg['fb_max_error_px']) & (photo <= cfg['photometric_max_error'])
    valid &= (np.abs(warped_alpha - current) <= cfg['alpha_max_difference']) & edge
    return warped_alpha, valid


def neighbors(index, count, flows):
    choices = [j for j in (index-1, index+1) if 0 <= j < count]
    if count > 2 and index in (0, count-1):
        other = count-1 if index == 0 else 0
        if (index, other) in flows:
            choices.append(other)
    return choices


def composed_neighbors(index, count, flows, radius):
    """Follow only existing consecutive/accepted-loop links; compose both ways."""
    seen={index}
    for direction in (-1,1):
        path=[index];forward=None
        for distance in range(1,radius+1):
            previous=path[-1];j=(previous+direction)%count
            if j in path or (previous,j) not in flows:
                break
            edge=flows[previous,j]
            if forward is None:forward=edge.copy()
            else:
                mx,my=maps(forward)
                forward+=cv2.remap(edge,mx,my,cv2.INTER_LINEAR,borderMode=cv2.BORDER_CONSTANT)
            path.append(j)
            reverse=flows[path[-1],path[-2]].copy()
            for k in range(len(path)-2,0,-1):
                mx,my=maps(reverse)
                reverse+=cv2.remap(flows[path[k],path[k-1]],mx,my,cv2.INTER_LINEAR,borderMode=cv2.BORDER_CONSTANT)
            if j not in seen:
                yield j,forward.copy(),reverse,distance
                seen.add(j)


def stabilize_frame(index, grays, alphas, flows, cfg, locks=None, rgbs=None):
    if cfg.get('contour', {}).get('enabled'):
        return stabilize_contour(index, grays, alphas, flows, cfg, locks, rgbs)
    alpha = alphas[index]
    total = alpha.astype(np.float32) / 255
    weights = np.ones(alpha.shape, np.float32)
    confidence = np.zeros(alpha.shape, np.uint8)
    for j in neighbors(index, len(alphas), flows):
        warped, valid = aligned_neighbor(grays[index], grays[j], alpha, alphas[j],
                                         flows[index, j], flows[j, index], cfg)
        weight = cfg['neighbor_weight'] * valid
        total += weight * warped
        weights += weight
        confidence += valid.astype(np.uint8)
    out = np.rint(np.clip(total / weights, 0, 1) * 255).astype(np.uint8)
    protected = (alpha / 255 <= cfg['edge_alpha_lo']) | (alpha / 255 >= cfg['edge_alpha_hi'])
    out[protected] = alpha[protected]
    assert np.array_equal(out[confidence == 0], alpha[confidence == 0])
    assert np.array_equal(out[protected], alpha[protected])
    return out, confidence


def compute_flows(grays, cfg, loop=False):
    flows = {}
    for i in range(len(grays) - 1):
        for a, b in [(i, i + 1), (i + 1, i)]:
            flows[a, b] = cv2.calcOpticalFlowFarneback(grays[a], grays[b], None, **cfg['farneback'])
            assert np.isfinite(flows[a, b]).all()
    if loop and len(grays) > 2:
        for a,b in [(0,len(grays)-1),(len(grays)-1,0)]:
            flows[a,b] = cv2.calcOpticalFlowFarneback(grays[a],grays[b],None,**cfg['farneback'])
            assert np.isfinite(flows[a,b]).all()
    return flows


def gate_loop(flows, rgbs, alphas, cfg, requested):
    """Accept a loop only with broad foreground correspondence in both directions."""
    receipt = {'requested': bool(requested), 'accepted': False, 'valid_ratios': []}
    last = len(alphas)-1
    if not requested or last < 2 or (0,last) not in flows:
        return receipt
    settings = cfg['loop']
    for i,j in [(0,last),(last,0)]:
        mx,my=maps(flows[i,j]);h,w=alphas[i].shape
        sample=lambda v:cv2.remap(v.astype(np.float32),mx,my,cv2.INTER_LINEAR,borderMode=cv2.BORDER_CONSTANT)
        domain=alphas[i]>12
        valid=(mx>=0)&(my>=0)&(mx<=w-1)&(my<=h-1)
        valid &= np.linalg.norm(flows[i,j]+sample(flows[j,i]),axis=2)<=settings['fb_max_error_px']
        valid &= np.max(np.abs(rgbs[i].astype(np.float32)-sample(rgbs[j])),axis=2)<=settings['source_rgb_max_error']
        valid &= np.abs(alphas[i].astype(np.float32)-sample(alphas[j]))<=settings['alpha_max_difference']*255
        receipt['valid_ratios'].append(float(valid[domain].mean()) if domain.any() else 0.)
    receipt['accepted']=min(receipt['valid_ratios'])>=settings['minimum_valid_ratio']
    if not receipt['accepted']:
        flows.pop((0,last));flows.pop((last,0))
    return receipt


def stabilize_contour(index, grays, alphas, flows, cfg, locks=None, rgbs=None):
    """One nonrecursive temporal pass; relax extreme Alpha only in a narrow band."""
    p=cfg['contour'];alpha=alphas[index];a=alpha.astype(np.float32)/255
    support=(a>.5).astype(np.uint8)
    inside=cv2.distanceTransform(support,cv2.DIST_L2,5)
    outside=cv2.distanceTransform(1-support,cv2.DIST_L2,5)
    narrow=np.where(support>0,inside,outside)<=p['band_px']
    soft=(a>cfg['edge_alpha_lo'])&(a<cfg['edge_alpha_hi'])
    domain=soft|narrow
    locked=np.zeros(alpha.shape,bool) if locks is None else locks[index]
    domain &= ~locked
    samples=[];valids=[];weights=[]
    h,w=alpha.shape
    for j in neighbors(index,len(alphas),flows):
        mx,my=maps(flows[index,j]);sample=lambda v:cv2.remap(v.astype(np.float32),mx,my,cv2.INTER_LINEAR,borderMode=cv2.BORDER_CONSTANT)
        other=sample(alphas[j])/255
        fb=np.linalg.norm(flows[index,j]+sample(flows[j,index]),axis=2)
        photo=np.abs(grays[index].astype(np.float32)-sample(grays[j]))
        if rgbs is not None:
            photo=np.max(np.abs(rgbs[index].astype(np.float32)-sample(rgbs[j])),axis=2)
        valid=domain&(mx>=0)&(my>=0)&(mx<=w-1)&(my<=h-1)
        valid &= (fb<=p['fb_max_error_px'])&(photo<=p['source_rgb_max_error'])
        valid &= np.abs(other-a)<=p['alpha_max_difference']
        if locks is not None:
            # Avoid transporting an explicit mask or a cleared key hole into its rim.
            valid &= sample(locks[j].astype(np.uint8))<.01
        weight=p['neighbor_weight']*np.clip(1-photo/p['source_rgb_max_error'],0,1)*valid
        samples.append(other);valids.append(valid);weights.append(weight)
    total=a.copy();denom=np.ones_like(a);confidence=np.zeros(alpha.shape,np.uint8)
    # Extreme / newly relaxed pixels require agreement of TWO temporal observations.
    strict=~soft
    consensus=np.zeros(alpha.shape,bool)
    if len(samples)==2:
        consensus=valids[0]&valids[1]&(np.abs(samples[0]-samples[1])<=p['neighbor_agreement'])
    for other,valid,weight in zip(samples,valids,weights):
        use=~strict|consensus
        weight=weight*use
        total+=other*weight;denom+=weight;confidence+=(weight>0).astype(np.uint8)
    delta=np.clip(total/denom-a,-p['max_alpha_change'],p['max_alpha_change'])
    out=np.rint(np.clip(a+delta,0,1)*255).astype(np.uint8)
    out[~domain]=alpha[~domain]
    assert np.array_equal(out[locked],alpha[locked])
    assert np.array_equal(out[confidence==0],alpha[confidence==0])
    return out,confidence
