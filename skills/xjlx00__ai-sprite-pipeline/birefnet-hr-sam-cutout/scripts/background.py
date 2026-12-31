"""Remove enclosed chroma-background leaks without changing source RGB."""
import cv2
import numpy as np


def smooth(value, low, high):
    t = np.clip((value-low)/(high-low), 0, 1)
    return t*t*(3-2*t)


def select_mode(background, requested, config):
    muted = (config or {}).get('muted', {})
    muted_modes = set(muted.get('colors', {}))
    if requested not in {'auto', 'green', 'magenta', 'red', 'gray', 'white', 'black', 'none'} | muted_modes:
        raise ValueError('Unknown background_repair_mode')
    if not config or requested == 'none':
        return 'none'
    rgb = np.asarray(background, np.float32)
    h, s, _ = cv2.cvtColor(rgb.reshape(1, 1, 3)/255, cv2.COLOR_RGB2HSV)[0, 0]
    green = config['green']; magenta = config['magenta']
    detected = 'none'
    neutral = config.get('neutral')
    if neutral and float(np.ptp(rgb)) <= neutral['channel_spread_max']:
        level = float(np.mean(rgb))
        detected = 'black' if level <= neutral['black_max'] else 'white' if level >= neutral['white_min'] else 'gray'
    if detected == 'none' and muted and muted['saturation_range'][0] <= s <= muted['saturation_range'][1]:
        # Limit automatic routing to the three approved palette neighborhoods.
        # Weak chroma alone cannot identify a background or justify erasing RGB.
        distances = {mode: float(np.max(np.abs(rgb-np.asarray(color, np.float32))))
                     for mode, color in muted['colors'].items()}
        candidates = []
        for mode, distance in distances.items():
            palette_hue = float(cv2.cvtColor(np.asarray(muted['colors'][mode], np.float32).reshape(1, 1, 3)/255,
                                            cv2.COLOR_RGB2HSV)[0, 0, 0])
            hue_distance = abs((float(h)-palette_hue+180) % 360-180)
            if distance <= muted['detection_distance_max'] and hue_distance <= muted['detection_hue_distance_max']:
                candidates.append(mode)
        if candidates:
            detected = min(candidates, key=distances.get)
    if green['hue_zero_degrees'][0] < h < green['hue_zero_degrees'][1] and s >= config['saturation_zero_full'][1] and rgb[1]-max(rgb[0], rgb[2]) > config['detection_excess_min']:
        detected = 'green'
    elif 270 < h < 330 and s >= config['saturation_zero_full'][1] and min(rgb[0], rgb[2])-rgb[1] > config['detection_excess_min']:
        detected = 'magenta'
    elif 'red' in config and min(h,360-h) < config['red']['hue_zero_distance_degrees'] and s >= config['saturation_zero_full'][1] and rgb[0]-max(rgb[1],rgb[2]) > config['detection_excess_min']:
        detected = 'red'
    if requested != 'auto' and requested != detected:
        raise ValueError('Requested repair color does not match actual source background')
    return detected


