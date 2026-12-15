"""Repeatable EP001 storyboard media and limited safe-area audit."""
import hashlib,json,re,subprocess
from pathlib import Path
import cv2
import numpy as np


def audit(path):
    path=Path(path)
    info=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_streams','-show_format','-of','json',str(path)]))
    video=next(s for s in info['streams'] if s['codec_type']=='video')
    audio=next(s for s in info['streams'] if s['codec_type']=='audio')
    assert (video['width'],video['height'],video['r_frame_rate'],int(video['nb_frames']))==(540,960,'30/1',1350)
    assert video['codec_name']=='h264' and video['pix_fmt']=='yuv420p'
    assert audio['codec_name']=='aac' and audio['sample_rate']=='48000' and audio['channels']==2
    assert abs(float(info['format']['duration'])-45)<.05
    subprocess.run(['ffmpeg','-v','error','-xerror','-i',str(path),'-f','null','-'],check=True)
    cap=cv2.VideoCapture(str(path)); bounds=[]; unsafe=0
    try:
        while True:
            ok,frame=cap.read()
            if not ok: break
            assert frame.shape==(960,540,3)
            y,x=np.where(np.max(frame[278:655],axis=2)>75)
            assert len(x),'empty bright geometry band'
            bounds.append((int(x.min()),int(x.max()),int(y.min()+278),int(y.max()+278)))
            unsafe+=int(x.min()<43 or x.max()>432)
    finally: cap.release()
    assert len(bounds)==1350 and unsafe==0
    loud=subprocess.run(['ffmpeg','-hide_banner','-i',str(path),'-af','loudnorm=I=-15:TP=-1:LRA=11:print_format=json','-vn','-f','null','-'],capture_output=True,text=True,check=True)
    data=json.loads(re.search(r'\{\s*"input_i".*?\}',loud.stderr,re.S).group())
    level,peak=float(data['input_i']),float(data['input_tp'])
    assert -16<=level<=-14 and peak<=-1
    return {'status':'PREVIEW_CHECKS_PASS','frames':len(bounds),'unsafe_x':unsafe,'bounds_min':np.min(bounds,axis=0).tolist(),'bounds_max':np.max(bounds,axis=0).tolist(),'lufs_i':level,'dbtp':peak,'sha256':hashlib.sha256(path.read_bytes()).hexdigest(),'limitations':['bright pixel band only','not physical mobile test','not final master']}

if __name__=='__main__':
    result=audit('renders/EP001_story/preview.mp4')
    print(json.dumps(result,indent=2))
