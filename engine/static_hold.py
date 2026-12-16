"""Extend a verified native EP001 terminal frame only across an unchanged mathematical state."""
import argparse, hashlib, json, subprocess
from pathlib import Path
import numpy as np
from PIL import Image
from engine.construction import construction
from engine.timeline import phase_at, DURATION


def digest(path):
    with open(path,'rb') as f: return hashlib.file_digest(f,'sha256').hexdigest()


def constant_state(source_time,start,end,fps):
    if not 0<=source_time<start<end<=DURATION: raise ValueError('invalid time interval')
    n=round((end-start)*fps)
    if abs(n-(end-start)*fps)>1e-9: raise ValueError('off frame grid')
    p,vis,u=construction(source_time); phase=phase_at(source_time)
    if u!=1: raise ValueError('source is still growing')
    for i in range(n):
        t=start+i/fps; q,visible,progress=construction(t)
        if visible!=vis or progress!=u or phase_at(t)!=phase or not np.array_equal(p,q):
            raise ValueError(f'geometry or camera state changes at {t}')
    return n


def hashes(path):
    p=subprocess.run(['ffmpeg','-v','error','-xerror','-threads','1','-i',str(path),'-map','0:v:0','-an','-c:v','rawvideo','-pix_fmt','rgba','-threads','1','-f','framemd5','-'],check=True,capture_output=True,text=True)
    return [line.rsplit(',',1)[-1].strip() for line in p.stdout.splitlines() if line and not line.startswith('#')]


def extend(source,receipt,out,end):
    source=Path(source); out=Path(out); out.mkdir(parents=True,exist_ok=True)
    (out/'report.json').unlink(missing_ok=True)
    r=json.loads(Path(receipt).read_text()); a,start=r['source_interval']; w,h,fps=(r[k] for k in ('width','height','fps'))
    assert w==2160 and h==3840 and fps==60 and r['growth'] and r['frames']==round((start-a)*fps)
    if digest(source)!=r['geometry_sha256']: raise ValueError('source archive hash mismatch')
    n=constant_state(start-1/fps,start,end,fps)
    # A verified rendered frame; no interpolation, resampling or new 3D draw call.
    pic=out/'source-frame.png'
    subprocess.run(['ffmpeg','-y','-v','error','-xerror','-threads','1','-i',str(source),'-vf',f'select=eq(n\\,{r["frames"]-1})','-frames:v','1','-pix_fmt','rgba','-threads','1',str(pic)],check=True)
    with Image.open(pic) as im:
        assert im.mode=='RGBA' and im.size==(w,h)
        alpha=np.asarray(im.getchannel('A')); y,x=np.where(alpha>0)
        assert len(x) and alpha[0,0]==0 and np.all((alpha==0)|(alpha==255))
        box=[int(x.min()),int(x.max()),int(y.min()),int(y.max())]; assert box[0]>=172 and box[1]<=1728 and box[2]>=1112 and box[3]<=2620
        md5=hashlib.md5(im.tobytes()).hexdigest()
    target=out/'geometry.mkv'
    subprocess.run(['ffmpeg','-y','-v','error','-xerror','-loop','1','-framerate',str(fps),'-i',str(pic),'-frames:v',str(n),'-an','-c:v','ffv1','-level','3','-pix_fmt','bgra','-threads','1',str(target)],check=True)
    assert hashes(target)==[md5]*n
    report={'status':'STATIC_REUSE_VERIFIED','source_interval':[start,end],'width':w,'height':h,'fps':fps,'frames':n,'distinct_renders':0,'reused_native_frames':n,'growth':True,'node_asset':r['node_asset'],'geometry_sha256':digest(target),'source_archive_sha256':digest(source),'source_receipt_sha256':digest(receipt),'source_frame':r['frames']-1,'source_time':start-1/fps,'source_frame_md5':md5,'alpha_bounds_min':box,'alpha_bounds_max':box,'math_states_verified':n}
    (out/'report.json').write_text(json.dumps(report,indent=2)+'\n'); print(json.dumps(report),flush=True)
    return report


if __name__=='__main__':
    p=argparse.ArgumentParser(); p.add_argument('source'); p.add_argument('receipt'); p.add_argument('out'); p.add_argument('--end',type=float,required=True); a=p.parse_args()
    extend(a.source,a.receipt,a.out,a.end)
