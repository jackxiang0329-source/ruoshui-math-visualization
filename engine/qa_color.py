"""Audit actual encoded BT.709 video against display-referred RGB reference frames."""
import argparse, json, subprocess
from pathlib import Path
import numpy as np
from PIL import Image
from engine.color_pipeline import MATRIX_FILTER, encode_rgb709, assert_metadata, selftest


def raw_yuv(cmd):
    return subprocess.check_output(['ffmpeg','-v','error','-xerror',*cmd,'-frames:v','1',
                                    '-c:v','rawvideo','-threads','1','-pix_fmt','yuv420p','-f','rawvideo','-'])


def audit(video, references):
    info=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_streams','-of','json',str(video)]))
    v=next(s for s in info['streams'] if s['codec_type']=='video')
    tags=assert_metadata(v)
    w,h=v['width'],v['height']; rate=v['avg_frame_rate'].split('/'); fps=int(rate[0])/int(rate[1])
    if not references: raise ValueError('provide reference frames')
    rows=[]
    for n,path in references:
        if not 0<=n<int(v['nb_frames']): raise ValueError('reference frame outside source')
        with Image.open(path) as im:
            if im.size!=(w,h): raise ValueError('reference dimensions differ')
            rgb=np.asarray(im.convert('RGB'))
        expected=subprocess.run(['ffmpeg','-v','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{w}x{h}',
            '-i','-','-filter_threads','1','-vf',MATRIX_FILTER,'-frames:v','1','-c:v','rawvideo','-threads','1',
            '-pix_fmt','yuv420p','-f','rawvideo','-'],input=encode_rgb709(rgb).tobytes(),capture_output=True,check=True).stdout
        actual=raw_yuv(['-threads','1','-ss',f'{n/fps:.9f}','-i',str(video),'-map','0:v:0','-an'])
        if len(expected)!=len(actual) or len(actual)!=w*h*3//2: raise ValueError('decoded reference frame size mismatch')
        a=np.frombuffer(actual,np.uint8); e=np.frombuffer(expected,np.uint8); d=np.abs(a.astype(np.int16)-e.astype(np.int16))
        # Distinguish ordinary compression noise from a gross matrix/transfer mismatch.
        # The thresholds are engineering diagnostics, not a calibrated monitor test.
        y,u,vv=np.split(d,[w*h,w*h*5//4]); stats=[{'mae':float(x.mean()),'p95':float(np.percentile(x,95))} for x in (y,u,vv)]
        if max(s['mae'] for s in stats)>3 or max(s['p95'] for s in stats)>8:
            raise ValueError(f'encoded color reference mismatch at frame {n}: {stats}')
        rows.append({'frame':n,'reference':Path(path).name,'ycbcr_errors':stats})
    return {'status':'PASS_SAMPLED_ENCODED_COLOR','metadata':tags,'reference_frames':rows,
            'patch_test':selftest()['status'],'scope':'sampled decoded YCbCr against actual RGB reference; not calibrated display or linear-light rendering'}


if __name__=='__main__':
    p=argparse.ArgumentParser(); p.add_argument('video'); p.add_argument('reference_dir'); p.add_argument('--frames',nargs='+',type=int,required=True)
    p.add_argument('--source-start-frame',type=int,default=0,help='global index of the first encoded frame; --frames remain local stream indices')
    a=p.parse_args()
    if a.source_start_frame<0: p.error('source start frame must be nonnegative')
    print(json.dumps(audit(a.video,[(n,Path(a.reference_dir)/f'frame_{n+a.source_start_frame:04}.png') for n in a.frames]),indent=2))
