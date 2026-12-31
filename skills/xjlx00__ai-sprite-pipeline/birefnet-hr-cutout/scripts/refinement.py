"""Detail-protected HR edge refinement; no species IDs or fixed image regions."""
import cv2
import numpy as np
from PIL import Image
from temporal import stabilize_frame, maps
from edges import despill_edges


def guided_alpha(rgb, alpha, radius, epsilon):
    image = rgb.astype(np.float32) / 255
    p = alpha.astype(np.float32) / 255
    box = lambda a: cv2.boxFilter(a, -1, (2*radius+1,)*2, normalize=True, borderType=cv2.BORDER_REFLECT)
    mean, mp = box(image), box(p)
    covariance = np.empty((*p.shape, 3, 3), np.float32)
    for j in range(3):
        for k in range(3):
            covariance[:, :, j, k] = box(image[:, :, j]*image[:, :, k])-mean[:, :, j]*mean[:, :, k]+(epsilon if j == k else 0)
    cross = box(image*p[:, :, None])-mean*mp[:, :, None]
    coefficient = np.linalg.solve(covariance, cross[:, :, :, None])[:, :, :, 0]
    intercept = mp-np.sum(coefficient*mean, axis=2)
    return np.clip(np.sum(box(coefficient)*image, axis=2)+box(intercept), 0, 1)*255


def foreground_estimate(image, alpha, kernel):
    """CPU blur-fusion formulation used by BiRefNet / Photoroom.

    Reference: github.com/ZhengPeng7/BiRefNet/blob/main/image_proc.py,
    FB_blur_fusion_foreground_estimator_cpu_2. RGB and Alpha are floats 0..1.
    This estimates RGB, not RGB multiplied by Alpha; never invokes a GPU.
    """
    a = alpha[:, :, None]
    foreground, background = image, image
    for size in (kernel, 6):
        blurred_alpha = cv2.blur(a, (size, size))[:, :, None]
        fg = cv2.blur(foreground*a, (size, size))/(blurred_alpha+1e-5)
        bg = cv2.blur(background*(1-a), (size, size))/(1-blurred_alpha+1e-5)
        foreground = np.clip(fg+a*(image-a*fg-(1-a)*bg), 0, 1)
        background = bg
    return foreground


def prepare_guidance(rgbs, alphas, cfg, bg=None, locks=None):
    """Current frame only; distances and thin structure locks use repaired Alpha."""
    guided, distances, protected = [], [], []
    for rgb, alpha in zip(rgbs, alphas):
        distance = cv2.distanceTransform((alpha > 0).astype(np.uint8), cv2.DIST_L2, 5)
        thin = (distance > 0) & (distance <= cfg['thin_radius_px'])
        thin &= distance >= cv2.dilate(distance, np.ones((3, 3), np.uint8))
        pad = cfg['thin_protection_px']
        lock = cv2.dilate(thin.astype(np.uint8), np.ones((2*pad+1,)*2, np.uint8)) > 0
        # Crop only as an optimization, with enough halo for both box filters.
        yy, xx = np.where(alpha > 0)
        result = alpha.copy()
        if len(xx):
            halo = 2*cfg['guide_radius']+2
            y0, y1 = max(0, int(yy.min())-halo), min(alpha.shape[0], int(yy.max())+halo+1)
            x0, x1 = max(0, int(xx.min())-halo), min(alpha.shape[1], int(xx.max())+halo+1)
            ac = alpha[y0:y1, x0:x1]
            estimate = guided_alpha(rgb[y0:y1, x0:x1], ac, cfg['guide_radius'], cfg['guide_epsilon'])
            active = (ac > 0) & (ac < 250) & (distance[y0:y1, x0:x1] <= cfg['edge_band_px'])
            target = result[y0:y1, x0:x1]
            mix = cfg['guide_mix']
            target[active] = np.rint(np.clip((1-mix)*ac[active]+mix*estimate[active], 0, 255)).astype(np.uint8)
        guided.append(result); distances.append(distance); protected.append(lock)
    prepared = (guided, distances, protected)
    gap = cfg.get('gap_repair', {})
    if gap.get('enabled') and bg is not None:
        hsv = cv2.cvtColor(np.asarray(bg, np.float32).reshape(1, 1, 3)/255, cv2.COLOR_RGB2HSV)[0, 0]
        if hsv[1] >= gap['background_saturation_min']:
            candidates = [shadow_background_cap(rgb, a, bg, gap) for rgb, a in zip(rgbs, alphas)]
            if locks is not None:
                for i, lock in enumerate(locks):
                    candidates[i][lock] = alphas[i][lock]
            # A separate hypothesis, never a second pass over the final Alpha.
            independent = prepare_guidance(rgbs, candidates, {**cfg, 'gap_repair': {}})
            prepared += ({'alphas': candidates, 'prepared': independent},)
    return prepared


