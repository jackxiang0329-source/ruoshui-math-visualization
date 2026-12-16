"""EP021 native-resolution segmented 3D preview; finite-time numerical illustration."""
import argparse,hashlib,json,subprocess,time
from pathlib import Path
import numpy as np
import vtk
from vtk.util.numpy_support import vtk_to_numpy
from PIL import Image,ImageDraw,ImageFont
from engine.lorenz import verify,DT,T
from engine.latex import compile_formula
from engine.score import make_score
from engine.vtk_preview import actor,set_path,tube,transparent_scene
from engine.color_pipeline import encode_rgb709,MATRIX_FILTER,COLOR_ARGS,assert_metadata

FONT='/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc'
SHOTS=[(0,3,19,23,2,'微小差异，巨大分离','两条轨迹 · 初值相差十万分之一'),(3,9,0,4,0,'确定的三条方程','同一规则 · 两组初值'),(9,15,4,10,1,'吸引子的双翼','经典参数 · RK4 数值轨迹'),(15,33,10,28,2,'微扰如何被放大','模型时间与画面时间不同'),(33,42,28,35,2,'确定性不等于可预测','距离曲线 · 非李雅普诺夫指数'),(42,45,35,35,2,'混沌中的秩序','有限时间数值示意')]


def digest(path):
    with Path(path).open('rb') as f: return hashlib.file_digest(f,'sha256').hexdigest()


