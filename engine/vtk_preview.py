"""Real VTK 3D material/lighting smoke clip; not a final Blender render."""
from pathlib import Path
import subprocess
import argparse
import json
import numpy as np
import vtk
from vtk.util.numpy_support import numpy_to_vtk,vtk_to_numpy
from PIL import Image, ImageDraw, ImageFont
from engine.scene_data import sample_ep001, verify_scene
from engine.latex import compile_formula


def actor(source, color, metallic=.3):
    mapper=vtk.vtkPolyDataMapper(); mapper.SetInputConnection(source.GetOutputPort())
    obj=vtk.vtkActor(); obj.SetMapper(mapper)
    prop=obj.GetProperty(); prop.SetInterpolationToPBR(); prop.SetColor(*color)
    prop.SetMetallic(metallic); prop.SetRoughness(.28)
    return obj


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


def set_lines(poly,curves):
    lengths=[len(c) for c in curves]; xyz=np.concatenate(curves) if lengths else np.empty((0,3))
    p=vtk.vtkPoints(); p.SetData(numpy_to_vtk(np.ascontiguousarray(xyz),deep=True)); lines=vtk.vtkCellArray(); offset=0
    for n in lengths:
        if n>1:
            lines.InsertNextCell(n)
            for i in range(n): lines.InsertCellPoint(offset+i)
        offset+=n
    poly.SetPoints(p); poly.SetLines(lines); poly.Modified()


def transparent_scene(width,height,automatic_lights=False):
    """Create the common transparent offscreen VTK scene for episode previews."""
    renderer=vtk.vtkRenderer(); renderer.SetBackground(0,0,0); renderer.SetBackgroundAlpha(0)
    if not automatic_lights: renderer.AutomaticLightCreationOff()
    window=vtk.vtkRenderWindow(); window.SetOffScreenRendering(1); window.SetAlphaBitPlanes(1); window.SetMultiSamples(0); window.SetSize(width,height); window.AddRenderer(renderer)
    return renderer,window


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--glb',type=Path)
    parser.add_argument('--out',type=Path,default=Path('renders/EP001_vtk'))
    args=parser.parse_args()
    verify_scene()
    w,h,fps,seconds=540,960,30,4
    out=args.out; out.mkdir(parents=True,exist_ok=True)
    (out/'node_asset.json').unlink(missing_ok=True)
    font='/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc'
    formulas=[s for s in Path('episodes/EP001/formulas.tex').read_text().splitlines() if s and not s.startswith('%')]
    overlay=Image.new('RGBA',(w,h)); draw=ImageDraw.Draw(overlay)
    for text,y,size,color in [('MATHEMATICAL WONDERS / EP001',123,12,(152,177,204)),('第四维的影子',151,30,(240,245,255)),('三千弱水杂谈',690,19,(185,204,225))]:
        draw.text((238,y),text,font=ImageFont.truetype(font,size),anchor='mt',fill=color)
    eq=compile_formula(formulas[3],out/'F04.png'); scale=min(360/eq.width,66/eq.height)
    eq=eq.resize((round(eq.width*scale),round(eq.height*scale)),Image.Resampling.LANCZOS)
    overlay.alpha_composite(eq,(round(238-eq.width/2),207))
    renderer=vtk.vtkRenderer(); renderer.SetBackground(.015,.025,.065); renderer.SetBackground2(.065,.08,.15); renderer.GradientBackgroundOn()
    window=vtk.vtkRenderWindow(); window.SetOffScreenRendering(1); window.SetMultiSamples(0); window.SetSize(w,h); window.AddRenderer(renderer)
    points,edges=sample_ep001(0); lines=[]; nodes=[]
    colors=((.16,.75,1.),(.67,.34,1.),(1.,.57,.13))
    for i,j,axis in edges:
        line=vtk.vtkLineSource(); line.SetPoint1(*points[i]); line.SetPoint2(*points[j])
        tube=vtk.vtkTubeFilter(); tube.SetInputConnection(line.GetOutputPort()); tube.SetRadius(.042 if axis==3 else .032); tube.SetNumberOfSides(16); tube.CappingOn()
        renderer.AddActor(actor(tube,colors[2 if axis==3 else i%2])); lines.append((line,i,j))
    if args.glb:
        from engine.sculta_asset import load_node
        sphere,report=load_node(args.glb)
        (out/'node_asset.json').write_text(json.dumps(report,indent=2)+"\n")
        print(report,flush=True)
    else:
        sphere=vtk.vtkSphereSource(); sphere.SetRadius(.066); sphere.SetThetaResolution(16); sphere.SetPhiResolution(12)
    for point in points:
        obj=actor(sphere,(.79,.9,1.)); obj.SetPosition(*point); renderer.AddActor(obj); nodes.append(obj)
    renderer.AutomaticLightCreationOff()
    for pos,color,power in [((4,-5,7),(.75,.87,1.),2.),((-5,3,2),(.55,.35,1.),1.4),((2,4,-3),(1.,.61,.26),1.5)]:
        light=vtk.vtkLight(); light.SetLightTypeToSceneLight(); light.SetPosition(*pos); light.SetFocalPoint(0,0,0); light.SetColor(*color); light.SetIntensity(power); renderer.AddLight(light)
    camera=renderer.GetActiveCamera(); camera.SetFocalPoint(0,0,0); camera.SetViewUp(0,0,1); camera.SetViewAngle(60); camera.SetWindowCenter(.12,-.02)
    grab=vtk.vtkWindowToImageFilter(); grab.SetInput(window); grab.ReadFrontBufferOff()
    path=out/'preview.mp4'
    enc=subprocess.Popen(['ffmpeg','-y','-v','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{w}x{h}','-r',str(fps),'-i','-','-c:v','libx264','-threads','2','-preset','fast','-crf','18','-pix_fmt','yuv420p','-movflags','+faststart',str(path)],stdin=subprocess.PIPE)
    try:
        for f in range(fps*seconds):
            phase=f/(fps*seconds); points,_=sample_ep001(phase)
            for line,i,j in lines: line.SetPoint1(*points[i]); line.SetPoint2(*points[j])
            for obj,point in zip(nodes,points): obj.SetPosition(*point)
            angle=.6+.4*np.sin(2*np.pi*phase); camera.SetPosition(10*np.cos(angle),10*np.sin(angle),5.2)
            renderer.ResetCameraClippingRange(); window.Render(); grab.Modified(); grab.Update()
            rgb=vtk_to_numpy(grab.GetOutput().GetPointData().GetScalars()).reshape(h,w,3)[::-1].copy()
            image=Image.alpha_composite(Image.fromarray(rgb).convert('RGBA'),overlay).convert('RGB')
            if f in (0,30,60,90): image.save(out/f'frame_{f:03}.png')
            enc.stdin.write(image.tobytes())
    finally:
        enc.stdin.close()
        if enc.wait()!=0: raise RuntimeError('ffmpeg failed')
        window.Finalize()
    print(path)


if __name__=='__main__':
    main()