def shadow_background_cap(rgb, alpha, bg, cfg):
    """Candidate for shaded chroma key fringes missed by exact RGB-distance repair.

    Only a hypothesis: final acceptance also requires the ORIGINAL detail locks,
    edge domain and bounded decrease in refine_alpha. Neutral backgrounds skip.
    """
    hsv = cv2.cvtColor(rgb.astype(np.float32)/255, cv2.COLOR_RGB2HSV)
    background_hsv = cv2.cvtColor(np.asarray(bg, np.float32).reshape(1, 1, 3)/255, cv2.COLOR_RGB2HSV)[0, 0]
    if background_hsv[1] < cfg['background_saturation_min']:
        return alpha.copy()
    hd = np.abs((hsv[:, :, 0]-background_hsv[0]+180) % 360-180)
    hue = np.clip((cfg['hue_zero']-hd)/(cfg['hue_zero']-cfg['hue_full']), 0, 1)
    saturation = np.clip((hsv[:, :, 1]-cfg['saturation_zero'])/(cfg['saturation_full']-cfg['saturation_zero']), 0, 1)
    distance = cv2.distanceTransform((alpha > 0).astype(np.uint8), cv2.DIST_L2, 5)
    active = (alpha > 0) & (alpha < 250) & (distance <= cfg['band_px'])
    cap = np.rint(255*(1-hue*saturation)).astype(np.uint8)
    result = alpha.copy(); result[active] = np.minimum(alpha[active], cap[active])
    return result


def refine_alpha(index, grays, alphas, flows, temporal, cfg, prepared, locks=None, rgbs=None):
    # Independent reference and candidate branches, each stabilized ONCE.
    baseline, confidence = stabilize_frame(index, grays, alphas, flows, temporal, locks, rgbs)
    guided, distances, protected = prepared[:3]
    candidate, _ = stabilize_frame(index, grays, guided, flows, temporal, locks, rgbs)
    d = distances[index]
    active = (d > 0) & (d <= cfg['edge_band_px']) & ~protected[index] & (baseline > 0) & (baseline < 255)
    if locks is not None:
        active &= ~locks[index]
    delta = np.clip(candidate.astype(np.float32)-baseline, -cfg['max_alpha_delta'], cfg['max_alpha_delta'])
    output = baseline.copy()
    output[active] = np.rint(baseline.astype(np.float32)[active]+delta[active]).astype(np.uint8)
    if len(prepared) == 4:
        hypothesis = prepared[3]
        alternative, _, _ = refine_alpha(index, grays, hypothesis['alphas'], flows, temporal,
                                         {**cfg, 'gap_repair': {}}, hypothesis['prepared'], locks, rgbs)
        gap = cfg['gap_repair']
        accept = (output > 0) & (output < 250) & (d <= gap['band_px']) & ~protected[index]
        if locks is not None:
            accept &= ~locks[index]
        bounded = np.maximum(output.astype(np.int16)-gap['max_alpha_decrease'], np.minimum(output, alternative))
        output[accept] = bounded[accept].astype(np.uint8)
    return output, confidence, baseline


def interior_rgb_mask(alpha, baseline_alpha, bg, despill_cfg, cfg, distance):
    """Protect reliable interior colors, even when model Alpha is slightly soft.

    Frozen profiles without this option retain their historical pixel behavior.
    Geometry comes from repaired Alpha, not color similarity or anatomy.
    """
    guard = cfg.get('interior_rgb_guard', {})
    if not guard.get('enabled') or (guard.get('neutral_only', True) and
            np.ptp(bg) > despill_cfg['neutral_channel_spread_max']):
        return np.zeros(alpha.shape, dtype=bool)
    return ((distance > cfg['edge_band_px']) &
            (alpha / 255 >= guard['alpha_min']) &
            (baseline_alpha / 255 >= guard['alpha_min']))


