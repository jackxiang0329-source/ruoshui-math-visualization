"""EP008 full-length sampled Hopf fibers; engineering preview."""
import hashlib,json,subprocess,time
from pathlib import Path
import numpy as np
import vtk
from vtk.util.numpy_support import vtk_to_numpy
from PIL import Image,ImageDraw,ImageFont
from engine.hopf import verify
from engine.lorenz_preview import set_path,tube
from engine.vtk_preview import actor
from engine.latex import compile_formula
from engine.score import make_score

W,H,FPS=540,960,30
FONT='/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc'
SHOTS=[(0,3,9,4,'每个圆环都与其他圆环相扣','抽样纤维 · 三维立体投影'),(3,9,0,0,'从三维球面出发','蓝球示意目标空间 S²'),(9,15,0,1,'把四维坐标映射到球面','九个采样点 · 九条纤维'),(15,21,1,2,'同一纤维上的点映射相同','沿复相位转动 · 映射不变'),(21,27,2,3,'让四维圆进入三维画面','远离投影极点 · 不伪造闭合'),(27,34,5,4,'不同纤维彼此不交','两两链接 · 采样示意'),(34,42,9,4,'所有展示的圆都相互链接','36组链接数数值积分检验'),(42,45,9,4,'四维空间的隐藏结构','霍普夫纤维化')]


