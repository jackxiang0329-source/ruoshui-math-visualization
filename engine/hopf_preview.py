"""EP008 native-resolution Hopf fiber preview with shared color delivery."""
import argparse,hashlib,json,subprocess,time
from pathlib import Path
import numpy as np
import vtk
from vtk.util.numpy_support import vtk_to_numpy
from PIL import Image,ImageDraw,ImageFont
from engine.hopf import verify,BASES,hopf,project
from engine.vtk_preview import actor,set_path,tube,transparent_scene
from engine.latex import compile_formula
from engine.score import make_score
from engine.color_pipeline import encode_rgb709,MATRIX_FILTER,COLOR_ARGS,assert_metadata
from engine.sculta_asset import load_node

FONT='/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc'
SHOTS=[(0,3,9,4,'每个圆环都与其他圆环相扣','抽样纤维 · 三维立体投影'),(3,9,0,0,'四维单位球面 S³','蓝球示意目标空间 S²'),(9,15,0,1,'把四维坐标映射到球面','九个采样点 · 九条纤维'),(15,21,1,2,'同一纤维上的点映射相同','沿复相位转动 · 映射不变'),(21,27,2,3,'让四维圆进入三维画面','远离投影极点 · 不伪造闭合'),(27,34,5,4,'不同纤维彼此不交','两两链接 · 采样示意'),(34,42,9,4,'所有展示的圆都相互链接','36组链接数数值积分检验'),(42,45,9,4,'四维空间的隐藏结构','霍普夫纤维化')]


def digest(path):
    with Path(path).open('rb') as f: return hashlib.file_digest(f,'sha256').hexdigest()


def markers_at(t):
    theta,phi=BASES.T; phase=2*np.pi*t/4
    z=np.column_stack((np.cos(theta/2)*np.exp(1j*(phase+phi)),np.sin(theta/2)*np.exp(1j*phase)))
    return z,project(z)


