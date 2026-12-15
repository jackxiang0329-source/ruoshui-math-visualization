"""Decode all frames of the lossless geometry pass; audit the full alpha silhouette."""
import argparse, json, subprocess
from pathlib import Path
import numpy as np


def audit(folder):
    folder=Path(folder); report=json.loads((folder/'report.json').read_text())
    w,h,frames=report['width'],report['height'],report['frames']
    assert w in (540,720,1080,2160) and h==w*16//9
    k=w/540
    proc=subprocess.Popen(['ffmpeg','-v','error','-xerror','-i',str(folder/'geometry.mkv'),'-f','rawvideo','-pix_fmt','rgba','-threads','2','-'],stdout=subprocess.PIPE)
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
    subprocess.run(['ffmpeg','-v','error','-xerror','-i',str(folder/'preview.mp4'),'-f','null','-'],check=True)
    print(json.dumps({'decoded_alpha_frames':len(boxes),'alpha_bounds_min':np.min(boxes,0).tolist(),'alpha_bounds_max':np.max(boxes,0).tolist(),'status':'PASS_PREVIEW_ALPHA_ONLY'}))

if __name__=='__main__':
    p=argparse.ArgumentParser(); p.add_argument('folder'); a=p.parse_args(); audit(a.folder)