def main():
    start=time.monotonic(); curves,base,math=verify(); out=Path('renders/EP008_hopf'); out.mkdir(parents=True,exist_ok=True); (out/'report.json').unlink(missing_ok=True)
    np.savez_compressed(out/'fibers.npz',curves=curves,base=base)
    eqs=[]
    for i,s in enumerate(Path('episodes/EP008/formulas.tex').read_text().splitlines()):
        eq=compile_formula(s,out/f'F{i+1:02}.png'); k=min(368/eq.width,91/eq.height); eqs.append(eq.resize((max(1,round(eq.width*k)),max(1,round(eq.height*k))),Image.Resampling.LANCZOS))
    yy,xx=np.mgrid[:H,:W]; glow=np.exp(-(((xx-238)/215)**2+((yy-470)/300)**2))
    bg=Image.fromarray(np.stack([5+glow*12,10+glow*18,23+glow*38],-1).astype(np.uint8)).convert('RGBA')
    layers=[]
    for s in SHOTS:
        layer=Image.new('RGBA',(W,H)); d=ImageDraw.Draw(layer)
        for txt,y,size,color in [('MATHEMATICAL WONDERS / 008',122,13,(154,184,207)),(s[4],153,25,(246,242,229)),(s[5],688,17,(219,232,244)),('三千弱水杂谈',729,16,(176,195,216))]:
            d.text((238,y),txt,font=ImageFont.truetype(FONT,size),anchor='mt',fill=color)
        eq=eqs[s[3]]; layer.alpha_composite(eq,(238-eq.width//2,195)); box=layer.getbbox(); assert box[0]>=43 and box[2]<=432 and box[1]>=115 and box[3]<=748,box
        layers.append(Image.alpha_composite(bg,layer))
    r=vtk.vtkRenderer(); r.SetBackground(0,0,0); r.SetBackgroundAlpha(0); r.AutomaticLightCreationOff()
    win=vtk.vtkRenderWindow(); win.SetOffScreenRendering(1); win.SetAlphaBitPlanes(1); win.SetMultiSamples(0); win.SetSize(W,H); win.AddRenderer(r)
    palette=[(.07,.8,1.),(1.,.56,.13),(.64,.32,1.)]; rings=[]; markers=[]; base_nodes=[]
    for i,c in enumerate(curves):
        p=vtk.vtkPolyData(); set_path(p,np.vstack([c,c[0]])); obj=tube(p,palette[i%3],.028); r.AddActor(obj); rings.append(obj)
        sphere=vtk.vtkSphereSource(); sphere.SetRadius(.055); sphere.SetThetaResolution(18); sphere.SetPhiResolution(12); mark=actor(sphere,palette[i%3],.1); r.AddActor(mark); markers.append(mark)
        b=actor(sphere,palette[i%3],.1); b.SetPosition(*(base[i]*1.04)); r.AddActor(b); base_nodes.append(b)
    sphere=vtk.vtkSphereSource(); sphere.SetRadius(1); sphere.SetThetaResolution(64); sphere.SetPhiResolution(32); base_sphere=actor(sphere,(.06,.19,.32),.05); r.AddActor(base_sphere)
    for pos,col,power in [((4,-5,7),(.78,.9,1),2.),((-5,3,2),(.55,.35,1),1.5),((2,4,-3),(1.,.66,.3),1.2)]:
        light=vtk.vtkLight(); light.SetLightTypeToSceneLight(); light.SetPosition(*pos); light.SetFocalPoint(0,0,0); light.SetColor(*col); light.SetIntensity(power); r.AddLight(light)
    cam=r.GetActiveCamera(); cam.ParallelProjectionOn(); cam.SetWindowCenter(.12,0)
    grab=vtk.vtkWindowToImageFilter(); grab.SetInput(win); grab.SetInputBufferTypeToRGBA(); grab.ReadFrontBufferOff()
    score=make_score(out/'score.wav'); target=out/'preview.mp4'
    enc=subprocess.Popen(['ffmpeg','-y','-v','error','-f','rawvideo','-pix_fmt','rgba','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-i',str(score),'-c:v','libx264','-threads','2','-preset','fast','-crf','18','-pix_fmt','yuv420p','-af','volume=10.4dB','-c:a','aac','-b:a','192k','-movflags','+faststart',str(target)],stdin=subprocess.PIPE)
    bounds=[]
    try:
        for f in range(45*FPS):
            t=f/FPS; j=next(i for i,s in enumerate(SHOTS) if s[0]<=t<s[1]); s=SHOTS[j]; count=s[2]; angle=.65+.42*np.sin(2*np.pi*t/45); back=np.array([np.cos(angle),np.sin(angle),.6]); back/=np.linalg.norm(back); right=np.cross([0.,0.,1.],back); right/=np.linalg.norm(right); up=np.cross(back,right)
            for i in range(len(curves)):
                rings[i].SetVisibility(i<count); markers[i].SetVisibility(i<count); base_nodes[i].SetVisibility(count==0 and (j==2 or i==0)); markers[i].SetPosition(*curves[i,int(t*64)%256])
            base_sphere.SetVisibility(count==0)
            pts=curves[:count].reshape(-1,3) if count else np.array([[a,b,c] for a in (-1.1,1.1) for b in (-1.1,1.1) for c in (-1.1,1.1)])
            x,y=pts@right,pts@up; focal=(x.max()+x.min())/2*right+(y.max()+y.min())/2*up
            scale=max(((x.max()-x.min())/2+.09)/(W/H*.64),((y.max()-y.min())/2+.09)/.33)
            cam.SetFocalPoint(*focal); cam.SetPosition(*(focal+12*back)); cam.SetViewUp(*up); cam.SetParallelScale(scale); r.ResetCameraClippingRange(); win.Render(); grab.Modified(); grab.Update()
            rgba=vtk_to_numpy(grab.GetOutput().GetPointData().GetScalars()).reshape(H,W,4)[::-1].copy(); ys,xs=np.where(rgba[:,:,3]>0); assert len(xs)
            box=[int(xs.min()),int(xs.max()),int(ys.min()),int(ys.max())]; assert box[0]>=43 and box[1]<=432 and box[2]>=290 and box[3]<=660,(f,box); bounds.append(box)
            im=Image.alpha_composite(layers[j],Image.fromarray(rgba))
            if f in [round((s[0]+.7)*FPS) for s in SHOTS]+[1349]: im.save(out/f'frame_{f:04}.png')
            enc.stdin.write(im.tobytes())
            if f%300==0: print(f'{f}/1350',flush=True)
    finally:
        enc.stdin.close(); code=enc.wait(); win.Finalize()
        if code: raise RuntimeError('encoder failed')
    report={'status':'PREVIEW_ONLY','frames':len(bounds),'width':W,'height':H,'fps':FPS,'duration':45,'math':math,'alpha_bounds_min':np.min(bounds,0).tolist(),'alpha_bounds_max':np.max(bounds,0).tolist(),'sha256':hashlib.sha256(target.read_bytes()).hexdigest(),'fibers_sha256':hashlib.sha256((out/'fibers.npz').read_bytes()).hexdigest(),'elapsed_seconds':round(time.monotonic()-start,2)}
    (out/'report.json').write_text(json.dumps(report,indent=2)+'\n'); print(report,flush=True)

if __name__=='__main__': main()
