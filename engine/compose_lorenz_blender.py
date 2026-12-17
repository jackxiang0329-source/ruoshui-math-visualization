"""Verify and composite EP021's native Blender PNG geometry with shared LaTeX graphics."""
import argparse
import hashlib
import json
import subprocess
from pathlib import Path

import numpy as np
from PIL import Image
from engine.color_pipeline import COLOR_ARGS, MATRIX_FILTER, encode_rgb709
from engine.frame_checkpoint import atomic_json
from engine.join_preview import check_video, check_audio
from engine.lorenz import DT, verify
from engine.lorenz_graphics import FONT, LorenzGraphics
from engine.lorenz_timeline import frame_state
from engine.score import make_score


def digest(path):
    with Path(path).open('rb') as f:
        return hashlib.file_digest(f,'sha256').hexdigest()


def validate_receipt(receipt, trajectory_hash, n):
    if receipt['status']!='GEOMETRY_ONLY' or receipt['backend']!='Blender Cycles':
        raise ValueError('not a Blender geometry receipt')
    if receipt['trajectory_sha256']!=trajectory_hash:
        raise ValueError('trajectory provenance mismatch')
    w,h,fps = receipt['width'],receipt['height'],receipt['fps']
    if w not in (540,720,1080,2160) or h!=w*16//9 or fps not in (30,60):
        raise ValueError('invalid native geometry specification')
    records=receipt['frames']
    frames=[r['frame'] for r in records]
    if not frames or frames!=sorted(set(frames)):
        raise ValueError('empty, duplicate or unordered frames')
    for r in records:
        f=r['frame']
        shot,model,sample=frame_state(f,fps,DT,n)
        if (r['shot'],r['model_time'],r['sample'])!=(shot,model,sample):
            raise ValueError('frame state mismatch')
        if r['path']!=f'geometry_{f:04}.png':
            raise ValueError('unexpected geometry filename')
    return w,h,fps,frames


def validate_checkpoint(geometry, receipt, frames):
    """Require a complete job-bound receipt when the checkpoint protocol is used."""
    geometry=Path(geometry)
    if 'job_sha256' not in receipt:
        if (geometry/'job.json').exists() or (geometry/'checkpoint.json').exists():
            raise ValueError('checkpoint render has no job binding')
        return None
    jobfile=geometry/'job.json'
    if digest(jobfile)!=receipt['job_sha256']:
        raise ValueError('geometry job hash mismatch')
    job=json.loads(jobfile.read_text())
    checkpoint=json.loads((geometry/'checkpoint.json').read_text())
    if (job['frames']!=frames or checkpoint['job_sha256']!=receipt['job_sha256']
            or checkpoint['records']!=receipt['frames']):
        raise ValueError('geometry checkpoint incomplete or mismatched')
    for k in ('backend','blender','width','height','fps','samples','border','trajectory_sha256'):
        if job[k]!=receipt[k]:
            raise ValueError(f'geometry job metadata mismatch: {k}')
    # Frame interval is intentionally excluded so adjacent homogeneous jobs can join.
    return {k:v for k,v in job.items() if k!='frames'}


