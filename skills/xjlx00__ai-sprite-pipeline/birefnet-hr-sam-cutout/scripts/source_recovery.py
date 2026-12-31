"""Restore source-outline-supported omissions without species or anatomical ROIs.

This optional CPU branch never uses SAM as an upper bound. SAM only checks that
the source contour belongs to the same subject. It does not replace HR globally.
"""
import time
import cv2
import numpy as np


def source_body(rgb, alpha, sam, bg, cfg):
    trusted = alpha >= cfg['trusted_alpha_min']
    if trusted.sum() < cfg['minimum_trusted_pixels']:
        return None, None, {'rejected': 'insufficient_trusted_hr'}
    difference = np.max(np.abs(rgb.astype(np.float32)-bg), axis=2)
    exact = difference <= cfg['exact_background_distance']
    gray = cv2.GaussianBlur(cv2.cvtColor(rgb, cv2.COLOR_RGB2GRAY), (3, 3), cfg['gaussian_sigma'])
    edges = cv2.Canny(gray, cfg['canny_low'], cfg['canny_high'])
    k = cfg['close_kernel_px']
    closed = cv2.morphologyEx(edges, cv2.MORPH_CLOSE, np.ones((k, k), np.uint8))
    contours, hierarchy = cv2.findContours(closed, cv2.RETR_TREE, cv2.CHAIN_APPROX_SIMPLE)
    if hierarchy is None:
        return None, None, {'rejected': 'no_source_contour'}
    hierarchy = hierarchy[0]
    records = []; eligible = []
    for index, contour in enumerate(contours):
        if hierarchy[index, 3] != -1:
            continue
        mask = np.zeros(alpha.shape, np.uint8)
        cv2.drawContours(mask, [contour], -1, 1, cv2.FILLED)
        body = mask > 0; area = int(body.sum())
        if not area:
            continue
        coverage = float((body & trusted).sum()/trusted.sum())
        area_ratio = float(area/max(1, sam.sum()))
        background_fraction = float((body & exact & ~trusted).sum()/area)
        accepted = (coverage >= cfg['minimum_hr_coverage'] and
                    area_ratio <= cfg['maximum_area_over_sam'] and
                    background_fraction <= cfg['maximum_exact_background_fraction'])
        record = dict(index=index, area=area, trusted_coverage=coverage,
                      area_over_sam=area_ratio, exact_background_fraction=background_fraction,
                      eligible=bool(accepted))
        records.append(record)
        if accepted:
            eligible.append((coverage-area/alpha.size*.02, index, body, record))
    if not eligible:
        return None, None, {'rejected': 'no_reliable_source_contour', 'candidates': records}
    _, selected, body, record = max(eligible, key=lambda item: item[0])
    holes = np.zeros(alpha.shape, bool); hole_records = []
    # Real internal holes require a closed source edge AND almost uniform
    # background inside it. Isolated neutral shadow pixels are never hole seeds.
    # Closing the OUTER contour repairs tiny breaks. It must not also close
    # small real holes; inspect the original Canny rings independently.
    hole_contours, hole_hierarchy = cv2.findContours(edges, cv2.RETR_TREE, cv2.CHAIN_APPROX_SIMPLE)
    for index, contour in enumerate(hole_contours):
        if hole_hierarchy[0,index,3] == -1:
            continue
        filled = np.zeros(alpha.shape, np.uint8)
        cv2.drawContours(filled, [contour], -1, 1, cv2.FILLED)
        filled_pixels = int(filled.sum())
        if np.any((filled>0)&~body) or filled_pixels < cfg['minimum_closed_hole_pixels']:
            continue
        kernel = (cv2.getStructuringElement(cv2.MORPH_CROSS,(3,3))
                  if filled_pixels < cfg['small_hole_cross_kernel_below_pixels']
                  else np.ones((3,3),np.uint8))
        interior = cv2.erode(filled, kernel) > 0
        area = int(interior.sum())
        if area < cfg['minimum_closed_hole_core_pixels']:
            continue
        median_distance = float(np.median(difference[interior]))
        p90_distance = float(np.quantile(difference[interior], .9))
        trusted_fraction = float(trusted[interior].mean())
        rim = (cv2.dilate(filled,np.ones((3,3),np.uint8))>0)&~(filled>0)
        strong_rim_fraction = float((difference[rim]>=cfg['hole_rim_color_distance']).mean()) if rim.any() else 0
        if (median_distance <= cfg['hole_background_median_distance'] and
                p90_distance <= cfg['hole_background_p90_distance'] and
                trusted_fraction <= cfg['maximum_hole_trusted_fraction'] and
                strong_rim_fraction >= cfg['minimum_hole_strong_rim_fraction']):
            # Keep the complete reliable background patch, including its edge;
            # protecting only an eroded centre allowed local CF to refill it.
            holes |= ((filled>0)&(difference<=cfg['hole_background_support_distance'])&
                      (alpha<cfg['hole_support_max_hr_alpha']))
            hole_records.append(dict(index=index, area=area,
                                     median_distance=median_distance, p90_distance=p90_distance,
                                     trusted_fraction=trusted_fraction,
                                     strong_rim_fraction=strong_rim_fraction))
    body &= ~holes
    return body, holes, dict(selected=selected, candidates=records, closed_holes=hole_records,
                      hole_pixels=int(holes.sum()), **{k:v for k,v in record.items() if k!='index'})


