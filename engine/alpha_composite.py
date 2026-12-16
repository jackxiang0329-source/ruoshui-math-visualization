"""Compose native transparent EP001 geometry with real Manim SVG and original score."""
import argparse, hashlib, json, subprocess, tempfile, shutil
from pathlib import Path
import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from engine.cinematic_composite import formulas_from_manim, FONT
from engine.timeline import SHOTS, DURATION, shot_at
from engine.score import make_score
from engine.latex import compile_formula
from engine.construction import STARTS, GROW_SECONDS
from engine.color_pipeline import MATRIX_FILTER, COLOR_ARGS, encode_rgb709, assert_metadata


def digest(path):
    with open(path,'rb') as f: return hashlib.file_digest(f,'sha256').hexdigest()


def _render(folder, archive, out, mobile_layout=False, stage_source=False, delivery_width=None, rec709=False):
    cv2.setNumThreads(1)
    folder=Path(folder); out=Path(out); out.mkdir(parents=True,exist_ok=True)
    (out/'composite.json').unlink(missing_ok=True)
    report=json.loads((folder/'report.json').read_text())
    sw,sh,fps=report['width'],report['height'],report['fps']
    w=sw if delivery_width is None else delivery_width; h=w*16//9
    if w!=sw and not (sw==2160 and w==1080): raise ValueError('only native 4K to 1080 delivery downsample is supported')
    assert sh==sw*16//9
    interval=report['source_interval']; first,last=interval
    assert w in (540,720,1080,2160) and h==w*16//9 and fps in (30,60) and 0<=first<last<=DURATION
    total=round((last-first)*fps)
    assert abs(total-(last-first)*fps)<1e-9
    k=w/540; top,bottom=round(278*k),round(656*k)
    sk=sw/540; st,sb=round(278*sk),round(656*sk)
    growth=bool(report.get('growth',False))
    growth_subtitles={4.5:'展开至一维 · 2个顶点',6.:'展开至二维 · 4个顶点',7.5:'展开至三维 · 8个顶点',9.:'展开至四维 · 16个顶点'}
    source=folder/'geometry.mkv'
    assert digest(source)==report['geometry_sha256']
    # A trusted, audited geometry receipt bounds the foreground; crop only the decoded transport.
    if report.get('alpha_bounds_min') is not None:
        assert report['alpha_bounds_min'][2]>=st and report['alpha_bounds_max'][3]<sb
    elif report.get('alpha_union') is not None:
        assert report['alpha_union'][1]>=st and report['alpha_union'][3]<=sb
    else: raise ValueError('missing audited alpha bounds')
    alpha_mode=report.get('alpha_mode','binary')
    if alpha_mode not in ('binary','straight'): raise ValueError('unsupported alpha mode')
    assert report['frames']==total
    formulas=[s.strip() for s in Path('episodes/EP001/formulas.tex').read_text().splitlines() if s.strip() and not s.lstrip().startswith('%')]
    eqs,records=formulas_from_manim(archive,formulas,k)
    if mobile_layout:
        # Preserve the formula source: split the two independent equalities into rows.
        parts=formulas[1].split(r',\qquad ')
        if len(parts)!=2: raise ValueError('unexpected count formula')
        layout=r'\begin{gathered}'+r'\\'.join(parts)+r'\end{gathered}'
        png=out/'F02-mobile.png'
        eqs[1]=np.asarray(compile_formula(layout,png).getchannel('A'),dtype=np.float32)/255
        records[1].update(display_tex=layout,display_png_sha256=digest(png),display_backend='pdfLaTeX')
    masks=[]
    for eq in eqs:
        eh,ew=eq.shape; scale=min(365*k/ew,(83 if mobile_layout else 57)*k/eh)
        masks.append(cv2.resize(eq,(round(ew*scale),round(eh*scale)),interpolation=cv2.INTER_AREA))
    yy,xx=np.ogrid[:h,:w]; cx=round(238*k)
    radial=np.exp(-(((xx-cx)/(240*k))**2+((yy-460*k)/(340*k))**2))
    bg=np.stack([5+radial*15,10+radial*23,22+radial*44],axis=-1).astype(np.uint8)
    rng=np.random.default_rng(1601)
    for x,y in rng.integers([0,0],[w,h],size=(250,2)):
        v=int(rng.integers(24,55)); cv2.circle(bg,(int(x),int(y)),max(1,round(k)),(v//2,v*3//4,v),-1)
    layers={}; text_boxes=[]
    for shot in SHOTS:
        if shot[1]<=first or shot[0]>=last: continue
        subtitle=growth_subtitles.get(shot[0],shot[5]) if growth else shot[5]
        layer=Image.new('RGBA',(w,h)); d=ImageDraw.Draw(layer)
        for text,y,size,color in [('MATHEMATICAL WONDERS / 001',122,13,(155,182,207)),(shot[4],154,30 if mobile_layout else 28,(247,242,230)),(subtitle,674 if mobile_layout else 680,23 if mobile_layout else 20,(224,233,246)),('三千弱水杂谈',724,18 if mobile_layout else 17,(183,199,218))]:
            font=ImageFont.truetype(FONT,round(size*k)); pos=(cx,round(y*k))
            box=d.textbbox(pos,text,font=font,anchor='mt')
            while box[0]<43*k or box[2]>432*k:
                size-=1; font=ImageFont.truetype(FONT,round(size*k)); box=d.textbbox(pos,text,font=font,anchor='mt')
            d.text(pos,text,font=font,anchor='mt',fill=color)
            text_boxes.append({'shot':shot[0],'text':text,'font_px':round(size*k),'bounds':list(box)})
        box=layer.getbbox(); assert box and box[0]>=43*k and box[2]<=432*k and box[1]>=115*k and box[3]<=748*k
        layers[shot]=np.asarray(Image.alpha_composite(Image.fromarray(bg).convert('RGBA'),layer).convert('RGB')).copy()
    score=make_score(out/'score.wav'); target=out/'preview.pending.mp4'
    target.unlink(missing_ok=True)
    threads='1' if sw==2160 else '2'
    crop=f'format=rgba,crop={sw}:{sb-st}:0:{st}:exact=1'
    downsample=w!=sw
    if downsample:
        crop+=f',format=gbrap,premultiply=inplace=1:planes=7,scale={w}:{bottom-top}:flags=area,format=rgba'
    color_filter=['-filter_threads','1','-vf',MATRIX_FILTER] if rec709 else []
    color_args=COLOR_ARGS if rec709 else ['-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709']
    dec=subprocess.Popen(['ffmpeg','-v','error','-xerror','-threads',threads,'-i',str(source),'-filter_threads','1','-vf',crop,'-f','rawvideo','-pix_fmt','rgba','-threads',threads,'-'],stdout=subprocess.PIPE)
    enc=subprocess.Popen(['ffmpeg','-y','-v','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{w}x{h}','-r',str(fps),'-i','-','-ss',str(first),'-t',str(last-first),'-i',str(score),*color_filter,'-c:v','libx264','-threads',threads,'-preset','veryfast','-crf','17','-pix_fmt','yuv420p','-af','volume=10.4dB',*color_args,'-c:a','aac','-b:a','192k','-movflags','+faststart',str(target)],stdin=subprocess.PIPE)
    previous=None; previous_rgb=None; previous_canvas=None; cached=0
    capture={round((s[0]+.7)*fps) for s in SHOTS}
    if growth: capture.update(round((t+d)*fps) for t in STARTS for d in (.0,.4,.8))
    try:
        for local in range(total):
            f=round(first*fps)+local
            size=w*(bottom-top)*4
            data=dec.stdout.read(size)
            if len(data)!=size: raise ValueError(f'truncated geometry at frame {f}: {len(data)}/{size} bytes')
            band=np.frombuffer(data,np.uint8).reshape(bottom-top,w,4)
            t=f/fps; shot=shot_at(t); idx=shot[3]
            start=25 if idx==3 else shot[0]; end=42 if idx==3 else shot[1]
            if growth and idx==0: start+=GROW_SECONDS
            opacity=min(1,max(0,(t-start)/.35),max(0,(end-t)/.25)) if idx>=0 else 0
            grow_progress=min(1.,max(0.,(t-shot[0])/GROW_SECONDS)) if growth and shot[0] in STARTS else None
            key=(shot,opacity,grow_progress)
            if previous is not None and key==previous[0] and data==previous[1]:
                enc.stdin.write(previous_rgb); cached+=1
                if f in capture: Image.fromarray(previous_canvas).save(out/f'frame_{f:04}.png')
                continue
            canvas=layers[shot].copy()
            # Optical glow derives only from native foreground; never estimate background from compressed RGB.
            alpha=band[:,:,3]
            if downsample:
                a=alpha[:,:,None].astype(np.float32)/255
                foreground=band[:,:,:3]
            elif alpha_mode=='straight':
                a=alpha[:,:,None].astype(np.float32)/255
                foreground=np.rint(band[:,:,:3]*a).astype(np.uint8)
            else:
                foreground=cv2.bitwise_and(band[:,:,:3],band[:,:,:3],mask=alpha)
            small=cv2.resize(foreground,(135,95),interpolation=cv2.INTER_AREA)
            glow=cv2.resize(cv2.GaussianBlur(small,(0,0),1.8),(w,bottom-top),interpolation=cv2.INTER_LINEAR)
            base=cv2.addWeighted(canvas[top:bottom],1.,glow,.70 if mobile_layout else .55,0)
            if downsample or alpha_mode=='straight':
                base=np.clip(base*(1-a)+foreground,0,255).astype(np.uint8)
            else:
                cv2.copyTo(foreground,alpha,base)
            canvas[top:bottom]=base
            if shot[3]>=0:
                idx=shot[3]; mask=masks[idx]; eh,ew=mask.shape; x=cx-ew//2; y=round((192 if mobile_layout else 211)*k)+(round((83 if mobile_layout else 57)*k)-eh)//2
                assert x>=43*k and x+ew<=432*k and y+eh<top
                a=mask[:,:,None]*opacity; roi=canvas[y:y+eh,x:x+ew]
                roi[:]=(roi*(1-a)+np.array([246,239,220])*a).astype(np.uint8)
            if grow_progress is not None and grow_progress<1:
                # Display time progress separately from mathematical extrusion (smoothstep).
                x1,x2,y=round(145*k),round(331*k),round(661*k)
                cv2.line(canvas,(x1,y),(x2,y),(45,64,83),max(1,round(2*k)),cv2.LINE_AA)
                cv2.line(canvas,(x1,y),(round(x1+(x2-x1)*grow_progress),y),(242,183,92),max(1,round(2*k)),cv2.LINE_AA)
            if f in capture: Image.fromarray(canvas).save(out/f'frame_{f:04}.png')
            previous=(key,data); previous_canvas=canvas; previous_rgb=(encode_rgb709(canvas) if rec709 else canvas).tobytes(); enc.stdin.write(previous_rgb)
            if local%120==0: print(f'{local}/{total}',flush=True)
        assert not dec.stdout.read(1)
    finally:
        dec.stdout.close(); enc.stdin.close(); codes=[dec.wait(),enc.wait()]
        if any(codes): raise RuntimeError(f'codec failure {codes}')
    info=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_streams','-show_format','-of','json',str(target)]))
    v=next(x for x in info['streams'] if x['codec_type']=='video'); a=next(x for x in info['streams'] if x['codec_type']=='audio')
    assert (v['width'],v['height'],v['r_frame_rate'],int(v['nb_frames']))==(w,h,f'{fps}/1',total)
    if rec709: assert_metadata(v)
    assert a['sample_rate']=='48000' and a['channels']==2 and abs(float(a['duration'])-(last-first))<.05
    assert abs(float(info['format']['duration'])-(last-first))<.05
    assert digest(source)==report['geometry_sha256'], 'source changed during decode'
    result={'status':'PREVIEW_ONLY','geometry_sha256':digest(source),'manim_zip_sha256':digest(archive),'formula_assets':records,'output_sha256':digest(target),'frames':total,'source_interval':interval,'width':w,'height':h,'fps':fps,'geometry':report.get('geometry_backend','native RGBA VTK + real Sculta GLB'),'alpha_mode':alpha_mode,'formula':'Manim SVG rasterized and faded locally; not Manim video','score':'original synthesized PCM','mobile_layout':mobile_layout,'coordinate_growth':growth,'growth_seconds':GROW_SECONDS if growth else None,'cached_identical_frames':cached,'text_boxes':text_boxes,'formula_display_sizes':[list(m.shape[::-1]) for m in masks],'transport_crop':[0,st,sw,sb],'staged_source':stage_source,'source_width':sw,'source_height':sh,'downsample_premultiplied':downsample,'color_pipeline':'display-referred sRGB to BT709 limited via explicit transfer LUT and matrix' if rec709 else 'legacy' }
    pending=out/'composite.pending.json'; pending.write_text(json.dumps(result,indent=2,ensure_ascii=False)+'\n')
    target.replace(out/'preview.mp4'); pending.replace(out/'composite.json'); print(result,flush=True)


def render(folder, archive, out, mobile_layout=False, stage_source=False, delivery_width=None, rec709=False):
    folder=Path(folder); out=Path(out); out.mkdir(parents=True,exist_ok=True)
    try:
        if stage_source:
            with tempfile.TemporaryDirectory(prefix='ep001-geometry-') as d:
                local=Path(d); shutil.copyfile(folder/'report.json',local/'report.json'); shutil.copyfile(folder/'geometry.mkv',local/'geometry.mkv')
                _render(local,archive,out,mobile_layout,True,delivery_width,rec709)
        else: _render(folder,archive,out,mobile_layout,False,delivery_width,rec709)
    finally:
        (out/'preview.pending.mp4').unlink(missing_ok=True)
        (out/'composite.pending.json').unlink(missing_ok=True)


if __name__=='__main__':
    p=argparse.ArgumentParser(); p.add_argument('--geometry',required=True); p.add_argument('--manim-zip',required=True); p.add_argument('--out',required=True)
    p.add_argument('--mobile-layout',action='store_true'); p.add_argument('--stage-source',action='store_true')
    p.add_argument('--delivery-width',type=int,choices=[1080]); p.add_argument('--rec709',action='store_true')
    a=p.parse_args(); render(a.geometry,a.manim_zip,a.out,a.mobile_layout,a.stage_source,a.delivery_width,a.rec709)