def repair_background(rgb, alpha, background, mode, config, trimap=None):
    if trimap is not None:
        if trimap.shape != alpha.shape or not np.isin(trimap, [0, 128, 255]).all():
            raise ValueError('Repair trimap must match canvas and contain only 0/128/255')
        # Explicit per-frame knowledge can resolve a fully opaque enclosed hole.
        # White locks the existing model Alpha; it does not harden soft foreground.
        repaired, confidence = repair_background(rgb, alpha, background, mode, config)
        repaired[trimap == 0] = 0
        repaired[trimap == 255] = alpha[trimap == 255]
        confidence[trimap == 0] = 1
        confidence[trimap == 255] = 0
        return repaired, confidence
    if mode == 'none':
        return alpha.copy(), np.zeros(alpha.shape, np.float32)
    if mode in {'gray', 'white', 'black'}:
        return limit_closed_regions(alpha, *repair_neutral(rgb, alpha, background, config['neutral']), config)
    if mode in config.get('muted', {}).get('colors', {}):
        # Reuse the model-seeded component method with separate weak-color
        # tolerances. Enclosed components may contain their own background seed.
        return limit_closed_regions(alpha, *repair_neutral(rgb, alpha, background, config['muted']), config)
    if mode not in {'green', 'magenta', 'red'}:
        raise ValueError('Unknown repair color')
    f = rgb.astype(np.float32)
    hsv = cv2.cvtColor(f/255, cv2.COLOR_RGB2HSV)
    if mode == 'green':
        cfg = config['green']; h = hsv[:, :, 0]
        hue = smooth(h, cfg['hue_zero_degrees'][0], cfg['hue_full_degrees'][0]) * (1-smooth(h, cfg['hue_full_degrees'][1], cfg['hue_zero_degrees'][1]))
        excess = f[:, :, 1]-np.maximum(f[:, :, 0], f[:, :, 2])
    else:
        cfg = config[mode]
        bg_hue = float(cv2.cvtColor(np.asarray(background, np.float32).reshape(1, 1, 3)/255, cv2.COLOR_RGB2HSV)[0, 0, 0])
        distance = np.abs((hsv[:, :, 0]-bg_hue+180)%360-180)
        hue = 1-smooth(distance, cfg['hue_full_distance_degrees'], cfg['hue_zero_distance_degrees'])
        excess = f[:, :, 0]-np.maximum(f[:, :, 1],f[:, :, 2]) if mode == 'red' else np.minimum(f[:, :, 0], f[:, :, 2])-f[:, :, 1]
    confidence = hue * smooth(hsv[:, :, 1], *config['saturation_zero_full']) * smooth(excess, *config['excess_zero_full'])
    if 'color_distance_full_zero' in config:
        # High-resolution model already supplies fine soft edges. Only repair
        # pixels close to the known uniform background, not every tinted edge.
        distance = np.linalg.norm(f-np.asarray(background,np.float32),axis=2)
        confidence *= 1-smooth(distance,*config['color_distance_full_zero'])
    repaired = np.minimum(alpha, np.rint(255*(1-confidence)).astype(np.uint8))
    return limit_closed_regions(alpha, repaired, confidence, config)


def limit_closed_regions(alpha, repaired, confidence, config):
    """Optional exterior-only variant; absent option preserves frozen behavior."""
    if config.get('closed_region_repair', True):
        return repaired, confidence
    count, labels = cv2.connectedComponents((confidence > 0).astype(np.uint8), connectivity=8)
    exterior = np.zeros(count, bool)
    exterior[np.unique(np.concatenate((labels[0], labels[-1], labels[:, 0], labels[:, -1])))] = True
    exterior[0] = False
    confidence = confidence * exterior[labels]
    repaired = np.minimum(alpha, np.rint(255*(1-confidence)).astype(np.uint8))
    return repaired, confidence


def repair_neutral(rgb, alpha, background, cfg):
    """Model-guided neutral key cleanup, including enclosed uncertain components.

    Never flood through opaque foreground just because it matches a neutral key.
    A fully opaque ambiguous hole needs an explicit trimap, not a brightness rule.
    """
    distance = np.max(np.abs(rgb.astype(np.float32)-np.asarray(background,np.float32)), axis=2)
    color = 1-smooth(distance, *cfg['color_distance_full_zero'])
    candidate = (color > 0) & (alpha/255 < cfg['foreground_lock_alpha'])
    count, labels = cv2.connectedComponents(candidate.astype(np.uint8), connectivity=8)
    seeds = candidate & (alpha/255 <= cfg['background_seed_alpha'])
    selected = np.zeros(count, bool)
    selected[np.unique(labels[seeds])] = True
    selected[0] = False
    confidence = color * selected[labels]
    repaired = np.minimum(alpha, np.rint(255*(1-confidence)).astype(np.uint8))
    return repaired, confidence
