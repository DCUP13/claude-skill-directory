"""Rebuild only the calibrated seated-row film from matching local inputs."""
from pathlib import Path
import argparse,hashlib,os,sys
from check import deliver,probe

def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('source',type=Path)
    ap.add_argument('work',type=Path,help='New empty directory')
    ap.add_argument('--audio',type=Path,help='Original 189.833s narration mix WAV or the enhanced MP4')
    ap.add_argument('--out',type=Path,help='Omit to generate only a proof for each scene')
    opt=ap.parse_args()
    src=opt.source.resolve(strict=True)
    with src.open('rb') as stream:
        if hashlib.file_digest(stream,'sha256').hexdigest()!='0885e93441714d75d933ef443a0c061b863b14481708b140dd00c3db7f8da755':
            sys.exit('Unrecognized source. Re-measure this clip with analyze.py. Never reuse these timings.')
    if opt.out:
        if opt.out.exists() or not opt.audio: ap.error('Supply a new output and the matching local soundtrack')
        audio=opt.audio.resolve(strict=True)
        a=next((s for s in probe(audio)['streams'] if s['codec_type']=='audio'),{})
        if abs(float(a.get('duration',0))-5695/30)>.04: ap.error('Use the matching soundtrack')
        out=opt.out.resolve()
    work=opt.work.resolve()
    work.mkdir(parents=True,exist_ok=False)
    os.chdir(work)
    import row_frames,row_layout,row_scenes
    row_frames.prepare(src)
    for k,sec in enumerate(row_scenes.seqs):
        row_scenes.compose(sec,sec['n']//2).resize((1024,576)).save(f'proof-{k:02}.jpg',quality=94)
    print('Proofs:',work,flush=True)
    if opt.out:
        row_layout.encode('video.mp4',row_scenes.compose)
        deliver(work,out,work/'video.mp4',audio,row_scenes.seqs,'坐姿划船｜肌群与数据详解','侧面二维估测。参考 NASM • Seated Machine Row Close Grip，PubMed 43081124，JIUSCA article 190。')
if __name__=='__main__':main()
