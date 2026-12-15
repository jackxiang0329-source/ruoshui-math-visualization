"""Compose native transparent EP001 geometry with real Manim SVG and original score."""
import argparse, hashlib, json, subprocess
from pathlib import Path
import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from engine.cinematic_composite import formulas_from_manim, FONT
from engine.timeline import SHOTS, DURATION, shot_at
from engine.score import make_score


def digest(path):
    with open(path,'rb') as f: return hashlib.file_digest(f,'sha256').hexdigest()


def render(folder, archive, out):
    cv2.setNumThreads(1)
    folder=Path(folder); out=Path(out); out.mkdir(parents=True,exist_ok=True)
    (out/'composite.json').unlink(missing_ok=True)
    report=json.loads((folder/'report.json').read_text())
    w,h,fps=report['width'],report['height'],report['fps']
    assert (w,h,fps)==(540,960,30) and report['source_interval']==[0,DURATION]
    source=folder/'geometry.mkv'
    assert digest(source)==report['geometry_sha256']
    formulas=[s.strip() for s in Path('episodes/EP001/formulas.tex').read_text().splitlines() if s.strip() and not s.lstrip().startswith('%')]
    eqs,records=formulas_from_manim(archive,formulas)
    masks=[]
    for eq in eqs:
        eh,ew=eq.shape; k=min(365/ew,57/eh)
        masks.append(cv2.resize(eq,(round(ew*k),round(eh*k)),interpolation=cv2.INTER_AREA))
    yy,xx=np.mgrid[:h,:w].astype(np.float32); cx=238
    radial=np.exp(-(((xx-cx)/240)**2+((yy-460)/340)**2))
    bg=np.stack([5+radial*15,10+radial*23,22+radial*44],axis=-1).astype(np.uint8)
    rng=np.random.default_rng(1601)
    for x,y in rng.integers([0,0],[w,h],size=(250,2)):
        v=int(rng.integers(24,55)); cv2.circle(bg,(int(x),int(y)),1,(v//2,v*3//4,v),-1)
    layers={}
    for shot in SHOTS:
        layer=Image.new('RGBA',(w,h)); d=ImageDraw.Draw(layer)
        for text,y,size,color in [('MATHEMATICAL WONDERS / 001',122,13,(155,182,207)),(shot[4],154,28,(247,242,230)),(shot[5],680,20,(224,233,246)),('三千弱水杂谈',724,17,(183,199,218))]:
            d.text((cx,y),text,font=ImageFont.truetype(FONT,size),anchor='mt',fill=color)
        box=layer.getbbox(); assert box and box[0]>=43 and box[2]<=432 and box[1]>=115 and box[3]<=748
        layers[shot]=np.asarray(Image.alpha_composite(Image.fromarray(bg).convert('RGBA'),layer).convert('RGB')).copy()
    score=make_score(out/'score.wav'); target=out/'preview.mp4'
    dec=subprocess.Popen(['ffmpeg','-v','error','-xerror','-i',str(source),'-f','rawvideo','-pix_fmt','rgba','-threads','2','-'],stdout=subprocess.PIPE)
    enc=subprocess.Popen(['ffmpeg','-y','-v','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{w}x{h}','-r',str(fps),'-i','-','-i',str(score),'-c:v','libx264','-threads','2','-preset','fast','-crf','17','-pix_fmt','yuv420p','-af','volume=10.4dB','-c:a','aac','-b:a','192k','-movflags','+faststart',str(target)],stdin=subprocess.PIPE)
    try:
        for f in range(fps*DURATION):
            data=dec.stdout.read(w*h*4); assert len(data)==w*h*4
            rgba=np.frombuffer(data,np.uint8).reshape(h,w,4)
            t=f/fps; shot=shot_at(t); canvas=layers[shot].copy()
            # Optical glow derives only from native foreground; never estimate background from compressed RGB.
            band=rgba[278:656]; a=band[:,:,3:4].astype(np.float32)/255
            foreground=band[:,:,:3].astype(np.float32)*a
            small=cv2.resize(foreground,(135,95),interpolation=cv2.INTER_AREA)
            glow=cv2.resize(cv2.GaussianBlur(small,(0,0),1.8),(w,378),interpolation=cv2.INTER_LINEAR)
            base=np.clip(canvas[278:656].astype(np.float32)+.55*glow,0,255)
            canvas[278:656]=np.clip(base*(1-a)+foreground,0,255).astype(np.uint8)
            if shot[3]>=0:
                idx=shot[3]; mask=masks[idx]; eh,ew=mask.shape; x=cx-ew//2; y=211+(57-eh)//2
                assert x>=43 and x+ew<=432 and y+eh<278
                start=25 if idx==3 else shot[0]; end=42 if idx==3 else shot[1]
                opacity=min(1,max(0,(t-start)/.35),max(0,(end-t)/.25))
                a=mask[:,:,None]*opacity; roi=canvas[y:y+eh,x:x+ew]
                roi[:]=(roi*(1-a)+np.array([246,239,220])*a).astype(np.uint8)
            if f in [round((s[0]+.7)*fps) for s in SHOTS]: Image.fromarray(canvas).save(out/f'frame_{f:04}.png')
            enc.stdin.write(canvas.tobytes())
            if f%300==0: print(f'{f}/{fps*DURATION}',flush=True)
        assert not dec.stdout.read(1)
    finally:
        dec.stdout.close(); enc.stdin.close(); codes=[dec.wait(),enc.wait()]
        if any(codes): raise RuntimeError(f'codec failure {codes}')
    result={'status':'PREVIEW_ONLY','geometry_sha256':digest(source),'manim_zip_sha256':digest(archive),'formula_assets':records,'output_sha256':digest(target),'frames':fps*DURATION,'geometry':'native RGBA VTK + real Sculta GLB','formula':'Manim SVG rasterized and faded locally; not Manim video','score':'original synthesized PCM'}
    (out/'composite.json').write_text(json.dumps(result,indent=2,ensure_ascii=False)+'\n'); print(result,flush=True)


if __name__=='__main__':
    p=argparse.ArgumentParser(); p.add_argument('--geometry',required=True); p.add_argument('--manim-zip',required=True); p.add_argument('--out',required=True)
    a=p.parse_args(); render(a.geometry,a.manim_zip,a.out)
