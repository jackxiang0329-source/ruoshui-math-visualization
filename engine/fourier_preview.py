"""EP050: planar Fourier epicycles in a 3D VTK scene, full engineering preview."""
import hashlib,json,subprocess,time
from pathlib import Path
import numpy as np
import vtk
from vtk.util.numpy_support import numpy_to_vtk,vtk_to_numpy
from PIL import Image,ImageDraw,ImageFont
from engine.fourier import verify,reconstruct
from engine.latex import compile_formula
from engine.score import make_score
from engine.vtk_preview import actor

W,H,FPS=540,960,30
FONT='/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc'
SHOTS=[(0,3,64,2,'旋转的圆，画出一只水獭','原创闭合轮廓 · 64个旋转项'),(3,8,1,0,'先从一个旋转向量开始','一个非零频率 · 加上常数项'),(8,14,5,1,'把轮廓分解为频率','离散系数 · 按幅值排序'),(14,22,20,2,'让二十个向量一起旋转','向量首尾相接 · 同一周期'),(22,37,64,2,'从圆环中重建水獭','64个非零频率 · 实际重构'),(37,42,64,3,'越多项，误差越小','原始轮廓与有限和对照'),(42,45,64,3,'数学可以画出形状','三千弱水杂谈 · 傅里叶级数')]


def set_lines(poly,curves):
    lengths=[len(c) for c in curves]; xyz=np.concatenate(curves) if lengths else np.empty((0,3))
    p=vtk.vtkPoints(); p.SetData(numpy_to_vtk(np.ascontiguousarray(xyz),deep=True)); lines=vtk.vtkCellArray(); offset=0
    for n in lengths:
        if n>1:
            lines.InsertNextCell(n)
            for i in range(n): lines.InsertCellPoint(offset+i)
        offset+=n
    poly.SetPoints(p); poly.SetLines(lines); poly.Modified()


def xyz(z): return np.column_stack((np.real(z),np.imag(z),np.zeros(len(z))))


def line_actor(poly,color,width):
    mapper=vtk.vtkPolyDataMapper(); mapper.SetInputData(poly); obj=vtk.vtkActor(); obj.SetMapper(mapper)
    p=obj.GetProperty(); p.SetColor(*color); p.SetLineWidth(width); p.LightingOff(); return obj


