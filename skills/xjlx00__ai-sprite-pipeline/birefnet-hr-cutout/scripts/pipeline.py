"""BiRefNet-HR 抠图：prepare 冻结输入 → infer 逐帧交给本机 ComfyUI → finish 补漏、稳定 Alpha、去色溢并编码。

需要本机运行的 ComfyUI、ComfyUI-RMBG 节点（BiRefNetRMBG）与 BiRefNet-HR 权重。
ComfyUI 安装目录用 --comfy-root 或环境变量 COMFYUI_ROOT 指定；服务地址用 --base 或 COMFYUI_URL。
"""
import argparse
import copy
import hashlib
import json
import math
import os
from pathlib import Path
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
import uuid

sys.dont_write_bytecode = True
import cv2
import numpy as np
from PIL import Image

from edges import animation_bg_color, despill_edges, stabilize_corrections
from background import select_mode, repair_background
from temporal import compute_flows, stabilize_frame, gate_loop
from refinement import prepare_guidance, refine_alpha, refine_rgb, choose_gap_sequence

class NoMetrics:
    """默认不采样显存；提交前仍确认 ComfyUI 队列空闲，避免和别的任务同时抢 GPU。"""
    def __init__(self, base=None):
        self.base = base

    def stage(self, name): pass

    def check(self): pass

    def close(self): pass

    def preflight(self, process_res, allowed_prompts=()):
        if not self.base:
            return
        queue = request(self.base, '/queue')
        if any(item[1] not in allowed_prompts for item in queue['queue_running']+queue['queue_pending']):
            raise RuntimeError('ComfyUI queue is busy; resume when idle, do not add concurrent GPU jobs')


METRICS = NoMetrics()

sys.dont_write_bytecode = True
SKILL = Path(__file__).resolve().parents[1]
ACTIONS = {'idle': '待命', 'attack': '攻击', 'cast': '施法', 'hit': '受击', 'faint': '昏迷'}
OPENER = urllib.request.build_opener(urllib.request.ProxyHandler({}))


def read(path):
    return json.loads(Path(path).read_text(encoding='utf-8-sig'))


def save(path, value):
    path = Path(path)
    temporary = path.with_suffix(path.suffix + '.tmp')
    temporary.write_text(json.dumps(value, ensure_ascii=False, indent=2), encoding='utf-8')
    temporary.replace(path)


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def require(condition, message):
    if not condition:
        raise ValueError(message)


def verify_model_png(path, expected_size):
    with Image.open(path) as image:
        require(image.format == 'PNG', 'Model output is not PNG')
        image.verify()
    with Image.open(path) as image:
        image.load()
        require(image.mode == 'RGBA' and image.size == expected_size,
                'Model PNG mode or dimensions do not match prepared input')


def download_model_png(base, image, target, expected_size):
    query = urllib.parse.urlencode({k: image.get(k, '') for k in ['filename', 'subfolder', 'type']})
    temporary = target.with_suffix('.download.tmp')
    try:
        with OPENER.open(base+'/view?'+query, timeout=45) as response:
            raw = response.read()
            length = response.headers.get('Content-Length')
            require(length is None or len(raw) == int(length), 'Incomplete model PNG download')
        digest = hashlib.sha256(raw).hexdigest()
        with temporary.open('wb') as stream:
            stream.write(raw); stream.flush(); os.fsync(stream.fileno())
        verify_model_png(temporary, expected_size)
        require(sha(temporary) == digest, 'Downloaded model PNG checksum mismatch')
        temporary.replace(target)
        require(sha(target) == digest, 'Saved model PNG checksum mismatch')
        return digest
    finally:
        temporary.unlink(missing_ok=True)


def cleanup_model_output(args, task, item, target, expected_size):
    cleanup = item.get('comfy_cleanup')
    # Historical submissions have no cleanup policy and retain their original files.
    if not cleanup or cleanup.get('status') in {'deleted', 'already_absent'}:
        return
    try:
        require(item['status'] == 'success' and sha(target) == item['sha256'],
                'Verified local model PNG missing or changed')
        verify_model_png(target, expected_size)
        service = urllib.parse.urlsplit(args.base)
        require(service.scheme in {'http', 'https'} and service.hostname in {'localhost', '127.0.0.1', '::1'}
                and not service.username and not service.password and cleanup['base'] == args.base,
                'Cleanup requires the original local ComfyUI service')
        image = item['output']
        require(image.get('type') == 'output' and image.get('subfolder') == 'cutout_tool',
                'Cleanup only supports cutout_tool output files')
        graph = read(task/'api_prompt.json')
        prefix = graph['9']['inputs']['filename_prefix']
        require(graph['9']['class_type'] == 'SaveImage'
                and re.fullmatch(r'cutout_tool/cutout_rmbg_[0-9a-f]{32}', prefix),
                'Cleanup needs this task unique SaveImage prefix')
        filename = image['filename']
        require(re.fullmatch(re.escape(prefix.split('/')[1])+r'_[0-9]+_\.png', filename),
                'Output filename does not belong to this task')
        root = Path(cleanup['output_root']).resolve()
        require(root.is_dir() and (root/'cutout_tool').is_dir(),
                'Configured ComfyUI output directory is missing')
        candidate = root/'cutout_tool'/filename
        require(not candidate.is_symlink() and candidate.resolve().parent == root/'cutout_tool',
                'Cleanup path escapes the configured ComfyUI output directory')
        require(candidate.resolve() != target.resolve(), 'Cleanup cannot delete the project copy')
        cleanup['path'] = str(candidate)
        if candidate.exists():
            require(candidate.is_file() and sha(candidate) == item['sha256'],
                    'ComfyUI file differs from the verified local copy; preserved')
            candidate.unlink()
            cleanup['status'] = 'deleted'
        else:
            # A wrong local output root is not evidence that the server copy is gone.
            query = urllib.parse.urlencode({k: image[k] for k in ['filename', 'subfolder', 'type']})
            try:
                with OPENER.open(args.base+'/view?'+query, timeout=45):
                    raise ValueError('ComfyUI still serves this PNG; check the configured output root')
            except urllib.error.HTTPError as error:
                if error.code != 404:
                    raise
            cleanup['status'] = 'already_absent'
        cleanup.pop('error', None)
    except (OSError, ValueError, KeyError, TypeError) as error:
        cleanup.update(status='pending', error=str(error))
        print(f'WARNING: ComfyUI intermediate retained: {error}', flush=True)


