"""Repeatable EP001 storyboard media and limited safe-area audit."""
import hashlib,json,re,subprocess,argparse
from pathlib import Path
import numpy as np


def digest(path):
    with Path(path).open('rb') as f: return hashlib.file_digest(f,'sha256').hexdigest()

def bright_bbox(frame):
    """Inclusive bounding box of RGB pixels with any channel above 75."""
    mask=np.any(frame>75,axis=2)
    ys=np.flatnonzero(mask.any(axis=1)); xs=np.flatnonzero(mask.any(axis=0))
    if not len(xs): raise ValueError('empty bright geometry band')
    return int(xs[0]),int(xs[-1]),int(ys[0]),int(ys[-1])


def audit(path,width=540,fps=30,start=0,end=45):
    if not 0<=start<end<=45: raise ValueError('invalid preview interval')
    duration=end-start; frames=round(duration*fps)
    if abs(frames-duration*fps)>1e-9: raise ValueError('interval not on frame grid')
    if width not in (540,720,1080,2160) or fps not in (30,60): raise ValueError('unsupported preview width')
    height=width*16//9; k=width/540
    top,bottom=round(278*k),round(655*k)
    path=Path(path)
    info=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_streams','-show_format','-of','json',str(path)]))
    video=next(s for s in info['streams'] if s['codec_type']=='video')
    audio=next(s for s in info['streams'] if s['codec_type']=='audio')
    assert (video['width'],video['height'],video['r_frame_rate'],int(video['nb_frames']))==(width,height,f'{fps}/1',frames)
    assert video['codec_name']=='h264' and video['pix_fmt']=='yuv420p'
    assert audio['codec_name']=='aac' and audio['sample_rate']=='48000' and audio['channels']==2
    assert abs(float(info['format']['duration'])-duration)<.05
    subprocess.run(['ffmpeg','-v','error','-xerror','-i',str(path),'-f','null','-'],check=True)
    # Use a strict FFmpeg decoder for the same RGB threshold, rather than
    # accepting an early False return from VideoCapture as end of stream.
    # Convert to RGB before cropping so odd band heights remain exact.
    cmd=['ffmpeg','-v','error','-xerror','-threads','2','-i',str(path),'-map','0:v:0','-an',
         '-filter_threads','1','-vf',f'format=rgb24,crop={width}:{bottom-top}:0:{top}:exact=1',
         '-c:v','rawvideo','-pix_fmt','rgb24','-threads','1','-f','rawvideo','-']
    proc=subprocess.Popen(cmd,stdout=subprocess.PIPE); bounds=[]; unsafe=0
    size=width*(bottom-top)*3
    try:
        while (data:=proc.stdout.read(size)):
            if len(data)!=size: raise ValueError('truncated decoded frame')
            frame=np.frombuffer(data,np.uint8).reshape(bottom-top,width,3)
            x0,x1,y0,y1=bright_bbox(frame)
            bounds.append((x0,x1,y0+top,y1+top))
            unsafe+=int(x0<43*k or x1>432*k)
    finally:
        proc.stdout.close(); code=proc.wait()
    assert code==0 and len(bounds)==frames and unsafe==0, (code,len(bounds),unsafe)
    loud=subprocess.run(['ffmpeg','-hide_banner','-i',str(path),'-af','loudnorm=I=-15:TP=-1:LRA=11:print_format=json','-vn','-f','null','-'],capture_output=True,text=True,check=True)
    data=json.loads(re.search(r'\{\s*"input_i".*?\}',loud.stderr,re.S).group())
    level,peak=float(data['input_i']),float(data['input_tp'])
    assert peak<=-1
    if (start,end)==(0,45): assert -16<=level<=-14
    return {'status':'PREVIEW_CHECKS_PASS' if (start,end)==(0,45) else 'PARTIAL_PREVIEW_CHECKS_PASS','source_interval':[start,end],'frames':len(bounds),'unsafe_x':unsafe,'bounds_min':np.min(bounds,axis=0).tolist(),'bounds_max':np.max(bounds,axis=0).tolist(),'lufs_i':level,'dbtp':peak,'sha256':digest(path),'limitations':['bright pixel band only','not physical mobile test','not final master']}

if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--path',default='renders/EP001_story/preview.mp4')
    parser.add_argument('--width',type=int,default=540)
    parser.add_argument('--fps',type=int,choices=[30,60],default=30)
    parser.add_argument('--start',type=float,default=0)
    parser.add_argument('--end',type=float,default=45)
    args=parser.parse_args()
    result=audit(args.path,args.width,args.fps,args.start,args.end)
    print(json.dumps(result,indent=2))