def render(width=540,fps=30,out='renders/EP021_lorenz',first=0,last=45):
    if width not in (540,720,1080,2160) or fps not in (30,60): raise ValueError('unsupported native specification')
    if not 0<=first<last<=45 or any(round(t*fps)!=t*fps for t in (first,last)): raise ValueError('invalid frame interval')
    start=time.monotonic(); W,H,FPS=width,width*16//9,fps; k=W/540; total=round((last-first)*FPS)
    def px(x): return round(x*k)
    def font(s): return ImageFont.truetype(FONT,px(s),index=2)
    paths,dist,math=verify(); out=Path(out); out.mkdir(parents=True,exist_ok=True); (out/'report.json').unlink(missing_ok=True)
    np.savez_compressed(out/'trajectory.npz',t=np.arange(len(paths))*DT,paths=paths,distance=dist)
    eqs=[]; formulas=[]
    for i,s in enumerate(Path('episodes/EP021/formulas.tex').read_text().splitlines()):
        path=out/f'F{i+1:02}.png'; display=s
        if i==2: display=r'\begin{gathered}'+s.replace(r',\qquad',r'\\')+r'\end{gathered}'
        eq=compile_formula(display,path); scale=min(368*k/eq.width,83*k/eq.height)
        eqs.append(eq.resize((max(1,round(eq.width*scale)),max(1,round(eq.height*scale))),Image.Resampling.LANCZOS))
        formulas.append({'tex':s,'display_tex':display,'png_sha256':digest(path),'display_size':list(eqs[-1].size)})
    yy,xx=np.ogrid[:H,:W]; glow=np.exp(-(((xx-238*k)/(200*k))**2+((yy-454*k)/(310*k))**2)); bg=Image.fromarray(np.stack([5+glow*11,10+glow*20,21+glow*33],-1).astype(np.uint8)).convert('RGBA'); del yy,xx,glow
    layers=[]
    for shot in SHOTS:
        layer=Image.new('RGBA',(W,H)); d=ImageDraw.Draw(layer)
        for text,y,size,col in [('MATHEMATICAL WONDERS / 021',122,13,(151,182,204)),(shot[5],153,27,(244,243,231)),(shot[6],710,16,(214,230,240)),('三千弱水杂谈',735,15,(167,190,210))]:
            d.text((px(238),px(y)),text,font=font(size),anchor='mt',fill=col)
        eq=eqs[shot[4]]; layer.alpha_composite(eq,(px(238)-eq.width//2,px(200))); box=layer.getbbox(); assert box[0]>=43*k and box[2]<=432*k and box[1]>=115*k and box[3]<=758*k,box
        layers.append(Image.alpha_composite(bg,layer))
    r,win=transparent_scene(W,H)
    coords=(paths-np.array([0,0,25]))/8; colors=[(.09,.85,1.),(1.,.43,.12)]
    context=vtk.vtkPolyData(); set_path(context,coords[::3,0]); r.AddActor(tube(context,(.08,.23,.37),.022))
    markers=[]; trails=[]
    for i,col in enumerate(colors):
        sph=vtk.vtkSphereSource() if i==0 else vtk.vtkCubeSource()
        if i==0: sph.SetRadius(.12); sph.SetThetaResolution(16); sph.SetPhiResolution(12)
        else: sph.SetXLength(.19); sph.SetYLength(.19); sph.SetZLength(.19)
        obj=actor(sph,col,.1); r.AddActor(obj); markers.append(obj)
        poly=vtk.vtkPolyData(); trails.append(poly); r.AddActor(tube(poly,col,.047))
    for pos,col,power in [((4,-6,7),(.8,.9,1),1.8),((-5,4,3),(1,.7,.4),1.4)]:
        light=vtk.vtkLight(); light.SetLightTypeToSceneLight(); light.SetPosition(*pos); light.SetFocalPoint(0,0,0); light.SetColor(*col); light.SetIntensity(power); r.AddLight(light)
    cam=r.GetActiveCamera(); cam.ParallelProjectionOn(); cam.SetWindowCenter(.12,-.01)
    grab=vtk.vtkWindowToImageFilter(); grab.SetInput(win); grab.SetInputBufferTypeToRGBA(); grab.ReadFrontBufferOff()
    score=make_score(out/'score.wav'); target=out/'preview.mp4'; pending=out/'preview.pending.mp4'; pending.unlink(missing_ok=True)
    enc=subprocess.Popen(['ffmpeg','-y','-v','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-ss',str(first),'-t',str(last-first),'-i',str(score),'-filter_threads','1','-vf',MATRIX_FILTER,'-c:v','libx264','-threads','1' if W==2160 else '2','-preset','veryfast','-crf','18','-pix_fmt','yuv420p',*COLOR_ARGS,'-af','volume=10.4dB','-c:a','aac','-b:a','192k','-movflags','+faststart',str(pending)],stdin=subprocess.PIPE)
    bounds=[]; logs=np.log10(dist); lo=min(-6.,float(logs.min())); hi=2.; gx,gy,gw,gh=78,626,336,56
    graph=[(px(gx+gw*i/(len(logs)-1)),px(gy+gh*(hi-float(logs[i]))/(hi-lo))) for i in range(0,len(logs),10)]
    allp=coords.reshape(-1,3); capture=sorted({round(first*FPS),round(last*FPS)-1,*[round((s[0]+.7)*FPS) for s in SHOTS if first<=s[0]+.7<last]})
    try:
        try:
            for local in range(total):
                f=round(first*FPS)+local; t=f/FPS; j=next(i for i,s in enumerate(SHOTS) if s[0]<=t<s[1]); s=SHOTS[j]; u=(t-s[0])/(s[1]-s[0]); model=s[2]+(s[3]-s[2])*u; n=min(len(paths)-1,round(model/DT))
                for i in range(2):
                    markers[i].SetPosition(*coords[n,i]); set_path(trails[i],coords[max(0,n-400):n+1:2,i])
                angle=.18*np.sin(2*np.pi*t/45); back=np.array([np.sin(angle),-np.cos(angle),.18]); back/=np.linalg.norm(back); right=np.cross([0.,0.,1.],back); right/=np.linalg.norm(right); up=np.cross(back,right)
                x,y=allp@right,allp@up; focal=(x.max()+x.min())/2*right+(y.max()+y.min())/2*up
                scale=max(((x.max()-x.min())/2+.17)/(W/H*.62),((y.max()-y.min())/2+.17)/.28)
                cam.SetFocalPoint(*focal); cam.SetPosition(*(focal+12*back)); cam.SetViewUp(*up); cam.SetParallelScale(scale); r.ResetCameraClippingRange(); win.Render(); grab.Modified(); grab.Update()
                rgba=vtk_to_numpy(grab.GetOutput().GetPointData().GetScalars()).reshape(H,W,4)[::-1].copy(); ys,xs=np.where(rgba[:,:,3]>0); assert len(xs)
                box=[int(xs.min()),int(xs.max()),int(ys.min()),int(ys.max())]; assert box[0]>=43*k and box[1]<=432*k and box[2]>=284*k and box[3]<620*k,(f,box); bounds.append(box)
                im=Image.alpha_composite(layers[j],Image.fromarray(rgba)); d=ImageDraw.Draw(im)
                d.text((px(gx),px(604)),f't = {n*DT:05.2f}    log10 distance',font=font(12),fill=(193,212,226))
                d.rectangle((px(gx),px(gy),px(gx+gw),px(gy+gh)),outline=(73,101,126),width=px(1)); d.line(graph,fill=(135,178,202),width=px(1))
                for tick in (-5,0):
                    y=px(gy+gh*(hi-tick)/(hi-lo)); d.line((px(gx-3),y,px(gx),y),fill=(135,178,202),width=px(1)); d.text((px(gx-6),y),str(tick),font=font(11),anchor='rm',fill=(193,212,226))
                pos=px(gx+gw*n*DT/T); d.line((pos,px(gy),pos,px(gy+gh)),fill=(255,200,112),width=px(2))
                d.text((px(gx),px(688)),'青圆：轨迹1    金方：轨迹2',font=font(12),fill=(195,220,230))
                if f in capture: im.save(out/f'frame_{f:04}.png')
                enc.stdin.write(encode_rgb709(np.asarray(im.convert('RGB'))).tobytes())
                if local%30==0: print(f'{local}/{total}',flush=True)
        finally:
            enc.stdin.close(); code=enc.wait(); win.Finalize()
            if code: raise RuntimeError('encoder failed')
        info=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_streams','-show_format','-of','json',str(pending)])); v=next(s for s in info['streams'] if s['codec_type']=='video'); a=next(s for s in info['streams'] if s['codec_type']=='audio')
        assert (v['width'],v['height'],v['r_frame_rate'],int(v['nb_frames']))==(W,H,f'{FPS}/1',total)
        assert abs(float(a['duration'])-(last-first))<.05 and abs(float(info['format']['duration'])-(last-first))<.05
        metadata=assert_metadata(v); pending.replace(target)
    finally: pending.unlink(missing_ok=True)
    report={'status':'PREVIEW_ONLY','frames':len(bounds),'width':W,'height':H,'fps':FPS,'duration':last-first,'source_interval':[first,last],'math':math,'formulas':formulas,'reference_frames':capture,'color_metadata':metadata,'alpha_bounds_min':np.min(bounds,0).tolist(),'alpha_bounds_max':np.max(bounds,0).tolist(),'sha256':digest(target),'trajectory_sha256':digest(out/'trajectory.npz'),'elapsed_seconds':round(time.monotonic()-start,2)}
    (out/'report.json').write_text(json.dumps(report,indent=2)+'\n'); print(report,flush=True)


if __name__=='__main__':
    p=argparse.ArgumentParser(); p.add_argument('--width',type=int,choices=[540,720,1080,2160],default=540); p.add_argument('--fps',type=int,choices=[30,60],default=30); p.add_argument('--out',default='renders/EP021_lorenz'); p.add_argument('--start',type=float,default=0); p.add_argument('--end',type=float,default=45); a=p.parse_args(); render(a.width,a.fps,a.out,a.start,a.end)
