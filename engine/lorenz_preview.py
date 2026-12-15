"""EP021 full-length 3D engineering preview; finite-time numerical illustration."""
import hashlib,json,subprocess,time
from pathlib import Path
import numpy as np
import vtk
from vtk.util.numpy_support import numpy_to_vtk,vtk_to_numpy
from PIL import Image,ImageDraw,ImageFont
from engine.lorenz import verify,DT,T
from engine.latex import compile_formula
from engine.score import make_score
from engine.vtk_preview import actor

W,H,FPS=540,960,30
FONT='/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc'
SHOTS=[(0,3,19,23,2,'微小差异，巨大分离','两条轨迹 · 初值相差十万分之一'),(3,9,0,4,0,'确定的三条方程','同一规则 · 两组初值'),(9,15,4,10,1,'吸引子的双翼','经典参数 · RK4 数值轨迹'),(15,33,10,28,2,'微扰如何被放大','模型时间与画面时间不同'),(33,42,28,35,2,'确定性不等于可预测','距离曲线 · 非李雅普诺夫指数'),(42,45,35,35,2,'混沌中的秩序','有限时间数值示意')]


def set_path(poly,points):
    p=vtk.vtkPoints(); p.SetData(numpy_to_vtk(np.ascontiguousarray(points),deep=True))
    line=vtk.vtkCellArray()
    if len(points)>1:
        line.InsertNextCell(len(points))
        for i in range(len(points)): line.InsertCellPoint(i)
    poly.SetPoints(p); poly.SetLines(line); poly.Modified()


def tube(poly,color,radius):
    source=vtk.vtkTubeFilter(); source.SetInputData(poly); source.SetRadius(radius); source.SetNumberOfSides(8); source.CappingOn()
    obj=actor(source,color,.1); obj.GetProperty().SetAmbient(.4); return obj


