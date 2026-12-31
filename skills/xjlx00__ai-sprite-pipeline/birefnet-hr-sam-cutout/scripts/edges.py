"""Background-aware edge RGB correction, with legacy snapshot compatibility."""
import cv2
import numpy as np
from PIL import Image
from temporal import maps, composed_neighbors


def animation_bg_color(frames):
    samples = []
    for frame in frames:
        arr = np.asarray(frame.convert('RGB'), dtype=np.float32)
        h, w = arr.shape[:2]
        band = max(1, min(h, w) // 20)
        pixels = np.concatenate([arr[:band].reshape(-1, 3), arr[-band:].reshape(-1, 3),
                                 arr[:, :band].reshape(-1, 3), arr[:, -band:].reshape(-1, 3)])
        samples.append(np.median(pixels, axis=0))
    return np.median(np.stack(samples), axis=0)


def despill_edges(rgba, bg, cfg):
    algorithm = cfg.get('algorithm', 'legacy_alpha_unmix')
    if algorithm == 'background_aware_edges_v3':
        muted = cfg.get('muted_projection')
        if muted and cfg.get('muted_projection_active', False):
            # The pipeline already verified the actual background palette.
            # Weak chroma must not trigger hue replacement of opaque pixels.
            weak = dict(cfg, hi=.98)
            weak.update(muted)
            return local_despill(rgba, bg, weak)
        if float(np.ptp(np.asarray(bg))) <= cfg['neutral_channel_spread_max']:
            # Neutral spill shifts brightness; do not suppress one RGB channel.
            neutral = dict(cfg, hi=.98)
            neutral.update(cfg['neutral_projection'])
            return local_despill(rgba, bg, neutral)
        return chroma_edge_despill(rgba, bg, cfg)
    if algorithm == 'local_background_projection_chroma_v2':
        return chroma_edge_despill(rgba, bg, cfg)
    if algorithm == 'local_background_projection_v1':
        return local_despill(rgba, bg, cfg)
    if algorithm != 'legacy_alpha_unmix':
        raise ValueError('Unknown despill algorithm: '+str(algorithm))
    arr = np.asarray(rgba, dtype=np.float32).copy()
    alpha = arr[:, :, 3:4] / 255
    weight = np.clip((alpha - cfg['lo']) / cfg['ramp_lo'], 0, 1)
    weight *= np.clip((cfg['hi'] - alpha) / cfg['ramp_hi'], 0, 1)
    if not weight.any():
        return rgba.copy()
    rgb = arr[:, :, :3]
    bg = np.asarray(bg, dtype=np.float32).reshape(1, 1, 3)
    foreground = np.clip((rgb - (1 - alpha) * bg) / np.maximum(alpha, 1e-6), 0, 255)
    arr[:, :, :3] = np.clip(rgb + weight * (foreground - rgb), 0, 255)
    return Image.fromarray(arr.astype(np.uint8))


def local_despill(rgba, bg, cfg):
    """Estimate actual spill toward B from nearby opaque F, never assume 1-alpha."""
    original = np.asarray(rgba)
    rgb = original[:, :, :3].astype(np.float32)
    alpha = original[:, :, 3].astype(np.float32)/255
    eligible = (alpha > cfg['lo']) & (alpha < cfg['hi'])
    seeds = (alpha >= cfg['anchor_alpha']).astype(np.uint8)
    erosion = cfg['anchor_erode_px']
    if erosion:
        seeds = cv2.erode(seeds, np.ones((2*erosion+1,)*2,np.uint8))
    if not eligible.any() or not seeds.any():
        return rgba.copy()
    # Each zero pixel gets a unique label; all other pixels get their nearest seed.
    distance, labels = cv2.distanceTransformWithLabels(1-seeds, cv2.DIST_L2, 5, labelType=cv2.DIST_LABEL_PIXEL)
    lookup = np.zeros((int(labels.max())+1,3),np.float32)
    lookup[labels[seeds > 0]] = rgb[seeds > 0]
    foreground = lookup[labels]
    direction = np.asarray(bg,np.float32).reshape(1,1,3)-foreground
    delta = rgb-foreground
    norm2 = np.sum(direction*direction,axis=2)
    fraction = np.sum(delta*direction,axis=2)/np.maximum(norm2,1)
    residual = np.linalg.norm(delta-fraction[:,:,None]*direction,axis=2)
    evidence = eligible & (distance <= cfg['anchor_radius_px']) & (norm2 >= cfg['minimum_color_separation']**2)
    evidence &= (fraction > 0) & (fraction < 1) & (residual < cfg['residual_zero'])
    confidence = np.clip((cfg['residual_zero']-residual)/(cfg['residual_zero']-cfg['residual_full']),0,1)
    # Segmentation Alpha is not a physical mixing ratio. Infer spill from RGB only.
    amount = np.clip(fraction,0,cfg['max_background_fraction'])
    amount *= confidence*evidence
    # Subtract only the measured background-directed component. Do not amplify
    # compression noise / local shading by dividing RGB by a small Alpha.
    correction = -amount[:,:,None]*direction
    strength = np.ones(alpha.shape,np.float32)
    tolerance = cfg['overshoot_tolerance']

    def bound_change(change, low, high):
        ratio = np.where(change > 0, high/np.maximum(change,1e-6), low/np.minimum(change,-1e-6))
        return np.where(np.abs(change)>1e-6,np.clip(ratio,0,1),1)

    # Stop at the local foreground's channel values AND its color differences.
    # This prevents green suppression from crossing into a new magenta fringe.
    for channel in range(3):
        target = foreground[:,:,channel]-rgb[:,:,channel]
        strength = np.minimum(strength,bound_change(correction[:,:,channel],np.minimum(target,0)-tolerance,np.maximum(target,0)+tolerance))
    for a,b in [(0,1),(0,2),(1,2)]:
        target = (foreground[:,:,a]-foreground[:,:,b])-(rgb[:,:,a]-rgb[:,:,b])
        change = correction[:,:,a]-correction[:,:,b]
        strength = np.minimum(strength,bound_change(change,np.minimum(target,0)-tolerance,np.maximum(target,0)+tolerance))
    result = original.copy()
    corrected = np.rint(np.clip(rgb+strength[:,:,None]*correction,0,255)).astype(np.uint8)
    result[:,:,:3][evidence] = corrected[evidence]
    return Image.fromarray(result)


def chroma_edge_despill(rgba, bg, cfg):
    """Repair colored key fringes even when a segmentation mask marks them opaque.

    Only use for a chroma background absent from the character. Nearby clean
    foreground colors propagate into the contaminated boundary; interior RGB
    and Alpha are preserved. Neutral backgrounds use the ordinary local method.
    """
    # The ordinary projection stays on soft edges. Only the explicit chroma
    # branch below may touch opaque pixels, within its narrow boundary band.
    projection_config = dict(cfg, hi=min(cfg['hi'], .98))
    result = np.asarray(local_despill(rgba, bg, projection_config)).copy()
    source = np.asarray(rgba)
    rgb = source[:,:,:3].astype(np.float32)
    alpha = source[:,:,3].astype(np.float32)/255
    background_hsv = cv2.cvtColor(np.asarray(bg,np.float32).reshape(1,1,3)/255,cv2.COLOR_RGB2HSV)[0,0]
    if background_hsv[1] < 0.5:
        return Image.fromarray(result)
    hsv = cv2.cvtColor(rgb/255,cv2.COLOR_RGB2HSV)
    hue_distance = np.abs((hsv[:,:,0]-background_hsv[0]+180)%360-180)
    settings = cfg['chroma_edge']
    # Only highly saturated background-like colors are candidates, not the
    # complementary colors or the character's yellow/gold paint.
    hue_weight = np.clip((settings['hue_zero']-hue_distance)/(settings['hue_zero']-settings['hue_full']),0,1)
    sat_weight = np.clip((hsv[:,:,1]-settings['saturation_zero'])/(settings['saturation_full']-settings['saturation_zero']),0,1)
    confidence = hue_weight*sat_weight
    support = (alpha > cfg['lo']).astype(np.uint8)
    interior_distance = cv2.distanceTransform(support,cv2.DIST_L2,5)
    edge = (alpha > cfg['lo']) & (alpha < cfg['hi'])
    edge &= (alpha < .98) | (interior_distance <= settings['opaque_band_px'])
    # Soft but clean foreground is a valid color reference for narrow horns.
    seeds = ((alpha >= settings['reference_alpha']) & (confidence == 0)).astype(np.uint8)
    if not seeds.any():
        return Image.fromarray(result)
    distance,labels = cv2.distanceTransformWithLabels(1-seeds,cv2.DIST_L2,5,labelType=cv2.DIST_LABEL_PIXEL)
    lookup = np.zeros((int(labels.max())+1,3),np.float32)
    lookup[labels[seeds>0]]=rgb[seeds>0]
    reference=lookup[labels]
    weight=confidence*edge*(distance<=settings['reference_radius_px'])
    corrected=np.rint(np.clip(result[:,:,:3].astype(np.float32)*(1-weight[:,:,None])+reference*weight[:,:,None],0,255)).astype(np.uint8)
    result[:,:,:3]=corrected
    return Image.fromarray(result)


def stabilize_corrections(index, stable_frames, spatial_frames, flows, bg, cfg, locks=None):
    """Track only the despill correction, never average the original animation RGB.

    Read immutable spatial results so iteration order cannot recursively smear
    colors. This is the sequence-aware part of the SAME despill stage.
    """
    settings=cfg.get('temporal_correction',{})
    original=np.asarray(stable_frames[index]);spatial=np.asarray(spatial_frames[index])
    if not settings.get('enabled'):
        return spatial_frames[index].copy(), {'changed_pixels':0,'enabled':False}
    rgb=original[:,:,:3].astype(np.float32);a=original[:,:,3].astype(np.float32)/255
    correction=spatial[:,:,:3].astype(np.float32)-rgb
    edge=cv2.distanceTransform((a>cfg['lo']).astype(np.uint8),cv2.DIST_L2,5)<=settings['band_px']
    domain=(a>cfg['lo'])&(a<cfg['hi'])&((a<.98)|edge)
    domain &= np.max(np.abs(correction),axis=2)>=settings['minimum_correction']
    if locks is not None:domain &= ~locks[index]
    total=correction.copy();weight_sum=np.ones(a.shape,np.float32)
    lower=spatial[:,:,:3].astype(np.float32).copy();upper=lower.copy()
    h,w=a.shape
    for j,forward,reverse,frame_distance in composed_neighbors(index,len(stable_frames),flows,settings.get('radius_frames',1)):
        mx,my=maps(forward);sample=lambda v:cv2.remap(v.astype(np.float32),mx,my,cv2.INTER_LINEAR,borderMode=cv2.BORDER_CONSTANT)
        other=np.asarray(stable_frames[j]);other_rgb=other[:,:,:3].astype(np.float32)
        other_final=np.asarray(spatial_frames[j])[:,:,:3].astype(np.float32)
        warped_alpha=sample(other[:,:,3])/255
        photo=np.max(np.abs(rgb-sample(other_rgb)),axis=2)
        fb=np.linalg.norm(forward+sample(reverse),axis=2)
        valid=domain&(mx>=0)&(my>=0)&(mx<=w-1)&(my<=h-1)
        valid &= (fb<=settings['fb_max_error_px'])&(photo<settings['source_rgb_max_error'])
        valid &= (np.abs(warped_alpha-a)<settings['alpha_max_difference'])&(warped_alpha>cfg['lo'])
        if locks is not None:valid &= sample(locks[j].astype(np.uint8))<.01
        other_correction=sample(other_final-other_rgb)
        weight=settings['neighbor_weight']*np.clip(1-photo/settings['source_rgb_max_error'],0,1)*valid/frame_distance
        total+=weight[:,:,None]*other_correction;weight_sum+=weight
        neighbor_color=sample(other_final)
        lower=np.where(valid[:,:,None],np.minimum(lower,neighbor_color),lower)
        upper=np.where(valid[:,:,None],np.maximum(upper,neighbor_color),upper)
    delta=np.clip(total/weight_sum[:,:,None]-correction,-settings['max_change_per_channel'],settings['max_change_per_channel'])
    candidate=np.clip(rgb+correction+delta,lower,upper)
    # Reject a proposal that restores the key's chroma, or creates a complementary
    # hue outside the observed clean-color range. Gray/white/black use the same
    # channel bounds without a fictitious 'green' axis.
    axis=np.asarray(bg,np.float32)-np.mean(bg)
    if np.linalg.norm(axis)>24:
        axis/=np.linalg.norm(axis)
        key_shift=np.sum((candidate-spatial[:,:,:3])*axis,axis=2)
        candidate=np.where((key_shift>settings['key_chroma_increase_tolerance'])[:,:,None],spatial[:,:,:3],candidate)
    out=spatial.copy();out[:,:,:3][domain]=np.rint(np.clip(candidate,0,255)).astype(np.uint8)[domain]
    changed=np.any(out[:,:,:3]!=spatial[:,:,:3],axis=2)
    assert np.array_equal(out[:,:,3],spatial[:,:,3])
    assert not (changed&~domain).any()
    return Image.fromarray(out), {'changed_pixels':int(changed.sum()),'enabled':True}
