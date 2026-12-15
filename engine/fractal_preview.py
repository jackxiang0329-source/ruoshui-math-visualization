"""EP011 sampled escape-time relief; not a three-dimensional Mandelbrot set."""
import hashlib,json,subprocess,time
from pathlib import Path
import numpy as np
import vtk
from vtk.util.numpy_support import numpy_to_vtk,numpy_to_vtkIdTypeArray,vtk_to_numpy
from PIL import Image,ImageDraw,ImageFont
from engine.fractal import field,selftest
from engine.latex import compile_formula
from engine.score import make_score

W,H,FPS=540,960,30
RES,LIMIT=193,256
SHOTS=[(-.55+0j,3.25,'一条公式，藏着无限宇宙','整体视图 · 有限迭代256次'),(-.743643887+.131825904j,.06,'潜入边界','高度编码逃逸时间（示意）'),(-.743643887+.131825904j,.008,'边界还能继续放大','未逃逸不等于已证明属于集合')]

def mesh(center,span):
    count,height=field(center,span,RES,LIMIT)
    x,y=np.meshgrid(np.linspace(-2,2,RES),np.linspace(-2,2,RES))
    xyz=np.column_stack((x.ravel(),y.ravel(),(.75*height).ravel()))
    i=np.arange(RES*RES).reshape(RES,RES); a=i[:-1,:-1].ravel(); b=i[:-1,1:].ravel(); c=i[1:,1:].ravel(); d=i[1:,:-1].ravel()
    tri=np.concatenate((np.column_stack((a,b,c)),np.column_stack((a,c,d))))
    pts=vtk.vtkPoints(); pts.SetData(numpy_to_vtk(xyz,deep=True))
    cells=vtk.vtkCellArray(); cells.SetData(numpy_to_vtkIdTypeArray(np.arange(0,3*(len(tri)+1),3,dtype=np.int64),deep=True),numpy_to_vtkIdTypeArray(tri.astype(np.int64).ravel(),deep=True))
    poly=vtk.vtkPolyData(); poly.SetPoints(pts); poly.SetPolys(cells)
    assert len(tri)==2*(RES-1)**2 and np.isfinite(xyz).all()
    t=height.ravel(); stops=[0,.28,.45,.62,.8,1]; palette=np.array([[5,16,33],[8,44,74],[16,111,140],[48,194,182],[248,191,90],[255,238,177]])
    rgb=np.stack([np.interp(t,stops,palette[:,k]) for k in range(3)],axis=1); rgb[count.ravel()==0]=[7,18,32]
    poly.GetPointData().SetScalars(numpy_to_vtk(rgb.astype(np.uint8),deep=True))
    normals=vtk.vtkPolyDataNormals(); normals.SetInputData(poly); normals.SplittingOff(); normals.ConsistencyOn(); normals.Update()
    mapper=vtk.vtkPolyDataMapper(); mapper.SetInputConnection(normals.GetOutputPort()); mapper.SetColorModeToDirectScalars()
    actor=vtk.vtkActor(); actor.SetMapper(mapper); prop=actor.GetProperty(); prop.SetInterpolationToPhong(); prop.SetAmbient(.55); prop.SetDiffuse(.6); prop.SetSpecular(.22); prop.SetSpecularPower(28)
    return actor,xyz,{'center':[center.real,center.imag],'span':span,'vertices':len(xyz),'triangles':len(tri),'escaped':int(np.count_nonzero(count)),'not_escaped_at_limit':int(np.count_nonzero(count==0))}

