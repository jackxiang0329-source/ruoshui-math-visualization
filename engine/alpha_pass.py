"""Independent transparent geometry pass, shared EP001 timeline; not final master."""
import argparse, hashlib, json, subprocess, tempfile, shutil, time
from pathlib import Path
import numpy as np
import vtk
from vtk.util.numpy_support import vtk_to_numpy
from PIL import Image, ImageDraw, ImageFont
from engine.geometry import hypercube
from engine.scene_data import sample_ep001
from engine.timeline import shot_at, phase_at, visible_vertices, selftest, DURATION
from engine.vtk_preview import actor
from engine.sculta_asset import load_node
from engine.latex import compile_formula
from engine.construction import construction, verify as verify_construction


def fit_camera(cam, pts, phase, aspect):
    center=pts.mean(axis=0); angle=.6+.4*np.sin(2*np.pi*phase)
    back=np.array([10*np.cos(angle),10*np.sin(angle),5.2]); back/=np.linalg.norm(back)
    right=np.cross([0.,0.,1.],back); right/=np.linalg.norm(right); up=np.cross(back,right)
    x,y=(pts-center)@right,(pts-center)@up
    center+=(x.max()+x.min())/2*right+(y.max()+y.min())/2*up
    scale=max(.38,((x.max()-x.min())/2+.10)/(aspect*.56),((y.max()-y.min())/2+.10)/.30)
    cam.SetFocalPoint(*center); cam.SetPosition(*(center+12*back)); cam.SetViewUp(*up)
    cam.ParallelProjectionOn(); cam.SetParallelScale(scale); cam.SetWindowCenter(.12,.02)


def stage_identity(a):
    files=('engine/alpha_pass.py','engine/vtk_preview.py','engine/sculta_asset.py','engine/construction.py','engine/timeline.py','engine/scene_data.py','engine/geometry.py')
    root=Path(__file__).resolve().parents[1]
    return {'interval':[a.start,a.end],'width':a.width,'fps':a.fps,'growth':a.growth,
            'asset_sha256':sha(a.glb),'sources':{p:sha(root/p) for p in files},
            'vtk':vtk.vtkVersion.GetVTKVersion(),'numpy':np.__version__}


def sha(path):
    with Path(path).open('rb') as f: return hashlib.file_digest(f,'sha256').hexdigest()


def atomic_json(path, data):
    pending=path.with_suffix('.tmp'); pending.write_text(json.dumps(data,indent=2)+'\n'); pending.replace(path)


def encode_stage(a):
    out=a.out; receipt=out/'raw-stage.json'; raw=out/'geometry.rgba'
    stage=json.loads(receipt.read_text()); report=stage['report']
    if stage['identity']!=stage_identity(a): raise ValueError('raw stage configuration changed')
    w,h,fps,total=(report[k] for k in ('width','height','fps','frames'))
    if raw.stat().st_size!=w*h*4*total or sha(raw)!=stage['raw_sha256']:
        raise ValueError('raw stage bytes changed')
    pending=out/'geometry.pending.mkv'; pending.unlink(missing_ok=True)
    try:
        subprocess.run(['ffmpeg','-y','-v','error','-filter_threads','1','-f','rawvideo','-pix_fmt','rgba','-s',f'{w}x{h}','-r',str(fps),'-i',str(raw),'-c:v','ffv1','-level','3','-pix_fmt','bgra','-threads','1',str(pending)],check=True)
        report['geometry_sha256']=sha(pending); report['status']='GEOMETRY_ONLY'; report['durable_stage']=True
        pending.replace(out/'geometry.mkv'); atomic_json(out/'report.json',report)
        from engine.qa_alpha import audit
        audit(out)
        raw.unlink(); receipt.unlink(); print('PASS: encoded and audited durable raw stage',flush=True)
    finally:
        pending.unlink(missing_ok=True)


