"""Verify actual Blender PNGs against render receipts; optional contiguous FFV1 motion pass."""
import argparse
import hashlib
import json
import subprocess
from pathlib import Path

from PIL import Image
from engine.join_alpha import digest, frame_hashes, probe
from engine.timeline import DURATION, shot_at
from engine.construction import construction
from engine.geometry import hypercube


def audit(folder,glb,start=None,end=None):
    folder=Path(folder); report=json.loads((folder/'render-report.json').read_text())
    target=folder/'frame-audit.json'; target.unlink(missing_ok=True)
    if not report['storyboard'] or report['mode']!='sample' or report['duration']!=DURATION:
        raise ValueError('expected sampled storyboard render report')
    if report['asset']['sha256']!=digest(glb): raise ValueError('asset hash mismatch')
    w,h,fps=(report[k] for k in ('width','height','fps'))
    records=report['renders']; frames=[r['frame'] for r in records]
    if not frames or frames!=sorted(set(frames)) or len(frames)!=report['keyed_frames']:
        raise ValueError('invalid render frame sequence')
    checks=report['checks']
    if [r['frame'] for r in checks]!=frames: raise ValueError('coordinate checks do not cover all rendered frames')
    contiguous=start is not None or end is not None
    if contiguous and (start is None or end is None or frames!=list(range(start,end+1))):
        raise ValueError('missing, extra or noncontiguous motion frames')
    boxes=[]; hashes=[]
    growth=bool(report.get('growth',False)); _,edges=hypercube()
    for check,r in zip(checks,records):
        f=r['frame']; t=(f-1)/fps; n=shot_at(t)[2]
        if growth:
            _,visible,progress=construction(t)
            expected=(len(visible),sum(i in visible and j in visible for i,j,_ in edges))
            if abs(check['growth_progress']-progress)>1e-12: raise ValueError('incorrect growth progress')
        else: expected=(2**n,n*2**(n-1) if n else 0)
        if abs(check['time']-t)>1e-9 or (check['visible_nodes'],check['visible_edges'])!=expected:
            raise ValueError('incorrect topology or time receipt')
        p=folder/f'frame_{f:05}.png'
        if digest(p)!=r['sha256']: raise ValueError('PNG hash mismatch')
        with Image.open(p) as im:
            if im.mode!='RGBA' or im.size!=(w,h): raise ValueError('not native RGBA')
            a=im.getchannel('A'); box=a.getbbox()
            if not box or a.getextrema()[0]!=0 or box[0]<.08*w or box[2]>.80*w or box[1]<.12*h or box[3]>.78*h:
                raise ValueError(f'geometry outside safe area: frame {f}, {box}')
            boxes.append(box); hashes.append(hashlib.md5(im.tobytes()).hexdigest())
    result={'status':'PASS_FRAME_AUDIT_ONLY','frames':frames,'width':w,'height':h,'fps':fps,
            'alpha_union':[min(b[0] for b in boxes),min(b[1] for b in boxes),max(b[2] for b in boxes),max(b[3] for b in boxes)],
            'unique_rgba_frames':len(set(hashes)),'growth':growth,'asset_sha256':digest(glb),'report_sha256':digest(folder/'render-report.json')}
    if contiguous:
        if len(set(hashes))<2: raise ValueError('motion pass has no changing pixels')
        video=folder/'motion.mkv'
        subprocess.run(['ffmpeg','-y','-v','error','-xerror','-framerate',str(fps),'-start_number',str(start),'-i',str(folder/'frame_%05d.png'),'-frames:v',str(len(frames)),'-an','-c:v','ffv1','-level','3','-pix_fmt','bgra','-threads','2',str(video)],check=True)
        probe(video,(w,h,fps),len(frames),'ffv1','bgra')
        if frame_hashes(video,'rgba')!=hashes: raise ValueError('decoded motion differs from source PNGs')
        result.update(status='PASS_CONTIGUOUS_MOTION_ONLY',motion_sha256=digest(video),seconds=len(frames)/fps)
    target.write_text(json.dumps(result,indent=2)+'\n'); print(json.dumps(result),flush=True)


if __name__=='__main__':
    p=argparse.ArgumentParser(); p.add_argument('folder'); p.add_argument('--glb',required=True)
    p.add_argument('--start-frame',type=int); p.add_argument('--end-frame',type=int); a=p.parse_args()
    audit(a.folder,a.glb,a.start_frame,a.end_frame)