def main():
    start=time.monotonic(); z,center,k,c,math=verify(); out=Path('renders/EP050_fourier'); out.mkdir(parents=True,exist_ok=True); (out/'report.json').unlink(missing_ok=True)
    np.savez_compressed(out/'coefficients.npz',outline=z,center=center,frequencies=k,coefficients=c)
    eqs=[]
    for i,s in enumerate(Path('episodes/EP050/formulas.tex').read_text().splitlines()):
        eq=compile_formula(s,out/f'F{i+1:02}.png'); scale=min(368/eq.width,68/eq.height); eqs.append(eq.resize((round(eq.width*scale),round(eq.height*scale)),Image.Resampling.LANCZOS))
    yy,xx=np.mgrid[:H,:W]; glow=np.exp(-(((xx-238)/205)**2+((yy-470)/300)**2)); bg=Image.fromarray(np.stack([6+glow*12,11+glow*22,23+glow*36],-1).astype(np.uint8)).convert('RGBA')
    layers=[]
    for s in SHOTS:
        layer=Image.new('RGBA',(W,H)); d=ImageDraw.Draw(layer)
        for text,y,size,col in [('MATHEMATICAL WONDERS / 050',122,13,(149,181,202)),(s[4],151,25,(246,242,229)),(s[5],684,17,(219,231,243)),('三千弱水杂谈',729,16,(177,197,215))]:
            d.text((238,y),text,font=ImageFont.truetype(FONT,size),anchor='mt',fill=col)
        eq=eqs[s[3]]; layer.alpha_composite(eq,(238-eq.width//2,207)); box=layer.getbbox(); assert box[0]>=43 and box[2]<=432 and box[1]>=115 and box[3]<=748,box
        layers.append(Image.alpha_composite(bg,layer))
    r=vtk.vtkRenderer(); r.SetBackground(0,0,0); r.SetBackgroundAlpha(0); win=vtk.vtkRenderWindow(); win.SetOffScreenRendering(1); win.SetAlphaBitPlanes(1); win.SetMultiSamples(0); win.SetSize(W,H); win.AddRenderer(r)
    polys=[vtk.vtkPolyData() for _ in range(4)]
    for p,col,width in zip(polys,[(.22,.38,.54),(.19,.69,.89),(1.,.65,.23),(.4,1.,.79)],[1.,1.5,2.,3.]): r.AddActor(line_actor(p,col,width))
    sph=vtk.vtkSphereSource(); sph.SetRadius(.045); sph.SetThetaResolution(16); sph.SetPhiResolution(12); tip=actor(sph,(1.,.8,.32),.05); r.AddActor(tip)
    cam=r.GetActiveCamera(); cam.ParallelProjectionOn(); cam.SetWindowCenter(.12,0)
    grab=vtk.vtkWindowToImageFilter(); grab.SetInput(win); grab.SetInputBufferTypeToRGBA(); grab.ReadFrontBufferOff()
    circle=np.exp(2j*np.pi*np.linspace(0,1,65)); tt=np.linspace(0,1,1025); recon={m:reconstruct(tt,center,k,c,m) for m in math['terms']}
    # Conservative fixed bound for every epicycle point: triangle inequality.
    radius=float(np.sum(np.abs(c[:64])))+.10
    score=make_score(out/'score.wav'); target=out/'preview.mp4'
    enc=subprocess.Popen(['ffmpeg','-y','-v','error','-f','rawvideo','-pix_fmt','rgba','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-i',str(score),'-c:v','libx264','-threads','2','-preset','fast','-crf','18','-pix_fmt','yuv420p','-af','volume=10.4dB','-c:a','aac','-b:a','192k','-movflags','+faststart',str(target)],stdin=subprocess.PIPE)
    bounds=[]
    try:
        for f in range(45*FPS):
            t=f/FPS; j=next(i for i,s in enumerate(SHOTS) if s[0]<=t<s[1]); s=SHOTS[j]; m=s[2]; u=(t-s[0])/(s[1]-s[0]); phase=u if j<5 else 1.; terms=c[:m]*np.exp(2j*np.pi*k[:m]*phase); chain=np.r_[center,center+np.cumsum(terms)]
            set_lines(polys[0],[xyz(np.r_[z,z[0]])] if j in (0,5) else [])
            set_lines(polys[1],[xyz(chain[i]+abs(terms[i])*circle) for i in range(m)] if j<5 else [])
            set_lines(polys[2],[xyz(chain)] if j<5 else [])
            set_lines(polys[3],[xyz(recon[m][:1025 if j==0 else max(2,int(phase*1024)+1)])]); tip.SetPosition(chain[-1].real,chain[-1].imag,0); tip.SetVisibility(j<5)
            tilt=.10+.10*np.sin(2*np.pi*t/45); focal=np.array([center.real,center.imag,0.]); cam.SetFocalPoint(*focal); cam.SetPosition(*(focal+np.array([0.,-12*np.sin(tilt),12*np.cos(tilt)]))); cam.SetViewUp(0,1,0); cam.SetParallelScale(radius/(W/H*.90))
            r.ResetCameraClippingRange(); win.Render(); grab.Modified(); grab.Update()
            rgba=vtk_to_numpy(grab.GetOutput().GetPointData().GetScalars()).reshape(H,W,4)[::-1].copy(); ys,xs=np.where(rgba[:,:,3]>0); assert len(xs)
            box=[int(xs.min()),int(xs.max()),int(ys.min()),int(ys.max())]; assert box[0]>=43 and box[1]<=432 and box[2]>=278 and box[3]<=655,(f,box); bounds.append(box)
            im=Image.alpha_composite(layers[j],Image.fromarray(rgba)); d=ImageDraw.Draw(im); err=math['rms_errors'][math['terms'].index(m)]
            d.text((238,650),f'{m:02d} terms   RMS = {err:.5f}',font=ImageFont.truetype(FONT,15),anchor='mt',fill=(202,232,219))
            if f in [round((s[0]+.7)*FPS) for s in SHOTS]+[89,239,419,659,1109,1349]: im.save(out/f'frame_{f:04}.png')
            enc.stdin.write(im.tobytes())
            if f%300==0: print(f'{f}/1350',flush=True)
    finally:
        enc.stdin.close(); code=enc.wait(); win.Finalize()
        if code: raise RuntimeError('encoder failed')
    report={'status':'PREVIEW_ONLY','frames':len(bounds),'width':W,'height':H,'fps':FPS,'duration':45,'math':math,'alpha_bounds_min':np.min(bounds,0).tolist(),'alpha_bounds_max':np.max(bounds,0).tolist(),'sha256':hashlib.sha256(target.read_bytes()).hexdigest(),'coefficients_sha256':hashlib.sha256((out/'coefficients.npz').read_bytes()).hexdigest(),'elapsed_seconds':round(time.monotonic()-start,2)}
    (out/'report.json').write_text(json.dumps(report,indent=2)+'\n'); print(report,flush=True)

if __name__=='__main__': main()
