"""45-second VTK storyboard preview; not the final production backend."""
from pathlib import Path
import subprocess
import numpy as np
import vtk
from vtk.util.numpy_support import vtk_to_numpy
from PIL import Image,ImageDraw,ImageFont
from engine.geometry import hypercube
from engine.scene_data import sample_ep001
from engine.timeline import SHOTS,DURATION,shot_at,phase_at,visible_vertices,selftest
from engine.latex import compile_formula
from engine.vtk_preview import actor
from engine.score import make_score

def main():
    selftest(); w,h,fps=540,960,30
    out=Path('renders/EP001_story'); out.mkdir(parents=True,exist_ok=True)
    font='/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc'
    formulas=[s for s in Path('episodes/EP001/formulas.tex').read_text().splitlines() if s and not s.startswith('%')]
    eqs=[]
    for i,formula in enumerate(formulas):
        eq=compile_formula(formula,out/f'F{i+1:02}.png'); scale=min(368/eq.width,64/eq.height)
        eqs.append(eq.resize((max(1,round(eq.width*scale)),max(1,round(eq.height*scale))),Image.Resampling.LANCZOS))
    overlays={}
    for shot in SHOTS:
        layer=Image.new('RGBA',(w,h)); draw=ImageDraw.Draw(layer)
        for text,y,size,color in [('MATHEMATICAL WONDERS / EP001',122,13,(152,177,204)),(shot[4],154,28,(240,245,255)),(shot[5],665,20,(222,233,248)),('三千弱水杂谈',713,17,(164,185,211))]:
            draw.text((238,y),text,font=ImageFont.truetype(font,size),anchor='mt',fill=color)
        if shot[3]>=0:
            eq=eqs[shot[3]]; layer.alpha_composite(eq,(round(238-eq.width/2),209))
        box=layer.getbbox(); assert box and box[0]>=43 and box[2]<=432 and box[1]>=115 and box[3]<=748,(shot,box)
        overlays[shot]=layer
    renderer=vtk.vtkRenderer(); renderer.SetBackground(.015,.025,.065); renderer.SetBackground2(.065,.08,.15); renderer.GradientBackgroundOn()
    window=vtk.vtkRenderWindow(); window.SetOffScreenRendering(1); window.SetMultiSamples(0); window.SetSize(w,h); window.AddRenderer(renderer)
    vertices,edges=hypercube(); points,_=sample_ep001(0); lines=[]; nodes=[]
    colors=((.16,.75,1.),(.67,.34,1.),(1.,.57,.13))
    for i,j,axis in edges:
        line=vtk.vtkLineSource(); line.SetPoint1(*points[i]); line.SetPoint2(*points[j])
        tube=vtk.vtkTubeFilter(); tube.SetInputConnection(line.GetOutputPort()); tube.SetRadius(.042 if axis==3 else .032); tube.SetNumberOfSides(16); tube.CappingOn()
        obj=actor(tube,colors[2 if axis==3 else i%2]); renderer.AddActor(obj); lines.append((line,obj,i,j))
    sphere=vtk.vtkSphereSource(); sphere.SetRadius(.066); sphere.SetThetaResolution(16); sphere.SetPhiResolution(12)
    for point in points:
        obj=actor(sphere,(.79,.9,1.)); obj.SetPosition(*point); renderer.AddActor(obj); nodes.append(obj)
    renderer.AutomaticLightCreationOff()
    for pos,color,power in [((4,-5,7),(.75,.87,1.),2.),((-5,3,2),(.55,.35,1.),1.4),((2,4,-3),(1.,.61,.26),1.5)]:
        light=vtk.vtkLight(); light.SetLightTypeToSceneLight(); light.SetPosition(*pos); light.SetFocalPoint(0,0,0); light.SetColor(*color); light.SetIntensity(power); renderer.AddLight(light)
    camera=renderer.GetActiveCamera(); camera.SetViewUp(0,0,1); camera.SetViewAngle(60); camera.SetWindowCenter(.12,-.02)
    grab=vtk.vtkWindowToImageFilter(); grab.SetInput(window); grab.ReadFrontBufferOff()
    make_score(out/'score.wav'); path=out/'preview.mp4'
    enc=subprocess.Popen(['ffmpeg','-y','-v','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{w}x{h}','-r',str(fps),'-i','-','-i',str(out/'score.wav'),'-c:v','libx264','-threads','2','-preset','fast','-crf','18','-pix_fmt','yuv420p','-af','volume=10.4dB','-c:a','aac','-b:a','192k','-movflags','+faststart','-shortest',str(path)],stdin=subprocess.PIPE)
    previous=None; image=None
    try:
        for f in range(fps*DURATION):
            t=f/fps; shot=shot_at(t); phase=phase_at(t); key=(shot,phase)
            if key!=previous:
                points,_=sample_ep001(phase); visible=visible_vertices(vertices,shot[2]); center=np.mean(points[list(visible)],axis=0)
                for line,obj,i,j in lines:
                    line.SetPoint1(*points[i]); line.SetPoint2(*points[j]); obj.SetVisibility(i in visible and j in visible)
                for i,(obj,point) in enumerate(zip(nodes,points)):
                    obj.SetPosition(*point); obj.SetVisibility(i in visible)
                angle=.6+.4*np.sin(2*np.pi*phase)
                camera.SetFocalPoint(*center); camera.SetPosition(*(center+np.array([10*np.cos(angle),10*np.sin(angle),5.2])))
                renderer.ResetCameraClippingRange(); window.Render(); grab.Modified(); grab.Update()
                rgb=vtk_to_numpy(grab.GetOutput().GetPointData().GetScalars()).reshape(h,w,3)[::-1].copy()
                image=Image.alpha_composite(Image.fromarray(rgb).convert('RGBA'),overlays[shot]).convert('RGB'); previous=key
            if f==round(shot[0]*fps): image.save(out/f'frame_{f:04}.png')
            enc.stdin.write(image.tobytes())
            if f%150==0: print(f'{f}/{fps*DURATION}',flush=True)
    finally:
        enc.stdin.close()
        if enc.wait()!=0: raise RuntimeError('ffmpeg failed')
        window.Finalize()
    print(path)

if __name__=='__main__': main()