def main():
    start=time.monotonic(); selftest(); out=Path('renders/EP011_relief'); out.mkdir(parents=True,exist_ok=True); (out/'report.json').unlink(missing_ok=True)
    formulas=Path('episodes/EP011/formulas.tex').read_text().splitlines(); overlays=[]
    font='/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc'; yy,xx=np.mgrid[:H,:W]; glow=np.exp(-(((xx-238)/205)**2+((yy-468)/300)**2))
    bg=Image.fromarray(np.stack([5+glow*10,13+glow*23,22+glow*34],-1).astype(np.uint8)).convert('RGBA')
    for j,(_,_,title,subtitle) in enumerate(SHOTS):
        layer=Image.new('RGBA',(W,H)); d=ImageDraw.Draw(layer)
        for text,y,size,color in [('MATHEMATICAL WONDERS / 011',122,13,(145,185,196)),(title,153,27,(246,240,217)),(subtitle,678,17,(213,231,229)),('三千弱水杂谈',724,17,(168,192,202))]:
            d.text((238,y),text,font=ImageFont.truetype(font,size),anchor='mt',fill=color)
        eq=compile_formula(formulas[j],out/f'F{j+1:02}.png'); k=min(370/eq.width,63/eq.height); eq=eq.resize((max(1,round(eq.width*k)),max(1,round(eq.height*k))),Image.Resampling.LANCZOS)
        layer.alpha_composite(eq,(238-eq.width//2,211)); box=layer.getbbox(); assert box[0]>=43 and box[2]<=432 and box[1]>=115 and box[3]<=748,box
        overlays.append(Image.alpha_composite(bg,layer))
    r=vtk.vtkRenderer(); r.SetBackground(0,0,0); r.SetBackgroundAlpha(0); r.AutomaticLightCreationOff()
    win=vtk.vtkRenderWindow(); win.SetOffScreenRendering(1); win.SetAlphaBitPlanes(1); win.SetMultiSamples(0); win.SetSize(W,H); win.AddRenderer(r)
    for pos,color,power in [((-3,-4,8),(.85,.97,1),1.1),((4,1,5),(1,.81,.48),.7)]:
        light=vtk.vtkLight(); light.SetLightTypeToSceneLight(); light.SetPosition(*pos); light.SetFocalPoint(0,0,0); light.SetColor(*color); light.SetIntensity(power); r.AddLight(light)
    cam=r.GetActiveCamera(); cam.ParallelProjectionOn(); cam.SetWindowCenter(.12,.02)
    grab=vtk.vtkWindowToImageFilter(); grab.SetInput(win); grab.SetInputBufferTypeToRGBA(); grab.ReadFrontBufferOff()
    score=make_score(out/'score.wav'); target=out/'preview.mp4'
    enc=subprocess.Popen(['ffmpeg','-y','-v','error','-f','rawvideo','-pix_fmt','rgba','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-i',str(score),'-c:v','libx264','-threads','2','-preset','fast','-crf','18','-pix_fmt','yuv420p','-af','volume=10.4dB,afade=t=out:st=11.4:d=0.6','-c:a','aac','-b:a','192k','-t','12','-movflags','+faststart',str(target)],stdin=subprocess.PIPE)
    bounds=[]; meshes=[]
    try:
        for j,(center,span,_,_) in enumerate(SHOTS):
            actor,xyz,info=mesh(center,span); meshes.append(info); r.AddActor(actor)
            for f in range(120):
                u=f/119; elev=np.deg2rad(76-29*np.sin(np.pi*u/2)); angle=np.deg2rad(-12+24*u)
                back=np.array([np.cos(elev)*np.sin(angle),-np.cos(elev)*np.cos(angle),np.sin(elev)])
                right=np.cross([0.,0.,1.],back); right/=np.linalg.norm(right); up=np.cross(back,right)
                x,y=xyz@right,xyz@up; focal=(x.max()+x.min())/2*right+(y.max()+y.min())/2*up+.35*back
                scale=max((x.max()-x.min())/2/(W/H*.66),(y.max()-y.min())/2/.34)
                cam.SetFocalPoint(*focal); cam.SetPosition(*(focal+12*back)); cam.SetViewUp(*up); cam.SetParallelScale(scale)
                r.ResetCameraClippingRange(); win.Render(); grab.Modified(); grab.Update()
                rgba=vtk_to_numpy(grab.GetOutput().GetPointData().GetScalars()).reshape(H,W,4)[::-1].copy()
                ys,xs=np.where(rgba[:,:,3]>0); assert len(xs) and rgba[0,0,3]==0
                box=(int(xs.min()),int(xs.max()),int(ys.min()),int(ys.max())); assert box[0]>=43 and box[1]<=432 and box[2]>=278 and box[3]<=655,box
                bounds.append(box); image=Image.alpha_composite(overlays[j],Image.fromarray(rgba))
                if f in (0,60,119): image.save(out/f'frame_{j*120+f:04}.png')
                enc.stdin.write(image.tobytes())
            r.RemoveActor(actor); print('shot',j+1,info,flush=True)
    finally:
        enc.stdin.close(); code=enc.wait(); win.Finalize()
        if code: raise RuntimeError('encoder failed')
    report={'status':'PREVIEW_ONLY','frames':len(bounds),'width':W,'height':H,'fps':FPS,'iteration_limit':LIMIT,'meshes':meshes,'alpha_bounds_min':np.min(bounds,0).tolist(),'alpha_bounds_max':np.max(bounds,0).tolist(),'sha256':hashlib.sha256(target.read_bytes()).hexdigest(),'seconds_elapsed':round(time.monotonic()-start,2)}
    (out/'report.json').write_text(json.dumps(report,indent=2)+'\n'); print(report)

if __name__=='__main__': main()