def refine_rgb(rgb, alpha, baseline_alpha, bg, despill_cfg, cfg, distance, thin_lock, foreground_lock=None):
    baseline = np.asarray(despill_edges(Image.fromarray(np.dstack((rgb, baseline_alpha))), bg, despill_cfg))
    result = np.array(despill_edges(Image.fromarray(np.dstack((rgb, alpha))), bg, despill_cfg))
    interior = interior_rgb_mask(alpha, baseline_alpha, bg, despill_cfg, cfg, distance)
    # Restore SOURCE color before foreground estimation, so a false spill
    # correction inside the body cannot contaminate nearby edge estimates.
    result[:, :, :3][interior] = rgb[interior]
    source = rgb.copy(); source[alpha > 0] = result[:, :, :3][alpha > 0]
    estimate = foreground_estimate(source.astype(np.float32)/255, alpha.astype(np.float32)/255, cfg['foreground_kernel'])
    active = (alpha > 0) & (distance <= cfg['edge_band_px']) & ~thin_lock
    if foreground_lock is not None:
        active &= ~foreground_lock
    mix = cfg['foreground_mix']
    result[:, :, :3][active] = np.rint(result[:, :, :3][active]*(1-mix)+np.clip(estimate[active]*255, 0, 255)*mix).astype(np.uint8)
    locked = ((distance > cfg['edge_band_px']) & (baseline_alpha == 255)) | thin_lock
    # Locks preserve the candidate Alpha, which is separately validated above.
    result[:, :, :3][locked] = baseline[:, :, :3][locked]
    result[:, :, :3][interior] = rgb[interior]
    if foreground_lock is not None:
        result[:, :, :3][foreground_lock] = rgb[foreground_lock]
    return Image.fromarray(result)


def choose_gap_sequence(rgbs, repaired_alphas, distances, flows, baseline, candidate, cfg):
    """Compare immutable full-sequence candidates on one fixed source-flow domain.

    A diagnostic non-regression gate, not visual acceptance or matting truth.
    Never select just an anatomical region or alternate versions per frame.
    """
    totals = np.zeros((2, 3), np.float64); samples = 0
    for i in range(len(rgbs)-1):
        if (i, i+1) not in flows or (i+1, i) not in flows:
            continue
        mx, my = maps(flows[i, i+1]); h, w = repaired_alphas[i].shape
        warp = lambda value: cv2.remap(value.astype(np.float32), mx, my, cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT)
        domain = (distances[i] <= cfg['band_px']) & ((repaired_alphas[i] > 5) | (warp(repaired_alphas[i+1]) > 5))
        domain &= (mx >= 0) & (my >= 0) & (mx < w-1) & (my < h-1)
        domain &= np.linalg.norm(flows[i, i+1]+warp(flows[i+1, i]), axis=2) < cfg['fb_max_error_px']
        domain &= np.max(np.abs(rgbs[i].astype(np.float32)-warp(rgbs[i+1])), axis=2) < cfg['source_rgb_max_error']
        samples += int(domain.sum())
        for k, sequence in enumerate((baseline, candidate)):
            a, b = np.asarray(sequence[i]).astype(np.float32), np.asarray(sequence[i+1]).astype(np.float32)
            aa = a[:, :, 3:4]/255; ba = warp(b[:, :, 3])[:, :, None]/255
            ca = a[:, :, :3]*aa; cb = warp(b[:, :, :3]*(b[:, :, 3:4]/255))
            values = (np.abs(a[:, :, 3]-ba[:, :, 0]*255), np.abs(ca-cb).mean(2), np.abs(ca+255*(1-aa)-cb-255*(1-ba)).mean(2))
            totals[k] += [float(value[domain].sum()) for value in values]
    if samples < cfg['minimum_samples']:
        return False, {'accepted': False, 'reason': 'insufficient_reliable_motion_samples', 'samples': samples}
    values = totals/samples
    no_regression = bool(np.all(values[1] <= values[0]*(1+cfg['relative_tolerance'])+1e-6))
    improvement = bool(np.any(values[1] < values[0]*(1-cfg['minimum_relative_gain'])))
    accepted = no_regression and improvement
    return accepted, {'accepted': accepted, 'reason': 'nonregression_and_gain' if accepted else 'keep_06_due_to_regression_or_no_gain',
                      'samples': samples, 'baseline06': dict(zip(('alpha', 'black', 'white'), values[0].tolist())),
                      'candidate': dict(zip(('alpha', 'black', 'white'), values[1].tolist()))}