def recover_source_frame(rgb, original_alpha, sam, bg, cfg):
    """Return None on unsupported contours; caller records and uses old SAM path."""
    from pymatting import estimate_alpha_cf
    start = time.perf_counter()
    body, hole_core, receipt = source_body(rgb, original_alpha, sam, bg, cfg)
    receipt['version'] = cfg['version']
    if body is None:
        return None, None, receipt
    trusted = original_alpha >= cfg['trusted_alpha_min']
    inside = cv2.distanceTransform(body.astype(np.uint8), cv2.DIST_L2, 5)
    outside = cv2.distanceTransform((~body).astype(np.uint8), cv2.DIST_L2, 5)
    missing = original_alpha < cfg['recovery_seed_alpha_max']
    distance_from_hr = cv2.distanceTransform(missing.astype(np.uint8),cv2.DIST_L2,5)
    # Require either a real loss extending away from HR or a source-supported
    # interior island. This avoids rebuilding HR's intentionally softened outer
    # ring while still recovering small opaque-body holes and narrow pale bands.
    seed = (inside >= cfg['foreground_core_distance_px']) & missing & (
        (distance_from_hr >= cfg['minimum_seed_distance_from_hr_px']) |
        (inside >= cfg['source_deep_seed_distance_px']))
    n, labels, stats, _ = cv2.connectedComponentsWithStats(seed.astype(np.uint8), 8)
    accepted = np.zeros(n, bool)
    accepted[1:] = stats[1:, cv2.CC_STAT_AREA] >= cfg['minimum_recovery_component_pixels']
    seed = accepted[labels]
    trimap = np.full(original_alpha.shape, 128, np.uint8)
    if not seed.any():
        receipt.update(seed_pixels=0, recovered_pixels=0, protected_core_pixels=0,
                       seconds=time.perf_counter()-start, solver_skipped='no_recovery_seed')
        return original_alpha.copy(), trimap, receipt
    radius = cfg['local_patch_radius_px']
    active = cv2.dilate(seed.astype(np.uint8), np.ones((2*radius+1,)*2, np.uint8)) > 0
    yy, xx = np.where(body); h, w = original_alpha.shape; pad = cfg['roi_padding_px']
    x0, x1 = max(0,int(xx.min())-pad), min(w,int(xx.max())+pad+1)
    y0, y1 = max(0,int(yy.min())-pad), min(h,int(yy.max())+pad+1)
    if (x1-x0)*(y1-y0) > cfg['roi_max_pixels']:
        receipt.update(rejected='source_solver_roi_exceeds_limit')
        return None, None, receipt
    t = np.full(body.shape, .5, np.float64)
    t[outside >= cfg['background_distance_px']] = 0
    # Holes removed from body are exact background only in their reliable core.
    # Unknown boundary pixels are still solved; HR reliable foreground wins.
    t[inside >= cfg['foreground_core_distance_px']] = 1
    t[hole_core] = 0
    t[trusted] = 1
    local = t[y0:y1,x0:x1]
    if not np.any(local==0) or not np.any(local==1):
        receipt.update(rejected='source_solver_missing_fg_bg')
        return None, None, receipt
    solver_start = time.perf_counter()
    if np.any(local==.5):
        estimate = estimate_alpha_cf(rgb[y0:y1,x0:x1].astype(np.float64)/255, local,
                    laplacian_kwargs={'epsilon':cfg['closed_form_epsilon']},
                    cg_kwargs={'maxiter':cfg['pcg_max_iterations']})
    else:
        estimate = local.copy()
    proposed = np.zeros(original_alpha.shape, np.uint8)
    proposed[y0:y1,x0:x1] = np.rint(np.clip(estimate,0,1)*255).astype(np.uint8)
    # A local band surrounds actual omissions. Correct distant HR edges stay as
    # they were; this is not full-frame max(SAM, HR) or a second global shrink.
    allowed = active & (outside < cfg['background_distance_px']) & ~hole_core
    alpha = original_alpha.copy()
    alpha[allowed] = np.maximum(alpha[allowed], proposed[allowed])
    locks = allowed & body & (inside >= cfg['foreground_core_distance_px']) & (alpha > original_alpha)
    trimap[locks] = 255
    if not np.all(alpha >= original_alpha):
        raise ValueError('Source recovery lowered original HR Alpha')
    if not np.array_equal(alpha[~allowed],original_alpha[~allowed]):
        raise ValueError('Source recovery changed pixels outside local repair support')
    receipt.update(seed_pixels=int(seed.sum()), active_pixels=int(active.sum()),
                   recovered_pixels=int((alpha>original_alpha).sum()),
                   recovered_opaque_pixels=int(((alpha>=245)&(original_alpha<128)).sum()),
                   protected_core_pixels=int(locks.sum()),
                   solver_box=[x0,y0,x1,y1], solver_unknown_pixels=int((local==.5).sum()),
                   pymatting_seconds=time.perf_counter()-solver_start,
                   seconds=time.perf_counter()-start, original_hr_alpha_preserved=True,
                   production_anatomical_roi=False, sam_is_upper_bound=False)
    return alpha, trimap, receipt