def compose(geometry, trajectory, out, video=False):
    geometry,trajectory,out=map(Path,(geometry,trajectory,out))
    out.mkdir(parents=True,exist_ok=True)
    (out/'report.json').unlink(missing_ok=True)
    receipt=json.loads((geometry/'report.json').read_text())
    paths,dist,math_report=verify()
    with np.load(trajectory,allow_pickle=False) as data:
        if not (np.array_equal(paths,data['paths']) and np.array_equal(dist,data['distance'])
                and np.array_equal(np.arange(len(paths))*DT,data['t'])):
            raise ValueError('trajectory does not match verified mathematical model')
    w,h,fps,frames=validate_receipt(receipt,digest(trajectory),len(paths))
    job_identity=validate_checkpoint(geometry,receipt,frames)
    if video and frames!=list(range(frames[0],frames[-1]+1)):
        raise ValueError('video requires a contiguous native frame interval')
    start,end=frames[0]/fps,(frames[-1]+1)/fps
    graphics=LorenzGraphics(w,out,dist)
    reference_frames={frames[0],frames[len(frames)//2],frames[-1]}
    pending=out/'preview.pending.mp4'
    proc=None
    rows=[]
    try:
        if video:
            score=make_score(out/'score.wav')
            proc=subprocess.Popen(['ffmpeg','-y','-v','error','-xerror','-f','rawvideo',
                '-pix_fmt','rgb24','-s',f'{w}x{h}','-r',str(fps),'-i','-',
                '-ss',str(start),'-t',str(end-start),'-i',str(score),
                '-filter_threads','1','-vf',MATRIX_FILTER,'-c:v','libx264','-threads','2',
                '-preset','veryfast','-crf','18','-pix_fmt','yuv420p',*COLOR_ARGS,
                '-af','volume=10.4dB','-c:a','aac','-b:a','192k','-movflags','+faststart',str(pending)],
                stdin=subprocess.PIPE)
        try:
            for record in receipt['frames']:
                f=record['frame']; path=geometry/record['path']
                if digest(path)!=record['sha256']:
                    raise ValueError('geometry PNG hash mismatch')
                with Image.open(path) as im:
                    if im.size!=(w,h) or im.mode!='RGBA':
                        raise ValueError('geometry image format mismatch')
                    bbox=im.getchannel('A').getbbox()
                    k=w/540
                    if not bbox or not (bbox[0]>=43*k and bbox[2]<=432*k and bbox[1]>=284*k and bbox[3]<=600*k):
                        raise ValueError(f'nontransparent geometry outside allowed band: {f}: {bbox}')
                    image=graphics.compose(np.asarray(im),record['shot'],record['sample'])
                row={'frame':f,'sample':record['sample'],'alpha_bbox':list(bbox),'geometry_sha256':record['sha256']}
                if not video or f in reference_frames:
                    ref=out/f'frame_{f:04}.png'; image.save(ref)
                    row['composite_sha256']=digest(ref)
                if proc:
                    proc.stdin.write(encode_rgb709(np.asarray(image.convert('RGB'))).tobytes())
                rows.append(row)
        finally:
            if proc:
                proc.stdin.close()
                if proc.wait():
                    raise RuntimeError('preview encoding failed')
        result={'status':'BLENDER_PREVIEW_ONLY' if video else 'BLENDER_SAMPLE_FRAMES_ONLY',
                'width':w,'height':h,'fps':fps,'frames':rows,'math':math_report,
                'geometry_receipt_sha256':digest(geometry/'report.json'),
                'trajectory_sha256':digest(trajectory),'formulas':graphics.formulas,
                'physical_phone':'NOT_RUN','formal_master':'NOT_RUN'}
        if video:
            check_video(pending,w,fps,len(frames))
            root=Path(__file__).resolve().parents[1]
            identity={'backend':'Blender Cycles','geometry':job_identity,
                      'legacy_geometry':None if job_identity is not None else
                          {k:receipt[k] for k in ('blender','width','height','fps','samples','trajectory_sha256')},
                      'composite_sources':{p:digest(root/p) for p in (
                          'engine/compose_lorenz_blender.py','engine/lorenz_graphics.py',
                          'engine/lorenz.py','engine/lorenz_timeline.py','engine/latex.py',
                          'engine/color_pipeline.py','engine/score.py','episodes/EP021/formulas.tex')},
                      'font_sha256':digest(FONT),'score_sha256':digest(score)}
            result.update(source_interval=[start,end],audio=check_audio(pending,round((end-start)*48000)),
                          sha256=digest(pending),frames=len(rows),frame_records=rows,
                          render_identity=identity,geometry_job_sha256=receipt.get('job_sha256'))
            pending.replace(out/'preview.mp4')
        atomic_json(out/'report.json',result)
        return result
    finally:
        pending.unlink(missing_ok=True)


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--geometry',required=True)
    p.add_argument('--trajectory',required=True)
    p.add_argument('--out',required=True)
    p.add_argument('--video',action='store_true')
    a=p.parse_args()
    compose(a.geometry,a.trajectory,a.out,a.video)
