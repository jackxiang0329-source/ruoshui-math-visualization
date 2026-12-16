"""Decode all frames of the lossless geometry pass; audit the full alpha silhouette."""
import argparse, hashlib, json, subprocess
from pathlib import Path
import numpy as np
import cv2


def digest(path):
    with Path(path).open('rb') as f: return hashlib.file_digest(f,'sha256').hexdigest()


def audit(folder):
    folder=Path(folder); receipt=folder/'alpha-audit.json'; receipt.unlink(missing_ok=True)
    report=json.loads((folder/'report.json').read_text()); cv2.setNumThreads(1)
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
    proc=subprocess.Popen(['ffmpeg','-v','error','-xerror','-threads','2','-i',str(geometry),'-f','rawvideo','-pix_fmt','bgra','-threads','1','-'],stdout=subprocess.PIPE)
    stage_path=folder/'raw-stage.json'
    staged=json.loads(stage_path.read_text()) if stage_path.exists() else None
    if staged is not None:
        assert all(staged['report'][key]==report[key] for key in ('source_interval','width','height','fps','frames','distinct_renders','node_asset'))
    boxes=[]; sequence=hashlib.sha256(); raw_rgba=hashlib.sha256() if staged is not None else None
    try:
        while (data:=proc.stdout.read(w*h*4)):
            assert len(data)==w*h*4
            alpha=cv2.extractChannel(np.frombuffer(data,np.uint8).reshape(h,w,4),3)
            assert alpha[0,0]==0 and cv2.minMaxLoc(alpha)[1]==255 and cv2.countNonZero(cv2.inRange(alpha,1,254))==0
            x,y,bw,bh=cv2.boundingRect(alpha); assert bw and bh
            box=[x,x+bw-1,y,y+bh-1]
            sequence.update((hashlib.md5(data).hexdigest()+'\n').encode())
            if raw_rgba is not None:
                raw_rgba.update(cv2.cvtColor(np.frombuffer(data,np.uint8).reshape(h,w,4),cv2.COLOR_BGRA2RGBA))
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
    result={'decoded_alpha_frames':len(boxes),'alpha_bounds_min':np.min(boxes,0).tolist(),'alpha_bounds_max':np.max(boxes,0).tolist(),'status':'PASS_PREVIEW_ALPHA_ONLY' if has_preview else 'PASS_GEOMETRY_ALPHA_ONLY','geometry_sha256':report['geometry_sha256'],'geometry_decoded_sequence_sha256':sequence.hexdigest(),'source_report_sha256':digest(folder/'report.json'),'decoded_pixel_format':'bgra'}
    if raw_rgba is not None:
        assert raw_rgba.hexdigest()==staged['raw_sha256'], 'decoded RGBA does not match staged raw pixels'
        result['staged_rgba_sha256']=raw_rgba.hexdigest(); result['staged_pixels_match']=True
    pending=receipt.with_suffix('.tmp'); pending.write_text(json.dumps(result,indent=2)+'\n'); pending.replace(receipt)
    print(json.dumps(result),flush=True)
    return result

if __name__=='__main__':
    p=argparse.ArgumentParser(); p.add_argument('folder'); a=p.parse_args(); audit(a.folder)