def render(width,fps,out,glb=None,first=0,last=45):
    if not 0<=first<last<=45 or any(round(t*fps)!=t*fps for t in (first,last)): raise ValueError("invalid frame interval")
    start=time.monotonic(); W,H,FPS=width,width*16//9,fps; k=W/540; total=round((last-first)*FPS)
    curves,base,math=verify(); out=Path(out); out.mkdir(parents=True,exist_ok=True)
    pending=out/'preview.pending.mp4'; pending.unlink(missing_ok=True); (out/'report.json').unlink(missing_ok=True)
    np.savez_compressed(out/'fibers.npz',curves=curves,base=base)
    eqs=[]; formulas=[]; text_boxes=[]
    for i,s in enumerate(Path('episodes/EP008/formulas.tex').read_text().splitlines()):
        path=out/f'F{i+1:02}.png'; display=s
        if i==0:
            left,right=s.split(':',1); display=r'\begin{gathered}'+left+':'+r'\\'+right+r'\end{gathered}'
        eq=compile_formula(display,path); scale=min(368*k/eq.width,91*k/eq.height)
        eq=eq.resize((max(1,round(eq.width*scale)),max(1,round(eq.height*scale))),Image.Resampling.LANCZOS); eqs.append(eq)
        formulas.append({'tex':s,'display_tex':display,'png_sha256':digest(path),'display_size':list(eq.size)})
    yy,xx=np.ogrid[:H,:W]; glow=np.exp(-(((xx-238*k)/(215*k))**2+((yy-470*k)/(300*k))**2))
    bg=Image.fromarray(np.stack([5+glow*12,10+glow*18,23+glow*38],-1).astype(np.uint8)).convert('RGBA'); del yy,xx,glow
    layers=[]
    for s in SHOTS:
        layer=Image.new('RGBA',(W,H)); d=ImageDraw.Draw(layer)
        for txt,y,size,color in [('MATHEMATICAL WONDERS / 008',122,13,(154,184,207)),(s[4],153,28,(246,242,229)),(s[5],688,21,(219,232,244)),('三千弱水杂谈',729,18,(176,195,216))]:
            pos=(round(238*k),round(y*k)); font=ImageFont.truetype(FONT,round(size*k)); box=d.textbbox(pos,txt,font=font,anchor='mt')
            while box[0]<43*k or box[2]>432*k:
                size-=1; font=ImageFont.truetype(FONT,round(size*k)); box=d.textbbox(pos,txt,font=font,anchor='mt')
            d.text(pos,txt,font=font,anchor='mt',fill=color); text_boxes.append(list(box))
        eq=eqs[s[3]]; layer.alpha_composite(eq,(round(238*k-eq.width/2),round(195*k))); box=layer.getbbox(); assert box[0]>=43*k and box[2]<=432*k and box[1]>=115*k and box[3]<=748*k,box
        layers.append(Image.alpha_composite(bg,layer))
    r,win=transparent_scene(W,H)
    palette=[(.07,.8,1.),(1.,.56,.13),(.64,.32,1.)]; rings=[]; markers=[]; base_nodes=[]
    asset=None
    if glb: sphere,asset=load_node(glb,radius=.055)
    else:
        sphere=vtk.vtkSphereSource(); sphere.SetRadius(.055); sphere.SetThetaResolution(24); sphere.SetPhiResolution(16)
    for i,c in enumerate(curves):
        p=vtk.vtkPolyData(); set_path(p,np.vstack([c,c[0]])); obj=tube(p,palette[i%3],.038); r.AddActor(obj); rings.append(obj)
        mark=actor(sphere,palette[i%3],.1); r.AddActor(mark); markers.append(mark)
        b=actor(sphere,palette[i%3],.1); b.SetPosition(*(base[i]*1.04)); r.AddActor(b); base_nodes.append(b)
    sphere=vtk.vtkSphereSource(); sphere.SetRadius(1); sphere.SetThetaResolution(64); sphere.SetPhiResolution(32); base_sphere=actor(sphere,(.06,.19,.32),.05); r.AddActor(base_sphere)
    for pos,col,power in [((4,-5,7),(.78,.9,1),2.),((-5,3,2),(.55,.35,1),1.5),((2,4,-3),(1.,.66,.3),1.2)]:
        light=vtk.vtkLight(); light.SetLightTypeToSceneLight(); light.SetPosition(*pos); light.SetFocalPoint(0,0,0); light.SetColor(*col); light.SetIntensity(power); r.AddLight(light)
    cam=r.GetActiveCamera(); cam.ParallelProjectionOn(); cam.SetWindowCenter(.12,0)
    grab=vtk.vtkWindowToImageFilter(); grab.SetInput(win); grab.SetInputBufferTypeToRGBA(); grab.ReadFrontBufferOff()
    score=make_score(out/'score.wav'); target=out/'preview.mp4'
    enc=subprocess.Popen(['ffmpeg','-y','-v','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-ss',str(first),'-t',str(last-first),'-i',str(score),'-filter_threads','1','-vf',MATRIX_FILTER,'-c:v','libx264','-threads','1' if W==2160 else '2','-preset','veryfast','-crf','18','-pix_fmt','yuv420p',*COLOR_ARGS,'-af','volume=10.4dB','-c:a','aac','-b:a','192k','-movflags','+faststart',str(pending)],stdin=subprocess.PIPE)
    bounds=[]; marker_error=0.; capture=[round((s[0]+.7)*FPS) for s in SHOTS if first<=s[0]+.7<last]+[round(last*FPS)-1]
    try:
        try:
            for local in range(total):
                f=round(first*FPS)+local; t=f/FPS; j=next(i for i,s in enumerate(SHOTS) if s[0]<=t<s[1]); s=SHOTS[j]; count=s[2]; angle=.65+.42*np.sin(2*np.pi*t/45); back=np.array([np.cos(angle),np.sin(angle),.6]); back/=np.linalg.norm(back); right=np.cross([0.,0.,1.],back); right/=np.linalg.norm(right); up=np.cross(back,right)
                z,points=markers_at(t); marker_error=max(marker_error,float(np.max(np.abs(hopf(z)-base))))
                assert marker_error<1e-12
                for i in range(len(curves)):
                    rings[i].SetVisibility(i<count); markers[i].SetVisibility(i<count); base_nodes[i].SetVisibility(count==0 and (j==2 or i==0)); markers[i].SetPosition(*points[i])
                base_sphere.SetVisibility(count==0)
                pts=curves[:count].reshape(-1,3) if count else np.array([[a,b,c] for a in (-1.1,1.1) for b in (-1.1,1.1) for c in (-1.1,1.1)])
                x,y=pts@right,pts@up; focal=(x.max()+x.min())/2*right+(y.max()+y.min())/2*up
                scale=max(((x.max()-x.min())/2+.09)/(W/H*.64),((y.max()-y.min())/2+.09)/.33)
                cam.SetFocalPoint(*focal); cam.SetPosition(*(focal+12*back)); cam.SetViewUp(*up); cam.SetParallelScale(scale); r.ResetCameraClippingRange(); win.Render(); grab.Modified(); grab.Update()
                rgba=vtk_to_numpy(grab.GetOutput().GetPointData().GetScalars()).reshape(H,W,4)[::-1].copy(); ys,xs=np.where(rgba[:,:,3]>0); assert len(xs)
                box=[int(xs.min()),int(xs.max()),int(ys.min()),int(ys.max())]; assert box[0]>=43*k and box[1]<=432*k and box[2]>=290*k and box[3]<=660*k,(f,box); bounds.append(box)
                im=Image.alpha_composite(layers[j],Image.fromarray(rgba)).convert('RGB')
                if f in capture: im.save(out/f'frame_{f:04}.png')
                enc.stdin.write(encode_rgb709(np.asarray(im)).tobytes())
                if f%300==0: print(f'{f}/{total}',flush=True)
        finally:
            enc.stdin.close(); code=enc.wait(); win.Finalize()
            if code: raise RuntimeError('encoder failed')
        info=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_streams','-show_format','-of','json',str(pending)])); v=next(s for s in info['streams'] if s['codec_type']=='video'); a=next(s for s in info['streams'] if s['codec_type']=='audio')
        assert (v['width'],v['height'],v['r_frame_rate'],int(v['nb_frames']))==(W,H,f'{FPS}/1',total)
        assert abs(float(a['duration'])-(last-first))<.05 and abs(float(info['format']['duration'])-(last-first))<.05
        metadata=assert_metadata(v); pending.replace(target)
    finally: pending.unlink(missing_ok=True)
    report={'status':'PREVIEW_ONLY','frames':len(bounds),'width':W,'height':H,'fps':FPS,'duration':last-first,'source_interval':[first,last],'math':math,'marker_map_error':marker_error,'node_asset':asset,'formulas':formulas,'text_boxes':text_boxes,'reference_frames':capture,'color_metadata':metadata,'alpha_bounds_min':np.min(bounds,0).tolist(),'alpha_bounds_max':np.max(bounds,0).tolist(),'sha256':digest(target),'fibers_sha256':digest(out/'fibers.npz'),'elapsed_seconds':round(time.monotonic()-start,2)}
    (out/'report.json').write_text(json.dumps(report,indent=2)+'\n'); print(report,flush=True)


if __name__=='__main__':
    p=argparse.ArgumentParser(); p.add_argument('--width',type=int,choices=[540,720,1080,2160],default=540); p.add_argument('--fps',type=int,choices=[30,60],default=30); p.add_argument('--out',default='renders/EP008_hopf'); p.add_argument('--glb',type=Path); p.add_argument('--start',type=float,default=0); p.add_argument('--end',type=float,default=45); a=p.parse_args(); render(a.width,a.fps,a.out,a.glb,a.start,a.end)