def main():
    p=argparse.ArgumentParser(); p.add_argument('--glb',required=True,type=Path); p.add_argument('--out',required=True,type=Path)
    p.add_argument('--start',type=int,default=3); p.add_argument('--end',type=int,default=17)
    p.add_argument('--width',type=int,choices=[540,720,1080,2160],default=540)
    p.add_argument('--fps',type=int,choices=[30,60],default=30)
    p.add_argument('--growth',action='store_true',help='Animate exact coordinate extrusion in four dimension shots')
    p.add_argument('--geometry-only',action='store_true',help='Write audited native lossless geometry without the redundant silent composite')
    mode=p.add_mutually_exclusive_group(); mode.add_argument('--defer-encode',action='store_true'); mode.add_argument('--resume-encode',action='store_true')
    a=p.parse_args(); assert 0<=a.start<a.end<=DURATION
    durable=a.defer_encode or a.resume_encode
    if durable and not (a.width==2160 and a.geometry_only): p.error('durable staging requires native 4K geometry-only')
    if a.resume_encode: encode_stage(a); return
    if a.defer_encode and (a.out/'raw-stage.json').exists(): p.error('existing verified raw stage; resume encoding instead')
    identity=stage_identity(a) if durable else None
    started=time.monotonic(); selftest();
    if a.growth: verify_construction()
    out=a.out; out.mkdir(parents=True,exist_ok=True); (out/'report.json').unlink(missing_ok=True)
    w,h,fps=a.width,a.width*16//9,a.fps; k=w/540; total=(a.end-a.start)*fps
    v,edges=hypercube(); pts,_=sample_ep001(0)
    r=vtk.vtkRenderer(); r.SetBackground(0,0,0); r.SetBackgroundAlpha(0)
    win=vtk.vtkRenderWindow(); win.SetOffScreenRendering(1); win.SetAlphaBitPlanes(1); win.SetMultiSamples(0); win.SetSize(w,h); win.AddRenderer(r)
    lines=[]; nodes=[]; colors=((.16,.75,1.),(.67,.34,1.),(1.,.57,.13))
    for i,j,axis in edges:
        line=vtk.vtkLineSource(); tube=vtk.vtkTubeFilter(); tube.SetInputConnection(line.GetOutputPort()); tube.SetRadius(.042 if axis==3 else .032); tube.SetNumberOfSides(24); tube.CappingOn()
        obj=actor(tube,colors[2 if axis==3 else i%2]); r.AddActor(obj); lines.append((line,obj,i,j))
    mesh,asset=load_node(a.glb)
    for pt in pts:
        obj=actor(mesh,(.79,.9,1.)); r.AddActor(obj); nodes.append(obj)
    r.AutomaticLightCreationOff()
    for pos,color,power in [((4,-5,7),(.75,.87,1.),2.),((-5,3,2),(.55,.35,1.),1.4),((2,4,-3),(1.,.61,.26),1.5)]:
        light=vtk.vtkLight(); light.SetLightTypeToSceneLight(); light.SetPosition(*pos); light.SetFocalPoint(0,0,0); light.SetColor(*color); light.SetIntensity(power); r.AddLight(light)
    cam=r.GetActiveCamera(); grab=vtk.vtkWindowToImageFilter(); grab.SetInput(win); grab.SetInputBufferTypeToRGBA(); grab.ReadFrontBufferOff()
    if not a.geometry_only:
        formulas=[s.strip() for s in Path('episodes/EP001/formulas.tex').read_text().splitlines() if s.strip() and not s.lstrip().startswith('%')]
        eqs=[]
        for i,f in enumerate(formulas):
            eq=compile_formula(f,out/f'F{i+1:02}.png'); scale=min(365*k/eq.width,64*k/eq.height)
            eqs.append(eq.resize((max(1,round(eq.width*scale)),max(1,round(eq.height*scale))),Image.Resampling.LANCZOS))
        font='/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc'; layers={}
        yy,xx=np.ogrid[:h,:w]; glow=np.exp(-(((xx-238*k)/(220*k))**2+((yy-465*k)/(300*k))**2))
        bg=Image.fromarray(np.stack([8+glow*17,13+glow*25,26+glow*42],-1).astype(np.uint8)).convert('RGBA')
    raw=['ffmpeg','-y','-v','error','-filter_threads','1','-f','rawvideo','-pix_fmt','rgba','-s',f'{w}x{h}','-r',str(fps),'-i']
    geom=out/'geometry.mkv'; preview=out/'preview.mp4'
    staged=w==2160
    threads='1' if staged else '2'
    geom_opts=['-c:v','ffv1','-level','3','-pix_fmt','bgra','-threads',threads,str(geom)]
    preview_opts=['-c:v','libx264','-pix_fmt','yuv420p','-threads',threads,'-crf','18','-movflags','+faststart',str(preview)]
    opts_list=[geom_opts] if a.geometry_only else [geom_opts,preview_opts]
    if staged:
        # Bound disk usage: render long 4K jobs as independently audited chunks.
        need=len(opts_list)*w*h*4*total
        if need>shutil.disk_usage(out).free*.75:
            raise RuntimeError('4K raw staging exceeds disk budget; use shorter intervals')
        if durable:
            spool=None; paths=[out/'geometry.rgba']
        else:
            spool=tempfile.TemporaryDirectory(dir=out,prefix='raw-')
            paths=[Path(spool.name)/name for name in (('geometry.rgba',) if a.geometry_only else ('geometry.rgba','preview.rgba'))]
        streams=[p.open('wb') for p in paths]; procs=[]
    else:
        procs=[subprocess.Popen(raw+['-']+opts,stdin=subprocess.PIPE) for opts in opts_list]
        streams=[p.stdin for p in procs]
    previous=None; bounds=[]; rendered=0
    try:
        for f in range(total):
            t=a.start+f/fps; shot=shot_at(t); phase=phase_at(t)
            if a.growth:
                pts,visible,progress=construction(t)
            else:
                pts,_=sample_ep001(phase); visible=visible_vertices(v,shot[2]); progress=1.
            key=(shot,phase,progress)
            if key!=previous:
                for line,obj,i,j in lines:
                    line.SetPoint1(*pts[i]); line.SetPoint2(*pts[j]); obj.SetVisibility(i in visible and j in visible)
                for i,(obj,pt) in enumerate(zip(nodes,pts)): obj.SetPosition(*pt); obj.SetVisibility(i in visible)
                fit_camera(cam,pts[sorted(visible)],phase,w/h); r.ResetCameraClippingRange(); win.Render(); grab.Modified(); grab.Update()
                rgba=vtk_to_numpy(grab.GetOutput().GetPointData().GetScalars()).reshape(h,w,4)[::-1].copy()
                ys,xs=np.where(rgba[:,:,3]>0)
                assert len(xs) and rgba[0,0,3]==0 and rgba[:,:,3].max()==255
                assert np.all((rgba[:,:,3]==0)|(rgba[:,:,3]==255)), 'unexpected partial alpha'
                box=(int(xs.min()),int(xs.max()),int(ys.min()),int(ys.max()))
                assert box[0]>=43*k and box[1]<=432*k and box[2]>=278*k and box[3]<=655*k,(t,box)
                previous=key; rendered+=1
            bounds.append(box)
            if f%30==0: print(f'{f}/{total}',flush=True)
            streams[0].write(rgba.tobytes())
            if not a.geometry_only:
                if shot not in layers:
                    layer=bg.copy(); d=ImageDraw.Draw(layer)
                    for text,y,size,color in [('MATHEMATICAL WONDERS / EP001',123,13,(152,177,204)),(shot[4],154,28,(240,245,255)),(shot[5],680,20,(222,233,248)),('三千弱水杂谈',724,17,(164,185,211))]:
                        d.text((round(238*k),round(y*k)),text,font=ImageFont.truetype(font,round(size*k)),anchor='mt',fill=color)
                    if shot[3]>=0:
                        eq=eqs[shot[3]]; layer.alpha_composite(eq,(round(238*k)-eq.width//2,round(209*k)))
                    layers[shot]=layer
                composite=Image.alpha_composite(layers[shot],Image.fromarray(rgba))
                if f==0 or abs(t-shot[0])<1e-9: composite.save(out/f'frame_{f:04}.png')
                streams[1].write(composite.tobytes())
    finally:
        for stream in streams: stream.close()
        codes=[proc.wait() for proc in procs]; win.Finalize()
        if any(codes): raise RuntimeError(f'encoder failed: {codes}')
    if durable:
        raw=paths[0]; assert raw.stat().st_size==w*h*4*total
        report={'source_interval':[a.start,a.end],'frames':total,'distinct_renders':rendered,'width':w,'height':h,'fps':fps,'alpha_bounds_min':np.min(bounds,axis=0).tolist(),'alpha_bounds_max':np.max(bounds,axis=0).tolist(),'node_asset':asset,'status':'RAW_STAGE_ONLY','staged_encoding':True,'elapsed_seconds':round(time.monotonic()-started,2),'growth':a.growth,'geometry_only':True,'alpha_mode':'binary'}
        if stage_identity(a)!=identity: raise ValueError('source changed during render; raw file retained but not certified')
        atomic_json(out/'raw-stage.json',{'identity':identity,'report':report,'raw_sha256':sha(raw)})
        print('RAW_STAGE_ONLY: complete raw frames; not encoded or independently audited',flush=True); return
    if staged:
        assert all(p.stat().st_size==w*h*4*total for p in paths)
        del rgba,grab,win,r
        if not a.geometry_only: del composite,bg,layers,glow
        for path,opts in zip(paths,opts_list):
            subprocess.run(raw+[str(path)]+opts,check=True)
        spool.cleanup()
    report={'source_interval':[a.start,a.end],'frames':total,'distinct_renders':rendered,'width':w,'height':h,'fps':fps,'alpha_bounds_min':np.min(bounds,axis=0).tolist(),'alpha_bounds_max':np.max(bounds,axis=0).tolist(),'node_asset':asset,'geometry_sha256':sha(geom),**({'preview_sha256':sha(preview)} if not a.geometry_only else {}),'status':'GEOMETRY_ONLY' if a.geometry_only else 'PREVIEW_ONLY','staged_encoding':staged,'elapsed_seconds':round(time.monotonic()-started,2),'growth':a.growth,'geometry_only':a.geometry_only,'alpha_mode':'binary'}
    (out/'report.json').write_text(json.dumps(report,indent=2)+'\n'); print(report,flush=True)

if __name__=='__main__': main()