def main():
    start=time.monotonic(); paths,dist,math=verify(); out=Path('renders/EP021_lorenz'); out.mkdir(parents=True,exist_ok=True); (out/'report.json').unlink(missing_ok=True)
    np.savez_compressed(out/'trajectory.npz',t=np.arange(len(paths))*DT,paths=paths,distance=dist)
    eqs=[]
    for i,s in enumerate(Path('episodes/EP021/formulas.tex').read_text().splitlines()):
        eq=compile_formula(s,out/f'F{i+1:02}.png'); k=min(368/eq.width,83/eq.height); eqs.append(eq.resize((round(eq.width*k),round(eq.height*k)),Image.Resampling.LANCZOS))
    yy,xx=np.mgrid[:H,:W]; glow=np.exp(-(((xx-238)/200)**2+((yy-454)/310)**2)); bg=Image.fromarray(np.stack([5+glow*11,10+glow*20,21+glow*33],-1).astype(np.uint8)).convert('RGBA')
    layers=[]
    for shot in SHOTS:
        layer=Image.new('RGBA',(W,H)); d=ImageDraw.Draw(layer)
        for text,y,size,col in [('MATHEMATICAL WONDERS / 021',122,13,(151,182,204)),(shot[5],153,27,(244,243,231)),(shot[6],710,16,(214,230,240)),('三千弱水杂谈',735,15,(167,190,210))]:
            d.text((238,y),text,font=ImageFont.truetype(FONT,size),anchor='mt',fill=col)
        eq=eqs[shot[4]]; layer.alpha_composite(eq,(238-eq.width//2,200)); box=layer.getbbox(); assert box[0]>=43 and box[2]<=432 and box[1]>=115 and box[3]<=758,box
        layers.append(Image.alpha_composite(bg,layer))
    r=vtk.vtkRenderer(); r.SetBackground(0,0,0); r.SetBackgroundAlpha(0); r.AutomaticLightCreationOff()
    win=vtk.vtkRenderWindow(); win.SetOffScreenRendering(1); win.SetAlphaBitPlanes(1); win.SetMultiSamples(0); win.SetSize(W,H); win.AddRenderer(r)
    coords=(paths-np.array([0,0,25]))/8; colors=[(.09,.85,1.),(1.,.43,.12)]
    context=vtk.vtkPolyData(); set_path(context,coords[::3,0]); r.AddActor(tube(context,(.08,.23,.37),.022))
    markers=[]; trails=[]
    for col in colors:
        sph=vtk.vtkSphereSource(); sph.SetRadius(.12); sph.SetThetaResolution(16); sph.SetPhiResolution(12); obj=actor(sph,col,.1); r.AddActor(obj); markers.append(obj)
        poly=vtk.vtkPolyData(); trails.append(poly); r.AddActor(tube(poly,col,.047))
    for pos,col,power in [((4,-6,7),(.8,.9,1),1.8),((-5,4,3),(1,.7,.4),1.4)]:
        light=vtk.vtkLight(); light.SetLightTypeToSceneLight(); light.SetPosition(*pos); light.SetFocalPoint(0,0,0); light.SetColor(*col); light.SetIntensity(power); r.AddLight(light)
    cam=r.GetActiveCamera(); cam.ParallelProjectionOn(); cam.SetWindowCenter(.12,-.01)
    grab=vtk.vtkWindowToImageFilter(); grab.SetInput(win); grab.SetInputBufferTypeToRGBA(); grab.ReadFrontBufferOff()
    score=make_score(out/'score.wav'); target=out/'preview.mp4'
    enc=subprocess.Popen(['ffmpeg','-y','-v','error','-f','rawvideo','-pix_fmt','rgba','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-i',str(score),'-c:v','libx264','-threads','2','-preset','fast','-crf','18','-pix_fmt','yuv420p','-af','volume=10.4dB','-c:a','aac','-b:a','192k','-movflags','+faststart',str(target)],stdin=subprocess.PIPE)
    bounds=[]; logs=np.log10(dist); lo=min(-6.,float(logs.min())); hi=2.; gx,gy,gw,gh=62,626,352,62
    graph=[(gx+gw*i/(len(logs)-1),gy+gh*(hi-float(logs[i]))/(hi-lo)) for i in range(0,len(logs),10)]
    allp=coords.reshape(-1,3)
    try:
        for f in range(45*FPS):
            t=f/FPS; j=next(i for i,s in enumerate(SHOTS) if s[0]<=t<s[1]); s=SHOTS[j]; u=(t-s[0])/(s[1]-s[0]); model=s[2]+(s[3]-s[2])*u; n=min(len(paths)-1,round(model/DT))
            for i in range(2):
                markers[i].SetPosition(*coords[n,i]); set_path(trails[i],coords[max(0,n-400):n+1:2,i])
            angle=.18*np.sin(2*np.pi*t/45); back=np.array([np.sin(angle),-np.cos(angle),.18]); back/=np.linalg.norm(back); right=np.cross([0.,0.,1.],back); right/=np.linalg.norm(right); up=np.cross(back,right)
            x,y=allp@right,allp@up; focal=(x.max()+x.min())/2*right+(y.max()+y.min())/2*up
            scale=max(((x.max()-x.min())/2+.17)/(W/H*.62),((y.max()-y.min())/2+.17)/.28)
            cam.SetFocalPoint(*focal); cam.SetPosition(*(focal+12*back)); cam.SetViewUp(*up); cam.SetParallelScale(scale); r.ResetCameraClippingRange(); win.Render(); grab.Modified(); grab.Update()
            rgba=vtk_to_numpy(grab.GetOutput().GetPointData().GetScalars()).reshape(H,W,4)[::-1].copy(); ys,xs=np.where(rgba[:,:,3]>0); assert len(xs)
            box=[int(xs.min()),int(xs.max()),int(ys.min()),int(ys.max())]; assert box[0]>=43 and box[1]<=432 and box[2]>=284 and box[3]<620,(f,box); bounds.append(box)
            im=Image.alpha_composite(layers[j],Image.fromarray(rgba)); d=ImageDraw.Draw(im)
            d.text((gx,604),f't = {model:05.2f}    log10 distance',font=ImageFont.truetype(FONT,12),fill=(193,212,226))
            d.rectangle((gx,gy,gx+gw,gy+gh),outline=(73,101,126)); d.line(graph,fill=(135,178,202),width=1)
            px=gx+gw*model/T; d.line((px,gy,px,gy+gh),fill=(255,200,112),width=2)
            d.text((gx,690),'青：轨迹1    金：轨迹2',font=ImageFont.truetype(FONT,12),fill=(195,220,230))
            if f in [round((s[0]+.7)*FPS) for s in SHOTS]+[1349]: im.save(out/f'frame_{f:04}.png')
            enc.stdin.write(im.tobytes())
            if f%300==0: print(f'{f}/1350',flush=True)
    finally:
        enc.stdin.close(); code=enc.wait(); win.Finalize()
        if code: raise RuntimeError('encoder failed')
    report={'status':'PREVIEW_ONLY','frames':len(bounds),'width':W,'height':H,'fps':FPS,'duration':45,'math':math,'alpha_bounds_min':np.min(bounds,0).tolist(),'alpha_bounds_max':np.max(bounds,0).tolist(),'sha256':hashlib.sha256(target.read_bytes()).hexdigest(),'trajectory_sha256':hashlib.sha256((out/'trajectory.npz').read_bytes()).hexdigest(),'elapsed_seconds':round(time.monotonic()-start,2)}
    (out/'report.json').write_text(json.dumps(report,indent=2)+'\n'); print(report,flush=True)

if __name__=='__main__': main()
