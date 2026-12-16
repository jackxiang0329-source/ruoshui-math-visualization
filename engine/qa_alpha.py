"""Decode all frames of the lossless geometry pass; audit the full alpha silhouette."""
import argparse, hashlib, json, subprocess
from pathlib import Path
import numpy as np


def digest(path):
    with Path(path).open('rb') as f: return hashlib.file_digest(f,'sha256').hexdigest()


def audit(folder):
    folder=Path(folder); report=json.loads((folder/'report.json').read_text())
    w,h,frames=report['width'],report['height'],report['frames']
    assert w in (540,720,1080,2160) and h==w*16//9
    k=w/540
    geometry=folder/'geometry.mkv'
    assert digest(geometry)==report['geometry_sha256']
    info=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_streams','-show_format','-of','json',str(geometry)]))
    assert len(info['streams'])==1
    stream=info['streams'][0]; fps=report['fps']
    assert (stream['width'],stream['height'],stream['codec_name'],stream['pix_fmt'],stream['r_frame_rate'])==(w,h,'ffv1','bgra',f'{fps}/1')
    assert abs(float(info['format']['duration'])-frames/fps)<.002
    proc=subprocess.Popen(['ffmpeg','-v','error','-xerror','-threads','2','-i',str(geometry),'-f','rawvideo','-pix_fmt','rgba','-threads','1','-'],stdout=subprocess.PIPE)
    boxes=[]
    try:
        while (data:=proc.stdout.read(w*h*4)):
            assert len(data)==w*h*4
            alpha=np.frombuffer(data,np.uint8).reshape(h,w,4)[:,:,3]; y,x=np.where(alpha>0)
            assert len(x) and alpha[0,0]==0 and alpha.max()==255 and np.all((alpha==0)|(alpha==255))
            box=[int(x.min()),int(x.max()),int(y.min()),int(y.max())]
            assert box[0]>=43*k and box[1]<=432*k and box[2]>=278*k and box[3]<=655*k
            boxes.append(box)
    finally:
        proc.stdout.close(); code=proc.wait()
    assert code==0 and len(boxes)==frames
    assert np.min(boxes,0).tolist()==report['alpha_bounds_min'] and np.max(boxes,0).tolist()==report['alpha_bounds_max']
    has_preview='preview_sha256' in report
    if has_preview:
        assert digest(folder/'preview.mp4')==report['preview_sha256']
        subprocess.run(['ffmpeg','-v','error','-xerror','-i',str(folder/'preview.mp4'),'-f','null','-'],check=True)
    result={'decoded_alpha_frames':len(boxes),'alpha_bounds_min':np.min(boxes,0).tolist(),'alpha_bounds_max':np.max(boxes,0).tolist(),'status':'PASS_PREVIEW_ALPHA_ONLY' if has_preview else 'PASS_GEOMETRY_ALPHA_ONLY','geometry_sha256':report['geometry_sha256']}
    print(json.dumps(result),flush=True)
    return result

if __name__=='__main__':
    p=argparse.ArgumentParser(); p.add_argument('folder'); a=p.parse_args(); audit(a.folder)
