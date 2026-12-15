"""M1.5 post-production from real Sculta/VTK footage and Manim SVG assets."""
import argparse, hashlib, io, json, subprocess, zipfile
from pathlib import Path
import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont
import cairosvg
from engine.timeline import DURATION, SHOTS, shot_at, selftest

FONT='/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc'

def digest(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()

def formulas_from_manim(archive, formulas, scale_factor=1):
    images=[]; records=[]
    with zipfile.ZipFile(archive) as z:
        names=[n for n in z.namelist() if n.startswith('Tex/') and n.endswith('.tex')]
        for formula in formulas:
            matches=[n for n in names if '\\begin{align*}\n'+formula+'\n\\end{align*}' in z.read(n).decode()]
            if len(matches)!=1: raise ValueError(f'Manim source mismatch: {formula}')
            svg=z.read(matches[0][:-4]+'.svg')
            alpha=Image.open(io.BytesIO(cairosvg.svg2png(bytestring=svg,output_width=round(980*scale_factor)))).convert('RGBA').getchannel('A')
            if alpha.getbbox() is None: raise ValueError('empty formula')
            alpha=alpha.crop(alpha.getbbox()); scale=min(490*scale_factor/alpha.width,76*scale_factor/alpha.height)
            alpha=alpha.resize((max(1,round(alpha.width*scale)),max(1,round(alpha.height*scale))),Image.Resampling.LANCZOS)
            images.append(np.asarray(alpha,dtype=np.float32)/255)
            records.append({'formula':formula,'svg_sha256':hashlib.sha256(svg).hexdigest(),'tex':matches[0]})
    return images,records

def render(source,archive,out):
    selftest(); cv2.setNumThreads(1); out=Path(out); out.mkdir(parents=True,exist_ok=True)
    w,h,fps=720,1280,30; cx=317; top,bottom=370,875
    formulas=[s.strip() for s in Path('episodes/EP001/formulas.tex').read_text().splitlines() if s.strip() and not s.lstrip().startswith('%')]
    eqs,records=formulas_from_manim(archive,formulas)
    rng=np.random.default_rng(1501); yy,xx=np.mgrid[:h,:w].astype(np.float32)
    radial=np.exp(-(((xx-cx)/350)**2+((yy-630)/480)**2))
    bg=np.stack([5+radial*13,10+radial*18,22+radial*30],axis=-1).astype(np.uint8)
    for x,y in rng.integers([0,0],[w,h],size=(520,2)):
        v=int(rng.integers(28,57)); cv2.circle(bg,(int(x),int(y)),1,(v//2,v*3//4,v),-1,cv2.LINE_AA)
    backgrounds={}
    for shot in SHOTS:
        layer=Image.new('RGBA',(w,h)); draw=ImageDraw.Draw(layer)
        for text,y,size,color in [('MATHEMATICAL WONDERS  /  001',155,17,(168,196,211)),(shot[4],205,37,(245,242,232)),(shot[5],912,25,(220,232,238)),('三千弱水杂谈',967,20,(181,197,214))]:
            draw.text((cx,y),text,font=ImageFont.truetype(FONT,size),anchor='mt',fill=color)
        draw.line((102,190,532,190),fill=(107,137,159,175),width=1)
        draw.line((245,1000,389,1000),fill=(188,153,87,195),width=2)
        box=layer.getbbox(); assert box and box[0]>=58 and box[2]<=576 and box[1]>=153 and box[3]<=1008,(shot,box)
        backgrounds[shot]=np.asarray(Image.alpha_composite(Image.fromarray(bg).convert('RGBA'),layer).convert('RGB'))
    cap=cv2.VideoCapture(str(source)); assert int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))==w and int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))==h
    assert abs(cap.get(cv2.CAP_PROP_FPS)-fps)<1e-6
    target=out/'preview.mp4'
    enc=subprocess.Popen(['ffmpeg','-y','-v','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{w}x{h}','-r',str(fps),'-i','-','-i',str(source),'-map','0:v:0','-map','1:a:0','-c:v','libx264','-threads','2','-preset','fast','-crf','17','-pix_fmt','yuv420p','-c:a','copy','-movflags','+faststart',str(target)],stdin=subprocess.PIPE)
    try:
        for f in range(fps*DURATION):
            ok,bgr=cap.read(); assert ok,f'input ended at {f}'
            t=f/fps; shot=shot_at(t); rgb=bgr[top:bottom,:,::-1].astype(np.int16)
            # Right margin outside verified geometry extent estimates old background.
            base=rgb[:,680:681,:]; light=np.maximum(rgb-base,0).astype(np.uint8)
            sharp=cv2.convertScaleAbs(light,alpha=1.6)
            small=cv2.resize(sharp,(180,127),interpolation=cv2.INTER_AREA)
            bloom=cv2.resize(cv2.GaussianBlur(small,(0,0),2.1),(w,bottom-top))
            band=cv2.addWeighted(sharp,1.,bloom,.85,0)
            canvas=backgrounds[shot].copy(); canvas[top:bottom]=cv2.add(canvas[top:bottom],band)
            # Decorative pulse, not a mathematical edge.
            strength=max(0,1-(t-shot[0])/.7)
            if strength>0:
                radius=round(65+180*(1-strength)); color=(round(26*strength),round(38*strength),round(58*strength))
                cv2.ellipse(canvas,(cx,625),(radius,max(1,round(radius*.64))),-12,0,360,color,1,cv2.LINE_AA)
            if shot[3]>=0:
                idx=shot[3]; eq=eqs[idx]; eh,ew=eq.shape; x=cx-ew//2; y=285+(76-eh)//2
                assert x>=58 and x+ew<=576 and y+eh<top
                start=25 if idx==3 else shot[0]; end=42 if idx==3 else shot[1]
                a=eq[:,:,None]*min(1,max(0,(t-start)/.4),max(0,(end-t)/.25))
                roi=canvas[y:y+eh,x:x+ew]; roi[:]=(roi*(1-a)+np.array([244,239,221])*a).astype(np.uint8)
            if f in [round((s[0]+.7)*fps) for s in SHOTS]: Image.fromarray(canvas).save(out/f'frame_{f:04}.png')
            enc.stdin.write(canvas.tobytes())
            if f%300==0: print(f'{f}/{fps*DURATION}',flush=True)
        assert not cap.read()[0], 'unexpected extra input frames'
    finally:
        cap.release(); enc.stdin.close()
        if enc.wait()!=0: raise RuntimeError('ffmpeg failed')
    report={'source_sha256':digest(source),'manim_zip_sha256':digest(archive),'formula_assets':records,'output_sha256':digest(target),'geometry':'existing VTK footage with real Sculta node assets','formula':'Manim SVG paths rasterized and faded locally; not Manim video compositing','decorations':'stars and pulse rings; not geometry'}
    (out/'composite.json').write_text(json.dumps(report,indent=2,ensure_ascii=False)+'\n')
    print(report,flush=True)

if __name__=='__main__':
    p=argparse.ArgumentParser(); p.add_argument('--source',required=True); p.add_argument('--manim-zip',required=True); p.add_argument('--out',required=True)
    a=p.parse_args(); render(a.source,a.manim_zip,a.out)