def load_frames(path):
    frames, durations = [], []
    with Image.open(path) as image:
        count = getattr(image, 'n_frames', 1)
        for i in range(count):
            image.seek(i); image.load()
            frames.append(image.convert('RGB'))
            duration = image.info.get('duration', 0 if count == 1 else None)
            require(duration is not None and (count == 1 or duration > 0), 'Missing positive source frame duration')
            durations.append(int(duration))
    return frames, durations


def prepare(args, default_preset=None, closed_region_repair=None):
    require(not args.work.exists() or not any(args.work.iterdir()), 'Use a fresh work directory; prepare does not overwrite jobs')
    manifest = read(args.manifest)
    profile = read(SKILL/'references/profile.json')
    if closed_region_repair is not None:
        require(type(closed_region_repair) is bool, 'closed_region_repair must be boolean')
        profile['background_repair']['closed_region_repair'] = closed_region_repair
    workflow = read(SKILL/'references/workflow.json')
    preset = manifest.get('model_preset', default_preset or 'rmbg')
    require(default_preset is None or preset == default_preset, 'Manifest model conflicts with skill entrypoint')
    manifest['model_preset'] = preset
    comparison_models = {'birefnet_toonout': 'BiRefNet_toonout', 'birefnet_dynamic': 'BiRefNet_dynamic', 'birefnet_general': 'BiRefNet-general'}
    require(preset in {'rmbg', 'birefnet_hr'} or preset in comparison_models, 'Unknown model preset')
    if preset == 'birefnet_hr' or preset in comparison_models:
        workflow = read(SKILL/'references/birefnet_hr_api.json')
        profile['model'] = {'class_type': 'BiRefNetRMBG', 'name': 'BiRefNet-HR', 'process_res': 2048, 'precision': 'FP16'}
        if preset in comparison_models:
            profile['model'].update(name=comparison_models[preset], process_res=1024)
            workflow['2']['inputs']['model'] = comparison_models[preset]
            # HR's approved one-pixel shrink does not change other model presets.
            workflow['2']['inputs']['mask_offset'] = 0
            workflow['9']['inputs']['filename_prefix'] = 'cutout_tool/' + preset
    overrides = manifest.get('workflow_overrides', {})
    require(set(overrides) <= {'process_res', 'mask_offset', 'mask_blur', 'sensitivity'}, 'Unsupported workflow override')
    require(preset == 'rmbg' or 'process_res' not in overrides, 'BiRefNet node fixes resolution by model; do not silently override')
    workflow['2']['inputs'].update(overrides)
    sources = manifest['sources']
    require(sources and len({s['action'] for s in sources}) == len(sources), 'Use unique actions')
    require(str(manifest['species_id']).isdigit() and int(manifest['species_id']) > 0, 'Invalid species ID')
    require(manifest['version'] and not any(c in manifest['version'] for c in '/\\:*?"<>|'), 'Invalid version name')
    require(all(s['action'] in ACTIONS for s in sources), 'Unknown action')
    cached, size, bounds = {}, None, []
    baseline = read(manifest['baseline_verification']) if manifest.get('baseline_verification') else None
    for source in sources:
        require(type(source.get('loop', False)) is bool, 'source.loop must be a boolean')
        require(not source.get('loop', False) or source['action'] == 'idle', 'Loop stabilization is currently only supported for idle')
        path = Path(source['path']).resolve()
        original_sha = sha(path)
        frames, durations = load_frames(path)
        require(sha(path) == original_sha, 'Source changed while decoding')
        if size is None:
            size = frames[0].size
        require(all(f.size == size for f in frames), 'Different source dimensions; use separate groups')
        old = None
        if baseline:
            old = next((a for a in baseline['actions'] if a['action'] == source['action']), None)
            require(old and old['source_sha256'] == sha(path), 'Baseline is not the same source')
            require(len(old['frame_checks']) == len(frames), 'Baseline frame count differs')
            for check in old['frame_checks']:
                require(sha(check['file']) == check['sha256'], 'Baseline PNG changed')
                with Image.open(check['file']) as image:
                    require(image.size == size, 'Baseline canvas differs')
                    box = image.convert('RGBA').getchannel('A').getbbox()
                if box:
                    bounds.append(box)
        cached[source['action']] = (source, path, frames, durations, old, original_sha)
    width, height = size
    if manifest.get('crop_box'):
        box = manifest['crop_box']; strategy = 'explicit_checked_crop'
    elif bounds:
        pad = profile['crop_padding']
        box = [max(0, min(b[0] for b in bounds)-pad), max(0, min(b[1] for b in bounds)-pad),
               min(width, max(b[2] for b in bounds)+pad), min(height, max(b[3] for b in bounds)+pad)]
        strategy = 'baseline_alpha_union_plus_padding'
    else:
        box = [0, 0, width, height]; strategy = 'full_canvas_no_trusted_crop'
    require(len(box) == 4 and all(type(v) is int for v in box), 'Crop must be four integers')
    x0, y0, x1, y1 = box
    require(0 <= x0 < x1 <= width and 0 <= y0 < y1 <= height, 'Crop outside source canvas')
    require(all(x0 <= b[0] and y0 <= b[1] and x1 >= b[2] and y1 >= b[3] for b in bounds), 'Crop removes baseline foreground')
    square = math.ceil(max(x1-x0, y1-y0)/profile['square_multiple'])*profile['square_multiple']
    offset = [(square-x1+x0)//2, (square-y1+y0)//2]
    args.work.mkdir(parents=True, exist_ok=True)
    save(args.work/'source_manifest.json', manifest)
    save(args.work/'profile.json', profile); save(args.work/'workflow.json', workflow)
    prepared = dict(species_id=str(int(manifest['species_id'])), version=manifest['version'],
                    crop_box=box, crop_strategy=strategy, size=list(size), square_size=square,
                    square_offset=offset, profile_sha256=sha(args.work/'profile.json'),
                    workflow_sha256=sha(args.work/'workflow.json'), actions=[])
    for action, (source, path, frames, durations, old, original_sha) in cached.items():
        directory = args.work/action
        for folder in ['source', 'input', 'output', 'restored', 'repaired', 'key_confidence', 'stable', 'final', 'flow']:
            (directory/folder).mkdir(parents=True, exist_ok=True)
        bg = animation_bg_color(frames)
        repair_config = profile.get('background_repair')
        repair_mode = select_mode(bg, source.get('background_repair_mode', (repair_config or {}).get('mode', 'none')), repair_config)
        require(sha(path) == original_sha, 'Source changed before preparation')
        inputs = dict(action=action, label=ACTIONS[action], source=str(path), source_sha256=original_sha,
                      source_job_id=source.get('source_job_id'), original_generation_prompt=source.get('original_generation_prompt'),
                      source_background=source.get('source_background'), estimated_background_rgb=bg.tolist(), background_repair_mode=repair_mode, loop=source.get('loop', False), frames=[])
        hints = source.get('repair_trimap_paths')
        require(hints is None or isinstance(hints, list) and len(hints) == len(frames), 'Provide one trimap path or null per source frame')
        for i, (frame, duration) in enumerate(zip(frames, durations), 1):
            full = directory/'source'/f'{action}_{i:03}.png'; frame.save(full)
            canvas = Image.new('RGB', (square, square), tuple(int(v) for v in bg))
            crop = frame.crop(box); canvas.paste(crop, tuple(offset))
            require(np.array_equal(np.asarray(canvas)[offset[1]:offset[1]+y1-y0, offset[0]:offset[0]+x1-x0], np.asarray(crop)), 'Padding changed source pixels')
            target = directory/'input'/full.name; canvas.save(target)
            inputs['frames'].append(dict(index=i, path=str(target), sha256=sha(target),
                full_source_path=str(full), full_source_sha256=sha(full), duration_ms=duration))
            if hints and hints[i-1] is not None:
                hint_path = Path(hints[i-1]).resolve()
                with Image.open(hint_path) as hint:
                    require(hint.mode == 'L' and hint.size == size and np.isin(np.asarray(hint), [0,128,255]).all(), 'Trimap must be same-canvas L PNG using 0/128/255')
                    hint_hash = sha(hint_path)
                    hint_dir = directory/'trimaps'; hint_dir.mkdir(exist_ok=True)
                    copied = hint_dir/f'{action}_{i:03}.png'; hint.save(copied)
                inputs['frames'][-1]['repair_trimap'] = dict(path=str(copied), sha256=sha(copied), source=str(hint_path), source_sha256=hint_hash)
        save(directory/'inputs.json', inputs)
        prepared['actions'].append(action)
    save(args.work/'prepared.json', prepared)
    print(f'Prepared {len(sources)} actions; crop {box}, square {square}; source pixels and timing preserved.', flush=True)


def context(work):
    prepared = read(work/'prepared.json')
    require(sha(work/'profile.json') == prepared['profile_sha256'], 'Job profile changed')
    require(sha(work/'workflow.json') == prepared['workflow_sha256'], 'Job workflow changed')
    return prepared, read(work/'profile.json'), read(work/'workflow.json')


def request(base, path, payload=None):
    data = None if payload is None else json.dumps(payload).encode('utf-8')
    req = urllib.request.Request(base+path, data=data, headers={'Content-Type': 'application/json'})
    with OPENER.open(req, timeout=45) as response:
        return json.load(response)


def upload(base, path):
    boundary = '----rmbg'+uuid.uuid4().hex
    name = 'rmbg_'+uuid.uuid4().hex+'_'+path.name
    raw = (f'--{boundary}\r\nContent-Disposition: form-data; name="image"; filename="{name}"\r\nContent-Type: image/png\r\n\r\n').encode()
    raw += path.read_bytes()+f'\r\n--{boundary}\r\nContent-Disposition: form-data; name="overwrite"\r\n\r\nfalse\r\n--{boundary}--\r\n'.encode()
    req = urllib.request.Request(base+'/upload/image', data=raw, headers={'Content-Type': 'multipart/form-data; boundary='+boundary})
    with OPENER.open(req, timeout=45) as response:
        result = json.load(response)
    return (result.get('subfolder', '').rstrip('/')+'/' if result.get('subfolder') else '')+result['name']


def infer(args):
    METRICS.stage('inference_setup')
    prepared, profile, template = context(args.work)
    node = template['2']['class_type']
    require(node in {'RMBG', 'BiRefNetRMBG'}, 'Unsupported model node')
    expected_model = profile.get('model', {}).get('name', 'BiRefNet-HR') if node == 'BiRefNetRMBG' else 'RMBG-2.0'
    if node == 'BiRefNetRMBG':
        model_resolution = {'BiRefNet-HR': 2048, 'BiRefNet_toonout': 1024, 'BiRefNet_dynamic': 1024, 'BiRefNet-general': 1024}
        require(expected_model in model_resolution, 'Unsupported BiRefNet model')
        effective_resolution = model_resolution[expected_model]
        require(profile.get('model', {}).get('process_res', 2048) == effective_resolution, 'BiRefNet resolution does not match selected model')
    else:
        effective_resolution = template['2']['inputs']['process_res']
    info = request(args.base, '/object_info/'+node)[node]['input']
    require(expected_model in info['required']['model'][0], 'Requested model not available')
    parameters = template['2']['inputs']
    require(parameters['model'] == expected_model and parameters['background'] == 'Alpha' and not parameters['refine_foreground'], 'Workflow no longer matches this profile')
    fields = {**info.get('required', {}), **info.get('optional', {})}
    for key in ['process_res', 'mask_offset', 'mask_blur', 'sensitivity']:
        if key in fields and fields[key][0] in ['INT', 'FLOAT']:
            limits = fields[key][1]
            value = parameters[key]
            require(isinstance(value, (int, float)) and limits.get('min', -float('inf')) <= value <= limits.get('max', float('inf')), f'Invalid node parameter {key}')
            if fields[key][0] == 'INT':
                require(type(value) is int and (value-limits.get('min', 0)) % limits.get('step', 1) == 0, f'Invalid integer step for {key}')
    # Current node lists all downloaded and downloadable models; check installed files separately.
    if args.model_file:
        model_file = args.model_file
    else:
        require(args.comfy_root is not None, 'Set --comfy-root (or COMFYUI_ROOT) to the ComfyUI folder, or pass --model-file')
        model_file = args.comfy_root/'models'/'RMBG'/(f'BiRefNet/{expected_model}.safetensors' if node == 'BiRefNetRMBG' else 'RMBG-2.0/model.safetensors')
    require(model_file.is_file(), f'Model file missing: {model_file}')
    save(args.work/'model_identity.json', dict(model=expected_model, path=str(model_file), sha256=sha(model_file), process_res=effective_resolution))
    save(args.work/'runtime.json', request(args.base, '/system_stats'))
    if args.check_only:
        print(f'Local service, {expected_model} node and installed model found; no image or prompt submitted.')
        return
    selected = [args.action] if args.action else prepared['actions']
    require(all(a in prepared['actions'] for a in selected), 'Action not in this job')
    known = [row['prompt_id'] for action in selected if (args.work/action/'submission.json').exists() for row in read(args.work/action/'submission.json')]
    METRICS.preflight(effective_resolution, known)
    METRICS.stage({'BiRefNet-HR': 'birefnet_hr_inference', 'BiRefNet_toonout': 'birefnet_toonout_inference', 'BiRefNet_dynamic': 'birefnet_dynamic_inference', 'BiRefNet-general': 'birefnet_general_inference'}.get(expected_model, 'rmbg_inference'))
    for action in selected:
        directory = args.work/action
        inputs = read(directory/'inputs.json')
        require(sha(inputs['source']) == inputs['source_sha256'], 'Source changed')
        records = directory/'submission.json'
        rows = read(records) if records.exists() else []
        for frame in inputs['frames']:
            METRICS.check()
            index = frame['index']; path = Path(frame['path'])
            require(sha(path) == frame['sha256'], 'Prepared frame changed')
            task = directory/f'frame_{index:03}'; task.mkdir(exist_ok=True)
            with Image.open(path) as input_image:
                expected_size = input_image.size
            item = next((r for r in rows if r['index'] == index), None)
            if item is None:
                receipt_path = task/'submit.json'; marker = task/'submission_attempted.json'
                if receipt_path.exists():
                    receipt = read(receipt_path)
                else:
                    require(not marker.exists(), f'Unknown submission outcome at {task}; inspect history before retry')
                    graph = copy.deepcopy(template)
                    graph['1']['inputs']['image'] = upload(args.base, path)
                    graph['9']['inputs']['filename_prefix'] = 'cutout_tool/cutout_rmbg_'+uuid.uuid4().hex
                    save(task/'api_prompt.json', graph)
                    # 只有知道 ComfyUI 输出目录时才登记清理；否则 ComfyUI 里的中间图原样保留。
                    cleanup_policy = (dict(comfy_cleanup=dict(status='pending', base=args.base,
                                                              output_root=str(args.comfy_output_dir.resolve())))
                                      if args.comfy_output_dir else {})
                    save(marker, dict(client_id=uuid.uuid4().hex, timestamp=time.time(), **cleanup_policy))
                    receipt = request(args.base, '/prompt', dict(prompt=graph, client_id=read(marker)['client_id']))
                    save(receipt_path, receipt)
                require(receipt.get('prompt_id') and not receipt.get('node_errors'), f'Invalid submission; inspect {task}')
                item = dict(index=index, prompt_id=receipt['prompt_id'], status='submitted')
                cleanup = read(marker).get('comfy_cleanup') if marker.exists() else None
                if cleanup:
                    item['comfy_cleanup'] = cleanup
                rows.append(item); save(records, rows)
            require(item['status'] != 'error', f'Prior task failed; inspect {task}/history.json')
            target = directory/'output'/path.name
            if item['status'] == 'success' and target.exists():
                require(sha(target) == item['sha256'], 'Saved model PNG changed')
                verify_model_png(target, expected_size)
                cleanup_model_output(args, task, item, target, expected_size)
                save(records, rows)
                continue
            require(item.get('comfy_cleanup', {}).get('status') not in {'deleted', 'already_absent'},
                    'Project model PNG missing after ComfyUI cleanup; restore the project copy')
            deadline = time.monotonic()+args.timeout
            while True:
                METRICS.check()
                result = request(args.base, '/history/'+item['prompt_id']).get(item['prompt_id'])
                if result:
                    save(task/'history.json', result)
                    if result['status']['status_str'] == 'error':
                        item['status'] = 'error'; save(records, rows)
                        raise RuntimeError(f'Model task failed: {task}')
                    if result['status']['completed']:
                        require(result['status']['status_str'] == 'success', 'Unexpected task status')
                        images = result['outputs']['9']['images']; require(len(images) == 1, 'Unexpected output count')
                        digest = download_model_png(args.base, images[0], target, expected_size)
                        item.update(status='success', output=images[0], local_output=str(target), sha256=digest)
                        # Persist the verified project copy before deleting the ComfyUI duplicate.
                        save(records, rows)
                        cleanup_model_output(args, task, item, target, expected_size)
                        save(records, rows); break
                require(time.monotonic() <= deadline, f'Poll timeout; resume stored prompt ID at {task}')
                time.sleep(0.25)
            print(f'{action} {index}/{len(inputs["frames"])} success', flush=True)


def verify_webp(path, frames, durations):
    """Verify the displayed timeline, including legitimate merging of identical frames."""
    expected = []
    for frame, duration in zip(frames, durations):
        arr = np.asarray(frame).copy(); arr[arr[:, :, 3] == 0, :3] = 0
        if expected and np.array_equal(expected[-1][0], arr):
            expected[-1][1] += duration
        else:
            expected.append([arr, duration])
    with Image.open(path) as image:
        require(image.n_frames == len(expected), 'Encoded timeline frame groups differ')
        actual = []
        for i, (reference, duration) in enumerate(expected):
            image.seek(i); image.load()
            decoded = np.asarray(image.convert('RGBA'))
            require(decoded.shape == reference.shape, 'Encoded canvas differs')
            require(np.array_equal(decoded[:, :, 3], reference[:, :, 3]), 'Encoded alpha differs')
            visible = reference[:, :, 3] > 0
            require(np.array_equal(decoded[:, :, :3][visible], reference[:, :, :3][visible]), 'Encoded visible RGB differs')
            actual_duration = int(image.info.get('duration', 0))
            require(actual_duration == duration, 'Encoded duration differs')
            actual.append(actual_duration)
    return actual


def finish(args):
    prepared, profile, template = context(args.work)
    save_flows = bool(getattr(args, 'save_flows', False))
    x0, y0, x1, y1 = prepared['crop_box']; px, py = prepared['square_offset']
    results = []
    for action in prepared['actions']:
        METRICS.stage('restore_canvas')
        directory = args.work/action; inputs = read(directory/'inputs.json'); jobs = read(directory/'submission.json')
        require(sha(inputs['source']) == inputs['source_sha256'], 'Original changed')
        require(len(jobs) == len(inputs['frames']) and all(j['status'] == 'success' for j in jobs), 'Incomplete model tasks')
        originals, alphas = [], []
        for frame in inputs['frames']:
            require(sha(frame['full_source_path']) == frame['full_source_sha256'] and sha(frame['path']) == frame['sha256'], 'Input PNG changed')
            name = f'{action}_{frame["index"]:03}.png'; raw = directory/'output'/name
            job = next(j for j in jobs if j['index'] == frame['index'])
            require(sha(raw) == job['sha256'], 'Model PNG changed')
            with Image.open(raw) as image:
                require(image.mode == 'RGBA' and image.size == (prepared['square_size'],)*2, 'Unexpected model image')
                model = np.asarray(image).copy()
            with Image.open(frame['path']) as image:
                require(np.array_equal(model[:, :, :3], np.asarray(image.convert('RGB'))), 'refine=False model changed source RGB')
            with Image.open(frame['full_source_path']) as image:
                original = image.convert('RGB')
            alpha = np.zeros((prepared['size'][1], prepared['size'][0]), np.uint8)
            alpha[y0:y1, x0:x1] = model[py:py+y1-y0, px:px+x1-x0, 3]
            originals.append(original); alphas.append(alpha)
            Image.fromarray(np.dstack([np.asarray(original), alpha])).save(directory/'restored'/name)
        bg = animation_bg_color(originals)
        repair_config = profile.get('background_repair')
        repair_mode = select_mode(bg, inputs.get('background_repair_mode', (repair_config or {}).get('mode', 'none')), repair_config)
        repair_changes, trimaps, neutral_ambiguous, muted_ambiguous, temporal_locks = [], [], [], [], []
        METRICS.stage('background_repair')
        for folder in ['repaired', 'key_confidence']:
            (directory/folder).mkdir(exist_ok=True)
        for i, (original, model_alpha) in enumerate(zip(originals, alphas)):
            hint = inputs['frames'][i].get('repair_trimap')
            trimap = None
            if hint:
                require(sha(hint['path']) == hint['sha256'], 'Frozen repair trimap changed')
                with Image.open(hint['path']) as image:
                    require(image.mode == 'L' and image.size == original.size, 'Invalid repair trimap canvas')
                    trimap = np.asarray(image).copy()
            trimaps.append(trimap)
            repaired, key_confidence = repair_background(np.asarray(original), model_alpha, bg, repair_mode, repair_config, trimap)
            protected = (key_confidence >= .98) & (repaired == 0)
            if trimap is not None:
                protected |= trimap != 128
            temporal_locks.append(protected)
            ambiguous = 0
            if repair_mode in {'gray', 'white', 'black'}:
                near = np.max(np.abs(np.asarray(original).astype(np.float32)-bg), axis=2) < repair_config['neutral']['color_distance_full_zero'][1]
                locked = model_alpha/255 >= repair_config['neutral']['foreground_lock_alpha']
                ambiguous = int((near & locked & ((trimap == 128) if trimap is not None else True)).sum())
            neutral_ambiguous.append(ambiguous)
            muted_count = 0
            if repair_mode in (repair_config or {}).get('muted', {}).get('colors', {}):
                muted_cfg = repair_config['muted']
                near = np.max(np.abs(np.asarray(original).astype(np.float32)-bg), axis=2) < muted_cfg['color_distance_full_zero'][1]
                locked = model_alpha/255 >= muted_cfg['foreground_lock_alpha']
                muted_count = int((near & locked & ((trimap == 128) if trimap is not None else True)).sum())
            muted_ambiguous.append(muted_count)
            require(np.all(repaired <= model_alpha), 'Background repair increased alpha')
            name = f'{action}_{i+1:03}.png'
            Image.fromarray(np.dstack([np.asarray(original), repaired])).save(directory/'repaired'/name)
            Image.fromarray(np.rint(key_confidence*255).astype(np.uint8)).save(directory/'key_confidence'/name)
            repair_changes.append(int((repaired != model_alpha).sum()))
            alphas[i] = repaired
        METRICS.stage('alpha_stabilization')
        rgbs = [np.asarray(f) for f in originals]
        grays = [cv2.cvtColor(f, cv2.COLOR_RGB2GRAY) for f in rgbs]
        loop_requested = bool(inputs.get('loop', False) and profile['temporal'].get('loop', {}).get('enabled'))
        flows = compute_flows(grays, profile['temporal'], loop=loop_requested)
        loop_receipt = gate_loop(flows, rgbs, alphas, profile['temporal'], loop_requested)
        if save_flows:
            np.savez_compressed(directory/'flow'/'flows.npz', **{f'f_{i+1:03}_{j+1:03}':v for (i,j),v in flows.items()})
        bg = animation_bg_color(originals); finals, checks = [], []
        despill_config = copy.deepcopy(profile['despill'])
        despill_config['muted_projection_active'] = repair_mode in (repair_config or {}).get('muted', {}).get('colors', {})
        if repair_mode == 'none' and despill_config.get('algorithm') in {'local_background_projection_chroma_v2', 'background_aware_edges_v3'}:
            despill_config['algorithm'] = 'local_background_projection_v1'
            despill_config['hi'] = min(despill_config['hi'], .98)
        refinement_cfg = copy.deepcopy(profile.get('edge_refinement', {}))
        refinement_enabled = bool(refinement_cfg.get('enabled') and template['2']['inputs']['model'] in refinement_cfg.get('models', []))
        if repair_mode == 'none':
            refinement_cfg['gap_repair'] = {}
        guidance = prepare_guidance(rgbs, alphas, refinement_cfg, bg, temporal_locks) if refinement_enabled else None
        baseline_alphas = []
        stable_frames, confidences = [], []
        for i, frame in enumerate(inputs['frames']):
            METRICS.stage('alpha_stabilization')
            if refinement_enabled:
                alpha, confidence, baseline_alpha = refine_alpha(i, grays, alphas, flows, profile['temporal'], refinement_cfg, guidance, temporal_locks, rgbs)
                baseline_alphas.append(baseline_alpha)
            else:
                alpha, confidence = stabilize_frame(i, grays, alphas, flows, profile['temporal'], temporal_locks, rgbs)
            if trimaps[i] is not None:
                locked = trimaps[i] != 128
                alpha[locked] = alphas[i][locked]
            if profile['temporal'].get('contour', {}).get('enabled'):
                require(np.array_equal(alpha[temporal_locks[i]], alphas[i][temporal_locks[i]]), 'Temporal stabilization changed protected holes or trimap')
            else:
                require(np.all(alpha[alphas[i] == 0] == 0), 'Temporal stabilization refilled transparent holes')
            stable = Image.fromarray(np.dstack([np.asarray(originals[i]), alpha]))
            name = f'{action}_{i+1:03}.png'; stable.save(directory/'stable'/name)
            Image.fromarray(confidence*127).save(directory/'flow'/f'confidence_{i+1:03}.png')
            stable_frames.append(stable); confidences.append(confidence)
        # Spatial estimates are frozen before temporal correction; never feed a
        # corrected frame recursively into the following frame.
        METRICS.stage('despill')
        if refinement_enabled:
            spatial_frames = [refine_rgb(rgbs[i], np.asarray(f)[:, :, 3], baseline_alphas[i], bg, despill_config,
                                         refinement_cfg, guidance[1][i], guidance[2][i],
                                         None if trimaps[i] is None else trimaps[i] == 255)
                              for i, f in enumerate(stable_frames)]
        else:
            spatial_frames = [despill_edges(f, bg, despill_config) for f in stable_frames]
        gap_requested = bool(refinement_enabled and len(guidance) == 4)
        selection_cfg = refinement_cfg.get('gap_repair', {}).get('sequence_check')
        gap_receipt = {'accepted': gap_requested,
                       'reason': 'legacy_snapshot_without_sequence_check' if gap_requested else 'not_applicable'}
        if gap_requested and selection_cfg:
            reference_stable, reference_rgb = [], []
            for i in range(len(alphas)):
                a06, _, b06 = refine_alpha(i, grays, alphas, flows, profile['temporal'], refinement_cfg,
                                           guidance[:3], temporal_locks, rgbs)
                if trimaps[i] is not None:
                    locked = trimaps[i] != 128
                    a06[locked] = alphas[i][locked]
                reference_stable.append(Image.fromarray(np.dstack((rgbs[i], a06))))
                reference_rgb.append(refine_rgb(rgbs[i], a06, b06, bg, despill_config, refinement_cfg,
                                                 guidance[1][i], guidance[2][i],
                                                 None if trimaps[i] is None else trimaps[i] == 255))
            accepted, gap_receipt = choose_gap_sequence(rgbs, alphas, guidance[1], flows, reference_rgb,
                                                        spatial_frames, selection_cfg)
            if not accepted:
                stable_frames, spatial_frames = reference_stable, reference_rgb
                for i, stable in enumerate(stable_frames):
                    stable.save(directory/'stable'/f'{action}_{i+1:03}.png')
        spatial_dir = directory/'despill_spatial'; spatial_dir.mkdir(exist_ok=True)
        for i, frame in enumerate(inputs['frames']):
            stable = stable_frames[i]; alpha = np.asarray(stable)[:,:,3]; confidence = confidences[i]
            name = f'{action}_{i+1:03}.png'
            spatial_frames[i].save(spatial_dir/name)
            METRICS.stage('despill')
            final, correction_receipt = stabilize_corrections(i, stable_frames, spatial_frames, flows, bg, despill_config, temporal_locks)
            if trimaps[i] is not None:
                corrected = np.asarray(final).copy()
                corrected[trimaps[i] == 255] = np.asarray(stable)[trimaps[i] == 255]
                final = Image.fromarray(corrected)
            before, after = np.asarray(stable), np.asarray(final)
            require(np.array_equal(before[:, :, 3], after[:, :, 3]), 'Despill changed alpha')
            eligible = (alpha/255 > profile['despill']['lo']) & (alpha/255 < profile['despill']['hi'])
            if refinement_enabled:
                eligible |= (alpha > 0) & (guidance[1][i] <= refinement_cfg['edge_band_px'])
            changed = np.any(before[:, :, :3] != after[:, :, :3], axis=2)
            require(not np.any(changed & ~eligible), 'Despill changed protected RGB')
            require(alpha.min() == 0 and alpha.max() > 0, 'Empty foreground or missing transparent background')
            target = directory/'final'/name; final.save(target); finals.append(final)
            job = next(j for j in jobs if j['index'] == frame['index'])
            checks.append(dict(index=i+1, file=str(target), sha256=sha(target), prompt_id=job['prompt_id'],
                model_sha256=sha(directory/'output'/name), restored_sha256=sha(directory/'restored'/name),
                repaired_sha256=sha(directory/'repaired'/name), background_repair_changed_pixels=repair_changes[i],
                stable_sha256=sha(directory/'stable'/name), alpha_extrema=[int(alpha.min()), int(alpha.max())],
                temporal_alpha_changed_pixels=int((alpha != alphas[i]).sum()),
                temporal_confident_pixels=int((confidence>0).sum()), despill_rgb_changed_pixels=int(changed.sum()),
                despill_temporal_correction=correction_receipt, spatial_despill_sha256=sha(spatial_dir/name),
                despill_alpha_unchanged=True, despill_protected_rgb_unchanged=True,
                repair_trimap_sha256=(frame.get('repair_trimap') or {}).get('sha256'),
                neutral_opaque_background_like_pixels_preserved=neutral_ambiguous[i],
                muted_opaque_background_like_pixels_preserved=muted_ambiguous[i]))
        METRICS.stage('encode_verify')
        durations = [f['duration_ms'] for f in inputs['frames']]
        name = f'{prepared["species_id"]}号_{ACTIONS[action]}_{prepared["version"]}.webp'
        target = directory/'final'/name
        finals[0].save(target, format='WEBP', save_all=len(finals)>1, append_images=finals[1:], duration=durations, loop=0, lossless=True, method=6)
        actual = verify_webp(target, finals, durations)
        require(sha(inputs['source']) == inputs['source_sha256'], 'Source changed during processing')
        receipt = dict(action=action, source=inputs['source'], source_sha256=inputs['source_sha256'],
            source_job_id=inputs['source_job_id'], original_generation_prompt=inputs['original_generation_prompt'],
            source_background=inputs['source_background'], path=str(target), sha256=sha(target),
            size=prepared['size'], input_frame_count=len(finals), encoded_frame_count=len(actual),
            durations_ms=durations, encoded_durations_ms=actual, duration_ms=sum(actual),
            frame_checks=checks, technical_pass=True, visual_acceptance='pending_user',
            post_despill_rgb_temporal=False, estimated_background_rgb=bg.tolist(),
            despill_correction_temporal=bool(despill_config.get('temporal_correction', {}).get('enabled')),
            contour_alpha_stabilization=bool(profile['temporal'].get('contour', {}).get('enabled')),
            loop_stabilization=loop_receipt,
            background_repair_mode=repair_mode,
            closed_region_repair=(repair_config or {}).get('closed_region_repair', True),
            muted_background_algorithm='model-seeded-components-and-local-rgb-projection-v1' if despill_config['muted_projection_active'] else None,
            background_repair_applied=repair_mode != 'none' or any(t is not None for t in trimaps),
            despill_algorithm=despill_config.get('algorithm', 'legacy_alpha_unmix'),
            edge_refinement=refinement_enabled,
            edge_refinement_version=refinement_cfg.get('version') if refinement_enabled else None,
            interior_rgb_guard=refinement_cfg.get('interior_rgb_guard', {}) if refinement_enabled else {},
            chroma_gap_refinement=bool(gap_receipt['accepted']),
            chroma_gap_trial=bool(refinement_enabled and len(guidance) == 4),
            chroma_gap_selection=gap_receipt,
            processing_order=[template['2']['inputs']['model'], 'background hole repair', 'Alpha stabilization', 'RGB despill'],
            flow_archive_written=save_flows,
            profile_sha256=prepared['profile_sha256'], workflow_sha256=prepared['workflow_sha256'])
        save(directory/'processing.json', receipt); results.append(receipt)
        print(f'{action}: {len(finals)} source frames / {len(actual)} encoded frames / {sum(actual)}ms; technical pass, visual pending', flush=True)
    save(args.work/'verification.json', dict(technical_pass=True, visual_acceptance='pending_user', actions=results))


def main(default_preset=None, closed_region_repair=None):
    global METRICS
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('stage', choices=['prepare', 'infer', 'finish'])
    parser.add_argument('--work', required=True, type=Path, help='本次任务的工作目录；prepare 要求它不存在或为空')
    parser.add_argument('--manifest', type=Path, help='prepare 用的来源清单，格式见 references/workflow.md')
    parser.add_argument('--base', default=os.environ.get('COMFYUI_URL', 'http://127.0.0.1:8188'), help='ComfyUI 服务地址')
    parser.add_argument('--comfy-root', type=Path, default=Path(os.environ['COMFYUI_ROOT']) if os.environ.get('COMFYUI_ROOT') else None,
                        help='ComfyUI 安装目录，用来定位模型权重与 output/；也可设环境变量 COMFYUI_ROOT')
    parser.add_argument('--model-file', type=Path, help='直接指定 BiRefNet-HR 权重文件，覆盖 --comfy-root 推算的位置')
    parser.add_argument('--comfy-output-dir', type=Path,
                        help='ComfyUI 的 output 目录；默认 <comfy-root>/output。只删除本任务在 cutout_tool 子目录下、且已校验一致的重复中间图')
    parser.add_argument('--monitor-gpu', action='store_true', help='仅 Windows：按 profile 的 resources 设置采样 ComfyUI 显存占用（需要 psutil）')
    parser.add_argument('--timeout', type=int, default=900)
    parser.add_argument('--action', choices=ACTIONS)
    parser.add_argument('--check-only', action='store_true')
    parser.add_argument('--save-flows', action='store_true', help='Save diagnostic flow/flows.npz during finish; default keeps flows in memory only')
    args = parser.parse_args(); args.work = args.work.resolve()
    if args.comfy_output_dir is None and args.comfy_root is not None:
        args.comfy_output_dir = args.comfy_root/'output'
    require(not args.save_flows or args.stage == 'finish', '--save-flows applies only to finish')
    require(args.work.parent != args.work, 'Work must be a dedicated task directory')
    require(args.timeout > 0, 'Timeout must be positive')
    if args.stage == 'prepare':
        require(args.manifest is not None, 'prepare needs --manifest')
        prepare(args, default_preset, closed_region_repair)
    else:
        if closed_region_repair is not None:
            require(context(args.work)[1]['background_repair'].get('closed_region_repair', True) is closed_region_repair,
                    'Snapshot closed-region repair setting conflicts with skill entrypoint')
        if default_preset == 'birefnet_hr':
            require(context(args.work)[2]['2']['inputs']['model'] == 'BiRefNet-HR', 'HR skill cannot execute another model snapshot')
        config = context(args.work)[1].get('resources')
        if config and args.monitor_gpu:
            from metrics import Metrics  # 仅 Windows，需要 psutil
            METRICS = Metrics(args.work, args.stage, config, args.base, request)
        else:
            METRICS = NoMetrics(args.base)
        try:
            if args.stage == 'infer':
                infer(args)
            else:
                finish(args)
            METRICS.check()
        finally:
            METRICS.close()


if __name__ == '__main__':
    # 本技能只走 BiRefNet-HR；清单里写别的模型会被拒绝。
    main(default_preset='birefnet_hr')
